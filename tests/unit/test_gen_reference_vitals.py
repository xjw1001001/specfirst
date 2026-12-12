"""The hand calculation of the vital signs table by visit (P2): its readings of the entries of
mod-bds-visits on rows made by hand, its windows against those of the recipes, every pair a
probe of specfirst.gen.plant_vitals separates separated in its tables, and P2 failing on a
changed cell and on two rows swapped (rule R5). The machine's grid of a built kit is held to
it by the gate gen-2c."""

from __future__ import annotations

import datetime

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import (
    decisions,
    gold,
    kits,
    plant_vitals,
    present,
    probes,
    scopes,
    sdtm,
    study,
    verify,
)
from specfirst.gen import design as designs
from specfirst.gen import reference_vitals as vitals
from specfirst.gen.reference import CannotCalculate, Person

FAMILY = "tfl-vitals-by-visit"
Date = datetime.date
# Kit 1 plants the time points for per_timepoint, kit 4 for one_per_visit; kit 2 has one
# treatment visit after day 1.
KITS = (1, 2, 4)
RULES = {
    "bds.baseline.rule": {"rule": "last_before_first_dose"},
    "bds.unscheduled.use": {"rule": "compete"},
    "bds.timepoint.handling": {"rule": "one_per_visit"},
    "date.studyday.origin": {"rule": "treatment_start"},
    "bds.window.table": {"rule": "nominal_visit"},
    "bds.window.tiebreak": {"rule": "closest_then_earlier"},
    "bds.eot.record": {"rule": "none"},
}
START = Date(2024, 3, 1)
NINE = 9 * 3600


def _vs(seq, value, when, visit="WEEK 2", number=2.0, day=15, point=None):
    return {"USUBJID": "S1", "VSSEQ": seq, "VSTESTCD": "SYSBP", "VSSTRESN": value,
            "VSDTC": when, "VISIT": visit, "VISITNUM": number, "VISITDY": day,
            "VSTPT": point, "VSPOS": None}


def _records(rows, person=None, **changes):
    person = person or Person("S1", start=START, start_time=NINE, end=Date(2024, 3, 28))
    found = vitals.analysis_records(person, {"RFSTDTC": START.isoformat()}, rows,
                                    {**RULES, **changes})
    return [(visit, float(value), None if change is None else float(change))
            for visit, value, change in found]


DAY_1 = [_vs(1, 120.0, "2024-02-20", "SCREENING", 0.0, -10),
         _vs(2, 130.0, "2024-03-01T10:00", "BASELINE", 1.0, 1),
         _vs(3, 125.0, "2024-03-15", "WEEK 2", 2.0, 15)]


# ---- the readings of the entries ---------------------------------------------------------


def test_the_baseline_rules_place_a_value_timed_after_the_dose_on_day_1():
    assert _records(DAY_1) == [("Baseline", 120, None), ("BASELINE", 130, 10),
                               ("WEEK 2", 125, 5)]
    on_date = {"rule": "last_on_or_before_first_dose_date"}
    assert _records(DAY_1, **{"bds.baseline.rule": on_date}) == [
        ("Baseline", 130, None), ("WEEK 2", 125, -5)]
    visit = {"rule": "scheduled_baseline_visit", "visit": "SCREENING"}
    assert _records(DAY_1, **{"bds.baseline.rule": visit}) == [
        ("Baseline", 120, None), ("BASELINE", 130, 10), ("WEEK 2", 125, 5)]
    visit = {"rule": "scheduled_baseline_visit", "visit": "BASELINE"}
    assert _records(DAY_1, **{"bds.baseline.rule": visit}) == [
        ("Baseline", 130, None), ("WEEK 2", 125, -5)]
    # A first dose without a time: the timed value of day 1 is before it.
    untimed = Person("S1", start=START, start_time=0)
    assert _records(DAY_1, untimed) == [("Baseline", 130, None), ("WEEK 2", 125, -5)]


def test_the_last_value_puts_a_value_without_a_time_first_on_its_day():
    rows = [_vs(1, 118.0, "2024-03-01T08:00", "BASELINE", 1.0, 1),
            _vs(2, 119.0, "2024-03-01", "BASELINE", 1.0, 1)]
    assert _records(rows) == [("Baseline", 118, None)]


def test_an_unscheduled_value_competes_or_is_excluded():
    rows = [_vs(1, 120.0, "2024-02-20", "SCREENING", 0.0, -10),
            _vs(2, 140.0, "2024-02-29", "UNSCHEDULED 0.1", 0.1, None),
            _vs(3, 125.0, "2024-03-15")]
    assert _records(rows) == [("Baseline", 140, None), ("WEEK 2", 125, -15)]
    assert _records(rows, **{"bds.unscheduled.use": {"rule": "excluded"}}) == [
        ("Baseline", 120, None), ("WEEK 2", 125, 5)]
    named = [{**rows[1], "VISITDY": 1, "VISIT": "UNSCHEDULED"}]   # by its name
    assert vitals.scheduled(named[0]) is False
    assert vitals.scheduled({"VISIT": "WEEK 2"}) is True           # no VISITDY variable


WINDOWS = {"rule": "protocol_windows", "windows": [
    {"visit": "WEEK 2", "target": 15, "low": 12, "high": 18},
    {"visit": "WEEK 4", "target": 29, "low": 26, "high": 32}]}


def _week_2(*days_values):
    return [_vs(n, value, (START + datetime.timedelta(days=day - 1)).isoformat())
            for n, (day, value) in enumerate(days_values, start=1)]


@pytest.mark.parametrize("rule, kept", [("closest_then_earlier", 100),
                                        ("closest_then_later", 110), ("last_record", 120)])
def test_the_tiebreak_keeps_one_record_of_a_window(rule, kept):
    rows = _week_2((14, 100.0), (16, 110.0), (18, 120.0))
    found = _records(rows, **{"bds.window.table": WINDOWS,
                              "bds.window.tiebreak": {"rule": rule}})
    assert found == [("WEEK 2", kept, None)]


def test_the_windows_leave_a_gap_and_the_nominal_visit_does_not():
    rows = _week_2((11, 100.0), (27, 110.0))
    assert _records(rows, **{"bds.window.table": WINDOWS}) == [("WEEK 4", 110, None)]
    assert _records(rows) == [("WEEK 2", 100, None)]   # both records of WEEK 2, the closer
    midpoint = {"rule": "midpoint_windows", "visits": [{"visit": "WEEK 2", "target": 15},
                                                       {"visit": "WEEK 4", "target": 29}]}
    assert _records(rows, **{"bds.window.table": midpoint}) == [
        ("WEEK 2", 100, None), ("WEEK 4", 110, None)]
    assert [vitals.window(day, midpoint) and vitals.window(day, midpoint).label
            for day in (1, 2, 22, 23, 400)] == [None, "WEEK 2", "WEEK 2", "WEEK 4", "WEEK 4"]


def test_the_end_of_treatment_record():
    rows = [*DAY_1[:2], _vs(4, 125.0, "2024-03-15"),
            _vs(5, 128.0, "2024-03-29", "WEEK 4", 3.0, 29),
            _vs(6, 135.0, "2024-04-12", "FOLLOW-UP", 4.0, 43)]
    on = {"bds.baseline.rule": {"rule": "last_on_or_before_first_dose_date"}}
    lot = _records(rows, **on, **{"bds.eot.record": {"rule": "last_on_treatment_value"}})
    assert ("End of Treatment", 125, -5) in lot    # the end date is 2024-03-28
    lav = _records(rows, **on, **{"bds.eot.record": {"rule": "last_analysis_visit",
                                                    "after": 2}})
    assert ("End of Treatment", 135, 5) in lav
    lav = _records(rows, **on, **{"bds.eot.record": {"rule": "last_analysis_visit",
                                                    "after": 4}})
    assert "End of Treatment" not in [visit for visit, _, _ in lav]
    endless = Person("S1", start=START, start_time=NINE)
    lot = _records(rows, endless, **on,
                   **{"bds.eot.record": {"rule": "last_on_treatment_value"}})
    assert ("End of Treatment", 135, 5) in lot


def test_the_time_points_have_their_own_baseline_or_are_refused():
    rows = [_vs(1, 120.0, "2024-02-20", "SCREENING", 0.0, -10, "SUPINE"),
            _vs(2, 110.0, "2024-02-20", "SCREENING", 0.0, -10, "STANDING"),
            _vs(3, 125.0, "2024-03-15", point="SUPINE"),
            _vs(4, 112.0, "2024-03-15", point="STANDING")]
    per = {"bds.timepoint.handling": {"rule": "per_timepoint"}}
    assert sorted(_records(rows, **per)) == [("Baseline", 110, None), ("Baseline", 120, None),
                                             ("WEEK 2", 112, 2), ("WEEK 2", 125, 5)]
    assert "VSTPT" in vitals.refused(rows, RULES)
    assert vitals.refused(rows, {**RULES, **per}) is None
    rows[3]["VSTPT"], rows[3]["VSPOS"], rows[2]["VSPOS"] = "SUPINE", "STANDING", "SUPINE"
    assert "VSPOS" in vitals.refused(rows, {**RULES, **per})


# ---- the windows against the recipes' ------------------------------------------------------


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


def _design(catalog, number):
    seed = kits.kit_seed("gen-1b", number)
    scenario = decisions.m1_scenario(number - 1)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario,
                                   scopes.M1)
    return design


def test_the_windows_are_those_of_the_recipes(catalog):
    """Two readings of bds.window.table: the reference's from the words of the entry, the
    recipes' from specfirst.compile.template.midpoint_windows (plant_vitals.windows)."""
    for number in range(1, 11):
        design = _design(catalog, number)
        theirs = plant_vitals.windows(design)
        for rule, slot in (("protocol_windows", "windows"), ("midpoint_windows", "visits")):
            table = {"rule": rule, slot: decisions.slot_values(
                "bds.window.table", rule, design, {})[slot][0]}
            last = max(item["target"] for item in table[slot])
            for day in range(-3, last + 40):
                held = [visit for visit, (low, high) in theirs[rule].items()
                        if day >= low and (high is None or day <= high)]
                ours = vitals.window(day, table)
                assert ([ours.label] if ours else []) == held, (number, rule, day)


# ---- the probes of plant_vitals ----------------------------------------------------------


@pytest.fixture(scope="module")
def made(root, catalog):
    house = houses.load(houses.default_dir(root))
    found = {}
    for number in KITS:
        seed = kits.kit_seed("gen-1b", number)
        scenario = decisions.m1_scenario(number - 1)
        design, _ = kits.sample_design(seed, study.catalog_label(catalog), kits.split_of(number),
                                       scenario, scopes.M1)
        vector = kits.draw_vector(catalog, house, design, seed, kits.split_of(number),
                                  scenario["values"])
        people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
        arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
        view = {**scopes.view(vector, FAMILY), "tfl.output.include": {"rule": "included"}}
        found[number] = design, view, log, sdtm.build(design, people), arms
    return found


def _view(found):
    return verify.table_view(None) if found is None else verify.reference_view(found)


def _table(design, tables, view, arms):
    """The reference's table, or the reason it refuses the data."""
    try:
        return _view(verify.reference_of(FAMILY, tables, view, arms, design))
    except CannotCalculate as error:
        return {"refused": str(error)}


def _unreachable(entry_id, view):
    """Why no study separates two alternatives of an entry under this view, if it cannot
    (the rows a table of reaches.REACHES_M1 needs: plant_vitals' report)."""
    visits = view["tfl.vs.scope"]["visits"]
    if entry_id == "bds.eot.record" and decisions.EOT_VISIT not in visits:
        return "the table does not show End of Treatment"
    if entry_id == "bds.unscheduled.use" and \
            view["bds.baseline.rule"]["rule"] == "scheduled_baseline_visit" and \
            view["bds.window.table"]["rule"] == "nominal_visit" and \
            (view["bds.eot.record"]["rule"] != "last_on_treatment_value"
             or decisions.EOT_VISIT not in visits):
        return "an unscheduled record is in no cell"
    return None


def test_every_pair_a_probe_separates_gives_two_tables(catalog, made):
    """P4 on the reference: the gold value of every entry a probe of plant_vitals claims, and
    each other alternative, give two different tables (or one refuses the data)."""
    checked = 0
    for number, (design, view, log, tables, arms) in made.items():
        parameters = probes.Parameters.of(design).as_record()
        mine = [record for record in log
                if present.part_name(record) in plant_vitals.RECIPES]
        # Every probe of the table; a part of a slice probe only where its row of
        # REACHES_M1 claims the decision (tests/unit/test_gen_vitals_parts.py).
        assert sorted(present.part_name(record) for record in mine
                      if "@" not in present.part_name(record)) == \
            sorted(probe for probe in plant_vitals.RECIPES if "@" not in probe)
        gold_table = _table(design, tables, view, arms)
        assert "rows" in gold_table, (number, gold_table)
        entries = {entry for record in mine for entry in record["separates"]} & set(view)
        for entry_id in sorted(entries):
            for other in verify.options(catalog.entry(entry_id), design, parameters,
                                        view)[1:]:
                if _unreachable(entry_id, {**view, entry_id: other}) and \
                        _unreachable(entry_id, view):
                    continue
                changed = _table(design, tables, {**view, entry_id: other}, arms)
                assert changed != gold_table, (number, entry_id, view[entry_id], other)
                checked += 1
    assert checked >= 30


def _without(tables, subjects):
    return {name: [row for row in rows if row.get("USUBJID") not in subjects]
            for name, rows in tables.items()}


@pytest.mark.parametrize("entry_id, first, second, removed", [
    ("bds.baseline.rule", "last_before_first_dose", "last_on_or_before_first_dose_date",
     ("day_1_value_after_first_dose_time",)),
    ("bds.window.tiebreak", "closest_then_earlier", "closest_then_later",
     ("two_records_equally_far_from_target",)),
    ("bds.window.tiebreak", "closest_then_earlier", "last_record",
     ("two_records_equally_far_from_target", "two_records_in_window_later_one_farther",
      "unscheduled_record_inside_window")),
    ("bds.unscheduled.use", "compete", "excluded",
     ("only_unscheduled_predose_value", "unscheduled_record_inside_window")),
    ("tfl.decimals.rule", "relative_to_data", "stated_decimals",
     ("data_decimals_differ_from_stated",)),
])
def test_the_difference_is_the_probes(made, entry_id, first, second, removed):
    """Taken out of the data, the subjects of the probes of a pair take the difference
    between its two tables with them."""
    design, view, log, tables, arms = made[1]
    mine = {record["probe"]: record for record in log}
    view = {**view, "tfl.vs.scope": {**view["tfl.vs.scope"],
                                     "parameters": [mine[removed[0]]["detail"]["test"]]}}
    one, two = {**view, entry_id: {"rule": first}}, {**view, entry_id: {"rule": second}}
    if entry_id == "tfl.decimals.rule":
        # The decimals relative_to_data gives the data of the test: no other row differs.
        test = mine[removed[0]]["detail"]["test"]
        own = next(t["decimals"] for t in designs.vital_signs(design)
                   if t["testCode"] == test)
        two[entry_id] = {"rule": second, "mean": own + 1, "sd": own + 2, "median": own + 1,
                         "range": own}
    assert _table(design, tables, one, arms) != _table(design, tables, two, arms)
    gone = {subject for probe in removed for subject in mine[probe]["subjects"]}
    kept = _without(tables, gone)
    assert _table(design, kept, one, arms) == _table(design, kept, two, arms)


def _block_rows(found):
    """(heading, statistic label) -> texts of a stacked table view."""
    rows, heading = {}, None
    for label, texts in found["rows"][1:]:
        if ": " in label:
            heading = label
        else:
            rows[(heading, label)] = texts
    return rows


def test_the_value_with_one_decimal_more_shows_in_its_rows_only(made):
    design, view, log, tables, arms = made[1]
    detail = next(r for r in log if present.part_name(r) ==
                  "data_decimals_differ_from_stated")["detail"]
    assert detail["shown"]
    view = {**view, "tfl.decimals.rule": {"rule": "relative_to_data"},
            "tfl.vs.layout": {"rule": "stacked"}}
    view["tfl.vs.scope"] = {**view["tfl.vs.scope"], "parameters": [detail["test"]]}
    rows = _block_rows(_table(design, tables, view, arms))
    places = {heading: max(len(text.split(", ")[0].partition(".")[2]) for text in texts)
              for (heading, label), texts in rows.items() if label == "Min, Max"}
    planted = f"{detail['visit']}: observed value"
    assert places[planted] == detail["decimals"]
    # End of Treatment repeats a value of a later visit here (kit 1 has three).
    others = {heading: number for heading, number in places.items()
              if "observed" in heading and heading != planted and "End of" not in heading}
    assert others and set(others.values()) == {detail["decimals"] - 1}


# ---- P2 ---------------------------------------------------------------------------------


@pytest.mark.parametrize("layout", ["stacked", "side_by_side"])
def test_p2_fails_on_a_changed_cell_and_on_two_rows_swapped(made, layout):
    design, view, _, tables, arms = made[1]
    view = {**view, "tfl.vs.layout": {"rule": layout}}
    found = verify.reference_of(FAMILY, tables, view, arms, design)
    if layout == "side_by_side":
        assert found.columns[:2] == ["Observed", "Change from baseline"]
        assert found.header[1] == ""
    grid = {"columns": [{"label": label} for label in found.columns],
            "rows": [{"label": "", "cells": [{"text": text} for text in found.header]}]
            + [{"label": label, "cells": [{"text": text} for text in texts]}
               for label, texts in found.rows]}
    assert verify.p2_output(FAMILY, tables, view, arms, grid, design) == []
    grid["rows"][3]["cells"][0]["text"] += "0"
    assert verify.p2_output(FAMILY, tables, view, arms, grid, design)
    grid["rows"][3]["cells"][0]["text"] = grid["rows"][3]["cells"][0]["text"][:-1]
    grid["rows"][2], grid["rows"][3] = grid["rows"][3], grid["rows"][2]
    assert verify.p2_output(FAMILY, tables, view, arms, grid, design)


def test_a_table_not_planned_is_none_and_refused_data_cannot_be_calculated(made):
    design, view, log, tables, arms = made[1]
    assert verify.reference_of(FAMILY, tables, {**view, "tfl.output.include": {
        "rule": "not_included"}}, arms, design) is None
    record = next(r for r in log if r["probe"] == "two_time_points_of_one_parameter_in_one_visit")
    if record["detail"]["variant"] == "per_timepoint":
        with pytest.raises(CannotCalculate, match="VSTPT"):
            verify.reference_of(FAMILY, tables, {**view, "bds.timepoint.handling": {
                "rule": "one_per_visit"}}, arms, design)
