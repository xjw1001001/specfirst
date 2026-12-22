"""The checks of `specfirst gate read-3a`: fresh runs, their provenance and their spread;
the API reader in run.json (issue #40; docs/decisions/ADR-038.md).

No check calls a model (rule R4, and no key exists): every answer is planted. The
kits are kits 4 and 5 of the seed of the gate gen-2a, written without the R engine
into a folder outside every checkout (what a reader gets of a kit is the same).

    record 2     an API run's run.json is record version 2 and pairs; `run score`
                 reads it and names its provenance on its first and last line
    asks         an `asked` answer is logged as an ask, and the scorer reads it
    failures     a canary in the answer, a task built from what it may not open, a
                 task folder that holds what a reader may not get: failures, nothing
                 sent where nothing may be, never scored
    provenance   fresh, stored with the request key, replayed with the kept run's
                 name, none for arm S, unknown for a record without the field
    repeats      a round of two kits under two conditions, three fresh repeats each,
                 repeat by repeat: the spread, the decisions that change, provenance
                 on every line; its replay counts no run as fresh; the issue's example
    budget       ADR-016's rule for every repeat: a cap that stops a round leaves
                 whole repeats; `run arm --cap` charges the runs of arm R a model
                 answered, fresh or of unknown provenance, and no stored, kept or
                 stub's run
    workflow     reader.yml hands the conditions and the repeats to the round
    read back, cap, unpriced, plants
                 the findings K11 to K14 of the review (ADR-038, "Amendment of
                 read-3a", 2026-12-11), and K17 to K22 in read back, cap and
                 unpriced (its second amendment): below

Each check first shows that it fails on what it is for (rule R5).
"""

from __future__ import annotations

import contextlib
import copy
import json
import re
import shutil
import sys
import tempfile
from collections.abc import Callable, Iterator
from pathlib import Path
from unittest import mock

from specfirst.compile import catalog as catalogs
from specfirst.gen import gate2, splits
from specfirst.gen import kits as genkits
from specfirst.harness import (
    adapter,
    answers,
    api,
    binding,
    canary,
    gate,
    ledger,
    oracle,
    outputs,
    record,
    repeats,
    runs,
    trace,
    workflow,
)
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.score import report

Out = Callable[[str], None]
NUMBERS = (4, 5)  # kit 4 is the train kit of read-2a
USAGE = {"input_tokens": 45000, "output_tokens": 30000, "cache_creation_input_tokens": 0,
         "cache_read_input_tokens": 0}  # USD 0.78 a run
CONDITIONS = ("notes", "catalog")
REPEATS = 3
_STATE: dict[str, object] = {}


def _scratch() -> Path:
    if "scratch" not in _STATE:
        _STATE["scratch"] = Path(tempfile.mkdtemp(prefix="specfirst-read3a-"))
    return _STATE["scratch"]  # type: ignore[return-value]


def _kits(root: Path) -> list[Path]:
    if "kits" not in _STATE:
        found = []
        for number in NUMBERS:
            out = _scratch() / "kits" / f"kit-{number:03d}"
            genkits.generate(root, genkits.kit_seed(gate2.SEED, number), out,
                             genkits.split_of(number), with_r=False, number=number)
            found.append(out)
        _STATE["kits"] = found
    return _STATE["kits"]  # type: ignore[return-value]


def _catalog(root: Path):
    if "catalog" not in _STATE:
        _STATE["catalog"] = catalogs.load(catalogs.default_dir(root))
    return _STATE["catalog"]


def _reply(root: Path, kit: Path, condition: str = "notes") -> dict:
    """What the planted reader answers on a kit: gold, read right; it cannot ask."""
    task = tasks.build(root, kit, _scratch() / "tasks", "C", condition)
    return api.planted_reply(kit, _catalog(root), task.keys)


def _good(reply: dict) -> api.Reply:
    return api.planted_ok(api.planted_message(reply, usage=USAGE))


def _holds(out: Out, name: str, problems: list[str]) -> bool:
    """A planted defect counts when the check finds it."""
    out(f"  planted, {name}: " + (f"found ({problems[0]})" if problems else "NOT FOUND"))
    return bool(problems)


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def sleep(self, seconds: float) -> None:
        self.now += seconds

    def __call__(self) -> float:
        return self.now


def _never(body: dict, timeout: float | None = None) -> api.Reply:
    raise AssertionError("the transport was called")


def _run(root: Path, kit: Path, name: str, cache: api.Cache, mode: str = "replay",
         replies: tuple = ()) -> tuple[api.ApiRun, api.Planted]:
    planted, clock = api.Planted(replies), _Clock()
    made = api.run(root, kit, _scratch() / "tasks", _scratch() / "runs", cache, mode,
                   transport=planted if mode == "live" else _never, name=name,
                   sleep=clock.sleep, clock=clock)
    return made, planted


def _unnamed(said: list[str]) -> list[str]:
    """Why the lines of a score do not name its provenance on the first and last line."""
    return [f"{where} line names no provenance: {said[index][:80]}"
            for where, index in (("the first", 0), ("the last", -1))
            if not said or ", provenance " not in said[index]]


def cleanup() -> None:
    if "scratch" in _STATE:
        shutil.rmtree(_STATE["scratch"], ignore_errors=True)  # type: ignore[arg-type]
    _STATE.clear()


# ---- record version 2 ----------------------------------------------------------------------


def _fresh(root: Path) -> tuple[api.ApiRun, api.Cache]:
    if "fresh" not in _STATE:
        cache = api.Cache(_scratch() / "cache-fresh")
        made, _ = _run(root, _kits(root)[0], "fresh", cache, "live",
                       (_good(_reply(root, _kits(root)[0])),))
        _STATE["fresh"] = (made, cache)
    return _STATE["fresh"]  # type: ignore[return-value]


def record_2(root: Path, out: Out) -> bool:
    made, _ = _fresh(root)
    rec = made.record
    out(f"{rec['run']}: record {rec['record']}, reader {rec['reader']['adapter']}, "
        f"{len(rec['units'])} unit hashes, inputs {rec['inputs']['selection']}, trace "
        f"problems {len(rec['inputs']['trace']['problems'])}, {rec['canary']['count']} "
        f"canaries, {len(rec['canary']['hits'])} hits, passed {made.passed}")
    pairs = [problem for unit in rec["units"] for problem in unit_hashes.pairing(rec, rec, unit)]
    said = runs.score(root, _kits(root)[0], made.folder)
    out(f"  run score: {said[0]}")
    out(f"  run score: {said[-1]}")
    good = (made.passed and rec["record"] == record.RECORD == 2
            and sorted(rec["units"]) == sorted(rec["task"]["units"])
            and bool(rec[unit_hashes.CORE]) and bool(rec[unit_hashes.MACHINE])
            and rec["inputs"]["trace"]["problems"] == [] and rec["canary"]["hits"] == []
            and rec["task_problems"] == [] and not pairs
            and not (made.folder / "api.json").exists()
            and said[0].startswith("case ") and not _unnamed(said)
            and api.score(root, _kits(root)[0], made.folder) == said)
    bare = {key: value for key, value in rec.items() if key != "units"}
    kit, machine, _ = runs.machine_for(root, _kits(root)[0])
    unnamed = report.lines(runs.result_of(made.folder, rec, kit, machine))
    planted = [_holds(out, "the record without its unit hashes",
                      unit_hashes.pairing(bare, rec, rec["task"]["units"][0])),
               _holds(out, "a score printed without its provenance", _unnamed(unnamed))]
    return good and all(planted)


def asks(root: Path, out: Out) -> bool:
    kit = _kits(root)[0]
    changed = json.loads(json.dumps(_reply(root, kit)))
    # Gold may mark decisions `asked`: the reply asks them too, and the planted one.
    gold_asked = [(item["entry"], item["unit"]) for item in changed["decisions"]
                  if item.get("status") == "asked"]
    item = next(item for item in changed["decisions"] if item.get("status") != "asked")
    item.update(rule="", status="asked", source="none", slots=[], citations=[])
    wanted = sorted([*gold_asked, (item["entry"], item["unit"])])
    made, _ = _run(root, kit, "asked", api.Cache(_scratch() / "cache-asked"), "live",
                   (_good(changed),))
    kit_read, machine, _ = runs.machine_for(root, kit)

    def given(folder: Path) -> list[str]:
        reading = runs.reading_of(folder, made.record, kit_read, machine)
        return ([] if reading.asks.given == len(wanted) else
                [f"the scorer read {reading.asks.given} asks, the reply asked "
                 f"{len(wanted)}"])

    found = given(made.folder)
    out(f"{made.record['run']}: failure {made.failure}, asks logged "
        f"{[(ask['decision'], ask['unit']) for ask in made.record['asks']]}, "
        f"out/questions.jsonl {made.record['outputs']['questions.jsonl']['lines']} line; "
        + ("the scorer read the ask" if not found else found[0]))
    plant = _scratch() / "asked-without-log"
    shutil.copytree(made.folder, plant)
    (plant / oracle.ASKS).unlink()
    logged = sorted((ask["decision"], ask["unit"]) for ask in made.record["asks"])
    good = made.failure is None and not found and logged == wanted
    return good and _holds(out, "the ask's log removed", given(plant))


def failures(root: Path, out: Out) -> bool:
    kit = _kits(root)[0]
    reply = _reply(root, kit)
    leaked = json.loads(json.dumps(reply))
    cited = next(item for item in leaked["decisions"] if item["citations"])
    leaked["unmapped"] = [{"doc": cited["citations"][0]["doc"], "anchor": "1/p1",
                           "quote": "planted", "note": canary.PREFIX + "0" * 32}]
    made, _ = _run(root, kit, "canary", api.Cache(_scratch() / "cache-canary"), "live",
                   (_good(leaked),))
    out(f"a canary in an unmapped note: failure {made.failure}, "
        f"{len(made.record['canary']['hits'])} hits, scored "
        f"{ledger.entry(made.record)['scored']}")
    planted = [_holds(out, "a canary of the kit in the answer",
                      made.record["canary"]["hits"] if made.failure == "canary" else [])]
    good = (not (made.folder / api.WORKSPACE / tasks.OUT).exists()
            and not ledger.entry(made.record)["scored"]
            and api.score(root, kit, made.folder)[0].startswith("failed: canary"))
    real_examine, real_problems = trace.examine, tasks.problems

    def sealed(*args, **kwargs):
        found = real_examine(*args, **kwargs)
        return {**found, "problems": [*found["problems"], "planted: gold/decisions opened"]}

    try:
        trace.examine = sealed
        made, sent = _run(root, kit, "sealed", api.Cache(_scratch() / "cache-sealed"), "live",
                          (_good(reply),))
    finally:
        trace.examine = real_examine
    out(f"a build that opened what it may not: failure {made.failure}, "
        f"{1 - len(sent.replies)} requests sent")
    planted.append(_holds(out, "gold opened while the task was built",
                          made.record["inputs"]["trace"]["problems"]
                          if made.failure == "sealed" and sent.replies else []))
    good = good and not ledger.entry(made.record)["scored"]
    try:
        tasks.problems = lambda *args: ["planted: a file of gold in the task folder"]
        made, sent = _run(root, kit, "folder", api.Cache(_scratch() / "cache-folder"), "live",
                          (_good(reply),))
    finally:
        tasks.problems = real_problems
    out(f"a task folder with a file of gold: failure {made.failure}, "
        f"{1 - len(sent.replies)} requests sent")
    planted.append(_holds(out, "a file of gold in the task folder",
                          made.record["task_problems"]
                          if made.failure == "task_folder" and sent.replies else []))
    good = good and not ledger.entry(made.record)["scored"]
    return good and all(planted)


def provenance(root: Path, out: Out) -> bool:
    made, cache = _fresh(root)
    again, _ = _run(root, _kits(root)[0], "fresh-again", cache)
    kept = sorted(path for path in runs.STORE.iterdir()
                  if (path / runs.RUN_JSON).is_file() and path.name.startswith("R-"))
    arm_s = runs.run(root, _kits(root)[0], "S", _scratch() / "tasks", _scratch() / "runs")
    old = {key: value for key, value in made.record.items() if key != "provenance"}
    found = {"fresh": made.record["provenance"], "stored": again.record["provenance"],
             "replayed": runs.provenance(kept[0]) if kept else None,
             "none": arm_s.record["provenance"], "unknown": record.provenance_of(old)}
    for source, given in found.items():
        out(f"{source}: {record.provenance_text(given) if given else 'no kept run'}")
    good = (found["fresh"] == {"source": "fresh", "id": None}
            and found["stored"] == {"source": "stored", "id": cache.keys()[0]}
            and found["replayed"] == {"source": "replayed", "id": kept[0].name}
            and found["none"]["source"] == "none" and found["unknown"]["source"] == "unknown"
            and again.record["cost"]["usd"] == 0.0
            and again.record["usd_recorded"] == made.record["usd_recorded"])
    said = runs.score(root, _kits(root)[0], again.folder)
    out(f"  run score of the stored run: {said[0]}")
    good = good and said[0].endswith(f"provenance stored {cache.keys()[0][:12]}{record.SINGLE}")
    # Planted: the stored run's record says fresh; the ledger made from the true records
    # finds it, and the spread would count it.
    lied = copy.deepcopy(again.record)
    lied["provenance"] = record.provenance("fresh")
    book = ledger.summary("planted", None, [made.record, again.record])
    return good and _holds(out, "a stored run whose record says fresh",
                           ledger.problems(book, [made.record, lied]))


# ---- repeats --------------------------------------------------------------------------------


def _round(root: Path) -> tuple[dict, list[api.ApiRun]]:
    """Two kits under both conditions, three fresh repeats, repeat by repeat. In the third
    repeat of `notes` on the first kit the planted reader leaves one decision out: the
    house default stands in, and that decision changes between fresh runs."""
    if "round" not in _STATE:
        kits = _kits(root)
        replies = []
        for number in range(REPEATS):
            for condition in CONDITIONS:
                for index, kit in enumerate(kits):
                    reply = _reply(root, kit, condition)
                    if (number, condition, index) == (REPEATS - 1, "notes", 0):
                        reply = {**reply, "decisions": reply["decisions"][1:]}
                    replies.append(_good(reply))
        clock = _Clock()
        _STATE["round"] = ledger.run_round(
            root, kits, _scratch() / "tasks", _scratch() / "rounds",
            api.Cache(_scratch() / "cache-round"), "repeats", "live", cap_usd=50.0,
            transport=api.Planted(replies), sleep=clock.sleep, clock=clock,
            conditions=CONDITIONS, repeats=REPEATS)
    return _STATE["round"]  # type: ignore[return-value]


def repeats_check(root: Path, out: Out) -> bool:
    book, made = _round(root)
    for line in ledger.lines(book)[:2]:
        out(line)
    order = [(item["repeat"], item["condition"], item["kit"]) for item in book["entries"]]
    ids = [genkits.read_manifest(kit)["id"] for kit in _kits(root)]
    whole = order == [(number, condition, kit) for number in range(REPEATS)
                      for condition in CONDITIONS for kit in ids]
    found = repeats.summary(repeats.collect(root, [_scratch() / "rounds" / "repeats"],
                                            _scratch() / "kits"), splits.load(root))
    said = repeats.lines(found)
    for line in said:
        out(line)
    item = found[0] if len(found) == 1 else {}
    changing = item.get("changing", {})
    good = (whole and book["scored"] == len(order) == 12 and len(found) == 1
            and item["counted"] == 12 and item["set"] == sorted(ids)
            and changing.get("notes", {}).get("changed") == 1
            and changing.get("catalog", {}).get("changed") == 0
            and all("provenance fresh 12" in line for line in said))
    # The round again from its cache: every answer stored, no run counted as fresh.
    again, _ = ledger.run_round(root, _kits(root), _scratch() / "tasks", _scratch() / "rounds",
                                api.Cache(_scratch() / "cache-round"), "repeats-replay",
                                transport=_never, conditions=CONDITIONS, repeats=REPEATS)
    stored = repeats.summary(repeats.collect(root, [_scratch() / "rounds" / "repeats-replay"],
                                             _scratch() / "kits"))
    out(f"its replay: {again['answered']}; " + repeats.lines(stored)[0])
    good = good and _holds(out, "the round given again from the cache, counted as fresh",
                           [f"{count} runs not fresh" for reason, count
                            in stored[0]["left_out"].items() if reason == "not fresh: stored"])
    good = good and stored[0]["counted"] == 0 and stored[0]["set"] == []
    # The invented example of issue #40, and the same with ranges apart.
    line = ("R", "C", "api", record.MODEL, '"docs"', "c", "m", "{}", "api-1 schema")

    def draws(first: tuple, second: tuple) -> list[repeats.Draw]:
        return [repeats.Draw(f"{kit}-{name}-r{n}", kit, name, line, "fresh", None,
                             {("total", "", "value"): (right, 22)})
                for name, values in (("A", first), ("B", second))
                for kit in ("k1", "k2", "k3", "k4") for n, right in enumerate(values)]

    example = repeats.summary(draws((20, 21, 19), (21, 21, 22)))[0]
    apart = repeats.summary(draws((18, 19, 19), (21, 21, 22)))[0]
    out("the example of issue #40: " + next(line for line in repeats.lines([example])
                                            if " against " in line).strip())
    out("the same, A at 18, 19, 19: " + next(line for line in repeats.lines([apart])
                                             if " against " in line).strip())
    good = good and example["differences"][0]["shown"] == 0
    return good and _holds(out, "ranges apart, a difference shown",
                           ["B above A"] if apart["differences"][0]["shown"] == -1 else [])


def budget(root: Path, out: Out) -> bool:
    kits = _kits(root)
    look = api.preview(root, kits[0], _scratch() / "tasks", api.Cache(_scratch() / "c-cap"))
    other = api.preview(root, kits[1], _scratch() / "tasks", api.Cache(_scratch() / "c-cap"))
    reserve = max(2 * 0.78, look["bound_usd"] or 0.0, other["bound_usd"] or 0.0,
                  ledger.FLOOR_USD)
    cap = round(3 * 0.78 + reserve + 0.005, 2)  # room for four runs of USD 0.78, not five
    replies = [_good(_reply(root, kit)) for _ in range(REPEATS) for kit in kits]
    clock = _Clock()
    book, made = ledger.run_round(root, kits, _scratch() / "tasks", _scratch() / "rounds",
                                  api.Cache(_scratch() / "c-cap"), "capped", "live",
                                  cap_usd=cap, transport=api.Planted(replies),
                                  sleep=clock.sleep, clock=clock, repeats=REPEATS)
    left = [(item["kit"], item["repeat"]) for item in book["not_started"]]
    ids = [genkits.read_manifest(kit)["id"] for kit in kits]
    out(f"a round of 2 kits x 3 repeats under a cap of USD {cap:.2f}: {book['runs']} runs, "
        f"USD {book['usd']:.2f}; not started: {left}")
    good = book["runs"] == 4 and left == [(ids[0], 2), (ids[1], 2)]
    # The CLI reader: the runs of arm R in a folder of runs that a model answered, fresh or
    # of unknown provenance (made before read-3a); not a stored, a kept or a stub's run
    # (the review of read-3a, K4).
    folder = _scratch() / "cli-runs"
    for name, source, usd, adapter_name in (
            ("R-a", "fresh", 0.8, "claude-code"), ("R-b", "fresh", 0.9, "api"),
            ("R-c", "stored", 5.0, "api"), ("R-d", None, 0.4, "claude-code"),
            ("R-e", "fresh", 5.0, "stub"), ("R-f", "fresh", 5.0, "claude-code")):
        (folder / name).mkdir(parents=True)
        given = {"arm": "R", "cost": {"usd": usd}, "reader": {"adapter": adapter_name}}
        if source is not None:
            given["provenance"] = record.provenance(source)
        (folder / name / runs.RUN_JSON).write_text(json.dumps(given), encoding="ascii")
    (folder / "R-f" / binding.BINDING).write_text("{}", encoding="ascii")  # a kept run
    spent, dearest, count = runs.spent(folder)
    out(f"run arm --cap: {count} charged runs of arm R, USD {spent:.2f} spent, dearest "
        f"{dearest:.2f}; a cap of USD 3.90: {runs.cap_problem(3.9, spent, dearest) or 'starts'}")
    good = good and (spent, dearest, count) == (2.1, 0.9, 3)
    good = good and runs.cap_problem(3.9, spent, dearest) is None
    refused = runs.cap_problem(3.8, spent, dearest)
    return good and _holds(out, "a cap of USD 3.80", [refused] if refused else [])


def workflow_check(root: Path, out: Out) -> bool:
    text = (root / workflow.PATH).read_text(encoding="utf-8")
    found = workflow.check(root)
    out(f"{workflow.PATH}: " + ("; ".join(found) if found else "its rules hold"))
    named = all(word in text for word in ("conditions:", "repeats:", "CONDITIONS: ${{ inputs."
                                          "conditions }}", '--repeats "$REPEATS"'))
    planted = [
        _holds(out, "the key step without REPEATS", workflow.problems(
            text.replace("          REPEATS: ${{ inputs.repeats }}\n", ""))),
        _holds(out, "the round without its repeats", workflow.problems(
            text.replace(' --repeats "$REPEATS"', ""))),
    ]
    return not found and named and all(planted)


# ---- the amendment of K11 to K14 (ADR-038, "Amendment of read-3a", 2026-12-11) -------------
#
#     read back    a CLI run whose out/decisions.jsonl is cut short or missing: counted when
#                  the run is made, and no score (`not_read_back`); the whole file scored
#     cap          a run of a model stopped before its record: charged at its budget and
#                  never written over under a cap; a second run under a cap in the same
#                  folder of runs refused while the first holds it; a probe a model
#                  answered never written over
#     unpriced     a model with no price: the reason `unpriced`, not `no_end`; under a cap,
#                  no next run
#
# and of the second amendment (K17 to K22), each check with its plants and an in-process
# mutation of its fix (`mock.patch`) that it must catch:
#
#     read back    K21: a record whose statement holds U+2028, U+2029 and U+0085 is one
#                  line and one record; a Write of bin/ in a transcript event that holds
#                  them is seen (mutation: `str.splitlines` for `outputs.split_lines`).
#                  Item 4: a canary holding a quote, in a transcript event and an output
#                  line that hold them, and in a JSON file over several lines, is found;
#                  a file that is not JSON still gives its hit from the raw text
#                  (mutations: `str.splitlines`; no whole-file decode; no raw text).
#                  The fourth pass, K23: what the scan found before item 4 it still
#                  finds: records on lines split at U+2028, the raw JSON of a transcript
#                  event, a file nested too deep to decode (mutations: nothing read of a
#                  line or piece that does not decode; lines split at line feeds only; a
#                  decoder that lets RecursionError through); K27: a line the decoder
#                  takes, nested deeper than the recursion limit, is walked whole
#                  (mutation: a walk that recurses, its RecursionError caught). A
#                  transcript line that decodes is read by its decoded strings: an honest
#                  line gives no hit of a canary drawn with JSON escapes (mutation: every
#                  line read raw too, as at ac6af25). K28: a transcript line and a file
#                  too deep to decode give the finding (mutation: RecursionError leaves a
#                  text to its raw text alone, as at 481b4b1). K30: a transcript line that
#                  does not decode gives its hit (mutation: nothing read of such a line).
#                  i40.canary-forms, K29: a sentence the task gives, held escaped by a
#                  JSON file of the store, gives no hit in a transcript line
#                  `str.splitlines` breaks, one that does not decode or a JSON file
#                  (mutation: canaries drawn from raw JSON lines, the allow list compared
#                  raw, as at 481b4b1; its escapes kept); a canary is found in its
#                  JSON-escaped form (mutation: no escaped form); a leak of a span of gold
#                  that holds an escape is found (mutation: no such piece drawn, as at
#                  67cfc6c). A canary only decoding may find is written with its quotes as
#                  \u0022, and counted with `canary.other_readings` put aside.
#                  i40.canary-escapes: a canary as a YAML and a Python string escape it, in a
#                  file and a transcript (mutation: no such reading)
#                  K22: a key the task does not ask, a key twice: `key_problems`, the
#                  reason `keys` (mutation: `outputs.key_problems` that finds none)
#     cap          K17: a run of a model stopped at its time limit charged its budget, and
#                  its transcript's cost when that is more; one with no `budget.usd` stops
#                  a capped series (mutation: `runs._no_result` false). K18: a model priced
#                  after its run lifts the stop and is charged its whole cost; the refusal
#                  says that moving the run away takes it off the cap (mutation: a
#                  `record.priced` that prices nothing); never less than its `cost.usd`
#                  (the fourth pass, K25; mutation: `runs._repriced` with no floor)
#     unpriced     K19: a run over its turns that used a model with no price is `no_end`
#                  first (mutation: the order of `runs._budget_reasons` before the fix)
#     plants       the fallback's bound in `api.preview`; a kept ledger of another version;
#                  the asks of an API run in the round record
#
# Every reader is the stub, behind a command of its own where the harness must take it for
# a model's reader (`adapter.Reader.stub` is false).

UNPRICED = "claude-new-6"  # a model name the price list does not hold
SEPARATORS = chr(0x2028) + chr(0x2029) + chr(0x85)  # line breaks of str.splitlines in JSON


class _Stopped(Exception):
    """The harness stopped after the reader spent: a closed WSL, Ctrl-C, an error."""


def _plan(root: Path, name: str, **change: object) -> Path:
    """A stub plan of a reader that reads gold right, changed by `change` (a key given
    None is dropped)."""
    keys = tasks.build(root, _kits(root)[0], _scratch() / "tasks").keys
    plan = json.loads(gate.stub_plan(_kits(root)[0], keys, _scratch() / name).read_text(
        encoding="utf-8"))
    plan.update(change)
    path = _scratch() / name / "stub-plan.json"
    path.write_text(json.dumps({key: value for key, value in plan.items()
                                if value is not None}), encoding="utf-8")
    return path


def _model_reader() -> adapter.Reader:
    """The stub behind a command of its own: taken for a model's reader."""
    script = _scratch() / "model-reader"
    script.write_text(f'#!/bin/sh\nexec "{sys.executable}" -m specfirst.harness.stub "$@"\n',
                      encoding="ascii")
    script.chmod(0o755)
    return adapter.Reader((str(script),))


def _refusal(call: Callable[[], object]) -> list[str]:
    """The words of a run refused, or none when it was not."""
    try:
        call()
    except runs.RunError as error:
        return [str(error)]
    return []


# ---- K11: the decisions of a CLI run read back ---------------------------------------------


def read_back(root: Path, out: Out) -> bool:
    plan = _plan(root, "stub-back")
    lines = [json.dumps(item, sort_keys=True)
             for item in json.loads(plan.read_text(encoding="utf-8"))["records"]]
    cut = "\n".join([*lines[:-1], lines[-1][:30]]) + "\n"  # the last record cut short
    made = {}
    for name, path in (("whole", plan),
                       ("cut", _plan(root, "stub-cut", write={"out/decisions.jsonl": cut})),
                       ("missing", _plan(root, "stub-missing", records=None))):
        made[name] = runs.run(root, _kits(root)[0], "R", _scratch() / "tasks",
                              _scratch() / "runs-back", reader=adapter.stub_reader(),
                              env={"SPECFIRST_STUB_PLAN": str(path)},
                              budget=record.kept_budget("R"), name=f"R-{name}")
        held = made[name].record["outputs"]["decisions.jsonl"]
        out(f"{name}: out/decisions.jsonl lines {held['lines']}, records {held['records']}; "
            + (runs.no_score(made[name].record) or "scored"))
    scored = runs.score(root, _kits(root)[0], made["whole"].folder)
    out(f"the whole file, run score: {scored[0]}")
    good = runs.no_score(made["whole"].record) is None and scored[0].startswith("case ")
    planted = [
        _holds(out, "the last record of out/decisions.jsonl cut short",
               runs.score(root, _kits(root)[0], made["cut"].folder)
               if runs.no_score(made["cut"].record) else []),
        _holds(out, "no out/decisions.jsonl", [runs.no_score(made["missing"].record) or ""]
               if runs.score_reasons(made["missing"].record)[:1] == [
                   ("not_read_back", "out/decisions.jsonl is missing")] else []),
    ]
    more = [_separators(root, out), _canary_scan(out), _keys(root, out),  # second amendment
            _answers(root, out)]  # the ninth pass
    return good and all(planted) and all(more)


def _separators(root: Path, out: Out) -> bool:
    """K21 (ADR-038, second amendment): U+2028, U+2029 and U+0085 in a string of a run's
    JSON lines files."""
    records = json.loads(_plan(root, "stub-sep-plan").read_text(encoding="utf-8"))["records"]
    records[0] = {**records[0], "statement": f"one{SEPARATORS}two"}
    text = "".join(json.dumps(item, sort_keys=True, ensure_ascii=False) + "\n"
                   for item in records)
    made = runs.run(root, _kits(root)[0], "R", _scratch() / "tasks", _scratch() / "runs-sep",
                    reader=adapter.stub_reader(), budget=record.kept_budget("R"),
                    env={"SPECFIRST_STUB_PLAN": str(_plan(
                        root, "stub-sep", write={"out/decisions.jsonl": text}))},
                    name="R-separators")
    held = made.record["outputs"]["decisions.jsonl"]
    out(f"a statement with U+2028, U+2029 and U+0085: {len(records)} records written; lines "
        f"{held['lines']}, records {held['records']}; "
        + (runs.no_score(made.record) or "scored"))
    good = (held["lines"] == held["records"] == len(records)
            and runs.no_score(made.record) is None)
    transcript = _scratch() / "sep-transcript.jsonl"
    events = [{"type": "system", "subtype": "init"},
              {"type": "assistant", "message": {"id": "m1", "content": [
                  {"type": "tool_use", "name": "Write", "input": {
                      "file_path": "bin/check", "content": f"echo ok{SEPARATORS}exit 0"}}]}},
              {"type": "result", "subtype": "success", "result": "done", "num_turns": 2}]
    transcript.write_text("".join(json.dumps(event, ensure_ascii=False) + "\n"
                                  for event in events), encoding="utf-8")
    seen = runs.tool_writes(transcript)
    out(f"a Write of bin/check in a transcript event with U+2028: {seen}")
    good = good and seen == ["transcript:2: Write bin/check"]
    path = made.folder / runs.WORKSPACE / tasks.OUT / "decisions.jsonl"
    with mock.patch.object(outputs, "split_lines", str.splitlines):
        mutated = (runs._file_line(path), runs.tool_writes(transcript))
    return _holds(out, "str.splitlines for outputs.split_lines", [
        f"lines {mutated[0]['lines']}, records {mutated[0]['records']}, writes {mutated[1]}"]
        if (mutated[0]["lines"], mutated[0]["records"], mutated[1]) != (
            len(records), len(records), seen) else []) and good


def _canary_scan(out: Out) -> bool:
    """Item 4 of the second amendment: the canary scan of a transcript and of a
    workspace; what the scan found before item 4, which it still finds (review of read-3a,
    fourth pass, K23, K27); a text too deep to decode, which it reports (K28); a transcript
    line that does not decode (K30); the forms of a canary (i40.canary-forms, K29), and a
    leak of a span of gold that holds an escape (the drop narrowed, 2026-12-12); a sentence
    of the house in full, whose last raw piece ends its JSON string (fifth pass, K31), and
    a leak of a key with its value, which stays a canary (rule (3)); a sentence a task's
    JSON file gives, and a canary outside ASCII in both its escaped forms (K33); a leak of a
    key with its value that a piece boundary cuts in two (sixth pass, K36), one that a
    boundary cuts inside a short value (seventh pass, K40), and one cut at the key's colon,
    against a task that quotes the value (eighth pass, K43); a short value whose escapes
    write it past a piece, cut at its key's colon (ninth pass, K48), and an object value cut
    inside, against a task that gives it as JSON text (K49). Each
    canary that only decoding may find is written with its quotes as \\u0022. These are
    counted with the reading of other escapes put aside (`canary.other_readings`, read-3d),
    which undoes \\u0022 in raw text too; then all of them with it, where one more hit
    shows in a transcript line too deep to decode, and a canary as YAML and Python strings
    escape it (i40.canary-escapes)."""
    quoted = 'pop.safety.rule "randomized and dosed" (adsl) for every arm'
    gold = {"id": "pop.safety.rule", "value": "randomized and dosed"}
    sentence = ('The rows and their order are those of the ARS example "Common Safety '
                'Displays", output Out14-3-1-1, without its rows of related fatal events.')
    escaped = json.dumps(sentence)[1:-1]
    items = [canary.Canary(quoted, "gold/decisions.jsonl:1"),
             canary.Canary(json.dumps(gold), "gold/decisions.jsonl:2"),
             canary.Canary(escaped[25:105], "store:calls/request.json:82")]
    said = f"I read: {quoted}"

    def hidden(value: object, **given: object) -> str:
        return json.dumps(value, **given).replace('\\"', "\\u0022")

    folder = _scratch() / "scan"
    (folder / "out").mkdir(parents=True)
    (folder / "out" / "decisions.jsonl").write_text(
        json.dumps({"statement": "a first record"}) + "\n"
        + hidden({"statement": said + SEPARATORS}, ensure_ascii=False) + "\n",
        encoding="utf-8")
    (folder / "notes.json").write_text(hidden({"statement": said}, indent=1) + "\n",
                                       encoding="utf-8")
    (folder / "plain.json").write_text(f"{{ not JSON: {quoted}\n", encoding="utf-8")
    (folder / "split.jsonl").write_text(json.dumps({"statement": "a first record"})
                                        + chr(0x2028) + hidden({"statement": said})
                                        + "\n", encoding="utf-8")
    depth = 100_000
    (folder / "deep.json").write_text("[\n" * depth + quoted + "\n" + "]\n" * depth,
                                      encoding="utf-8")
    (folder / "deep-line.json").write_text("[" * 5000 + hidden(said) + "]" * 5000 + "\n",
                                           encoding="utf-8")
    transcript = folder / adapter.TRANSCRIPT
    transcript.write_text(json.dumps({"type": "system", "subtype": "init"}) + "\n" + hidden(
        {"type": "assistant", "message": {"content": [{"type": "text",
                                                       "text": said + SEPARATORS}]}},
        ensure_ascii=False) + "\n", encoding="utf-8")
    raw = folder / "raw-transcript.jsonl"
    raw.write_text(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "t1", "name": "Note",
         "input": {"record": gold, "note": "one" + SEPARATORS + "two"}}]}},
        ensure_ascii=False) + "\n", encoding="utf-8")
    event = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "t1", "content": f"262\t  Meaning: {sentence}"}]}}
    honest = folder / "honest-transcript.jsonl"
    honest.write_text(json.dumps(event) + "\n", encoding="utf-8")
    broken = folder / "broken.jsonl"
    broken.write_text('{"type": "assistant", "text": ' + json.dumps(said) + "\n",
                      encoding="utf-8")
    deep_transcript = folder / "deep-transcript.jsonl"
    deep_transcript.write_text('{"type": "assistant", "nested": ' + "[" * depth + hidden(said)
                               + "]" * depth + "}\n", encoding="utf-8")
    # K29: the house standard of a task, and a file of the store that holds its sentence in
    # a JSON string, the quotes escaped; the canaries are drawn from it as for a run.
    task = f"# House standard\n\n- Table 14-3-1-1.\n  Meaning: {sentence}\n"
    (folder / "store").mkdir()
    (folder / "store" / "request.json").write_text(json.dumps({"model": "m", "messages": [
        {"role": "user", "content": f"Meaning: {sentence}"}]}, indent=1) + "\n",
        encoding="utf-8")
    # The narrowed drop (the base session, 2026-12-12): a line of gold of the shape of
    # gold/graph/nodes.jsonl, whose raw piece holds the end of a statement with \\" and JSON;
    # a leak of exactly that piece.
    statement = ('A total column of the adverse event summary table pools the treatment arms '
                 'other than "Placebo".')
    node = json.dumps({"id": "n153", "text": statement, "layer": "decision",
                       "source": {"file": "gold/decisions.jsonl", "line": 27}},
                      separators=(",", ":"))
    (folder / "store" / "nodes.jsonl").write_text(node + "\n", encoding="utf-8")
    store = [("store:calls/request.json", folder / "store" / "request.json"),
             ("kit:gold/graph/nodes.jsonl", folder / "store" / "nodes.jsonl")]
    (folder / "leak").mkdir()
    (folder / "leak" / "notes.txt").write_text(f"copied: {canary.pieces(node)[1]}\n",
                                               encoding="utf-8")
    told = {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "t1",
         "content": f"3\t- Table 14-3-1-1.{chr(0x2028)}4\t  Meaning: {sentence}"}]}}
    (folder / "k29").mkdir()
    k29_lines = [folder / "k29" / "broken.jsonl", folder / "k29" / "cut.jsonl"]
    k29_lines[0].write_text(json.dumps(told, ensure_ascii=False) + "\n", encoding="utf-8")
    k29_lines[1].write_text(json.dumps(event)[:-1] + "\n", encoding="utf-8")
    (folder / "k29" / "notes.json").write_text(json.dumps({"note": sentence}) + "\n",
                                               encoding="utf-8")
    # K31 (fifth pass): a line of the store of the shape of catalog-2c-readback-1.request.json
    # line 82, its sentence in full, so that its last raw piece ends with the string's closing
    # quote; what an honest reader writes of the sentence: a citation, notes.json, a
    # transcript line cut short and one U+2028 breaks.
    full = f"{sentence[:-1]} and of events leading to dose modification."
    house = f"# House standard\n\n- tfl.ae.summary.rows\n  Meaning: {full}\n"
    (folder / "store" / "readback.json").write_text(json.dumps(
        {"model": "m", "entries": [{"meaning": full}]}, indent=2) + "\n", encoding="utf-8")
    says = {"type": "assistant", "message": {"content": [
        {"type": "text", "text": f"Rows{chr(0x2028)}The house standard says: {full}"}]}}
    (folder / "k31").mkdir()
    (folder / "k31" / "decisions.jsonl").write_text(json.dumps(
        {"citations": [{"doc": "house", "quote": full}]}) + "\n", encoding="utf-8")
    (folder / "k31" / "notes.json").write_text(json.dumps({"note": full}) + "\n",
                                               encoding="utf-8")
    k31_lines = [folder / "k31" / "cut.jsonl", folder / "k31" / "broken.jsonl"]
    k31_lines[0].write_text(json.dumps(says)[:-1] + "\n", encoding="utf-8")
    k31_lines[1].write_text(json.dumps(says, ensure_ascii=False) + "\n", encoding="utf-8")
    # Rule (3): a key with its value can say which of the alternatives a task lists gold
    # chose, so it stays a canary; a leak of it.
    chosen = "Rows of fatal events are counted in the overall row"
    options = f"# Options\n\n- {chosen}\n- Rows of fatal events are left out of the overall row\n"
    (folder / "store" / "layout.json").write_text(json.dumps({"footnote": chosen}, indent=1)
                                                  + "\n", encoding="utf-8")
    (folder / "leak" / "choice.txt").write_text(f'"footnote": "{chosen}"\n', encoding="utf-8")
    # K36 (sixth pass): a line of gold of 191 characters that `pieces` cuts between the key
    # "order" and its value's opening quote; a task that lists the value; a leak of the key
    # with its value, written alone.
    note = ("Columns are the treatment arms in the order the protocol lists them, each with "
            "its count of subjects in the header row, and a total column")
    (folder / "store" / "order.jsonl").write_text(
        json.dumps({"note": note, "order": "ascending_dose_placebo_first"}) + "\n",
        encoding="utf-8")
    order_task = "# Options\n\n- order: ascending_dose_placebo_first, or descending_dose\n"
    (folder / "leak" / "order.txt").write_text('{"order": "ascending_dose_placebo_first"}\n',
                                               encoding="utf-8")
    # K40 (seventh pass): the same line with the boundary two characters inside the value;
    # the same task and leak.
    (folder / "store" / "inside.jsonl").write_text(
        json.dumps({"note": note[:135], "order": "ascending_dose_placebo_first"}) + "\n",
        encoding="utf-8")
    # K43 (eighth pass): the boundary at the key's colon, a task that quotes the value after a
    # colon; the same leak.
    (folder / "store" / "colon.jsonl").write_text(json.dumps(
        {"note": (note + ", then the rest")[:140], "order": "ascending_dose_placebo_first"})
        + "\n", encoding="utf-8")
    quoted_task = '# Options\n\n- order: "ascending_dose_placebo_first", or "descending_dose"\n'
    # K48 (ninth pass): a value of 64 characters, written in 86 with its escapes, cut at its
    # key's colon; a task that quotes it; the leak written with ASCII escapes, as the line is.
    accented_value = (f"Rows sorted by descending frequency, r{chr(0xE9)}gime, caf{chr(0xE9)}, "
                      f"d{chr(0xE9)}j{chr(0xE9)} vu, last")
    (folder / "store" / "escaped.jsonl").write_text(json.dumps(
        {"note": (note + ", then the rest")[:140], "order": accented_value}) + "\n",
        encoding="utf-8")
    accented_task = f'# Options\n\n- order: "{accented_value}", or "descending_dose"\n'
    (folder / "leak" / "accented.txt").write_text(json.dumps({"order": accented_value}) + "\n",
                                                  encoding="utf-8")
    # K49: an object value, the boundary at the closing quote of its first key; a task that
    # gives the object as JSON text; the leak of the key with the object.
    rule = {"decimals": 1, "rule": "one_decimal_zero_blank"}
    (folder / "store" / "object.jsonl").write_text(json.dumps(
        {"note": note[:128], "order": rule}) + "\n", encoding="utf-8")
    object_task = f"# Options\n\n- order: {json.dumps(rule)}, or descending_dose\n"
    (folder / "leak" / "object.txt").write_text(json.dumps({"order": rule}) + "\n",
                                                encoding="utf-8")
    # K33: a sentence the task gives only inside a JSON file, against a decoded piece of the
    # store, which an honest reader quotes; a canary that holds U+00E9 and a quote, in a JSON
    # file cut short, written with ASCII escapes and without.
    task_json = json.dumps({"content": f"Meaning: {sentence}"}, indent=1) + "\n"
    accented = f'pop.safety.rule "randomis{chr(0xe9)} and dosed" (adsl) for every arm'
    (folder / "k33").mkdir()
    (folder / "k33" / "notes.md").write_text(f"Meaning: {sentence}\n", encoding="utf-8")
    for name, ascii_only in (("ascii.json", True), ("utf8.json", False)):
        (folder / "k33" / name).write_text(json.dumps(
            {"note": f"I read: {accented}"}, ensure_ascii=ascii_only)[:-1] + "\n",
            encoding="utf-8")
    # i40.canary-escapes (read-3d): the canary in a YAML single-quoted scalar and with the
    # escapes of a Python string, in a workspace file and in a transcript's text.
    apart = 'pop.safety.rule "randomized" and \'dosed\' (adsl) for every arm'
    others = {"yaml": "note: '" + apart.replace("'", "''") + "'\n",
              "python": 'note = "' + apart.replace('"', "\\x22").replace(" and ", "\\\n and ")
              + '"\n'}
    (folder / "others").mkdir()
    for name, text in others.items():
        (folder / "others" / f"{name}.txt").write_text(text, encoding="utf-8")
        (folder / "others" / f"{name}.jsonl").write_text(json.dumps(
            {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}})
            + "\n", encoding="utf-8")
    names = ("out/decisions.jsonl", "notes.json", "plain.json", "split.jsonl", "deep.json",
             "deep-line.json")
    labels = ("the transcript event with U+2028", "the raw JSON of a transcript event",
              "an honest transcript line, against a canary drawn with JSON escapes",
              "a transcript line that does not decode",
              "a transcript line too deep to decode",
              "a sentence the task gives, in a transcript line str.splitlines breaks, one "
              "that does not decode and a workspace JSON file",
              "a leak of a span of gold that holds an escape", *names,
              "a sentence of the house in full, whose last piece ends its JSON string (K31)",
              "a leak of a key with its value, one of the alternatives a task lists",
              "a sentence a task's JSON file gives, against a decoded piece of the store",
              "a canary outside ASCII in two JSON files cut short, escaped and not",
              "a leak of a key with its value that a piece boundary cuts in two (K36)",
              "a leak of a key with a short value that a piece boundary cuts inside the "
              "value (K40)",
              "a leak of a key with a short value cut at the key's colon, against a task "
              "that quotes the value (K43)",
              "a leak of a key with a short value its escapes write past a piece, cut at "
              "the key's colon (K48)",
              "a leak of a key with an object value cut inside it, against a task that "
              "gives the object as JSON text (K49)")

    def count(scan: Callable[[], list]) -> int | str:
        try:
            return len(scan())
        except RecursionError:
            return "RecursionError"

    def scanned() -> tuple[int | str, ...]:
        found = canary.Canaries(items)  # made again, so a change of its forms holds
        drawn = canary.build(store, [task], [], [])
        drawn_full = canary.build([("store:calls/readback.request.json",
                                    folder / "store" / "readback.json")], [house], [], [])
        drawn_options = canary.build([("kit:gold/spec/layout.json",
                                       folder / "store" / "layout.json")], [options], [], [])
        drawn_json = canary.build(store[:1], [task_json], [], [])
        found_accented = canary.Canaries([canary.Canary(accented, "gold/decisions.jsonl:4")])
        drawn_order = canary.build([("kit:gold/spec/order.jsonl",
                                     folder / "store" / "order.jsonl")], [order_task], [], [])
        drawn_inside = canary.build([("kit:gold/spec/inside.jsonl",
                                      folder / "store" / "inside.jsonl")], [order_task], [], [])
        drawn_colon = canary.build([("kit:gold/spec/colon.jsonl",
                                     folder / "store" / "colon.jsonl")], [quoted_task], [], [])
        drawn_escaped = canary.build([("kit:gold/spec/escaped.jsonl",
                                       folder / "store" / "escaped.jsonl")], [accented_task],
                                     [], [])
        drawn_object = canary.build([("kit:gold/spec/object.jsonl",
                                      folder / "store" / "object.jsonl")], [object_task], [], [])
        return (count(lambda: canary.scan_transcript(found, transcript)),
                count(lambda: canary.scan_transcript(found, raw)),
                count(lambda: canary.scan_transcript(found, honest)),
                count(lambda: canary.scan_transcript(found, broken)),
                count(lambda: canary.scan_transcript(found, deep_transcript)),
                count(lambda: [hit for path in k29_lines
                               for hit in canary.scan_transcript(drawn, path)]
                      + canary.scan_files(drawn, folder / "k29", ["notes.json"])),
                count(lambda: canary.scan_files(drawn, folder / "leak", ["notes.txt"])),
                *(count(lambda name=name: canary.scan_files(found, folder, [name]))
                  for name in names),
                count(lambda: [hit for path in k31_lines
                               for hit in canary.scan_transcript(drawn_full, path)]
                      + canary.scan_files(drawn_full, folder / "k31",
                                          ["decisions.jsonl", "notes.json"])),
                count(lambda: canary.scan_files(drawn_options, folder / "leak", ["choice.txt"])),
                count(lambda: canary.scan_files(drawn_json, folder / "k33", ["notes.md"])),
                count(lambda: canary.scan_files(found_accented, folder / "k33",
                                                ["ascii.json", "utf8.json"])),
                count(lambda: canary.scan_files(drawn_order, folder / "leak", ["order.txt"])),
                count(lambda: canary.scan_files(drawn_inside, folder / "leak", ["order.txt"])),
                count(lambda: canary.scan_files(drawn_colon, folder / "leak", ["order.txt"])),
                count(lambda: canary.scan_files(drawn_escaped, folder / "leak",
                                                ["accented.txt"])),
                count(lambda: canary.scan_files(drawn_object, folder / "leak", ["object.txt"])))

    def escaped_otherwise() -> tuple[int | str, ...]:
        found = canary.Canaries([canary.Canary(apart, "gold/decisions.jsonl:5")])
        return tuple(count(scan) for name in others for scan in (
            lambda name=name: canary.scan_files(found, folder / "others", [f"{name}.txt"]),
            lambda name=name: canary.scan_transcript(found, folder / "others"
                                                     / f"{name}.jsonl")))

    def aside() -> mock._patch:
        return mock.patch.object(canary, "other_readings", lambda text: [])

    every, read_so = scanned(), escaped_otherwise()
    with aside():
        hits, unread = scanned(), escaped_otherwise()
    out(f"a canary as a YAML and a Python string escape it, in a file and in a transcript "
        f"of each: hits {list(read_so)}; every scan below with that reading: {list(every)}")
    out("a canary: hits in " + ", ".join(
        f"{label} {number}" for label, number in zip(labels, hits, strict=True)))
    real, real_event = canary.strings_of, canary.event_strings

    def walk(value: object) -> Iterator[str]:
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for key, item in value.items():
                yield str(key)
                yield from walk(item)
        elif isinstance(value, list):
            for item in value:
                yield from walk(item)

    def decoder(strings: Callable[[object], Iterator[str]],
                caught: tuple[type[Exception], ...]) -> Callable[[str], list[str] | None]:
        def decode(text: str) -> list[str] | None:
            try:
                return list(strings(json.loads(text)))
            except caught:
                return None
        return decode

    def drawn_raw(sources: list[tuple[str, Path]],
                  raw: set[str] | None = None) -> dict[str, str]:
        found: dict[str, str] = {}
        for label, path in sources:
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for part in canary.pieces(line):
                    found.setdefault(part, f"{label}:{number}")
        return found

    def drawn_before(sources: list[tuple[str, Path]],
                     raw: set[str] | None = None) -> dict[str, str]:
        found: dict[str, str] = {}
        for label, path in sources:
            text = canary.read_text(path)
            if text is None:
                continue
            source_is_json = canary.is_json(text)
            for number, line in enumerate(text.splitlines(), 1):
                for part in canary.pieces(line):
                    if not source_is_json or "\\" not in part:
                        found.setdefault(part, f"{label}:{number}")
                for string in canary.literals(line) if source_is_json else []:
                    for part in (part for sub in string.splitlines()
                                 for part in canary.pieces(sub)):
                        found.setdefault(part, f"{label}:{number}")
        return found

    def compared_undone(text: str, raw: set[str]) -> set[str]:
        forms = {canary.squeeze(canary.undone(text))} if "\\" in text else set()
        trimmed = canary.core(text)
        if (text not in raw and canary.one_string(trimmed) and trimmed != text
                and len(canary.squeeze(canary.undone(trimmed))) >= canary.MIN):
            forms.add(canary.squeeze(canary.undone(trimmed)))
        return forms

    whole = (json.JSONDecodeError, RecursionError)
    mutated = {}
    for name, patches in (
            ("str.splitlines for outputs.split_lines",
             [mock.patch.object(outputs, "split_lines", str.splitlines)]),
            ("a scan that decodes no JSON file whole",
             [mock.patch.object(canary, "_whole", lambda text: [])]),
            ("a scan that leaves out the raw text",
             [mock.patch.object(canary, "strings_of", lambda text: real(text)[1:])]),
            ("a transcript scan that reads nothing of a line or a piece that does not decode",
             [mock.patch.object(canary, "event_strings", lambda line: [
                 *canary._decoded(line), *(string for piece in line.splitlines()
                                           if piece != line
                                           for string in canary._decoded(piece))])]),
            ("a transcript scan that reads nothing of a line that does not decode (K30)",
             [mock.patch.object(canary, "event_strings", lambda line: [] if canary._decode(
                 line) is None else real_event(line))]),
            ("a transcript scan that reads every line raw too, as at ac6af25",
             [mock.patch.object(canary, "event_strings", lambda line: [line,
                                                                       *real_event(line)])]),
            ("a scan that splits lines at line feeds only",
             [mock.patch.object(canary, "_pieces", outputs.split_lines)]),
            ("a decoder that lets RecursionError through",
             [mock.patch.object(canary, "_decode", decoder(canary.json_strings,
                                                           (json.JSONDecodeError,)))]),
            ("a decoder whose RecursionError leaves a text to its raw text alone, as at "
             "481b4b1 (K28)",
             [mock.patch.object(canary, "_decode", decoder(canary.json_strings, whole))]),
            ("a walk that recurses, its RecursionError caught",
             [mock.patch.object(canary, "_decode", decoder(walk, whole))]),
            ("canaries drawn from the raw lines of JSON, the allow list compared raw, as at "
             "481b4b1 (K29)",
             [mock.patch.object(canary, "drawn", drawn_raw),
              mock.patch.object(canary, "decoded_forms", list),
              mock.patch.object(canary, "undone", lambda text: text)]),
            ("a scan that finds no JSON-escaped form of a canary",
             [mock.patch.object(canary, "escaped", lambda text: [])]),
            ("no raw piece of a JSON source that holds a backslash drawn, as at 67cfc6c",
             [mock.patch.object(canary, "drawn", drawn_before)]),
            ("a piece compared with the allow list with its escapes kept",
             [mock.patch.object(canary, "undone", lambda text: text)]),
            ("the JSON syntax at the edges of a piece kept, as at a6f8f27 (K31)",
             [mock.patch.object(canary, "core", lambda text: text)]),
            ("a key taken off the edges of a piece as well (rules (1) and (2), refused)",
             [mock.patch.object(canary, "OPENING", re.compile(
                 r'^[\s{\[,]*(?:"(?:[^"\\]|\\.)*"\s*:\s*)?"'))]),
            ("a piece at a key's value compared by its core too, as at 551194d (K36)",
             [mock.patch.object(canary, "raw_only", lambda line: set())]),
            ("a piece inside a short value compared by its core, as at 8f6bd53 (K40)",
             [mock.patch.object(canary, "in_short", lambda line: set())]),
            ("a piece whose core spans JSON structure compared by its core, as at 7333da0 "
             "for a cut at a key's colon (K43) and at 4a0b4e7 for an object value (K49)",
             [mock.patch.object(canary, "one_string", lambda text: True)]),
            ("a piece compared raw only compared with its escapes undone too, as at 4a0b4e7 "
             "(K48)",
             [mock.patch.object(canary, "compared", compared_undone)]),
            ("the allow list compared on its texts alone (K33)",
             [mock.patch.object(canary, "decoded_forms", list)]),
            ("a canary found escaped with ASCII escapes only (K33)",
             [mock.patch.object(canary, "escaped", lambda text: [
                 form for form in [json.dumps(text)[1:-1]] if form != text])]),
            ("a canary found escaped without ASCII escapes only (K33)",
             [mock.patch.object(canary, "escaped", lambda text: [
                 form for form in [json.dumps(text, ensure_ascii=False)[1:-1]]
                 if form != text])])):
        with contextlib.ExitStack() as stack:
            for patch in (aside(), *patches):
                stack.enter_context(patch)
            mutated[name] = scanned()
    planted = [_holds(out, name, [f"hits {list(counts)}"] if counts != hits else [])
               for name, counts in mutated.items()]
    planted.append(_holds(out, "a scan that undoes no escape but JSON's (i40.canary-escapes)",
                          [f"hits {list(unread)}"] if unread != read_so else []))
    return (hits == (1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 2, 1, 0, 1, 0, 2, 1, 1, 1, 1, 1)
            and every == (1, 1, 0, 1, 2, 0, 1, 1, 1, 1, 1, 2, 1, 0, 1, 0, 2, 1, 1, 1, 1, 1)
            and read_so == (1, 1, 1, 1) and unread == (0, 0, 0, 0) and all(planted))


def _answers(root: Path, out: Out) -> bool:
    """The base session's addition to the ninth pass (2026-12-12): a correct answer is no
    canary. On the gate's kit, for every key its task asks and every alternative of the
    catalog it names (with slots, each example of them), and for gold's own value, a line of
    decisions.jsonl as json.dumps writes it, with gold's status and source for the key, the
    statement the catalog renders and a citation from the task's documents, its keys with the
    value last, in the order the task shows the reader (the value third, after id and unit),
    with the value first or sorted (as gold's lines are), in the default or the compact
    separators, gives no hit, judged without the reader's own records.
    Planted: the allow list without its answer forms (`canary.answer_forms`)."""
    from specfirst.compile.standard_form import StandardForm, StandardFormError

    kit = _kits(root)[0]
    made = tasks.build(root, kit, _scratch() / "tasks-answers")
    named = catalogs.load(catalogs.default_dir(root, tasks.kit_catalog(
        root, genkits.read_manifest(kit))))
    form = StandardForm(named)
    documents = outputs.task_documents(made.folder)
    spans = [(doc, line[1:line.index("]")]) for doc, text in sorted(documents.texts.items())
             for line in text.split("\n") if line.startswith("[") and "] " in line]
    gold = {(r["id"], r["unit"]): r for r in genkits.read_decisions(kit)}
    lines = []
    for entry_id, unit in made.keys:
        values = runs.answers_offered(named, ((entry_id, unit),))[0]
        chosen = gold.get((entry_id, unit), {})
        if chosen.get("value") is not None and chosen["value"] not in values:
            values.append(chosen["value"])
        for value in values:
            try:
                statement = form.render(entry_id, unit, value)
            except (StandardFormError, KeyError, TypeError, ValueError):
                continue
            doc, anchor = spans[len(lines) % len(spans)]
            rest = {"id": entry_id, "unit": unit, "status": chosen.get("status", "stated"),
                    "source": chosen.get("source", "document_rule"), "statement": statement,
                    "citations": [{"doc": doc, "anchor": anchor,
                                   "quote": (documents.span(doc, anchor) or "")[:70]}]}
            task_order = {"id": entry_id, "unit": unit, "value": value} | rest
            for written, keys_sorted in (({**rest, "value": value}, False),
                                         (task_order, False),
                                         ({"value": value, **rest}, False),
                                         ({**rest, "value": value}, True)):
                lines += [json.dumps(written, sort_keys=keys_sorted, separators=separators)
                          for separators in ((", ", ": "), (",", ":"))]
    texts = runs.task_texts(made)
    kit_sha = gate.sha256_file(kit / genkits.MANIFEST)
    folder = _scratch() / "answers"
    (folder / "out").mkdir(parents=True, exist_ok=True)
    names = [f"out/{index:04d}.jsonl" for index in range(len(lines))]
    for name, line in zip(names, lines, strict=True):
        (folder / name).write_text(line + "\n", encoding="utf-8")

    def hit() -> list[str]:
        found = runs.kit_canaries(root, kit, texts, "R", kit_sha, None)
        first: dict[str, canary.Hit] = {}
        for one in canary.scan_files(found, folder, names):
            first.setdefault(one.where.rsplit(":", 1)[-1], one)
        return [f"{lines[names.index(name)][:60]}...: {one.canary.text[:60]!r} "
                f"({one.canary.source})" for name, one in sorted(first.items())]

    clean = hit()
    out(f"{len(lines)} lines of decisions.jsonl, each an alternative of a key the task asks "
        f"or gold's value: " + ("no canary" if not clean else
                                f"{len(clean)} with a hit, e.g. {clean[0]}"))
    with mock.patch.object(canary, "answer_forms", lambda *answers: []):
        bare = hit()
    return not clean and _holds(out, "the allow list without its answer forms", bare)


def _keys(root: Path, out: Out) -> bool:
    """K22 (ADR-038, second amendment): a key the task does not ask, or a key twice, in a
    CLI run's decisions."""
    records = json.loads(_plan(root, "stub-keys-plan").read_text(encoding="utf-8"))["records"]

    def run(name: str, given: list[dict]) -> runs.Run:
        return runs.run(root, _kits(root)[0], "R", _scratch() / "tasks",
                        _scratch() / "runs-keys", reader=adapter.stub_reader(),
                        budget=record.kept_budget("R"), name=f"R-keys-{name}",
                        env={"SPECFIRST_STUB_PLAN": str(_plan(root, f"stub-keys-{name}",
                                                              records=given))})

    good = True
    for name, given in (("stray", [*records, {**records[0], "unit": "no-such-unit"}]),
                        ("twice", [*records, records[0]])):
        made = run(name, given)
        reasons = runs.score_reasons(made.record)
        out(f"a key {name}: key_problems {made.record['key_problems']}; "
            + (runs.no_score(made.record) or "scored"))
        good = good and len(made.record["key_problems"]) == 1 and reasons[:1] == [
            ("keys", made.record["key_problems"][0])]
    with mock.patch.object(outputs, "key_problems", lambda *given, **more: []):
        lost = run("mutated", [*records, records[0]])
    return _holds(out, "an outputs.key_problems that finds none", [
        runs.no_score(lost.record) or "scored"]
        if not any(code == "keys" for code, _ in runs.score_reasons(lost.record))
        else []) and good


# ---- K12: what the cap of run arm --cap sees -----------------------------------------------


def cap(root: Path, out: Out) -> bool:
    kit, work = _kits(root)[0], _scratch() / "tasks"
    given = {"reader": _model_reader(), "budget": record.Budget(30, 120, 1.5),
             "env": {"SPECFIRST_STUB_PLAN": str(_plan(root, "stub-cap"))}}
    runs_dir = _scratch() / "runs-cap"
    task_id = tasks.build(root, kit, work).id
    folder = runs_dir / f"R-{task_id}-r1"
    with mock.patch.object(runs, "kit_canaries", side_effect=_Stopped("stopped")):
        try:
            runs.run(root, kit, "R", work, runs_dir, cap=5.0, repeat=1, **given)
        except _Stopped:
            pass
    mark = folder / runs.STARTED_JSON
    started = json.loads(mark.read_text(encoding="ascii")) if mark.is_file() else None
    spent = runs.spent(runs_dir)
    out(f"a run of a model stopped before its record: transcript "
        f"{(folder / adapter.TRANSCRIPT).is_file()}, run.json {(folder / runs.RUN_JSON).is_file()}"
        f", {runs.STARTED_JSON} {started}; charged {runs.charged(folder)}, spent {spent}")
    good = (started is not None and not (folder / runs.RUN_JSON).exists()
            and runs.charged(folder) == 1.5 and spent == (1.5, 1.5, 1))
    planted = [_holds(out, "the stopped run's folder under a cap", _refusal(
        lambda: runs.run(root, kit, "R", work, runs_dir, cap=10.0, repeat=1, **given)))]
    made = runs.run(root, kit, "R", work, runs_dir, cap=10.0, repeat=2, **given)
    out(f"the next run under the cap: {made.folder.name}, adapter "
        f"{made.record['reader']['adapter']}, provenance {made.record['provenance']['source']}"
        f", charged {runs.charged(made.folder)}, {runs.STARTED_JSON} removed "
        f"{not (made.folder / runs.STARTED_JSON).exists()}")
    good = good and not (made.folder / runs.STARTED_JSON).exists()
    good = good and runs.charged(made.folder) == made.record["cost"]["usd"]
    with runs.cap_lock(runs_dir):
        planted.append(_holds(out, "a second run under a cap while the first holds the "
                              "folder", _refusal(lambda: runs.run(
                                  root, kit, "R", work, runs_dir, cap=10.0, repeat=3,
                                  **given))))
    good = good and not (runs_dir / f"R-{task_id}-r3").exists()
    probes = _scratch() / "runs-probe"
    first = {"arm": "R", "purpose": "probe", "reader": {"adapter": "claude-code"},
             "provenance": record.provenance("fresh"), "cost": {"usd": 0.4}}
    (probes / f"probe-{task_id}").mkdir(parents=True)
    (probes / f"probe-{task_id}" / runs.RUN_JSON).write_text(json.dumps(first),
                                                            encoding="ascii")
    planted.append(_holds(out, "a probe over a probe a model answered", _refusal(
        lambda: runs.probe(root, kit, work, probes, reader=adapter.stub_reader()))))
    good = good and json.loads((probes / f"probe-{task_id}" / runs.RUN_JSON).read_text(
        encoding="ascii")) == first
    more = [_no_result_event(root, out), _priced_later(out)]  # the second amendment
    return good and all(planted) and all(more)


def _cli_record(folder: Path, **more: object) -> None:
    """The record of a fresh CLI run of arm R with a budget of USD 1.5, changed by `more`."""
    folder.mkdir(parents=True)
    given = {"arm": "R", "reader": {"adapter": "claude-code"},
             "provenance": record.provenance("fresh"),
             "budget": {"turns": 30, "seconds": 5, "usd": 1.5},
             "cost": {"usd": 0.0, "unpriced_models": []}, **more}
    (folder / runs.RUN_JSON).write_text(json.dumps(given), encoding="ascii")


def _no_result_event(root: Path, out: Out) -> bool:
    """K17 (ADR-038, second amendment): a CLI run of a model with no result event."""
    plan = _plan(root, "stub-stop", sleep=30)
    made = runs.run(root, _kits(root)[0], "R", _scratch() / "tasks", _scratch() / "runs-stop",
                    reader=_model_reader(), budget=record.Budget(30, 3, 1.5),
                    env={"SPECFIRST_STUB_PLAN": str(plan)}, name="R-stopped")
    out(f"a run of a model stopped at its time limit: end {made.record['end']['result']}, "
        f"stopped {made.record['end']['stopped']}, cost.usd {made.record['cost']['usd']}; "
        f"charged {runs.charged(made.folder)}")
    good = (made.record["end"]["stopped"] and made.record["end"]["result"] is False
            and runs.charged(made.folder) == 1.5)
    runs_dir = _scratch() / "runs-no-result"
    _cli_record(runs_dir / "R-long", end={"result": False, "stopped": True})
    usage = {"input_tokens": 0, "output_tokens": 100_000, "cache_creation_input_tokens": 0,
             "cache_read_input_tokens": 0}
    events = [{"type": "assistant", "message": {"id": "m1", "model": record.MODEL,
                                                "usage": usage}}] * 2  # one message
    (runs_dir / "R-long" / adapter.TRANSCRIPT).write_text(
        "".join(json.dumps(event) + "\n" for event in events), encoding="ascii")
    long_usd = round(100_000 * record.PRICES[record.MODEL][1] / 1_000_000, 6)
    out(f"its transcript: one message of 100000 output tokens, USD {long_usd}; charged "
        f"{runs.charged(runs_dir / 'R-long')}")
    good = good and runs.charged(runs_dir / "R-long") == long_usd > 1.5
    _cli_record(runs_dir / "R-unbudgeted", end={"result": False}, budget={"turns": 30})
    _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
    planted = [_holds(out, "a run with no result event and no budget.usd, under a cap of "
                      "USD 25", [refused] if refused and "no budget.usd" in refused else [])]
    with mock.patch.object(runs, "_no_result", lambda made: False):
        mutated = (runs.charged(made.folder), runs.charged(runs_dir / "R-long"),
                   runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])[1])
    planted.append(_holds(out, "a runs._no_result that is false", [
        f"charged {mutated[0]} and {mutated[1]}, refused {mutated[2]}"]
        if mutated != (1.5, long_usd, refused) else []))
    return good and all(planted)


def _priced_later(out: Out) -> bool:
    """K18 (ADR-038, second amendment): a model priced after its run."""
    runs_dir = _scratch() / "runs-priced-later"
    tokens = {UNPRICED: {"input": 0, "output": 100_000, "cache_write": 0, "cache_read": 0},
              record.MODEL: {"input": 0, "output": 10_000, "cache_write": 0, "cache_read": 0}}
    known = round(10_000 * record.PRICES[record.MODEL][1] / 1_000_000, 6)
    whole = round(110_000 * record.PRICES[record.MODEL][1] / 1_000_000, 6)
    _cli_record(runs_dir / "R-later", end={"result": True},
                cost={"usd": known, "unpriced_models": [UNPRICED], "tokens_by_model": tokens})
    _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
    out(f"a run that used {UNPRICED}, USD {known} known: {refused}")
    good = bool(refused) and "which takes its whole cost off the cap" in str(refused)
    with mock.patch.dict(record.PRICES, {UNPRICED: record.PRICES[record.MODEL]}):
        later = (runs.unpriced_runs(runs_dir), runs.charged(runs_dir / "R-later"),
                 runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])[1])
        out(f"its price added: unpriced {later[0]}, charged {later[1]} (USD {whole} in "
            f"all), refused {later[2]}")
        with mock.patch.object(record, "priced", lambda by_model: (0.0, [])):
            mutated = runs.charged(runs_dir / "R-later")
        # K25 (review of read-3a, fourth pass): never less than the record's cost.usd.
        few = {UNPRICED: {"input": 0, "output": 1_000, "cache_write": 0, "cache_read": 0}}
        _cli_record(runs_dir / "R-more", end={"result": True},
                    cost={"usd": 3.0, "unpriced_models": [UNPRICED], "tokens_by_model": few})
        more = runs.charged(runs_dir / "R-more")
        out(f"a run of cost.usd 3.0 whose tokens by model now price at USD "
            f"{record.priced(few)[0]}: charged {more}")
        with mock.patch.object(runs, "_repriced", lambda usd, by_model: record.priced(
                by_model)[0]):
            floorless = runs.charged(runs_dir / "R-more")
    good = good and later == ([], whole, None) and more == 3.0
    return _holds(out, "a record.priced that prices nothing", [
        f"charged {mutated}, not USD {whole}"] if mutated != whole else []) and _holds(
        out, "a runs._repriced with no floor at cost.usd", [
            f"charged {floorless}, not USD 3.0"] if floorless != 3.0 else []) and good


# ---- K13: a model with no price ------------------------------------------------------------


def unpriced(root: Path, out: Out) -> bool:
    usage = {"inputTokens": 10, "outputTokens": 20, "cacheCreationInputTokens": 0,
             "cacheReadInputTokens": 0}
    path = _plan(root, "stub-unpriced", model_usage={record.MODEL: usage, UNPRICED: usage})
    made = runs.run(root, _kits(root)[0], "R", _scratch() / "tasks", _scratch() / "runs-price",
                    reader=adapter.stub_reader(), env={"SPECFIRST_STUB_PLAN": str(path)},
                    budget=record.kept_budget("R"), name="R-unpriced")
    reasons = runs.score_reasons(made.record)
    out(f"a run that used {UNPRICED}: unpriced_models {made.record['cost']['unpriced_models']}"
        f", over_budget {made.record['over_budget']}; reasons {reasons}")
    good = reasons == [("unpriced", f"no price for {UNPRICED}")]
    runs_dir = _scratch() / "runs-price-cap"
    for name, models in (("R-a", []), ("R-b", [UNPRICED])):
        (runs_dir / name).mkdir(parents=True)
        (runs_dir / name / runs.RUN_JSON).write_text(json.dumps(
            {"arm": "R", "reader": {"adapter": "claude-code"},
             "provenance": record.provenance("fresh"),
             "cost": {"usd": 0.5, "unpriced_models": models}}), encoding="ascii")
    _, refused = runs.cap_budget(runs_dir, 25.0, record.BUDGETS["R"])
    good = good and _holds(out, "a charged run with a model of no price, under a cap of USD "
                           "25", [refused] if refused else [])
    # K19 (ADR-038, second amendment): over its turns too, the run did not end within its
    # budget: `no_end` first, as `over_budget` writes the price first.
    over = {**made.record, "over_budget": [f"no price for {UNPRICED}",
                                           "turns: 40 is over the budget of 30"]}
    first = runs.score_reasons(over)[:1]
    out(f"over its turns too: over_budget {over['over_budget']}; first reason {first}")
    good = good and first == [("no_end", "turns: 40 is over the budget of 30")]
    with mock.patch.object(runs, "_budget_reasons", lambda held, unpriced: [
            ("unpriced" if problem == unpriced else "no_end", problem) for problem in held]):
        mutated = runs.score_reasons(over)[:1]
    return _holds(out, "the order of runs._budget_reasons before the fix", [
        f"first reason {mutated}"] if mutated != first else []) and good


# ---- K14: the plants ----------------------------------------------------------------------


def plants(root: Path, out: Out) -> bool:
    from specfirst.score import rounds

    kit = _kits(root)[0]
    catalog = catalogs.load(catalogs.default_dir(root))
    task = tasks.build(root, kit, _scratch() / "tasks")
    cache = api.Cache(_scratch() / "c-preview")
    plain = api.preview(root, kit, _scratch() / "tasks", cache)
    both = api.preview(root, kit, _scratch() / "tasks", cache, fallback="free_text")
    free = api.bound_usd(api.build_request(
        task.folder, catalog, task.keys, answers.reply_schema(
            catalog, task.keys, list(tasks.DOCUMENTS)), mode=api.FREE_TEXT))
    out(f"preview: bound USD {plain['bound_usd']}; with the fallback free_text USD "
        f"{both['bound_usd']}; the fallback's own request USD {free}")
    good = free is not None and both["bound_usd"] == free > plain["bound_usd"]
    good = _holds(out, "a preview that gives the request's bound with the fallback", [
        f"the request's USD {plain['bound_usd']} is below the fallback's USD {free}"]
        if free is not None and plain["bound_usd"] < free else []) and good
    reply = api.planted_reply(kit, catalog, task.keys)
    clock = _Clock()
    runs_dir = _scratch() / "runs-api"
    made = api.run(root, kit, _scratch() / "tasks", runs_dir, api.Cache(_scratch() / "c-asks"),
                   "live", transport=api.Planted([api.planted_ok(api.planted_message(
                       reply, usage=USAGE))]), name="asked", sleep=clock.sleep, clock=clock)
    book = ledger.summary("k14", 10.0, [made.record])
    out(f"the ledger of one API run: version {book['ledger']}, problems "
        f"{ledger._kept_problems(book)}")
    good = good and ledger._kept_problems(book) == []
    good = _holds(out, "a kept ledger of version 1", ledger._kept_problems(
        {**book, "ledger": 1})) and good
    gold = sorted((item["entry"], item["unit"]) for item in reply["decisions"]
                  if item.get("status") == "asked")
    unit = gold[0][1] if gold else ""
    want = sum(1 for _, of in gold if of == unit)

    def asks_line() -> dict:
        (line,) = rounds.make(root, unit, 1, [runs_dir], kit.parent).record["lines"]
        return line["reading"]["asks"]

    found = asks_line()
    out(f"the round record of {unit} from the API run: asks {found}; gold asks {want}")
    good = good and want > 0 and found == {"given": want, "gold": want, "hits": want}
    with mock.patch.object(rounds, "asks_of", lambda run, units_of: set()):
        lost = asks_line()
    return _holds(out, "a scorer that reads no ask of an API run", [
        f"asks given {lost['given']} of {want}"] if lost["given"] != want else []) and good


def done(root: Path, out: Out) -> bool:
    folder = _STATE.get("scratch")
    cleanup()
    out(f"removed {folder}" if folder else "no scratch folder was made")
    return folder is None or not Path(str(folder)).exists()
