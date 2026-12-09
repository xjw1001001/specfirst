"""The checks of `specfirst gate read-2c`: the reader through the public API (issues #41
and #53; docs/decisions/ADR-037.md).

No check calls the API (rule R4, and no key exists): every answer is planted. The
kits are the ten kits of the seed of the gate gen-2a, written again into a folder
outside every checkout; the planted reader answers what their gold says.

    schema       the reply schema keeps the documented limits; the record schema and a
                 typed value per entry do not
    conversion   every existing record to an answer and back: the gold of the ten gate
                 kits, the kept dry run, the pilot's records, a probe of every slot
    read back    the examples of issue #41; capitalization read and recorded
    request      the request of a task: a function of the task; its key; its bound
    cache        written once; a changed entry; a secret kit and a cache in a checkout
    round        the example of issue #53: six kits, five answered, one stopped on a
                 rate limit after five retries; its ledger; a score only for the five
    replay       the round again from the cache: byte-identical outputs, nothing sent,
                 a miss fails; the kept round from the store, without a kit
    failures     a refusal, a stop at max_tokens, an HTTP 400 "Schema is too complex":
                 recorded in full, no output, no score, no fallback unless allowed; a
                 second record of a key or a key the task does not ask: no score; any
                 other problem of the output files (an anchor the document lacks, a
                 record the record schema refuses): recorded, and the run is scored
                 (ADR-037, decision 15)
    ledger       its sums are the sums of the run records; the cap
    workflow     .github/workflows/reader.yml: no secret outside the protected job; the
                 key step's keys and environment word for word, no default or
                 environment of the workflow or the job, nothing before it but the
                 checkout (the second review of read-2c, G2)
    no key       the planted key of a live run is in no file the run wrote

Each check first shows that it fails on what it is for (rule R5).
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

from specfirst import schemas
from specfirst.compile import catalog as catalogs
from specfirst.gen import gate2
from specfirst.gen import kits as genkits
from specfirst.harness import answers, api, ledger, record, workflow
from specfirst.harness import task as tasks
from specfirst.machine.canonical import read_jsonl, sha256_file

Out = Callable[[str], None]
NUMBER = 4  # the train kit of read-2a
ROUND = 6  # the kits of the example of issue #53
USAGE = {"input_tokens": 45000, "output_tokens": 30000, "cache_creation_input_tokens": 0,
         "cache_read_input_tokens": 0}  # USD 0.78 a run: five runs are USD 3.90
TOO_COMPLEX = "Schema is too complex for compilation."
PLANTED_KEY = "planted-key-for-the-gate-0123456789"
KEY_SHAPE = re.compile(r"sk-ant-[A-Za-z0-9_-]{16,}")
_STATE: dict[str, object] = {}


def _scratch() -> Path:
    if "scratch" not in _STATE:
        _STATE["scratch"] = Path(tempfile.mkdtemp(prefix="specfirst-read2c-"))
    return _STATE["scratch"]  # type: ignore[return-value]


def _kits(root: Path, out: Out | None = None) -> list[Path]:
    """The ten kits of the gate seed, written once per process (score.gate.write_kits)."""
    if "kits" not in _STATE:
        from specfirst.score import gate as scoregate

        folder = _scratch() / "kits"
        if not scoregate.write_kits(root, folder, out or (lambda line: None)):
            raise RuntimeError("the kits of the gate seed could not be written")
        _STATE["kits"] = [folder / f"kit-{number:03d}"
                          for number in range(1, gate2.COUNT + 1)]
    return _STATE["kits"]  # type: ignore[return-value]


def _catalog(root: Path):
    if "catalog" not in _STATE:
        _STATE["catalog"] = catalogs.load(catalogs.default_dir(root))
    return _STATE["catalog"]


def _task(root: Path, number: int = NUMBER) -> tasks.Task:
    return tasks.build(root, _kits(root)[number - 1], _scratch() / "tasks")


def cleanup() -> None:
    if "scratch" in _STATE:
        shutil.rmtree(_STATE["scratch"], ignore_errors=True)  # type: ignore[arg-type]
    _STATE.clear()


def _holds(out: Out, name: str, problems: list[str]) -> bool:
    """A planted defect counts when the check finds it."""
    out(f"  planted, {name}: " + (f"found ({problems[0]})" if problems else "NOT FOUND"))
    return bool(problems)


def _good(reply: dict) -> api.Reply:
    return api.planted_ok(api.planted_message(reply, usage=USAGE))


def _limited() -> api.Reply:
    return api.planted_error(429, "rate_limit_error", "planted: rate limited", "1")


class _Clock:
    """A clock that moves only when the code under test sleeps: no gate waits."""

    def __init__(self) -> None:
        self.now = 0.0
        self.slept: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds

    def __call__(self) -> float:
        return self.now


def _never(body: dict, timeout: float | None = None) -> api.Reply:
    raise AssertionError("the transport was called in replay mode")


def _run(root: Path, kit: Path, name: str, cache: api.Cache, mode: str = "replay",
         replies: tuple = (), **more: object) -> tuple[api.ApiRun, api.Planted, _Clock]:
    planted, clock = api.Planted(replies), _Clock()
    made = api.run(root, kit, _scratch() / "tasks", _scratch() / "runs", cache, mode,
                   transport=planted if mode == "live" else _never, name=name,
                   sleep=clock.sleep, clock=clock, **more)  # type: ignore[arg-type]
    return made, planted, clock


# ---- the schema ----------------------------------------------------------------------------


def schema(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    keys = tasks.keys_of(catalog, tuple(catalog.units))
    made = answers.reply_schema(catalog, keys, list(tasks.DOCUMENTS))
    counts = answers.schema_counts(made)
    found = answers.schema_problems(made)
    out(f"reply schema of all {len(keys)} decisions of {catalog.name}@{catalog.version}: "
        f"{counts['optional']} optional parameters (limit {answers.OPTIONAL_LIMIT}), "
        f"{counts['unions']} parameters with a union type (limit {answers.UNION_LIMIT}), "
        f"sha256 {answers.schema_sha256(made)[:12]}")
    for problem in found:
        out(f"  {problem}")
    record_schema = schemas.load(catalog.record_schema)
    several = [entry for entry in catalog.entries.values() if len(entry.alternatives) > 1]
    typed = {"type": "object", "additionalProperties": False,
             "required": [entry.id for entry in several],
             "properties": {entry.id: {"anyOf": [
                 {"type": "object", "additionalProperties": False, "required": ["rule"],
                  "properties": {"rule": {"type": "string", "const": alternative.id}}}
                 for alternative in entry.alternatives]} for entry in several}}
    loose = copy.deepcopy(made)
    loose["properties"]["decisions"]["items"]["required"].remove("source")
    loose["properties"]["decisions"]["items"]["properties"]["rule"]["minLength"] = 1
    planted = [
        _holds(out, f"{catalog.record_schema} as the answer schema",
               [p for p in answers.schema_problems(record_schema) if "oneOf" in p]),
        _holds(out, "its limit of length", [p for p in answers.schema_problems(record_schema)
                                            if "minLength" in p]),
        _holds(out, f"a typed value for each of the {len(several)} entries with several "
               "alternatives", [p for p in answers.schema_problems(typed) if "union" in p]),
        _holds(out, "a limit of length on the rule", answers.schema_problems(loose)),
    ]
    return not found and counts == {"optional": 0, "unions": 0} and all(planted)


# ---- the conversion check ------------------------------------------------------------------


def collapsing(item: dict, catalog) -> dict:
    """The planted converter of issue #41: it collapses blanks inside a slot's text."""
    made = answers.answer_of(item, catalog)
    for slot in made["slots"]:
        slot["value"] = " ".join(slot["value"].split())
    return made


def reordering(item: dict, catalog) -> dict:
    """A planted converter that sorts the items of a list slot."""
    made = answers.answer_of(item, catalog)
    for slot in made["slots"]:
        slot["value"] = ", ".join(sorted(slot["value"].split(", ")))
    return made


def conversion(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    good = True
    sources: list[tuple[str, list[dict], bool]] = []
    for kit in _kits(root, out):
        sources.append((f"gold of {kit.name}", read_jsonl(kit / "gold" / "decisions.jsonl"),
                        True))
    for path in sorted((root / "src/specfirst/harness/kept").glob(
            "*/workspace/out/decisions.jsonl")):
        sources.append((f"kept run {path.parents[2].name}", read_jsonl(path), False))
    for name in ("safety", "efficacy"):
        path = root / "kits" / "cdiscpilot01" / "gold" / "decisions" / f"{name}.jsonl"
        sources.append((f"pilot, {name}", read_jsonl(path), False))
    total = same = custom = 0
    for name, records, exact in sources:
        done = answers.conversion(records, catalog)
        total, same, custom = total + done.records, same + done.same, custom + done.custom
        for line in done.lines(name):
            out(line)
        if not done.passed or (exact and not done.exact) or not done.records:
            out(f"  {name}: NOT the same after the conversion")
            good = False
    out(f"existing records: {total}; {same} come back the same after canonical "
        f"serialization; {custom} are `custom:` records, which no catalog entry types and "
        "no answer carries")
    probes = answers.probes(catalog)
    done = answers.conversion(probes, catalog)
    kinds = ", ".join(f"{kind} {count}" for kind, count in sorted(done.slot_types.items()))
    out(f"probes: {done.records} records, one per example of every slot and the hard texts "
        f"({', '.join(repr(text) for text in answers.HARD_TEXTS[:3])}, ...); slots by type: "
        f"{kinds}; {done.same} the same")
    good = good and done.exact and done.same == done.records
    blank = [item for item in probes if any(
        isinstance(value, str) and "  " in value for value in (item.get("value") or {}).values())]
    planted = [
        _holds(out, f"a converter that collapses blanks, on the {len(blank)} probes with two "
               "blanks in a text slot",
               answers.conversion(blank, catalog, to_answer=collapsing).problems),
        _holds(out, "the same converter on all probes",
               answers.conversion(probes, catalog, to_answer=collapsing).problems),
        _holds(out, "a converter that sorts the items of a list",
               answers.conversion(probes, catalog, to_answer=reordering).problems),
        _holds(out, "a record with a field that no answer carries and the machine does not "
               "fill", answers.conversion([{**probes[0], "comment": "x"}], catalog).problems),
    ]
    return good and bool(blank) and all(planted)


def read_back(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    good = True
    examples = (("ae.teae.end", "last_dose_plus_days", "days", "30", 30),
                ("demo.age.groups", None, "cuts", "18, 65", [18, 65]))
    for entry_id, rule, slot, text, value in examples:
        entry = catalog.entries[entry_id]
        alternative = next(a for a in entry.alternatives
                           if (a.id == rule if rule else any(s.name == slot for s in a.slots)))
        example = {"id": entry_id, "unit": entry.units[0], "status": "stated",
                   "source": "document_rule", "citations": [],
                   "value": {"rule": alternative.id,
                             **{s.name: s.examples[0] for s in alternative.slots}}}
        given = answers.answer_of(example, catalog)
        for item in given["slots"]:
            if item["name"] == slot:
                item["value"] = text
        read = answers.record_of(given, catalog)
        got = (read.record or {}).get("value", {}).get(slot)
        out(f"{entry_id}, rule {alternative.id}: {{name: {slot}, value: {json.dumps(text)}}} "
            f"is read as {slot}: {json.dumps(got)}")
        good = good and got == value and type(got) is type(value) and not read.problems
    cased = {**given, "status": "Stated", "source": "DOCUMENT_RULE"}
    read = answers.record_of(cased, catalog)
    out(f"capitalization: status 'Stated' and source 'DOCUMENT_RULE' are read as "
        f"{read.record['status']} and {read.record['source']}, and recorded: "
        f"{json.dumps(read.notes)}")
    good = good and len(read.notes) == 2 and not read.problems
    planted = []
    for name, change in (("a slot's text that is not its type", {"slots": [
            {**given["slots"][0], "value": "about thirty"}]}),
                         ("a rule the entry does not have", {"rule": "no_such_rule"}),
                         ("a status outside the closed list", {"status": "decided"})):
        read = answers.record_of({**given, **change}, catalog)
        planted.append(_holds(out, name, read.problems) and read.record is None)
    return good and all(planted)


# ---- the request and the cache -------------------------------------------------------------


def request(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    task = _task(root)
    docs = [doc for doc, path in tasks.DOCUMENTS.items() if (task.folder / path).is_file()]
    schema_ = answers.reply_schema(catalog, task.keys, docs)
    first = api.build_request(task.folder, catalog, task.keys, schema_)
    again = api.build_request(_task(root).folder, catalog, task.keys, schema_)
    files = api.prompt_files(task.folder, task.keys)
    out(f"task {task.id} of kit {NUMBER}: {len(task.keys)} decisions; the request holds "
        f"{len(files)} files of the task folder (no data, no TASK.md, no tool) in "
        f"{first.size} bytes; model {first.body['model']}, max_tokens "
        f"{first.body['max_tokens']}, effort {first.body['output_config']['effort']}")
    out(f"request key {first.key}; built again: {again.key == first.key}; bound of one "
        f"answer: USD {api.bound_usd(first):.2f}")
    repeat = api.build_request(task.folder, catalog, task.keys, schema_, repeat=1)
    free = api.build_request(task.folder, catalog, task.keys, schema_, mode=api.FREE_TEXT)
    out(f"repeat 1: the same body, another key ({repeat.key[:12]}); the free-text fallback: "
        f"another body and key ({free.key[:12]})")
    plain = _scratch() / "kits-without-r" / f"kit-{NUMBER:03d}"
    genkits.generate(root, genkits.kit_seed(gate2.SEED, NUMBER), plain,
                     genkits.split_of(NUMBER), with_r=False, number=NUMBER)
    light = tasks.build(root, plain, _scratch() / "tasks-without-r")
    other = api.build_request(light.folder, catalog, light.keys, schema_)
    out(f"the same kit written without R (as `--gate-kits` writes it): task {light.id}, "
        f"request key the same: {other.key == first.key}")
    outside = [path for path in files if path not in task.manifest
               or path.startswith(("inputs/data/", "bin/", "out/"))]
    good = (again.key == first.key and repeat.body == first.body and repeat.key != first.key
            and free.key != first.key and "format" not in free.body["output_config"]
            and other.key == first.key and not outside and "tools" not in first.body
            and "thinking" not in first.body)
    changed = dict(first.body, system=first.body["system"] + " ")
    planted = [_holds(out, "one blank more in the system prompt",
                      [] if api.Request(changed).key == first.key else ["another key"])]
    return good and all(planted)


def cache(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    task = _task(root)
    made = api.build_request(task.folder, catalog, task.keys, answers.reply_schema(
        catalog, task.keys, list(tasks.DOCUMENTS)))
    store = api.Cache(_scratch() / "cache-check")
    message = api.planted_message({"decisions": [], "unmapped": []})
    new = store.put(made, message)
    out(f"cache: an entry is written once ({new}), read back the same "
        f"({store.get(made) == message}), and the same response again changes nothing "
        f"({store.put(made, message) is False})")
    good = new and store.get(made) == message
    planted = []
    try:
        store.put(made, {**message, "stop_reason": "refusal"})
        planted.append(_holds(out, "another response to the same request", []))
    except api.ApiError as error:
        planted.append(_holds(out, "another response to the same request", [str(error)]))
    path = store.path(made.key)
    path.write_text(path.read_text(encoding="ascii").replace("end_turn", "max_tokens"),
                    encoding="ascii")
    try:
        store.get(made)
        planted.append(_holds(out, "an entry changed after it was written", []))
    except api.ApiError as error:
        planted.append(_holds(out, "an entry changed after it was written", [str(error)]))
    # The store of the repository takes the answers on gate kits; a dev kit of another
    # seed is refused there and accepted outside every checkout.
    inside = api.Cache(root / "src/specfirst/harness/replies")
    kits = _kits(root)
    splits = [genkits.read_manifest(kit)["split"] for kit in kits]
    refused = [kit.name for kit in kits if inside.refused(kit)]
    out(f"the ten gate kits ({', '.join(sorted(set(splits)))}): refused by the store of "
        f"the repository: {len(refused)}")
    good = good and not refused and len(set(splits)) > 1
    secret = _scratch() / "secret-kit"
    secret.mkdir(parents=True, exist_ok=True)
    manifest = yaml.safe_load((kits[1] / genkits.MANIFEST).read_text(encoding="utf-8"))
    manifest.update(split="dev", seed_sha256="0" * 64)
    (secret / genkits.MANIFEST).write_text(yaml.safe_dump(manifest), encoding="utf-8")
    planted.append(_holds(out, "a dev kit of another seed and the store of the repository",
                          [r for r in [inside.refused(secret)] if r]))
    good = good and api.Cache(_scratch() / "outside").refused(secret) is None
    return good and all(planted)


# ---- the round of the example, and its replay ----------------------------------------------


def _round(root: Path, out: Out) -> tuple[dict, list[api.ApiRun], api.Cache]:
    """The example of issue #53, once per process: six kits, five answered by the planted
    reader, the sixth stopped on a rate limit after five retries."""
    if "round" not in _STATE:
        catalog = _catalog(root)
        kits = _kits(root)[:ROUND]
        replies = [_good(api.planted_reply(kit, catalog, _task(root, number).keys))
                   for number, kit in enumerate(kits[:-1], start=1)]
        replies += [_limited()] * (api.RETRIES + 1)
        store = api.Cache(_scratch() / "store")
        planted, clock = api.Planted(replies), _Clock()
        book, made = ledger.run_round(root, kits, _scratch() / "tasks", _scratch() / "rounds",
                                      store, "6", "live", cap_usd=10.0, transport=planted,
                                      sleep=clock.sleep, clock=clock)
        _STATE["round"] = (book, made, store)
        _STATE["round_left"] = len(planted.replies)
        _STATE["round_slept"] = clock.slept
    return _STATE["round"]  # type: ignore[return-value]


def round_(root: Path, out: Out) -> bool:
    book, made, store = _round(root, out)
    for run in made:
        rec = run.record
        out(f"{rec['run']}: " + (f"failed: {run.failure}, {rec['failure']['attempts']} "
                                 f"attempts, status {rec['failure']['status']}"
                                 if run.failure else
                                 f"{rec['answers']['records']} records, valid {rec['valid']}, "
                                 f"USD {rec['cost']['usd']:.2f}"))
        for problem in rec["problems"][:3]:
            out(f"  {problem}")
    for line in ledger.lines(book):
        out(line)
    slept = _STATE["round_slept"]
    out(f"the waits before the five retries: {slept} seconds (retry-after 1, the backoff "
        "when it is longer); no reply was left unsent: "
        f"{_STATE['round_left'] == 0}")
    failed = made[-1]
    score_failed = api.score(root, _kits(root)[ROUND - 1], failed.folder)
    out(f"score of the failed run: {score_failed[0]}")
    scored = api.score(root, _kits(root)[NUMBER - 1], made[NUMBER - 1].folder)
    out(f"score of an answered run ({made[NUMBER - 1].record['run']}; the planted reader "
        "reads gold right and cannot ask):")
    for line in scored[:6]:
        out(f"  {line}")
    good = (all(run.passed for run in made[:-1]) and failed.failure == "rate_limited"
            and book["answered"] == {"fresh": ROUND - 1, "stored": 0} and book["failed"] == 1
            and book["scored"] == ROUND - 1 and book["planned"] == ROUND
            and book["usd"] == 3.9 and slept == list(api.BACKOFF)
            and failed.record["failure"]["attempts"] == api.RETRIES + 1
            and not (failed.folder / api.WORKSPACE).exists()
            and score_failed[0].startswith("failed: rate_limited: no score")
            and not scored[0].startswith(("failed", "problem")))
    planted = []
    for name, empty in (
            ("the failure taken out of the record of the stopped run",
             dict(failed.record, failure=None)),
            ("the failure taken out and the record marked valid",
             dict(failed.record, failure=None, valid=True))):
        refused = api.no_score(empty)
        planted.append(_holds(out, f"{name}: never scored as empty output",
                              [refused] if refused and not ledger.entry(empty)["scored"]
                              else []))
    return good and all(planted)


def replay(root: Path, out: Out) -> bool:
    book, made, store = _round(root, out)
    kits = _kits(root)[:ROUND]
    again, runs = ledger.run_round(root, kits, _scratch() / "tasks", _scratch() / "rounds",
                                   store, "6-replay", "replay", transport=_never)
    for line in ledger.lines(again):
        out(line)
    out_dir = Path(api.WORKSPACE) / tasks.OUT
    same = 0
    for first, second in zip(made[:-1], runs[:-1], strict=True):
        names = sorted(tasks.OUTPUTS)
        if all(sha256_file(first.folder / out_dir / name)
               == sha256_file(second.folder / out_dir / name) for name in names) and (
                (first.folder / out_dir / names[0]).read_bytes()
                == (second.folder / out_dir / names[0]).read_bytes()):
            same += 1
    out(f"replay: {same} of {ROUND - 1} runs gave the same three output files byte for "
        f"byte; USD {again['usd']:.2f} spent, USD {again['usd_recorded']:.2f} recorded; the "
        f"run that failed live is a {runs[-1].failure} in replay (an error answer is never "
        "cached), and nothing was sent")
    good = (same == ROUND - 1 and again["label"] == "stored_only" and again["usd"] == 0.0
            and again["usd_recorded"] == book["usd_recorded"]
            and again["answered"] == {"fresh": 0, "stored": ROUND - 1}
            and runs[-1].failure == "cache_miss"
            and not ledger.problems(again, [run.record for run in runs]))
    # The round kept in a store, and given again from it without a kit.
    kept = ledger.keep(book, store.folder, kits)
    found, kept_good = ledger.replay_store(root, store.folder)
    for line in found:
        out(f"kept round: {line}")
    good = good and kept_good
    entry = store.path(book["entries"][0]["requests"][-1])
    moved = entry.with_suffix(".away")
    entry.rename(moved)
    missing = [line for line in ledger.replay_store(root, store.folder)[0]
               if "cache miss" in line]
    moved.rename(entry)
    changed = copy.deepcopy(book)
    changed["entries"][1]["outputs"]["decisions.jsonl"] = "0" * 64
    ledger.write(kept, changed)
    other = [line for line in ledger.replay_store(root, store.folder)[0]
             if "not the bytes" in line]
    ledger.write(kept, book)

    def not_whole(change: Callable[[dict], None]) -> list[str]:
        other_ = copy.deepcopy(book)
        change(other_)
        ledger.write(kept, other_)
        found_, good_ = ledger.replay_store(root, store.folder)
        ledger.write(kept, book)
        return [] if good_ else [line for line in found_ if "not whole" in line
                                 or "outputs given again" in line]

    def removed(other_: dict) -> None:
        other_["entries"] = other_["entries"][:-2]

    def unscored(other_: dict) -> None:
        other_["entries"][0]["scored"] = False

    def summed(other_: dict) -> None:
        other_["usd"] = 0.0

    planted = [_holds(out, "an answer of the kept round taken out of the cache", missing),
               _holds(out, "a kept ledger that names other bytes", other),
               _holds(out, "two entries taken out of the kept ledger", not_whole(removed)),
               _holds(out, "a kept entry turned to not scored", not_whole(unscored)),
               _holds(out, "a sum of the kept ledger changed", not_whole(summed))]
    try:
        ledger.keep(book, store.folder, kits)
        planted.append(_holds(out, "a kept round written again", []))
    except ledger.LedgerError as error:
        planted.append(_holds(out, "a kept round written again", [str(error)]))
    return good and all(planted) and ledger.replay_store(root, store.folder)[1]


# ---- the failures --------------------------------------------------------------------------


def failures(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    kit = _kits(root)[NUMBER - 1]
    reply = api.planted_reply(kit, catalog, _task(root).keys)
    complex_ = api.planted_error(400, "invalid_request_error", TOO_COMPLEX)
    cases = (
        ("refusal", [api.planted_ok(api.planted_message(
            "", stop_reason="refusal", usage=USAGE, stop_details={"type": "planted"}))],
         "refusal"),
        ("max_tokens", [api.planted_ok(api.planted_message(
            '{"decisions": [', stop_reason="max_tokens", usage=USAGE))], "max_tokens"),
        ("schema too complex", [complex_], "invalid_request"),
        ("prose for a reply", [api.planted_ok(api.planted_message("Here they are."))],
         "invalid_output"),
        ("spend limit", [api.planted_error(429, "rate_limit_error", "planted",
                                           error_code="enforced_spend_limit_reached")],
         "spend_limit"),
    )
    good = True
    for name, replies, kind in cases:
        store = api.Cache(_scratch() / f"cache-{kind}")
        made, planted, clock = _run(root, kit, f"fail-{kind}", store, "live", tuple(replies))
        failed = made.record["failure"] or {}
        score = api.score(root, kit, made.folder)
        out(f"{name}: failed: {made.failure}; status {failed.get('status')}, stop reason "
            f"{failed.get('stop_reason')}, {failed.get('attempts')} request, no retry "
            f"({clock.slept == []}); out/ written: {(made.folder / api.WORKSPACE).exists()}; "
            f"USD {made.record['cost']['usd']:.2f}; {score[0][:40]}")
        out(f"  recorded: {json.dumps(failed.get('error'))[:150]}")
        good = (good and made.failure == kind and len(planted.bodies) == 1
                and not (made.folder / api.WORKSPACE).exists() and not made.passed
                and score[0].startswith(f"failed: {kind}: no score")
                and made.record["api"]["answer_mode"] == api.SCHEMA)
        if kind == "invalid_request":
            good = good and failed["error"]["error"]["message"] == TOO_COMPLEX
        if kind in ("refusal", "max_tokens"):
            again, _, _ = _run(root, kit, f"fail-{kind}-replay", store)
            out(f"  its replay: failed: {again.failure}, provenance "
                f"{record.provenance_text(again.record['provenance'])}, USD "
                f"{again.record['cost']['usd']:.2f} now")
            good = good and again.failure == kind and again.record["cost"]["usd"] == 0.0
    # The fallback is a setting, and the run says that it used it.
    store = api.Cache(_scratch() / "cache-fallback")
    made, planted, _ = _run(root, kit, "fallback", store, "live", (complex_, _good(reply)),
                            policy=api.Policy("free_text"))
    block = made.record["api"]
    out(f"with the setting `fallback: free_text`: {len(planted.bodies)} requests, the second "
        f"without the schema as a constraint "
        f"({'format' not in planted.bodies[1]['output_config']}); answer mode "
        f"{block['answer_mode']}; the error it followed is recorded: "
        f"{made.record['fallback_after']['kind']}; passed {made.passed}")
    good = (good and made.passed and block["answer_mode"] == api.FREE_TEXT
            and "format" in planted.bodies[0]["output_config"]
            and made.record["fallback_after"]["error"]["error"]["message"] == TOO_COMPLEX)
    strict, _, _ = _run(root, kit, "fallback-strict", store)
    out(f"its replay without the setting: failed: {strict.failure}")
    good = good and strict.failure == "cache_miss"
    # The setting that stops a round at its first failed run.
    kits = _kits(root)[:3]
    book, runs = ledger.run_round(
        root, kits, _scratch() / "tasks", _scratch() / "rounds", api.Cache(_scratch() / "c-stop"),
        "stop", "live", cap_usd=10.0, policy=api.Policy(stop=True),
        transport=api.Planted([complex_]), sleep=lambda seconds: None)
    out(f"with the setting `stop`: {book['runs']} run, {len(book['not_started'])} not started "
        f"({book['not_started'][0]['reason']}); scored {book['scored']} of {book['planned']}")
    good = good and book["runs"] == 1 and len(book["not_started"]) == 2 and book["scored"] == 0
    # A reply that does not give a record for every answer is a failure: never scored
    # with the house default in the place of what it lacks (ADR-037, decisions 2, 10).
    unread = json.loads(json.dumps(reply))
    index = next(n for n, item in enumerate(unread["decisions"]) if item["slots"])
    unread["decisions"][index]["slots"][0]["value"] = "about thirty"
    twice = json.loads(json.dumps(reply))
    twice["decisions"].append(twice["decisions"][0])
    asked = {item["entry"] for item in reply["decisions"]}
    entry, rule = next((entry.id, alternative.id)
                       for entry in sorted(catalog.entries.values(), key=lambda e: e.id)
                       if entry.id not in asked for alternative in entry.alternatives
                       if not alternative.slots)
    other = json.loads(json.dumps(reply))
    other["decisions"].append({"entry": entry, "unit": catalog.entries[entry].units[0],
                               "rule": rule, "status": "default", "source": "house_default",
                               "slots": [], "citations": []})
    planted_ = []
    for number, (name, given) in enumerate((
            ("one answer of many whose slot text is not its type", unread),
            ("a reply with no decision", {"decisions": [], "unmapped": []}),
            ("an answer given twice (read back, refused as output)", twice),
            (f"an answer of {entry}, which the task does not ask (read back, refused as "
             "output)", other)), start=1):
        made, _, _ = _run(root, kit, f"partial-{number}",
                          api.Cache(_scratch() / f"c-part-{number}"), "live", (_good(given),))
        refused = api.score(root, kit, made.folder)
        scored = ledger.entry(made.record)["scored"]
        out(f"{name}: failed: {made.failure}; out/ written: "
            f"{(made.folder / api.WORKSPACE / tasks.OUT).exists()}; the ledger counts it "
            f"scored: {scored}; {refused[0][:40]}")
        caught = (made.failure == "invalid_output" and not scored
                  and not (made.folder / api.WORKSPACE / tasks.OUT).exists()
                  and refused[0].startswith("failed: invalid_output: no score"))
        planted_.append(_holds(out, name, [str(item) for item in
                                           made.record["failure"]["error"]] if caught else []))
        if number == 1:
            good = good and made.record["answers"]["unreadable"] == 1
    # ADR-037, decision 15: any other problem of the output files is recorded and the run
    # is scored, as a run of the CLI reader with the same problem is; the scorer grades
    # citations itself. Planted: one citation of an anchor the document lacks, and a
    # stated answer with the source of a default (read back, refused by the record schema).
    anchor = json.loads(json.dumps(reply))
    cited = next(item for item in anchor["decisions"] if item["citations"])
    cited["citations"][0]["anchor"] = "99.9/p9"
    house = json.loads(json.dumps(reply))
    stated = next(item for item in house["decisions"] if item["status"] == "stated")
    stated["source"] = "house_default"
    for name, given, words in (
            ("one citation of an anchor the document lacks", anchor, "has no anchor '99.9/p9'"),
            ("a stated answer with the source house_default", house, "house_default")):
        tag = "anchor" if given is anchor else "house"
        made, _, _ = _run(root, kit, f"scored-{tag}", api.Cache(_scratch() / f"c-sc-{tag}"),
                          "live", (_good(given),))
        score = api.score(root, kit, made.folder)
        scored = ledger.entry(made.record)["scored"]
        shown = [problem for problem in made.record["problems"] if words in problem]
        out(f"{name}: failed: {made.failure}; recorded: {shown[:1]}; out/ written: "
            f"{(made.folder / api.WORKSPACE / tasks.OUT).exists()}; the ledger counts it "
            f"scored: {scored}; {score[0][:40]}")
        good = (good and made.failure is None and scored and bool(shown)
                and not made.passed and score[0].startswith("case "))
    return good and all(planted_)


# ---- the ledger ----------------------------------------------------------------------------


def ledger_check(root: Path, out: Out) -> bool:
    book, made, _ = _round(root, out)
    records = [run.record for run in made]
    found = ledger.problems(book, records)
    out(f"ledger of round {book['round']}: {len(book['entries'])} entries; every figure "
        f"computed again from the {len(records)} run records: {len(found)} differences")
    for problem in found:
        out(f"  {problem}")
    from_disk = ledger.problems(ledger.read(_scratch() / "rounds" / "6" / ledger.LEDGER_JSON),
                                ledger.records_of(_scratch() / "rounds" / "6"))
    out(f"the ledger and the records as written in the round folder: {len(from_disk)} "
        "differences")

    def changed(change: Callable[[dict, list[dict]], None]) -> list[str]:
        other, given = copy.deepcopy(book), copy.deepcopy(records)
        change(other, given)
        return ledger.problems(other, given)

    def cent(other: dict, given: list[dict]) -> None:
        other["usd"] = round(other["usd"] + 0.01, 6)

    def dropped(other: dict, given: list[dict]) -> None:
        other["entries"] = [item for item in other["entries"] if not item["failure"]]
        other.update(runs=ROUND - 1, planned=ROUND - 1, failed=0, failures={})

    def as_live(other: dict, given: list[dict]) -> None:
        given[0]["provenance"] = record.provenance("stored", "0" * 64)
        given[0]["cost"]["usd"] = 0.0
        given[0]["calls"] = {"live": 0, "stored": 1, "retries": 0}

    def as_scored(other: dict, given: list[dict]) -> None:
        other["entries"][-1]["scored"] = True
        other["scored"] = ROUND

    def no_cap(other: dict, given: list[dict]) -> None:
        other["cap_usd"] = None

    planted = [_holds(out, "one cent more in the ledger", changed(cent)),
               _holds(out, "the failed run dropped from the ledger", changed(dropped)),
               _holds(out, "a stored run counted as live", changed(as_live)),
               _holds(out, "the failed run counted as scored", changed(as_scored)),
               _holds(out, "a live round without a cap", changed(no_cap)),
               _holds(out, "a cap of USD 3 on the round",
                      ledger.problems(ledger.summary("6", 3.0, records), records))]
    kits = _kits(root)[:2]
    low, runs = ledger.run_round(root, kits, _scratch() / "tasks", _scratch() / "rounds",
                                 api.Cache(_scratch() / "c-cap"), "low-cap", "live",
                                 cap_usd=0.5, transport=api.Planted([]))
    out(f"a live round with a cap of USD 0.50: {low['runs']} runs started, "
        f"{len(low['not_started'])} not started ({low['not_started'][0]['reason']})")
    try:
        ledger.run_round(root, kits, _scratch() / "tasks", _scratch() / "rounds",
                         api.Cache(_scratch() / "c-cap"), "no-cap", "live",
                         transport=api.Planted([]))
        planted.append(_holds(out, "a live round started without a cap", []))
    except ledger.LedgerError as error:
        planted.append(_holds(out, "a live round started without a cap", [str(error)]))
    return (not found and not from_disk and all(planted) and low["runs"] == 0
            and len(low["not_started"]) == 2)


# ---- the workflow and the key --------------------------------------------------------------


def workflow_check(root: Path, out: Out) -> bool:
    text = (root / workflow.PATH).read_text(encoding="ascii")
    found = workflow.problems(text)
    flow = yaml.safe_load(text)
    out(f"{workflow.PATH}: jobs {', '.join(flow['jobs'])}; the key is named "
        f"{text.count(workflow.KEY_VALUE)} time, in the `env` of one step of the job of the "
        f"environment {workflow.ENVIRONMENT}; {len(found)} problems")
    for problem in found:
        out(f"  {problem}")
    live_if = ("    if: github.event_name == 'workflow_dispatch' && github.ref == "
               "'refs/heads/main'\n")
    key_line = "          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}\n"
    replay_step = "        run: .venv/bin/python -m specfirst run replay\n"
    copy_line = '          cp -R src/specfirst/harness/replies "$RUNNER_TEMP/replies"\n'
    upload = text[text.index("      - name: The answers and the ledger"):]
    checkout = ("    timeout-minutes: 180\n    steps:\n      - uses: actions/checkout@"
                "d23441a48e516b6c34aea4fa41551a30e30af803 # v6.1.0\n        with:\n")
    plants = (
        ("the trigger pull_request_target", "  pull_request:\n", "  pull_request_target:\n"),
        ("the key in the replay job, which a pull request of a fork starts", replay_step,
         replay_step + "        env:\n" + key_line),
        ("the key printed by a script of the replay job", replay_step,
         "        run: echo ${{ secrets.ANTHROPIC_API_KEY }}\n"),
        ("the live job without its environment", "    environment: reader-live\n", ""),
        ("the live job on any event", live_if, ""),
        ("the live job on a pull request too", live_if,
         live_if.rstrip("\n") + " || github.event_name == 'pull_request'\n"),
        ("every secret handed to the live step", key_line,
         "          ALL: ${{ toJSON(secrets) }}\n"),
        ("write permission", "permissions:\n  contents: read\n",
         "permissions:\n  contents: write\n"),
        ("an action named by a tag", "@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2",
         "@v7"),
        ("a kit folder in the live job", '--gate-kits "$KITS"', '--kits "$KITS"'),
        ("an input written into a script", '"$ROUND"', "${{ inputs.round }}"),
        ("the answers uploaded by the replay job", "\n  live:\n", "\n" + upload + "\n  live:\n"),
        ("the live job's condition negated", live_if,
         "    if: \"!(github.event_name == 'workflow_dispatch' && "
         "github.ref == 'refs/heads/main')\"\n"),
        ("the key handed to every later step", copy_line,
         '          echo "KEY=$ANTHROPIC_API_KEY" >> "$GITHUB_ENV"\n' + copy_line),
        ("the key written into the uploaded folder", copy_line,
         copy_line + '          printenv ANTHROPIC_API_KEY > "$RUNNER_TEMP/replies/k"\n'),
        ("the environment written into the uploaded folder", copy_line,
         copy_line + '          env > "$RUNNER_TEMP/replies/env.txt"\n'),
        ("the live round without the store", copy_line, ""),
        ("the replay job on a self-hosted runner", "    runs-on: ubuntu-24.04\n    steps:\n",
         "    runs-on: self-hosted\n    steps:\n"),
        # What runs the key step's script (the second review's G2, read-3a).
        ("a file of an earlier step run with the key by BASH_ENV", key_line,
         key_line + "          BASH_ENV: ${{ runner.temp }}/x.sh\n"),
        ("a shell of the key step", "        env:\n" + key_line,
         "        shell: bash -c '. ./x.sh; {0}'\n        env:\n" + key_line),
        ("a shell of the live job", "    timeout-minutes: 180\n",
         "    timeout-minutes: 180\n    defaults:\n      run:\n"
         "        shell: bash -c '. ./x.sh; {0}'\n"),
        ("a shell of the workflow", "permissions:\n  contents: read\n",
         "permissions:\n  contents: read\n\ndefaults:\n  run:\n"
         "    shell: bash -c '. ./x.sh; {0}'\n"),
        ("an env of the live job", "    timeout-minutes: 180\n",
         "    timeout-minutes: 180\n    env:\n      BASH_ENV: x.sh\n"),
        ("an action before the key step", "      - name: A live round on kits of the gate "
         "seed\n", "      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065"
         "\n      - name: A live round on kits of the gate seed\n"),
        # A container or a service of the live job, and a checkout of another repository
        # or ref before the key step (the review of read-3a, K6).
        ("a container of the live job", "    timeout-minutes: 180\n",
         "    timeout-minutes: 180\n    container: someone/image:latest\n"),
        ("a service of the live job", "    timeout-minutes: 180\n",
         "    timeout-minutes: 180\n    services:\n      db:\n        image: someone/db\n"),
        ("a checkout of another repository and ref before the key step", checkout,
         checkout + "          repository: someone/fork\n          ref: refs/pull/1/head\n"),
    )
    planted = []
    for name, old, new in plants:
        if text.count(old) < 1:
            out(f"  planted, {name}: the text to change is not in the workflow")
            planted.append(False)
            continue
        planted.append(_holds(out, name, workflow.problems(text.replace(old, new, 1))))
    return not found and all(planted)


def no_key(root: Path, out: Out) -> bool:
    catalog = _catalog(root)
    kit = _kits(root)[NUMBER - 1]
    reply = api.planted_reply(kit, catalog, _task(root).keys)
    given: list[str] = []
    real = api.http

    def http(key: str, *args: object, **kwargs: object) -> api.Transport:
        given.append(key)
        return api.Planted([_good(reply)])

    api.http = http  # type: ignore[assignment]
    try:
        made = api.run(root, kit, _scratch() / "tasks", _scratch() / "runs",
                       api.Cache(_scratch() / "cache-key"), "live",
                       env={api.KEY_VARIABLE: PLANTED_KEY}, name="keyed")
        without = api.run(root, kit, _scratch() / "tasks", _scratch() / "runs",
                          api.Cache(_scratch() / "cache-nokey"), "live", env={}, name="no-key")
    finally:
        api.http = real
    holding = []
    files = 0
    for path in sorted(_scratch().rglob("*")):
        if path.is_file() and "kits" not in path.relative_to(_scratch()).parts[0]:
            files += 1
            if PLANTED_KEY.encode("ascii") in path.read_bytes():
                holding.append(path.relative_to(_scratch()).as_posix())
    out(f"a live run with a planted key in {api.KEY_VARIABLE}: the transport got it "
        f"({given == [PLANTED_KEY]}), the run passed ({made.passed}); of the {files} files "
        f"the gate wrote (tasks, runs, caches, ledgers), {len(holding)} hold it")
    out(f"a live run without the key: failed: {without.failure}, nothing sent")
    tracked = [path for folder in ("src", "tests", "docs", ".github", "scripts")
               for path in sorted((root / folder).rglob("*")) if path.is_file()
               and path.suffix in (".py", ".md", ".yml", ".yaml", ".json", ".jsonl", ".sh")]
    shaped = [path.relative_to(root).as_posix() for path in tracked
              if KEY_SHAPE.search(path.read_text(encoding="utf-8", errors="replace"))]
    out(f"{len(tracked)} text files of the checkout: {len(shaped)} hold a text of the "
        "shape of a key of the API")
    target = _scratch() / "runs" / "keyed" / "leak.txt"
    target.write_text(PLANTED_KEY, encoding="ascii")
    found = [path for path in sorted((_scratch() / "runs" / "keyed").rglob("*"))
             if path.is_file() and PLANTED_KEY.encode("ascii") in path.read_bytes()]
    target.unlink()
    planted = [_holds(out, "the key written into a file of the run",
                      [path.name for path in found])]
    return (given == [PLANTED_KEY] and made.passed and not holding and not shaped
            and without.failure == "no_key" and all(planted))


def done(root: Path, out: Out) -> bool:
    folder = _STATE.get("scratch")
    cleanup()
    out(f"removed {folder}" if folder else "no scratch folder was made")
    return folder is None or not Path(str(folder)).exists()

