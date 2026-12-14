"""real-4b without R and without the cache: CSR Tables 14-5.01, 14-5.02 and 14-7.04 of the
pilot, from the kit's own files (ADR-044).

The files are those of kits/cdiscpilot01: the reporting event gold/events/csr-real-4b.json,
the layouts gold/layout/Out14-5-01.yaml, Out14-5-02.yaml and Out14-7-04.yaml, the decision
records gold/decisions/csr-real-4b.jsonl and ADCM, our own specification
gold/adam/adcm.yaml. The data are invented: nine subjects, three in each arm, one of them
outside the safety set, a few adverse events and medications. The expected grids are worked
out by hand. Every check also fails on a defect planted in a copy of a kit file (R5).

    ADSL  S1 to S3 Placebo, S4 to S6 Xanomeline Low Dose, S7 to S9 Xanomeline High Dose.
          S9 is not in the safety set: N is 3, 3 and 2.
    ADAE  S1 has two records of one term; S2's event is not treatment-emergent; S4 and
          S7 have a serious event; S5 has a term of an organ class whose names are longer
          than the CSR prints them; S9 has an event and is not in the safety set.
    ADCM  S1 has two records of one ingredient; S9 is not in the safety set.
"""

from __future__ import annotations

import copy
import json
import shutil

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml

from specfirst import gates
from specfirst import kit as kits
from specfirst.compile import house as houses
from specfirst.machine import ard, ars, decisions, grid, runner
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries

KIT = "kits/cdiscpilot01"
EVENT = f"{KIT}/gold/events/csr-real-4b.json"
OUTPUTS = ("Out14-5-01", "Out14-5-02", "Out14-7-04")
PBO, LOW, HIGH = "Placebo", "Xanomeline Low Dose", "Xanomeline High Dose"
GENERAL = "GENERAL DISORDERS AND ADMINISTRATION SITE CONDITIONS"  # 52 characters
SITE = "APPLICATION SITE ERYTHEMA AND SWELLING OF SKIN"  # 46 characters

ADSL = {
    "USUBJID": [f"S{n}" for n in range(1, 10)],
    "TRT01A": [PBO] * 3 + [LOW] * 3 + [HIGH] * 3,
    "SAFFL": ["Y"] * 8 + ["N"],
}
ADAE = {
    "USUBJID": ["S1", "S1", "S2", "S4", "S4", "S5", "S7", "S7", "S8", "S9"],
    "TRTEMFL": ["Y", "Y", "N", "Y", "Y", "Y", "Y", "Y", "Y", "Y"],
    "AESER": ["N", "N", "N", "N", "Y", "N", "Y", "N", "N", "N"],
    "AEBODSYS": ["CARDIAC DISORDERS", "CARDIAC DISORDERS", "SKIN DISORDERS",
                 "CARDIAC DISORDERS", "NERVOUS SYSTEM DISORDERS", GENERAL,
                 "NERVOUS SYSTEM DISORDERS", "CARDIAC DISORDERS", "CARDIAC DISORDERS",
                 "CARDIAC DISORDERS"],
    "AEDECOD": ["ATRIAL FIBRILLATION", "ATRIAL FIBRILLATION", "RASH", "ATRIAL FIBRILLATION",
                "SYNCOPE", SITE, "SYNCOPE", "MYOCARDIAL INFARCTION", "MYOCARDIAL INFARCTION",
                "ATRIAL FIBRILLATION"],
}
ADCM = {
    "USUBJID": ["S1", "S1", "S1", "S2", "S4", "S5", "S7", "S7", "S9"],
    "CMCLAS": ["NERVOUS SYSTEM", "NERVOUS SYSTEM", "ALIMENTARY TRACT AND METABOLISM",
               "UNCODED", "NERVOUS SYSTEM", "NERVOUS SYSTEM", "UNCODED",
               "ALIMENTARY TRACT AND METABOLISM", "NERVOUS SYSTEM"],
    "CMDECOD": ["ACETYLSALICYLIC ACID", "ACETYLSALICYLIC ACID", "OMEPRAZOLE", "UNCODED",
                "ACETYLSALICYLIC ACID", "PARACETAMOL", "UNCODED", "OMEPRAZOLE",
                "ACETYLSALICYLIC ACID"],
}

# The grids, worked out by hand: (label, cells) of every body row. A percent is of the
# arm's subjects in the safety set (3, 3, 2), without decimals, half away from zero, also
# for a count of 0 (custom:r4b-ae-percent). A p-value cell is empty where neither of the
# two compared arms has the row; Fisher's exact test on 3 and 2 subjects: 1 of 3 against
# 2 of 3 gives 1, 1 of 3 against 2 of 2 gives 0.4, 0 of 3 against 2 of 2 gives 0.1.
TABLE_5_01 = [
    ("ANY BODY SYSTEM", ["1 (33%) [2]", "2 (67%) [3]", "2 (100%) [3]", "1.000", "0.400"]),
    ("CARDIAC DISORDERS", ["1 (33%) [2]", "1 (33%) [1]", "2 (100%) [2]", "1.000", "0.400"]),
    ("ATRIAL FIBRILLATION", ["1 (33%) [2]", "1 (33%) [1]", "0 (0%) [0]", "1.000", "1.000"]),
    ("MYOCARDIAL INFARCTION", ["0 (0%) [0]", "0 (0%) [0]", "2 (100%) [2]", "", "0.100"]),
    # Cut after 40 and 38 characters (custom:r4b-label-truncation).
    (GENERAL[:40], ["0 (0%) [0]", "1 (33%) [1]", "0 (0%) [0]", "1.000", ""]),
    (SITE[:38], ["0 (0%) [0]", "1 (33%) [1]", "0 (0%) [0]", "1.000", ""]),
    ("NERVOUS SYSTEM DISORDERS", ["0 (0%) [0]", "1 (33%) [1]", "1 (50%) [1]", "1.000",
                                 "0.400"]),
    ("SYNCOPE", ["0 (0%) [0]", "1 (33%) [1]", "1 (50%) [1]", "1.000", "0.400"]),
]
TABLE_5_02 = [
    ("ANY BODY SYSTEM", ["0 (0%) [0]", "1 (33%) [1]", "1 (50%) [1]", "1.000", "0.400"]),
    ("NERVOUS SYSTEM DISORDERS", ["0 (0%) [0]", "1 (33%) [1]", "1 (50%) [1]", "1.000",
                                 "0.400"]),
    ("SYNCOPE", ["0 (0%) [0]", "1 (33%) [1]", "1 (50%) [1]", "1.000", "0.400"]),
]
# Classes and their ingredients by the number of subjects over all arms, largest first, A
# to Z on a tie (custom:r4b-cm-sort): nervous system 3, then alimentary tract 2 and
# uncoded 2.
TABLE_7_04 = [
    ("Patients receiving at least one concomitant medication",
     ["2 (67%)", "2 (67%)", "1 (50%)"]),
    ("NERVOUS SYSTEM", ["1 (33%)", "2 (67%)", "0 (0%)"]),
    ("ACETYLSALICYLIC ACID", ["1 (33%)", "1 (33%)", "0 (0%)"]),
    ("PARACETAMOL", ["0 (0%)", "1 (33%)", "0 (0%)"]),
    ("ALIMENTARY TRACT AND METABOLISM", ["1 (33%)", "0 (0%)", "1 (50%)"]),
    ("OMEPRAZOLE", ["1 (33%)", "0 (0%)", "1 (50%)"]),
    ("UNCODED", ["1 (33%)", "0 (0%)", "1 (50%)"]),
    ("UNCODED", ["1 (33%)", "0 (0%)", "1 (50%)"]),
]
HEADER = [("N", ["(N=3)", "(N=3)", "(N=2)"])]
EXPECTED = {"Out14-5-01": HEADER + TABLE_5_01, "Out14-5-02": HEADER + TABLE_5_02,
            "Out14-7-04": HEADER + TABLE_7_04}


def tables() -> dict[str, ard.Table]:
    return {name: ard.table_from_arrow(name, pa.table(data))
            for name, data in (("ADSL", ADSL), ("ADAE", ADAE), ("ADCM", ADCM))}


@pytest.fixture(scope="module")
def event_data(root) -> dict:
    return json.loads((root / EVENT).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def layout_data(root) -> dict[str, dict]:
    return {name: yaml.safe_load((root / KIT / "gold" / "layout" / f"{name}.yaml").read_text(
        encoding="utf-8")) for name in OUTPUTS}


def built(root, data: dict, layout: dict) -> list[tuple[str, list[str]]]:
    """The rows of a layout's grid, the Python engine run on the invented data: the line of
    counts under the column labels, labelled "N", then the body rows."""
    event = ars.index(data)
    assert event.problems == [], event.problems
    known = registries.load(root)
    rows = {row["id"]: row for row in ard.run(event, known, ars.bind(event, known, {}),
                                              tables())}
    parsed = layouts.parse(layout)
    assert layouts.problems(parsed, event) == []
    made = grid.build(event, parsed, rows)
    head = [row for row in made["rows"] if row.get("section") == layouts.HEADER_SECTION]
    return [("N", [cell["text"] for cell in head[0]["cells"]][:3])] + [
        (row["label"], [cell["text"] for cell in row["cells"]]) for row in made["rows"]
        if row.get("section") != layouts.HEADER_SECTION]


@pytest.mark.parametrize("output", OUTPUTS)
def test_the_event_and_the_layouts_give_the_tables(root, event_data, layout_data, output):
    assert built(root, event_data, layout_data[output]) == EXPECTED[output]


def _subset(data: dict, subset_id: str) -> dict:
    return next(item for item in data["dataSubsets"] if item["id"] == subset_id)


def _drop_condition(subset: dict, variable: str) -> None:
    """The data subset without its condition on `variable` (it keeps the others)."""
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
    if plant == "serious events not only":
        _drop_condition(_subset(changed, "DS_TESAE"), "AESER")
    elif plant == "every event, not only the treatment-emergent":
        _subset(changed, "DS_TEAE")["condition"].update(comparator="IN", value=["Y", "N"])
    elif plant == "every subject, not only the safety set":
        # The tests keep theirs: an occurrence test needs an analysis set.
        for analysis in changed["analyses"]:
            if not analysis["id"].endswith(("PboLow", "PboHigh")):
                analysis.pop("analysisSetId")
    elif plant == "a comparison over the three arms":
        _drop_condition(_subset(changed, "DS_TEAE_PboLow"), "TRT01A")
    else:
        raise AssertionError(plant)
    return changed


@pytest.mark.parametrize("plant, output", [
    ("serious events not only", "Out14-5-02"),
    ("every event, not only the treatment-emergent", "Out14-5-01"),
    ("every subject, not only the safety set", "Out14-5-01"),
    ("every subject, not only the safety set", "Out14-7-04"),
    ("a comparison over the three arms", "Out14-5-01"),
])
def test_a_planted_defect_of_the_event_changes_a_table(root, event_data, layout_data, plant,
                                                       output):
    assert built(root, plant_event(event_data, plant), layout_data[output]) != EXPECTED[output]


def plant_layout(layout: dict, plant: str) -> dict:
    changed = copy.deepcopy(layout)
    terms = next(block for block in changed["rows"] if block["kind"] == "terms")
    if plant == "one decimal":
        terms["parts"]["pct"]["pattern"] = "XX.X"
    elif plant == "labels whole":
        terms.pop("truncate")
        terms["nested"].pop("truncate")
    elif plant == "p-values with four decimals":
        terms["extra"]["vs_low"]["parts"]["p"]["pattern"] = "X.XXXX"
    elif plant == "A to Z":
        terms["sort"] = "alphabetical"
        terms.pop("by")
    elif plant == "the CSR's order":
        terms.update(sort="descending_in_column", column=PBO)
    else:
        raise AssertionError(plant)
    return changed


@pytest.mark.parametrize("plant, output", [
    ("one decimal", "Out14-5-01"), ("labels whole", "Out14-5-01"),
    ("p-values with four decimals", "Out14-5-01"), ("one decimal", "Out14-5-02"),
    ("A to Z", "Out14-7-04"), ("the CSR's order", "Out14-7-04"),
])
def test_a_planted_defect_of_a_layout_changes_a_table(root, event_data, layout_data, plant,
                                                      output):
    planted = built(root, event_data, plant_layout(layout_data[output], plant))
    assert planted != EXPECTED[output]


# ---- the decision records -------------------------------------------------------------


def record_problems(root, event_data: dict, records: list[dict]) -> list[str]:
    """The problems of the records against the event, but those of the efficacy records
    (PARAMETERS), which stand in another file of the kit."""
    event = ars.index(event_data)
    known = registries.load(root)
    # The catalog and house of kit.yaml's `standard`, whose record schema the records follow.
    standard = houses.load_pair(root, "catalog@3", "open-default@3")
    _, found = decisions.problems(root, records, [(event, ars.bind(event, known, {}))], known,
                                  standard=standard)
    return [problem for problem in found if "no record, and the reporting event needs it"
            not in problem]


@pytest.fixture(scope="module")
def records(root) -> list[dict]:
    return decisions.load(root / KIT / "gold" / "decisions" / "csr-real-4b.jsonl")


def test_the_decision_records_fit_their_schema_and_bind_the_event(root, event_data, records):
    assert record_problems(root, event_data, records) == []
    assert all(record["id"].startswith("custom:") for record in records)
    bound = {element for record in records for element in record["binds"]}
    assert {f"ars:{name}" for name in OUTPUTS} <= bound


@pytest.mark.parametrize("plant", ["an element the event does not have", "a record twice",
                                   "stated without a citation"])
def test_a_planted_defect_of_a_record_is_found(root, event_data, records, plant):
    changed = copy.deepcopy(records)
    if plant == "an element the event does not have":
        changed[0]["binds"].append("ars:An_Nowhere")
    elif plant == "a record twice":
        changed.append(copy.deepcopy(changed[0]))
    else:
        changed[0].pop("citations")
    assert record_problems(root, event_data, changed) != []


# ---- ADCM, our own specification ------------------------------------------------------

CM = {
    "STUDYID": ["DEMO"] * 4,
    "DOMAIN": ["CM"] * 4,
    "USUBJID": ["S2", "S1", "S1", "S3"],
    "CMSEQ": [1.0, 2.0, 1.0, 1.0],
    "CMTRT": ["DRUG C", "DRUG B", "DRUG A", "DRUG D"],
    "CMDECOD": ["UNCODED", "PARACETAMOL", "ACETYLSALICYLIC ACID", "OMEPRAZOLE"],
    "CMCLAS": ["UNCODED", "NERVOUS SYSTEM", "NERVOUS SYSTEM",
               "ALIMENTARY TRACT AND METABOLISM"],
}
SUBJECTS = {
    "STUDYID": ["DEMO"] * 3,
    "USUBJID": ["S1", "S2", "S3"],
    "TRT01A": [PBO, HIGH, LOW],
    "TRT01P": [PBO, LOW, LOW],
    "TRT01AN": [0.0, 81.0, 54.0],
    "SAFFL": ["Y", "Y", "N"],
}


def adcm(root, tmp_path, spec: str | None = None) -> dict[str, list]:
    """ADCM from gold/adam's project, run on the invented CM and ADSL."""
    folder = tmp_path / "kit"
    (folder / "gold" / "adam").mkdir(parents=True)
    (folder / "inputs" / "data" / "sdtm").mkdir(parents=True)
    for name in ("project.yaml", "adcm.yaml"):
        shutil.copy(root / KIT / "gold" / "adam" / name, folder / "gold" / "adam" / name)
    if spec is not None:
        (folder / "gold" / "adam" / "adcm.yaml").write_text(spec, encoding="ascii")
    pq.write_table(pa.table(CM), folder / "inputs" / "data" / "sdtm" / "cm.parquet")
    adsl = runner.SpecPlan("ADSL", "adsl", {}, {}, {}, (), pa.table(SUBJECTS))
    plans = runner.run_project(folder, "gold/adam/project.yaml", "inputs/data/sdtm",
                               upstream=[adsl])
    assert [plan.name for plan in plans] == ["ADCM"]
    return plans[0].table.to_pydict()


def test_adcm_keeps_every_record_with_the_actual_treatment(root, tmp_path):
    made = adcm(root, tmp_path)
    assert list(made) == ["STUDYID", "USUBJID", "TRTA", "TRTAN", "SAFFL", "CMSEQ", "CMTRT",
                          "CMDECOD", "CMCLAS"]
    assert made["USUBJID"] == ["S1", "S1", "S2", "S3"]
    assert made["CMSEQ"] == [1.0, 2.0, 1.0, 1.0]
    assert made["CMDECOD"] == ["ACETYLSALICYLIC ACID", "PARACETAMOL", "UNCODED", "OMEPRAZOLE"]
    assert made["TRTA"] == [PBO, PBO, HIGH, LOW]
    assert made["TRTAN"] == [0.0, 0.0, 81.0, 54.0]
    assert made["SAFFL"] == ["Y", "Y", "Y", "N"]


def test_adcm_with_a_planted_defect(root, tmp_path):
    spec = (root / KIT / "gold" / "adam" / "adcm.yaml").read_text(encoding="ascii")
    planted = spec.replace("ADSL_SBJ.TRT01A\n", "ADSL_SBJ.TRT01P\n")
    assert planted != spec
    assert adcm(root, tmp_path, planted)["TRTA"] != [PBO, PBO, HIGH, LOW]


# ---- the kit ----------------------------------------------------------------------------


def test_the_kit_builds_the_three_tables_from_their_pages(root):
    kit = kits.load_kit(root, gates.PILOT)
    spec = next(spec for spec in kit.results if spec.id == "csr-real-4b")
    assert spec.ars == "gold/events/csr-real-4b.json"
    shown = {display.output: display for display in spec.displays}
    assert sorted(shown) == list(OUTPUTS)
    pages = {name: (display.reference.table, display.reference.page, display.reference.last)
             for name, display in shown.items()}
    assert pages == {"Out14-5-01": ("14-5.01", 63, 78), "Out14-5-02": ("14-5.02", 79, None),
                     "Out14-7-04": ("14-7.04", 149, 150)}
    assert "gold/decisions/csr-real-4b.jsonl" in kit.decisions
    assert kit.own_project is not None and "gold/adam/adcm.yaml" in kit.own_project.specs
