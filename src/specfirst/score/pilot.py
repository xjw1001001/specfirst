"""The pilot, report only (ADR-005, decision 5): arms S and R, stage T, on CDISCPILOT01.

The adverse event summary is built from the house standard alone (arm S),
or from the table decisions a reader wrote with the house default for the
rest (arm R; the run is specfirst.harness.pilot's), on the reference ADaM
of the pilot, and held against the results that CDISC's ARS
example "Common Safety Displays" embeds for the analyses of its adverse
event summary (output Out14-3-1-1). Nothing is tuned on the pilot (PLAN.md
section 6.1): this module only reports.

The key. The example formats results; the kit's layout of real-3a
(kits/cdiscpilot01/gold/layout/Out14-3-1-1.yaml) says which results share a
cell. The key is that grid with the example's `formattedValue` in every
cell. The data are the two reference datasets the kit pins, read from the
fetch cache after their SHA-256 is checked (rule R3).

The crosswalk. A row of the key and a row of the house table are the same
row when they count the same events. `ROWS` maps each analysis of the
example to the row code of the catalog entry tfl.ae.summary.rows whose data
subset says the same thing; under catalog@2 every analysis has one (#13). The
key's rows take the house labels through it, so that the
scores of ADR-005, decision 4 compare like with like. This mapping is a
reading of two public definitions and is listed in the report.

What cannot be built. Stage T is given ADaM, so a variable the house
template reads and the reference ADaM does not have cannot be derived. The
analyses that read it are left out, their rows count as rows the candidate
lacks, and the variable is listed with the decision that writes it in the
house standard.

Explaining a difference (section 4.8, `rule_choice`). A cell that differs
is explained by a decision when the table built with another value of that
one decision has the key's text there; every alternative of the seven
table decisions is tried, each with the examples of its slots. An axis is
explained the same way. A cell of the key that arm S does not have is in
one of two states: its row needs a variable that only a decision outside
stage T writes (`open`: named with that decision), or no one decision builds
it with the key's text (`no_row`: a gap of the catalog when the crosswalk has no
code for it, else a row the decisions do not ask for that needs more than one
other value). Beside the
values of the table decisions, the trace tries the list of the key's rows as
a stated value of tfl.ae.summary.rows: a row the house's standard rows leave
out is then explained by that decision.
Anything else is `unexplained`.

The parts of the output (issue #50, docs/decisions/ADR-033.md;
specfirst.score.parts). The report gives each part its count and its verdict.
What each part of the key is: its titles and footnotes are those the kit's
layout plans (its own, or the display sections of CDISC's example), its
column headers and the indents of its rows those of that layout, its cells
the example's formatted values. Its row labels are the house labels wherever
the crosswalk pairs a row with a row code of the house table, so that part
says which rows there are and in what order, and nothing about the wording
of the example's labels. A row of the key that arm S shows under another
label with every cell equal is one row (the second pass of the row pairing).
Not compared: the header of the row labels; a grid has no place for it, and
the key's header row takes an empty label so that the counts under the
column headers are compared.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from specfirst import kit as kits
from specfirst.compile import checks, compiler
from specfirst.gen import display
from specfirst.machine import ars, results
from specfirst.machine import grid as grids
from specfirst.machine import layout as layouts
from specfirst.machine.canonical import sha256_file
from specfirst.paths import cache_dir, repo_root
from specfirst.score import build
from specfirst.score.candidate import SUBJECT_KEY, Arms, Build, Data, Hooks, Key, Machine

KIT = "cdiscpilot01"
OUTPUT, UNIT, OUR_OUTPUT = "Out14-3-1-1", "tfl-ae-summary", "Out_AESUM"
INCLUDE = "tfl.output.include"
DATASETS = ("ADSL", "ADAE")
# The analyses of the example's adverse event summary, and the row of the house
# table that counts the same events (None: the catalog has no such row). catalog@2 has a
# row for each (#13); its standard rows leave out FATAL_RELATED and DOSE_MODIFIED.
ROWS = {
    "An07_01_TEAE_Summ_ByTrt": "ANY",
    "An07_02_RelTEAE_Summ_ByTrt": "RELATED",
    "An07_03_SerTEAE_Summ_ByTrt": "SERIOUS",
    "An07_04_RelSerTEAE_Summ_ByTrt": "SERIOUS_RELATED",
    "An07_05_TEAELd2Dth_Summ_ByTrt": "FATAL",
    "An07_06_RelTEAELd2Dth_Summ_ByTrt": "FATAL_RELATED",
    "An07_07_TEAELd2DoseMod_Summ_ByTrt": "DOSE_MODIFIED",
    "An07_08_TEAELd2TrtDsc_Summ_ByTrt": "DISCONTINUATION",
}
ROWS_KEY = ("tfl.ae.summary.rows", UNIT)
# The key's rows as a stated value of tfl.ae.summary.rows: the trace tries it.
KEY_ROWS = {"rule": "stated_rows", "rows": [code for code in ROWS.values() if code]}
Out = Callable[[str], None]


class PilotError(RuntimeError):
    """The pilot cannot be scored: the cache, the kit or the example is not as pinned."""


STATES = ("decision", "open", "no_row", "unexplained")
# The note of a cell whose row the catalog lacks (a gap of the catalog); the other cells of
# the state `no_row` are in rows the table decisions do not ask for.
GAP_NOTE = "the catalog has no such row (tfl.ae.summary.rows)"


@dataclass
class Explained:
    cell: build.WrongCell
    state: str = "unexplained"  # one of STATES
    by: list[tuple[Key, dict]] = field(default_factory=list)  # (decision, the value that fits)
    note: str = ""
    # The candidate built no output: the decision and value that build it, which `by` and
    # the state add to (None: `by` alone explains the cell, or the output was built).
    first: tuple[Key, dict] | None = None


@dataclass
class Pilot:
    score: build.BuildScore
    key: dict  # the key grid, with the house labels
    ours: dict | None  # the grid of arm S
    missing: list[tuple[str, str, list[str]]]  # (dataset, variable, decisions that write it)
    # row codes left out for a missing variable: those the decisions ask for, then those of
    # the key's list of rows
    not_built: list[str]
    no_row: list[str]  # analyses of the example without a row in the catalog
    cells: list[Explained]
    axes: dict[str, list[tuple[Key, dict]]]  # axis that differs -> what makes it equal
    vector: list[dict]
    reads: list[tuple[str, str, bool]] = field(default_factory=list)  # (dataset, variable, there)
    arm: str = "S"  # S: the house standard alone; R: a reader's table decisions
    # The candidate left the output out: the value of tfl.output.include that builds it, and
    # against whose build every cell and axis is explained (its score and its grid).
    first: tuple[Key, dict] | None = None
    traced: build.BuildScore | None = None
    traced_grid: dict | None = None


def _pinned(root: Path, kit: kits.Kit, path: str) -> Path:
    entry = next((item for item in kit.files if item.path == path), None)
    if entry is None:
        raise PilotError(f"the kit {kit.id} lists no file {path}")
    origin = cache_dir(root) / entry.source / entry.origin
    if not origin.is_file():
        raise PilotError(f"{entry.source}:{entry.origin} is not in the fetch cache: run "
                         "`specfirst fetch`")
    if sha256_file(origin) != entry.sha256:
        raise PilotError(f"{entry.source}:{entry.origin} does not have the pinned SHA-256")
    return origin


def reference(root: Path) -> tuple[Data, ars.Event, layouts.Layout]:
    """The reference ADaM of the pilot, the ARS example and the kit's layout of its
    adverse event summary."""
    import pyarrow.parquet as pq

    kit = kits.load_kit(root, KIT)
    tables = {name: pq.read_table(_pinned(root, kit, f"{kit.reference}/{name.lower()}.parquet"))
              for name in DATASETS}
    spec = kit.results[0]
    event = ars.index(ars.read(_pinned(root, kit, spec.ars)))
    display = next((item for item in spec.displays if item.output == OUTPUT), None)
    if event.problems or display is None:
        raise PilotError(f"the kit does not build {OUTPUT} from a usable reporting event")
    layout = layouts.read(kits.manifest_path(root, KIT).parent / display.layout)
    return Data(f"{KIT}/reference", adam=tables), event, layout


def arms(data: Data) -> Arms:
    """The arms of the pilot, from the reference ADSL: the actual treatment and its
    numeric code, which is the daily dose (0, 54 and 81)."""
    table = data.adam["ADSL"]
    doses = dict(zip(table.column("TRT01A").to_pylist(), table.column("TRT01AN").to_pylist(),
                     strict=True))
    ordered = sorted(doses.items(), key=lambda item: item[1])
    return [{"code": label, "dose": float(dose), "names": [label]} for label, dose in ordered]


def labels(machine: Machine, stated: Mapping[str, bool] | None = None) -> dict[str, str]:
    """The label of every row code of the house table that the crosswalk names."""
    compiled = machine.compile(_with(standard_vector(machine, stated), ROWS_KEY, KEY_ROWS))
    if isinstance(compiled, str):
        raise PilotError(f"the house defaults do not compile: {compiled}")
    return {analysis.removeprefix("An_AESUM_"): label
            for analysis, label in display.listed_rows(compiled.layouts[UNIT])}


def key_grid(event: ars.Event, layout: layouts.Layout, names: dict[str, str]) -> dict:
    """The key: the example's formatted values in the cells of the kit's layout, as a
    grid with the house labels and the house output ID."""
    planned = grids.plan(event, layout, None)
    embedded = results.embedded(event)
    rows = []
    for number, row in enumerate(planned.rows, start=1):
        cells = []
        for cell in row.cells:
            lacking = [item.ard for item in cell.shown
                       if item.ard not in embedded or embedded[item.ard].formatted is None]
            if lacking:
                raise PilotError(f"the example formats no value for {lacking[0]}")
            text = grids.cell_text(grids.template_of(row, cell), cell.shown, {
                (item.ard, item.pattern): embedded[item.ard].formatted for item in cell.shown})
            cells.append({"id": f"cell:{OUR_OUTPUT}/r{number}/{cell.column}",
                          "column": cell.column, "text": text, "ard": grids.cell_rows(cell.shown)})
        analysis = cell.shown[-1].analysis
        record = {"id": f"r{number}", "cells": cells}
        if row.indent:
            record["indent"] = row.indent
        if row.section == layouts.HEADER_SECTION:
            record.update(label="", section=row.section)
        else:
            code = ROWS.get(analysis)
            record["label"] = names[code] if code else row.label
        rows.append(record)
    spanners = dict(planned.spanners)
    return {"schema": grids.SCHEMA, "output_id": OUR_OUTPUT, "titles": list(planned.titles),
            "columns": [{"id": column, "label": label,
                         **({"spanner": spanners[column]} if column in spanners else {})}
                        for column, _, label in planned.columns],
            "rows": rows, "footnotes": list(planned.footnotes)}


def features(root: Path) -> dict[str, bool]:
    """The features of the pilot's design, as its kit states them (`design.features` of
    kits/cdiscpilot01/kit.yaml; issue #38, ADR-033). A default of the house may depend
    on them (pop.safety.rule). They are facts of the kit: no code holds them, and a task
    cut from the kit takes them along (specfirst.harness.pilot)."""
    stated = kits.load_kit(root, KIT).features
    if stated is None:
        raise PilotError(f"the kit {KIT} states no features of its design (kit.yaml, "
                         "`design.features`)")
    return dict(stated)


def feature_problems(catalog, stated: dict[str, bool]) -> list[str]:
    """Why a kit's features are not the design features of a catalog, each stated."""
    known = set(catalog.design_features)
    return ([f"{name} is no design feature of {catalog.name}@{catalog.version}"
             for name in sorted(set(stated) - known)]
            + [f"the design feature {name} is not stated" for name in sorted(known - set(stated))])


class _KitFeatures(Mapping):
    """The features of the kit of this checkout (`repo_root()`), read when first asked
    for: the name `PILOT_FEATURES` for a caller that has no root at hand. It holds no
    value of its own (until read-1b it was a table in this file; issue #38). A caller
    with a root calls `features(root)`."""

    _stated: dict[str, bool] | None = None

    def _read(self) -> dict[str, bool]:
        if self._stated is None:
            self._stated = features(repo_root())
        return self._stated

    def __getitem__(self, name: str) -> bool:
        return self._read()[name]

    def __iter__(self):
        return iter(self._read())

    def __len__(self) -> int:
        return len(self._read())


PILOT_FEATURES: Mapping[str, bool] = _KitFeatures()


def standard_vector(machine: Machine, stated: Mapping[str, bool] | None = None) -> list[dict]:
    """Arm S for the one output: every house default, for the design of the pilot (the
    features its kit states, or those a task took along, `stated`); the first alternative
    of the catalog where a decision of another unit has none (the tables read none of
    these); the three other table families left out."""
    design = dict(stated) if stated is not None else features(machine.root)
    problems = feature_problems(machine.catalog, design)
    if problems:
        raise PilotError(f"the features of the design of {KIT}: " + "; ".join(problems))
    found = []
    for record in checks.base_vector(machine.catalog, machine.house, design):
        kind = machine.catalog.units[record["unit"]].kind
        if kind == "table_family" and record["unit"] != UNIT:
            if record["id"] == "tfl.output.include":
                found.append({**record, "value": {"rule": "not_included"}})
            continue
        found.append(record)
    return found


def lacking(compiled: compiler.Compiled, data: Data) -> list[tuple[str, str]]:
    """The (dataset, variable) pairs the compiled tables read and the data do not have."""
    if compiled.ars is None:
        return []  # no output is included
    event = ars.index(compiled.ars)
    return [(dataset, name) for dataset, names in ars.columns(event, SUBJECT_KEY).items()
            for name in names
            if dataset not in data.adam or name not in data.adam[dataset].column_names]


def without_unbuildable(data: Data) -> Hooks:
    """Leave out the analyses that read a variable the data do not have, and their rows."""
    def plant(compiled: compiler.Compiled) -> None:
        gone = set(lacking(compiled, data))
        if not gone:
            return
        event = ars.index(compiled.ars)
        dropped = {analysis_id for analysis_id in event.analyses
                   if any((dataset, name) in gone
                          for _, dataset, name in ars.reads(event, analysis_id, SUBJECT_KEY))}
        compiled.ars["analyses"] = [a for a in compiled.ars["analyses"] if a["id"] not in dropped]
        compiler.prune_ars(compiled.ars)
        for layout in compiled.layouts.values():
            display.drop_analyses(layout, dropped)

    return Hooks("without-unbuildable", compiled=plant)


def _wrong(score: build.BuildScore) -> list[build.WrongCell]:
    return score.wrong()


def given_vector(machine: Machine, records: list[dict],
                 stated: Mapping[str, bool] | None = None) -> list[dict]:
    """Arm R: the reader's value of each table decision of the unit, the vector of arm S
    for the rest. A record of another decision is not used (stage T asks only these)."""
    given = {(r.get("id"), r.get("unit")): r["value"] for r in records
             if r.get("unit") == UNIT and isinstance(r.get("value"), dict)}
    return [{**r, "value": given[(r["id"], r["unit"])]} if (r["id"], r["unit"]) in given
            else r for r in standard_vector(machine, stated)]


def _with(vector: list[dict], key_of: Key, value: dict) -> list[dict]:
    return [{**r, "value": value} if (r["id"], r["unit"]) == key_of else r for r in vector]


def _codes(compiled) -> list[str]:
    """The row codes a compiled table asks for, in its order."""
    if isinstance(compiled, str) or UNIT not in compiled.layouts:
        return []
    return [analysis.removeprefix("An_AESUM_")
            for analysis, _ in display.listed_rows(compiled.layouts[UNIT])]


def run(machine: Machine, records: list[dict] | None = None, arm: str = "S",
        stated: Mapping[str, bool] | None = None) -> Pilot:
    """Score an arm at stage T on the pilot and explain every difference: arm S, or the
    table decisions a reader wrote (`records`, arm R)."""
    data, event, layout = reference(machine.root)
    names = labels(machine, stated)
    key = key_grid(event, layout, names)
    design = arms(data)
    hooks = without_unbuildable(data)
    vector = (given_vector(machine, records, stated) if records is not None
              else standard_vector(machine, stated))

    def made(records: list[dict]) -> Build:
        return machine.build(records, data, design, hooks)

    def scored(built: Build) -> build.BuildScore:
        return build.score("reference ADaM", {OUR_OUTPUT: key}, built.grids, built.ok,
                           built.failure, built.not_produced)

    def other(vector: list[dict], key_of: Key, value: dict) -> list[dict]:
        return [{**r, "value": value} if (r["id"], r["unit"]) == key_of else r for r in vector]

    base = made(vector)
    score = scored(base)
    # A candidate that leaves the output out (tfl.output.include) builds nothing to compare.
    # Its trace goes through the value of tfl.output.include that builds the output: every
    # cell is then explained against that build (`first`), one more decision at a time.
    first: tuple[Key, dict] | None = None
    traced, work = vector, base
    if not score.outputs[0].produced:
        for record in vector:
            if (record["id"], record["unit"]) != (INCLUDE, UNIT):
                continue
            for value in compiler.other_values(machine.catalog, INCLUDE, record["value"]):
                built = made(other(vector, (INCLUDE, UNIT), value))
                if scored(built).outputs[0].produced:
                    first, traced, work = ((INCLUDE, UNIT), value), other(
                        vector, (INCLUDE, UNIT), value), built
                    break
    lifted = scored(work)
    compiled = machine.compile(traced)
    missing, reads = [], []
    if not isinstance(compiled, str) and compiled.ars is not None:
        gone = set(lacking(compiled, data))
        reads = [(dataset, name, (dataset, name) not in gone)
                 for dataset, names in ars.columns(ars.index(compiled.ars), SUBJECT_KEY).items()
                 for name in names]
        for dataset, name in lacking(compiled, data):
            writers = sorted(key[0] for key, bound in compiled.binds.items()
                             if f"adam:{dataset}.{name}" in bound)
            missing.append((dataset, name, writers))
    our_rows = {row["label"] for row in (work.grids.get(OUR_OUTPUT) or {"rows": []})["rows"]}
    # The rows the decisions ask for that the build lacks: a variable they read is missing.
    asked = [code for code in _codes(compiled) if names.get(code) not in our_rows]
    keyed = made(_with(traced, ROWS_KEY, KEY_ROWS))
    keyed_rows = {row["label"] for row in (keyed.grids.get(OUR_OUTPUT) or {"rows": []})["rows"]}
    # The rows of the key that its own list of rows does not build either.
    never_built = [code for code in KEY_ROWS["rows"] if names.get(code) not in keyed_rows]
    not_built = asked + [code for code in never_built if code not in asked]
    # Every other value of every table decision, each built once.
    trials: list[tuple[Key, dict, build.BuildScore]] = []
    for record in traced:
        if record["unit"] != UNIT:
            continue
        key_of = (record["id"], record["unit"])
        values = compiler.other_values(machine.catalog, record["id"], record["value"])
        if key_of == ROWS_KEY and KEY_ROWS != record["value"] and KEY_ROWS not in values:
            values = [*values, KEY_ROWS]
        for value in values:
            trials.append((key_of, value, scored(made(other(traced, key_of, value)))))
    cells = []
    right_once_lifted = {(w.row, w.column) for w in _wrong(score)} - {
        (w.row, w.column) for w in _wrong(lifted)}
    lifted_cells = {(w.row, w.column): w for w in _wrong(lifted)}
    for cell in _wrong(score):
        item = Explained(cell, first=first)
        here = lifted_cells.get((cell.row, cell.column), cell)
        if first is not None and (cell.row, cell.column) in right_once_lifted:
            item.by.append(first)
            item.first = None
        else:
            for key_of, value, trial in trials:
                still = {(w.row, w.column) for w in trial.wrong()}
                if trial.produced and (cell.row, cell.column) not in still:
                    item.by.append((key_of, value))
        code = next((c for c, label in names.items() if label == cell.row[1]), None)
        if item.by:
            item.state = "decision"
        elif here.reason == "no_row" and code in not_built:
            item.state = "open"
            item.note = "the row is not built: " + "; ".join(
                f"the reference ADaM has no {d}.{n}, which the house standard writes by "
                f"{', '.join(w) or 'its parent spec'}" for d, n, w in missing)
        elif here.reason == "no_row":
            item.state = "no_row"
            item.note = (GAP_NOTE if code is None
                         else "the table decisions do not ask for this row, and no other value "
                         "of one table decision gives the key's text (tfl.ae.summary.rows asks "
                         "for it with the key's list of rows)")
        else:
            item.note = "no other value of one table decision gives the key's text"
        cells.append(item)
    axes: dict[str, list[tuple[Key, dict]]] = {}
    output = lifted.outputs[0]
    for axis, equal in (("rows", output.rows_equal), ("columns", output.columns_equal)):
        if output.produced and not equal:
            axes[axis] = [(key_of, value) for key_of, value, trial in trials
                          if trial.produced and getattr(trial.outputs[0], f"{axis}_equal")]
    no_row = [analysis for analysis, code in ROWS.items() if code is None]
    return Pilot(score, key, base.grids.get(OUR_OUTPUT), missing, not_built, no_row, cells, axes,
                 vector, reads, arm, first, lifted if first else None,
                 work.grids.get(OUR_OUTPUT) if first else None)


def _fits(by: list[tuple[Key, dict]]) -> str:
    return "; ".join(f"{key[0]} = {json.dumps(value, sort_keys=True)}" for key, value in by)


def lines(pilot: Pilot) -> list[str]:
    """The report on the pilot as text: the table, the scores, every difference."""
    arm = f"arm {pilot.arm}"
    what = ("the house standard alone" if pilot.arm == "S" else
            "a reader's table decisions, the house default where it wrote none")
    said = [f"pilot CDISCPILOT01, {arm} ({what}), stage T (table decisions "
            "on the reference ADaM); report only",
            "key: the results CDISC's ARS example embeds for its adverse event summary "
            f"({OUTPUT}), as the kit's layout places them"]
    if pilot.arm != "S":
        said.append("  the table decisions built: " + "; ".join(
            f"{r['id']} = {json.dumps(r['value'], sort_keys=True)}" for r in pilot.vector
            if r["unit"] == UNIT))
    theirs = build.table_of(pilot.key)
    ours = build.table_of(pilot.ours) if pilot.ours else None
    first = pilot.first
    traced = build.table_of(pilot.traced_grid) if pilot.traced_grid else ours
    lifted = f"with {_fits([first])}" if first else ""
    if first:
        said.append(f"  {arm} built no output: its decisions leave it out. The trace sets "
                    f"{_fits([first])} first and explains each cell against that build "
                    f"(the column '{lifted}')")
    explained = {(item.cell.row, item.cell.column): item for item in pilot.cells}
    # A row of the key that a build shows under another label, every cell equal.
    renamed = dict(pilot.score.outputs[0].relabelled_rows)
    renamed_traced = dict((pilot.traced or pilot.score).outputs[0].relabelled_rows)
    said.append(f"  row | column | key | {arm} | " + (f"{lifted} | " if first else "")
                + "state")
    for row in theirs.rows:
        for column in theirs.columns:
            want = theirs.cells[(row, column)]["text"]
            got = ours.cells.get((renamed.get(row, row), column)) if ours else None
            seen = (traced.cells.get((renamed_traced.get(row, row), column)) if traced
                    else None)
            item = explained.get((row, column))
            verb = "differs" if got is not None else "missing"
            if item is None:
                state = "equal" + (f", under the label '{renamed_traced[row][1]}'"
                                   if row in renamed_traced else "")
            elif item.state == "decision":
                state = (f"{verb}; explained by "
                         + (f"{_fits([item.first])} together with " if item.first else "")
                         + _fits(item.by))
            elif item.state == "unexplained":
                state = "UNEXPLAINED: " + item.note
            else:
                state = (f"{verb}; {lifted}, " if item.first else "") + item.note
            said.append(f"  {row[1] or '(column header)'} | {column[0]} | {want} | "
                        f"{'-' if got is None else got['text']} | "
                        + (f"{'-' if seen is None else seen['text']} | " if first else "")
                        + state)
    said += ["  " + line for line in pilot.score.lines()]
    for axis, by in pilot.axes.items():
        output = (pilot.traced or pilot.score).outputs[0]
        extra = output.extra_rows if axis == "rows" else output.extra_columns
        who = f"{arm} {lifted}" if first else arm
        more = (f" ({who} has more: " + ", ".join(str(key[-2]) for key in extra) + ")"
                if extra else "")
        lacks = len([row for row in theirs.rows
                     if traced and row not in traced.rows and row not in renamed_traced])
        less = f" (the key has {lacks} rows that {who} lacks)" if axis == "rows" and lacks else ""
        said.append(f"  the {axis} are not the key's{more}{less}: "
                    + ("explained by " + _fits(by) if by else
                       "no other value of one table decision makes them equal"))
    # Each state counted apart in the rows both tables have and in the rows the build lacks
    # (a cell explained by a decision may lie in either).
    rows_here = set(traced.rows) if traced else set()

    def tally(state: str, inside: bool) -> int:
        return sum(1 for item in pilot.cells
                   if item.state == state and (item.cell.row in rows_here) == inside)

    gaps = sum(1 for item in pilot.cells if item.state == "no_row" and item.note == GAP_NOTE)
    outside = sum(1 for item in pilot.cells if item.cell.row not in rows_here)
    one = "one more table decision" if first else "another value of one table decision"
    lost = tally("unexplained", False)
    rows_out = (f"{tally('decision', False)} explained by {one}, {tally('open', False)} for a "
                f"variable the reference ADaM lacks, {gaps} in rows the catalog does not "
                f"have, {tally('no_row', False) - gaps} in rows the table decisions do not "
                "ask for that no one table decision gives"
                + (f", {lost} unexplained" if lost else "")
                + "; the open cells and those without a row are classed by the crosswalk of "
                "rows, not by a build")
    if first:
        alone = sum(1 for item in pilot.cells if item.by == [first] and item.first is None)
        said.append(f"  cells of the key that differ or are missing: {len(pilot.cells)}, every "
                    f"one missing: {arm} built no output. {lifted.capitalize()}, {alone} have "
                    f"the key's text, {tally('decision', True) - alone} differ and are "
                    f"explained by {one}, and {tally('unexplained', True)} are unexplained. "
                    f"{outside} are in rows that this build does not have: {rows_out}")
    else:
        shared = pilot.score.denominators()["shared_rows"]
        said.append(f"  cells of the key that differ or are missing: {len(pilot.cells)}. Of "
                    f"the {shared} cells of the rows both tables have, "
                    f"{tally('decision', True)} differ and are explained by {one}, and "
                    f"{tally('unexplained', True)} are unexplained. {outside} are in rows that "
                    f"{arm} does not build: {rows_out}")
    said.append(f"  variables the house template reads: {len(pilot.reads)}; in the reference "
                "ADaM under the same name: "
                + ", ".join(f"{d}.{n}" for d, n, there in pilot.reads if there))
    said.append("  variables the house template reads and the reference ADaM does not have: "
                + ("none" if not pilot.missing else str(len(pilot.missing))))
    for dataset, name, writers in pilot.missing:
        said.append(f"    {dataset}.{name}: the house standard writes it by "
                    f"{', '.join(writers) or 'its parent spec'}; rows not built: "
                    f"{', '.join(pilot.not_built)}")
    said.append("  analyses of the example with no row in the catalog: "
                + (", ".join(pilot.no_row) or "none"))
    said.append("  the crosswalk of rows (example analysis = house row): " + ", ".join(
        f"{analysis} = {code}" for analysis, code in ROWS.items() if code))
    return said
