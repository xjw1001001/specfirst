"""The conditions of REACHES_M1 (ADR-048 decision 3): they fit the catalog, and a row that
does not is found (rule R5); the rows of the vital signs table on vectors made by hand."""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.gen import probes, reaches

EOT = "End of Treatment"


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


def test_every_row_fits_the_catalog(catalog, root):
    # catalog-4d2: the row of catalog@4's pop.adsl.subjects stands before the default pair
    # moves to version 4; until then it is the one row the default catalog lacks.
    lacking = [line for line in reaches.problems(catalog)
               if line.endswith("pop.adsl.subjects: no entry of the catalog")]
    assert [line for line in reaches.problems(catalog) if line not in lacking] == []
    assert reaches.problems(catalogs.load(root / "standard" / "catalog@4")) == []


def test_a_row_that_does_not_fit_is_found(catalog, monkeypatch):
    planted = {family: dict(table) for family, table in reaches.REACHES_M1.items()}
    planted["tfl-vitals-by-visit"]["bds.eot.recrd"] = {"when": {"never": True}, "note": "x"}
    planted["tfl-vitals-by-visit"]["bds.unscheduled.use"] = {
        "when": {"decision": "bds.window.table", "is": ["nominal_visits"]}}
    planted["tfl-vitals-by-visit"]["bds.eot.record"] = {
        "when": {"decision": "tfl.vs.scope", "is": ["stated_lists"], "slot": "visit",
                 "has": EOT}, "note": "x"}
    monkeypatch.setattr(reaches, "REACHES_M1", planted)
    found = reaches.problems(catalog)
    assert any("bds.eot.recrd: no entry" in line for line in found)
    assert any("has no alternative nominal_visits" in line for line in found)
    assert any("names no premise" in line for line in found)
    assert any("has no slot visit" in line for line in found)


def _scope(*visits):
    return {"tfl.vs.scope": {"rule": "stated_lists", "parameters": ["SYSBP"],
                             "visits": list(visits)}}


def test_a_list_slot_has_a_value():
    condition = {"decision": "tfl.vs.scope", "is": ["stated_lists"], "slot": "visits",
                 "has": EOT}
    assert probes.holds(condition, _scope("Baseline", EOT), {})
    assert not probes.holds(condition, _scope("Baseline", "Week 2"), {})


def test_the_end_of_treatment_rule_is_read_where_the_table_shows_that_visit():
    assert reaches.claimed("tfl-vitals-by-visit", "bds.eot.record", _scope("Week 2", EOT), {})
    assert not reaches.claimed("tfl-vitals-by-visit", "bds.eot.record", _scope("Week 2"), {})


@pytest.mark.parametrize("baseline, window, eot, visits, claimed", [
    ("scheduled_baseline_visit", "nominal_visit", "none", (EOT,), False),
    ("scheduled_baseline_visit", "nominal_visit", "last_analysis_visit", (EOT,), False),
    ("scheduled_baseline_visit", "nominal_visit", "last_on_treatment_value", ("Week 2",),
     False),
    ("scheduled_baseline_visit", "nominal_visit", "last_on_treatment_value", (EOT,), True),
    ("scheduled_baseline_visit", "protocol_windows", "none", (EOT,), True),
    ("last_before_first_dose", "nominal_visit", "none", (EOT,), True),
])
def test_unscheduled_records_are_read_where_some_rule_lets_them_in(baseline, window, eot,
                                                                   visits, claimed):
    values = {"bds.baseline.rule": {"rule": baseline}, "bds.window.table": {"rule": window},
              "bds.eot.record": {"rule": eot}, **_scope(*visits)}
    assert reaches.claimed("tfl-vitals-by-visit", "bds.unscheduled.use", values, {}) is claimed


def test_every_table_limits_the_order_of_its_columns_as_the_summary_does():
    """By the treatment of the first exposure record the active arms share one column, and
    with the placebo arm first in the protocol the two orders of the columns are one: so in
    every table with a column per arm, not only in the summary (the table by organ class
    and term had lost the row with the other rows of tfl.*, so a kit drawing it there would
    claim a pair no data separate, and not be written)."""
    summary = reaches.condition("tfl-ae-summary", "tfl.columns.arms")
    assert not summary["when"].get("always")
    for family in reaches.REACHES_M1:
        assert reaches.condition(family, "tfl.columns.arms") == summary, family
    one_column = {"tfl.population": {"rule": "safety"},
                  "pop.safety.grouping": {"rule": "actual"},
                  "trt.actual.source": {"rule": "first_ex_treatment"}}
    for family in reaches.REACHES_M1:
        assert not reaches.claimed(family, "tfl.columns.arms", one_column,
                                   {"placebo_first": True}), family
        assert reaches.claimed(family, "tfl.columns.arms", one_column,
                               {"placebo_first": False}), family


# The rows of the amendment of gen-2c (the third writing of the m1 kits): the treatment
# end, the end-of-study record and the origin of the study day reach the vital signs table
# only as these rows say (ADVS of open-default@3: _EOTCAND, ADY).
_ON_TREATMENT = {"bds.eot.record": {"rule": "last_on_treatment_value"}}


@pytest.mark.parametrize("eot, visits, claimed", [
    ("last_on_treatment_value", ("Week 2", EOT), True),
    ("last_on_treatment_value", ("Week 2",), False),
    ("last_analysis_visit", ("Week 2", EOT), False),
    ("none", ("Week 2", EOT), False),
])
def test_the_treatment_end_is_read_by_the_last_value_on_treatment_only(eot, visits, claimed):
    values = {"bds.eot.record": {"rule": eot}, **_scope(*visits)}
    assert reaches.claimed("tfl-vitals-by-visit", "trt.end.source", values, {}) is claimed


@pytest.mark.parametrize("end, eot, visits, claimed", [
    ("ds_date_when_ex_missing", "last_on_treatment_value", ("Week 2", EOT), True),
    ("ds_date_when_ex_missing", "last_on_treatment_value", ("Week 2",), False),
    ("ds_date_when_ex_missing", "last_analysis_visit", ("Week 2", EOT), False),
    ("last_ex_end_date", "last_on_treatment_value", ("Week 2", EOT), False),
    ("last_ex_record_end_else_disposition", "last_on_treatment_value", ("Week 2", EOT),
     False),
])
def test_the_end_of_study_record_is_read_through_the_treatment_end_only(end, eot, visits,
                                                                        claimed):
    values = {"trt.end.source": {"rule": end}, "bds.eot.record": {"rule": eot},
              **_scope(*visits)}
    assert reaches.claimed("tfl-vitals-by-visit", "disp.status.record", values, {}) is claimed


@pytest.mark.parametrize("window, tiebreak, claimed", [
    ("nominal_visit", "last_record", False),
    ("nominal_visit", "closest_then_earlier", True),
    ("nominal_visit", "closest_then_later", True),
    ("protocol_windows", "last_record", True),
    ("midpoint_windows", "last_record", True),
])
def test_the_origin_of_the_study_day_is_read_by_windows_and_by_distances(window, tiebreak,
                                                                         claimed):
    values = {"bds.window.table": {"rule": window}, "bds.window.tiebreak": {"rule": tiebreak},
              **_scope("Week 2", EOT)}
    assert reaches.claimed("tfl-vitals-by-visit", "date.studyday.origin", values,
                           {}) is claimed
