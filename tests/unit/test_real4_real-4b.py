"""real-4b without R: CSR Tables 14-5.01, 14-5.02 and 14-7.04 of the pilot, from the kit's
own files (ADR-044); the last section also reads the pilot's data and the CSR from the fetch
cache, and is skipped without it.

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


ELEMENTS = ("analysisSets", "dataSubsets", "analysisGroupings", "methods", "analyses",
            "outputs")
# The records of the part: three of them no element needs alone and no entry of the
# exceptions file cites (the truncation, 14-7.04's texts and population), each an SME
# point, are held here by their IDs.
RECORDS = ("custom:r4b-ae-records", "custom:r4b-ae-cells", "custom:r4b-ae-fisher",
           "custom:r4b-ae-percent", "custom:r4b-pvalue-display", "custom:r4b-ae-sort",
           "custom:r4b-label-truncation", "custom:r4b-footnotes",
           "custom:cm-concomitant-records", "custom:r4b-cm-sort", "custom:r4b-cm-percent",
           "custom:r4b-cm-texts", "custom:r4b-cm-population")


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
    return decisions.load(root / KIT / "gold" / "decisions" / "csr-real-4b.jsonl")


def test_the_decision_records_fit_their_schema_and_bind_the_event(root, event_data, records):
    assert record_problems(root, event_data, records) == []
    assert all(record["id"].startswith("custom:") for record in records)
    bound = {element for record in records for element in record["binds"]}
    assert {f"ars:{name}" for name in OUTPUTS} <= bound


@pytest.mark.parametrize("plant", ["an element the event does not have", "a record twice",
                                   "stated without a citation", "the comparisons' record dropped",
                                   "the record of 14-7.04's texts dropped"])
def test_a_planted_defect_of_a_record_is_found(root, event_data, records, plant):
    changed = copy.deepcopy(records)
    if plant == "an element the event does not have":
        changed[0]["binds"].append("ars:An_Nowhere")
    elif plant == "a record twice":
        changed.append(copy.deepcopy(changed[0]))
    elif plant == "stated without a citation":
        changed[0].pop("citations")
    else:  # Fisher's test and the comparisons' only record; one no element needs alone
        gone = ("custom:r4b-ae-fisher" if plant == "the comparisons' record dropped"
                else "custom:r4b-cm-texts")
        changed = [record for record in changed if record["id"] != gone]
        assert len(changed) == len(records) - 1
    assert record_problems(root, event_data, changed) != []


# ---- the exceptions file --------------------------------------------------------------

EXCEPTIONS = "gold/exceptions/csr-real-4b.yaml"
# The order the CSR prints the rows in, which the rows entries state (S2's proof
# other_order; custom:r4b-ae-sort, custom:r4b-cm-sort): the organ classes (classes) A to
# Z and under each the terms (ingredients) by their count in one column, largest first.
# On the invented data: myocardial infarction (2 in the high dose) before atrial
# fibrillation (0); the alimentary tract before the nervous system, and acetylsalicylic
# acid (1 in placebo) before paracetamol (0).
CSR_ORDER = {
    "Out14-5-01": ["ANY BODY SYSTEM", "CARDIAC DISORDERS", "MYOCARDIAL INFARCTION",
                   "ATRIAL FIBRILLATION", GENERAL[:40], SITE[:38], "NERVOUS SYSTEM DISORDERS",
                   "SYNCOPE"],
    "Out14-5-02": [label for label, _ in TABLE_5_02],
    "Out14-7-04": ["Patients receiving at least one concomitant medication",
                   "ALIMENTARY TRACT AND METABOLISM", "OMEPRAZOLE", "NERVOUS SYSTEM",
                   "ACETYLSALICYLIC ACID", "PARACETAMOL", "UNCODED", "UNCODED"],
}
SORTS = {"Out14-5-01": "custom:r4b-ae-sort", "Out14-5-02": "custom:r4b-ae-sort",
         "Out14-7-04": "custom:r4b-cm-sort"}
# The SAP's page of each template whose footnotes the AE tables print (13 and 14).
QUOTED_PAGES = {"Out14-5-01": 32, "Out14-5-02": 33}


def footnote_entries(page: int) -> list[tuple]:
    """The texts entries of an AE table: footnotes 1 and 5 are the SAP's notes, worded
    otherwise in the CSR (quoted); the CSR's footnote 4 adds the sentence of its p-value
    flag (display_flag, citing the decision of the p-value cells)."""
    quoted = {"kind": "quoted", "doc": "sap", "page": page}
    return [("footnote 1", "custom:r4b-footnotes", quoted),
            ("footnote 4", "custom:r4b-pvalue-display", {"kind": "display_flag"}),
            ("footnote 5", "custom:r4b-footnotes", quoted)]


@pytest.fixture(scope="module")
def exceptions(root) -> dict:
    return yaml.safe_load((root / KIT / EXCEPTIONS).read_text(encoding="ascii"))


def in_other_order(root, data: dict, layout: dict, proof: dict) -> list[str]:
    """The labels of the body rows of a layout's grid with every terms block sorted by the
    keys of an other_order proof (layouts.resorted, as the build's comparison sorts them)."""
    event = ars.index(data)
    known = registries.load(root)
    rows = {row["id"]: row for row in ard.run(event, known, ars.bind(event, known, {}),
                                              tables())}
    other, problems = layouts.resorted(layouts.parse(layout), proof)
    assert problems == [], problems
    made = grid.build(event, other, rows)
    return [row["label"] for row in made["rows"]
            if row.get("section") != layouts.HEADER_SECTION]


@pytest.mark.parametrize("output", OUTPUTS)
def test_the_rows_entries_give_the_csr_order(root, event_data, layout_data, exceptions,
                                             output):
    entry = exceptions["rows"][output]
    assert (entry["class"], entry["decision"]) == ("rule_choice", SORTS[output])
    assert entry["proof"]["kind"] == "other_order"
    assert in_other_order(root, event_data, layout_data[output],
                          entry["proof"]) == CSR_ORDER[output]


@pytest.mark.parametrize("plant, output", [
    ("another column", "Out14-5-01"), ("by the count over all arms", "Out14-7-04")])
def test_a_planted_defect_of_a_rows_entry_gives_another_order(root, event_data, layout_data,
                                                              exceptions, plant, output):
    proof = copy.deepcopy(exceptions["rows"][output]["proof"])
    if plant == "another column":
        proof["column"] = "Xanomeline Low n(%) [AEs]"
    else:
        proof["sort"] = "descending"
        proof.pop("column")
    assert in_other_order(root, event_data, layout_data[output], proof) != CSR_ORDER[output]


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
    assert sorted(kitexceptions.cells(folder, files)) == list(OUTPUTS)
    assert sorted(kitexceptions.rows(folder, files)) == list(OUTPUTS)
    texts = kitexceptions.texts(folder, files)
    assert {output: [(entry["part"], entry["decision"], entry["proof"])
                     for entry in entries] for output, entries in texts.items()} == {
        output: footnote_entries(page) for output, page in QUOTED_PAGES.items()}
    assert uncited(exceptions, records) == []


def test_an_entry_citing_no_record_is_found(exceptions, records):
    planted = copy.deepcopy(exceptions)
    planted["cells"]["Out14-7-04"][0]["decision"] = "custom:r4b-nowhere"
    assert uncited(planted, records) == ["custom:r4b-nowhere"]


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


# ---- the tables on the pilot's data, against the CSR ----------------------------------
# The pilot's data from the fetch cache: the reference ADSL and ADAE (the build's own,
# equal to them: P2), ADCM built by our project from SDTM CM; the CSR's pages and the
# SAP's. Without the cache or poppler's pdftotext the tests are skipped; under
# SPECFIRST_STRICT=1 (a gate) they fail. Each grid goes through the two comparisons of
# `specfirst check`: the event's list of contents against the order the grid shows the
# analyses in (`grid.compare_reference`), and the CSR with the entries of the exceptions
# file (`build.csr_against`; the kit's cell entries handed over, as the check does).

PILOT_FILES = {"ADSL": "gold/reference/adam/adsl.parquet",
               "ADAE": "gold/reference/adam/adae.parquet",
               "CM": "inputs/data/sdtm/cm.parquet", "CSR": "gold/reference/csr/CSR.pdf",
               "SAP": "inputs/docs/sap.pdf"}
# Per output: cells, cells that differ, rows moved by the other order, runs of equal rank
# in the CSR's order, lines of the CSR that go on with a label.
COMPARED = {"Out14-5-01": (1275, 987, 200, 0, 41), "Out14-5-02": (25, 13, 2, 1, 1),
            "Out14-7-04": (138, 45, 42, 0, 0)}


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
    for name in ("project.yaml", "adcm.yaml"):
        shutil.copy(root / KIT / "gold" / "adam" / name, folder / "gold" / "adam" / name)
    shutil.copy(found["CM"], folder / "inputs" / "data" / "sdtm" / "cm.parquet")
    adsl = runner.SpecPlan("ADSL", "adsl", {}, {}, {}, (), pq.read_table(found["ADSL"]))
    adam = folder / "adam"
    adam.mkdir()
    shutil.copy(found["ADSL"], adam / "adsl.parquet")
    shutil.copy(found["ADAE"], adam / "adae.parquet")
    (made,) = runner.run_project(folder, "gold/adam/project.yaml", "inputs/data/sdtm",
                                 upstream=[adsl])
    pq.write_table(made.table, adam / "adcm.parquet")
    spec = next(spec for spec in kit.results if spec.id == "csr-real-4b")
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
             cells: dict | None = None, order: object = "kit") -> tuple:
    """The two comparisons of `specfirst check` on one grid: the problems of the event's
    list of contents against the grid's order, and the comparison with the CSR."""
    event = event or pilot["event"]
    cells = pilot["cells"] if cells is None else cells
    parsed = layouts.parse(layout)
    made = grid.build(event, parsed, pilot["rows"])
    listed = grid.compare_reference(event, parsed, made, pilot["rows"], {}).problems
    against = build.csr_against(
        made, pilot["tables"][output], event, parsed, pilot["rows"], cells.get(output, []),
        pilot["records"], pilot["texts"].get(output, []), pilot["catalogue"], set(),
        pilot["orders"][output] if order == "kit" else order, pilot["pages"], kit_cells=cells)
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


def test_a_list_of_contents_in_the_columns_order_is_found(pilot, event_data, layout_data):
    planted = copy.deepcopy(event_data)
    entry = next(item for item in planted["mainListOfContents"]["contentsList"]["listItems"]
                 if item.get("outputId") == "Out14-5-02")
    items = entry["sublist"]["listItems"]
    names = [item["analysisId"] for item in items]
    at = names.index("An_TESAE_SocPt_PboHigh")
    items[at], items[at + 1] = items[at + 1], items[at]
    listed, _ = compared(pilot, layout_data["Out14-5-02"], "Out14-5-02", ars.index(planted))
    assert listed != []


@pytest.mark.parametrize("plant, output", [
    ("a cell entry dropped", "Out14-7-04"), ("no rows entry", "Out14-5-01"),
    ("no rows entry", "Out14-5-02"), ("p-values without the flag", "Out14-5-01")])
def test_a_planted_defect_of_the_exceptions_is_found(pilot, layout_data, plant, output):
    """14-5.02's rows entry is held here, on the pilot's data: the invented data give it
    one term, whose order no entry can change."""
    cells = copy.deepcopy(pilot["cells"])
    order = "kit"
    if plant == "a cell entry dropped":
        cells[output].pop()
    elif plant == "no rows entry":
        order = None
    else:
        for entry in cells[output]:
            entry["proof"].get("pvalue", {}).get("p", {}).pop("flag", None)
    _, against = compared(pilot, layout_data[output], output, cells=cells, order=order)
    assert against.problems != []
    if plant == "p-values without the flag":  # a p-value cell, of the columns c4 and c5
        assert any(problem.startswith(f"cell:{output}/r") and
                   problem.split(":", 2)[1].rsplit("/", 1)[1] in ("c4", "c5")
                   for problem in against.problems)
