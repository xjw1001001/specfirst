"""Decision records of version 1 in the slice (ADR-024, decision 2; std-2c2, step 3).

A catalog names the schema of its records: version 0 (`class`) for catalog@2, version 1
(`source` and `scoring`) for catalog@3. What a reader writes under version 1: a person's
answer is `stated` with the source `study_input` and cites the answer (`doc` `answers`,
anchor `ask-<n>`, decision 2c); `scoring` and `separation` are the machine's. The scorer
reads either version through the class of version 0 it stands for (`records.class_of`).
"""

from __future__ import annotations

import json

import pytest

from specfirst.compile import house as houses
from specfirst.compile import records
from specfirst.harness import oracle, outputs
from specfirst.harness import task as tasks
from specfirst.score import reading

V2 = ("catalog@2", "open-default@2")
V3 = ("catalog@3", "open-default@3")


@pytest.fixture(scope="module")
def pair3(root):
    return houses.load_pair(root, *V3)


@pytest.fixture(scope="module")
def pair2(root):
    return houses.load_pair(root, *V2)


def test_provenance_is_the_class_or_the_source_and_scoring():
    assert records.provenance(records.V0, "document_rule", "stated") == {
        "class": "document_rule"}
    assert records.provenance(records.V1, "document_rule", "stated") == {
        "source": "document_rule", "scoring": "scored"}
    assert records.provenance(records.V1, "study_input", "asked") == {
        "source": "none", "scoring": "scored"}


@pytest.mark.parametrize("record, klass", [
    ({"status": "stated", "class": "document_rule"}, "document_rule"),
    ({"status": "asked", "class": "study_input"}, "study_input"),
    ({"status": "stated", "source": "document_rule", "scoring": "scored"}, "document_rule"),
    ({"status": "default", "source": "house_default", "scoring": "scored"}, "house_default"),
    ({"status": "asked", "source": "none", "scoring": "scored"}, "study_input"),
    ({"status": "stated", "source": "study_input", "scoring": "scored"}, "study_input"),
    ({"status": "stated", "source": "none", "scoring": "rule_choice"}, "gold_quirk"),
    ({"status": "stated", "source": "none", "scoring": "reference_error"}, "gold_quirk"),
    ({"status": "stated", "source": "none", "scoring": "excluded"}, "no_gold"),
    ({"status": "conflict", "source": "none"}, None),
])
def test_the_class_a_record_of_either_version_stands_for(record, klass):
    assert records.class_of(record) == klass


def test_an_answer_is_asked_in_version_0_and_stated_in_version_1():
    assert records.answered({"status": "asked", "class": "study_input"})
    assert records.answered({"status": "stated", "source": "study_input"})
    assert not records.answered({"status": "stated", "source": "document_rule"})
    assert not records.answered({"status": "stated", "class": "document_rule"})
    assert not records.answered({"status": "asked", "source": "none"})


def test_an_answer_of_version_1_scores_against_gold_asked():
    gold = [{"id": "x.rule", "unit": "mod-x", "value": {"rule": "a"}, "status": "asked",
             "source": "none", "scoring": "scored"}]
    answer = {"id": "x.rule", "unit": "mod-x", "value": {"rule": "a"}, "status": "stated",
              "source": "study_input",
              "citations": [{"doc": "answers", "anchor": "ask-1", "quote": "A."}]}
    found = reading.score(gold, [answer], {}, ("mod-x",), asked={("x.rule", "mod-x")})
    item = found.decisions[0]
    assert (item.gold_class, item.status_ok, item.value) == ("study_input", True, True)
    # Not asked: the right value is a guess.
    guessed = reading.score(gold, [answer], {}, ("mod-x",), asked=set()).decisions[0]
    assert (guessed.status_ok, guessed.value) == (True, False)
    # A stated record from a document does not answer an ask.
    stated = {**answer, "source": "document_rule"}
    assert not reading.score(gold, [stated], {}, ("mod-x",),
                             asked={("x.rule", "mod-x")}).decisions[0].status_ok


def reader_record(pair) -> dict:
    """A record a reader writes: the first default of the house, citing its statement,
    without the fields the machine fills."""
    catalog, house = pair
    record = houses.default_records(catalog, house)[0]
    return {key: value for key, value in record.items()
            if key not in outputs.MACHINE_FIELDS_V1}


def problems_of(pair, record: dict, asks=None) -> list[str]:
    catalog, house = pair
    documents = reading.Documents({houses.DOCUMENT_ID: houses.standards_document(catalog,
                                                                                 house)})
    key = ((record["id"], record["unit"]),)
    return outputs.decision_problems([(1, record)], catalog, key, documents, asks)


def test_a_reader_record_of_version_1_without_the_machines_fields_is_valid(pair3):
    record = reader_record(pair3)
    assert record["source"] == "house_default" and "class" not in record
    assert problems_of(pair3, record) == []
    for field in ("scoring", "separation"):
        assert problems_of(pair3, {**record, field: "scored"})[-1].endswith(
            f"`{field}` is filled by the machine, not the reader")


def test_a_record_of_the_other_version_does_not_fit(pair2, pair3):
    v1 = reader_record(pair3)
    v0 = reader_record(pair2)
    assert problems_of(pair2, v0) == []
    assert problems_of(pair2, v1) != [] and problems_of(pair3, v0) != []


def test_an_answer_cites_an_answered_ask_of_its_decision(pair3):
    record = reader_record(pair3)
    answer = {**record, "status": "stated", "source": "study_input",
              "citations": [{"doc": "answers", "anchor": "ask-2", "quote": "The answer."}]}
    asks = [{"n": 1, "decision": record["id"], "unit": record["unit"], "answered": False},
            {"n": 2, "decision": record["id"], "unit": record["unit"], "answered": True}]
    assert problems_of(pair3, answer, asks) == []
    assert problems_of(pair3, answer) == []  # bin/check before the run's log is read
    wrong = {**answer, "citations": [{**answer["citations"][0], "anchor": "ask-1"}]}
    assert problems_of(pair3, wrong, asks) == [
        f"decisions.jsonl:1: citation 1: cites the answer 'ask-1'; the answered asks of the "
        f"run about {record['id']} ({record['unit']}) are ask-2"]
    assert any("ask-<n>" in problem for problem in problems_of(
        pair3, {**answer, "citations": [{**answer["citations"][0], "anchor": "q2"}]}))
    # An answer that cites no answer does not fit the schema (ADR-024, 2c).
    uncited = {**answer, "citations": record["citations"]}
    assert problems_of(pair3, uncited, asks) != []


def ask_once(pair, tmp_path, record: dict) -> str:
    catalog, _ = pair
    run_dir, task_dir = tmp_path / "run", tmp_path / "task"
    (run_dir / "private").mkdir(parents=True)
    (run_dir / oracle.ORACLE).write_text(json.dumps({"canary": "c", "answers": [
        {"decision": record["id"], "unit": record["unit"], "answer": "The answer."}]}),
        encoding="ascii")
    text, answered = oracle.ask(catalog, run_dir, task_dir, record["id"], "Which?",
                                record["unit"])
    assert answered
    return text


def test_the_oracle_names_the_ask_to_cite_under_version_1(pair2, pair3, tmp_path):
    record = reader_record(pair3)
    assert ask_once(pair3, tmp_path / "v1", record) == (
        "Answer: The answer." + oracle.CITE.format(n=1))
    assert ask_once(pair2, tmp_path / "v0", record) == "Answer: The answer."


def test_a_task_ships_and_describes_the_record_schema_of_its_catalog(pair2, pair3):
    text = {}
    for label, (catalog, _) in (("v0", pair2), ("v1", pair3)):
        keys = tasks.keys_of(catalog, ("tfl-ae-summary",))
        text[label] = tasks.render(catalog, ("tfl-ae-summary",), keys, "T", [])
        assert tasks.record_schema_path(catalog) in tasks.RECORD_SCHEMAS
        assert f"`{tasks.record_schema_path(catalog)}`" in text[label]
    assert "`asked`, class `study_input`" in text["v0"]
    assert '"class": "document_rule"' in text["v0"]
    assert "`stated`, source `study_input`" in text["v1"]
    assert '"source": "document_rule"' in text["v1"] and "`answers`" in text["v1"]
    assert "[ae.teae.start/no_start_date]" in text["v0"]
    assert "[ae.teae.start/no_treatment_start]" in text["v1"]
