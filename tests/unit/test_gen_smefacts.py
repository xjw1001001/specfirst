"""The facts of generated studies for the SME points SME-94 to SME-99 (ADR-048, decision 10).

Each count is held on rows made by hand, and each changes when a planted row breaks what it
counts: a record in the position of another time point, an unscheduled visit named
otherwise, a body mass index that is not the weight over the square of the height, a subject
without a race.
"""

from __future__ import annotations

from pathlib import Path

from specfirst.gen import reaches, smefacts, terms

DESIGN = {
    "studyDesign": {"activities": [{"name": "VITAL SIGNS", "tests": [
        {"testCode": "SYSBP"}, {"testCode": "WEIGHT"}, {"testCode": "HEIGHT"},
        {"testCode": "BMI", "encounterIds": ["V1"]}]}]},
    "collection": {"vitalSigns": {"timepoints": [dict(p) for p in terms.VS_TIMEPOINTS],
                                  "timepointTests": ["SYSBP"]}},
}


def _vs(subject: str, code: str, value: float | None, visit: float = 1.0,
        point: int | None = None, position: str | None = None) -> dict:
    name = next((p["name"] for p in terms.VS_TIMEPOINTS if p["number"] == point), None)
    return {"USUBJID": subject, "VSTESTCD": code, "VSSTRESN": value, "VISITNUM": visit,
            "VSTPTNUM": point, "VSTPT": name, "VSPOS": position}


def _log(probe: str, subjects: list[str], which: str = "twin") -> dict:
    return {"probe": probe, "data": which, "subjects": subjects, "detail": {}}


def test_the_records_of_vital_signs_by_time_point_and_position():
    rows = [_vs("A", "SYSBP", 120, point=1, position="SUPINE"),
            _vs("A", "SYSBP", 118, point=2, position="STANDING"),
            _vs("B", "SYSBP", 130, point=1, position="SUPINE"),
            _vs("A", "WEIGHT", 70.0)]
    found = smefacts.timepoints(DESIGN, {"VS": rows})
    assert found == {
        "timed": {(1, "AFTER LYING DOWN FOR 5 MINUTES", "SUPINE"): 2,
                  (2, "AFTER STANDING FOR 1 MINUTE", "STANDING"): 1},
        "other": {"none": 1}, "wrong_position": 0, "subjects_at_a_later_point": 1}
    # Planted: a record of the second time point in the position of the first.
    rows[1]["VSPOS"] = "SUPINE"
    assert smefacts.timepoints(DESIGN, {"VS": rows})["wrong_position"] == 1


def test_the_unscheduled_visits_their_names_records_and_probes():
    sv = [{"USUBJID": "A", "VISITNUM": 1.0, "VISIT": "SCREENING", "VISITDY": -14},
          {"USUBJID": "A", "VISITNUM": 2.1, "VISIT": "UNSCHEDULED 2.1", "VISITDY": None},
          {"USUBJID": "B", "VISITNUM": 13.1, "VISIT": "UNSCHEDULED 13.1", "VISITDY": None}]
    vs = [_vs("A", "SYSBP", 120, visit=2.1), _vs("A", "WEIGHT", 70.0, visit=2.1),
          _vs("B", "SYSBP", 120, visit=1.0)]
    log = [_log("only_unscheduled_predose_value", ["A"]), _log("term_at_display_threshold", ["A"]),
           _log("only_unscheduled_predose_value", ["B"], "visible")]
    found = smefacts.unscheduled({"SV": sv, "VS": vs}, log, "twin")
    assert found == {"visits": 2, "subjects": ["A", "B"], "numbers": [2.1, 13.1],
                     "misnamed": [], "vs_records": 2,
                     "by_probe": "none 1, only_unscheduled_predose_value 1, "
                                 "term_at_display_threshold 1"}
    # Planted: a name that is not UNSCHEDULED and the number at one decimal.
    sv[2]["VISIT"] = "UNSCHED 13"
    assert smefacts.unscheduled({"SV": sv, "VS": vs}, log, "twin")["misnamed"] == ["UNSCHED 13"]


def test_the_body_mass_index_against_the_weight_and_height_of_its_visit():
    rows = [_vs("A", "WEIGHT", 80.0), _vs("A", "HEIGHT", 200.0), _vs("A", "BMI", 20.0),
            _vs("B", "WEIGHT", 81.0), _vs("B", "HEIGHT", 180.0), _vs("B", "BMI", 25.0),
            _vs("C", "HEIGHT", 170.0), _vs("C", "BMI", 22.1),
            _vs("D", "WEIGHT", 70.0, visit=3.0)]
    found = smefacts.body_mass_index(DESIGN, {"VS": rows})
    assert found == {"collected_at": ["V1"], "records": 3, "equal": 2, "differ": [],
                     "alone": ["C"], "range": [20.0, 25.0]}
    # Planted: a collected index that is not 81 / 1.8 ** 2 = 25.0.
    rows[5]["VSSTRESN"] = 26.0
    planted = smefacts.body_mass_index(DESIGN, {"VS": rows})
    assert (planted["equal"], planted["differ"]) == (1, ["B"])


def test_the_subjects_without_a_race_and_who_planted_them():
    dm = [{"USUBJID": "A", "RACE": "WHITE", "ETHNIC": "NOT REPORTED", "SEX": "F"},
          {"USUBJID": "B", "RACE": None, "ETHNIC": "HISPANIC OR LATINO", "SEX": "M"},
          {"USUBJID": "C", "RACE": "ASIAN", "ETHNIC": "NOT HISPANIC OR LATINO", "SEX": "M"}]
    log = [_log("missing_characteristic_value", ["B"])]
    found = smefacts.missing_characteristic({"DM": dm}, log, "twin")
    assert found == {"subjects": 3, "without_race": 1, "planted_without_race": 1,
                     "ethnic_not_reported": 1, "without_sex": 0}
    # Planted: a subject without a race that no probe planted.
    dm[2]["RACE"] = None
    planted = smefacts.missing_characteristic({"DM": dm}, log, "twin")
    assert (planted["without_race"], planted["planted_without_race"]) == (2, 1)


def test_the_rows_that_limit_a_claim_each_with_its_note():
    found = smefacts.premises(4)
    every = sorted(reaches.REACHES_M1)
    assert found["pop.safety.rule"]["families"] == list(reaches.REACHES_M1)
    assert "pending SME review" in found["pop.safety.rule"]["notes"][0]
    assert found["bds.unscheduled.use"]["families"] == ["tfl-vitals-by-visit"]
    assert found["ae.related.values"]["families"] == ["tfl-ae-summary", "tfl-ae-soc-pt"]
    assert len(found["ae.related.values"]["notes"]) == 2
    for entry_id, item in found.items():
        assert item["notes"], entry_id
        assert set(item["families"]) <= set(every)
        for family in item["families"]:
            assert not reaches.REACHES_M1[family][entry_id]["when"].get("always")


def test_the_readings_marked_in_the_references():
    """SME-99 lists every reading marked READING; a new one changes this count and needs a
    line in the SME list."""
    assert smefacts.readings() == {"reference": 5, "reference_socpt": 0, "reference_demog": 2,
                                   "reference_vitals": 10}


def test_a_folder_that_is_not_a_study_is_refused(tmp_path: Path, capsys):
    assert smefacts.main([str(tmp_path)]) == 2
    assert "no gold/design.yaml, not a study or a kit" in capsys.readouterr().out
    assert smefacts.main([]) == 0
    said = capsys.readouterr().out
    assert said.startswith("SME-98: ") and "SME-99: 17 readings marked READING" in said


def test_the_studies_of_the_gate_gen_1b_are_written_once(tmp_path: Path, monkeypatch, capsys):
    """`--gen-1b DIR` writes the ten studies of the gate as the gate does, only when DIR does
    not exist, and counts DIR/<seed> for each seed of `gate.M1_SEEDS`."""
    from specfirst.gen import gate

    calls = []
    monkeypatch.setattr(gate, "generate_all",
                        lambda root, folder, seeds: calls.append((folder, seeds)))
    studies = tmp_path / "studies"
    assert smefacts.main(["--gen-1b", str(studies)]) == 2
    assert calls == [(studies, gate.M1_SEEDS)]
    assert f"{studies / 'gen-1b-1'}: no gold/design.yaml" in capsys.readouterr().out
    studies.mkdir()
    assert smefacts.main(["--gen-1b", str(studies)]) == 2
    assert len(calls) == 1
    assert smefacts.main(["--gen-1b"]) == 2
    assert "--gen-1b needs a folder" in capsys.readouterr().out


def _pilot_vs(subject, code, visit, point=None, name=None, position=None, ref=None, eltm=None):
    return {"USUBJID": subject, "VSTESTCD": code, "VISITNUM": visit, "VSTPTNUM": point,
            "VSTPT": name, "VSPOS": position, "VSTPTREF": ref, "VSELTM": eltm}


def test_the_facts_of_a_study_of_the_pilot_form():
    """`--pilot` (finding J9): time points with their reference, visits of a fractional
    number, SVUPDES, records of BMI; each count moves with a planted row."""
    sv = [{"USUBJID": "A", "VISITNUM": 3.0, "VISIT": "BASELINE"},
          {"USUBJID": "A", "VISITNUM": 3.1, "VISIT": "UNSCHEDULED 3.1"},
          {"USUBJID": "A", "VISITNUM": 3.5, "VISIT": "AMBUL ECG PLACEMENT"}]
    vs = [_pilot_vs("A", "SYSBP", 3.0, 815, "AFTER LYING DOWN FOR 5 MINUTES", "SUPINE",
                    "PATIENT SUPINE", "PT5M"),
          _pilot_vs("A", "SYSBP", 3.1, 815, "AFTER LYING DOWN FOR 5 MINUTES", "SUPINE",
                    "PATIENT SUPINE", "PT5M"),
          _pilot_vs("A", "PULSE", 3.5, 816, "AFTER STANDING FOR 1 MINUTE", "STANDING",
                    "PATIENT STANDING", "PT1M"),
          _pilot_vs("A", "WEIGHT", 3.0)]
    found = smefacts.pilot_facts({"VS": vs, "SV": sv})
    assert found["timed"] == {
        (815, "AFTER LYING DOWN FOR 5 MINUTES", "SUPINE", "PATIENT SUPINE", "PT5M"): 2,
        (816, "AFTER STANDING FOR 1 MINUTE", "STANDING", "PATIENT STANDING", "PT1M"): 1}
    assert (found["fractional"], found["unscheduled"]) == (2, 1)
    assert found["unscheduled_numbers"] == [3.1]
    assert found["planned_fractional"] == {(3.5, "AMBUL ECG PLACEMENT"): 1}
    assert (found["vs_at_fractional"], found["vs_at_unscheduled"]) == (2, 1)
    assert not found["svupdes"] and found["bmi_records"] == 0
    planted = smefacts.pilot_facts({
        "VS": [*vs, _pilot_vs("A", "BMI", 3.1)],
        "SV": [*sv[:1], {**sv[1], "SVUPDES": "Unscheduled visit"}, sv[2]]})
    assert planted["svupdes"] and planted["bmi_records"] == 1
    assert planted["vs_at_unscheduled"] == 2
    lines = smefacts.pilot_lines({"VS": vs, "SV": sv})
    assert lines[0].startswith("SME-94 cdiscpilot01: at a time point: 815 AFTER LYING")
    assert "SV has SVUPDES: no" in lines[1] and lines[2].endswith("0 VS records of BMI")
