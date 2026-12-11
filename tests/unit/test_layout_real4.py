"""The layout keys of real-4's two display rules (ADR-044, decision 7), on the toy event of
tests/toy_results.py: the keys of display.pvalue on a part (`above`, `flag`,
`trailing_zeros`, `rounding_steps`, beside std-2c's `below`) and display.truncate on the
levels of a terms block (`truncate`). A layout without them is built as before
(tests/unit/test_layout_std2c.py holds the earlier keys).
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, grid, layout

CELL = {"cell": "{n} {pct}", "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"},
                                       "pct": {"operation": "M_CAT_pct", "pattern": "(XXX.X)"}}}


def event_data() -> dict:
    """The toy event with an analysis by organ class (the first level of a terms block)."""
    data = displays.event_data()
    data["analyses"].append(
        toy.analysis("A_SOC1", "M_CAT", "ADAE", "USUBJID", [("ARM", True), ("SOC", True)],
                     analysisSetId="SAF", dataSubsetId="TEAE", **toy.percent_of("A_SOC1", "A_N")))
    return data


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


def p_layout(**keys) -> dict:
    """A groups block with the p-value of a test in an extra column, shown with `keys`."""
    return {"layout": 0, "output": displays.OUTPUT, "columns": {
        "grouping": "ARM", "extra": [{"id": "p", "label": "p-value"}]},
        "rows": [{"kind": "groups", "analysis": "A_SEX", "grouping": "SEX",
                  **copy.deepcopy(CELL), "extra": {"p": {"cell": "{p}", "parts": {
                      "p": {"analysis": "A_SEX_P", "operation": "M_CHISQ_p",
                            "pattern": "X.XXX", **keys}}}}}]}


def p_text(event, rows, value: float, **keys) -> str:
    key = grid.ard_id(event, event.analyses["A_SEX_P"], "M_CHISQ_p", {})
    changed = copy.deepcopy(rows)
    changed[key]["raw_value"] = value
    return grid.build(event, layout.parse(p_layout(**keys)), changed)["rows"][0]["cells"][-1][
        "text"]


E25 = {"above": ">0.99", "flag": {"below": 0.15, "text": "*"}, "trailing_zeros": "dropped",
       "rounding_steps": "twice"}


@pytest.mark.parametrize(("value", "keys", "text"), [
    (0.995, E25, ">0.99"),
    (0.14996, E25, "0.15*"),  # twice: 0.1500, then 0.150; the flag reads 0.14996
    (0.25, E25, "0.25"),
    (0.0002, E25, "0.000*"),  # a number shown as zero keeps its zeros
    (0.04449, E25, "0.045*"),
    (0.04449, {}, "0.044"),  # without the keys: display.pattern
    (0.25, {}, "0.250"),
    (0.995, {}, "0.995"),
    (0.0004, {"below": "<0.001", "flag": {"below": 0.15, "text": "*"}}, "<0.001*"),
    (0.0004, {"below": "<0.001"}, "<0.001"),  # std-2c's key alone, as before
])
def test_the_keys_of_display_pvalue_reach_the_grid(event, rows, value, keys, text):
    assert p_text(event, rows, value, **keys) == text


def test_a_mock_shell_shows_the_mask(event):
    shell = grid.shell(event, layout.parse(p_layout(**E25)))
    assert shell["rows"][0]["cells"][-1]["text"] == "x.xxx"


@pytest.mark.parametrize(("planted", "message"), [
    ({"above": ">0.99 or 1"}, "names 2 numbers"),
    ({"above": "high"}, "names 0 numbers"),
    ({"above": 0.99}, "'above' must be text"),
    ({"flag": {"below": 0.15}}, "'flag' gives the number"),
    ({"flag": {"below": True, "text": "*"}}, "'flag' gives the number"),
    ({"flag": {"below": 0.15, "text": ""}}, "'flag' gives the number"),
    ({"trailing_zeros": "none"}, "'trailing_zeros' must be one of kept, dropped"),
    ({"rounding_steps": "thrice"}, "'rounding_steps' must be one of once, twice"),
    ({"leading_zero": "dropped"}, "may have an 'analysis'"),
])
def test_the_keys_of_display_pvalue_are_checked(planted, message):
    with pytest.raises(layout.LayoutError, match=message):
        layout.parse(p_layout(**planted))


def test_the_keys_of_display_pvalue_need_a_pattern():
    data = p_layout(above=">0.99")
    part = data["rows"][0]["extra"]["p"]["parts"]["p"]
    del part["pattern"]
    part["relative"] = 1
    with pytest.raises(layout.LayoutError, match="'above' needs a pattern"):
        layout.parse(data)


# ---- display.truncate ------------------------------------------------------------------


def terms_layout(**keys) -> dict:
    nested = {"analysis": "A_SOC", "grouping": "PT", "indent": 1}
    nested.update(keys.pop("nested", {}))
    return {"layout": 0, "output": displays.OUTPUT, "columns": {"grouping": "ARM"},
            "rows": [{"kind": "terms", "analysis": "A_SOC1", "grouping": "SOC",
                      "sort": "alphabetical", **copy.deepcopy(CELL), "nested": nested,
                      **keys}]}


def labels(made: dict) -> list[tuple[int, str]]:
    return [(row.get("indent", 0), row["label"]) for row in made["rows"]]


def test_truncate_cuts_the_labels_of_each_level(event, rows):
    whole = [(0, "CARD"), (1, "AF"), (1, "MI"), (0, "SKIN"), (1, "RASH")]
    assert labels(grid.build(event, layout.parse(terms_layout()), rows)) == whole
    made = grid.build(event, layout.parse(terms_layout(truncate=3)), rows)
    assert labels(made) == [(0, "CAR"), (1, "AF"), (1, "MI"), (0, "SKI"), (1, "RASH")]
    made = grid.build(event, layout.parse(terms_layout(truncate=3, nested={"truncate": 1})),
                      rows)
    assert labels(made) == [(0, "CAR"), (1, "A"), (1, "M"), (0, "SKI"), (1, "R")]
    # The cells are those of the whole values.
    cut = grid.build(event, layout.parse(terms_layout(truncate=3, nested={"truncate": 1})), rows)
    plain = grid.build(event, layout.parse(terms_layout()), rows)
    assert [[cell["ard"] for cell in row["cells"]] for row in cut["rows"]] == \
        [[cell["ard"] for cell in row["cells"]] for row in plain["rows"]]


@pytest.mark.parametrize("keys", [{"truncate": 0}, {"truncate": "40"}, {"truncate": True},
                                  {"nested": {"truncate": -1}}])
def test_truncate_is_a_whole_number_from_1(keys):
    with pytest.raises(layout.LayoutError, match="'truncate' is a number of characters"):
        layout.parse(terms_layout(**keys))
