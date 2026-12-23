"""The round record: what one round of runs scored for one unit, as counts (issue #47;
docs/decisions/ADR-039.md).

ADR-016, decision 4: nothing of a dev kit's runs is committed. The round record is the one
committed form of their scores: integers, shares in whole percent, hashes of the checkout
and labels from closed lists, never a kit ID, a seed, a decision ID or a value. It is
written once, after the content check of specfirst.score.roundcheck, by

    specfirst round record --unit U --round N --runs DIR... [--kits DIR] [--out DIR]
                           [--ledger FILE]

or by the exam job (`specfirst exam record`, ADR-041), which writes every sealed round.
`round record` writes `docs/rounds/<unit>/round-<NNN>.json` and refuses when the file
exists. For each line, the kit sets of any two rounds are equal or share no kit
(ADR-046, decision 8). A record names how its kit sets are held (`conditions.kit_sets`):
a dev or test round of `round record` is held first to the ledger of kit sets outside
every checkout ("ledger": `--ledger`, specfirst.score.roundledger); a round of the exam
job by its seeds ("seeds"); a train round holds none (null). The
same runs on the same commit give the same bytes (rule R4): no clock, sorted keys,
canonical JSON.

What a round takes. A run folder holds `run.json` (the CLI reader, the stub, arms S and
C; specfirst.harness.runs; and from read-3a the API reader, specfirst.harness.api, whose
record names the adapter `api`). A folder given that is neither is read as a folder of
runs. A run is scored on its kit (found in `--kits` by its ID, or through the run's
private/kit.json) as `specfirst run score` scores it, and summed into the line of the
runs it pairs with (ADR-031, decision 3): the same input selection, arm, stage, condition,
reader adapter and model. Before that, in this order, a run is left out and counted:

    other_unit      the unit is not in the scope of its task (not counted in the record)
    kit_missing     its kit is not found
    kit_differs     its kit's kit.yaml is not the one the run read (SHA-256)
    set_unknown     the record names no input selection (a record of version 1)
    not_current     its hash of the unit, `core` or `machine` is not the checkout's; or
                    it holds a hash of a unit on the path (`conditions.path`) that is
                    not the checkout's (a unit outside its task's scope, of which it
                    holds no hash, was not given to the reader)
    failed          it has no score, as `specfirst.harness.runs.no_score` decides for
                    either reader (read-3a, ADR-038), by kind: the run's own failure (an
                    API run's, ADR-037, decision 10), else the first reason no_score gives
                    (NO_SCORE: the isolation probe, a sealed build, a canary, the task
                    folder, answers not read back, a run with no end or over its budget,
                    the command line, a rewritten tool). A run with a score is never here:
                    a problem of its output files is the scorer's to grade

The runs of a round lie on kits of one split (`conditions.split`); a mix is refused. A
sealed round names its freeze tag (`conditions.freeze`), no other round does, and is
written by the exam job; `round record` takes no freeze tag. In a round
of dev, test or sealed kits every line scores none or at least MIN_SPREAD kits (the
content check, ADR-016's amendment of read-1d).

The scores of a unit's line (PLAN.md section 9):

    reading     the gold decisions of the unit, by class: value, status, quote and span
                right of the decisions scored on each; asks of the unit (given, gold,
                hits); what was listed as unmapped (the task's whole scope: an anchor has
                no unit); the decisions a reviewer would change
    given       a person's inputs give the value of some decisions by design (ADR-031,
                point D, Q3): `tfl.output.include` by outputs.yaml; the decisions whose
                other values change the rows or the columns of an output, by the shells
                (found by mutation on the kit). They are counted apart, never in the
                reading of their line
    build       visible and twin: outputs in gold, produced, strict, lenient, waiting;
                gold cells right of the three denominators (ADR-005, decision 4); the
                parts of the outputs produced and the outputs by verdict (`parts`,
                `verdicts`; ADR-033, decision 6); the plan by variant ID (`planning`;
                ADR-033, decision 4: the runs whose plan can be read). A table family has
                the outputs of its family, a module every output of the scope. And of
                the kit: the values of gold ADaM by layer (`adam`: printed, used,
                conformance, each {right, of}; waiting; `core` null) and the gold ARD
                rows right (`ard`, with the candidate's extra rows) (ADR-046,
                decisions 1 to 3; specfirst.score.layers)
    module      for a module, the outputs its decisions reach (the kit's identifiability
                matrix: an output that reads one of them), their gold cells, and the wrong
                cells whose confirmed owner is one of its decisions
    not_scored  pending cells and waiting outputs (ADR-014); gold_quirk and no_gold
                decisions; `uncompared` and `reference` are named and empty: no producer
                is on main
    spread      over the kits of the line, only from MIN_SPREAD kits on: min, median and
                max in whole percent of the twin's cell share and the value share
    gap         the ceiling (arm C on the set docs, at the same stage, on the same kits)
                minus the line, in whole percentage points
    cost        dollars, tokens, turns, calls live, stored and retries (read-3's LEDGER
                2), refusals, runs by provenance (read-3, ADR-038: `provenance.source`;
                none for arms S and C and the stub; unknown for a record before read-3;
                replayed for a kept run, whatever its record says: `runs.provenance`)

`replay_only` is true when no scored run of arm R is fresh. `conditions.path` names each
unit whose decisions an element on the path of a gold cell of the unit reaches, over the
round's kits, with its hash in the checkout (ADR-046, decision 5; `path_of_units`).

One end-to-end row per line (ADR-046, decision 5), on the visible data and on the twin:
decisions right, ADaM printed, results, cells, outputs by verdict, units on the path;

    specfirst round show FILE...

prints them (`rows`).

`seen` (issue #37, ADR-041): of the kits a line scored, how many the checkout's seen list
(kits/seen.yaml) marks for the unit, as {seen, of} (`specfirst.gen.splits.seen_count`,
by the kits' `seed_sha256`; never a hash in the record); `seen` at most `of`, `of` at most
the line's `kits` (the content check, `roundcheck.seen_problems`).

Places named and left empty until the part that fills them is on main: `review`
(ADR-029, catalog4), `pilot_p2` (the pilot's own reproduction). `content_problems` is
the content check as site (issue #48) and exam (issue #57) call it on a record they
keep.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from specfirst import importing
from specfirst.gen import kits as genkits
from specfirst.gen import splits as seenlist
from specfirst.harness import api as apis
from specfirst.harness import outputs
from specfirst.harness import record as runrecord
from specfirst.harness import runs as runsmod
from specfirst.harness import task as tasks
from specfirst.harness import units as unit_hashes
from specfirst.machine.canonical import sha256_file
from specfirst.score import parts as partsmod

SCHEMA = "specfirst/round@0"  # standard/schemas/round.schema.json
FOLDER = ("docs", "rounds")
NAME = "round-{number:03d}.json"
MAX_ROUND = 999
MIN_SPREAD = 5  # kits: a spread is given from this many kits on (issue #47, item 7)
DATASETS = ("visible", "twin")
TOKENS = ("input", "output", "cache_write", "cache_read")
PROVENANCE = ("fresh", "replayed", "stored", "none", "unknown")
# Why a run without a failure of its own has no score: the reasons of
# `specfirst.harness.runs.score_reasons` (read-3a, ADR-038), whose first `failure_of` takes.
# A purpose other than reading is named as it is (the isolation probe). `unpriced` is
# read-3a's amendment (K13); `keys` (a second record of a key, or a key the task does not
# ask) and `no_record` (the mark of a run and no record) are read-3's second amendment of
# ADR-038; `no_record` is a name the content check knows, which no round counts: such a
# folder refuses the round (`find_runs`). A reason that is no kind here refuses the round
# (`make`; ADR-039, amendment of read-1e, point 4).
NO_SCORE = (*(purpose for purpose in runsmod.PURPOSES if purpose != "read"), "sealed",
            "canary", "task_folder", "not_read_back", "no_end", "unpriced", "keys",
            "no_record", "command", "tools")
# The failure an API run records (ADR-037, decision 10).
API_FAILURES = tuple(sorted({*apis.RETRIED, *apis.NOT_SENT, *apis.BY_STATUS.values(),
                             "spend_limit", "http_error", "refusal", "max_tokens",
                             "unexpected_stop", "invalid_response", "invalid_output",
                             # read-3a: a sealed build, no task folder (K15 of its review)
                             "sealed", "task_folder"}))
FAILURES = tuple(sorted({*NO_SCORE, *API_FAILURES}))
LEFT_OUT = ("kit_missing", "kit_differs", "set_unknown", "not_current")
# What a person's outputs.yaml states: the planned outputs (ADR-031, decision 6).
GIVEN_BY_OUTPUTS = ("tfl.output.include",)
SHELLS = "shells"
CEILING_ARM = "C"
CEILING_SET = "docs"
SPLITS = ("train", "dev", "test", "sealed")
SEALED = "sealed"
TRAIN = "train"
# How the kit sets of a round outside train are held (ADR-046, decision 8): the ledger of
# `round record --ledger`, or the seeds of the exam job (kits/seeds/, ADR-041).
KIT_SETS = ("ledger", "seeds")
EXAM_JOB = "a sealed round is written by the exam job (specfirst exam record, ADR-041)"


class RoundError(RuntimeError):
    """The round cannot be recorded."""


# ---- the runs ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Run:
    folder: Path
    record: dict
    api: bool
    kept: str | None = None  # the name of a kept run (ADR-017), whose answers are replayed

    @property
    def kit_id(self) -> str:
        return str((self.record.get("kit") or {}).get("id") or "")


def _record_of(folder: Path) -> Run | None:
    """The run of a folder: its run.json, of either reader. From read-3a (ADR-038,
    decision 3) an API run writes run.json too, and the reader's adapter says which. A
    folder with a kept run's binding file is a kept run (`runs.kept_name`)."""
    path = folder / runsmod.RUN_JSON
    if not path.is_file():
        return None
    made = json.loads(path.read_text(encoding="utf-8"))
    return Run(folder, made, unit_hashes.adapter_of(made) == "api",
               runsmod.kept_name(folder))


NO_RECORD = ("a folder holds the mark of a run of a model and no record (started.json, no "
             "run.json): its harness stopped between the reader and the record. The run "
             "may still have cost money: read-3 charges its whole budget against the cap, "
             "the most it could have cost. A round counts no run it cannot read; move the "
             "folder away or make its record first. A run moved away is in no round "
             "record: name it, and what it may have cost, in the round's report")


def _no_record(folder: Path) -> bool:
    """A folder with the mark of a run (`runs.STARTED_JSON`) and no run.json (read-3's
    `no_record`)."""
    return (folder / runsmod.STARTED_JSON).is_file() and not (
        folder / runsmod.RUN_JSON).is_file()


def find_runs(folders: Iterable[Path]) -> list[Run]:
    """The runs of the folders given: a run folder, or a folder of run folders. A folder
    that holds neither is refused; a run given twice counts once. A run folder with the
    mark of a run and no record refuses the round, given or in a folder given; the words
    name no folder, whose name may hold its kit's ID (ADR-039, amendment of read-1e,
    point 4)."""
    found: dict[Path, Run] = {}
    for folder in folders:
        if not folder.is_dir():
            raise RoundError(f"{folder}: no such folder")
        children = [] if (folder / runsmod.RUN_JSON).is_file() else [
            child for child in sorted(folder.iterdir()) if child.is_dir()]
        if _no_record(folder) or any(_no_record(child) for child in children):
            raise RoundError(NO_RECORD)
        one = _record_of(folder)
        listed = [one] if one else [_record_of(child) for child in children]
        listed = [run for run in listed if run is not None]
        if not listed:
            raise RoundError(f"{folder}: holds no run (run.json) and no folder of one")
        for run in listed:
            found.setdefault(run.folder.resolve(), run)
    return [found[key] for key in sorted(found)]


def kits_in(folder: Path | None) -> dict[str, Path]:
    """The kits of a folder by their ID (kit.yaml); one ID twice is refused."""
    if folder is None:
        return {}
    found: dict[str, Path] = {}
    for child in sorted(folder.iterdir()) if folder.is_dir() else []:
        if (child / genkits.MANIFEST).is_file():
            ident = str(genkits.read_manifest(child).get("id"))
            if ident in found:
                raise RoundError(f"{folder}: two kits have one ID")
            found[ident] = child
    return found


def kit_folder(run: Run, kits: dict[str, Path]) -> Path | None:
    if run.kit_id in kits:
        return kits[run.kit_id]
    private = run.folder / runsmod.KIT_JSON
    if private.is_file():
        named = Path(str(json.loads(private.read_text(encoding="utf-8")).get("kit") or ""))
        if named.is_dir():
            return named
    return None


def failure_kind(made: dict) -> str | None:
    """Why a run record has no score, as a kind of the round's `failed` counts; None when
    it has one. The rule is `specfirst.harness.runs.no_score`, for either reader (read-3a,
    ADR-038), so a round leaves out exactly the runs the ledger and `run repeats` leave
    out: the run's own failure, else the first of `runs.score_reasons`."""
    reasons = runsmod.score_reasons(made)
    if not reasons:
        return None
    code = reasons[0][0]
    return code[len("failed:"):] if code.startswith("failed:") else code


NO_KEYS = ("a run of arm R was recorded before ADR-038's second amendment, with no "
           "key_problems, and its folder does not give them: a round reads the keys of such "
           "a run from its task.json and its out/decisions.jsonl. A round counts no run it "
           "cannot read; make the run again, or leave its folder out and name it in the "
           "round's report")


def failure_of(run: Run) -> str | None:
    """`failure_kind` of the run's record; and for a CLI run of arm R that has a score by it
    and no `key_problems` (recorded before ADR-038's second amendment), the keys of its
    out/decisions.jsonl held to its task.json: a key twice, or one the task does not ask, is
    `keys` (i52.keys-before-amendment; ADR-039, amendment of read-3d). A run that lacks
    either file refuses the round, in words that name no folder."""
    kind, made = failure_kind(run.record), run.record
    if (kind is not None or run.api or made.get("arm") != "R"
            or made.get("key_problems") is not None):
        return kind
    out = run.folder / runsmod.WORKSPACE / tasks.OUT
    try:
        told = json.loads((run.folder / runsmod.TASK_JSON).read_text(encoding="utf-8"))
        keys = tuple((str(entry), str(unit)) for entry, unit in told["keys"])
        if not (out / "decisions.jsonl").is_file():
            raise OSError
    except (OSError, ValueError, KeyError, TypeError):
        raise RoundError(NO_KEYS) from None
    return "keys" if outputs.key_problems(out, keys) else None


def test_only_marks(manifest: dict) -> list:
    """The test-only families the manifest of a kit names (`documents.test_only`, ADR-049
    decision 4); empty for a kit of no such family."""
    marked = (manifest.get("documents") or {}).get("test_only")
    return list(marked) if isinstance(marked, list) else [marked] if marked else []


def line_key(made: dict) -> tuple:
    """What the runs of one line share (ADR-031, decision 3): the selection, the arm, the
    stage, the condition, the reader adapter and the model."""
    return (unit_hashes.selection_of(made), made.get("arm"), made.get("stage"),
            made.get("condition"), unit_hashes.adapter_of(made) or "none",
            unit_hashes.model_of(made))


KEY_FIELDS = ("selection", "arm", "stage", "condition", "adapter", "model")


# ---- counting ---------------------------------------------------------------------------


def ratio(right: int, of: int) -> dict:
    return {"right": int(right), "of": int(of)}


def whole_percent(value: Fraction) -> int:
    """A share as a whole percent, half up (rule R4: exact, never a float)."""
    return math.floor(value * 100 + Fraction(1, 2))


def median(values: list[Fraction]) -> Fraction:
    ordered = sorted(values)
    middle = len(ordered) // 2
    return ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2


def spread_of(shares: list[Fraction]) -> dict | None:
    """Min, median and max of per-kit shares in whole percent; None under MIN_SPREAD kits
    (issue #47, item 7). Never a count of one kit."""
    if len(shares) < MIN_SPREAD:
        return None
    return {"min": whole_percent(min(shares)), "median": whole_percent(median(shares)),
            "max": whole_percent(max(shares))}


def _empty_build() -> dict:
    return {"outputs": {"gold": 0, "produced": 0, "strict": 0, "lenient": 0, "waiting": 0,
                        "extra": 0},
            "cells": {"right": 0, "shared_rows": 0, "produced": 0, "of": 0},
            "parts": None, "verdicts": None, "planning": None, "adam": None, "ard": None}


def _add(into: dict, more: dict) -> None:
    """Add the integers of `more` into `into`, key by key. A None adds nothing: it stays
    None until a count comes, and a count stays when a None comes."""
    for key, value in more.items():
        if isinstance(value, dict):
            if into.get(key) is None:
                into[key] = {}
            _add(into[key], value)
        elif isinstance(value, bool) or value is None:
            into.setdefault(key, value)
        elif isinstance(value, int):
            into[key] = into.get(key, 0) + value
        elif isinstance(value, float):
            into[key] = round(into.get(key, 0.0) + value, 6)


@dataclass
class Scored:
    """What one scored run gives one unit: its counts, and its kit's share for the spread."""

    kit: str
    split: str
    archetype: str
    counts: dict
    cells_twin: tuple[int, int]
    values: tuple[int, int]


def build_counts(score, outputs: set[str] | None, extra_units: dict[str, str],
                 unit: str | None) -> dict:
    """The build counts of one dataset, over the outputs named (None: every output)."""
    found = _empty_build()
    kept = [output for output in score.outputs if outputs is None or output.output in outputs]
    made = [output for output in kept if output.produced]
    found["outputs"].update({
        "gold": sum(1 for output in kept if not output.waiting),
        "produced": len(made),
        "strict": sum(1 for output in kept if output.strict),
        "lenient": sum(1 for output in kept if output.lenient),
        "waiting": sum(1 for output in kept if output.waiting),
        "extra": sum(1 for name in score.extra_outputs
                     if unit is None or extra_units.get(name) == unit)})
    found["cells"].update({
        "right": sum(output.correct for output in kept),
        "shared_rows": sum(output.shared_row_cells for output in made),
        "produced": sum(output.gold_cells for output in made),
        "of": sum(output.gold_cells for output in kept)})
    found["parts"] = {name: {"gold": part.gold, "identical": part.identical,
                             "accepted": part.accepted_items, "differs": part.differs,
                             "extra": part.extra}
                      for name, part in partsmod.total(output.parts for output in made).items()}
    verdicts = Counter(output.verdict for output in kept)
    found["verdicts"] = {verdict: verdicts[verdict] for verdict in partsmod.VERDICTS}
    found["planning"] = planning_counts(score.planning, unit)
    found["pending"] = sum(len(output.pending) for output in kept)
    return found


def planning_counts(planning, unit: str | None) -> dict | None:
    """The plan of one build as counts (ADR-033, decision 4): the outputs of gold, those
    planned, those both have, and the missing and extra outputs by the axis they differ
    on. A table family counts the outputs of its own family (a variant's family is its
    unit); a module every output. None: the plan was not read (the decisions do not
    compile), and the line counts the plans that were."""
    from specfirst import outputid

    if planning is None:
        return None
    if unit is not None:
        planning = outputid.Planning(
            tuple(one for one in planning.gold if one.family == unit),
            tuple(one for one in planning.planned if one.family == unit))
    return {"gold": len(planning.gold), "planned": len(planning.planned),
            "matched": len(planning.matched),
            "missing_by_axis": {axis: len(names)
                                for axis, names in sorted(planning.missing_by_axis().items())},
            "extra_by_axis": {axis: len(names)
                              for axis, names in sorted(planning.extra_by_axis().items())}}


Given = set[tuple[str, str | None]]  # (decision, unit); no unit: given for every unit


def is_given(key: tuple, given: Given) -> bool:
    return (key[0], key[1]) in given or (key[0], None) in given


def reading_counts(result, unit: str, asked: set, given: Given) -> tuple[dict, dict]:
    """The reading of a unit's decisions, and of those its inputs give by design."""
    from specfirst.score.reading import DIMENSIONS

    items = [item for item in result.reading.decisions if item.key[1] == unit]
    read = [item for item in items if not is_given(item.key, given)]
    held = [item for item in items if is_given(item.key, given)]
    by_class: dict[str, dict] = {}
    for item in read:
        row = by_class.setdefault(item.gold_class or "unknown", {
            "decisions": 0, **{name: ratio(0, 0) for name in DIMENSIONS}})
        row["decisions"] += 1
        for name, mark in item.marks().items():
            if mark is not None:
                row[name]["of"] += 1
                row[name]["right"] += bool(mark)
    gold_asks = {item.key for item in items if item.gold_status == "asked"}
    mine = {key for key in asked if key[1] == unit}
    unmapped = result.reading.unmapped
    reading = {
        "decisions": len(read),
        "by_class": by_class,
        "asks": {"given": len(mine), "gold": len(gold_asks), "hits": len(mine & gold_asks)},
        "unmapped": {"given": unmapped.given, "gold": unmapped.gold, "hits": unmapped.hits},
        "to_change": sum(1 for item in read if item.value is False),
        "review": {"confirmed": None, "unconfirmed": None},
    }
    given_counts = {"decisions": len(held),
                    "value": ratio(sum(1 for item in held if item.value),
                                   sum(1 for item in held if item.value is not None))}
    return reading, given_counts


def module_counts(result, kit, unit: str, outputs_of: dict[str, str]) -> dict:
    """For a module: the outputs its decisions reach (the kit's identifiability matrix:
    the output reads one of them), their gold cells, and the wrong cells a confirmed owner
    of its decisions holds. Per dataset."""
    matrix = kit.matrix or {}
    reaches = any(item.get("read") for item in matrix.get("decisions") or []
                  if item.get("unit") == unit)
    family = matrix.get("output")
    found = {}
    for name in DATASETS:
        score = result.builds[name]
        reached = {output.output for output in score.outputs
                   if reaches and outputs_of.get(output.output) == family}
        owned = sum(1 for owner in result.owners[name]
                    if owner.output in reached and owner.confirmed is True
                    and any(key[1] == unit for key in owner.decisions))
        found[name] = {"outputs": len(reached),
                       "cells": sum(output.gold_cells for output in score.outputs
                                    if output.output in reached),
                       "owned": owned}
    return found


def provenance_of(made: dict, kept: str | None = None) -> str:
    """Where a run's answers came from (read-3, issue #40, ADR-038), as the harness reads
    it (`runs.provenance`): replayed for a kept run, whatever its record says (K16 of
    read-3a's review: a kept run is never fresh, nor its call live); else
    `provenance.source`, fresh, replayed, stored or none. A record made before read-3 has
    no field: unknown, never fresh. Its `id` is never read."""
    return runrecord.provenance_of(made, kept)["source"]


def cost_counts(made: dict, api: bool, kept: str | None = None) -> dict:
    cost = made.get("cost") or {}
    tokens = cost.get("tokens") or {}
    calls = made.get("calls") or {}
    provenance = provenance_of(made, kept)
    failed = made.get("failure") or {}
    # What its answers cost when they were made: an API run says it; a CLI run's answers
    # were all made by it.
    recorded = made.get("usd_recorded") if api else cost.get("usd")
    if api:  # read-3's LEDGER 2: calls live, stored and retries (read-2c: `replayed`)
        live, stored = int(calls.get("live") or 0), int(
            calls.get("stored", calls.get("replayed")) or 0)
    else:  # the CLI's reader made one live session, unless its answers were not fresh
        live = int(unit_hashes.adapter_of(made) == unit_hashes.DEFAULT_ADAPTER
                   and provenance in ("fresh", "unknown"))
        stored = 0
    return {
        "runs": 1,
        "usd": round(float(cost.get("usd") or 0.0), 6),
        "usd_recorded": round(float(recorded or 0.0), 6),
        "tokens": {kind: int(tokens.get(kind) or 0) for kind in TOKENS},
        "turns": int(cost.get("turns") or 0),
        "calls": {"live": live, "stored": stored,
                  "retries": int(calls.get("retries") or 0) if api else 0},
        "refusals": int(api and failed.get("kind") == "refusal"),
        "provenance": {kind: int(kind == provenance) for kind in PROVENANCE},
    }


def _rounded(cost: dict) -> dict:
    return {**cost, "usd": round(cost["usd"], 4), "usd_recorded": round(cost["usd_recorded"], 4)}


# ---- scoring a run -------------------------------------------------------------------------


def asks_of(run: Run, units_of: dict) -> set:
    """The (decision, unit) pairs a run asked, from its log of asks."""
    from specfirst.harness import oracle
    from specfirst.score.reading import ask_keys

    # Both readers log their asks (an API run from read-3a, ADR-038, decision 3).
    return ask_keys(oracle.read_asks(run.folder), units_of)


@dataclass
class Scorer:
    """One machine and one case per kit and stage, built once (specfirst.score.kit)."""

    root: Path
    prove: bool
    kits: dict[str, object] = field(default_factory=dict)
    machines: dict[str, object] = field(default_factory=dict)
    shells: dict[tuple[str, str], Given] = field(default_factory=dict)

    def kit(self, folder: Path):
        from specfirst.score import kit as kitscore

        key = str(folder.resolve())
        if key not in self.kits:
            kit = kitscore.load(folder)
            machine = kitscore.machine_of(self.root, kit)
            problems = kitscore.gold_problems(machine, kit)
            if problems:
                raise RoundError(f"a kit's gold does not build as written ({len(problems)} "
                                 "problems): the kit or the scorer is wrong, no round")
            self.kits[key], self.machines[key] = kit, machine
        return self.kits[key], self.machines[key]

    def score(self, run: Run, folder: Path):
        from specfirst.harness import outputs
        from specfirst.score import kit as kitscore
        from specfirst.score import scorer
        from specfirst.score.reading import unmapped_keys

        kit, machine = self.kit(folder)
        case = kitscore.case(kit, machine.catalog, run.record.get("stage") or "C")
        out = run.folder / runsmod.WORKSPACE / tasks.OUT
        units_of = {entry.id: entry.units for entry in machine.catalog.entries.values()}
        asked = asks_of(run, units_of)
        result = scorer.run(machine, case, outputs.read(out, "decisions.jsonl"),
                            arm=str(run.record.get("arm")), asked=asked,
                            unmapped=unmapped_keys(outputs.read(out, "unmapped.jsonl")),
                            prove=self.prove, layers=True)
        return kit, machine, case, result, asked

    def shell_given(self, kit, machine, case) -> Given:
        """The decisions whose other values change the rows or the columns of an output of
        the kit on its visible data: a shell shows them (ADR-031, point D, Q3). By
        (decision, unit): a decision of two units may change a shell for one of them."""
        from specfirst.compile import compiler
        from specfirst.score import build, scorer

        key = (kit.id, case.stage)
        if key not in self.shells:
            data, gold = scorer.staged(machine, case, "visible")
            found: Given = set()
            for record in case.gold:
                if record.get("unit") not in case.units or record.get("value") is None:
                    continue
                ident = (record["id"], record["unit"])
                for value in compiler.other_values(machine.catalog, record["id"],
                                                   record["value"]):
                    records = [r if (r["id"], r["unit"]) != ident else {**r, "value": value}
                               for r in case.gold_vector()]
                    made = machine.build(records, data, case.arms(records))
                    scored = build.score("visible", gold.grids, made.grids, made.ok,
                                         made.failure, made.not_produced)
                    if any(not (output.produced and output.rows_equal
                                and output.columns_equal) for output in scored.outputs):
                        found.add(ident)
                        break
            self.shells[key] = found
        return self.shells[key]


def given_of(selection: str, shells: Callable[[], Given]) -> Given:
    """The decisions a selection gives by design (ADR-031, point D, Q3), as (decision,
    unit); a person's outputs.yaml gives its decisions for every unit."""
    if selection == CEILING_SET or not selection:
        return set()
    names = selection.partition("/")[2].split(",")
    given: Given = ({(ident, None) for ident in GIVEN_BY_OUTPUTS} if "outputs" in names
                    else set())
    if SHELLS in names:
        given |= shells()
    return given


# ---- the record ----------------------------------------------------------------------------


@dataclass
class Made:
    """A round record, with what the content check needs to know of its kits, and the kits
    whose runs each line scored (for the ledger of kit sets; never in the record)."""

    record: dict
    kit_folders: list[Path]
    kit_sets: dict[tuple, list[str]] = field(default_factory=dict)


def unit_kind(root: Path, unit: str) -> str:
    catalog, _ = unit_hashes.pair(root)
    if unit not in catalog.units:
        raise RoundError(f"'{unit}' is not a unit of {catalog.label}")
    return str(catalog.units[unit].kind)


def conditions(root: Path, unit: str) -> dict:
    from specfirst import __version__
    from specfirst.gates import head

    catalog, house = unit_hashes.pair(root)
    commit, _ = head(root)
    return {"unit": unit_hashes.unit_hash(root, unit, catalog, house),
            "core": unit_hashes.shared_hash(root, unit_hashes.CORE),
            "machine": unit_hashes.shared_hash(root, unit_hashes.MACHINE),
            "commit": commit, "specfirst": __version__, "catalog": catalog.label,
            "house": house.label if house else None}


def path_of_units(root: Path, scorer_of: Scorer, unit: str, kind: str,
                  runs: list[tuple[Run, Path]]) -> dict[str, str]:
    """`conditions.path` (ADR-046, decision 5): each unit whose decisions an element on the
    path of a gold cell of the round's unit reaches, with its hash in the checkout, sorted.
    Over the kits of the runs and the stages they read, on both datasets: the cells of a
    table family's own outputs, of every output for a module (`layers.on_path`).

    What each decision binds is the kit's gold/spec/compile.json: the compile of its gold
    vector with the ARS elements and the parts of layout each decision sets
    (`compiler.bind_tables`). The scorer's own compile binds ADaM columns only."""
    from specfirst.gen import gold as kitgold
    from specfirst.score import kit as kitscore
    from specfirst.score import layers, scorer

    reached: set[str] = set()
    done: set[tuple[str, str]] = set()
    bound: dict[str, tuple[dict, dict]] = {}  # kit folder -> (binds, layout binds)
    for run, folder in runs:
        stage = str(run.record.get("stage") or "C")
        where = str(folder.resolve())
        if (where, stage) in done:
            continue
        done.add((where, stage))
        if where not in bound:
            spec = json.loads((folder / kitgold.SPEC / "compile.json").read_text(
                encoding="ascii"))
            bound[where] = ({(item["id"], item["unit"]): item.get("binds") or []
                             for item in spec["decisions"]},
                            {(item["id"], item["unit"]): item.get("layout") or []
                             for item in spec["decisions"]})
        binds, layout_binds = bound[where]
        kit, machine = scorer_of.kit(folder)
        case = kitscore.case(kit, machine.catalog, stage)
        outputs = None if kind == "module" else {
            str(item["id"]) for item in kit.manifest.get("outputs") or []
            if str(item.get("unit")) == unit}
        for name in DATASETS:
            _, gold = scorer.staged(machine, case, name)
            reached |= {key[1] for key in layers.on_path(gold, binds, layout_binds, outputs)}
    catalog, house = unit_hashes.pair(root)
    return {name: unit_hashes.unit_hash(root, name, catalog, house) for name in sorted(reached)}


def make(root: Path, unit: str, number: int, folders: Iterable[Path],
         kits_dir: Path | None = None, freeze: str | None = None, *,
         kit_sets: str | None = None, allow_test_only: bool = False) -> Made:
    """The round record of a unit from the runs of the folders given. The runs lie on
    kits of one split; a sealed round names its freeze tag (`freeze`). `kit_sets` says how
    the kit sets of a round outside train are held (KIT_SETS): a dev or test round needs
    one, a sealed round needs "seeds", a train round's is null whatever is given. A sealed
    round with a kit of a test-only family is refused unless `allow_test_only`, which only
    the gate exam-2 passes, for its throwaway round (ADR-041, amendment of read-3d)."""
    if kit_sets is not None and kit_sets not in KIT_SETS:
        raise RoundError("kit_sets is 'ledger' or 'seeds' (ADR-046, decision 8)")
    if not 0 <= number <= MAX_ROUND:
        raise RoundError(f"a round is a number from 0 to {MAX_ROUND}, not {number}")
    kind = unit_kind(root, unit)
    held = conditions(root, unit)
    kits = kits_in(kits_dir)
    scorer_of = Scorer(root, prove=kind == "module")
    left = Counter({name: 0 for name in LEFT_OUT})
    failed: Counter = Counter()
    total_cost: dict = {}
    lines: dict[tuple, dict] = {}
    per_kit: dict[tuple, dict[str, dict]] = {}  # line -> kit -> {cells_twin, values}
    kits_seen: dict[str, tuple[str, str]] = {}
    kit_seeds: dict[str, str] = {}  # kit ID -> its seed_sha256, for the seen list
    splits: dict[str, str] = {}  # kit folder -> its split, of every run past kit_differs
    fresh_r = 0  # scored runs of arm R whose answers were fresh
    # Every kit folder the round names: what the content check holds the record against.
    known: dict[str, Path] = {str(path.resolve()): path for path in kits.values()}
    current: list[tuple[Run, Path]] = []  # the runs with the checkout's own hashes
    for run in find_runs(folders):
        made = run.record
        scope = (made.get("task") or {}).get("units") or []
        if unit not in scope:
            continue
        kind_failed = failure_of(run)
        if kind_failed is not None and kind_failed not in FAILURES:
            # Fail closed (ADR-039, amendment of read-1e, point 4): a reason no kind of
            # FAILURES would be counted nowhere. Its words name neither it nor the run.
            raise RoundError("a run has a reason for no score that is no kind a round counts "
                             "(rounds.FAILURES): a round would hold it nowhere; the kind "
                             "comes into rounds.NO_SCORE with a plant first")
        _add(total_cost, cost_counts(made, run.api, run.kept))
        folder = kit_folder(run, kits)
        if folder is None:
            left["kit_missing"] += 1
            continue
        known[str(folder.resolve())] = folder
        if sha256_file(folder / genkits.MANIFEST) != (made.get("kit") or {}).get(
                "kit_yaml_sha256"):
            left["kit_differs"] += 1
            continue
        where = str(folder.resolve())
        if where not in splits:
            if importing.no_gold(folder):
                raise RoundError(importing.no_gold(folder))
            manifest = genkits.read_manifest(folder)
            splits[where] = str(manifest.get("split"))
            if len(set(splits.values())) > 1:
                raise RoundError(f"the runs of {unit} lie on kits of the splits "
                                 f"{', '.join(sorted(set(splits.values())))}: a round "
                                 "holds the runs of one split")
            if splits[where] == SEALED and kit_sets != "seeds":
                raise RoundError(EXAM_JOB + ", which holds its kit sets by its seeds")
            if splits[where] != TRAIN and kit_sets is None:
                raise RoundError("a dev or test round names how its kit sets are held: "
                                 "kit_sets 'ledger' (round record --ledger) or 'seeds' "
                                 "(the exam job) (ADR-046, decision 8)")
            if (splits[where] == SEALED) != bool(freeze):
                raise RoundError("a sealed round names its freeze tag, and "
                                 f"only a sealed round does; these runs are on "
                                 f"{splits[where]} kits")
            marked = test_only_marks(manifest)
            if splits[where] == SEALED and marked and not allow_test_only:
                raise RoundError("a kit of the round is of the test-only family "
                                 f"{marked[0]}: no sealed round counts it (ADR-041)")
        if not unit_hashes.selection_of(made):
            left["set_unknown"] += 1
            continue
        if ((made.get("units") or {}).get(unit) != held["unit"]
                or made.get(unit_hashes.CORE) != held["core"]
                or made.get(unit_hashes.MACHINE) != held["machine"]):
            left["not_current"] += 1
            continue
        current.append((run, folder))
    units_on_path = path_of_units(root, scorer_of, unit, kind, current)
    for run, folder in current:
        made = run.record
        if any(name in (made.get("units") or {}) and made["units"][name] != value
               for name, value in units_on_path.items()):
            left["not_current"] += 1  # a unit on the path changed since the run
            continue
        key = line_key(made)
        line = lines.setdefault(key, {"runs": 0, "failed": {}, "cost": {}})
        _add(line["cost"], cost_counts(made, run.api, run.kept))
        kind_failed = failure_of(run)
        if kind_failed:
            failed[kind_failed] += 1
            line["failed"][kind_failed] = line["failed"].get(kind_failed, 0) + 1
            continue
        kit, machine, case, result, asked = scorer_of.score(run, folder)
        fresh_r += made.get("arm") == "R" and provenance_of(made, run.kept) == "fresh"
        kits_seen[kit.id] = (str(kit.manifest.get("split")), str(kit.manifest.get("archetype")))
        kit_seeds[kit.id] = str(kit.manifest.get("seed_sha256"))
        outputs_of = {str(item["id"]): str(item["unit"])
                      for item in kit.manifest.get("outputs") or []}
        given = given_of(str(key[0]), lambda kit=kit, machine=machine, case=case:
                         scorer_of.shell_given(kit, machine, case))
        reading, given_counts = reading_counts(result, unit, asked, given)
        family = None if kind == "module" else {name for name, of in outputs_of.items()
                                                if of == unit}
        builds = {name: build_counts(result.builds[name], family, outputs_of,
                                     None if kind == "module" else unit)
                  for name in DATASETS}
        for name in DATASETS:  # ADaM by layer and the results, of the kit (ADR-046, 1 to 3)
            builds[name].update(result.layers[name])
        pending = sum(builds[name].pop("pending") for name in DATASETS)
        counted = {"runs": 1, "reading": reading, "build": builds,
                   "not_scored": {"pending": pending,
                                  "waiting": sum(builds[name]["outputs"]["waiting"]
                                                 for name in DATASETS),
                                  "gold_quirk": sum(row["decisions"] for name, row in
                                                    reading["by_class"].items()
                                                    if name == "gold_quirk"),
                                  "no_gold": sum(row["decisions"] for name, row in
                                                 reading["by_class"].items()
                                                 if name == "no_gold"),
                                  "uncompared": None, "reference": None}}
        if given:
            counted["given"] = given_counts
        if kind == "module":
            counted["module"] = module_counts(result, kit, unit, outputs_of)
        _add(line, counted)
        values = sum(row["value"]["right"] for row in reading["by_class"].values()), sum(
            row["value"]["of"] for row in reading["by_class"].values())
        cells = builds["twin"]["cells"]
        share = per_kit.setdefault(key, {}).setdefault(kit.id, {"cells": [0, 0],
                                                                "values": [0, 0]})
        share["cells"][0] += cells["right"]
        share["cells"][1] += cells["of"]
        share["values"][0] += values[0]
        share["values"][1] += values[1]
    ceiling = _ceilings(per_kit)
    seen_rows = seenlist.load(root)  # not `rows`: the function of `round show`
    record_lines = [_line(key, line, per_kit.get(key, {}), ceiling, kind,
                          seen_of(seen_rows, unit,
                                  [kit_seeds[ident] for ident in per_kit.get(key, {})]))
                    for key, line in sorted(lines.items(), key=lambda item: json.dumps(
                        item[0], sort_keys=True))]
    if not splits:
        raise RoundError(f"no run of {unit} has its kit: a round has a split, no record")
    split = next(iter(splits.values()))
    held = {**held, "split": split, "freeze": freeze or None,
            "kit_sets": None if split == TRAIN else kit_sets, "path": units_on_path}
    left_out = {**dict(left), "failed": dict(sorted(failed.items())),
                "kits_without_run": (sum(1 for ident, path in kits.items()
                                         if ident not in kits_seen and str(
                                             genkits.read_manifest(path).get("split")) == split)
                                     if kits_dir is not None else None)}
    by_split = Counter(split for split, _ in kits_seen.values())
    by_archetype = Counter(archetype for _, archetype in kits_seen.values())
    record = {
        "schema": SCHEMA,
        "unit": unit,
        "kind": kind,
        "round": number,
        "conditions": held,
        "kits": {"count": len(kits_seen), "by_split": dict(sorted(by_split.items())),
                 "by_archetype": dict(sorted(by_archetype.items()))},
        "lines": record_lines,
        "ceiling": {stage: {"kits": len(kits_of), "values": ratio(*_sum(kits_of, "values")),
                            "cells_twin": ratio(*_sum(kits_of, "cells")), "pilot_p2": None}
                    for stage, kits_of in sorted(ceiling.items())},
        "left_out": left_out,
        "cost": _rounded(_cost_total(total_cost)),
        "replay_only": fresh_r == 0,
    }
    return Made(record, [known[name] for name in sorted(known)],
                {key: sorted(kits_of) for key, kits_of in per_kit.items()})


def _sum(kits_of: dict[str, dict], name: str) -> tuple[int, int]:
    return (sum(item[name][0] for item in kits_of.values()),
            sum(item[name][1] for item in kits_of.values()))


def _ceilings(per_kit: dict[tuple, dict[str, dict]]) -> dict[str, dict[str, dict]]:
    """Per stage, per kit: arm C on the set docs, summed over its lines."""
    found: dict[str, dict[str, dict]] = {}
    for key, kits_of in per_kit.items():
        selection, arm, stage = key[0], key[1], key[2]
        if arm != CEILING_ARM or selection != CEILING_SET:
            continue
        into = found.setdefault(str(stage), {})
        for ident, item in kits_of.items():
            have = into.setdefault(ident, {"cells": [0, 0], "values": [0, 0]})
            for name in ("cells", "values"):
                have[name][0] += item[name][0]
                have[name][1] += item[name][1]
    return found


def _share(pairs: Iterable[list[int]]) -> Fraction | None:
    right = of = 0
    for one, two in pairs:
        right, of = right + one, of + two
    return Fraction(right, of) if of else None


def seen_of(rows: list[dict], unit: str, kit_sha256s: Iterable[str]) -> dict:
    """Of the kits of a line, how many the seen list marks for the unit (issue #37)."""
    seen, of = seenlist.seen_count(rows, unit, kit_sha256s)
    return {"seen": seen, "of": of}


def _line(key: tuple, line: dict, kits_of: dict[str, dict], ceiling: dict, kind: str,
          seen: dict) -> dict:
    shown = dict(zip(KEY_FIELDS, key, strict=True))
    found = {**shown, "runs": line.get("runs", 0), "kits": len(kits_of),
             "failed": dict(sorted((line.get("failed") or {}).items()))}
    for name in ("reading", "build", "not_scored"):
        found[name] = line.get(name)
    found["given"] = line.get("given") if shown["selection"] != CEILING_SET else None
    found["module"] = line.get("module") if kind == "module" else None
    cells = [Fraction(*item["cells"]) for item in kits_of.values() if item["cells"][1]]
    values = [Fraction(*item["values"]) for item in kits_of.values() if item["values"][1]]
    spread = {"cells_twin_pct": spread_of(cells), "values_pct": spread_of(values)}
    found["spread"] = ({"kits": len(kits_of), **spread}
                       if any(value is not None for value in spread.values()) else None)
    found["gap"] = None
    top = ceiling.get(str(shown["stage"])) or {}
    if shown["arm"] != CEILING_ARM and kits_of and set(kits_of) <= set(top):
        gap = {}
        for name, field_name in (("values", "values_pts"), ("cells", "cells_twin_pts")):
            ours = _share(item[name] for item in kits_of.values())
            theirs = _share(top[ident][name] for ident in kits_of)
            gap[field_name] = (None if ours is None or theirs is None
                               else whole_percent(theirs) - whole_percent(ours))
        found["gap"] = gap
    found["cost"] = _rounded(_cost_total(line.get("cost") or {}))
    found["seen"] = seen
    return found


def _cost_total(cost: dict) -> dict:
    empty = {"runs": 0, "usd": 0.0, "usd_recorded": 0.0,
             "tokens": {kind: 0 for kind in TOKENS}, "turns": 0,
             "calls": {"live": 0, "stored": 0, "retries": 0}, "refusals": 0,
             "provenance": {kind: 0 for kind in PROVENANCE}}
    _add(empty, cost)
    return empty


# ---- writing ---------------------------------------------------------------------------------


def path_of(out: Path, unit: str, number: int) -> Path:
    return out / unit / NAME.format(number=number)


def text_of(record: dict) -> str:
    """The canonical text of a record: sorted keys, indent 1, ASCII, a last line break."""
    return json.dumps(record, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


def write(root: Path, made: Made, out: Path | None = None) -> Path:
    """Write a round record once, after the content check (specfirst.score.roundcheck)."""
    from specfirst.score import roundcheck

    out = out or root.joinpath(*FOLDER)
    record = made.record
    target = path_of(out, str(record["unit"]), int(record["round"]))
    if target.exists():
        raise RoundError(f"{target.relative_to(out).as_posix()} exists: a round record is "
                         "written once")
    secrets = roundcheck.secrets_of(root, made.kit_folders)
    problems = roundcheck.problems(root, record, secrets)
    if problems:
        raise RoundError("the content check refuses the record: " + "; ".join(problems))
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "x", encoding="ascii", newline="\n") as handle:
        handle.write(text_of(record))
    return target


def content_problems(record: dict) -> list[str]:
    """The content check of a round record (ADR-039, decision 7): one plain line per
    problem, none when it passes. Its hashes are held to their form; the writer also holds
    them to the checkout and every string to the kits of the round
    (specfirst.score.roundcheck.problems). No line repeats a string it refuses."""
    from specfirst.paths import repo_root
    from specfirst.score import roundcheck

    return roundcheck.problems(repo_root(), record, strict=False)


def changed_outside(root: Path) -> list[str]:
    """What the checkout changes outside docs/rounds/ against its commit: a record written
    into the checkout names the commit, so it is written on a tree that is that commit."""
    import os
    import subprocess

    from specfirst.paths import git_env

    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--",
                           ".", ":(exclude)" + "/".join(FOLDER)],
                          cwd=root, capture_output=True, text=True,
                          env={**os.environ, **git_env(root)})
    if done.returncode:
        return [f"git status: {done.stderr.strip()}"]
    return [line[3:] for line in done.stdout.splitlines() if line.strip()]


# ---- the command -----------------------------------------------------------------------------


def summary(record: dict) -> list[str]:
    """The lines a person reads: each line of runs with its headline counts."""
    shown = [f"round {record['round']:03d} of {record['unit']} ({record['kind']}): "
             f"{record['kits']['count']} {record['conditions']['split']} kits, "
             f"{len(record['lines'])} lines"]
    for line in record["lines"]:
        values = [row["value"] for row in line["reading"]["by_class"].values()] if line[
            "reading"] else []
        cells = (line["build"] or {}).get("twin", {}).get("cells") or {"right": 0, "of": 0}
        shown.append(
            f"  {line['selection']:<34} {line['arm']} {line['stage']} {line['condition']:<7} "
            f"{line['adapter']:<11} runs {line['runs']:>3}  values "
            f"{sum(v['right'] for v in values)}/{sum(v['of'] for v in values)}  twin cells "
            f"{cells['right']}/{cells['of']}"
            + (f"  failed {line['failed']}" if line["failed"] else ""))
    left = {key: value for key, value in record["left_out"].items() if value}
    shown.append(f"  left out: {left or 'none'}; cost USD {record['cost']['usd']}")
    return shown


def _of(item: dict | None) -> str:
    return f"{item['right']}/{item['of']}" if item else "-"


def rows(record: dict) -> list[str]:
    """One end-to-end row per line, on the visible data and on the twin (ADR-046, decision
    5): decisions right (value right, of the decisions scored), ADaM printed, results
    (with the candidate's extra rows), cells (of all gold cells), outputs by verdict; then
    the units on the path with the first twelve digits of their hash."""
    shown = [f"round {record['round']:03d} of {record['unit']} ({record['kind']}), "
             f"{record['conditions']['split']}: one end-to-end row per line"]
    for line in record["lines"]:
        shown.append(f"  {line['selection']} {line['arm']} {line['stage']} {line['condition']} "
                     f"{line['adapter']} {line['model'] or '-'}: runs {line['runs']}")
        if not line["build"]:
            shown.append("    no run scored")
            continue
        values = [row["value"] for row in (line["reading"] or {}).get("by_class", {}).values()]
        decided = {"right": sum(v["right"] for v in values), "of": sum(v["of"] for v in values)}
        for name in DATASETS:
            build = line["build"][name]
            verdicts = build.get("verdicts") or {}
            ard = build.get("ard")
            shown.append(
                f"    {name:<7}  decisions {_of(decided)}  ADaM printed "
                f"{_of((build.get('adam') or {}).get('printed'))}  results {_of(ard)}"
                + (f" (+{ard['extra']})" if ard and ard["extra"] else "")
                + f"  cells {_of(build['cells'])}  outputs "
                + (", ".join(f"{verdict} {verdicts.get(verdict, 0)}"
                             for verdict in partsmod.VERDICTS) if verdicts else "-"))
    path = record["conditions"].get("path") or {}
    shown.append("  units on the path: " + (", ".join(
        f"{name} {value[:12]}" for name, value in sorted(path.items())) or "none"))
    return shown


def main(root: Path, argv: list[str], echo: Callable[[str], None] = print) -> int:
    import argparse

    from specfirst.score import roundcheck, roundledger

    parser = argparse.ArgumentParser(
        prog="specfirst round",
        description="The round record (issue #47, ADR-039): counts only, written once.")
    actions = parser.add_subparsers(dest="action", required=True)
    p_record = actions.add_parser(
        "record", help="score the runs of a round on their kits and write the record once")
    p_record.add_argument("--unit", required=True)
    p_record.add_argument("--round", type=int, required=True, dest="number")
    p_record.add_argument("--runs", type=Path, nargs="+", required=True,
                          help="run folders, or folders of run folders")
    p_record.add_argument("--kits", type=Path, help="the folder of the round's kits")
    p_record.add_argument("--out", type=Path,
                          help="write here, not into the checkout's docs/rounds/")
    p_record.add_argument("--freeze", help=argparse.SUPPRESS)  # refused: the exam job's
    p_record.add_argument("--ledger", type=Path,
                          help="the ledger of kit sets, outside every checkout (a dev or test "
                               "round; ADR-046, decision 8)")
    p_check = actions.add_parser(
        "check", help="hold every committed round file to its name, the schema, the closed "
                      "lists and the history of git")
    p_check.add_argument("--ledger", type=Path,
                         help="also hold the ledger of kit sets to the committed rounds")
    p_show = actions.add_parser(
        "show", help="print one end-to-end row per line of round records (ADR-046)")
    p_show.add_argument("files", type=Path, nargs="+", help="round record files")
    args = parser.parse_args(argv)
    if args.action == "show":
        failed = 0
        for path in args.files:
            try:
                record = json.loads(path.read_text(encoding="ascii"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
                echo(f"round show: {path.name}: not a round record ({type(error).__name__})")
                failed += 1
                continue
            found = roundcheck.problems(root, record, strict=False)
            if found:  # what the check refuses is never printed
                echo(f"round show: {path.name}: the content check refuses it "
                     f"({len(found)} problems; specfirst round check)")
                failed += 1
                continue
            for line in rows(record):
                echo(line)
        return 1 if failed else 0
    if args.action == "check":
        found = roundcheck.committed_problems(root)
        if args.ledger is not None:
            found += roundledger.check(args.ledger, roundledger.committed(root))
        for problem in found:
            echo(f"  {problem}")
        echo(f"round check: {len(found)} problems")
        return 1 if found else 0
    if args.freeze is not None:
        echo(f"round record: {EXAM_JOB}; round record takes no --freeze")
        return 1
    if args.out is None:
        changed = changed_outside(root)
        if changed:
            echo("round record: the checkout changes files outside docs/rounds/ (first: "
                  f"{changed[0]}); commit them first, the record names the commit")
            return 1
    try:
        made = make(root, args.unit, args.number, args.runs, args.kits, kit_sets="ledger")
        refused, note = roundledger.before_write(root, args.ledger, made.record,
                                                 made.kit_sets, roundledger.committed(root))
        if refused:
            raise RoundError("the ledger of kit sets refuses the round: " + "; ".join(refused))
        written = write(root, made, args.out)
        if roundledger.holds(made.record):
            roundledger.append(args.ledger, str(made.record["unit"]),
                               str(made.record["conditions"]["split"]),
                               int(made.record["round"]), made.kit_sets)
    except (RoundError, roundledger.LedgerError) as error:
        echo(f"round record: {error}")
        return 1
    if note:
        echo(f"round record: {note}")
    for line in summary(made.record):
        echo(line)
    shown = written.relative_to(root).as_posix() if args.out is None else written.name
    echo(f"written: {shown}")
    return 0
