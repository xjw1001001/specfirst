"""Issue #39, item 4 (ADR-032, decision 8): a reference made by a method the registry
has no option for, and its proof on the reference's own printed counts.

The table, its counts and its p-values are invented. The pilot has no
difference of this class: the class and its proof are held here and by the
planted defects.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from specfirst.machine import csr, grid, methods, registry

ROOT = Path(__file__).resolve().parents[2]
CELL = "cell:Out1/r2/c4"
COUNTS = [[3, 9, 12], [17, 11, 8]]  # better and worse, in three arms of 20
PATTERN = "X.XXXX"
OURS = methods.pattern_text(methods.chisq_p(COUNTS), PATTERN)
FISHER = methods.pattern_text(methods.fisher_exact_p(COUNTS), PATTERN)
THEIRS = "0.0200"  # what the invented report prints: no value of a method of the registry
SHOWN = (grid.Shown("p", "ard:A_Chi/M_p/G", PATTERN, "A_Chi"),)
ANALYSES = {"A_Chi": {"id": "A_Chi", "methodId": "M_Chi"}}
RAW = methods.chisq_p(COUNTS)  # our result of the cell: the analysis's test on its counts


def made_by(name: str) -> dict:
    """The event's methods: the cell's analysis made by a method of the registry (B2)."""
    return {"M_Chi": {"id": "M_Chi", "description": f"Method registry: {name}"}}


RECORDS = {"custom:test": {"id": "custom:test", "binds": ["ars:A_Chi"]}}
ENTRY = {"cell": CELL, "csr": THEIRS, "class": "method_not_in_registry",
         "decision": "custom:test",
         "proof": {"kind": "printed_counts", "method": "test.chisq", "rows": ["r2", "r3"],
                   "columns": ["c1", "c2", "c3"]}}


def seen(counts=COUNTS, theirs=COUNTS, percent: bool = True) -> dict[str, tuple[str, str]]:
    """The compared cells of the counts: ours and the report's, a count with its percent."""
    def text(count: int) -> str:
        return f"{count} ({count * 5}%)" if percent else str(count)

    return {f"cell:Out1/r{row}/c{column}": (text(mine), text(yours))
            for row, (ours_row, theirs_row) in enumerate(zip(counts, theirs, strict=True), 2)
            for column, (mine, yours) in enumerate(zip(ours_row, theirs_row, strict=True), 1)}


def judged(entry: dict = ENTRY, ours: str = OURS, theirs: str = THEIRS,
           cells: dict | None = None, shown=SHOWN, raw: object = RAW,
           method: str = "test.chisq") -> csr.Comparison:
    found = csr.Comparison("Out1", "9-2.01", differing={CELL: (ours, theirs)},
                           seen=seen() if cells is None else cells)
    csr.judge(found, [entry], {CELL: ("{p}", shown)}, {"ard:A_Chi/M_p/G": raw}, RECORDS,
              ANALYSES, made_by(method))
    return found


def printing(theirs: str) -> dict:
    """The arguments of a report that prints `theirs`, and an entry that says so."""
    return {"theirs": theirs, "entry": {**ENTRY, "csr": theirs}}


def changed(**proof) -> dict:
    return {**ENTRY, "proof": {**ENTRY["proof"], **proof}}


def test_the_invented_values_are_three_different_texts():
    assert len({OURS, FISHER, THEIRS}) == 3


def test_the_registry_method_on_the_printed_counts_gives_ours_and_not_the_reference():
    found = judged()
    assert found.problems == [] and found.classified == {CELL: "method_not_in_registry"}
    said = found.lines()
    assert "1 of them with one class and a proof that holds" in said[0]
    assert said[-1] == ("  counted apart: 1 cells of a reference made by a method the "
                        "registry has no option for (method_not_in_registry): no miss of a "
                        "reader and no difference of data")
    # A count printed alone is read too.
    assert judged(cells=seen(percent=False)).problems == []
    # No such line for the three classes of section 4.8.
    other = csr.Comparison("Out1", "9-2.01", classified={CELL: "rule_choice"})
    assert not any("counted apart" in line for line in other.lines())


@pytest.mark.parametrize(("arguments", "message"), [
    # The report's p-value is the registry's on its own counts: no difference of method.
    ({"ours": "0.9999", "theirs": OURS, "entry": {**ENTRY, "csr": OURS}},
     f"which the CSR prints as {OURS!r}: the method is in the registry"),
    ({"ours": "0.9999", "theirs": OURS, "entry": {**ENTRY, "csr": OURS}},
     f"gives {OURS!r}, the grid '0.9999': the cell is not that method on those counts"),
    # Our counts are not the printed ones: a difference of inputs.
    ({"cells": seen(counts=[[4, 9, 12], [16, 11, 8]])},
     "cell:Out1/r2/c1: the grid's count is not the CSR's ('4 (20%)' against '3 (15%)'): "
     "the inputs differ"),
    # The proof names another test than the one the cell shows (review of issue #39, F1).
    ({"entry": changed(method="test.fisher.exact")},
     "the cell's analysis A_Chi is made by test.chisq, not test.fisher.exact"),
    ({"method": "test.cmh"}, "the cell's analysis A_Chi is made by test.cmh, not test.chisq"),
    ({"method": ""}, "made by no method the registry names (B2), not test.chisq"),
    # The named cells are not the counts the analysis reads.
    ({"raw": 0.5}, "gives " + repr(RAW) + ", the cell's result 0.5: those are not the counts "
     "the analysis reads"),
    ({"raw": None}, "the cell's result None: those are not the counts the analysis reads"),
    # C1: the CSR prints our value with fewer decimals: no difference of method.
    (printing(methods.pattern_text(RAW, "X.XXX")),
     "test.chisq on the CSR's own printed counts gives " + repr(RAW) + ", which the CSR "
     "prints as " + repr(methods.pattern_text(RAW, "X.XXX"))),
    # C2: the CSR prints another test of the registry on the same counts.
    (printing(FISHER), "test.fisher.exact on the CSR's own printed counts gives "),
    (printing(methods.pattern_text(methods.fisher_exact_p(COUNTS), "X.XX")),
     "test.fisher.exact on the CSR's own printed counts gives "),
    # A bound printed by the CSR holds a value below it.
    (printing("<.9999"), "which the CSR prints as '<.9999'"),
    (printing("NE"), "the CSR's text 'NE' holds no p-value"),
    ({"entry": changed(method="test.cmh")}, "printed_counts needs 'method' (one of test.chisq"),
    ({"entry": changed(rows=["r2"])}, "two or more of each"),
    ({"entry": changed(columns=["c1", "c1"])}, "two or more of each"),
    ({"entry": changed(rows=["r2", "r9"])}, "cell:Out1/r9/c1 is no cell of the grid"),
    ({"cells": {**seen(), "cell:Out1/r3/c2": ("11 (55%)", "")}},
     "the CSR prints no count in cell:Out1/r3/c2"),
    ({"shown": SHOWN * 2}, "the cell shows 2 results"),
    # The class and its proof go together, both ways.
    ({"entry": {**ENTRY, "class": "data_difference"}},
     "printed_counts is the proof of a method_not_in_registry, and its only one"),
    ({"entry": {**ENTRY, "proof": {"kind": "other_pattern", "patterns": {"p": "X.XX"}}}},
     "printed_counts is the proof of a method_not_in_registry, and its only one"),
    ({"entry": {**ENTRY, "decision": "custom:none"}}, "no decision record custom:none"),
    ({"entry": {**ENTRY, "csr": "0.0300"}}, "the entry says the CSR prints '0.0300'"),
])
def test_a_proof_that_does_not_hold(arguments, message):
    found = judged(**arguments)
    assert found.classified == {}
    assert len(found.problems) == 1 and message in found.problems[0], found.problems


def test_a_test_whose_table_cannot_be_summed_is_no_proof(monkeypatch):
    monkeypatch.setattr(methods, "FISHER_MAX_TABLES", 10)  # the exact test refuses, at once
    found = judged(changed(method="test.fisher.exact"), method="test.fisher.exact")
    assert found.classified == {}
    assert "test.fisher.exact cannot be run on the CSR's printed counts" in found.problems[0]


def test_the_exceptions_file_holds_the_class_to_its_proof(tmp_path):
    path = tmp_path / "exceptions.yaml"

    def write(entry: dict) -> None:
        path.write_text(yaml.safe_dump({"exceptions": 0, "cells": {"Out1": [entry]}}),
                        encoding="ascii")

    write(ENTRY)
    assert csr.load_exceptions(path) == {"Out1": [ENTRY]}
    for entry in ({**ENTRY, "class": "rule_choice"},
                  {**ENTRY, "proof": {"kind": "other_build", "template": "{p}"}}):
        write(entry)
        with pytest.raises(csr.CsrError, match="printed_counts is the proof of a "
                                               "method_not_in_registry, and its only one"):
            csr.load_exceptions(path)
    write({**ENTRY, "class": "method_missing"})
    with pytest.raises(csr.CsrError, match="'class' must be one of rule_choice, "
                                           "reference_error, data_difference, "
                                           "method_not_in_registry"):
        csr.load_exceptions(path)


def test_the_proof_runs_every_value_of_every_option_the_registry_lists():
    """One run of a test is every value of every option only while the registry lists one
    value for each: a new value fails here until `_printed_counts` runs it."""
    listed = registry.load(ROOT)
    for name, options in csr.TABLE_TESTS.items():
        assert {option: tuple(record["values"])
                for option, record in listed.method(name).options.items()} == options
        assert all(len(values) == 1 for values in options.values())
