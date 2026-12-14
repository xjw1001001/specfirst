"""Three defects of the m1 kits of the gate gen-2c, each held by a test that failed on the
code before its fix (rule R5; the plants are in the report of gen-2c):

- the four tables of a kit of m1 share the treatment grouping, the demographics on one
  analysis set and the adverse events on another, and `gold.resolve_groupings` listed
  the groups of a grouping for one set only (kits 1, 2, 6, 8, 9 and 10 of gen-2c);
- a study with one treatment visit listed it twice in an option of the visits of
  tfl.vs.scope, its first and its last treatment visit (kit 7);
- the AE summary without the rows of serious events and of the action taken leaves
  ADAE.AESER and ADAE.AEACN in the layer conformance of SME-85, and the list of
  conformance columns did not name them (kit 4).
"""

from __future__ import annotations

import pytest
import toy_results as toy

from specfirst.compile import catalog as catalogs
from specfirst.gen import conformance, decisions, gold, kits, scopes, study


def _two_sets() -> tuple[dict, dict]:
    """The toy event with a data-driven arm grouping used with two analysis sets: the
    count of subjects on all subjects, the rest on the safety set. S8, outside the safety
    set, is the one subject of arm C."""
    data = toy.event_data()
    arm = next(grouping for grouping in data["analysisGroupings"] if grouping["id"] == "ARM")
    arm["dataDriven"] = True
    del arm["groups"]
    data["analysisSets"].append(
        {"id": "ALL", "name": "All subjects", **toy.condition("ADSL", "SAFFL", "IN", "Y", "N")})
    next(analysis for analysis in data["analyses"] if analysis["id"] == "A_N")[
        "analysisSetId"] = "ALL"
    adsl = {**toy.ADSL, "ARM": ["A", "A", "A", "A", "B", "B", "B", "C"]}
    return data, toy.tables(adsl=adsl)


def _groups(data: dict) -> list[tuple[str, str]]:
    arm = next(grouping for grouping in data["analysisGroupings"] if grouping["id"] == "ARM")
    assert arm["dataDriven"] is False
    return [(group["id"], group["name"]) for group in arm["groups"]]


def test_a_grouping_of_two_analysis_sets_lists_the_groups_of_both():
    data, tables = _two_sets()
    listed = gold.resolve_groupings(data, tables, {}, [])
    assert _groups(listed) == [("ARM_1", "A"), ("ARM_2", "B"), ("ARM_3", "C")]


def test_a_grouping_of_one_analysis_set_lists_the_groups_of_that_set():
    data, tables = _two_sets()
    next(analysis for analysis in data["analyses"] if analysis["id"] == "A_N")[
        "analysisSetId"] = "SAF"
    listed = gold.resolve_groupings(data, tables, {}, [])
    # S8, the one subject of arm C, is outside the safety set.
    assert _groups(listed) == [("ARM_1", "A"), ("ARM_2", "B")]


def test_a_grouping_no_analysis_uses_is_refused():
    data, tables = _two_sets()
    data["analyses"] = [analysis for analysis in data["analyses"]
                        if all(entry["groupingId"] != "ARM"
                               for entry in analysis["orderedGroupings"])]
    with pytest.raises(gold.GoldError, match="its groups can be listed for one"):
        gold.resolve_groupings(data, tables, {}, [])


def test_a_study_with_one_treatment_visit_lists_it_once(root):
    """Kit 7 of gen-2c: WEEK 4 is its one treatment visit."""
    catalog = catalogs.load(catalogs.default_dir(root))
    seed = kits.kit_seed("gen-2c", 7)
    scenario = decisions.m1_scenario(kits.scenario_of(seed, 7))
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), kits.split_of(7),
                                   scenario, scopes.M1)
    treatment = [e["label"] for e in decisions.post_baseline_encounters(design)
                 if e["epochId"] == "TREATMENT"]
    assert treatment == ["WEEK 4"]
    options = decisions._m1_slot_values(("tfl.vs.scope", "stated_lists"), design)["visits"]
    assert [option for option in options if len(option) != len(set(option))] == []
    assert options == [["Baseline", "WEEK 4", "FOLLOW-UP", "End of Treatment"],
                       ["Baseline", "WEEK 4", "End of Treatment"],
                       ["Baseline", "WEEK 4"]]


def test_the_columns_of_rows_an_ae_summary_leaves_out_are_named():
    """An ADAE whose AESER and AEACN no analysis reads and no decision reaches: both are
    in the layer conformance, and the list names them (pharmaverseadam v1.4.0, adae)."""
    edges = [
        {"type": "shows", "from": "cell:Out/r1/c1", "to": "ard:An_Any/Mth/Grp_1"},
        {"type": "computes", "from": "ard:An_Any/Mth/Grp_1", "to": "ars:An_Any"},
        {"type": "reads", "from": "ars:An_Any", "to": "adam:ADAE.TRTEMFL"},
        {"type": "reads", "from": "ars:An_Any", "to": "adam:ADAE.USUBJID"},
    ]
    columns = {"ADAE": ["AEACN", "AESER", "TRTEMFL", "USUBJID"]}
    event = {"analyses": [{"id": "An_Any", "dataset": "ADAE", "variable": "TRTEMFL",
                           "methodId": "Mth"}], "methods": [{"id": "Mth"}]}
    assert conformance.orphans(columns, edges, set(), event=event) == []
    before = {key: value for key, value in conformance.COLUMNS.items()
              if key not in {("ADAE", "AEACN"), ("ADAE", "AESER")}}
    assert conformance.orphans(columns, edges, set(), before, event=event) == [
        "adam:ADAE.AEACN", "adam:ADAE.AESER"]
    assert conformance.COLUMNS[("ADAE", "AEACN")] == (conformance.PUBLIC_ADAM, "adae")
    assert conformance.COLUMNS[("ADAE", "AESER")] == (conformance.PUBLIC_ADAM, "adae")
