"""The checks of `specfirst gate read-1a` (ADR-005, decision 1; PLAN.md section 13.6).

Gate of the part: "The planted defects of section 9.5 that apply to the
slice are each detected and attributed to the right layer. The parser
control scores 100%." The work starts on the pilot and on hand-made
fixtures and finishes on the kits of gen-2a. Each function prints what it
counted, so the gate log is the evidence of the report (rule R8).

    hand_table   the gold decisions of HAND01 build the table worked out by
                 hand, on the visible data and on the twin
    separated    which decisions of the slice HAND01 can show, by mutation
    control      the parser control scores 100% on HAND01, in both stages;
                 and it does not when a statement of the document is changed
    defects      the planted defects on HAND01
    pilot        the report on CDISCPILOT01 runs on the pinned files
                 (report only: its scores decide nothing)
    kits         the kits of the gate of gen-2a, written again from its seed:
                 the gold of each kit built again, the control, the planted
                 defects and the sweep of its matrix (specfirst.score.kit)

The checks of `specfirst gate read-1b` (issue #38) and of `specfirst gate
read-1c` (issue #50), both docs/decisions/ADR-033.md:

    identity     the pilot kit says which output each of its outputs is; a
                 cut takes every component of a table or none (planted: the
                 first component alone); the kit states the features of its
                 design, each one the catalog names (planted: one left out)
    planning     the planned outputs against those of gold, by variant ID,
                 both ways: on HAND01 (planted: the output left out), and on
                 the example of the issue (planted: pairing by family)
    part_defects the three defects of the parts planted on HAND01, each in
                 its part and in no other; and the reworded label scored by
                 the first pass of the row pairing alone, as wrong cells

A kit is never in the repository (docs/state/gen.md). The check `kits`
writes the ten kits of the development seed of the gate gen-2a into a
folder under the system's temporary folder, each by a process of its own,
four at a time, and removes them when it is done. A kit is a pure function
of the generator, the catalog, the house standard and the seed (property
P1, which the gate gen-2a holds), so these are the kits of that gate.
"""

from __future__ import annotations

import dataclasses
import shutil
import tempfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from specfirst.compile.standard_form import StandardFormError
from specfirst.gen import gate2
from specfirst.gen import kits as genkits
from specfirst.machine.canonical import sha256_file
from specfirst.score import build, defects, hand, pilot, report, scorer
from specfirst.score import kit as kits_scored
from specfirst.score.candidate import Machine
from specfirst.score.reading import Documents

Out = Callable[[str], None]
_MACHINES: dict[str, Machine] = {}


def machine_of(root: Path) -> Machine:
    """One machine per checkout and process: a build made by one check is not made
    again by the next."""
    if str(root) not in _MACHINES:
        _MACHINES[str(root)] = Machine(root)
    return _MACHINES[str(root)]


def hand_table(root: Path, out: Out) -> bool:
    machine = machine_of(root)
    case = hand.case(machine.catalog, machine.house)
    problems = 0
    for which in case.data:
        _, gold = scorer.staged(machine, case, which)
        table = build.table_of(gold.grids[hand.OUTPUT])
        ours = {(row[1], column[0]): cell["text"] for (row, column), cell in table.cells.items()}
        wanted = hand.expected_cells(which)
        out(f"HAND01, {which}: {len(hand.SUBJECTS[which])} subjects, "
            f"{len(hand.EVENTS[which])} adverse events; columns "
            + " | ".join(column[0] for column in table.columns))
        for row in table.rows:
            out(f"  {row[1] or '(column header)':60s} "
                + " | ".join(table.cells[(row, column)]["text"] for column in table.columns))
        differing = sorted(key for key in set(ours) | set(wanted)
                           if ours.get(key) != wanted.get(key))
        for key in differing:
            out(f"  problem: {key[0]} / {key[1]}: built {ours.get(key)!r}, by hand "
                f"{wanted.get(key)!r}")
        problems += len(differing)
        out(f"HAND01, {which}: {len(wanted) - len(differing)} of {len(wanted)} cells are the "
            "cells worked out by hand")
    return problems == 0


def separated(root: Path, out: Out) -> bool:
    """Which decisions HAND01 can show at all: every other value of every decision of
    the slice, alone on gold. The gold records must mark exactly the others as
    `unseparated`."""
    import json

    machine = machine_of(root)
    case = hand.case(machine.catalog, machine.house)
    found = scorer.separation(machine, case)
    silent = []
    out("decision: other value -> cells or axes changed on the visible data / on the twin")
    for key, values in found.items():
        where = [name for name in case.data if any(changed[name] for _, changed in values)]
        if not where:
            silent.append(key[0])
        state = "separated on " + " and ".join(where) if where else "UNSEPARATED"
        out(f"  {key[0]} ({state}): " + "; ".join(
            f"{json.dumps(value, sort_keys=True)} -> {changed['visible']}/{changed['twin']}"
            for value, changed in values))
    marked = [r["id"] for r in case.gold if r.get("identifiable") == "unseparated"]
    out(f"HAND01 separates {len(found) - len(silent)} of {len(found)} decisions of the slice "
        f"on one of its two datasets; unseparated on both: {', '.join(silent)}")
    same = marked == silent
    out(f"the gold records mark the same {len(marked)} as unseparated: "
        + ("yes" if same else "NO: " + ", ".join(marked)))
    return same


# The planted change of the document: the list of related causality values loses
# POSSIBLE (the study's plan states ae.related.values; open-default@2 has no default).
LISTED, PLANTED = '"POSSIBLE", "PROBABLE"', '"PROBABLE"'


def _changed_document(machine: Machine, case: scorer.Case) -> tuple[str, scorer.Result | str]:
    """The control on a document in which one statement says something else: the
    document of the case is changed, and `scorer.control` reads it as it reads any."""
    text = case.documents.texts[case.standard_form]
    line = next(line for line in text.splitlines() if LISTED in line)
    changed = dataclasses.replace(case, documents=Documents(
        {**case.documents.texts, case.standard_form: text.replace(
            line, line.replace(LISTED, PLANTED))}))
    try:
        return line, scorer.control(machine, changed)
    except StandardFormError as error:
        return line, f"the parser refuses the document: {error}"


def control(root: Path, out: Out) -> bool:
    machine = machine_of(root)
    passed = True
    for stage in scorer.STAGES:
        case = hand.case(machine.catalog, machine.house, stage)
        result = scorer.control(machine, case)
        out(f"parser control on HAND01, stage {stage}: {len(result.reading.decisions)} "
            "decisions; " + "; ".join(
                f"{name} {right} of {scored}" for name in ("value", "status", "quote", "span")
                for right, scored in [result.reading.total(name)]))
        for name, score in result.builds.items():
            cells = score.denominators()
            out(f"  {name}: produced {score.produced} of {score.in_gold}; cells correct "
                f"{score.correct} of {cells['shared_rows']}, {cells['produced']} and "
                f"{cells['all']} (its three denominators); strict {score.strict} of "
                f"{score.in_gold}; lenient {score.lenient} of {score.in_gold}")
        if not result.perfect:
            for line in report.lines(result):
                out("  " + line)
        out(f"parser control on HAND01, stage {stage}: "
            f"{'100%' if result.perfect else 'NOT 100%'}")
        passed &= result.perfect
    # Rule R5: the control must fail on a document that states something else.
    case = hand.case(machine.catalog, machine.house)
    line, found = _changed_document(machine, case)
    out(f"planted in the document: '{line}' with {PLANTED} in place of {LISTED}")
    if isinstance(found, str):
        out(f"  {found}")
        seen = True
    else:
        wrong = [item.key[0] for item in found.reading.wrong()]
        seen = not found.perfect and wrong == ["ae.related.values"]
        out(f"  the control is {'not ' if not found.perfect else ''}100%: wrong by value: "
            f"{', '.join(wrong) or 'none'}; twin: "
            f"{len(found.builds['twin'].wrong())} cells wrong")
    out(f"the control fails on the changed document: {'yes' if seen else 'NO'}")
    return passed and seen


def planted_defects(root: Path, out: Out) -> bool:
    """Every defect that applies to the slice is planted on HAND01, detected and
    attributed: the study was made so that each of them shows."""
    machine = machine_of(root)
    _, outcomes = defects.suite(machine, hand.case(machine.catalog, machine.house), out)
    applies = [outcome for outcome in outcomes if outcome.defect.layer is not None]
    passed = bool(applies) and all(outcome.state == "passed" for outcome in applies)
    out(f"every defect that applies is planted on HAND01, detected and attributed: "
        f"{'yes' if passed else 'NO'}")
    return passed


# The two components of the pilot's vital signs table (kits/cdiscpilot01/kit.yaml).
COMPONENTS = ("Out14-3-3-1a", "Out14-3-3-1b")


def identity(root: Path, out: Out) -> bool:
    """Issue #38: which output each output of the pilot kit is, the cut, the features."""
    from specfirst import kit as realkits
    from specfirst import outputid

    machine = machine_of(root)
    kit = realkits.load_kit(root, pilot.KIT)
    variants = kit.variants()
    for name, variant in variants.items():
        out(f"  {name} = {variant.id}")
    tables = outputid.tables(variants)
    families = {unit for unit, record in machine.catalog.units.items()
                if record.kind == "table_family"}
    unknown = sorted({one.family for one in variants.values()} - families
                     - {one.family for one in variants.values()
                        if one.family.startswith("custom:")})
    named = (len(variants) == len(kit.displays()) and not unknown
             and not outputid.identity_problems(variants))
    out(f"kit {kit.id}: {len(variants)} of {len(kit.displays())} outputs say which output "
        f"they are, in {len(tables)} tables; no two are one output, and every family is a "
        f"table family of {machine.catalog.name}@{machine.catalog.version} or custom: "
        f"{'yes' if named else 'NO'}" + (f" (unknown: {', '.join(unknown)})" if unknown else ""))
    said: list[str] = []
    whole = realkits.run_cut(root, kit.id, list(COMPONENTS), said.append) == 0
    partial = realkits.run_cut(root, kit.id, [COMPONENTS[0]], said.append) == 1
    task = realkits.run_cut(root, kit.id, [pilot.OUTPUT], said.append) == 0
    for line in said:
        out("  " + line)
    out(f"a cut takes the two components of the vital signs table together: "
        f"{'yes' if whole else 'NO'}; planted, a cut that takes the first alone is refused: "
        f"{'yes' if partial else 'NO'}; the task of the pilot, {pilot.OUTPUT}, is a cut: "
        f"{'yes' if task else 'NO'}")
    try:
        stated = pilot.features(root)
    except pilot.PilotError as error:
        out(f"kit {kit.id}: {error}")
        return False
    problems = pilot.feature_problems(machine.catalog, stated)
    one = sorted(stated)[0]
    planted = pilot.feature_problems(machine.catalog,
                                     {name: value for name, value in stated.items()
                                      if name != one})
    for problem in problems:
        out(f"  problem: {problem}")
    out(f"kit {kit.id} states {len(stated)} features of its design, every design feature of "
        f"the catalog and no other: {'yes' if not problems else 'NO'}; planted, a kit that "
        f"leaves out {one}: {'refused (' + planted[0] + ')' if planted else 'NOT refused'}")
    return named and whole and partial and task and not problems and bool(planted)


def planning(root: Path, out: Out) -> bool:
    """Issue #38: the planned outputs against those of gold, by variant ID, both ways."""
    from specfirst import outputid

    machine = machine_of(root)
    case = hand.case(machine.catalog, machine.house)
    records, documents = scorer.control_records(machine, case)
    control = scorer.run(machine, case, records, arm="C", documents=documents)
    held = True
    for name, score in control.builds.items():
        plan = score.planning
        for line in (plan.lines() if plan else ["planned outputs: not read"]):
            out(f"  HAND01, the control, {name}: {line}")
        held &= plan is not None and plan.perfect and len(plan.gold) == 1
    key = (pilot.INCLUDE, defects.TABLE_UNIT)
    left_out = scorer.run(machine, case, defects.with_value(records, key,
                                                            {"rule": "not_included"}),
                          arm="planted", documents=documents)
    seen = True
    for name, score in left_out.builds.items():
        plan = score.planning
        for line in (plan.lines() if plan else ["planned outputs: not read"]):
            out(f"  HAND01, planted, {key[0]} = not_included, {name}: {line}")
        out(f"  HAND01, planted, {name}: produced {score.produced} of {score.in_gold}")
        seen &= (plan is not None and not plan.matched and not plan.extra
                 and plan.missing_by_axis() == {outputid.FAMILY_AXIS: [defects.TABLE_UNIT]}
                 and score.produced == 0)
    out(f"HAND01: the control plans the one output of gold: {'yes' if held else 'NO'}; "
        f"planted, a reading that leaves the output out is missing it, by its family: "
        f"{'yes' if seen else 'NO'}")
    # The example of the issue: the plan has the overview and the two tables by organ
    # class at the primary analysis, and the overview once more at the final one: four
    # outputs. The candidate plans all three at both cuts: six.
    overview = outputid.variant("tfl-ae-summary")
    by_class = outputid.variant("tfl-ae-soc-pt")
    serious = outputid.variant("tfl-ae-soc-pt", {"subset": "serious"})

    def final(one: outputid.Variant) -> outputid.Variant:
        return outputid.variant(one.family, {**dict(one.key), "cut": "final"})

    gold = [overview, by_class, serious, final(overview)]
    found = outputid.plan(gold, [*gold, final(by_class), final(serious)])
    for line in found.lines():
        out(f"  the example of the issue: {line}")
    example = ((len(found.matched), len(found.gold), len(found.planned)) == (4, 4, 6)
               and found.extra_by_axis() == {"cut": sorted([final(by_class).id,
                                                            final(serious).id])})
    # Planted: the candidate plans one of the two tables by organ class. By family both
    # sides have the family; by variant ID the serious one is missing on its axis.
    under = outputid.plan(gold, [overview, by_class, final(overview)])
    by_family = {one.family for one in under.gold} == {one.family for one in under.planned}
    for line in under.lines():
        out(f"  planted, one variant of a family not planned: {line}")
    paired = by_family and under.missing_by_axis() == {"subset": [serious.id]}
    out(f"the example of the issue scores recall 4 of 4 and precision 4 of 6, the two extra "
        f"on the axis cut: {'yes' if example else 'NO'}; planted, a variant that pairing by "
        f"family would not miss is missing on the axis subset: {'yes' if paired else 'NO'}")
    return held and seen and example and paired


def part_defects(root: Path, out: Out) -> bool:
    """Issue #50: the three defects of the parts on HAND01, each in its part alone; the
    reworded label held against the first pass of the row pairing alone (rule R5)."""
    machine = machine_of(root)
    case = hand.case(machine.catalog, machine.house)
    passed, outcomes = defects.part_suite(machine, case, out)
    label = next((outcome for outcome in outcomes if outcome.defect.part == "row_labels"
                  and outcome.planted is not None), None)
    before = defects.first_pass_alone(machine, case, label.planted) if label else {}
    for name, (wrong, lacking, more) in before.items():
        out(f"  {label.defect.id} by the first pass alone, {name}: {wrong} gold cells wrong, "
            f"{lacking} rows of gold not shown, {more} rows more than gold has")
    planted = bool(before) and all(wrong > 0 and (lacking, more) == (1, 1)
                                   for wrong, lacking, more in before.values())
    out(f"every defect of the parts is planted on HAND01 and shows in its part and in no "
        f"other: {'yes' if passed else 'NO'}; without the second pass the reworded label "
        f"reads as a row that is missing, a row more and wrong cells: "
        f"{'yes' if planted else 'NO'}")
    return passed and planted


def arms(root: Path, out: Out) -> bool:
    """Arm S on HAND01, in both stages: printed, and held against what the study is
    built to show."""
    machine = machine_of(root)
    chain = scorer.standard_alone(machine, hand.case(machine.catalog, machine.house))
    table = scorer.standard_alone(machine, hand.case(machine.catalog, machine.house, "T"))
    for result in (chain, table):
        for line in report.lines(result):
            out(line)
    # The study states two decisions of the slice (open-default@2). One, ae.related.values,
    # has no default: the chain is built without what it binds, and the six cells of the
    # rows of related and of serious related events in the treatment columns wait for it
    # (ADR-014). The other, tfl.columns.total, takes its default, no total column: on both
    # datasets the seven cells of the total column are wrong and owned by it, the two of
    # the rows that wait together with ae.related.values; the other 15 cells are right.
    # At stage T the table decisions are the defaults but the total column: its seven
    # cells are owned by tfl.columns.total alone.
    related, total = ("ae.related.values", "mod-ae-emergence"), ("tfl.columns.total",
                                                                 "tfl-ae-summary")
    built = all(score.valid and score.produced == score.in_gold == 1
                for score in chain.builds.values())
    waits = chain.pending == {related: {name: 6 for name in chain.builds}}

    def by_total(result: scorer.Result, alone: bool) -> bool:
        return all(len(owners) == 7 and all(
            owner.column[0] == "Total" and total in owner.decisions and owner.confirmed
            and (owner.decisions == (total,) or not alone) for owner in owners)
            for owners in result.owners.values())

    right = all(score.correct == 15 for score in chain.builds.values())
    owned = by_total(chain, alone=False)
    out(f"arm S, chain: the output is built on both datasets: {'yes' if built else 'NO'}; the "
        f"6 cells of the rows of related events wait for ae.related.values on each, and no "
        f"other cell waits: {'yes' if waits else 'NO'}; the 7 cells of the total column are "
        f"owned by tfl.columns.total: {'yes' if owned else 'NO'}; the other 15 cells are "
        f"right: {'yes' if right else 'NO'}")
    wrong = [item.key for item in table.reading.wrong()]
    alone = wrong == [total] and by_total(table, alone=True) and all(
        score.correct == 21 for score in table.builds.values())
    out(f"arm S, stage T: tfl.columns.total is the one wrong decision and owns the 7 cells of "
        f"the total column alone: {'yes' if alone else 'NO'}")
    return built and waits and right and owned and alone


def pilot_report(root: Path, out: Out) -> bool:
    try:
        found = pilot.run(machine_of(root))
    except pilot.PilotError as error:
        out(f"pilot: {error}")
        return False
    for line in pilot.lines(found):
        out(line)
    out("pilot: report only; its scores decide nothing in this gate")
    return True


def write_kits(root: Path, folder: Path, out: Out, seed: str = gate2.SEED,
               count: int = gate2.COUNT) -> bool:
    """Write the kits 1 to `count` of the set of a seed into `folder`, as the gate of
    gen-2a writes its first builds: each by a process of its own, four at a time."""
    def run(number: int) -> str:
        try:
            genkits.generate_apart(root, genkits.kit_seed(seed, number),
                                   folder / f"kit-{number:03d}", genkits.split_of(number),
                                   number=number, hash_seed="1", zone=None)
        except genkits.KitError as error:
            return str(error)
        return ""

    numbers = range(1, count + 1)
    with ThreadPoolExecutor(max_workers=gate2.MAX_WORKERS) as pool:
        failed = list(pool.map(run, numbers))
    for number, problem in zip(numbers, failed, strict=True):
        path = folder / f"kit-{number:03d}"
        if problem:
            out(f"kit {number}: cannot be written: {problem}")
            continue
        manifest = genkits.read_manifest(path)
        out(f"kit {number} of the set of the seed '{seed}': {manifest['id']}, "
            f"{manifest['split']}, generator {manifest['generator']}, {len(manifest['files'])} "
            f"files, kit.yaml {sha256_file(path / genkits.MANIFEST)[:16]}")
    return not any(failed)


def kits(root: Path, out: Out) -> bool:
    folder = Path(tempfile.mkdtemp(prefix="specfirst-read1a-"))
    try:
        if not write_kits(root, folder, out):
            return False
        return kits_scored.score_set(root, folder, out)
    finally:
        shutil.rmtree(folder, ignore_errors=True)
