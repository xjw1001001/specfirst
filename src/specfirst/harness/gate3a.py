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

Each check first shows that it fails on what it is for (rule R5).
"""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.gen import gate2, splits
from specfirst.gen import kits as genkits
from specfirst.harness import (
    api,
    binding,
    canary,
    ledger,
    oracle,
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


def done(root: Path, out: Out) -> bool:
    folder = _STATE.get("scratch")
    cleanup()
    out(f"removed {folder}" if folder else "no scratch folder was made")
    return folder is None or not Path(str(folder)).exists()
