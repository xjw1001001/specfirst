"""The layout kinds of real-4 (ADR-003, the amendment of real-4; docs/reports/real-4.md,
"Layout kinds"), on the toy event of tests/toy_results.py, each kind first shown to work and
then to refuse a planted defect (rule R5).

K5, the extra cells of a groups block beyond its first row: a lead row above the groups'
rows (`lead`, the count of the subjects a characteristic counts), which then holds the
first row's extra cells; and the extra cells of named rows (`extra_rows`, the test of one
group against the rest).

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
    ({"lead": LEAD}, "under columns.within has no lead row and no extra cells"),
    ({"extra": p_cell("A_SEX_P")}, "under columns.within has no lead row and no extra cells"),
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
