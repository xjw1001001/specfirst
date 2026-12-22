"""K10 (S-lab1): extra columns beside columns.within (ADR-003, the amendment of real-4;
docs/reports/real-4.md, "Piece 3: K10"), on the toy event of tests/toy_results.py, first
shown to work and then to refuse a planted defect (rule R5).

CSR Tables 14-6.02 and 14-6.03 print per arm three columns, one per category (low, normal,
high), and after the columns of all the arms one more, the p-value of the exact test of the
table of arm and category of the row's parameter (E27). A layout with columns.within may
have extra columns: they stand after the columns of every group, the total column's too.
A groups block (K6) or a group_rows block (K2) under columns.within fills them in each of
its rows with `extra`: an analysis that compares the column grouping, is split by the row
groupings of the block and by nothing else, and may compare one more grouping (the
category of the table). A heading row, a lead row and a total row leave them empty.

The toy's safety set (worked out by hand): arm A S1 (F, 61), S2 (F, 70), S3 (M, 55), S4 (M,
no age); arm B S5 (F, 64), S6 (M, 72), S7 (M, 80); arm C none. The two categories are the
age groups under 65 (`lo`) and 65 or more (`hi`); S4 is in neither. The exact test of arm by
age group (arm C, without subjects, left out): women [[1, 1], [1, 0]], p = 1; men [[1, 0],
[0, 2]], p = 1/3.
"""

from __future__ import annotations

import copy
import re

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, csr, grid, layout

WITHIN = [{"id": "lo", "label": "<65"}, {"id": "hi", "label": "65+"}]
EXTRA = [{"id": "p", "label": "p-value"}]
HEADER = {"kind": "header", "label": "Sex", "cell": "{N}",
          "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}}
COUNT = {"cell": "{n}", "parts": {"n": {"operation": "M_N_n", "pattern": "XX"}}}
BY_ITEM = [{"analysis": "A_LO", "column": "lo"}, {"analysis": "A_HI", "column": "hi"}]


def p_cell(analysis: str, column: str = "p") -> dict:
    return {column: {"cell": "{p}", "parts": {"p": {"analysis": analysis,
                                                   "operation": "M_FISHER_p",
                                                   "pattern": "X.XXX"}}}}


def event_data(planted: bool = False) -> dict:
    """The toy event with the age groups AGEG, a grouping of one group (ALL), the subsets LO
    and HI (the categories) and ARM_A, the counts by arm and sex in each category, the counts
    by arm in each (the total row), their twins for the total column, and the exact tests of
    arm by age group per sex; with `planted`, the analyses of the planted defects too, which
    the engine does not run."""
    data = displays.event_data()
    cond = toy.condition
    data["analysisGroupings"] += [
        {"id": "AGEG", "name": "Age group", "groupingDataset": "ADSL", "groupingVariable": "AGE",
         "dataDriven": False, "groups": [
             {"id": "Age_Lo", "name": "Age_Lo", **cond("ADSL", "AGE", "LT", "65")},
             {"id": "Age_Hi", "name": "Age_Hi", **cond("ADSL", "AGE", "GE", "65")}]},
        {"id": "ALL", "name": "All", "groupingDataset": "ADSL", "groupingVariable": "SAFFL",
         "dataDriven": False, "groups": [{"id": "All_Y", "name": "All",
                                          **cond("ADSL", "SAFFL", "EQ", "Y")}]},
        {"id": "TOT", "name": "Total", "groupingDataset": "ADSL", "groupingVariable": "ARM",
         "dataDriven": False, "groups": [{"id": "Tot_1", "name": "Total", "level": 1,
                                          "order": 1, **cond("ADSL", "ARM", "NE", "")}]},
    ]
    data["dataSubsets"] += [
        {"id": "LO", "name": "Under 65", **cond("ADSL", "AGE", "LT", "65")},
        {"id": "HI", "name": "65 or more", **cond("ADSL", "AGE", "GE", "65")},
        {"id": "ARM_A", "name": "Arm A", **cond("ADSL", "ARM", "EQ", "A")}]
    saf = {"analysisSetId": "SAF"}
    fisher = "M_FISHER"
    data["analyses"].append(toy.analysis("A_N_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True)],
                                         **saf))
    for name, subset in (("A_LO", "LO"), ("A_HI", "HI")):
        count = "A_N_" + name[2:]
        data["analyses"] += [
            toy.analysis(name, "M_N", "ADSL", "USUBJID", [("ARM", True), ("SEX", True)], **saf,
                         dataSubsetId=subset),
            toy.analysis(f"{name}_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True), ("SEX", True)],
                         **saf, dataSubsetId=subset),
            toy.analysis(f"{name}2", "M_N", "ADSL", "USUBJID",
                         [("ARM", True), ("ALL", True), ("SEX", True)], **saf,
                         dataSubsetId=subset),
            toy.analysis(count, "M_N", "ADSL", "USUBJID", [("ARM", True)], **saf,
                         dataSubsetId=subset),
            toy.analysis(f"{count}_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True)], **saf,
                         dataSubsetId=subset)]
    data["analyses"] += [
        toy.analysis("A_P", fisher, "ADSL", "USUBJID",
                     [("ARM", False), ("AGEG", False), ("SEX", True)], **saf),
        toy.analysis("A_P2", fisher, "ADSL", "USUBJID",
                     [("ARM", False), ("AGEG", False), ("ALL", True), ("SEX", True)], **saf),
        # one arm only: the table has fewer than 2 rows, and the result is missing
        toy.analysis("A_P_A", fisher, "ADSL", "USUBJID",
                     [("ARM", False), ("AGEG", False), ("SEX", True)], **saf,
                     dataSubsetId="ARM_A")]
    if not planted:
        return data
    data["analyses"] += [
        # planted: the arm split by group, not compared
        toy.analysis("A_P_BY_ARM", fisher, "ADSL", "USUBJID",
                     [("ARM", True), ("AGEG", False), ("SEX", True)], **saf),
        # planted: not split by the row grouping
        toy.analysis("A_P_ALL", fisher, "ADSL", "USUBJID", [("ARM", False), ("AGEG", False)],
                     **saf),
        # planted: the row grouping compared, not split by
        toy.analysis("A_P_SEX", fisher, "ADSL", "USUBJID",
                     [("ARM", False), ("AGEG", False), ("SEX", False)], **saf),
        # planted: two more groupings compared beside the column grouping
        toy.analysis("A_P_TWO", fisher, "ADSL", "USUBJID",
                     [("ARM", False), ("AGEG", False), ("ALL", False), ("SEX", True)], **saf),
    ]
    return data


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


def groups_layout(total: bool = False, columns: dict | None = None, **keys) -> dict:
    """A header and a groups block by sex under columns.within (the two age groups), its p-value
    in the extra column; `keys` added to the block, a key given None taken away."""
    block = {"kind": "groups", "grouping": "SEX", **copy.deepcopy(COUNT),
             "analyses": copy.deepcopy(BY_ITEM), "extra": p_cell("A_P")}
    block.update(copy.deepcopy(keys))
    for key in [key for key, value in block.items() if value is None]:
        del block[key]
    given: dict = {"grouping": "ARM", "within": copy.deepcopy(WITHIN),
                   "extra": copy.deepcopy(EXTRA)}
    if total:
        given["total"] = {"grouping": "TOT", "label": "Total", "suffix": "_Tot"}
    given.update(copy.deepcopy(columns or {}))
    for key in [key for key, value in given.items() if value is None]:
        del given[key]
    return {"layout": 0, "output": displays.OUTPUT, "columns": given,
            "rows": [copy.deepcopy(HEADER), block]}


def item_cell(analysis: str) -> dict:
    return {"analysis": analysis, "cell": "{n}",
            "parts": {"n": {"operation": "M_N_n", "pattern": "XX"}}}


def rows_layout(two: bool = False, **keys) -> dict:
    """A group_rows block by sex (with `two`: by ALL and sex, ALL giving heading rows) under
    columns.within, its p-value in the extra column; `keys` added to the block, a key given
    None taken away."""
    suffix = "2" if two else ""
    block = {"kind": "group_rows", "section": "Age", "by": ["ALL", "SEX"] if two else ["SEX"],
             "cells": {"lo": item_cell("A_LO" + suffix), "hi": item_cell("A_HI" + suffix)},
             "extra": p_cell("A_P" + suffix)}
    block.update(copy.deepcopy(keys))
    for key in [key for key, value in block.items() if value is None]:
        del block[key]
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "within": copy.deepcopy(WITHIN),
                        "extra": copy.deepcopy(EXTRA)},
            "rows": [{"kind": "header", "label": "Sex"}, block]}


def body(built: dict) -> list[tuple[str, list[str]]]:
    return [(row["label"], [cell["text"] for cell in row["cells"]])
            for row in built["rows"] if row.get("section") != layout.HEADER_SECTION]


def ard_of(event, analysis: str, operation: str, **groups) -> str:
    return grid.ard_id(event, event.analyses[analysis], operation, groups)


def problems_of(data: dict) -> list[str]:
    return layout.problems(layout.parse(data), ars.index(event_data(planted=True)))


# The counts by arm (A, B, C), each in its two categories, and the p-value.
WOMEN = ["1", "1", "1", "0", "0", "0", "1.000"]
MEN = ["1", "0", "0", "2", "0", "0", "0.333"]


# ---- the form: extra columns beside columns.within ---------------------------------------


def test_a_layout_with_within_may_have_extra_columns():
    parsed = layout.parse(groups_layout())
    assert parsed.within == (("lo", "<65"), ("hi", "65+"))
    assert parsed.extra == (("p", "p-value"),)
    assert [cell.column for cell in parsed.blocks[1].extra] == ["p"]
    rows = layout.parse(rows_layout())
    assert [cell.column for cell in rows.blocks[1].extra] == ["p"]


def test_the_unplanted_layouts_fit():
    assert problems_of(groups_layout()) == []
    assert problems_of(groups_layout(total=True)) == []
    assert problems_of(rows_layout()) == []
    assert problems_of(rows_layout(two=True)) == []


@pytest.mark.parametrize(("data", "message"), [
    (groups_layout(lead={"label": "n", "cell": "{n}", "parts": {"n": {
        "analysis": "A_N", "operation": "M_N_n", "pattern": "XX"}}}),
     "under columns.within has no lead row and no extra_rows"),
    (groups_layout(extra_rows={"Sex_M": p_cell("A_P")}),
     "under columns.within has no lead row and no extra_rows"),
    (groups_layout(columns={"extra": [{"id": "p", "label": 1}]}),
     "columns.extra[0]: an extra column has an 'id' (a name) and a 'label'"),
])
def test_a_planted_form_beside_within_is_refused(data, message):
    with pytest.raises(layout.LayoutError, match=re.escape(message)):
        layout.parse(data)


def test_the_extra_of_a_group_rows_block_stands_under_columns_within_only():
    data = rows_layout()
    data["columns"] = {"statistics": [{"id": "lo", "label": "<65"}, {"id": "hi", "label": "65+"}]}
    data["rows"][1]["cells"] = {
        "lo": {"analysis": "A_LO", "operation": "M_N_n"},
        "hi": {"analysis": "A_HI", "operation": "M_N_n"}}
    with pytest.raises(layout.LayoutError,
                       match="'extra' stands in a group_rows block under columns.within only"):
        layout.parse(data)


# ---- the fit: the analysis of an extra cell -----------------------------------------------


@pytest.mark.parametrize("make", [
    lambda extra: groups_layout(extra=extra),
    lambda extra: rows_layout(extra=extra),
])
@pytest.mark.parametrize(("analysis", "message"), [
    ("A_P_BY_ARM", "must compare the column grouping ARM"),
    ("A_P_ALL", "must be split by the row groupings of its block, SEX, and by nothing else"),
    ("A_P_SEX", "must be split by the row groupings of its block, SEX, and by nothing else"),
    ("A_P_TWO", "compares at most one grouping beside the column grouping ARM"),
    ("A_NOT_THERE", "the analysis 'A_NOT_THERE' is not in the reporting event"),
])
def test_an_extra_whose_analysis_does_not_fit_is_refused(make, analysis, message):
    found = problems_of(make(p_cell(analysis)))
    assert any(message in problem for problem in found), found


def test_an_extra_cell_of_a_column_the_layout_lacks_is_refused():
    found = problems_of(groups_layout(extra=p_cell("A_P", column="q")))
    assert any("extra 'q': not an extra column of the layout" in problem for problem in found)
    found = problems_of(rows_layout(extra=p_cell("A_P", column="q")))
    assert any("extra 'q': not an extra column of the layout" in problem for problem in found)


def test_with_two_row_groupings_the_extra_is_split_by_both():
    found = problems_of(rows_layout(two=True, extra=p_cell("A_P")))
    assert any("must be split by the row groupings of its block, ALL and SEX, and by nothing "
               "else" in problem for problem in found), found


# ---- the grid: the column after every group's, a cell in each row -------------------------


def test_the_extra_column_stands_after_the_columns_of_every_group(event, rows, root):
    built = grid.build(event, layout.parse(groups_layout(total=True)), rows)
    assert [column["label"] for column in built["columns"]] == ["<65", "65+"] * 4 + ["p-value"]
    assert [column.get("spanner") for column in built["columns"]] == [
        "Arm_A", "Arm_A", "Arm_B", "Arm_B", "Arm_C", "Arm_C", "Total", "Total", None]
    assert grid.grid_problems(built, root) == []


def test_each_row_shows_the_test_of_its_own_group(event, rows, root):
    built = grid.build(event, layout.parse(groups_layout()), rows)
    found = body(built)
    assert found == [("Sex_F", WOMEN), ("Sex_M", MEN)]
    for row, sex in zip([row for row in built["rows"]
                         if row.get("section") != layout.HEADER_SECTION], ("Sex_F", "Sex_M"),
                        strict=True):
        assert row["cells"][-1]["ard"] == [
            ard_of(event, "A_P", "M_FISHER_p", SEX=("id", sex))]
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    # the header's count stands in the first column of each group; the extra column is empty
    assert [cell["text"] for cell in header["cells"]] == [
        "(N=4)", "", "(N=3)", "", "(N=0)", "", ""]
    assert grid.grid_problems(built, root) == []


TOTAL_ROW = {"label": "TOTAL", "analyses": [{"analysis": "A_N_LO", "column": "lo"},
                                            {"analysis": "A_N_HI", "column": "hi"}]}


def test_the_total_column_and_the_total_row(event, rows):
    """The total column's cells stand before the extra column; the total row leaves it empty
    (by arm under 65: A 2, B 1; 65 or more: A 1, B 2)."""
    parsed = layout.parse(groups_layout(total=True, total_row=TOTAL_ROW))
    assert layout.problems(parsed, event) == []
    assert body(grid.build(event, parsed, rows)) == [
        ("Sex_F", WOMEN[:6] + ["2", "1", "1.000"]),
        ("Sex_M", MEN[:6] + ["1", "2", "0.333"]),
        ("TOTAL", ["2", "1", "1", "2", "0", "0", "3", "3", ""])]


def test_a_missing_result_shows_the_text_of_a_missing_value_and_names_its_row(event, rows):
    built = grid.build(event, layout.parse(groups_layout(extra=p_cell("A_P_A"))), rows)
    assert [texts[-1] for _, texts in body(built)] == ["", ""]
    cells = [row["cells"][-1] for row in built["rows"]
             if row.get("section") != layout.HEADER_SECTION]
    assert [cell["ard"] for cell in cells] == [
        [ard_of(event, "A_P_A", "M_FISHER_p", SEX=("id", sex))] for sex in ("Sex_F", "Sex_M")]


def test_a_group_rows_block_fills_the_extra_column_in_each_row(event, rows, root):
    built = grid.build(event, layout.parse(rows_layout()), rows)
    assert body(built) == [("Sex_F", WOMEN), ("Sex_M", MEN)]
    assert grid.grid_problems(built, root) == []


def test_a_heading_row_leaves_the_extra_column_empty(event, rows):
    built = grid.build(event, layout.parse(rows_layout(two=True)), rows)
    assert body(built) == [("All", [""] * 7), ("Sex_F", WOMEN), ("Sex_M", MEN)]
    cells = [row["cells"][-1] for row in built["rows"]
             if row.get("section") != layout.HEADER_SECTION]
    assert cells[0]["ard"] == []
    assert cells[2]["ard"] == [ard_of(event, "A_P2", "M_FISHER_p", ALL=("id", "All_Y"),
                                      SEX=("id", "Sex_M"))]


def test_a_mock_shell_masks_the_extra_column(event):
    found = body(grid.shell(event, layout.parse(groups_layout())))
    assert [texts for _, texts in found] == [["xx"] * 6 + ["x.xxx"]] * 2
    found = body(grid.shell(event, layout.parse(rows_layout())))
    assert [texts for _, texts in found] == [["xx"] * 6 + ["x.xxx"]] * 2


def test_the_block_stands_for_the_analysis_of_its_extra_cells():
    parsed = layout.parse(rows_layout())
    assert layout.block_analyses(parsed.blocks[1]) == {"A_LO", "A_HI", "A_P"}


# ---- the comparison: the CSR's column after the arms --------------------------------------


def reference_of(built: dict) -> dict:
    """A reference grid of the wide reader (format 2) that prints a built grid as it is: the
    count of each arm in the spanner over its columns, no spanner over the p-value."""
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    spanners: list[dict] = []
    for number, column in enumerate(built["columns"], start=1):
        if spanners and spanners[-1]["label"] == column.get("spanner"):
            spanners[-1]["columns"][1] = number
        elif column.get("spanner") is not None:
            spanners.append({"label": column["spanner"],
                             "count": header["cells"][number - 1]["text"], "rule": "____",
                             "columns": [number, number]})
    return {"reference": 2, "table": "1", "titles": list(built["titles"]), "population": None,
            "stub": header.get("label"),
            "columns": [{"label": column["label"], "count": None}
                        for column in built["columns"]],
            "spanners": spanners,
            "lines": [{"label": row["label"], "cells": [cell["text"] for cell in row["cells"]]}
                      for row in built["rows"] if row.get("section") != layout.HEADER_SECTION],
            "footnotes": list(built["footnotes"])}


@pytest.fixture(scope="module")
def built(event, rows):
    return grid.build(event, layout.parse(groups_layout()), rows)


def test_the_comparison_reads_the_extra_column(built):
    found = csr.compare(built, reference_of(built))
    assert found.problems == []
    assert found.differing == {}
    assert found.cells == 7 + 2 * 7


def test_a_p_value_that_differs_is_a_difference_of_its_cell(built):
    reference = reference_of(built)
    reference["lines"][1]["cells"][6] = "0.334"
    found = csr.compare(built, reference)
    assert found.problems == []
    assert found.differing == {"cell:Out_AE/r3/c7": ("0.333", "0.334")}


def test_a_spanner_over_the_extra_column_that_the_grid_lacks_is_seen(built):
    reference = reference_of(built)
    reference["spanners"][-1]["columns"][1] = 7  # arm C's spanner over the p-value too
    found = csr.compare(built, reference)
    assert any("spanner 3: the CSR's spans the columns 5 to 7" in problem
               for problem in found.problems), found.problems


def test_a_lead_row_leaves_the_extra_column_empty(event, rows):
    """The final review of real-4, L4 (ADR-003, point 14): a lead row of a group_rows block
    (K2) leaves the extra columns (K10) empty, as a heading row, a total row and the header
    do; the rows under it have their p-value."""
    built = grid.build(event, layout.parse(rows_layout(lead={
        "label": "n", "cells": {"lo": item_cell("A_N_LO"), "hi": item_cell("A_N_HI")}})), rows)
    found = body(built)
    assert [label for label, _ in found] == ["n", "Sex_F", "Sex_M"]
    assert found[1:] == [("Sex_F", WOMEN), ("Sex_M", MEN)]
    cells = [row["cells"][-1] for row in built["rows"]
             if row.get("section") != layout.HEADER_SECTION]
    assert (cells[0]["text"], cells[0]["ard"]) == ("", [])
    assert cells[1]["ard"] == [ard_of(event, "A_P", "M_FISHER_p", SEX=("id", "Sex_F"))]
    assert found[0][1][-1] == "" and any(found[0][1][:-1])
