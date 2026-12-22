"""real-5, the laboratory shift tables of csr-real-5d (ADR-053): CSR Tables 14-6.05 (the
threshold range category at baseline and on treatment, by parameter) and 14-6.06 (the two
criteria of Hy's Law), each with p-values of the CMH test.

The first tests read the kit's own files alone. The others run both engines on the pilot's
ADaM from the fetch cache and on ADLBCW and ADLBHYW, datasets of our own
(tests/unit/test_real5_adam_lab.py), and hold each grid against its CSR pages, as
`specfirst check` does; they need R, poppler and the cache, and are skipped without them
(under SPECFIRST_STRICT=1, a gate, they fail). Each check is also shown to fail on a planted
defect (R5). No text of the CSR stands here.
"""

from __future__ import annotations

import copy
import json
import shutil

import pytest
import yaml

from specfirst import gates
from specfirst import kit as kits
from specfirst.compile import house as houses
from specfirst.machine import ard, ars, decisions, grid, recordpairs
from specfirst.machine import layout as layouts
from specfirst.machine import registry as registries
from tests import pilot_tables
from tests.pilot_tables import cached, compared, missing, rows_of

KIT = "kits/cdiscpilot01"
SET = "csr-real-5d"
EVENT = f"{KIT}/gold/events/{SET}.json"
EXCEPTIONS = f"gold/exceptions/{SET}.yaml"
DATASETS = ("ADSL", "ADLBC", "ADLBH", "ADLBHY")
OWN = {"ADLBCW": ("ADLBC",), "ADLBHYW": ("ADLBHY", "ADLBC")}
SHIFT, HY = "Out14-6-05", "Out14-6-06"
# Output -> (CSR table, its first page, cells of the grid, cells the CSR prints).
TABLES = {SHIFT: ("14-6.05", 132, 714, 440), HY: ("14-6.06", 138, 49, 41)}
# Output -> the record of its pair (ADR-053, decision 2) and the cells that record explains.
PAIRS = {SHIFT: ("custom:r5d-shift-record", 3), HY: ("custom:r5d-hy-baseline", 6)}
# Record -> its review point; None: a display choice, which waits for nobody.
RECORDS = {"custom:r5d-shift-record": "SME-152", "custom:r5d-hy-record": "SME-153",
           "custom:r5d-hy-baseline": "SME-154", "custom:r5d-hy-criteria": "SME-156",
           "custom:r5d-cmh": "SME-157", "custom:r5d-hy-cmh": "SME-157",
           "custom:r5d-display": None, "custom:r5d-texts": "SME-155"}
ELEMENTS = ("analysisSets", "dataSubsets", "analysisGroupings", "methods", "analyses", "outputs")


@pytest.fixture(scope="module")
def event_data(root) -> dict:
    return json.loads((root / EVENT).read_text(encoding="ascii"))


@pytest.fixture(scope="module")
def layout_data(root) -> dict[str, dict]:
    return {name: yaml.safe_load((root / KIT / "gold" / "layout" / f"{name}.yaml").read_text(
        encoding="ascii")) for name in TABLES}


@pytest.fixture(scope="module")
def records(root) -> list[dict]:
    """The records that decide these tables: the part's own, and those of real-4d, which have
    the safety population, the arms, the parameters and the categories."""
    folder = root / KIT / "gold" / "decisions"
    return [*decisions.load(folder / f"{SET}.jsonl"),
            *decisions.load(folder / "csr-real-4d.jsonl")]


def _record(records: list[dict], name: str) -> dict:
    return next(record for record in records if record["id"] == name)


def _analysis(event: dict, name: str) -> dict:
    return next(item for item in event["analyses"] if item["id"] == name)


def _conditions(event: dict, name: str) -> list[dict]:
    """The clauses of a data subset, each with its condition."""
    return next(item for item in event["dataSubsets"] if item["id"] == name)[
        "compoundExpression"]["whereClauses"]


def _parameter(event: dict, analysis: str, name: str, value: list[str]) -> None:
    parameters = _analysis(event, analysis)["programmingCode"]["parameters"]
    next(item for item in parameters if item["name"] == name)["value"] = value


# ---- the kit's own files ----------------------------------------------------------------


def test_the_kit_builds_the_two_tables_from_their_pages(root):
    kit = kits.load_kit(root, gates.PILOT)
    spec = next(spec for spec in kit.results if spec.id == SET)
    assert spec.ars == f"gold/events/{SET}.json"
    assert {display.output: (display.reference.table, display.reference.page)
            for display in spec.displays} == {name: row[:2] for name, row in TABLES.items()}
    assert f"gold/decisions/{SET}.jsonl" in kit.decisions and EXCEPTIONS in kit.exceptions


def test_the_event_and_its_layouts_fit(event_data, layout_data):
    event = ars.index(event_data)
    assert event.problems == []
    assert len(event.analyses) == 26
    for name, data in layout_data.items():
        assert layouts.problems(layouts.parse(data, name), event) == []


def notes_of(event_data: dict) -> dict[str, str]:
    return {note["id"]: note["text"] for section in event_data["globalDisplaySections"]
            for note in section["subSections"]}


def exception_problems(event_data: dict, other: dict) -> list[str]:
    """What the notes of the owner's exception say beyond the note of 14-6.04 (ADR-032, the
    amendment of 2026-12-21 of real-4): 14-6.05 prints that note, 14-6.06 its first
    sentence, and neither table any more of it."""
    allowed = notes_of(other)["Fn_LB_Shift"]
    want = {SHIFT: ("Fn_LB_Shift", allowed),
            HY: ("Fn_LB_Shift_First", allowed[:allowed.index(". ") + 1])}
    notes, found = notes_of(event_data), []
    printed = {output["id"]: [item["subSectionId"] for display in output["displays"]
                              for section in display["display"]["displaySections"]
                              for item in section["orderedSubSections"]
                              if item.get("subSectionId", "").startswith("Fn_LB_Shift")]
               for output in event_data["outputs"]}
    for output, (name, text) in want.items():
        if notes.get(name) != text:
            found.append(f"{name}: not the words the owner allowed")
        if printed[output] != [name]:
            found.append(f"{output}: prints {printed[output]}, not {name} alone")
    return found


@pytest.mark.parametrize("plant", ["none", "a word more", "other letters in 14-6.05",
                                   "the whole note in 14-6.06"])
def test_the_owners_exception_holds_no_word_more(root, event_data, plant):
    other = json.loads((root / KIT / "gold" / "events" / "csr-real-4d.json").read_text(
        encoding="ascii"))
    event = copy.deepcopy(event_data)
    notes = {note["id"]: note for section in event["globalDisplaySections"]
             for note in section["subSections"]}
    want = []
    if plant == "a word more":
        notes["Fn_LB_Shift_First"]["text"] += " More."
        want = ["Fn_LB_Shift_First: not the words the owner allowed"]
    elif plant == "other letters in 14-6.05":
        notes["Fn_LB_Shift"]["text"] = notes["Fn_LB_Shift"]["text"].swapcase()
        want = ["Fn_LB_Shift: not the words the owner allowed"]
    elif plant == "the whole note in 14-6.06":
        sections = event["outputs"][1]["displays"][0]["display"]["displaySections"]
        for item in (item for section in sections for item in section["orderedSubSections"]):
            if item.get("subSectionId") == "Fn_LB_Shift_First":
                item["subSectionId"] = "Fn_LB_Shift"
        want = [f"{HY}: prints ['Fn_LB_Shift'], not Fn_LB_Shift_First alone"]
    assert exception_problems(event, other) == want


def record_problems(root, event_data: dict, records: list[dict]) -> list[str]:
    """The problems of the records against the events they bind, each element of this event
    that no record binds, each element the record of its rule does not bind, and each record
    of the part that is missing."""
    known = registries.load(root)
    other = json.loads((root / KIT / "gold" / "events" / "csr-real-4d.json").read_text(
        encoding="ascii"))
    events = [(event, ars.bind(event, known, {})) for event in (ars.index(other),
                                                               ars.index(event_data))]
    columns = {f"adam:{name}.{column['name']}" for name in OWN for column in yaml.safe_load(
        (root / KIT / "gold" / "adam" / f"{name.lower()}.yaml").read_text(encoding="ascii"))[
            "columns"]}
    standard = houses.load_pair(root, *kits.load_kit(root, gates.PILOT).standard)
    _, found = decisions.problems(root, records, events, known, standard=standard,
                                  columns=columns)
    binds = {record["id"]: set(record.get("binds", [])) for record in records}
    every = set().union(*binds.values())
    found += [f"ars:{item['id']}: no record binds it" for key in ELEMENTS
              for item in event_data[key] if f"ars:{item['id']}" not in every]
    for name, elements in by_rule(event_data).items():
        found += [f"{name}: does not bind {element}"
                  for element in sorted(elements - binds.get(name, set()))]
    # The records that set an option of another event stand in other files of the kit.
    elsewhere = {f"{name}: no record, and the reporting event needs it"
                 for name in decisions.PARAMETERS if name not in RECORDS}
    return [problem for problem in found if problem not in elsewhere] + [
        f"{name}: missing" for name in RECORDS if name not in binds]


def by_rule(event: dict) -> dict[str, set[str]]:
    """What the records of the two tables must bind, from the event: an element two records
    bind is not free when one of them drops it."""
    def of(*prefixes: str) -> set[str]:
        return {f"ars:{item['id']}" for key in ("dataSubsets", "analyses") for item in event[key]
                if item["id"].split("_", 1)[1].startswith(prefixes)}

    tests = {f"ars:{item['id']}" for item in event["analyses"] if item["methodId"] == "Mth_Cmh"}
    outputs = {f"ars:{output}" for output in TABLES}
    hy = of("HY_") | {"ars:DS_HY"}
    others = of("HYD_") | {"ars:DS_HYD"}
    return {"custom:r5d-shift-record": of("LB") | {"adam:ADLBCW.ANRIND"},
            "custom:r5d-hy-record": hy | {"adam:ADLBHYW.AVAL"},
            "custom:r5d-hy-baseline": hy | others | {"adam:ADLBHYW.BASE",
                                                     "adam:ADLBHYW.BASETYPE"},
            "custom:r5d-hy-criteria": {"adam:ADLBHYW.PARAMCD"},
            "custom:r5d-cmh": tests & of("LB") | {"ars:Mth_Cmh"},
            "custom:r5d-hy-cmh": tests & (hy | others),
            "custom:r5d-display": {"ars:Mth_Shift", "ars:Mth_Cmh", *outputs},
            "custom:r5d-texts": outputs}


def test_the_records_fit_and_bind_every_element(root, event_data, records):
    assert record_problems(root, event_data, records) == []
    own = {record["id"]: record for record in records if record["id"] in RECORDS}
    assert all(record["statement"].endswith("(Recommended, pending SME review.)")
               for record in own.values())
    # A point a record names is proposed for the clinical SME (ADR-030, decision 7).
    assert {name: record.get("review") for name, record in own.items()} == {
        name: point and {"state": "proposed", "by": "clinical-sme", "point": point}
        for name, point in RECORDS.items()}


# Plant -> what the problem says.
RECORD_PLANTS = {
    "another statistic of the CMH test": "custom:r5d-cmh: ars:An_LBC_T_Cmh has statistic",
    "another statistic for hematology": "custom:r5d-cmh: ars:An_LBH_T_Cmh has statistic",
    "no stratum in Table 14-6.06": "custom:r5d-hy-cmh: ars:An_HY_Cmh has strata",
    "a bind only one record has": "ars:AnlsGrouping_HY_STATUS: no record binds it",
    "a bind another record has too": "custom:r5d-hy-record: does not bind ars:An_HY_Cmh",
    "a column unbound": "custom:r5d-hy-record: does not bind adam:ADLBHYW.AVAL",
    "an output unbound": "custom:r5d-texts: does not bind ars:Out14-6-05",
    "a bind of nothing": "binds ars:An_LBC_T_Mean",
    "a record gone": "custom:r5d-hy-criteria: missing",
}


@pytest.mark.parametrize("plant", list(RECORD_PLANTS))
def test_a_planted_defect_of_a_record_or_a_test_is_found(root, event_data, records, plant):
    event, changed = copy.deepcopy(event_data), copy.deepcopy(records)
    if plant.startswith("another statistic"):
        _parameter(event, "An_LBH_T_Cmh" if "hematology" in plant else "An_LBC_T_Cmh",
                   "statistic", ["row_mean_scores"])
    elif plant.startswith("no stratum"):
        _parameter(event, "An_HY_Cmh", "strata", [])
    elif plant == "a bind only one record has":
        _record(changed, "custom:r5d-hy-criteria")["binds"].remove("ars:AnlsGrouping_HY_STATUS")
    elif plant == "a bind another record has too":
        _record(changed, "custom:r5d-hy-record")["binds"].remove("ars:An_HY_Cmh")
    elif plant == "a column unbound":
        _record(changed, "custom:r5d-hy-record")["binds"].remove("adam:ADLBHYW.AVAL")
    elif plant == "an output unbound":
        _record(changed, "custom:r5d-texts")["binds"].remove("ars:Out14-6-05")
    elif plant == "a bind of nothing":
        _record(changed, "custom:r5d-cmh")["binds"].append("ars:An_LBC_T_Mean")
    else:
        changed.remove(_record(changed, "custom:r5d-hy-criteria"))
    assert any(RECORD_PLANTS[plant] in problem
               for problem in record_problems(root, event, changed))


def hematology_problems(event_data: dict) -> list[str]:
    """Why the subsets of hematology are not those of chemistry on ADLBH: hematology has no
    pair of records, which would hold their conditions (ADR-053, decision 2)."""
    subsets = ars.index(event_data).subsets
    return [f"DS_LBH_T{part}" for part in ("", "_BN", "_BH")
            if recordpairs.conditions(subsets[f"DS_LBH_T{part}"]) != recordpairs.conditions(
                subsets[f"DS_LBC_T{part}"]).replace("ADLBC.", "ADLBH.")]


@pytest.mark.parametrize(("variable", "comparator", "value"), [
    pytest.param("AVISITN", "LE", "26", id="hematology to Week 26"),
    pytest.param("AVISITN", "GE", "0", id="hematology from the baseline visit"),
    pytest.param("ANL01FL", "EQ", "N", id="hematology by the records without the flag")])
def test_hematology_reads_the_records_chemistry_reads(event_data, variable, comparator, value):
    assert hematology_problems(event_data) == []
    event = copy.deepcopy(event_data)
    clause = next(c["condition"] for c in _conditions(event, "DS_LBH_T_BH")
                  if (c["condition"]["variable"], c["condition"]["comparator"])
                  == (variable, comparator))
    clause["value"] = [value]
    assert hematology_problems(event) == ["DS_LBH_T_BH"]


# ---- the records and the event against the pinned documents ---------------------------------


@pytest.fixture(scope="module")
def quotes(root) -> decisions.Quotes:
    kit = kits.load_kit(root, gates.PILOT)
    if shutil.which("pdftotext") is None:
        missing("pdftotext (poppler) is not installed")
    return decisions.Quotes({doc.id: cached(root, kit, doc.file) for doc in kit.documents})


def test_every_quote_stands_in_its_document(quotes, records):
    cited = [(record["id"], quote["doc"], quote["quote"]) for record in records
             if record["id"] in RECORDS for quote in record.get("citations", [])]
    assert len(cited) == 26 and {name for name, _, _ in cited} == set(RECORDS)
    assert [item for item in cited if not quotes.found(*item[1:])] == []


@pytest.mark.parametrize(("name", "number", "old", "new"), [
    pytest.param("custom:r5d-cmh", 0, "stratifying by", "without",
                 id="a quote of the SAP changed"),
    pytest.param("custom:r5d-cmh", 2, "BNRIND", "ANRIND",
                 id="a quote of the metadata changed")])
def test_a_changed_quote_does_not_stand(quotes, records, name, number, old, new):
    cited = _record(records, name)["citations"][number]
    assert quotes.found(cited["doc"], cited["quote"]) and old in cited["quote"]
    assert not quotes.found(cited["doc"], cited["quote"].replace(old, new))


@pytest.mark.parametrize("plant", ["no method", "a key the schema does not know"])
def test_the_event_fits_the_ars_schema(root, event_data, plant):
    kit = kits.load_kit(root, gates.PILOT)
    schema = json.loads(cached(root, kit, "gold/spec/ars/ars_ldm.schema.json").read_text(
        encoding="utf-8"))
    assert ars.schema_problems(event_data, schema) == []
    planted = copy.deepcopy(event_data)
    if plant == "no method":
        del planted["analyses"][0]["methodId"]
    else:
        planted["analyses"][0]["notInTheSchema"] = True
    assert ars.schema_problems(planted, schema) != []


# ---- the tables on the pilot's data, against the CSR --------------------------------------


@pytest.fixture(scope="module")
def pilot(root, event_data, tmp_path_factory) -> dict:
    return pilot_tables.pilot(root, tmp_path_factory.mktemp("real5d"), SET, event_data, DATASETS,
                              OWN)


@pytest.mark.parametrize("output", list(TABLES))
def test_every_cell_equals_the_csr_or_has_its_entry(pilot, layout_data, output):
    listed, against = compared(pilot, layout_data[output], output)
    assert listed == []
    assert (against.cells, against.printed) == TABLES[output][2:]
    assert against.problems == []
    assert set(against.classified) == set(against.differing)
    assert sorted(against.proofs.values()) == ["other_records"] * PAIRS[output][1]
    # The texts: identical or accepted, but for the first note of 14-6.06 (SME-155).
    assert against.texts_classified == ({"footnote 1": "rule_choice"} if output == HY else {})


# Plant -> the output that must see it, and at least how many of its cells have a text gold
# has not: six cells of Table 14-6.06 differ from the CSR without a plant too.
PLANTS = {"no stratum for chemistry": (SHIFT, 5),
          "hematology at the last visit only": (SHIFT, 20),
          "no stratum for Hy's Law": (HY, 1),
          "Hy's Law among those high at baseline, for normal": (HY, 12)}


def _run_of(plant: str) -> str:
    """The run a plant is in: the two of each output are in two."""
    return "first" if plant.startswith("no stratum") else "second"


@pytest.fixture(scope="module")
def planted(root, pilot, event_data) -> dict[str, tuple]:
    """The event with the defects of PLANTS, run by both engines: two runs for four."""
    made = {"first": copy.deepcopy(event_data), "second": copy.deepcopy(event_data)}
    for name in ("An_LBC_T_Cmh", "An_HY_Cmh"):
        _parameter(made["first"], name, "strata", [])
    for name in ("DS_LBH_T", "DS_LBH_T_BN", "DS_LBH_T_BH"):
        weeks = [c["condition"] for c in _conditions(made["second"], name)
                 if c["condition"]["variable"] == "AVISITN"]
        assert [week["comparator"] for week in weeks] == ["GE", "LE"]
        weeks[0]["value"] = weeks[1]["value"]
    for name in ("An_HY_BN_n", "An_HY_BN_Shift"):
        _analysis(made["second"], name)["dataSubsetId"] = "DS_HY_BH"
    key = pilot["spec"].subject_key
    return {name: rows_of(root, pilot["folder"] / name, data, ard.load_tables(
        pilot["folder"] / "adam", ars.columns(ars.index(data), key)), key)
            for name, data in made.items()}


def texts_of(layout: dict, output: str, event: ars.Event, rows: dict) -> dict[str, str]:
    made = grid.build(event, layouts.parse(layout, output), rows)
    return {cell["id"]: cell["text"] for row in made["rows"] for cell in row["cells"]}


@pytest.mark.parametrize("plant", list(PLANTS))
def test_a_planted_defect_of_the_event_differs_from_the_csr(pilot, planted, layout_data, plant):
    output, least = PLANTS[plant]
    event, rows = planted[_run_of(plant)]
    ours = texts_of(layout_data[output], output, pilot["event"], pilot["rows"])
    theirs = texts_of(layout_data[output], output, event, rows)
    changed = {cell for cell, text in theirs.items() if text != ours.get(cell)}
    assert len(changed) >= least
    _, against = compared(pilot, layout_data[output], output, event, rows)
    assert changed & set(against.differing)
    assert against.problems != []


@pytest.mark.parametrize(("output", "analysis"), [(SHIFT, "An_LBC_T_BN_n"), (HY, "An_HY_BN_n")])
def test_a_cell_the_record_explains_has_golds_text(pilot, layout_data, output, analysis):
    """The table of the other records says nothing about gold's own cell. Gold with another
    value there, by its spec for one, would still differ from the CSR and be explained: the
    entry names gold's text (the review of real-5, G1)."""
    entry = next(entry for entry in pilot["cells"][output]
                 if entry["proof"]["kind"] == "other_records")
    planned = grid.plan(pilot["event"], layouts.parse(layout_data[output], output),
                        pilot["rows"])
    shown = next(cell.shown for number, row in enumerate(planned.rows, start=1)
                 for cell in row.cells if f"cell:{output}/r{number}/{cell.column}"
                 == entry["cell"])
    assert [part.analysis for part in shown] == [analysis]
    rows = copy.deepcopy(pilot["rows"])
    rows[shown[0].ard]["raw_value"] -= 5
    _, against = compared(pilot, layout_data[output], output, rows=rows)
    assert entry["cell"] in against.differing and entry["cell"] not in against.classified
    assert any(entry["cell"] in problem and "another text of ours" in problem
               for problem in against.problems), against.problems


@pytest.mark.parametrize("plant", ["an entry dropped", "an entry for a cell that is equal",
                                   "an entry by another proof", "an entry of another record"])
@pytest.mark.parametrize("output", list(TABLES))
def test_a_planted_defect_of_the_entries_is_found(pilot, layout_data, output, plant):
    cells = copy.deepcopy(pilot["cells"])
    if plant == "an entry dropped":
        gone = cells[output].pop()["cell"]
    elif plant == "an entry for a cell that is equal":
        gone = f"cell:{output}/r2/c1"
        assert gone not in {entry["cell"] for entry in cells[output]}
        cells[output].append({**cells[output][0], "cell": gone})
    elif plant == "an entry by another proof":
        cells[output][0]["proof"] = {"kind": "other_pattern", "patterns": {"n": "XXX"}}
        gone = cells[output][0]["cell"]
    else:
        cells[output][0]["decision"] = PAIRS[HY if output == SHIFT else SHIFT][0]
        gone = cells[output][0]["cell"]
    _, against = compared(pilot, layout_data[output], output, cells=cells)
    assert any(gone in problem for problem in against.problems), against.problems


# ---- the records of a pair (ADR-053, decisions 1 to 3) ----------------------------------------


@pytest.mark.parametrize("entries", ["the entries kept", "no entry left"])
@pytest.mark.parametrize("output", list(TABLES))
def test_no_layout_reads_the_other_side_of_its_pair(pilot, layout_data, output, entries):
    """The CSR's rule in gold's table: every cell equals the CSR, so no entry is asked for,
    and the pair alone refuses it."""
    ours, other = {SHIFT: ("LBC_T_", "LBCW_"), HY: ("HY_", "HYD_")}[output]
    text = json.dumps(layout_data[output])
    assert f"An_{other}" not in text and f"An_{ours}" in text
    text = text.replace(f"An_{ours}", f"An_{other}")
    if output == SHIFT:
        text = text.replace("AnlsGrouping_LBC_", "AnlsGrouping_LBCW_")
    cells = {**pilot["cells"], output: []} if entries == "no entry left" else None
    _, against = compared(pilot, json.loads(text), output, cells=cells)
    assert not against.differing
    name = PAIRS[output][0]
    assert any(problem.startswith(f"{output}, the records of {name}: An_{other}")
               and "reads the other side of the pair" in problem
               for problem in against.problems), against.problems


@pytest.mark.parametrize(("output", "subset", "variable", "value"), [
    # No flagged record at Week 26: the cells stay equal.
    pytest.param(SHIFT, "DS_LBC_T", "AVISITN", "26", id="chemistry to Week 26"),
    pytest.param(SHIFT, "DS_LBC_T_BN", "AVISITN", "12", id="chemistry to Week 12"),
    pytest.param(SHIFT, "DS_LBCW_BH", "BNRIND", "N", id="another baseline on the other side"),
    pytest.param(HY, "DS_HY", "BASETYPE", "LAST BEFORE DOSE", id="the other baseline type"),
    pytest.param(HY, "DS_HYD_BN", "BASE", "1", id="another status on the other side"),
])
def test_the_conditions_of_both_sides_are_the_pairs(pilot, event_data, layout_data, output,
                                                    subset, variable, value):
    event = copy.deepcopy(event_data)
    # The last clause of the variable: LE of the weeks, the category of the baseline.
    clause = [c["condition"] for c in _conditions(event, subset)
              if c["condition"]["variable"] == variable][-1]
    assert clause["value"] != [value]
    clause["value"] = [value]
    _, against = compared(pilot, layout_data[output], output, ars.index(event))
    said = (f"{output}, the records of {PAIRS[output][0]}: the conditions of {subset} are not "
            "those the pair states")
    assert said in against.problems, against.problems


def _more(clause: dict, *conditions: dict) -> None:
    """The one condition of a set or a group with others beside it."""
    clause["compoundExpression"] = {"logicalOperator": "AND", "whereClauses": [
        {"level": 2, "order": order, "condition": held}
        for order, held in enumerate((clause.pop("condition"), *conditions), start=1)]}


# The parts of an event that decide which records gold reads besides the data subsets: each
# passed every check with the kit's own entries (the review of real-5, G1).
SIDES = {"the other side's denominators": (HY, "An_HYD_BN_n reads the other side of the pair"),
         "a condition in a group": (HY, "asks for ADLBHYW.BASETYPE"),
         "a condition in the analysis set": (SHIFT, "asks for ADLBC.PARAMCD")}


@pytest.mark.parametrize("plant", list(SIDES))
def test_gold_reads_its_side_by_nothing_else(pilot, event_data, layout_data, plant):
    output, said = SIDES[plant]
    event = copy.deepcopy(event_data)
    if plant == "the other side's denominators":
        for name in ("An_HY_BN_Shift", "An_HY_BH_Shift"):
            for item in _analysis(event, name)["referencedAnalysisOperations"]:
                item["analysisId"] = {"An_HY_BN_n": "An_HYD_BN_n", "An_HY_BH_n": "An_HYD_BH_n"
                                      }.get(item["analysisId"], item["analysisId"])
    elif plant == "a condition in a group":
        grouping = next(item for item in event["analysisGroupings"]
                        if item["id"] == "AnlsGrouping_HY_PARAM")
        for group in grouping["groups"]:
            _more(group, {"dataset": "ADLBHYW", "variable": "BASETYPE", "comparator": "EQ",
                          "value": ["VISIT 1"]})
    else:
        _more(event["analysisSets"][0], {"dataset": "ADLBC", "variable": "PARAMCD",
                                         "comparator": "NE", "value": ["BILI"]})
    _, against = compared(pilot, layout_data[output], output, ars.index(event))
    assert any(problem.startswith(f"{output}, the records of ") and said in problem
               for problem in against.problems), against.problems


@pytest.mark.parametrize("output", list(TABLES))
def test_the_record_of_a_pair_is_the_kits_and_says_golds_side(pilot, layout_data, output):
    name = PAIRS[output][0]
    for records, said in (
            ({**pilot["records"], name: {**pilot["records"][name], "value": {"rule": "other"}}},
             "the value of the record is not the alternative the pair stands for"),
            ({key: value for key, value in pilot["records"].items() if key != name},
             f"the kit has no record {name}")):
        _, against = compared({**pilot, "records": records}, layout_data[output], output)
        assert any(said in problem for problem in against.problems), against.problems


def test_the_pairs_of_records_are_the_kits(pilot):
    """A pair names a record of the kit, an output it is for and subsets of the event."""
    held = {output: (name, pair) for (name, output), pair in decisions.RECORD_PAIRS.items()
            if output in TABLES}
    assert {output: name for output, (name, _) in held.items()} == {
        output: name for output, (name, _) in PAIRS.items()}
    for name, pair in held.values():
        assert name in pilot["records"]
        assert {subset for sides in pair.subsets for subset in sides} <= set(
            pilot["event"].subsets)
