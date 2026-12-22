"""The reader through the API (specfirst.harness.api and .ledger; issues #41 and #53;
docs/decisions/ADR-037.md).

No test calls the API: every answer is planted (rule R5). Two kits are written once
for the module, without the R engine: kits 4 and 5 of a set of a seed of its own. The
planted reader answers what gold says, as answers of the answer form.
"""

from __future__ import annotations

import http.client
import http.server
import io
import json
import shutil
import threading
import urllib.error
from pathlib import Path

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.gen import kits as genkits
from specfirst.harness import answers, api, canary, ledger, record, runs, trace
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.machine.canonical import json_text

SEED = "unit-api"
NUMBERS = (4, 5)
KEY = "sk-planted-key-0123456789"
USAGE = {"input_tokens": 45000, "output_tokens": 30000, "cache_creation_input_tokens": 0,
         "cache_read_input_tokens": 0}  # USD 0.78 at the prices of the model
TOO_COMPLEX = "Schema is too complex for compilation."


@pytest.fixture(scope="module")
def kit_dirs(root, tmp_path_factory):
    folder = tmp_path_factory.mktemp("api-kits")
    found = []
    for number in NUMBERS:
        out = folder / f"kit-{number:03d}"
        genkits.generate(root, genkits.kit_seed(SEED, number), out, genkits.split_of(number),
                         with_r=False, number=number)
        found.append(out)
    return found


@pytest.fixture(scope="module")
def kit_dir(kit_dirs):
    return kit_dirs[0]


@pytest.fixture(scope="module")
def scratch(tmp_path_factory):
    return tmp_path_factory.mktemp("api-scratch")


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def task(root, kit_dir, scratch):
    return tasks.build(root, kit_dir, scratch / "tasks")


@pytest.fixture(scope="module")
def schema(catalog, task):
    return answers.reply_schema(catalog, task.keys, list(tasks.DOCUMENTS))


@pytest.fixture(scope="module")
def request_(catalog, task, schema):
    return api.build_request(task.folder, catalog, task.keys, schema)


@pytest.fixture(scope="module")
def reply(kit_dir, catalog, task):
    return api.planted_reply(kit_dir, catalog, task.keys)


def good(reply: dict) -> api.Reply:
    return api.planted_ok(api.planted_message(reply, usage=USAGE))


def limited(retry_after: str | None = None) -> api.Reply:
    return api.planted_error(429, "rate_limit_error", "rate limited", retry_after)


class Clock:
    """A clock that moves only when the code sleeps."""

    def __init__(self) -> None:
        self.now = 0.0
        self.slept: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds

    def __call__(self) -> float:
        return self.now


def never(body: dict, timeout: float | None = None) -> api.Reply:
    raise AssertionError("the transport was called")


def run(root, kit_dir, scratch, name, cache, mode="replay", replies=(), **more):
    planted = api.Planted(replies)
    clock = Clock()
    made = api.run(root, kit_dir, scratch / "tasks", scratch / "runs", cache, mode,
                   transport=planted if mode == "live" else never, name=name,
                   sleep=clock.sleep, clock=clock, **more)
    return made, planted, clock


# ---- the request ---------------------------------------------------------------------------


def test_a_request_is_a_function_of_the_task_and_a_repeat_is_another_request(
        catalog, task, schema, request_):
    again = api.build_request(task.folder, catalog, task.keys, schema)
    assert again.key == request_.key and again.body == request_.body
    repeat = api.build_request(task.folder, catalog, task.keys, schema, repeat=1)
    assert repeat.body == request_.body and repeat.key != request_.key
    other = api.build_request(task.folder, catalog, task.keys, schema, model="claude-sonnet-5-5")
    assert other.key != request_.key


def test_the_request_holds_the_schema_the_effort_and_no_tool(request_, schema):
    body = request_.body
    assert sorted(body) == ["max_tokens", "messages", "model", "output_config", "system"]
    assert body["model"] == record.MODEL and body["max_tokens"] == api.MAX_TOKENS
    assert body["output_config"] == {"effort": api.EFFORT,
                                     "format": {"type": "json_schema", "schema": schema}}
    assert answers.schema_problems(schema) == []
    assert [message["role"] for message in body["messages"]] == ["user"]


def test_the_request_holds_the_files_a_reader_may_read_and_no_other(task, request_):
    files = api.prompt_files(task.folder, task.keys)
    assert files[0] == "knowledge/core-reader/SKILL.md"
    assert set(tasks.DOCUMENTS.values()) <= set(files)
    assert all(path in task.manifest for path in files)
    assert not [path for path in files if path.startswith(("inputs/data/", "bin/", "out/"))]
    blocks = [block["text"] for block in request_.body["messages"][0]["content"]]
    assert len(blocks) == len(files) + 1
    for path, block in zip(files, blocks, strict=False):
        assert block.startswith(f'<file path="{path}">\n')
        assert (task.folder / path).read_text(encoding="utf-8") in block
    assert all(f"| `{entry}` | `{unit}` |" in blocks[-1] for entry, unit in task.keys)


def test_the_free_text_request_is_another_request_without_the_constraint(
        catalog, task, schema, request_):
    free = api.build_request(task.folder, catalog, task.keys, schema, mode=api.FREE_TEXT)
    assert free.key != request_.key
    assert free.body["output_config"] == {"effort": api.EFFORT}
    assert '"additionalProperties": false' in free.body["messages"][0]["content"][-1]["text"]


def test_the_bound_of_a_request_is_above_what_a_planted_answer_costs(request_):
    bound = api.bound_usd(request_)
    assert bound is not None and bound > 16000 * 20 / 1_000_000
    assert api.bound_usd(api.Request({**request_.body, "model": "no-such-model"})) is None


def test_with_the_fallback_the_bound_is_the_larger_of_the_two_requests(
        root, kit_dir, scratch, catalog, task, schema, request_):
    """Review of read-3a, K5, planted with K14: the fallback's request holds the
    schema in its text, a larger body, so its bound is the larger; `preview` with the
    fallback gives it, and without the fallback the request's own."""
    cache = api.Cache(scratch / "cache-preview")
    plain = api.preview(root, kit_dir, scratch / "tasks", cache)
    both = api.preview(root, kit_dir, scratch / "tasks", cache, fallback="free_text")
    free = api.bound_usd(api.build_request(task.folder, catalog, task.keys, schema,
                                           mode=api.FREE_TEXT))
    assert plain["bound_usd"] == api.bound_usd(request_)
    assert free is not None and free > plain["bound_usd"]
    assert both["bound_usd"] == free
    assert both["key"] == plain["key"]  # the run's request is the same request


# ---- the cache -----------------------------------------------------------------------------


def test_the_cache_is_written_once(tmp_path, request_):
    cache = api.Cache(tmp_path / "cache")
    message = api.planted_message({"decisions": [], "unmapped": []})
    assert cache.get(request_) is None
    assert cache.put(request_, message) is True
    assert cache.get(request_) == message and cache.keys() == [request_.key]
    assert cache.put(request_, message) is False
    with pytest.raises(api.ApiError, match="never written again"):
        cache.put(request_, {**message, "stop_reason": "refusal"})
    assert cache.get(request_) == message


def test_a_second_writer_never_writes_over_an_entry(tmp_path, request_, monkeypatch):
    cache = api.Cache(tmp_path / "cache")
    message = api.planted_message({"decisions": [], "unmapped": []})
    cache.put(request_, message)
    # Another process looked before this one wrote: the entry is created, never opened
    # for writing, so the second response is compared and refused.
    real, looked = api.Cache.get, []

    def late(self, request):
        looked.append(request.key)
        return None if len(looked) == 1 else real(self, request)

    monkeypatch.setattr(api.Cache, "get", late)
    with pytest.raises(api.ApiError, match="never written again"):
        cache.put(request_, {**message, "stop_reason": "refusal"})
    assert real(cache, request_) == message
    looked.clear()
    assert cache.put(request_, message) is False


def test_a_changed_cache_entry_is_an_error_not_a_miss(tmp_path, request_):
    cache = api.Cache(tmp_path / "cache")
    cache.put(request_, api.planted_message({"decisions": [], "unmapped": []}))
    path = cache.path(request_.key)
    path.write_text(path.read_text(encoding="ascii").replace("end_turn", "max_tokens"),
                    encoding="ascii")
    with pytest.raises(api.ApiError, match="not the answer to the request"):
        cache.get(request_)


def test_a_cache_inside_a_checkout_refuses_the_answers_on_a_secret_kit(
        tmp_path, kit_dir, monkeypatch):
    inside = tmp_path / "checkout"
    (inside / ".git").mkdir(parents=True)
    manifest = genkits.read_manifest(kit_dir)
    assert manifest["split"] == "train"
    assert api.Cache(inside / "replies").refused(kit_dir) is None
    monkeypatch.setattr(api.genkits, "read_manifest", lambda folder: {**manifest, "split": "dev"})
    assert api.secret_kit(kit_dir)
    assert "never committed" in api.Cache(inside / "replies").refused(kit_dir)
    assert api.Cache(tmp_path / "outside").refused(kit_dir) is None
    from specfirst.gen import gate2

    public = genkits.seed_sha256(genkits.kit_seed(gate2.SEED, 2))
    monkeypatch.setattr(api.genkits, "read_manifest",
                        lambda folder: {**manifest, "split": "dev", "seed_sha256": public})
    assert not api.secret_kit(kit_dir)


# ---- one call ------------------------------------------------------------------------------


@pytest.mark.parametrize("reply, kind", [
    (api.planted_ok(api.planted_message("{}")), "ok"),
    (api.planted_ok(api.planted_message("", stop_reason="refusal")), "refusal"),
    (api.planted_ok(api.planted_message("{", stop_reason="max_tokens")), "max_tokens"),
    (api.planted_ok(api.planted_message("{}", stop_reason="pause_turn")), "unexpected_stop"),
    (api.Reply(200, "<html>"), "invalid_response"),
    (api.planted_error(429, "rate_limit_error", "slow down"), "rate_limited"),
    (api.planted_error(429, "rate_limit_error", "cap",
                       error_code="enforced_spend_limit_reached"), "spend_limit"),
    (api.planted_error(529, "overloaded_error", "busy"), "overloaded"),
    (api.planted_error(500, "api_error", "broken"), "api_error"),
    (api.Reply(0, "URLError: timed out"), "connection"),
    (api.planted_error(400, "invalid_request_error", TOO_COMPLEX), "invalid_request"),
    (api.planted_error(401, "authentication_error", "no"), "authentication"),
    (api.planted_error(402, "billing_error", "no"), "billing"),
    (api.planted_error(403, "permission_error", "no"), "permission"),
    (api.planted_error(413, "request_too_large", "no"), "request_too_large"),
    (api.planted_error(418, "teapot", "no"), "http_error"),
])
def test_an_answer_is_classified_by_status_type_and_stop_reason(reply, kind):
    assert api.classify(reply)[0] == kind


def test_a_message_is_never_matched_by_its_words():
    reply = api.planted_error(400, "invalid_request_error", "rate limit, overloaded, refusal")
    assert api.classify(reply)[0] == "invalid_request"


def test_a_planted_429_after_the_last_retry_is_the_failure(tmp_path, request_):
    cache, clock = api.Cache(tmp_path / "cache"), Clock()
    planted = api.Planted([limited()] * (api.RETRIES + 1))
    made = api.call(request_, cache, "live", planted, clock.sleep, clock, 3600)
    assert made.response is None and made.provenance == "none"
    assert made.failure["kind"] == "rate_limited" and made.failure["status"] == 429
    assert made.failure["attempts"] == api.RETRIES + 1 and made.retries == api.RETRIES
    assert made.failure["error"]["error"]["type"] == "rate_limit_error"
    assert clock.slept == list(api.BACKOFF)
    assert cache.keys() == [] and planted.replies == []


def test_a_retry_waits_what_retry_after_asks(tmp_path, request_, reply):
    cache, clock = api.Cache(tmp_path / "cache"), Clock()
    planted = api.Planted([limited("20"), limited("0.5"), good(reply)])
    made = api.call(request_, cache, "live", planted, clock.sleep, clock, 3600)
    assert made.failure is None and made.provenance == "fresh"
    assert clock.slept == [20.0, 2.0] and made.attempts == 3 and made.retries == 2
    assert [event.get("retry-after") for event in made.events[1:3]] == ["20", "0.5"]


def test_a_wait_never_passes_the_time_budget(tmp_path, request_):
    cache, clock = api.Cache(tmp_path / "cache"), Clock()
    planted = api.Planted([limited("10"), limited("3600")])
    made = api.call(request_, cache, "live", planted, clock.sleep, clock, 600)
    assert made.failure["kind"] == "rate_limited" and made.attempts == 2
    assert clock.slept == [10.0] and "time budget" in made.events[-1]["stopped"]
    assert made.failure["retry_after"] == [10.0, 3600.0]


def test_a_spend_limit_and_a_400_are_not_retried(tmp_path, request_):
    for reply, kind in ((api.planted_error(429, "rate_limit_error", "cap",
                                           error_code="enforced_spend_limit_reached"),
                         "spend_limit"),
                        (api.planted_error(400, "invalid_request_error", TOO_COMPLEX),
                         "invalid_request")):
        clock = Clock()
        made = api.call(request_, api.Cache(tmp_path / kind), "live", api.Planted([reply]),
                        clock.sleep, clock, 3600)
        assert made.failure["kind"] == kind and made.attempts == 1 and clock.slept == []
        assert made.failure["error"]["request_id"] == "req_planted"
    assert made.failure["error"]["error"]["message"] == TOO_COMPLEX


def test_an_overload_is_retried_and_then_answered(tmp_path, request_, reply):
    clock = Clock()
    planted = api.Planted([api.planted_error(529, "overloaded_error", "busy"),
                           api.Reply(0, "URLError: reset"), good(reply)])
    made = api.call(request_, api.Cache(tmp_path / "cache"), "live", planted, clock.sleep,
                    clock, 3600)
    assert made.failure is None and made.retries == 2 and clock.slept == [1.0, 2.0]


@pytest.mark.parametrize("stop", ["refusal", "max_tokens"])
def test_a_refusal_and_a_cut_answer_are_failures_and_replay_as_failures(
        tmp_path, request_, stop):
    cache, clock = api.Cache(tmp_path / "cache"), Clock()
    message = api.planted_message('{"decisions": [', stop_reason=stop, usage=USAGE,
                                  stop_details={"type": "planted"})
    made = api.call(request_, cache, "live", api.Planted([api.planted_ok(message)]),
                    clock.sleep, clock, 3600)
    assert made.failure["kind"] == stop and made.failure["stop_reason"] == stop
    assert made.failure["stop_details"] == {"type": "planted"}
    assert made.response == message and made.provenance == "fresh"
    again = api.call(request_, cache, "replay", never)
    assert again.failure["kind"] == stop and again.provenance == "stored"
    assert again.attempts == 0


def test_replay_never_calls_and_a_miss_is_a_failure(tmp_path, request_):
    made = api.call(request_, api.Cache(tmp_path / "cache"), "replay", never)
    assert made.failure["kind"] == "cache_miss" and request_.key in made.failure["error"]
    assert made.attempts == 0 and made.response is None


def test_live_without_a_transport_sends_nothing(tmp_path, request_):
    made = api.call(request_, api.Cache(tmp_path / "cache"), "live", None)
    assert made.failure["kind"] == "no_key" and api.KEY_VARIABLE in made.failure["error"]


def test_an_unknown_mode_is_refused(tmp_path, request_):
    with pytest.raises(api.ApiError, match="a mode is one of"):
        api.call(request_, api.Cache(tmp_path / "cache"), "auto", never)


# ---- the transport -------------------------------------------------------------------------


class Answer:
    def __init__(self, status: int, text: str, headers: dict) -> None:
        self.status, self.text, self.headers = status, text, headers

    def __enter__(self):
        return self

    def __exit__(self, *exc) -> bool:
        return False

    def read(self) -> bytes:
        return self.text.encode("utf-8")


def test_the_transport_sends_the_body_with_the_three_headers():
    seen = []

    def opener(request, timeout):
        seen.append((request, timeout))
        return Answer(200, '{"type": "message"}', {"Request-Id": "req_1", "Retry-After": "3"})

    reply = api.http(KEY, timeout=7, opener=opener)({"model": "m", "n": 1})
    request, timeout = seen[0]
    assert request.full_url == api.URL and request.get_method() == "POST" and timeout == 7
    assert request.data == json_text({"model": "m", "n": 1}).encode("ascii")
    assert {name.lower(): value for name, value in request.header_items()} == {
        "content-type": "application/json", "x-api-key": KEY,
        "anthropic-version": api.API_VERSION}
    assert reply == api.Reply(200, '{"type": "message"}',
                              {"request-id": "req_1", "retry-after": "3"})


def test_the_transport_gives_an_http_error_as_a_reply_and_no_answer_as_status_0():
    def refused(request, timeout):
        raise urllib.error.HTTPError(api.URL, 429, "Too Many", {"Retry-After": "9"},
                                     io.BytesIO(b'{"type":"error"}'))

    def down(request, timeout):
        raise urllib.error.URLError("connection refused")

    reply = api.http(KEY, opener=refused)({})
    assert (reply.status, reply.text, reply.headers) == (429, '{"type":"error"}',
                                                        {"retry-after": "9"})
    reply = api.http(KEY, opener=down)({})
    assert reply.status == 0 and "connection refused" in reply.text and KEY not in reply.text


@pytest.mark.parametrize("broken", [http.client.IncompleteRead(b'{"type": "mess', 900),
                                    http.client.BadStatusLine("HTTP/1.1 2")])
def test_an_answer_cut_in_its_middle_is_a_connection_failure(broken):
    def cut(request, timeout):
        raise broken

    reply = api.http(KEY, opener=cut)({})
    assert reply.status == 0 and api.classify(reply)[0] == "connection"


def test_the_transport_follows_no_redirect(monkeypatch):
    for name in ("http_proxy", "https_proxy", "all_proxy"):  # the request stays on this host
        monkeypatch.delenv(name, raising=False)
        monkeypatch.delenv(name.upper(), raising=False)
    seen = []

    class Moved(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            seen.append((self.command, self.path, self.headers.get("x-api-key")))
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{port}/elsewhere")
            self.send_header("Content-Length", "0")
            self.end_headers()

        do_GET = do_POST  # noqa: N815

        def log_message(self, *args) -> None:
            return None

    server = http.server.HTTPServer(("127.0.0.1", 0), Moved)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        reply = api.http(KEY, timeout=10, url=f"http://127.0.0.1:{port}/v1/messages")({})
    finally:
        server.shutdown()
        server.server_close()
    # The key went to the URL of the request only; a 3xx is an HTTP error of its own.
    assert seen == [("POST", "/v1/messages", KEY)]
    assert reply.status == 302 and api.classify(reply)[0] == "http_error"


def test_x_should_retry_overrides_the_kind(tmp_path, request_, reply):
    def told(planted: api.Reply, value: str) -> api.Reply:
        return api.Reply(planted.status, planted.text, {**planted.headers,
                                                         "x-should-retry": value})

    clock = Clock()
    made = api.call(request_, api.Cache(tmp_path / "no"), "live",
                    api.Planted([told(api.planted_error(500, "api_error", "broken"), "false")]),
                    clock.sleep, clock, 3600)
    assert made.failure["kind"] == "api_error" and made.attempts == 1 and clock.slept == []
    assert made.events[-1]["x-should-retry"] == "false"
    assert "x-should-retry" in made.events[-1]["stopped"]
    planted = api.Planted([told(api.planted_error(409, "conflict_error", "again"), "true"),
                           good(reply)])
    made = api.call(request_, api.Cache(tmp_path / "yes"), "live", planted, clock.sleep, clock,
                    3600)
    assert made.failure is None and made.retries == 1 and clock.slept == [1.0]


def test_one_deadline_holds_for_the_run_and_a_request_gets_the_time_left(
        tmp_path, request_, task, catalog, reply):
    clock = Clock()
    planted = api.Planted([limited("100"), limited("60")])
    made = api.call(request_, api.Cache(tmp_path / "cut"), "live", planted, clock.sleep, clock,
                    200)
    assert planted.timeouts == [200.0, 100.0] and clock.slept == [100.0]
    assert made.failure["kind"] == "rate_limited" and "time budget" in made.events[-1]["stopped"]
    # The fallback's request is given what the first call left, not a new budget.
    clock = Clock()
    planted = api.Planted([limited("100"),
                           api.planted_error(400, "invalid_request_error", TOO_COMPLEX),
                           good(reply)])
    called, read, failure, block = api.answer(
        task, catalog, api.Cache(tmp_path / "fallback"), "live", planted,
        policy=api.Policy("free_text"), sleep=clock.sleep, clock=clock, seconds=200)
    assert failure is None and block["answer_mode"] == api.FREE_TEXT
    assert planted.timeouts == [200.0, 100.0, 100.0]


def test_no_request_is_sent_under_the_floor_of_time(tmp_path, request_, task, catalog):
    """The second review of read-2c, G3: a request sent with seconds left may time out
    while the API still makes, and bills, its answer. No wait leaves less than the floor
    for the next request, and no first request is sent under it."""
    clock = Clock()
    planted = api.Planted([limited("100")])
    made = api.call(request_, api.Cache(tmp_path / "wait"), "live", planted, clock.sleep, clock,
                    150)  # 100 s of wait would leave 50 s: under the floor of 60 s
    assert planted.timeouts == [150.0] and clock.slept == []
    assert made.failure["kind"] == "rate_limited" and "floor of 60 s" in made.events[-1]["stopped"]
    clock = Clock()
    planted = api.Planted([])
    made = api.call(request_, api.Cache(tmp_path / "late"), "live", planted, clock.sleep, clock,
                    api.FLOOR_SECONDS - 1)
    assert made.failure["kind"] == "no_time" and planted.bodies == [] and made.attempts == 0
    assert "nothing sent" in made.failure["error"]
    # The fallback after a 400 is not sent under the floor either: the run says so.
    clock = Clock()

    class Slow(api.Planted):  # each request takes 150 s of the clock
        def __call__(self, body, timeout=None):
            clock.now += 150
            return super().__call__(body, timeout)

    planted = Slow([api.planted_error(400, "invalid_request_error", TOO_COMPLEX)])
    called, read, failure, block = api.answer(
        task, catalog, api.Cache(tmp_path / "fallback-late"), "live", planted,
        policy=api.Policy("free_text"), sleep=clock.sleep, clock=clock, seconds=200)
    assert failure["kind"] == "no_time" and len(planted.bodies) == 1
    assert called[0].failure["kind"] == "invalid_request" and len(called) == 2


# ---- a run ---------------------------------------------------------------------------------


def files_of(folder: Path) -> dict[str, bytes]:
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*")) if path.is_file()}


def test_a_live_run_writes_the_outputs_and_a_replay_gives_them_byte_for_byte(
        root, kit_dir, scratch, reply, task):
    cache = api.Cache(scratch / "cache-good")
    live, planted, _ = run(root, kit_dir, scratch, "live", cache, "live", [good(reply)])
    assert live.passed and live.failure is None and planted.replies == []
    rec = live.record
    assert rec["provenance"] == {"source": "fresh", "id": None}
    assert rec["valid"] and rec["problems"] == [] and rec["record"] == 2
    assert rec["answers"] == {"decisions": len(reply["decisions"]),
                              "records": len(reply["decisions"]), "unreadable": 0,
                              "notes": 0, "problems": 0}
    assert rec["cost"]["usd"] == rec["usd_recorded"] == 0.78
    assert rec["calls"] == {"live": 1, "stored": 0, "retries": 0}
    assert rec["api"]["answer_mode"] == api.SCHEMA
    assert rec["api"]["request_sha256"] == cache.keys()
    # The gold of the kit marks some decisions `asked`: the reply asks them, and each
    # is logged as an ask with its question.
    gold_asked = sorted((item["entry"], item["unit"]) for item in reply["decisions"]
                        if item.get("status") == "asked")
    assert sorted((ask["decision"], ask["unit"]) for ask in rec["asks"]) == gold_asked
    assert rec["outputs"]["questions.jsonl"]["lines"] == len(gold_asked)
    assert rec["outputs"]["decisions.jsonl"]["lines"] == len(reply["decisions"])
    again, _, _ = run(root, kit_dir, scratch, "replay", cache)
    assert again.passed and again.record["provenance"] == {"source": "stored",
                                                            "id": cache.keys()[0]}
    assert again.record["cost"]["usd"] == 0.0 and again.record["usd_recorded"] == 0.78
    assert again.record["calls"] == {"live": 0, "stored": 1, "retries": 0}
    out = Path(api.WORKSPACE) / tasks.OUT
    assert files_of(again.folder / out) == files_of(live.folder / out)
    assert sorted(files_of(live.folder / out)) == sorted(tasks.OUTPUTS)
    assert again.record["outputs"] == live.record["outputs"]


def test_a_replay_of_a_request_the_cache_does_not_hold_fails_as_a_cache_miss(
        root, kit_dir, scratch):
    made, _, _ = run(root, kit_dir, scratch, "miss", api.Cache(scratch / "cache-empty"))
    assert made.failure == "cache_miss" and not made.passed
    assert not (made.folder / api.WORKSPACE).exists()
    assert made.record["calls"] == {"live": 0, "stored": 0, "retries": 0}


def test_a_planted_429_after_the_last_retry_is_a_recorded_failure_and_no_score(
        root, kit_dir, scratch):
    cache = api.Cache(scratch / "cache-429")
    made, planted, clock = run(root, kit_dir, scratch, "limited", cache, "live",
                               [limited("1")] * (api.RETRIES + 1))
    failed = made.record["failure"]
    assert made.failure == "rate_limited" and not made.passed and planted.replies == []
    assert failed["attempts"] == 6 and failed["status"] == 429
    assert failed["error"]["error"]["type"] == "rate_limit_error"
    assert made.record["calls"] == {"live": 6, "stored": 0, "retries": 5}
    assert not (made.folder / api.WORKSPACE).exists()
    assert made.record["outputs"]["decisions.jsonl"] == {"lines": None, "sha256": None}
    assert made.record["valid"] is False and cache.keys() == []
    assert api.score(root, kit_dir, made.folder) == [
        "failed: rate_limited: no score (a failed run is counted, never scored as empty "
        "output)"]
    events = [json.loads(line) for line in
              (made.folder / "transcript.jsonl").read_text(encoding="ascii").splitlines()]
    assert [event["type"] for event in events] == ["request"] + ["attempt"] * 6 + ["result"]
    assert events[-1]["is_error"] is True


def test_a_400_never_falls_back_on_its_own_and_the_full_error_is_recorded(
        root, kit_dir, scratch):
    refused = api.planted_error(400, "invalid_request_error", TOO_COMPLEX)
    made, planted, _ = run(root, kit_dir, scratch, "complex", api.Cache(scratch / "cache-400"),
                           "live", [refused])
    assert made.failure == "invalid_request" and len(planted.bodies) == 1
    assert made.record["failure"]["error"] == {
        "type": "error", "request_id": "req_planted",
        "error": {"type": "invalid_request_error", "message": TOO_COMPLEX}}
    assert made.record["api"]["answer_mode"] == api.SCHEMA
    assert made.record["api"]["fallback"] == "none"


def test_an_allowed_fallback_is_one_labelled_request_without_the_schema(
        root, kit_dir, scratch, reply):
    cache = api.Cache(scratch / "cache-fallback")
    refused = api.planted_error(400, "invalid_request_error", TOO_COMPLEX)
    made, planted, _ = run(root, kit_dir, scratch, "fallback", cache, "live",
                           [refused, good(reply)], policy=api.Policy("free_text"))
    block = made.record["api"]
    assert made.passed and block["answer_mode"] == api.FREE_TEXT
    assert block["fallback"] == "free_text" and len(block["request_sha256"]) == 2
    assert "format" in planted.bodies[0]["output_config"]
    assert "format" not in planted.bodies[1]["output_config"]
    assert made.record["fallback_after"]["kind"] == "invalid_request"
    assert made.record["fallback_after"]["error"]["error"]["message"] == TOO_COMPLEX
    # The replay: the fallback's answer is found only when the setting allows the fallback.
    again, _, _ = run(root, kit_dir, scratch, "fallback-replay", cache,
                      policy=api.Policy("free_text"))
    assert again.passed and again.record["api"]["answer_mode"] == api.FREE_TEXT
    assert again.record["outputs"] == made.record["outputs"]
    strict, _, _ = run(root, kit_dir, scratch, "fallback-strict", cache)
    assert strict.failure == "cache_miss"


@pytest.mark.parametrize("stop", ["refusal", "max_tokens"])
def test_a_refused_and_a_cut_run_write_no_output(root, kit_dir, scratch, stop):
    message = api.planted_message("", stop_reason=stop, usage=USAGE)
    made, _, _ = run(root, kit_dir, scratch, stop, api.Cache(scratch / f"cache-{stop}"), "live",
                     [api.planted_ok(message)])
    assert made.failure == stop and not (made.folder / api.WORKSPACE).exists()
    assert made.record["failure"]["stop_reason"] == stop
    assert made.record["failure"]["error"] == {
        "id": api.PLANTED_ID, "type": "message", "role": "assistant", "model": record.MODEL,
        "stop_reason": stop, "stop_sequence": None, "usage": USAGE, "text_chars": 0}
    assert made.record["cost"]["usd"] == 0.78  # what its usage says, not its stop reason


def test_what_an_answer_costs_is_what_its_usage_says():
    zero = dict.fromkeys(api.TOKENS, 0)
    refused = api.planted_message("", stop_reason="refusal", usage=zero)
    assert api.usage_of(refused) == zero
    steps = {**USAGE, "iterations": [
        {"type": "message", "input_tokens": 100, "output_tokens": 0},
        {"type": "message", **USAGE}]}
    assert api.usage_of(api.planted_message("{}", usage=steps)) == {
        **USAGE, "input_tokens": USAGE["input_tokens"] + 100}
    assert api.usage_of({"type": "message"}) == zero


def test_an_answer_that_is_no_reply_is_a_failure(root, kit_dir, scratch):
    for name, text in (("prose", "Here are the decisions."),
                       ("shape", '{"decisions": {}, "unmapped": []}'),
                       # No decision at all, or none read back: an empty decisions file
                       # would be scored as the house defaults.
                       ("empty", '{"decisions": [], "unmapped": []}'),
                       ("unread", '{"decisions": [{"entry": "x"}], "unmapped": []}')):
        made, _, _ = run(root, kit_dir, scratch, name,
                         api.Cache(scratch / f"cache-no-reply-{name}"), "live",
                         [api.planted_ok(api.planted_message(text))])
        assert made.failure == "invalid_output", name
        assert not (made.folder / api.WORKSPACE).exists()
        assert api.no_score(made.record).startswith("failed: invalid_output"), name
        assert ledger.entry(made.record)["scored"] is False, name
    assert made.record["failure"]["error"]  # the problems of the read-back, in full


def test_an_answer_nested_too_deep_to_decode_is_a_failure_not_a_crash(root, kit_dir, scratch):
    """K28 (the base session's edit 1): an answer whose text nests deeper than the JSON
    decoder goes fails as invalid_output; an HTTP body and a cached answer that deep never
    raise RecursionError either. The text is built here, never written under tests/."""
    deep = "[" * 100_000 + "]" * 100_000
    made, _, _ = run(root, kit_dir, scratch, "deep", api.Cache(scratch / "cache-deep"), "live",
                     [api.planted_ok(api.planted_message(deep))])
    assert made.failure == "invalid_output" and not made.passed
    assert "nested deeper than the JSON decoder goes" in made.record["failure"]["error"]
    assert api.classify(api.Reply(200, deep))[0] == "invalid_response"
    with pytest.raises(api.ApiError):
        api.replayed_files({"content": [{"type": "text", "text": deep}]}, None, [])


def test_an_answer_that_cannot_be_read_back_is_named_and_never_replaced(
        root, kit_dir, scratch, reply, catalog):
    changed = json.loads(json.dumps(reply))
    index = next(i for i, item in enumerate(changed["decisions"]) if item["slots"])
    changed["decisions"][index]["slots"][0]["value"] = "about thirty"
    changed["decisions"][0]["status"] = changed["decisions"][0]["status"].upper()
    made, _, _ = run(root, kit_dir, scratch, "unreadable", api.Cache(scratch / "cache-unread"),
                     "live", [good(changed)])
    # One answer of many cannot be read back: the run is a failure and has no output file,
    # so the scorer never puts the house default in its place.
    assert made.failure == "invalid_output" and not made.passed
    assert made.record["failure"]["error"][0].startswith(f"decisions[{index}] (")
    assert not (made.folder / api.WORKSPACE).exists()
    assert api.score(root, kit_dir, made.folder)[0].startswith("failed: invalid_output")
    assert ledger.entry(made.record)["scored"] is False
    counts = made.record["answers"]
    assert counts["unreadable"] == 1 and counts["records"] == counts["decisions"] - 1
    assert counts["notes"] == 1
    notes = json.loads((made.folder / api.ANSWERS_JSON).read_text(encoding="ascii"))
    assert notes["problems"][0].startswith(f"decisions[{index}] (")
    assert notes["notes"][0]["field"] == "status"
    # Capitalization alone is read back and noted: the run is scored.
    cased = json.loads(json.dumps(reply))
    cased["decisions"][0]["status"] = cased["decisions"][0]["status"].upper()
    made, _, _ = run(root, kit_dir, scratch, "cased", api.Cache(scratch / "cache-cased"),
                     "live", [good(cased)])
    assert made.passed and made.record["answers"]["notes"] == 1
    assert api.no_score(made.record) is None and ledger.entry(made.record)["scored"]


def test_a_second_record_or_a_key_not_asked_is_a_failure_and_no_score(
        root, kit_dir, scratch, reply, catalog):
    twice = json.loads(json.dumps(reply))
    twice["decisions"].append(twice["decisions"][0])  # read back, then refused as output
    asked = {item["entry"] for item in reply["decisions"]}
    # An entry of the catalog the task does not ask, with an alternative without slots: it
    # reads back (the read-back knows the catalog), and the output check refuses it.
    entry, rule = next((entry.id, alternative.id)
                       for entry in sorted(catalog.entries.values(), key=lambda e: e.id)
                       if entry.id not in asked for alternative in entry.alternatives
                       if not alternative.slots)
    other = json.loads(json.dumps(reply))
    other["decisions"].append({"entry": entry, "unit": catalog.entries[entry].units[0],
                               "rule": rule, "status": "default", "source": "house_default",
                               "slots": [], "citations": []})
    for name, given, words in (("twice", twice, "a second record of"),
                               ("not-asked", other, "is not a decision this task asks for")):
        made, _, _ = run(root, kit_dir, scratch, name, api.Cache(scratch / f"cache-{name}"),
                         "live", [good(given)])
        assert made.record["answers"]["problems"] == 0, name
        assert made.failure == "invalid_output" and not made.passed, name
        assert made.record["valid"] is False, name
        assert made.record["failure"]["error"] and all(
            words in problem for problem in made.record["failure"]["error"]), name
        assert not (made.folder / api.WORKSPACE / tasks.OUT).exists(), name
        assert ledger.entry(made.record)["scored"] is False, name
        assert api.score(root, kit_dir, made.folder)[0].startswith("failed: invalid_output")


@pytest.mark.parametrize("plant", ["anchor", "unmapped", "stated-house", "stated-uncited"])
def test_any_other_problem_of_the_output_files_leaves_the_run_scored(
        root, kit_dir, scratch, reply, plant):
    """ADR-037, decision 15: one citation of an anchor the document lacks, an unmapped line
    of such an anchor, or a record the record schema refuses although its answer was read
    back is recorded and graded by the scorer, as for the CLI reader; the run is scored."""
    changed = json.loads(json.dumps(reply))
    cited = next(item for item in changed["decisions"] if item["citations"])
    stated = next(item for item in changed["decisions"]
                  if item["status"] == "stated" and item["citations"])
    if plant == "anchor":
        cited["citations"][0]["anchor"] = "99.9/p9"
        words = "has no anchor '99.9/p9'"
    elif plant == "unmapped":
        changed["unmapped"] = [{"doc": cited["citations"][0]["doc"], "anchor": "99.9/p9",
                                "quote": "planted", "note": "planted"}]
        words = "unmapped.jsonl:1"
    elif plant == "stated-house":
        stated["source"] = "house_default"
        words = "house_default"
    else:
        stated["citations"] = []
        words = "should be non-empty"
    made, _, _ = run(root, kit_dir, scratch, f"other-{plant}",
                     api.Cache(scratch / f"cache-other-{plant}"), "live", [good(changed)])
    assert made.failure is None and made.record["answers"]["problems"] == 0, plant
    assert made.record["valid"] is False and not made.passed, plant
    assert any(words in problem for problem in made.record["problems"]), plant
    assert (made.folder / api.WORKSPACE / tasks.OUT / "decisions.jsonl").is_file(), plant
    assert api.no_score(made.record) is None and ledger.entry(made.record)["scored"], plant
    assert api.score(root, kit_dir, made.folder)[0].startswith("case "), plant


def test_a_record_that_does_not_show_every_answer_read_back_is_not_scored(
        root, kit_dir, scratch, reply):
    made, _, _ = run(root, kit_dir, scratch, "read-all", api.Cache(scratch / "cache-read-all"),
                     "live", [good(reply)])
    assert api.no_score(made.record) is None
    for change in ({"unreadable": 1}, {"problems": 1}, {"records": 0}):
        hand = {**made.record, "answers": {**made.record["answers"], **change}}
        assert api.no_score(hand).startswith("not read back"), change
        assert ledger.entry(hand)["scored"] is False, change


def test_the_key_is_read_in_live_mode_only_and_written_nowhere(
        root, kit_dir, scratch, reply, monkeypatch):
    given = []

    def http(key, *args, **kwargs):
        given.append(key)
        return api.Planted([good(reply)])

    monkeypatch.setattr(api, "http", http)
    cache = api.Cache(scratch / "cache-key")
    made = api.run(root, kit_dir, scratch / "tasks", scratch / "runs", cache, "live",
                   env={api.KEY_VARIABLE: KEY}, name="keyed")
    assert made.passed and given == [KEY]
    for folder in (made.folder, cache.folder, scratch / "tasks"):
        assert not [name for name, data in files_of(folder).items() if KEY.encode() in data]
    replayed = api.run(root, kit_dir, scratch / "tasks", scratch / "runs", cache, "replay",
                       env={api.KEY_VARIABLE: KEY}, name="keyed-replay")
    assert replayed.passed and given == [KEY]
    without = api.run(root, kit_dir, scratch / "tasks", scratch / "runs",
                      api.Cache(scratch / "cache-nokey"), "live", env={}, name="no-key")
    assert without.failure == "no_key" and given == [KEY]


def test_a_run_inside_a_checkout_is_refused(root, kit_dir, scratch):
    with pytest.raises(api.ApiError, match="inside the checkout"):
        api.run(root, kit_dir, scratch / "tasks", root / "build" / "api-runs",
                api.Cache(scratch / "cache-x"))



# ---- record version 2 (ADR-038) ------------------------------------------------------------


def test_an_api_run_is_a_run_record_of_version_2_and_scored_as_one(root, kit_dir, scratch,
                                                                   reply):
    cache = api.Cache(scratch / "cache-record-2")
    made, _, _ = run(root, kit_dir, scratch, "record-2", cache, "live", [good(reply)])
    rec = made.record
    assert made.passed and rec["record"] == record.RECORD == 2
    assert sorted(rec["units"]) == sorted(rec["task"]["units"])
    assert rec[unit_hashes.CORE] and rec[unit_hashes.MACHINE]
    assert rec["inputs"]["selection"] == "docs" and rec["inputs"]["trace"]["problems"] == []
    assert rec["canary"]["count"] > 0 and rec["canary"]["hits"] == []
    assert rec["task_problems"] == [] and rec["repeat"] == 0
    assert rec["reader"]["adapter"] == "api"
    assert all(unit_hashes.pairing(rec, rec, unit) == [] for unit in rec["units"])
    assert (made.folder / runs.TASK_JSON).is_file()
    assert not (made.folder / api.WORKSPACE / "api.json").exists()
    said = runs.score(root, kit_dir, made.folder)
    assert said[0].startswith("case ") and said[0].endswith(", provenance fresh; a single run")
    assert said[-1].endswith(", provenance fresh; a single run")
    assert api.score(root, kit_dir, made.folder) == said
    again, _, _ = run(root, kit_dir, scratch, "record-2-again", cache)
    assert runs.score(root, kit_dir, again.folder)[0].endswith(
        f", provenance stored {cache.keys()[0][:12]}{record.SINGLE}")
    assert any("provenance stored" in line for line in api.lines(again))


def test_an_asked_answer_is_logged_as_an_ask(root, kit_dir, scratch, reply):
    changed = json.loads(json.dumps(reply))
    gold_asked = [(item["entry"], item["unit"]) for item in changed["decisions"]
                  if item.get("status") == "asked"]
    item = next(item for item in changed["decisions"] if item.get("status") != "asked")
    item.update(rule="", status="asked", source="none", slots=[], citations=[])
    made, _, _ = run(root, kit_dir, scratch, "asked", api.Cache(scratch / "cache-asked"),
                     "live", [good(changed)])
    assert made.failure is None and made.record["answers"]["problems"] == 0
    wanted = sorted([*gold_asked, (item["entry"], item["unit"])])
    assert sorted((ask["decision"], ask["unit"]) for ask in made.record["asks"]) == wanted
    assert made.record["outputs"]["questions.jsonl"]["lines"] == len(wanted)
    held = (made.folder / api.WORKSPACE / tasks.OUT / "questions.jsonl").read_text(
        encoding="ascii")
    assert api.QUESTION.format(entry=item["entry"]) in [
        json.loads(line)["question"] for line in held.splitlines()]
    # Planted: without the log, the scorer would read no ask (runs.score reads the log).
    assert runs.score(root, kit_dir, made.folder)[0].startswith("case ")


def test_a_round_record_counts_the_asks_of_an_api_run(root, kit_dir, scratch, reply,
                                                      monkeypatch):
    """Review of read-3a, K14: the round record of read-1d scores an API run
    through `Scorer.score`, which reads its asks from the log (`rounds.asks_of`); a scorer
    that read none for an API run is planted."""
    from specfirst.score import rounds

    runs_dir = scratch / "runs-round-asks"
    clock = Clock()
    api.run(root, kit_dir, scratch / "tasks", runs_dir, api.Cache(scratch / "cache-round"),
            "live", transport=api.Planted([good(reply)]), name="asked", sleep=clock.sleep,
            clock=clock)
    gold = sorted((item["entry"], item["unit"]) for item in reply["decisions"]
                  if item.get("status") == "asked")
    assert gold
    unit = gold[0][1]
    want = sum(1 for _, of in gold if of == unit)

    def asks() -> dict:
        (line,) = rounds.make(root, unit, 1, [runs_dir], kit_dir.parent).record["lines"]
        return line["reading"]["asks"]

    assert asks() == {"given": want, "gold": want, "hits": want}
    monkeypatch.setattr(rounds, "asks_of", lambda run, units_of: set())
    assert asks()["given"] == 0  # found: the record would count no ask


def test_a_kit_the_scan_cannot_read_is_refused_before_the_request(root, kit_dir, scratch,
                                                                  reply):
    """i61.api-kit-before: the canary scan reads the kit after the model has answered. A kit
    it cannot read, or one that is not the kit its kit.yaml lists, is refused before the task
    is built: nothing sent, no run folder, no task folder. Before read-3d the run stopped
    after the answer was paid for, with no run.json."""
    for listed, words in ((True, "is not the kit its kit.yaml lists"),
                          (False, "gold/decisions.jsonl")):
        kit = scratch / "kits-61-api" / f"listed-{listed}"
        shutil.rmtree(kit, ignore_errors=True)
        shutil.copytree(kit_dir, kit)
        (kit / "gold" / "decisions.jsonl").unlink()
        if not listed:
            manifest = genkits.read_manifest(kit)
            manifest["files"] = genkits.all_files(kit)
            genkits.write_manifest(kit, manifest)
        transport, clock = api.Planted([good(reply)]), Clock()
        with pytest.raises(api.ApiError, match=words) as stopped:
            api.run(root, kit, scratch / "tasks-61", scratch / "runs-61", api.Cache(
                scratch / "cache-61"), "live", transport=transport, sleep=clock.sleep,
                clock=clock)
        assert transport.bodies == [] and not str(stopped.value).startswith("refused")
        assert not (scratch / "runs-61").exists() and not (scratch / "tasks-61").exists()


def test_a_task_another_run_holds_stops_the_api_reader_in_its_own_words(root, kit_dir, scratch,
                                                                        reply):
    """i59.task-folder-per-run: a build of the API reader that would replace a task folder a
    run holds is refused with an ApiError, which `run api` and `run round` print after
    "refused: " (R3D-6 of read-3d's review)."""
    work = scratch / "tasks-held-api"
    with tasks.Hold() as hold:
        task = tasks.build(root, kit_dir, work, hold=hold)
        (task.folder / tasks.BIN).mkdir()
        (task.folder / tasks.BIN / "check").write_text("#!/bin/sh\n", encoding="ascii")
        with pytest.raises(api.ApiError, match="^another run holds"):
            api.run(root, kit_dir, work, scratch / "runs-held-api", api.Cache(
                scratch / "cache-held-api"), "live", transport=api.Planted([good(reply)]))
        with pytest.raises(api.ApiError, match="^another run holds"):
            api.preview(root, kit_dir, work, api.Cache(scratch / "cache-held-api"))


def test_a_canary_in_the_answer_voids_the_run(root, kit_dir, scratch, reply):
    changed = json.loads(json.dumps(reply))
    cited = next(item for item in changed["decisions"] if item["citations"])
    changed["unmapped"] = [{"doc": cited["citations"][0]["doc"], "anchor": "1/p1",
                            "quote": "planted", "note": canary.PREFIX + "0" * 32}]
    made, _, _ = run(root, kit_dir, scratch, "canary", api.Cache(scratch / "cache-canary"),
                     "live", [good(changed)])
    assert made.failure == "canary" and not made.passed
    assert made.record["canary"]["hits"] and made.record["failure"]["error"]
    assert not (made.folder / api.WORKSPACE / tasks.OUT).exists()
    assert ledger.entry(made.record)["scored"] is False
    assert api.score(root, kit_dir, made.folder)[0].startswith("failed: canary")


def test_a_task_built_from_what_it_may_not_open_sends_nothing(root, kit_dir, scratch, reply,
                                                              monkeypatch):
    real = trace.examine

    def sealed(*args, **kwargs):
        found = real(*args, **kwargs)
        return {**found, "problems": [*found["problems"], "planted: gold/decisions opened"]}

    monkeypatch.setattr(api.trace, "examine", sealed)
    made, planted, _ = run(root, kit_dir, scratch, "sealed", api.Cache(scratch / "cache-sealed"),
                           "live", [good(reply)])
    assert made.failure == "sealed" and len(planted.replies) == 1  # nothing sent
    assert made.record["inputs"]["trace"]["problems"][-1].startswith("planted")
    assert made.record["calls"] == {"live": 0, "stored": 0, "retries": 0}
    monkeypatch.setattr(api.trace, "examine", real)
    monkeypatch.setattr(api.tasks, "problems", lambda *args: ["planted: a file of gold"])
    made, planted, _ = run(root, kit_dir, scratch, "folder", api.Cache(scratch / "cache-folder"),
                           "live", [good(reply)])
    assert made.failure == "task_folder" and len(planted.replies) == 1
    assert made.record["task_problems"] == ["planted: a file of gold"]
    assert ledger.entry(made.record)["scored"] is False


# ---- a round -------------------------------------------------------------------------------


def round_(root, kit_dirs, scratch, name, cache, mode="replay", replies=(), **more):
    planted = api.Planted(replies)
    clock = Clock()
    book, made = ledger.run_round(root, kit_dirs, scratch / "tasks", scratch / "rounds", cache,
                                  name, mode, transport=planted if mode == "live" else never,
                                  sleep=clock.sleep, clock=clock, **more)
    return book, made, planted


def test_a_round_counts_a_failed_run_and_its_replay_costs_nothing(
        root, kit_dirs, scratch, catalog):
    cache = api.Cache(scratch / "round-store")
    replies = [good(api.planted_reply(kit_dirs[0], catalog,
                                      tasks.build(root, kit_dirs[0], scratch / "tasks").keys))]
    replies += [limited()] * (api.RETRIES + 1)
    book, made, planted = round_(root, kit_dirs, scratch, "round-1", cache, "live", replies,
                                 cap_usd=10.0)
    assert planted.replies == [] and [run.failure for run in made] == [None, "rate_limited"]
    assert book["answered"] == {"fresh": 1, "stored": 0} and book["failed"] == 1
    assert book["failures"] == {"rate_limited": 1} and book["scored"] == 1
    assert book["planned"] == book["runs"] == 2 and book["usd"] == 0.78
    assert book["calls"] == {"live": 7, "stored": 0, "retries": 5} and book["label"] == "live"
    assert ledger.problems(book, [run.record for run in made]) == []
    assert "failed 1 (rate_limited 1), scored 1 of 2 runs, USD 0.78" in ledger.lines(book)[0]
    folder = scratch / "rounds" / "round-1"
    assert ledger.read(folder / ledger.LEDGER_JSON) == book
    assert ledger.problems(book, ledger.records_of(folder)) == []
    # The replay of the round: the answered run from the cache, the failed one a miss.
    again, runs, _ = round_(root, kit_dirs, scratch, "round-1-replay", cache)
    assert again["label"] == "stored_only" and again["usd"] == 0.0
    assert again["usd_recorded"] == 0.78 and again["answered"] == {"fresh": 0, "stored": 1}
    assert again["failures"] == {"cache_miss": 1}
    assert runs[0].record["outputs"] == made[0].record["outputs"]



def test_a_round_runs_every_kit_and_condition_repeat_by_repeat(root, kit_dirs, scratch):
    ids = [genkits.read_manifest(kit)["id"] for kit in kit_dirs]
    book, made, _ = round_(root, kit_dirs, scratch, "repeats", api.Cache(scratch / "none"),
                           conditions=["notes", "catalog"], repeats=2)
    order = [(number, named, kit) for number in (0, 1) for named in ("notes", "catalog")
             for kit in ids]
    assert [(item["repeat"], item["condition"], item["kit"]) for item in book["entries"]] == order
    assert [run.record["run"] for run in made] == [f"{kit}-{named}-r{number}"
                                                   for number, named, kit in order]
    assert book["planned"] == book["runs"] == 8 and book["failures"] == {"cache_miss": 8}
    for given in ({"conditions": ["notes", "notes"]}, {"conditions": []}, {"repeats": 0}):
        with pytest.raises(ledger.LedgerError):
            round_(root, kit_dirs, scratch, "bad", api.Cache(scratch / "none"), **given)
    # A stop names the kit, the condition and the repeat of every run it leaves.
    stopped, made = ledger.run_round(root, kit_dirs, scratch / "tasks", scratch / "rounds",
                                     api.Cache(scratch / "none-live"), "stopped", "live", 10.0,
                                     env={}, conditions=["notes"], repeats=2)
    assert [run.failure for run in made] == ["no_key"]
    assert [(item["kit"], item["condition"], item["repeat"])
            for item in stopped["not_started"]] == [(ids[1], "notes", 0), (ids[0], "notes", 1),
                                                     (ids[1], "notes", 1)]
    assert stopped["planned"] == 4
    assert any(line.startswith(f"not started: {ids[0]} (notes, repeat 1): the round stopped")
               for line in ledger.lines(stopped))


def test_a_kept_round_replays_from_the_store_without_a_kit(root, kit_dirs, scratch, catalog):
    store = scratch / "kept-store"
    keys = tasks.build(root, kit_dirs[0], scratch / "tasks").keys
    book, made, _ = round_(root, kit_dirs[:1], scratch, "kept-1", api.Cache(store), "live",
                           [good(api.planted_reply(kit_dirs[0], catalog, keys))], cap_usd=5.0)
    path = ledger.keep(book, store, kit_dirs[:1])
    assert path == store / "rounds" / "kept-1.json"
    with pytest.raises(ledger.LedgerError, match="never written again"):
        ledger.keep(book, store, kit_dirs[:1])
    found, good_ = ledger.replay_store(root, store)
    assert good_ and found == ["kept-1.json: 1 of 1 outputs byte-identical, 0 failed runs "
                               "kept as failures, nothing sent"]
    # Planted: the ledger names other bytes; the entry is changed; the entry is gone.
    kept = ledger.read(path)
    key = kept["entries"][0]["requests"][-1]
    entry = api.Cache(store).path(key)
    kept["entries"][0]["outputs"]["decisions.jsonl"] = "0" * 64
    ledger.write(path, kept)
    found, good_ = ledger.replay_store(root, store)
    assert not good_ and "not the bytes the ledger names: decisions.jsonl" in found[0]
    # Planted: the entry removed; turned to not scored; a sum changed. Nothing is
    # replayed for them, and the round is not good.
    for changed, words in (({**book, "entries": []}, "0 entries, and the ledger says 1 runs"),
                           ({**book, "entries": [{**book["entries"][0], "scored": False}]},
                            "scored False with the failure None"),
                           ({**book, "usd": 0.0}, "usd: the ledger says 0.0")):
        ledger.write(path, changed)
        found, good_ = ledger.replay_store(root, store)
        assert not good_ and any(words in line for line in found), found
    ledger.write(path, book)
    text = entry.read_text(encoding="ascii")
    entry.write_text(text.replace("document_rule", "house_default", 1), encoding="ascii")
    found, good_ = ledger.replay_store(root, store)
    assert not good_ and "is not the answer to the request of its name" in found[0]
    entry.unlink()
    found, good_ = ledger.replay_store(root, store)
    assert not good_ and f"cache miss: no answer to the request {key}" in found[0]
    assert ledger.replay_store(root, scratch / "no-store") == (
        [f"no kept round in {scratch / 'no-store'}: nothing to replay"], True)


def test_a_live_round_needs_a_cap_and_starts_no_run_it_cannot_pay(root, kit_dirs, scratch,
                                                                    monkeypatch):
    cache = api.Cache(scratch / "cap-store")
    with pytest.raises(ledger.LedgerError, match="needs a cap"):
        round_(root, kit_dirs, scratch, "no-cap", cache, "live")
    book, made, planted = round_(root, kit_dirs, scratch, "low-cap", cache, "live", [],
                                 cap_usd=0.5)
    assert made == [] and planted.bodies == [] and book["planned"] == 2 and book["runs"] == 0
    assert all("would pass the cap of USD 0.50" in item["reason"]
               for item in book["not_started"])
    # Review of read-3a, K5: a refusal stops the round. Planted: the first kit's request
    # is bound at USD 2.50, the second's at USD 0.50; under a cap of USD 2 the second
    # would start after the first was refused, and the round would not hold whole repeats.
    bounds = {kit_dirs[0]: 2.5, kit_dirs[1]: 0.5}
    monkeypatch.setattr(api, "preview", lambda root, kit_dir, *args: {
        "cached": False, "bound_usd": bounds[kit_dir]})
    book, made, planted = round_(root, kit_dirs, scratch, "stops", cache, "live", [],
                                 cap_usd=2.0)
    assert made == [] and planted.bodies == [] and len(book["not_started"]) == 2
    assert "the round stopped at" in book["not_started"][1]["reason"]


def test_a_round_stops_when_every_later_run_would_fail_the_same_way(root, kit_dirs, scratch):
    spend = api.planted_error(429, "rate_limit_error", "cap",
                              error_code="enforced_spend_limit_reached")
    book, made, planted = round_(root, kit_dirs, scratch, "spend", api.Cache(scratch / "s1"),
                                 "live", [spend], cap_usd=10.0)
    assert [run.failure for run in made] == ["spend_limit"] and len(planted.bodies) == 1
    assert "spend_limit holds for every later run" in book["not_started"][0]["reason"]
    assert book["planned"] == 2 and book["scored"] == 0
    refused = api.planted_error(400, "invalid_request_error", TOO_COMPLEX)
    book, made, _ = round_(root, kit_dirs, scratch, "stop", api.Cache(scratch / "s2"), "live",
                           [refused], cap_usd=10.0, policy=api.Policy(stop=True))
    assert [run.failure for run in made] == ["invalid_request"]
    assert "stopped at its first failed run" in book["not_started"][0]["reason"]
    book, made, _ = round_(root, kit_dirs, scratch, "go-on", api.Cache(scratch / "s3"), "live",
                           [refused, refused], cap_usd=10.0)
    assert [run.failure for run in made] == ["invalid_request"] * 2
    assert book["not_started"] == []
    # Two in a row stop it: a spend limit of the workspace arrives as an HTTP 400 too.
    book, made, planted = round_(root, [*kit_dirs, kit_dirs[0]], scratch, "in-a-row",
                                 api.Cache(scratch / "s4"), "live", [refused, refused],
                                 cap_usd=10.0)
    assert [run.failure for run in made] == ["invalid_request"] * 2
    assert len(planted.bodies) == 2 and book["planned"] == 3
    assert "2 runs in a row failed with invalid_request" in book["not_started"][0]["reason"]
