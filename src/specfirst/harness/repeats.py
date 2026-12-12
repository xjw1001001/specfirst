"""The spread of fresh runs, and when it shows a difference between conditions (issue
#40; docs/decisions/ADR-038.md).

A model's answers do not repeat: one run of a kit under a condition is one draw, and a
difference between two conditions that is smaller than the spread of one of them is
noise (Bouthillier et al., "Accounting for Variance in Machine Learning Benchmarks",
MLSys 2021). A condition is therefore scored by its fresh runs, at least MIN_RUNS of
each kit:

    line        the runs that pair but for their kit and condition: arm, stage, reader,
                model, input selection, core, machine and unit hashes (units.pairing),
                and the reader's version: the CLI's, or the API adapter's with its
                answer mode (a labelled free-text fallback is another line)
    counted     a run whose provenance is `fresh`, read from its folder (a kept run is
                `replayed`: `runs.provenance`), that has a score (`runs.no_score`: not
                failed, not the isolation probe, nothing sealed opened, no canary hit, a
                clean task folder, every answer read back, an end within its budget, a
                price for every model it used, no key the task does not ask and no key
                twice, the deny rules in force, no tool rewritten)
    left out    every other run, by reason: not fresh (replayed, stored, none, unknown),
                failed:<kind>, probe, sealed, canary, task_folder, not_read_back, no_end,
                unpriced, keys, command, tools, kit_missing, kit_differs, no_gold; and
                no_record, a folder that holds the mark of a run of a model and no record
                (`runs.STARTED_JSON`: its harness stopped before the record; ADR-038,
                second amendment), on a line of its own; a condition with no counted run
                is named, and is no condition of the line
    per kit     for each dimension of the reading score (value, status, quote, span) in
                total, by class and by unit, the right count of each counted run: its
                mean, lowest and highest; the count it is scored on is the kit's
    the set     the kits of the line that every condition has at least MIN_RUNS counted
                runs of; a kit with fewer is named, and left out of the set
    spread      over the set: the sums of the means, of the lowest and of the highest
                (a range never narrower than that of the totals of any one repeat)
    difference  between two conditions only when their ranges on the set do not
                overlap: the lowest of one above the highest of the other; else "no
                difference shown"
    changing    a decision whose record (value, status, where it came from) is not the
                same in every counted run of its kit and condition, counted by unit and
                by class; the values are withheld (ADR-016)
    cost        per counted run: mean and range in USD (what the answer cost when it was
                made: `usd_recorded` of an API run, `cost.usd` of a CLI run)
    seen        per unit of the line, how many kits of the set the checkout's seen list
                (kits/seen.yaml) marks for that unit, by the seed_sha256 of each kit
                (`splits.seen_count`; issue #37, PLAN.md 6.7, ADR-041 decision 8): every
                score line of a unit says "seen k of n kits"

Every line of a report names the provenance of the runs it read. Nothing here calls a
model or spends anything.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from specfirst.gen import kits as genkits
from specfirst.gen import splits
from specfirst.harness import record, runs
from specfirst.harness import units as unit_hashes
from specfirst.machine.canonical import json_text, sha256_file

MIN_RUNS = 3
DIMENSIONS = ("value", "status", "quote", "span")
BY = ("total", "class", "unit")


@dataclass
class Draw:
    """One run, as the spread reads it."""

    run: str
    kit: str
    condition: str
    line: tuple
    source: str  # the provenance of its answers
    left_out: str | None = None  # why it is not counted; None: counted
    marks: dict[tuple[str, str, str], tuple[int, int]] = field(default_factory=dict)
    given: dict[tuple[str, str], tuple[str, str]] = field(default_factory=dict)
    usd: float = 0.0
    seed: str = ""  # the seed_sha256 of its kit, for the seen list; "": none known


def version_of(made: dict) -> str:
    """The version of the reader of a run: the API adapter's with its answer mode (a
    change of the prompt, the parameters or the read of an answer is a new adapter
    version; a labelled free-text fallback is another mode), or the CLI's."""
    if unit_hashes.adapter_of(made) == "api":
        block = made.get("api") if isinstance(made.get("api"), dict) else {}
        return f"{block.get('adapter_version')} {block.get('answer_mode')}"
    return f"cli {(made.get('reader') or {}).get('cli_version')}"


def line_of(made: dict) -> tuple:
    """What the runs of one line share (units.pairing, and the reader's version), but
    the kit and the condition."""
    return (made.get("arm"), made.get("stage"), unit_hashes.adapter_of(made),
            unit_hashes.model_of(made), json_text(unit_hashes.selection_of(made)),
            made.get(unit_hashes.CORE), made.get(unit_hashes.MACHINE),
            json_text(made.get("units") if isinstance(made.get("units"), dict) else None),
            version_of(made))


def why_left_out(made: dict, given: dict | None = None) -> str | None:
    """Why a run is not counted among the fresh runs of its kit and condition. `given`
    is its provenance as read from its folder (`runs.provenance`: a kept run is
    `replayed`, whatever its record says); without it, its record's."""
    source = (given or record.provenance_of(made))["source"]
    if source != "fresh":
        return f"not fresh: {source}"
    reasons = runs.score_reasons(made)
    return reasons[0][0] if reasons else None


def usd_of(made: dict) -> float:
    if "usd_recorded" in made:
        return float(made.get("usd_recorded") or 0.0)
    return float((made.get("cost") or {}).get("usd") or 0.0)


def marks_of(reading: object) -> dict[tuple[str, str, str], tuple[int, int]]:
    """Right and scored, per dimension, in total, by class and by unit, of a Reading."""
    found = {("total", "", dimension): reading.total(dimension) for dimension in DIMENSIONS}
    for by in ("class", "unit"):
        for row in reading.counts(by):
            found.update({(by, str(row[by]), dimension): (row[dimension], row[f"{dimension}_of"])
                          for dimension in DIMENSIONS})
    return found


def given_of(reading: object) -> dict[tuple[str, str], tuple[str, str]]:
    """Per decision of the scope: its gold class and what the run gave for it (value,
    status, where the record came from), as canonical text; never printed."""
    return {tuple(item.key): (item.gold_class, json_text(
        {"value": item.value_given, "status": item.status, "source": item.source}))
        for item in reading.decisions}


def draw(made: dict, reading: object | None, left_out: str | None = None,
         given: dict | None = None) -> Draw:
    """A run as the spread reads it, from its record, its provenance as read from its
    folder (`given`) and its reading score."""
    given = given or record.provenance_of(made)
    left_out = left_out or why_left_out(made, given)
    counted = left_out is None and reading is not None
    return Draw(run=str(made.get("run")), kit=str((made.get("kit") or {}).get("id")),
                condition=str(made.get("condition")), line=line_of(made),
                source=given["source"], left_out=left_out,
                marks=marks_of(reading) if counted else {},
                given=given_of(reading) if counted else {}, usd=usd_of(made))


def run_folders(folders: Iterable[Path]) -> list[Path]:
    """The run folders under the folders given: a folder of runs, or a round's folder."""
    found: set[Path] = set()
    for folder in folders:
        found.update(path.parent for path in folder.glob(f"*/{runs.RUN_JSON}"))
        found.update(path.parent for path in folder.glob(f"*/*/{runs.RUN_JSON}"))
    return sorted(found)


def marked_folders(folders: Iterable[Path]) -> list[Path]:
    """The folders under the folders given that hold the mark of a run of a model and no
    record (`runs.STARTED_JSON`, no run.json): a run whose harness stopped before its
    record (review of read-3a, third pass, K17)."""
    found: set[Path] = set()
    for folder in folders:
        for pattern in (f"*/{runs.STARTED_JSON}", f"*/*/{runs.STARTED_JSON}"):
            found.update(path.parent for path in folder.glob(pattern)
                         if not (path.parent / runs.RUN_JSON).exists())
    return sorted(found)


def no_record(folder: Path) -> Draw:
    """A folder with a mark and no record, left out as `no_record`. The mark names the
    arm and the reader's adapter, not the line of the run, so it stands on a line of its
    own. It is a run of a model (the mark is written for no other), so `fresh`. A mark cut
    short (its harness stopped while writing it) names nothing; the folder is listed all
    the same (review of read-3a, fourth pass, K24)."""
    try:
        mark = json.loads((folder / runs.STARTED_JSON).read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
        mark = {}
    mark = mark if isinstance(mark, dict) else {}
    made = {"run": folder.name, "arm": mark.get("arm"),
            "reader": {"adapter": mark.get("adapter")}}
    return draw(made, None, "no_record", record.provenance("fresh"))


def collect(root: Path, folders: Iterable[Path], kits_dir: Path) -> list[Draw]:
    """Every run under `folders`, scored on its kit in `kits_dir` when it is counted, and
    every folder with a mark and no record (`no_record`)."""
    folders = list(folders)
    kits: dict[str, Path] = {}
    seeds: dict[str, str] = {}
    for path in sorted(kits_dir.iterdir()):
        if (path / genkits.MANIFEST).is_file():
            manifest = genkits.read_manifest(path)
            kits[manifest["id"]] = path
            seeds[manifest["id"]] = str(manifest.get("seed_sha256") or "")
    built: dict[str, tuple] = {}
    found = []
    for folder in run_folders(folders):
        made = json.loads((folder / runs.RUN_JSON).read_text(encoding="utf-8"))
        given = runs.provenance(folder, made)
        left_out = why_left_out(made, given)
        kit_id = (made.get("kit") or {}).get("id")
        reading = None
        if left_out is None:
            kit_dir = kits.get(kit_id)
            if kit_dir is None:
                left_out = "kit_missing"
            elif (sha256_file(kit_dir / genkits.MANIFEST)
                  != (made.get("kit") or {}).get("kit_yaml_sha256")):
                left_out = "kit_differs"
            else:
                if kit_id not in built:
                    built[kit_id] = runs.machine_for(root, kit_dir)
                kit, machine, problems = built[kit_id]
                if problems:
                    left_out = "no_gold"
                else:
                    reading = runs.reading_of(folder, made, kit, machine)
        found.append(draw(made, reading, left_out, given))
        found[-1].seed = seeds.get(str(kit_id), "")
    found += [no_record(folder) for folder in marked_folders(folders)]
    return found


@dataclass
class Spread:
    """The right counts of one dimension over the set: mean, lowest, highest, out of."""

    mean: float
    low: int
    high: int
    of: int

    def text(self) -> str:
        return f"mean {self.mean:.1f}, range {self.low} to {self.high} of {self.of}"


def spread(per_kit: Iterable[list[tuple[int, int]]]) -> Spread:
    """The spread over kits, from the (right, of) of the counted runs of each kit."""
    mean = low = high = of = 0
    for marks in per_kit:
        rights = [right for right, _ in marks]
        mean += sum(rights) / len(rights)
        low += min(rights)
        high += max(rights)
        of += max(scored for _, scored in marks)
    return Spread(round(mean, 6), low, high, of)


def difference(first: Spread, second: Spread) -> int:
    """1 when the first is shown above the second, -1 below, 0 when no difference is
    shown: their ranges overlap."""
    if first.low > second.high:
        return 1
    if second.low > first.high:
        return -1
    return 0


def _per_kit(groups: dict[tuple[str, str], list[Draw]], condition: str, the_set: list[str],
             key: tuple[str, str, str]) -> list[list[tuple[int, int]]]:
    """The (right, of) of the counted runs of each kit of the set that scores `key` (a
    class or a unit a kit's gold lacks is not scored on it)."""
    found = []
    for kit in the_set:
        marks = [item.marks[key] for item in groups[(condition, kit)] if key in item.marks]
        if marks:
            found.append(marks)
    return found


def _changing(draws: list[Draw]) -> tuple[Counter, Counter, int, int]:
    """Decisions whose record is not the same in every counted run of their kit, by unit
    and by class; and how many decisions were read in all."""
    by_unit: Counter = Counter()
    by_class: Counter = Counter()
    changed = read = 0
    keys = sorted({key for item in draws for key in item.given})
    for key in keys:
        seen = {item.given[key][1] for item in draws if key in item.given}
        read += 1
        if len(seen) > 1:
            changed += 1
            by_unit[key[1]] += 1
            by_class[next(item.given[key][0] for item in draws if key in item.given)] += 1
    return by_unit, by_class, changed, read


def summary(draws: Iterable[Draw], rows: Iterable[dict] = ()) -> list[dict]:
    """One summary per line: its runs by provenance and reason, its set of kits, the
    spread of every dimension per condition, the differences shown, the decisions that
    change, the cost, and per unit how many kits of the set `rows` (the seen list) marks."""
    rows = list(rows)
    lines: dict[tuple, list[Draw]] = defaultdict(list)
    for item in draws:
        lines[item.line].append(item)
    found = []
    for line, items in sorted(lines.items(), key=lambda pair: json_text(list(pair[0]))):
        counted = [item for item in items if item.left_out is None]
        # The conditions of a line are those of its counted runs: a condition read only by
        # runs left out (a replay folder given beside a live one) is named, and does not
        # empty the set of the others (review of read-3a, K10).
        conditions = sorted({item.condition for item in counted})
        uncounted = sorted({item.condition for item in items} - set(conditions))
        groups: dict[tuple[str, str], list[Draw]] = defaultdict(list)
        for item in counted:
            groups[(item.condition, item.kit)].append(item)
        kits = sorted({item.kit for item in items})
        short = {(condition, kit): len(groups.get((condition, kit), []))
                 for condition in conditions for kit in kits
                 if len(groups.get((condition, kit), [])) < MIN_RUNS}
        # A line with no counted run has no set (with no condition, `all` would hold).
        the_set = [kit for kit in kits
                   if all((condition, kit) not in short for condition in conditions)
                   ] if conditions else []
        keys = sorted({key for item in counted for key in item.marks})
        spreads = {condition: {key: spread(_per_kit(groups, condition, the_set, key))
                               for key in keys} if the_set else {}
                   for condition in conditions}
        differences = []
        for first_index, first in enumerate(conditions):
            for second in conditions[first_index + 1:]:
                for key in keys if the_set else []:
                    sign = difference(spreads[first][key], spreads[second][key])
                    differences.append({"key": list(key), "first": first, "second": second,
                                        "shown": sign})
        changing = {}
        for condition in conditions:
            by_unit: Counter = Counter()
            by_class: Counter = Counter()
            changed = read = 0
            for kit in the_set:
                unit_counts, class_counts, kit_changed, kit_read = _changing(
                    groups[(condition, kit)])
                by_unit += unit_counts
                by_class += class_counts
                changed += kit_changed
                read += kit_read
            changing[condition] = {"changed": changed, "read": read,
                                   "by_unit": dict(sorted(by_unit.items())),
                                   "by_class": dict(sorted(by_class.items()))}
        seed_of = {item.kit: item.seed for item in items if item.seed}
        marked = [seed_of[kit] for kit in the_set if kit in seed_of]
        seen = {unit: {"seen": splits.seen_count(rows, unit, marked)[0], "of": len(the_set)}
                for unit in sorted({key[1] for key in keys if key[0] == "unit"})
                } if the_set else {}
        cost = {}
        for condition in conditions:
            spent = [item.usd for item in counted if item.condition == condition]
            cost[condition] = ({"runs": len(spent), "mean": round(sum(spent) / len(spent), 6),
                                "low": min(spent), "high": max(spent)} if spent
                               else {"runs": 0, "mean": None, "low": None, "high": None})
        found.append({
            "line": list(line),
            "runs": len(items),
            "provenance": dict(sorted(Counter(item.source for item in items).items())),
            "counted": len(counted),
            "left_out": dict(sorted(Counter(item.left_out for item in items
                                            if item.left_out).items())),
            "conditions": conditions,
            "uncounted": uncounted,
            "kits": kits,
            "set": the_set,
            "short": [{"condition": condition, "kit": kit, "counted": count}
                      for (condition, kit), count in sorted(short.items())],
            "spread": {condition: {"/".join(key): vars(value) for key, value in
                                   by_key.items()} for condition, by_key in spreads.items()},
            "differences": differences,
            "changing": changing,
            "cost": cost,
            "seen": seen,
        })
    return found


def _label(key: list[str] | tuple[str, ...]) -> str:
    by, name, dimension = key
    return dimension if by == "total" else f"{dimension}, {by} {name}"


def _seen(item: dict, key: list[str] | tuple[str, ...]) -> str:
    """For a line of a unit: how many kits of the set the seen list marks for it."""
    count = item.get("seen", {}).get(key[1]) if key[0] == "unit" else None
    return f", seen {count['seen']} of {count['of']} kits" if count else ""


def lines(found: list[dict]) -> list[str]:
    """The summaries in words. Each line of a summary names its provenance."""
    if not found:
        return ["no run record: nothing to read"]
    said = []
    for item in found:
        arm, stage, adapter, model, selection, core, machine, _, version = item["line"]
        tag = ("provenance " + ", ".join(f"{source} {count}" for source, count
                                          in item["provenance"].items()))
        said.append(f"line: arm {arm}, stage {stage}, reader {adapter} {model} ({version}), inputs "
                    f"{selection}, core {str(core)[:12]}, machine {str(machine)[:12]}: "
                    f"{item['runs']} runs, {item['counted']} fresh runs counted; {tag}")
        if item["left_out"]:
            said.append("  left out: " + ", ".join(f"{reason} {count}" for reason, count
                                                    in item["left_out"].items()) + f"; {tag}")
        said += [f"  condition {condition}: no fresh run counted (every run of it is left "
                 f"out): not a condition of this line; {tag}"
                 for condition in item.get("uncounted", [])]
        said += [f"  kit {short['kit']}, condition {short['condition']}: {short['counted']} "
                 f"fresh runs counted, under {MIN_RUNS}: no range, left out of the set; {tag}"
                 for short in item["short"]]
        if not item["set"]:
            said.append(f"  no kit has {MIN_RUNS} fresh runs counted under every condition: "
                        f"no spread, no difference claimed; {tag}")
            continue
        said.append(f"  the set: {len(item['set'])} kits with {MIN_RUNS} fresh runs or more "
                    f"under each of {', '.join(item['conditions'])}; {tag}")
        for condition in item["conditions"]:
            for key, value in item["spread"][condition].items():
                shown = Spread(**value)
                said.append(f"  {condition}: {_label(key.split('/'))}: {shown.text()}"
                            f"{_seen(item, key.split('/'))}; {tag}")
        for diff in item["differences"]:
            first = Spread(**item["spread"][diff["first"]]["/".join(diff["key"])])
            second = Spread(**item["spread"][diff["second"]]["/".join(diff["key"])])
            verdict = ("no difference shown (the ranges overlap)" if diff["shown"] == 0 else
                       f"{diff['first'] if diff['shown'] > 0 else diff['second']} above "
                       f"(the ranges do not overlap)")
            said.append(f"  {diff['first']} against {diff['second']}: {_label(diff['key'])}: "
                        f"means {first.mean:.1f} and {second.mean:.1f}: {verdict}"
                        f"{_seen(item, diff['key'])}; {tag}")
        for condition in item["conditions"]:
            change = item["changing"][condition]
            said.append(
                f"  {condition}: {change['changed']} of {change['read']} decisions change "
                "between fresh runs" + (
                    "; by unit: " + ", ".join(f"{name} {count}" for name, count
                                              in change["by_unit"].items())
                    + "; by class: " + ", ".join(f"{name} {count}" for name, count
                                                 in change["by_class"].items())
                    if change["changed"] else "") + f"; {tag}")
            cost = item["cost"][condition]
            if cost["runs"]:
                said.append(f"  {condition}: cost per run: mean USD {cost['mean']:.2f}, range "
                            f"{cost['low']:.2f} to {cost['high']:.2f} ({cost['runs']} runs); "
                            f"{tag}")
    return said
