"""The check "columns without subjects" of the gate catalog-5a (specfirst.gen.emptyarms): the
four tables of version 5 on data in which a planned arm has no subjects, the machine's grid
against the hand calculation (ADR-051, decision 3c; ADR-003, amendment under ADR-051; SME-132).

The gate runs it on every way of emptying an arm and ten vectors each; here one way and two
vectors, and the planted defects (rule R5): the machine without the rule; the reference of
version 4; data in which no arm is empty; a build that fails for another reason than the two
the check counts as refused; a check that builds too little; a known difference that is
gone, and one beside it that is not known.
"""

from __future__ import annotations

import math
from fractions import Fraction

import pytest

from specfirst.compile import versions
from specfirst.gen import emptyarms, gold, probes, reference, verify
from specfirst.machine import grid
from specfirst.machine.methods import MethodError, round_half_away

LAST = "the last arm is gone"
UNDOSED = "the last arm is never dosed"


def run(root, kinds=(LAST,), drawn=2) -> tuple[bool, list[str]]:
    lines: list[str] = []
    return emptyarms.check(root, lines.append, kinds=kinds, drawn=drawn), lines


@pytest.fixture(scope="module")
def data(root):
    with emptyarms.default_pair(emptyarms.PAIR):
        return emptyarms.study_of(root)


@pytest.fixture
def made(monkeypatch, data):
    """The study of the check, made once for the tests below."""
    monkeypatch.setattr(emptyarms, "study_of", lambda root: data)


def test_the_tables_of_an_arm_without_subjects_are_the_hand_calculation(root):
    passed, lines = run(root)
    assert passed, lines
    # Seven of eight: vector 2 pools the active arms of the adverse event summary and puts a
    # subject under the treatment taken, and one subject of another arm took the last arm's.
    assert "  the last arm is gone: 2 vectors, 2 built, 0 refused; 8 tables, 7 with a column " \
           "of (N=0), 0 differ" in lines
    assert lines[-1] == "columns without subjects: 0 problems"
    # The control in the check itself: without the key each table differs somewhere.
    assert [line for line in lines if line.startswith("  planted, ")] == [
        f"  planted, {family} without the key 'subjects': found" for family in emptyarms.FAMILIES]


def test_the_check_leaves_the_default_pair_as_it_was(root, monkeypatch):
    before = (versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE)
    seen = []

    def stop(root):
        seen.append((versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE))
        raise RuntimeError("stop")

    monkeypatch.setattr(emptyarms, "study_of", stop)
    with pytest.raises(RuntimeError, match="stop"):
        run(root)
    assert seen == [emptyarms.PAIR]
    assert (versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE) == before


@pytest.mark.parametrize("kind", list(emptyarms.KINDS))
def test_each_way_of_emptying_an_arm(data, kind):
    """What is taken out, and that nothing else is: an arm whose subjects are gone, or one
    whose subjects stay in DM and never take a dose."""
    arms = reference.arms_from(data.arms)
    assert len(arms) >= 3 and len({arm.code for arm in arms}) == len(arms)
    control = min(arms, key=lambda arm: arm.dose)
    emptied = {LAST: [arms[-1]], "the first arm is gone": [arms[0]], UNDOSED: [arms[-1]],
               "the control alone is left": [arm for arm in arms if arm is not control]}[kind]
    names = {name for arm in emptied for name in arm.names}
    of_arm = {row["USUBJID"] for row in data.tables["DM"]
              if row["ARM"] in names or row["ACTARM"] in names}
    assert of_arm
    made = emptyarms.KINDS[kind](data)
    assert set(made) == set(data.tables)
    kept = {name: [row for row in rows if row.get("USUBJID") not in of_arm]
            for name, rows in data.tables.items()}
    if kind != UNDOSED:
        assert made == kept
        return
    assert {row["USUBJID"] for row in made["DM"]} == {row["USUBJID"]
                                                     for row in data.tables["DM"]}
    assert made["EX"] == kept["EX"] and len(made["EX"]) < len(data.tables["EX"])
    assert not any(row["ACTARM"] or row["RFXSTDTC"] for row in made["DM"]
                   if row["USUBJID"] in of_arm)


def test_the_vectors_take_every_form_of_a_cell(root, data):
    """By construction, not by the draw: both forms of the percentage and of the counts, both
    layouts of the vital signs, with and without the total column, every table included."""
    drawn = [emptyarms.vector_of(data, LAST, number) for number in range(1, 5)]
    assert len({repr(sorted(vector.items(), key=repr)) for vector in drawn}) == 4
    for entry_id, rules in emptyarms.FORMS.items():
        families = [key for key in drawn[0] if key[0] == entry_id]
        assert families, entry_id
        for key in families:
            assert {vector[key]["rule"] for vector in drawn} == set(rules), key
    assert all(vector[("tfl.output.include", family)]["rule"] == "included"
               for vector in drawn for family in emptyarms.FAMILIES
               if ("tfl.output.include", family) in vector)


# ---- planted defects ----------------------------------------------------------------------


def problems_of(lines: list[str]) -> list[str]:
    return [line for line in lines if line.startswith("  problem: ")]


def test_a_machine_without_the_rule_fails_the_check(root, made, monkeypatch):
    monkeypatch.setattr(grid, "_of_no_subjects", lambda row, cell, rows, missing: cell)
    passed, lines = run(root)
    assert not passed
    for family in ("tfl-demographics", "tfl-vitals-by-visit"):
        assert any(f"{LAST}, vector 1, {family}: " in line for line in problems_of(lines)), lines


def test_a_reference_of_version_4_fails_the_check(root, made, monkeypatch):
    monkeypatch.setattr(verify.probes, "catalog_number", lambda design: 4)
    passed, lines = run(root)
    assert not passed and any("tfl-demographics: " in line for line in problems_of(lines))


def test_data_without_an_empty_arm_fails_the_check(root, made, monkeypatch):
    monkeypatch.setitem(emptyarms.KINDS, LAST, lambda data: data.tables)
    passed, lines = run(root)
    assert not passed
    assert [line for line in problems_of(lines) if "no table has a column of (N=0)" in line] == [
        f"  problem: {LAST}, {family}: no table has a column of (N=0)"
        for family in emptyarms.FAMILIES]


def test_a_known_difference_is_named_and_no_other_passes_with_it(root, made, monkeypatch):
    """A cell of KNOWN counts for its exact text alone: planted, a machine without the rule,
    with one of its differences listed."""
    monkeypatch.setattr(grid, "_of_no_subjects", lambda row, cell, rows, missing: cell)
    _, lines = run(root, drawn=1)
    family = "tfl-demographics"
    before = next(line for line in problems_of(lines) if f"vector 1, {family}: " in line)
    count, first = before.split(f"{family}: ")[1].split(" differences: ")
    monkeypatch.setitem(emptyarms.KNOWN, (LAST, 1, family, first), "planted")
    passed, lines = run(root, drawn=1)
    assert not passed
    assert f"  known, {LAST}, vector 1, {family}: {first} (planted)" in lines
    after = next(line for line in problems_of(lines) if f"vector 1, {family}: " in line)
    assert after.split(f"{family}: ")[1].split(" differences: ")[0] == str(int(count) - 1)


def test_a_known_difference_that_is_gone_is_a_problem(root, made, monkeypatch):
    monkeypatch.setitem(emptyarms.KNOWN, (LAST, 1, "tfl-demographics", "row 'x'"), "planted")
    passed, lines = run(root, drawn=1)
    assert not passed
    assert problems_of(lines) == [
        f"  problem: {LAST}, vector 1, tfl-demographics: a known difference is not met: row 'x'"]


def test_what_is_known_is_one_double_beside_a_half():
    """The reason of the one entry, in exact arithmetic: the machine's mean is the double next
    to the exact one, and between the two lies a half of the tenth decimal."""
    (key,) = emptyarms.KNOWN
    assert key[:3] == (LAST, 10, "tfl-demographics")
    exact, half = Fraction("26.77349964554999826579"), Fraction("26.77349964555")
    machine = 26.77349964555
    assert exact < half and math.nextafter(machine, 0) == float(exact)
    assert reference.rounded(exact, 10, "half_away_from_zero") == "26.7734996455"
    assert round_half_away(machine, 10) == "26.7734996456"
    assert "'26.7734996456 (" in key[3] and "'26.7734996455 (" in key[3]


class Failing(gold.Workbench):
    error: Exception = RuntimeError("planted")

    def show(self, records, arms):
        raise self.error


def test_a_build_that_fails_is_a_problem(root, made, monkeypatch):
    monkeypatch.setattr(gold, "Workbench", Failing)
    passed, lines = run(root)
    assert not passed
    assert f"  problem: {LAST}, vector 1: the build failed: RuntimeError: planted" in lines


def test_a_refusal_of_the_engine_is_counted_and_not_enough_builds_are_a_problem(
        root, made, monkeypatch):
    """Fisher's exact test over its bound is the engine's own limit, no difference; but a
    check that builds less than half of its vectors shows nothing."""
    monkeypatch.setattr(Failing, "error", MethodError(
        "test.fisher.exact: more than 10000000 tables to sum; the method does not approximate"))
    monkeypatch.setattr(gold, "Workbench", Failing)
    passed, lines = run(root)
    assert not passed
    assert any("2 vectors, 0 built, 2 refused" in line for line in lines)
    assert f"  problem: {LAST}: 0 of 2 vectors built, fewer than half" in lines


def test_the_design_names_version_5(data):
    assert probes.catalog_number(data.design) == 5
