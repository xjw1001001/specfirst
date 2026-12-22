"""real-5, the laboratory datasets of our own (ADR-044, decision 5; ADR-053, decision 1):
ADLBCW and ADLBHYW (kits/cdiscpilot01/gold/adam/), run on invented ADLBC and ADLBHY: each
value below is made up. The last tests read the pinned public data from the fetch cache and
check counts only.
"""

from __future__ import annotations

import os
import re

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst import gates
from specfirst import kit as kits
from specfirst.machine import runner
from specfirst.paths import cache_dir

KIT = "kits/cdiscpilot01"
CHEMISTRY = {"ALB", "ALP", "ALT", "AST", "BILI", "BUN", "CA", "CHOL", "CK", "CL", "CREAT",
             "GGT", "GLUC", "K", "PHOS", "PROT", "SODIUM", "URATE"}
HEMATOLOGY = {"BASO", "EOS", "HCT", "HGB", "LYM", "MCH", "MCHC", "MCV", "MONO", "PLAT", "RBC",
              "WBC"}


def run(root, tmp_path, name: str, given: dict[str, pa.Table], spec: str | None = None
        ) -> dict[str, list]:
    """One spec of the kit's own project on invented datasets."""
    folder = tmp_path / "kit"
    (folder / "gold" / "adam").mkdir(parents=True)
    (folder / "inputs" / "data" / "sdtm").mkdir(parents=True)
    (folder / "gold" / "adam" / "project.yaml").write_text(
        f'yamaa: "1.0"\ntype: project\nadam:\n  specs:\n    - {name}.yaml\n', encoding="ascii")
    (folder / "gold" / "adam" / f"{name}.yaml").write_text(
        spec or text_of(root, name), encoding="ascii")
    plans = runner.run_project(
        folder, "gold/adam/project.yaml", "inputs/data/sdtm",
        upstream=[runner.SpecPlan(key, key.lower(), {}, {}, {}, (), table)
                  for key, table in given.items()])
    assert [plan.name for plan in plans] == [name.upper()]
    return plans[0].table.to_pydict()


def text_of(root, name: str) -> str:
    return (root / KIT / "gold" / "adam" / f"{name}.yaml").read_text(encoding="ascii")


def same(count: int) -> dict[str, list]:
    return {"STUDYID": ["DEMO"] * count, "SAFFL": ["Y"] * count, "TRTA": ["Placebo"] * count,
            "TRTAN": [0.0] * count}


# ---- ADLBCW ------------------------------------------------------------------------------

# (subject, parameter, week, category, value). S1 is high at Week 4 after a normal week. S2's
# only category outside the range stands on a record without a value. S3 is normal; its high
# weeks are the baseline, Week 26 and an unscheduled visit. S4 has both, the low one first,
# S5 the high one first. S6 has no category on treatment. The change from the previous visit
# (_ALT) and a parameter of another kind are not the table's.
CATEGORIES = [
    ("S1", "ALT", 0, "N", 1.0), ("S1", "ALT", 2, "N", 1.0), ("S1", "ALT", 4, "H", 9.0),
    ("S1", "ALT", 6, "N", 1.0), ("S1", "K", 2, "N", 1.0), ("S1", "_ALT", 2, "H", 9.0),
    ("S1", "ANISO", 2, "H", 9.0),
    ("S2", "ALT", 0, "N", 1.0), ("S2", "ALT", 2, "H", None), ("S2", "ALT", 4, "N", 1.0),
    ("S3", "ALT", 0, "H", 9.0), ("S3", "ALT", 2, "N", 1.0), ("S3", "ALT", 24, "N", 1.0),
    ("S3", "ALT", 26, "H", 9.0), ("S3", "ALT", None, "H", 9.0),
    ("S4", "ALT", 0, "N", 1.0), ("S4", "ALT", 8, "L", 0.1), ("S4", "ALT", 12, "H", 9.0),
    ("S5", "ALT", 0, "N", 1.0), ("S5", "ALT", 8, "H", 9.0), ("S5", "ALT", 12, "L", 0.1),
    ("S6", "ALT", 0, "N", 1.0), ("S6", "ALT", 2, "", None),
]
WORST = {("S1", "ALT"): "H", ("S1", "K"): "N", ("S2", "ALT"): "H", ("S3", "ALT"): "N",
         ("S4", "ALT"): "L", ("S5", "ALT"): "H"}


def adlbc(rows: list[tuple] = CATEGORIES) -> pa.Table:
    baseline = {(row[0], row[1]): row[3] for row in rows if row[2] == 0}
    return pa.table({
        **same(len(rows)), "USUBJID": [row[0] for row in rows],
        "PARAMCD": [row[1] for row in rows], "PARAM": [f"Test {row[1]}" for row in rows],
        "PARCAT1": ["CHEM"] * len(rows),
        "AVISITN": pa.array([row[2] for row in rows], pa.float64()),
        "ANRIND": [row[3] for row in rows],
        "BNRIND": [baseline.get((row[0], row[1]), "N") for row in rows],
        "AVAL": pa.array([row[4] for row in rows], pa.float64())})


def categories(made: dict[str, list]) -> dict[tuple[str, str], str]:
    keys = list(zip(made["USUBJID"], made["PARAMCD"], strict=True))
    assert len(set(keys)) == len(keys)  # one record per subject and parameter
    return dict(zip(keys, made["ANRIND"], strict=True))


def test_adlbcw_is_the_worst_category_of_weeks_2_to_24(root, tmp_path):
    made = run(root, tmp_path, "adlbcw", {"ADLBC": adlbc()})
    assert list(made) == ["STUDYID", "USUBJID", "SAFFL", "TRTA", "TRTAN", "PARCAT1", "PARAMCD",
                          "PARAM", "BNRIND", "ANRIND"]
    assert categories(made) == WORST
    assert dict(zip(made["USUBJID"], made["BNRIND"], strict=True))["S3"] == "H"
    assert set(made["PARAM"]) == {"Test ALT", "Test K"}


PLANTS = {
    "from the baseline": ("ADLBC.AVISITN >= 2", "ADLBC.AVISITN >= 0"),
    "up to Week 26": ("ADLBC.AVISITN <= 24", "ADLBC.AVISITN <= 26"),
    "a category needs a value": ("ADLBC.ANRIND = 'H'", "ADLBC.ANRIND = 'H' AND ADLBC.AVAL "
                                 "IS NOT NULL"),
    "a normal one first": ("_HIGH IS NOT NULL", "_HIGH > 99"),
    "the later of the two": ("_LOW < _HIGH", "_LOW > _HIGH"),
    "another parameter": ("'ALB', ", "'ALB', '_ALT', "),
}


@pytest.mark.parametrize("plant", list(PLANTS))
def test_adlbcw_with_a_planted_defect(root, tmp_path, plant):
    spec = text_of(root, "adlbcw")
    old, new = PLANTS[plant]
    assert old in spec
    assert categories(run(root, tmp_path, "adlbcw", {"ADLBC": adlbc()},
                          spec.replace(old, new))) != WORST


# ---- ADLBHYW -----------------------------------------------------------------------------

# ADLBHY: (subject, criterion, week, status), 1 where the criterion is met.
STATUS = [
    ("S1", "TRANSHY", 0, 0), ("S1", "TRANSHY", 2, 0), ("S1", "TRANSHY", 4, 1),
    ("S1", "HYLAW", 0, 0), ("S1", "HYLAW", 2, 0), ("S1", "BILIHY", 2, 1),
    ("S2", "TRANSHY", 0, 1), ("S2", "TRANSHY", 2, 0), ("S2", "TRANSHY", 26, 1),
    ("S2", "HYLAW", 0, 0), ("S2", "HYLAW", 24, 1),
    ("S3", "TRANSHY", 2, 0), ("S3", "HYLAW", 2, 0),  # no record at Visit 1
    ("S4", "TRANSHY", 0, 0), ("S4", "TRANSHY", 26, 1), ("S4", "HYLAW", 0, 0),  # none on treatment
    ("S5", "TRANSHY", 0, 0), ("S5", "TRANSHY", 2, 0), ("S5", "HYLAW", 0, 0), ("S5", "HYLAW", 2, 0),
]
# ADLBC: (subject, parameter, study day, value over the upper limit). S1's last ALT before the
# first dose is unscheduled and high, its bilirubin is not. S2's last values are low, those of
# before high. S3 has its values at an unscheduled visit alone, AST and bilirubin high. S5 has
# no bilirubin before the dose; what it has on the first day does not count.
RATIOS = [
    ("S1", "ALT", -14, 1.0), ("S1", "ALT", -3, 1.6), ("S1", "AST", -14, 1.0),
    ("S1", "BILI", -14, 1.0), ("S1", "BILI", 15, 9.0),
    ("S2", "ALT", -14, 2.0), ("S2", "ALT", -3, 1.5), ("S2", "AST", -3, 1.0),
    ("S2", "BILI", -3, 2.0),
    ("S3", "ALT", -5, 1.0), ("S3", "AST", -5, 1.7), ("S3", "BILI", -5, 1.8),
    ("S4", "ALT", -5, 9.0), ("S4", "AST", -5, 9.0), ("S4", "BILI", -5, 9.0),
    ("S5", "ALT", -5, 9.0), ("S5", "AST", -5, 9.0), ("S5", "BILI", 1, 9.0),
]
FIRST, LAST = "VISIT 1", "LAST BEFORE DOSE"
# (subject, criterion, baseline type) -> (worst status, baseline)
MADE = {
    ("S1", "TRANSHY", FIRST): (1, 0), ("S1", "TRANSHY", LAST): (1, 1),
    ("S1", "HYLAW", FIRST): (0, 0), ("S1", "HYLAW", LAST): (0, 0),
    ("S2", "TRANSHY", FIRST): (0, 1), ("S2", "TRANSHY", LAST): (0, 0),
    ("S2", "HYLAW", FIRST): (1, 0), ("S2", "HYLAW", LAST): (1, 0),
    ("S3", "TRANSHY", FIRST): (0, None), ("S3", "TRANSHY", LAST): (0, 1),
    ("S3", "HYLAW", FIRST): (0, None), ("S3", "HYLAW", LAST): (0, 1),
    ("S5", "TRANSHY", FIRST): (0, 0), ("S5", "TRANSHY", LAST): (0, None),
    ("S5", "HYLAW", FIRST): (0, 0), ("S5", "HYLAW", LAST): (0, None),
}


def hylaw() -> dict[str, pa.Table]:
    import datetime

    baseline = {(row[0], row[1]): row[3] for row in STATUS if row[2] == 0}
    number = {"BILIHY": 4.0, "TRANSHY": 5.0, "HYLAW": 6.0}
    first = datetime.date(2014, 3, 1)
    return {
        "ADLBHY": pa.table({
            **same(len(STATUS)), "USUBJID": [row[0] for row in STATUS],
            "PARAMCD": [row[1] for row in STATUS],
            "PARAM": [f"Criterion {row[1]}" for row in STATUS],
            "PARAMN": [number[row[1]] for row in STATUS],
            "AVISITN": [float(row[2]) for row in STATUS],
            "AVAL": [float(row[3]) for row in STATUS],
            "BASE": pa.array([baseline.get((row[0], row[1])) for row in STATUS],
                             pa.float64())}),
        "ADLBC": pa.table({
            "STUDYID": ["DEMO"] * len(RATIOS), "USUBJID": [row[0] for row in RATIOS],
            "PARAMCD": [row[1] for row in RATIOS],
            "ADY": [float(row[2]) for row in RATIOS],
            "ADT": [first + datetime.timedelta(days=row[2]) for row in RATIOS],
            "R2A1HI": [row[3] for row in RATIOS]})}


def statuses(made: dict[str, list]) -> dict[tuple, tuple]:
    keys = list(zip(made["USUBJID"], made["PARAMCD"], made["BASETYPE"], strict=True))
    assert len(set(keys)) == len(keys)
    return dict(zip(keys, zip(made["AVAL"], made["BASE"], strict=True), strict=True))


def test_adlbhyw_is_the_worst_status_and_two_baselines(root, tmp_path):
    made = run(root, tmp_path, "adlbhyw", hylaw())
    assert list(made) == ["STUDYID", "USUBJID", "SAFFL", "TRTA", "TRTAN", "PARAMCD", "PARAM",
                          "PARAMN", "AVAL", "BASE", "BASETYPE"]
    assert statuses(made) == MADE


HY_PLANTS = {
    "from the baseline": ("ADLBHY.AVISITN >= 2", "ADLBHY.AVISITN >= 0"),
    "up to Week 26": ("ADLBHY.AVISITN <= 24", "ADLBHY.AVISITN <= 26"),
    "the mildest status": ("MAX(ADLBHY.AVAL)", "MIN(ADLBHY.AVAL)"),
    "the first value before the dose": ("direction: desc", "direction: asc"),
    "the day of the first dose too": ("ADLBC.ADY < 1", "ADLBC.ADY <= 1"),
    "the limit itself": ("LASTALT.R2A1HI > 1.5", "LASTALT.R2A1HI >= 1.5"),
    "one transaminase": (" OR LASTAST.R2A1HI > 1.5", ""),
    "without bilirubin": ("PARAMCD = 'TRANSHY' OR ", "PARAMCD <> '' OR "),
}


@pytest.mark.parametrize("plant", list(HY_PLANTS))
def test_adlbhyw_with_a_planted_defect(root, tmp_path, plant):
    spec = text_of(root, "adlbhyw")
    old, new = HY_PLANTS[plant]
    assert old in spec
    assert statuses(run(root, tmp_path, "adlbhyw", hylaw(), spec.replace(old, new))) != MADE


# ---- the pinned data ---------------------------------------------------------------------


def pinned(root, name: str) -> pa.Table:
    kit = kits.load_kit(root, gates.PILOT)
    entry = next(e for e in kit.files if e.path == f"gold/reference/adam/{name}.parquet")
    path = cache_dir(root) / entry.source / entry.origin
    if not path.is_file():
        why = f"not in the fetch cache: {entry.source}:{entry.origin}"
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(why)
        pytest.skip(why)
    return pq.read_table(path, columns=["USUBJID", "PARAMCD", "AVISITN", "ANRIND"])


def both(rows: list[dict], parameters: set[str]) -> int:
    """The pairs of subject and parameter with a low and a high category in Weeks 2 to 24."""
    seen: dict[tuple, set] = {}
    for row in rows:
        if row["PARAMCD"] in parameters and row["AVISITN"] is not None and (
                2 <= row["AVISITN"] <= 24):
            seen.setdefault((row["USUBJID"], row["PARAMCD"]), set()).add(row["ANRIND"])
    return sum(1 for found in seen.values() if {"L", "H"} <= found)


@pytest.mark.parametrize(("name", "parameters", "in_change"), [
    ("adlbc", CHEMISTRY, 98), ("adlbh", HEMATOLOGY, 28)])
def test_no_parameter_of_the_table_has_both_categories(root, name, parameters, in_change):
    """The rule for a low and a high category of one subject decides nothing in the 18 and 12
    parameters of CSR Table 14-6.05; it would in those of the change from the previous visit,
    which no table reads (ADR-053, decision 1)."""
    rows = pinned(root, name).to_pylist()
    codes = {row["PARAMCD"] for row in rows}
    assert parameters <= codes
    assert both(rows, parameters) == 0
    assert both(rows, {code for code in codes if code.startswith("_")}) == in_change
    planted = next(row for row in rows if row["PARAMCD"] in parameters and row["ANRIND"] == "H"
                   and row["AVISITN"] is not None and 2 <= row["AVISITN"] <= 24)
    assert both([*rows, {**planted, "ANRIND": "L"}], parameters) == 1


def test_the_spec_of_adlbcw_holds_the_parameters_of_the_table(root):
    listed = re.findall(r"ADLBC\.PARAMCD IN \(([^)]*)\)", text_of(root, "adlbcw"))
    assert len(listed) == 1
    assert set(re.findall(r"'([A-Z_]+)'", listed[0])) == CHEMISTRY
