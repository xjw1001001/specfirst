"""The reader's procedure on version 4 (ADR-030, decision 4; issue #34, items 3, 4, 6 and
7): skills/core-reader/SKILL.md, sections 4 and 5.

A sentence in a wording the catalog entry lists under `ambiguous` is not silence, so the
house default does not apply, and the reader asks unless something else in the documents
settles the reading. Two documents that state two different alternatives are not settled
by the reader: the record is a conflict that cites both, and one question quotes both.
An answer is recorded as before, keeping the paragraphs asked about as citations.
"""

from __future__ import annotations

from specfirst.paths import repo_root

SKILL = repo_root() / "skills" / "core-reader" / "SKILL.md"


def sections() -> dict[str, str]:
    """The text of each numbered section, its blanks and line ends folded."""
    text = SKILL.read_text(encoding="ascii")
    found = {}
    for part in text.split("\n## ")[1:]:
        head, _, body = part.partition("\n")
        found[head.split(".")[0]] = " ".join(body.split())
    return found


def test_a_wording_the_entry_lists_as_ambiguous_is_not_silence():
    silence = sections()["4"]
    assert "listed under `ambiguous`" in silence
    assert "is not silence either: the default does not apply" in silence


def test_two_documents_that_disagree_are_a_conflict_the_reader_does_not_settle():
    silence = sections()["4"]
    assert "record what the statistical analysis plan states" not in silence
    assert "do not choose" in silence
    assert "the status `conflict`" in silence
    assert "both paragraphs" in silence and "one question that quotes both" in silence


def test_the_reader_asks_about_an_ambiguous_wording_nothing_else_settles():
    ask = sections()["5"]
    assert "nothing else in the documents settles which reading holds" in ask
    assert "a table shell's title, a worked example" in ask
    assert "name the entry, quote the sentence and list the readings" in ask
    assert "quote both" in ask


def test_the_reader_leaves_a_review_to_a_person_and_reads_version_2_as_version_1():
    """i35.reader-review-field: bin/check refuses a reader's record with a `review`."""
    record = sections()["3"]
    assert "Never write `review`, which `decision-record.v2` allows" in record
    assert "a person reviews the record later" in record
    assert "`decision-record.v2.schema.json`" in record
    assert ("What the rules below say of `decision-record.v1` holds for `decision-record.v2` "
            "too.") in record


def test_an_answer_keeps_the_paragraphs_asked_about_as_citations():
    ask = sections()["5"]
    assert "keep the paragraphs you asked about as citations" in ask


def test_a_value_given_without_the_ask_is_wrong_even_when_it_is_right():
    ask = sections()["5"]
    assert "a value given without the ask is wrong, also when it is the right one" in ask

