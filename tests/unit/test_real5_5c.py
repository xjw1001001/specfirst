"""real-5, the efficacy tables of csr-real-5c (ADR-012, ADR-015 and its amendment of
real-5): CSR Tables 14-3.02, 14-3.04 and 14-3.06 (CIBIC+ by a linear model), 14-3.07
(ADAS-Cog of the completers), 14-3.08 and 14-3.09 (ADAS-Cog of each sex), 14-3.12 (the
mean NPI-X total score, on ADNPIMN, a dataset of our own: tests/unit/test_real5_adam.py).

The first tests read the kit's own files alone. The others run both engines on the pilot's
ADaM from the fetch cache and hold each grid against its CSR page, as `specfirst check`
does; the models are R only (ADR-015), so they need R, poppler and the cache, and are
skipped without them (under SPECFIRST_STRICT=1, a gate, they fail). Each check is also
shown to fail on a planted defect (R5). No text of the CSR stands here.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
from types import SimpleNamespace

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
    nodocument,
    references,
    rengine,
    runner,
)
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from specfirst.paths import cache_dir
from tests import r_engine

KIT = "kits/cdiscpilot01"
SET = "csr-real-5c"
EVENT = f"{KIT}/gold/events/{SET}.json"
EXCEPTIONS = f"gold/exceptions/{SET}.yaml"
DATASETS = ("ADSL", "ADQSADAS", "ADQSCIBC", "ADQSNPIX")
# Output -> (CSR table, page, cells of the grid, cells the CSR prints).
TABLES = {"Out14-3-02": ("14-3.02", 50, 33, 22), "Out14-3-04": ("14-3.04", 52, 33, 22),
          "Out14-3-06": ("14-3.06", 54, 33, 22), "Out14-3-07": ("14-3.07", 55, 51, 40),
          "Out14-3-08": ("14-3.08", 56, 51, 40), "Out14-3-09": ("14-3.09", 57, 51, 40),
          "Out14-3-12": ("14-3.12", 60, 42, 31)}
RECORDS = ("custom:r5c-cibic-model", "custom:r5c-completers", "custom:r5c-sex",
           "custom:r5c-npi-mean", "custom:r5c-npi-model", "custom:r5c-npi-baseline",
           "custom:r5c-texts")
ELEMENTS = ("analysisSets", "dataSubsets", "analyses", "outputs")


@pytest.fixture(scope="module")
def event_data(root) -> dict:
    return json.loads((root / EVENT).read_text(encoding="ascii"))


@pytest.fixture(scope="module")
def layout_data(root) -> dict[str, dict]:
    return {name: yaml.safe_load((root / KIT / "gold" / "layout" / f"{name}.yaml").read_text(
        encoding="ascii")) for name in TABLES}


@pytest.fixture(scope="module")
def records(root) -> list[dict]:
    """The records that decide these tables: the part's own and those of real-5a and 5b."""
    folder = root / KIT / "gold" / "decisions"
    return [*decisions.load(folder / f"{SET}.jsonl"), *decisions.load(folder / "efficacy.jsonl")]


# ---- the kit's own files ----------------------------------------------------------------


def test_the_kit_builds_the_seven_tables_from_their_pages(root):
    kit = kits.load_kit(root, gates.PILOT)
    spec = next(spec for spec in kit.results if spec.id == SET)
    assert spec.ars == f"gold/events/{SET}.json"
    assert {display.output: (display.reference.table, display.reference.page)
            for display in spec.displays} == {name: row[:2] for name, row in TABLES.items()}
    assert f"gold/decisions/{SET}.jsonl" in kit.decisions and EXCEPTIONS in kit.exceptions


def test_the_event_and_its_layouts_fit(event_data, layout_data):
    event = ars.index(event_data)
    assert event.problems == []
    assert len(event.analyses) == 40
    for name, data in layout_data.items():
        assert layouts.problems(layouts.parse(data, name), event) == []


def record_problems(root, event_data: dict, records: list[dict]) -> list[str]:
    """The problems of the records against the events they bind, each element of this event
    that no record binds, and each record of the part that is missing."""
    known = registries.load(root)
    events = []
    for name in ("efficacy-adas", "efficacy-cibic"):
        other = ars.index(json.loads((root / KIT / "gold" / "events" / f"{name}.json").read_text(
            encoding="ascii")))
        events.append((other, ars.bind(other, known, {})))
    event = ars.index(event_data)
    events.append((event, ars.bind(event, known, {})))
    own = yaml.safe_load((root / KIT / "gold" / "adam" / "adnpimn.yaml").read_text(
        encoding="ascii"))
    _, found = decisions.problems(root, records, events, known,
                                  standard=houses.load_pair(root, "catalog@4", "open-default@4"),
                                  columns={f"adam:ADNPIMN.{column['name']}"
                                           for column in own["columns"]})
    bound = {element for record in records for element in record.get("binds", [])}
    unbound = sorted(f"ars:{item['id']}" for key in ELEMENTS for item in event_data[key]
                     if f"ars:{item['id']}" not in bound)
    return [problem for problem in found if "the last visit is held on the built data"
            not in problem] + [f"{element}: no record binds it" for element in unbound] + [
        f"{name}: missing" for name in RECORDS if name not in {r["id"] for r in records}]


def test_the_records_fit_and_bind_every_element(root, event_data, records):
    # The header counts of the efficacy population stand under the record of that set.
    assert record_problems(root, event_data, records) == [
        "ars:An_ANCOVA_EFF_N: no record binds it"]
    own = [record for record in records if record["id"] in RECORDS]
    assert all(record["statement"].endswith("(Recommended, pending SME review.)")
               for record in own)
    # A point a record names is proposed for the clinical SME (ADR-030, decision 7).
    assert {record["id"]: record["review"] for record in own if "review" in record} == {
        name: {"state": "proposed", "by": "clinical-sme", "point": point} for name, point in (
            ("custom:r5c-cibic-model", "SME-158"), ("custom:r5c-texts", "SME-155"),
            ("custom:r5c-npi-mean", "SME-150"), ("custom:r5c-npi-baseline", "SME-151"))}


def _parameter(event: dict, analysis: str, name: str, value: list) -> None:
    item = next(a for a in event["analyses"] if a["id"] == analysis)
    held = [p for p in item["programmingCode"]["parameters"] if p["name"] != name]
    item["programmingCode"]["parameters"] = [*held, {"name": name, "value": value}]


@pytest.mark.parametrize(("plant", "message"), [
    ("a covariate in the CIBIC+ model", "custom:r5c-cibic-model: ars:An_CIBA_W24_PwPbo"),
    ("no covariate in the completers' model", "custom:eff-model-terms: ars:An_COMP_W24_Dose"),
    ("the summary of CIBIC+ unbound", "ars:An_CIBA_W24_Aval: no record binds it"),
    ("the men unbound", "ars:DS_SEX_M: no record binds it"),
    ("no covariate in the model of the NPI-X mean", "custom:r5c-npi-model: ars:An_NPIM_Dose"),
])
def test_a_planted_defect_of_a_record_or_a_model_is_found(root, event_data, records, plant,
                                                          message):
    event, changed = copy.deepcopy(event_data), copy.deepcopy(records)
    if plant == "a covariate in the CIBIC+ model":
        _parameter(event, "An_CIBA_W24_PwPbo", "covariates", ["AVISITN"])
    elif plant == "no covariate in the completers' model":
        _parameter(event, "An_COMP_W24_Dose", "covariates", [])
    elif plant == "no covariate in the model of the NPI-X mean":
        _parameter(event, "An_NPIM_Dose", "covariates", [])
    else:
        name, element = (("custom:eff-cibic-records", "ars:An_CIBA_W24_Aval")
                         if "CIBIC+" in plant else ("custom:r5c-sex", "ars:DS_SEX_M"))
        next(r for r in changed if r["id"] == name)["binds"].remove(element)
    assert any(message in problem for problem in record_problems(root, event, changed))


# ---- the records and the event against the pinned documents ---------------------------------


def _missing(why: str) -> None:
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(why)
    pytest.skip(why)


def _cached(root, kit, path: str):
    """A pinned public file of the kit in the fetch cache; the test is skipped without it."""
    entry = next(entry for entry in kit.files if entry.path == path)
    found = cache_dir(root) / entry.source / entry.origin
    if not found.is_file():
        _missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
    return found


def test_every_quote_stands_in_its_document(root, event_data, records):
    kit = kits.load_kit(root, gates.PILOT)
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    quotes = decisions.Quotes({doc.id: _cached(root, kit, doc.file) for doc in kit.documents})
    cited = [(record["id"], quote["doc"], quote["quote"]) for record in records
             if record["id"] in RECORDS for quote in record.get("citations", [])]
    assert len(cited) == 20 and {name for name, _, _ in cited} == set(RECORDS)
    assert [item for item in cited if not quotes.found(*item[1:])] == []
    # Planted: a quote with one word changed does not stand.
    _, doc, quote = cited[0]
    assert not quotes.found(doc, quote.replace("site", "center"))


def test_the_event_fits_the_ars_schema(root, event_data):
    kit = kits.load_kit(root, gates.PILOT)
    schema = json.loads(_cached(root, kit, "gold/spec/ars/ars_ldm.schema.json").read_text(
        encoding="utf-8"))
    assert ars.schema_problems(event_data, schema) == []
    planted = copy.deepcopy(event_data)
    del planted["analyses"][0]["methodId"]
    assert ars.schema_problems(planted, schema) != []


# ---- the tables on the pilot's data, against the CSR --------------------------------------


def rows_of(root, work, data: dict, tables: dict, subject_key: str) -> tuple[ars.Event, dict]:
    """The event of `data` and its gold rows, as the build makes them: the Python engine's,
    and the R engine's of the model-based methods."""
    event, known = ars.index(data), registries.load(root)
    assert event.problems == [], event.problems
    binding = ars.bind(event, known, {})
    work.mkdir(parents=True, exist_ok=True)
    path = work / "event.json"
    path.write_text(json.dumps(data), encoding="ascii")
    python = ard.run(event, known, binding, tables, subject_key)
    other, meta, _ = rengine.run(root, work / "r", path, registries.json_path(root), binding,
                                 tables, subject_key)
    assert rengine.data_problems(meta, tables) == []
    return event, {row["id"]: row for row in build.gold_rows(python, other, known)}


def own_dataset(root, folder, name: str, inputs: dict[str, pa.Table]) -> pa.Table:
    """A dataset of our own (ADR-044, decision 5), built by its spec from built datasets."""
    spec = f"{name.lower()}.yaml"
    place = folder / "own" / "gold" / "adam"
    place.mkdir(parents=True)
    (folder / "own" / "sdtm").mkdir()
    shutil.copy(root / KIT / "gold" / "adam" / spec, place / spec)
    (place / "project.yaml").write_text(
        f'yamaa: "1.0"\ntype: project\nadam:\n  specs:\n    - {spec}\n', encoding="ascii")
    plans = runner.run_project(folder / "own", "gold/adam/project.yaml", "sdtm", upstream=[
        runner.SpecPlan(key, key.lower(), {}, {}, {}, (), table)
        for key, table in inputs.items()])
    return plans[0].table


@pytest.fixture(scope="module")
def pilot(root, event_data, tmp_path_factory) -> dict:
    kit = kits.load_kit(root, gates.PILOT)
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    # The kit's pinned public files, read from the fetch cache.
    found = {**{name: _cached(root, kit, f"gold/reference/adam/{name.lower()}.parquet")
                for name in DATASETS},
             "CSR": _cached(root, kit, "gold/reference/csr/CSR.pdf"),
             "SAP": _cached(root, kit, "inputs/docs/sap.pdf")}
    documents = {item.id: _cached(root, kit, item.file) for item in kit.documents}
    r_engine.need()
    folder = tmp_path_factory.mktemp("real5c")
    adam = folder / "adam"
    adam.mkdir()
    for name in DATASETS:
        shutil.copy(found[name], adam / f"{name.lower()}.parquet")
    pq.write_table(own_dataset(root, folder, "ADNPIMN", {"ADQSNPIX": pq.read_table(
        adam / "adqsnpix.parquet")}), adam / "adnpimn.parquet")
    spec = next(spec for spec in kit.results if spec.id == SET)
    tables = ard.load_tables(adam, ars.columns(ars.index(event_data), spec.subject_key))
    event, rows = rows_of(root, folder / "gold", event_data, tables, spec.subject_key)
    held = {}
    for name in kit.decisions:
        held.update({record["id"]: record for record in decisions.load(root / KIT / name)})
    return {"spec": spec, "folder": folder, "event": event, "rows": rows,
            "records": held, "catalogue": accepted.load(root, kit.accepted or accepted.DEFAULT),
            "tables": {display.output: references.read(found["CSR"], display.reference)
                       for display in spec.displays},
            "cells": kitexceptions.cells(root / KIT, [EXCEPTIONS]),
            "texts": kitexceptions.texts(root / KIT, [EXCEPTIONS]),
            "documents": nodocument.whole_documents(SimpleNamespace(documents=[
                SimpleNamespace(id=key, file=path) for key, path in documents.items()]), folder),
            "pages": lambda doc, number: csrparse.page_text(found[doc.upper()], number)}


def compared(pilot: dict, layout: dict, output: str, event: ars.Event | None = None,
             rows: dict | None = None, cells: dict | None = None) -> tuple:
    """The problems of the event's list of contents against the grid's order, and the
    comparison of the grid with the CSR."""
    event, rows = event or pilot["event"], rows or pilot["rows"]
    cells = pilot["cells"] if cells is None else cells
    parsed = layouts.parse(layout, output)
    made = grid.build(event, parsed, rows)
    listed = grid.compare_reference(event, parsed, made, rows, {}).problems
    against = build.csr_against(
        made, pilot["tables"][output], event, parsed, rows, cells.get(output, []),
        pilot["records"], pilot["texts"].get(output, []), pilot["catalogue"], set(), None,
        pilot["pages"], kit_cells=cells, documents=pilot["documents"])
    return listed, against


# Output -> the cells of its other records (ADR-053), besides three confidence limits.
OTHER_RECORDS = {"Out14-3-12": 7}


@pytest.mark.parametrize("output", list(TABLES))
def test_every_cell_equals_the_csr_or_has_its_entry(pilot, layout_data, output):
    listed, against = compared(pilot, layout_data[output], output)
    assert listed == []
    assert (against.cells, against.printed) == TABLES[output][2:]
    assert against.problems == []
    assert set(against.classified) == set(against.differing)
    assert sorted(against.proofs.values()) == (
        ["other_pattern"] * 3 + ["other_records"] * OTHER_RECORDS.get(output, 0))
    # The texts: identical or accepted, but for the title and the fourth note of 14-3.07.
    assert against.texts_classified == ({"title 2": "rule_choice", "footnote 4": "rule_choice"}
                                        if output == "Out14-3-07" else {})


def _subset(event: dict, name: str) -> list[dict]:
    return next(s for s in event["dataSubsets"] if s["id"] == name)["compoundExpression"][
        "whereClauses"]


# Plant -> the output that must see it, and at least how many of its cells differ.
PLANTS = {"values carried forward among the completers": ("Out14-3-07", 20),
          "every efficacy subject for the completers": ("Out14-3-07", 20),
          "the women under the table of the men": ("Out14-3-08", 30),
          "Week 16 for Week 24": ("Out14-3-02", 10),
          "the site left out of the model": ("Out14-3-04", 5),
          "the mean ADQSNPIX brings": ("Out14-3-12", 15)}


def _run_of(plant: str) -> str:
    """The run a plant is in: the two of Table 14-3.07 are in two."""
    return "second" if plant.startswith("every") else "first"


@pytest.fixture(scope="module")
def planted(root, pilot, event_data) -> dict[str, tuple]:
    """The event with the defects of PLANTS, each in the analyses of one output, run by
    both engines: two runs for six defects."""
    made = {"first": copy.deepcopy(event_data), "second": copy.deepcopy(event_data)}
    first = made["first"]
    observed = _subset(first, "DS_ADAS_W24_OBS")
    observed[:] = [c for c in observed if c["condition"]["variable"] != "DTYPE"]
    for subset, variable, value in (("DS_ADAS_W24_M", "SEX", "F"),
                                    ("DS_CIBIC_W24", "AVISIT", "Week 16")):
        clause = next(c for c in _subset(first, subset)
                      if c["condition"]["variable"] == variable)
        clause["condition"]["value"] = [value]
    for part in ("Dose", "PwPbo", "PwLow"):
        _parameter(first, f"An_CIBA_W08_{part}", "factors", [])
    for item in first["analyses"]:  # the parameter NPTOTMN of the dataset ADNPIMN reads
        if item["dataset"] == "ADNPIMN":
            item["dataset"] = "ADQSNPIX"
    for clause in _subset(first, "DS_NPIM"):
        clause["condition"]["dataset"] = "ADQSNPIX"
        if clause["condition"]["variable"] == "AVISIT":
            clause["condition"].update(variable="AVISITN", value=["98"])
    completers = next(s for s in made["second"]["analysisSets"]
                      if s["id"] == "AnalysisSet_COMP24")
    completers["compoundExpression"]["whereClauses"].pop()
    key = pilot["spec"].subject_key
    return {name: rows_of(root, pilot["folder"] / name, data, ard.load_tables(
        pilot["folder"] / "adam", ars.columns(ars.index(data), key)), key)
            for name, data in made.items()}


@pytest.mark.parametrize("plant", list(PLANTS))
def test_a_planted_defect_of_the_event_differs_from_the_csr(pilot, planted, layout_data, plant):
    output, least = PLANTS[plant]
    _, against = compared(pilot, layout_data[output], output, *planted[_run_of(plant)])
    assert len(against.differing) >= least
    assert against.problems != []


@pytest.mark.parametrize("plant", ["an entry dropped", "an entry for a cell that is equal",
                                   "the decimals of the template"])
def test_a_planted_defect_of_the_entries_is_found(pilot, layout_data, plant):
    output = "Out14-3-06"
    cells = copy.deepcopy(pilot["cells"])
    if plant == "an entry dropped":
        cells[output].pop()
    elif plant == "the decimals of the template":
        cells[output][0]["proof"]["patterns"] = {"lower": "X.XX", "upper": "X.XX"}
    else:
        cells[output].append({**cells[output][0], "cell": f"cell:{output}/r2/c1"})
    _, against = compared(pilot, layout_data[output], output, cells=cells)
    assert against.problems != []


# ---- the proofs of ADR-053 on the pilot's own table and documents -----------------------

NPI, BASELINE = "Out14-3-12", "custom:r5c-npi-baseline"


@pytest.mark.parametrize(("plant", "said"), [
    ("the baseline analysis unbound", "does not bind"),
    ("the pair of another subset", "no twin"),
    ("the pair gone", "no pair of records"),
    ("a cell of the CSR otherwise", "in the table of the other records"),
    ("the twin by other_build", "set no option of an analysis"),
])
def test_the_seven_baseline_cells_fall_together(pilot, layout_data, monkeypatch, plant, said):
    changed = {**pilot, "tables": copy.deepcopy(pilot["tables"]),
               "records": copy.deepcopy(pilot["records"]), "cells": copy.deepcopy(pilot["cells"])}
    pair = decisions.RECORD_PAIRS[BASELINE, NPI]
    if plant == "the baseline analysis unbound":
        changed["records"][BASELINE]["binds"].remove("ars:An_NPIM_Base")
        # the entry's own check needs a bind of the cell: its method
        changed["records"][BASELINE]["binds"].append("ars:Mth_ContSumm")
    elif plant == "the pair of another subset":
        monkeypatch.setitem(decisions.RECORD_PAIRS, (BASELINE, NPI), decisions.RecordPair(
            pair.dataset, (("DS_NPIM", "DS_NPIM"),), pair.variable))
    elif plant == "the pair gone":
        monkeypatch.delitem(decisions.RECORD_PAIRS, (BASELINE, NPI))
    elif plant == "a cell of the CSR otherwise":
        lines = [line for line in changed["tables"][NPI]["lines"] if line["cells"] is not None]
        assert lines[3]["cells"][0]  # a row of the mean, which the pair does not change
        lines[3]["cells"][0] = "1"
    else:
        for item in changed["cells"][NPI]:
            if item["decision"] == BASELINE:
                item["proof"] = {"kind": "other_build",
                                 "analyses": {"An_NPIM_Base": "An_NPIM_Base_All"}}
    _, against = compared(changed, layout_data[NPI], NPI)
    assert "other_records" not in against.proofs.values()
    problems = [problem for problem in against.problems if f"{NPI}/r2/c1" in problem]
    assert len(problems) == 1 and said in problems[0], problems


def test_a_document_states_every_note_but_one(pilot):
    """The bound of five words in a row on the notes of the seven pages: each note template
    6, 7, 8 or 11 has is found in the SAP, and the fourth of Table 14-3.07 nowhere. Counts
    only: no word of the CSR is here (rule 4)."""
    found = {}
    for output, table in pilot["tables"].items():
        for number, note in enumerate(table["footnotes"], start=1):
            stating, unread = nodocument.stating(accepted.footnote_body(note),
                                                 pilot["documents"]())
            assert unread == []
            found[output, number] = "sap" in stating
    assert len(found) == 22
    assert [key for key, stated in found.items() if not stated] == [("Out14-3-07", 4)]


def test_the_pairs_of_records_are_the_kits(pilot, layout_data):
    """A pair names a record of the kit, an output it is for and subsets of the event; its
    proof twin stands in no layout of the kit."""
    subsets = set(pilot["event"].subsets)
    for (name, output), pair in decisions.RECORD_PAIRS.items():
        if output not in TABLES:
            continue
        assert name in pilot["records"]
        assert {subset for sides in pair.subsets for subset in sides} <= subsets
    assert all("An_NPIM_Base_All" not in json.dumps(data) for data in layout_data.values())
