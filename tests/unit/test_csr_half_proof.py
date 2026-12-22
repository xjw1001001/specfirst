"""real-4, S-lab2 (asked by real-4d, 2026-12-16): a cell proof half_in_floating_error for
the CSR comparison (ADR-032, amendment of 2026-12-16 by real-4).

A mean of the laboratory data is a half at its pattern's decimals only up to floating
error: binary floating point holds it a hair nearer zero, so display.pattern rounds it the
other way from the CSR. It is SME-26's question again, which real-3 answered for the
results section with the proof of the same name (grid.half_problem). The proof `{kind:
half_in_floating_error}`, class rule_choice, holds when every part of the cell is shown by
display.pattern, the cell built again with each part's value rounded first to 12
significant digits (real-3's other rule, grid.other_rule_text) gives the CSR's text and
differs from ours, and every part whose text changes so passes real-3's check
(grid.half_problem) with the value so written as the reference's raw value. The values here
are invented, but for real-3's four medians, whose values test_grid.py holds already.
"""

from __future__ import annotations

import pytest
import yaml

from specfirst.machine import csr, grid, methods, results

CELL = "cell:Out1/r3/c2"
MEAN = grid.Shown("m", "ard:A_M/M_mean/G_2", "X.X", "A_M")
SD = grid.Shown("sd", "ard:A_M/M_sd/G_2", "X.XX", "A_M")
HALF = 1.2499999999999998  # 1.25 up to floating error, nearer zero; 1.25 at 12 digits
OURS = {MEAN.ard: HALF, SD.ard: 0.8124}


def entry(theirs: str, **changes) -> dict:
    return {"cell": CELL, "csr": theirs, "class": "rule_choice", "decision": "custom:d",
            "proof": {"kind": "half_in_floating_error"}, **changes}


def judged(ours: str, theirs: str, shown=(MEAN,), template: str = "{m}",
           values: dict | None = None, **changes) -> csr.Comparison:
    found = csr.Comparison("Out1", "9-6.01", differing={CELL: (ours, theirs)})
    csr.judge(found, [entry(theirs, **changes)], {CELL: (template, shown)},
              {**OURS, **(values or {})}, {"custom:d"})
    return found


def holds(found: csr.Comparison) -> bool:
    return found.problems == [] and found.classified == {CELL: "rule_choice"}


def test_a_mean_at_a_half_in_floating_error_is_classified_and_counted_apart():
    found = judged("1.2", "1.3")
    assert holds(found)
    assert found.proofs == {CELL: "half_in_floating_error"}


LINE = ("  counted apart: 1 cells at a half in floating error (half_in_floating_error): the "
        "value is ours, the CSR's text that of the value at 12 significant digits")


def test_the_check_counts_the_cells_of_this_proof_apart():
    """The check's line of an output shows a cell of this proof as such, as it shows a cell of
    as_printed (base, 2026-12-16)."""
    said = judged("1.2", "1.3").lines()
    assert said[0].endswith("1 differ, 1 of them with one class and a proof that holds")
    assert [line for line in said if "counted apart" in line] == [LINE]


def test_without_a_cell_of_this_proof_the_lines_are_those_of_before():
    plain = csr.Comparison("Out1", "9-6.01", cells=4, printed=3, equal=3,
                           differing={CELL: ("1.2", "1.3")}, classified={CELL: "rule_choice"},
                           proofs={CELL: "other_build"})
    assert plain.lines() == [
        "grid Out1 against CSR Table 9-6.01: 4 cells, 3 of them printed in the CSR; 3 equal "
        "the CSR, 1 differ, 1 of them with one class and a proof that holds",
        "  cell:Out1/r3/c2: ours '1.2', CSR '1.3' (rule_choice)"]


def test_a_negative_half_and_a_cell_of_two_parts_are_classified():
    # a negative mean: rounded away from zero at the half, as the CSR prints it
    assert holds(judged("-1.2", "-1.3", values={MEAN.ard: -HALF}))
    # the mean changes, the SD does not; the CSR's blanks carry no number
    assert holds(judged("1.2 (0.81)", "1.3  (0.81)", shown=(MEAN, SD), template="{m} ({sd})"))


@pytest.mark.parametrize(("value", "theirs", "why"), [
    # no half at all: the other rule changes nothing
    (1.24, "1.3", "with each value at 12 significant digits the cell is '1.2'"),
    # off a half by more than floating error: 1.24999999999 at 12 digits is itself
    (1.24999999999, "1.3", "with each value at 12 significant digits the cell is '1.2'"),
])
def test_a_value_that_is_no_half_in_floating_error_is_not_classified(value, theirs, why):
    found = judged("1.2", theirs, values={MEAN.ard: value})
    assert found.classified == {} and why in found.problems[0]


def test_a_csr_text_the_other_rule_does_not_give_is_not_classified():
    found = judged("1.2", "1.4")
    assert found.classified == {}
    assert "with each value at 12 significant digits the cell is '1.3'" in found.problems[0]


def test_twelve_digits_that_are_no_half_are_not_classified():
    """A part of more than 12 significant digits: rounding it to 12 changes its text without
    a half; the 12-digit rule alone would take it."""
    long = grid.Shown("m", MEAN.ard, "XXXXXXX.XXXXXX", "A_M")
    found = judged("1234567.890123", "1234567.890120", shown=(long,),
                   values={MEAN.ard: 1234567.8901234})
    assert found.classified == {}
    assert ("part 'm' written to 12 significant digits: the reference's raw value "
            "1234567.89012 is not on a half at 6 decimals" in found.problems[0])


@pytest.mark.parametrize("part", [
    grid.Shown("m", MEAN.ard, "X.X", "A_M", relative=1),
    grid.Shown("m", MEAN.ard, "X.X", "A_M", below="<0.1"),
])
def test_a_part_shown_otherwise_than_by_display_pattern_is_not_classified(part):
    found = judged("1.2", "1.3", shown=(part,))
    assert found.classified == {}
    assert "a part shown otherwise than by display.pattern: m" in found.problems[0]


def test_the_proof_holds_a_rule_choice_only_and_no_other_key():
    found = judged("1.2", "1.3", **{"class": "reference_error"})
    assert found.classified == {}
    assert "a value at a half in floating error proves a rule_choice only" in found.problems[0]
    found = judged("1.2", "1.3", proof={"kind": "half_in_floating_error", "patterns": {"m": "X"}})
    assert found.classified == {}
    assert "half_in_floating_error takes no key besides its kind" in found.problems[0]


def test_texts_that_are_equal_are_not_classified():
    """A proof explains a difference: a cell whose texts are the same has nothing to prove."""
    found = judged("1.2", "1.2", values={MEAN.ard: 1.24})
    assert found.classified == {}
    assert "the values at 12 significant digits change nothing" in found.problems[0]


@pytest.mark.parametrize(("printed", "ours", "formatted"), [
    ("0.05", 0.04999999999999716, " 0.1"),     # real-3's four medians: 36.94 - 36.89
    ("-0.05", -0.04999999999999716, "- 0.1"),
    ("0.05", 0.04999999999, " 0.1"),           # off the half by more than floating error
    ("0.05", 0.0499, " 0.1"),
])
def test_real_3s_check_and_the_cell_proof_give_the_same_verdict(printed, ours, formatted):
    """The four medians of real-3 (grid.half_problem, results section) and the cell proof
    of the CSR comparison, on a cell that shows the same value by the same pattern."""
    item = results.Embedded(printed, 1, "A", "M", frozenset(), formatted)
    real_3 = grid.half_problem(item, ours, "XX.X", "rule_choice")
    part = grid.Shown("m", MEAN.ard, "XX.X", "A_M")
    found = judged(methods.pattern_text(ours, "XX.X"), formatted, shown=(part,),
                   values={MEAN.ard: ours})
    assert holds(found) == (real_3 is None), (real_3, found.problems)


def test_the_exceptions_file_holds_the_proof_to_its_class_and_shape(tmp_path):
    def load(item: dict):
        path = tmp_path / "exceptions.yaml"
        path.write_text(yaml.safe_dump({"exceptions": 0, "cells": {"Out1": [item]}}),
                        encoding="ascii")
        return csr.load_exceptions(path)

    assert load(entry("1.3"))["Out1"][0]["proof"] == {"kind": "half_in_floating_error"}
    with pytest.raises(csr.CsrError, match="half_in_floating_error proves a rule_choice"):
        load(entry("1.3", **{"class": "reference_error"}))
    with pytest.raises(csr.CsrError, match="half_in_floating_error proves a rule_choice"):
        load(entry("1.3", proof={"kind": "half_in_floating_error", "display": "x"}))

