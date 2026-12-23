"""Build a kit's gold from its pinned files, and check what was built.

`build` runs the machine as far as real-1 takes it (PLAN.md section 13.3):
the resolved specifications, the ADaM datasets and the SDTM to ADaM part of
the graph, each written by a canonical serializer, plus build.json with the
SHA-256 of every file written.

The checks are the properties of section 4.6 that apply so far:

    determinism   P1: two builds, each in a new process, give the same hashes
    reproduction  P2: every built dataset equals its reference, cell by cell
    trace         every output column reaches SDTM columns, literals or
                  declared inputs through derives_from
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from specfirst import kit as kits
from specfirst.machine import (
    accepted,
    ard,
    ars,
    compare,
    csr,
    csrparse,
    graph,
    grid,
    kitexceptions,
    methods,
    nodocument,
    recordpairs,
    references,
    render,
    rengine,
    results,
    runner,
    shells,
)
from specfirst.machine import decisions as records_module
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from specfirst.machine.canonical import read_jsonl, sha256_file, write_json, write_parquet
from specfirst.paths import build_dir

Out = Callable[[str], None]
# What a build writes, relative to the folder it builds into.
RESOLVED, ADAM, GRAPH, MANIFEST = "gold/resolved", "gold/data/adam", "gold/graph", "gold/build.json"
# The results of real-2: the ARD of each engine and the ARS file with regenerated results.
ARD, ARS_OUT = "gold/ard", "gold/ars"
# The displays of real-3: per output <id>.json, the grid, and <id>.shell.json, its mock
# shell; and the pages that show them, <id>.html and <id>.shell.html.
GRID, PAGES = "gold/grid", "gold/out"
# Working files of a build (what is handed to the R engine); not part of what was built.
WORK = "work"
# How many unexplained differences a check prints one by one.
UNEXPLAINED_SHOWN = 30


def _assembled(
    root: Path, kit_id: str, folder: Path | None, out: Out
) -> tuple[kits.Kit, Path] | None:
    """The kit, assembled in `folder` (default build/kits/<kit>) from the fetch cache."""
    try:
        kit = kits.load_kit(root, kit_id)
    except kits.KitError as error:
        out(f"kit {kit_id}: {error}")
        return None
    dest = (folder or kits.assembled_dir(root, kit_id)).resolve()
    problems = kits.assemble(root, kit, dest)
    for problem in problems:
        out(f"kit {kit_id}: {problem}")
    return None if problems else (kit, dest)


def build(root: Path, kit_id: str, into: Path | None = None, out: Out = print,
          allow_proposed: bool = False, strict: bool = False) -> int:
    """`specfirst build <kit>`: assemble, check the pins, run, write. Returns 0 or 1.

    The kit is assembled in the folder it is built in, so a build stands on
    its own, and two builds in two folders share no path (P1).

    A kit whose `standard` names a catalog of record version 2 (ADR-030, decision 1):
    a rejected record of the kit stops the build, and so does an unconfirmed one unless
    `allow_proposed`; the manifest lists the unconfirmed records and the provisional house
    rules the build reaches (`unconfirmed`), and each grid they reach carries the stamp.

    A planned arm of the kit's stated design with subjects in ADSL and none in an
    analysis set is a warning of the build, listed in the manifest (`warnings`), and with
    `strict` it fails the build (`planned_arm_warnings`; catalog-4d).
    """
    import pyarrow

    found = _assembled(root, kit_id, into, out)
    if found is None:
        out(f"build {kit_id}: FAIL (the kit could not be assembled from the fetch cache)")
        return 1
    kit, dest = found
    into = dest
    wanted, installed = kit.engines.get(runner.ENGINE), runner.engine_version()
    if wanted != installed:
        out(f"build {kit_id}: FAIL (the kit pins {runner.ENGINE} {wanted}, "
            f"{installed} is installed)")
        return 1
    reviewed = reviewed_records(root, kit, dest)
    if reviewed is not None:
        from specfirst.compile import unconfirmed

        refused = unconfirmed.refused(reviewed[0], reviewed[2], allow_proposed)
        if refused:
            out(f"build {kit_id}: FAIL ({'; '.join(refused)})")
            return 1
    for stale in (RESOLVED, ADAM, GRAPH, ARD, ARS_OUT, GRID, PAGES, WORK, MANIFEST):
        target = into / stale
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
    try:
        plans = runner.run_project(dest, kit.project, kit.sdtm)
        own = run_own_project(kit, dest, plans)
        plans = [*plans, *own]
        trace = graph.build_graph(kit, dest, plans)
    except (runner.RunnerError, graph.GraphError) as error:
        out(f"build {kit_id}: FAIL ({error})")
        return 1
    written: list[Path] = []
    for plan in plans:
        stem = plan.name.lower()
        write_json(into / RESOLVED / f"{stem}.json", plan.record)
        write_parquet(into / ADAM / f"{stem}.parquet", plan.table)
        written += [into / RESOLVED / f"{stem}.json", into / ADAM / f"{stem}.parquet"]
        out(f"built {plan.name:9s} {plan.table.num_rows:6d} rows x {plan.table.num_columns:3d} "
            f"columns from {', '.join(source.dataset for source in plan.inputs)}")
    record = {
        "kit": kit.id,
        "kit_manifest_sha256": sha256_file(kits.manifest_path(root, kit.id)),
        "engines": {runner.ENGINE: installed, "pyarrow": pyarrow.__version__},
        "datasets": [plan.name for plan in plans],
    }
    if own:  # datasets of our own: no reference ADaM, P2 compares nothing (ADR-044, 5)
        record["own_datasets"] = [plan.name for plan in own]
    displays: list[graph.Display] = []
    if kit.results:
        try:
            written += build_results(root, kit, into, record, out, displays)
        except (ars.ArsError, ard.EngineError, rengine.REngineError, results.ResultsError,
                registries.RegistryError, methods.MethodError, layouts.LayoutError,
                grid.GridError) as error:
            # A method that refuses its input (a Fisher table too large to sum) ends the
            # build like any other input that cannot be run.
            out(f"build {kit_id}: FAIL ({error})")
            return 1
        # The trace from the cells of the grids to the ADaM columns (real-3), and the
        # page references of the ARS files as candidate citations (issue #31).
        graph.add_displays(trace, dest, displays)
        try:
            graph.add_citations(trace, kit, dest, displays)
        except csr.CsrError as error:
            out(f"build {kit_id}: FAIL ({error})")
            return 1
    written += graph.write_graph(into / GRAPH, trace)
    if reviewed is not None:
        listed = review_stamp(reviewed, plans, trace, displays, into)
        if listed:
            record["unconfirmed"] = listed
            out(f"build {kit_id}: unconfirmed ({len(listed)}): "
                + ", ".join(item["id"] for item in listed))
    files = {path.relative_to(into).as_posix(): sha256_file(path) for path in sorted(written)}
    write_json(into / MANIFEST, {**record, "files": files})
    out(f"build {kit_id}: {len(plans)} datasets, {len(trace.nodes)} nodes, "
        f"{len(trace.edges)} edges, {len(files)} files in {into}")
    if strict_failure(record, strict):
        out(f"build {kit_id}: FAIL under --strict ({len(record['warnings'])} warnings)")
        return 1
    return 0


def run_own_project(kit: kits.Kit, dest: Path, first: list) -> list:
    """The datasets of the kit's project of our own (`build.own_project`, ADR-044 decision
    5), built after the first project on the kit's SDTM and the datasets `first` built;
    none for a kit without one. Every file `build.own_project.specs` lists is one the
    project runs."""
    if kit.own_project is None:
        return []
    own = runner.run_project(dest, kit.own_project.project, kit.sdtm, upstream=first)
    unused = runner.unused_specs(own, kit.own_project.specs)
    if unused:
        raise runner.RunnerError(f"{kit.own_project.project} does not run {', '.join(unused)}, "
                                 "which build.own_project lists")
    return own


def strict_failure(record: dict, strict: bool) -> bool:
    """Whether `specfirst build --strict` fails on the build's record: a warning listed."""
    return bool(strict and record.get("warnings"))


def reviewed_records(root: Path, kit: kits.Kit, folder: Path) -> tuple | None:
    """(catalog, house, the kit's decision records) where the kit's `standard` names a
    catalog of record version 2 (ADR-030); None for any other kit."""
    if kit.standard is None or not kit.decisions:
        return None
    from specfirst.compile import house as houses
    from specfirst.compile import unconfirmed
    from specfirst.machine import decisions

    catalog, house = houses.load_pair(root, *kit.standard)
    if not unconfirmed.reviewed(catalog):
        return None
    return catalog, house, [record for name in kit.decisions
                            for record in decisions.load(folder / name)]


def kit_cells(displays: list[graph.Display], columns: dict[str, set[str]], edges: list[dict],
              elements: set[str]) -> set[str]:
    """The printed cells of a kit's grids that spec elements reach by the graph alone,
    as `specfirst.edit.rebuild.static_cells` reaches them in the scorer's chain: the
    columns along the derives_from edges, the analyses that read one, whose ARS element is
    named or that use a grouping that may list other groups (named, or data-driven on a
    reached column), and every cell of an output that is named. The stamp goes on a grid
    one of whose cells is reached, so the cells of a grid whose rows may move are not
    counted apart. Unlike `static_cells` it follows no working column (a bind to one
    reaches nothing) and reads no `layout:` element; no record of a kit binds either
    (catalog-4d moves the kits to version 4)."""
    from specfirst.edit import rebuild
    from specfirst.score.candidate import cell_paths

    derived = [edge for edge in edges if edge["type"] == "derives_from"]
    reached = rebuild.reach_columns(elements, columns, derived, [])
    found: set[str] = set()
    for display in displays:
        event = display.event
        moving = {name for name, grouping in event.groupings.items()
                  if f"ars:{name}" in elements or (grouping.get("dataDriven") and graph.adam_id(
                      grouping.get("groupingDataset"), grouping.get("groupingVariable"))
                      in reached)}
        affected = rebuild.affected_analyses(event, set(elements), set(reached), moving)
        paths = cell_paths(event, display.grid, results.by_id(display.rows))
        whole = rebuild.EVENT in elements or f"ars:{display.grid['output_id']}" in elements
        found |= {cell for cell, path in paths.items()
                  if whole or set(path.analyses) & affected}
    return found


def review_stamp(reviewed: tuple, plans: list, trace: graph.Graph,
                 displays: list[graph.Display], into: Path) -> list[dict]:
    """The unconfirmed records of a kit of record version 2 and the provisional rules of
    its house whose columns the build writes, as the manifest lists them; each grid one of
    them reaches gets the stamp as its last footnote, and its page is written again. A
    record without `binds` reaches every cell: the reach may call too many, never too few
    (ADR-030, decisions 1 and 2)."""
    from specfirst.compile import unconfirmed
    from specfirst.edit import rebuild

    catalog, house, records = reviewed
    proposed, _ = unconfirmed.screen(catalog, records)
    columns = {plan.name: set(plan.table.column_names) for plan in plans}
    listed = unconfirmed.listed(proposed) + unconfirmed.rules_reached(
        house, {name: sorted(names) for name, names in columns.items()})
    if not listed:
        return []
    binds = {(str(r.get("id")), str(r.get("unit"))): r.get("binds") for r in records}
    reach = {}
    for item in listed:
        elements = (item.get("binds") if item["kind"] == "rule"
                    else binds.get((item["id"], item["unit"])))
        reach[item["id"]] = kit_cells(displays, columns, trace.edges,
                                      set(elements or [rebuild.EVENT]))
    for display in displays:
        cells = {cell["id"] for row in display.grid["rows"] for cell in row["cells"]}
        names = list(dict.fromkeys(name for name, found in reach.items() if found & cells))
        if not names:
            continue
        display.grid["footnotes"] = [*unconfirmed.without_stamp(display.grid["footnotes"]),
                                     unconfirmed.stamp(names)]
        write_json(into / display.grid_file, display.grid)
        page = into / PAGES / f"{Path(display.grid_file).stem}.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_bytes(render.html(display.grid).encode("utf-8"))
    return listed


@dataclass
class ResultInputs:
    """What both engines read for one result set of a kit."""

    spec: kits.ResultSet
    event: ars.Event
    registry: registries.Registry
    binding: ars.Binding
    tables: dict[str, ard.Table]


def result_inputs(root: Path, folder: Path, spec: kits.ResultSet,
                  binding: dict | None = None) -> ResultInputs:
    """Read the reporting event, the registry and the built ADaM data of a result set.

    The reporting event must fit the schema generated from the ARS model
    when the kit pins one. The data are the ADaM datasets this build made,
    not the reference and not the fetch cache.
    """
    data = ars.read(folder / spec.ars)
    if spec.schema:
        problems = ars.schema_problems(data, ars.read(folder / spec.schema))
        if problems:
            raise ars.ArsError(f"{spec.ars} does not fit the ARS schema: "
                               + "; ".join(problems[:5]))
    event = ars.index(data)
    if event.problems:
        raise ars.ArsError(f"{spec.ars}: " + "; ".join(event.problems[:5]))
    registry = registries.load(root)
    stale = registries.json_problems(root)
    if stale:
        raise registries.RegistryError("; ".join(stale))
    bound = ars.bind(event, registry, spec.binding if binding is None else binding)
    tables = ard.load_tables(folder / ADAM, ars.columns(event, spec.subject_key))
    return ResultInputs(spec, event, registry, bound, tables)


def build_displays(root: Path, into: Path, spec: kits.ResultSet, event: ars.Event,
                   rows: list[dict], displays: list[graph.Display], out: Out) -> list[Path]:
    """Build the grid, the mock shell and their pages for every output the kit lists.

    The grid is built from the rows of the Python engine: the gold ARD.
    """
    written: list[Path] = []
    by_id = results.by_id(rows)
    for display in spec.displays:
        layout = layouts.read(into / display.layout)
        if layout.output != display.output:
            raise layouts.LayoutError(f"{display.layout} is the layout of the output "
                                      f"'{layout.output}', the kit lists it for "
                                      f"'{display.output}'")
        made = {"": grid.build(event, layout, by_id), ".shell": grid.shell(event, layout)}
        for kind, value in made.items():
            problems = grid.grid_problems(value, root)
            if problems:
                raise grid.GridError(f"the grid of {display.output} is not valid: "
                                     + "; ".join(problems[:5]))
            path = into / GRID / f"{display.output}{kind}.json"
            write_json(path, value)
            page = into / PAGES / f"{display.output}{kind}.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_bytes(render.html(value).encode("utf-8"))
            written += [path, page]
        displays.append(graph.Display(
            grid=made[""], grid_file=f"{GRID}/{display.output}.json", event=event,
            ars_file=spec.ars, ard_file=f"{ARD}/{spec.id}.jsonl", rows=rows,
            subject_key=spec.subject_key))
        cells = sum(len(row["cells"]) for row in made[""]["rows"])
        out(f"display {display.output}: {len(made['']['rows'])} rows x "
            f"{len(made['']['columns'])} columns, {cells} cells; its mock shell; a page for each")
    return written


def gold_rows(python: list[dict], r: list[dict], registry: registries.Registry) -> list[dict]:
    """The gold ARD: the Python engine's rows and the R engine's rows of the methods only R
    implements, the model-based ones (section 7.3, ADR-015), sorted by their ID."""
    r_only = results.r_only_methods(registry)
    if any(row["method_id"] in r_only for row in python):
        raise ard.EngineError("the Python engine gave a result of a model-based method")
    modelled = [row for row in r if row["method_id"] in r_only]
    return sorted([*python, *modelled], key=lambda row: row["id"]) if modelled else python


def build_results(root: Path, kit: kits.Kit, into: Path, record: dict, out: Out,
                  displays: list[graph.Display] | None = None) -> list[Path]:
    """Run both engines on every result set of the kit; write the two ARDs and the gold ARS.

    With `displays`, also build the grids of the outputs the kit lists, and
    add what the trace needs of each to that list.
    """
    written: list[Path] = []
    record["registry_sha256"] = sha256_file(registries.json_path(root))
    for spec in kit.results:
        started = time.monotonic()
        inputs = result_inputs(root, into, spec)
        for warning in planned_arm_warnings(kit, into, inputs.event, spec.subject_key):
            out(f"build {kit.id}: warning: {spec.id}: {warning}")
            record.setdefault("warnings", []).append(f"{spec.id}: {warning}")
        read = time.monotonic()
        rows = ard.run(inputs.event, inputs.registry, inputs.binding, inputs.tables,
                       spec.subject_key)
        done = time.monotonic()
        results.write_ard(into / ARD / f"{spec.id}.jsonl", rows, root)
        out(f"results {spec.id}: Python engine, {len(inputs.event.analyses)} analyses, "
            f"{len(rows)} rows in {done - read:.1f} s (reading the files: {read - started:.1f} s)")
        other, meta, _ = rengine.run(
            root, into / WORK / spec.id, into / spec.ars, registries.json_path(root),
            inputs.binding, inputs.tables, spec.subject_key)
        problems = rengine.data_problems(meta, inputs.tables)
        if problems:
            raise rengine.REngineError("; ".join(problems))
        results.write_ard(into / ARD / f"{spec.id}.r.jsonl", other, root)
        out(f"results {spec.id}: R engine {meta.get('r')}, {len(other)} rows in "
            f"{meta.get('seconds')} s; it read the same values of {len(meta['columns'])} columns")
        # Model-based methods are R only (section 7.3, ADR-015): their rows of the gold
        # ARD are the R engine's.
        merged = gold_rows(rows, other, inputs.registry)
        if len(merged) != len(rows):
            out(f"results {spec.id}: {len(merged) - len(rows)} results of model-based methods "
                f"(R only) join the gold ARD, which has {len(merged)} rows")
            rows = merged
            results.write_ard(into / ARD / f"{spec.id}.jsonl", rows, root)
        record["engines"]["R"] = meta.get("r")
        gold = results.with_results(inputs.event, rows)
        if spec.schema:
            problems = ars.schema_problems(gold, ars.read(into / spec.schema))
            if problems:
                raise ars.ArsError(f"the ARS file with our results does not fit the ARS "
                                   f"schema: {'; '.join(problems[:5])}")
        write_json(into / ARS_OUT / f"{spec.id}.json", gold)
        written += [into / ARD / f"{spec.id}.jsonl", into / ARD / f"{spec.id}.r.jsonl",
                    into / ARS_OUT / f"{spec.id}.json"]
        if displays is not None:
            written += build_displays(root, into, spec, inputs.event, rows, displays, out)
    return written


def planned_arm_warnings(kit: kits.Kit, folder: Path, event: ars.Event,
                         subject_key: str) -> list[str]:
    """The planned arms of a kit's stated design that have subjects in ADSL and none in an
    analysis set the analyses of the event use (the base session's answer of 2026-12-14,
    with the fix of the zero-dose control): what a person looks at, which changes no
    result. A set no analysis uses is not read (the pilot's safety event defines an ITT
    set on a column its build does not load; review F1 of catalog-4d1). A subject's arm
    is ADSL.ARMCD, or ADSL.ARM by the arm's name where ADSL has no ARMCD. None without
    planned arms."""
    arms = kit.design.arms if kit.design is not None else ()
    if not arms:
        return []
    import pyarrow.parquet as pq

    adsl = folder / ADAM / "adsl.parquet"
    columns = set(pq.read_schema(adsl).names) if adsl.is_file() else set()
    by_code = "ARMCD" in columns
    if not by_code and "ARM" not in columns:
        return []
    column = "ARMCD" if by_code else "ARM"
    wanted: dict[str, set[str]] = {"ADSL": {subject_key, column}}
    for clause in used_sets(event).values():
        for condition in ars.conditions(clause):
            wanted.setdefault(condition["dataset"], {subject_key}).add(condition["variable"])
    tables = ard.load_tables(folder / ADAM, {name: sorted(names)
                                             for name, names in sorted(wanted.items())})
    return arm_warnings(event, tables, subject_key, column,
                        [(arm.code, arm.code if by_code else arm.name) for arm in arms])


def used_sets(event: ars.Event) -> dict[str, dict]:
    """The analysis sets the analyses of the event use, by name, sorted."""
    used = {analysis.get("analysisSetId") for analysis in event.analyses.values()}
    return {name: clause for name, clause in sorted(event.sets.items()) if name in used}


def arm_warnings(event: ars.Event, tables: dict[str, ard.Table], subject_key: str,
                 column: str, arms: list[tuple[str, str]]) -> list[str]:
    """For each analysis set the analyses use, the planned arms with subjects in ADSL and
    none in the set: `column` of ADSL (ARMCD or ARM) names a subject's arm, `arms` are
    (code, the value of `column` that names the arm). `tables` hold ADSL with `column`
    and what the sets read. The one reading of the warning, for a kit of real data
    (`planned_arm_warnings`) and a compiled build (`gen.gold.planned_arm_warnings`;
    review F5 of catalog-4d1)."""
    engine = ard.Engine(event, None, None, tables, subject_key)
    shown = engine.text("ADSL", column).tolist()
    found = []
    for name, analysis_set in used_sets(event).items():
        within = engine.where("ADSL", analysis_set).tolist()
        for code, key in arms:
            entered = sum(1 for value in shown if value == key)
            if entered and not any(value == key and inside
                                   for value, inside in zip(shown, within, strict=True)):
                found.append(f"the planned arm {code} has {entered} subjects in ADSL "
                             f"and none in the analysis set {name}")
    return found


def proof_evidence(root: Path, folder: Path, spec: kits.ResultSet) -> results.Evidence:
    """What a proof may ask for: our results under another value of a method option,
    and, from the Python engine on the built data, the values of a cell and the
    groups a test compares. Each is made when it is first asked for."""
    made: dict[tuple, results.Rows] = {}
    engines: list[ard.Engine] = []

    def build_with(method_id: str, option: str, value: object) -> results.Rows:
        key = (method_id, option, value)
        if key not in made:
            given = json.loads(json.dumps(spec.binding))
            given.setdefault("options", {}).setdefault(method_id, {})[option] = value
            inputs = result_inputs(root, folder, spec, given)
            made[key] = results.by_id(ard.run(inputs.event, inputs.registry, inputs.binding,
                                              inputs.tables, spec.subject_key))
        return made[key]

    def engine() -> ard.Engine:
        if not engines:
            inputs = result_inputs(root, folder, spec)
            engines.append(ard.Engine(inputs.event, inputs.registry, inputs.binding,
                                      inputs.tables, spec.subject_key))
        return engines[0]

    return results.Evidence(build_with, lambda key: engine().cell_values(key),
                            lambda analysis_id: engine().compared_groups(analysis_id))


def judge(label: str, event: ars.Event, registry: registries.Registry, rows: results.Rows,
          entries: list[dict], evidence: results.Evidence | results.Alternative,
          out: Out) -> tuple[bool, results.Comparison]:
    """P2 for the results of one engine: reproduced, or a difference with one class and a proof."""
    comparison = results.compare_reference(event, rows)
    lines, problems = results.check_exceptions(comparison, entries, rows, registry, evidence)
    out(f"{label}: {comparison.total} embedded results, {comparison.reproduced} reproduced as "
        f"printed, {len(comparison.differing)} with another value, {len(comparison.absent)} "
        "without a result of ours")
    out(f"  reproduced as printed, but not at the precision of the result pattern: "
        f"{len(comparison.coarse)} (each needs a class, like the others)")
    for key, (printed, value) in sorted(comparison.coarse.items())[:UNEXPLAINED_SHOWN]:
        out(f"    {key}: embedded {printed}, ours {value!r}")
    if comparison.edge:
        out(f"  equal only at the edge of the allowance: {len(comparison.edge)}")
        for key, printed, value in comparison.edge[:UNEXPLAINED_SHOWN]:
            out(f"    {key}: embedded {printed}, ours {value!r}")
    for line in lines:
        out(line)
    for problem in problems[:UNEXPLAINED_SHOWN]:
        out(f"  unexplained: {problem}")
    if len(problems) > UNEXPLAINED_SHOWN:
        out(f"  unexplained: and {len(problems) - UNEXPLAINED_SHOWN} more")
    if problems:  # where to look: by analysis, and whether groups look exchanged
        by_analysis = Counter(problem[len("ard:"):].split("/")[0] for problem in problems
                              if problem.startswith("ard:"))
        out("  unexplained differences by analysis: "
            + ", ".join(f"{name} {count}" for name, count in sorted(by_analysis.items())))
        for grouping, count in sorted(results.exchanged(event, comparison, rows).items()):
            out(f"  {count} of the {len(comparison.differing)} other values are our value of "
                f"another group of {grouping}")
    out(f"{label}: {len(problems)} unexplained")
    return not problems, comparison


def result_checks(root: Path, kit_id: str, folder: Path | None = None,
                  out: Out = print) -> tuple[bool, list[dict]]:
    """P2 for results and rule R11, on a build. Returns whether all hold, and the counts.

    For every result set of the kit: the ARS files fit the ARS schema; each
    engine reproduces the results the reference embeds or the difference is
    classified with a proof that holds; and the two engines agree.
    """
    found = _built(root, kit_id, folder, out)
    if found is None:
        return False, []
    kit, folder = found
    if not kit.results:
        out("results: the kit names no ARS file")
        return True, []
    passed, counts = True, []
    try:
        listed = kitexceptions.results_entries(folder, kit.exceptions)
        stray = sorted(set(listed) - {spec.id for spec in kit.results})
        if stray:
            raise results.ResultsError(f"exceptions for {', '.join(stray)}: no such result set")
        for spec in kit.results:
            inputs = result_inputs(root, folder, spec)
            gold = ars.read(folder / ARS_OUT / f"{spec.id}.json")
            problems = ars.schema_problems(gold, ars.read(folder / spec.schema)) if spec.schema \
                else []
            if spec.schema:
                out(f"ARS schema ({spec.schema}): {spec.ars} fits; {ARS_OUT}/{spec.id}.json "
                    f"{'fits' if not problems else 'does not fit'}")
            rows = {
                "Python": read_jsonl(folder / ARD / f"{spec.id}.jsonl"),
                "R": read_jsonl(folder / ARD / f"{spec.id}.r.jsonl"),
            }
            evidence = proof_evidence(root, folder, spec)
            comparisons = {}
            for engine, lines in rows.items():
                problems += [f"{engine} ARD: {p}" for p in results.ard_problems(lines, root)]
                ok, comparison = judge(
                    f"results {spec.id}, {engine} engine", inputs.event, inputs.registry,
                    results.by_id(lines), listed.get(spec.id, []), evidence, out)
                passed &= ok
                comparisons[engine] = comparison
                counts.append({
                    "set": spec.id, "engine": engine, "total": comparison.total,
                    "reproduced": comparison.reproduced,
                    "not_reproduced": len(comparison.open), "explained": ok,
                })
            extra = comparisons["Python"].extra
            if extra:
                out(f"results {spec.id}: {sum(extra.values())} results of ours that the "
                    "reference does not list: "
                    + ", ".join(f"{name} {count}" for name, count in sorted(extra.items())))
            carried = {key: item.printed
                       for key, item in results.embedded(ars.index(gold)).items()}
            ours = {row["id"]: results.raw_text(row["raw_value"]) or "" for row in rows["Python"]}
            if carried != ours:
                problems.append(f"{ARS_OUT}/{spec.id}.json does not carry the results of the ARD")
            else:
                out(f"results {spec.id}: {ARS_OUT}/{spec.id}.json carries the {len(ours)} "
                    "results of the Python ARD as raw values")
            # Rule R11 holds for the methods both engines implement. The results of a
            # model-based method are the R engine's in both files (ADR-015).
            r_only = results.r_only_methods(inputs.registry)
            both = {name: {key: row for key, row in results.by_id(found).items()
                           if row["method_id"] not in r_only} for name, found in rows.items()}
            modelled = {name: {key: row for key, row in results.by_id(found).items()
                               if row["method_id"] in r_only} for name, found in rows.items()}
            lines, disagreements = results.agreement(
                both["Python"], both["R"],
                counts=results.counts_of(inputs.binding, inputs.registry))
            # Only R stamps these rows: their options hash is held against the registry's.
            stamps = [
                f"{key}: the R engine stamps the options hash {row['method_options_hash']}, "
                "the registry gives another"
                for key, row in sorted(modelled["R"].items())
                if row["method_options_hash"] != inputs.registry.options_hash(
                    row["method_id"],
                    inputs.binding.options[row["analysis_id"]][row["method_id"]])]
            problems += stamps
            if modelled["Python"] != modelled["R"]:
                problems.append("the gold ARD does not hold the R engine's results of the "
                                "model-based methods as the R engine gave them")
            elif modelled["R"] and not stamps:
                out(f"results {spec.id}: {len(modelled['R'])} results of model-based methods "
                    "(R only, section 7.3): the gold ARD holds them as the R engine gave them, "
                    "each stamped with the registry's hash of its options")
            for line in lines:
                out(f"results {spec.id}, {line}")
            for problem in [*problems, *disagreements[:20]]:
                out(f"results {spec.id}: {problem}")
            if len(disagreements) > 20:
                out(f"results {spec.id}: and {len(disagreements) - 20} more disagreements")
            passed &= not problems and not disagreements
    except (ars.ArsError, ard.EngineError, results.ResultsError, registries.RegistryError,
            OSError, ValueError) as error:
        out(f"results: {error}")
        passed = False
    out(f"results: {'pass' if passed else 'FAIL'}")
    return passed, counts


def _read_json(path: Path) -> object:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def display_problems(root: Path, event: ars.Event, layout: layouts.Layout, made: object,
                     shell: object, pages: dict[str, str], rows: results.Rows,
                     other_rows: results.Rows, classes: dict[str, str],
                     formats: dict[str, dict] | None = None,
                     table_shell: list[shells.Line] | None = None,
                     ) -> tuple[grid.DisplayComparison, list[str]]:
    """What is wrong with the built display of one output: `display_checks` has the list.

    `pages` holds the page of the grid under "" and that of the mock shell
    under ".shell". `rows` are the gold ARD, `other_rows` those of the second
    engine. `classes` gives the class of every result whose difference from
    the reference is explained; `formats` the entries of the exceptions file
    for a difference of display only (issue #31); `table_shell` the lines of
    the table shell the kit pins for the output (specfirst.machine.shells, the
    review of real-3a, F1), which the mock shell is held against.
    """
    from specfirst.compile import unconfirmed

    problems = [f"grid: {p}" for p in grid.grid_problems(made, root)]
    problems += [f"shell: {p}" for p in grid.grid_problems(shell, root)]
    if problems:
        return grid.DisplayComparison(layout.output), problems
    compared = grid.compare_reference(event, layout, made, rows, classes, formats)
    problems += compared.problems
    try:
        # The stamp of unconfirmed decisions is the build's last footnote, not what the
        # rows give: left out on both sides (ADR-030, decision 1).
        again = grid.build(event, layout, other_rows)
        if {**again, "footnotes": unconfirmed.without_stamp(again.get("footnotes"))} != {
                **made, "footnotes": unconfirmed.without_stamp(made.get("footnotes"))}:
            problems.append("the rows of the second engine give another grid: a value at "
                            "the edge of a rounding, or a result one engine lacks")
        if grid.shell(event, layout) != shell:
            problems.append("the mock shell is not what the layout gives")
    except grid.GridError as error:
        problems.append(str(error))
    problems += [f"{cell['id']}: the mock shell shows a number: {cell['text']!r}"
                 for row in shell["rows"] for cell in row["cells"] if grid.numeric(cell)]
    if table_shell is not None:
        held = shells.compare(shell, table_shell)
        compared.shell_rows, compared.shell_lines = held.rows, held.lines
        problems += [f"against the table shell: {p}" for p in held.problems]
    for kind, value in (("", made), (".shell", shell)):
        problems += [f"page {layout.output}{kind}.html: {p}"
                     for p in render.projection_problems(value, pages[kind])]
    return compared, problems


def csr_reference_dir(root: Path, kit_id: str) -> Path:
    """Where the reference grids parsed from a CSR are written: an ignored folder of the
    checkout, never the fetch cache and never git (rule 4; ADR-015)."""
    return build_dir(root) / "csr" / kit_id


def csr_comparison(root: Path, kit: kits.Kit, folder: Path, display: kits.Display,
                   event: ars.Event, layout: layouts.Layout, made: dict, rows: results.Rows,
                   entries: list[dict], texts: list[dict] | None = None,
                   catalogue: accepted.Catalogue | None = None,
                   order: dict | None = None,
                   kit_cells: dict[str, list[dict]] | None = None) -> csr.Comparison:
    """P2 for a grid whose reference is a CSR table: parse the page again, compare every
    cell and every text, and hold each difference against its one entry
    (specfirst.machine.csr); `kit_cells`: the cell entries of every output of the kit."""
    reference = display.reference
    table = references.read(folder / reference.file, reference)
    write_json(csr_reference_dir(root, kit.id) / f"{reference.table}.json", table)
    decisions: dict[str, dict] = {}
    for name in kit.decisions:
        decisions.update({record["id"]: record for record in read_jsonl(folder / name)})
    compared = csr_against(made, table, event, layout, rows, entries, decisions, texts,
                           catalogue, references.cell_signoffs(root, kit), order,
                           document_pages(kit, folder), kit_cells, arm_map(kit),
                           documents=nodocument.whole_documents(kit, folder))
    # The parse made now against the kit's record of the reference (issue #39, ADR-032):
    # a reference that moved with the parser fails here, before its cells count.
    compared.problems[:0] = references.problems(kit, display, table)
    return compared


def document_pages(kit: kits.Kit, folder: Path) -> Callable[[str, int], str]:
    """The text of a page of a document of the kit, by its ID and number, as poppler reads
    it from the build's file, which holds the kit's pin (`_built` checks the files of the
    folder against the manifest): what a quoted proof of a footnote reads (real-4, S4).
    A document the kit has not, or one that is no PDF, raises a CsrError, and so does a
    page pdftotext cannot read. Each page is read once."""
    files = {document.id: folder / document.file for document in kit.documents}
    read: dict[tuple[str, int], str] = {}

    def page(doc: str, number: int) -> str:
        if doc not in files:
            raise csr.CsrError(f"the kit has no document {doc}")
        if files[doc].suffix.lower() != ".pdf":
            raise csr.CsrError(f"{doc} is no PDF, whose pages a quoted proof names")
        if (doc, number) not in read:
            read[doc, number] = csrparse.page_text(files[doc], number)
        return read[doc, number]

    return page


def arm_map(kit: kits.Kit) -> tuple[accepted.Arm, ...]:
    """The arm map of a kit for its column labels: the planned arms of its stated design
    by code and name (ADR-030, decision 5; BACKLOG i43.arm-map), none without a design."""
    design = getattr(kit, "design", None)
    return tuple(accepted.Arm(arm.code, arm.name) for arm in (design.arms if design else ()))


def csr_against(made: dict, table: dict, event: ars.Event, layout: layouts.Layout,
                rows: results.Rows, entries: list[dict],
                decisions: set[str] | dict[str, dict], texts: list[dict] | None = None,
                catalogue: accepted.Catalogue | None = None,
                signed: set[tuple[str, str]] | None = None,
                order: dict | None = None,
                pages: Callable[[str, int], str] | None = None,
                kit_cells: dict[str, list[dict]] | None = None,
                arms: tuple[accepted.Arm, ...] = (),
                documents: Callable[[], dict[str, list[str]]] | None = None
                ) -> csr.Comparison:
    """A grid against a parsed CSR table, each difference held against its entry.

    `decisions`: the kit's decision records by ID (or their IDs alone, which
    holds neither what a record binds nor an other analysis of a proof);
    `texts`: the entries of the output's texts (the `texts` section of the
    exceptions file); `catalogue`: the catalogue of accepted text differences
    (ADR-032; the default version when none is given); `signed`: the cells a person's
    role signed off (`references.cell_signoffs`), which a printed_counts proof needs;
    `order`: the output's entry of the `rows` section, whose other_order proof, when it
    holds, sets the order the grid's rows are compared in (`in_other_order`); `pages`: the
    pages of the kit's documents a quoted proof reads (`document_pages`); `kit_cells`: the
    entries of the cells of every output of the kit, which a display_flag proof reads when
    the flag marks nothing on the page (real-4, S7); `arms`: the kit's arm map
    (`arm_map`), which the entry arm_code_vs_name reads; `documents`: every document of the
    kit read whole (`nodocument.whole_documents`), which an in_no_document proof reads."""
    planned = grid.plan(event, layout, rows)
    cells = {f"cell:{made['output_id']}/r{number}/{cell.column}":
             (grid.template_of(row, cell, rows), cell.shown)
             for number, row in enumerate(planned.rows, start=1) for cell in row.cells}
    shown = {item.analysis for _, parts in cells.values() for item in parts}
    population = csr.population_of(event.sets, event.analyses, shown)
    target, reasons, moved, tied = made, [], 0, 0
    if order is not None:
        target, reasons, moved, tied = in_other_order(made, table, event, layout, rows, order,
                                                      decisions)
    absent = csr.absent_footnotes(texts or [])
    compared = csr.compare(made if reasons else target, table, catalogue, population,
                           arms, absent=absent)
    if order is not None and reasons:
        compared.problems.append(f"rows of {made['output_id']}: the proof does not hold: "
                                 + "; ".join(reasons))
    elif order is not None:
        compared.reordered, compared.ties = moved, tied
    if population is None and table.get("population") is not None:
        compared.problems.append("the CSR prints a population line, and the analyses the "
                                 "grid shows name no analysis set")
    # Each pair of records of this output holds, whether an entry asks for its proof or not:
    # a layout that shows the other side would equal the CSR and need no entry (the review of
    # real-5, F1, F2, G1, G3 and G5).
    for (name, output), pair in sorted(records_module.RECORD_PAIRS.items()):
        if output != made["output_id"]:
            continue
        if name not in decisions:
            compared.problems.append(f"{output}: the kit has no record {name}, which says "
                                     "which records gold reads")
            continue
        reasons = recordpairs.problems(pair, event, shown)
        if isinstance(decisions, dict) and decisions[name].get("value") != pair.value:
            reasons.append("the value of the record is not the alternative the pair stands for")
        compared.problems += [f"{output}, the records of {name}: {reason}"
                              for reason in reasons]
    values = {key: row["raw_value"] for key, row in rows.items()}
    again: dict[str, tuple[list[str], dict[str, str]]] = {}

    def rebuilt(name: str) -> tuple[list[str], dict[str, str]]:
        if name not in again:
            again[name] = other_records(name, made, table, event, layout, rows, entries,
                                        decisions, catalogue, signed, order, arms, absent)
        return again[name]

    csr.judge(compared, entries, cells, values, decisions, event.analyses, event.methods, signed,
              rebuilt)
    csr.judge_texts(compared, texts or [], cells, entries, decisions, event.analyses,
                    catalogue, pages, values=values, kit_cells=kit_cells, documents=documents)
    return compared


def other_records(name: str, made: dict, table: dict, event: ars.Event, layout: layouts.Layout,
                  rows: results.Rows, entries: list[dict],
                  decisions: set[str] | dict[str, dict],
                  catalogue: accepted.Catalogue | None, signed: set[tuple[str, str]] | None,
                  order: dict | None, arms: tuple[accepted.Arm, ...],
                  absent: frozenset[int] = frozenset()) -> tuple[list[str], dict[str, str]]:
    """The whole table built again with every analysis of gold's side of a record's pair
    replaced by its twin (ADR-053, decision 3): why it does not hold ([] when every cell
    equals the CSR or has an entry of another decision whose proof holds in it), and the
    text of each of its cells."""
    pair = records_module.RECORD_PAIRS.get((name, layout.output))
    if pair is None:
        return [f"{name} has no pair of records for {layout.output}"], {}
    if order is not None:
        return ["the proof is not made for a table with its rows in another order"], {}
    if not isinstance(decisions, dict):
        return ["the proof is held against the decision records, which the check was not "
                "given"], {}
    planned = grid.plan(event, layout, rows)
    shown = {item.analysis for row in planned.rows for cell in row.cells for item in cell.shown}
    found, reasons = recordpairs.twins(pair, event, shown,
                                       set((decisions.get(name) or {}).get("binds") or []))
    if reasons:
        return reasons, {}
    other, reasons = recordpairs.swapped(rows, found, event)
    if reasons:
        return reasons, {}
    there = grid.build(event, layout, other)
    if [row["label"] for row in there["rows"]] != [row["label"] for row in made["rows"]]:
        return ["the other records give the table other rows than the build's"], {}
    compared = csr.compare(there, table, catalogue,
                           csr.population_of(event.sets, event.analyses, shown), arms, absent)
    cells = {f"cell:{layout.output}/r{number}/{cell.column}":
             (grid.template_of(row, cell, other), cell.shown)
             for number, row in enumerate(grid.plan(event, layout, other).rows, start=1)
             for cell in row.cells}
    kept = [entry for entry in entries if entry["cell"] in compared.differing
            and entry["proof"]["kind"] != csr.OTHER_RECORDS and name not in csr.names_of(entry)]
    csr.judge(compared, kept, cells, {key: row["raw_value"] for key, row in other.items()},
              decisions, event.analyses, event.methods, signed)
    return ([f"in the table of the other records: {problem}" for problem in compared.problems],
            {cell["id"]: cell["text"] for row in there["rows"] for cell in row["cells"]})


def _tree(planned: list[grid.PlannedRow]) -> list[dict]:
    """The rows of a plan as a tree: a row's children are the rows after it of a greater
    indent in its section, up to the next row of its indent or less."""
    top: list[dict] = []
    stack: list[tuple[int, dict]] = []
    section: object = None
    for number, row in enumerate(planned):
        if row.section != section:
            stack, section = [], row.section
        while stack and stack[-1][0] >= row.indent:
            stack.pop()
        node = {"row": number, "children": []}
        (stack[-1][1]["children"] if stack else top).append(node)
        stack.append((row.indent, node))
    return top


def _keys(planned: list[grid.PlannedRow]) -> list[tuple]:
    """Each row of a plan by its section, the labels of the rows above it in its tree,
    its label, and how many rows before it have all three."""
    found, seen = [], Counter()

    def walk(nodes: list[dict], path: tuple) -> None:
        for node in nodes:
            row = planned[node["row"]]
            key = (row.section, path, row.label)
            found.append((node["row"], (*key, seen[key])))
            seen[key] += 1
            walk(node["children"], (*path, row.label))

    walk(_tree(planned), ())
    return [key for _, key in sorted(found)]


def in_other_order(made: dict, table: dict, event: ars.Event, layout: layouts.Layout,
                   rows: results.Rows, entry: dict, decisions: set[str] | dict[str, dict]
                   ) -> tuple[dict, list[str], int, int]:
    """The build's grid with its rows in the order of an other_order proof (ADR-032,
    amendment of 2026-12-14 by real-4, S2): the plan made again with every terms block
    sorted by the proof's keys, each row of the grid where that plan puts the row of its
    label under the same rows above it; a run of rows of the same rank (`PlannedRow.rank`)
    in the order the CSR prints their labels after their parent's line, where it prints
    them all. Returns the grid, why the proof does not hold, the rows that moved and the
    runs of equal rank that stand in another order than A to Z."""
    reasons = [f"no decision record {name}" for name in csr.names_of(entry)
               if name not in decisions]
    other_layout, problems = layouts.resorted(layout, entry["proof"])
    reasons += problems
    if reasons:
        return made, reasons, 0, 0
    # Keys that are those of every terms block are the grid's own order, whatever order the
    # CSR gives its ties (the final review of real-4, C5; ADR-032, amendment of 2026-12-20).
    keys = (entry["proof"].get("sort"), entry["proof"].get("by"), entry["proof"].get("column"))
    if all((block.sort, block.sort_by, block.sort_column) == keys
           for block in layout.blocks if block.kind == "terms"):
        return made, ["the other order is the build's own: it changes nothing"], 0, 0
    try:
        ours = list(grid.plan(event, layout, rows).rows)
        other = list(grid.plan(event, other_layout, rows).rows)
    except grid.GridError as error:
        return made, [f"the other order: {error}"], 0, 0
    mine = {key: number for number, key in enumerate(_keys(ours))}
    theirs = _keys(other)
    if len(ours) != len(other) or set(mine) != set(theirs):
        return made, ["the other order plans other rows than the build's"], 0, 0
    labels = []  # (line, its label, its label and the lines without cells after it)
    for number, line in enumerate(table["lines"]):
        if line["cells"] is None:
            continue
        going = [line["label"]]
        for after in table["lines"][number + 1:]:
            if after["cells"] is not None:
                break
            going.append(after["label"])
        labels.append((number, csr.squeeze(line["label"]), csr.squeeze(" ".join(going))))

    def line_of(label: str, after: int) -> int | None:
        wanted = csr.squeeze(label)
        return next((number for number, own, whole in labels
                     if number > after and wanted in (own, whole)), None)

    tied = 0

    def ordered(nodes: list[dict], parent: int) -> list[dict]:
        nonlocal tied
        runs: list[list[dict]] = []
        for node in nodes:
            rank = other[node["row"]].rank
            if runs and rank is not None and other[runs[-1][0]["row"]].rank == rank:
                runs[-1].append(node)
            else:
                runs.append([node])
        found = []
        for run in runs:
            at = [line_of(other[node["row"]].label, parent) for node in run]
            if len(run) > 1 and None not in at and len(set(at)) == len(at):
                placed = [node for _, node in sorted(zip(at, run, strict=True),
                                                     key=lambda pair: pair[0])]
                tied += placed != run
                run = placed
            found += run
        for node in found:
            here = line_of(other[node["row"]].label, parent)
            node["children"] = ordered(node["children"], -1 if here is None else here)
        return found

    sequence: list[int] = []

    def flat(nodes: list[dict]) -> None:
        for node in nodes:
            sequence.append(mine[theirs[node["row"]]])
            flat(node["children"])

    flat(ordered(_tree(other), -1))
    moved = sum(1 for place, number in enumerate(sequence) if place != number)
    if not moved:
        return made, ["the other order is the build's own: it changes nothing"], 0, 0
    return {**made, "rows": [made["rows"][number] for number in sequence]}, [], moved, tied


def catalogue_problem(kit: kits.Kit) -> str | None:
    """Why a kit's texts have no catalogue of accepted text differences, or None. A kit
    with no CSR reference compares no text and needs none; one with a CSR reference
    names it (`standard.accepted`; review of issue #43, F10)."""
    if kit.accepted is None and any(display.reference is not None for spec in kit.results
                                    for display in spec.displays):
        return ("kit.yaml names no catalogue of accepted text differences "
                "(standard.accepted), and the kit has CSR references")
    return None


def display_checks(root: Path, kit_id: str, folder: Path | None = None,
                   out: Out = print) -> tuple[bool, list[dict]]:
    """P2 for grid text, on a build. Returns whether all holds, and the counts per output.

    For every output the kit lists: the grid fits its schema and is what the
    layout and the ARD give; every cell text is the reference's formatted
    value, or its difference has one class (specfirst.machine.grid); the rows
    of the R engine give the same grid; the mock shell is what the layout
    gives without results and shows no number; each page is a projection of
    its grid.
    """
    found = _built(root, kit_id, folder, out)
    if found is None:
        return False, []
    kit, folder = found
    passed, counts = True, []
    try:
        listed = kitexceptions.results_entries(folder, kit.exceptions)
        cell_entries = kitexceptions.cells(folder, kit.exceptions)
        text_entries = kitexceptions.texts(folder, kit.exceptions)
        row_entries = kitexceptions.rows(folder, kit.exceptions)
        formats = kitexceptions.formats(folder, kit.exceptions)
        outputs = {display.output for spec in kit.results for display in spec.displays
                   if display.reference is not None}
        # The catalogue of accepted text differences the kit names (ADR-032): the default
        # is read only to go on with the check.
        if (unnamed := catalogue_problem(kit)) is not None:
            out(f"grids: {unnamed}")
            passed = False
        catalogue = accepted.load(root, kit.accepted or accepted.DEFAULT) if outputs else None
        for output in sorted((set(cell_entries) | set(text_entries) | set(row_entries))
                             - outputs):
            out(f"grids: the exceptions name cells, texts or rows of {output}, which has no "
                "CSR reference")
            passed = False
        # A difference of display is read for the result sets with grids only: an entry of
        # any other key would be read by nothing (the review of issue #31, F5).
        shown_sets = {spec.id for spec in kit.results if spec.displays}
        for key in sorted(set(formats) - shown_sets):
            out(f"grids: the exceptions list differences of display of {key}, which is no "
                "result set of the kit with a grid")
            passed = False
        for spec in kit.results:
            if not spec.displays:
                continue
            inputs = result_inputs(root, folder, spec)
            rows = {name: results.by_id(read_jsonl(folder / ARD / f"{spec.id}{suffix}.jsonl"))
                    for name, suffix in (("Python", ""), ("R", ".r"))}
            comparison = results.compare_reference(inputs.event, rows["Python"])
            explained, _ = results.judge_entries(
                comparison, listed.get(spec.id, []), rows["Python"], inputs.registry,
                proof_evidence(root, folder, spec))
            classes = {key: entry["class"] for key, entry in explained.items()}
            own_formats = formats.get(spec.id, {})
            used: set[str] = set()
            for display in spec.displays:
                layout = layouts.read(folder / display.layout)
                made = _read_json(folder / GRID / f"{display.output}.json")
                shell = _read_json(folder / GRID / f"{display.output}.shell.json")
                pages = {kind: (folder / PAGES / f"{display.output}{kind}.html").read_text(
                    encoding="utf-8") for kind in ("", ".shell")}
                table_shell = shells.read(folder / display.shell) if display.shell else None
                compared, problems = display_problems(
                    root, inputs.event, layout, made, shell, pages, rows["Python"], rows["R"],
                    classes, own_formats, table_shell)
                if table_shell is not None:
                    out(f"grid {display.output}: its mock shell against the table shell "
                        f"{Path(display.shell).name}: {compared.shell_rows} rows held, "
                        f"{compared.shell_lines} rows of the shell with cells")
                used |= compared.formats_used
                if display.reference is not None:
                    # The reference is a CSR table: the event embeds no formatted value.
                    against = csr_comparison(root, kit, folder, display, inputs.event, layout,
                                             made, rows["Python"],
                                             cell_entries.get(display.output, []),
                                             text_entries.get(display.output, []),
                                             catalogue, row_entries.get(display.output),
                                             cell_entries)
                    problems += against.problems
                    for line in against.lines():
                        out(line)
                    out(f"grid {display.output}: the R engine's rows give the same grid; the "
                        f"mock shell and the two pages hold; {len(problems)} problems"
                        if not problems else f"grid {display.output}: {len(problems)} problems")
                    for problem in problems[:UNEXPLAINED_SHOWN]:
                        out(f"  grid {display.output}: {problem}")
                    passed &= not problems
                    counts.append({
                        "set": spec.id, "output": display.output, "reference": "csr",
                        "cells": against.cells, "printed": against.printed,
                        "equal": against.equal, "differing": len(against.differing),
                        "classified": len(against.classified),
                        "classes": dict(Counter(against.classified.values())),
                        "proofs": dict(Counter(against.proofs.values())),
                        "texts": {**against.by_status(), "entries": against.by_entry(),
                                  "classified": len(against.texts_classified)},
                        "problems": len(problems)})
                    continue
                for line in compared.lines():
                    out(line)
                for problem in problems[:UNEXPLAINED_SHOWN]:
                    out(f"  grid {display.output}: {problem}")
                if len(problems) > UNEXPLAINED_SHOWN:
                    out(f"  grid {display.output}: and {len(problems) - UNEXPLAINED_SHOWN} more")
                out(f"grid {display.output}: the R engine's rows give the same grid; the mock "
                    f"shell and the two pages hold; {len(problems)} problems"
                    if not problems else f"grid {display.output}: {len(problems)} problems")
                passed &= not problems
                counts.append({
                    "set": spec.id, "output": display.output, "reference": "ars",
                    "cells": compared.cells,
                    "results": compared.results, "equal": compared.equal,
                    "differing": len(compared.differing),
                    "classified": sum(compared.classified.values()),
                    "no_reference": len(compared.no_reference),
                    "uncompared": compared.uncompared, "problems": len(problems),
                    "shell_rows": compared.shell_rows if table_shell is not None else None,
                })
            # An entry for a difference of display that no cell shows is no difference.
            for key in sorted(set(own_formats) - used):
                out(f"grids: the exceptions list a difference of display of {key}, and no cell "
                    "of a built grid of the result set differs by it")
                passed = False
    except (ars.ArsError, ard.EngineError, results.ResultsError, registries.RegistryError,
            layouts.LayoutError, csr.CsrError, grid.GridError, shells.ShellError,
            accepted.AcceptedError, OSError, ValueError) as error:
        out(f"grids: {error}")
        passed = False
    out(f"grids: {len(counts)} outputs, {'pass' if passed else 'FAIL'}")
    return passed, counts


def decision_checks(root: Path, kit_id: str, folder: Path | None = None,
                    out: Out = print) -> bool:
    """The kit's decision records against its reporting events (specfirst.machine.decisions)."""
    from specfirst.compile import records as recordsmod
    from specfirst.machine import decisions

    found = _built(root, kit_id, folder, out)
    if found is None:
        return False
    kit, folder = found
    if not kit.decisions:
        out("decisions: the kit names no decision records")
        return True
    try:
        records = [record for name in kit.decisions for record in decisions.load(folder / name)]
        events, engines = [], []
        registry = None
        for spec in kit.results:
            inputs = result_inputs(root, folder, spec)
            events.append((inputs.event, inputs.binding))
            engines.append(ard.Engine(inputs.event, inputs.registry, inputs.binding,
                                      inputs.tables, spec.subject_key))
            registry = inputs.registry
        standard = None
        if kit.standard is not None:
            from specfirst.compile import house as houses

            standard = houses.load_pair(root, *kit.standard)
        columns = {node["id"] for node in read_jsonl(folder / GRAPH / "nodes.jsonl")
                   if node["id"].startswith("adam:")}
        quotes = decisions.kit_quotes(root, kit, folder)
        lines, problems = decisions.problems(root, records, events, registry, engines,
                                             standard, columns, quotes)
        # The review lines of the kit's records (BACKLOG i35.kit-review-lines, ADR-051).
        from specfirst.edit import loop

        reviewed, review_problems = loop.kit_review_problems(root, kit, folder)
    except (ars.ArsError, registries.RegistryError, OSError, ValueError, KeyError) as error:
        out(f"decisions: {error}")
        return False
    for line in lines:
        out(line)
    for line in reviewed:
        out(line)
    problems = [*problems, *review_problems]
    # A record in conflict has no class (section 4.5): it is counted by its status.
    by_class = Counter(str(recordsmod.class_of(record) or f"no class ({record.get('status')})")
                       for record in records)
    by_status = Counter(str(record.get("status")) for record in records)
    out("decisions: by class: " + ", ".join(f"{count} {name}"
                                           for name, count in sorted(by_class.items()))
        + "; by status: " + ", ".join(f"{count} {name}"
                                      for name, count in sorted(by_status.items())))
    for problem in problems:
        out(f"decisions: {problem}")
    out(f"decisions: {'pass' if not problems else 'FAIL'}")
    return not problems


def read_manifest(folder: Path) -> dict:
    with open(folder / MANIFEST, encoding="ascii") as handle:
        return json.load(handle)


def manifest_problems(folder: Path) -> list[str]:
    """Why the files of a build are not the files its build.json describes."""
    try:
        manifest = read_manifest(folder)
    except (OSError, ValueError) as error:
        return [f"no usable {MANIFEST} in {folder}: {error}"]
    problems = []
    for name, digest in sorted(manifest.get("files", {}).items()):
        path = folder / name
        if not path.is_file():
            problems.append(f"{name}: missing")
        elif sha256_file(path) != digest:
            problems.append(f"{name}: changed since the build")
    return problems


def compare_builds(first: dict, second: dict) -> tuple[list[str], list[str]]:
    """Lines of the comparison of two build.json records, and the problems."""
    lines, problems = [], []
    for key in ("kit", "kit_manifest_sha256", "engines", "datasets", "registry_sha256"):
        if first.get(key) != second.get(key):
            problems.append(f"{key}: {first.get(key)!r} against {second.get(key)!r}")
    one, two = first.get("files", {}), second.get("files", {})
    if not one:
        problems.append("the first build lists no file")
    for name in sorted(set(one) | set(two)):
        same = name in one and name in two and one[name] == two[name]
        lines.append(f"{'same     ' if same else 'DIFFERENT'} {one.get(name, '-' * 64)[:16]} "
                     f"{two.get(name, '-' * 64)[:16]} {name}")
        if not same:
            problems.append(f"{name}: the two builds differ")
    return lines, problems


def determinism(root: Path, kit_id: str, out: Out = print, allow_proposed: bool = False) -> bool:
    """P1: build twice, each in a new process and its own folder, and compare the hashes.

    Each build assembles the kit in its own folder, so the two share no path
    of the kit: a built file that depends on where it was built differs. With
    `allow_proposed` both builds pass `--allow-proposed` (ADR-030, decision 1).
    """
    base = build_dir(root) / "p1" / kit_id
    folders = [base / "first", base / "second"]
    for folder in folders:
        if folder.exists():
            shutil.rmtree(folder)
        done = subprocess.run(
            [sys.executable, "-m", "specfirst", "build", kit_id, "--into", str(folder),
             *(["--allow-proposed"] if allow_proposed else [])],
            cwd=root, capture_output=True, text=True,
            env={**os.environ, "SPECFIRST_ROOT": str(root)},
        )
        tail = (done.stdout + done.stderr).strip().splitlines()[-1:]
        out(f"build into {folder.relative_to(root).as_posix()}: exit {done.returncode}"
            + (f" ({tail[0]})" if tail else ""))
        if done.returncode != 0:
            out((done.stdout + done.stderr).rstrip())
            return False
    problems = [p for folder in folders for p in manifest_problems(folder)]
    lines, differences = compare_builds(read_manifest(folders[0]), read_manifest(folders[1]))
    for line in lines:
        out(line)
    problems += differences
    for problem in problems:
        out(f"P1: {problem}")
    out(f"P1 determinism: {len(lines) - len(differences)} of {len(lines)} files have the same "
        "SHA-256 in both builds")
    return not problems


def _built(root: Path, kit_id: str, folder: Path | None, out: Out):
    """The kit and the folder of a build of it, or None when one of them is unusable.

    The pinned files of the folder are checked again (and restored from the
    cache if they changed), then the built files against build.json.
    """
    found = _assembled(root, kit_id, folder, out)
    if found is None:
        return None
    kit, folder = found
    problems = manifest_problems(folder)
    for problem in problems:
        out(f"build in {folder}: {problem}")
    return None if problems else (kit, folder)


def reproduction(root: Path, kit_id: str, folder: Path | None = None, out: Out = print) -> bool:
    """P2: every built ADaM dataset equals the reference dataset of the same name. A
    dataset of our own (`build.own_project`) has none and is listed as such (ADR-044,
    decision 5)."""
    import pyarrow.parquet as pq

    found = _built(root, kit_id, folder, out)
    if found is None:
        return False
    kit, folder = found
    dest = folder
    record = read_manifest(folder)
    own = record.get("own_datasets", [])
    datasets = [name for name in record["datasets"] if name not in own]
    references = sorted(
        Path(entry.path).stem.upper() for entry in kit.files
        if entry.path.startswith(kit.reference + "/") and entry.path.endswith(".parquet")
    )
    problems = []
    if sorted(datasets) != references:
        problems.append(f"built {sorted(datasets)}, the kit has references for {references}")
    for name in own:
        out(f"{name}: no reference (a dataset of our own, ADR-044 decision 5)")
    results = []
    for name in datasets:
        reference = dest / kit.reference / f"{name.lower()}.parquet"
        if not reference.is_file():
            continue
        result = compare.compare_tables(
            name, pq.read_table(reference), pq.read_table(folder / ADAM / f"{name.lower()}.parquet")
        )
        results.append(result)
        out(result.line())
        if not result.equal:
            problems.append(f"{name}: differs from the reference")
    out(compare.total_line(results))
    out(compare.tolerance_line(results))
    for pair, count in compare.storage_summary(results).items():
        out(f"storage type only, same values (reference -> built): {pair} in {count} columns")
    for problem in problems:
        out(f"P2: {problem}")
    equal = sum(1 for result in results if result.equal)
    out(f"P2 reproduction: {equal} of {len(references)} datasets equal their reference "
        f"(numeric tolerance {compare.TOLERANCE:g})")
    return not problems


def trace(root: Path, kit_id: str, folder: Path | None = None, out: Out = print) -> bool:
    """Every output column of the built data has a complete derives_from path."""
    import pyarrow.parquet as pq

    found = _built(root, kit_id, folder, out)
    if found is None:
        return False
    kit, folder = found
    expected = {
        name: pq.read_schema(folder / ADAM / f"{name.lower()}.parquet").names
        for name in read_manifest(folder)["datasets"]
    }
    sdtm = {
        path.stem.upper(): set(pq.read_schema(path).names)
        for path in sorted((folder / kit.sdtm).glob("*.parquet"))
    }
    lines, problems = graph.check_graph(root, folder / GRAPH, expected, kit.trace_gaps, sdtm)
    for line in lines:
        out(line)
    with open(folder / GRAPH / "coverage.json", encoding="ascii") as handle:
        claims = json.load(handle).get("claims", {})
    for name, summary in claims.items():
        skipped = sum(summary["citations_not_to_kit_documents"].values())
        out(f"claims {name:9s} {summary['claims']:3d} claims, "
            f"{summary['citations_of_kit_documents']:3d} citations of kit documents -> "
            f"{summary['cites_edges']:3d} cites edges (one per column and span); "
            f"{skipped} citations of programs or other files, not imported; "
            f"{len(summary['variables_not_output_columns'])} variables that are not output columns")
    # From the cells of the grids to SDTM columns (real-3).
    grids = {display.output: _read_json(folder / GRID / f"{display.output}.json")
             for spec in kit.results for display in spec.displays}
    if grids:
        # Every computes and reads edge of a cell's path is held against the ARS file too
        # (the review of real-3a, F4).
        events = {}
        for spec in kit.results:
            if spec.displays:
                event = ars.index(_read_json(folder / spec.ars))
                events.update({display.output: (event, spec.subject_key)
                               for display in spec.displays})
        lines, behind = graph.check_cells(folder / GRAPH, grids, events)
        for line in lines:
            out(line)
        problems += behind
    for problem in problems:
        out(f"trace: {problem}")
    out(f"trace: {'complete' if not problems else f'{len(problems)} problems'}")
    return not problems


def check(root: Path, kit_id: str, folder: Path | None = None, twice: bool = False,
          out: Out = print, allow_proposed: bool = False) -> int:
    """`specfirst check <kit>`: P2, the trace and the results on a build; with twice, P1 first
    (its builds with `--allow-proposed` when `allow_proposed`)."""
    passed = []
    if twice:
        passed.append(determinism(root, kit_id, out, allow_proposed))
        folder = folder or build_dir(root) / "p1" / kit_id / "first"
    passed.append(reproduction(root, kit_id, folder, out))
    passed.append(trace(root, kit_id, folder, out))
    passed.append(result_checks(root, kit_id, folder, out)[0])
    passed.append(display_checks(root, kit_id, folder, out)[0])
    passed.append(references.checks(root, kit_id, out))
    return 0 if all(passed) else 1
