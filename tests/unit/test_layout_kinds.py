"""The layout kinds of real-4 (ADR-003, the amendment of real-4; docs/reports/real-4.md,
"Layout kinds"), on the toy event of tests/toy_results.py, each kind first shown to work and
then to refuse a planted defect (rule R5).

K5, the extra cells of a groups block beyond its first row: a lead row above the groups'
rows (`lead`, the count of the subjects a characteristic counts), which then holds the
first row's extra cells; and the extra cells of named rows (`extra_rows`, the test of one
group against the rest).

The toy's safety set by arm and sex (worked out by hand): arm A has 4 subjects (F 2, M 2),
arm B 3 (F 1, M 2), arm C none; the total 7 (F 3, M 4).
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, grid, layout

TOTAL = {"grouping": "TOT", "label": "Total", "suffix": "_Tot"}
CELL = {"cell": "{n} {pct}", "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"},
                                       "pct": {"operation": "M_CAT_pct", "pattern": "(XXX.X)"}}}
HEADER = {"kind": "header", "label": "", "cell": "{N}",
          "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}}


def p_cell(analysis: str) -> dict:
    return {"p": {"cell": "{p}", "parts": {"p": {"analysis": analysis, "operation": "M_CHISQ_p",
                                                 "pattern": "X.XXXX"}}}}


LEAD = {"label": "n", "cell": "{n}",
        "parts": {"n": {"analysis": "A_SEX_N", "operation": "M_N_n", "pattern": "XX"}}}
NAMED = {"Sex_M": p_cell("A_SEX_M_P")}


def event_data(sex_driven: bool = False) -> dict:
    """The toy event with a total grouping and the twins of the analyses the columns of the
    arms show; the count of the subjects with a sex (`A_SEX_N`) and a second test of the
    table of arm and sex (`A_SEX_M_P`, as a test of one group against the rest would be)."""
    data = displays.event_data()
    data["analysisGroupings"].append({
        "id": "TOT", "name": "Total", "groupingDataset": "ADSL", "groupingVariable": "ARM",
        "dataDriven": False, "groups": [{"id": "Tot_1", "name": "Total", "level": 1,
                                          "order": 1, **toy.condition("ADSL", "ARM", "NE", "")}]})
    if sex_driven:
        sex = next(g for g in data["analysisGroupings"] if g["id"] == "SEX")
        sex["dataDriven"] = True
        del sex["groups"]
    data["analyses"] += [
        toy.analysis("A_N_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True)], analysisSetId="SAF"),
        toy.analysis("A_SEX_Tot", "M_CAT", "ADSL", "USUBJID", [("TOT", True), ("SEX", True)],
                     analysisSetId="SAF", **toy.percent_of("A_SEX_Tot", "A_N_Tot")),
        toy.analysis("A_SEX_N", "M_N", "ADSL", "USUBJID", [("ARM", True)], analysisSetId="SAF"),
        toy.analysis("A_SEX_N_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True)],
                     analysisSetId="SAF"),
        toy.analysis("A_SEX_M_P", "M_CHISQ", "ADSL", "USUBJID", [("ARM", False), ("SEX", False)],
                     analysisSetId="SAF"),
    ]
    return data


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


def groups_layout(**keys) -> dict:
    """A header and a groups block by sex, with the p-value of the test of the table of arm
    and sex in an extra column, and the total column; `keys` added to the block."""
    block = {"kind": "groups", "analysis": "A_SEX", "grouping": "SEX", **copy.deepcopy(CELL),
             "extra": p_cell("A_SEX_P")}
    block.update(copy.deepcopy(keys))
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "total": dict(TOTAL),
                        "extra": [{"id": "p", "label": "p-value"}]},
            "rows": [copy.deepcopy(HEADER), block]}


def ard_of(event, analysis: str, operation: str, **groups) -> str:
    return grid.ard_id(event, event.analyses[analysis], operation,
                       {name: group for name, group in groups.items()})


def body(built: dict) -> list[tuple[str, list[str], list[list[str]]]]:
    """Each body row: its label, the texts of its cells and their ARD rows."""
    return [(row["label"], [cell["text"] for cell in row["cells"]],
             [cell["ard"] for cell in row["cells"]])
            for row in built["rows"] if row.get("section") != layout.HEADER_SECTION]


# ---- K5: the lead row and the extra cells of named rows ---------------------------------


def test_without_the_keys_the_extra_cells_stand_in_the_first_row(event, rows):
    built = grid.build(event, layout.parse(groups_layout()), rows)
    found = body(built)
    assert [label for label, _, _ in found] == ["Sex_F", "Sex_M"]
    p = ard_of(event, "A_SEX_P", "M_CHISQ_p")
    assert found[0][2][-1] == [p] and found[1][2][-1] == []


def test_a_lead_row_stands_above_the_groups_and_holds_the_first_rows_extra_cells(event, rows,
                                                                                  root):
    built = grid.build(event, layout.parse(groups_layout(lead=LEAD)), rows)
    found = body(built)
    assert [label for label, _, _ in found] == ["n", "Sex_F", "Sex_M"]
    label, texts, ards = found[0]
    assert texts[:4] == ["4", "3", "0", "7"]  # a mask without a point is not padded
    assert ards[:4] == [[ard_of(event, "A_SEX_N", "M_N_n", ARM=("id", arm))]
                        for arm in ("Arm_A", "Arm_B", "Arm_C")] + [
        [ard_of(event, "A_SEX_N_Tot", "M_N_n", TOT=("id", "Tot_1"))]]
    assert ards[-1] == [ard_of(event, "A_SEX_P", "M_CHISQ_p")]
    assert found[1][2][-1] == [] and found[2][2][-1] == []  # the groups' rows: none
    # F: 2 of 4, 1 of 3, arm C without subjects (its percent has no value), 3 of 7
    assert found[1][1] == ["2 ( 50.0)", "1 ( 33.3)", "0 ", "3 ( 42.9)", ""]
    assert grid.grid_problems(built, root) == []


def test_a_named_row_has_its_own_extra_cells(event, rows):
    built = grid.build(event, layout.parse(groups_layout(extra_rows=NAMED)), rows)
    found = body(built)
    assert found[0][2][-1] == [ard_of(event, "A_SEX_P", "M_CHISQ_p")]
    assert found[1][2][-1] == [ard_of(event, "A_SEX_M_P", "M_CHISQ_p")]
    both = body(grid.build(event, layout.parse(groups_layout(lead=LEAD, extra_rows={
        "Sex_F": p_cell("A_SEX_M_P")})), rows))
    assert [ards[-1] for _, _, ards in both] == [
        [ard_of(event, "A_SEX_P", "M_CHISQ_p")], [ard_of(event, "A_SEX_M_P", "M_CHISQ_p")], []]


def test_a_mock_shell_shows_the_lead_row_and_the_named_cells(event):
    shell = grid.shell(event, layout.parse(groups_layout(lead=LEAD, extra_rows=NAMED)))
    found = body(shell)
    assert [label for label, _, _ in found] == ["n", "Sex_F", "Sex_M"]
    assert found[0][1] == ["xx", "xx", "xx", "xx", "x.xxxx"]
    assert found[1][1][-1] == "" and found[2][1][-1] == "x.xxxx"


def problems_of(data: dict, event_given: dict | None = None) -> list[str]:
    return layout.problems(layout.parse(data), ars.index(event_given or event_data()))


def test_the_unplanted_layouts_fit():
    assert problems_of(groups_layout(lead=LEAD, extra_rows=NAMED)) == []


@pytest.mark.parametrize(("keys", "message"), [
    ({"lead": {**LEAD, "parts": {"n": {"analysis": "A_SEX", "operation": "M_CAT_n",
                                       "pattern": "XX"}}}},
     "the lead row shows an analysis whose only grouping is the column grouping"),
    ({"lead": {**LEAD, "parts": {"n": {"analysis": "A_TEAE", "operation": "M_CAT_n",
                                       "pattern": "XX"}}}},
     "is not of the dataset and analysis set of the block's analysis"),
    ({"lead": {**LEAD, "parts": {"n": {"analysis": "A_SEX_N", "operation": "M_CAT_n",
                                       "pattern": "XX"}}}},
     "'M_CAT_n' is not an operation of its method"),
    ({"lead": {**LEAD, "parts": {"n": {"analysis": "A_NONE", "operation": "M_N_n",
                                       "pattern": "XX"}}}},
     "the analysis 'A_NONE' is not in the reporting event"),
    ({"extra_rows": {"Sex_X": p_cell("A_SEX_M_P")}}, "'Sex_X' is not a group of SEX"),
    ({"extra_rows": {"Sex_F": p_cell("A_SEX_M_P")}},
     "the first row's cell is given by 'extra' already"),
    ({"extra_rows": {"Sex_M": p_cell("A_SOC_P")}}, "is split by no grouping"),
    ({"extra_rows": {"Sex_M": p_cell("A_SEX")}}, "is split by no grouping"),
    ({"extra_rows": {"Sex_M": {"q": p_cell("A_SEX_M_P")["p"]}}},
     "not an extra column of the layout"),
])
def test_a_planted_lead_or_named_cell_is_refused(keys, message):
    found = problems_of(groups_layout(**keys))
    assert any(message in problem for problem in found), found


def test_the_lead_row_needs_the_twin_of_the_total_column():
    data = event_data()
    data["analyses"] = [a for a in data["analyses"] if a["id"] != "A_SEX_N_Tot"]
    found = problems_of(groups_layout(lead=LEAD), data)
    assert any("'A_SEX_N_Tot' is not in the reporting event" in problem for problem in found)


def test_named_rows_need_a_grouping_that_lists_its_groups():
    found = problems_of(groups_layout(extra_rows=NAMED), event_data(sex_driven=True))
    assert any("SEX is data-driven" in problem for problem in found), found
    assert problems_of(groups_layout(lead=LEAD), event_data(sex_driven=True)) == []


def test_the_lead_row_and_the_first_rows_cell_may_both_be_named_with_a_lead():
    assert problems_of(groups_layout(lead=LEAD, extra_rows={
        "Sex_F": p_cell("A_SEX_M_P")})) == []


@pytest.mark.parametrize(("keys", "message"), [
    ({"lead": {"cell": "{n}", "parts": LEAD["parts"]}}, "gives a 'label', a 'cell'"),
    ({"lead": {**LEAD, "indent": 1}}, "gives a 'label', a 'cell'"),
    ({"lead": {**LEAD, "parts": {"n": {"operation": "M_N_n", "pattern": "XX"}}}},
     "names its analysis"),
    ({"extra_rows": {"Sex_M": {}}}, "'extra_rows' maps a group to the cells"),
    ({"extra_rows": []}, "'extra_rows' maps a group to the cells"),
    ({"extra_rows": {"Sex_M": {"p": {"cell": "{p}"}}}}, "needs a 'cell' template and its"),
])
def test_the_form_of_the_keys_is_checked(keys, message):
    with pytest.raises(layout.LayoutError, match=message):
        layout.parse(groups_layout(**keys))


def test_an_analysis_of_the_lead_row_stands_in_one_block():
    data = groups_layout(lead=LEAD)
    assert problems_of(data) == []
    data["rows"].append({"kind": "statistics", "analysis": "A_SEX_N", "rows": [
        {"label": "n", "cell": "{n}", "parts": {"n": {"operation": "M_N_n", "pattern": "XX"}}}]})
    found = problems_of(data)
    assert any("the analysis 'A_SEX_N' stands in rows[1] already" in problem
               for problem in found), found


# ---- K4: a section heading on the line of its first row ---------------------------------


def stub_grid() -> dict:
    """A grid of two sections of two rows each, under a header row of counts."""
    rows = [{"id": "r1", "label": "", "section": layout.HEADER_SECTION,
             "cells": [{"id": "cell:O/r1/c1", "column": "c1", "text": "(N=4)", "ard": []}]}]
    for number, (section, label, text) in enumerate(
            [("Age (y)", "n", "4"), ("Age (y)", "Mean", "60.2"), ("Sex", "n", "4"),
             ("Sex", "F", "2 ( 50%)")], start=2):
        rows.append({"id": f"r{number}", "label": label, "section": section, "cells": [
            {"id": f"cell:O/r{number}/c1", "column": "c1", "text": text, "ard": []}]})
    return {"schema": grid.SCHEMA, "output_id": "O", "titles": ["Table 1"],
            "columns": [{"id": "c1", "label": "Arm A"}], "rows": rows, "footnotes": []}


def stub_reference(*lines: tuple[str, list | None]) -> dict:
    return {"reference": 2, "table": "1", "titles": ["Table 1"], "population": None,
            "stub": None, "columns": [{"label": "Arm A", "count": "(N=4)"}],
            "spanners": [], "lines": [{"label": label, "cells": cells} for label, cells in lines],
            "footnotes": []}


JOINED = (("Age (y) n", ["4"]), ("Mean", ["60.2"]), ("Sex n", ["4"]), ("F", ["2 ( 50%)"]))


def compared_with(*lines: tuple[str, list | None]):
    from specfirst.machine import csr

    return csr.compare(stub_grid(), stub_reference(*lines))


def test_a_heading_on_the_line_of_its_first_row_is_the_heading_and_the_row():
    found = compared_with(*JOINED)
    assert found.problems == [] and found.joined == 2
    assert (found.cells, found.equal) == (5, 5)
    assert "  2 section headings stand on the line of their first row in the CSR, each read " \
           "as the heading and the row" in found.lines()


def test_a_heading_on_a_line_of_its_own_is_read_as_before():
    found = compared_with(("Age (y)", None), ("n", ["4"]), ("Mean", ["60.2"]), ("Sex", None),
                          ("n", ["4"]), ("F", ["2 ( 50%)"]))
    assert found.problems == [] and found.joined == 0 and found.equal == 5
    assert not any("section headings stand" in line for line in found.lines())


@pytest.mark.parametrize(("lines", "message"), [
    ((("Age (yrs) n", ["4"]), *JOINED[1:]),
     "line 1: the grid has the heading 'Age (y)', the CSR 'Age (yrs) n'"),
    ((("Age (y) N", ["4"]), *JOINED[1:]), "the grid has the heading 'Age (y)'"),
    ((("Age (y) n", None), *JOINED[1:]), "the grid has the heading 'Age (y)'"),
    (JOINED[:3], "the grid has 4 lines under the header, the CSR 3"),
    ((*JOINED, ("M", ["2 ( 50%)"])), "the grid has 4 lines under the header, the CSR 5"),
    ((("Age (y) n", ["5"]), *JOINED[1:]), ""),
])
def test_a_planted_joined_line_is_seen(lines, message):
    found = compared_with(*lines)
    if message:
        assert any(message in problem for problem in found.problems), found.problems
    else:  # a cell of a joined line is compared as every cell
        assert found.differing == {"cell:O/r2/c1": ("4", "5")}


def test_only_the_first_row_of_a_section_shares_the_line_of_its_heading():
    found = compared_with(("Age (y)", None), ("n", ["4"]), ("Age (y) Mean", ["60.2"]),
                          *JOINED[2:])
    assert found.joined == 1  # "Sex n" only
    assert any("line 3: the grid has the row 'Mean', the CSR 'Age (y) Mean'" in problem
               for problem in found.problems), found.problems
