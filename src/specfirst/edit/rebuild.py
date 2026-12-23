"""Rebuild what an edit of a decision reaches, and diff it (std-2b, PLAN.md section 7.6).

"`specfirst rebuild --diff` recompiles, rebuilds what the graph says is
affected, and writes the diff: every changed cell, before and after, with its
trace." It works on a compiled build (the owner's answer to question 4 of
std-2, ADR-025): a decision vector built on the data of a study by the chain
of the scorer (`specfirst.score.candidate.Machine`: the compiler, yamaa, the
Python result engine, the grids of the house's layouts). The studies here are
the pilot's own vector on its SDTM, over the pair its records are written over
(the `standard` of kits/cdiscpilot01/kit.yaml), the test study SEP01, and a
generated kit (`study`), both over the default pair. Nothing is kept between
runs: a run builds the old vector in full once and rebuilds each edit from it
(ADR-026).

The steps, from an old build and an edited vector:

    compile    both vectors (the machine keeps every compile); the elements
               that differ (`candidate.element_changes`), and what that
               function does not see (`extra_elements`): a fragment changed
               outside its columns, lookups and row templates, another spec
               file, the list of datasets, the reporting event outside its six
               lists
    columns    from every changed element along the derives_from edges of the
               old and the new graph (section 4.2; static: they come from the
               specifications, not from the data) to every ADaM column it
               reaches; a working column, lookup or row template reaches the
               columns whose rule passes through it (`Build.through`)
    datasets   the datasets of those columns run again, every other dataset is
               the old build's table (`runner.run_project(given=...)`)
    analyses   an analysis that reads a reached column, whose ARS element or
               the element of its set, subset, method or grouping changed, or
               one of whose groupings lists other groups on the new data; then
               every analysis whose operations refer to one of these. The
               engine runs these; the results of every other analysis are the
               old build's. An analysis of the old event that the new one has
               not is taken out (every one, when no output is left)
    outputs    an output whose layout or ARS element changed, that one build
               has and the other has not, or whose layout names an affected
               analysis or named one taken out: its grid is built again; every
               other grid is the old build's. An output whose analyses use a
               grouping listed otherwise is predicted whole: its rows or
               columns may move, and a cell is named by its place (the review
               of std-2b, F4)
    cells      of an output built again, every cell whose results come from an
               affected analysis or one taken out (in the old or the new grid),
               or every cell of an output predicted whole

The diff (`diff`) names each changed decision with its old and its new
statement, what was predicted (the cells by ID) and rebuilt, and what changed:
ADaM columns (cells per column, with the path from the changed element),
results (before and after, with the names of their groups before and after),
cells (before and after, with their labels, results, analyses, and the reached
columns those analyses read), what waits for a decision and the build's
warnings (the compile's and, over catalog@4, the planned arms'). What changed
and was not predicted is a problem. Held against a full build of the edited
vector (`--full`), the rebuild must be the same: compiled files, ADaM tables
(their Arrow IPC bytes), results, groups, grids, cell paths, trace, what waits
for a decision and the warnings (`same`). Without `--full` a miss of the
prediction in what the rebuild keeps from the old build is not seen: only
`--full` checks.
"""

from __future__ import annotations

import json
import re
import shutil
import tempfile
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote, unquote

import yaml

from specfirst import importing
from specfirst import kit as kits
from specfirst.compile import compiler
from specfirst.compile.standard_form import StandardForm, StandardFormError
from specfirst.gen import display
from specfirst.gen import gold as kitgold
from specfirst.machine import ard, ars, graph, grid, results, runner
from specfirst.machine import registry as registries
from specfirst.machine import separation as sep
from specfirst.score import candidate
from specfirst.score.candidate import SUBJECT_KEY, Arms, Build, Data, Key, Machine

Out = Callable[[str], None]
# Elements that `candidate.element_changes` does not name.
EVENT = "ars:@event"  # the reporting event, outside its six lists: every analysis and output
EVERY = "adam:*"  # a spec file that is not a fragment: every column of every dataset
# The compiled ARS file and layouts as files: `element_changes` names what they change.
RENDERED = ("ars", "layout")
# The main list of contents: which analyses an output lists (`ars.listed_analyses`,
# read by the grids of layout v0).
CONTENTS = "mainListOfContents"
PARTS = ("titles", "columns", "rows", "footnotes")


class RebuildError(RuntimeError):
    """A study or an edit cannot be rebuilt: unknown, or its old vector does not build."""


@dataclass(frozen=True)
class Plants:
    """A planted defect of the rebuild (rule R5): each changes one set the graph predicts."""

    name: str
    elements: Callable[[set[str]], set[str]] | None = None  # the changed elements
    edges: Callable[[dict], bool] | None = None  # an edge of the graph is kept when true
    # derives_from edges added to the graph (std-3, issue #45: an edge that is too wide)
    extra_edges: tuple[dict, ...] = ()
    datasets: Callable[[set[str]], set[str]] | None = None  # the datasets run again
    analyses: Callable[[set[str]], set[str]] | None = None  # the analyses run again
    outputs: Callable[[set[str]], set[str]] | None = None  # the outputs built again
    cells: Callable[[set[str]], set[str]] | None = None  # the cells predicted


@dataclass
class Prediction:
    """What the graph says an edit reaches, and what the rebuild made again."""

    elements: list[str] = field(default_factory=list)
    columns: dict[str, list[str]] = field(default_factory=dict)  # column -> path from an element
    datasets: list[str] = field(default_factory=list)  # run again, in run order
    kept: list[str] = field(default_factory=list)  # taken from the old build
    analyses: list[str] = field(default_factory=list)  # run again
    removed: list[str] = field(default_factory=list)  # analyses the edited vector has not
    groupings: list[str] = field(default_factory=list)  # list other groups on the new data
    outputs: list[str] = field(default_factory=list)  # grids built again (or gone)
    whole: list[str] = field(default_factory=list)  # outputs predicted in full
    cells: list[str] = field(default_factory=list)
    note: str = ""  # why more than the graph says was built, if so
    # The outputs of the edited vector whose grid was built again, and what the edited
    # vector has in all: its analyses and its outputs (std-3, issue #45, item 4: what was
    # run again, out of how many).
    regridded: list[str] = field(default_factory=list)
    totals: dict[str, int] = field(default_factory=dict)

    def rerun(self) -> dict[str, list[int]]:
        """What was made again, out of how many: datasets, analyses, grids."""
        return {"datasets": [len(self.datasets), len(self.datasets) + len(self.kept)],
                "analyses": [len(self.analyses), self.totals.get("analyses", 0)],
                "outputs": [len(self.regridded), self.totals.get("outputs", 0)]}

    def as_dict(self) -> dict:
        return {"elements": self.elements, "columns": self.columns, "datasets": self.datasets,
                "kept": self.kept, "analyses": self.analyses, "removed": self.removed,
                "groupings": self.groupings, "outputs": self.outputs, "whole": self.whole,
                "cells": self.cells, "note": self.note, "rerun": self.rerun()}


# ---- what an edit changes in the compile --------------------------------------------------


def extra_elements(one: compiler.Compiled | None, two: compiler.Compiled | None) -> set[str]:
    """What two compiles change that `candidate.element_changes` does not name.

    `adam:<DATASET>.*` for a fragment of the dataset changed outside its
    columns, lookups and row templates, and for a dataset that one compile
    builds and the other does not; what a changed dataset spec changes
    (`_spec_changes`); `adam:*` for a changed file of another kind, except the
    ARS file and the layouts as files (`element_changes` names their parts);
    `ars:<output>` for an output under which the main list of contents lists
    other analyses; `ars:@event` for the reporting event changed in any other
    part outside its lists of sets, groupings, subsets, methods, analyses and
    outputs (its global display sections, for example).
    """
    empty = compiler.Compiled()
    one, two = one or empty, two or empty
    found: set[str] = set()
    for path in sorted(set(one.files) | set(two.files)):
        ours, theirs = one.files.get(path), two.files.get(path)
        if ours == theirs:
            continue
        parts = path.split("/")
        if parts[:2] == ["adam", "fragments"] and len(parts) >= 4:
            a = yaml.safe_load(ours or "") or {}
            b = yaml.safe_load(theirs or "") or {}
            rest = ({k: v for k, v in a.items() if k not in compiler.FRAGMENT_PARTS}
                    != {k: v for k, v in b.items() if k not in compiler.FRAGMENT_PARTS})
            if rest:
                found.add(f"adam:{parts[2].upper()}.*")
        elif len(parts) == 2 and parts[0] == "adam" and parts[1].endswith(".yaml"):
            found |= _spec_changes(parts[1][:-len(".yaml")].upper(), ours, theirs)
        elif parts[0] not in RENDERED:
            found.add(EVERY)
    for name in set(one.datasets) ^ set(two.datasets):
        found.add(f"adam:{name.upper()}.*")
    if (one.ars is None) != (two.ars is None):
        found.add(EVENT)
        return found
    keys = {k for k in set(one.ars or {}) | set(two.ars or {}) if k not in compiler.ARS_LISTS
            and (one.ars or {}).get(k) != (two.ars or {}).get(k)}
    if CONTENTS in keys:
        keys.discard(CONTENTS)
        event_one, event_two = ars.index(one.ars), ars.index(two.ars)
        for output in sorted(set(ars.outputs(event_one)) | set(ars.outputs(event_two))):
            if (ars.listed_analyses(event_one, output)
                    != ars.listed_analyses(event_two, output)):
                found.add(f"ars:{output}")
    if keys:
        found.add(EVENT)
    return found


def _spec_changes(dataset: str, ours: str | None, theirs: str | None) -> set[str]:
    """What a changed dataset spec of the compile (`adam/<dataset>.yaml`: its parent, the
    fragments it includes, its inputs, its output columns) changes. A fragment included or
    not is named by `element_changes` with its parts; an output column added or taken out
    is named here; the columns in another order, or any other part changed, change the
    whole dataset."""
    a, b = yaml.safe_load(ours or "") or {}, yaml.safe_load(theirs or "") or {}
    out_a, out_b = dict(a.get("output") or {}), dict(b.get("output") or {})
    columns_a, columns_b = out_a.pop("columns", None) or [], out_b.pop("columns", None) or []
    rest_a = {k: v for k, v in a.items() if k not in ("include", "output")}
    rest_b = {k: v for k, v in b.items() if k not in ("include", "output")}
    if not a or not b or rest_a != rest_b or out_a != out_b:
        return {f"adam:{dataset}.*"}
    kept_a = [column for column in columns_a if column in columns_b]
    kept_b = [column for column in columns_b if column in columns_a]
    if kept_a != kept_b:
        return {f"adam:{dataset}.*"}
    return {f"adam:{dataset}.{column}" for column in set(columns_a) ^ set(columns_b)}


def reach_columns(elements: list[str] | set[str], columns: dict[str, set[str]], edges: list[dict],
                  throughs: list[dict[str, list[str]]]) -> dict[str, list[str]]:
    """Every ADaM column that the changed elements reach, with the shortest path from one.

    `columns`: dataset -> the names of its output columns (old and new);
    `edges`: derives_from, from a derived column to its source; `throughs`:
    output column -> the working columns, lookups and row templates its rule
    passes through. An element names a column of a dataset, a working part
    (reaching the columns that pass through it), or every column (`*`).
    """
    following: dict[str, set[str]] = {}
    for edge in edges:
        following.setdefault(edge["to"], set()).add(edge["from"])
    found: dict[str, list[str]] = {}
    queue: deque[str] = deque()

    def seed(column: str, path: list[str]) -> None:
        if column not in found:
            found[column] = path
            queue.append(column)

    for element in sorted(elements):
        if element == EVERY:
            for dataset in sorted(columns):
                for name in sorted(columns[dataset]):
                    seed(graph.adam_id(dataset, name), [element])
            continue
        if not element.startswith("adam:"):
            continue
        dataset, _, name = element[len("adam:"):].partition(".")
        names = columns.get(dataset, set())
        if name == "*":
            for other in sorted(names):
                seed(graph.adam_id(dataset, other), [element])
        elif name in names:
            seed(element, [element])
        else:
            for other in sorted(names):
                column = graph.adam_id(dataset, other)
                if any(name in (through.get(column) or ()) for through in throughs):
                    seed(column, [element, column])
    while queue:
        column = queue.popleft()
        for derived in sorted(following.get(column, ())):
            if derived.startswith("adam:"):
                seed(derived, [*found[column], derived])
    return found


def _dataset(column: str) -> str:
    return column[len("adam:"):].split(".", 1)[0]


def _references(event: ars.Event, analysis: dict) -> set[str]:
    return {str(reference.get("analysisId"))
            for reference in analysis.get("referencedAnalysisOperations") or []}


def affected_analyses(event: ars.Event, elements: set[str], columns: set[str],
                      groupings: set[str]) -> set[str]:
    """The analyses of an event that an edit reaches (see the module's text)."""
    found = set()
    for name, analysis in event.analyses.items():
        used = {entry["groupingId"] for entry in analysis.get("orderedGroupings") or []}
        parts = {name, analysis.get("analysisSetId"), analysis.get("dataSubsetId"),
                 analysis.get("methodId"), *used}
        if (EVENT in elements or any(f"ars:{part}" in elements for part in parts if part)
                or used & groupings
                or any(graph.adam_id(dataset, variable) in columns
                       for _, dataset, variable in ars.reads(event, name, SUBJECT_KEY))):
            found.add(name)
    grown = True
    while grown:
        grown = False
        for name, analysis in event.analyses.items():
            if name not in found and _references(event, analysis) & found:
                found.add(name)
                grown = True
    return found


def layout_analyses(event: ars.Event, layout: dict) -> set[str]:
    """The analyses a layout names anywhere, and those their operations refer to."""
    found: set[str] = set()

    def walk(node: object) -> None:
        if isinstance(node, str) and node in event.analyses:
            found.add(node)
        elif isinstance(node, dict):
            for child in node.values():
                walk(child)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(layout)
    stack = list(found)
    while stack:
        for name in _references(event, event.analyses[stack.pop()]):
            if name in event.analyses and name not in found:
                found.add(name)
                stack.append(name)
    return found


def _output_of(layout: dict) -> str:
    return display.output_id(layout)


def _prefix(output: str) -> str:
    return f"cell:{quote(output, safe='')}/"


def cell_output(cell: str) -> str:
    """The output of a cell ID (`cell:<output, quoted>/...`)."""
    return unquote(cell[len("cell:"):].split("/", 1)[0])


# ---- the rebuild ------------------------------------------------------------------------


def _engine_tables(event: ars.Event, adam: dict) -> dict[str, ard.Table]:
    """The columns the analyses read, as `Machine._tables` gives them to the engine."""
    tables = {}
    for dataset, names in ars.columns(event, SUBJECT_KEY).items():
        table = adam.get(dataset)
        if table is None:
            raise ard.EngineError(f"the tables read {dataset}, which was not built")
        missing = sorted(set(names) - set(table.column_names))
        if missing:
            raise ard.EngineError(f"dataset {dataset} has no column {', '.join(missing)}")
        tables[dataset] = ard.table_from_arrow(dataset, table.select(names))
    return tables


def _listed(data: dict) -> dict[str, dict]:
    return {grouping["id"]: grouping for grouping in data.get("analysisGroupings") or []}


class Rebuilder:
    """Rebuild an edited vector from the full build of the old one, on one dataset."""

    def __init__(self, machine: Machine, data: Data, old: Build, old_arms: Arms,
                 plants: Plants | None = None):
        if not old.ok:
            raise RebuildError(f"the old vector does not build on {data.name}: {old.failure}")
        self.machine = machine
        self.data = data
        self.old = old
        self.old_arms = old_arms
        self.plants = plants
        self.sdtm = None if data.sdtm is None else {
            stem: set(table.column_names) for stem, table in data.sdtm.items()}
        self._old_listed: dict[str, dict] | None = None

    def rebuild(self, records: list[dict], arms: Arms) -> tuple[Build, Prediction]:
        """The build of `records` from the old build, and what the graph predicted."""
        built = Build(self.data.name, [dict(r) for r in records],
                      reviewed=self.machine.build_reviewed)
        prediction = Prediction()
        compiled = self.machine.compile(records, self.sdtm)
        if isinstance(compiled, str):
            built.failure = compiled
            prediction.note = "the edited vector does not compile"
            return built, prediction
        old_compiled = self.machine.compile(self.old.records, self.sdtm)
        old_compiled = None if isinstance(old_compiled, str) else old_compiled
        elements = candidate.element_changes(old_compiled, compiled) | extra_elements(
            old_compiled, compiled)
        if self.plants and self.plants.elements:
            elements = self.plants.elements(elements)
        prediction.elements = sorted(elements)
        built.files, built.ars, built.layouts = dict(compiled.files), compiled.ars, dict(
            compiled.layouts)
        waits: dict[str, set] = {}
        for key, parts in compiled.pending.items():
            for part in parts:
                waits.setdefault(part, set()).add(key)
        built.pending = {part: tuple(sorted(keys)) for part, keys in sorted(waits.items())}
        built.warnings = list(compiled.warnings)
        built.not_produced.update({part.removeprefix("output:"): why
                                   for part, why in compiled.left_out.items()
                                   if part.startswith("output:")})
        try:
            if self.data.adam is not None:
                built.adam = dict(self.data.adam)
            else:
                self._adam(built, compiled, prediction)
                problem = candidate.no_treatment_start(
                    built, self.data,
                    dict((self.machine.built.adam.get("ADSL") or {}).get("inputs") or {}))
                if problem:
                    built.failure = f"ADaM: {problem}"
                    return built, prediction
            self._tables(built, arms, prediction, elements)
            if built.reviewed:
                # The grids it takes from the old build carry the old vector's stamp.
                self.machine.stamp(built, compiled)
        except (runner.RunnerError, graph.GraphError) as error:
            built.failure = f"ADaM: {error}"
        except (ars.ArsError, ard.EngineError, results.ResultsError,
                registries.RegistryError, kitgold.GoldError) as error:
            built.failure = f"results: {error}"
        return built, prediction

    # ---- ADaM ----

    def _adam(self, built: Build, compiled: compiler.Compiled, prediction: Prediction) -> None:
        import pyarrow.parquet as pq

        if not compiled.datasets:
            return
        work = Path(tempfile.mkdtemp(prefix="specfirst-rebuild-"))
        try:
            # The folder of `Machine._adam`, file for file.
            shutil.copytree(self.machine.house.directory / "adam",
                            work / candidate.HOUSE / "adam")
            for stem, table in (self.data.sdtm or {}).items():
                (work / candidate.SDTM).mkdir(parents=True, exist_ok=True)
                pq.write_table(table, work / candidate.SDTM / f"{stem}.parquet")
            for relative, text in built.files.items():
                path = work / candidate.SPEC / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="ascii", newline="\n")
            project = {"yamaa": compiler.YAMAA_VERSION, "type": "project",
                       "adam": {"specs": [f"{name.lower()}.yaml" for name in compiled.datasets]}}
            (work / candidate.PROJECT).write_text(compiler.canonical_yaml(project),
                                                  encoding="ascii", newline="\n")
            # The graph first: it reads the specifications, not the data.
            plans = runner.resolve_project(work, candidate.PROJECT, candidate.SDTM)
            kit = kits.Kit(id="score", title="a build of the scorer", tier="A", engines={},
                           sources={}, project=candidate.PROJECT, sdtm=candidate.SDTM,
                           reference="", claims=None, documents=(), files=(), trace_gaps={})
            trace = graph.build_graph(kit, work, plans)
            # Set on the build once its ADaM is built, as the full build sets them.
            new_edges = [edge for edge in trace.edges if edge["type"] == "derives_from"]
            new_through = candidate.passes_through(plans, self.data.sdtm or {})
            columns = {plan.name: set(plan.columns) for plan in plans}
            for name, table in self.old.adam.items():
                columns.setdefault(name, set()).update(table.column_names)
            edges = [*self.old.edges, *new_edges]
            if self.plants and self.plants.edges:
                edges = [edge for edge in edges if self.plants.edges(edge)]
            if self.plants and self.plants.extra_edges:
                edges += [dict(edge) for edge in self.plants.extra_edges]
            prediction.columns = reach_columns(prediction.elements, columns, edges,
                                               [self.old.through, new_through])
            datasets = {_dataset(column) for column in prediction.columns}
            if self.plants and self.plants.datasets:
                datasets = self.plants.datasets(datasets)
            given = {plan.name: self.old.adam[plan.name] for plan in plans
                     if plan.name not in datasets and plan.name in self.old.adam}
            prediction.datasets = [plan.name for plan in plans if plan.name not in given]
            prediction.kept = [plan.name for plan in plans if plan.name in given]
            made = runner.run_project(work, candidate.PROJECT, candidate.SDTM, given=given)
            built.adam = {plan.name: plan.table for plan in made}
            built.edges, built.through = new_edges, new_through
        finally:
            shutil.rmtree(work, ignore_errors=True)

    # ---- results and grids ----

    def old_listed(self) -> dict[str, dict]:
        """The groupings of the old build as its event listed them."""
        if self._old_listed is None:
            if self.old.ars is None:
                self._old_listed = {}
            else:
                tables = _engine_tables(ars.index(self.old.ars), self.old.adam)
                self._old_listed = _listed(kitgold.resolve_groupings(
                    self.old.ars, tables, self.old.layouts, self.old_arms,
                    kitgold.planned_columns(self.machine.catalog)))
        return self._old_listed

    def _tables(self, built: Build, arms: Arms, prediction: Prediction,
                elements: set[str]) -> None:
        old_event = None if self.old.ars is None else ars.index(self.old.ars)
        old_units = {_output_of(layout): unit for unit, layout in self.old.layouts.items()}
        if built.ars is None:
            # No output is included: every analysis and output of the old build is gone.
            prediction.removed = sorted(old_event.analyses) if old_event else []
            prediction.outputs = prediction.whole = sorted(old_units)
            prediction.totals = {"analyses": 0, "outputs": 0}
            return
        event = ars.index(built.ars)
        if event.problems:
            raise ars.ArsError("; ".join(event.problems[:5]))
        tables = _engine_tables(event, built.adam)
        # The planned arms' warnings join the compile's, as in the full build
        # (score.candidate; review P3-1 of catalog-4d1, part 4d1b).
        listed = kitgold.resolve_groupings(built.ars, tables, built.layouts, arms,
                                           kitgold.planned_columns(self.machine.catalog),
                                           built.warnings, built.adam.get("ADSL"))
        new_listed, old_listed = _listed(listed), self.old_listed()
        groupings = {name for name in set(new_listed) | set(old_listed)
                     if new_listed.get(name) != old_listed.get(name)}
        prediction.groupings = sorted(groupings)
        event = ars.index(listed)
        if event.problems:
            raise kitgold.GoldError("the reporting event is not usable: "
                                    + "; ".join(event.problems[:5]))
        binding = ars.bind(event, self.machine.registry, {})
        affected = affected_analyses(event, elements, set(prediction.columns), groupings)
        if self.plants and self.plants.analyses:
            affected = self.plants.analyses(affected)
        prediction.analyses = sorted(affected & set(event.analyses))
        removed = set(old_event.analyses) - set(event.analyses) if old_event else set()
        prediction.removed = sorted(removed)
        engine = ard.Engine(event, self.machine.registry, binding, tables, SUBJECT_KEY)
        rows = [result.row() for name in prediction.analyses for result in engine.results(name)]
        rows += [dict(row) for row in self.old.ard.values()
                 if row["analysis_id"] in event.analyses and row["analysis_id"] not in affected]
        rows.sort(key=lambda row: row["id"])
        kept = {row_id: row["analysis_id"] for row_id, row in self.old.ard.items()}
        decimals = {row_id: number for row_id, number in self.old.decimals.items()
                    if kept.get(row_id) in event.analyses and kept.get(row_id) not in affected}
        decimals.update(engine.data_decimals())
        built.decimals = dict(sorted(decimals.items()))
        built.groups = {
            (grouping["id"], group["id"]): {"name": group.get("name"),
                                            "condition": group.get("condition")}
            for grouping in listed.get("analysisGroupings") or []
            for group in grouping.get("groups") or []}
        built.ard = results.by_id(rows)
        # The outputs built again: whole when the layout or the output's ARS element
        # changed; else when the layout names an affected analysis, or named one taken out.
        whole, reached = set(), set()
        for unit, layout in sorted(built.layouts.items()):
            output = _output_of(layout)
            if (old_units.get(output) != unit or EVENT in elements
                    or f"ars:{output}" in elements
                    or any(element.startswith(f"layout:{unit}/") for element in elements)
                    or layout_groupings(event, layout) & groupings
                    or (old_event is not None and output in old_units and layout_groupings(
                        old_event, self.old.layouts[old_units[output]]) & groupings)):
                whole.add(output)
            elif layout_analyses(event, layout) & affected:
                reached.add(output)
            elif removed and old_event is not None and output in old_units and (
                    layout_analyses(old_event, self.old.layouts[old_units[output]]) & removed):
                reached.add(output)
        rebuilt = whole | reached
        if self.plants and self.plants.outputs:
            rebuilt = self.plants.outputs(rebuilt)
            whole &= rebuilt
        for unit, layout in sorted(built.layouts.items()):
            output = _output_of(layout)
            built.outputs[output] = unit
            if output not in rebuilt:
                self._keep(built, output)
                continue
            try:
                made = display.build(event, layout, built.ard, built.decimals)
            except display.DisplayError as error:
                built.not_produced[output] = f"display: {error}"
                continue
            problems = grid.grid_problems(made, self.machine.root)
            if problems:
                built.not_produced[output] = "grid: " + "; ".join(problems[:3])
                continue
            built.grids[output] = made
            built.paths.update(candidate.cell_paths(event, made, built.ard))
        gone = set(old_units) - set(built.outputs)
        prediction.outputs = sorted(rebuilt | gone)
        prediction.whole = sorted(whole | gone)
        prediction.regridded = sorted(rebuilt & set(built.outputs))
        prediction.totals = {"analyses": len(event.analyses), "outputs": len(built.outputs)}

    def _keep(self, built: Build, output: str) -> None:
        """An output the edit does not reach: its grid and paths are the old build's."""
        if output in self.old.grids:
            built.grids[output] = self.old.grids[output]
            prefix = _prefix(output)
            built.paths.update({cell: path for cell, path in self.old.paths.items()
                                if cell.startswith(prefix)})
        elif output in self.old.not_produced and output not in built.not_produced:
            built.not_produced[output] = self.old.not_produced[output]


def layout_groupings(event: ars.Event, layout: dict) -> set[str]:
    """The groupings the analyses a layout names use: when one of them lists other groups,
    the rows or the columns of the output may move."""
    return {entry["groupingId"] for name in layout_analyses(event, layout)
            for entry in event.groupings_of(event.analyses[name])}


def predicted_cells(old: Build, new: Build, prediction: Prediction,
                    plants: Plants | None = None) -> set[str]:
    """The cells of the rebuilt outputs that the graph says the edit reaches: those whose
    results come from an analysis run again or taken out, and every cell of an output
    predicted whole."""
    analyses = set(prediction.analyses) | set(prediction.removed)
    whole = set(prediction.whole)
    found = set()
    for output in prediction.outputs:
        for build in (old, new):
            made = build.grids.get(output)
            for row in (made or {}).get("rows") or []:
                for cell in row["cells"]:
                    path = build.paths.get(cell["id"])
                    if output in whole or (path is not None and set(path.analyses) & analyses):
                        found.add(cell["id"])
    if plants and plants.cells:
        found = plants.cells(found)
    return found


# ---- what changed -----------------------------------------------------------------------


def _plain(value: object) -> object:
    return sep._canonical(value)


def column_changes(one: dict, two: dict) -> dict[str, int]:
    """ADaM column -> the cells that differ, row by row in table order; a column or a
    dataset that one side has and the other has not counts with all its rows."""
    found = {}
    for name in sorted(set(one) | set(two)):
        first, second = one.get(name), two.get(name)
        names = sorted(set(first.column_names if first is not None else ())
                       | set(second.column_names if second is not None else ()))
        for column in names:
            if (first is None or second is None or column not in first.column_names
                    or column not in second.column_names):
                table = first if second is None or column not in second.column_names else second
                count = table.num_rows
            else:
                a = [_plain(v) for v in first.column(column).to_pylist()]
                b = [_plain(v) for v in second.column(column).to_pylist()]
                count = sum(1 for x, y in zip(a, b, strict=False) if x != y) + abs(len(a) - len(b))
            if count:
                found[graph.adam_id(name, column)] = count
    return found


def _text(value: object) -> str:
    return json.dumps(value, sort_keys=True, default=str)


def _groups_of(row: dict) -> list[tuple[str, str]]:
    """The (grouping, group) pairs of an ARD row whose group is named by its ID."""
    found, n = [], 1
    while f"group{n}_groupingId" in row:
        if f"group{n}_groupId" in row:
            found.append((str(row[f"group{n}_groupingId"]), str(row[f"group{n}_groupId"])))
        n += 1
    return found


def result_changes(one: dict[str, dict], two: dict[str, dict],
                   groups_one: dict | None = None, groups_two: dict | None = None) -> list[dict]:
    """The ARD rows that differ, or that one side has: ID, analysis, value before and after.
    Given the groups of each build, a row's groups are named before and after: a group ID
    is a position, and an edit of the groups can give it another group."""
    found = []
    for key in sorted(set(one) | set(two)):
        a, b = one.get(key), two.get(key)
        if _text(a) == _text(b):
            continue
        item = {"id": key, "analysis": (a or b)["analysis_id"],
                "before": None if a is None else _plain(a.get("raw_value")),
                "after": None if b is None else _plain(b.get("raw_value"))}
        if groups_one is not None and groups_two is not None:
            named = []
            for pair in _groups_of(a or b):
                before = (groups_one.get(pair) or {}).get("name") if a is not None else None
                after = (groups_two.get(pair) or {}).get("name") if b is not None else None
                named.append({"grouping": pair[0], "group": pair[1], "before": before,
                              "after": after})
            if named:
                item["groups"] = named
        found.append(item)
    return found


def _labels(made: dict | None) -> dict[str, tuple]:
    found = {}
    for row in (made or {}).get("rows") or []:
        columns = {column["id"]: column["label"] for column in made["columns"]}
        for cell in row["cells"]:
            found[cell["id"]] = (row.get("label"), columns.get(cell["column"]))
    return found


def cell_changes(one: dict[str, dict], two: dict[str, dict]) -> tuple[list[dict], dict]:
    """The printed cells that differ, in grid order, and the other parts of a grid that
    differ (titles, column labels, row labels, footnotes) per output. A cell is labelled
    as the new grid labels it (else the old); where the old grid labels it otherwise, its
    old labels are given too: a cell ID is a position."""
    cells, parts = [], {}
    for output in sorted(set(one) | set(two)):
        a = sep.printed(one[output]) if output in one else None
        b = sep.printed(two[output]) if output in two else None
        old_labels, new_labels = _labels(one.get(output)), _labels(two.get(output))
        order = []
        for made in (one.get(output), two.get(output)):
            for row in (made or {}).get("rows") or []:
                order += [cell["id"] for cell in row["cells"] if cell["id"] not in order]
        for cell in order:
            before = None if a is None else a["cells"].get(cell)
            after = None if b is None else b["cells"].get(cell)
            if before != after:
                row, column = new_labels.get(cell) or old_labels[cell]
                item = {"output": output, "cell": cell, "row": row, "column": column,
                        "before": before, "after": after}
                if cell in old_labels and old_labels[cell] != (row, column):
                    item["row_before"], item["column_before"] = old_labels[cell]
                cells.append(item)
        differing = [part for part in PARTS if (a or {}).get(part) != (b or {}).get(part)]
        if differing:
            parts[output] = differing
    return cells, parts


# ---- the full build, held to the rebuild ------------------------------------------------


def _ipc(table) -> bytes:
    import pyarrow as pa

    sink = pa.BufferOutputStream()
    with pa.ipc.new_stream(sink, table.schema) as writer:
        writer.write_table(table)
    return sink.getvalue().to_pybytes()


# The folder a build runs yamaa in (`Machine._adam`, `Rebuilder._adam`): a name of tempfile's.
_WORK = re.compile(r"\S*specfirst-(?:score|rebuild)-[A-Za-z0-9_]+")


def unpath(text: str | None) -> str | None:
    """A failure without the temporary folder of its build, which differs in every run."""
    return None if text is None else _WORK.sub("<work>", text)


def _keyed(one: dict, two: dict) -> list[str]:
    return sorted(str(key) for key in set(one) | set(two)
                  if _text(one.get(key)) != _text(two.get(key)))


def same(rebuilt: Build, full: Build) -> list[str]:
    """How a rebuild differs from the full build of the same vector; empty when it is the
    same: compiled files, ARS file, layouts, ADaM tables (Arrow IPC bytes, in run order),
    results, the decimals of the data, groups, grids, outputs not produced, cell paths,
    trace, pending, warnings."""
    found = []
    if unpath(rebuilt.failure) != unpath(full.failure):
        found.append(f"failure: {unpath(rebuilt.failure)!r} in the rebuild, "
                     f"{unpath(full.failure)!r} in full")
    for name in ("files", "layouts", "ard", "decimals", "grids", "not_produced", "outputs",
                 "pending", "through"):
        keys = _keyed(getattr(rebuilt, name), getattr(full, name))
        if keys:
            found.append(f"{name}: {len(keys)} differ, for example {', '.join(keys[:3])}")
    for name in ("ars", "edges", "warnings"):
        if _text(getattr(rebuilt, name)) != _text(getattr(full, name)):
            found.append(f"{name}: differ")
    groups = _keyed({"/".join(k): v for k, v in rebuilt.groups.items()},
                    {"/".join(k): v for k, v in full.groups.items()})
    if groups:
        found.append(f"groups: {len(groups)} differ, for example {', '.join(groups[:3])}")
    paths = _keyed({k: [list(p.ard), list(p.analyses)] for k, p in rebuilt.paths.items()},
                   {k: [list(p.ard), list(p.analyses)] for k, p in full.paths.items()})
    if paths:
        found.append(f"paths: {len(paths)} differ, for example {', '.join(paths[:3])}")
    if list(rebuilt.adam) != list(full.adam):
        found.append(f"ADaM: datasets {list(rebuilt.adam)} in the rebuild, {list(full.adam)} "
                     "in full")
    for name in rebuilt.adam:
        if name in full.adam and _ipc(rebuilt.adam[name]) != _ipc(full.adam[name]):
            changed = column_changes({name: rebuilt.adam[name]}, {name: full.adam[name]})
            found.append(f"ADaM {name}: the tables differ"
                         + (f" in {', '.join(sorted(changed)[:5])}" if changed else
                            " in their bytes only"))
    return found


# ---- the diff ---------------------------------------------------------------------------


def statement(form: StandardForm, key: Key, value: dict | None) -> str | None:
    """The standard-form statement of a decision value, or why there is none."""
    if value is None:
        return None
    try:
        return form.render(key[0], key[1], value)
    except (StandardFormError, KeyError, ValueError) as error:
        return f"(no statement: {error})"


def changed_decisions(form: StandardForm, old: list[dict], new: list[dict]) -> list[dict]:
    """The decisions whose value differs: old and new value and statement."""
    a = {(r["id"], r["unit"]): r.get("value") for r in old}
    b = {(r["id"], r["unit"]): r.get("value") for r in new}
    found = []
    for key in sorted(set(a) | set(b)):
        if _text(a.get(key)) != _text(b.get(key)):
            found.append({"id": key[0], "unit": key[1], "old": a.get(key), "new": b.get(key),
                          "old_statement": statement(form, key, a.get(key)),
                          "new_statement": statement(form, key, b.get(key))})
    return found


def diff(name: str, form: StandardForm, old: Build, new: Build, prediction: Prediction,
         full: Build | None = None, plants: Plants | None = None) -> dict:
    """The diff of one edit. What changed is read from the full build when there is one
    (the truth), else from the rebuild."""
    truth = full if full is not None else new
    cells = predicted_cells(old, new, prediction, plants)
    prediction.cells = sorted(cells)
    made = {"edit": name, "data": new.data,
            "decisions": changed_decisions(form, old.records, new.records),
            "predicted": prediction.as_dict(),
            "failure": unpath(truth.failure)}
    if full is not None:
        made["full"] = same(new, full)
    if truth.failure:
        made["changed"] = {}
        made["not_predicted"] = {}
        made["referee"] = "full" if full is not None else "rebuild"
        return made
    columns = column_changes(old.adam, truth.adam)
    rows = result_changes(old.ard, truth.ard, old.groups, truth.groups)
    changed_cells, parts = cell_changes(old.grids, truth.grids)
    # An analysis taken out is predicted: its results and cells go.
    analyses = set(prediction.analyses) | set(prediction.removed)
    for item in changed_cells:
        path = truth.paths.get(item["cell"]) or old.paths.get(item["cell"])
        item["ard"] = list(path.ard) if path else []
        item["analyses"] = list(path.analyses) if path else []
        event = ars.index(truth.ars if truth.paths.get(item["cell"]) else old.ars)
        reads = sorted({graph.adam_id(dataset, variable)
                        for name_ in item["analyses"] if name_ in event.analyses
                        for _, dataset, variable in ars.reads(event, name_, SUBJECT_KEY)})
        item["columns"] = {column: prediction.columns[column] for column in reads
                           if column in prediction.columns}
        item["affected"] = sorted(set(item["analyses"]) & analyses)
    # What waits for a decision without a value, and the build's warnings (the compile's,
    # and over catalog@4 the planned arms with subjects and none in a set): shown, not
    # predicted. The rebuild makes both as the full build does: its `_tables` passes
    # `built.warnings` to `resolve_groupings` (review P3-1 of catalog-4d1, part 4d1b).
    pending = {element: {"before": list(old.pending.get(element) or ()),
                         "after": list(truth.pending.get(element) or ())}
               for element in sorted(set(old.pending) | set(truth.pending))
               if old.pending.get(element) != truth.pending.get(element)}
    warnings = {"before": [w for w in old.warnings if w not in truth.warnings],
                "after": [w for w in truth.warnings if w not in old.warnings]}
    made["changed"] = {
        "columns": {column: {"cells": count, "path": prediction.columns.get(column)}
                    for column, count in columns.items()},
        "results": rows, "cells": changed_cells, "outputs": parts, "pending": pending,
        "warnings": warnings}
    made["not_predicted"] = {
        "columns": sorted(set(columns) - set(prediction.columns)),
        "results": sorted(row["id"] for row in rows if row["analysis"] not in analyses),
        "cells": sorted(item["cell"] for item in changed_cells if item["cell"] not in cells),
        "outputs": sorted(set(parts) - set(prediction.outputs))}
    predicted_results = {row_id for ard_rows in (old.ard, truth.ard)
                         for row_id, row in ard_rows.items() if row["analysis_id"] in analyses}
    made["surplus"] = surplus(cells, {item["cell"] for item in changed_cells},
                              set(prediction.columns), set(columns), predicted_results,
                              {row["id"] for row in rows})
    made["referee"] = "full" if full is not None else "rebuild"
    return made


def _share(part: int, whole: int) -> float | None:
    return None if not whole else round(part / whole, 4)


def _counts(predicted: set[str], changed: set[str]) -> dict:
    """Predicted, changed, changed and predicted, and the surplus: predicted, unchanged."""
    caught = predicted & changed
    return {"predicted": len(predicted), "changed": len(changed), "caught": len(caught),
            "surplus": len(predicted - changed),
            "share": _share(len(predicted - changed), len(predicted))}


def surplus(cells: set[str], changed_cells: set[str], columns: set[str],
            changed_columns: set[str], results: set[str], changed_results: set[str]) -> dict:
    """What the graph predicted and the data did not change (std-3, issue #45, item 2):
    for cells (in all and by output), results and ADaM columns, the counts predicted,
    changed, changed and predicted (`caught`), and the surplus with its share of the
    predicted. A surplus is no failure: a static graph reaches what a value the data do
    not tell apart cannot change (ADR-026, decision 6). A miss is: `not_predicted`."""
    by_output = {}
    for output in sorted({cell_output(cell) for cell in cells | changed_cells}):
        by_output[output] = _counts({c for c in cells if cell_output(c) == output},
                                    {c for c in changed_cells if cell_output(c) == output})
    return {"cells": _counts(cells, changed_cells), "by_output": by_output,
            "results": _counts(results, changed_results),
            "columns": _counts(columns, changed_columns)}


def sound(made: dict) -> bool:
    """Every observed change was predicted (the reading of issue #45: observed within
    predicted). Observed is the full build's when the diff has one (`referee` full)."""
    return not made.get("failure") and not any((made.get("not_predicted") or {}).values())


def equal(made: dict) -> bool:
    """The strict reading of PLAN.md section 13.4: the predicted cells are the changed
    cells, no more and no fewer."""
    counts = ((made.get("surplus") or {}).get("cells") or {})
    return sound(made) and counts.get("surplus", 0) == 0


def problems(made: dict, strict: bool = False) -> list[str]:
    """What fails a diff: a change the graph did not predict, a rebuild unlike the full
    build of the same vector. With `strict` (the strict reading of PLAN.md section 13.4,
    ADR-028) also a predicted cell that did not change."""
    found = [f"not predicted: {kind} {item}" for kind, items in
             sorted((made.get("not_predicted") or {}).items()) for item in items]
    found += [f"the rebuild and the full build: {line}" for line in made.get("full") or []]
    if strict:
        counts = ((made.get("surplus") or {}).get("by_output") or {})
        found += [f"predicted and unchanged: {item['surplus']} of {item['predicted']} cells "
                  f"of {output}" for output, item in counts.items() if item["surplus"]]
    return found


def lines(made: dict) -> list[str]:
    """A diff as text."""
    said = [f"rebuild --diff {made['edit']} on {made['data']}:"]
    for item in made["decisions"]:
        said.append(f"  {item['id']} ({item['unit']}): {item['old_statement']!r} -> "
                    f"{item['new_statement']!r}")
    if not made["decisions"]:
        said.append("  no decision changes")
    p = made["predicted"]
    reached = sorted(p["columns"])
    said.append(f"  predicted: {len(p['elements'])} spec elements; {len(reached)} ADaM columns"
                + (f" ({', '.join(c[len('adam:'):] for c in reached[:8])}"
                   + (", ..." if len(reached) > 8 else "") + ")" if reached else "")
                + f"; {len(p['analyses']) + len(p['removed'])} analyses; outputs "
                + f"{', '.join(p['outputs']) or 'none'}"
                + (f" (whole: {', '.join(p['whole'])})" if p["whole"] else "")
                + f"; {len(p['cells'])} cells")
    said.append(f"  rebuilt: ADaM {', '.join(p['datasets']) or 'none'}"
                + (f" (kept: {', '.join(p['kept'])})" if p["kept"] else "")
                + f"; {len(p['analyses'])} analyses run again"
                + (f", {len(p['removed'])} taken out" if p["removed"] else "")
                + (f"; groupings listed otherwise: {', '.join(p['groupings'])}"
                   if p["groupings"] else ""))
    if made.get("failure"):
        said.append(f"  the edited vector fails: {made['failure']}")
    changed = made.get("changed") or {}
    if changed:
        columns = changed["columns"]
        said.append("  changed: ADaM " + (", ".join(
            f"{c[len('adam:'):]} {v['cells']}" for c, v in list(columns.items())[:8])
            + (", ..." if len(columns) > 8 else "") if columns else "none")
            + f"; {len(changed['results'])} results; {len(changed['cells'])} cells"
            + places_text(place_counts(made))
            + (f"; output parts {changed['outputs']}" if changed["outputs"] else "")
            + (f"; pending {len(changed['pending'])}" if changed["pending"] else "")
            + (f"; warnings {len(changed['warnings']['before'])} gone, "
               f"{len(changed['warnings']['after'])} new"
               if changed["warnings"]["before"] or changed["warnings"]["after"] else ""))
        for item in changed["cells"][:6]:
            said.append(f"    {cell_line(item)}")
        if len(changed["cells"]) > 6:
            said.append(f"    ... {len(changed['cells']) - 6} more cells")
    if "full" in made:
        said.append("  the full build of the edited vector: "
                    + ("the same, byte for byte" if not made["full"] else
                       f"{len(made['full'])} differences"))
    said += surplus_lines(made)
    for problem in problems(made):
        said.append(f"  problem: {problem}")
    return said


def _percent(share: float | None) -> str:
    return "-" if share is None else f"{100 * share:.1f}%"


def surplus_lines(made: dict) -> list[str]:
    """The reading of issue #45 as text: what was run again, whether every observed change
    was predicted, and the surplus by output."""
    said = []
    rerun = (made.get("predicted") or {}).get("rerun")
    if rerun:
        said.append("  run again: " + ", ".join(
            f"{kind} {done} of {whole}" for kind, (done, whole) in rerun.items()))
    counts = made.get("surplus")
    if not counts:
        return said
    cells = counts["cells"]
    referee = "the full build" if made.get("referee") == "full" else (
        "the rebuild itself (no --full: a miss in what it kept is not seen)")
    said.append(f"  sound: {'yes' if sound(made) else 'NO'}, observed by {referee}: "
                f"{cells['caught']} of {cells['changed']} changed cells predicted, "
                f"{counts['results']['caught']} of {counts['results']['changed']} results, "
                f"{counts['columns']['caught']} of {counts['columns']['changed']} ADaM columns")
    said.append(f"  surplus: {cells['surplus']} of {cells['predicted']} predicted cells "
                f"unchanged ({_percent(cells['share'])}); results "
                f"{counts['results']['surplus']} of {counts['results']['predicted']}; "
                f"ADaM columns {counts['columns']['surplus']} of "
                f"{counts['columns']['predicted']}; equal (the strict reading): "
                f"{'yes' if equal(made) else 'no'}")
    for output, item in counts["by_output"].items():
        said.append(f"    {output}: predicted {item['predicted']}, changed {item['changed']}, "
                    f"surplus {item['surplus']} ({_percent(item['share'])})")
    return said


def place_counts(made: dict) -> dict[str, int]:
    """How the changed cells of a diff stand, a cell being a place (`cell_changes`):
    `moved`, another row or column stood at the place before the edit (its text before is
    that row's); `gone`, the table no longer has the place; `new`, the table had no such
    place. A table whose rows move (the age groups) changes most of its cells by place
    while the rows that stay print the same: these counts say so."""
    cells = (made.get("changed") or {}).get("cells") or []
    return {
        "moved": sum(1 for item in cells if item.get("before") is not None
                     and item.get("after") is not None
                     and any(f"{part}_before" in item and item[f"{part}_before"] != item[part]
                             for part in ("row", "column"))),
        "gone": sum(1 for item in cells if item.get("after") is None),
        "new": sum(1 for item in cells if item.get("before") is None)}


def places_text(counts: dict[str, int]) -> str:
    """The counts of `place_counts` in words, or nothing when every changed cell stays
    in its row and column."""
    said = [text for key, text in (
        ("moved", "at a place another row or column held before"),
        ("gone", "at a place the table no longer has"),
        ("new", "at a new place")) if counts.get(key) for text in [f"{counts[key]} {text}"]]
    return f" ({'; '.join(said)})" if said else ""


def cell_line(item: dict) -> str:
    """A changed cell as text. A cell ID is a place (`cell_changes`): where another row or
    column stood at the place before the edit, its labels are named, so that the text
    before is not read as the old text of the row the cell has now."""
    was = (f" (before: [{item['row_before']} | {item['column_before']}])"
           if "row_before" in item else "")
    return (f"{item['output']} [{item['row']} | {item['column']}]{was}: "
            f"{item['before']!r} -> {item['after']!r}")


def dumps(made: dict) -> str:
    """A diff as canonical JSON text."""
    return json.dumps(made, indent=1, sort_keys=True, default=str) + "\n"


def write(made: dict, path: Path) -> None:
    """A diff as canonical JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps(made), encoding="ascii", newline="\n")


# ---- studies ----------------------------------------------------------------------------


@dataclass(frozen=True)
class Edit:
    """A scripted edit: one decision to one value (None takes it out), and what it shows."""

    name: str
    key: Key
    value: dict | None
    shows: str


@dataclass
class Study:
    """A compiled study: a machine, a dataset, the old vector and its arms."""

    name: str
    machine: Machine
    data: Data
    records: list[dict]
    arms: Callable[[list[dict]], Arms]
    edits: tuple[Edit, ...] = ()

    def edited(self, changes: dict[Key, dict | None]) -> list[dict]:
        """The old vector with these decisions set (None takes one out), in catalog order.
        A record keeps its review; a decision the edit sets has none: nobody confirmed
        its new value (ADR-030, decision 1)."""
        reviews = {(r["id"], r["unit"]): r["review"] for r in self.records if r.get("review")}
        values = {(r["id"], r["unit"]): r["value"] for r in self.records}
        values.update(changes)
        order = list(self.machine.catalog.keys())
        known = set(order)
        keys = [key for key in order if key in values] + sorted(
            key for key in values if key not in known)
        return [{"id": key[0], "unit": key[1], "value": values[key],
                 **({"review": reviews[key]} if key in reviews and key not in changes else {})}
                for key in keys if values[key] is not None]

    def edit(self, name: str) -> Edit:
        found = next((edit for edit in self.edits if edit.name == name), None)
        if found is None:
            raise RebuildError(f"no scripted edit {name!r} of {self.name}: "
                               + ", ".join(edit.name for edit in self.edits))
        return found


PILOT = "cdiscpilot01"
# std-3's three edits on the pilot (PLAN.md section 13.4) and three that show the rest:
# a rebuild of one dataset that no other reads, a change that the data do not show, and none.
PILOT_EDITS = (
    Edit("teae-window", ("ae.teae.end", "mod-ae-emergence"),
         {"rule": "last_dose_plus_days", "days": 30},
         "the end of the treatment-emergent window: ADAE and the adverse event summary"),
    Edit("age-groups", ("demo.age.groups", "mod-demographics"), {"rule": "lt65_ge65"},
         "the age groups: ADSL; the demographics table is not built under layout draft 0"),
    Edit("total-column", ("tfl.columns.total", "tfl-ae-summary"), {"rule": "all_arms"},
         "the Total column: the layout and the analyses of one output, no ADaM"),
    Edit("baseline-visit", ("bds.baseline.rule", "mod-bds-visits"),
         {"rule": "scheduled_baseline_visit", "visit": "BASELINE"},
         "a rule of ADVS alone: ADSL and ADAE are kept"),
    Edit("safety-population", ("pop.safety.rule", "mod-populations"),
         {"rule": "at_least_one_dose"},
         "a population: predicted across the datasets, which the pilot's data may not show"),
    Edit("no-change", ("tfl.population", "tfl-ae-summary"), {"rule": "safety"},
         "the value the vector has: nothing is predicted, nothing is built again"),
    Edit("demographics-out", ("tfl.output.include", "tfl-demographics"),
         {"rule": "not_included"},
         "an output taken out: its analyses and results go, no ADaM is built again"),
)
SEP01_EDITS = (
    Edit("window-34", ("ae.teae.end", "mod-ae-emergence"),
         {"rule": "last_dose_plus_days", "days": 34},
         "one day shorter: P2's rash is no longer emergent"),
    Edit("window-36", ("ae.teae.end", "mod-ae-emergence"),
         {"rule": "last_dose_plus_days", "days": 36},
         "one day longer: predicted, and the data do not change"),
    Edit("total-column", ("tfl.columns.total", "tfl-ae-summary"), {"rule": "all_arms"},
         "the Total column: the layout of the output only"),
    Edit("actual-arm", ("trt.actual.source", "mod-treatment"), {"rule": "same_as_planned"},
         "L4 counted in its planned arm: ADSL, what reads its arm, the columns of the summary"),
    Edit("rows-any", ("tfl.ae.summary.rows", "tfl-ae-summary"),
         {"rule": "stated_rows", "rows": ["ANY"]},
         "rows taken out of the summary: their analyses, results and cells go"),
    Edit("summary-out", ("tfl.output.include", "tfl-ae-summary"), {"rule": "not_included"},
         "the only output taken out: no reporting event is left"),
)


def pilot_vector(machine: Machine, root: Path) -> list[dict]:
    """The pilot's own vector: every house default for the pilot's design, the values of
    the catalog records of kits/cdiscpilot01 (std-2a, ADR-025) where they have one, and
    `not_included` for a table family the pilot has no record of. `machine` is of the
    pair the records are written over (`study`). Where the catalog's records carry a
    review (ADR-030), a kit record keeps its own, a house default takes the house's
    (`house.review_of_default`), and any other value has none."""
    from specfirst.compile import checks
    from specfirst.compile import house as houses
    from specfirst.compile import records as recordsmod
    from specfirst.score import pilot as scorepilot

    path = root / "kits" / PILOT / "gold" / "decisions" / "safety.jsonl"
    records = [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()
               if line.strip()]
    stated = {(r["id"], r["unit"]): r["value"] for r in records
              if not r["id"].startswith("custom:") and r.get("value") is not None}
    # The kit's own reviews only over a catalog whose records carry one (from catalog-4d the
    # pilot's records do, and a vector over version 3 keeps none).
    reviews = ({(r["id"], r["unit"]): r["review"] for r in records if r.get("review")}
               if machine.catalog.record_schema in recordsmod.REVIEWED else {})
    units = {r["unit"] for r in records}
    found = []
    # The features of the design, as the kit of this root states them (issue #38).
    for record in checks.base_vector(machine.catalog, machine.house, scorepilot.features(root)):
        key = (record["id"], record["unit"])
        value = record["value"]
        if machine.catalog.units[key[1]].kind == "table_family" and key[1] not in units:
            if key[0] != "tfl.output.include":
                continue
            value = {"rule": "not_included"}
        if key in stated:
            review = reviews.get(key)
        elif value is record["value"]:
            review = houses.review_of_default(machine.catalog, machine.house, record)
        else:
            review = None
        found.append({"id": key[0], "unit": key[1], "value": stated.pop(key, value),
                      **({"review": review} if review else {})})
    if stated:
        raise RebuildError(f"records of {PILOT} that are no decision of the house vector: "
                           f"{sorted(stated)}")
    return found


# The record of the fix that lifts the refusal of a kit of the scope m1 (`m1_refusal`).
M1_BACKLOG = "i45.per-output-events"


def m1_refusal(folder: Path) -> str | None:
    """Why the folder of a generated kit is not rebuilt, or None (base, 2026-12-11, ADR-048).

    A kit of the scope m1 has four outputs on one treatment grouping, and each layout may
    order its columns by a rule of its own (`tfl.columns.arms` by unit). `Rebuilder._tables`
    builds every grid from one reporting event, whose groups take the order of one layout,
    so a rebuild would give a table the columns of another table's order; the gold builds
    each grid from the event in the order of its own layout (`gold.ordered_for`). Until
    the rebuild does too (standard/BACKLOG.yaml, `M1_BACKLOG`), `rebuild` and `edit` refuse
    such a kit rather than diff a wrong build. A kit of the slice has one output.
    """
    from specfirst.gen import kits as genkits
    from specfirst.gen import scopes

    manifest = genkits.read_manifest(folder) or {}
    if manifest.get("scope") != scopes.M1:
        return None
    return (f"{folder.name}: a kit of the scope {scopes.M1}, not rebuilt: its outputs share "
            f"the treatment grouping, each layout with its own column order, and a rebuild "
            f"builds every grid from one event, so a table could take another table's order "
            f"(standard/BACKLOG.yaml {M1_BACKLOG}); rebuild and edit take {PILOT}, sep01 and "
            f"the kits of the slice")


def study(root: Path, name: str, machine: Machine | None = None) -> Study:
    """`cdiscpilot01`, `sep01`, or the folder of a generated kit (its visible data); a kit
    of the scope m1 is refused (`m1_refusal`)."""
    from specfirst.gen import separate

    if name == PILOT:
        from specfirst.kit import load_kit

        # The pilot's records are written over the pair its manifest names (ADR-022): a
        # decision that pair does not have takes no house default of another version.
        kit = load_kit(root, PILOT)
        machine = machine or Machine(root, pair=kit.standard)
        data = separate.pilot_data(root)
        # The planned arms of its stated design, where kit.yaml states them (ADR-030).
        arms = separate.pilot_arms(data, kit.design)
        return Study(PILOT, machine, data, pilot_vector(machine, root), lambda records: arms,
                     PILOT_EDITS)
    if name == "sep01":
        from specfirst.gen import sep01

        machine = machine or Machine(root)
        return Study("sep01", machine, sep01.data(), sep01.records(machine.catalog, machine.house),
                     lambda records: sep01.ARMS, SEP01_EDITS)
    folder = Path(name)
    if not (folder / "kit.yaml").is_file():
        raise RebuildError(f"{name}: neither {PILOT}, sep01 nor the folder of a generated kit")
    refused = importing.no_gold(folder, "rebuilt from it or edited") or m1_refusal(folder)
    if refused:
        raise RebuildError(refused)
    from specfirst.score import kit as kitscore

    kit = kitscore.load(folder)
    machine = machine or kitscore.machine_of(root, kit)
    case = kitscore.case(kit, machine.catalog)
    return Study(kit.id, machine, kit.data["visible"], case.gold_vector(), case.arms)


def run_edit(study_: Study, old: Build, name: str, changes: dict[Key, dict | None],
             full: bool = False, plants: Plants | None = None,
             seconds: dict[str, float] | None = None) -> dict:
    """Rebuild one edit of a study from its old build and diff it. `seconds` gets the time
    of the rebuild and of the full build; it is printed, never written into a diff."""
    return edit_builds(study_, old, name, changes, full, plants, seconds)[0]


def edit_builds(study_: Study, old: Build, name: str, changes: dict[Key, dict | None],
                full: bool = False, plants: Plants | None = None,
                seconds: dict[str, float] | None = None) -> tuple[dict, Build, Build | None]:
    """`run_edit`, with the rebuild and the full build (None without `full`)."""
    import time

    edited = study_.edited(changes)
    rebuilder = Rebuilder(study_.machine, study_.data, old, study_.arms(study_.records), plants)
    start = time.perf_counter()
    new, prediction = rebuilder.rebuild(edited, study_.arms(edited))
    middle = time.perf_counter()
    whole = study_.machine.build(edited, study_.data, study_.arms(edited)) if full else None
    if seconds is not None:
        seconds["rebuild"] = middle - start
        if full:
            seconds["full"] = time.perf_counter() - middle
    made = diff(name, StandardForm(study_.machine.catalog), old, new, prediction, whole,
                plants)
    return made, new, whole


def static_cells(build: Build, elements: set[str]) -> set[str]:
    """The printed cells of a build that changed spec elements reach by the graph alone,
    as `Rebuilder` predicts them but without the data of an edited vector: the columns
    along the derives_from edges and the working parts their rules pass through, the
    analyses that read one or whose ARS element changed (and those that refer to these),
    and every cell of an output whose layout or ARS element changed. A grouping may list
    other groups when its ARS element changed, or when it is data-driven and its variable
    is a reached column (the age groups): the rows or columns of an output that uses it
    may then move, and a cell is a place, so every cell of that output is reached. A
    data-driven grouping that would list other groups because the records an analysis
    reads change (the organ classes that occur among other events) is not seen: that
    needs the edited build."""
    if not build.ok or build.ars is None:
        return set()
    event = ars.index(build.ars)
    columns = {name: set(table.column_names) for name, table in build.adam.items()}
    reached = reach_columns(elements, columns, build.edges, [build.through])
    moving = {name for name, grouping in event.groupings.items()
              if f"ars:{name}" in elements or (grouping.get("dataDriven") and graph.adam_id(
                  grouping.get("groupingDataset"), grouping.get("groupingVariable")) in reached)}
    affected = affected_analyses(event, set(elements), set(reached), moving)
    found = set()
    for unit, layout in sorted(build.layouts.items()):
        output = _output_of(layout)
        whole = (EVENT in elements or f"ars:{output}" in elements
                 or any(element.startswith(f"layout:{unit}/") for element in elements)
                 or bool(layout_groupings(event, layout) & moving))
        for row in (build.grids.get(output) or {}).get("rows") or []:
            for cell in row["cells"]:
                path = build.paths.get(cell["id"])
                if whole or (path is not None and set(path.analyses) & affected):
                    found.add(cell["id"])
    return found


def unconfirmed_reach(build: Build, catalog, items: list[dict],
                      binds: dict[Key, list[str]]) -> dict[tuple[str, str, str], set[str]]:
    """The printed cells of a build that each unconfirmed decision or provisional rule
    reaches by the graph alone (ADR-030, decisions 1 and 2): `static_cells` from the ADaM
    columns it writes or governs, and, for a decision whose entry writes the parameters of
    a table family, every cell of the outputs of its unit (of every output, for a unit that
    has none). A decision whose value writes nothing (`bds.eot.record: none`) reaches what
    another value would write: every column of the datasets its entry's alternatives
    write, as far as the build has them; a rule that names no column reaches every cell.
    Static: it may call a cell reached that the decision cannot change on these data,
    never the other way. Key: (kind, ID, unit; empty for a rule)."""
    found: dict[tuple[str, str, str], set[str]] = {}
    for item in items:
        unit = str(item.get("unit") or "")
        if item.get("kind") == "rule":
            elements = set(item.get("binds") or []) or {EVENT}
        else:
            elements = decision_elements(build, catalog, item["id"], unit,
                                         binds.get((item["id"], unit)) or [])
        found[(str(item.get("kind")), str(item["id"]), unit)] = static_cells(build, elements)
    return found


def decision_elements(build: Build, catalog, entry_id: str, unit: str,
                      binds: list[str]) -> set[str]:
    """The spec elements an unconfirmed decision decides in a build, for its static reach
    (`unconfirmed_reach`): the ADaM columns its value writes; the outputs of its unit (or
    the whole event) where its entry writes the parameters of a table family; and, where
    its value writes nothing, every column of the build's datasets that another value of
    its entry writes."""
    alternatives = compiler.compile_template(catalog, entry_id)
    elements = set(binds)
    writes = {part for alternative in alternatives.values() for part in alternative or {}}
    if "params" in writes:
        outputs = {f"ars:{output}" for output, owner in build.outputs.items() if owner == unit}
        elements |= outputs or {EVENT}
    if not elements:
        datasets = {name for alternative in alternatives.values()
                    for name in ((alternative or {}).get("adam") or {})}
        elements = {graph.adam_id(name, column) for name in sorted(datasets)
                    if name in (build.adam or {}) for column in build.adam[name].column_names}
    return elements


def stamp_grids(build: Build, reached: dict[tuple[str, str, str], set[str]]) -> None:
    """Write the stamp as the last footnote of every grid of the build that an
    unconfirmed decision or provisional rule reaches, naming them in the compile's order,
    and take it off any other. A grid that changes is replaced, never changed in place: a
    rebuild shares the grids it does not rebuild with the old build."""
    from specfirst.compile import unconfirmed

    for output, made in sorted(build.grids.items()):
        cells = {cell["id"] for row in made.get("rows") or [] for cell in row["cells"]}
        names = list(dict.fromkeys(key[1] for key, reach in reached.items() if reach & cells))
        footnotes = [*unconfirmed.without_stamp(made.get("footnotes")),
                     *([unconfirmed.stamp(names)] if names else [])]
        if footnotes != list(made.get("footnotes") or []):
            build.grids[output] = {**made, "footnotes": footnotes}


SEED = "std-3"


def sample_edits(study_: Study, count: int, seed: str = SEED,
                 most: int = 3) -> list[tuple[str, dict[Key, dict | None]]]:
    """A seeded sample of random edits (std-3, issue #45, item 4): `count` edits of one to
    `most` decisions at once, each decision set to another value of its entry
    (`compiler.other_values`: every alternative with the examples of its slots, every list
    with one item left out) whose change alone compiles. The seed is a text: `random`
    hashes a text seed with SHA-512, not with Python's string hash, so the sample is the
    same in every process (rule R4)."""
    import random

    sdtm = None if study_.data.sdtm is None else {
        stem: set(table.column_names) for stem, table in study_.data.sdtm.items()}
    choices: dict[Key, list[dict]] = {}
    for record in study_.records:
        key = (record["id"], record["unit"])
        if key[0] not in study_.machine.catalog.entries or record.get("value") is None:
            continue
        others = [value for value in compiler.other_values(study_.machine.catalog, key[0],
                                                           record["value"])
                  if not isinstance(study_.machine.compile(study_.edited({key: value}), sdtm),
                                    str)]
        if others:
            choices[key] = others
    if not choices:
        raise RebuildError(f"no decision of {study_.name} has another value that compiles")
    rng = random.Random(f"{seed}/{study_.name}")
    keys = sorted(choices)
    found = []
    for number in range(1, count + 1):
        picked = sorted(rng.sample(keys, rng.randint(1, min(most, len(keys)))))
        found.append((f"random-{number}", {key: rng.choice(choices[key]) for key in picked}))
    return found


def old_build(study_: Study) -> Build:
    built = study_.machine.build(study_.records, study_.data, study_.arms(study_.records))
    if not built.ok:
        raise RebuildError(f"the old vector of {study_.name} does not build: {built.failure}")
    return built


def read_changes(path: Path) -> dict[Key, dict | None]:
    """Decision records (JSON lines): each record's value replaces that decision's. A
    rejected record is never built (ADR-030, decision 1); a value the file sets is
    unconfirmed, whatever review its record carries (`Study.edited`)."""
    from specfirst.compile import records as record_rules

    found = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            if record_rules.review_state(record) == "rejected":
                raise RebuildError(f"{record['id']} ({record['unit']}) in {path.name}: rejected "
                                   f"by the {record['review'].get('by')}; a rejected record "
                                   "is never built (ADR-030, decision 1)")
            found[(str(record["id"]), str(record["unit"]))] = record.get("value")
    return found


def default_folder(root: Path, name: str) -> Path:
    return root / "build" / "rebuild" / Path(name).name


def main(root: Path, name: str, edits: list[str] | None, sets: list[list[str]] | None,
         decisions: Path | None, write_diff: bool, full: bool, out_dir: Path | None,
         out: Out = print, random_edits: int = 0, seed: str = SEED,
         strict: bool = False, allow_proposed: bool = False) -> int:
    """`specfirst rebuild <study> [--edit NAME|all] [--set ID UNIT VALUE] [--decisions FILE]
    [--random N [--seed TEXT]] [--diff] [--full] [--strict] [--out DIR] [--allow-proposed]`.
    A vector of a catalog of record version 2 that holds a rejected record, or an
    unconfirmed one without --allow-proposed, is refused (ADR-030, decision 1); so is
    an edit without the flag, whose decisions nobody confirmed, and a rejected record of
    --decisions."""
    from specfirst.compile import unconfirmed
    from specfirst.score.kit import KitError

    try:
        made = study(root, name)
        refused = unconfirmed.refused(made.machine.catalog, made.records, allow_proposed)
        if refused:
            raise RebuildError("; ".join(refused))
        runs: list[tuple[str, dict[Key, dict | None]]] = []
        for edit_name in edits or []:
            chosen = made.edits if edit_name == "all" else (made.edit(edit_name),)
            runs += [(edit.name, {edit.key: edit.value}) for edit in chosen]
        changes: dict[Key, dict | None] = {}
        if decisions is not None:
            changes.update(read_changes(decisions))
        for entry, unit, value in sets or []:
            changes[(entry, unit)] = json.loads(value)
        if changes:
            runs.append(("edit", changes))
        sampled = sample_edits(made, random_edits, seed) if random_edits else []
        runs += sampled
        if not runs:
            raise RebuildError("say what to change: --edit, --set, --decisions or --random")
        # The decisions an edit sets are unconfirmed (ADR-030, decision 1).
        screened = runs if unconfirmed.reviewed(made.machine.catalog) else []
        for edit_name, edit_changes in screened:
            refused = unconfirmed.refused(made.machine.catalog, made.edited(edit_changes),
                                          allow_proposed)
            if refused:
                raise RebuildError(f"{edit_name}: " + "; ".join(refused))
        import time

        start = time.perf_counter()
        old = old_build(made)
        out(f"rebuild {made.name}: the old vector ({len(made.records)} decisions) built in full "
            f"on {made.data.name} in {time.perf_counter() - start:.1f} seconds")
    except (RebuildError, KitError, OSError, ValueError, KeyError) as error:
        out(f"rebuild: FAIL ({error})")
        return 1
    failed = False
    randoms: list[dict] = []
    for edit_name, edit_changes in runs:
        seconds: dict[str, float] = {}
        try:
            result = run_edit(made, old, edit_name, edit_changes, full, seconds=seconds)
        except (RebuildError, OSError, ValueError, KeyError) as error:
            out(f"rebuild --diff {edit_name}: FAIL ({error})")
            failed = True
            continue
        if any(edit_name == name for name, _ in sampled):
            randoms.append(result)
        for line in lines(result):
            out(line)
        for problem in problems(result, strict)[len(problems(result)):]:
            out(f"  problem (strict): {problem}")
        out(f"  seconds: rebuild {seconds['rebuild']:.1f}"
            + (f", full build {seconds['full']:.1f}" if "full" in seconds else ""))
        if write_diff:
            path = (out_dir or default_folder(root, name)) / f"{edit_name}.json"
            write(result, path)
            out(f"  diff: {path}")
        failed = failed or bool(problems(result, strict))
    if sampled:
        for problem in random_problems(randoms, len(sampled), out):
            out(f"  problem: {problem}")
            failed = True
    out(f"rebuild: {'FAIL' if failed else 'PASS'}")
    return 1 if failed else 0


def random_problems(made: list[dict], count: int, out: Out = print) -> list[str]:
    """What a sample of random edits holds (issue #45, item 4). An edit whose vector does
    not build passes `problems` when its full build fails alike, and holds nothing about
    the prediction; so at least half of the sample must build, and one must change a
    printed cell, or the sample fails."""
    built = [diff_ for diff_ in made if not diff_.get("failure")]
    changing = [diff_ for diff_ in built if (diff_.get("changed") or {}).get("cells")]
    out(f"random edits: {count}; {len(built)} build, {sum(map(sound, built))} of them sound; "
        f"{len(changing)} change a printed cell; {count - len(built)} do not build")
    found = []
    if 2 * len(built) < count:
        found.append(f"random edits: {len(built)} of {count} build, fewer than half")
    if not changing:
        found.append("random edits: none changes a printed cell")
    return found
