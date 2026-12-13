"""The amendment of catalog-4 of layout spec v0 (ADR-003; ADR-029, decision 6): a threshold
of a terms block over the columns of the groups together, on the toy event of
tests/toy_results.py, and in the house template of open-default@4.

The toy's treatment-emergent records in the safety set (worked out by hand):

    organ class  term     arm A (4 subjects)   arm B (3 subjects)   all arms together (7)
    CARD         AF       S1, 25.0 percent     -                    1 of 7, 14.29 percent
    CARD         MI       -                    S5, 33.3 percent     1 of 7, 14.29 percent
    SKIN         RASH     S2, 25.0 percent     S6, 33.3 percent     2 of 7, 28.57 percent

So at a threshold of 30 the rule "in one arm" shows MI and RASH, and the rule "all arms
together" shows nothing: the two readings of tfl.ae.socpt.threshold differ on these data.
Every check is first shown to pass and then to fail on a planted defect (rule R5).
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ars, grid, layout

CELL = {"cell": "{n} {pct}", "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"},
                                       "pct": {"operation": "M_CAT_pct", "pattern": "(XXX.X)"}}}
POOLED = {"analysis": "A_N", "operation": "M_N_n"}


def event_data() -> dict:
    """The toy event with an analysis by organ class beside the one by class and term."""
    data = displays.event_data()
    data["analyses"].append(
        toy.analysis("A_SOC1", "M_CAT", "ADAE", "USUBJID", [("ARM", True), ("SOC", True)],
                     analysisSetId="SAF", dataSubsetId="TEAE", **toy.percent_of("A_SOC1", "A_N")))
    return data


def layout_data(threshold: dict | None = None) -> dict:
    block = {"kind": "terms", "analysis": "A_SOC1", "grouping": "SOC", "sort": "alphabetical",
             **copy.deepcopy(CELL),
             "nested": {"analysis": "A_SOC", "grouping": "PT", "indent": 1}}
    if threshold is not None:
        block["threshold"] = threshold
    return {"layout": 0, "output": displays.OUTPUT, "columns": {"grouping": "ARM"},
            "rows": [{"kind": "header", "label": "", "cell": "{N}",
                      "parts": {"N": {"analysis": "A_N", "operation": "M_N_n",
                                      "pattern": "(N=XX)"}}},
                     block]}


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


def terms(event, rows, threshold: dict | None) -> list[str]:
    made = grid.build(event, layout.parse(layout_data(threshold)), rows)
    return [row["label"] for row in made["rows"] if row.get("indent", 0) == 1]


def ard_of(event, analysis: str, operation: str, **groups) -> str:
    return grid.ard_id(event, event.analyses[analysis], operation, groups)


def test_the_layout_fits_and_shows_every_term_without_a_threshold(event, rows):
    assert layout.problems(layout.parse(layout_data()), event) == []
    assert terms(event, rows, None) == ["AF", "MI", "RASH"]


def test_a_pooled_threshold_takes_the_columns_together(event, rows):
    pooled = {"part": "n", "at_least": 28, "pooled": dict(POOLED)}
    assert layout.problems(layout.parse(layout_data(pooled)), event) == []
    assert terms(event, rows, pooled) == ["RASH"]            # 2 of 7 is 28.57 percent
    assert terms(event, rows, {**pooled, "at_least": 28.6}) == []
    assert terms(event, rows, {**pooled, "at_least": 14.2}) == ["AF", "MI", "RASH"]
    assert terms(event, rows, {**pooled, "at_least": 14.3}) == ["RASH"]   # 1 of 7 is 14.29


def test_the_two_readings_differ_on_the_same_data(event, rows):
    # In one arm: MI is 33.3 percent of arm B, RASH too. Together: no term reaches 30.
    assert terms(event, rows, {"part": "pct", "at_least": 30}) == ["MI", "RASH"]
    assert terms(event, rows, {"part": "n", "at_least": 30, "pooled": dict(POOLED)}) == []
    # Planted defect: the pooled rule read as the rule of one arm shows the two terms.
    assert terms(event, rows, {"part": "pct", "at_least": 30}) != \
        terms(event, rows, {"part": "n", "at_least": 30, "pooled": dict(POOLED)})


def test_an_organ_class_goes_with_its_last_term(event, rows):
    made = grid.build(event, layout.parse(layout_data(
        {"part": "n", "at_least": 28, "pooled": dict(POOLED)})), rows)
    assert [(row.get("indent", 0), row["label"]) for row in made["rows"]][1:] == \
        [(0, "SKIN"), (1, "RASH")]


def planted(event, rows, subjects: dict[str, float], counts: dict[tuple[str, str], float]):
    """The ARD with other numbers of subjects per arm and other counts of a term."""
    more = copy.deepcopy(rows)
    for arm, value in subjects.items():
        more[ard_of(event, "A_N", "M_N_n", ARM=("id", arm))]["raw_value"] = value
    for (arm, term), value in counts.items():
        more[ard_of(event, "A_SOC", "M_CAT_n", ARM=("id", arm), SOC=("value", "SKIN"),
                    PT=("value", term))]["raw_value"] = value
    return more


def test_the_pooled_comparison_is_exact_at_the_threshold(event, rows):
    # 13 subjects of 260 are exactly 5 percent: "at least 5 percent" shows the term.
    more = planted(event, rows, {"Arm_A": 160, "Arm_B": 100},
                   {("Arm_A", "RASH"): 7, ("Arm_B", "RASH"): 6})
    at = {"part": "n", "at_least": 5, "pooled": dict(POOLED)}
    assert terms(event, more, at) == ["RASH"]
    assert terms(event, more, {**at, "at_least": 5.01}) == []
    # 33 of 3000 are exactly 1.1 percent. In binary floating point 1.1 * 3000 is larger
    # than 3300, so a comparison of products of floats would hide the term (the planted
    # defect this test is for): the threshold is read as the decimal number it is written as.
    assert 1.1 * 3000 > 100 * 33
    more = planted(event, rows, {"Arm_A": 2000, "Arm_B": 1000},
                   {("Arm_A", "RASH"): 22, ("Arm_B", "RASH"): 11})
    assert terms(event, more, {**at, "at_least": 1.1}) == ["RASH"]
    assert terms(event, more, {**at, "at_least": 1.11}) == []


def test_columns_without_subjects_show_no_term(event, rows):
    more = planted(event, rows, {"Arm_A": 0, "Arm_B": 0}, {})
    assert terms(event, more, {"part": "n", "at_least": 0, "pooled": dict(POOLED)}) == []


@pytest.mark.parametrize(("threshold", "message"), [
    ({"part": "n", "at_least": 5, "pooled": {"analysis": "A_N"}}, "threshold.pooled"),
    ({"part": "n", "at_least": 5, "pooled": "A_N"}, "threshold.pooled"),
    ({"part": "n", "at_least": 5, "pooled": {"analysis": "A_N", "operation": ""}},
     "threshold.pooled"),
    ({"part": "n", "at_least": 5, "pooled": dict(POOLED), "over": "all"}, "threshold"),
    ({"part": "n", "pooled": dict(POOLED)}, "threshold"),
])
def test_the_keys_of_a_pooled_threshold_are_checked(threshold, message):
    with pytest.raises(layout.LayoutError, match=message):
        layout.parse(layout_data(threshold))


@pytest.mark.parametrize(("pooled", "message"), [
    ({"analysis": "A_NONE", "operation": "M_N_n"}, "which is not in the reporting event"),
    ({"analysis": "A_N", "operation": "M_CAT_n"}, "is not an operation of its method"),
    ({"analysis": "A_SOC1", "operation": "M_CAT_n"},
     "is not split by the column grouping ARM alone"),
])
def test_what_a_pooled_threshold_names_is_held_against_the_event(event, pooled, message):
    found = layout.problems(layout.parse(layout_data(
        {"part": "n", "at_least": 5, "pooled": pooled})), event)
    assert any(message in problem for problem in found), found


# ---- the house template of open-default@4 (ADR-029, decision 6) -----------------------------

PAIR = ("catalog@4", "open-default@4")


@pytest.mark.parametrize(("value", "wanted"), [
    ({"rule": "none"}, None),
    ({"rule": "min_percent_any_arm", "percent": 5}, layout.Threshold("pct", 5.0)),
    ({"rule": "min_percent_overall", "percent": 2.5},
     layout.Threshold("n", 2.5, ("An_AESOCPT_N", "Mth_Count_n"))),
])
def test_the_house_template_compiles_each_rule_of_the_threshold(root, value, wanted):
    from specfirst.compile import checks
    from specfirst.compile import house as house_module
    from specfirst.compile.compiler import compile_decisions

    catalog, house = house_module.load_pair(root, *PAIR)
    key = ("tfl.ae.socpt.threshold", "tfl-ae-soc-pt")
    vector = [{**record, "value": value} if (record["id"], record["unit"]) == key else record
              for record in checks.base_vector(catalog, house)]
    compiled = compile_decisions(catalog, house, vector, "../house", allow_proposed=True)
    assert checks.layout_problems(compiled) == []
    soc = layout.parse(compiled.layouts["tfl-ae-soc-pt"])
    block = next(block for block in soc.blocks if block.kind == "terms")
    assert block.threshold == wanted
