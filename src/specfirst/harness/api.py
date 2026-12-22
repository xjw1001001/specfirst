"""The reader through the public API: one request, cached by its hash (issues #41 and
#53; docs/decisions/ADR-037.md).

    request     model, system prompt, messages, answer schema, parameters; no tools
    key         SHA-256 of the canonical request: {adapter, anthropic_version, repeat, body}
    cache       <cache>/<key>.json: the request and the response the API gave, written once
    replay      the cache only: a miss is the failure `cache_miss`, never a call
    live        a call through the transport, with retries; every response is cached

The reader gets everything in one request: the notes, the documents, the house
standard, the catalog and the entries of the decisions asked. It has no tool: it
cannot open the data, run `bin/check` or ask. Its reply is held to the answer schema
of specfirst.harness.answers and read back by slot type; a decision it would have to
ask about is recorded as `asked`.

A run that did not give a record for every answer of its reply, read back, is a
failure with a kind, never an empty or a partial output:

    schema_limits, cache_miss, no_key, no_time           nothing was sent
    sealed, task_folder                                  nothing was sent: the build of
                                                         the task opened what it may not,
                                                         or its folder holds what a
                                                         reader may not get (ADR-031)
    rate_limited, overloaded, api_error, connection      after the last retry
    spend_limit, invalid_request, authentication, billing, permission, not_found,
    request_too_large, http_error                        not retried
    refusal, max_tokens, unexpected_stop, invalid_response      the API answered
    invalid_output                                       the answer's text is no reply,
                                                         holds no decision or an answer
                                                         that cannot be read back, or its
                                                         output files hold a second record
                                                         of a key or a key the task does
                                                         not ask (decision 15: any other
                                                         problem of theirs is recorded,
                                                         and the run is scored)
    canary                                               the answer or the output files
                                                         hold a canary of the kit
                                                         (ADR-010, decision 5)

A failed run is never scored: the scorer would put the house default in the place of
every decision it lacks. The full error is in the record. Nothing falls back on its
own: `Policy.fallback` `free_text` allows one more request without the schema after
an HTTP 400 on the request with it, and the run is then labelled `free_text_fallback`.

    <runs>/<name>/run.json          the record of the run, record version 2 as every
                                    run of the harness (unit hashes, core, machine,
                                    inputs and trace, canary scan; ADR-038), and at the
                                    top level `api`, `provenance`, `failure`,
                                    `fallback_after`, `calls`, `usd_recorded`, `answers`;
                                    `specfirst run score` reads it as any run
    <runs>/<name>/oracle/asks.jsonl an answer `asked`, logged as an ask of arm C
    <runs>/<name>/transcript.jsonl  one event per request, attempt and response, and a
                                    `result` event of the CLI's shape for the cost
    <runs>/<name>/answers.json      what the read-back noted and what it could not read
    <runs>/<name>/workspace/out/    the three output files; written only without failure

The key of the API is read from the environment in live mode only, handed to the
transport, and written nowhere. Nothing here calls the API unless `mode` is `live`.
"""

from __future__ import annotations

import json
import os
import shutil
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from http.client import HTTPException
from pathlib import Path

from specfirst import importing
from specfirst.compile import catalog as catalogs
from specfirst.compile.catalog import Catalog
from specfirst.compile.slots import render_value
from specfirst.gen import kits as genkits
from specfirst.harness import adapter, answers, canary, oracle, outputs, record, runs, trace
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.machine.canonical import content_hash, json_text, sha256_file

ADAPTER = "api-1"  # a change of the prompt, the parameters or the read of an answer: a new one
API_VERSION = "2026-10-21"  # the `anthropic-version` header
URL = "https://api.anthropic.com/v1/messages"
KEY_VARIABLE = "ANTHROPIC_API_KEY"
MAX_TOKENS = 16000
EFFORT = "high"  # set, not left to the model's default
# Seconds, one HTTP request. urllib's timeout bounds each operation on the socket: the
# connection, the wait for the first byte of the answer, each read of its body. Without
# streaming the API sends nothing until its answer is whole, so the wait for the first
# byte is the time of the request; the reads of the body after it are short.
TIMEOUT = 600
FLOOR_SECONDS = 60.0  # no request is sent with less of the time budget of its run left
RETRIES = 5
BACKOFF = (1.0, 2.0, 4.0, 8.0, 16.0)  # seconds before retry 1 to 5; `retry-after` may ask more
MODES = ("replay", "live")
FALLBACKS = ("none", "free_text")
SCHEMA, FREE_TEXT = "schema", "free_text_fallback"
CACHE = 1  # the version of a cache entry
RUN_JSON = runs.RUN_JSON  # record version 2 (ADR-031), as every run of the harness
ANSWERS_JSON = "answers.json"
WORKSPACE = "workspace"
PLANTED_ID = "msg_planted"  # the `id` of a planted response: never one of the API's

RETRIED = ("rate_limited", "overloaded", "api_error", "connection")
NOT_SENT = ("schema_limits", "cache_miss", "no_key", "no_time")
BY_STATUS = {400: "invalid_request", 401: "authentication", 402: "billing", 403: "permission",
             404: "not_found", 413: "request_too_large"}
BY_STOP = {"end_turn": "ok", "refusal": "refusal", "max_tokens": "max_tokens"}
# No other header of an answer is written. `x-should-retry` overrides the kind: `false`
# is not retried, `true` is (the provider's "Handle errors", without the SDK).
KEPT_HEADERS = ("request-id", "retry-after", "x-should-retry")

SYSTEM = """\
You read the protocol and the statistical analysis plan of one clinical study and record, \
for every catalog question listed at the end of the request, the decision the study makes.

Everything you may use is in this request: the reader's notes, the documents of the study, \
the house standard, the decision catalog and the entries asked. You have no tools. Where a \
note tells you to open a file, to look at the data, to run `bin/check` or to ask with \
`bin/ask`, you cannot: work from the text given.

The documents. Every paragraph of `inputs/docs/protocol.md` (document ID `protocol`) and of \
`inputs/docs/sap.md` (document ID `sap`) starts with its anchor in brackets, for example \
`[4.1/p2]`. Each anchored statement of `inputs/house/STANDARD.md` (document ID `house`), \
for example `[trt.start.source]`, is the default that holds when the documents do not \
state the decision. A default that depends on the design has one statement per case, for \
example `[pop.safety.rule/1]`, after a line that says when it holds. A fixed rule holds \
for every alternative and is not a decision.

The catalog. Each entry is a question with its alternatives; each alternative has an ID \
(`rule`), a statement template and typed slots.

Your reply is one JSON object with two lists.

`decisions`: one item per decision listed at the end, for the unit named there.
- `entry`, `unit`: the question and the unit, as listed.
- `status` and `source`: `stated` and `document_rule` when a document states the decision; \
`default` and `house_default` when no document states it and the house standard has a \
default; `asked` and `none` when no document states it and the house standard has no \
default. With `asked`, `rule` is the empty text and `slots` and `citations` are empty lists.
- `rule`: the ID of the alternative the study takes.
- `slots`: one item per slot of that alternative, `name` and `value`. The value is text, in \
the one form of the slot's type; the table at the end shows it for every slot. An \
alternative without slots has an empty list.
- `citations`: where the decision stands: `doc` (a document ID), `anchor` (without the \
brackets) and `quote`, words copied exactly from that paragraph or statement. A stated \
decision cites the paragraph of the protocol or of the plan; a default cites the statement \
of the house standard.

A question that does not apply to this study (the study has nothing it asks about) gets no \
item.

`unmapped`: one item for each paragraph that states an analysis convention that no catalog \
entry asks about: `doc`, `anchor`, `quote`, and `note`, what it decides. The list may be \
empty.
"""

FREE_TEXT_TAIL = """\
Reply with one JSON object and nothing else: no words before or after it and no code \
fence. It must be valid against this JSON schema:

"""


class ApiError(RuntimeError):
    """A run through the API cannot start here, or the cache is not what it must be."""


@dataclass(frozen=True)
class Policy:
    """What a run may do after a failure (issue #41, item 4). `fallback`: `none`, or
    `free_text` for one request without the schema after an HTTP 400 on the request with
    it. `stop`: a round stops at the first failed run (specfirst.harness.ledger)."""

    fallback: str = "none"
    stop: bool = False

    def __post_init__(self) -> None:
        if self.fallback not in FALLBACKS:
            raise ApiError(f"a fallback is one of {', '.join(FALLBACKS)}, not '{self.fallback}'")


# ---- the request ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Request:
    """A request and its key. `repeat` is hashed and not sent: a fresh repeat of the same
    task is another request (issue #40)."""

    body: dict
    repeat: int = 0
    mode: str = SCHEMA

    @property
    def canonical(self) -> dict:
        return {"adapter": ADAPTER, "anthropic_version": API_VERSION, "repeat": self.repeat,
                "body": self.body}

    @property
    def key(self) -> str:
        return content_hash(self.canonical)

    @property
    def size(self) -> int:
        return len(json_text(self.body))


def prompt_files(task_dir: Path, keys: Iterable[tuple[str, str]]) -> list[str]:
    """The files of a task folder that the request holds, in their order: the notes, the
    documents, the house standard, the catalog, the entries of the decisions asked."""
    notes = sorted(path.relative_to(task_dir).as_posix()
                   for path in (task_dir / tasks.KNOWLEDGE).glob("*/SKILL.md"))
    core = f"{tasks.KNOWLEDGE}/{tasks.CORE}/SKILL.md"
    notes = [path for path in notes if path == core] + [path for path in notes if path != core]
    documents = [path for path in tasks.DOCUMENTS.values() if (task_dir / path).is_file()]
    entries = [f"{tasks.ENTRIES}/{entry}.yaml" for entry in dict.fromkeys(e for e, _ in keys)]
    return [*notes, *documents, tasks.STANDARD[0], *entries]


SLOT_FORMS = (
    ("int", "an integer in digits", "30"),
    ("number", "a number in digits", "2.5"),
    ("name", "an upper-case name as it stands", "DM.ARM"),
    ("text", "the text in double quotes, every blank kept", '"Week 24"'),
    ("list[...]", "the items in their form, joined by a comma and a blank", "18, 65"),
    ("records", "each record in the form the entry's `item` gives, joined by `; `", ""),
)


def decisions_text(catalog: Catalog, keys: Iterable[tuple[str, str]]) -> str:
    """The last block of a request: the decisions to make and the form of every slot's
    text, each example rendered by the standard form itself."""
    keys = tuple(keys)
    lines = ["# The decisions to make", "", "| Entry | Unit |", "| --- | --- |",
             *[f"| `{entry}` | `{unit}` |" for entry, unit in keys], "",
             "# The form of a slot's value", "", "| Type | Text | Example |",
             "| --- | --- | --- |",
             *[f"| {kind} | {words} | {f'`{example}`' if example else 'see below'} |"
               for kind, words, example in SLOT_FORMS], "",
             "The slots of the entries above, each with an example of its text:", "",
             "| Entry | Rule | Slot | Type | Example of the value |",
             "| --- | --- | --- | --- | --- |"]
    for entry_id in dict.fromkeys(entry for entry, _ in keys):
        for alternative in catalog.entries[entry_id].alternatives:
            for slot in alternative.slots:
                example = f"`{render_value(slot, slot.examples[0])}`" if slot.examples else ""
                lines.append(f"| `{entry_id}` | `{alternative.id}` | `{slot.name}` | "
                             f"{slot.type} | {example} |")
    return "\n".join(lines) + "\n"


def build_request(task_dir: Path, catalog: Catalog, keys: Iterable[tuple[str, str]],
                  schema: dict, model: str = record.MODEL, repeat: int = 0,
                  mode: str = SCHEMA) -> Request:
    """The request of a task: a pure function of the task folder, the catalog, the model
    and the repeat. `mode` FREE_TEXT gives the labelled fallback: the same request without
    the schema as a constraint, the schema in the text instead."""
    keys = tuple(keys)
    blocks = []
    for relative in prompt_files(task_dir, keys):
        text = (task_dir / relative).read_text(encoding="utf-8")
        blocks.append({"type": "text", "text": f'<file path="{relative}">\n{text}\n</file>'})
    blocks.append({"type": "text", "text": decisions_text(catalog, keys)})
    config: dict = {"effort": EFFORT}
    if mode == SCHEMA:
        config["format"] = {"type": "json_schema", "schema": schema}
    else:
        blocks.append({"type": "text", "text": FREE_TEXT_TAIL + json.dumps(
            schema, indent=1, sort_keys=True, ensure_ascii=True) + "\n"})
    body = {"model": model, "max_tokens": MAX_TOKENS, "system": SYSTEM,
            "messages": [{"role": "user", "content": blocks}], "output_config": config}
    return Request(body, repeat, mode)


def bound_usd(request: Request) -> float | None:
    """A bound of what one answer to a request costs, before it is sent: a token per byte
    of the body and a tenth more, at the input price, and `max_tokens` at the output
    price. Not measured: no call has been made (ADR-037). None for a model without a
    price."""
    prices = record.price(str(request.body.get("model")))
    if prices is None:
        return None
    return round((request.size * 1.1 * prices[0]
                  + int(request.body.get("max_tokens") or 0) * prices[1]) / 1_000_000, 6)


# ---- the cache -----------------------------------------------------------------------------


def secret_kit(kit_dir: Path) -> bool:
    """Whether the answers on a kit hold what may not be public: a dev, test or sealed kit
    whose seed is not one of the gate seed's, which the repository holds (ADR-009,
    decision 5; ADR-016, decision 4)."""
    from specfirst.gen import gate2

    manifest = genkits.read_manifest(kit_dir)
    public = {genkits.seed_sha256(genkits.kit_seed(gate2.SEED, number))
              for number in range(1, gate2.COUNT + 1)}
    return manifest.get("split") != "train" and manifest.get("seed_sha256") not in public


@dataclass(frozen=True)
class Cache:
    """Responses by request key. Append only: an entry is written once, and a second
    response to the same request is refused, not written over it."""

    folder: Path

    def path(self, key: str) -> Path:
        return self.folder / f"{key}.json"

    def refused(self, kit_dir: Path) -> str | None:
        """Why the answers on a kit may not go into this cache."""
        home = tasks.inside_checkout(self.folder)
        if home is not None and secret_kit(kit_dir):
            return (f"the cache {self.folder} is inside the checkout {home}, and the kit is "
                    "not a train kit or a kit of the gate seed: its answers hold gold and "
                    "are never committed (ADR-016, decision 4); give a cache outside every "
                    "checkout")
        return None

    def get(self, request: Request) -> dict | None:
        """The response to a request, or None. An entry that is not the answer to this
        request, byte for byte, is an error, not a miss."""
        path = self.path(request.key)
        if not path.is_file():
            return None
        try:
            entry = json.loads(path.read_text(encoding="ascii"))
        except (ValueError, UnicodeDecodeError) as error:
            raise ApiError(f"{path}: not a cache entry ({error})") from None
        if (not isinstance(entry, dict) or entry.get("cache") != CACHE
                or entry.get("key") != request.key or entry.get("request") != request.canonical
                or not isinstance(entry.get("response"), dict)
                or entry.get("response_sha256") != content_hash(entry["response"])):
            raise ApiError(f"{path}: the entry is not the answer to the request of its name")
        return entry["response"]

    def put(self, request: Request, response: dict) -> bool:
        """Write the response to a request; True when the entry is new. The same response
        again changes nothing; another one is refused."""
        held = self.get(request)
        if held is not None:
            if held != response:
                raise ApiError(f"{self.path(request.key)}: the cache holds another response "
                               "to this request, and an entry is never written again")
            return False
        self.folder.mkdir(parents=True, exist_ok=True)
        entry = {"cache": CACHE, "key": request.key, "request": request.canonical,
                 "response": response, "response_sha256": content_hash(response)}
        try:  # created, never opened for writing: two processes cannot both write it
            with self.path(request.key).open("xb") as file:
                file.write((json_text(entry) + "\n").encode("ascii"))
        except FileExistsError:
            if self.get(request) != response:
                raise ApiError(f"{self.path(request.key)}: the cache holds another response "
                               "to this request, and an entry is never written again") from None
            return False
        return True

    def keys(self) -> list[str]:
        if not self.folder.is_dir():
            return []
        return sorted(path.stem for path in self.folder.glob("*.json"))


# ---- the transport -------------------------------------------------------------------------


@dataclass(frozen=True)
class Reply:
    """What came back on one HTTP request: status 0 when no HTTP answer came."""

    status: int
    text: str
    headers: dict[str, str] = field(default_factory=dict)  # lower-case names


# A transport sends a body and gives the reply; `timeout`, when given, is the most
# seconds the request may take (what is left of the time budget of the run).
Transport = Callable[..., Reply]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Follow no redirect: the request, and the key in its header, go to the URL of the
    API and nowhere else. A 3xx answer is then an HTTP error of its status."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001, ARG002
        return None


def open_url(request: urllib.request.Request, timeout: float) -> object:
    """`urlopen` without redirects: the opener of the live transport."""
    return urllib.request.build_opener(_NoRedirect()).open(request, timeout=timeout)


def http(key: str, timeout: float = TIMEOUT, opener: Callable = open_url,
         url: str = URL) -> Transport:
    """The transport of a live run: the standard library, no retry and no redirect of its
    own. The key is held here and in the request's header only. Whatever breaks the
    connection, an answer cut in its middle included, is a reply of status 0."""

    def send(body: dict, timeout: float | None = timeout) -> Reply:
        request = urllib.request.Request(
            url, data=json_text(body).encode("ascii"), method="POST",
            headers={"content-type": "application/json", "x-api-key": key,
                     "anthropic-version": API_VERSION})
        try:
            with opener(request, timeout=timeout) as answer:
                return Reply(int(answer.status), answer.read().decode("utf-8", "replace"),
                             {name.lower(): value for name, value in answer.headers.items()})
        except urllib.error.HTTPError as error:
            return Reply(int(error.code), error.read().decode("utf-8", "replace"),
                         {name.lower(): value for name, value in (error.headers or {}).items()})
        except (urllib.error.URLError, TimeoutError, OSError, HTTPException) as error:
            return Reply(0, f"{type(error).__name__}: {getattr(error, 'reason', error)}")

    return send


class Planted:
    """A transport that gives the replies planted in it, in order, and keeps the bodies
    it was sent (the gate and the tests; rule R5). One reply more than planted is an
    error: a test says how many requests it expects."""

    def __init__(self, replies: Iterable[Reply]) -> None:
        self.replies = list(replies)
        self.bodies: list[dict] = []
        self.timeouts: list[float | None] = []

    def __call__(self, body: dict, timeout: float | None = None) -> Reply:
        self.bodies.append(body)
        self.timeouts.append(timeout)
        if not self.replies:
            raise AssertionError(f"request {len(self.bodies)}: no reply planted for it")
        return self.replies.pop(0)


def planted_message(reply: object, stop_reason: str = "end_turn", model: str = record.MODEL,
                    usage: dict | None = None, **more: object) -> dict:
    """A message of the API's shape around a reply: what a planted reader answers."""
    text = reply if isinstance(reply, str) else json_text(reply)
    return {"id": PLANTED_ID, "type": "message", "role": "assistant", "model": model,
            "content": [{"type": "text", "text": text}] if text else [],
            "stop_reason": stop_reason, "stop_sequence": None,
            "usage": usage or {"input_tokens": 0, "output_tokens": 0,
                               "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0},
            **more}


def planted_error(status: int, kind: str, message: str, retry_after: str | None = None,
                  **details: object) -> Reply:
    """An error answer of the API's shape."""
    error: dict = {"type": kind, "message": message}
    if details:
        error["details"] = details
    headers = {"request-id": "req_planted"}
    if retry_after is not None:
        headers["retry-after"] = retry_after
    return Reply(status, json_text({"type": "error", "error": error,
                                    "request_id": "req_planted"}), headers)


def planted_ok(message: dict) -> Reply:
    return Reply(200, json_text(message), {"request-id": "req_planted"})


# ---- a call --------------------------------------------------------------------------------


def classify(reply: Reply) -> tuple[str, object]:
    """The kind of an HTTP answer and its body, parsed when it is JSON. By the status,
    the error's type and the stop reason; never by the words of a message."""
    try:
        body: object = json.loads(reply.text)
    except (ValueError, RecursionError):
        body = reply.text
    if reply.status == 200:
        if not isinstance(body, dict) or body.get("type") != "message":
            return "invalid_response", body
        return BY_STOP.get(str(body.get("stop_reason")), "unexpected_stop"), body
    error = body.get("error") if isinstance(body, dict) else None
    error = error if isinstance(error, dict) else {}
    if reply.status == 0:
        return "connection", body
    if reply.status == 429:
        details = error.get("details") if isinstance(error.get("details"), dict) else {}
        spend = details.get("error_code") == "enforced_spend_limit_reached"
        return ("spend_limit" if spend else "rate_limited"), body
    if reply.status == 529 or error.get("type") == "overloaded_error":
        return "overloaded", body
    if reply.status >= 500:
        return "api_error", body
    return BY_STATUS.get(reply.status, "http_error"), body


def retry_after(reply: Reply) -> float | None:
    """The seconds a `retry-after` header asks for; None without one or when it is not a
    number of seconds."""
    try:
        seconds = float(reply.headers.get("retry-after", ""))
    except ValueError:
        return None
    return seconds if 0 <= seconds < float("inf") else None


@dataclass
class Called:
    """What a call gave: the message of the API, or the failure, or both (a refusal and a
    stop at `max_tokens` are answers of the API: cached, failures, and costed by their
    `usage`)."""

    request: Request
    response: dict | None = None
    failure: dict | None = None
    provenance: str = "none"  # fresh | stored (from the cache) | none
    attempts: int = 0  # HTTP requests sent
    retries: int = 0
    events: list[dict] = field(default_factory=list)


def _failure(kind: str, **more: object) -> dict:
    return {"kind": kind, "status": None, "error": None, "stop_reason": None,
            "stop_details": None, "attempts": 0, "retry_after": [], "request_id": None, **more}


def _stop_failure(kind: str, response: dict, attempts: int, waits: list) -> dict | None:
    """The failure of an answer that stopped otherwise than at its end: the message is the
    error, but for its text, which the cache and the transcript hold; its length stays."""
    if kind == "ok":
        return None
    error = {key: value for key, value in response.items() if key != "content"}
    error["text_chars"] = len(reply_text(response))
    return _failure(kind, status=200, error=error, stop_reason=response.get("stop_reason"),
                    stop_details=response.get("stop_details"), attempts=attempts,
                    retry_after=waits)


def _retried(kind: str, reply: Reply) -> bool:
    """Whether an answer is sent again: by its kind, unless its `x-should-retry` header
    says otherwise (an HTTP error only: a message is never sent again)."""
    told = reply.headers.get("x-should-retry", "").strip().lower()
    if reply.status in (0, 200) or told not in ("true", "false"):
        return kind in RETRIED
    return told == "true"


def call(request: Request, cache: Cache, mode: str, transport: Transport | None = None,
         sleep: Callable[[float], None] = time.sleep,
         clock: Callable[[], float] = time.monotonic, deadline: float | None = None) -> Called:
    """Answer a request from the cache, or in live mode from the API. A retried kind is
    sent again after its wait, at most RETRIES times; then it is the failure. `deadline`
    is the `clock` time the run must end by: no wait passes it, and a request is given
    at most the time left (TIMEOUT at most). In replay mode the transport is never
    called."""
    if mode not in MODES:
        raise ApiError(f"a mode is one of {', '.join(MODES)}, not '{mode}'")
    made = Called(request)
    made.events.append({"type": "request", "key": request.key, "mode": mode,
                        "answer_mode": request.mode, "bytes": request.size})
    held = cache.get(request)
    if held is not None:
        kind, _ = classify(Reply(200, json_text(held)))
        made.response, made.provenance = held, "stored"
        made.failure = _stop_failure(kind, held, 0, [])
        made.events.append({"type": "response", "provenance": "stored", "kind": kind,
                            "message": held})
        return made
    if mode == "replay":
        made.failure = _failure("cache_miss", error=f"the cache holds no answer to the request "
                                f"{request.key}; replay never calls the API")
        return made
    if transport is None:
        made.failure = _failure("no_key", error=f"live mode needs the key of the API in the "
                                f"environment variable {KEY_VARIABLE}")
        return made
    waits: list[float | None] = []
    while True:
        left = None if deadline is None else deadline - clock()
        if left is not None and left < FLOOR_SECONDS and made.attempts == 0:
            # A request sent with seconds left may time out while the API still makes,
            # and bills, its answer, which the run would then record as costing nothing
            # (the second review of read-2c, G3).
            made.failure = _failure("no_time", error=(
                f"{max(left, 0.0):g} s of the time budget of the run are left, under the "
                f"floor of {FLOOR_SECONDS:g} s for a request: nothing sent"))
            return made
        if left is None:
            reply = transport(request.body)
        else:
            reply = transport(request.body, timeout=min(float(TIMEOUT), max(left, 0.0)))
        made.attempts += 1
        kind, body = classify(reply)
        asked = retry_after(reply)
        event = {"type": "attempt", "n": made.attempts, "status": reply.status, "kind": kind,
                 **{name: reply.headers[name] for name in KEPT_HEADERS if name in reply.headers}}
        made.events.append(event)
        if not _retried(kind, reply):
            if kind in RETRIED:
                event["stopped"] = "the answer's x-should-retry is false"
            break
        waits.append(asked)
        if made.retries == RETRIES:
            event["stopped"] = "the last retry"
            break
        wait = max(BACKOFF[made.retries], asked or 0.0)
        if deadline is not None and clock() + wait + FLOOR_SECONDS > deadline:
            event["stopped"] = (f"a wait of {wait:g} s would leave less than the floor of "
                                f"{FLOOR_SECONDS:g} s of the time budget of the run for the "
                                f"next request ({deadline - clock():g} s left)")
            break
        event["wait"] = wait
        sleep(wait)
        made.retries += 1
    request_id = reply.headers.get("request-id")
    if reply.status == 200 and isinstance(body, dict) and body.get("type") == "message":
        cache.put(request, body)
        made.response, made.provenance = body, "fresh"
        made.failure = _stop_failure(kind, body, made.attempts, waits)
        if made.failure:
            made.failure["request_id"] = request_id
        made.events.append({"type": "response", "provenance": "fresh", "kind": kind,
                            "message": body})
    else:
        made.failure = _failure(kind, status=reply.status, error=body, attempts=made.attempts,
                                retry_after=waits, request_id=request_id)
    return made


def reply_text(response: dict) -> str:
    """The text of a message: its text blocks, joined (thinking blocks are not text)."""
    content = response.get("content")
    if not isinstance(content, list):
        return ""
    return "".join(str(block.get("text") or "") for block in content
                   if isinstance(block, dict) and block.get("type") == "text")


# ---- a run ---------------------------------------------------------------------------------


@dataclass
class ApiRun:
    folder: Path
    record: dict

    @property
    def passed(self) -> bool:
        return bool(self.record.get("passed"))

    @property
    def failure(self) -> str | None:
        failed = self.record.get("failure")
        return failed["kind"] if failed else None


TOKENS = ("input_tokens", "output_tokens", "cache_creation_input_tokens",
          "cache_read_input_tokens")


def usage_of(response: dict) -> dict[str, int]:
    """The tokens an answer reports, whatever its stop reason: what it costs is what its
    `usage` says, never assumed from the stop (a refusal before any output may cost
    nothing). Where `usage.iterations` lists the attempts of the request, their sum is
    taken: the top-level `usage` covers only the attempt that gave the message."""
    usage = response.get("usage") if isinstance(response.get("usage"), dict) else {}
    steps = usage.get("iterations")
    parts = ([step for step in steps if isinstance(step, dict)]
             if isinstance(steps, list) and steps else [usage])
    return {name: sum(int(part[name]) for part in parts
                      if isinstance(part.get(name), (int, float))) for name in TOKENS}


def _usage(called: list[Called]) -> tuple[dict, str | None]:
    """The usage of the answers of a run, summed, and the model that answered."""
    total = dict.fromkeys(TOKENS, 0)
    model = None
    for made in called:
        for name, count in usage_of(made.response or {}).items():
            total[name] += count
        model = (made.response or {}).get("model") or model
    return total, model


def _file_line(path: Path) -> dict:
    if not path.is_file():
        return {"lines": None, "sha256": None}
    return {"lines": len(path.read_bytes().splitlines()), "sha256": sha256_file(path)}


def answer(task: tasks.Task, catalog: Catalog, cache: Cache, mode: str,
           transport: Transport | None = None, model: str = record.MODEL, repeat: int = 0,
           policy: Policy | None = None, sleep: Callable[[float], None] = time.sleep,
           clock: Callable[[], float] = time.monotonic,
           seconds: float | None = None) -> tuple[list[Called], answers.ReplyRead | None,
                                                  dict | None, dict]:
    """Ask for the decisions of a task and read the reply back: the calls made, the reply
    read (None when there is none), the failure (None when every answer of the reply was
    read back into a record, and there is one at least), and the `reader.api` block of
    the record. `seconds` is the time budget of the run: one deadline for every call."""
    policy = policy or Policy()
    deadline = None if seconds is None else clock() + seconds
    docs = [doc for doc, path in tasks.DOCUMENTS.items() if (task.folder / path).is_file()]
    schema = answers.reply_schema(catalog, task.keys, docs)
    block = {**_block(policy), "answer_schema_sha256": answers.schema_sha256(schema)}
    limits = answers.schema_problems(schema)
    if limits:
        return [], None, _failure("schema_limits", error=limits), block
    request = build_request(task.folder, catalog, task.keys, schema, model, repeat)
    block["bound_usd"] = bound_usd(request)
    called = [call(request, cache, mode, transport, sleep, clock, deadline)]
    first = called[0].failure
    if (first and policy.fallback == "free_text"
            and first["kind"] in ("invalid_request", "cache_miss")
            and (deadline is None or clock() < deadline)):
        # One labelled request without the schema. In replay, an HTTP 400 was never
        # cached: the cache is asked for the fallback's answer after the miss.
        second = call(build_request(task.folder, catalog, task.keys, schema, model, repeat,
                                    FREE_TEXT), cache, mode, transport, sleep, clock, deadline)
        if first["kind"] == "invalid_request" or second.response is not None:
            called.append(second)
            block["answer_mode"] = FREE_TEXT
    block["request_sha256"] = [made.request.key for made in called]
    last = called[-1]
    if last.failure:
        return called, None, last.failure, block
    assert last.response is not None
    try:
        reply = json.loads(reply_text(last.response))
    except (ValueError, RecursionError) as error:
        why = (f"is not JSON: {error}" if isinstance(error, ValueError) else
               "is nested deeper than the JSON decoder goes")  # K28
        return called, None, _failure(
            "invalid_output", status=200, error=f"the text of the answer {why}",
            stop_reason=last.response.get("stop_reason"), attempts=last.attempts), block
    read = answers.read_reply(reply, catalog, docs)
    if read.problems or not read.records:
        # An answer that cannot be read back is never replaced, and a reply without a
        # record is never an empty output: the scorer would put the house default in the
        # place of each (ADR-037, decisions 2 and 10). The run is a failure.
        return called, read, _failure(
            "invalid_output", status=200,
            error=read.problems or ["the reply holds no decision: an empty output would be "
                                    "scored as the house defaults"],
            stop_reason=last.response.get("stop_reason"), attempts=last.attempts), block
    return called, read, None, block


def _block(policy: Policy) -> dict:
    """The `api` block of a record before a request is made."""
    return {"adapter_version": ADAPTER, "anthropic_version": API_VERSION,
            "answer_schema_sha256": None, "request_sha256": [], "fallback": policy.fallback,
            "answer_mode": SCHEMA, "effort": EFFORT, "max_tokens": MAX_TOKENS,
            "model_fallback": "none", "bound_usd": None}


QUESTION = "What does the study decide for {entry}?"  # arm C's question (runs._control)


def questions_of(read: answers.ReplyRead) -> list[dict]:
    """The question of each `asked` answer: the reader cannot ask, so the harness asks
    for it, in its fixed words, and logs the ask (ADR-038, decision 3)."""
    return [{"decision": item["id"], "question": QUESTION.format(entry=item["id"]),
             "unit": item["unit"]} for item in read.records if item.get("status") == "asked"]


def out_files(read: answers.ReplyRead) -> dict[str, bytes]:
    """The output files of a reply read back, by name: a function of the reply alone, so
    a replay gives them byte for byte. The questions are those of its `asked` answers."""
    found = {"decisions.jsonl": read.records, "unmapped.jsonl": read.unmapped,
             "questions.jsonl": questions_of(read)}
    return {name: "".join(json_text(line) + "\n" for line in lines).encode("ascii")
            for name, lines in found.items()}


def replayed_files(response: dict, catalog: Catalog, docs: Iterable[str]) -> dict[str, bytes]:
    """The output files a cached response gives with the read-back of this checkout."""
    try:
        reply = json.loads(reply_text(response))
    except ValueError as error:
        raise ApiError(f"the text of the cached answer is not JSON: {error}") from None
    except RecursionError:  # review of read-3a, fourth pass, K28
        raise ApiError("the text of the cached answer is nested deeper than the JSON decoder "
                       "goes") from None
    return out_files(answers.read_reply(reply, catalog, docs))


def _task(root: Path, kit_dir: Path, tasks_dir: Path, stage: str, condition: str,
          allow_imported: bool) -> tasks.Task:
    """The task of an API run: one that a CLI run holds and this build would replace is
    refused (ADR-010, amendment of read-3d); so is that of an imported kit without
    `allow_imported` (`tasks.build`, ADR-052)."""
    try:
        return tasks.build(root, kit_dir, tasks_dir, stage, condition, tasks.DOCS,
                           allow_imported=allow_imported)
    except tasks.TaskHeld as error:
        raise ApiError(str(error)) from None


def preview(root: Path, kit_dir: Path, tasks_dir: Path, cache: Cache, stage: str = "C",
            condition: str = "notes", model: str = record.MODEL, repeat: int = 0,
            fallback: str | None = None, allow_imported: bool = False) -> dict:
    """The request of a run before it starts: its key, whether the cache holds its answer,
    and the bound of what it costs. With the fallback `free_text` the bound is the larger
    of the request's and the fallback's (the schema in the text: a larger body), which is
    sent after an HTTP 400 that costs nothing (review of read-3a, K5)."""
    manifest = genkits.read_manifest(kit_dir)
    catalog = catalogs.load(catalogs.default_dir(root, tasks.kit_catalog(root, manifest)))
    task = _task(root, kit_dir, tasks_dir, stage, condition, allow_imported)
    docs = [doc for doc, path in tasks.DOCUMENTS.items() if (task.folder / path).is_file()]
    request = build_request(task.folder, catalog, task.keys,
                            answers.reply_schema(catalog, task.keys, docs), model, repeat)
    bound = bound_usd(request)
    if fallback == "free_text":
        second = bound_usd(build_request(task.folder, catalog, task.keys, answers.reply_schema(
            catalog, task.keys, docs), model, repeat, FREE_TEXT))
        known = [value for value in (bound, second) if value is not None]
        bound = max(known) if known else None
    return {"key": request.key, "cached": cache.get(request) is not None,
            "bound_usd": bound, "bytes": request.size, "task": task.id}


def run(root: Path, kit_dir: Path, tasks_dir: Path, runs_dir: Path, cache: Cache,
        mode: str = "replay", stage: str = "C", condition: str = "notes",
        model: str = record.MODEL, repeat: int = 0, policy: Policy | None = None,
        transport: Transport | None = None, budget: record.Budget | None = None,
        env: dict[str, str] | None = None, name: str | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic, seed: str | None = None,
        seed_file: Path | None = None, allow_imported: bool = False) -> ApiRun:
    """Run the API reader on a kit: build the task, hold what its build opened and the
    task folder to what a reader may get, answer it from the cache or the API, read the
    reply back, check and scan the output files and write the record (run.json, record
    version 2; ADR-038)."""
    if mode not in MODES:
        raise ApiError(f"a mode is one of {', '.join(MODES)}, not '{mode}'")
    for folder in (tasks_dir, runs_dir, kit_dir):
        home = tasks.inside_checkout(folder)
        if home is not None:
            raise ApiError(f"{folder} lies inside the checkout {home} (PLAN.md section 11.2)")
    refused = cache.refused(kit_dir)
    if refused:
        raise ApiError(refused)
    policy = policy or Policy()
    budget = budget or record.BUDGETS["R"]
    manifest = genkits.read_manifest(kit_dir)
    if seed is not None and genkits.seed_sha256(seed) != manifest.get("seed_sha256"):
        raise ApiError("the seed given is not the seed of the kit (its SHA-256 differs)")
    refused = importing.guard(kit_dir, manifest, allow_imported)
    if refused:
        raise ApiError(refused)
    # What the canary scan after the answer reads of the kit is read now, before a run is
    # written, sent or paid for, as for a CLI run (i61.api-kit-before; ADR-037, amendment of
    # read-3d); outside the trace, which holds the task's builder.
    problems = runs.kit_problems(root, kit_dir, "R", manifest)
    if problems:
        raise ApiError(problems[0])
    catalog = catalogs.load(catalogs.default_dir(root, tasks.kit_catalog(root, manifest)))
    # Everything before the request is recorded: what it opens and lists is held against
    # what a task may be built from (specfirst.harness.trace; ADR-031, decision 11).
    with trace.recording() as events:
        task = _task(root, kit_dir, tasks_dir, stage, condition, allow_imported)
        run_dir = runs_dir / (name or f"A-{task.id}-{repeat}")
        shutil.rmtree(run_dir, ignore_errors=True)
        run_dir.mkdir(parents=True)
        kit_sha = sha256_file(kit_dir / genkits.MANIFEST)
        oracle.write_oracle(kit_dir, run_dir, canary.planted(kit_sha, oracle.ORACLE))
        (run_dir / runs.TASK_JSON).write_text(json.dumps({
            "id": task.id, "stage": stage, "condition": condition,
            "inputs": task.inputs_record, "units": list(task.units),
            "keys": [list(key) for key in task.keys], "manifest": task.manifest}, indent=1,
            sort_keys=True) + "\n", encoding="ascii", newline="\n")
        texts = runs.task_texts(task)
        documents = outputs.task_documents(task.folder)
    opened = trace.examine(
        events, kit_dir, {path for path in task.taken if path.startswith("gold/")}
        | {trace.ORACLE}, {"seed": seed_file.resolve().parent} if seed_file else None,
        apart=(run_dir, tasks_dir))
    folder_problems = tasks.problems(task.folder, kit_dir, stage, tasks.DOCS)
    hashes = unit_hashes.hashes(root, task.units, *unit_hashes.kit_pair(root, manifest))
    if mode == "live" and transport is None:
        key = (env if env is not None else os.environ).get(KEY_VARIABLE)
        transport = http(key) if key else None
    started = time.monotonic()
    if opened["problems"]:
        # Known before anything is sent: nothing is sent, nothing is spent (ADR-031).
        called, read, block = [], None, _block(policy)
        failure = _failure("sealed", error=opened["problems"])
    elif folder_problems:
        called, read, block = [], None, _block(policy)
        failure = _failure("task_folder", error=folder_problems)
    else:
        called, read, failure, block = answer(task, catalog, cache, mode, transport, model,
                                              repeat, policy, sleep, clock,
                                              float(budget.seconds))
    wall = time.monotonic() - started
    out = run_dir / WORKSPACE / tasks.OUT
    invalid: list[str] = []
    if failure is None and read is not None:
        out.mkdir(parents=True)
        files = out_files(read)
        for file, data in files.items():
            (out / file).write_bytes(data)
        for line in questions_of(read):
            # The reader cannot ask: an `asked` answer is logged as an ask, as arm C logs
            # one, and the scorer reads the log (its question is in out/questions.jsonl).
            oracle.ask(catalog, run_dir, run_dir / WORKSPACE, line["decision"],
                       line["question"], line["unit"], write_question=False)
        invalid = outputs.problems(out, catalog, task.keys, documents,
                                   oracle.read_asks(run_dir))
        void = outputs.key_problems(out, task.keys)
        if void:
            # A second record of a key, or a key the task does not ask, changes which
            # decisions the scorer reads: no output, never scored. Any other problem (an
            # anchor the document lacks, a record the record schema refuses) leaves the
            # run scored, as a run of the CLI reader is (ADR-037, decision 15).
            shutil.rmtree(out)
            failure = _failure("invalid_output", status=200, error=void,
                               stop_reason=(called[-1].response or {}).get("stop_reason"),
                               attempts=called[-1].attempts)
    usage, answered = _usage(called)
    last = called[-1] if called else None
    provenance = record.provenance(
        last.provenance if last else "none",
        last.request.key if last and last.provenance == "stored" else None)
    events_out = [event for made in called for event in made.events]
    transcript = run_dir / adapter.TRANSCRIPT
    transcript.write_bytes("".join(json_text(event) + "\n" for event in events_out)
                           .encode("ascii"))
    # The canary scan of ADR-010, decision 5: the answer as the API gave it, and the
    # output files. A hit voids the run, as a failure: the reader saw what it may not.
    written = outputs.read(out, "decisions.jsonl") if out.is_dir() else []
    canaries = runs.kit_canaries(root, kit_dir, texts, "R", kit_sha, seed, written, tasks.DOCS)
    names = sorted(path.name for path in out.iterdir()) if out.is_dir() else []
    hits = (canary.scan_transcript(canaries, transcript)
            + canary.scan_files(canaries, out, names, "workspace:out"))
    if hits and failure is None:
        shutil.rmtree(out)
        failure = _failure("canary", status=200, error=[hit.line() for hit in hits],
                           stop_reason=(last.response or {}).get("stop_reason") if last else None,
                           attempts=last.attempts if last else 0)
    result = {"type": "result", "subtype": "error" if failure else "success",
              "is_error": failure is not None, "num_turns": sum(m.attempts for m in called),
              "duration_ms": 0, "duration_api_ms": 0, "session_id": "api",
              "result": f"failed: {failure['kind']}" if failure else
              f"{len(read.records) if read else 0} records", "total_cost_usd": None,
              "usage": usage, "modelUsage": {}, "permission_denials": []}
    with transcript.open("ab") as handle:
        handle.write((json_text(result) + "\n").encode("ascii"))
    notes = {"decisions": read.decisions if read else 0,
             "records": len(read.records) if read else 0,
             "unreadable": (read.decisions - len(read.records)) if read else 0,
             "notes": read.notes if read else [], "problems": read.problems if read else []}
    (run_dir / ANSWERS_JSON).write_bytes(
        (json.dumps(notes, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii"))
    cost = record.cost(result, wall, answered or model)
    recorded = cost["usd"]
    if provenance["source"] != "fresh":
        cost["usd"] = 0.0  # an answer taken from the cache costs nothing now
    calls = {"live": sum(made.attempts for made in called),
             "stored": sum(1 for made in called if made.provenance == "stored"),
             "retries": sum(made.retries for made in called)}
    first = called[0].failure if len(called) > 1 else None
    asks = oracle.read_asks(run_dir)
    made = {
        "record": record.RECORD,
        "run": run_dir.name,
        "arm": "R",
        "stage": stage,
        "condition": condition,
        "repeat": repeat,
        "task": {"id": task.id, "manifest_sha256": content_hash(task.manifest),
                 "units": list(task.units), "decisions": len(task.keys),
                 "knowledge": task.knowledge,
                 "documents": [doc for doc, path in tasks.DOCUMENTS.items()
                               if (task.folder / path).is_file()]},
        "kit": {"id": manifest["id"], "split": manifest["split"],
                "generator": manifest["generator"], "kit_yaml_sha256": kit_sha,
                "seed_checked": seed is not None,
                "catalog": tasks.kit_catalog(root, manifest), **importing.mark_of(manifest)},
        "units": hashes["units"],
        unit_hashes.CORE: hashes[unit_hashes.CORE],
        unit_hashes.MACHINE: hashes[unit_hashes.MACHINE],
        "inputs": {**task.inputs_record, "considered": tasks.counts(task.considered),
                   "trace": opened},
        "reader": {"adapter": "api", "model": model,
                   "models_used": [answered] if answered else []},
        "budget": record.budget_dict(budget),
        "cost": cost,
        "end": {"result": failure is None, "is_error": failure is not None,
                "message": result["result"]},
        # The keys an API run adds to a run record, at the top level (ADR-037, decision 13).
        "api": {**block, "repeat": repeat, "mode": mode},
        "provenance": provenance,
        "failure": failure,
        "fallback_after": first,
        "calls": calls,
        "usd_recorded": recorded,
        "answers": {key: notes[key] if isinstance(notes[key], int) else len(notes[key])
                    for key in ("decisions", "records", "unreadable", "notes", "problems")},
        "outputs": {file: _file_line(out / file) for file in tasks.OUTPUTS},
        "asks": [{key: item.get(key) for key in ("decision", "unit", "answered")}
                 for item in asks],
        "task_problems": folder_problems,
        "valid": failure is None and not invalid,
        "problems": invalid,
        "canary": {"count": len(canaries), "sources": canaries.sources(),
                   "hits": [hit.line() for hit in hits]},
    }
    over = [] if failure else [
        f"{what}: {have} is over the budget of {limit}"
        for what, have, limit in (("seconds", cost["wall_seconds"], budget.seconds),
                                  ("usd", recorded, budget.usd)) if have > limit]
    if cost["unpriced_models"]:
        over.append(f"no price for {', '.join(cost['unpriced_models'])}")
    made["over_budget"] = over
    made["passed"] = bool(failure is None and not invalid and not notes["problems"] and not over
                          and not hits and not folder_problems and not opened["problems"])
    (run_dir / RUN_JSON).write_bytes(
        (json.dumps(made, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii"))
    return ApiRun(run_dir, made)


def read_record(folder: Path) -> dict:
    return json.loads((folder / RUN_JSON).read_text(encoding="ascii"))


# Why a run has no score (`runs.no_score`): it failed, or its record does not show every
# answer read back. The ledger counts a run scored exactly when this is None.
no_score = runs.no_score


def score(root: Path, kit_dir: Path, folder: Path) -> list[str]:
    """The score of an API run on its kit, as any run of record version 2 is scored
    (`runs.score`): a failed run has none; its asks logged, its provenance named."""
    return runs.score(root, kit_dir, folder)


def lines(made: ApiRun) -> list[str]:
    """What `specfirst run api` prints of a run."""
    rec = made.record
    api, calls = rec["api"], rec["calls"]
    found = [f"run {rec['run']}: {api['mode']}, provenance "
             f"{record.provenance_text(rec['provenance'])}, answer mode "
             f"{api['answer_mode']}, task {rec['task']['id']}",
             f"requests: {', '.join(api['request_sha256']) or 'none'}",
             f"calls: {calls['live']} live, {calls['stored']} stored, "
             f"{calls['retries']} retries; USD {rec['cost']['usd']:.2f} now, "
             f"{rec['usd_recorded']:.2f} recorded"]
    if rec["failure"]:
        failed = rec["failure"]
        found.append(f"failed: {failed['kind']} (status {failed['status']}, "
                     f"{failed['attempts']} attempts): no output file, no score")
        if importing.is_shown(rec):
            found.append(f"error: {json_text(failed['error'])[:600]}")
    else:
        found.append(f"answers: {rec['answers']['records']} of {rec['answers']['decisions']} "
                     f"read back, {rec['answers']['notes']} read without regard to "
                     f"capitalization, {rec['answers']['problems']} problems")
        found += [f"out/{name}: {line['lines']} lines, sha256 {line['sha256']}"
                  for name, line in sorted(rec["outputs"].items())]
        found += [f"problem: {problem}"
                  for problem in importing.shown_problems(rec, rec["problems"])]
    found += [f"over budget: {problem}" for problem in rec["over_budget"]]
    found.append(f"{'passed' if made.passed else 'not passed'}: {made.folder}")
    return found


def planted_reply(kit_dir: Path, catalog: Catalog, keys: Iterable[tuple[str, str]]) -> dict:
    """The reply of a planted reader that reads gold right and cannot ask: the gold
    decisions of the task as answers, their citations of the task's documents only; a
    decision gold marks `asked` stays `asked` (the gate and the tests; rule R5)."""
    wanted = set(keys)
    found = []
    for item in genkits.read_decisions(kit_dir):
        if (item["id"], item["unit"]) not in wanted:
            continue
        made = {name: item[name] for name in ("id", "unit", "value", "status", "source")
                if name in item}
        made["citations"] = [{name: cited[name] for name in answers.CITATION_FIELDS}
                             for cited in item.get("citations") or []
                             if cited.get("doc") in tasks.DOCUMENTS]
        found.append(answers.answer_of(made, catalog))
    return {"decisions": found, "unmapped": []}
