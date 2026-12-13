"""The text of the ARS from the decision records (ADR-024, decision 3; issue #16).

The compiled ARS document (`Compiled.ars`) holds what the values of the
decisions make of the house's templates, and nothing taken from the records
themselves: the scorer (`specfirst.score.candidate`), the binds of
`compiler.bind_tables`, the checks of the variants and the rebuild compare
its elements whole, and a statement or a citation would make two compiles of
one value differ. `annotate` adds that text where a compile is written as a
study's reporting event (`specfirst compile`), for a catalog whose records
are of version 1, after `compiler.bind_tables` has bound the ARS elements:

    reason              every analysis of a table family, from the record of
                        tfl.output.include of its unit: a `stated` record gives
                        SPECIFIED IN PROTOCOL when it cites the protocol, else
                        SPECIFIED IN SAP when it cites the SAP, else the sponsor
                        term STUDY INPUT when it cites the answers to the asks
                        (a record of version 1 that was asked and answered); a
                        `default` record gives the sponsor term HOUSE DEFAULT.
                        Any other record keeps the template's reason, with a
                        warning.
    documentRefs        every analysis: the citations of its records and of the
                        records of its analysis set, data subset and groupings,
                        one reference per document, the anchors as named
                        destinations
    referenceDocuments  one per document cited; the house standard is one
    description         analyses, analysis sets and data subsets: the statements
                        of their records, in the order of the catalog

The records of an analysis are those that bind it (`ars:<ID>`: changing the
record changes the analysis) or bind a column the variable it reads derives
from. The records of an analysis set, a data subset or a grouping are those
that bind a column the variables of its conditions derive from: the rule of
the population or of the subset, not the table that uses it. A variable
derives from the columns its derivation reads, in its dataset or in an ADaM
dataset that dataset reads, and from what they derive from (`lineage`, on
the specs as the compile composes them; a fragment often writes a working
column, as ae.teae.end writes ADAE._TEEND, that TRTEMFL reads).

The purpose (the sponsor term SAFETY of the safety tables) and the line of
the Title section that names the population depend on values only: the
house's templates hold them. Per recommendation, pending SME review.
"""

from __future__ import annotations

import copy

from specfirst.compile import compiler
from specfirst.compile.catalog import Catalog
from specfirst.compile.house import DOCUMENT_ID, House
from specfirst.compile.records import split
from specfirst.compile.standard_form import StandardForm, StandardFormError

INCLUDE = "tfl.output.include"
ANSWERS = "answers"
# The reason a stated record gives, by the first document of this order it cites.
STATED = (
    ("protocol", {"controlledTerm": "SPECIFIED IN PROTOCOL"}),
    ("sap", {"controlledTerm": "SPECIFIED IN SAP"}),
    (ANSWERS, {"sponsorTermId": "TermEx_Reason_STUDY_INPUT"}),
)
DEFAULT = {"sponsorTermId": "TermEx_Reason_HOUSE_DEFAULT"}
REASON_TERMS = {
    "id": "TermEx_Reason",
    "enumeration": "AnalysisReasonEnum",
    "sponsorTerms": [
        {"id": "TermEx_Reason_HOUSE_DEFAULT", "submissionValue": "HOUSE DEFAULT",
         "description": "The house standard plans the output by default; no document of "
                        "the study states it."},
        {"id": "TermEx_Reason_STUDY_INPUT", "submissionValue": "STUDY INPUT",
         "description": "The study answered that the output is planned, when it was asked."},
    ],
}
# The names of the documents a record may cite (specfirst.machine.decisions); any other
# document is named by its ID.
DOCUMENT_NAMES = {
    "protocol": "Protocol",
    "sap": "Statistical analysis plan",
    "define-adam": "Define-XML of the ADaM datasets",
    ANSWERS: "Answers of the study to the asks",
}


def annotate(catalog: Catalog, house: House, records: list[dict],
             compiled: compiler.Compiled) -> None:
    """Add the text of the records to a compile's ARS document (see the module docstring).

    Nothing is done for a catalog of records of version 0, or a compile without
    an ARS document. Call it after `compiler.bind_tables`, and only on a
    compile that is written, never on one that is compared with another.
    """
    if not split(catalog.record_schema) or compiled.ars is None:
        return
    doc = copy.deepcopy(compiled.ars)
    known = {(record.get("id"), record.get("unit")): record for record in records
             if record.get("value") is not None}
    order = {key: number for number, key in enumerate(catalog.keys())}
    binders: dict[str, set[tuple[str, str]]] = {}
    for key, binds in compiled.binds.items():
        if key in known:
            for bind in binds:
                binders.setdefault(bind, set()).add(key)
    form = StandardForm(catalog)
    reaches = lineage(compiled, house)

    def of_reads(reads: set[tuple[str, str]]) -> set[tuple[str, str]]:
        found: set[tuple[str, str]] = set()
        for dataset, variable in reads:
            node = f"adam:{dataset}.{variable}"
            for column in {node} | reaches.get(node, set()):
                found |= binders.get(column, set())
        return found

    def statements(keys: set[tuple[str, str]]) -> str:
        said: list[str] = []
        for key in sorted(keys, key=lambda k: order.get(k, len(order))):
            text = _statement(form, known[key])
            if text and text not in said:
                said.append(text)
        return " ".join(said)

    def describe(element: dict, keys: set[tuple[str, str]]) -> None:
        text = statements(keys)
        if text:
            element["description"] = " ".join(
                part for part in (element.get("description"), text) if part)

    elements = {name: {element.get("id"): element for element in doc.get(name) or []}
                for name in compiler.ARS_LISTS}
    of_element: dict[tuple[str, str], set[tuple[str, str]]] = {}
    for name in ("analysisSets", "dataSubsets"):
        for element_id, element in elements[name].items():
            of_element[(name, element_id)] = of_reads(_condition_reads(element))
            describe(element, of_element[(name, element_id)])
    for element_id, grouping in elements["analysisGroupings"].items():
        reads = _condition_reads(grouping)
        if grouping.get("groupingDataset") and grouping.get("groupingVariable"):
            reads.add((grouping["groupingDataset"], grouping["groupingVariable"]))
        of_element[("analysisGroupings", element_id)] = of_reads(reads)

    cited: set[str] = set()
    for analysis in doc.get("analyses") or []:
        own = set(binders.get(f"ars:{analysis.get('id')}", set()))
        if analysis.get("dataset") and analysis.get("variable"):
            own |= of_reads({(analysis["dataset"], analysis["variable"])})
        describe(analysis, own)
        every = set(own)
        every |= of_element.get(("analysisSets", analysis.get("analysisSetId")), set())
        every |= of_element.get(("dataSubsets", analysis.get("dataSubsetId")), set())
        for ordered in analysis.get("orderedGroupings") or []:
            every |= of_element.get(("analysisGroupings", ordered.get("groupingId")), set())
        references = _references([known[key] for key in every])
        if references:
            analysis["documentRefs"] = references
            cited |= {reference["referenceDocumentId"] for reference in references}

    _reasons(doc, known, compiled)
    if cited:
        doc["referenceDocuments"] = [
            {"id": doc_id, "name": f"House standard {house.label}" if doc_id == DOCUMENT_ID
             else DOCUMENT_NAMES.get(doc_id, doc_id)}
            for doc_id in sorted(cited)
        ]
    doc["terminologyExtensions"] = list(doc.get("terminologyExtensions") or []) + \
        [copy.deepcopy(REASON_TERMS)]
    compiler.prune_terms(doc)
    compiled.ars = doc
    compiled.files["ars/reporting-event.json"] = compiler.canonical_json(doc)


def lineage(compiled: compiler.Compiled, house: House) -> dict[str, set[str]]:
    """For every ADaM column of a compile (`adam:<DATASET>.<COLUMN>`): the ADaM columns it
    derives from, through its dataset's intermediates and row templates and the ADaM
    datasets that dataset reads, transitively. SDTM variables are not followed."""
    from specfirst.machine import lineage as lineages

    edges: dict[str, set[str]] = {}
    for dataset, (spec, inputs) in compiled.composed.items():
        schemas = {alias: set(compiled.adam_columns.get(alias, ())) if alias in house.adam
                   else compiler.sdtmig_variables(str(stem).upper())
                   for alias, stem in inputs.items()}
        for read in lineages.column_dependencies(spec, schemas).reads:
            element = _node(dataset, inputs, house, read.element)
            if element is not None:
                edges.setdefault(element, set()).update(
                    found for found in (_node(dataset, inputs, house, ref) for ref in read.refs)
                    if found is not None)
    reached: dict[str, set[str]] = {}
    for start in edges:
        if not start.startswith("adam:"):
            continue
        seen: set[str] = set()
        stack = list(edges[start])
        while stack:
            current = stack.pop()
            if current in seen or current == start:
                continue
            seen.add(current)
            stack.extend(edges.get(current, ()))
        reached[start] = {name for name in seen if name.startswith("adam:")}
    return reached


def _node(dataset: str, inputs: dict, house: House, name: str) -> str | None:
    """A name of the lineage of one dataset's spec as a node: an ADaM column, a part of the
    spec (an intermediate, a lookup's field, a row template), or None for SDTM."""
    alias, _, column = name.partition(".")
    if alias == "spec":
        return f"adam:{dataset}.{column}"
    if alias in inputs:  # an input: an ADaM column, or SDTM (not followed)
        return f"adam:{alias}.{column}" if alias in house.adam else None
    return f"{dataset}|{name}"


def reason_of(record: dict) -> dict | None:
    """The reason of the analyses of a table family, from its record of tfl.output.include;
    None when the record gives none (the template's reason stays)."""
    if record.get("status") == "default":
        return dict(DEFAULT)
    if record.get("status") == "stated":
        docs = {citation.get("doc") for citation in record.get("citations") or []}
        for doc_id, reason in STATED:
            if doc_id in docs:
                return dict(reason)
    return None


def _reasons(doc: dict, known: dict, compiled: compiler.Compiled) -> None:
    items = ((doc.get("mainListOfContents") or {}).get("contentsList") or {}).get("listItems")
    by_output = {item.get("outputId"): item for item in items or [] if isinstance(item, dict)}
    analyses = {analysis.get("id"): analysis for analysis in doc.get("analyses") or []}
    for unit in compiled.families:
        record = known.get((INCLUDE, unit))
        reason = reason_of(record) if record is not None else None
        if reason is None:
            status = record.get("status") if record is not None else "absent"
            compiled.warnings.append(
                f"{unit}: the record of {INCLUDE} ({status}) cites neither the protocol, the "
                "SAP nor the answers, and is no default: its analyses keep the template's "
                "reason")
            continue
        item = by_output.get(compiled.outputs.get(unit)) or {}
        for listed in (item.get("sublist") or {}).get("listItems") or []:
            analysis = analyses.get(listed.get("analysisId"))
            if analysis is not None:
                analysis["reason"] = dict(reason)


def _statement(form: StandardForm, record: dict) -> str:
    if record.get("statement"):
        return " ".join(str(record["statement"]).split())
    try:
        return form.render(str(record.get("id")), str(record.get("unit")), record["value"])
    except (StandardFormError, KeyError):
        return ""


def _references(records: list[dict]) -> list[dict]:
    """One document reference per document the records cite: the anchors as named
    destinations, sorted; a citation without an anchor names the document alone."""
    anchors: dict[str, set[str]] = {}
    for record in records:
        for citation in record.get("citations") or []:
            doc_id = citation.get("doc")
            if not isinstance(doc_id, str) or not doc_id:
                continue
            found = anchors.setdefault(doc_id, set())
            if isinstance(citation.get("anchor"), str) and citation["anchor"]:
                found.add(citation["anchor"])
    references = []
    for doc_id in sorted(anchors):
        reference: dict = {"referenceDocumentId": doc_id}
        if anchors[doc_id]:
            reference["pageRefs"] = [{"refType": "NamedDestination",
                                      "pageNames": sorted(anchors[doc_id])}]
        references.append(reference)
    return references


def _condition_reads(element: dict) -> set[tuple[str, str]]:
    return {(condition["dataset"], condition["variable"])
            for condition in compiler._conditions(element)
            if condition.get("dataset") and condition.get("variable")}
