"""Answers as name/value text and their read-back (specfirst.harness.answers; issue #41;
docs/decisions/ADR-037.md). Every check is held against a planted defect (rule R5)."""

from __future__ import annotations

import copy
import json

import pytest

from specfirst import schemas
from specfirst.compile import catalog as catalogs
from specfirst.compile import records as recordsmod
from specfirst.harness import answers
from specfirst.machine.canonical import json_text

DOCS = ("protocol", "sap", "house")


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def made(catalog):
    return answers.probes(catalog)


def record(entry: str, unit: str, value: dict | None, catalog, **more) -> dict:
    from specfirst.compile.standard_form import StandardForm

    found = {"id": entry, "unit": unit, "value": value, "status": "stated",
             "source": "document_rule",
             "citations": [{"doc": "sap", "anchor": "4.1/p2", "quote": "as the plan says"}]}
    if value is not None:
        found["statement"] = StandardForm(catalog).render(entry, unit, value)
    return {**found, **more}


# ---- the schema --------------------------------------------------------------------------


def test_the_enums_of_an_answer_are_those_of_the_record_schema(root):
    schema = schemas.load(recordsmod.V1, root)
    assert tuple(schema["properties"]["status"]["enum"]) == answers.STATUSES
    assert tuple(schema["properties"]["source"]["enum"]) == answers.SOURCES


def test_the_reply_schema_keeps_the_documented_limits(catalog):
    schema = answers.reply_schema(catalog, catalog.keys(), DOCS)
    assert answers.schema_problems(schema) == []
    assert answers.schema_counts(schema) == {"optional": 0, "unions": 0}
    answer = schema["properties"]["decisions"]["items"]
    assert tuple(answer["properties"]) == answers.FIELDS == tuple(answer["required"])


def test_the_record_schema_cannot_be_the_answer_schema(root):
    """The plant of the limits check: decision-record.v1 itself."""
    found = answers.schema_problems(schemas.load(recordsmod.V1, root))
    assert any("`oneOf`" in problem and "/properties/value" in problem for problem in found)
    assert any("`minLength`" in problem and "/properties/statement" in problem
               for problem in found)
    assert any("additionalProperties" in problem for problem in found)


def test_a_typed_value_per_entry_needs_too_many_unions(catalog):
    several = [entry for entry in catalog.entries.values() if len(entry.alternatives) > 1]
    schema = {"type": "object", "additionalProperties": False,
              "required": [entry.id for entry in several],
              "properties": {entry.id: {"anyOf": [
                  {"type": "object", "additionalProperties": False, "required": ["rule"],
                   "properties": {"rule": {"type": "string", "const": alternative.id}}}
                  for alternative in entry.alternatives]} for entry in several}}
    assert len(several) > answers.UNION_LIMIT
    found = answers.schema_problems(schema)
    assert found == [f"{len(several)} parameters with a union type; the limit is 16 per "
                     "request"]


@pytest.mark.parametrize("change, words", [
    (lambda s: s["properties"]["decisions"]["items"]["required"].remove("source"), None),
    (lambda s: s["properties"]["decisions"]["items"].pop("additionalProperties"),
     "additionalProperties"),
    (lambda s: s["properties"]["decisions"].update(minItems=2), "`minItems` 2"),
    (lambda s: s["properties"]["decisions"].update(maxItems=50), "`maxItems`"),
    (lambda s: s["properties"]["decisions"]["items"]["properties"]["rule"].update(
        minLength=1), "`minLength`"),
    (lambda s: s["properties"]["decisions"]["items"]["properties"]["status"]["enum"].append(
        "Stated"), "differ only in capitalization"),
    (lambda s: s["properties"]["decisions"]["items"]["properties"]["rule"].update(
        pattern=r"^(a)\1$"), "backreference"),
    (lambda s: s["properties"]["decisions"]["items"]["properties"].update(
        value={"oneOf": [{"type": "null"}, {"type": "string"}]}), "`oneOf`"),
    (lambda s: s["properties"].update(more={"$ref": "http://example.invalid/x"}),
     "external `$ref`"),
    (lambda s: s["properties"]["decisions"]["items"].update(
        {"if": {"required": ["status"]}}), "`if` is not among the supported"),
])
def test_a_schema_past_a_limit_is_found(catalog, change, words):
    schema = answers.reply_schema(catalog, catalog.keys(), DOCS)
    change(schema)
    found = answers.schema_problems(schema)
    if words is None:  # one optional parameter is within the limit of 24
        assert found == [] and answers.schema_counts(schema)["optional"] == 1
    else:
        assert any(words in problem for problem in found), found


def test_optional_parameters_are_counted_against_24():
    properties = {f"p{n}": {"type": "string"} for n in range(25)}
    schema = {"type": "object", "properties": properties, "required": [],
              "additionalProperties": False}
    assert answers.schema_problems(schema) == [
        "25 optional parameters; the limit is 24 per request"]
    schema["required"] = ["p0"]
    assert answers.schema_problems(schema) == []


def test_a_recursive_schema_is_found():
    schema = {"type": "object", "additionalProperties": False, "required": ["node"],
              "properties": {"node": {"$ref": "#/$defs/node"}},
              "$defs": {"node": {"type": "object", "additionalProperties": False,
                                 "required": ["next"],
                                 "properties": {"next": {"$ref": "#/$defs/node"}}}}}
    assert answers.schema_problems(schema) == ["#/$defs/node: a recursive schema"]


# ---- an answer and its read-back -----------------------------------------------------


def test_the_examples_of_the_issue(catalog):
    end = record("ae.teae.end", "mod-ae-emergence",
                 {"rule": "last_dose_plus_days", "days": 30}, catalog)
    answer = answers.answer_of(end, catalog)
    assert answer["slots"] == [{"name": "days", "value": "30"}]
    assert answer["rule"] == "last_dose_plus_days"
    read = answers.record_of(answer, catalog, DOCS)
    assert read.record["value"] == {"rule": "last_dose_plus_days", "days": 30}
    assert read.problems == [] and read.notes == []
    entry = catalog.entries["demo.age.groups"]
    rule = next(a for a in entry.alternatives if any(s.type == "list[int]" for s in a.slots))
    name = next(s.name for s in rule.slots if s.type == "list[int]")
    groups = record("demo.age.groups", entry.units[0], {"rule": rule.id, name: [18, 65]},
                    catalog)
    answer = answers.answer_of(groups, catalog)
    assert {"name": name, "value": "18, 65"} in answer["slots"]
    assert answers.record_of(answer, catalog, DOCS).record["value"][name] == [18, 65]


def test_every_field_of_an_answer_is_text(catalog, made):
    for item in made:
        answer = answers.answer_of(item, catalog)
        assert tuple(answer) == answers.FIELDS
        assert all(isinstance(answer[key], str) for key in answers.FIELDS[:5])
        assert all(isinstance(slot["value"], str) and tuple(slot) == answers.SLOT_FIELDS
                   for slot in answer["slots"])


def test_a_record_without_a_value_has_no_rule(catalog):
    asked = record("ae.related.values", "mod-ae-emergence", None, catalog, status="asked",
                   source="none", citations=[])
    answer = answers.answer_of(asked, catalog)
    assert answer["rule"] == "" and answer["slots"] == []
    read = answers.record_of(answer, catalog, DOCS)
    assert read.record == {"id": "ae.related.values", "unit": "mod-ae-emergence",
                           "value": None, "status": "asked", "source": "none",
                           "citations": []}
    answer["slots"] = [{"name": "values", "value": '"RELATED"'}]
    assert answers.record_of(answer, catalog, DOCS).problems == [
        "an answer without a rule has no slots"]


def test_capitalization_of_a_closed_name_is_read_and_recorded(catalog):
    related = record("ae.related.values", "mod-ae-emergence",
                     {"rule": "stated_list", "values": ["Possible", "PROBABLE"]}, catalog)
    answer = answers.answer_of(related, catalog)
    answer.update(entry="AE.Related.Values", status="Stated", source="Document_Rule",
                  rule="Stated_List")
    answer["slots"][0]["name"] = "Values"
    answer["citations"][0]["doc"] = "SAP"
    read = answers.record_of(answer, catalog, DOCS)
    assert read.record.pop("statement") == related["statement"]
    assert json_text(read.record) == json_text(answers.reader_part(related))
    assert [(note["field"], note["got"], note["read_as"]) for note in read.notes] == [
        ("entry", "AE.Related.Values", "ae.related.values"), ("status", "Stated", "stated"),
        ("source", "Document_Rule", "document_rule"), ("rule", "Stated_List", "stated_list"),
        ("slot name", "Values", "values"), ("doc", "SAP", "sap")]
    # The text of a slot is never compared without case: the value keeps "Possible".
    assert read.record["value"]["values"] == ["Possible", "PROBABLE"]


@pytest.mark.parametrize("change, words", [
    (lambda a: a.update(entry="ae.no.such"), "`entry` is 'ae.no.such'"),
    (lambda a: a.update(unit="tfl-demographics"), "`unit` is 'tfl-demographics'"),
    (lambda a: a.update(rule="frozen_list"), "`rule` is 'frozen_list'"),
    (lambda a: a.update(status="decided"), "`status` is 'decided'"),
    (lambda a: a.update(source="sap"), "`source` is 'sap'"),
    (lambda a: a.pop("source"), "exactly the fields"),
    (lambda a: a.update(statement="x"), "exactly the fields"),
    (lambda a: a.update(slots=[]), "missing: values"),
    (lambda a: a["slots"].append({"name": "values", "value": '"A"'}), "given twice"),
    (lambda a: a["slots"].append({"name": "days", "value": "3"}), "`slot name` is 'days'"),
    (lambda a: a["slots"][0].update(value="RELATED"), "expected a double quote"),
    (lambda a: a["slots"][0].update(value='"RELATED" '), "goes on after the value"),
    (lambda a: a["slots"][0].update(value='"RELATED","OTHER"'), "goes on after the value"),
    (lambda a: a["slots"][0].update(value=["RELATED"]), "the value is not text"),
    (lambda a: a["slots"][0].update(value='" RELATED"'), "may not start or end with a space"),
    (lambda a: a["citations"][0].update(doc="csr"), "`doc` is 'csr'"),
    (lambda a: a["citations"][0].update(page=3), "a citation has exactly the fields"),
    (lambda a: a.update(citations="sap 4.1"), "`citations` is not a list"),
])
def test_an_answer_that_cannot_be_read_back_is_a_problem_never_a_guess(catalog, change, words):
    related = record("ae.related.values", "mod-ae-emergence",
                     {"rule": "stated_list", "values": ["RELATED"]}, catalog)
    answer = answers.answer_of(related, catalog)
    assert answers.record_of(copy.deepcopy(answer), catalog, DOCS).record is not None
    change(answer)
    read = answers.record_of(answer, catalog, DOCS)
    assert read.record is None
    assert any(words in problem for problem in read.problems), read.problems


@pytest.mark.parametrize("text", ["30.0", "+30", " 30", "30 ", "3e1", "thirty", "", "030"])
def test_an_integer_is_read_in_its_canonical_text_only(catalog, text):
    end = record("ae.teae.end", "mod-ae-emergence",
                 {"rule": "last_dose_plus_days", "days": 30}, catalog)
    answer = answers.answer_of(end, catalog)
    answer["slots"][0]["value"] = text
    assert answers.record_of(answer, catalog, DOCS).record is None


def test_a_reply_is_read_with_the_place_of_every_problem(catalog):
    good = record("ae.related.values", "mod-ae-emergence",
                  {"rule": "stated_list", "values": ["RELATED"]}, catalog)
    bad = answers.answer_of(good, catalog)
    bad["slots"][0]["value"] = "RELATED"
    reply = {"decisions": [answers.answer_of(good, catalog), bad],
             "unmapped": [{"doc": "SAP", "anchor": "5/p1", "quote": "q", "note": "n"},
                          {"doc": "sap", "anchor": "5/p2"}]}
    read = answers.read_reply(reply, catalog, DOCS)
    assert read.decisions == 2 and len(read.records) == 1
    assert read.unmapped == [{"doc": "sap", "anchor": "5/p1", "quote": "q", "note": "n"}]
    assert [problem.split(":")[0] for problem in read.problems] == [
        "decisions[1] (ae.related.values, mod-ae-emergence)", "unmapped[1]"]
    assert read.notes == [{"where": "unmapped[0]", "field": "doc", "got": "SAP",
                           "read_as": "sap"}]
    assert answers.read_reply({"decisions": []}, catalog, DOCS).problems
    assert answers.read_reply([], catalog, DOCS).problems


def test_a_record_of_version_0_or_outside_the_catalog_has_no_answer(catalog):
    old = record("ae.related.values", "mod-ae-emergence",
                 {"rule": "stated_list", "values": ["RELATED"]}, catalog)
    old["class"] = old.pop("source")
    with pytest.raises(answers.AnswerError, match="version 0"):
        answers.answer_of(old, catalog)
    custom = {"id": "custom:eff-baseline-rows", "unit": "tfl-efficacy-ancova",
              "value": {"rule": "base_of_week_records"}, "status": "asked", "source": "none"}
    with pytest.raises(answers.AnswerError, match="not an entry"):
        answers.answer_of(custom, catalog)


# ---- the conversion check ----------------------------------------------------------------


def test_the_probes_reach_every_slot_type_and_come_back_the_same(catalog, made):
    declared = {slot.type for entry in catalog.entries.values()
                for alternative in entry.alternatives for slot in alternative.slots}
    done = answers.conversion(made, catalog)
    assert done.passed, done.problems[:5]
    assert set(done.slot_types) == declared
    assert done.records == done.same == len(made) and done.custom == 0
    texts = json.dumps([item["value"] for item in made])
    assert "SCREENING  1" in texts and "Week 2, Day 1" in texts and "x; y" in texts


def collapsing(item: dict, catalog) -> dict:
    """The planted converter of issue #41: it collapses the blanks inside a text."""
    answer = answers.answer_of(item, catalog)
    for slot in answer["slots"]:
        slot["value"] = " ".join(slot["value"].split())
    return answer


def test_a_converter_that_collapses_blanks_is_caught(catalog, made):
    done = answers.conversion(made, catalog, to_answer=collapsing)
    assert not done.passed
    assert any("came back different in" in problem and "SCREENING  1" in problem
               for problem in done.problems), done.problems[:3]
    # It is the hard texts that catch it: a record with single blanks does not.
    plain = [record("ae.related.values", "mod-ae-emergence",
                    {"rule": "stated_list", "values": ["POSSIBLY RELATED"]}, catalog)]
    assert answers.conversion(plain, catalog, to_answer=collapsing).passed


def test_other_planted_converters_are_caught(catalog, made):
    def reordering(item, catalog):
        answer = answers.answer_of(item, catalog)
        for slot in answer["slots"]:
            if slot["value"].count('", "') == 1:
                first, second = slot["value"].split('", "')
                slot["value"] = f'"{second[:-1]}", "{first[1:]}"'
        return answer

    def floats(answer, catalog, docs=None):
        read = answers.record_of(answer, catalog, docs)
        if read.record and read.record["value"]:
            read.record["value"] = {key: float(value) if type(value) is int else value
                                    for key, value in read.record["value"].items()}
        return read

    def no_quote(item, catalog):
        answer = answers.answer_of(item, catalog)
        for citation in answer["citations"]:
            citation["quote"] = citation["quote"].strip().replace("  ", " ")
        return answer

    assert not answers.conversion(made, catalog, to_answer=reordering).passed
    assert not answers.conversion(made, catalog, to_record=floats).passed
    assert not answers.conversion(made, catalog, to_answer=no_quote).passed


def test_the_fields_no_answer_carries_are_counted_and_an_unknown_one_fails(catalog):
    gold = record("ae.related.values", "mod-ae-emergence",
                  {"rule": "stated_list", "values": ["RELATED"]}, catalog,
                  scoring="scored", binds=["adam:ADAE.AREL"], identifiable="separated")
    bare = {key: value for key, value in gold.items() if key != "citations"}
    custom = {"id": "custom:x", "unit": "tfl-efficacy-ancova", "value": {"rule": "r"},
              "status": "asked", "source": "none", "statement": "Free text."}
    done = answers.conversion([gold, {**bare, "status": "asked", "source": "none"}, custom],
                              catalog)
    assert done.passed and done.records == 3 and done.same == 2 and done.custom == 1
    assert done.other_fields == {"scoring": 2, "binds": 2, "identifiable": 2,
                                 "(no `citations` field: read as none)": 1}
    done = answers.conversion([{**gold, "reviewer": "x"}], catalog)
    assert not done.passed and "neither an answer's nor the machine's" in done.problems[0]


def test_a_review_is_the_machines_field_under_record_version_2_only(root, catalog):
    """A record of version 2 may carry a review (ADR-029, decision 2), which no answer
    holds: the conversion counts it with the machine's fields, as the outputs check does
    (`outputs.MACHINE_FIELDS_V2`). Under record version 1 the field is no record's, and a
    record that carries it fails (catalog-4d2: the pilot's 28 reviews in read-2c)."""
    from specfirst.compile import records as record_rules

    assert catalog.record_schema in record_rules.REVIEWED
    review = {"state": "proposed", "by": "clinical-sme", "point": "SME-19"}
    gold = record("ae.related.values", "mod-ae-emergence",
                  {"rule": "stated_list", "values": ["RELATED"]}, catalog, review=review)
    done = answers.conversion([gold], catalog)
    assert done.passed and done.same == 1 and done.other_fields["review"] == 1
    version_1 = catalogs.load(catalogs.default_dir(root, "catalog@3"))
    assert version_1.record_schema not in record_rules.REVIEWED
    old = record("ae.related.values", "mod-ae-emergence",
                 {"rule": "stated_list", "values": ["RELATED"]}, version_1, review=review)
    done = answers.conversion([old], version_1)
    assert not done.passed
    assert done.problems == ["record 1 (ae.related.values, mod-ae-emergence): the fields "
                             "review are neither an answer's nor the machine's"]


def test_a_statement_that_is_not_the_rendering_is_listed(catalog):
    """No answer carries a statement. A record's own one is compared with the rendering
    character by character: the reader of the kept dry run left out the double quotes of
    a text slot twice, and a statement with other blanks is not the rendering either."""
    good = record("ae.related.values", "mod-ae-emergence",
                  {"rule": "stated_list", "values": ["POSSIBLY  RELATED"]}, catalog)
    assert answers.conversion([good], catalog).exact
    for statement in (good["statement"].replace('"', ""),
                      good["statement"].replace("POSSIBLY  RELATED", "POSSIBLY RELATED")):
        done = answers.conversion([{**good, "statement": statement}], catalog)
        assert done.passed and not done.exact and done.same == 1
        assert "is not the rendering" in done.statements[0]
    bare = {key: value for key, value in good.items() if key != "statement"}
    done = answers.conversion([bare], catalog)
    assert done.exact and done.other_fields == {"(no `statement` field: rendered)": 1}
