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


@pytest.mark.parametrize("model, features", [
    ("sequential_cohorts", {"design.ascending_dose_cohorts": True, "design.crossover": False}),
    ("parallel", {"design.ascending_dose_cohorts": False, "design.crossover": False}),
    # Cohorts by age of one dose, and an ascending-dose crossover of phase 1: the rule
    # holds one way only (review F9 of catalog-4d1; pending SME review).
    ("sequential_cohorts", {"design.ascending_dose_cohorts": False}),
    ("crossover", {"design.ascending_dose_cohorts": True, "design.crossover": True}),
])
def test_a_model_and_the_features_that_agree_are_read(model, features):
    """A model with the cohorts and crossover features it can have is a design record
    (catalog-4d)."""
    assert parsed(dict(copy.deepcopy(RECORD), model=model,
                       features=features)).design.model == model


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
    # Each rule in its other direction too (review F5).
    ({"model": "crossover", "features": {"design.crossover": False}},
     r"design: the model crossover and the feature design.crossover false"),
    ({"arms": [ARMS[0]], "features": {"design.multiple_arms": True}},
     r"design: 1 planned arm and the feature design.multiple_arms true"),
    # A single group plans one arm (review F7).
    ({"model": "single_group"}, r"design: the model single_group plans one arm, and the "
                                r"record states 3"),
    # Ascending dose cohorts are no parallel group (catalog@4's feature; review F7 of
    # catalog-4c, held one way in catalog-4d, review F9 of catalog-4d1).
    ({"features": {"design.ascending_dose_cohorts": True}},
     r"design: the model parallel and the feature design.ascending_dose_cohorts true"),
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
    # Dates compare at the precision both have: an end known to the month holds every day
    # of that month, so only a start in a later month is after it (review F8).
    se["SEENDTC"][1] = "2020-03"
    ex["EXSTDTC"][1] = "2020-03-15"
    assert "after_period" not in found(design(), sdtm(DM, ex, se, ta))
    ex["EXSTDTC"][1] = "2020-04-01"
    assert found(design(), sdtm(DM, ex, se, ta))["after_period"].subjects == ("2",)


def test_an_exposure_within_a_later_element_of_treatment_is_not_listed():
    """An arm with several elements of treatment (the pilot's Xan_Hi has three, the
    titration): an exposure that starts after the first element ends and before the last
    one ends is within the planned period; only a start after every end is listed (review,
    second pass, S1)."""
    se = {"USUBJID": ["3", "3"], "ETCD": ["HI1", "HI2"],
          "SESTDTC": ["2020-01-01", "2020-01-15"], "SEENDTC": ["2020-01-15", "2020-02-01"]}
    ta = {"ARMCD": ["Hi", "Hi"], "ETCD": ["HI1", "HI2"], "EPOCH": ["Treatment"] * 2}
    ex = copy.deepcopy(EX)
    ex["EXSTDTC"][2] = "2020-01-20"  # subject 3, after HI1 ends, before HI2 ends
    assert "after_period" not in found(design(), sdtm(DM, ex, se, ta))
    ex["EXSTDTC"][2] = "2020-02-02"
    assert found(design(), sdtm(DM, ex, se, ta))["after_period"].subjects == ("3",)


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
    assert findings["planned_arm_empty"].text == "planned arm Lo has no subject in DM"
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
    assert arms == [
        {"code": "Pbo", "dose": 0.0, "names": ["PLACEBO", "Placebo"], "label": "Placebo"},
        {"code": "Lo", "dose": 54.0, "names": ["Low Dose"], "label": "Low Dose"},
        {"code": "Hi", "dose": 81.0, "names": ["DRUG", "High", "High Dose"],
         "label": "High Dose"}]


# ---- the pilot's record (kits/cdiscpilot01/kit.yaml) ------------------------------------


def test_the_pilot_states_its_design_and_where_its_sap_states_it(root):
    """ADR-030, decision 5: the pilot's record states a parallel design of three planned
    arms in the protocol's order (that of the SAP's doses and of the CSR's columns), each
    named as DM's ARM names it, and cites the SAP's section 4 (the design) and section 1.2
    (the doses). Its features are read-1b's, unchanged; it plans no periods."""
    kit = kits.load_kit(root, "cdiscpilot01")
    stated = kit.design
    assert stated is not None and stated.model == "parallel" and stated.periods == ()
    assert [(arm.code, arm.name, arm.dose, arm.unit) for arm in stated.arms] == [
        ("Pbo", "Placebo", 0.0, "mg"), ("Xan_Lo", "Xanomeline Low Dose", 54.0, "mg"),
        ("Xan_Hi", "Xanomeline High Dose", 81.0, "mg")]
    assert [(cite["doc"], cite["anchor"]) for cite in stated.cites] == [("sap", "4"),
                                                                        ("sap", "1.2")]
    assert "parallel (3 arm)" in stated.cites[0]["quote"]
    assert "54mg" in stated.cites[1]["quote"] and "81mg" in stated.cites[1]["quote"]
    assert kit.features["design.multiple_arms"] is True


def test_the_pilot_record_gives_the_arm_map_of_the_accepted_texts(root):
    """BACKLOG i43.arm-map: the entry arm_code_vs_name of accepted@1 reads an arm map of
    code and name (`machine.accepted.Arm`); the pilot's planned arms give it, a code
    replaced by its arm's name."""
    from specfirst.machine import accepted

    arms = [accepted.Arm(arm.code, arm.name)
            for arm in kits.load_kit(root, "cdiscpilot01").design.arms]
    assert accepted.with_names("Xan_Hi (N=84)", arms) == "Xanomeline High Dose (N=84)"
    assert accepted.with_names("Pbo vs. Xan_Lo", arms) == "Placebo vs. Xanomeline Low Dose"


def test_the_pilot_record_gives_the_arms_its_data_gave(root):
    """The pilot's separation took its arms from the data before catalog-4c; from its
    record it takes the same, on data shaped as the pilot's (screen failures without
    exposure, the high dose titrated from 54 mg to 81 mg)."""
    dm = pa.table({"USUBJID": ["1", "2", "3", "4"],
                   "ARMCD": ["Xan_Hi", "Pbo", "Xan_Lo", "Scrnfail"],
                   "ARM": ["Xanomeline High Dose", "Placebo", "Xanomeline Low Dose",
                           "Screen Failure"]})
    ex = pa.table({"USUBJID": ["1", "1", "2", "3"],
                   "EXTRT": ["XANOMELINE", "XANOMELINE", "PLACEBO", "XANOMELINE"],
                   "EXDOSE": [54.0, 81.0, 0.0, 54.0]})
    data = SimpleNamespace(sdtm={"dm": dm, "ex": ex})
    stated = kits.load_kit(root, "cdiscpilot01").design
    assert len(stated.arms) == 3  # without them both paths read the data
    from_record = separate.pilot_arms(data, stated)
    assert from_record == separate.pilot_arms(data)
    assert [arm["code"] for arm in from_record] == ["Pbo", "Xan_Lo", "Xan_Hi"]


# ---- the gate check "stated design" (kitdesign.run) ----------------------------------------


def _run(tmp_path, monkeypatch, record=RECORD, text="It was a randomized, double-blind,\n"
         "parallel-group study of three arms.", ex=EX):
    """`kitdesign.run` on a kit faked in tmp_path: its document a text file, its SDTM two
    Parquet files; nothing is assembled from the cache."""
    import pyarrow.parquet as pq

    (tmp_path / "docs").mkdir(exist_ok=True)
    (tmp_path / "docs" / "sap.txt").write_text(text, encoding="ascii")
    (tmp_path / "sdtm").mkdir(exist_ok=True)
    for name, table in sdtm(DM, ex).items():
        pq.write_table(table, tmp_path / "sdtm" / f"{name}.parquet")
    kit = SimpleNamespace(design=design(record) if record else None, features=None,
                          documents=[SimpleNamespace(id="sap", file="docs/sap.txt")],
                          sdtm="sdtm")
    monkeypatch.setattr(kits, "load_kit", lambda root, kit_id: kit)
    monkeypatch.setattr(kits, "assembled_dir", lambda root, kit_id: tmp_path)
    monkeypatch.setattr(kits, "assemble", lambda root, kit, dest=None: [])
    said: list[str] = []
    return kitdesign.run(tmp_path, "k", said.append), said


def test_the_gate_check_finds_each_quote_in_its_document(tmp_path, monkeypatch):
    # Blanks do not count: the quote stands across a line break of the document.
    ok, said = _run(tmp_path, monkeypatch)
    assert ok
    assert said[-1] == ("design k: model parallel, 3 planned arms (Pbo, Lo, Hi), 1 of 1 "
                        "citations found in their documents; 0 findings of the data (they warn)")


def test_the_gate_check_fails_on_a_quote_its_document_does_not_hold(tmp_path, monkeypatch):
    ok, said = _run(tmp_path, monkeypatch, text="It was an open-label, parallel-group study.")
    assert not ok
    assert said[0].startswith("design k: the quote of sap#3 is not in the document")


def test_the_gate_check_fails_on_a_kit_that_states_no_planned_arms(tmp_path, monkeypatch):
    ok, said = _run(tmp_path, monkeypatch, record={"model": "parallel"})
    assert not ok and said == ["design k: kit.yaml states no planned arms (design.arms)"]
    ok, said = _run(tmp_path, monkeypatch, record=None)
    assert not ok


def test_the_findings_of_the_data_warn_and_do_not_fail_the_gate_check(tmp_path, monkeypatch):
    # Subject 3 of the high dose takes two dose levels: a finding, printed, and a pass.
    two_levels = {"USUBJID": [*EX["USUBJID"], "3"], "EXTRT": [*EX["EXTRT"], "DRUG"],
                  "EXDOSE": [*EX["EXDOSE"], 54.0], "EXDOSU": [*EX["EXDOSU"], "mg"],
                  "EXSTDTC": [*EX["EXSTDTC"], "2020-01-01"]}
    ok, said = _run(tmp_path, monkeypatch, ex=two_levels)
    assert ok
    assert any("design check (warns, changes nothing)" in line for line in said)
    assert said[-1].endswith("findings of the data (they warn)")
    assert " 0 findings" not in said[-1]


# ---- the callers that take the pilot's arms from its record (review F5) -------------------


class _Sentinel(Exception):
    pass


def _catch_design(monkeypatch):
    """`pilot_arms` replaced by one that keeps the design it is given; the pilot's data are
    not read (they are in the fetch cache)."""
    given = []

    def arms(data, design=None):
        given.append(design)
        raise _Sentinel

    monkeypatch.setattr(separate, "pilot_arms", arms)
    monkeypatch.setattr(separate, "pilot_data", lambda root: SimpleNamespace(sdtm={}))
    return given


def test_the_pilot_matrix_takes_the_arms_of_the_record(root, monkeypatch):
    given = _catch_design(monkeypatch)
    monkeypatch.setattr(separate, "house_vector", lambda *args, **kwargs: [])
    machine = SimpleNamespace(catalog=None, house=None)
    with pytest.raises(_Sentinel):
        separate.pilot_matrix(root, machine=machine)
    assert given == [kits.load_kit(root, "cdiscpilot01").design] and len(given[0].arms) == 3


def test_the_own_matrix_takes_the_arms_of_the_record(root, monkeypatch):
    from specfirst.edit import rebuild

    given = _catch_design(monkeypatch)
    monkeypatch.setattr(rebuild, "pilot_vector", lambda machine, root: [])
    with pytest.raises(_Sentinel):
        separate.own_matrix(root, machine=SimpleNamespace())
    assert given == [kits.load_kit(root, "cdiscpilot01").design] and len(given[0].arms) == 3


def test_the_study_of_rebuild_takes_the_arms_of_the_record(root, monkeypatch):
    from specfirst.edit import rebuild

    given = _catch_design(monkeypatch)
    monkeypatch.setattr(rebuild, "pilot_vector", lambda machine, root: [])
    with pytest.raises(_Sentinel):
        rebuild.study(root, "cdiscpilot01", machine=SimpleNamespace())
    assert given == [kits.load_kit(root, "cdiscpilot01").design] and len(given[0].arms) == 3
