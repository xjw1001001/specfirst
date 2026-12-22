"""The readers of a catalog's record schema take version 2 as they take version 1.

A catalog of record version 2 (`catalog@4`, ADR-029) splits a record's class into
`source` and `scoring`, as version 1 does, and adds `review`. Before catalog-4d the
readers that compared the schema with version 1 alone took version 2 for version 0
(docs/state/std.md, "Readers of `record_schema`"): the scorer's answer of the oracle,
the oracle's text, the check of a reader's records, the task's words, the gate's ask and
the edit loop's records. Each test here failed on main `eb99e42` (R5).
"""

from __future__ import annotations

import json
import re
from types import SimpleNamespace

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile import records
from specfirst.edit import loop
from specfirst.harness import oracle, outputs
from specfirst.harness import task as tasks
from specfirst.paths import repo_root
from specfirst.score import reading, scorer

V4 = ("catalog@4", "open-default@4")


@pytest.fixture(scope="module")
def pair4(root):
    return houses.load_pair(root, *V4)


def test_version_4_names_record_version_2_which_splits_the_class(pair4):
    catalog, _ = pair4
    assert catalog.record_schema == records.V2
    assert records.split(catalog.record_schema)


def reader_record(pair) -> dict:
    """A record a reader writes: the first default of the house, citing its statement,
    without the fields the machine fills or a person's review."""
    catalog, house = pair
    record = houses.default_records(catalog, house)[0]
    return {key: value for key, value in record.items()
            if key not in outputs.MACHINE_FIELDS_V2}


def problems_of(pair, record: dict, asks=None) -> list[str]:
    catalog, house = pair
    documents = reading.Documents({houses.DOCUMENT_ID: houses.standards_document(catalog,
                                                                                 house)})
    key = ((record["id"], record["unit"]),)
    return outputs.decision_problems([(1, record)], catalog, key, documents, asks)


def test_a_reader_record_of_version_2_without_the_machines_fields_is_valid(pair4):
    record = reader_record(pair4)
    assert record["source"] == "house_default" and "class" not in record
    assert problems_of(pair4, record) == []


@pytest.mark.parametrize("field, value", [
    ("scoring", "scored"), ("separation", "separated"),
    # A review is a person's, by a role of the catalog (ADR-029, decision 2); a reader
    # who writes one would take its record out of the footnote "Unconfirmed decisions".
    ("review", {"state": "confirmed", "by": "clinical-sme"}),
])
def test_a_reader_does_not_fill_the_machines_fields_or_a_review(pair4, field, value):
    record = reader_record(pair4)
    assert problems_of(pair4, {**record, field: value})[-1].endswith(
        f"`{field}` is filled by the machine, not the reader")


def test_an_answer_of_version_2_cites_an_answered_ask(pair4):
    record = reader_record(pair4)
    answer = {**record, "status": "stated", "source": "study_input",
              "citations": [{"doc": "answers", "anchor": "ask-1", "quote": "The answer."}]}
    asks = [{"n": 1, "decision": record["id"], "unit": record["unit"], "answered": True}]
    assert problems_of(pair4, answer, asks) == []


def test_the_oracle_names_the_ask_to_cite_under_version_2(pair4, tmp_path):
    catalog, _ = pair4
    record = reader_record(pair4)
    run_dir, task_dir = tmp_path / "run", tmp_path / "task"
    (run_dir / "private").mkdir(parents=True)
    (run_dir / oracle.ORACLE).write_text(json.dumps({"canary": "c", "answers": [
        {"decision": record["id"], "unit": record["unit"], "answer": "The answer."}]}),
        encoding="ascii")
    text, answered = oracle.ask(catalog, run_dir, task_dir, record["id"], "Which?",
                                record["unit"])
    assert answered and text == "Answer: The answer." + oracle.CITE.format(n=1)


def test_a_task_of_version_2_describes_source_and_scoring(pair4):
    catalog, _ = pair4
    keys = tasks.keys_of(catalog, ("tfl-ae-summary",))
    text = tasks.render(catalog, ("tfl-ae-summary",), keys, "T", [])
    assert f"`{tasks.record_schema_path(catalog)}`" in text
    assert tasks.record_schema_path(catalog) in tasks.RECORD_SCHEMAS
    assert "`stated`, source `study_input`" in text
    assert '"source": "document_rule"' in text and "`answers`" in text
    assert '"class"' not in text
    # When to ask: the three cases of ADR-030, decision 4 (catalog-4d, part 4d2), as
    # core-reader section 5 and the oracle's text of no answer name them.
    words = " ".join(text.split())
    assert " ".join(" ".join(tasks.ASK_WHEN_V2).split()) in words
    assert "lists under `ambiguous`" in words and "two documents disagree" in words
    assert " ".join(" ".join(tasks.ASK_WHEN).split()) not in words


def test_task_md_names_every_field_bin_check_refuses(pair4):
    """i35.reader-review-field: TASK.md of each version names the fields the reader leaves
    out, `review` among them from record version 2, and no other."""
    for label, fields in (("catalog@2", outputs.MACHINE_FIELDS),
                          ("catalog@3", outputs.MACHINE_FIELDS_V1),
                          (pair4[0].directory.name, outputs.MACHINE_FIELDS_V2)):
        catalog = catalogs.load(repo_root() / "standard" / label)
        units = ("tfl-ae-summary",)
        text = tasks.render(catalog, units, tasks.keys_of(catalog, units), "T", [])
        said = " ".join(line.split("\n\n")[0] for line in text.split("\n- ")
                        if line.startswith("Do not write"))
        assert sorted(re.findall(r"`([a-z]+)`", said)) == sorted(fields), label
        real = tasks.render_real(catalog, units, tasks.keys_of(catalog, units), ("sap",), [])
        assert ("`review`" in real) == ("review" in fields), label


def test_a_task_of_version_3_keeps_its_sentence_on_when_to_ask():
    catalog = catalogs.load(repo_root() / "standard" / "catalog@3")
    keys = tasks.keys_of(catalog, ("tfl-ae-summary",))
    text = tasks.render(catalog, ("tfl-ae-summary",), keys, "T", [])
    assert "\n".join(tasks.ASK_WHEN) in text and "`ambiguous`" not in text


def test_arm_c_records_the_oracles_answer_as_stated_under_version_2(pair4):
    catalog, house = pair4
    defaults = {(r["id"], r["unit"]) for r in houses.default_decisions(catalog, house, None)}
    key, rule = next((key, alternative.id) for key in catalog.keys() if key not in defaults
                     for alternative in catalog.entries[key[0]].alternatives
                     if not alternative.slots)
    value = {"rule": rule}
    case = scorer.Case(id="T", units=(key[1],), gold=[
        {"id": key[0], "unit": key[1], "value": value, "status": "asked",
         "source": "none", "scoring": "scored"}],
        arms=lambda _vector: [], data={}, standard_form=None, oracle={key: value})
    found, _ = scorer.control_records(SimpleNamespace(catalog=catalog, house=house), case)
    answer = [r for r in found if (r["id"], r["unit"]) == key]
    assert len(answer) == 1
    assert answer[0]["status"] == "stated" and answer[0]["source"] == "study_input"
    assert answer[0]["scoring"] == "scored" and "class" not in answer[0]
    assert answer[0]["citations"][0]["anchor"] == "ask-1"
    assert not any(problem for problem in records.problems(catalog, answer[0]))


def test_the_edit_loop_writes_records_of_version_2(pair4):
    catalog, house = pair4
    record = houses.default_records(catalog, house)[0]
    study = SimpleNamespace(machine=SimpleNamespace(catalog=catalog))
    edited = loop.edited_record(study, 1, (record["id"], record["unit"]), record["value"],
                                "The reason.")
    assert edited["status"] == "stated" and edited["source"] == "study_input"
    assert edited["scoring"] == "scored" and "class" not in edited
    assert "review" not in edited  # an edit drops the edited decision's review
    custom = loop.custom_record(1, "custom:x", record["unit"], None, "A statement.",
                                "The reason.", catalog.record_schema)
    assert custom["source"] == "none" and custom["scoring"] == "excluded"
    assert "class" not in custom
