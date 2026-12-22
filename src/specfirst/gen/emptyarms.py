"""The tables of version 5 where a planned arm has no subjects: the check "columns without
subjects" of the gate catalog-5a (ADR-051, decision 3c; ADR-003, amendment under ADR-051;
SME-132, Recommended, pending SME review).

In a column of (N=0) a cell shows its parts that have a value ("0" for a count with its
percentage), or the layout's missing text where none has (a mean with its SD). No kit of a
gate has such a column (docs/state/std.md, part catalog-5a), so no other gate would see the
rule fail. This check makes the data: one study of the scope m1 over catalog@5, in memory,
with an arm emptied in four ways (KINDS), and per way a number of decision vectors. The
machine compiles, builds and draws the four tables of each vector; the hand calculation of
specfirst.gen.reference, written apart from the layouts, must give the same cells.

What a vector takes: every table included; both forms of the percentage and of the counts,
both layouts of the vital signs, with and without the total column, in turn (FORMS); the way
the data hold time points; the rest drawn from its seed as for a kit. Every table of every way
must have a column of (N=0) in some vector, at least half of the vectors of a way must build,
and a build may fail for two reasons only: Fisher's exact test over its bound, and a decision
that the hand calculation refuses too. A cell that differs for a reason of its own is listed in
KNOWN with its exact text: it is printed, and a problem once it is gone. The check plants its
own control: each table drawn from its layout without the key `subjects` must differ from the
hand calculation.

No kit is written: a kit names frozen versions only. The engine is Python's; the R engine
gives the same results (rule R11), and the rule is one of the display.
"""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import versions
from specfirst.gen import (
    decisions,
    display,
    gold,
    kits,
    reference,
    scopes,
    sdtm,
    study,
    verify,
)
from specfirst.gen import design as designs
from specfirst.machine import layout as layouts
from specfirst.machine.methods import MethodError

Out = Callable[[str], None]

PAIR = ("catalog@5", "open-default@5")
SEED = "catalog-5a"
ARMS = 3
DRAWN = 10  # vectors for each way of emptying an arm
NOBODY = "(N=0)"
FAMILIES = (scopes.SLICE_OUTPUT, "tfl-ae-soc-pt", "tfl-demographics", "tfl-vitals-by-visit")
# The rules a cell of two parts or a column depends on, taken in turn by the vectors: the
# first of each pair by the odd ones or by the first two of four.
FORMS = {
    "tfl.percent.format": ("one_decimal_always", "one_decimal_zero_blank"),
    "tfl.vs.layout": ("side_by_side", "stacked"),
    "tfl.ae.socpt.counts": ("subjects_and_events", "subjects"),
    "tfl.columns.total": ("all_arms", "none"),
}
BY_PAIRS = ("tfl.ae.socpt.counts", "tfl.columns.total")
# (way, vector, family, the difference) -> why the cell differs. No rule of version 5: the
# column has 74 subjects, and catalog@4 shows the same.
KNOWN = {
    ("the last arm is gone", 10, "tfl-demographics",
     "row 'Mean (SD)', column 'Low Dose': the grid '26.7734996456 ( 5.60118671363)', the "
     "reference '26.7734996455 ( 5.60118671363)'"):
        "the exact mean is 26.77349964554999827, the machine's double 26.77349964555, a half "
        "of the tenth decimal; BACKLOG pv.p2-beside-a-half",
}


@dataclass(frozen=True)
class Data:
    """One study in memory: its design, the vector its data were made for, the arms and the
    SDTM rows."""

    catalog: catalogs.Catalog
    house: houses.House
    design: dict
    vector: scopes.Vector
    arms: list[dict]
    tables: reference.Tables
    stamp: str


@contextmanager
def default_pair(pair: tuple[str, str]) -> Iterator[None]:
    """The default pair while a study of `pair` is made, as the job of `kits.generate_apart`
    sets it: the planters call the reference without a version."""
    before = (versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE)
    versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE = pair
    try:
        yield
    finally:
        versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE = before


def study_of(root: Path) -> Data:
    """The study of the check, made as the twin of a kit of the scope m1 is: the first of
    the seed whose design has ARMS arms or more, so that the ways of emptying one differ."""
    catalog = catalogs.load(catalogs.default_dir(root, PAIR[0]))
    house = houses.load(houses.default_dir(root, PAIR[1]))
    scenario = decisions.m1_scenario(0)
    for number in range(1, 21):
        seed = kits.kit_seed(SEED, number)
        design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario,
                                       scopes.M1)
        if len(designs.arms(design)) >= ARMS:
            break
    else:
        raise RuntimeError(f"no design of the seed '{SEED}' has {ARMS} arms")
    vector = kits.draw_vector(catalog, house, design, seed, "train", scenario["values"])
    people, _ = study.simulate(design, catalog, seed, "twin", vector=vector)
    return Data(catalog, house, design, vector,
                gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT)),
                sdtm.build(design, people), study.data_stamp(people))


# ---- an arm without subjects ---------------------------------------------------------------


def _subjects_of(data: Data, arms: Iterable[reference.Arm]) -> set[str]:
    names = {name for arm in arms for name in arm.names}
    return {row["USUBJID"] for row in data.tables["DM"]
            if row.get("ARM") in names or row.get("ACTARM") in names}


def _without(data: Data, arms: Iterable[reference.Arm]) -> reference.Tables:
    gone = _subjects_of(data, arms)
    return {name: [row for row in rows if row.get("USUBJID") not in gone]
            for name, rows in data.tables.items()}


def _arms(data: Data) -> list[reference.Arm]:
    return reference.arms_from(data.arms)


def _actives(data: Data) -> list[reference.Arm]:
    arms = _arms(data)
    control = min(arms, key=lambda arm: arm.dose)
    return [arm for arm in arms if arm is not control]


def _undosed(data: Data) -> reference.Tables:
    """The subjects of the last arm stay in DM, randomized, and never take a dose: the arm is
    empty in the safety set and not in the randomized one."""
    never = _subjects_of(data, _arms(data)[-1:])
    gone = dict.fromkeys(("RFXSTDTC", "RFXENDTC", "ACTARM", "ACTARMCD"))
    made = {name: list(rows) for name, rows in data.tables.items()}
    made["EX"] = [row for row in made["EX"] if row["USUBJID"] not in never]
    made["DM"] = [{**row, **{name: None for name in gone if name in row}}
                  if row["USUBJID"] in never else row for row in made["DM"]]
    return made


KINDS: dict[str, Callable[[Data], reference.Tables]] = {
    "the last arm is gone": lambda data: _without(data, _arms(data)[-1:]),
    "the first arm is gone": lambda data: _without(data, _arms(data)[:1]),
    "the control alone is left": lambda data: _without(data, _actives(data)),
    "the last arm is never dosed": _undosed,
}


# ---- the vectors ---------------------------------------------------------------------------


def vector_of(data: Data, kind: str, number: int) -> scopes.Vector:
    """Vector `number`, from 1, of a way of emptying an arm (the module's docstring)."""
    given = {}
    for key, value in data.vector.items():
        if key[0] in FORMS:
            turn = (number - 1) // 2 if key[0] in BY_PAIRS else number - 1
            given[key] = FORMS[key[0]][turn % 2]
        elif key[0] == "tfl.output.include":
            given[key] = "included"
        elif key[0] == "bds.timepoint.handling":
            given[key] = value["rule"]
    return kits.draw_vector(data.catalog, data.house, data.design, f"{SEED}/{kind}/{number}",
                            "train", given)


# ---- the check -----------------------------------------------------------------------------


def _refusal(data: Data, tables: reference.Tables, vector: scopes.Vector,
             error: Exception) -> str | None:
    """Why a vector that did not build is no problem of the tables: the engine's bound of
    Fisher's exact test, or a decision the hand calculation cannot take either."""
    if isinstance(error, MethodError) and "test.fisher.exact: more than" in str(error):
        return "Fisher's exact test over its bound"
    for family in FAMILIES:
        try:
            verify.reference_of(family, tables, scopes.view(vector, family), data.arms,
                                data.design)
        except reference.CannotCalculate:
            return "refused by the hand calculation too"
    return None


def _has_nobody(made: dict) -> bool:
    header = next(row for row in made["rows"] if row.get("section") == layouts.HEADER_SECTION)
    return any(cell["text"] == NOBODY for cell in header["cells"])


def check(root: Path, out: Out, kinds: Iterable[str] | None = None, drawn: int = DRAWN) -> bool:
    """The four tables of every vector, on the data of every way of emptying an arm."""
    problems: list[str] = []
    seen = dict.fromkeys(FAMILIES, False)   # the control: a table without the key differs
    with default_pair(PAIR):
        data = study_of(root)
        out(f"{PAIR[0]} and {PAIR[1]}: one study of the scope m1 in memory, seed '{SEED}', "
            f"{len(data.tables['DM'])} subjects in DM, planned arms: "
            + ", ".join(arm.code for arm in _arms(data)))
        scratch = Path(tempfile.mkdtemp(prefix="specfirst-emptyarms-"))
        try:
            for place, kind in enumerate(KINDS if kinds is None else kinds):
                problems += _of_kind(root, data, kind, drawn, scratch / str(place), seen, out)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
    for family, found in seen.items():
        out(f"  planted, {family} without the key 'subjects': "
            + ("found" if found else "NOT FOUND"))
        if not found:
            problems.append(f"{family}: the table without the key 'subjects' is the hand "
                            "calculation too: the check cannot see the rule")
    for problem in problems[:40]:
        out(f"  problem: {problem}")
    if len(problems) > 40:
        out(f"  ... and {len(problems) - 40} more")
    out(f"columns without subjects: {len(problems)} problems")
    return not problems


def _of_kind(root: Path, data: Data, kind: str, drawn: int, scratch: Path,
             seen: dict[str, bool], out: Out) -> list[str]:
    """The vectors of one way of emptying an arm: what is wrong with their tables."""
    problems: list[str] = []
    tables = KINDS[kind](data)
    study.write_dataset(scratch / "kit" / gold.PLACES["visible"][0], data.design, tables,
                        study.catalog_label(data.catalog), data.stamp)
    bench = gold.Workbench(root, data.catalog, data.house, scratch / "kit", "visible",
                           scratch / "work", gold.M1_DATASETS)
    built, refused, compared, differing, known = 0, [], 0, 0, 0
    nobody = dict.fromkeys(FAMILIES, 0)
    for number in range(1, drawn + 1):
        vector = vector_of(data, kind, number)
        where = f"{kind}, vector {number}"
        try:
            shown = bench.show(scopes.records_of(vector, data.catalog), data.arms)
        except Exception as error:   # any failure is a problem but the two named ones
            why = _refusal(data, tables, vector, error)
            if why is None:
                problems.append(f"{where}: the build failed: {type(error).__name__}: "
                                f"{str(error)[:200]}")
            else:
                refused.append(why)
            continue
        built += 1
        by_id = {row["id"]: row for row in shown.rows}
        missing = [family for family in FAMILIES if family not in shown.compiled.layouts]
        problems += [f"{where}, {family}: the table was not built" for family in missing]
        for family, spec in sorted(shown.compiled.layouts.items()):
            made = shown.grids[display.output_id(spec)]
            view = scopes.view(vector, family)

            def held(grid: dict, family: str = family, view: dict = view) -> list[str] | None:
                return verify.p2_output(family, tables, view, data.arms, grid, data.design)

            compared += 1
            nobody[family] += _has_nobody(made)
            found = held(made)
            for (way, vector_number, of, line), why in KNOWN.items():
                if (way, vector_number, of) != (kind, number, family):
                    continue
                if line in (found or []):
                    found.remove(line)
                    known += 1
                    out(f"  known, {where}, {family}: {line} ({why})")
                else:
                    problems.append(f"{where}, {family}: a known difference is not met: {line}")
            if found is None or found:
                differing += 1
                problems.append(f"{where}, {family}: " + (
                    "no hand calculation" if found is None
                    else f"{len(found)} differences: {found[0]}"))
            if not seen[family] and _has_nobody(made):
                plain = {key: value for key, value in spec.items() if key != "subjects"}
                event = shown.event_of(display.output_id(spec))
                seen[family] = bool(held(display.build(event, plain, by_id, shown.decimals)))
    reasons = ", ".join(f"{refused.count(why)} {why}" for why in sorted(set(refused)))
    out(f"  {kind}: {drawn} vectors, {built} built, {len(refused)} refused"
        + (f" ({reasons})" if reasons else "") + f"; {compared} tables, "
        f"{sum(nobody.values())} with a column of {NOBODY}, {differing} differ"
        + (f", {known} known cell" if known else ""))
    if 2 * built < drawn:
        problems.append(f"{kind}: {built} of {drawn} vectors built, fewer than half")
    problems += [f"{kind}, {family}: no table has a column of {NOBODY}"
                 for family, count in nobody.items() if not count]
    return problems
