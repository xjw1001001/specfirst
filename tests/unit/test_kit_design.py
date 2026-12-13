"""The stated design of a kit (ADR-030, decision 5; issue #42, items 1, 3 and 5): the record
`design` of kit.yaml, read by `specfirst.kitdesign`, and the check of the data against it,
which warns and changes nothing.
"""

from __future__ import annotations

import copy
from types import SimpleNamespace

import pyarrow as pa
import pytest

from specfirst import kit as kits
from specfirst import kitdesign
from specfirst.gen import separate

SHA = "a" * 64


def manifest(**changes) -> dict:
    """A kit.yaml of a kit of real data, as tests/unit/test_kit.py writes one."""
    data = {
        "kit": 0, "id": "demo", "title": "Demo", "tier": "C",
        "pins": {"engines": {"yamaa": "0.7.0"}, "sources": {"p7": "b" * 40}},
        "build": {"project": "gold/spec/project.yaml", "sdtm": "inputs/data/sdtm",
                  "reference": "gold/reference/adam"},
        "documents": [{"id": "sap", "file": "inputs/docs/sap.pdf", "cited_as": ["x/SAP.pdf"]}],
        "files": [{"path": path, "source": "p7", "from": f"a/{path.rsplit('/', 1)[1]}",
                   "sha256": SHA} for path in (
            "gold/spec/project.yaml", "inputs/data/sdtm/dm.parquet",
            "gold/reference/adam/adsl.parquet", "inputs/docs/sap.pdf")],
    }
    data.update(changes)
    return data

CITE = {"doc": "sap", "anchor": "3", "quote": "a randomized, double-blind, parallel-group study"}
ARMS = [{"code": "Pbo", "name": "Placebo", "dose": 0, "unit": "mg"},
        {"code": "Lo", "name": "Low Dose", "dose": 54, "unit": "mg"},
        {"code": "Hi", "name": "High Dose", "dose": 81, "unit": "mg"}]
RECORD = {"model": "parallel", "features": {"design.randomized": True},
          "cites": [CITE], "arms": ARMS, "periods": []}


def parsed(record: dict) -> kits.Kit:
    return kits.parse_kit(manifest(design=record))


def refused(record: dict, match: str) -> None:
    with pytest.raises(kits.KitError, match=match):
        parsed(record)


def without(key: str) -> dict:
    record = copy.deepcopy(RECORD)
    del record[key]
    return record


# ---- the record ----------------------------------------------------------------------------


def test_a_kit_that_states_its_arms_and_states_no_cites_is_refused():
    """The plant the base session asked for first: arms without the place they are stated."""
    refused(without("cites"), "design: a kit that states its arms states its model and "
                              "where the documents state the design .cites.")


def test_a_kit_that_states_its_arms_and_no_model_is_refused():
    refused(without("model"), "design: a kit that states its arms states its model")


def test_the_record_is_read_with_its_arms_in_the_order_of_the_protocol():
    kit = parsed(RECORD)
    assert kit.design == kitdesign.Design(
        model="parallel", cites=(CITE,),
        arms=tuple(kitdesign.Arm(**arm) for arm in ARMS), periods=())
    assert [arm.code for arm in kit.design.arms] == ["Pbo", "Lo", "Hi"]
    assert kit.features == {"design.randomized": True}


def test_every_key_is_optional():
    assert parsed({"features": {"design.randomized": True}}).design == kitdesign.Design()
    assert parsed({"model": "crossover"}).design == kitdesign.Design(model="crossover")
    assert parsed({"cites": [CITE]}).design.cites == (CITE,)
    assert kits.parse_kit(manifest()).design is None


@pytest.mark.parametrize("change, match", [
    ({"model": "factorial"}, r"design.model: 'factorial' is not one of parallel, crossover, "
                             r"single_group, sequential_cohorts"),
    ({"phase": 3}, r"design: 'phase' is no key of the design record"),
    ({"cites": []}, r"design.cites: a list of the places"),
    ({"cites": [{"doc": "protocol", "anchor": "3", "quote": "q"}]},
     r"design.cites\[0\]: the kit has no document 'protocol'"),
    ({"cites": [{"doc": "sap", "anchor": "3"}]}, r"design.cites\[0\]: needs doc, anchor and"),
    ({"cites": [dict(CITE, page=4)]}, r"design.cites\[0\]: needs doc, anchor and quote"),
    ({"arms": []}, r"design.arms: a list of the planned arms"),
    ({"arms": [dict(ARMS[0], dose="0")]}, r"design.arms\[0\]: needs code, name, dose"),
    ({"arms": [dict(ARMS[0], dose=-1)]}, r"design.arms\[0\]: needs code, name, dose"),
    ({"arms": [dict(ARMS[0], dose=True)]}, r"design.arms\[0\]: needs code, name, dose"),
    ({"arms": [{"code": "Pbo", "name": "Placebo", "dose": 0}]},
     r"design.arms\[0\]: needs code, name, dose"),
    ({"arms": [ARMS[0], dict(ARMS[1], code="Pbo")]}, r"design.arms: the code 'Pbo' twice"),
    ({"arms": [ARMS[0], dict(ARMS[1], name="Placebo")]},
     r"design.arms: the name 'Placebo' twice"),
    ({"periods": [{"id": "P1"}]}, r"design.periods: reserved for the planned periods of a "
                                  r"crossover"),
    ({"periods": "none"}, r"design.periods: reserved"),
    ({"features": {"design.crossover": True}},
     r"design: the model parallel and the feature design.crossover true"),
    ({"features": {"design.multiple_arms": False}},
     r"design: 3 planned arms and the feature design.multiple_arms false"),
])
def test_a_record_that_is_not_a_design_record_is_refused(change, match):
    refused(dict(copy.deepcopy(RECORD), **change), match)


# ---- the check of the data -----------------------------------------------------------------


def sdtm(dm, ex, se=None, ta=None):
    tables = {"dm": pa.table(dm), "ex": pa.table(ex)}
    if se is not None:
        tables["se"], tables["ta"] = pa.table(se), pa.table(ta)
    return tables


DM = {"USUBJID": ["1", "2", "3", "4", "5", "6"],
      "ARMCD": ["Pbo", "Lo", "Hi", "Hi", "SCRNFAIL", "Pbo"],
      "ARM": ["Placebo", "Low Dose", "High Dose", "High Dose", "Screen Failure", "Placebo"]}
EX = {"USUBJID": ["1", "2", "3", "4", "6"],
      "EXTRT": ["PLACEBO", "DRUG", "DRUG", "DRUG", "PLACEBO"],
      "EXDOSE": [0.0, 54.0, 81.0, 81.0, 0.0], "EXDOSU": ["mg"] * 5,
      "EXSTDTC": ["2020-01-01"] * 5}


def design(record: dict = RECORD) -> kitdesign.Design:
    return parsed(record).design


def found(design_, tables, features=None):
    return {finding.kind: finding for finding in kitdesign.check(design_, tables, features)}


def test_data_that_follow_the_design_give_no_finding():
    assert kitdesign.check(design(), sdtm(DM, EX)) == []


def test_a_subject_exposed_to_the_treatments_of_two_arms_is_listed():
    ex = {key: [*values, values[0]] for key, values in EX.items()}  # subject 1 takes DRUG too
    ex["EXTRT"][-1], ex["EXDOSE"][-1] = "DRUG", 54.0
    finding = found(design(), sdtm(DM, ex))["two_arms"]
    assert finding.subjects == ("1",)
    # Stated: a crossover design expects it.
    assert "two_arms" not in found(design(), sdtm(DM, ex), {"design.crossover": True})


def test_a_treatment_after_the_planned_period_is_listed():
    se = {"USUBJID": ["1", "2", "3", "4"], "ETCD": ["PBO", "LO", "HI", "HI"],
          "SESTDTC": ["2020-01-01"] * 4, "SEENDTC": ["2020-02-01"] * 4}
    ta = {"ARMCD": ["Pbo", "Lo", "Hi"], "ETCD": ["PBO", "LO", "HI"],
          "EPOCH": ["TREATMENT", "Treatment", "treatment"]}  # the pilot's TA: Treatment
    ex = copy.deepcopy(EX)
    assert "after_period" not in found(design(), sdtm(DM, ex, se, ta))
    ex["EXSTDTC"][1] = "2020-03-01T10:00"
    finding = found(design(), sdtm(DM, ex, se, ta))["after_period"]
    assert finding.subjects == ("2",)


def test_several_dose_levels_within_one_arm_are_listed():
    ex = {key: [*values, values[2]] for key, values in EX.items()}
    ex["EXDOSE"][2] = 54.0  # subject 3 is titrated: 54 mg, then 81 mg
    finding = found(design(), sdtm(DM, ex))["dose_levels"]
    assert finding.subjects == ("3",) and "Hi" in finding.text


def test_the_arms_and_doses_of_the_data_are_held_to_the_record():
    dm = copy.deepcopy(DM)
    dm["ARMCD"][1] = "Mid"
    ex = copy.deepcopy(EX)
    ex["EXDOSE"][3] = ex["EXDOSE"][2] = 60.0
    ex["EXDOSU"][0] = "g"
    findings = found(design(), sdtm(dm, ex))
    assert findings["arm_not_planned"].subjects == ("2",)
    assert findings["planned_arm_empty"].text.startswith("planned arm Lo")
    assert "a column with N = 0" in findings["planned_arm_empty"].text
    assert "Hi" in findings["dose"].text and "81" in findings["dose"].text
    assert findings["unit"].subjects == ("1",)


def test_the_check_changes_nothing():
    stated = design()
    tables = sdtm(DM, EX)
    before = (copy.deepcopy(stated), {name: table.to_pylist() for name, table in tables.items()})
    kitdesign.check(stated, tables)
    assert (stated, {name: table.to_pylist() for name, table in tables.items()}) == before


def test_findings_print_with_their_subjects():
    finding = kitdesign.Finding("dose_levels", "arm Hi: several dose levels",
                                tuple(str(n) for n in range(12)))
    assert kitdesign.lines([finding]) == [
        "design check (warns, changes nothing): arm Hi: several dose levels: 12 subjects: "
        "0, 1, 2, 3, 4, 5, 6, 7, 8, 9 and 2 more"]


# ---- the planned arms of the pilot's build -------------------------------------------------


def test_the_arms_of_a_build_come_from_the_record_and_keep_an_arm_without_subjects():
    dm = pa.table({"USUBJID": ["1", "2", "3"], "ARMCD": ["Hi", "Pbo", "Scrnfail"],
                   "ARM": ["High", "Placebo", "Screen Failure"]})
    ex = pa.table({"USUBJID": ["1", "1", "2"], "EXTRT": ["DRUG", "DRUG", "PLACEBO"],
                   "EXDOSE": [54.0, 81.0, 0.0]})
    arms = separate.pilot_arms(SimpleNamespace(sdtm={"dm": dm, "ex": ex}), design())
    assert arms == [{"code": "Pbo", "dose": 0.0, "names": ["PLACEBO", "Placebo"]},
                    {"code": "Lo", "dose": 54.0, "names": ["Low Dose"]},
                    {"code": "Hi", "dose": 81.0, "names": ["DRUG", "High", "High Dose"]}]
