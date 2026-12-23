"""The properties of a kit (PLAN.md sections 4.6 and 6.4, stage S7): P2, P3, P4.

P1 (the same bytes from two builds) is checked where a kit is written twice
(`specfirst.gen.kits`). The other three are checked here, on a dataset of a
kit, by functions that return what is wrong:

    P2  reproduction      the grid equals the reference. The reference of a
                          generated study is the hand calculation of
                          specfirst.gen.reference: SDTM rows and decision
                          values in, the texts of the table out, with no part
                          of the machine in between. Every cell, the columns
                          and the rows are compared.
    P3  traceability      every cell that prints a number has a complete path
                          to SDTM columns and at least one decision behind
                          it; the graph files hold what they say.
    P4  identifiability   mutation: for every decision of the study, every
                          alternative is compiled and built on the twin, and
                          the grids are compared pair by pair.

What "applicable" means for P4 (gen-2b; the owner's answer of 2026-11-17 on
finding G1 of the gen-2a review, docs/decisions/ADR-007.md and ADR-023.md).
Two things are known of a decision in a kit before anything is mutated:

    read      the output reads an element the decision sets (`gold.reach`:
              decided by the graph and by the compile, not by the data)
    claimed   no other decision of the kit makes the alternatives give the
              same output on any data that keep the premise of its row of
              `probes.REACHES` (`probes.reaches` on the field `reaches` of
              the log, which repeats `probes.REACHES`)

A decision is applicable in a kit when every pair of its gold value with
another value of `options` is claimed (another alternative; for an entry
with one alternative, another value of its slots): data could separate it,
and the probes of the kit are planted for its decisions so that the twin
does. Every
applicable decision must be separated: a kit in which a claimed pair gives
the same output is not written (`unfit`), and the gate fails on it. A
decision that is not read must change nothing; if it does, the reach is
wrong, and that is a defect; so is a claim for a decision that is not read.
A decision that is read and not claimed is built all the same and recorded
as it comes out: `unseparated` with the reason that another decision of the
kit makes its alternatives equal (the table groups by planned treatment, so
the source of actual treatment does not count; it has no emergence window,
so the treatment end date does not count).

The reference is also held against every mutated build: a variant of the
decisions is one more decision vector, and the machine and the hand
calculation must agree on it too.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from itertools import combinations
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, display, gold, probes, reaches, reference, scopes
from specfirst.machine import ars, graph
from specfirst.machine import methods as machine_methods
from specfirst.machine.canonical import read_jsonl

Out = Callable[[str], None]
NOT_READ = "the output does not read what the decision sets"
# The state of a decision that has nothing to be changed to: neither separated nor not.
NO_ALTERNATIVE = "no_alternative"
# The texts of a kit of the slice stay those of gen-2a byte for byte (a kit of the slice
# keeps its files; a unit test pins them); a kit of m1 names the premise of the row.
NO_PROBE = ("the output reads it, but under the other decisions of the kit its alternatives "
            "give the same output on any data of this design that follow SDTMIG v3.4 "
            "(probes.REACHES)")
NO_PROBE_M1 = ("the output reads it, but under the other decisions of the kit its "
               "alternatives give the same output on any data of this design that follow "
               "SDTMIG v3.4 and keep the premise its row names (reaches.REACHES_M1)")


# ---- P2 --------------------------------------------------------------------------------


def table_view(made: dict | None) -> dict | None:
    """What a grid shows, without IDs: the column labels, and per row its label and texts."""
    if made is None:
        return None
    return {"columns": [column["label"] for column in made["columns"]],
            "rows": [[row["label"], [cell["text"] for cell in row["cells"]]]
                     for row in made["rows"]]}


def reference_view(found: reference.Table | None) -> dict | None:
    """The hand calculation in the shape of `table_view`."""
    if found is None:
        return None
    return {"columns": list(found.columns),
            "rows": [["", list(found.header)], *[[label, list(texts)]
                                                 for label, texts in found.rows]]}


def differences(ours: dict | None, theirs: dict | None, names: tuple[str, str]) -> list[str]:
    """Where two table views differ: the columns, the rows, each cell."""
    if ours is None or theirs is None:
        return [] if ours is theirs else [
            f"{names[0 if ours is not None else 1]} has the output, "
            f"{names[1 if ours is not None else 0]} has not"]
    found = []
    if ours["columns"] != theirs["columns"]:
        found.append(f"columns: {names[0]} {ours['columns']}, {names[1]} {theirs['columns']}")
    if [row[0] for row in ours["rows"]] != [row[0] for row in theirs["rows"]]:
        found.append(f"rows: {names[0]} {[row[0] for row in ours['rows']]}, {names[1]} "
                     f"{[row[0] for row in theirs['rows']]}")
    if found:
        return found
    for (label, one), (_, two) in zip(ours["rows"], theirs["rows"], strict=True):
        for column, first, second in zip(ours["columns"], one, two, strict=True):
            if first != second:
                found.append(f"row '{label or 'header'}', column '{column}': {names[0]} "
                             f"{first!r}, {names[1]} {second!r}")
    return found


# P2 at an exact half (ADR-048, amendment of gen-2c; SME-26's answer A stands): the proof
# grid.half_problem names on the pilot, for the same difference.
HALF_PROOF = "half_in_floating_error"
_NUMBER = re.compile(r"(\d+(?:\.\d+)?)")


def across_a_half(printed: str, ours: str, other: str) -> bool:
    """Whether a cell the grid shows as `printed` is the hand calculation `ours` with one
    number or more taken to the other neighbour of an exact half, as `other` (the hand
    calculation within `reference_demog.other_side_of_halves`) shows them, and nothing
    else changed: each number of the cell, with the text before it, is that of `ours` or
    that of `other`, and at least one is that of `other` alone."""
    split = [_NUMBER.split(text) for text in (printed, ours, other)]
    if printed == ours or len({len(parts) for parts in split}) != 1 or \
            split[0][-1] != split[1][-1]:
        return False
    units = [list(zip(parts[0:-1:2], parts[1::2], strict=True)) for parts in split]
    return all(mine in (theirs, flipped) for mine, theirs, flipped in zip(*units, strict=True))


def half_differences(ours: dict | None, theirs: dict | None, other: dict | None,
                     halves: list[str] | None = None) -> list[str]:
    """`differences` of a grid and its hand calculation, where a cell `across_a_half` of
    `other` is no difference: it is named in `halves` with the proof `HALF_PROOF`."""
    found = differences(ours, theirs, ("the grid", "the reference"))
    if not found or ours is None or theirs is None or other is None or \
            ours["columns"] != theirs["columns"] or \
            [row[0] for row in ours["rows"]] != [row[0] for row in theirs["rows"]] or \
            [row[0] for row in other["rows"]] != [row[0] for row in theirs["rows"]]:
        return found
    kept = []
    for (label, one), (_, two), (_, three) in zip(ours["rows"], theirs["rows"], other["rows"],
                                                  strict=True):
        for column, first, second, third in zip(ours["columns"], one, two, three, strict=True):
            if first == second:
                continue
            where = f"row '{label or 'header'}', column '{column}'"
            if across_a_half(first, second, third):
                if halves is not None:
                    halves.append(f"{where}: the grid {first!r}, the reference {second!r}: "
                                  f"the other neighbour of an exact half ({HALF_PROOF})")
            else:
                kept.append(f"{where}: the grid {first!r}, the reference {second!r}")
    return kept


def changed_cells(one: dict | None, two: dict | None) -> int:
    """How many cells two table views do not share, by row label and column label."""
    def cells(view: dict | None) -> dict[tuple[str, str], str]:
        if view is None or "rows" not in view:   # no output, a failure or a refusal
            return {}
        return {(label, column): text for label, texts in view["rows"]
                for column, text in zip(view["columns"], texts, strict=True)}

    first, second = cells(one), cells(two)
    count = sum(1 for key in set(first) | set(second) if first.get(key) != second.get(key))
    if count == 0 and one != two:   # the same cells in another order
        return max(len(first), 1)
    return count


def p2(tables: reference.Tables, values: dict[str, dict], arms: list[dict],
       made: dict | None, version: int | None) -> list[str]:
    """Why a grid is not the hand calculation of its decisions on these SDTM rows. `version`:
    the catalog's, for a kit the one its design names (`probes.catalog_number`), never the
    default pair's: a caller says it, and None is the default pair's (part catalog-5a)."""
    try:
        expected = reference.table(tables, values, reference.arms_from(arms), version)
    except reference.CannotCalculate as error:
        return [f"the reference cannot be calculated: {error}"]
    return differences(table_view(made), reference_view(expected), ("the grid", "the reference"))


def reference_of(family: str, tables: reference.Tables, values: dict[str, dict],
                 arms: list[dict], design: dict) -> reference.Table | None:
    """The hand calculation of the output of a family under the view `values` of a vector,
    for the version of the catalog the design names (part catalog-5a); None for a family that
    has no reference yet. Raises `reference.CannotCalculate`."""
    from specfirst.gen import reference_demog, reference_socpt, reference_vitals

    makers = {scopes.SLICE_OUTPUT: reference.table, "tfl-ae-soc-pt": reference_socpt.table,
              "tfl-demographics": reference_demog.table,
              "tfl-vitals-by-visit": reference_vitals.table}
    if family not in makers:
        return None
    return makers[family](tables, values, reference.arms_from(arms),
                          probes.catalog_number(design))


def p2_output(family: str, tables: reference.Tables, values: dict[str, dict],
              arms: list[dict], made: dict | None, design: dict,
              halves: list[str] | None = None) -> list[str] | None:
    """P2 of one output of a kit of the scope m1: why its grid is not its reference; None
    when the family has no reference. A cell that differs only where the hand calculation
    lies exactly on a half, shown by the engines as the other neighbour, is no difference
    (ADR-048, amendment of gen-2c): it goes to `halves`, when given."""
    from specfirst.gen import reference_demog

    try:
        expected = reference_of(family, tables, values, arms, design)
    except reference.CannotCalculate as error:
        return [f"the reference cannot be calculated: {error}"]
    if expected is None:
        return None
    found = differences(table_view(made), reference_view(expected), ("the grid", "the reference"))
    if not found:
        return found
    with reference_demog.other_side_of_halves():
        other = reference_of(family, tables, values, arms, design)
    return half_differences(table_view(made), reference_view(expected), reference_view(other),
                            halves)


# ---- P3 --------------------------------------------------------------------------------


def p3(root: Path, kit_dir: Path, which: str, records: list[dict],
       catalog: catalogs.Catalog, whole: bool = False) -> tuple[list[str], list[str]]:
    """The lines of the trace check of one dataset of a kit, and its problems.

    `whole`: a kit of the scope m1, whose outputs are every table family of M1: no ADaM
    column is unused (`conformance.orphans`, ADR-048 decision 6). A slice kit leaves
    the columns of the three tables it does not include unread, so the check is not
    made there (gen-2a's report, "Limits")."""
    import json

    import pyarrow.parquet as pq

    sdtm_dir, place = gold.PLACES[which]
    folder = kit_dir / place
    expected = {path.stem.upper(): pq.read_schema(path).names
                for path in sorted((folder / gold.ADAM).glob("*.parquet"))}
    sdtm = {path.stem.upper(): set(pq.read_schema(path).names)
            for path in sorted((kit_dir / sdtm_dir).glob("*.parquet"))}
    lines, problems = graph.check_graph(root, folder / gold.GRAPH, expected, {}, sdtm)
    grids = {}
    for path in sorted((folder / gold.GRID).glob("*.json")):
        if not path.name.endswith(".shell.json"):
            with open(path, encoding="ascii") as handle:
                grids[path.name[:-len(".json")]] = json.load(handle)
    more, behind = graph.check_cells(folder / gold.GRAPH, grids)
    lines += more
    problems += behind
    with open(folder / gold.GRAPH / "coverage.json", encoding="ascii") as handle:
        coverage = json.load(handle)
    reached = coverage.get("decisions") or {}
    nodes = {node["id"] for node in read_jsonl(folder / gold.GRAPH / "nodes.jsonl")}
    # The reads edges of an analysis are what the ARS file says it reads, no fewer: the
    # check of the cells is content with one reads edge per analysis.
    ars_file = ars.read(folder / gold.ARS_OUT / f"{gold.EVENT}.json")
    event = ars.index(ars_file)
    reads: dict[str, set[str]] = {}
    for edge in read_jsonl(folder / gold.GRAPH / "edges.jsonl"):
        if edge["type"] == "reads":
            reads.setdefault(edge["from"], set()).add(edge["to"])
    for name in sorted(node for node in nodes if node.startswith("ars:")):
        named = {graph.adam_id(dataset, variable) for _, dataset, variable in ars.reads(
            event, name[len("ars:"):], gold.SUBJECT_KEY)}
        if reads.get(name, set()) != named:
            problems.append(f"{name}: its reads edges are not the columns the ARS file names: "
                            f"{sorted(named ^ reads.get(name, set()))[:4]}")
    wanted = {gold.decision_id(record, catalog) for record in records}
    problems += [f"{name}: a decision of the kit without a node" for name in sorted(
        wanted - nodes)]
    problems += [f"{name}: a decision node that is no decision of the kit" for name in sorted(
        {node for node in nodes if node.startswith("decision:")} - wanted)]
    problems += [f"{name}: coverage.json does not say what the decision sets"
                 for name in sorted(wanted - set(reached))]
    # Every cell that prints a number has a decision behind it: an analysis it shows is
    # set by a decision (its analysis set, its grouping, its rows).
    read = {element for entry in reached.values() for element in entry["read"]}
    for _, made in sorted(grids.items()):
        for row in made["rows"]:
            for cell in row["cells"]:
                analyses = {"ars:" + key[len("ard:"):].split("/")[0] for key in cell["ard"]}
                if any(character.isdigit() for character in cell["text"]) and not (
                        analyses & read):
                    problems.append(f"{cell['id']}: no decision of the kit sets an analysis "
                                    "it shows")
    applicable = sorted(name for name, entry in reached.items() if entry["read"])
    columns = sum(len(names) for names in expected.values())
    on_the_way = len({element for element in read if element.startswith("adam:")
                      and element.split(".", 1)[1] in expected.get(
                          element[len("adam:"):].split(".", 1)[0], [])})
    lines.append(f"decisions: {len(wanted)} in the kit, {len(applicable)} set an element the "
                 f"output reads, {len(wanted) - len(applicable)} do not")
    lines.append(f"ADaM output columns: {columns}; set by a decision and on the way of a cell: "
                 f"{on_the_way}; the others are read by no cell of this output or are set by "
                 "the house standard")
    if whole:
        from specfirst.gen import conformance

        bound = {element for entry in reached.values() for element in entry.get("binds", [])}
        edges = read_jsonl(folder / gold.GRAPH / "edges.jsonl")
        through = conformance.through_of(kit_dir, sdtm_dir, sdtm)
        unused = conformance.orphans(expected, edges, bound, through=through, event=ars_file)
        problems += [f"{name}: an ADaM column in the layer conformance of SME-85 (no "
                     "analysis reads it, no decision reaches it, nothing used is made from "
                     "it) that the conformance list does not name" for name in unused]
        used = conformance.printed_or_used(expected, edges, bound, ars_file, through)
        every = sum(len(names) for names in expected.values())
        extra = conformance.listed_but_used(expected, edges, bound, through=through,
                                            event=ars_file)
        lines.append(f"ADaM columns unused: {len(unused)} (SME-85: {len(used)} of {every} "
                     f"printed or used, {every - len(used)} in the layer conformance; the "
                     f"conformance list names {len(conformance.COLUMNS)} columns, "
                     f"{len(extra)} of them used here)")
    return lines, problems


# ---- P4 --------------------------------------------------------------------------------


def options(entry: catalogs.Entry, design: dict, parameters: dict,
            values: dict[str, dict]) -> list[dict]:
    """The values a decision of a kit is changed between: the gold value first.

    One value per alternative, with the slot values that fit the design; an
    entry with one alternative is changed between the values of its slots.
    The control of a total column over the active arms is the label that the
    treatment columns of this vector give the placebo arm.
    """
    current = values[entry.id]
    found = [current]
    for value in decisions.variants(entry, design, parameters):
        if value["rule"] == current["rule"]:
            continue
        if entry.id == "tfl.columns.total" and value["rule"] == "active_arms":
            value = {**value, "control": decisions.placebo_label(design, values)}
        found.append(value)
    if len(found) == 1:
        slots = decisions.slot_values(entry.id, current["rule"], design, parameters)
        for name, choices in slots.items():
            found += [{**current, name: choice} for choice in choices
                      if choice != current[name]]
    return found


def label(value: dict, among: list[dict]) -> str:
    """How a value is named in the matrix: its rule, with its slots where rules repeat."""
    if sum(1 for other in among if other["rule"] == value["rule"]) == 1:
        return value["rule"]
    slots = ", ".join(f"{key}={value[key]}" for key in sorted(value) if key != "rule")
    return f"{value['rule']}({slots})"


def claims(entry_id: str, one: dict, two: dict, values: dict[str, dict], parameters: dict,
           reach_tables: dict[str, dict]) -> bool:
    """Whether the log of probes claims that two values of a decision can differ in the
    output: the values differ (two alternatives, or two values of the slots of an entry with
    one alternative: finding H1 of the gen-2b review), and the condition of `REACHES` that
    the log repeats holds for the decision vector."""
    return one != two and entry_id in reach_tables and probes.reaches(
        entry_id, one["rule"], two["rule"], values, parameters, reach_tables)


def mutate(root: Path, catalog: catalogs.Catalog, house: houses.House, kit_dir: Path,
           which: str, design: dict, records: list[dict], reached: dict[str, dict],
           log: list[dict], tables: reference.Tables, scratch: Path,
           reach_tables: dict[str, dict] | None = None) -> tuple[dict, list[str], list[str]]:
    """The identifiability matrix of one dataset of a kit; its defects; why the kit is unfit.

    For every decision of the slice that the kit makes: every value of
    `options` is compiled and built, the grids are compared pair by pair,
    and each build is held against the reference. Returns

    - the matrix: the content of identifiability.json;
    - the defects: a variant that cannot be built or that differs from its
      reference, and a decision the output does not read whose change
      changes the output;
    - what makes the kit unfit: a pair of the gold value with another
      alternative that the log of probes claims and that gives the same
      output. Such a kit does not separate a decision that the output reads
      and that data could separate; it is not written, and the gate fails.

    `reach_tables` replaces the field `reaches` of the log (for a planted
    claim).
    """
    values = decisions.as_values(records)
    parameters = next(line["parameters"] for line in log if line["data"] == which)
    if reach_tables is None:
        reach_tables = {entry_id: reach for line in log if line["data"] == which
                        for entry_id, reach in line["reaches"].items()}
    bench = gold.Workbench(root, catalog, house, kit_dir, which, scratch)
    defects: list[str] = []
    unfit: list[str] = []
    matrix = []
    builds = 0
    for entry in decisions.entries(catalog, design):
        if entry.id not in values:
            continue
        unit = decisions.OUTPUT_UNIT if entry.per_family else entry.units[0]
        name = gold.decision_id({"id": entry.id, "unit": unit}, catalog)
        choices = options(entry, design, parameters, values)
        views = []
        for choice in choices:
            changed = [{**record, "value": choice}
                       if (record["id"], record["unit"]) == (entry.id, unit) else record
                       for record in records]
            vector = decisions.as_values(changed)
            arms = gold.arms_of(design, vector)
            builds += 1
            try:
                shown = bench.show(changed, arms)
            except gold.GoldError as error:
                defects.append(f"{entry.id} = {label(choice, choices)}: cannot be built: "
                               f"{error}")
                views.append({"failed": str(error)})
                continue
            made = next(iter(shown.grids.values()), None)
            views.append(table_view(made))
            defects += [f"{entry.id} = {label(choice, choices)}: P2: {problem}"
                        for problem in p2(tables, vector, arms, made,
                                          probes.catalog_number(design))[:5]]
        read = bool(reached.get(name, {}).get("read"))
        pairs = []
        for first, second in combinations(range(len(choices)), 2):
            separated = views[first] != views[second]
            one, two = choices[first], choices[second]
            claimed = claims(entry.id, one, two, values, parameters, reach_tables)
            pairs.append({"first": label(one, choices), "second": label(two, choices),
                          "gold": first == 0, "separated": separated,
                          "cells": changed_cells(views[first], views[second]),
                          "claimed": bool(claimed)})
            if first == 0 and claimed and not separated:
                unfit.append(f"{entry.id}: {pairs[-1]['first']} and {pairs[-1]['second']} "
                             "can differ in the output under these decisions (the log of "
                             "probes claims it); the two builds on the twin are the same")
            if first == 0 and claimed and not read:
                defects.append(f"{entry.id}: the log of probes claims a difference in the "
                               "output, and the output does not read what the decision sets")
            if not read and separated and first == 0:
                defects.append(f"{entry.id}: the output does not read what the decision sets, "
                               f"and yet {pairs[-1]['second']} gives another output")
        of_gold = [pair for pair in pairs if pair["gold"]]
        claimed_all = bool(of_gold) and all(pair["claimed"] for pair in of_gold)
        if of_gold and all(pair["separated"] for pair in of_gold):
            state, reason = "separated", ""
        elif not of_gold:
            state, reason = NO_ALTERNATIVE, ("the entry has one alternative, and its slot "
                                             "can take one value in this study")
        elif not read:
            state, reason = "unseparated", NOT_READ
        else:
            same = ", ".join(pair["second"] for pair in of_gold if not pair["separated"])
            state = "unseparated"
            note = (reach_tables.get(entry.id) or {}).get("note")
            reason = f"{NO_PROBE}" + (f"; {note}" if note else "") + \
                f": the same output under {same}"
        matrix.append({"id": entry.id, "unit": unit, "read": read, "applicable": claimed_all,
                       "identifiable": state, "reason": reason,
                       "gold": label(choices[0], choices), "pairs": pairs})
    summary = {
        "decisions": len(matrix),
        "read": sum(1 for item in matrix if item["read"]),
        "applicable": sum(1 for item in matrix if item["applicable"]),
        "separated": sorted(item["id"] for item in matrix if item["identifiable"] == "separated"),
        "unseparated_not_read": sorted(item["id"] for item in matrix
                                       if item["identifiable"] == "unseparated"
                                       and not item["read"]),
        "unseparated_read": sorted(item["id"] for item in matrix
                                   if item["identifiable"] == "unseparated" and item["read"]),
        "no_alternative": sorted(item["id"] for item in matrix
                                 if item["identifiable"] == NO_ALTERNATIVE),
        "applicable_and_unseparated": sorted(
            item["id"] for item in matrix
            if item["applicable"] and item["identifiable"] != "separated"),
        "pairs": sum(len(item["pairs"]) for item in matrix),
        "pairs_separated": sum(1 for item in matrix for pair in item["pairs"]
                               if pair["separated"]),
        "pairs_claimed": sum(1 for item in matrix for pair in item["pairs"] if pair["claimed"]),
        "builds": builds, "runs_of_yamaa": bench.runs,
    }
    return {"data": which, "output": decisions.OUTPUT_UNIT, "summary": summary,
            "decisions": matrix}, defects, unfit


# The verifications of the catalog's templates that refuse data an alternative cannot
# analyse (catalog@3, bds.timepoint.handling). A build refused by one of them is an
# outcome of the alternative on these data, not a defect: it tells the alternative apart
# from one that builds (ADR-048, decision 7). tests/unit/test_gen_verify_m1.py holds the
# list to the templates.
REFUSALS = ("one-time-point-per-parameter-and-visit", "one-position-per-parameter-and-visit",
            "one-position-per-parameter-time-point-and-visit")
NOT_CLAIMED_BUT_SEPARATED = ("the conditions of reaches.REACHES_M1 say that the output cannot "
                             "show a difference, and it shows one")


def refused_by(error: str) -> str | None:
    """The verification that refused a build, from the text of its error; None when the
    build failed for another reason."""
    return next((name for name in REFUSALS if name in error), None)


# A variant whose build the engines refuse under the bound of a method is not computed
# (ADR-048, decision 7 as amended of gen-2c): counted apart, never a separation.
NOT_COMPUTED_BOUND = (f"test.fisher.exact: more than {machine_methods.FISHER_MAX_TABLES} "
                      "tables")
NO_COMPUTED_VARIANT = "the engines computed no other value of the decision"


def not_computed_by(error: Exception) -> str | None:
    """The method under whose bound the engines refused a build: test.fisher.exact past its
    count of tables (statement 6); None for any other error."""
    if isinstance(error, machine_methods.MethodError) and \
            str(error).startswith(NOT_COMPUTED_BOUND):
        return "test.fisher.exact"
    return None


def mutate_outputs(root: Path, catalog: catalogs.Catalog, house: houses.House, kit_dir: Path,
                   which: str, design: dict, records: list[dict],
                   by_output: dict[str, dict[str, list[str]]], outputs: dict[str, str],
                   log: list[dict], scratch: Path,
                   reach_tables: dict[str, dict[str, dict]] | None = None,
                   p2_of: Callable[[str, dict[str, dict], list[dict], dict | None], list[str]]
                   | None = None, only: set[tuple[str, str]] | None = None,
                   variant_reads: Callable[[object, tuple[str, str], str], bool]
                   | None = None,
                   ) -> tuple[dict, list[str], list[str]]:
    """P4 of a kit of the scope m1: the identifiability matrix over every output.

    `mutate` for several outputs (ADR-048, decision 7). For every decision
    of the kit, every value of `options` is compiled and built, and every
    output is compared pair by pair. `by_output` is `gold.reach_by_output`
    of the gold: which outputs read what a decision sets; `outputs` maps a
    family to its output ID. A pair is claimed for an output when the output
    reads the decision and the condition of the family in `reach_tables`
    (`reaches.tables` of the catalog the design names unless given: a planted
    claim), for the pair (`probes.pair_condition`), holds on the view
    of the family; it is claimed in the kit when an output claims it.

    - unfit: a gold pair that an output claims and that no claiming output
      separates;
    - defects: a variant that fails for a reason other than a refusal of
      `REFUSALS`; a variant whose grid is not its reference (`p2_of`); an
      output that does not read the decision and changes; an output that
      reads it, whose condition says it cannot differ, and that differs.
      An output the gold build does not read reads the decision for a pair
      where the build of a value of the pair other than the kit's own reads
      an element that value sets (`variant_reads`: `gold.reads` on that
      build unless given, a test), separated or not: the kit's own value may
      set nothing (decision 3, `bds.eot.record` against none). The matrix
      names such outputs apart (`read_through_variants`); its `outputs` stay
      the gold build's readers.

    A build refused by a verification of `REFUSALS` is one outcome: it
    differs from every built output and from a refusal by another
    verification. A build the engines refuse under the bound of
    test.fisher.exact (`not_computed_by`) is not computed (decision 7 as
    amended of gen-2c): its pairs are neither separated nor unfit, and a
    decision is separated only when its gold pairs with a computed variant
    are, at least one of them; a decision an output claims that no computed
    variant separates is unfit. That refusal of the kit's own vector is a
    defect: its design is drawn again first (decision 5 and its amendment).
    `only` limits the decisions mutated (a test).
    """
    vector = scopes.as_vector(records)
    families = sorted(outputs)
    tables = reach_tables if reach_tables is not None else reaches.tables(
        probes.catalog_number(design))
    first_family = next(iter(families))
    parameters = next((line["parameters"] for line in log if line["data"] == which), None)
    if parameters is None:
        parameters = probes.Parameters.of_kit(
            design, scopes.view(vector, scopes.SLICE_OUTPUT)).as_record()
    bench = gold.Workbench(root, catalog, house, kit_dir, which, scratch, gold.M1_DATASETS)
    reads_of = variant_reads or (
        lambda shown, key, output: gold.reads(kit_dir, shown, key, output))
    by_id = {output: family for family, output in outputs.items()}
    defects: list[str] = []
    unfit: list[str] = []
    matrix = []
    builds = 0
    for record in records:
        if record.get("value") is None or (
                only is not None and (record["id"], record["unit"]) not in only):
            continue
        entry = catalog.entries[record["id"]]
        key = (record["id"], record["unit"])
        name = gold.decision_id(record, catalog)
        family = record["unit"] if scopes.is_family(record["unit"]) else first_family
        values = scopes.view(vector, family)
        # Each value with the slots that follow the other decisions (`decisions.fit_slots`:
        # the control of a total over the active arms and the column of a sort as the
        # family's columns name them, the end-of-treatment visit as a target day under
        # windows), so that a variant is one a study of this vector can state.
        fitted = []
        for choice in options(entry, design, parameters, values):
            changed_vector = {item: dict(value) for item, value in vector.items()}
            changed_vector[key] = dict(choice)
            decisions.fit_slots(design, changed_vector)
            fitted.append(changed_vector)
        choices = [changed_vector[key] for changed_vector in fitted]
        views: list[dict] = []
        built: list = []    # the build of each value, None where it was not built
        for choice, changed_vector in zip(choices, fitted, strict=True):
            changed = [{**other, "value": changed_vector.get((other["id"], other["unit"]),
                                                             other.get("value"))}
                       for other in records]
            arms = gold.arms_of(design, scopes.view(changed_vector, first_family))
            builds += 1
            built.append(None)
            try:
                shown = bench.show(changed, arms)
            except gold.GoldError as error:
                refused = refused_by(str(error))
                if refused is None:
                    defects.append(f"{record['id']}@{record['unit']} = "
                                   f"{label(choice, choices)}: cannot be built: {error}")
                    views.append({family: {"failed": str(error)} for family in families})
                else:
                    views.append({family: {"refused": refused} for family in families})
                continue
            except machine_methods.MethodError as error:
                bound = not_computed_by(error)
                if bound is None:
                    raise
                if not views:   # the first value is the kit's own
                    defects.append(f"{record['id']}@{record['unit']} = "
                                   f"{label(choice, choices)}: the engines refuse the kit's "
                                   f"own vector ({error}); its design is drawn again before "
                                   "a kit is written (ADR-048, decision 5)")
                    views.append({family: {"failed": str(error)} for family in families})
                else:
                    views.append({family: {"not_computed": bound} for family in families})
                continue
            built[-1] = shown
            shown_by = {by_id[output]: made for output, made in shown.grids.items()
                        if output in by_id}
            views.append({family: table_view(shown_by.get(family)) for family in families})
            if p2_of is not None:
                for each in families:
                    defects += [f"{record['id']}@{record['unit']} = {label(choice, choices)}: "
                                f"P2 of {each}: {problem}" for problem in p2_of(
                                    each, scopes.view(changed_vector, each), arms,
                                    shown_by.get(each))[:5]]
        read_by = sorted(by_id[output] for output in by_output.get(name, {})
                         if output in by_id)
        read_by_variant: set[str] = set()
        asked: dict[tuple[int, str], bool] = {}   # (value, family) -> read in its build
        pairs = []
        unfit_before = len(unfit)
        for first, second in combinations(range(len(choices)), 2):
            one, two = choices[first], choices[second]
            not_computed = _not_computed(views[first][families[0]], views[second][families[0]])
            per_output = {}
            for each in families:
                separated = not not_computed and views[first][each] != views[second][each]
                read = each in read_by
                # The kit's own value may set nothing an output reads (bds.eot.record none,
                # whose template sets nothing): the output reads the decision for a pair if
                # it reads an element that a value of the pair other than the kit's own
                # sets in its own build (ADR-048, decision 3), whether or not the pair
                # changes it. Each build answers once, for every pair of its value; a
                # claimed pair the twin does not separate is then unfit, and a pair that
                # changes an output that reads in neither build is a defect, below.
                if not read:
                    for index in (first, second):
                        if index and built[index] is not None and not read:
                            if (index, each) not in asked:
                                asked[(index, each)] = reads_of(built[index], key,
                                                                outputs[each])
                            read = asked[(index, each)]
                    if read:
                        read_by_variant.add(each)
                claimed = read and one != two and probes.holds(probes.pair_condition(
                    (tables.get(each) or {}).get(record["id"], {"when": reaches.ALWAYS}),
                    one["rule"], two["rule"]), scopes.view(vector, each), parameters)
                per_output[each] = {"read": read, "claimed": claimed, "separated": separated,
                                    "cells": 0 if not_computed else changed_cells(
                                        views[first][each], views[second][each])}
            pair = {"first": label(one, choices), "second": label(two, choices),
                    "gold": first == 0,
                    "separated": any(item["separated"] for item in per_output.values()),
                    "claimed": any(item["claimed"] for item in per_output.values()),
                    "refused": _refusals(views[first][families[0]],
                                         views[second][families[0]]),
                    "not_computed": not_computed,
                    "outputs": per_output}
            pairs.append(pair)
            if first != 0 or not_computed:
                continue   # a pair not computed is neither separated nor unfit
            claiming = [each for each, item in per_output.items() if item["claimed"]]
            if claiming and not any(per_output[each]["separated"] for each in claiming):
                unfit.append(f"{record['id']}@{record['unit']}: {pair['first']} and "
                             f"{pair['second']} can differ in {', '.join(claiming)} under "
                             "these decisions; the two builds on the twin give the same "
                             "outputs there")
            if pair["refused"] or any("failed" in (views[side][families[0]] or {})
                                      for side in (first, second)):
                continue   # a refusal or a failure stops every output: no change of one
            for each, item in per_output.items():
                if item["separated"] and not item["read"]:
                    defects.append(f"{record['id']}@{record['unit']}: {each} does not read "
                                   f"what the decision sets, and yet {pair['second']} "
                                   "changes it")
                elif item["separated"] and not item["claimed"]:
                    defects.append(f"{record['id']}@{record['unit']}: {each}: "
                                   f"{NOT_CLAIMED_BUT_SEPARATED} under {pair['second']}")
        readers = sorted(set(read_by) | read_by_variant)
        of_gold = [pair for pair in pairs if pair["gold"]]
        computed = [pair for pair in of_gold if not pair["not_computed"]]
        if computed and all(pair["separated"] for pair in computed):
            state, reason = "separated", ""
        elif not of_gold:
            state, reason = NO_ALTERNATIVE, ("the entry has one alternative, and its slot "
                                             "can take one value in this study")
        elif not readers:
            state, reason = "unseparated", NOT_READ
        elif not computed:
            refused_values = ", ".join(pair["second"] for pair in of_gold)
            state, reason = "unseparated", (f"{NO_COMPUTED_VARIANT}: {refused_values} not "
                                            f"computed ({', '.join(of_gold[0]['not_computed'])})")
        else:
            same = ", ".join(pair["second"] for pair in of_gold if not pair["separated"])
            notes = sorted({(tables.get(each) or {}).get(record["id"], {}).get("note", "")
                            for each in readers} - {""})
            state = "unseparated"
            reason = NO_PROBE_M1 + (f"; {'; '.join(notes)}" if notes else "") + \
                f": the same outputs under {same}"
        if len(unfit) == unfit_before and any(pair["claimed"] for pair in of_gold) and \
                not any(pair["separated"] for pair in computed):
            unfit.append(f"{record['id']}@{record['unit']}: an output claims it, and no value "
                         "the engines computed separates it on the twin ("
                         + ", ".join(f"{pair['second']} not computed: "
                                     f"{', '.join(pair['not_computed'])}"
                                     for pair in of_gold if pair["not_computed"]) + ")")
        # `outputs`: the readers of the gold build, from which the check of a written kit
        # rebuilds the reach (`kits.kept_reach`); those read only through a variant's build
        # apart, written only where there are any.
        matrix.append({"id": record["id"], "unit": record["unit"], "read": bool(readers),
                       "outputs": read_by,
                       **({"read_through_variants": sorted(read_by_variant)}
                          if read_by_variant else {}),
                       "applicable": bool(of_gold) and all(pair["claimed"] for pair in of_gold),
                       "identifiable": state, "reason": reason,
                       "gold": label(choices[0], choices), "pairs": pairs})
    summary = {
        "decisions": len(matrix),
        "read": sum(1 for item in matrix if item["read"]),
        "applicable": sum(1 for item in matrix if item["applicable"]),
        "separated": sorted(_name(item) for item in matrix
                            if item["identifiable"] == "separated"),
        "unseparated_not_read": sorted(_name(item) for item in matrix
                                       if item["identifiable"] == "unseparated"
                                       and not item["read"]),
        "unseparated_read": sorted(_name(item) for item in matrix
                                   if item["identifiable"] == "unseparated" and item["read"]),
        "no_alternative": sorted(_name(item) for item in matrix
                                 if item["identifiable"] == NO_ALTERNATIVE),
        "applicable_and_unseparated": sorted(
            _name(item) for item in matrix
            if item["applicable"] and item["identifiable"] != "separated"),
        "pairs": sum(len(item["pairs"]) for item in matrix),
        "pairs_separated": sum(1 for item in matrix for pair in item["pairs"]
                               if pair["separated"]),
        "pairs_claimed": sum(1 for item in matrix for pair in item["pairs"] if pair["claimed"]),
        "pairs_refused": sum(1 for item in matrix for pair in item["pairs"]
                             if pair["refused"]),
        # Base, 2026-12-09: the pairs separated only because a verification refused a
        # build, by verification, and the decisions so separated, counted apart.
        "refusals": _refusal_counts(matrix),
        "separated_by_refusal": sorted(
            _name(item) for item in matrix if item["identifiable"] == "separated"
            and any(pair["gold"] and pair["refused"] for pair in item["pairs"])),
        # ADR-048, decision 7 as amended of gen-2c: the pairs with a variant the engines did
        # not compute, by the method that refused it, and the decisions that have one.
        "pairs_not_computed": sum(1 for item in matrix for pair in item["pairs"]
                                  if pair["not_computed"]),
        "not_computed": _not_computed_counts(matrix),
        "decisions_not_computed": sorted(
            _name(item) for item in matrix
            if any(pair["not_computed"] for pair in item["pairs"])),
        "builds": builds, "runs_of_yamaa": bench.runs,
    }
    return {"data": which, "outputs": families, "summary": summary,
            "decisions": matrix}, defects, unfit


def _name(item: dict) -> str:
    return f"{item['id']}@{item['unit']}"


def _refusals(one: dict | None, two: dict | None) -> list[str]:
    """The verifications that refused either build of a pair (`REFUSALS`); empty when
    both were built. A pair with a refusal is separated by it alone: no output is
    compared."""
    return sorted({side["refused"] for side in (one, two)
                   if isinstance(side, dict) and "refused" in side})


def _not_computed(one: dict | None, two: dict | None) -> list[str]:
    """The methods under whose bound the engines refused either build of a pair; empty when
    both were computed (or refused by a verification, or failed)."""
    return sorted({side["not_computed"] for side in (one, two)
                   if isinstance(side, dict) and "not_computed" in side})


def _not_computed_counts(matrix: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in matrix:
        for pair in item["pairs"]:
            for name in pair["not_computed"]:
                counts[name] = counts.get(name, 0) + 1
    return dict(sorted(counts.items()))


def _refusal_counts(matrix: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in matrix:
        for pair in item["pairs"]:
            for name in pair["refused"]:
                counts[name] = counts.get(name, 0) + 1
    return dict(sorted(counts.items()))


def identifiable(matrix: dict) -> dict[tuple[str, str], str]:
    """(entry, unit) -> separated or unseparated, for the decision records of a kit.

    A decision with nothing to be changed to has no entry: the field
    `identifiable` of its record stays empty.
    """
    return {(item["id"], item["unit"]): item["identifiable"] for item in matrix["decisions"]
            if item["identifiable"] != NO_ALTERNATIVE}


def p4_coverage(matrix: dict, records: list[dict], read: set[str]) -> list[str]:
    """What a matrix of P4 left out (base, 2026-12-11): a P4 that checked no decision, a
    decision of the kit with a value that it did not mutate, a decision an output reads
    (`read`: names `id@unit`, from the reach of the gold or from the kit's matrix) that it
    did not check as read, and a summary that counts other decisions than the matrix
    holds. Empty for a matrix of every decision of the kit."""
    items = matrix.get("decisions") or []
    checked = {_name(item) for item in items}
    checked_read = {_name(item) for item in items if item.get("read")}
    wanted = {f"{record['id']}@{record['unit']}" for record in records
              if record.get("value") is not None}
    problems = []
    if not checked:
        problems.append(f"checked no decision; the kit has {len(wanted)} with a value, "
                        f"{len(read)} of them read by an output")
    missing = sorted(wanted - checked)
    if missing and checked:
        problems.append(f"checked {len(wanted & checked)} of the kit's {len(wanted)} decisions "
                        f"with a value; not checked: {_some(missing)}")
    unread = sorted(read - checked_read)
    if unread and checked:
        problems.append(f"checked {len(read & checked_read)} of the {len(read)} decisions an "
                        f"output reads as read; not: {_some(unread)}")
    counted = (matrix.get("summary") or {}).get("decisions")
    if counted != len(items):
        problems.append(f"the summary counts {counted} decisions, the matrix holds {len(items)}")
    return problems


def _some(names: list[str], most: int = 10) -> str:
    more = f" and {len(names) - most} more" if len(names) > most else ""
    return ", ".join(names[:most]) + more


def grid_of(kit_dir: Path, which: str) -> dict | None:
    """The grid of the output of the slice in a kit, as written."""
    import json

    folder = kit_dir / gold.PLACES[which][1] / gold.GRID
    paths = [path for path in sorted(folder.glob("*.json"))
             if not path.name.endswith(".shell.json")]
    if not paths:
        return None
    with open(paths[0], encoding="ascii") as handle:
        return json.load(handle)


def _placeholder(row: dict) -> bool:
    """A row of a mock shell that stands for the rows of a data-driven level: its label is
    the name of the level in angle brackets (`specfirst.machine.grid.shell`)."""
    return row["label"].startswith("<") and row["label"].endswith(">")


def _shape(row: dict) -> tuple:
    return (row.get("indent", 0), row.get("section"), [cell["column"] for cell in row["cells"]])


def _ards(row: dict) -> list[str]:
    return [ard for cell in row["cells"] for ard in cell.get("ard") or []]


def _level_of(row: dict) -> tuple[str, ...] | None:
    """The analyses of a row a data-driven level gives: every ARD row it names names a
    value (`/=`); None for any other row. Mostly one analysis; under tfl.ae.socpt.counts
    `subjects_and_events` two, the subjects and the events of the level (open-default@3,
    layout ae-soc-pt.yaml; kits 3, 6 and 9 of the seed gen-2c)."""
    ards = _ards(row)
    if not ards or not all("/=" in ard for ard in ards):
        return None
    return tuple(sorted({ard.split(":", 1)[-1].split("/", 1)[0] for ard in ards}))


def _same_rows(shell: list[dict], made: list[dict]) -> bool:
    """Whether the rows of a grid are those of its mock shell.

    A fixed row of the shell is the next row of the grid: its label, indent, section,
    columns and ARD rows. A run of placeholder rows stands for the rows of the grid up to
    the next fixed row, none or more (ADR-011: the values of a level are those that
    occur): each of the shape of one placeholder of the run, the first of the first; each
    a row a level gives (`_level_of`), and the rows of one placeholder of the same
    analyses.
    """
    at = 0
    place = 0
    while place < len(shell):
        if not _placeholder(shell[place]):
            if at >= len(made) or made[at]["label"] != shell[place]["label"] or \
                    _shape(made[at]) != _shape(shell[place]) or \
                    _ards(made[at]) != _ards(shell[place]):
                return False
            at, place = at + 1, place + 1
            continue
        run = []
        while place < len(shell) and _placeholder(shell[place]):
            run.append(shell[place])
            place += 1
        following = shell[place]["label"] if place < len(shell) else None
        shapes = [_shape(row) for row in run]
        analyses: dict[int, tuple[str, ...]] = {}
        first = True
        while at < len(made) and made[at]["label"] != following:
            shape, level = _shape(made[at]), _level_of(made[at])
            if shape not in shapes or (first and shape != shapes[0]) or level is None or \
                    analyses.setdefault(shapes.index(shape), level) != level:
                return False
            at, first = at + 1, False
    return at == len(made)


def shell_problems(kit_dir: Path, which: str) -> list[str]:
    """The mock shell shows no number, and it has the cells of its grid: the same columns,
    and the same rows, where a placeholder row of a data-driven level stands for the rows
    of its values (the table by organ class and term; `_same_rows`)."""
    import json

    folder = kit_dir / gold.PLACES[which][1] / gold.GRID
    problems = []
    for path in sorted(folder.glob("*.shell.json")):
        with open(path, encoding="ascii") as handle:
            shell = json.load(handle)
        with open(folder / path.name.replace(".shell.json", ".json"), encoding="ascii") as handle:
            made = json.load(handle)
        problems += [f"{cell['id']}: the mock shell shows a number: {cell['text']!r}"
                     for row in shell["rows"] for cell in row["cells"]
                     if any(character.isdigit() for character in cell["text"])]
        if any(_placeholder(row) for row in shell["rows"]):
            same = shell["columns"] == made["columns"] and _same_rows(shell["rows"], made["rows"])
        else:   # every row fixed: the same cells, as before m1
            same = [[cell["id"] for cell in row["cells"]] for row in shell["rows"]] == [
                [cell["id"] for cell in row["cells"]] for row in made["rows"]] and \
                display.texts(shell).keys() == display.texts(made).keys()
        if not same:
            problems.append(f"{path.name}: the mock shell has other cells than the grid")
    return problems
