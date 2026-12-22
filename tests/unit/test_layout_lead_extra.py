"""real-5 (ADR-003, amendment of real-5): the cell of an extra column on the lead row of a
group_rows block under columns.within (`lead.extra`), on the toy event of
tests/unit/test_layout_within_extra.py, first shown to work and then to refuse a planted
defect (rule R5).

CSR Tables 14-6.05 and 14-6.06 print one p-value per parameter, on the row "n" above the
rows of the categories. The analysis of the cell compares the column grouping, is split by
the row groupings above the last and by nothing else, and compares at most one grouping more.

The exact test of arm by age group over both sexes (worked out by hand): arm A has 2 under
65 and 1 of 65 or more, arm B 1 and 2 (arm C, without subjects, left out): p = 1.
"""

from __future__ import annotations

import pytest
import toy_results as toy
from test_layout_within_extra import (
    MEN,
    WOMEN,
    body,
    item_cell,
    p_cell,
    reference_of,
    rows_layout,
)
from test_layout_within_extra import event_data as within_event

from specfirst.machine import ars, csr, grid, layout

OVERALL = "1.000"


def event_data() -> dict:
    data = within_event(planted=True)
    saf = {"analysisSetId": "SAF"}
    data["analyses"] += [
        toy.analysis("A_P_IN_ALL", "M_FISHER", "ADSL", "USUBJID",
                     [("ARM", False), ("AGEG", False), ("ALL", True)], **saf),
        *(toy.analysis(f"{name}3", "M_N", "ADSL", "USUBJID", [("ARM", True), ("ALL", True)],
                       **saf, dataSubsetId=subset) for name, subset in (("A_LO", "LO"),
                                                                       ("A_HI", "HI")))]
    return data


# The analyses the engine runs: the event without the planted ones, but for A_P_ALL.
NOT_RUN = ("A_P_BY_ARM", "A_P_SEX", "A_P_TWO")


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    data = event_data()
    data["analyses"] = [item for item in data["analyses"] if item["id"] not in NOT_RUN]
    return toy.run(root, data)


def lead_layout(two: bool = False, extra: object = None) -> dict:
    """rows_layout with a lead row whose extra cell is `extra`, and no p-value in the rows."""
    names = ("A_LO3", "A_HI3") if two else ("A_N_LO", "A_N_HI")
    lead = {"label": "n", "cells": {"lo": item_cell(names[0]), "hi": item_cell(names[1])}}
    if extra is not None:
        lead["extra"] = extra
    return rows_layout(two=two, lead=lead, extra=None)


def test_the_lead_row_shows_the_cell_of_an_extra_column(event, rows, root):
    parsed = layout.parse(lead_layout(extra=p_cell("A_P_ALL")))
    assert layout.problems(parsed, event) == []
    built = grid.build(event, parsed, rows)
    assert body(built) == [("n", ["2", "1", "1", "2", "0", "0", OVERALL]),
                           ("Sex_F", [*WOMEN[:6], ""]), ("Sex_M", [*MEN[:6], ""])]
    lead = next(row for row in built["rows"] if row["label"] == "n")
    assert lead["cells"][-1]["ard"] == [grid.ard_id(event, event.analyses["A_P_ALL"],
                                                    "M_FISHER_p", {})]
    assert grid.grid_problems(built, root) == []


def test_under_two_row_groupings_it_is_split_by_the_first(event, rows):
    parsed = layout.parse(lead_layout(two=True, extra=p_cell("A_P_IN_ALL")))
    assert layout.problems(parsed, event) == []
    built = grid.build(event, parsed, rows)
    assert [(label, texts[-1]) for label, texts in body(built)] == [
        ("All", ""), ("n", OVERALL), ("Sex_F", ""), ("Sex_M", "")]
    lead = next(row for row in built["rows"] if row["label"] == "n")
    assert lead["cells"][-1]["ard"] == [grid.ard_id(
        event, event.analyses["A_P_IN_ALL"], "M_FISHER_p", {"ALL": ("id", "All_Y")})]


def test_the_rows_and_the_lead_row_may_both_have_one(event, rows):
    data = lead_layout(extra=p_cell("A_P_ALL"))
    data["rows"][1]["extra"] = p_cell("A_P")
    built = grid.build(event, layout.parse(data), rows)
    assert [texts[-1] for _, texts in body(built)] == [OVERALL, WOMEN[-1], MEN[-1]]


def test_without_it_the_lead_row_stays_empty(event, rows):
    built = grid.build(event, layout.parse(lead_layout()), rows)
    assert [texts[-1] for _, texts in body(built)] == ["", "", ""]


def test_a_mock_shell_masks_it(event):
    found = body(grid.shell(event, layout.parse(lead_layout(extra=p_cell("A_P_ALL")))))
    assert [texts[-1] for _, texts in found] == ["x.xxx", "", ""]


def test_the_block_stands_for_its_analysis():
    parsed = layout.parse(lead_layout(extra=p_cell("A_P_ALL")))
    assert layout.block_analyses(parsed.blocks[1]) == {"A_LO", "A_HI", "A_N_LO", "A_N_HI",
                                                       "A_P_ALL"}


def test_the_comparison_reads_it(event, rows):
    """The cell of the lead row against the CSR's, as every other cell."""
    built = grid.build(event, layout.parse(lead_layout(extra=p_cell("A_P_ALL"))), rows)
    reference = reference_of(built)
    reference["lines"].insert(0, {"label": "Age", "cells": None})  # the section's heading
    found = csr.compare(built, reference)
    assert (found.problems, found.differing, found.cells) == ([], {}, 7 + 3 * 7)
    reference["lines"][1]["cells"][6] = "0.999"
    found = csr.compare(built, reference)
    assert found.problems == [] and found.differing == {"cell:Out_AE/r2/c7": (OVERALL, "0.999")}


@pytest.mark.parametrize(("two", "analysis", "column", "said"), [
    # split by the last grouping too
    (False, "A_P", "p", "must be split by the row groupings above the last, none, and by "
                        "nothing else"),
    (True, "A_P2", "p", "must be split by the row groupings above the last, ALL, and by "
                        "nothing else"),
    # not split by the one above
    (True, "A_P_ALL", "p", "must be split by the row groupings above the last, ALL, and by"),
    # without the comparison of the column grouping
    (False, "A_P_BY_ARM", "p", "must compare the column grouping ARM"),
    # two groupings more
    (False, "A_P_SEX", "p", "compares at most one grouping beside the column grouping ARM"),
    (False, "A_NONE", "p", "the analysis 'A_NONE' is not in the reporting event"),
    (False, "A_P_ALL", "q", "extra 'q': not an extra column of the layout"),
])
def test_an_analysis_that_does_not_fit_is_refused(event, two, analysis, column, said):
    found = layout.problems(layout.parse(lead_layout(two=two, extra=p_cell(analysis, column))),
                            event)
    assert any("lead" in problem and said in problem for problem in found), found


@pytest.mark.parametrize(("extra", "said"), [
    ({"p": {"cell": "{p}"}}, "lead, extra 'p': needs a 'cell' template and its 'parts'"),
    ("p", "lead: 'extra' maps an extra column to its cell"),
])
def test_another_form_is_refused(extra, said):
    with pytest.raises(layout.LayoutError, match=said):
        layout.parse(lead_layout(extra=extra))


def test_it_is_a_key_of_the_lead_row_and_not_of_a_block_without_one(event):
    """A block that has no lead row has no cell on it: `extra` alone fills the rows."""
    data = rows_layout()
    data["rows"][1]["lead_extra"] = p_cell("A_P_ALL")
    with pytest.raises(layout.LayoutError, match="lead_extra"):
        layout.parse(data)
    data = lead_layout(extra=p_cell("A_P_ALL"))
    del data["rows"][1]["lead"]["cells"]
    with pytest.raises(layout.LayoutError, match="'lead' has a 'label'"):
        layout.parse(data)


# ---- a label that begins above the line of its cells (ADR-003, amendment of real-5, 2) ----


ABOVE = "All of the subjects, both together"


@pytest.fixture(scope="module")
def two_level(event, rows) -> dict:
    """The grid by ALL and sex: the heading row of the one group of ALL, the row "n" under it,
    the two sexes."""
    data = lead_layout(two=True, extra=p_cell("A_P_IN_ALL"))
    data["rows"][1]["labels"] = {"All_Y": ABOVE}
    return grid.build(event, layout.parse(data), rows)


def page_of(built: dict, *labels: str) -> dict:
    """The reference that prints the grid, its heading row and its row "n" in `labels`: the
    last line, or the first where a label goes on below, with the cells."""
    reference = reference_of(built)
    lines = [{"label": "Age", "cells": None}]
    body_lines = reference["lines"]
    assert [line["label"] for line in body_lines[:2]] == [ABOVE, "n"]
    lines += [{"label": label, "cells": None} for label in labels[:-1]]
    lines.append({"label": labels[-1], "cells": body_lines[1]["cells"]})
    reference["lines"] = lines + body_lines[2:]
    return reference


@pytest.mark.parametrize("labels", [
    ("All of the subjects, both", "together n"),
    ("All of the", "subjects, both", "together n"),
    ("All of the subjects, both together", "n"),
    ("All of the subjects, both together n",),
])
def test_lines_above_the_cells_that_are_our_texts_are_read_with_them(two_level, labels):
    found = csr.compare(two_level, page_of(two_level, *labels))
    assert (found.problems, found.differing) == ([], {})
    assert found.cells == 7 + 4 * 7  # the header, the heading row, "n" and the two sexes


def test_a_cell_of_such_a_line_is_compared(two_level):
    reference = page_of(two_level, "All of the subjects, both", "together n")
    reference["lines"][2]["cells"][0] = "9"
    found = csr.compare(two_level, reference)
    assert found.problems == [] and list(found.differing.values()) == [("2", "9")]


@pytest.mark.parametrize("labels", [
    # the line above is not of our heading: another word, a word more, a word less
    ("Some of the subjects, both", "together n"),
    ("All of the subjects, and both", "together n"),
    ("All of the subjects,", "together n"),
    # our texts in another order
    ("together", "All of the subjects, both n"),
    # the text of the row is not there
    ("All of the subjects, both", "together"),
])
def test_a_line_above_whose_text_is_not_ours_is_a_problem(two_level, labels):
    assert csr.compare(two_level, page_of(two_level, *labels)).problems != []
