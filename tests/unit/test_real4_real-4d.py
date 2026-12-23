"""real-4d without R: CSR Tables 14-6.01 to 14-6.04 of the pilot, the laboratory tables, from
the kit's own files (ADR-044); the last section also reads the pilot's data, documents and
CSR from the fetch cache, and is skipped without it.

The files are those of kits/cdiscpilot01: the reporting event gold/events/csr-real-4d.json,
the layouts gold/layout/Out14-6-01.yaml to Out14-6-04.yaml, the decision records
gold/decisions/csr-real-4d.jsonl and the exceptions gold/exceptions/csr-real-4d.yaml. The
data are invented: six subjects, two in each arm, one of them outside the safety set, a few
laboratory records of one chemistry and one hematology parameter, of the change from the
previous visit of the chemistry one (_ALT, Table 14-6.03) and of a parameter of cell
morphology. The flags ANL01FL and the categories of the normal range (LBNRIND) of Table
14-6.02 are set apart (FLAGS). The expected grids, the p-values too, are worked out by hand.
Every check also fails on a defect planted in a copy of a kit file (R5).

    ADSL   S1, S2 Placebo; S3, S4 Xanomeline Low Dose; S5, S6 Xanomeline High Dose. S6 is
           not in the safety set: N is 2, 2 and 1. S2's planned arm is the low dose.
    ADLBC  alanine aminotransferase (ALT): baseline, Week 2, Week 4 and the end of
           treatment; S1 also has an unscheduled value, and a value of the parameter of the
           change from the previous visit (_ALT). S2 is high at baseline, S4 has no
           baseline, S5's category at Week 2 is missing, S1's value at Week 4 is missing
           and its category is not.
    ADLBH  hemoglobin (HGB): baseline and Week 2; S5 has no baseline. A value of a
           parameter of cell morphology (ANISO).
"""

from __future__ import annotations

import copy
import json
import os
import shutil

import pyarrow as pa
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
)
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from specfirst.paths import cache_dir

KIT = "kits/cdiscpilot01"
EVENT = f"{KIT}/gold/events/csr-real-4d.json"
FREQUENCIES = ("Out14-6-02", "Out14-6-03")
EVERY = ("Out14-6-01", "Out14-6-02", "Out14-6-03", "Out14-6-04")
PBO, LOW, HIGH = "Placebo", "Xanomeline Low Dose", "Xanomeline High Dose"
ALT, HGB = "ALANINE AMINOTRANSFERASE", "HEMOGLOBIN"
# The parameters A to Z by the label the CSR prints (custom:r4d-lab-order).
CHEMISTRY = [ALT, "ALBUMIN", "ALKALINE PHOSPHATASE", "ASPARTATE AMINOTRANSFERASE", "BILIRUBIN",
             "CALCIUM", "CHLORIDE", "CHOLESTEROL", "CREATINE KINASE", "CREATININE",
             "GAMMA GLUTAMYL TRANSFERASE", "GLUCOSE", "PHOSPHATE", "POTASSIUM", "PROTEIN",
             "SODIUM", "URATE", "UREA NITROGEN"]
HEMATOLOGY = ["BASOPHILS", "EOSINOPHILS", "ERY. MEAN CORPUSCULAR HB CONCENTRATION",
              "ERY. MEAN CORPUSCULAR HEMOGLOBIN", "ERY. MEAN CORPUSCULAR VOLUME", "ERYTHROCYTES",
              "HEMATOCRIT", HGB, "LEUKOCYTES", "LYMPHOCYTES", "MONOCYTES", "PLATELET"]
# Tables 14-6.02 and 14-6.03: the parameters in the order of their test codes (sodium's
# is NA; custom:r4d-lab-order).
CHEMISTRY_CODES = ["ALBUMIN", "ALKALINE PHOSPHATASE", ALT, "ASPARTATE AMINOTRANSFERASE",
                   "BILIRUBIN", "UREA NITROGEN", "CALCIUM", "CHOLESTEROL", "CREATINE KINASE",
                   "CHLORIDE", "CREATININE", "GAMMA GLUTAMYL TRANSFERASE", "GLUCOSE",
                   "POTASSIUM", "SODIUM", "PHOSPHATE", "PROTEIN", "URATE"]
HEMATOLOGY_CODES = ["BASOPHILS", "EOSINOPHILS", "HEMATOCRIT", HGB, "LYMPHOCYTES",
                    "ERY. MEAN CORPUSCULAR HEMOGLOBIN", "ERY. MEAN CORPUSCULAR HB CONCENTRATION",
                    "ERY. MEAN CORPUSCULAR VOLUME", "MONOCYTES", "PLATELET", "ERYTHROCYTES",
                    "LEUKOCYTES"]
VISITS = ["Bsln", "Wk 2", "Wk 4", "Wk 6", "Wk 8", "Wk 12", "Wk 16", "Wk 20", "Wk 24", "Wk 26",
          "End[1]"]
WEEKS = ["2", "4", "6", "8", "12", "16", "20", "24", "26"]

ADSL = {
    "USUBJID": [f"S{n}" for n in range(1, 7)],
    "TRT01A": [PBO, PBO, LOW, LOW, HIGH, HIGH],
    "TRT01P": [PBO, LOW, LOW, LOW, HIGH, HIGH],
    "SAFFL": ["Y"] * 5 + ["N"],
}
N = None
# USUBJID, PARAMCD, AVISITN, AVAL, CHG, BNRIND, ANRIND
LBC = [
    ("S1", "ALT", 0.0, 10.0, N, "N", "N"), ("S2", "ALT", 0.0, 20.0, N, "H", "H"),
    ("S3", "ALT", 0.0, 30.0, N, "N", "N"), ("S5", "ALT", 0.0, 40.0, N, "N", "N"),
    ("S6", "ALT", 0.0, 50.0, N, "N", "N"),
    ("S1", "ALT", 2.0, 12.0, 2.0, "N", "N"), ("S2", "ALT", 2.0, 17.98, -2.02, "H", "H"),
    ("S3", "ALT", 2.0, 33.0, 3.0, "N", "H"), ("S4", "ALT", 2.0, 25.0, N, "", "N"),
    ("S5", "ALT", 2.0, 41.0, 1.0, "N", ""), ("S6", "ALT", 2.0, 55.0, 5.0, "N", "H"),
    ("S1", "ALT", 4.0, N, N, "N", "L"), ("S1", "ALT", N, 99.0, 89.0, "N", "H"),
    ("S1", "ALT", 99.0, 12.0, 2.0, "N", "N"), ("S2", "ALT", 99.0, 17.98, -2.02, "H", "H"),
    ("S3", "ALT", 99.0, 33.0, 3.0, "N", "H"), ("S5", "ALT", 99.0, 41.0, 1.0, "N", ""),
    ("S1", "_ALT", 2.0, 0.5, N, "", "N"), ("S2", "_ALT", 4.0, 1.0, N, "", "H"),
    ("S3", "_ALT", 2.0, -0.5, N, "", "L"), ("S3", "_ALT", 4.0, 2.0, N, "", "H"),
    ("S5", "_ALT", 2.0, 0.0, N, "", ""), ("S6", "_ALT", 2.0, 0.0, N, "", "H"),
    ("S5", "_ALT", 99.0, 3.0, N, "", "H"),
]
LBH = [
    ("S1", "HGB", 0.0, 8.0, N, "N", "N"), ("S3", "HGB", 0.0, 7.5, N, "N", "N"),
    ("S1", "HGB", 2.0, 8.25, 0.25, "N", "N"), ("S3", "HGB", 2.0, 7.25, -0.25, "N", "L"),
    ("S5", "HGB", 2.0, 9.0, N, "", "N"), ("S1", "ANISO", 2.0, 1.0, N, "", "N"),
]
# The records flagged ANL01FL and the category of the normal range (LBNRIND), by subject,
# parameter and visit; every other record has neither. S1's flagged copy at the end of
# treatment (AVISITN 99) is invented low, and so is its record of Week 4, which is not
# flagged; S5's flagged copy of _ALT at the end of treatment is invented high.
FLAGS = {
    ("S1", "ALT", 2.0): ("Y", "NORMAL"), ("S1", "ALT", 4.0): ("", "LOW"),
    ("S1", "ALT", 99.0): ("Y", "LOW"), ("S2", "ALT", 2.0): ("Y", "HIGH"),
    ("S3", "ALT", 2.0): ("Y", "HIGH"), ("S4", "ALT", 2.0): ("Y", ""),
    ("S5", "ALT", 2.0): ("Y", "NORMAL"), ("S6", "ALT", 2.0): ("Y", "HIGH"),
    ("S1", "_ALT", 2.0): ("Y", ""), ("S2", "_ALT", 4.0): ("Y", ""),
    ("S3", "_ALT", 2.0): ("Y", ""), ("S5", "_ALT", 2.0): ("Y", ""),
    ("S6", "_ALT", 2.0): ("Y", ""), ("S5", "_ALT", 99.0): ("Y", ""),
    ("S1", "HGB", 2.0): ("Y", "NORMAL"), ("S3", "HGB", 2.0): ("Y", "LOW"),
    ("S5", "HGB", 2.0): ("Y", "NORMAL"), ("S1", "ANISO", 2.0): ("Y", "ABNORMAL"),
}
COLUMNS = ("USUBJID", "PARAMCD", "AVISITN", "AVAL", "CHG", "BNRIND", "ANRIND", "ANL01FL",
           "LBNRIND")


def lab(records: list[tuple], flags: dict) -> dict[str, list]:
    full = [(*record, *flags.get(record[:3], ("", ""))) for record in records]
    return {name: [record[at] for record in full] for at, name in enumerate(COLUMNS)}


def tables(flags: dict = FLAGS) -> dict[str, ard.Table]:
    return {name: ard.table_from_arrow(name, pa.table(data))
            for name, data in (("ADSL", ADSL), ("ADLBC", lab(LBC, flags)),
                               ("ADLBH", lab(LBH, flags)))}


# The grids, worked out by hand: (section, label, cells) of every body row, each cell
# without its blanks (they carry no number). Table 14-6.01, per arm N, the mean (SD) of the
# value and of the change from baseline; an SD of one value is missing and shows nothing,
# and so does a mean of none. ALT at baseline: placebo 10 and 20 (mean 15.0, SD 7.07), low
# dose 30, high dose 40 (S6 is not in the safety set). Week 2: placebo 12 and 17.98 (14.99,
# SD 4.23), changes 2 and -2.02 (mean -0.01, shown 0.0: display.pattern drops the sign of a
# value that rounds to zero; SD 2.84); low dose 33 and 25 (29.0, SD 5.66; S4 has no
# baseline, so one change, 3); high dose 41, change 1. Week 4: S1's value is missing. The
# end of treatment: S1's and S2's values of Week 2, S3's, S5's. S1's unscheduled value and
# _ALT count nowhere. HGB: placebo 8 and 8.25 (change 0.25, shown 0.3, half away from
# zero); low dose 7.5 and 7.25 (change -0.25); high dose S5's 9 at Week 2 without baseline.
NONE = ["0", "()", "()"]
NONE_BSLN = ["0", "()", ""]
TABLE_6_01_DATA = {
    ("CHEMISTRY", ALT): {
        "Bsln": ["2", "15.0(7.07)", "", "1", "30.0()", "", "1", "40.0()", ""],
        "Wk 2": ["2", "15.0(4.23)", "0.0(2.84)", "2", "29.0(5.66)", "3.0()", "1", "41.0()",
                 "1.0()"],
        "End[1]": ["2", "15.0(4.23)", "0.0(2.84)", "1", "33.0()", "3.0()", "1", "41.0()",
                   "1.0()"]},
    ("HEMATOLOGY", HGB): {
        "Bsln": ["1", "8.0()", "", "1", "7.5()", "", "0", "()", ""],
        "Wk 2": ["1", "8.3()", "0.3()", "1", "7.3()", "-0.3()", "1", "9.0()", "()"]},
}


def table_6_01() -> list[tuple[str, str, list[str]]]:
    rows = []
    for section, params in (("CHEMISTRY", CHEMISTRY), ("HEMATOLOGY", HEMATOLOGY)):
        for param in params:
            rows.append((section, param, [""] * 9))
            given = TABLE_6_01_DATA.get((section, param), {})
            rows += [(section, visit, given.get(visit, NONE_BSLN * 3 if visit == "Bsln"
                                                else NONE * 3)) for visit in VISITS]
    return rows


# Table 14-6.04, per arm the subjects normal and high at baseline; per parameter and week a
# row n, the subjects with a category that week, and a row per category reached in some
# column (normal, high, low), each count with its percent of n; a count of 0 alone. ALT,
# Week 2: S1 normal at baseline and normal; S2 high and high; S3 normal and high; S4 has no
# baseline and S5 no category, so neither counts. Week 4: S1's category is low, its value
# missing. HGB, Week 2: S1 normal and normal, S3 normal and low; S5 has no baseline.
TABLE_6_04_DATA = {
    ("CHEMISTRY", ALT): {
        "2": [("n", ["1", "1", "1", "0", "0", "0"]),
              ("Normal", ["1(100%)", "0", "0", "0", "0", "0"]),
              ("High", ["0", "1(100%)", "1(100%)", "0", "0", "0"])],
        "4": [("n", ["1", "0", "0", "0", "0", "0"]),
              ("Low", ["1(100%)", "0", "0", "0", "0", "0"])]},
    ("HEMATOLOGY", HGB): {
        "2": [("n", ["1", "0", "1", "0", "0", "0"]),
              ("Normal", ["1(100%)", "0", "0", "0", "0", "0"]),
              ("Low", ["0", "0", "1(100%)", "0", "0", "0"])]},
}


def table_6_04() -> list[tuple[str, str, list[str]]]:
    rows = []
    for section, params in (("CHEMISTRY", CHEMISTRY), ("HEMATOLOGY", HEMATOLOGY)):
        for param in params:
            rows.append((section, param, [""] * 6))
            given = TABLE_6_04_DATA.get((section, param), {})
            for week in WEEKS:
                rows.append((section, week, [""] * 6))
                rows += [(section, label, cells) for label, cells in
                         given.get(week, [("n", ["0"] * 6)])]
    return rows


# Tables 14-6.02 and 14-6.03, per arm the subjects of each category of the range (low,
# normal, high), each count with its percent of the subjects of the arm with a category,
# also a count of 0; a parameter
# without a subject with a category shows no percent. 14-6.02, ALT: the category of the
# normal range of the flagged record of Weeks 2 to 24: placebo S1 normal, S2 high; low
# dose S3 high, S4 none; high dose S5 normal (S6 is not in the safety set). S1's record of
# Week 4 is not flagged and its flagged copy at the end of treatment is outside the weeks.
# HGB: S1 normal, S3 low, S5 normal. 14-6.03, ALT: the category of the change from the
# previous visit of the flagged record of _ALT: placebo S1 normal (Week 2), S2 high (Week
# 4); low dose S3 low (its high value of Week 4 is not flagged); high dose S5 none.
# The last column, Fisher's exact test of the arms by the category, of the arms and
# categories with subjects. ALT of 14-6.02, the table placebo (normal 1, high 1), low dose
# (0, 1), high dose (1, 0): its four tables with these margins have the probabilities 1/6,
# 1/3, 1/3 and 1/6, the observed one 1/3, so p = 1. HGB of 14-6.02 (three tables of 1/3)
# and ALT of 14-6.03 (three tables of 1/3) give 1 too. A parameter without subjects has
# no p-value: the cell is empty.
EMPTY = ["0(%)"] * 9 + [""]
TABLE_6_02_DATA = {
    ("CHEMISTRY", ALT): ["0(0%)", "1(50%)", "1(50%)", "0(0%)", "0(0%)", "1(100%)",
                         "0(0%)", "1(100%)", "0(0%)", "1.000"],
    ("HEMATOLOGY", HGB): ["0(0%)", "1(100%)", "0(0%)", "1(100%)", "0(0%)", "0(0%)",
                          "0(0%)", "1(100%)", "0(0%)", "1.000"]}
TABLE_6_03_DATA = {
    ("CHEMISTRY", ALT): ["0(0%)", "1(50%)", "1(50%)", "1(100%)", "0(0%)", "0(0%)",
                         "0(%)", "0(%)", "0(%)", "1.000"]}


def frequencies(given: dict) -> list[tuple[str, str, list[str]]]:
    return [(section, param, given.get((section, param), EMPTY))
            for section, params in (("CHEMISTRY", CHEMISTRY_CODES),
                                    ("HEMATOLOGY", HEMATOLOGY_CODES)) for param in params]


ARMS_N = ["(N=2)", "", "", "(N=2)", "", "", "(N=1)", "", "", ""]
HEADERS = {"Out14-6-01": ("Visit", [""] * 9), "Out14-6-02": ("", ARMS_N),
           "Out14-6-03": ("", ARMS_N),
           "Out14-6-04": ("Week Shift to", ["(N=2)", "", "(N=2)", "", "(N=1)", ""])}
EXPECTED = {"Out14-6-01": table_6_01(), "Out14-6-02": frequencies(TABLE_6_02_DATA),
            "Out14-6-03": frequencies(TABLE_6_03_DATA), "Out14-6-04": table_6_04()}


def squeezed(text: str) -> str:
    return "".join(text.split())


@pytest.fixture(scope="module")
def event_data(root) -> dict:
    return json.loads((root / EVENT).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def layout_data(root) -> dict[str, dict]:
    return {name: yaml.safe_load((root / KIT / "gold" / "layout" / f"{name}.yaml").read_text(
        encoding="utf-8")) for name in EVERY}


def made(root, data: dict, layout: dict, flags: dict = FLAGS) -> dict:
    """A layout's grid, the Python engine run on the invented data."""
    event = ars.index(data)
    assert event.problems == [], event.problems
    known = registries.load(root)
    rows = {row["id"]: row for row in ard.run(event, known, ars.bind(event, known, {}),
                                              tables(flags))}
    parsed = layouts.parse(layout)
    assert layouts.problems(parsed, event) == []
    return grid.build(event, parsed, rows)


def body(built: dict) -> list[tuple[str, str, list[str]]]:
    return [(row.get("section"), row["label"], [squeezed(cell["text"]) for cell in row["cells"]])
            for row in built["rows"] if row.get("section") != layouts.HEADER_SECTION]


def header(built: dict) -> tuple[str, list[str]]:
    (row,) = [row for row in built["rows"] if row.get("section") == layouts.HEADER_SECTION]
    return row["label"], [squeezed(cell["text"]) for cell in row["cells"]]


def built(root, data: dict, layout: dict) -> list[tuple[str, str, list[str]]]:
    return body(made(root, data, layout))


@pytest.mark.parametrize("output", EVERY)
def test_the_event_and_the_layouts_give_the_tables(root, event_data, layout_data, output):
    grid_made = made(root, event_data, layout_data[output])
    assert header(grid_made) == HEADERS[output]
    found = body(grid_made)
    assert len(found) == len(EXPECTED[output])
    assert found == EXPECTED[output]
    assert grid.grid_problems(grid_made, root) == []


def test_the_columns_of_the_tables(root, event_data, layout_data):
    labels = {name: [(column.get("spanner"), column["label"]) for column in
                     made(root, event_data, layout_data[name])["columns"]] for name in EVERY}
    assert labels["Out14-6-01"] == [
        (arm, item) for arm in ("Placebo", "Xanomeline Low", "Xanomeline High")
        for item in ("N", "Mean (SD)", "Change from Bsln Mean (SD)")]
    assert labels["Out14-6-04"] == [
        (arm, item) for arm in ("Placebo", "Xan. Low", "Xan. High")
        for item in ("Normal at Baseline", "High at Baseline")]
    for name in FREQUENCIES:
        assert labels[name] == [(arm, item) for arm in ("Placebo", "Xan. Low", "Xan. High")
                                for item in ("Low", "Normal", "High")] + [(None, "p-val [1]")]


# S2 normal and S4 high: a table of ALT whose p-value is below 1.
BELOW_ONE = {**FLAGS, ("S2", "ALT", 2.0): ("Y", "NORMAL"), ("S4", "ALT", 2.0): ("Y", "HIGH")}


def test_a_p_value_below_one(root, event_data, layout_data):
    """The table placebo (normal 2, high 0), low dose (0, 2), high dose (1, 0) has five
    tables with its margins, of the probabilities 0.1, 0.1, 0.4, 0.2 and 0.2 (placebo's high
    count 2, 0, 1, 1, 0); the observed one is 0.1, so p = 0.2."""
    found = body(made(root, event_data, layout_data["Out14-6-02"], BELOW_ONE))
    assert found[CHEMISTRY_CODES.index(ALT)] == ("CHEMISTRY", ALT, [
        "0(0%)", "2(100%)", "0(0%)", "0(0%)", "0(0%)", "2(100%)", "0(0%)", "1(100%)",
        "0(0%)", "0.200"])


@pytest.mark.parametrize("plant", ["the Fisher test by the category at baseline",
                                   "the Fisher test not split by parameter"])
def test_a_planted_defect_of_the_fisher_test_is_found(root, event_data, layout_data, plant):
    """By the category at baseline the table is placebo (normal 1, high 1), low dose (1, 0),
    high dose (1, 0) (S4 has none), whose p-value is 1; not split by parameter, the analysis
    no longer gives one result per row of the block."""
    changed, layout = plant_event(event_data, plant), layout_data["Out14-6-02"]
    problems = layouts.problems(layouts.parse(layout), ars.index(changed))
    if plant == "the Fisher test not split by parameter" and problems:
        return
    assert problems == []
    found = body(made(root, changed, layout, BELOW_ONE))
    assert found[CHEMISTRY_CODES.index(ALT)][2][-1] != "0.200"


def _subset(data: dict, subset_id: str) -> dict:
    return next(item for item in data["dataSubsets"] if item["id"] == subset_id)


def _clauses(subset: dict) -> list[dict]:
    return subset["compoundExpression"]["whereClauses"]


def plant_event(data: dict, plant: str) -> dict:
    changed = copy.deepcopy(data)
    analyses = {item["id"]: item for item in changed["analyses"]}
    if plant == "every subject, not only the safety set":
        for analysis in changed["analyses"]:
            analysis.pop("analysisSetId")
    elif plant == "the planned arm":
        arms = next(item for item in changed["analysisGroupings"]
                    if item["id"] == "AnlsGrouping_TRT01A")
        arms["groupingVariable"] = "TRT01P"
        for group in arms["groups"]:
            group["condition"]["variable"] = "TRT01P"
    elif plant == "the value for the change":
        analyses["An_LBC_CHG"]["variable"] = "AVAL"
    elif plant == "the baseline of another visit":
        visits = next(item for item in changed["analysisGroupings"]
                      if item["id"] == "AnlsGrouping_LBC_AVISIT")
        visits["groups"][0]["condition"]["value"] = ["2"]
    elif plant == "subjects without a baseline category":
        subset = _subset(changed, "DS_LBC_BN")
        subset.pop("compoundExpression")
        subset["condition"] = {"dataset": "ADLBC", "variable": "ANRIND", "comparator": "IN",
                               "value": ["L", "N", "H"]}
    elif plant == "records without a category in the row n":
        for name in ("DS_LBC_BN", "DS_LBC_BH"):
            subset = _subset(changed, name)
            subset["condition"] = _clauses(subset)[0]["condition"]
            subset.pop("compoundExpression")
    elif plant == "the category at baseline for that of the week":
        shifts = next(item for item in changed["analysisGroupings"]
                      if item["id"] == "AnlsGrouping_LBC_ANRIND")
        shifts["groupingVariable"] = "BNRIND"
        for group in shifts["groups"]:
            group["condition"]["variable"] = "BNRIND"
    elif plant == "every record, not only the flagged one":
        for name in ("DS_LBC_LBN", "DS_LBC_LBN_Low", "DS_LBC_LBN_Normal", "DS_LBC_LBN_High"):
            clauses = _clauses(_subset(changed, name))
            clauses[:] = [clause for clause in clauses
                          if clause["condition"]["variable"] != "ANL01FL"]
    elif plant == "the end of treatment too":
        for name in ("DS_LBC_LBN", "DS_LBC_LBN_Low", "DS_LBC_LBN_Normal", "DS_LBC_LBN_High"):
            clauses = _clauses(_subset(changed, name))
            clauses[:] = [clause for clause in clauses
                          if clause["condition"]["variable"] != "AVISITN"]
    elif plant == "the end of treatment of the change too":
        for name in ("DS_LBC_PRV", "DS_LBC_PRV_Low", "DS_LBC_PRV_Normal", "DS_LBC_PRV_High"):
            clauses = _clauses(_subset(changed, name))
            assert any(clause["condition"]["variable"] == "AVISITN" for clause in clauses)
            clauses[:] = [clause for clause in clauses
                          if clause["condition"]["variable"] != "AVISITN"]
    elif plant == "the Fisher test by the category at baseline":
        codes = {"LOW": "L", "NORMAL": "N", "HIGH": "H"}
        categories = next(item for item in changed["analysisGroupings"]
                          if item["id"] == "AnlsGrouping_LBC_LBN_CAT")
        categories["groupingVariable"] = "BNRIND"
        for group in categories["groups"]:
            group["condition"].update(variable="BNRIND", value=[
                codes[value] for value in group["condition"]["value"]])
    elif plant == "the Fisher test not split by parameter":
        fisher = analyses["An_LBC_LBN_Fisher"]
        fisher["orderedGroupings"] = [item for item in fisher["orderedGroupings"]
                                      if item["groupingId"] != "AnlsGrouping_LBC_LBN_PARAM"]
        for order, item in enumerate(fisher["orderedGroupings"], start=1):
            item["order"] = order
    elif plant == "the threshold range for the normal range":
        codes = {"LOW": "L", "NORMAL": "N", "HIGH": "H"}
        for name in ("DS_LBC_LBN", "DS_LBC_LBN_Low", "DS_LBC_LBN_Normal", "DS_LBC_LBN_High"):
            condition = _clauses(_subset(changed, name))[2]["condition"]
            condition.update(variable="ANRIND",
                             value=[codes[value] for value in condition["value"]])
    elif plant == "the parameters A to Z by label":
        params = next(item for item in changed["analysisGroupings"]
                      if item["id"] == "AnlsGrouping_LBC_LBN_PARAM")
        params["groups"].sort(key=lambda group: group["name"])
        for order, group in enumerate(params["groups"], start=1):
            group["order"] = order
    elif plant == "the percent of the safety set":
        for category in ("Low", "Normal", "High"):
            for item in analyses[f"An_LBC_LBN_{category}"]["referencedAnalysisOperations"]:
                if item["referencedOperationRelationshipId"].endswith("_DEN"):
                    item["analysisId"] = "An_SAF_N"
    elif plant == "the parameters of the normal range for the change":
        params = next(item for item in changed["analysisGroupings"]
                      if item["id"] == "AnlsGrouping_LBC_PRV_PARAM")
        for group in params["groups"]:
            group["condition"]["value"] = [group["condition"]["value"][0].lstrip("_")]
    else:
        raise AssertionError(plant)
    return changed


@pytest.mark.parametrize("plant, output", [
    ("every record, not only the flagged one", "Out14-6-02"),
    ("the end of treatment too", "Out14-6-02"),
    ("the threshold range for the normal range", "Out14-6-02"),
    ("the parameters A to Z by label", "Out14-6-02"),
    ("the percent of the safety set", "Out14-6-02"),
    ("the parameters of the normal range for the change", "Out14-6-03"),
    ("the end of treatment of the change too", "Out14-6-03"),
    ("every subject, not only the safety set", "Out14-6-03"),
    ("every subject, not only the safety set", "Out14-6-01"),
    ("every subject, not only the safety set", "Out14-6-04"),
    ("the planned arm", "Out14-6-01"),
    ("the value for the change", "Out14-6-01"),
    ("the baseline of another visit", "Out14-6-01"),
    ("subjects without a baseline category", "Out14-6-04"),
    ("records without a category in the row n", "Out14-6-04"),
    ("the category at baseline for that of the week", "Out14-6-04"),
])
def test_a_planted_defect_of_the_event_changes_a_table(root, event_data, layout_data, plant,
                                                       output):
    assert built(root, plant_event(event_data, plant), layout_data[output]) != EXPECTED[output]


def plant_layout(layout: dict, plant: str) -> dict:
    changed = copy.deepcopy(layout)
    blocks = [block for block in changed["rows"] if block["kind"] in ("group_rows", "groups")]
    if plant == "two decimals for the mean":
        for block in blocks:
            block["cells"]["value"]["parts"]["mean"]["pattern"] = "XX.XX"
    elif plant == "a change at baseline":
        for block in blocks:
            block.pop("skip")
    elif plant == "hematology first":
        changed["rows"][1:] = list(reversed(changed["rows"][1:]))
    elif plant == "every category":
        for block in blocks:
            block.pop("occurring")
    elif plant == "a count of 0 with its percent":
        for block in blocks:
            block.pop("zero")
    elif plant == "a percent with a decimal":
        for block in blocks:
            for item in block["cells"].values() if "cells" in block else [block]:
                item["parts"]["pct"]["pattern"] = "XXX.X"
    elif plant == "a count of 0 alone":
        for block in blocks:
            block["zero"] = {"part": "n", "cell": "{n}"}
    elif plant == "p-values with two decimals":
        for block in blocks:
            block["extra"]["p"]["parts"]["p"]["pattern"] = "X.XX"
    else:
        raise AssertionError(plant)
    return changed


@pytest.mark.parametrize("plant, output", [
    ("two decimals for the mean", "Out14-6-01"), ("a change at baseline", "Out14-6-01"),
    ("hematology first", "Out14-6-01"), ("every category", "Out14-6-04"),
    ("a count of 0 with its percent", "Out14-6-04"), ("a percent with a decimal", "Out14-6-04"),
    ("hematology first", "Out14-6-04"), ("a count of 0 alone", "Out14-6-02"),
    ("a percent with a decimal", "Out14-6-03"), ("hematology first", "Out14-6-02"),
    ("p-values with two decimals", "Out14-6-02"), ("p-values with two decimals", "Out14-6-03"),
])
def test_a_planted_defect_of_a_layout_changes_a_table(root, event_data, layout_data, plant,
                                                      output):
    planted = built(root, event_data, plant_layout(layout_data[output], plant))
    assert planted != EXPECTED[output]


# ---- the decision records -------------------------------------------------------------


ELEMENTS = ("analysisSets", "dataSubsets", "analysisGroupings", "methods", "analyses",
            "outputs")
# The records of the part; those no element needs alone and no entry of the exceptions
# file cites (the order, the texts, the display of 14-6.04) are held here by their IDs.
RECORDS = ("custom:r4d-lab-records", "custom:r4d-lab-baseline", "custom:r4d-lab-visits",
           "custom:r4d-lab-end", "custom:r4d-lab-shift", "custom:r4d-lab-display",
           "custom:r4d-shift-display", "custom:r4d-lab-order", "custom:r4d-lab-texts",
           "custom:r4d-freq-normal", "custom:r4d-freq-previous", "custom:r4d-freq-test",
           "custom:r4d-freq-display")


def record_problems(root, event_data: dict, records: list[dict]) -> list[str]:
    """The problems of the records against the event, but those of the efficacy records
    (PARAMETERS), which stand in another file of the kit; every element of the event that
    no record of the part binds; and every record of RECORDS that is missing."""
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
    return decisions.load(root / KIT / "gold" / "decisions" / "csr-real-4d.jsonl")


def test_every_quote_stands_in_its_document(root, records):
    """With the cache: each citation's quote is found in the kit's document it names (the
    SAP by poppler's text, the Define-XML as it is), blanks aside; a quote with one word
    added is not found."""
    kit = kits.load_kit(root, gates.PILOT)
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    pinned = {entry.path: entry for entry in kit.files}
    documents = {}
    for doc in kit.documents:
        if doc.id in {"sap", "define-adam"}:
            entry = pinned[doc.file]
            documents[doc.id] = cache_dir(root) / entry.source / entry.origin
            if not documents[doc.id].is_file():
                _missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
    quotes = decisions.Quotes(documents)
    cited = [(record["id"], citation) for record in records
             for citation in record.get("citations") or []]
    assert len(cited) == 37
    assert {citation["doc"] for _, citation in cited} == {"sap", "define-adam"}
    assert [(name, citation["quote"]) for name, citation in cited
            if not quotes.found(citation["doc"], citation["quote"])] == []
    for name, citation in cited[:1] + [item for item in cited
                                       if item[1]["doc"] == "define-adam"][:1]:
        first, rest = citation["quote"].split(" ", 1)
        assert not quotes.found(citation["doc"], f"{first} not {rest}"), name


def test_the_decision_records_fit_their_schema_and_bind_the_event(root, event_data, records):
    assert record_problems(root, event_data, records) == []
    assert all(record["id"].startswith("custom:") for record in records)
    assert all(record["statement"].endswith("(Recommended, pending SME review.)")
               for record in records)
    bound = {element for record in records for element in record["binds"]}
    assert {f"ars:{name}" for name in EVERY} <= bound


@pytest.mark.parametrize("plant", ["an element the event does not have", "a record twice",
                                   "stated without a citation", "the shifts' record dropped",
                                   "the record of the texts dropped"])
def test_a_planted_defect_of_a_record_is_found(root, event_data, records, plant):
    changed = copy.deepcopy(records)
    if plant == "an element the event does not have":
        changed[0]["binds"].append("ars:An_Nowhere")
    elif plant == "a record twice":
        changed.append(copy.deepcopy(changed[0]))
    elif plant == "stated without a citation":
        changed[0].pop("citations")
    else:  # the only record of the data subsets of 14-6.04; one no element needs alone
        gone = ("custom:r4d-lab-shift" if plant == "the shifts' record dropped"
                else "custom:r4d-lab-texts")
        changed = [record for record in changed if record["id"] != gone]
        assert len(changed) == len(records) - 1
    assert record_problems(root, event_data, changed) != []


# ---- the exceptions file --------------------------------------------------------------

EXCEPTIONS = "gold/exceptions/csr-real-4d.yaml"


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


def test_the_entries_cite_the_records_of_the_part(root, exceptions, records):
    folder, files = root / KIT, [EXCEPTIONS]
    cells = kitexceptions.cells(folder, files)
    assert sorted(cells) == ["Out14-6-01", "Out14-6-02", "Out14-6-03"]  # 14-6.04: none
    assert {entry["decision"] for entry in cells["Out14-6-01"]} == {"custom:r4d-lab-display"}
    kinds = [entry["proof"]["kind"] for entry in cells["Out14-6-01"]]
    assert (kinds.count("other_build"), kinds.count("half_in_floating_error")) == (182, 1)
    for name in FREQUENCIES:
        assert {entry["decision"] for entry in cells[name]} == {"custom:r4d-freq-display"}
        assert {entry["proof"]["template"] for entry in cells[name]} == {"{n}"}
    assert kitexceptions.rows(folder, files) == {}
    assert kitexceptions.texts(folder, files) == {}
    assert uncited(exceptions, records) == []


def test_an_entry_citing_no_record_is_found(exceptions, records):
    planted = copy.deepcopy(exceptions)
    planted["cells"]["Out14-6-01"][0]["decision"] = "custom:r4d-nowhere"
    assert uncited(planted, records) == ["custom:r4d-nowhere"]


# ---- the kit ----------------------------------------------------------------------------


def test_the_kit_builds_the_tables_from_their_pages(root):
    kit = kits.load_kit(root, gates.PILOT)
    spec = next(spec for spec in kit.results if spec.id == "csr-real-4d")
    assert spec.ars == "gold/events/csr-real-4d.json"
    shown = {display.output: display for display in spec.displays}
    assert sorted(shown) == list(EVERY)
    pages = {name: (display.reference.table, display.reference.page, display.reference.last,
                    display.reference.reading_dict()) for name, display in shown.items()}
    assert pages == {"Out14-6-01": ("14-6.01", 80, 94, None),
                     "Out14-6-02": ("14-6.02", 95, 96, None),
                     "Out14-6-03": ("14-6.03", 97, 98, None),
                     "Out14-6-04": ("14-6.04", 99, 131, None)}
    assert "gold/decisions/csr-real-4d.jsonl" in kit.decisions
    assert EXCEPTIONS in kit.exceptions


# ---- the tables on the pilot's data, against the CSR ----------------------------------
# The pilot's data from the fetch cache: the reference ADSL, ADLBC and ADLBH (the build's
# own, equal to them: P2); the CSR's pages and the SAP's. Without the cache or poppler's
# pdftotext the tests are skipped; under SPECFIRST_STRICT=1 (a gate) they fail. Each grid
# goes through the two comparisons of `specfirst check`: the event's list of contents
# against the order the grid shows the analyses in (`grid.compare_reference`), and the CSR
# with the entries of the exceptions file (`build.csr_against`; the kit's cell entries
# handed over, as the check does).

PILOT_FILES = {"ADSL": "gold/reference/adam/adsl.parquet",
               "ADLBC": "gold/reference/adam/adlbc.parquet",
               "ADLBH": "gold/reference/adam/adlbh.parquet",
               "CSR": "gold/reference/csr/CSR.pdf", "SAP": "inputs/docs/sap.pdf"}
# Per output: cells, cells that differ, rows moved by an other order, runs of equal rank,
# lines of the CSR that go on with a label, the grid's lines read on the line of a row
# below them, rules under section headings.
COMPARED = {"Out14-6-01": (3249, 183, 0, 0, 0, 0, 0),
            "Out14-6-02": (310, 45, 0, 0, 9, 0, 2), "Out14-6-03": (310, 45, 0, 0, 9, 0, 2),
            "Out14-6-04": (5418, 0, 0, 0, 5, 300, 2)}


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
    adam = tmp_path_factory.mktemp("pilot") / "adam"
    adam.mkdir()
    for name in ("ADSL", "ADLBC", "ADLBH"):
        shutil.copy(found[name], adam / f"{name.lower()}.parquet")
    spec = next(spec for spec in kit.results if spec.id == "csr-real-4d")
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
            "orders": kitexceptions.rows(root / KIT, files),
            "texts": kitexceptions.texts(root / KIT, files),
            "pages": lambda doc, number: csrparse.page_text(found[doc.upper()], number)}


def compared(pilot: dict, layout: dict, output: str, event: ars.Event | None = None,
             cells: dict | None = None) -> tuple:
    """The two comparisons of `specfirst check` on one grid: the problems of the event's
    list of contents against the grid's order, and the comparison with the CSR."""
    event = event or pilot["event"]
    cells = pilot["cells"] if cells is None else cells
    parsed = layouts.parse(layout)
    made_grid = grid.build(event, parsed, pilot["rows"])
    listed = grid.compare_reference(event, parsed, made_grid, pilot["rows"], {}).problems
    against = build.csr_against(
        made_grid, pilot["tables"][output], event, parsed, pilot["rows"],
        cells.get(output, []), pilot["records"], pilot["texts"].get(output, []),
        pilot["catalogue"], set(), pilot["orders"].get(output), pilot["pages"],
        kit_cells=cells)
    return listed, against


@pytest.mark.parametrize("output", EVERY)
def test_the_grids_of_the_pilot_hold_against_the_csr(pilot, layout_data, output):
    listed, against = compared(pilot, layout_data[output], output)
    assert listed == []
    assert against.problems == []
    assert (against.cells, len(against.differing), against.reordered, against.ties,
            against.continued, against.stacked, against.rules) == COMPARED[output]
    assert set(against.classified) == set(against.differing)
    differing = [text.part for text in against.texts if text.verdict.status == "differs"]
    assert sorted(against.texts_classified) == sorted(differing)


def test_a_list_of_contents_in_another_order_is_found(pilot, event_data, layout_data):
    planted = copy.deepcopy(event_data)
    entry = next(item for item in planted["mainListOfContents"]["contentsList"]["listItems"]
                 if item.get("outputId") == "Out14-6-01")
    items = entry["sublist"]["listItems"]
    items[0], items[2] = items[2], items[0]
    listed, _ = compared(pilot, layout_data["Out14-6-01"], "Out14-6-01", ars.index(planted))
    assert listed != []


@pytest.mark.parametrize("plant", ["a cell entry dropped", "the signed display dropped",
                                   "another decision", "the half entry dropped",
                                   "the half proof with a key", "the half proof on a sign"])
def test_a_planted_defect_of_the_exceptions_is_found(pilot, layout_data, plant):
    cells = copy.deepcopy(pilot["cells"])
    entries = cells["Out14-6-01"]
    halves = [entry for entry in entries if entry["proof"]["kind"] == "half_in_floating_error"]
    assert len(halves) == 1
    if plant == "a cell entry dropped":
        entries.pop(0)
    elif plant == "the half entry dropped":
        entries.remove(halves[0])
    elif plant == "the half proof with a key":
        halves[0]["proof"] = {"kind": "half_in_floating_error", "digits": 12}
    elif plant == "the half proof on a sign":  # a mean of -0.0: 12 digits change nothing
        entries[0]["proof"] = {"kind": "half_in_floating_error"}
    elif plant == "the signed display dropped":
        entries[0]["proof"] = {"kind": "other_pattern", "patterns": {"mean": "XX.X"}}
    else:  # a record that binds no analysis of the cell nor its method
        entries[0]["decision"] = "custom:r4d-shift-display"
    _, against = compared(pilot, layout_data["Out14-6-01"], "Out14-6-01", cells=cells)
    assert against.problems != []
