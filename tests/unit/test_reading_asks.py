"""The scoring of asks on version 4 (ADR-030, decision 4; PLAN.md section 9.1, the row
"questions"; issue #34, item 7).

A decision that a document states in a wording the entry lists as ambiguous, with nothing
else to settle it, is one to ask about. Its gold is `asked`, the oracle's answer as its
value, and it cites the sentence: that citation tells it from silence, whose gold
`asked` cites nothing. A value given for it without the ask is a value error, also when
it equals gold, and the reading score counts it apart as a guessed ambiguous reading.
Silence keeps its score: a value nobody asked for is a guess, and no ambiguous reading.
"""

from __future__ import annotations

from specfirst.score import report
from specfirst.score.reading import Documents, score

UNITS = ("mod-x",)
SENTENCE = "Events reported by at least 5% of the subjects in any treatment group."
DOCUMENTS = Documents({"sap": "# Plan\n\nDocument: sap\n\n## 1 Things (mod-x)\n\n"
                              f"[1/s1] {SENTENCE}\n"})
READ = {"rule": "min_percent_any_arm", "percent": 5}
OTHER = {"rule": "min_percent_overall", "percent": 5}
CUT = {"rule": "cut", "at": 65}
AMBIGUOUS, SILENT = ("a.threshold", "mod-x"), ("a.cut", "mod-x")
CITED = {"doc": "sap", "anchor": "1/s1", "quote": SENTENCE}
GOLD = [
    {"id": "a.threshold", "unit": "mod-x", "value": READ, "status": "asked", "source": "none",
     "scoring": "scored", "citations": [CITED]},
    {"id": "a.cut", "unit": "mod-x", "value": CUT, "status": "asked", "source": "none",
     "scoring": "scored"},
]


def answer(key, value, n, *cited):
    """A reader's record of a person's answer (version 1): stated, study_input, citing the
    answer, and the paragraphs asked about."""
    return {"id": key[0], "unit": key[1], "value": value, "status": "stated",
            "source": "study_input", "citations": [
                {"doc": "answers", "anchor": f"ask-{n}", "quote": "the answer"}, *cited]}


def read_as(value):
    """A reader's record that takes one reading of the sentence as stated, without the ask."""
    return {"id": "a.threshold", "unit": "mod-x", "value": value, "status": "stated",
            "source": "document_rule", "citations": [CITED]}


def item_of(result, key):
    return next(item for item in result.decisions if item.key == key)


def test_a_value_for_an_ambiguous_wording_without_the_ask_is_a_guessed_reading():
    result = score(GOLD, [read_as(READ), answer(SILENT, CUT, 1)], {}, UNITS, DOCUMENTS,
                   asked={SILENT})
    item = item_of(result, AMBIGUOUS)
    assert item.ambiguous and item.guessed
    assert item.value is False  # the gold value, but read without the ask
    assert [found.key for found in result.guessed()] == [AMBIGUOUS]
    assert not result.perfect


def test_another_reading_without_the_ask_is_a_guessed_reading_as_well():
    result = score(GOLD, [read_as(OTHER), answer(SILENT, CUT, 1)], {}, UNITS, DOCUMENTS,
                   asked={SILENT})
    item = item_of(result, AMBIGUOUS)
    assert item.guessed and item.value is False


def test_the_ask_and_its_answer_score_the_value_and_guess_nothing():
    candidate = [answer(AMBIGUOUS, READ, 1, CITED), answer(SILENT, CUT, 2)]
    result = score(GOLD, candidate, {}, UNITS, DOCUMENTS, asked={AMBIGUOUS, SILENT})
    for key in (AMBIGUOUS, SILENT):
        item = item_of(result, key)
        assert item.value is True and item.status_ok is True and not item.guessed, key
    assert result.guessed() == [] and result.asks.exact and result.perfect


def test_silence_read_without_the_ask_is_a_guess_and_no_ambiguous_reading():
    stated = {"id": "a.cut", "unit": "mod-x", "value": CUT, "status": "stated",
              "source": "document_rule", "citations": [CITED]}
    result = score(GOLD, [answer(AMBIGUOUS, READ, 1, CITED), stated], {}, UNITS, DOCUMENTS,
                   asked={AMBIGUOUS})
    item = item_of(result, SILENT)
    assert not item.ambiguous and not item.guessed
    assert item.value is False and "the gold value, but not asked: a guess" in item.notes
    assert result.guessed() == []


def test_a_decision_left_out_takes_no_guessed_reading():
    default = {"id": "a.threshold", "unit": "mod-x", "value": READ, "status": "default",
               "source": "house_default", "citations": [
                   {"doc": "house", "anchor": "a.threshold", "quote": "the default"}]}
    result = score(GOLD, [answer(SILENT, CUT, 1)], {AMBIGUOUS: default}, UNITS, DOCUMENTS,
                   asked={SILENT})
    item = item_of(result, AMBIGUOUS)
    assert item.source == "default" and item.value is False and not item.guessed


def test_the_report_counts_the_guessed_readings_apart():
    result = score(GOLD, [read_as(READ), answer(SILENT, CUT, 1)], {}, UNITS, DOCUMENTS,
                   asked={SILENT})
    said = report.reading_lines(result)
    assert ("  guessed an ambiguous reading: 1 of 1 decisions stated in a wording with more "
            "than one known reading (a value without the ask): a.threshold (mod-x)") in said
    # Without such a decision in gold the report has no line for it (version 3 and before).
    plain = score(GOLD[1:], [answer(SILENT, CUT, 1)], {}, UNITS, DOCUMENTS, asked={SILENT})
    assert not any("ambiguous" in line for line in report.reading_lines(plain))


def test_an_ask_that_cites_the_house_or_the_answers_is_no_ambiguous_statement():
    """Only a document of the study marks the wording: gold `asked` that cites the house
    standard or the answers of a person is still silence (review F5)."""
    from specfirst.score.reading import asks_about_a_statement

    for doc in ("house", "answers"):
        record = {**GOLD[0], "citations": [{"doc": doc, "anchor": "x", "quote": "q"}]}
        assert not asks_about_a_statement(record), doc
        result = score([record, GOLD[1]], [read_as(READ), answer(SILENT, CUT, 1)], {}, UNITS,
                       DOCUMENTS, asked={SILENT})
        assert not item_of(result, AMBIGUOUS).guessed, doc
    assert asks_about_a_statement(GOLD[0]) and not asks_about_a_statement(GOLD[1])


def test_a_record_that_gives_no_value_guesses_no_reading():
    """The candidate wrote the decision without a value and did not ask: a miss, not a
    guessed reading (review F5)."""
    empty = {**read_as(READ), "value": None}
    result = score(GOLD, [empty, answer(SILENT, CUT, 1)], {}, UNITS, DOCUMENTS,
                   asked={SILENT})
    item = item_of(result, AMBIGUOUS)
    assert item.ambiguous and not item.guessed and item.value is False
    assert result.guessed() == []


def test_an_ambiguous_quirk_whose_value_is_not_scored_is_no_guessed_reading():
    """A rule choice or a reference error of gold is not scored by its value, so a value
    read without the ask is not counted as a guessed reading either (review F9)."""
    quirk = {**GOLD[0], "scoring": "rule_choice"}
    result = score([quirk, GOLD[1]], [read_as(READ), answer(SILENT, CUT, 1)], {}, UNITS,
                   DOCUMENTS, asked={SILENT})
    item = item_of(result, AMBIGUOUS)
    assert item.ambiguous and not item.scored and not item.guessed
    # Nor does the report count it among the ambiguous decisions: the line's total is of
    # the scored ones, so with none scored there is no line (review, second pass, S3).
    assert not any("ambiguous" in line for line in report.reading_lines(result))
    both = score([quirk, GOLD[1], {**GOLD[0], "id": "a.other"}],
                 [read_as(READ), answer(SILENT, CUT, 1)], {}, UNITS, DOCUMENTS, asked={SILENT})
    line = next(line for line in report.reading_lines(both) if "ambiguous" in line)
    assert line.startswith("  guessed an ambiguous reading: 0 of 1 decisions")
