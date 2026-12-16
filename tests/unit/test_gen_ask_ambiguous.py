"""The tier `ask` plants a known ambiguous wording, which the oracle answers (ADR-030,
decision 7 and its amendment; catalog-4d, part 4d2).

catalog@4 lists one ambiguous wording, a display threshold that names no arm
(tfl.ae.socpt.threshold, `threshold_without_arm`, ADR-029 decision 6). In a kit of the
tier `ask` whose threshold is one of its readings, the natural SAP states the threshold
in one of the wording's examples, the standard form says by the item's controlled
sentence that the study is asked, the gold record is `asked` and cites both, and the
kit's oracle file holds the answer. PLAN.md section 11.3, `harness.oracle.NO_ANSWER` and
the rule of every generated kit's oracle file name the three cases of an ask (ADR-030's
amendment, option A, chosen by the base session on 2026-12-14).
"""

from __future__ import annotations

import json
import re
from types import SimpleNamespace

import pytest
import yaml

from specfirst.compile import house as houses
from specfirst.compile import records as recordsmod
from specfirst.compile.standard_form import StandardForm
from specfirst.gen import decisions, documents, gold, kits, scopes, study
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream
from specfirst.harness import oracle

SEED = "ask-ambiguous-a"
KEY = ("tfl.ae.socpt.threshold", "tfl-ae-soc-pt")
ITEM = "threshold_without_arm"
VALUE = {"rule": "min_percent_overall", "percent": 5}
CASES = ("no house default", "more than one known reading", "two documents disagree")


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@4", "open-default@4")


@pytest.fixture(scope="module")
def m1(pair):
    catalog, house = pair
    scenario = decisions.m1_scenario(0)
    design, _ = kits.sample_design(SEED, study.catalog_label(catalog), "train", scenario,
                                   scopes.M1)
    vector = kits.draw_vector(catalog, house, design, SEED, "train", scenario["values"])
    vector[KEY] = dict(VALUE)
    return design, scopes.records_of(vector, catalog)


def _write(pair, m1, tier, folder):
    catalog, house = pair
    design, listed = m1
    records, written = documents.write(catalog, house, design, listed, tier,
                                       scopes.units_of(catalog, scopes.M1),
                                       Stream(SEED, "documents"), folder, split="train")
    return records, written


@pytest.fixture(scope="module")
def asked(pair, m1, tmp_path_factory):
    folder = tmp_path_factory.mktemp("ask-kit")
    gold.copy_house(pair[1], folder)
    records, written = _write(pair, m1, "ask", folder)
    return folder, records, written


def _record(records):
    return next(r for r in records if (r["id"], r["unit"]) == KEY)


# ---- the three texts ------------------------------------------------------------------------


def test_the_three_texts_name_the_three_cases(root):
    plan = (root / "PLAN.md").read_text(encoding="ascii")
    section = plan[plan.index("### 11.3 Questions"):plan.index("### 11.4")]
    flat = " ".join(section.split())
    for text in (flat, oracle.NO_ANSWER, documents.ORACLE_RULE):
        assert all(case in text for case in CASES), text
    assert "i34.conflict-tier" in flat
    assert oracle.NO_ANSWER == (
        "No answer. The person who knows the study answers only about a decision that has "
        "no house default and that the documents do not state, that the documents state in "
        "a wording with more than one known reading, or on which two documents disagree.")
    assert documents.ORACLE_RULE == (
        "The oracle answers a decision only when it has no house default and the documents "
        "do not state it, when they state it in a wording with more than one known reading, "
        "or when two documents disagree on it (PLAN.md section 11.3).")


def test_a_kit_writes_the_rule(asked):
    assert yaml.safe_load((asked[0] / documents.ORACLE).read_text(encoding="ascii"))[
        "rule"] == documents.ORACLE_RULE


# ---- the plant ------------------------------------------------------------------------------


def test_the_ambiguous_decision_is_asked_and_cites_the_sentence(pair, asked):
    folder, records, written = asked
    record = _record(records)
    assert record["status"] == "asked" and record["value"] == VALUE
    assert recordsmod.class_of(record) == "study_input"
    standard, natural = record["citations"]
    assert (standard["doc"], natural["doc"]) == ("sap-standard", "sap")
    form = StandardForm(pair[0])
    assert standard["quote"] == form.ask_statement(*KEY[:1], ITEM)
    texts = documents.read_texts(folder)
    assert natural["quote"] in documents.paragraphs(texts["sap"])[natural["anchor"]]
    # The natural sentence is one of the wording's examples, with the percent of the value.
    examples = [example.replace("{percent}", "5") for example in next(
        item for item in pair[0].entry(KEY[0]).ambiguous if item["id"] == ITEM)["examples"]]
    assert " ".join(natural["quote"].split()) in examples
    # The standard form asks; a reader of decisions refuses it, parse_asked reads it back.
    _, _, _, _, asks = form.parse_asked(texts["sap-standard"])
    assert [(a["id"], a["unit"], a["ask"], a["anchor"]) for a in asks] == [
        (*KEY, ITEM, standard["anchor"])]
    assert KEY[0] in written["asked"]


def test_the_oracle_file_answers_it(asked):
    folder, records, _ = asked
    answers = documents.read_oracle(folder)["answers"]
    found = [a for a in answers if (a["decision"], a["unit"]) == KEY]
    assert found == [{"decision": KEY[0], "unit": KEY[1], "value": VALUE,
                      "answer": _record(records)["statement"]}]


def test_the_documents_check_takes_the_planted_ask(pair, m1, asked):
    folder, records, written = asked
    found, _ = documents.problems(pair[0], pair[1], folder,
                                  {"units": list(scopes.units_of(pair[0], scopes.M1)),
                                   "documents": written}, records, m1[0], [],
                                  with_probes=False)
    named = [line for name in ("parser", "tiers", "layout", "citations", "slots")
             for line in found[name] if KEY[0] in line or "ask" in line.lower()]
    assert named == []


def test_an_asked_decision_that_cites_a_document_otherwise_is_refused(pair, m1, asked):
    """The check of the tiers takes an asked decision with citations only when they are
    the planted ambiguous sentence (rule R5)."""
    folder, records, written = asked
    changed = [dict(r) for r in records]
    for record in changed:
        if (record["id"], record["unit"]) == KEY:
            record["citations"] = [dict(c) for c in record["citations"]]
            record["citations"][0]["quote"] = record["statement"]
    found, _ = documents.problems(pair[0], pair[1], folder,
                                  {"units": list(scopes.units_of(pair[0], scopes.M1)),
                                   "documents": written}, changed, m1[0], [],
                                  with_probes=False)
    assert any(KEY[0] in line and "cites" in line for line in found["tiers"]), found["tiers"]


def test_a_tier_that_asks_nothing_states_the_threshold(pair, m1, tmp_path):
    records, _ = _write(pair, m1, "standard", tmp_path)
    record = _record(records)
    assert record["status"] in ("stated", "default")
    assert not re.search("is asked", " ".join(c["quote"] for c in record.get("citations")
                                              or []))


# ---- the oracle and the control -------------------------------------------------------------


def test_the_oracle_answers_the_ask_and_not_a_stated_decision(pair, asked, tmp_path):
    folder, records, _ = asked
    run_dir, task_dir = tmp_path / "run", tmp_path / "task"
    oracle.write_oracle(folder, run_dir, "canary")
    text, answered = oracle.ask(pair[0], run_dir, task_dir, KEY[0], "which reading?",
                                unit=KEY[1], write_question=False)
    assert answered and _record(records)["statement"] in text
    stated = next(r for r in records if r["status"] == "stated")
    text, answered = oracle.ask(pair[0], run_dir, task_dir, stated["id"], "what is it?",
                                unit=stated["unit"], write_question=False)
    assert (text, answered) == (oracle.NO_ANSWER, False)


def test_the_control_asks_and_reads_the_answer(pair, m1, asked):
    """The parser on the standard form still recovers the decision (ADR-030, decision 4):
    the ask is answered from the oracle file, recorded stated from the person's answer,
    citing the answer and keeping the document's sentence as a second citation."""
    from specfirst.score import scorer
    from specfirst.score.reading import Documents

    catalog, house = pair
    folder, records, _ = asked
    oracle_file = {(a["decision"], a["unit"]): a["value"]
                   for a in documents.read_oracle(folder)["answers"]}
    case = SimpleNamespace(standard_form=("protocol-standard", "sap-standard"),
                           documents=Documents(documents.read_texts(folder)), gold=records,
                           features=designs.features(m1[0]), oracle=oracle_file)
    read, _ = scorer.control_records(SimpleNamespace(catalog=catalog, house=house), case)
    found = [r for r in read if (r["id"], r["unit"]) == KEY]
    assert len(found) == 1 and found[0]["value"] == VALUE
    assert found[0]["status"] == "stated" and found[0]["source"] == "study_input"
    assert [c["doc"] for c in found[0]["citations"]] == ["answers", "sap-standard"]
    assert json.dumps(found[0]["citations"][1]["quote"]) == json.dumps(
        StandardForm(catalog).ask_statement(KEY[0], ITEM))
