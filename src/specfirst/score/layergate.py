"""The checks of `specfirst gate read-1e`: ADaM in three layers and one end-to-end row per
line of a round (issue #52; docs/decisions/ADR-046.md, decisions 1 to 7).

The kits and the runs are those of read-1d's gate (specfirst.score.roundgate): the five
train kits, 25 runs, no model called.

    layers on kits   on the gold build of each kit, on the visible data and on the twin: the
                     layer of every output column of ADaM, the same on a second build (P1);
                     a column of each layer, or the gate says which layer is empty. Planted
                     first (rule R5), each built on the gold ADaM with one value changed
                     (stage T: the results and the grids are made from the ADaM given): a
                     value of a used column and one of a conformance column move that
                     layer's share alone, and printed, the results and the cells stay all
                     right; a value of a printed column moves printed, the results and the
                     cells. The gold ADaM given unchanged is all right first.
    end-to-end rows  the round record of the 25 runs: on every line and dataset ADaM by
                     layer, the results, the parts, the outputs by verdict and the plan;
                     arm C and the stub reader all right; `conditions.path` names the unit
                     and a module with their hashes now; `round show` prints a row per
                     line and dataset. Planted: a run that holds another hash of a unit on
                     the path is left out; a key of the path that is no unit, and a hash
                     that is not the checkout's, are refused by the content check.

Each check first shows that it fails on what it is for (rule R5).
"""

from __future__ import annotations

import copy
import datetime
from collections.abc import Callable
from pathlib import Path

import pyarrow as pa

from specfirst.harness import units as unit_hashes
from specfirst.machine import ars
from specfirst.score import build as buildmod
from specfirst.score import kit as kitscore
from specfirst.score import layers, roundcheck, roundgate, rounds, scorer
from specfirst.score.candidate import Build, Data

Out = Callable[[str], None]
TRIES = 40  # records of printed columns changed, at most, until results and cells move


def _tables(adam: dict, dataset: str, column: str, row: int, value: object) -> dict:
    """The ADaM tables with one value changed."""
    table = adam[dataset]
    values = table.column(column).to_pylist()
    values[row] = value
    changed = table.set_column(table.column_names.index(column), column,
                               pa.array(values, type=table.schema.field(column).type))
    return {**adam, dataset: changed}


def _other(values: list, row: int) -> object | None:
    """Another value for the record `row` of a column: one the column holds, else one more
    of its kind; None when there is none (an empty value is never changed)."""
    here = values[row]
    if here is None:
        return None
    for value in values:
        if value is not None and value != here:
            return value
    if isinstance(here, bool):
        return not here
    if isinstance(here, int | float):
        return here + 1
    if isinstance(here, str):
        return here + "X"
    if isinstance(here, datetime.date):
        return here + datetime.timedelta(days=1)
    return None


def _built(machine, case, gold: Build, adam: dict, label: str) -> Build:
    """The gold vector built on ADaM given (stage T), named apart from every other build."""
    records = case.gold_vector()
    return machine.build(records, Data(f"{gold.data}/read-1e/{label}", adam=adam),
                         case.arms(records))


def _shares(machine, case, gold: Build, made: Build, binds) -> dict:
    """ADaM by layer, the results and the cells of a build against gold."""
    found = layers.score(gold, made, binds)
    scored = buildmod.score("plant", gold.grids, made.grids, made.ok, made.failure,
                            made.not_produced)
    found["cells"] = {"right": scored.correct, "of": scored.denominators()["all"]}
    return found


def _right(item: dict) -> bool:
    return item["right"] == item["of"]


def _moved(found: dict, layer: str) -> list[str]:
    """What a plant in a column of `layer` moved, as the check reads it."""
    adam = found["adam"]
    return [name for name, item in (("printed", adam["printed"]), ("used", adam["used"]),
                                    ("conformance", adam["conformance"]),
                                    ("results", found["ard"]), ("cells", found["cells"]))
            if not _right(item)] + ([f"{found['ard']['extra']} results more"]
                                    if found["ard"]["extra"] else [])


def _read_by_analyses(gold: Build) -> set[str]:
    """The ADaM columns an analysis of the reporting event reads, with all they derive
    from: a value changed there can change a result."""
    event = ars.index(gold.ars) if gold.ars else None
    analyses = set(event.analyses) if event else set()
    return layers._closure(layers._read(event, analyses), layers._derives(gold.edges))


def _plant(machine, case, gold: Build, binds, marked: dict[str, str], layer: str,
           label: str) -> tuple[str | None, list[str], bool]:
    """A value changed in a column of `layer` (no record key; for `used`, one no analysis
    reads when there is one), built: the column, what moved, and whether an analysis reads
    the column. For `printed`, columns are tried one after another until the results and
    the cells move."""
    keyed = {f"adam:{name}.{key}" for name, table in gold.adam.items()
             for key in buildmod.RECORD_KEYS if key in table.column_names}
    read = _read_by_analyses(gold)
    columns = [column for column, found in marked.items() if found == layer
               and column not in keyed]
    if layer == "used":
        columns = [column for column in columns if column not in read] or columns
    tries = 0
    for column in columns:
        dataset, name = column[len("adam:"):].split(".", 1)
        values = gold.adam[dataset].column(name).to_pylist()
        row = next((row for row in range(len(values)) if _other(values, row) is not None),
                   None)
        if row is None:
            continue
        made = _built(machine, case, gold,
                      _tables(gold.adam, dataset, name, row, _other(values, row)),
                      f"{label}/{column}/{row}")
        moved = _moved(_shares(machine, case, gold, made, binds), layer)
        if layer != "printed" or ("results" in moved and "cells" in moved):
            return column, moved, column in read
        tries += 1
        if tries >= TRIES:
            break
    return None, [], False


def _held(layer: str, moved: list[str], read: bool) -> bool:
    """A plant in a column of `layer` holds decision 7: a printed column moves printed, the
    results and the cells and no other layer; a used or conformance column moves its layer
    alone (a used column that an analysis reads may move results no cell shows, never a
    cell or printed)."""
    if layer == "printed":
        return {"printed", "results", "cells"} <= set(moved) and not (
            {"used", "conformance"} & set(moved))
    if layer == "used" and read:
        return moved[:1] == ["used"] and not ({"printed", "conformance", "cells"} & set(moved))
    return moved == [layer]


def layers_check(root: Path, out: Out) -> bool:
    """The layers on the gold builds of the five train kits, P1, and the plants."""
    kits_dir, _ = roundgate._runs(root, out)
    ok = True
    for kit_dir in sorted(path for path in kits_dir.iterdir() if path.is_dir()):
        kit = kitscore.load(kit_dir)
        machine = kitscore.machine_of(root, kit)
        case = kitscore.case(kit, machine.catalog, "C")
        binds = scorer.gold_binds(machine, case)
        again = kitscore.machine_of(root, kit)  # a second machine: a second build (P1)
        for name in rounds.DATASETS:
            _, gold = scorer.staged(machine, case, name)
            marked = layers.mark(gold, binds)
            _, second = scorer.staged(again, case, name)
            same = layers.mark(second, scorer.gold_binds(again, case)) == marked
            counts = {layer: sum(1 for found in marked.values() if found == layer)
                      for layer in layers.LAYERS}
            empty = [layer for layer, count in counts.items() if not count]
            honest = _moved(_shares(machine, case, gold, _built(
                machine, case, gold, dict(gold.adam), "honest"), binds), "printed")
            out(f"  {kit_dir.name}, {name}: columns by layer {counts}"
                + (f"; empty: {', '.join(empty)}" if empty else "")
                + f"; second build {'the same' if same else 'DIFFERENT'}; the gold ADaM given "
                f"unchanged: {'all right' if not honest else 'MOVED ' + ', '.join(honest)}")
            ok = ok and same and not honest
            for layer in layers.LAYERS:
                if not counts[layer]:
                    continue
                column, moved, read = _plant(machine, case, gold, binds, marked, layer,
                                             f"{kit_dir.name}/{name}")
                held = column is not None and _held(layer, moved, read)
                out(f"    planted, a value of a {layer} column"
                    + (" that an analysis reads" if read and layer == "used" else "")
                    + f" ({column or 'none found'}): "
                    + (f"moved {', '.join(moved) or 'nothing'}" if column else "")
                    + (" -- found" if held else " -- NOT FOUND"))
                ok = ok and held
    return ok


def _line(record: dict, arm: str, selection: str = "docs") -> dict:
    return next(line for line in record["lines"]
                if line["arm"] == arm and line["selection"] == selection)


def rows_check(root: Path, out: Out) -> bool:
    """The end-to-end rows of the round record of the 25 runs, and the plants of the path."""
    made = roundgate._made(root, out)
    record = made.record
    problems = []
    for line in record["lines"]:
        for name in rounds.DATASETS:
            build = (line["build"] or {}).get(name) or {}
            missing = [key for key in ("adam", "ard", "parts", "verdicts", "planning")
                       if build.get(key) is None]
            if missing:
                problems.append(f"{line['arm']} {line['selection']}, {name}: no "
                                f"{', '.join(missing)}")
    for arm in ("C", "R"):
        line = _line(record, arm)
        for name in rounds.DATASETS:
            build = line["build"][name]
            wrong = [layer for layer in layers.LAYERS if not _right(build["adam"][layer])]
            wrong += ["results"] if not _right(build["ard"]) or build["ard"]["extra"] else []
            wrong += ["verdicts"] if build["verdicts"]["differs"] else []
            plan = build["planning"]
            wrong += ["plan"] if plan["matched"] != plan["gold"] or plan["planned"] != plan[
                "gold"] else []
            if wrong:
                problems.append(f"arm {arm} on docs, {name}: not all right: {', '.join(wrong)}")
    path = record["conditions"]["path"]
    now = {key: unit_hashes.unit_hash(root, key) for key in path}
    if roundgate.UNIT not in path or not any(key.startswith("mod-") for key in path):
        problems.append(f"conditions/path names {sorted(path)}: not the unit and a module")
    if path != now:
        problems.append("conditions/path: a hash is not that of the checkout now")
    shown = rounds.rows(record)
    if len(shown) != 2 + len(record["lines"]) * (1 + len(rounds.DATASETS)):
        problems.append(f"round show printed {len(shown)} lines for {len(record['lines'])} "
                        "lines of runs")
    for line in shown:
        out(f"  {line}")
    for problem in problems:
        out(f"  problem: {problem}")
    ok = not problems
    # Planted: another hash of a unit on the path in a run's record.
    module = next(key for key in sorted(path) if key != roundgate.UNIT)
    _, runs_dir = roundgate._runs(root, out)
    folder = roundgate._scratch() / "read-1e-path"
    source = runs_dir / "R-stub-1-docs"
    roundgate._copy_run(source, folder, lambda run: run["units"].__setitem__(module, "0" * 64))
    kits_dir, _ = roundgate._runs(root, out)
    planted = rounds.make(root, roundgate.UNIT, 1, [folder], kits_dir).record
    # The same run unchanged is in the round of the 25 runs, and is not left out there
    # (review N7 of read-1e).
    honest = record["left_out"]["not_current"] == 0
    ok &= roundgate._holds(out, f"a run with another hash of {module}, on the path",
                           ["left out as not_current; unchanged, in the round of the 25 "
                            "runs, not left out"] if planted["left_out"]["not_current"] == 1
                           and honest else [])
    secrets = roundcheck.secrets_of(root, made.kit_folders)
    other = copy.deepcopy(record)
    other["conditions"]["path"]["no-such-unit"] = "a" * 64
    ok &= roundgate._holds(out, "a key of the path that is no unit", [
        problem for problem in rounds.content_problems(other) if "conditions/path" in problem])
    other = copy.deepcopy(record)
    other["conditions"]["path"][module] = "a" * 64
    ok &= roundgate._holds(out, "a hash of the path that is not the checkout's", [
        problem for problem in roundcheck.problems(root, other, secrets)
        if problem.startswith("conditions/path/")])
    return ok
