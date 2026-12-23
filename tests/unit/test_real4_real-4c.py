"""real-4c without R: CSR Tables 14-3.10, 14-7.01, 14-7.02 and 14-7.03 of the pilot, from
the kit's own files (ADR-044); the last section also reads the pilot's data and the CSR from
the fetch cache, and is skipped without it.

The files are those of kits/cdiscpilot01: the reporting event gold/events/csr-real-4c.json,
the layouts gold/layout/Out14-3-10.yaml, Out14-7-01.yaml, Out14-7-02.yaml and
Out14-7-03.yaml, the decision records gold/decisions/csr-real-4c.jsonl and ADVSEOT, our own
specification gold/adam/advseot.yaml. The data are invented: seven subjects, a few ADAS-Cog
scores, vital signs and weights. The expected grids are worked out by hand. Every check
also fails on a defect planted in a copy of a kit file (R5).

    ADSL      S1, S2 Placebo; S3, S4 planned Xanomeline Low Dose, S4 treated with the
              high dose; S5 to S7 Xanomeline High Dose. S7 is in neither the efficacy nor
              the safety set.
    ADQSADAS  ACTOT at Baseline and Weeks 8, 16 and 24, some carried forward (DTYPE
              LOCF); S1 also has a record not selected for analysis and one of another
              parameter.
    ADVSEOT   systolic blood pressure lying down of every subject and diastolic of S1;
              S2's end of treatment is Week 8, its Week 26 and ADVS's own End of
              Treatment record are not; S5 has no value after baseline, S6 no baseline.
              Weights of S1, S3, S4 and S7; S3's end of treatment is Week 12.
"""

from __future__ import annotations

import copy
import json
import os
import shutil

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml

from specfirst import gates
from specfirst import kit as kits
from specfirst.compile import house as houses
from specfirst.machine import (
    accepted,
    ard,
    ars,
    build,
    csrparse,
    decisions,
    grid,
    kitexceptions,
    references,
    runner,
)
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from specfirst.paths import cache_dir

KIT = "kits/cdiscpilot01"
EVENT = f"{KIT}/gold/events/csr-real-4c.json"
OUTPUTS = ("Out14-3-10", "Out14-7-01", "Out14-7-02", "Out14-7-03")
PBO, LOW, HIGH = "Placebo", "Xanomeline Low Dose", "Xanomeline High Dose"
LYING, STAND1, STAND3 = ("AFTER LYING DOWN FOR 5 MINUTES", "AFTER STANDING FOR 1 MINUTE",
                         "AFTER STANDING FOR 3 MINUTES")
NONE = None

ADSL = {
    "USUBJID": [f"S{n}" for n in range(1, 8)],
    "TRT01P": [PBO, PBO, LOW, LOW, HIGH, HIGH, HIGH],
    "TRT01PN": [0.0, 0.0, 54.0, 54.0, 81.0, 81.0, 81.0],
    "TRT01A": [PBO, PBO, LOW, HIGH, HIGH, HIGH, HIGH],
    "TRT01AN": [0.0, 0.0, 54.0, 81.0, 81.0, 81.0, 81.0],
    "EFFFL": ["Y"] * 6 + ["N"],
    "SAFFL": ["Y"] * 6 + ["N"],
}


def _adas() -> dict[str, list]:
    """ADQSADAS: (subject, visit, AVAL, CHG, DTYPE), ACTOT, ANL01FL = Y, BASE the
    subject's baseline; then S1's record not selected and its record of another
    parameter."""
    scores = [
        ("S1", "Baseline", 20, NONE, ""), ("S1", "Week 8", 22, 2, ""),
        ("S1", "Week 16", 25, 5, ""), ("S1", "Week 24", 25, 5, "LOCF"),
        ("S2", "Baseline", 30, NONE, ""), ("S2", "Week 8", 27, -3, ""),
        ("S2", "Week 16", 27, -3, "LOCF"), ("S2", "Week 24", 33, 3, ""),
        ("S3", "Baseline", 10, NONE, ""), ("S3", "Week 8", 12, 2, ""),
        ("S3", "Week 16", 11, 1, ""), ("S3", "Week 24", 14, 4, ""),
        ("S4", "Baseline", 16, NONE, ""), ("S4", "Week 8", 15, -1, ""),
        ("S4", "Week 16", 15, -1, "LOCF"), ("S4", "Week 24", 15, -1, "LOCF"),
        ("S5", "Baseline", 40, NONE, ""), ("S5", "Week 8", 41, 1, ""),
        ("S5", "Week 16", 38, -2, ""), ("S5", "Week 24", 44, 4, ""),
        ("S6", "Baseline", 35, NONE, ""), ("S6", "Week 8", 36, 1, ""),
        ("S6", "Week 16", 36, 1, "LOCF"), ("S6", "Week 24", 36, 1, "LOCF"),
        ("S7", "Baseline", 5, NONE, ""), ("S7", "Week 8", 9, 4, ""),
    ]
    base = {subject: aval for subject, visit, aval, _, _ in scores if visit == "Baseline"}
    data = {"USUBJID": [], "PARAMCD": [], "AVISIT": [], "AVAL": [], "BASE": [], "CHG": [],
            "DTYPE": [], "ANL01FL": []}
    rows = [(subject, "ACTOT", visit, aval, chg, dtype, "Y")
            for subject, visit, aval, chg, dtype in scores]
    rows += [("S1", "ACTOT", "Week 8", 99, 79, "", ""), ("S1", "ACITM01", "Week 8", 3, 1, "",
                                                         "Y")]
    for subject, param, visit, aval, chg, dtype, flag in rows:
        for name, value in zip(data, (subject, param, visit, float(aval),
                                      float(base[subject]),
                                      None if chg is None else float(chg), dtype, flag),
                               strict=True):
            data[name].append(value)
    return data


def _vitals() -> dict[str, list]:
    """ADVSEOT: (subject, parameter, position, visit, AVAL, BASE, ABLFL, AENTMTFL)."""
    rows = [
        ("S1", "SYSBP", 815, "Baseline", 120, 120, "Y", ""),
        ("S1", "SYSBP", 815, "Week 24", 130, 120, "", "Y"),
        ("S1", "DIABP", 816, "Baseline", 80, 80, "Y", ""),
        ("S1", "DIABP", 816, "Week 24", 84, 80, "", "Y"),
        ("S2", "SYSBP", 815, "Baseline", 140, 140, "Y", ""),
        ("S2", "SYSBP", 815, "Week 8", 150, 140, "", "Y"),
        ("S2", "SYSBP", 815, "Week 26", 160, 140, "", ""),
        ("S2", "SYSBP", 815, "End of Treatment", 160, 140, "", ""),
        ("S3", "SYSBP", 815, "Baseline", 110, 110, "Y", ""),
        ("S3", "SYSBP", 815, "Week 24", 100, 110, "", "Y"),
        ("S4", "SYSBP", 815, "Baseline", 130, 130, "Y", ""),
        ("S4", "SYSBP", 815, "Week 24", 124, 130, "", "Y"),
        ("S5", "SYSBP", 815, "Baseline", 150, 150, "Y", ""),
        ("S6", "SYSBP", 815, "Week 24", 128, NONE, "", "Y"),
        ("S7", "SYSBP", 815, "Baseline", 200, 200, "Y", ""),
        ("S7", "SYSBP", 815, "Week 24", 210, 200, "", "Y"),
        ("S1", "WEIGHT", NONE, "Baseline", 60.25, 60.25, "Y", ""),
        ("S1", "WEIGHT", NONE, "Week 24", 61.5, 60.25, "", "Y"),
        ("S3", "WEIGHT", NONE, "Baseline", 70.0, 70.0, "Y", ""),
        ("S3", "WEIGHT", NONE, "Week 12", 69.0, 70.0, "", "Y"),
        ("S4", "WEIGHT", NONE, "Baseline", 80.5, 80.5, "Y", ""),
        ("S4", "WEIGHT", NONE, "Week 24", 79.75, 80.5, "", "Y"),
        ("S7", "WEIGHT", NONE, "Baseline", 90.0, 90.0, "Y", ""),
        ("S7", "WEIGHT", NONE, "Week 24", 91.0, 90.0, "", "Y"),
    ]
    positions = {815: LYING, 816: STAND1, 817: STAND3}
    data = {"USUBJID": [], "PARAMCD": [], "ATPTN": [], "ATPT": [], "AVISIT": [], "AVAL": [],
            "BASE": [], "CHG": [], "ABLFL": [], "AENTMTFL": []}
    for subject, param, position, visit, aval, base, ablfl, eot in rows:
        change = None if base is None or ablfl == "Y" else float(aval) - float(base)
        for name, value in zip(data, (subject, param,
                                      None if position is None else float(position),
                                      positions.get(position, ""), visit, float(aval),
                                      None if base is None else float(base), change, ablfl,
                                      eot), strict=True):
            data[name].append(value)
    return data


ADQSADAS = _adas()
ADVSEOT = _vitals()


def tables(vitals: dict | None = None) -> dict[str, ard.Table]:
    return {name: ard.table_from_arrow(name, pa.table(data))
            for name, data in (("ADSL", ADSL), ("ADQSADAS", ADQSADAS),
                               ("ADVSEOT", vitals or ADVSEOT))}


@pytest.fixture(scope="module")
def event_data(root) -> dict:
    return json.loads((root / EVENT).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def layout_data(root) -> dict[str, dict]:
    return {name: yaml.safe_load((root / KIT / "gold" / "layout" / f"{name}.yaml").read_text(
        encoding="utf-8")) for name in OUTPUTS}


def built(root, data: dict, layout: dict, vitals: dict | None = None
          ) -> list[tuple[str, str, list[str]]]:
    """The rows of a layout's grid, the Python engine run on the invented data: (section,
    label, cells) of every row but the header's."""
    event = ars.index(data)
    assert event.problems == [], event.problems
    known = registries.load(root)
    rows = {row["id"]: row for row in ard.run(event, known, ars.bind(event, known, {}),
                                              tables(vitals))}
    parsed = layouts.parse(layout)
    assert layouts.problems(parsed, event) == []
    made = grid.build(event, parsed, rows)
    return [(row.get("section") or "", row["label"], [cell["text"] for cell in row["cells"]])
            for row in made["rows"] if row.get("section") != layouts.HEADER_SECTION]


# The grids, worked out by hand. 14-3.10: the decimals of SAP template 9 (n 0, mean 2, SD
# 3, median 2, minimum and maximum 1; custom:r4c-adas-display); the windowed rows read the
# records of the week that are not carried forward, the LOCF rows all of them
# (custom:r4c-adas-visits); the baseline columns BASE and the change columns CHG of the
# same records (custom:r4c-adas-baseline); S4 under its planned arm, S7 left out. A
# standard deviation of one value is empty. Columns: n, mean, SD, median, minimum,
# maximum, baseline mean and SD, then mean, SD, median, minimum and maximum of the change.
NO_CHANGE = [""] * 7


def _arm(rows: list[tuple[str, list[str]]], arm: str) -> list[tuple[str, str, list[str]]]:
    return [(arm, label, cells) for label, cells in rows]


TABLE_3_10 = _arm([
    ("Baseline", ["2", "25.00", "7.071", "25.00", "20.0", "30.0"] + NO_CHANGE),
    ("Week 8 (Windowed)", ["2", "24.50", "3.536", "24.50", "22.0", "27.0", "25.00", "7.071",
                           "-0.50", "3.536", "-0.50", "-3.0", "2.0"]),
    ("Week 16 (Windowed)", ["1", "25.00", "", "25.00", "25.0", "25.0", "20.00", "", "5.00",
                            "", "5.00", "5.0", "5.0"]),
    ("Week 24 (Windowed)", ["1", "33.00", "", "33.00", "33.0", "33.0", "30.00", "", "3.00",
                            "", "3.00", "3.0", "3.0"]),
    ("Week 8 LOCF", ["2", "24.50", "3.536", "24.50", "22.0", "27.0", "25.00", "7.071",
                     "-0.50", "3.536", "-0.50", "-3.0", "2.0"]),
    ("Week 16 LOCF", ["2", "26.00", "1.414", "26.00", "25.0", "27.0", "25.00", "7.071",
                      "1.00", "5.657", "1.00", "-3.0", "5.0"]),
    ("Week 24 LOCF", ["2", "29.00", "5.657", "29.00", "25.0", "33.0", "25.00", "7.071",
                      "4.00", "1.414", "4.00", "3.0", "5.0"]),
], PBO) + _arm([
    ("Baseline", ["2", "13.00", "4.243", "13.00", "10.0", "16.0"] + NO_CHANGE),
    ("Week 8 (Windowed)", ["2", "13.50", "2.121", "13.50", "12.0", "15.0", "13.00", "4.243",
                           "0.50", "2.121", "0.50", "-1.0", "2.0"]),
    ("Week 16 (Windowed)", ["1", "11.00", "", "11.00", "11.0", "11.0", "10.00", "", "1.00",
                            "", "1.00", "1.0", "1.0"]),
    ("Week 24 (Windowed)", ["1", "14.00", "", "14.00", "14.0", "14.0", "10.00", "", "4.00",
                            "", "4.00", "4.0", "4.0"]),
    ("Week 8 LOCF", ["2", "13.50", "2.121", "13.50", "12.0", "15.0", "13.00", "4.243",
                     "0.50", "2.121", "0.50", "-1.0", "2.0"]),
    ("Week 16 LOCF", ["2", "13.00", "2.828", "13.00", "11.0", "15.0", "13.00", "4.243",
                      "0.00", "1.414", "0.00", "-1.0", "1.0"]),
    ("Week 24 LOCF", ["2", "14.50", "0.707", "14.50", "14.0", "15.0", "13.00", "4.243",
                      "1.50", "3.536", "1.50", "-1.0", "4.0"]),
], "Xan.Low") + _arm([
    ("Baseline", ["2", "37.50", "3.536", "37.50", "35.0", "40.0"] + NO_CHANGE),
    ("Week 8 (Windowed)", ["2", "38.50", "3.536", "38.50", "36.0", "41.0", "37.50", "3.536",
                           "1.00", "0.000", "1.00", "1.0", "1.0"]),
    ("Week 16 (Windowed)", ["1", "38.00", "", "38.00", "38.0", "38.0", "40.00", "", "-2.00",
                            "", "-2.00", "-2.0", "-2.0"]),
    ("Week 24 (Windowed)", ["1", "44.00", "", "44.00", "44.0", "44.0", "40.00", "", "4.00",
                            "", "4.00", "4.0", "4.0"]),
    ("Week 8 LOCF", ["2", "38.50", "3.536", "38.50", "36.0", "41.0", "37.50", "3.536",
                     "1.00", "0.000", "1.00", "1.0", "1.0"]),
    ("Week 16 LOCF", ["2", "37.00", "1.414", "37.00", "36.0", "38.0", "37.50", "3.536",
                      "-0.50", "2.121", "-0.50", "-2.0", "1.0"]),
    ("Week 24 LOCF", ["2", "40.00", "5.657", "40.00", "36.0", "44.0", "37.50", "3.536",
                      "2.50", "2.121", "2.50", "1.0", "4.0"]),
], "Xan.High")

# 14-7.01 to 14-7.03: the decimals of SAP templates 21 to 23 (n 0, mean 1, SD 2, median
# 1, minimum and maximum 0; custom:r4c-vs-display), half away from zero; each subject of
# the safety set under its actual arm (S4 under the high dose, S7 left out); the end of
# treatment is the record ADVSEOT flags (S2's Week 8, S3's Week 12 weight); a change
# without a baseline (S6) is no value. Under each measure and position, each arm's
# heading row holds its N, then its rows; a row without a value shows n 0. Columns: N, n,
# mean, SD, median, minimum, maximum.
MEASURES = [("SYSBP", "Systolic Blood Pressure(mmHg)"),
            ("DIABP", "Diastolic Blood Pressure(mmHg)"), ("PULSE", "Pulse(bpm)")]
POSITIONS = [LYING, STAND1, STAND3]
ARMS = [(PBO, "2"), ("Xan.Low", "1"), ("Xan.High", "3")]
EMPTY = ["0", "", "", "", "", ""]
VITALS = {
    ("SYSBP", LYING, PBO, "Baseline"): ["2", "130.0", "14.14", "130.0", "120", "140"],
    ("SYSBP", LYING, PBO, "Week 24"): ["1", "130.0", "", "130.0", "130", "130"],
    ("SYSBP", LYING, PBO, "End of Trt."): ["2", "140.0", "14.14", "140.0", "130", "150"],
    ("SYSBP", LYING, "Xan.Low", "Baseline"): ["1", "110.0", "", "110.0", "110", "110"],
    ("SYSBP", LYING, "Xan.Low", "Week 24"): ["1", "100.0", "", "100.0", "100", "100"],
    ("SYSBP", LYING, "Xan.Low", "End of Trt."): ["1", "100.0", "", "100.0", "100", "100"],
    ("SYSBP", LYING, "Xan.High", "Baseline"): ["2", "140.0", "14.14", "140.0", "130", "150"],
    ("SYSBP", LYING, "Xan.High", "Week 24"): ["2", "126.0", "2.83", "126.0", "124", "128"],
    ("SYSBP", LYING, "Xan.High", "End of Trt."): ["2", "126.0", "2.83", "126.0", "124",
                                                  "128"],
    ("DIABP", STAND1, PBO, "Baseline"): ["1", "80.0", "", "80.0", "80", "80"],
    ("DIABP", STAND1, PBO, "Week 24"): ["1", "84.0", "", "84.0", "84", "84"],
    ("DIABP", STAND1, PBO, "End of Trt."): ["1", "84.0", "", "84.0", "84", "84"],
}
CHANGES = {
    ("SYSBP", LYING, PBO, "Week 24"): ["1", "10.0", "", "10.0", "10", "10"],
    ("SYSBP", LYING, PBO, "End of Trt."): ["2", "10.0", "0.00", "10.0", "10", "10"],
    ("SYSBP", LYING, "Xan.Low", "Week 24"): ["1", "-10.0", "", "-10.0", "-10", "-10"],
    ("SYSBP", LYING, "Xan.Low", "End of Trt."): ["1", "-10.0", "", "-10.0", "-10", "-10"],
    ("SYSBP", LYING, "Xan.High", "Week 24"): ["1", "-6.0", "", "-6.0", "-6", "-6"],
    ("SYSBP", LYING, "Xan.High", "End of Trt."): ["1", "-6.0", "", "-6.0", "-6", "-6"],
    ("DIABP", STAND1, PBO, "Week 24"): ["1", "4.0", "", "4.0", "4", "4"],
    ("DIABP", STAND1, PBO, "End of Trt."): ["1", "4.0", "", "4.0", "4", "4"],
}


def vitals_grid(times: list[str], given: dict) -> list[tuple[str, str, list[str]]]:
    rows = []
    for code, measure in MEASURES:
        for position in POSITIONS:
            rows.append((measure, position, [""] * 7))
            for arm, n in ARMS:
                rows.append((measure, arm, [n] + [""] * 6))
                rows += [(measure, time, [""] + given.get((code, position, arm, time), EMPTY))
                         for time in times]
    return rows


WEIGHT = [
    ("Weight(kg)", PBO, ["2"] + [""] * 6),
    ("Weight(kg)", "Baseline", ["", "1", "60.3", "", "60.3", "60", "60"]),
    ("Weight(kg)", "Week 24", ["", "1", "61.5", "", "61.5", "62", "62"]),
    ("Weight(kg)", "End of Trt.", ["", "1", "61.5", "", "61.5", "62", "62"]),
    ("Weight(kg)", "Xan.Low", ["1"] + [""] * 6),
    ("Weight(kg)", "Baseline", ["", "1", "70.0", "", "70.0", "70", "70"]),
    ("Weight(kg)", "Week 24", [""] + EMPTY),
    ("Weight(kg)", "End of Trt.", ["", "1", "69.0", "", "69.0", "69", "69"]),
    ("Weight(kg)", "Xan.High", ["3"] + [""] * 6),
    ("Weight(kg)", "Baseline", ["", "1", "80.5", "", "80.5", "81", "81"]),
    ("Weight(kg)", "Week 24", ["", "1", "79.8", "", "79.8", "80", "80"]),
    ("Weight(kg)", "End of Trt.", ["", "1", "79.8", "", "79.8", "80", "80"]),
    ("Weight Change from Baseline", PBO, ["2"] + [""] * 6),
    ("Weight Change from Baseline", "Week 24", ["", "1", "1.3", "", "1.3", "1", "1"]),
    ("Weight Change from Baseline", "End of Trt.", ["", "1", "1.3", "", "1.3", "1", "1"]),
    ("Weight Change from Baseline", "Xan.Low", ["1"] + [""] * 6),
    ("Weight Change from Baseline", "Week 24", [""] + EMPTY),
    ("Weight Change from Baseline", "End of Trt.", ["", "1", "-1.0", "", "-1.0", "-1", "-1"]),
    ("Weight Change from Baseline", "Xan.High", ["3"] + [""] * 6),
    ("Weight Change from Baseline", "Week 24", ["", "1", "-0.8", "", "-0.8", "-1", "-1"]),
    ("Weight Change from Baseline", "End of Trt.", ["", "1", "-0.8", "", "-0.8", "-1", "-1"]),
]
EXPECTED = {"Out14-3-10": TABLE_3_10,
            "Out14-7-01": vitals_grid(["Baseline", "Week 24", "End of Trt."], VITALS),
            "Out14-7-02": vitals_grid(["Week 24", "End of Trt."], CHANGES),
            "Out14-7-03": WEIGHT}


@pytest.mark.parametrize("output", OUTPUTS)
def test_the_event_and_the_layouts_give_the_tables(root, event_data, layout_data, output):
    assert built(root, event_data, layout_data[output]) == EXPECTED[output]


def _item(data: dict, key: str, item_id: str) -> dict:
    return next(item for item in data[key] if item["id"] == item_id)


def _group(data: dict, grouping_id: str, group_id: str) -> dict:
    return next(group for group in _item(data, "analysisGroupings", grouping_id)["groups"]
                if group["id"] == group_id)


def _drop_condition(subset: dict, variable: str) -> None:
    """The data subset or group without its condition on `variable` (it keeps the
    others)."""
    parts = subset["compoundExpression"]["whereClauses"]
    kept = [part for part in parts if part.get("condition", {}).get("variable") != variable]
    assert len(kept) < len(parts)
    if len(kept) == 1:
        subset.pop("compoundExpression")
        subset["condition"] = kept[0]["condition"]
    else:
        subset["compoundExpression"]["whereClauses"] = kept


def plant_event(data: dict, plant: str) -> dict:
    changed = copy.deepcopy(data)
    if plant == "LOCF rows without the values carried forward":
        for week in ("W8", "W16", "W24"):  # the conditions of the windowed rows
            locf = _group(changed, "AnlsGrouping_ADASVIS", f"Grp_{week}L")
            locf.pop("condition")
            locf["compoundExpression"] = copy.deepcopy(_group(
                changed, "AnlsGrouping_ADASVIS", f"Grp_{week}W")["compoundExpression"])
    elif plant == "the baseline columns on AVAL":
        _item(changed, "analyses", "An_ADAS_Vis_Base")["variable"] = "AVAL"
    elif plant == "every record, not only those selected for analysis":
        _drop_condition(_item(changed, "dataSubsets", "DS_ADAS_ANL"), "ANL01FL")
    elif plant == "ADAS under the actual treatment":
        for group in _item(changed, "analysisGroupings", "AnlsGrouping_TRT01P")["groups"]:
            group["condition"]["variable"] = "TRT01AN"
    elif plant == "vital signs under the planned treatment":
        for group in _item(changed, "analysisGroupings", "AnlsGrouping_TRT01A")["groups"]:
            group["condition"]["variable"] = "TRT01PN"
    elif plant == "ADVS's own End of Treatment record":
        _group(changed, "AnlsGrouping_VSTIME", "Grp_EOT")["condition"].update(
            variable="AVISIT", comparator="EQ", value=["End of Treatment"])
    elif plant == "every subject, not only the safety set":
        for analysis in changed["analyses"]:
            if analysis["analysisSetId"] == "AnalysisSet_SAF":
                analysis.pop("analysisSetId")
    elif plant == "every subject, not only the efficacy set":
        for analysis in changed["analyses"]:
            if analysis["analysisSetId"] == "AnalysisSet_EFF":
                analysis.pop("analysisSetId")
    else:
        raise AssertionError(plant)
    return changed


@pytest.mark.parametrize("plant, output", [
    ("LOCF rows without the values carried forward", "Out14-3-10"),
    ("the baseline columns on AVAL", "Out14-3-10"),
    ("every record, not only those selected for analysis", "Out14-3-10"),
    ("ADAS under the actual treatment", "Out14-3-10"),
    ("every subject, not only the efficacy set", "Out14-3-10"),
    ("vital signs under the planned treatment", "Out14-7-01"),
    ("vital signs under the planned treatment", "Out14-7-03"),
    ("ADVS's own End of Treatment record", "Out14-7-01"),
    ("ADVS's own End of Treatment record", "Out14-7-02"),
    ("every subject, not only the safety set", "Out14-7-01"),
    ("every subject, not only the safety set", "Out14-7-03"),
])
def test_a_planted_defect_of_the_event_changes_a_table(root, event_data, layout_data, plant,
                                                       output):
    assert built(root, plant_event(event_data, plant), layout_data[output]) != EXPECTED[output]


def plant_layout(layout: dict, plant: str) -> dict:
    changed = copy.deepcopy(layout)
    block = next(block for block in changed["rows"] if block["kind"] == "group_rows")
    if plant == "the CSR's decimals":
        for column, pattern in (("mean", "X.X"), ("sd", "X.XX"), ("median", "X.X"),
                                ("min", "X"), ("max", "X")):
            block["cells"][column]["pattern"] = pattern
    elif plant == "a baseline and a change on the baseline row":
        block.pop("skip")
    elif plant == "every time":
        block.pop("only")
    elif plant == "minimum and maximum with a decimal":
        for column in ("min", "max"):
            block["cells"][column]["pattern"] = "X.X"
    else:
        raise AssertionError(plant)
    return changed


@pytest.mark.parametrize("plant, output", [
    ("the CSR's decimals", "Out14-3-10"),
    ("a baseline and a change on the baseline row", "Out14-3-10"),
    ("every time", "Out14-7-02"),
    ("minimum and maximum with a decimal", "Out14-7-01"),
    ("minimum and maximum with a decimal", "Out14-7-03"),
])
def test_a_planted_defect_of_a_layout_changes_a_table(root, event_data, layout_data, plant,
                                                      output):
    planted = built(root, event_data, plant_layout(layout_data[output], plant))
    assert planted != EXPECTED[output]


# ---- the decision records -------------------------------------------------------------


ELEMENTS = ("analysisSets", "dataSubsets", "analysisGroupings", "methods", "analyses",
            "outputs")
# The records of the part; the footnotes' record, which no element needs alone, is held
# here by its ID.
RECORDS = ("custom:r4c-adas-records", "custom:r4c-adas-visits", "custom:r4c-adas-baseline",
           "custom:r4c-adas-display", "custom:r4c-vs-records", "custom:r4c-vs-eot",
           "custom:r4c-wt-records", "custom:r4c-vs-display", "custom:r4c-footnotes")


def record_problems(root, event_data: dict, records: list[dict]) -> list[str]:
    """The problems of the records against the event, but those of the efficacy records
    (PARAMETERS), which stand in another file of the kit; every element of the event
    (analysis set, data subset, grouping, method, analysis, output) that no record of the
    part binds; and every record of RECORDS that is missing."""
    event = ars.index(event_data)
    known = registries.load(root)
    # The catalog and house of kit.yaml's `standard`, whose record schema the records follow.
    standard = houses.load_pair(root, *kits.load_kit(root, gates.PILOT).standard)
    _, found = decisions.problems(root, records, [(event, ars.bind(event, known, {}))], known,
                                  standard=standard)
    bound = {element for record in records for element in record.get("binds", [])}
    unbound = sorted(f"ars:{item['id']}" for key in ELEMENTS for item in event_data[key]
                     if f"ars:{item['id']}" not in bound)
    missing = [name for name in RECORDS if name not in {record["id"] for record in records}]
    return [problem for problem in found if "no record, and the reporting event needs it"
            not in problem] + [f"{element}: no record of the part binds it"
                               for element in unbound] + [
        f"{name}: the part's record is missing" for name in missing]


@pytest.fixture(scope="module")
def records(root) -> list[dict]:
    return decisions.load(root / KIT / "gold" / "decisions" / "csr-real-4c.jsonl")


def test_the_decision_records_fit_their_schema_and_bind_the_event(root, event_data, records):
    assert record_problems(root, event_data, records) == []
    assert all(record["id"].startswith("custom:") for record in records)
    bound = {element for record in records for element in record["binds"]}
    assert {f"ars:{name}" for name in OUTPUTS} <= bound


@pytest.mark.parametrize("plant", ["an element the event does not have", "a record twice",
                                   "stated without a citation",
                                   "the end of treatment's record dropped",
                                   "the footnotes' record dropped"])
def test_a_planted_defect_of_a_record_is_found(root, event_data, records, plant):
    changed = copy.deepcopy(records)
    if plant == "an element the event does not have":
        changed[0]["binds"].append("ars:An_Nowhere")
    elif plant == "a record twice":
        changed.append(copy.deepcopy(changed[0]))
    elif plant == "stated without a citation":
        changed[0].pop("citations")
    else:  # the only record of the time grouping; one no element needs alone
        gone = ("custom:r4c-vs-eot" if plant == "the end of treatment's record dropped"
                else "custom:r4c-footnotes")
        changed = [record for record in changed if record["id"] != gone]
        assert len(changed) == len(records) - 1
    assert record_problems(root, event_data, changed) != []


# ---- ADVSEOT, our own specification -----------------------------------------------------

# ADVS: (subject, parameter, position, visit number, AVAL). The end of treatment is the
# latest visit from Week 2 to Week 24 with a value (custom:r4c-vs-eot): S1's Week 24 (its
# Week 26 and its End of Treatment record are not), S1's weight at Week 16 (its Week 24
# has no value), S2's Week 8 lying and Week 12 standing; S3 has a baseline only.
VISITS = {0: "Baseline", 2: "Week 2", 8: "Week 8", 12: "Week 12", 16: "Week 16",
          24: "Week 24", 26: "Week 26", 99: "End of Treatment"}
ADVS_ROWS = [
    ("S1", "SYSBP", 815, 0, 120.0), ("S1", "SYSBP", 815, 2, 124.0),
    ("S1", "SYSBP", 815, 24, 130.0), ("S1", "SYSBP", 815, 26, 132.0),
    ("S1", "SYSBP", 815, 99, 132.0), ("S1", "WEIGHT", None, 0, 60.0),
    ("S1", "WEIGHT", None, 16, 61.0), ("S1", "WEIGHT", None, 24, None),
    ("S2", "SYSBP", 815, 0, 140.0), ("S2", "SYSBP", 815, 8, 150.0),
    ("S2", "SYSBP", 815, 26, 160.0), ("S2", "SYSBP", 816, 0, 138.0),
    ("S2", "SYSBP", 816, 2, 136.0), ("S2", "SYSBP", 816, 12, 134.0),
    ("S3", "SYSBP", 815, 0, 110.0),
]
ENDS = {("S1", "SYSBP", 815.0, 24.0), ("S1", "WEIGHT", None, 16.0), ("S2", "SYSBP", 815.0, 8.0),
        ("S2", "SYSBP", 816.0, 12.0)}


def advseot(root, tmp_path, spec: str | None = None) -> dict[str, list]:
    """ADVSEOT from gold/adam's project, run on the invented ADVS; ADCM, the project's
    other dataset, is left out (it reads SDTM CM and ADSL)."""
    import datetime

    folder = tmp_path / "kit"
    (folder / "gold" / "adam").mkdir(parents=True)
    (folder / "inputs" / "data" / "sdtm").mkdir(parents=True)
    (folder / "gold" / "adam" / "project.yaml").write_text(
        'yamaa: "1.0"\ntype: project\nadam:\n  specs:\n    - advseot.yaml\n', encoding="ascii")
    text = (root / KIT / "gold" / "adam" / "advseot.yaml").read_text(encoding="ascii")
    (folder / "gold" / "adam" / "advseot.yaml").write_text(spec or text, encoding="ascii")
    positions = {815: LYING, 816: STAND1}
    count = len(ADVS_ROWS)
    advs = pa.table({
        "STUDYID": ["DEMO"] * count,
        "USUBJID": [row[0] for row in ADVS_ROWS],
        "SAFFL": ["Y"] * count,
        "TRTA": [PBO] * count,
        "TRTAN": [0.0] * count,
        "PARAMCD": [row[1] for row in ADVS_ROWS],
        "PARAM": [row[1].title() for row in ADVS_ROWS],
        "ATPTN": [None if row[2] is None else float(row[2]) for row in ADVS_ROWS],
        "ATPT": [positions.get(row[2], "") for row in ADVS_ROWS],
        "AVISIT": [VISITS[row[3]] for row in ADVS_ROWS],
        "AVISITN": [float(row[3]) for row in ADVS_ROWS],
        "ADT": pa.array([datetime.date(2014, 1, 1) + datetime.timedelta(days=7 * row[3])
                         for row in ADVS_ROWS], pa.date32()),
        "AVAL": [row[4] for row in ADVS_ROWS],
        "BASE": pa.array([None] * count, pa.float64()),
        "CHG": pa.array([None] * count, pa.float64()),
        "ABLFL": ["Y" if row[3] == 0 else "" for row in ADVS_ROWS],
        "ANL01FL": ["Y" if row[3] != 99 else "" for row in ADVS_ROWS],
        "VSSEQ": [float(number) for number in range(1, count + 1)],
    })
    upstream = runner.SpecPlan("ADVS", "advs", {}, {}, {}, (), advs)
    plans = runner.run_project(folder, "gold/adam/project.yaml", "inputs/data/sdtm",
                               upstream=[upstream])
    assert [plan.name for plan in plans] == ["ADVSEOT"]
    return plans[0].table.to_pydict()


def flagged(made: dict[str, list]) -> set[tuple]:
    return {(made["USUBJID"][at], made["PARAMCD"][at], made["ATPTN"][at], made["AVISITN"][at])
            for at, flag in enumerate(made["AENTMTFL"]) if flag == "Y"}


def test_advseot_flags_the_last_visit_on_or_before_week_24(root, tmp_path):
    made = advseot(root, tmp_path)
    assert list(made) == ["STUDYID", "USUBJID", "SAFFL", "TRTA", "TRTAN", "PARAMCD", "PARAM",
                          "ATPTN", "ATPT", "AVISIT", "AVISITN", "ADT", "AVAL", "BASE", "CHG",
                          "ABLFL", "ANL01FL", "VSSEQ", "AENTMTFL"]
    assert len(made["USUBJID"]) == len(ADVS_ROWS)  # every record of ADVS, none added
    assert flagged(made) == ENDS
    assert set(made["AENTMTFL"]) == {"Y", ""}


@pytest.mark.parametrize("plant", ["up to Week 26", "a visit without a value",
                                   "the first visit", "from the baseline"])
def test_advseot_with_a_planted_defect(root, tmp_path, plant):
    """S1's lying blood pressure at Week 26 (it must stay on Week 24); S1's weight without
    a value at Week 24 (it must go to Week 16); the first visit in place of the last; the
    baseline taken too (S3, with a baseline only, must have no end of treatment)."""
    spec = (root / KIT / "gold" / "adam" / "advseot.yaml").read_text(encoding="ascii")
    if plant == "up to Week 26":
        planted = spec.replace("ADVS.AVISITN <= 24", "ADVS.AVISITN <= 26")
    elif plant == "a visit without a value":
        planted = spec.replace(" AND ADVS.AVAL IS NOT NULL", "")
    elif plant == "from the baseline":
        planted = spec.replace("ADVS.AVISITN >= 2 AND ", "")
    else:
        planted = spec.replace("        direction: desc\n", "")
    assert planted != spec
    assert flagged(advseot(root, tmp_path, planted)) != ENDS


# ---- the kit ----------------------------------------------------------------------------


def test_the_kit_builds_the_four_tables_from_their_pages(root):
    kit = kits.load_kit(root, gates.PILOT)
    spec = next(spec for spec in kit.results if spec.id == "csr-real-4c")
    assert spec.ars == "gold/events/csr-real-4c.json"
    shown = {display.output: display for display in spec.displays}
    assert sorted(shown) == list(OUTPUTS)
    pages = {name: (display.reference.table, display.reference.page, display.reference.last)
             for name, display in shown.items()}
    assert pages == {"Out14-3-10": ("14-3.10", 58, None), "Out14-7-01": ("14-7.01", 139, 143),
                     "Out14-7-02": ("14-7.02", 144, 147), "Out14-7-03": ("14-7.03", 148, None)}
    assert "gold/decisions/csr-real-4c.jsonl" in kit.decisions
    assert kit.own_project is not None and "gold/adam/advseot.yaml" in kit.own_project.specs


# ---- the exceptions file --------------------------------------------------------------

EXCEPTIONS = "gold/exceptions/csr-real-4c.yaml"
# The decision of each output's display, which every cell entry cites (other_pattern).
DISPLAYS = {"Out14-3-10": "custom:r4c-adas-display", "Out14-7-01": "custom:r4c-vs-display",
            "Out14-7-02": "custom:r4c-vs-display", "Out14-7-03": "custom:r4c-vs-display"}


@pytest.fixture(scope="module")
def exceptions(root) -> dict:
    return yaml.safe_load((root / KIT / EXCEPTIONS).read_text(encoding="ascii"))


def uncited(exceptions: dict, records: list[dict]) -> list[str]:
    """The decisions the entries of the file name that are no record of the part."""
    known = {record["id"] for record in records}
    named = [entry["decision"] for entries in (exceptions.get("cells") or {}).values()
             for entry in entries]
    named += [entry["decision"] for entry in (exceptions.get("rows") or {}).values()]
    named += [entry["decision"] for entries in (exceptions.get("texts") or {}).values()
              for entry in entries]
    return sorted(set(named) - known)


def misclassed(cells: dict) -> list[str]:
    """The cell entries whose class, decision or kind of proof is not rule_choice, the
    display decision of their output and other_pattern."""
    return [entry["cell"] for output, entries in cells.items() for entry in entries
            if (entry["class"], entry["decision"], entry["proof"]["kind"]) != (
                "rule_choice", DISPLAYS[output], "other_pattern")]


def test_the_entries_cite_the_records_of_the_part(root, exceptions, records):
    folder, files = root / KIT, [EXCEPTIONS]
    cells = kitexceptions.cells(folder, files)
    assert sorted(cells) == list(OUTPUTS)
    assert kitexceptions.rows(folder, files) == {}
    assert misclassed(cells) == []
    assert uncited(exceptions, records) == []


@pytest.mark.parametrize("plant", ["class", "decision", "kind"])
def test_an_entry_of_another_class_decision_or_proof_is_found(root, plant):
    cells = copy.deepcopy(kitexceptions.cells(root / KIT, [EXCEPTIONS]))
    entry = cells["Out14-7-02"][0]
    if plant == "class":
        entry["class"] = "method_not_in_registry"
    elif plant == "decision":
        entry["decision"] = "custom:r4c-adas-display"
    else:
        entry["proof"]["kind"] = "quoted"
    assert misclassed(cells) == [entry["cell"]]


def test_an_entry_citing_no_record_is_found(exceptions, records):
    planted = copy.deepcopy(exceptions)
    planted["cells"]["Out14-7-03"][0]["decision"] = "custom:r4c-nowhere"
    assert uncited(planted, records) == ["custom:r4c-nowhere"]


# ---- the tables on the pilot's data, against the CSR ----------------------------------
# The pilot's data from the fetch cache: the reference ADSL, ADQSADAS and ADVS (the build's
# own, equal to them: P2), ADVSEOT built by our project from ADVS; the CSR's pages and the
# SAP's. Without the cache or poppler's pdftotext the tests are skipped; under
# SPECFIRST_STRICT=1 (a gate) they fail. Each grid goes through the two comparisons of
# `specfirst check`: the event's list of contents against the order the grid shows the
# analyses in (`grid.compare_reference`), and the CSR with the entries of the exceptions
# file (`build.csr_against`; the kit's cell entries handed over, as the check does).

PILOT_FILES = {"ADSL": "gold/reference/adam/adsl.parquet",
               "ADQSADAS": "gold/reference/adam/adqsadas.parquet",
               "ADVS": "gold/reference/adam/advs.parquet", "CSR": "gold/reference/csr/CSR.pdf",
               "SAP": "inputs/docs/sap.pdf"}
# Per output: cells, cells that differ, rows moved by another order, runs of equal rank
# in the CSR's order, lines of the CSR that go on with a label. No row is moved: the
# visits, times and arms stand in the CSR's order.
COMPARED = {"Out14-3-10": (286, 231, 0, 0, 0), "Out14-7-01": (826, 162, 0, 0, 9),
            "Out14-7-02": (637, 108, 0, 0, 9), "Out14-7-03": (154, 30, 0, 0, 1)}


def _missing(why: str) -> None:
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(why)
    pytest.skip(why)


@pytest.fixture(scope="module")
def pilot(root, tmp_path_factory) -> dict:
    kit = kits.load_kit(root, gates.PILOT)
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    pinned = {entry.path: entry for entry in kit.files}
    found = {}
    for name, path in PILOT_FILES.items():
        entry = pinned[path]
        found[name] = cache_dir(root) / entry.source / entry.origin
        if not found[name].is_file():
            _missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
    folder = tmp_path_factory.mktemp("pilot")
    (folder / "gold" / "adam").mkdir(parents=True)
    (folder / "inputs" / "data" / "sdtm").mkdir(parents=True)
    # The project lists ADCM too; the runner leaves out a listed spec whose file is not here.
    for name in ("project.yaml", "advseot.yaml"):
        shutil.copy(root / KIT / "gold" / "adam" / name, folder / "gold" / "adam" / name)
    advs = runner.SpecPlan("ADVS", "advs", {}, {}, {}, (), pq.read_table(found["ADVS"]))
    adam = folder / "adam"
    adam.mkdir()
    shutil.copy(found["ADSL"], adam / "adsl.parquet")
    shutil.copy(found["ADQSADAS"], adam / "adqsadas.parquet")
    (made,) = runner.run_project(folder, "gold/adam/project.yaml", "inputs/data/sdtm",
                                 upstream=[advs])
    pq.write_table(made.table, adam / "advseot.parquet")
    spec = next(spec for spec in kit.results if spec.id == "csr-real-4c")
    event = ars.index(json.loads((root / EVENT).read_text(encoding="utf-8")))
    known = registries.load(root)
    data = ard.load_tables(adam, ars.columns(event, spec.subject_key))
    rows = {row["id"]: row for row in ard.run(event, known, ars.bind(event, known, spec.binding),
                                              data)}
    records = {}
    for name in kit.decisions:
        records.update({record["id"]: record for record in decisions.load(root / KIT / name)})
    files = [EXCEPTIONS]
    return {"kit": kit, "spec": spec, "event": event, "rows": rows, "records": records,
            "catalogue": accepted.load(root, kit.accepted or accepted.DEFAULT),
            "tables": {display.output: references.read(found["CSR"], display.reference)
                       for display in spec.displays},
            "cells": kitexceptions.cells(root / KIT, files),
            "texts": kitexceptions.texts(root / KIT, files),
            "pages": lambda doc, number: csrparse.page_text(found[doc.upper()], number)}


def compared(pilot: dict, layout: dict, output: str, event: ars.Event | None = None,
             cells: dict | None = None) -> tuple:
    """The two comparisons of `specfirst check` on one grid: the problems of the event's
    list of contents against the grid's order, and the comparison with the CSR."""
    event = event or pilot["event"]
    cells = pilot["cells"] if cells is None else cells
    parsed = layouts.parse(layout)
    made = grid.build(event, parsed, pilot["rows"])
    listed = grid.compare_reference(event, parsed, made, pilot["rows"], {}).problems
    against = build.csr_against(
        made, pilot["tables"][output], event, parsed, pilot["rows"], cells.get(output, []),
        pilot["records"], pilot["texts"].get(output, []), pilot["catalogue"], set(), None,
        pilot["pages"], kit_cells=cells)
    return listed, against


@pytest.mark.parametrize("output", OUTPUTS)
def test_the_grids_of_the_pilot_hold_against_the_csr(pilot, layout_data, output):
    listed, against = compared(pilot, layout_data[output], output)
    assert listed == []
    assert against.problems == []
    assert (against.cells, len(against.differing), against.reordered, against.ties,
            against.continued) == COMPARED[output]
    assert set(against.classified) == set(against.differing)
    differing = [text.part for text in against.texts if text.verdict.status == "differs"]
    assert sorted(against.texts_classified) == sorted(differing)


def test_a_list_of_contents_in_another_order_is_found(pilot, event_data, layout_data):
    planted = copy.deepcopy(event_data)
    entry = next(item for item in planted["mainListOfContents"]["contentsList"]["listItems"]
                 if item.get("outputId") == "Out14-3-10")
    items = entry["sublist"]["listItems"]
    items[0], items[1] = items[1], items[0]
    listed, _ = compared(pilot, layout_data["Out14-3-10"], "Out14-3-10", ars.index(planted))
    assert listed != []


@pytest.mark.parametrize("plant, output", [
    ("a cell entry dropped", "Out14-7-03"), ("the template's decimals", "Out14-3-10"),
    ("the minimum without a decimal", "Out14-7-01"),
    ("an entry for a cell that does not differ", "Out14-7-02")])
def test_a_planted_defect_of_the_exceptions_is_found(pilot, layout_data, plant, output):
    cells = copy.deepcopy(pilot["cells"])
    entries = cells[output]
    if plant == "a cell entry dropped":
        entries.pop()
    elif plant == "the template's decimals":  # a mean shown as the template shows it
        entry = next(entry for entry in entries if "mean" in entry["proof"]["patterns"])
        entry["proof"]["patterns"]["mean"] = "X.XX"
    elif plant == "the minimum without a decimal":
        entry = next(entry for entry in entries if "min" in entry["proof"]["patterns"])
        entry["proof"]["patterns"]["min"] = "X"
    else:  # the n of the first row of statistics, which equals the CSR's
        first = entries[0]["cell"].rsplit("/", 1)[0]
        entries.append({**copy.deepcopy(entries[0]), "cell": f"{first}/c2"})
    _, against = compared(pilot, layout_data[output], output, cells=cells)
    assert against.problems != []
