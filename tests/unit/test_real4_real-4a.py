"""real-4a (ADR-044): the five ADSL tables of the CSR, built and held to their pages.

CSR Tables 14-1.01 (populations), 14-1.02 (end of study), 14-1.03 (subjects by
site), 14-2.01 (demographics) and 14-4.01 (planned exposure) are the outputs of
the result set `csr-real-4a` of the pilot's kit: our reporting event
gold/events/csr-real-4a.json, a layout per table, the decision records
gold/decisions/csr-real-4a.jsonl and the classified differences
gold/exceptions/csr-real-4a.yaml.

Without the fetch cache the test holds the files: the kit lists the five outputs
with their references and readings, the event indexes and binds, each layout fits
it, and the records bind what the event has. With the cache it builds each table
with the Python engine from the reference ADSL, reads its pages of the CSR and
compares every cell and text (`build.csr_against`): no problem, and the counts
pinned below. The R engine's agreement is the build's check (`specfirst check`).
Planted defects (a subset, a pattern, a proof, a record, a reading, a footnote)
must each give a problem. Numbers only: no word of the CSR is in git (rule 4).
Without the cache or poppler's pdftotext the cache tests are skipped; under
SPECFIRST_STRICT=1 (a gate) they fail.
"""

from __future__ import annotations

import copy
import json
import os
import shutil

import pytest

from specfirst import gates
from specfirst import kit as kits
from specfirst.compile import house as houses
from specfirst.machine import accepted, ard, ars, build, csr, decisions, grid, references, results
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from specfirst.machine.canonical import sha256_file
from specfirst.paths import cache_dir

SET = "csr-real-4a"
EVENT = "gold/events/csr-real-4a.json"
DECISIONS = "gold/decisions/csr-real-4a.jsonl"
EXCEPTIONS = "gold/exceptions/csr-real-4a.yaml"
# CSR table: output, first page, last page (None: one page), reading, family, variant
TABLES = {
    "14-1.01": ("Out14-1-01", 43, None, {"stub": 0}, "custom:populations", None),
    "14-1.02": ("Out14-1-02", 44, None, {"stub": 0}, "custom:disposition", None),
    "14-1.03": ("Out14-1-03", 45, None, {"words": [1] * 12}, "custom:subjects-by-site", None),
    "14-2.01": ("Out14-2-01", 46, 48, {"stub": 0}, "custom:csr-demographics",
                {"population": "intent-to-treat"}),
    "14-4.01": ("Out14-4-01", 62, None, {"stub": 0}, "custom:exposure", None),
}
# CSR table: cells, printed, equal, classified differences by class (R8: the counts the
# build gives, pinned).
COUNTS = {
    "14-1.01": (24, 24, 24, {}),
    "14-1.02": (70, 59, 67, {"rule_choice": 3}),
    "14-1.03": (228, 220, 228, {}),
    "14-2.01": (295, 248, 280, {"rule_choice": 15}),
    "14-4.01": (78, 78, 78, {}),
}


def _missing(why: str) -> None:
    if os.environ.get("SPECFIRST_STRICT") == "1":
        pytest.fail(why)
    pytest.skip(why)


@pytest.fixture(scope="module")
def kit(root):
    return kits.load_kit(root, gates.PILOT)


@pytest.fixture(scope="module")
def folder(root):
    return root / "kits" / gates.PILOT


@pytest.fixture(scope="module")
def spec(kit):
    found = [item for item in kit.results if item.id == SET]
    assert len(found) == 1, f"kit.yaml lists the result set {SET} once"
    return found[0]


@pytest.fixture(scope="module")
def event(folder, spec):
    assert spec.ars == EVENT
    made = ars.index(ars.read(folder / spec.ars))
    assert made.problems == []
    return made


@pytest.fixture(scope="module")
def registry(root):
    return registries.load(root)


@pytest.fixture(scope="module")
def binding(event, registry, spec):
    return ars.bind(event, registry, spec.binding)


@pytest.fixture(scope="module")
def records(folder):
    return decisions.load(folder / DECISIONS)


def _display(spec, output: str):
    found = [display for display in spec.displays if display.output == output]
    assert len(found) == 1, f"{output} is listed once"
    return found[0]


# ---- the files, without the cache --------------------------------------------------------

def test_the_kit_lists_the_five_tables_with_their_pages_and_readings(kit, spec):
    by_table, _ = gates.real4_outputs(kit)
    for table, (output, first, last, reading, family, variant) in TABLES.items():
        assert gates.REAL4_TABLES[table] == ("real-4a", first, last or first)
        assert by_table.get(table) == [output], table
        display = _display(spec, output)
        reference = display.reference
        assert (reference.table, reference.page, reference.last) == (table, first, last)
        assert reference.reading_dict() == reading, table
        assert (display.variant.family, dict(display.variant.key)) == (family, variant or {})
        assert display.layout == f"gold/layout/{output}.yaml"
    assert EXCEPTIONS in kit.exceptions and DECISIONS in kit.decisions
    assert spec.schema == "gold/spec/ars/ars_ldm.schema.json"


def test_the_event_binds_every_method_to_the_registry(event, binding, registry):
    described = {method["id"]: method.get("description", "") for method in
                 event.methods.values()}
    assert described, "the event has methods"
    for method_id, text in described.items():
        assert text.startswith("Method registry: ") or "rule B3" in text, method_id
    bound = {method for method, _ in binding.operations.values()}
    assert bound <= set(registry.methods)


def test_each_layout_fits_the_event(folder, spec, event):
    shown: set[str] = set()
    for display in spec.displays:
        layout = layouts.read(folder / display.layout)
        assert layout.output == display.output
        assert layouts.problems(layout, event) == [], display.output
        used = {name for block in layout.blocks for name in layouts.block_analyses(block)}
        # The twins the layout's total column and column sets (K3) show, by their suffix.
        suffixes = {suffix for _, _, suffix in layout.sets}
        if layout.total is not None:
            suffixes.add(layout.total.suffix)
        shown |= {name + suffix for name in used for suffix in suffixes | {""}}
    # Every analysis is shown, or is the denominator of one that is.
    referenced = {item["analysisId"] for analysis in event.analyses.values()
                  for item in analysis.get("referencedAnalysisOperations") or []}
    idle = sorted(set(event.analyses) - shown - referenced)
    assert idle == []


def test_the_decision_records_fit_their_schema_and_bind_the_event(root, kit, records, event,
                                                                  binding, registry):
    assert records
    assert all(record["id"].startswith("custom:real4a-") for record in records)
    standard = houses.load_pair(root, *kit.standard)
    _, found = decisions.problems(root, records, [(event, binding)], registry,
                                  standard=standard)
    # The records of the other files of the kit (the options of the efficacy analyses) are
    # not these: the build's decisions check holds all of them together.
    assert [problem for problem in found
            if not problem.endswith("no record, and the reporting event needs it")] == []
    assert {record["status"] for record in records} <= {"stated", "default", "asked",
                                                         "conflict"}


def test_every_quote_stands_in_its_document(root, kit, records):
    """With the cache: each citation's quote is found in the kit's document it names."""
    documents = {doc.id: _cached(root, kit, doc.file) for doc in kit.documents
                 if doc.id in {"sap", "define-adam"}}
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    quotes = decisions.Quotes({**documents, decisions.HOUSE_DOCUMENT: houses.default_dir(
        root, kit.standard[1]) / "STANDARD.md"})
    cited = [(record["id"], citation) for record in records
             for citation in record.get("citations") or []]
    assert cited
    assert [(name, citation["quote"]) for name, citation in cited
            if not quotes.found(citation["doc"], citation["quote"])] == []
    # A plant: a quote with one word changed is not found.
    name, citation = cited[0]
    assert not quotes.found(citation["doc"], citation["quote"].replace("N", "No", 1)), name


def test_every_exception_names_a_record_of_the_part(folder, records):
    names = {record["id"] for record in records}
    cells = csr.load_exceptions(folder / EXCEPTIONS)
    texts = csr.load_text_exceptions(folder / EXCEPTIONS)
    outputs = {output for output, *_ in TABLES.values()}
    assert set(cells) | set(texts) <= outputs
    for entries in cells.values():
        for entry in entries:
            assert set(csr.names_of(entry)) <= names, entry["cell"]
    for entries in texts.values():
        for entry in entries:
            assert entry["decision"] in names, entry["part"]


# ---- each table against its pages, with the cache ----------------------------------------

def _cached(root, kit, path: str):
    entry = next(item for item in kit.files if item.path == path)
    found = cache_dir(root) / entry.source / entry.origin
    if not found.is_file():
        _missing(f"not in the fetch cache: {entry.source}:{entry.origin}")
    assert sha256_file(found) == entry.sha256, path
    return found


@pytest.fixture(scope="module")
def world(root, kit, folder, spec, event, binding, registry, records):
    """What a comparison needs: the CSR, the reference ADSL's tables, our rows."""
    if shutil.which("pdftotext") is None:
        _missing("pdftotext (poppler) is not installed")
    pdf = _cached(root, kit, "gold/reference/csr/CSR.pdf")
    adsl = _cached(root, kit, "gold/reference/adam/adsl.parquet")
    tables = ard.load_tables(adsl.parent, ars.columns(event, spec.subject_key))
    rows = results.by_id(ard.run(event, registry, binding, tables, spec.subject_key))
    return {"root": root, "pdf": pdf, "tables": tables, "rows": rows,
            "cells": csr.load_exceptions(folder / EXCEPTIONS),
            "texts": csr.load_text_exceptions(folder / EXCEPTIONS),
            "records": {record["id"]: record for record in records},
            "catalogue": accepted.load(root, kit.accepted),
            "signed": references.cell_signoffs(root, kit)}


def compare(world, folder, spec, event, table: str, *, layout=None, rows=None, cells=None,
            texts=None, records=None, reading="kit") -> csr.Comparison:
    output = TABLES[table][0]
    display = _display(spec, output)
    layout = layout or layouts.read(folder / display.layout)
    rows = world["rows"] if rows is None else rows
    made = grid.build(event, layout, rows)
    assert grid.grid_problems(made, world["root"]) == []
    given = display.reference
    if reading != "kit":
        given = kits.CsrTable(given.file, given.page, given.table, last=given.last,
                              reading=reading)
    reference = references.read(world["pdf"], given)
    return build.csr_against(
        made, reference, event, layout, rows,
        (world["cells"] if cells is None else cells).get(output, []),
        world["records"] if records is None else records,
        (world["texts"] if texts is None else texts).get(output, []),
        world["catalogue"], world["signed"])


@pytest.mark.parametrize("table", sorted(TABLES))
def test_each_table_equals_its_pages_or_each_difference_has_a_class(world, folder, spec,
                                                                    event, table):
    found = compare(world, folder, spec, event, table)
    assert found.problems == [], f"{table}: " + "; ".join(found.problems[:5])
    # The build's own comparison of the grid with the event: among others, the list of
    # contents names the analyses of the output in the order the rows show them.
    output = TABLES[table][0]
    layout = layouts.read(folder / _display(spec, output).layout)
    made = grid.build(event, layout, world["rows"])
    assert grid.compare_reference(event, layout, made, world["rows"], {}).problems == []
    assert found.equal + len(found.classified) == found.cells
    assert len(found.texts_classified) == sum(
        1 for text in found.texts if text.verdict.status == accepted.DIFFERS)
    cells, printed, equal, classes = COUNTS[table]
    by_class: dict[str, int] = {}
    for name in found.classified.values():
        by_class[name] = by_class.get(name, 0) + 1
    assert (found.cells, found.printed, found.equal, by_class) == (cells, printed, equal,
                                                                   classes)


# ---- planted defects: each must give a problem -------------------------------------------

def _layout(folder, output: str, change) -> layouts.Layout:
    import yaml

    data = yaml.safe_load((folder / f"gold/layout/{output}.yaml").read_text(encoding="ascii"))
    change(data)
    return layouts.parse(data, output)


def _event_with(event_data: dict, change) -> ars.Event:
    data = copy.deepcopy(event_data)
    change(data)
    made = ars.index(data)
    assert made.problems == []
    return made


def test_a_planted_subset_is_seen(world, folder, spec, registry):
    """The efficacy population of 14-1.01 counted from the safety flag."""
    data = json.loads((folder / EVENT).read_text(encoding="ascii"))

    def flag(event):
        for subset in event["dataSubsets"]:
            condition = subset.get("condition") or {}
            if condition.get("variable") == "EFFFL":
                condition["variable"] = "SAFFL"
    planted = _event_with(data, flag)
    rows = results.by_id(ard.run(planted, registry, ars.bind(planted, registry, spec.binding),
                                 world["tables"], spec.subject_key))
    found = compare(world, folder, spec, planted, "14-1.01", rows=rows)
    assert any("a difference with no class" in problem for problem in found.problems)


def test_a_planted_pattern_is_seen(world, folder, spec, event):
    """The SDs of 14-2.01 shown with one decimal."""
    def one_decimal(data):
        for block in data["rows"]:
            for row in block.get("rows") or []:
                for part in (row.get("parts") or {}).values():
                    if part.get("operation") == "Mth_ContSumm_3_SD":
                        part["pattern"] = "X.X"
    found = compare(world, folder, spec, event, "14-2.01",
                    layout=_layout(folder, "Out14-2-01", one_decimal))
    assert any("a difference with no class" in problem for problem in found.problems)


def test_a_planted_proof_and_a_missing_record_are_seen(world, folder, spec, event):
    cells = copy.deepcopy(world["cells"])
    entries = cells["Out14-2-01"]
    assert entries, "14-2.01 has classified cells"
    entries[0]["proof"] = {"kind": "other_pattern", "patterns": {
        name: "X.XX" for name in entries[0]["proof"]["patterns"]}}
    found = compare(world, folder, spec, event, "14-2.01", cells=cells)
    assert any("the proof does not hold" in problem for problem in found.problems)
    named = csr.names_of(world["cells"]["Out14-2-01"][0])
    records = {name: record for name, record in world["records"].items()
               if name not in named}
    found = compare(world, folder, spec, event, "14-2.01", records=records)
    assert any("no decision record" in problem for problem in found.problems)


def test_a_dropped_reading_is_seen(world, folder, spec, event):
    """14-1.01 read by refcheck's parse, without its reading: the columns differ."""
    try:
        found = compare(world, folder, spec, event, "14-1.01", reading=None)
    except csr.CsrError:
        return
    assert found.problems


def test_a_planted_footnote_is_seen(world, folder, spec, event):
    """14-1.03's footnote naming the safety population in place of the efficacy one."""
    stated = ars.display_sections(event, "Out14-1-03")["Footnote"]
    assert any("Efficacy" in text for text in stated)

    def footnote(data):
        data["footnotes"] = [text.replace("Efficacy", "Safety") for text in stated]
    found = compare(world, folder, spec, event, "14-1.03",
                    layout=_layout(folder, "Out14-1-03", footnote))
    assert any("differs from the CSR" in problem for problem in found.problems)


def test_planted_column_sets_are_seen(world, folder, spec, event):
    """14-4.01 with the suffixes of its two column sets swapped (K3): the completers'
    columns show the safety population's numbers and the other way round."""
    def swapped(data):
        sets = data["columns"]["sets"]
        sets[0]["suffix"], sets[1]["suffix"] = sets[1]["suffix"], sets[0]["suffix"]
    found = compare(world, folder, spec, event, "14-4.01",
                    layout=_layout(folder, "Out14-4-01", swapped))
    assert any("a difference with no class" in problem for problem in found.problems)


def test_a_planted_pvalue_bound_is_seen(world, folder, spec, event):
    """A p-value of 14-1.02 below 0.0001 proved with the bound "<0.001" (S3): the other
    build does not give the CSR's "<.0001"."""
    cells = copy.deepcopy(world["cells"])
    bounded = [entry for entry in cells["Out14-1-02"] if "pvalue" in entry["proof"]]
    assert bounded, "14-1.02 has a cell proved with display.pvalue"
    for part in bounded[0]["proof"]["pvalue"].values():
        part["below"] = "<0.001"
    found = compare(world, folder, spec, event, "14-1.02", cells=cells)
    assert any("the proof does not hold" in problem for problem in found.problems)
