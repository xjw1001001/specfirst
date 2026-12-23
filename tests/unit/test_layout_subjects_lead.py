"""A layout with both `subjects` (ADR-003, amendment of catalog-5a) and an extra cell on the
lead row of a group_rows block (`lead.extra`, amendment of real-5), under columns.within, on
the toy event of tests/unit/test_layout_lead_extra.py. The two came from two tracks and meet
in the lead row of a column without subjects; each case is first shown to work and then held
to a planted defect (rule R5).

A column without subjects shows of a cell only the parts that have a value, in the lead row as
in the rows below it. An extra column has no subjects to count: its cells stay as they are,
on the lead row and on the rows, also where a result has no value.

By hand (the age, under 65 and 65 or more): arm A 61, 55 and 70; arm B 64 and 72, 80; arm C
none, so C is the column without subjects.
"""

from __future__ import annotations

import pytest
import test_layout_lead_extra as lead_extra
import toy_results as toy
from test_layout_within_extra import HEADER, body, p_cell

from specfirst.machine import ars, grid, layout

ITEMS = {"lo": "LO", "hi": "HI"}
LEAD = ["2 (58.0)", "1 (70.0)", "1 (64.0)", "2 (76.0)"]
WOMEN = ["1 (61.0)", "1 (70.0)", "1 (64.0)", "0 (NE)"]
MEN = ["1 (55.0)", "0 (NE)", "0 (NE)", "2 (76.0)"]
OVERALL = lead_extra.OVERALL


def event_data() -> dict:
    """The event of the lead row's extra cell with the ages by arm, and by arm and sex, in
    each category; and an exact test of one arm, which has no value."""
    data = lead_extra.event_data()
    saf = {"analysisSetId": "SAF"}
    for name in ITEMS.values():
        data["analyses"] += [
            toy.analysis(f"A_AGE_{name}", "M_CONT", "ADSL", "AGE", [("ARM", True)], **saf,
                         dataSubsetId=name),
            toy.analysis(f"A_AGE_{name}_S", "M_CONT", "ADSL", "AGE",
                         [("ARM", True), ("SEX", True)], **saf, dataSubsetId=name)]
    data["analyses"].append(toy.analysis("A_P_ONE", "M_FISHER", "ADSL", "USUBJID",
                                         [("ARM", False), ("AGEG", False)], **saf,
                                         dataSubsetId="ARM_A"))
    return data


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    data = event_data()
    data["analyses"] = [item for item in data["analyses"]
                        if item["id"] not in lead_extra.NOT_RUN]
    return toy.run(root, data)


def age_cell(analysis: str) -> dict:
    return {"analysis": analysis, "cell": "{n} ({mean})",
            "parts": {"n": {"operation": "M_CONT_n", "pattern": "XX"},
                      "mean": {"operation": "M_CONT_mean", "pattern": "XX.X"}}}


def both_layout(analysis: str = "A_P_ALL", cell: str = "{p}", **keys) -> dict:
    """The count and mean age in each category by sex, the same over both sexes on the lead
    row "n", and there the p-value; `keys` at the top level, a key given None taken away."""
    data = lead_extra.lead_layout(extra=p_cell(analysis))
    data["rows"][0] = HEADER
    block = data["rows"][1]
    block["lead"]["extra"]["p"]["cell"] = cell
    block["lead"]["cells"] = {item: age_cell(f"A_AGE_{name}") for item, name in ITEMS.items()}
    block["cells"] = {item: age_cell(f"A_AGE_{name}_S") for item, name in ITEMS.items()}
    data.update({"subjects": "N", "missing": "NE", **keys})
    return {key: value for key, value in data.items() if value is not None}


def test_the_lead_row_follows_the_rule_and_its_extra_cell_stays(event, rows, root):
    parsed = layout.parse(both_layout())
    assert layout.problems(parsed, event) == []
    built = grid.build(event, parsed, rows)
    assert body(built) == [("n", [*LEAD, "0", "0", OVERALL]),
                           ("Sex_F", [*WOMEN, "0", "0", ""]), ("Sex_M", [*MEN, "0", "0", ""])]
    lead = next(row for row in built["rows"] if row["label"] == "n")
    arm = {"ARM": ("id", "Arm_C")}
    assert [cell["ard"] for cell in lead["cells"][4:]] == [
        [grid.ard_id(event, event.analyses["A_AGE_LO"], "M_CONT_n", arm)],
        [grid.ard_id(event, event.analyses["A_AGE_HI"], "M_CONT_n", arm)],
        [grid.ard_id(event, event.analyses["A_P_ALL"], "M_FISHER_p", {})]]
    assert grid.grid_problems(built, root) == []


def test_without_the_key_only_the_column_without_subjects_differs(event, rows):
    """The control: the key changes the cells of arm C and no other, on every row."""
    before = body(grid.build(event, layout.parse(both_layout(subjects=None)), rows))
    after = body(grid.build(event, layout.parse(both_layout()), rows))
    assert [(texts[:4], texts[6]) for _, texts in before] == [
        (texts[:4], texts[6]) for _, texts in after]
    assert [texts[4:6] for _, texts in before] == [["0 (NE)", "0 (NE)"]] * 3
    assert [texts[4:6] for _, texts in after] == [["0", "0"]] * 3


def test_an_extra_cell_without_a_value_keeps_its_template(event, rows):
    """An extra column is not a column without subjects: the text around a p-value that
    cannot be calculated stays."""
    built = grid.build(event, layout.parse(both_layout("A_P_ONE", "p = {p}")), rows)
    assert [texts[-1] for _, texts in body(built)] == ["p = NE", "", ""]


def test_a_mock_shell_knows_no_column_without_subjects(event):
    shell = body(grid.shell(event, layout.parse(both_layout())))
    assert shell[0] == ("n", ["xx (xx.x)"] * 6 + ["x.xxx"])
