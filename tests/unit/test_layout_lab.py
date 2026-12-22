"""The layout kinds of real-4 for the laboratory tables (ADR-003, the amendment of real-4;
docs/reports/real-4.md, "Layout kinds"), on the toy event of tests/toy_results.py, each kind
first shown to work and then to refuse a planted defect (rule R5).

K2, statistics in columns within each group: a group_rows block under columns.within, one
row per group of its last row grouping, each item's column of every group showing its
analysis by its own cell template (14-6.01: N, the mean and SD of the value, of the change);
and a row above the rows of the last grouping under each group of those above it (`lead`,
the "n" of a shift table, 14-6.04), with the cell of a count of zero (`zero`). K7, the rows
of a category shown only where it occurs (`occurring`, 14-6.04). The comparison reads the
rule the CSR prints under a section heading (14-6.02, 14-6.04). K9, the analyses of two
datasets in one output (chemistry from ADLBC, hematology from ADLBH): no key; the grid and
the trace take each analysis's own dataset.

The toy's safety set (worked out by hand): arm A S1 (F, 61), S2 (F, 70), S3 (M, 55), S4 (M,
no age); arm B S5 (F, 64), S6 (M, 72), S7 (M, 80); arm C none. OLD is the subset aged 60 or
more.
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, graph, grid, layout


def lab_event_data() -> dict:
    """The toy event with the age groups AGEG (under 65, 65 or more) and AGE3 (under 65, 65 or
    more, 80 or more), the organ classes as defined groups (AECAT), the subset OLD, and the
    analyses of the two tables below."""
    data = displays.event_data()
    cond = toy.condition
    data["analysisGroupings"] += [
        {"id": "AGEG", "name": "Age group", "groupingDataset": "ADSL", "groupingVariable": "AGE",
         "dataDriven": False, "groups": [
             {"id": "Age_Lo", "name": "Age_Lo", **cond("ADSL", "AGE", "LT", "65")},
             {"id": "Age_Hi", "name": "Age_Hi", **cond("ADSL", "AGE", "GE", "65")}]},
        {"id": "AGE3", "name": "Age class", "groupingDataset": "ADSL", "groupingVariable": "AGE",
         "dataDriven": False, "groups": [
             {"id": "A3_Lo", "name": "A3_Lo", **cond("ADSL", "AGE", "LT", "65")},
             {"id": "A3_Hi", "name": "A3_Hi", **cond("ADSL", "AGE", "GE", "65")},
             {"id": "A3_Top", "name": "A3_Top", **cond("ADSL", "AGE", "GE", "80")}]},
        {"id": "AECAT", "name": "Organ class", "groupingDataset": "ADAE",
         "groupingVariable": "AESOC", "dataDriven": False, "groups": [
             toy.group("Cat_CARD", "ADAE", "AESOC", "CARD"),
             toy.group("Cat_SKIN", "ADAE", "AESOC", "SKIN")]},
        {"id": "TOT", "name": "Total", "groupingDataset": "ADSL", "groupingVariable": "ARM",
         "dataDriven": False, "groups": [{"id": "Tot_1", "name": "Total", "level": 1,
                                          "order": 1, **cond("ADSL", "ARM", "NE", "")}]},
    ]
    data["dataSubsets"].append({"id": "OLD", "name": "Aged 60 or more",
                                **cond("ADSL", "AGE", "GE", "60")})
    saf = {"analysisSetId": "SAF"}
    old = {"analysisSetId": "SAF", "dataSubsetId": "OLD"}
    data["analyses"] += [
        toy.analysis("A_V", "M_CONT", "ADSL", "AGE", [("ARM", True), ("SEX", True),
                                                      ("AGEG", True)], **saf),
        toy.analysis("A_V_OLD", "M_CONT", "ADSL", "AGE", [("ARM", True), ("SEX", True),
                                                          ("AGEG", True)], **old),
        toy.analysis("A_V_Tot", "M_CONT", "ADSL", "AGE", [("TOT", True), ("SEX", True),
                                                          ("AGEG", True)], **saf),
        toy.analysis("A_V_OLD_Tot", "M_CONT", "ADSL", "AGE", [("TOT", True), ("SEX", True),
                                                              ("AGEG", True)], **old),
        toy.analysis("A_V_S", "M_CONT", "ADSL", "AGE", [("ARM", True), ("SEX", True)], **saf),
        toy.analysis("A_NS", "M_N", "ADSL", "USUBJID", [("ARM", True), ("SEX", True)], **saf),
        toy.analysis("A_NS_OLD", "M_N", "ADSL", "USUBJID", [("ARM", True), ("SEX", True)],
                     **old),
        toy.analysis("A_N_OLD", "M_N", "ADSL", "USUBJID", [("ARM", True)], **old),
        toy.analysis("A_NS_AE", "M_N", "ADAE", "USUBJID", [("ARM", True), ("SEX", True)],
                     **saf),
        toy.analysis("A_C3", "M_CAT", "ADSL", "USUBJID", [("ARM", True), ("SEX", True),
                                                          ("AGE3", True)], **saf,
                     **toy.percent_of("A_C3", "A_NS")),
        toy.analysis("A_C3_OLD", "M_CAT", "ADSL", "USUBJID", [("ARM", True), ("SEX", True),
                                                              ("AGE3", True)], **old,
                     **toy.percent_of("A_C3_OLD", "A_NS_OLD")),
        toy.analysis("A_EV", "M_CAT", "ADAE", "USUBJID", [("ARM", True), ("AECAT", True)],
                     **saf, dataSubsetId="TEAE", **toy.percent_of("A_EV", "A_N")),
        toy.analysis("A_AG", "M_CAT", "ADSL", "USUBJID", [("ARM", True), ("AGEG", True)],
                     **saf, **toy.percent_of("A_AG", "A_N")),
    ]
    return data


@pytest.fixture(scope="module")
def lab_event():
    return ars.index(lab_event_data())


@pytest.fixture(scope="module")
def lab_rows(root):
    return toy.run(root, lab_event_data())


def part(operation: str, pattern: str) -> dict:
    return {"operation": operation, "pattern": pattern}


def item_cell(analysis: str, cell: str, **parts) -> dict:
    return {"analysis": analysis, "cell": cell, "parts": parts}


VALUES = [{"id": "n", "label": "N"}, {"id": "value", "label": "Mean (SD)"},
          {"id": "old", "label": "60+ Mean"}]


def values_cells(name: str = "A_V", older: str = "A_V_OLD") -> dict:
    return {"n": item_cell(name, "{n}", n=part("M_CONT_n", "XX")),
            "value": item_cell(name, "{mean} ({sd})", mean=part("M_CONT_mean", "XX.X"),
                               sd=part("M_CONT_sd", "X.XX")),
            "old": item_cell(older, "{mean}", mean=part("M_CONT_mean", "XX.X"))}


def values_layout(header: dict | None = None, total: bool = False, **keys) -> dict:
    """14-6.01 on the toy: per arm N, the mean (SD) of the age and the mean of OLD, one row
    per age group under each sex; the mean of OLD skips the youngest; no count under the
    column labels. `keys` added to the block, a key given None taken away."""
    block = {"kind": "group_rows", "section": "Age", "by": ["SEX", "AGEG"],
             "cells": values_cells(), "skip": {"A_V_OLD": ["Age_Lo"]}}
    block.update(copy.deepcopy(keys))
    for key in [key for key, value in block.items() if value is None]:
        del block[key]
    columns: dict = {"grouping": "ARM", "within": copy.deepcopy(VALUES)}
    if total:
        columns["total"] = {"grouping": "TOT", "label": "Total", "suffix": "_Tot"}
    return {"layout": 0, "output": displays.OUTPUT, "missing": "NE", "columns": columns,
            "rows": [copy.deepcopy(header or {"kind": "header", "label": "Age group"}), block]}


def body(built: dict) -> list[tuple[str, str, int, list[str]]]:
    return [(row.get("section"), row["label"], row.get("indent", 0),
             [cell["text"] for cell in row["cells"]])
            for row in built["rows"] if row.get("section") != layout.HEADER_SECTION]


def ard_of(event, analysis: str, operation: str, **groups) -> str:
    return grid.ard_id(event, event.analyses[analysis], operation, groups)


# The ages by arm, sex and age group: F under 65 A 61, B 64; F 65+ A 70; M under 65 A 55;
# M 65+ B 72, 80 (mean 76.0, SD 5.66). An SD of one value is not estimable ("NE").
NE = ["0", "NE (NE)"]
VALUE_ROWS = [
    ("Age", "Sex_F", 0, [""] * 9),
    ("Age", "Age_Lo", 1, ["1", "61.0 (NE)", "", "1", "64.0 (NE)", "", *NE, ""]),
    ("Age", "Age_Hi", 1, ["1", "70.0 (NE)", "70.0", *NE, "NE", *NE, "NE"]),
    ("Age", "Sex_M", 0, [""] * 9),
    ("Age", "Age_Lo", 1, ["1", "55.0 (NE)", "", *NE, "", *NE, ""]),
    ("Age", "Age_Hi", 1, [*NE, "NE", "2", "76.0 (5.66)", "76.0", *NE, "NE"])]


def test_statistics_in_columns_within_each_group(lab_event, lab_rows, root):
    parsed = layout.parse(values_layout())
    assert layout.problems(parsed, lab_event) == []
    built = grid.build(lab_event, parsed, lab_rows)
    assert [(column["label"], column.get("spanner")) for column in built["columns"]] == [
        (item["label"], arm) for arm in ("Arm_A", "Arm_B", "Arm_C") for item in VALUES]
    header = [row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION]
    assert len(header) == 1 and header[0]["label"] == "Age group"
    assert [cell["text"] for cell in header[0]["cells"]] == [""] * 9
    assert body(built) == VALUE_ROWS
    row = [row for row in built["rows"] if row.get("section") == "Age"][5]
    groups = {"ARM": ("id", "Arm_B"), "SEX": ("id", "Sex_M"), "AGEG": ("id", "Age_Hi")}
    assert [cell["ard"] for cell in row["cells"][3:6]] == [
        [ard_of(lab_event, "A_V", "M_CONT_n", **groups)],
        [ard_of(lab_event, "A_V", "M_CONT_mean", **groups),
         ard_of(lab_event, "A_V", "M_CONT_sd", **groups)],
        [ard_of(lab_event, "A_V_OLD", "M_CONT_mean", **groups)]]
    assert grid.grid_problems(built, root) == []
    assert layout.block_analyses(parsed.blocks[1]) == {"A_V", "A_V_OLD"}
    assert layout.in_group_columns(parsed.blocks[1], lab_event) == {"A_V", "A_V_OLD"}


def test_a_mock_shell_of_statistics_in_columns_within_each_group(lab_event):
    shell = grid.shell(lab_event, layout.parse(values_layout()))
    found = body(shell)
    assert [(label, indent) for _, label, indent, _ in found] == [
        (label, indent) for _, label, indent, _ in VALUE_ROWS]
    assert found[1][3][:3] == ["xx", "xx.x (x.xx)", ""]
    assert found[2][3][:3] == ["xx", "xx.x (x.xx)", "xx.x"]


def test_the_total_column_shows_the_twin_of_each_item(lab_event, lab_rows):
    built = grid.build(lab_event, layout.parse(values_layout(total=True)), lab_rows)
    # all arms: F under 65: 61, 64 (mean 62.5, SD 2.12); OLD the same (both 60 or more)
    assert body(built)[1][3][9:] == ["2", "62.5 (2.12)", ""]
    assert body(built)[5][3][9:] == ["2", "76.0 (5.66)", "76.0"]


def test_a_header_with_a_count_under_within(lab_event, lab_rows):
    header = {"kind": "header", "label": "", "cell": "{N}",
              "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}}
    built = grid.build(lab_event, layout.parse(values_layout(header=header)), lab_rows)
    row = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    assert [cell["text"] for cell in row["cells"]] == [
        "(N=4)", "", "", "(N=3)", "", "", "(N=0)", "", ""]


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d["rows"][1]["cells"].pop("old"),
     "rows[1]: under columns.within every item has its cell: old"),
    (lambda d: d["rows"][1]["cells"].update(other=item_cell("A_V", "{n}",
                                                            n=part("M_CONT_n", "XX"))),
     "rows[1], cell 'other': not an item of columns.within"),
    (lambda d: d["rows"][1]["cells"].update(n={"analysis": "A_V", "operation": "M_CONT_n"}),
     "rows[1], cell 'n': under columns.within a cell names its 'analysis', a 'cell' template "
     "and its 'parts'"),
    (lambda d: d["rows"][1]["cells"]["n"]["parts"]["n"].update(analysis="A_V_S"),
     "rows[1], cell 'n', part 'n': the part of a cell under columns.within shows the cell's "
     "analysis"),
    (lambda d: d["rows"][1]["cells"]["n"].update(cell="{n} {x}"),
     "rows[1], cell 'n': the template names n, x, the parts are n"),
    (lambda d: d["rows"][0].update(cell="{N}"), "rows[0]: needs a 'cell' template and its "
     "'parts'"),
    (lambda d: d["columns"].update(statistics=[{"id": "n", "label": "n"}]),
     "columns: a layout with 'statistics' has no total, extra or within columns"),
])
def test_a_planted_form_of_statistics_in_columns_within_is_refused(change, message):
    data = values_layout()
    change(data)
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(data)
    assert message in str(caught.value)


def test_the_keys_of_k2_stand_under_columns_within_only():
    data = values_layout()
    del data["columns"]["within"]
    with pytest.raises(layout.LayoutError, match="a group_rows block stands under "
                       "columns.statistics or columns.within only"):
        layout.parse(data)
    stats = {"layout": 0, "output": displays.OUTPUT,
             "columns": {"statistics": [{"id": "n", "label": "n"}]},
             "rows": [{"kind": "header", "label": ""},
                      {"kind": "group_rows", "by": ["SEX"],
                       "cells": {"n": {"analysis": "A_V_S", "operation": "M_CONT_n"}},
                       "lead": {"label": "n", "cells": {}}, "occurring": "n",
                       "zero": {"part": "n", "cell": "{n}"}}]}
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(stats)
    for key in ("lead", "occurring", "zero"):
        assert (f"rows[1]: '{key}' stands in a group_rows block under columns.within only"
                in str(caught.value))
    data = values_layout()
    data["rows"][1]["cells"]["n"]["at"] = "SEX"
    with pytest.raises(layout.LayoutError, match="under columns.within a cell names its"):
        layout.parse(data)


@pytest.mark.parametrize(("keys", "message"), [
    ({"cells": {**values_cells(), "n": item_cell("A_V_S", "{n}", n=part("M_CONT_n", "XX"))}},
     "rows[1], cell 'n': the analysis 'A_V_S' must be split by the column grouping ARM and "
     "the row groupings SEX and AGEG, and nothing else"),
    ({"cells": {**values_cells(), "n": item_cell("A_NONE", "{n}", n=part("M_CONT_n", "XX"))}},
     "rows[1], cell 'n': the analysis 'A_NONE' is not in the reporting event"),
    ({"cells": {**values_cells(), "n": item_cell("A_V", "{n}", n=part("M_N_n", "XX"))}},
     "rows[1], cell 'n', analysis 'A_V', part 'n': 'M_N_n' is not an operation of its method"),
    ({"skip": {"A_V_S": ["Age_Lo"]}}, "rows[1]: skip: 'A_V_S' is not an analysis of the block"),
])
def test_a_planted_analysis_of_statistics_in_columns_within_is_refused(lab_event, keys, message):
    found = layout.problems(layout.parse(values_layout(**keys)), lab_event)
    assert any(message in problem for problem in found), found


def test_each_item_of_a_total_column_needs_its_twin(root):
    data = lab_event_data()
    data["analyses"] = [item for item in data["analyses"] if item["id"] != "A_V_OLD_Tot"]
    found = layout.problems(layout.parse(values_layout(total=True)), ars.index(data))
    assert any("A_V_OLD_Tot" in problem for problem in found), found


# ---- K2 and K7: a shift table, its "n" row and the rows of the categories that occur ------
# 14-6.04: under each parameter and week a row "n" (the subjects with a value) and one row
# per category reached, per arm the subjects normal and high at baseline in two columns. The
# toy: per sex a row "n" and the rows of the age classes, per arm the safety set and OLD.
# By arm and sex, the safety set (OLD): A F 2 (2), A M 2 (0), B F 1 (1), B M 2 (2). The
# classes (OLD): F under 65 A 1 (1), B 1 (1); F 65+ A 1 (1); F 80+ none; M under 65 A 1 (0);
# M 65+ B 2 (2); M 80+ B 1 (1).

SHIFTS = [{"id": "saf", "label": "Safety"}, {"id": "old", "label": "60+"}]
SHIFT_CELL = "{n} ({pct}%)"


def shift_cells(saf: str = "A_C3", old: str = "A_C3_OLD") -> dict:
    return {name: item_cell(analysis, SHIFT_CELL, n=part("M_CAT_n", "XX"),
                            pct=part("M_CAT_pct", "XXX"))
            for name, analysis in (("saf", saf), ("old", old))}


def lead_of(saf: str = "A_NS", old: str = "A_NS_OLD") -> dict:
    return {"label": "n", "cells": {name: item_cell(analysis, "{n}", n=part("M_N_n", "XX"))
                                    for name, analysis in (("saf", saf), ("old", old))}}


def shift_layout(**keys) -> dict:
    """The toy's shift table; `keys` added to the block, a key given None taken away."""
    block = {"kind": "group_rows", "section": "Age", "by": ["SEX", "AGE3"],
             "cells": shift_cells(), "lead": lead_of(), "zero": {"part": "n", "cell": "{n}"},
             "occurring": "n"}
    block.update(copy.deepcopy(keys))
    for key in [key for key, value in block.items() if value is None]:
        del block[key]
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "within": copy.deepcopy(SHIFTS)},
            "rows": [{"kind": "header", "label": "Sex Age", "cell": "{N}",
                      "parts": {"N": {"analysis": "A_N", "operation": "M_N_n",
                                      "pattern": "(N=XX)"}}}, block]}


ZEROS = ["0", "0"]
SHIFT_ROWS = [
    ("Age", "Sex_F", 0, [""] * 6),
    ("Age", "n", 1, ["2", "2", "1", "1", *ZEROS]),
    ("Age", "A3_Lo", 1, ["1 (50%)", "1 (50%)", "1 (100%)", "1 (100%)", *ZEROS]),
    ("Age", "A3_Hi", 1, ["1 (50%)", "1 (50%)", *ZEROS, *ZEROS]),
    ("Age", "Sex_M", 0, [""] * 6),
    ("Age", "n", 1, ["2", "0", "2", "2", *ZEROS]),
    ("Age", "A3_Lo", 1, ["1 (50%)", "0", *ZEROS, *ZEROS]),
    ("Age", "A3_Hi", 1, [*ZEROS, "2 (100%)", "2 (100%)", *ZEROS]),
    ("Age", "A3_Top", 1, [*ZEROS, "1 (50%)", "1 (50%)", *ZEROS])]


def test_a_shift_table_with_its_n_rows_and_the_categories_that_occur(lab_event, lab_rows, root):
    parsed = layout.parse(shift_layout())
    assert layout.problems(parsed, lab_event) == []
    built = grid.build(lab_event, parsed, lab_rows)
    assert body(built) == SHIFT_ROWS
    rows = [row for row in built["rows"] if row.get("section") == "Age"]
    assert [cell["ard"] for cell in rows[5]["cells"][2:4]] == [
        [ard_of(lab_event, "A_NS", "M_N_n", ARM=("id", "Arm_B"), SEX=("id", "Sex_M"))],
        [ard_of(lab_event, "A_NS_OLD", "M_N_n", ARM=("id", "Arm_B"), SEX=("id", "Sex_M"))]]
    # a cell of a count of zero shows the count alone, and names its ARD row only
    groups = {"ARM": ("id", "Arm_A"), "SEX": ("id", "Sex_M"), "AGE3": ("id", "A3_Lo")}
    assert rows[6]["cells"][1]["ard"] == [ard_of(lab_event, "A_C3_OLD", "M_CAT_n", **groups)]
    assert rows[6]["cells"][0]["ard"] == [ard_of(lab_event, "A_C3", "M_CAT_n", **groups),
                                          ard_of(lab_event, "A_C3", "M_CAT_pct", **groups)]
    assert grid.grid_problems(built, root) == []
    assert layout.block_analyses(parsed.blocks[1]) == {"A_C3", "A_C3_OLD", "A_NS", "A_NS_OLD"}


def test_without_occurring_every_category_has_its_row(lab_event, lab_rows):
    built = grid.build(lab_event, layout.parse(shift_layout(occurring=None)), lab_rows)
    labels = [label for _, label, _, _ in body(built)]
    assert labels == ["Sex_F", "n", "A3_Lo", "A3_Hi", "A3_Top",
                      "Sex_M", "n", "A3_Lo", "A3_Hi", "A3_Top"]
    assert [text.strip() for text in body(built)[4][3]] == ["0"] * 6


def test_a_heading_row_stands_only_above_a_row_shown(lab_event, lab_rows):
    """Without a lead row: no woman is 80 or more, so her heading row goes with the row."""
    built = grid.build(lab_event, layout.parse(shift_layout(lead=None, only={
        "AGE3": ["A3_Top"]})), lab_rows)
    assert [(label, texts[2]) for _, label, _, texts in body(built)] == [
        ("Sex_M", ""), ("A3_Top", "1 (50%)")]


def test_a_result_the_ard_lacks_is_named_not_hidden(lab_event, lab_rows):
    """A row of a category that occurs nowhere is hidden by its counts of 0; a count the ARD
    does not have is no 0 (the review of real-3a, F2: no silent zero)."""
    groups = {"ARM": ("id", "Arm_A"), "SEX": ("id", "Sex_F"), "AGE3": ("id", "A3_Top")}
    missing = ard_of(lab_event, "A_C3", "M_CAT_n", **groups)
    rows = {key: row for key, row in lab_rows.items() if key != missing}
    with pytest.raises(grid.GridError, match="results of the layout are not in the ARD"):
        grid.build(lab_event, layout.parse(shift_layout()), rows)


def test_without_zero_a_count_of_zero_shows_the_template(lab_event, lab_rows):
    built = grid.build(lab_event, layout.parse(shift_layout(zero=None)), lab_rows)
    assert body(built)[3][3][2] == "0 (0%)"


def test_a_mock_shell_of_a_shift_table_shows_every_category(lab_event):
    shell = grid.shell(lab_event, layout.parse(shift_layout()))
    found = body(shell)
    assert [label for _, label, _, _ in found] == [
        "Sex_F", "n", "A3_Lo", "A3_Hi", "A3_Top", "Sex_M", "n", "A3_Lo", "A3_Hi", "A3_Top"]
    assert found[1][3][:2] == ["xx", "xx"] and found[2][3][0] == "xx (xxx%)"


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d["rows"][1]["lead"]["cells"].pop("old"),
     "rows[1], lead: under columns.within every item has its cell: old"),
    (lambda d: d["rows"][1]["lead"].update(label=["n"]),
     "rows[1]: 'lead' has a 'label' and, for each item of columns.within, its cell"),
    (lambda d: d["rows"][1].update(occurring="pct2"),
     "rows[1]: 'occurring' names a part of every cell of the rows: pct2"),
    (lambda d: d["rows"][1].update(zero={"part": "x", "cell": "{x}"}),
     "rows[1]: 'zero' names a part of every cell of the rows: x"),
    (lambda d: d["rows"][1].update(zero={"part": "n", "cell": "{n} {y}"}),
     "rows[1]: zero: the cell names parts of every cell of the rows, each once: y"),
])
def test_a_planted_form_of_a_shift_table_is_refused(change, message):
    data = shift_layout()
    change(data)
    with pytest.raises(layout.LayoutError) as caught:
        layout.parse(data)
    assert message in str(caught.value)


@pytest.mark.parametrize(("keys", "message"), [
    ({"lead": lead_of(saf="A_N")},
     "rows[1], lead, cell 'saf': the analysis 'A_N' must be split by the column grouping ARM "
     "and the row grouping SEX, and nothing else"),
    ({"lead": lead_of(saf="A_NS_AE")},
     "rows[1], lead, cell 'saf': the analysis 'A_NS_AE' is not of the dataset and analysis "
     "set of 'A_C3'"),
    ({"lead": lead_of(saf="A_NONE")},
     "rows[1], lead, cell 'saf': the analysis 'A_NONE' is not in the reporting event"),
])
def test_a_planted_analysis_of_a_shift_table_is_refused(lab_event, keys, message):
    found = layout.problems(layout.parse(shift_layout(**keys)), lab_event)
    assert any(message in problem for problem in found), found


def test_the_analyses_of_the_lead_row_stand_in_one_block():
    data = shift_layout()
    data["rows"].append({"kind": "group_rows", "section": "Again", "by": ["SEX"],
                         "cells": {name: item_cell(analysis, "{n}", n=part("M_N_n", "XX"))
                                   for name, analysis in (("saf", "A_NS"),
                                                          ("old", "A_NS_OLD"))}})
    found = layout.problems(layout.parse(data), ars.index(lab_event_data()))
    assert any("the analysis 'A_NS' stands in rows[1] already" in problem
               for problem in found), found


# ---- the comparison: a page of the wide reader as 14-6.04 prints it ------------------------


def shift_reference(built: dict, lines: list[tuple[str, list | None]], **changes) -> dict:
    """A page of the wide reader: the counts in the spanners, `lines` the stub of each line
    and its cells (None: a line without cells)."""
    header = next(row for row in built["rows"] if row.get("section") == layout.HEADER_SECTION)
    spanners = []
    for number, column in enumerate(built["columns"], start=1):
        if spanners and spanners[-1]["label"] == column.get("spanner"):
            spanners[-1]["columns"][1] = number
        else:
            spanners.append({"label": column["spanner"], "rule": "____",
                             "count": header["cells"][number - 1]["text"],
                             "columns": [number, number]})
    reference = {"reference": 2, "table": "1", "titles": list(built["titles"]),
                 "population": None, "stub": header.get("label"),
                 "columns": [{"label": column["label"], "count": None}
                             for column in built["columns"]],
                 "spanners": spanners,
                 "lines": [{"label": label, "cells": cells} for label, cells in lines],
                 "footnotes": list(built["footnotes"])}
    reference.update(copy.deepcopy(changes))
    return reference


def shift_printed(built: dict, rule: bool = True) -> list[tuple[str, list | None]]:
    """The lines of the CSR's print of the toy's shift table: the section on a line of its
    own and a rule under it; each heading row on the line of the row "n" under it."""
    lines, pending, section = [], [], None
    for row in built["rows"]:
        if row.get("section") == layout.HEADER_SECTION:
            continue
        if row["section"] != section:
            section = row["section"]
            lines.append((section, None))
            if rule:
                lines.append(("----------", None))
        texts = [cell["text"] for cell in row["cells"]]
        if not any(texts):
            pending.append(row["label"])
            continue
        lines.append((" ".join([*pending, row["label"]]), texts))
        pending = []
    return lines


@pytest.fixture(scope="module")
def shift_grid(lab_event, lab_rows):
    return grid.build(lab_event, layout.parse(shift_layout()), lab_rows)


def test_a_shift_table_against_a_page(shift_grid):
    from specfirst.machine import csr

    lines = shift_printed(shift_grid)
    assert lines[:4] == [("Age", None), ("----------", None),
                         ("Sex_F n", ["2", "2", "1", "1", "0", "0"]),
                         ("A3_Lo", ["1 (50%)", "1 (50%)", "1 (100%)", "1 (100%)", "0", "0"])]
    found = csr.compare(shift_grid, shift_reference(shift_grid, lines))
    assert found.problems == [], found.problems
    assert found.equal == found.cells and not found.differing
    assert (found.stacked, found.rules) == (2, 1)
    assert any("1 rules under section headings" in line for line in found.lines())


def test_a_page_without_the_rule_is_read_as_before(shift_grid):
    from specfirst.machine import csr

    found = csr.compare(shift_grid, shift_reference(shift_grid, shift_printed(shift_grid,
                                                                              rule=False)))
    assert found.problems == [] and found.rules == 0


@pytest.mark.parametrize(("change", "message"), [
    # a rule that is not under a section heading is a line of its own
    (lambda lines: lines.insert(4, ("----------", None)),
     "line 4: the grid has the row 'A3_Hi', the CSR '----------'"),
    # a line of other characters is no rule
    (lambda lines: lines.__setitem__(1, ("==========", None)),
     "line 2: the grid has the row 'Sex_F', the CSR '=========='"),
    # a rule with cells is no rule
    (lambda lines: lines.__setitem__(1, ("----------", ["1"] * 6)),
     "line 2: the grid has the row 'Sex_F', the CSR '----------'"),
    # a category the grid does not show
    (lambda lines: lines.insert(5, ("A3_Top", ["0"] * 6)),
     "line 5: the grid has the row 'Sex_M', the CSR 'A3_Top'"),
])
def test_a_planted_rule_or_row_of_a_shift_page_is_seen(shift_grid, change, message):
    from specfirst.machine import csr

    lines = shift_printed(shift_grid)
    change(lines)
    found = csr.compare(shift_grid, shift_reference(shift_grid, lines))
    assert any(message in problem for problem in found.problems), found.problems


def test_a_page_of_statistics_in_columns_within_each_group(lab_event, lab_rows):
    """14-6.01: the section and each heading row on a line of their own, no counts under the
    column labels, the arms' labels the spanners."""
    from specfirst.machine import csr

    built = grid.build(lab_event, layout.parse(values_layout()), lab_rows)
    lines = [("Age", None)] + [(label, None if not any(texts) else [text or None
                                                                    for text in texts])
                               for _, label, _, texts in body(built)]
    reference = shift_reference(built, lines)
    for spanner in reference["spanners"]:
        spanner["count"] = None
    found = csr.compare(built, reference)
    assert found.problems == [], found.problems
    assert found.equal == found.cells and not found.differing


# ---- K9: the analyses of two datasets in one output -----------------------------------------


def two_layout() -> dict:
    """Two group_rows blocks under columns.within, one of ADSL (the subjects by age group)
    and one of ADAE (the subjects with a treatment-emergent event by organ class)."""
    cell = {"n": item_cell("A_AG", "{n} {pct}", n=part("M_CAT_n", "XX"),
                           pct=part("M_CAT_pct", "( XX.X)"))}
    events = {"n": item_cell("A_EV", "{n} {pct}", n=part("M_CAT_n", "XX"),
                             pct=part("M_CAT_pct", "( XX.X)"))}
    return {"layout": 0, "output": displays.OUTPUT,
            "columns": {"grouping": "ARM", "within": [{"id": "n", "label": "n (%)"}]},
            "rows": [{"kind": "header", "label": "", "cell": "{N}",
                      "parts": {"N": {"analysis": "A_N", "operation": "M_N_n",
                                      "pattern": "(N=XX)"}}},
                     {"kind": "group_rows", "section": "Age group", "by": ["AGEG"],
                      "cells": cell},
                     {"kind": "group_rows", "section": "Events", "by": ["AECAT"],
                      "cells": events}]}


ADAM = {"ADSL.USUBJID": "DM.USUBJID", "ADSL.ARM": "DM.ARM", "ADSL.SAFFL": "EX.EXDOSE",
        "ADSL.AGE": "DM.AGE", "ADAE.USUBJID": "AE.USUBJID", "ADAE.TRTEMFL": "AE.AESTDTC",
        "ADAE.AESOC": "AE.AESOC"}


def below() -> graph.Graph:
    """A graph of the ADaM columns, each derived from one SDTM column (tests of P3)."""
    from specfirst.machine.canonical import content_hash

    nodes, edges, coverage = [], [], []
    for adam, sdtm in sorted(ADAM.items()):
        for name, level in ((f"adam:{adam}", "L4"), (f"sdtm:{sdtm}", "L3")):
            nodes.append({"id": name, "layer": level, "kind": "variable",
                          "hash": content_hash(name), "source": {"file": "spec.yaml", "line": 1}})
        edges.append({"type": "derives_from", "from": f"adam:{adam}", "to": f"sdtm:{sdtm}",
                      "proof": "static", "origin": "built",
                      "source": {"file": "spec.yaml", "line": 1}})
        coverage.append({"column": f"adam:{adam}", "terminal": "sdtm", "sdtm": 1, "value": True,
                         "inputs": [], "gaps": []})
    return graph.Graph(nodes=sorted(nodes, key=lambda n: n["id"]), edges=edges,
                       coverage={"columns": coverage, "claims": {}})


def test_two_datasets_in_one_output_each_cell_traced_to_its_own(root, lab_rows, tmp_path):
    import json

    data = lab_event_data()
    (tmp_path / "event.json").write_text(json.dumps(data, indent=1), encoding="ascii")
    event = ars.index(data)
    parsed = layout.parse(two_layout())
    assert layout.problems(parsed, event) == []
    built = grid.build(event, parsed, lab_rows)
    # under 65: A 2 of 4, B 1 of 3; 65 or more: A 1, B 2. Emergent events: cardiac A 1
    # (S1), B 1 (S5); skin A 1 (S2), B 1 (S6; S1's skin event is not emergent).
    assert [(section, label, [text.strip() for text in texts])
            for section, label, _, texts in body(built)] == [
        ("Age group", "Age_Lo", ["2 ( 50.0)", "1 ( 33.3)", "0"]),
        ("Age group", "Age_Hi", ["1 ( 25.0)", "2 ( 66.7)", "0"]),
        ("Events", "Cat_CARD", ["1 ( 25.0)", "1 ( 33.3)", "0"]),
        ("Events", "Cat_SKIN", ["1 ( 25.0)", "1 ( 33.3)", "0"])]
    shown = graph.Display(grid=built, grid_file="gold/grid/Out_AE.json", event=event,
                          ars_file="event.json", ard_file="gold/ard/toy.jsonl",
                          rows=list(lab_rows.values()), subject_key="USUBJID")
    traced = below()
    graph.add_displays(traced, tmp_path, [shown])
    reads: dict[str, set[str]] = {}
    for edge in traced.edges:
        if edge["type"] == "reads":
            reads.setdefault(edge["from"], set()).add(edge["to"])
    assert reads["ars:A_AG"] == {"adam:ADSL.AGE", "adam:ADSL.ARM", "adam:ADSL.SAFFL",
                                 "adam:ADSL.USUBJID"}
    assert {"adam:ADAE.AESOC", "adam:ADAE.TRTEMFL", "adam:ADAE.USUBJID"} <= reads["ars:A_EV"]
    assert not any(column.startswith("adam:ADAE.") for column in reads["ars:A_AG"])
    assert traced.coverage["displays"][displays.OUTPUT]["analyses"] == ["A_AG", "A_EV", "A_N"]
