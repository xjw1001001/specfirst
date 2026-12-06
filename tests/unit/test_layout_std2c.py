"""The amendment of std-2c of layout spec v0 (ADR-003; ADR-024, decision 4): the total
column, the rounding rule, the cell of a count of zero, the sorts and the threshold of a
terms block, a part of the same records, a groups block on a data-driven grouping, and the
part keys `below` and `relative`; on the toy event of tests/toy_results.py.

The toy's treatment-emergent records in the safety set (worked out by hand):

    organ class  term     arm A    arm B
    CARD         AF       S1       -
    CARD         MI       -        S5
    SKIN         RASH     S2       S6

Arm A has 4 subjects, arm B 3 and arm C none: the total has 7. Every check is first shown
to pass on the unchanged inputs and then to fail on a planted defect (rule R5).
"""

from __future__ import annotations

import copy

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.machine import ard, ars, grid, layout

TOTAL = {"grouping": "TOT", "label": "Total", "suffix": "_Tot"}
CELL = {"cell": "{n} {pct}", "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"},
                                       "pct": {"operation": "M_CAT_pct", "pattern": "(XXX.X)"}}}
ZERO = {"part": "n", "cell": "{n}"}


def event_data(sex_driven: bool = False) -> dict:
    """The toy event with a total grouping and the twins of its analyses, an analysis by
    organ class, and copies of the analyses of the events (the same records, split the same
    way: the number of events beside the number of subjects)."""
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
        toy.analysis("A_SOC1", "M_CAT", "ADAE", "USUBJID", [("ARM", True), ("SOC", True)],
                     analysisSetId="SAF", dataSubsetId="TEAE", **toy.percent_of("A_SOC1", "A_N")),
        toy.analysis("A_N_Tot", "M_N", "ADSL", "USUBJID", [("TOT", True)], analysisSetId="SAF"),
        toy.analysis("A_TEAE_Tot", "M_CAT", "ADAE", "USUBJID", [("TOT", True)],
                     analysisSetId="SAF", dataSubsetId="TEAE",
                     **toy.percent_of("A_TEAE_Tot", "A_N_Tot")),
        toy.analysis("A_SOC1_Tot", "M_CAT", "ADAE", "USUBJID", [("TOT", True), ("SOC", True)],
                     analysisSetId="SAF", dataSubsetId="TEAE",
                     **toy.percent_of("A_SOC1_Tot", "A_N_Tot")),
        toy.analysis("A_SOC_Tot", "M_CAT", "ADAE", "USUBJID",
                     [("TOT", True), ("SOC", True), ("PT", True)], analysisSetId="SAF",
                     dataSubsetId="TEAE", **toy.percent_of("A_SOC_Tot", "A_N_Tot")),
    ]
    for name in ("A_TEAE", "A_SOC1", "A_SOC"):
        for suffix in ("", "_Tot"):
            twin = copy.deepcopy(next(a for a in data["analyses"] if a["id"] == name + suffix))
            twin["id"] = f"{name}E{suffix}"
            for reference in twin["referencedAnalysisOperations"]:
                if reference["analysisId"] == name + suffix:
                    reference["analysisId"] = twin["id"]
            data["analyses"].append(twin)
    return data


def layout_data() -> dict:
    return {
        "layout": 0, "output": displays.OUTPUT, "rounding": "half_away_from_zero",
        "columns": {"grouping": "ARM", "total": dict(TOTAL)},
        "rows": [
            {"kind": "header", "label": "", "cell": "{N}",
             "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}},
            {"kind": "analyses", **copy.deepcopy(CELL), "zero": dict(ZERO),
             "analyses": [{"id": "A_TEAE", "label": "Any event"}]},
            {"kind": "terms", "analysis": "A_SOC1", "grouping": "SOC", "sort": "alphabetical",
             **copy.deepcopy(CELL), "zero": dict(ZERO),
             "nested": {"analysis": "A_SOC", "grouping": "PT", "indent": 1}},
        ],
    }


@pytest.fixture(scope="module")
def event():
    return ars.index(event_data())


@pytest.fixture(scope="module")
def rows(root):
    return toy.run(root, event_data())


def built(event, rows, data: dict) -> dict:
    return grid.build(event, layout.parse(data), rows)


def texts(made: dict) -> dict[tuple[str, str], str]:
    columns = {column["id"]: column["label"] for column in made["columns"]}
    return {(row["label"], columns[cell["column"]]): cell["text"]
            for row in made["rows"] for cell in row["cells"]}


def cells(made: dict) -> dict[tuple[str, str], dict]:
    columns = {column["id"]: column["label"] for column in made["columns"]}
    return {(row["label"], columns[cell["column"]]): cell
            for row in made["rows"] for cell in row["cells"]}


def labels(made: dict) -> list[tuple[int, str]]:
    return [(row.get("indent", 0), row["label"]) for row in made["rows"]]


def ard_of(event, analysis: str, operation: str, **groups) -> str:
    return grid.ard_id(event, event.analyses[analysis], operation, groups)


def test_the_total_column_shows_the_twins(event, rows):
    made = built(event, rows, layout_data())
    assert [column["label"] for column in made["columns"]] == \
        ["Arm_A", "Arm_B", "Arm_C", "Total"]
    found = texts(made)
    assert [found[("", arm)] for arm in ("Arm_A", "Arm_B", "Arm_C", "Total")] == \
        ["(N=4)", "(N=3)", "(N=0)", "(N=7)"]
    assert found[("Any event", "Total")] == "4 ( 57.1)"
    assert found[("SKIN", "Total")] == "2 ( 28.6)"
    assert found[("RASH", "Total")] == "2 ( 28.6)"
    total = cells(made)[("Any event", "Total")]["ard"]
    assert total == [ard_of(event, "A_TEAE_Tot", "M_CAT_n", TOT=("id", "Tot_1")),
                     ard_of(event, "A_TEAE_Tot", "M_CAT_pct", TOT=("id", "Tot_1"))]
    # Without the key the layout is built as before: no total column.
    plain = layout_data()
    del plain["columns"]["total"]
    assert [column["label"] for column in built(event, rows, plain)["columns"]] == \
        ["Arm_A", "Arm_B", "Arm_C"]


def test_a_total_without_its_twin_is_refused(root):
    data = event_data()
    data["analyses"] = [a for a in data["analyses"] if a["id"] != "A_SOC1_Tot"]
    found = layout.problems(layout.parse(layout_data()), ars.index(data))
    assert any("'A_SOC1_Tot' is not in the reporting event" in problem for problem in found)
    data = event_data()
    twin = next(a for a in data["analyses"] if a["id"] == "A_TEAE_Tot")
    twin["orderedGroupings"][0]["groupingId"] = "ARM"
    found = layout.problems(layout.parse(layout_data()), ars.index(data))
    assert any("'A_TEAE_Tot' is not 'A_TEAE' split by TOT" in problem for problem in found)


def test_a_count_of_zero_shows_its_own_cell(event, rows):
    made = built(event, rows, layout_data())
    found = cells(made)
    # Arm C has no subject: a count of 0 and no percent; the zero cell shows the count.
    assert found[("Any event", "Arm_C")]["text"] == "0"
    assert found[("Any event", "Arm_C")]["ard"] == [
        ard_of(event, "A_TEAE", "M_CAT_n", ARM=("id", "Arm_C"))]
    assert found[("Any event", "Arm_A")]["text"] == "2 ( 50.0)"
    without = layout_data()
    del without["rows"][1]["zero"]
    plain = cells(built(event, rows, without))[("Any event", "Arm_C")]
    assert plain["text"] == "0 " and len(plain["ard"]) == 2


def test_the_rounding_rule_reaches_every_pattern(event, rows):
    data = layout_data()
    data["rows"][1]["parts"]["pct"]["pattern"] = "(XXX)"
    key = ard_of(event, "A_TEAE", "M_CAT_pct", ARM=("id", "Arm_A"))
    halves = copy.deepcopy(rows)
    halves[key]["raw_value"] = 2.5
    assert texts(built(event, halves, data))[("Any event", "Arm_A")] == "2 (3)"
    data["rounding"] = "half_even"
    assert texts(built(event, halves, data))[("Any event", "Arm_A")] == "2 (2)"
    data["rounding"] = "half_up_somehow"
    with pytest.raises(layout.LayoutError, match="rounding"):
        layout.parse(data)


def test_the_sorts_of_a_terms_block(event, rows):
    assert labels(built(event, rows, layout_data()))[2:] == \
        [(0, "CARD"), (1, "AF"), (1, "MI"), (0, "SKIN"), (1, "RASH")]
    more = copy.deepcopy(rows)
    more[ard_of(event, "A_SOC1", "M_CAT_n", ARM=("id", "Arm_A"),
                SOC=("value", "SKIN"))]["raw_value"] = 3
    data = layout_data()
    data["rows"][2].update(sort="descending", by="n")
    assert labels(built(event, more, data))[2:] == \
        [(0, "SKIN"), (1, "RASH"), (0, "CARD"), (1, "AF"), (1, "MI")]
    # In the column of arm B, MI (1) comes before AF (none); the organ classes stay A to Z.
    data["rows"][2].update(sort="descending_in_column", by="n", column="Arm_B")
    assert labels(built(event, more, data))[2:] == \
        [(0, "CARD"), (1, "MI"), (1, "AF"), (0, "SKIN"), (1, "RASH")]
    data["rows"][2]["column"] = "Arm_D"
    with pytest.raises(grid.GridError, match="names the column 'Arm_D'"):
        built(event, more, data)


def test_the_threshold_of_a_terms_block(event, rows):
    data = layout_data()
    data["rows"][2]["threshold"] = {"part": "pct", "at_least": 30}
    # AF is 25.0 in arm A only; MI 33.3 in arm B; RASH 25.0 and 33.3; the total is not read.
    assert labels(built(event, rows, data))[2:] == \
        [(0, "CARD"), (1, "MI"), (0, "SKIN"), (1, "RASH")]
    data["rows"][2]["threshold"]["at_least"] = 34
    assert labels(built(event, rows, data))[2:] == []


def test_a_part_of_the_same_records(event, rows):
    data = layout_data()
    data["rows"][1].update(cell="{n} {pct} {e}", zero={"part": "n", "cell": "{n} {e}"})
    data["rows"][1]["parts"]["e"] = {"analysis": "A_TEAEE", "operation": "M_CAT_n",
                                     "pattern": "XX"}
    data["rows"][2].update(cell="{n} {pct} {e}")
    data["rows"][2]["parts"]["e"] = {"analysis": "A_SOC1E", "operation": "M_CAT_n",
                                     "pattern": "XX"}
    data["rows"][2]["nested"]["parts"] = {"e": "A_SOCE"}
    assert layout.problems(layout.parse(data), event) == []
    found = texts(built(event, rows, data))
    assert found[("Any event", "Total")] == "4 ( 57.1) 4"
    assert found[("RASH", "Arm_B")] == "1 ( 33.3) 1"
    assert found[("Any event", "Arm_C")] == "0 0"
    # The result of another row stays refused (the review of real-3a, F3).
    data["rows"][1]["parts"]["e"]["analysis"] = "A_SEX"
    assert any("shows a result of 'A_SEX', which none of its results is computed from" in p
               for p in layout.problems(layout.parse(data), event))


def test_a_groups_block_on_a_data_driven_grouping(root):
    data = event_data(sex_driven=True)
    event = ars.index(data)
    rows = toy.run(root, data)
    shown = {"layout": 0, "output": displays.OUTPUT, "columns": {"grouping": "ARM"},
             "rows": [{"kind": "groups", "analysis": "A_SEX", "grouping": "SEX",
                       "section": "Sex", **copy.deepcopy(CELL), "labels": {"F": "Female"},
                       "extra": {}}]}
    shown["columns"]["extra"] = [{"id": "p", "label": "p-value"}]
    shown["rows"][0]["extra"] = {"p": {"cell": "{p}", "parts": {
        "p": {"analysis": "A_SEX_P", "operation": "M_CHISQ_p"}}}}
    parsed = layout.parse(shown)
    assert layout.problems(parsed, event) == []
    made = grid.build(event, parsed, rows)
    assert labels(made) == [(0, "Female"), (0, "M")]
    p_value = [cell["text"] for row in made["rows"] for cell in row["cells"]
               if cell["column"] == "c4"]
    assert p_value[0] and p_value[1] == ""  # the p-value stands in the first row
    shell = grid.shell(event, parsed)
    assert labels(shell) == [(0, "<Sex>")]


def test_below_shows_a_p_value_under_the_smallest_shown(root):
    data = event_data()
    event = ars.index(data)
    rows = toy.run(root, data)
    shown = {"layout": 0, "output": displays.OUTPUT, "columns": {
        "grouping": "ARM", "extra": [{"id": "p", "label": "p-value"}]},
        "rows": [{"kind": "groups", "analysis": "A_SEX", "grouping": "SEX",
                  **copy.deepcopy(CELL), "extra": {"p": {"cell": "{p}", "parts": {
                      "p": {"analysis": "A_SEX_P", "operation": "M_CHISQ_p",
                            "pattern": "X.XXX", "below": "<0.001"}}}}}]}
    key = grid.ard_id(event, event.analyses["A_SEX_P"], "M_CHISQ_p", {})
    for value, text in ((0.0004, "<0.001"), (0.0012, "0.001"), (0.001, "0.001")):
        changed = copy.deepcopy(rows)
        changed[key]["raw_value"] = value
        made = grid.build(event, layout.parse(shown), changed)
        assert made["rows"][0]["cells"][-1]["text"] == text, value


RELATIVE = {"layout": 0, "output": displays.OUTPUT, "columns": {"grouping": "ARM"},
            "rows": [{"kind": "statistics", "analysis": "A_AGE", "rows": [
                {"label": "Mean, SD", "cell": "{mean} ({sd})",
                 "parts": {"mean": {"operation": "M_CONT_mean", "relative": 1},
                           "sd": {"operation": "M_CONT_sd", "relative": 2}}},
                {"label": "Min, Max", "cell": "{min}, {max}",
                 "parts": {"min": {"operation": "M_CONT_min", "relative": 0},
                           "max": {"operation": "M_CONT_max", "relative": 0}}}]}]}


def test_relative_decimals_need_the_decimals_of_the_data(event, rows):
    parsed = layout.parse(copy.deepcopy(RELATIVE))
    assert layout.problems(parsed, event) == []
    assert grid.shell(event, parsed)["rows"][0]["cells"][0]["text"] == "xx.x (xx.xx)"
    with pytest.raises(grid.GridError, match="not given the decimals of the data of A_AGE"):
        grid.build(event, parsed, rows)
    with pytest.raises(grid.GridError, match="i23.relative-decimals"):
        grid.build(event, parsed, rows, {"A_OTHER": 1})


def of_age(rows: dict, arm: str | None = None) -> dict[str, dict]:
    """The ARD rows of the continuous summary of AGE by arm (A_AGE), of one arm or all."""
    return {key: row for key, row in rows.items() if row["analysis_id"] == "A_AGE"
            and (arm is None or row.get("group1_groupId") == arm)}


@pytest.mark.parametrize(("ages", "decimals", "texts"), [
    # Arm A in the safety set: S1 to S3 (S4 has no age); arm B: S5 to S7 (64, 72, 80; the
    # mean 72, the SD 8); arm C: no subject. Whole ages: no decimals.
    ((61.0, 70.0, 55.0), 0, (("62.0 ( 7.55)", "72.0 ( 8.00)"), ("55, 70", "64, 80"))),
    # One age of arm A with two decimals: the mean 186.25 / 3 = 62.0833 with three, the SD
    # sqrt(113.5417 / 2) = 7.5346 with four; arm B's data have none, and its cells in the
    # same rows take the decimals of the row (the review of std-2c2, F2).
    ((61.25, 70.0, 55.0), 2, (("62.083 ( 7.5346)", "72.000 ( 8.0000)"),
                              ("55.00, 70.00", "64.00, 80.00"))),
])
def test_relative_decimals_follow_the_data(root, ages, decimals, texts):
    """i23.relative-decimals: the engine gives the decimals of the data of each result of a
    continuous summary, the largest among the values of its cell; a part with `relative`
    shows the largest of its row plus its own."""
    adsl = copy.deepcopy(toy.ADSL)
    adsl["AGE"][:3] = list(ages)
    data = event_data()
    engine = toy.engine(root, data, given=toy.tables(adsl))
    found = {row["id"]: row for row in engine.run()}
    known = engine.data_decimals()
    assert set(known) == set(of_age(found, "Arm_A")) | set(of_age(found, "Arm_B"))
    assert {known[key] for key in of_age(found, "Arm_A")} == {decimals}
    assert {known[key] for key in of_age(found, "Arm_B")} == {0}
    made = grid.build(ars.index(data), layout.parse(copy.deepcopy(RELATIVE)), found, known)
    assert tuple(tuple(cell["text"] for cell in row["cells"][:2])
                 for row in made["rows"]) == texts


def test_relative_decimals_are_taken_by_row(event, rows):
    """The review of std-2c2, F2: the decimals of a row are the largest among the results
    it shows, not those of the analysis: a row of another group (here the row of the
    minimum and maximum, given other decimals) keeps its own."""
    parsed = layout.parse(copy.deepcopy(RELATIVE))
    known = {key: (2 if row["operation_id"] in ("M_CONT_mean", "M_CONT_sd")
                   and row["group1_groupId"] == "Arm_B" else 0)
             for key, row in of_age(rows).items()}
    made = grid.build(event, parsed, rows, known)
    assert [[cell["text"] for cell in row["cells"][:2]] for row in made["rows"]] == [
        ["62.000 ( 7.5498)", "72.000 ( 8.0000)"], ["55, 70", "64, 80"]]


def test_relative_decimals_by_group_of_a_row_grouping(root):
    """The decimals of the data are those of each cell, so the groups of a row grouping
    (a parameter, a sex) each keep their own: AGE by arm and sex, one age of a woman of
    arm A with two decimals."""
    adsl = copy.deepcopy(toy.ADSL)
    adsl["AGE"][0] = 61.25
    data = event_data()
    data["analyses"].append(toy.analysis("A_AGE_SEX", "M_CONT", "ADSL", "AGE",
                                         [("ARM", True), ("SEX", True)], analysisSetId="SAF"))
    engine = toy.engine(root, data, given=toy.tables(adsl))
    found = {row["id"]: row for row in engine.run()}
    known = engine.data_decimals()
    by_group = {(row["group1_groupId"], row["group2_groupId"]): known[key]
                for key, row in found.items()
                if row["analysis_id"] == "A_AGE_SEX" and key in known}
    assert by_group == {("Arm_A", "Sex_F"): 2, ("Arm_A", "Sex_M"): 0,
                        ("Arm_B", "Sex_F"): 0, ("Arm_B", "Sex_M"): 0}


def test_a_derived_value_shows_bounded_decimals(root):
    """The review of std-2c2, F2: a value derived without rounding (a BMI, 70.3 / 1.651 **
    2) has DATA_DECIMALS decimals, not the 15 of its float, and a pattern the rounding
    cannot take is refused by the grid builder (GridError), not raised past it."""
    adsl = copy.deepcopy(toy.ADSL)
    adsl["AGE"][:3] = [70.3 / 1.651 ** 2, 70.0, 55.0]
    data = event_data()
    engine = toy.engine(root, data, given=toy.tables(adsl))
    found = {row["id"]: row for row in engine.run()}
    known = engine.data_decimals()
    assert {known[key] for key in of_age(found, "Arm_A")} == {ard.DATA_DECIMALS}
    event = ars.index(data)
    parsed = layout.parse(copy.deepcopy(RELATIVE))
    made = grid.build(event, parsed, found, known)
    mean, sd = made["rows"][0]["cells"][0]["text"].split(" (")
    assert len(mean.partition(".")[2]) == ard.DATA_DECIMALS + 1
    assert len(sd.rstrip(")").partition(".")[2]) == ard.DATA_DECIMALS + 2
    # Planted: decimals no pattern takes (display.pattern has at most 15).
    with pytest.raises(grid.GridError, match="decimals must be a whole number from 0 to 15"):
        grid.build(event, parsed, found, {key: 15 for key in known})


@pytest.mark.parametrize(("value", "decimals"), [
    (75.0, 0), (0.0, 0), (-3.0, 0), (160.3, 1), (24.75, 2), (1e-05, 5), (123456.75, 2),
    # The noise of binary floating point is not a decimal of the data (the review of
    # std-2c2, F2): a sum, a change from baseline.
    (0.1 + 0.2, 1), (98.6 - 97.9, 1),
    # A value without decimals of its own is read to DATA_DECIMALS places.
    (70.3 / 1.651 ** 2, 9), (1 / 3, 9), (1e-10, 0)])
def test_the_decimals_of_a_number_of_the_data(value, decimals):
    assert ard.decimals_of(value) == decimals


@pytest.mark.parametrize(("planted", "message"), [
    ({"relative": 1, "pattern": "XX.X"}, "'relative' is a number of decimals from 0 to 6"),
    ({"relative": 7}, "'relative' is a number of decimals from 0 to 6"),
    ({"relative": True}, "'relative' is a number of decimals from 0 to 6"),
    ({"relative": 1, "below": "<0.1"}, "'below' needs a pattern"),
    ({"pattern": "XX.X", "below": 1}, "'below' must be text"),
])
def test_the_part_keys_of_the_amendment_are_checked(planted, message):
    data = {"layout": 0, "output": displays.OUTPUT, "columns": {"grouping": "ARM"},
            "rows": [{"kind": "statistics", "analysis": "A_AGE", "rows": [
                {"label": "Mean", "cell": "{mean}",
                 "parts": {"mean": {"operation": "M_CONT_mean", **planted}}}]}]}
    with pytest.raises(layout.LayoutError, match=message):
        layout.parse(data)


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d["columns"]["total"].pop("suffix"), "total"),
    (lambda d: d["rows"][1].update(zero={"part": "x", "cell": "{x}"}),
     "zero: 'x' is not a part of the block"),
    (lambda d: d["rows"][2].update(sort="descending"), "by"),
    (lambda d: d["rows"][2].update(sort="by_size"), "sort"),
    (lambda d: d["rows"][2].update(threshold={"part": "pct"}), "threshold"),
])
def test_the_block_keys_of_the_amendment_are_checked(change, message):
    data = layout_data()
    change(data)
    with pytest.raises(layout.LayoutError, match=message):
        layout.parse(data)


# ---- the house templates of open-default@3 (ADR-024, decision 4) ----------------------------

PAIR = ("catalog@3", "open-default@3")
VARIANTS = {
    "base vector": {},
    "no total, stacked, stated decimals": {
        ("tfl.columns.total", unit): {"rule": "none"} for unit in (
            "tfl-demographics", "tfl-ae-summary", "tfl-ae-soc-pt", "tfl-vitals-by-visit")} | {
        ("tfl.vs.layout", "tfl-vitals-by-visit"): {"rule": "stacked"},
        ("tfl.decimals.rule", "tfl-vitals-by-visit"): {
            "rule": "stated_decimals", "mean": 2, "sd": 3, "median": 2, "range": 1}},
    "tests, events, sorts, threshold": {
        ("tfl.tests.include", "tfl-demographics"): {"rule": "anova_fisher"},
        ("tfl.demog.stats", "tfl-demographics"): {"rule": "with_quartiles"},
        ("tfl.ae.socpt.counts", "tfl-ae-soc-pt"): {"rule": "subjects_and_events"},
        ("tfl.ae.socpt.sort", "tfl-ae-soc-pt"): {"rule": "soc_alpha_pt_descending_in_column",
                                                 "column": "Total"},
        ("tfl.ae.socpt.threshold", "tfl-ae-soc-pt"): {"rule": "min_percent_any_arm",
                                                      "percent": 5},
        ("tfl.columns.total", "tfl-ae-soc-pt"): {"rule": "active_arms", "control": "Placebo"}},
}


@pytest.mark.parametrize("name", sorted(VARIANTS))
def test_the_house_templates_compile_to_layouts_that_fit(root, name):
    from specfirst.compile import checks
    from specfirst.compile import house as house_module
    from specfirst.compile.compiler import compile_decisions

    catalog, house = house_module.load_pair(root, *PAIR)
    changes = VARIANTS[name]
    vector = [{**record, "value": changes.get((record["id"], record["unit"]), record["value"])}
              for record in checks.base_vector(catalog, house)]
    compiled = compile_decisions(catalog, house, vector, "../house")
    assert sorted(compiled.layouts) == ["tfl-ae-soc-pt", "tfl-ae-summary", "tfl-demographics",
                                        "tfl-vitals-by-visit"]
    assert all(found.get("layout") == 0 for found in compiled.layouts.values())
    assert checks.layout_problems(compiled) == []
    soc = layout.parse(compiled.layouts["tfl-ae-soc-pt"])
    terms = next(block for block in soc.blocks if block.kind == "terms")
    if name.startswith("tests"):
        assert (terms.sort, terms.sort_by, terms.sort_column) == \
            ("descending_in_column", "n", "Total")
        assert terms.threshold == layout.Threshold("pct", 5.0)
        assert dict(terms.nested.parts) == {"e": "An_AESOCPT_Pt_Events"}
        demographics = layout.parse(compiled.layouts["tfl-demographics"])
        assert [name for name, _ in demographics.extra] == ["pvalue"]
    else:
        assert terms.sort == "alphabetical" and terms.threshold is None
    vitals = layout.parse(compiled.layouts["tfl-vitals-by-visit"])
    assert bool(vitals.within) == (not name.startswith("no total"))
    # The house has a total column in the demographics only (tfl.columns.total).
    demographics = layout.parse(compiled.layouts["tfl-demographics"])
    assert (demographics.total is None) == name.startswith("no total")
    assert (soc.total is None) == (not name.startswith("tests"))


def test_a_layout_that_shows_an_analysis_twice_is_refused_by_the_table_check(root):
    from specfirst.compile import checks
    from specfirst.compile import house as house_module
    from specfirst.compile.compiler import compile_decisions

    catalog, house = house_module.load_pair(root, *PAIR)
    compiled = compile_decisions(catalog, house, checks.base_vector(catalog, house), "../house")
    summary = compiled.layouts["tfl-ae-summary"]
    summary["rows"].append(copy.deepcopy(summary["rows"][1]))
    assert any("tfl-ae-summary" in problem for problem in checks.layout_problems(compiled))
    del summary["rows"][1:]
    found = checks.layout_problems(compiled)
    assert any("no layout shows the analysis 'An_AESUM_ANY'" in problem for problem in found)


def test_a_to_z_is_the_catalogs_alphabetical_order():
    """tfl.ae.socpt.sort: alphabetical order compares the upper-cased text, then the text
    itself (review of std-2c1, F3). By code point "Fatigue" would come before "eGFR
    decreased", and "aPTT prolonged" after both."""
    terms = ["Fatigue", "eGFR decreased", "AF", "aPTT prolonged", "APTT prolonged"]
    assert sorted(terms) == ["AF", "APTT prolonged", "Fatigue", "aPTT prolonged",
                             "eGFR decreased"]
    assert sorted(terms, key=grid.a_to_z) == ["AF", "APTT prolonged", "aPTT prolonged",
                                              "eGFR decreased", "Fatigue"]


def test_the_generators_display_hands_a_v0_layout_to_the_grid(event, rows):
    """std-2c2: `specfirst.gen.display.build`, which the generator, the scorer and the edit
    loop call, builds a layout of layout spec v0 with specfirst.machine.grid, the grid and
    the mock shell; a draft 0 layout keeps its own builder."""
    from specfirst.gen import display

    data = layout_data()
    assert display.is_v0(data) and display.output_id(data) == displays.OUTPUT
    assert display.build(event, data, rows) == built(event, rows, data)
    assert display.build(event, data, None) == grid.shell(event, layout.parse(data))
    assert display.rounding_of(data) == "half_away_from_zero"
    assert display.rounding_of({**data, "rounding": "half_even"}) == "half_even"
    draft = {"output": {"id": "Out_X", "title": "X"}, "formats": {"rounding": "half_even"}}
    assert not display.is_v0(draft) and display.output_id(draft) == "Out_X"
    assert display.rounding_of(draft) == "half_even"
    assert display.rounding_of({"output": {"id": "Out_X"}}) == "half_away_from_zero"
    broken = {**data, "columns": {"grouping": "NOPE"}}
    with pytest.raises(display.DisplayError, match="NOPE"):
        display.build(event, broken, rows)


def test_the_rows_of_one_analysis_in_both_forms():
    """`display.listed_rows` and `display.drop_analyses`, which the pilot report reads the
    AE summary with, in layout draft 0 and in layout spec v0."""
    from specfirst.gen import display

    draft = {"output": {"id": "Out_X"}, "rows": [
        {"kind": "count_percent", "analysis": "A_ANY", "label": "Any"},
        {"kind": "count_percent", "analysis": "A_REL", "label": "Related"}]}
    assert display.listed_rows(draft) == [("A_ANY", "Any"), ("A_REL", "Related")]
    display.drop_analyses(draft, {"A_REL"})
    assert display.listed_rows(draft) == [("A_ANY", "Any")]
    data = layout_data()
    assert display.listed_rows(data) == [("A_TEAE", "Any event")]
    data["rows"][1]["analyses"].append({"id": "A_TEAEE", "label": "Events"})
    display.drop_analyses(data, {"A_TEAE"})
    assert display.listed_rows(data) == [("A_TEAEE", "Events")]
    assert [row["kind"] for row in data["rows"]] == ["header", "analyses", "terms"]
