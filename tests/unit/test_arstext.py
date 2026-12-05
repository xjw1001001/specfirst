"""The text of the ARS from the decision records (ADR-024, decision 3; specfirst.compile.arstext).

On the draft pair (catalog@3, open-default@3): the reason of each table
family from its record of tfl.output.include, the sponsor term SAFETY of the
safety tables, the citations of the records as document references, the
statements as descriptions (through the lineage of the compiled specs), the
population line of the Title section, and nothing of it in a compile of a
catalog of records of version 0.
"""

from __future__ import annotations

import copy

import pytest

from specfirst.compile import arstext, checks
from specfirst.compile import house as house_module
from specfirst.compile.compiler import canonical_json, compile_decisions
from specfirst.compile.standard_form import StandardForm
from specfirst.paths import cache_dir

PAIR = ("catalog@3", "open-default@3")
REFERENCE = "../house"
SAFETY = {"sponsorTermId": "TermEx_Purpose_SAFETY"}


@pytest.fixture(scope="module")
def standard(root):
    return house_module.load_pair(root, *PAIR)


def _include(records: list[dict], unit: str, **changes) -> None:
    record = next(r for r in records if r["id"] == "tfl.output.include" and r["unit"] == unit)
    record.update(changes)


@pytest.fixture(scope="module")
def records(standard):
    """The base vector as records of version 1: a house default where the base vector takes
    it, otherwise stated in the SAP; the output of each table family planned for another
    reason (the protocol, a house default, an answer, the SAP)."""
    catalog, house = standard
    defaults = {(r["id"], r["unit"]): r for r in house_module.default_records(catalog, house)}
    form = StandardForm(catalog)
    found = []
    for record in checks.base_vector(catalog, house):
        key = (record["id"], record["unit"])
        if key in defaults and defaults[key]["value"] == record["value"]:
            found.append(copy.deepcopy(defaults[key]))
            continue
        found.append({**record, "status": "stated", "source": "document_rule",
                      "scoring": "scored", "statement": form.render(*key, record["value"]),
                      "citations": [{"doc": "sap", "anchor": f"S-{key[0]}", "quote": "q"}]})
    _include(found, "tfl-demographics", status="stated", source="document_rule",
             citations=[{"doc": "protocol", "anchor": "14.1", "quote": "q"}])
    _include(found, "tfl-ae-summary", status="default", source="house_default",
             citations=[{"doc": "house", "anchor": "tfl.output.include/tfl-ae-summary",
                         "quote": "q"}])
    _include(found, "tfl-ae-soc-pt", status="stated", source="study_input",
             citations=[{"doc": "answers", "anchor": "ASK-1", "quote": "q"}])
    _include(found, "tfl-vitals-by-visit", status="stated", source="document_rule",
             citations=[{"doc": "sap", "anchor": "14.3", "quote": "q"}])
    return found


@pytest.fixture(scope="module")
def annotated(standard, records):
    catalog, house = standard
    compiled = compile_decisions(catalog, house, records, REFERENCE)
    plain = copy.deepcopy(compiled.ars)
    # What compiler.bind_tables would prove by mutation for one analysis (it costs a
    # compile per other value of every decision; test_compile.py holds it).
    compiled.binds[("tfl.population", "tfl-ae-summary")] = ["ars:An_AESUM_ANY"]
    arstext.annotate(catalog, house, records, compiled)
    return compiled, plain


def _analysis(doc: dict, analysis_id: str) -> dict:
    return next(a for a in doc["analyses"] if a["id"] == analysis_id)


def _element(doc: dict, name: str, element_id: str) -> dict:
    return next(e for e in doc[name] if e["id"] == element_id)


def _statement(records: list[dict], entry_id: str) -> str:
    return next(r["statement"] for r in records if r["id"] == entry_id)


def _cited(analysis: dict) -> set[tuple[str, str]]:
    return {(reference["referenceDocumentId"], name)
            for reference in analysis.get("documentRefs") or []
            for page in reference.get("pageRefs") or [] for name in page["pageNames"]}


def test_default_records_are_the_defaults_read_back(standard):
    catalog, house = standard
    found = house_module.default_records(catalog, house)
    assert [(r["id"], r["unit"], r["value"]) for r in found] == \
        [(r["id"], r["unit"], r["value"]) for r in house_module.defaults(catalog, house)]
    per_family = next(r for r in found if r["id"] == "tfl.output.include")
    assert per_family["status"] == "default" and per_family["source"] == "house_default"
    assert per_family["citations"][0]["doc"] == "house"
    assert per_family["citations"][0]["anchor"] == f"tfl.output.include/{per_family['unit']}"


def test_compiled_ars_holds_no_text_of_the_records(annotated):
    """The scorer and bind_tables compare the compiled ARS: it stays value-pure."""
    _, plain = annotated
    assert not any("documentRefs" in a or "description" in a for a in plain["analyses"])
    assert "referenceDocuments" not in plain
    assert _analysis(plain, "An_AESUM_ANY")["reason"] == {"controlledTerm": "SPECIFIED IN SAP"}


def test_the_reason_follows_the_record_of_the_output(annotated):
    doc = annotated[0].ars
    assert _analysis(doc, "An_DM_N")["reason"] == {"controlledTerm": "SPECIFIED IN PROTOCOL"}
    assert _analysis(doc, "An_AESUM_ANY")["reason"] == \
        {"sponsorTermId": "TermEx_Reason_HOUSE_DEFAULT"}
    assert _analysis(doc, "An_AESOCPT_N")["reason"] == \
        {"sponsorTermId": "TermEx_Reason_STUDY_INPUT"}
    vitals = [a for a in doc["analyses"] if a["id"].startswith("An_VS")]
    assert vitals and all(a["reason"] == {"controlledTerm": "SPECIFIED IN SAP"} for a in vitals)
    assert annotated[0].warnings == []


def test_the_safety_tables_have_the_sponsor_purpose(annotated):
    doc = annotated[0].ars
    for analysis in doc["analyses"]:
        if analysis["id"].startswith("An_DM"):
            assert analysis["purpose"] == {"controlledTerm": "EXPLORATORY OUTCOME MEASURE"}
        else:
            assert analysis["purpose"] == SAFETY, analysis["id"]
    terms = {extension["id"]: [term["submissionValue"] for term in extension["sponsorTerms"]]
             for extension in doc["terminologyExtensions"]}
    assert terms == {"TermEx_Purpose": ["SAFETY"],
                     "TermEx_Reason": ["HOUSE DEFAULT", "STUDY INPUT"]}


def test_descriptions_are_the_statements_of_the_records(annotated, records):
    doc = annotated[0].ars
    itt = _element(doc, "analysisSets", "AnalysisSet_ITT")["description"]
    assert itt == _statement(records, "pop.randomized.rule")
    # TRTEMFL derives from the working columns the decisions of emergence write.
    teae = _element(doc, "dataSubsets", "Dss_TEAE")["description"]
    for entry_id in ("ae.teae.start", "ae.teae.end", "ae.teae.no_start", "trt.start.source"):
        assert _statement(records, entry_id) in teae, entry_id
    assert "related" not in teae
    related = _element(doc, "dataSubsets", "Dss_TEAE_Related")["description"]
    assert _statement(records, "ae.related.values") in related
    # An analysis: the records that bind it (here by hand) and its variable's.
    population = next(r for r in records
                      if r["id"] == "tfl.population" and r["unit"] == "tfl-ae-summary")
    assert _analysis(doc, "An_AESUM_ANY")["description"] == population["statement"]


def test_document_references_are_the_citations(annotated, records):
    compiled = annotated[0]
    doc = compiled.ars
    cited = _cited(_analysis(doc, "An_AESUM_ANY"))
    for record in records:
        if record["id"] in ("ae.teae.start", "pop.safety.rule", "tfl.population") and \
                record["unit"] in ("mod-ae-emergence", "mod-populations", "tfl-ae-summary"):
            for citation in record["citations"]:
                assert (citation["doc"], citation["anchor"]) in cited, record["id"]
    assert ("protocol", "14.1") not in cited
    assert ("protocol", "14.1") not in _cited(_analysis(doc, "An_DM_N"))  # not a binding
    names = {d["id"]: d["name"] for d in doc["referenceDocuments"]}
    assert names["house"] == "House standard open-default@3"
    assert names["sap"] == "Statistical analysis plan"
    assert set(names) == {ref["referenceDocumentId"] for a in doc["analyses"]
                          for ref in a.get("documentRefs") or []}
    assert compiled.files["ars/reporting-event.json"] == canonical_json(doc)
    assert checks.ars_problems(doc, {}) == []


def test_the_title_names_the_population(annotated):
    doc = annotated[1]
    titles = {output["id"]: [entry["subSection"]["text"]
                             for section in output["displays"][0]["display"]["displaySections"]
                             if section["sectionType"] == "Title"
                             for entry in section["orderedSubSections"]]
              for output in doc["outputs"]}
    assert titles["Out_DM"][1] == "Intent-to-Treat Population"
    assert titles["Out_AESUM"][1] == "Safety Population"


def test_the_annotated_event_fits_the_ars_schema(root, annotated):
    path = cache_dir(root) / checks.ARS_SCHEMA[0] / checks.ARS_SCHEMA[1]
    if not path.is_file():
        pytest.skip("no fetch cache: the gate checks the compiled ARS on the real schema")
    assert checks.ars_problems(annotated[0].ars, checks.load_ars_schema(cache_dir(root))) == []


def test_a_record_without_a_reason_keeps_the_template(standard, records):
    catalog, house = standard
    changed = copy.deepcopy(records)
    _include(changed, "tfl-vitals-by-visit", status="conflict", source="none",
             citations=[{"doc": "define-adam", "anchor": "ADVS", "quote": "q"},
                        {"doc": "csr", "anchor": "14.3", "quote": "q"}])
    compiled = compile_decisions(catalog, house, changed, REFERENCE)
    arstext.annotate(catalog, house, changed, compiled)
    vitals = _analysis(compiled.ars, "An_VS_N")
    assert vitals["reason"] == {"controlledTerm": "SPECIFIED IN SAP"}
    assert any(w.startswith("tfl-vitals-by-visit: the record of tfl.output.include (conflict)")
               for w in compiled.warnings)


def test_unused_sponsor_terms_are_dropped(standard, records):
    catalog, house = standard
    changed = copy.deepcopy(records)
    for unit in ("tfl-ae-summary", "tfl-ae-soc-pt", "tfl-vitals-by-visit"):
        _include(changed, unit, value={"rule": "not_included"})
    compiled = compile_decisions(catalog, house, changed, REFERENCE)
    assert "terminologyExtensions" not in compiled.ars  # SAFETY: no safety table
    arstext.annotate(catalog, house, changed, compiled)
    assert "terminologyExtensions" not in compiled.ars  # the protocol: no sponsor term


def test_version_0_is_left_alone(root):
    catalog, house = house_module.load_pair(root, "catalog@2", "open-default@2")
    base = checks.base_vector(catalog, house)
    compiled = compile_decisions(catalog, house, base, REFERENCE)
    files, ars = dict(compiled.files), copy.deepcopy(compiled.ars)
    arstext.annotate(catalog, house, base, compiled)
    assert compiled.files == files and compiled.ars == ars
