"""real-4, S4 (asked by real-4a and real-4b; ruled by the base session on 2026-12-14; ADR-032,
amendment of 2026-12-14 (real-4): footnotes from the documents): a footnote that holds no
fact, worded by gold as a document of the kit words it.

The texts proof `quoted` (class rule_choice, a custom decision of the kit) names a document
of the kit and a page of it. The check finds our footnote, without its marker and its
blanks, in the text of that page as poppler reads it from the build's file, which holds the
kit's pin, and finds no fact in either footnote: a footnote with a fact keeps the
catalogue's rules. Nothing is quoted into git: the entry names the two texts by their
hashes, the document by its ID and the page by its number. The page and the footnotes are
invented (rule 4). Every check is planted (R5).
"""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
import toy_displays as displays
import toy_results as toy
import yaml
from test_csr_rows_order import printed

from specfirst import kit as kits
from specfirst.machine import accepted, ars, build, csr, grid, layout

THEIRS = "[1] A subject is counted once a row, whatever the number of reports."
OURS = "[1] Each subject is counted once in each row, however often the subject reports it."
DECISION = "custom:footnotes-documents"
# Our footnote stands on the page over two lines, in blanks of its own and without its
# marker.
PAGE = "\n".join([
    "Statistical Analysis Plan" + " " * 40 + "Page 4",
    "",
    "    Adverse events are summarized by preferred term. Each subject is counted once in",
    "    each   row, however often the subject reports it. The tables show counts.",
    "",
])
ENTRY = {"part": "footnote 1", "csr_sha256": csr.text_sha256(THEIRS),
         "ours_sha256": csr.text_sha256(OURS), "class": "rule_choice", "decision": DECISION,
         "proof": {"kind": "quoted", "doc": "sap", "page": 4}}


def pages(doc: str, number: int) -> str:
    """The pages of the documents of an invented kit: sap, page 4 is PAGE."""
    if doc != "sap":
        raise csr.CsrError(f"the kit has no document {doc}")
    return PAGE if number == 4 else "A page of another text.\n"


def judged(entry=ENTRY, ours=OURS, theirs=THEIRS, kind="footnote", reader=pages,
           records=(DECISION,), verdict=None) -> csr.Comparison:
    """`judge_texts` on one text of a comparison, its verdict the catalogue's unless given;
    the entry names the two texts by their hashes."""
    part = {"footnote": entry["part"], "title": "title 1"}.get(kind, kind)
    found = csr.Comparison("Out1", "9-1.01")
    found.texts.append(csr.Text(part, kind, ours, theirs, verdict or accepted.verdict(
        accepted.load(), kind, theirs, ours)))
    entry = dict(entry, part=part, csr_sha256=csr.text_sha256(theirs),
                 ours_sha256=csr.text_sha256(ours))
    csr.judge_texts(found, [entry], {}, [], set(records), pages=reader)
    return found


def test_a_footnote_without_a_fact_that_stands_on_a_page_of_a_document_of_the_kit():
    assert accepted.verdict(accepted.load(), "footnote", THEIRS, OURS).reason == "text"
    assert "[1]" not in PAGE and OURS[4:] not in PAGE  # found without marker and blanks
    found = judged()
    assert found.problems == [] and found.texts_classified == {"footnote 1": "rule_choice"}
    assert "footnote 1: differs (text) (rule_choice)" in "\n".join(found.lines())


SAME_FACT = "[1] A subject is counted once a row within 30 days."
TEXT_ONLY = accepted.Verdict(accepted.DIFFERS, reason="text")


@pytest.mark.parametrize(("arguments", "message"), [
    ({"entry": dict(ENTRY, **{"class": "reference_error"})}, "quoted proves a rule_choice"),
    ({"entry": dict(ENTRY, decision="pop.safety.rule"), "records": ("pop.safety.rule",)},
     "quoted cites a custom decision of the kit"),
    ({"entry": dict(ENTRY, decision="custom:none")}, "no decision record custom:none"),
    ({"entry": dict(ENTRY, proof={"kind": "quoted", "doc": "sap", "page": 5})},
     "our footnote does not stand on page 5 of sap"),
    # the page holds the CSR's words, not ours
    ({"reader": lambda doc, number: THEIRS[4:]}, "our footnote does not stand on page 4"),
    ({"entry": dict(ENTRY, proof={"kind": "quoted", "doc": "dataguide", "page": 4})},
     "the kit has no document dataguide"),
    ({"reader": None}, "the proof reads a page of a document of the kit, which the check was "
                       "not given"),
    ({"kind": "title"}, "the titles do not have the same words"),
    ({"kind": "population"}, "quoted is the proof for a footnote or a title"),
    # the footnotes differ in a fact or a mark: the catalogue's rules hold
    ({"ours": OURS.replace("once", "twice")}, "the footnotes differ in mark"),
    ({"ours": "[2]" + OURS[3:]}, "the footnotes differ in marker"),
    # a footnote with a fact the verdict leaves to the entry: refused all the same
    ({"ours": SAME_FACT.replace("A subject", "Each subject"), "theirs": SAME_FACT,
      "verdict": TEXT_ONLY}, "a footnote that holds a fact keeps the catalogue's rules (number)"),
    ({"ours": "[1]", "verdict": TEXT_ONLY}, "our footnote holds no words besides its marker"),
])
def test_a_quoted_proof_that_does_not_hold_is_a_problem(arguments, message):
    found = judged(**arguments)
    assert len(found.problems) == 1 and message in found.problems[0], found.problems
    assert found.texts_classified == {}


def test_a_footnote_with_a_fact_keeps_the_catalogues_rules():
    """The same fact in both footnotes: the catalogue accepts the rewording, and an entry
    for a text that does not differ is a problem, as it is today."""
    ours = SAME_FACT.replace("A subject", "Each subject")
    assert accepted.verdict(accepted.load(), "footnote", SAME_FACT, ours).status == \
        accepted.ACCEPTED
    found = judged(ours=ours, theirs=SAME_FACT)
    assert len(found.problems) == 1
    assert "an exception for a text that does not differ" in found.problems[0]


def test_a_quoted_entry_of_the_texts_section(tmp_path):
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"texts": {"Out1": [ENTRY]}}), encoding="ascii")
    assert csr.load_text_exceptions(path) == {"Out1": [ENTRY]}
    shape = "a 'quoted' proof is kind, doc and page"
    for proof, message in (
        ({"kind": "quoted", "doc": "sap"}, shape),
        ({"kind": "quoted", "page": 4}, shape),
        ({"kind": "quoted", "doc": "sap", "page": 4, "quote": "words"}, shape),
        ({"kind": "quoted", "doc": "", "page": 4}, shape),
        ({"kind": "quoted", "doc": 4, "page": 4}, shape),
        ({"kind": "quoted", "doc": "sap", "page": 0}, shape),
        ({"kind": "quoted", "doc": "sap", "page": "4"}, shape),
        ({"kind": "quoted", "doc": "sap", "page": True}, shape),
        ({"kind": "cells_reproduced", "doc": "sap", "page": 4}, "'proof' is a 'kind' out of "
                                                                "cells_reproduced, quoted"),
    ):
        path.write_text(yaml.safe_dump({"texts": {"Out1": [dict(ENTRY, proof=proof)]}}),
                        encoding="ascii")
        with pytest.raises(csr.CsrError, match=message):
            csr.load_text_exceptions(path)


KIT = SimpleNamespace(documents=(
    kits.Document("sap", "inputs/docs/sap.pdf", ()),
    kits.Document("define-adam", "inputs/docs/define-adam.xml", ())))


def test_the_pages_of_the_documents_of_a_kit_come_from_the_build(tmp_path, monkeypatch):
    read = []

    def page_text(pdf, page):
        read.append((pdf, page))
        return PAGE

    monkeypatch.setattr(build.csrparse, "page_text", page_text)
    reader = build.document_pages(KIT, tmp_path)
    assert reader("sap", 4) == PAGE and reader("sap", 4) == PAGE
    assert read == [(tmp_path / "inputs/docs/sap.pdf", 4)]  # read once, from the build
    for doc, message in (("dataguide", "the kit has no document dataguide"),
                         ("define-adam", "define-adam is no PDF")):
        with pytest.raises(csr.CsrError, match=message):
            reader(doc, 4)


@pytest.fixture(scope="module")
def toy_grid(root):
    data = displays.event_data()
    event = ars.index(data)
    spec = layout.parse(dict(displays.layout_data(), footnotes=[OURS]))
    assert layout.problems(spec, event) == []
    rows = toy.run(root, data)
    made = grid.build(event, spec, rows)
    table = printed(made, event, spec, rows, [row["label"] for row in made["rows"][1:]])
    return made, dict(table, footnotes=[THEIRS]), event, spec, rows


def test_the_build_holds_a_quoted_entry_against_the_pages_it_is_given(toy_grid):
    made, table, event, spec, rows = toy_grid
    assert made["footnotes"] == [OURS]
    compared = build.csr_against(made, table, event, spec, rows, [], {DECISION},
                                 texts=[ENTRY], pages=pages)
    assert compared.problems == [] and compared.texts_classified == {
        "footnote 1": "rule_choice"}
    alone = build.csr_against(made, table, event, spec, rows, [], {DECISION}, texts=[ENTRY])
    assert len(alone.problems) == 1 and "which the check was not given" in alone.problems[0]


def test_the_check_of_a_build_reads_the_pages_from_the_build(toy_grid, tmp_path, monkeypatch):
    """`csr_comparison` hands the judge the pages of the kit's documents in the build's
    folder; the CSR's parse and its records are stood in for."""
    made, table, event, spec, rows = toy_grid
    read = []
    monkeypatch.setattr(build.references, "read", lambda pdf, reference: table)
    monkeypatch.setattr(build.references, "cell_signoffs", lambda root, kit: set())
    monkeypatch.setattr(build.references, "problems", lambda kit, display, table: [])
    monkeypatch.setattr(build.csrparse, "page_text",
                        lambda pdf, page: read.append((pdf, page)) or PAGE)
    (tmp_path / "decisions.jsonl").write_text(json.dumps({"id": DECISION}) + "\n",
                                              encoding="ascii")
    kit = SimpleNamespace(id="toy", documents=KIT.documents, decisions=("decisions.jsonl",))
    display = SimpleNamespace(reference=SimpleNamespace(file="csr.pdf", table="9-9.99"))
    compared = build.csr_comparison(tmp_path, kit, tmp_path, display, event, spec, made, rows,
                                    [], texts=[ENTRY])
    assert compared.problems == [] and compared.texts_classified == {
        "footnote 1": "rule_choice"}
    assert read == [(tmp_path / "inputs/docs/sap.pdf", 4)]


# ---- real-4, S5 (ruled by the base session on 2026-12-14): a relation word one footnote
# has and the other lacks, with no number to relate; quotes and dashes as a PDF sets them

PAGE7 = "\n".join([
    "Statistical Analysis Plan" + " " * 40 + "Page 7",
    "",
    "    Tablets are packed within a blister. One tablet is packed in a blister.",
    "    Tablets within 30 days are packed. Tablets are packed once in a blister.",
    "    A nurse" + chr(0x2019) + "s vials are classi" + chr(0xFB01) + "ed in a tray "
    + chr(0x2013) + " shelf by shelf.",
    "    A pharmacist's cartons are sorted by date - one per shelf.",
    "",
])
ENTRY5 = dict(ENTRY, part="footnote 5", proof={"kind": "quoted", "doc": "sap", "page": 7})


def pages7(doc: str, number: int) -> str:
    return PAGE7 if (doc, number) == ("sap", 7) else pages(doc, number)


@pytest.mark.parametrize(("ours", "theirs"), [
    ("[5] Tablets are packed within a blister.", "[5] Tablets are packed in a blister."),
    # the word on their side
    ("[5] One tablet is packed in a blister.", "[5] One tablet is packed within a "
                                               "blister."),
])
def test_a_relation_word_one_footnote_lacks_with_no_number_is_a_wording(ours, theirs):
    assert accepted.verdict(accepted.load(), "footnote", theirs, ours).facts == ("mark",)
    found = judged(ENTRY5, ours=ours, theirs=theirs, reader=pages7)
    assert found.problems == [] and found.texts_classified == {"footnote 5": "rule_choice"}


@pytest.mark.parametrize(("ours", "theirs"), [
    # the page sets a typographic apostrophe, a ligature and an en dash where ours has none
    ("[5] A nurse's vials are classified in a tray - shelf by shelf.",
     "[5] Her vials sort in a tray - shelf by shelf."),
    # ours has them, the page the plain forms
    ("[5] A pharmacist" + chr(0x2019) + "s cartons are sorted by date " + chr(0x2013)
     + " one per shelf.", "[5] His cartons sort by date - one per shelf."),
])
def test_quotes_dashes_and_ligatures_are_read_as_the_catalogue_reads_them(ours, theirs):
    assert ours[4:] not in " ".join(PAGE7.split())
    found = judged(ENTRY5, ours=ours, theirs=theirs, reader=pages7)
    assert found.problems == [] and found.texts_classified == {"footnote 5": "rule_choice"}


@pytest.mark.parametrize(("ours", "theirs", "message"), [
    # another relation word in its place: another claim
    ("[5] Tablets are packed within a blister.", "[5] Tablets are packed beyond a blister.",
     "the footnotes differ in mark"),
    # a relation word dropped beside a number
    ("[5] Tablets within 30 days are packed.", "[5] Tablets in 30 days are packed.",
     "a footnote that holds a fact keeps the catalogue's rules (number)"),
    # a word of a number is no relation word
    ("[5] Tablets are packed once in a blister.", "[5] Tablets are packed in a blister.",
     "the footnotes differ in mark"),
])
def test_another_mark_than_a_relation_word_one_footnote_lacks_fails(ours, theirs, message):
    found = judged(ENTRY5, ours=ours, theirs=theirs, reader=pages7)
    assert len(found.problems) == 1 and message in found.problems[0], found.problems
    assert found.texts_classified == {}


# The final review of real-4, C3 (ADR-032, amendment of 2026-12-20): S5's premise, that a
# relation word relates nothing in a footnote without a number, does not hold for every
# word: a word can state a sign, a direction or a comparison without one. S5 accepts an
# extra relation word only from its own list, the words the pilot's quoted footnotes need.
# In each case our footnote stands on the page, so only the rule refuses it.


def quoted_alone(ours: str, theirs: str) -> csr.Comparison:
    """`judge_texts` on footnote 5, with a page that holds our footnote."""
    page = "Statistical Analysis Plan    Page 7\n\n    " + ours[4:] + "\n"
    return judged(ENTRY5, ours=ours, theirs=theirs,
                  reader=lambda doc, number: page if (doc, number) == ("sap", 7) else
                  pages(doc, number))


def refused_as_a_mark(found: csr.Comparison) -> bool:
    return (len(found.problems) == 1 and "the footnotes differ in mark" in found.problems[0]
            and found.texts_classified == {})


def test_s5s_own_list_is_the_words_the_pilot_needs():
    """Footnote 5 of Out14-5-01 and of Out14-5-02 (the kit check holds them)."""
    assert csr.S5_RELATION_WORDS == ("within",) and set(csr.S5_RELATION_WORDS) == S5_LIST
    assert set(csr.S5_RELATION_WORDS) <= set(accepted.load().relation_words)


@pytest.mark.parametrize("word", ["negative", "positive", "minus", "plus"])
def test_a_sign_word_one_footnote_lacks_fails(word):
    found = quoted_alone(f"[5] A {word} reading is logged in a ledger.",
                         "[5] A reading is logged in a ledger.")
    assert refused_as_a_mark(found), found.problems


def test_less_read_as_minus_one_footnote_lacks_fails():
    found = quoted_alone("[5] A reading less the tare is logged in a ledger.",
                         "[5] A reading the tare is logged in a ledger.")
    assert refused_as_a_mark(found), found.problems


@pytest.mark.parametrize("word", ["increase", "increased", "decrease", "decreased",
                                  "improvement", "improved", "worsening", "worsened"])
def test_a_direction_word_one_footnote_lacks_fails(word):
    found = quoted_alone(f"[5] A weight {word} is logged in a ledger.",
                         "[5] A weight is logged in a ledger.")
    assert refused_as_a_mark(found), found.problems


def test_a_comparison_word_one_footnote_lacks_fails():
    found = quoted_alone("[5] A higher weight is logged in a ledger.",
                         "[5] A weight is logged in a ledger.")
    assert refused_as_a_mark(found), found.problems


# S5's list as ADR-032 names it (the amendment of 2026-12-20); the test above holds the code
# to it.
S5_LIST = {"within"}


@pytest.mark.parametrize("word", sorted(set(accepted.load().relation_words) - S5_LIST))
def test_every_relation_word_outside_s5s_list_fails(word):
    """Base's plant for C3: every relation word of accepted@1 outside S5's list fails as an
    extra, on either side ("less" with no "than" after it is read as "minus")."""
    ours, theirs = f"[5] Tablets are packed {word} a blister.", "[5] Tablets are packed " \
        "a blister."
    assert accepted.verdict(accepted.load(), "footnote", theirs, ours).facts == ("mark",)
    assert refused_as_a_mark(quoted_alone(ours, theirs))
    # the word on their side
    assert refused_as_a_mark(quoted_alone(theirs, ours))


# real-5 (ADR-053, decision 4): a title of the CSR's that shortens a word of ours.
TITLE = "Table 9: Score at Week 12 - Median of Completers"
SHORT = "Table 9: Score at Wk 12-Median of Completers"
TITLE_PAGE = "Displays\n   Table 9:  Score at Week 12 -\n   Median of Completers\n"


def title(theirs: str = SHORT, ours: str = TITLE, page: str = TITLE_PAGE) -> csr.Comparison:
    return judged(kind="title", ours=ours, theirs=theirs, reader=lambda doc, number: page)


def test_a_title_that_shortens_a_word_of_ours_is_quoted():
    assert accepted.verdict(accepted.load(), "title", SHORT, TITLE).status == accepted.DIFFERS
    found = title()
    assert found.problems == [] and found.texts_classified == {"title 1": "rule_choice"}


@pytest.mark.parametrize(("arguments", "message"), [
    # the base session's first change: a word that begins another is no abbreviation of it
    ({"theirs": SHORT.replace("Median", "Mean")}, "do not have the same words"),
    ({"theirs": SHORT.replace("Completers", "Compl")}, "do not have the same words"),
    ({"theirs": SHORT.replace("Completers", "Patients")}, "do not have the same words"),
    ({"theirs": SHORT + " Only"}, "do not have the same words"),
    ({"theirs": SHORT.replace("Median of ", "")}, "do not have the same words"),
    ({"theirs": "Table 9: Score at 12 Wk-Median of Completers"}, "do not have the same words"),
    ({"theirs": SHORT.replace("12", "16")}, "the titles differ in number"),
    # the abbreviation is the CSR's, not ours: ours is the document's
    ({"theirs": TITLE, "ours": SHORT}, "do not have the same words"),
    ({"page": TITLE_PAGE.replace("Median", "Mean")}, "our title does not stand on page 4"),
])
def test_another_title_is_not_quoted(arguments, message):
    found = title(**arguments)
    assert len(found.problems) == 1 and message in found.problems[0], found.problems
    assert found.texts_classified == {}


def test_the_table_of_abbreviations_is_closed():
    assert csr.SHORTENED == {"wk": "week"}


@pytest.mark.parametrize(("theirs", "ours"), [
    (" (> Baseline)", " (< Baseline)"), (" by Score+", " by Score"),
    (" by Score", " by Score+"), (" by Score", " by Score %"), (" - Final", " + Final"),
])
def test_a_title_with_another_sign_is_not_quoted(theirs, ours):
    """The review of real-5, F5: the words alone were compared, so a sign more, less or in
    the place of another passed."""
    found = title(SHORT + theirs, TITLE + ours, TITLE + ours)
    assert found.texts_classified == {} and len(found.problems) == 1
    assert "the titles do not have the same words and signs" in found.problems[0]


def test_the_blanks_of_a_title_do_not_count():
    more = (" (> Baseline)", " ( >  Baseline )")
    found = title(SHORT + more[1], TITLE + more[0], TITLE + more[0])
    assert found.problems == [], found.problems
