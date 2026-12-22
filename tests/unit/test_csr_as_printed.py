"""A cell proof as_printed for the line of counts (ADR-032, amendment of 2026-12-13 by
real-4).

A count on the line of counts under the column labels is compared as a cell of the header,
and the CSR may print it with a typing error (a doubled opening bracket). The proof
`{kind: as_printed}`, class reference_error, holds for a cell of the line of counts only,
when the CSR's text and ours read the same numbers, marks and words in the same order
(`accepted.marks_of`: a number by its value), are the same text once the blanks and the
punctuation that carries no value are taken out, and differ. A cell so classified is
counted apart in the check's lines. The texts here are invented.
"""

from __future__ import annotations

import pytest
import yaml

from specfirst.machine import csr
from specfirst.machine.layout import HEADER_SECTION

HEADER = "cell:Out1/@header/c1"
BODY = "cell:Out1/r1/c1"
OURS = "(N=86)"
THEIRS = "((N=86)"


def entry(cell: str = HEADER, theirs: str = THEIRS, **changes) -> dict:
    return {"cell": cell, "csr": theirs, "class": "reference_error", "decision": "custom:x",
            "proof": {"kind": "as_printed"}, **changes}


def judged(ours: str = OURS, theirs: str = THEIRS, cell: str = HEADER, **changes):
    found = csr.Comparison("Out1", "9-1.01", differing={cell: (ours, theirs)},
                           header={HEADER})
    csr.judge(found, [entry(cell, theirs, **changes)], {}, {}, {"custom:x"})
    return found


@pytest.mark.parametrize(("ours", "theirs"), [
    (OURS, THEIRS),             # a doubled opening bracket
    (OURS, "(N=86))"),          # a doubled closing one
    (OURS, "[N=86]"),           # other brackets
    ("(N=86)", "(N=86.)"),      # a point after the number, which reads as the same value
])
def test_a_count_printed_with_punctuation_that_carries_no_value_is_classified(ours, theirs):
    found = judged(ours, theirs)
    assert found.problems == []
    assert found.classified == {HEADER: "reference_error"}
    assert "  counted apart: 1 cells of the line of counts as the CSR printed them " \
           "(as_printed): the count is ours, its text a typing error of the CSR" in found.lines()


@pytest.mark.parametrize(("theirs", "why"), [
    ("((N=68)", "digits differ"),
    ("((N=8 6)", "two numbers where ours has one"),
    ("((N=8.6)", "a point inside the number"),
    ("((N=86%)", "a value mark added"),
    ("((N86)", "a value mark dropped"),
    ("((N<86)", "a value mark changed"),
    ("((n=86)", "a letter changed"),
])
def test_a_count_that_reads_otherwise_is_not_classified(theirs, why):
    found = judged(OURS, theirs)
    assert found.classified == {}, why
    assert any("the proof does not hold" in problem and "as_printed" in problem
               for problem in found.problems), why


def test_the_same_numbers_in_another_order_are_not_classified():
    found = judged("(N=86/84)", "((N=84/86)")
    assert found.classified == {}
    assert any("as_printed" in problem for problem in found.problems)


def test_the_same_texts_in_a_body_cell_are_not_classified():
    found = judged(OURS, THEIRS, cell=BODY)
    assert found.classified == {}
    assert any("as_printed is the proof of a cell of the line of counts only" in problem
               for problem in found.problems)


def test_as_printed_proves_a_reference_error_only():
    found = judged(**{"class": "rule_choice"})
    assert found.classified == {}
    assert any("as_printed proves a reference_error" in problem for problem in found.problems)


def test_texts_that_do_not_differ_need_no_entry():
    found = csr.Comparison("Out1", "9-1.01", header={HEADER})
    csr.judge(found, [entry(theirs=OURS)], {}, {}, {"custom:x"})
    assert found.classified == {}
    assert found.problems == [f"{HEADER}: an exception for a cell that does not differ from "
                              "the CSR"]


def test_the_exceptions_file_holds_as_printed_to_its_class_and_shape(tmp_path):
    def load(item: dict):
        path = tmp_path / "exceptions.yaml"
        path.write_text(yaml.safe_dump({"exceptions": 0, "cells": {"Out1": [item]}}),
                        encoding="ascii")
        return csr.load_exceptions(path)

    assert load(entry())["Out1"][0]["proof"] == {"kind": "as_printed"}
    with pytest.raises(csr.CsrError, match="as_printed"):
        load(entry(**{"class": "rule_choice"}))
    with pytest.raises(csr.CsrError, match="as_printed"):
        load(entry(proof={"kind": "as_printed", "patterns": {"n": "X"}}))


def test_compare_names_the_cells_of_the_line_of_counts():
    grid = {"output_id": "Out1", "titles": ["T"], "footnotes": [],
            "columns": [{"label": "Placebo"}],
            "rows": [{"section": HEADER_SECTION, "label": "", "cells": [
                {"id": HEADER, "text": OURS}]},
                     {"section": None, "label": "Age", "cells": [{"id": BODY, "text": "1"}]}]}
    reference = {"table": "9-1.01", "titles": ["T"], "footnotes": [], "stub": "",
                 "columns": [{"label": "Placebo", "count": THEIRS}],
                 "lines": [{"label": "Age", "cells": ["1"]}]}
    found = csr.compare(grid, reference)
    assert found.header == {HEADER}
    assert found.differing == {HEADER: (OURS, THEIRS)}
