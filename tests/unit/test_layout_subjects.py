"""A column without subjects: the key `subjects` of a layout (ADR-003, amendment under
ADR-051, part catalog-5a; BACKLOG i42.empty-column-cell; SME-132), on the toy event of
tests/toy_results.py, each case first shown to work and then held to a planted defect
(rule R5).

A layout may name `subjects: <part>`, a part of its header block: the count under the label
of a column. A column where it is 0 is a column without subjects, and there, and only
there, a cell shows its parts that have a value, one blank between two; a cell none of
whose parts has a value shows the layout's missing text once and names the ARD rows of all
its parts. Under columns.within the subjects of a column are those of its group.

The toy's safety set (worked out by hand): arm A S1 (F, 61), S2 (F, 70), S3 (M, 55), S4 (M,
no age); arm B S5 (F, 64), S6 (M, 72), S7 (M, 80); arm C none, so C is the column without
subjects. A mean of one value has no standard deviation.
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, grid, layout

HEADER = {"kind": "header", "label": "", "cell": "{N}",
          "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}}
N = {"label": "n", "cell": "{n}", "parts": {"n": {"operation": "M_CONT_n", "pattern": "XX"}}}
MEAN = {"label": "Mean (SD)", "cell": "{mean} ({sd})",
        "parts": {"mean": {"operation": "M_CONT_mean", "pattern": "XX.X"},
                  "sd": {"operation": "M_CONT_sd", "pattern": "XX.XX"}}}
RANGE = {"label": "Min, Max", "cell": "{min}, {max}",
         "parts": {"min": {"operation": "M_CONT_min", "pattern": "XX"},
                   "max": {"operation": "M_CONT_max", "pattern": "XX"}}}
WITHIN = [{"id": "observed", "label": "Observed"}, {"id": "young", "label": "Under 65"}]
FOUR = ("ae-summary", "ae-soc-pt", "demographics", "vitals-by-visit")


def event_data() -> dict:
    """The toy event with a total column (TOT), the ages by arm, sex and the one group ALL,
    observed and of the subjects under 65 (the two items of a table by visit), and the twins
    of a column set of the subjects under 65."""
    data = displays.event_data()
    cond = toy.condition
    data["analysisGroupings"] += [
        {"id": "ALL", "name": "All", "groupingDataset": "ADSL", "groupingVariable": "SAFFL",
         "dataDriven": False, "groups": [{"id": "All_Y", "name": "All",
                                          **cond("ADSL", "SAFFL", "EQ", "Y")}]},
        {"id": "TOT", "name": "Total", "groupingDataset": "ADSL", "groupingVariable": "ARM",
         "dataDriven": False, "groups": [{"id": "Tot_1", "name": "Total", "level": 1,
                                          "order": 1, **cond("ADSL", "ARM", "NE", "")}]}]
    data["dataSubsets"] += [
        {"id": "LO", "name": "Under 65", **cond("ADSL", "AGE", "LT", "65")},
        {"id": "OLD", "name": "72 or more", **cond("ADSL", "AGE", "GE", "72")}]
    saf = {"analysisSetId": "SAF"}
    both = [("ARM", True), ("ALL", True), ("SEX", True)]
    data["analyses"] += [
        toy.analysis("A_N_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True)], **saf),
        toy.analysis("A_AE_Tot", "M_CAT", "ADAE", "USUBJID", [("TOT", True)], **saf,
                     **toy.percent_of("A_AE_Tot", "A_N_Tot")),
        toy.analysis("A_AGE_Tot", "M_CONT", "ADSL", "AGE", [("TOT", True)], **saf),
        toy.analysis("A_OBS", "M_CONT", "ADSL", "AGE", both, **saf),
        toy.analysis("A_YOUNG", "M_CONT", "ADSL", "AGE", both, **saf, dataSubsetId="LO"),
        toy.analysis("A_N_O", "M_N", "ADSL", "USUBJID", [("ARM", True)], **saf,
                     dataSubsetId="OLD"),
        toy.analysis("A_AGE_O", "M_CONT", "ADSL", "AGE", [("ARM", True)], **saf,
                     dataSubsetId="OLD"),
        toy.analysis("A_SEX_O", "M_CAT", "ADSL", "USUBJID", [("ARM", True), ("SEX", True)],
                     **saf, dataSubsetId="OLD", **toy.percent_of("A_SEX_O", "A_N_O"))]
    return data


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


def counts_layout(**keys) -> dict:
    """The events by arm: the count and the percent of subjects; `keys` at the top level."""
    data = {**displays.layout_data(), "subjects": "N"}
    data.update(copy.deepcopy(keys))
    return {key: value for key, value in data.items() if value is not None}


def ages_layout(columns: dict | None = None, body: list | None = None, **keys) -> dict:
    """The ages by arm: n, mean (SD) and the range."""
    data = {"layout": 0, "output": displays.OUTPUT, "subjects": "N",
            "columns": {"grouping": "ARM", **copy.deepcopy(columns or {})},
            "rows": [copy.deepcopy(HEADER), *copy.deepcopy(body or [
                {"kind": "statistics", "analysis": "A_AGE", "rows": [N, MEAN, RANGE]}])]}
    data.update(copy.deepcopy(keys))
    return {key: value for key, value in data.items() if value is not None}


def visits_layout(**keys) -> dict:
    """The ages by ALL and sex, observed and under 65 side by side: the form of the table of
    vital signs by visit under columns.within."""
    return ages_layout({"within": WITHIN}, [
        {"kind": "by_groups", "by": ["ALL", "SEX"], "rows": [N, MEAN],
         "analyses": [{"analysis": "A_OBS", "column": "observed"},
                      {"analysis": "A_YOUNG", "column": "young"}]}], **keys)


def texts(built: dict) -> list[list[str]]:
    return [[cell["text"] for cell in row["cells"]] for row in built["rows"]]


def cell_of(built: dict, row: str, column: str, which: int = 0) -> dict:
    found = [r for r in built["rows"] if r["label"] == row][which]
    return next(cell for cell in found["cells"] if cell["column"] == column)


def ard_of(event, analysis: str, operation: str, **groups) -> str:
    return grid.ard_id(event, event.analyses[analysis], operation,
                       {name: ("id", group) for name, group in groups.items()})


def both(event, data: dict, rows: dict) -> tuple[dict, dict]:
    """The grid without the key and with it."""
    before = {key: value for key, value in data.items() if key != "subjects"}
    return (grid.build(event, layout.parse(before), rows),
            grid.build(event, layout.parse(data), rows))


# ---- the form ----------------------------------------------------------------------------


def test_the_key_names_a_part_of_the_header(event):
    assert layout.parse(displays.layout_data()).subjects is None
    parsed = layout.parse(counts_layout())
    assert parsed.subjects == "N" and layout.problems(parsed, event) == []


@pytest.mark.parametrize("value", [1, "", ["N"], {"part": "N"}])
def test_a_planted_key_that_is_no_name_is_refused(value):
    with pytest.raises(layout.LayoutError, match="'subjects' must name a part of the header"):
        layout.parse(counts_layout(subjects=value))


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d.update(subjects="n"),
     "subjects: 'n' is not a part of the header block (N)"),
    (lambda d: d["rows"].pop(0),
     "subjects: the layout has 0 header blocks, and the subjects of a column are a part of "
     "its one header block"),
    (lambda d: d["rows"].insert(1, {**copy.deepcopy(HEADER), "label": "again"}),
     "subjects: the layout has 2 header blocks, and the subjects of a column are a part of "
     "its one header block"),
])
def test_a_planted_key_that_does_not_fit_the_header_is_a_problem(event, change, message):
    data = counts_layout()
    change(data)
    assert message in layout.problems(layout.parse(data), event)
    del data["subjects"]
    assert message not in layout.problems(layout.parse(data), event)


def test_a_layout_of_statistics_columns_has_no_subjects_of_a_column(event):
    """Its header has a label only: no count under a column, so no part to name."""
    data = {"layout": 0, "output": displays.OUTPUT, "subjects": "N",
            "columns": {"statistics": [{"id": "n", "label": "n"}]},
            "rows": [{"kind": "header", "label": ""}]}
    assert "subjects: 'N' is not a part of the header block (none)" in layout.problems(
        layout.parse(data), event)


# ---- the cells of a column without subjects -----------------------------------------------


def test_a_count_with_its_percent_shows_the_count_alone(event, rows):
    before, after = both(event, counts_layout(), rows)
    assert texts(before) == displays.TEXTS
    assert texts(after) == [["(N=4)", "(N=3)", "(N=0)"],
                            ["2 ( 50.0)", "2 ( 66.7)", "0"],
                            ["2 ( 50.0)", "2 ( 66.7)", "0"]]
    cell = cell_of(after, "With an adverse event", "c3")
    assert cell["ard"] == [ard_of(event, "A_AE", "M_CAT_n", ARM="Arm_C")]
    # Every other cell keeps its text and its rows, and the grid nothing but the cells of C.
    for one, two in zip(before["rows"], after["rows"], strict=True):
        assert one["cells"][:2] == two["cells"][:2]
        assert {key: one[key] for key in one if key != "cells"} == {
            key: two[key] for key in two if key != "cells"}
    assert {key: before[key] for key in before if key != "rows"} == {
        key: after[key] for key in after if key != "rows"}


def test_the_parts_with_a_value_keep_the_order_of_the_template(event, rows):
    data = counts_layout()
    data["rows"][1].update(
        cell="{pct} of {n} in {N}",
        parts={**data["rows"][1]["parts"],
               "N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "N=XX"}})
    before, after = both(event, data, rows)
    assert cell_of(before, "With an adverse event", "c3")["text"] == " of 0 in N=0"
    cell = cell_of(after, "With an adverse event", "c3")
    assert cell["text"] == "0 N=0"
    assert cell["ard"] == [ard_of(event, "A_AE", "M_CAT_n", ARM="Arm_C"),
                           ard_of(event, "A_N", "M_N_n", ARM="Arm_C")]
    assert cell_of(after, "With an adverse event", "c1") == cell_of(
        before, "With an adverse event", "c1")


def test_the_cell_of_a_count_of_zero_is_shown_as_before(event, rows):
    """With `zero` the cell of C is the zero cell, whose one part has a value."""
    data = counts_layout()
    data["rows"][1]["zero"] = {"part": "n", "cell": "{n}"}
    before, after = both(event, data, rows)
    assert before == after and texts(after)[1][2] == "0"


def test_a_cell_without_a_value_shows_the_missing_text_alone(event, rows):
    before, after = both(event, ages_layout(), rows)
    assert [row[2] for row in texts(before)] == ["(N=0)", "0", " ()", ", "]
    assert [row[2] for row in texts(after)] == ["(N=0)", "0", "", ""]
    assert [row[:2] for row in texts(after)] == [row[:2] for row in texts(before)]
    # The cell names the rows of all its parts, as a missing result does.
    assert cell_of(after, "Mean (SD)", "c3")["ard"] == [
        ard_of(event, "A_AGE", "M_CONT_mean", ARM="Arm_C"),
        ard_of(event, "A_AGE", "M_CONT_sd", ARM="Arm_C")]


def test_the_missing_text_stands_once(event, rows):
    before, after = both(event, ages_layout(missing="NE"), rows)
    assert cell_of(before, "Mean (SD)", "c3")["text"] == "NE (NE)"
    assert cell_of(after, "Mean (SD)", "c3")["text"] == "NE"
    assert cell_of(after, "Min, Max", "c3")["text"] == "NE"
    # A missing text with braces is text, no template.
    _, after = both(event, ages_layout(missing="{x}"), rows)
    assert cell_of(after, "Mean (SD)", "c3")["text"] == "{x}"


def test_a_column_with_subjects_and_no_data_keeps_its_cells(root, event):
    """The rule is keyed on the subjects of the column, not on a result without a value: arm
    B's subjects have no age here."""
    adsl = copy.deepcopy(toy.ADSL)
    adsl["AGE"] = [age if arm == "A" else None
                   for arm, age in zip(adsl["ARM"], adsl["AGE"], strict=True)]
    rows = toy.run(root, event_data(), given=toy.tables(adsl))
    _, after = both(event, ages_layout(), rows)
    assert [row[1] for row in texts(after)] == ["(N=3)", "0", " ()", ", "]
    assert [row[2] for row in texts(after)] == ["(N=0)", "0", "", ""]


def test_a_percentage_over_no_subject_keeps_its_cell_in_a_column_with_subjects(event, rows):
    """tfl.denominator subjects_with_data: a percentage's own denominator may be 0 under a
    header that counts subjects. Of the subjects of 72 or more arm A has none, so its
    percentages have no value; A has four subjects and keeps "0 ", and only C, without a
    subject, shows the count alone. gen.reference is held to the same choice in
    tests/unit/test_gen_reference_v5.py."""
    data = ages_layout(body=[{"kind": "groups", "analysis": "A_SEX_O", "grouping": "SEX",
                              "cell": "{n} {pct}", "parts": {
                                  "n": {"operation": "M_CAT_n", "pattern": "XX"},
                                  "pct": {"operation": "M_CAT_pct", "pattern": "(XX.X)"}}}])
    for arm in ("Arm_A", "Arm_C"):
        assert rows[ard_of(event, "A_N_O", "M_N_n", ARM=arm)]["raw_value"] == 0
        assert rows[ard_of(event, "A_SEX_O", "M_CAT_pct", ARM=arm, SEX="Sex_M")][
            "raw_value"] is None
    before, after = both(event, data, rows)
    assert texts(before) == [["(N=4)", "(N=3)", "(N=0)"], ["0 ", "0 ( 0.0)", "0 "],
                             ["0 ", "2 (100.0)", "0 "]]
    assert texts(after) == [["(N=4)", "(N=3)", "(N=0)"], ["0 ", "0 ( 0.0)", "0"],
                            ["0 ", "2 (100.0)", "0"]]
    assert len(cell_of(after, "Sex_M", "c1")["ard"]) == 2


def test_a_header_result_without_a_value_is_no_column_without_subjects(event, rows):
    """The subjects of a column are 0 only where the header's result is 0. Planted: the count
    of arm C is null, which says nothing about its subjects; its cells stay as they were, in
    a plain column and in both columns of a group under columns.within."""
    key = ard_of(event, "A_N", "M_N_n", ARM="Arm_C")
    assert rows[key]["raw_value"] == 0
    unknown = {**rows, key: {**rows[key], "raw_value": None}}
    for data in (counts_layout(), ages_layout(), visits_layout()):
        zero = both(event, data, rows)
        assert zero[0] != zero[1]
        before, after = both(event, data, unknown)
        assert before == after
    assert [row[2] for row in texts(both(event, ages_layout(), unknown)[1])] == [
        "", "0", " ()", ", "]


def test_the_total_column_is_held_to_its_own_count(root, event, rows):
    total = {"total": {"grouping": "TOT", "label": "Total", "suffix": "_Tot"}}
    data = ages_layout(total)
    _, after = both(event, data, rows)
    assert texts(after)[0] == ["(N=4)", "(N=3)", "(N=0)", "(N=7)"]
    assert cell_of(after, "Mean (SD)", "c4")["text"].startswith("67.0 (")
    # Nobody in the safety set: every column, the total's too, is without subjects.
    adsl = {**copy.deepcopy(toy.ADSL), "SAFFL": ["N"] * 8}
    nobody = toy.run(root, event_data(), given=toy.tables(adsl))
    before, after = both(event, data, nobody)
    assert texts(before) == [["(N=0)"] * 4, ["0"] * 4, [" ()"] * 4, [", "] * 4]
    assert texts(after) == [["(N=0)"] * 4, ["0"] * 4, [""] * 4, [""] * 4]


def test_under_within_the_subjects_of_a_column_are_those_of_its_group(event, rows):
    """The count of a group stands in its first column alone; both columns of C are without
    subjects, and no column of A or B is, also where an item has no record (the men of B
    under 65)."""
    before, after = both(event, visits_layout(), rows)
    assert texts(after)[0] == ["(N=4)", "", "(N=3)", "", "(N=0)", ""]
    women, men = (texts(after)[n:n + 2] for n in (2, 5))
    assert [row[4:] for row in (*women, *men)] == [["0", "0"], ["", ""]] * 2
    assert [row[4:] for row in texts(before)[5:7]] == [["0", "0"], [" ()", " ()"]]
    assert women[1][0].startswith("65.5 (") and women[1][1] == "61.0 ()"
    assert men[1][3] == " ()"
    assert [row[:4] for row in texts(after)] == [row[:4] for row in texts(before)]
    # Rows without cells, of a heading, stay empty and name no result.
    assert all(cell["ard"] == [] for cell in after["rows"][1]["cells"])


def test_a_cell_with_its_own_zero_template_leaves_out_what_has_no_value(event, rows):
    """A group_rows block (real-4, K2) under columns.within, whose cell of a count of zero
    shows the count and the percent: in the columns of C the percent has no value and is left
    out, by the parts that have one, not by the zero template."""
    share = {"analysis": "A_SEX", "cell": "{n} {pct}", "parts": {
        "n": {"operation": "M_CAT_n", "pattern": "XX"},
        "pct": {"operation": "M_CAT_pct", "pattern": "(XX.X)"}}}
    data = ages_layout({"within": [{"id": "sex", "label": "Sex"}, {"id": "same", "label": "Sex"}]},
                       [{"kind": "group_rows", "by": ["SEX"], "cells": {
                           "sex": share, "same": copy.deepcopy(share)},
                         "zero": {"part": "n", "cell": "{n} / {pct}"}}])
    before, after = both(event, data, rows)
    assert {cell_of(before, "Sex_F", column)["text"] for column in ("c5", "c6")} == {"0 / "}
    for column in ("c5", "c6"):
        cell = cell_of(after, "Sex_F", column)
        assert cell["text"] == "0" and len(cell["ard"]) == 1
    for one, two in zip(before["rows"], after["rows"], strict=True):
        assert one["cells"][:4] == two["cells"][:4]


def test_a_column_of_a_set_is_held_to_its_own_count(event, rows):
    """columns.sets: the same arm has a count in each set. Of the subjects of 72 or more, A
    has none and B two."""
    sets = {"sets": [{"id": "all", "label": "All", "suffix": ""},
                     {"id": "old", "label": "72 or more", "suffix": "_O"}]}
    before, after = both(event, ages_layout(sets), rows)
    assert texts(after)[0] == ["(N=4)", "(N=3)", "(N=0)", "(N=0)", "(N=2)", "(N=0)"]
    assert [text == "" for text in texts(after)[2]] == [False, False, True, True, False, True]
    assert texts(before)[2][3] == " ()"


def test_an_extra_column_is_no_column_without_subjects(event, rows):
    data = ages_layout({"extra": [{"id": "p", "label": "p-value"}]})
    data["rows"][1]["rows"][0]["extra"] = {"p": {"cell": "p {p}", "parts": {"p": {
        "analysis": "A_AGE_P", "operation": "M_ANOVA_p", "pattern": "X.XXXX"}}}}
    missing = {key: {**row, "raw_value": None} if row["analysis_id"] == "A_AGE_P" else row
               for key, row in rows.items()}
    before, after = both(event, data, missing)
    assert cell_of(after, "n", "c4")["text"] == cell_of(before, "n", "c4")["text"] == "p "


def test_a_mock_shell_has_no_column_without_subjects(event):
    for data in (counts_layout(), ages_layout(), visits_layout()):
        before = {key: value for key, value in data.items() if key != "subjects"}
        assert grid.shell(event, layout.parse(data)) == grid.shell(event, layout.parse(before))


# ---- the planted defects of the results ----------------------------------------------------


def test_a_planted_missing_row_of_the_ard_is_refused_there_too(event, rows):
    """A result the ARD lacks is no result without a value: it is named, not left out."""
    for operation in ("M_CAT_pct", "M_CAT_n"):
        key = ard_of(event, "A_AE", operation, ARM="Arm_C")
        short = {name: row for name, row in rows.items() if name != key}
        with pytest.raises(grid.GridError, match="1 results of the layout are not in the ARD"):
            grid.build(event, layout.parse(counts_layout()), short)


def test_a_grid_built_without_the_key_does_not_pass_as_built_with_it(event, rows):
    """`compare_reference` walks the same plan: the grid with the key passes, and the grid of
    the layout without it does not (the text "0 " of a column without subjects)."""
    embedded = displays.reference(rows, event_data())
    parsed = layout.parse(counts_layout())
    before, after = both(event, counts_layout(), rows)
    found = grid.compare_reference(embedded, parsed, after, rows, {})
    assert (found.problems, found.equal, found.uncompared) == ([], 9, 0)
    planted = grid.compare_reference(embedded, parsed, before, rows, {})
    assert [text.split(":")[1] for text in planted.problems] == [
        f"{displays.OUTPUT}/r2/c3", f"{displays.OUTPUT}/r3/c3"]
    assert all(text.endswith("its ARD rows are not those the layout shows there")
               for text in planted.problems)


PCT_OF_C = ("A_AE", "M_CAT_pct", ("Arm_C",))


def _reference(rows, text: str | None):
    """The toy reference whose percent of arm C, a result without a value, reads `text`."""
    return displays.reference(rows, event_data(), lambda by_key: by_key[PCT_OF_C].update(
        formattedValue=text))


def test_a_planted_value_of_the_reference_for_a_part_left_out_is_a_problem(event, rows):
    """The count of arm C stands alone; the reference's percent there must be no text or the
    missing text, or the comparison names it."""
    parsed = layout.parse(counts_layout(missing="NE"))
    built = grid.build(event, parsed, rows)
    assert cell_of(built, "With an adverse event", "c3")["text"] == "0"
    assert grid.compare_reference(_reference(rows, "NE"), parsed, built, rows, {}).problems == []
    found = grid.compare_reference(_reference(rows, "(  0.0)"), parsed, built, rows, {})
    assert found.problems == [
        f"{ard_of(event, 'A_AE', 'M_CAT_pct', ARM='Arm_C')}: the reference formats this result "
        "of the output ('(  0.0)'), and no cell shows it"]


def test_a_planted_value_of_the_reference_for_a_missing_text_is_a_difference(event, rows):
    """A cell that shows the missing text alone equals the reference only where the reference
    shows no value either."""
    data = counts_layout(missing="NE")
    data["rows"][1].update(cell="{pct}", parts={"pct": data["rows"][1]["parts"]["pct"]})
    parsed = layout.parse(data)
    built = grid.build(event, parsed, rows)
    cell = cell_of(built, "With an adverse event", "c3")
    assert cell["text"] == "NE"
    same = grid.compare_reference(_reference(rows, "NE"), parsed, built, rows, {})
    assert same.equal == 8 and not [text for text in same.problems if text.startswith("cell:")]
    for planted in ("(  0.0)", ""):
        found = grid.compare_reference(_reference(rows, planted), parsed, built, rows, {})
        said = [text for text in found.problems if text.startswith(cell["id"])]
        assert len(said) == 1 and "a difference with no class" in said[0]
        assert f"reference {planted!r}" in said[0]


@pytest.mark.parametrize("other", [None, "", "1.00"])
def test_a_planted_value_beside_a_part_the_reference_has_no_text_for_is_a_difference(
        event, rows, other):
    """The mean of a column without subjects shows the missing text alone. A mean the
    reference shows there is a difference whatever it says of the standard deviation: no text
    at all too, which sent the cell away as not compared (review of catalog-5a, F1)."""
    data = {**ages_layout(), "output": displays.OUTPUT}
    parsed = layout.parse(data)
    built = grid.build(event, parsed, rows)
    cell = cell_of(built, "Mean (SD)", "c3")
    assert cell["text"] == ""

    def reference(mean):
        def change(by_key):
            by_key[("A_AGE", "M_CONT_mean", ("Arm_C",))].update(formattedValue=mean)
            by_key[("A_AGE", "M_CONT_sd", ("Arm_C",))].update(formattedValue=other)
        return displays.reference(rows, event_data(), change)

    found = grid.compare_reference(reference("5.0"), parsed, built, rows, {})
    said = [text for text in found.problems if text.startswith(cell["id"])]
    assert len(said) == 1 and "a difference with no class" in said[0], found.problems
    assert "reference '5.0" in said[0]
    # The control: where the reference shows no mean either, the cell is not compared (no
    # text for the standard deviation) or equal (the missing text).
    if other != "1.00":
        same = grid.compare_reference(reference(other), parsed, built, rows, {})
        assert not [text for text in same.problems if text.startswith(cell["id"])]


def test_a_reference_without_the_result_left_out_is_compared(event, rows):
    """A reference may hold no result at all where there is none: the count is compared."""
    embedded = displays.reference(rows, event_data())
    analysis = embedded.analyses["A_AE"]
    analysis["results"] = [result for result in analysis["results"] if not (
        result["operationId"] == "M_CAT_pct"
        and result["resultGroups"][0].get("groupId") == "Arm_C")]
    parsed = layout.parse(counts_layout())
    found = grid.compare_reference(embedded, parsed, grid.build(event, parsed, rows), rows, {})
    assert (found.problems, found.equal, found.uncompared) == ([], 9, 0)
