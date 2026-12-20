"""The layout kinds of real-4 (ADR-003, the amendment of real-4; docs/reports/real-4.md,
"Layout kinds"), on the toy event of tests/toy_results.py, each kind first shown to work and
then to refuse a planted defect (rule R5).

K5, the extra cells of a groups block beyond its first row: a lead row above the groups'
rows (`lead`, the count of the subjects a characteristic counts), which then holds the
first row's extra cells; and the extra cells of named rows (`extra_rows`, the test of one
group against the rest). For 14-5.0x, the extra cells of the row of one analysis of an
analyses block (its `extra`, the tests of the row of any event).

K4, the levels of the stub: a section heading on the line of its first row; up to four
levels (a section, heading rows, the row), a count printed in the stub (`at`), the groups a
block lists (`only`) and labels that wrap onto lines without cells (14-7.0x). K1,
statistics as columns (`columns.statistics`, `group_rows`).

K6, a groups block under columns.within: one analysis for each item in the item's column of
every group (`analyses`), and a total row after the groups' rows (`total_row`). K8, the count
of a group inside the spanner over its columns: the comparison with a page of the wide
reader holds it as the count of the spanner's first column, where columns.within puts it.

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


# ---- K6: a groups block under columns.within, with its total row -------------------------
#
# Worked out by hand: the safety set by arm and sex as above; of it, the subjects aged 60 or
# more (OLD): arm A F 2 (61, 70), M 0 (55, no age); arm B F 1, M 2; the total F 3, M 2; by
# arm A 2, B 3, C 0, total 5. Under 60 (YOUNG): one subject, arm A, M.

WITHIN = [{"id": "saf", "label": "Safety"}, {"id": "old", "label": "60+"}]
COUNT = {"cell": "{n}", "parts": {"n": {"operation": "M_N_n", "pattern": "XX"}}}
BY_ITEM = [{"analysis": "A_SEXN", "column": "saf"}, {"analysis": "A_SEXN_OLD", "column": "old"}]
TOTAL_ROW = {"label": "TOTAL", "analyses": [{"analysis": "A_N", "column": "saf"},
                                            {"analysis": "A_N_OLD", "column": "old"}]}


def within_event_data(sex_driven: bool = False) -> dict:
    """event_data with the subsets OLD (aged 60 or more) and YOUNG (under 60), the counts by
    arm and sex of the safety set in each (A_SEXN, A_SEXN_OLD, A_SEXN_YOUNG), the count by
    arm of OLD (A_N_OLD), and the twins of all of them for the total column."""
    data = event_data(sex_driven)
    data["dataSubsets"] += [
        {"id": "OLD", "name": "Aged 60 or more", **toy.condition("ADSL", "AGE", "GE", "60")},
        {"id": "YOUNG", "name": "Aged under 60", **toy.condition("ADSL", "AGE", "LT", "60")}]
    for name, subset in (("A_SEXN", None), ("A_SEXN_OLD", "OLD"), ("A_SEXN_YOUNG", "YOUNG")):
        more = {"analysisSetId": "SAF", **({"dataSubsetId": subset} if subset else {})}
        data["analyses"] += [
            toy.analysis(name, "M_N", "ADSL", "USUBJID", [("ARM", True), ("SEX", True)], **more),
            toy.analysis(f"{name}_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True), ("SEX", True)],
                         **more)]
    data["analyses"] += [
        toy.analysis(name, "M_N", "ADSL", "USUBJID", [(grouping, True)], analysisSetId="SAF",
                     dataSubsetId="OLD")
        for name, grouping in (("A_N_OLD", "ARM"), ("A_N_OLD_Tot", "TOT"))]
    return data


@pytest.fixture(scope="module")
def within_event():
    return ars.index(within_event_data())


@pytest.fixture(scope="module")
def within_rows(root):
    return toy.run(root, within_event_data())


def within_layout(**keys) -> dict:
    """A header and a groups block by sex under columns.within (the safety set and OLD), with
    its total row and the total column; `keys` added to the block, a key given None taken
    away."""
    block = {"kind": "groups", "grouping": "SEX", **copy.deepcopy(COUNT),
             "analyses": copy.deepcopy(BY_ITEM), "total_row": copy.deepcopy(TOTAL_ROW)}
    block.update(copy.deepcopy(keys))
    for key in [key for key, value in block.items() if value is None]:
        del block[key]
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "total": dict(TOTAL), "within": copy.deepcopy(WITHIN)},
            "rows": [copy.deepcopy(HEADER), block]}


COLUMNS = [("Arm_A", "saf"), ("Arm_A", "old"), ("Arm_B", "saf"), ("Arm_B", "old"),
           ("Arm_C", "saf"), ("Arm_C", "old"), ("Tot_1", "saf"), ("Tot_1", "old")]


def within_ard(event, row: str, group: str, item: str) -> str:
    """The ARD row a cell of the toy's grid under columns.within shows."""
    if row == "TOTAL":
        name = {"saf": "A_N", "old": "A_N_OLD"}[item]
        groups = {}
    else:
        name = {"saf": "A_SEXN", "old": "A_SEXN_OLD"}[item]
        groups = {"SEX": ("id", row)}
    if group == "Tot_1":
        return ard_of(event, name + "_Tot", "M_N_n", TOT=("id", group), **groups)
    return ard_of(event, name, "M_N_n", ARM=("id", group), **groups)


def test_under_within_each_item_shows_its_analysis_and_a_total_row_follows(within_event,
                                                                           within_rows, root):
    built = grid.build(within_event, layout.parse(within_layout()), within_rows)
    assert [column["label"] for column in built["columns"]] == ["Safety", "60+"] * 4
    assert [column.get("spanner") for column in built["columns"]] == [
        "Arm_A", "Arm_A", "Arm_B", "Arm_B", "Arm_C", "Arm_C", "Total", "Total"]
    found = body(built)
    assert [label for label, _, _ in found] == ["Sex_F", "Sex_M", "TOTAL"]
    assert found[0][1] == ["2", "2", "1", "1", "0", "0", "3", "3"]
    assert found[1][1] == ["2", "0", "2", "2", "0", "0", "4", "2"]
    assert found[2][1] == ["4", "2", "3", "3", "0", "0", "7", "5"]
    for label, _, ards in found:
        assert ards == [[within_ard(within_event, label, group, item)] for group, item in COLUMNS]
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    # the count of each arm stands in its first column (real-3), as before
    assert [cell["text"] for cell in header["cells"]] == [
        "(N=4)", "", "(N=3)", "", "(N=0)", "", "(N=7)", ""]
    assert grid.grid_problems(built, root) == []


def test_without_a_total_row_the_groups_rows_stand_alone(within_event, within_rows):
    found = body(grid.build(within_event, layout.parse(within_layout(total_row=None)),
                            within_rows))
    assert [label for label, _, _ in found] == ["Sex_F", "Sex_M"]


def test_a_mock_shell_under_within(within_event):
    found = body(grid.shell(within_event, layout.parse(within_layout())))
    assert [label for label, _, _ in found] == ["Sex_F", "Sex_M", "TOTAL"]
    assert all(texts == ["xx"] * 8 for _, texts, _ in found)


def test_a_data_driven_row_grouping_has_the_values_of_all_the_blocks_analyses(root):
    data = within_event_data(sex_driven=True)
    event = ars.index(data)
    rows = toy.run(root, data)
    found = body(grid.build(event, layout.parse(within_layout()), rows))
    assert [label for label, _, _ in found] == ["F", "M", "TOTAL"]
    assert found[1][1] == ["2", "0", "2", "2", "0", "0", "4", "2"]
    # YOUNG has no woman: the rows are the values of all the block's analyses, F with them,
    # and the cells of F in YOUNG's column have no ARD row; no zero is made up for them (the
    # review of real-3a, F2)
    young = within_layout(analyses=[{"analysis": "A_SEXN_YOUNG", "column": "saf"}, BY_ITEM[1]],
                          total_row=None)
    with pytest.raises(grid.GridError, match="results of the layout are not in the ARD"):
        grid.build(event, layout.parse(young), rows)


def test_the_unplanted_layout_under_within_fits():
    assert problems_of(within_layout(), within_event_data()) == []


@pytest.mark.parametrize(("keys", "message"), [
    ({"analyses": None, "analysis": "A_SEXN"},
     "under columns.within a groups block names its 'analyses', one for each item"),
    ({"analyses": BY_ITEM[:1]}, "analyses: every item of columns.within is the 'column' of one"),
    ({"analyses": [BY_ITEM[0], {**BY_ITEM[1], "column": "saf"}]},
     "analyses: every item of columns.within is the 'column' of one"),
    ({"analyses": [BY_ITEM[0], {**BY_ITEM[1], "column": "all"}]},
     "analyses: every item of columns.within is the 'column' of one"),
    ({"analyses": [BY_ITEM[0], {**BY_ITEM[1], "analysis": "A_SEXN"}]},
     "the analysis 'A_SEXN' is listed twice"),
    ({"analyses": [BY_ITEM[0], {**BY_ITEM[1], "heading": "{group}"}]},
     "lists, for each item of columns.within, an 'analysis' and the item"),
    ({"analyses": []}, "lists, for each item of columns.within, an 'analysis' and the item"),
    ({"analysis": "A_SEXN"}, "names its 'analyses', in place of an 'analysis'"),
    ({"total_row": {"analyses": TOTAL_ROW["analyses"]}}, "total_row: gives its 'label' and"),
    ({"total_row": {**TOTAL_ROW, "analyses": TOTAL_ROW["analyses"][:1]}},
     "total_row: every item of columns.within is the 'column' of one analysis"),
    ({"lead": LEAD}, "under columns.within has no lead row and no extra_rows"),
    ({"extra_rows": NAMED}, "under columns.within has no lead row and no extra_rows"),
    # its `extra` fills the extra columns beside columns.within in each row (K10, S-lab1):
    # tests/unit/test_layout_within_extra.py
])
def test_a_planted_form_under_within_is_refused(keys, message):
    with pytest.raises(layout.LayoutError, match=message):
        layout.parse(within_layout(**keys))


def test_the_keys_of_k6_stand_under_columns_within_only():
    data = within_layout()
    del data["columns"]["within"]
    with pytest.raises(layout.LayoutError, match="names 'analyses' and a 'total_row' under "
                                                 "columns.within only"):
        layout.parse(data)
    data = groups_layout(total_row=TOTAL_ROW)
    with pytest.raises(layout.LayoutError, match="under columns.within only"):
        layout.parse(data)


@pytest.mark.parametrize(("keys", "message"), [
    ({"analyses": [{"analysis": "A_N", "column": "saf"}, BY_ITEM[1]]},
     "analysis 'A_N': a groups block shows an analysis split by the column grouping ARM and "
     "the row grouping SEX, nothing else"),
    ({"analyses": [{"analysis": "A_NONE", "column": "saf"}, BY_ITEM[1]]},
     "analysis 'A_NONE': not in the reporting event"),
    ({"total_row": {**TOTAL_ROW, "analyses": [
        {"analysis": "A_SEXN_YOUNG", "column": "saf"}, TOTAL_ROW["analyses"][1]]}},
     "the total row shows an analysis whose only grouping is the column grouping ARM"),
    ({"total_row": {**TOTAL_ROW, "analyses": [{"analysis": "A_N_OLD", "column": "saf"},
                                              {"analysis": "A_N", "column": "old"}]}},
     "not of the records of the block's analysis in the column 'saf' (A_SEXN)"),
    ({"total_row": {**TOTAL_ROW, "analyses": [{"analysis": "A_NONE", "column": "saf"},
                                              TOTAL_ROW["analyses"][1]]}},
     "total_row, analysis 'A_NONE': not in the reporting event"),
    ({"parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"}}},
     "'M_CAT_n' is not an operation of its method"),
    ({"total_row": {**TOTAL_ROW, "analyses": [{"analysis": "A_AGE", "column": "saf"},
                                              TOTAL_ROW["analyses"][1]]}},
     "total_row, analysis 'A_AGE', part 'n': 'M_N_n' is not an operation of its method"),
    ({"grouping": "SOX"}, "the row grouping 'SOX' is not a grouping of the event"),
    ({"labels": {"Sex_X": "X"}}, "labels: 'Sex_X' is not a group of SEX"),
])
def test_a_planted_analysis_under_within_is_refused(keys, message):
    found = problems_of(within_layout(**keys), within_event_data())
    assert any(message in problem for problem in found), found


def test_each_analysis_of_the_block_and_of_its_total_row_needs_its_twin():
    for twin in ("A_SEXN_OLD_Tot", "A_N_OLD_Tot"):
        data = within_event_data()
        data["analyses"] = [a for a in data["analyses"] if a["id"] != twin]
        found = problems_of(within_layout(), data)
        assert any(f"'{twin}' is not in the reporting event" in problem for problem in found), \
            found


def test_the_analyses_of_the_total_row_belong_to_its_block(within_event):
    """They stand in one block of the body (`block_analyses`; the count under the header may
    stand in the body again, as A_N does here) and the total column shows their twins
    (`in_group_columns`)."""
    block = layout.parse(within_layout()).blocks[1]
    assert layout.block_analyses(block) == {"A_SEXN", "A_SEXN_OLD", "A_N", "A_N_OLD"}
    assert layout.in_group_columns(block, within_event) == {
        "A_SEXN", "A_SEXN_OLD", "A_N", "A_N_OLD"}


# ---- K8: the count of an arm inside its spanner -------------------------------------------


def reference_of(built: dict, **changes) -> dict:
    """A reference grid of the wide reader (format 2) that prints a built grid as it is, the
    count of each group in the spanner over its columns; `changes` replace its keys."""
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    spanners: list[dict] = []
    for number, column in enumerate(built["columns"], start=1):
        if spanners and spanners[-1]["label"] == column.get("spanner"):
            spanners[-1]["columns"][1] = number
        elif column.get("spanner") is not None:
            spanners.append({"label": column["spanner"],
                             "count": header["cells"][number - 1]["text"], "rule": "____",
                             "columns": [number, number]})
    reference = {"reference": 2, "table": "1", "titles": list(built["titles"]),
                 "population": None, "stub": header.get("label"),
                 "columns": [{"label": column["label"], "count": None}
                             for column in built["columns"]],
                 "spanners": spanners,
                 "lines": [{"label": row["label"], "cells": [cell["text"] for cell in row["cells"]]}
                           for row in built["rows"] if row.get("section") != layout.HEADER_SECTION],
                 "footnotes": list(built["footnotes"])}
    reference.update(copy.deepcopy(changes))
    return reference


@pytest.fixture(scope="module")
def within_grid(within_event, within_rows):
    return grid.build(within_event, layout.parse(within_layout()), within_rows)


def test_the_count_in_a_spanner_is_the_count_of_its_first_column(within_grid):
    from specfirst.machine import csr

    found = csr.compare(within_grid, reference_of(within_grid))
    assert found.problems == []
    assert found.differing == {}
    assert len(found.header) == 8 and found.cells == 8 + 3 * 8
    spanners = [text for text in found.texts if text.part.startswith("spanner")]
    assert [text.part for text in spanners] == [f"spanner {n}" for n in range(1, 5)]
    assert all(text.verdict.status == "identical" for text in spanners)


def test_a_count_in_a_spanner_that_differs_is_a_difference_of_its_first_cell(within_grid):
    from specfirst.machine import csr

    reference = reference_of(within_grid)
    reference["spanners"][1]["count"] = "(N=9)"
    found = csr.compare(within_grid, reference)
    assert found.problems == []
    assert found.differing == {"cell:Out_AE/r1/c3": ("(N=3)", "(N=9)")}


def test_a_format_1_grid_prints_its_counts_under_the_columns(within_grid):
    """Without the reader's spanners the counts come from the columns, as before K8."""
    from specfirst.machine import csr

    reference = reference_of(within_grid)
    del reference["spanners"]
    found = csr.compare(within_grid, reference)
    assert found.problems == []
    assert sorted(found.differing) == [f"cell:Out_AE/r1/c{n}" for n in (1, 3, 5, 7)]
    assert not any(text.part.startswith("spanner") for text in found.texts)


def test_a_spanner_label_that_differs_is_a_text_that_differs(within_grid):
    from specfirst.machine import csr

    reference = reference_of(within_grid)
    reference["spanners"][0]["label"] = "Arm X"
    found = csr.compare(within_grid, reference)
    text = next(text for text in found.texts if text.part == "spanner 1")
    assert (text.ours, text.theirs) == ("Arm_A", "Arm X")
    assert text.verdict.status != "identical"


@pytest.mark.parametrize(("change", "message"), [
    (lambda spanners: spanners[0]["columns"].__setitem__(1, 3),
     "spanner 1: the CSR's spans the columns 1 to 3, where the grid has the spanners "
     "['Arm_A', 'Arm_B']"),
    (lambda spanners: spanners.pop(), "column 7: the grid has the spanner 'Total', the CSR none"),
])
def test_a_planted_spanner_is_seen(within_grid, change, message):
    from specfirst.machine import csr

    reference = reference_of(within_grid)
    change(reference["spanners"])
    found = csr.compare(within_grid, reference)
    assert any(message in problem for problem in found.problems), found.problems


def test_a_count_in_the_spanner_and_under_its_column_is_refused(within_grid):
    from specfirst.machine import csr

    reference = reference_of(within_grid)
    reference["columns"][0]["count"] = "(N=4)"
    found = csr.compare(within_grid, reference)
    assert any("spanner 1: the CSR prints a count in the spanner and under its first column"
               in problem for problem in found.problems), found.problems


# ---- K5, for 14-5.0x: the extra cells of a row of an analyses block ----------------------
# The toy's subjects with a treatment-emergent event (A_TEAE): arm A 2 of 4, arm B 2 of 3,
# arm C none; A_TEAE_P compares arms A and B on them (Fisher's exact test, one result).


def any_event_data() -> dict:
    data = event_data()
    data["analyses"].append(toy.analysis("A_TEAE_P", "M_FISHER", "ADAE", "USUBJID",
                                         [("ARM", False)], analysisSetId="SAF",
                                         dataSubsetId="TEAE_AB"))
    return data


@pytest.fixture(scope="module")
def any_event():
    return ars.index(any_event_data())


@pytest.fixture(scope="module")
def any_rows(root):
    return toy.run(root, any_event_data())


def fisher_cell(analysis: str = "A_TEAE_P", column: str = "p") -> dict:
    return {column: {"cell": "{p}", "parts": {"p": {"analysis": analysis,
                                                     "operation": "M_FISHER_p",
                                                     "pattern": "X.XXXX"}}}}


def analyses_layout(*items) -> dict:
    """A header and an analyses block listing `items`, with an extra column of p-values."""
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "extra": [{"id": "p", "label": "p-value"}]},
            "rows": [copy.deepcopy(HEADER),
                     {"kind": "analyses", **copy.deepcopy(CELL), "analyses": list(items)}]}


ANY = {"id": "A_TEAE", "label": "Any event", "extra": fisher_cell()}


def test_a_row_of_an_analyses_block_has_its_own_extra_cells(any_event, any_rows, root):
    parsed = layout.parse(analyses_layout(copy.deepcopy(ANY), "A_AE"))
    assert layout.problems(parsed, any_event) == []
    built = grid.build(any_event, parsed, any_rows)
    found = body(built)
    assert [label for label, _, _ in found] == ["Any event", "With an adverse event"]
    label, texts, ards = found[0]
    assert texts == ["2 ( 50.0)", "2 ( 66.7)", "0 ", "1.0000"]
    assert ards[-1] == [ard_of(any_event, "A_TEAE_P", "M_FISHER_p")]
    assert ards[0] == [ard_of(any_event, "A_TEAE", "M_CAT_n", ARM=("id", "Arm_A")),
                       ard_of(any_event, "A_TEAE", "M_CAT_pct", ARM=("id", "Arm_A"))]
    assert found[1][1][-1] == "" and found[1][2][-1] == []  # a row without extra cells
    assert grid.grid_problems(built, root) == []
    shell = grid.shell(any_event, parsed)
    assert [cell["text"] for cell in shell["rows"][1]["cells"]][-1] == "x.xxxx"
    assert [cell["text"] for cell in shell["rows"][2]["cells"]][-1] == ""


def test_the_extra_cells_of_a_row_stand_in_that_row_only(any_event, any_rows):
    other = {"id": "A_AE", "extra": fisher_cell()}
    found = body(grid.build(any_event, layout.parse(analyses_layout("A_TEAE", other)),
                            any_rows))
    assert found[0][2][-1] == []
    assert found[1][2][-1] == [ard_of(any_event, "A_TEAE_P", "M_FISHER_p")]


def test_the_analysis_of_an_extra_cell_of_a_row_belongs_to_its_block(any_event):
    block = layout.parse(analyses_layout(copy.deepcopy(ANY))).blocks[1]
    assert layout.block_analyses(block) == {"A_TEAE", "A_TEAE_P"}
    assert layout.in_group_columns(block, any_event) == {"A_TEAE"}  # no twin is needed


@pytest.mark.parametrize(("item", "message"), [
    ({**ANY, "extra": "p"}, "rows[1], analysis 'A_TEAE': 'extra' maps an extra column to its "
     "cell"),
    ({**ANY, "extra": {"p": {"cell": "{p}"}}},
     "rows[1], analysis 'A_TEAE', extra 'p': needs a 'cell' template and its 'parts'"),
    ({**ANY, "extra": {"p": {"cell": "{p}", "parts": {"p": {"operation": "M_FISHER_p"}}}}},
     "rows[1], analysis 'A_TEAE', extra 'p', part 'p': a part of a header names its analysis"),
    ({**ANY, "lead": {}}, "rows[1]: an analysis is its ID, or its 'id' with a 'label'"),
])
def test_a_planted_form_of_the_extra_cells_of_a_row_is_refused(item, message):
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(analyses_layout(item))
    assert message in str(caught.value)


@pytest.mark.parametrize(("item", "message"), [
    ({**ANY, "extra": fisher_cell(column="q")},
     "rows[1], analysis 'A_TEAE', extra 'q': not an extra column of the layout"),
    ({**ANY, "extra": fisher_cell("A_NONE")},
     "rows[1], analysis 'A_TEAE', extra 'p', part 'p': the analysis 'A_NONE' is not in the "
     "reporting event"),
    ({**ANY, "extra": fisher_cell("A_SOC_P")},
     "rows[1], analysis 'A_TEAE', extra 'p', part 'p': the analysis 'A_SOC_P' must have the "
     "groupings ARM (compared)"),
    ({**ANY, "extra": {"p": {"cell": "{p}", "parts": {"p": {
        "analysis": "A_TEAE_P", "operation": "M_CAT_n"}}}}},
     "rows[1], analysis 'A_TEAE', extra 'p', part 'p': 'M_CAT_n' is not an operation of its "
     "method"),
])
def test_a_planted_extra_cell_of_a_row_is_refused(any_event, item, message):
    found = layout.problems(layout.parse(analyses_layout(item)), any_event)
    assert any(message in problem for problem in found), found


# ---- K1: statistics as columns -------------------------------------------------------------
# The toy's ages of the safety set by arm and sex (worked out by hand): arm A F 61, 70 (mean
# 65.5), M 55 (S4 has no age); arm B F 64, M 72, 80 (mean 76.0); arm C none.


def stats_event_data() -> dict:
    data = event_data()
    data["analyses"] += [
        toy.analysis("A_AGE_AS", "M_CONT", "ADSL", "AGE", [("ARM", True), ("SEX", True)],
                     analysisSetId="SAF"),
        toy.analysis("A_AGE_AS2", "M_CONT", "ADSL", "AGE", [("SEX", True), ("ARM", True)],
                     analysisSetId="SAF"),
        toy.analysis("A_AGE_S", "M_CONT", "ADSL", "AGE", [("SEX", True)], analysisSetId="SAF"),
    ]
    return data


@pytest.fixture(scope="module")
def stats_event():
    return ars.index(stats_event_data())


@pytest.fixture(scope="module")
def stats_rows(root):
    return toy.run(root, stats_event_data())


def stat(analysis: str, operation: str, pattern: str) -> dict:
    return {"analysis": analysis, "operation": operation, "pattern": pattern}


def stats_layout(**keys) -> dict:
    """Two statistics of one analysis by arm and sex, and two of another under a spanner,
    which skips the rows of the women; `keys` added to the block."""
    block = {"kind": "group_rows", "by": ["ARM", "SEX"],
             "cells": {"n": stat("A_AGE_AS", "M_CONT_n", "XX"),
                       "mean": stat("A_AGE_AS", "M_CONT_mean", "XX.X"),
                       "n2": stat("A_AGE_AS2", "M_CONT_n", "XX"),
                       "mean2": stat("A_AGE_AS2", "M_CONT_mean", "XX.X")},
             "skip": {"A_AGE_AS2": ["Sex_F"]}}
    block.update(copy.deepcopy(keys))
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"statistics": [{"id": "n", "label": "n"}, {"id": "mean", "label": "Mean"},
                                       {"id": "n2", "label": "n", "spanner": "Again"},
                                       {"id": "mean2", "label": "Mean", "spanner": "Again"}]},
            "rows": [{"kind": "header", "label": ""}, block]}


def sectioned(built: dict) -> list[tuple[str, str, list[str]]]:
    return [(row.get("section"), row["label"], [cell["text"] for cell in row["cells"]])
            for row in built["rows"] if row.get("section") != layout.HEADER_SECTION]


def test_statistics_as_columns(stats_event, stats_rows, root):
    parsed = layout.parse(stats_layout())
    assert layout.problems(parsed, stats_event) == []
    built = grid.build(stats_event, parsed, stats_rows)
    assert [(column["label"], column.get("spanner")) for column in built["columns"]] == [
        ("n", None), ("Mean", None), ("n", "Again"), ("Mean", "Again")]
    header = [row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION]
    assert len(header) == 1 and [cell["text"] for cell in header[0]["cells"]] == [""] * 4
    assert all(cell["ard"] == [] for cell in header[0]["cells"])
    assert sectioned(built) == [
        ("Arm_A", "Sex_F", ["2", "65.5", "", ""]), ("Arm_A", "Sex_M", ["1", "55.0", "1", "55.0"]),
        ("Arm_B", "Sex_F", ["1", "64.0", "", ""]), ("Arm_B", "Sex_M", ["2", "76.0", "2", "76.0"]),
        ("Arm_C", "Sex_F", ["0", "", "", ""]), ("Arm_C", "Sex_M", ["0", "", "0", ""])]
    row = next(row for row in built["rows"] if row.get("section") == "Arm_B"
               and row["label"] == "Sex_M")
    groups = {"ARM": ("id", "Arm_B"), "SEX": ("id", "Sex_M")}
    assert [cell["ard"] for cell in row["cells"]] == [
        [ard_of(stats_event, "A_AGE_AS", "M_CONT_n", **groups)],
        [ard_of(stats_event, "A_AGE_AS", "M_CONT_mean", **groups)],
        [ard_of(stats_event, "A_AGE_AS2", "M_CONT_n", **groups)],
        [ard_of(stats_event, "A_AGE_AS2", "M_CONT_mean", **groups)]]
    assert grid.grid_problems(built, root) == []


def test_a_mock_shell_of_statistics_as_columns(stats_event):
    shell = grid.shell(stats_event, layout.parse(stats_layout()))
    found = sectioned(shell)
    assert [(section, label) for section, label, _ in found] == [
        (arm, sex) for arm in ("Arm_A", "Arm_B", "Arm_C") for sex in ("Sex_F", "Sex_M")]
    assert found[0][2] == ["xx", "xx.x", "", ""] and found[1][2] == ["xx", "xx.x"] * 2


def test_statistics_as_columns_by_one_grouping_with_labels(stats_event, stats_rows):
    data = stats_layout(by=["SEX"], section="Age", labels={"Sex_F": "Female"},
                        cells={"n": stat("A_AGE_S", "M_CONT_n", "XX"),
                               "mean": stat("A_AGE_S", "M_CONT_mean", "XX.X"),
                               "n2": stat("A_AGE_S", "M_CONT_n", "XX"),
                               "mean2": stat("A_AGE_S", "M_CONT_mean", "XX.XX")}, skip={})
    built = grid.build(stats_event, layout.parse(data), stats_rows)
    # F 61, 70, 64 (65.0); M 55, 72, 80 (69.0)
    assert sectioned(built) == [("Age", "Female", ["3", "65.0", "3", "65.00"]),
                                ("Age", "Sex_M", ["3", "69.0", "3", "69.00"])]


def test_the_analyses_of_statistics_as_columns_belong_to_their_block(stats_event):
    block = layout.parse(stats_layout()).blocks[1]
    assert layout.block_analyses(block) == {"A_AGE_AS", "A_AGE_AS2"}
    assert layout.in_group_columns(block, stats_event) == set()


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d["columns"].update(grouping="ARM"),
     "'columns' names its 'grouping' or its 'statistics', not both"),
    (lambda d: d["columns"]["statistics"].append({"id": "n", "label": "n"}),
     "columns.statistics: an id is listed twice"),
    (lambda d: d["columns"]["statistics"].append({"id": "x"}),
     "columns.statistics[4]: a column of statistics has an 'id' (a name) and a 'label', and "
     "may have a 'spanner'"),
    (lambda d: d["columns"]["statistics"].clear(), "columns.statistics: lists no column"),
    (lambda d: d["columns"].update(total=dict(TOTAL)),
     "columns: a layout with 'statistics' has no total, extra or within columns"),
    # an extra column beside the statistics (the final review of real-4, L3)
    (lambda d: d["columns"].update(extra=[{"id": "p", "label": "p-value"}]),
     "columns: a layout with 'statistics' has no total, extra or within columns"),
    # the keys of a column grouping beside the statistics (the final review, L2)
    (lambda d: d["columns"].update(labels={"Arm_A": "A"}),
     "columns: a layout with 'statistics' has no labels, values or order, the keys of a "
     "column grouping"),
    (lambda d: d["columns"].update(values=["Arm_A", "Arm_B"]),
     "columns: a layout with 'statistics' has no labels, values or order, the keys of a "
     "column grouping"),
    (lambda d: d["columns"].update(order="alphabetical"),
     "columns: a layout with 'statistics' has no labels, values or order, the keys of a "
     "column grouping"),
    # a cell of an item (K2's form) under the statistics (the final review, L5)
    (lambda d: d["rows"][1]["cells"].update(n={"analysis": "A_AGE_AS", "cell": "{n}", "parts": {
        "n": {"operation": "M_CONT_n", "pattern": "XX"}}}),
     "rows[1], cell 'n': under columns.statistics a cell names its 'analysis' and "
     "'operation', and may have a 'pattern' and a row grouping 'at'"),
    (lambda d: d["rows"].append({"kind": "analyses", **copy.deepcopy(CELL),
                                 "analyses": ["A_TEAE"]}),
     "a layout with 'statistics' columns has header and group_rows blocks only"),
    (lambda d: d["rows"][0].update(cell="{N}", parts=copy.deepcopy(HEADER["parts"])),
     "rows[0]: under columns.statistics a header block has a label only, its cells empty"),
    (lambda d: d["rows"][1].update(by=["ARM", "SEX", "SOC", "PT", "TOT"]),
     "rows[1]: names one to four row groupings ('by')"),
    (lambda d: d["rows"][1]["cells"].pop("mean2"),
     "rows[1]: every column of columns.statistics has its cell: mean2"),
    (lambda d: d["rows"][1]["cells"].update(other=stat("A_AGE_AS", "M_CONT_n", "XX")),
     "rows[1], cell 'other': not a column of columns.statistics"),
    (lambda d: d["rows"][1]["cells"].update(n={"analysis": "A_AGE_AS"}),
     "rows[1], cell 'n': names its 'analysis' and 'operation', and may have a 'pattern' "
     "and a row grouping 'at'"),
    (lambda d: d["rows"][1].update(skip={"A_AGE_AS2": "Sex_F"}),
     "rows[1]: 'skip' maps an analysis of the block to the groups it has no rows for"),
])
def test_a_planted_form_of_statistics_as_columns_is_refused(change, message):
    data = stats_layout()
    change(data)
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(data)
    assert message in str(caught.value)


def test_the_keys_of_k1_stand_under_columns_statistics_only():
    """Or under columns.within (real-4, K2; tests/unit/test_layout_lab.py)."""
    data = groups_layout()
    data["rows"].append({"kind": "group_rows", "by": ["SEX"],
                         "cells": {"n": stat("A_AGE_S", "M_CONT_n", "XX")}})
    with pytest.raises(layout.LayoutError, match="rows\\[2\\]: a group_rows block stands under "
                       "columns.statistics or columns.within only \\(real-4, K1, K2\\)"):
        layout.parse(data)
    plain = groups_layout()
    plain["rows"][0] = {"kind": "header", "label": ""}
    with pytest.raises(layout.LayoutError, match="rows\\[0\\]: needs a 'cell' template and its "
                       "'parts'"):
        layout.parse(plain)


@pytest.mark.parametrize(("keys", "message"), [
    ({"by": ["ARM", "AGEGR"]}, "rows[1]: the row grouping 'AGEGR' is not a grouping of the event"),
    ({"by": ["ARM", "SOC"]}, "rows[1]: the row grouping 'SOC' is data-driven; group_rows lists "
     "the groups of its row groupings"),
    ({"labels": {"Sex_X": "X"}}, "rows[1]: labels: 'Sex_X' is not a group of ARM or SEX"),
    ({"cells": {"n": stat("A_NONE", "M_CONT_n", "XX"),
                "mean": stat("A_AGE_AS", "M_CONT_mean", "XX.X"),
                "n2": stat("A_AGE_AS2", "M_CONT_n", "XX"),
                "mean2": stat("A_AGE_AS2", "M_CONT_mean", "XX.X")}},
     "rows[1], cell 'n': the analysis 'A_NONE' is not in the reporting event"),
    ({"cells": {"n": stat("A_AGE", "M_CONT_n", "XX"),
                "mean": stat("A_AGE_AS", "M_CONT_mean", "XX.X"),
                "n2": stat("A_AGE_AS2", "M_CONT_n", "XX"),
                "mean2": stat("A_AGE_AS2", "M_CONT_mean", "XX.X")}},
     "rows[1], cell 'n': the analysis 'A_AGE' must be split by the row groupings ARM and SEX "
     "and nothing else"),
    ({"cells": {"n": stat("A_AGE_AS", "M_CAT_n", "XX"),
                "mean": stat("A_AGE_AS", "M_CONT_mean", "XX.X"),
                "n2": stat("A_AGE_AS2", "M_CONT_n", "XX"),
                "mean2": stat("A_AGE_AS2", "M_CONT_mean", "XX.X")}},
     "rows[1], cell 'n', analysis 'A_AGE_AS': 'M_CAT_n' is not an operation of its method"),
    ({"skip": {"A_AGE": ["Sex_F"]}}, "rows[1]: skip: 'A_AGE' is not an analysis of the block"),
    ({"skip": {"A_AGE_AS2": ["Sex_X"]}},
     "rows[1]: skip: 'Sex_X' is not a group of ARM or SEX"),
])
def test_a_planted_analysis_of_statistics_as_columns_is_refused(stats_event, keys, message):
    found = layout.problems(layout.parse(stats_layout(**keys)), stats_event)
    assert any(message in problem for problem in found), found


def stats_reference(built: dict, **changes) -> dict:
    """A page of the wide reader that prints a grid of statistics as columns as the CSR's
    14-3.10 does: no counts under the column labels, and each section's heading on the line
    of its first row, left of its label."""
    reference = reference_of(built)
    lines, seen = [], set()
    for row in built["rows"]:
        if row.get("section") == layout.HEADER_SECTION:
            continue
        label = row["label"]
        if row["section"] not in seen:
            seen.add(row["section"])
            label = f"{row['section']} {label}"
        lines.append({"label": label, "cells": [cell["text"] for cell in row["cells"]]})
    reference["lines"] = lines
    reference.update(copy.deepcopy(changes))
    return reference


def test_statistics_as_columns_against_a_page(stats_event, stats_rows):
    from specfirst.machine import csr

    built = grid.build(stats_event, layout.parse(stats_layout()), stats_rows)
    reference = stats_reference(built)
    assert reference["spanners"] == [{"label": "Again", "count": "", "rule": "____",
                                      "columns": [3, 4]}]
    found = csr.compare(built, reference)
    assert found.problems == [] and found.joined == 3
    assert found.equal == found.cells and not found.differing


def test_a_spanner_whose_text_stands_in_its_rule(stats_event, stats_rows):
    """14-3.10 prints its spanner as a rule with words, "---Change from baseline---": the
    reader keeps it as the spanner's rule, without a label, and the comparison reads the
    words of the rule as the label."""
    from specfirst.machine import csr

    built = grid.build(stats_event, layout.parse(stats_layout()), stats_rows)
    reference = stats_reference(built)
    reference["spanners"][0].update(label=None, count=None, rule="---Again---")
    found = csr.compare(built, reference)
    assert found.problems == []
    text = next(text for text in found.texts if text.part == "spanner 1")
    assert (text.ours, text.theirs) == ("Again", "Again")
    reference["spanners"][0]["rule"] = "---Other---"
    text = next(text for text in csr.compare(built, reference).texts
                if text.part == "spanner 1")
    assert (text.ours, text.theirs) == ("Again", "Other")


# ---- K4, third part: the levels of a stub, the count in it, labels that wrap -------------
# 14-7.01 to 14-7.03 print a measure, a position, an arm with its N and a time in the stub,
# each level on the line of the first row under it, and a label that does not fit goes on
# to a line without cells. The toy: sex, then arm with its count, then an age group. Ages of
# the safety set (worked out by hand): F: arm A 61 (low), 70 (high); arm B 64 (low); M: arm
# A 55 (low; S4 has none); arm B 72, 80 (high). The arms' counts: A 4, B 3, C 0.


def stub_event_data() -> dict:
    data = stats_event_data()
    data["analysisGroupings"].append({
        "id": "AGEG", "name": "Age group", "groupingDataset": "ADSL", "groupingVariable": "AGE",
        "dataDriven": False, "groups": [
            {"id": "Age_Lo", "name": "Age_Lo", **toy.condition("ADSL", "AGE", "LT", "65")},
            {"id": "Age_Hi", "name": "Age_Hi", **toy.condition("ADSL", "AGE", "GE", "65")}]})
    data["analyses"] += [
        toy.analysis("A_AGE_SAG", "M_CONT", "ADSL", "AGE",
                     [("SEX", True), ("ARM", True), ("AGEG", True)], analysisSetId="SAF"),
        toy.analysis("A_AGE_AG", "M_CONT", "ADSL", "AGE", [("ARM", True), ("AGEG", True)],
                     analysisSetId="SAF"),
        toy.analysis("A_N_SA", "M_N", "ADSL", "USUBJID", [("SEX", True), ("ARM", True)],
                     analysisSetId="SAF"),
        toy.analysis("A_AGE_SGAT", "M_CONT", "ADSL", "AGE",
                     [("SEX", True), ("AGEG", True), ("ARM", True), ("TOT", True)],
                     analysisSetId="SAF"),
    ]
    return data


@pytest.fixture(scope="module")
def stub_event():
    return ars.index(stub_event_data())


@pytest.fixture(scope="module")
def stub_rows(root):
    return toy.run(root, stub_event_data())


def stub_layout(**keys) -> dict:
    """The count of each arm in the stub, on the arm's line; n and mean by sex, arm and age
    group; `keys` added to the block."""
    block = {"kind": "group_rows", "by": ["SEX", "ARM", "AGEG"],
             "cells": {"N": {**stat("A_SEX_N", "M_N_n", "XX"), "at": "ARM"},
                       "n": stat("A_AGE_SAG", "M_CONT_n", "XX"),
                       "mean": stat("A_AGE_SAG", "M_CONT_mean", "XX.X")}}
    block.update(copy.deepcopy(keys))
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"statistics": [{"id": "N", "label": "N"}, {"id": "n", "label": "n"},
                                       {"id": "mean", "label": "Mean"}]},
            "rows": [{"kind": "header", "label": "Sex Arm N Age"}, block]}


def stubbed(built: dict) -> list[tuple[str, str, int, list[str]]]:
    return [(row.get("section"), row["label"], row.get("indent", 0),
             [cell["text"] for cell in row["cells"]])
            for row in built["rows"] if row.get("section") != layout.HEADER_SECTION]


def arm_rows(section: str, arm: str, count: str, low: list[str], high: list[str]) -> list:
    return [(section, arm, 0, [count, "", ""]), (section, "Age_Lo", 1, ["", *low]),
            (section, "Age_Hi", 1, ["", *high])]


NONE = ["0", ""]
STUB_ROWS = (arm_rows("Sex_F", "Arm_A", "4", ["1", "61.0"], ["1", "70.0"])
             + arm_rows("Sex_F", "Arm_B", "3", ["1", "64.0"], NONE)
             + arm_rows("Sex_F", "Arm_C", "0", NONE, NONE)
             + arm_rows("Sex_M", "Arm_A", "4", ["1", "55.0"], NONE)
             + arm_rows("Sex_M", "Arm_B", "3", NONE, ["2", "76.0"])
             + arm_rows("Sex_M", "Arm_C", "0", NONE, NONE))


def test_the_levels_of_a_stub(stub_event, stub_rows, root):
    parsed = layout.parse(stub_layout())
    assert layout.problems(parsed, stub_event) == []
    built = grid.build(stub_event, parsed, stub_rows)
    assert [column["label"] for column in built["columns"]] == ["N", "n", "Mean"]
    assert stubbed(built) == STUB_ROWS
    rows = [row for row in built["rows"] if row.get("section") == "Sex_M"]
    assert rows[3]["label"] == "Arm_B" and [cell["ard"] for cell in rows[3]["cells"]] == [
        [ard_of(stub_event, "A_SEX_N", "M_N_n", ARM=("id", "Arm_B"))], [], []]
    groups = {"SEX": ("id", "Sex_M"), "ARM": ("id", "Arm_B"), "AGEG": ("id", "Age_Hi")}
    assert [cell["ard"] for cell in rows[5]["cells"]] == [
        [], [ard_of(stub_event, "A_AGE_SAG", "M_CONT_n", **groups)],
        [ard_of(stub_event, "A_AGE_SAG", "M_CONT_mean", **groups)]]
    assert grid.grid_problems(built, root) == []
    assert layout.block_analyses(parsed.blocks[1]) == {"A_SEX_N", "A_AGE_SAG"}


def test_a_count_in_the_stub_by_more_than_one_level(stub_event, stub_rows):
    built = grid.build(stub_event, layout.parse(stub_layout(cells={
        "N": {**stat("A_N_SA", "M_N_n", "XX"), "at": "ARM"},
        "n": stat("A_AGE_SAG", "M_CONT_n", "XX"),
        "mean": stat("A_AGE_SAG", "M_CONT_mean", "XX.X")})), stub_rows)
    # F: arm A 2, arm B 1; M: arm A 2, arm B 2
    assert [texts[0] for _, label, _, texts in stubbed(built) if label.startswith("Arm")] == [
        "2", "1", "0", "2", "2", "0"]


def test_a_section_of_text_above_levels_and_the_groups_a_block_lists(stub_event, stub_rows):
    """14-7.03: the measure is the block's text, the arm a level with its count, and a block
    of the change from baseline lists the later visits only."""
    data = stub_layout(by=["ARM", "AGEG"], section="Age", only={"AGEG": ["Age_Hi"]},
                       labels={"Arm_A": "Arm A"},
                       cells={"N": {**stat("A_SEX_N", "M_N_n", "XX"), "at": "ARM"},
                              "n": stat("A_AGE_AG", "M_CONT_n", "XX"),
                              "mean": stat("A_AGE_AG", "M_CONT_mean", "XX.X")})
    parsed = layout.parse(data)
    built = grid.build(stub_event, parsed, stub_rows)
    assert stubbed(built) == [("Age", "Arm A", 0, ["4", "", ""]),
                              ("Age", "Age_Hi", 1, ["", "1", "70.0"]),
                              ("Age", "Arm_B", 0, ["3", "", ""]),
                              ("Age", "Age_Hi", 1, ["", "2", "76.0"]),
                              ("Age", "Arm_C", 0, ["0", "", ""]),
                              ("Age", "Age_Hi", 1, ["", "0", ""])]
    shell = grid.shell(stub_event, parsed)
    assert [texts for _, _, _, texts in stubbed(shell)][:2] == [["xx", "", ""],
                                                                 ["", "xx", "xx.x"]]


def test_the_levels_of_a_stub_with_four_row_groupings(stub_event, stub_rows):
    """Two levels of heading rows under the section, as 14-7.01's position and arm."""
    data = stub_layout(by=["SEX", "AGEG", "ARM", "TOT"], only={"SEX": ["Sex_M"]},
                       cells={"N": {**stat("A_SEX_N", "M_N_n", "XX"), "at": "ARM"},
                              "n": stat("A_AGE_SGAT", "M_CONT_n", "XX"),
                              "mean": stat("A_AGE_SGAT", "M_CONT_mean", "XX.X")})
    built = grid.build(stub_event, layout.parse(data), stub_rows)
    found = stubbed(built)
    assert [(label, indent) for _, label, indent, _ in found[:4]] == [
        ("Age_Lo", 0), ("Arm_A", 1), ("Total", 2), ("Arm_B", 1)]
    assert found[1][3] == ["4", "", ""] and found[2][3] == ["", "1", "55.0"]


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d["rows"][1]["cells"]["N"].update(at="AGEG"),
     "rows[1], cell 'N': 'at' names a row grouping of the block that gives heading rows: one "
     "above the last, and not the one that gives the section"),
    (lambda d: d["rows"][1]["cells"]["N"].update(at="SEX"),
     "rows[1], cell 'N': 'at' names a row grouping of the block that gives heading rows"),
    (lambda d: d["rows"][1]["cells"]["N"].update(at="PT"),
     "rows[1], cell 'N': 'at' names a row grouping of the block that gives heading rows"),
    (lambda d: d["rows"][1]["cells"]["N"].update(at=["ARM"]),
     "rows[1], cell 'N': 'at' names a row grouping of the block that gives heading rows"),
    (lambda d: d["columns"]["statistics"].reverse(),
     "rows[1]: a column whose cell stands on heading rows ('at') comes before the others in "
     "columns.statistics: N"),
    (lambda d: d["rows"][1].update(only={"AGEG": "Age_Hi"}),
     "rows[1]: 'only' maps a row grouping of the block to the groups it lists"),
    (lambda d: d["rows"][1].update(only={"PT": ["Age_Hi"]}),
     "rows[1]: 'only' maps a row grouping of the block to the groups it lists"),
    (lambda d: d["rows"][1].update(section=["Age"]), "rows[1]: 'section' is text"),
])
def test_a_planted_form_of_the_levels_of_a_stub_is_refused(change, message):
    data = stub_layout()
    change(data)
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(data)
    assert message in str(caught.value)


@pytest.mark.parametrize(("keys", "message"), [
    ({"cells": {"N": {**stat("A_AGE_SAG", "M_CONT_n", "XX"), "at": "ARM"},
                "n": stat("A_AGE_SAG", "M_CONT_n", "XX"),
                "mean": stat("A_AGE_SAG", "M_CONT_mean", "XX.X")}},
     "rows[1], cell 'N': the analysis 'A_AGE_SAG' must be split by ARM, and by none, some or "
     "all of the row groupings above it, and nothing else"),
    ({"cells": {"N": {**stat("A_AGE_S", "M_CONT_n", "XX"), "at": "ARM"},
                "n": stat("A_AGE_SAG", "M_CONT_n", "XX"),
                "mean": stat("A_AGE_SAG", "M_CONT_mean", "XX.X")}},
     "rows[1], cell 'N': the analysis 'A_AGE_S' must be split by ARM"),
    ({"only": {"AGEG": ["Sex_F"]}}, "rows[1]: only: 'Sex_F' is not a group of AGEG"),
])
def test_a_planted_analysis_of_the_levels_of_a_stub_is_refused(stub_event, keys, message):
    found = layout.problems(layout.parse(stub_layout(**keys)), stub_event)
    assert any(message in problem for problem in found), found


def levels_reference(built: dict, lines: list[tuple[str, list | None]], **changes) -> dict:
    """A page of the wide reader as 14-7.01 prints the grid: the N column in the stub, so
    two columns; `lines` the stub of each line and its cells (None: a line without cells)."""
    reference = reference_of(built)
    reference.update(stub="Sex Arm N Age", spanners=[],
                     columns=[{"label": "n", "count": None}, {"label": "Mean", "count": None}],
                     lines=[{"label": label, "cells": cells} for label, cells in lines])
    reference.update(copy.deepcopy(changes))
    return reference


def printed(built: dict, labels: dict[str, str] | None = None,
            wraps: dict[str, tuple[str, str]] | None = None) -> list[tuple[str, list | None]]:
    """The lines of the CSR's print of a grid of stub levels: each heading and heading row
    on the line of the first row under it, the count after its arm; a label in `wraps` goes
    on with its second part on a line of its own after the row's line."""
    labels, wraps = labels or {}, wraps or {}
    lines, pending, rest, section = [], [], [], None
    for row in built["rows"]:
        if row.get("section") == layout.HEADER_SECTION:
            continue
        if row["section"] != section:
            section = row["section"]
            pending.append(section)
        texts = [cell["text"] for cell in row["cells"]]
        if not any(texts[1:]):
            pending += [row["label"], texts[0]]
            continue
        words = []
        for text in [*pending, row["label"]]:
            first, second = wraps.get(text, (text, ""))
            words.append(first)
            if second:
                rest.append(second)
        lines.append((" ".join(word for word in words if word),
                      [text or None for text in texts[1:]]))
        if rest:
            lines.append((" ".join(rest), None))
        pending, rest = [], []
    return lines


@pytest.fixture(scope="module")
def levels_grid(stub_event, stub_rows):
    return grid.build(stub_event, layout.parse(stub_layout()), stub_rows)


def test_the_levels_of_a_stub_against_a_page(levels_grid):
    from specfirst.machine import csr

    lines = printed(levels_grid)
    assert lines[:3] == [("Sex_F Arm_A 4 Age_Lo", ["1", "61.0"]), ("Age_Hi", ["1", "70.0"]),
                         ("Arm_B 3 Age_Lo", ["1", "64.0"])]
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert found.problems == [], found.problems
    assert found.equal == found.cells and not found.differing
    # 2 section headings and 6 arms on the line of the first row under them
    assert (found.joined, found.stacked, found.continued) == (0, 8, 0)
    assert len(found.seen) == found.cells == 3 + 18 * 3


def test_a_label_of_the_stub_that_wraps(levels_grid):
    from specfirst.machine import csr

    wraps = {"Sex_F": ("Sex", "_F"), "Arm_B": ("Ar", "m_B")}
    lines = printed(levels_grid, wraps=wraps)
    assert lines[:2] == [("Sex Arm_A 4 Age_Lo", ["1", "61.0"]), ("_F", None)]
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert found.problems == [] and not found.differing
    assert (found.stacked, found.continued) == (8, 3)


def test_a_count_in_the_stub_that_differs_is_a_difference_of_its_cell(levels_grid):
    from specfirst.machine import csr

    lines = printed(levels_grid)
    lines[2] = ("Arm_B 5 Age_Lo", lines[2][1])
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert found.problems == []
    arm_b = next(row for row in levels_grid["rows"] if row["label"] == "Arm_B")
    assert found.differing == {arm_b["cells"][0]["id"]: ("3", "5")}


@pytest.mark.parametrize(("change", "message"), [
    (lambda lines: lines.__setitem__(0, ("Arm_A Sex_F 4 Age_Lo", lines[0][1])),
     "line 1: the grid has the heading 'Sex_F'"),
    (lambda lines: lines.__setitem__(0, ("Sex_F Arm_A Age_Lo", lines[0][1])),
     "line 1: the grid has the heading 'Sex_F'"),
    (lambda lines: lines.__setitem__(1, ("Age_Hi", None)),
     "line 2: the CSR's 'Age_Hi' is a heading, the grid's a row"),
    (lambda lines: lines.insert(1, ("Sex_F", None)),
     "line 2: the grid has the row 'Age_Hi', the CSR 'Sex_F'"),
])
def test_a_planted_page_of_stub_levels_is_seen(levels_grid, change, message):
    from specfirst.machine import csr

    lines = printed(levels_grid)
    change(lines)
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert any(message in problem for problem in found.problems), found.problems


# The final review of real-4, C4 (ADR-003, item 11, K4): each level of the stub stands on
# the line of the first row under it. A text of the stub begins on the line of its cells;
# only a label too long for its column goes on to the next line. A heading printed below its
# first row, or a level under its row's label, is another structure, on any page.
def _format1_grid(lines: list[tuple[str, str, str]]) -> dict:
    rows = [{"section": layout.HEADER_SECTION, "label": "",
             "cells": [{"id": "h1", "text": "(N=10)"}]}]
    rows += [{"section": section, "label": label, "cells": [{"id": f"x{number}", "text": text}]}
             for number, (section, label, text) in enumerate(lines, start=1)]
    return {"output_id": "Out1", "titles": ["T"], "footnotes": [],
            "columns": [{"label": "Placebo"}], "rows": rows}


def _format1_page(lines: list[tuple[str, list | None]]) -> dict:
    return {"table": "9-9.99", "titles": ["T"], "footnotes": [], "stub": "",
            "columns": [{"label": "Placebo", "count": "(N=10)"}],
            "lines": [{"label": label, "cells": cells} for label, cells in lines]}


@pytest.mark.parametrize(("rows", "lines", "fails"), [
    # a heading printed below the first row under it
    ([("A", "r1", "1"), ("A", "r2", "2")], [("r1", ["1"]), ("A", None), ("r2", ["2"])], True),
    # a level printed under its row's label
    ([("Systolic", "Standing", "1")], [("Standing", ["1"]), ("Systolic", None)], True),
    # the same structure (the control)
    ([("A", "r1", "1"), ("A", "r2", "2")], [("A", None), ("r1", ["1"]), ("r2", ["2"])],
     False),
])
def test_a_stub_text_that_begins_below_its_line_of_cells_on_a_page_of_format_1(rows, lines,
                                                                              fails):
    from specfirst.machine import csr

    found = csr.compare(_format1_grid(rows), _format1_page(lines))
    assert bool(found.problems) == fails, found.problems


def test_a_heading_printed_below_its_first_row_on_a_page_of_the_wide_reader(levels_grid):
    from specfirst.machine import csr

    lines = printed(levels_grid)
    assert lines[0][0] == "Sex_F Arm_A 4 Age_Lo"
    lines[0:1] = [("Age_Lo", lines[0][1]), ("Sex_F Arm_A 4", None)]
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert found.problems, "a heading printed below its first row was taken"
    lines = printed(levels_grid)
    lines[0:1] = [("Sex_F Age_Lo", lines[0][1]), ("Arm_A 4", None)]
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert found.problems, "a level printed under its row's label was taken"


def test_a_count_column_not_in_the_stub_of_the_page_is_refused(levels_grid):
    from specfirst.machine import csr

    message = "the grid has 3 columns, the CSR 2: ['N', 'n', 'Mean'] against ['n', 'Mean']"
    reference = levels_reference(levels_grid, printed(levels_grid), stub="Sex Arm Age")
    assert csr.compare(levels_grid, reference).problems == [message]
    # a page of refcheck's parse (format 1) has no stub columns
    reference = levels_reference(levels_grid, printed(levels_grid))
    del reference["spanners"]
    assert csr.compare(levels_grid, reference).problems == [message]


def test_a_wrapped_label_is_read_only_where_the_row_needs_it(levels_grid):
    """A line without cells after a row stands for itself where the row's line is whole: a
    heading of its own (14-6.01 prints its parameters so)."""
    from specfirst.machine import csr

    lines = printed(levels_grid)
    lines.insert(1, ("extra", None))
    found = csr.compare(levels_grid, levels_reference(levels_grid, lines))
    assert found.continued == 0
    assert "line 2: the grid has the row 'Age_Hi', the CSR 'extra'" in found.problems


# ---- K3: column sets ------------------------------------------------------------------------
# 14-4.01 prints the arms twice, each time those of another analysis set under its spanner,
# each column with its own count. The toy's women (an analysis set of their own, FEM; worked
# out by hand): arm A S1 61, S2 70 (n 2, mean 65.5), arm B S5 64, arm C none. The safety
# set: arm A 61, 70, 55 (n 3, mean 62.0; S4 has no age), arm B 64, 72, 80 (n 3, mean 72.0).


def sets_event_data() -> dict:
    data = event_data()
    data["analysisSets"].append({"id": "FEM", "name": "Women",
                                 **toy.condition("ADSL", "SEX", "EQ", "F")})
    data["analyses"] += [
        toy.analysis("A_N_F", "M_N", "ADSL", "USUBJID", [("ARM", True)], analysisSetId="FEM"),
        toy.analysis("A_AGE_F", "M_CONT", "ADSL", "AGE", [("ARM", True)],
                     analysisSetId="FEM"),
        toy.analysis("A_N_W", "M_N", "ADSL", "USUBJID", [("ARM", True)], analysisSetId="FEM"),
        toy.analysis("A_AGE_W", "M_CONT", "ADSL", "AGE", [("SEX", True)],
                     analysisSetId="FEM"),
    ]
    return data


@pytest.fixture(scope="module")
def sets_event():
    return ars.index(sets_event_data())


@pytest.fixture(scope="module")
def sets_rows(root):
    return toy.run(root, sets_event_data())


SETS = [{"id": "fem", "label": "Women", "suffix": "_F"},
        {"id": "saf", "label": "Safety", "suffix": ""}]
AGE_ROWS = [{"label": "n", "cell": "{n}", "parts": {"n": {"operation": "M_CONT_n",
                                                          "pattern": "XX"}}},
            {"label": "Mean", "cell": "{m}", "parts": {"m": {"operation": "M_CONT_mean",
                                                             "pattern": "XX.X"}}}]


def sets_layout(sets: list | None = None, **columns) -> dict:
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "labels": {"Arm_A": "A"},
                        "sets": copy.deepcopy(SETS if sets is None else sets), **columns},
            "rows": [copy.deepcopy(HEADER), {"kind": "statistics", "analysis": "A_AGE",
                                             "section": "Age", "rows": copy.deepcopy(AGE_ROWS)}]}


def test_a_sets_twin_of_another_method_is_refused():
    """The final review of real-4, L1 (ADR-003, point 12): a column set's twin is the
    analysis shown, split the same way on the set's records, so of its method too, as the
    total column's twin is. A_AGE_M is split as A_AGE is, but counts subjects."""
    event_data = sets_event_data()
    event_data["analyses"] += [
        toy.analysis("A_N_M", "M_N", "ADSL", "USUBJID", [("ARM", True)], analysisSetId="FEM"),
        toy.analysis("A_AGE_M", "M_N", "ADSL", "USUBJID", [("ARM", True)],
                     analysisSetId="FEM")]
    parsed = layout.parse(sets_layout([{"id": "m", "label": "M", "suffix": "_M"},
                                       {"id": "saf", "label": "Safety", "suffix": ""}]))
    assert layout.problems(parsed, ars.index(event_data)) == [
        "columns.sets: the set 'm' shows 'A_AGE_M' in place of 'A_AGE', which is of another "
        "method (M_N, not M_CONT)"]


def test_column_sets(sets_event, sets_rows, root):
    parsed = layout.parse(sets_layout())
    assert layout.problems(parsed, sets_event) == []
    built = grid.build(sets_event, parsed, sets_rows)
    assert [(column["label"], column.get("spanner")) for column in built["columns"]] == [
        ("A", "Women"), ("Arm_B", "Women"), ("Arm_C", "Women"),
        ("A", "Safety"), ("Arm_B", "Safety"), ("Arm_C", "Safety")]
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    assert [cell["text"] for cell in header["cells"]] == [
        "(N=2)", "(N=1)", "(N=0)", "(N=4)", "(N=3)", "(N=0)"]
    assert header["cells"][0]["ard"] == [ard_of(sets_event, "A_N_F", "M_N_n",
                                                ARM=("id", "Arm_A"))]
    assert header["cells"][3]["ard"] == [ard_of(sets_event, "A_N", "M_N_n",
                                                ARM=("id", "Arm_A"))]
    assert [(row["label"], [cell["text"] for cell in row["cells"]]) for row in built["rows"]
            if row.get("section") == "Age"] == [
        ("n", ["2", "1", "0", "3", "3", "0"]), ("Mean", ["65.5", "64.0", "", "62.0", "72.0", ""])]
    mean = next(row for row in built["rows"] if row["label"] == "Mean")
    assert mean["cells"][1]["ard"] == [ard_of(sets_event, "A_AGE_F", "M_CONT_mean",
                                              ARM=("id", "Arm_B"))]
    assert grid.grid_problems(built, root) == []
    assert layout.set_twins(parsed, {"A_N", "A_AGE"}) == {"A_N", "A_AGE", "A_N_F", "A_AGE_F"}


def test_a_mock_shell_of_column_sets(sets_event):
    shell = grid.shell(sets_event, layout.parse(sets_layout()))
    assert len(shell["columns"]) == 6
    assert [cell["text"] for cell in shell["rows"][1]["cells"]] == ["xx"] * 6


def test_column_sets_against_a_page(sets_event, sets_rows):
    from specfirst.machine import csr

    built = grid.build(sets_event, layout.parse(sets_layout()), sets_rows)
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    reference = reference_of(built)
    reference["columns"] = [{"label": column["label"], "count": cell["text"]}
                            for column, cell in zip(built["columns"], header["cells"],
                                                    strict=True)]
    for spanner in reference["spanners"]:
        spanner["count"] = None
    reference["lines"][0]["label"] = "Age n"
    assert [spanner["columns"] for spanner in reference["spanners"]] == [[1, 3], [4, 6]]
    found = csr.compare(built, reference)
    assert found.problems == [] and found.joined == 1
    assert found.equal == found.cells and not found.differing


def test_the_compile_check_names_the_twins_of_column_sets():
    """A compiled layout's analyses and their twins are shown (P3: nothing unused)."""
    from specfirst.compile import checks

    named: set[str] = set()
    assert checks._v0_problems("t", sets_layout(), sets_event_data(), named) == []
    assert {"A_N", "A_AGE", "A_N_F", "A_AGE_F"} <= named


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d["columns"].update(within=[{"id": "x", "label": "X"}]),
     "columns: a layout with 'sets' has no total, extra, within or statistics columns"),
    (lambda d: d["columns"].update(total=dict(TOTAL)),
     "columns: a layout with 'sets' has no total, extra, within or statistics columns"),
    (lambda d: d["columns"]["sets"].append({"id": "x", "label": "X"}),
     "columns.sets[2]: a set has an 'id' (a name), a 'label' and a 'suffix' (text)"),
    (lambda d: d["columns"]["sets"].append({"id": "fem", "label": "X", "suffix": "_X"}),
     "columns.sets: an id is listed twice"),
    (lambda d: d["columns"]["sets"].append({"id": "x", "label": "X", "suffix": "_F"}),
     "columns.sets: a suffix is listed twice"),
    (lambda d: d["columns"]["sets"].clear(), "columns.sets: lists no set"),
    (lambda d: d["rows"].append({"kind": "analyses", **copy.deepcopy(CELL),
                                 "analyses": ["A_TEAE"]}),
     "rows[2]: a layout with columns.sets has header and statistics blocks only"),
])
def test_a_planted_form_of_column_sets_is_refused(change, message):
    data = sets_layout()
    change(data)
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(data)
    assert message in str(caught.value)


@pytest.mark.parametrize(("sets", "messages"), [
    ([{"id": "fem", "label": "Women", "suffix": "_X"}],
     ["columns.sets: the set 'fem' shows 'A_AGE_X' in place of 'A_AGE', which is not in the "
      "reporting event", "columns.sets: the set 'fem' shows 'A_N_X' in place of 'A_N', "
      "which is not in the reporting event"]),
    ([{"id": "fem", "label": "Women", "suffix": "_W"}],
     ["columns.sets: the set 'fem' shows 'A_AGE_W' in place of 'A_AGE', which is not split "
      "as 'A_AGE' is"]),
])
def test_a_planted_twin_of_a_set_is_refused(sets_event, sets, messages):
    found = layout.problems(layout.parse(sets_layout(sets)), sets_event)
    assert [problem for problem in found if problem.startswith("columns.sets")] == messages
