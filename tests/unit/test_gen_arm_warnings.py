"""The planned arms' warning of a compiled build reads what machine.build reads (review F5
of catalog-4d1, part 4d2).

A planned arm with subjects in ADSL and none in an analysis set is a warning, not a
problem (the base session's answer of 2026-12-14). machine.build reads, for each set
the analyses use, the planned arm of ADSL (ARMCD, else ARM). gen.gold read the
grouping's own variable over the union of the sets that share the grouping, so it
missed an arm with subjects in one of two sets and none in the other, and an arm
whose subjects have no value of a grouping by actual treatment. Both builds now take
the warning from one function (`machine.build.arm_warnings`).
"""

from __future__ import annotations

from types import SimpleNamespace

import pyarrow as pa
import pyarrow.parquet as pq
import toy_results as toy

from specfirst import kitdesign
from specfirst.gen import gold
from specfirst.machine import ars, build

ITT = {"id": "ITT", "name": "Intent-to-treat set", **toy.condition("ADSL", "ITTFL", "EQ", "Y")}
# Arm B has subjects in the safety set and none in the set ITT, which the age summary uses.
ADSL = {**toy.ADSL, "ITTFL": ["Y"] * 4 + ["N"] * 4}
STATED = (kitdesign.Arm("ArmA", "A", 0.0, "mg"), kitdesign.Arm("ArmB", "B", 54.0, "mg"),
          kitdesign.Arm("ArmC", "C", 81.0, "mg"))
ARMS = [{"code": arm.code, "dose": arm.dose, "names": [arm.name], "label": arm.name}
        for arm in STATED]
WARNING = "the planned arm ArmB has 4 subjects in ADSL and none in the analysis set ITT"


def two_sets() -> ars.Event:
    data = toy.event_data()
    data["analysisSets"].append(ITT)
    for analysis in data["analyses"]:
        if analysis["id"] == "A_AGE":
            analysis["analysisSetId"] = "ITT"
    found = ars.index(data)
    assert not found.problems
    return found


def test_an_arm_with_subjects_in_one_set_and_none_in_another_is_listed(tmp_path):
    event = two_sets()
    adsl = pa.table(ADSL)
    names = sorted(ars.columns(event, "USUBJID")["ADSL"])
    tables = {**toy.tables(ADSL), "ADSL": toy.tables({k: ADSL[k] for k in names})["ADSL"]}
    assert gold.planned_arm_warnings(event, tables, adsl, ARMS) == [WARNING]
    adam = tmp_path / build.ADAM
    adam.mkdir(parents=True)
    pq.write_table(adsl, adam / "adsl.parquet")
    kit = SimpleNamespace(id="K", design=kitdesign.Design(model="parallel", arms=STATED))
    assert build.planned_arm_warnings(kit, tmp_path, event, "USUBJID") == [WARNING]


def test_by_armcd_where_adsl_has_it():
    event = two_sets()
    adsl = pa.table({**ADSL, "ARMCD": ["ArmA"] * 4 + ["ArmB"] * 4})
    names = sorted(ars.columns(event, "USUBJID")["ADSL"])
    tables = {**toy.tables(ADSL), "ADSL": toy.tables({k: ADSL[k] for k in names})["ADSL"]}
    assert gold.planned_arm_warnings(event, tables, adsl, ARMS) == [WARNING]
    # By ARMCD the names do not count: an arm whose code no record has is nobody's.
    renamed = [{**arm, "code": arm["code"] + "X"} for arm in ARMS]
    assert gold.planned_arm_warnings(event, tables, adsl, renamed) == []


def test_without_an_arm_column_or_planned_arms_there_is_no_warning():
    event = two_sets()
    adsl = pa.table({k: v for k, v in ADSL.items() if k != "ARM"})
    names = sorted(ars.columns(event, "USUBJID")["ADSL"])
    tables = {**toy.tables(ADSL), "ADSL": toy.tables({k: ADSL[k] for k in names})["ADSL"]}
    assert gold.planned_arm_warnings(event, tables, adsl, ARMS) == []
    assert gold.planned_arm_warnings(event, tables, pa.table(ADSL), []) == []
