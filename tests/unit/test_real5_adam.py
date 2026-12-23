"""real-5, the datasets of our own (ADR-044, decision 5; ADR-053, decision 1), and the
evidence script of the NPI-X mean.

ADNPIMN (kits/cdiscpilot01/gold/adam/adnpimn.yaml, for CSR Table 14-3.12) is run on an
invented ADQSNPIX: each value below is made up. The last test reads the pinned public
ADQSNPIX from the fetch cache and checks counts only.
"""

from __future__ import annotations

import importlib.util
import math
import os

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst import gates
from specfirst import kit as kits
from specfirst.machine import runner
from specfirst.paths import cache_dir

KIT = "kits/cdiscpilot01"

# ADQSNPIX: (subject, parameter, week, AVAL, ANL01FL). S1's mean takes the flagged total
# scores of Weeks 4, 8 and 24: not Week 2, not Week 26, not the second record of Week 8, no
# item and not the mean the dataset brings itself (week 98). S2 has a score at Week 4 alone;
# S3 has none from Week 4 to Week 24; S4's Week 8 has no value.
NPIX = [
    ("S1", "NPTOT", 0, 10.0, "Y"), ("S1", "NPTOT", 2, 50.0, "Y"), ("S1", "NPTOT", 4, 4.0, "Y"),
    ("S1", "NPTOT", 8, 8.0, "Y"), ("S1", "NPTOT", 8, 100.0, ""), ("S1", "NPTOT", 24, 6.0, "Y"),
    ("S1", "NPTOT", 26, 90.0, "Y"), ("S1", "NPITM01S", 4, 70.0, "Y"),
    ("S1", "NPTOTMN", 98, 1.0, "Y"),
    ("S2", "NPTOT", 0, 20.0, "Y"), ("S2", "NPTOT", 4, 12.0, "Y"),
    ("S3", "NPTOT", 0, 30.0, "Y"), ("S3", "NPTOT", 2, 31.0, "Y"), ("S3", "NPTOT", 26, 32.0, "Y"),
    ("S4", "NPTOT", 0, 40.0, "Y"), ("S4", "NPTOT", 8, None, "Y"), ("S4", "NPTOT", 10, 7.0, "Y"),
]
BASE = {"S1": 10.0, "S2": 20.0, "S3": 30.0, "S4": 40.0}
MEANS = {"S1": 6.0, "S2": 12.0, "S4": 7.0}
COLUMNS = ["STUDYID", "USUBJID", "SITEGR1", "TRTP", "TRTPN", "EFFFL", "PARAMCD", "PARAM",
           "AVISIT", "AVISITN", "AVAL", "BASE", "ANL01FL", "DTYPE"]


def npix(rows: list[tuple] = NPIX) -> pa.Table:
    """The invented ADQSNPIX; its AVISIT is padded on the left, as the pilot's is."""
    visits = {0: "Baseline", 98: "Weeks 4-24"}
    count = len(rows)
    return pa.table({
        "STUDYID": ["DEMO"] * count, "USUBJID": [row[0] for row in rows],
        "SITEGR1": ["900" if row[0] == "S2" else "701" for row in rows],
        "TRTP": ["Placebo"] * count, "TRTPN": [0.0] * count, "EFFFL": ["Y"] * count,
        "PARAMCD": [row[1] for row in rows],
        "AVISIT": [visits.get(row[2], f"Week {row[2]}").rjust(16) for row in rows],
        "AVISITN": [float(row[2]) for row in rows],
        "AVAL": pa.array([row[3] for row in rows], pa.float64()),
        "BASE": [BASE[row[0]] for row in rows], "ANL01FL": [row[4] for row in rows]})


def adnpimn(root, tmp_path, spec: str | None = None) -> dict[str, list]:
    folder = tmp_path / "kit"
    (folder / "gold" / "adam").mkdir(parents=True)
    (folder / "inputs" / "data" / "sdtm").mkdir(parents=True)
    (folder / "gold" / "adam" / "project.yaml").write_text(
        'yamaa: "1.0"\ntype: project\nadam:\n  specs:\n    - adnpimn.yaml\n', encoding="ascii")
    text = spec or (root / KIT / "gold" / "adam" / "adnpimn.yaml").read_text(encoding="ascii")
    (folder / "gold" / "adam" / "adnpimn.yaml").write_text(text, encoding="ascii")
    upstream = runner.SpecPlan("ADQSNPIX", "adqsnpix", {}, {}, {}, (), npix())
    plans = runner.run_project(folder, "gold/adam/project.yaml", "inputs/data/sdtm",
                               upstream=[upstream])
    assert [plan.name for plan in plans] == ["ADNPIMN"]
    return plans[0].table.to_pydict()


def means(made: dict[str, list]) -> dict[str, float]:
    assert len(set(made["USUBJID"])) == len(made["USUBJID"])  # one record per subject
    return dict(zip(made["USUBJID"], made["AVAL"], strict=True))


def test_adnpimn_is_the_mean_of_the_flagged_scores_of_weeks_4_to_24(root, tmp_path):
    made = adnpimn(root, tmp_path)
    assert list(made) == COLUMNS
    assert means(made) == MEANS
    assert dict(zip(made["USUBJID"], made["BASE"], strict=True)) == {
        name: BASE[name] for name in MEANS}
    assert dict(zip(made["USUBJID"], made["SITEGR1"], strict=True)) == {
        "S1": "701", "S2": "900", "S4": "701"}
    assert {name: set(made[name]) for name in ("PARAMCD", "AVISIT", "AVISITN", "ANL01FL",
                                               "DTYPE")} == {
        "PARAMCD": {"NPTOTMN"}, "AVISIT": {"Weeks 4-24"}, "AVISITN": {98.0},
        "ANL01FL": {"Y"}, "DTYPE": {"AVERAGE"}}


# Plant -> (text of the spec, what stands in its place).
PLANTS = {"from Week 2": ("AVISITN >= 4", "AVISITN >= 2"),
          "up to Week 26": ("AVISITN <= 24", "AVISITN <= 26"),
          "the weeks of the reference's mean": ("AVISITN >= 4", "AVISITN >= 6"),
          "a record that is not flagged": ("ADQSNPIX.ANL01FL = 'Y' AND ", ""),
          "every parameter": ("ADQSNPIX.PARAMCD = 'NPTOT' AND ", "")}


@pytest.mark.parametrize("plant", list(PLANTS))
def test_adnpimn_with_a_planted_defect(root, tmp_path, plant):
    spec = (root / KIT / "gold" / "adam" / "adnpimn.yaml").read_text(encoding="ascii")
    old, new = PLANTS[plant]
    assert old in spec
    assert means(adnpimn(root, tmp_path, spec.replace(old, new))) != MEANS


# ---- the evidence script ----------------------------------------------------------------


@pytest.fixture(scope="module")
def spike(root):
    spec = importlib.util.spec_from_file_location("npix_mean_spike",
                                                  root / "evidence" / "npix_mean_spike.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def found_in(spike, folder, rows: list[tuple]) -> dict:
    folder.mkdir(exist_ok=True)
    pq.write_table(npix(rows), folder / "adqsnpix.parquet")
    return spike.findings(folder)


def test_the_script_compares_two_windows_with_the_mean_records(spike, tmp_path):
    """S1's scores of Weeks 6 to 12 are its Week 8 alone (8), those of Weeks 4 to 24 give 6;
    S2 has a score of Week 4 only, so no mean record by the first window."""
    rows = [row for row in NPIX if row[1] != "NPTOTMN"]
    records = [("S1", "NPTOTMN", 98, 8.0, "Y"), ("S4", "NPTOTMN", 98, 7.0, "Y")]
    assert found_in(spike, tmp_path / "a", [*rows, *records]) == {
        "mean records": 2, "equal the mean of Weeks 6 to 12": 2,
        "equal the mean of Weeks 4 to 24": 1,
        "subjects with a score of Weeks 6 to 12 and no mean record": 0,
        "subjects with a score of Weeks 4 to 24 and no mean record": 1}
    # Planted: a mean record that follows the documents' window is seen.
    changed = [("S1", "NPTOTMN", 98, 6.0, "Y"), records[1]]
    found = found_in(spike, tmp_path / "b", [*rows, *changed])
    assert found["equal the mean of Weeks 6 to 12"] == 1
    assert found["equal the mean of Weeks 4 to 24"] == 2


def test_the_script_gives_the_counts_it_states_on_the_pinned_data(root, spike):
    kit = kits.load_kit(root, gates.PILOT)
    entry = next(e for e in kit.files if e.path == "gold/reference/adam/adqsnpix.parquet")
    path = cache_dir(root) / entry.source / entry.origin
    if not path.is_file():
        why = f"not in the fetch cache: {entry.source}:{entry.origin}"
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(why)
        pytest.skip(why)
    assert spike.findings(path.parent) == spike.EXPECTED
    assert not any(math.isnan(value) for value in spike.EXPECTED.values())
