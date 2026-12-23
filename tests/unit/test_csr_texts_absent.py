"""real-5 (ADR-053, decision 5): the text proof `in_no_document`, for a note, or one
sentence of a note, that the CSR prints and gold does not, since no document of the kit
states it. It never accepts words of gold.

Every document is read whole, and the proof fails when five words in a row of the text stand
in one of them, or the whole text where it has fewer than five. The documents, the notes and
the table are invented (rule 4). Every check is planted (R5).
"""

from __future__ import annotations

import copy
from types import SimpleNamespace

import pytest
import toy_displays as displays
import toy_results as toy
import yaml
from test_csr_rows_order import printed

from specfirst.machine import ars, build, csr, grid, layout, nodocument

DECISION = "custom:footnotes-documents"
NOTE = "Note that one visit was moved by the snow of that winter."
WORDS = "one visit was moved by the snow of that winter"
FIRST = "[1] Each subject is counted once in each row."
SECOND = "[2] The score is the mean of the items that were answered."
SENTENCE = "The clinic was closed for the week of the storm."
DOCUMENTS = {"sap": ["The plan of the study.\nEach subject is counted once in each row.\n"],
             "define": ["The score is the mean of the items that were answered."]}


def whole(part: str = "footnote 3", text: str = NOTE, **changed) -> dict:
    return {"part": part, "csr_sha256": csr.text_sha256(text), "class": "rule_choice",
            "decision": DECISION, "proof": {"kind": "in_no_document"}, **changed}


def sentence(theirs: str, ours: str, number: int, part: str = "footnote 1") -> dict:
    return {**whole(part, theirs), "ours_sha256": csr.text_sha256(ours),
            "proof": {"kind": "in_no_document", "sentence": number}}


@pytest.fixture(scope="module")
def toy_grid(root):
    data = displays.event_data()
    event = ars.index(data)
    rows = toy.run(root, data)
    spec = layout.parse(copy.deepcopy(displays.LAYOUT))
    made = grid.build(event, spec, rows)
    table = printed(made, event, spec, rows, [row["label"] for row in made["rows"][1:]])
    return SimpleNamespace(event=event, rows=rows, spec=spec, made=made, table=table)


def against(toy_grid, theirs: list[str], ours: list[str], texts: list[dict],
            documents=DOCUMENTS, records=(DECISION,)) -> csr.Comparison:
    """The whole comparison of the toy grid with a table whose notes are `theirs`."""
    def read():
        if isinstance(documents, Exception):
            raise documents
        return documents

    return build.csr_against(dict(toy_grid.made, footnotes=ours),
                             dict(toy_grid.table, footnotes=theirs), toy_grid.event,
                             toy_grid.spec, toy_grid.rows, [], set(records), texts,
                             documents=None if documents is None else read)


def test_a_note_no_document_states_is_classified(toy_grid):
    found = against(toy_grid, [FIRST, SECOND, NOTE], [FIRST, SECOND], [whole()])
    assert found.problems == [] and found.texts_classified == {"footnote 3": "rule_choice"}
    said = "\n".join(found.lines())
    assert "footnote 3: printed by the CSR alone, in no document of the kit (rule_choice)" in said
    assert "snow" not in said and "0 differ, 0 of them" in said


def test_without_an_entry_the_number_of_notes_differs(toy_grid):
    found = against(toy_grid, [FIRST, SECOND, NOTE], [FIRST, SECOND], [])
    assert any("2 footnotes, the CSR 3" in problem for problem in found.problems)


def test_a_note_between_two_of_ours(toy_grid):
    """The parts keep the CSR's numbers, and the rest pair in order."""
    entry = whole("footnote 2")
    found = against(toy_grid, [FIRST, NOTE, SECOND], [FIRST, SECOND], [entry])
    assert found.problems == []
    assert [text.part for text in found.texts if text.kind == "footnote"] == [
        "footnote 1", "footnote 3"]
    found = against(toy_grid, [FIRST, NOTE, SECOND.replace("mean", "sum")], [FIRST, SECOND],
                    [entry])
    assert len(found.problems) == 1 and "footnote 3" in found.problems[0]


@pytest.mark.parametrize(("stated", "holds"), [
    ("moved by the snow", True),  # four words in a row
    ("moved by the snow of", False),  # five
    ("MOVED by the\n   snow, of", False),  # case, blanks and marks do not count
    ("moved by the sn-\now of", False),  # a word broken at the end of a line
    (WORDS, False),
])
def test_the_bound_is_five_words_in_a_row(toy_grid, stated, holds):
    documents = {**DOCUMENTS, "guide": ["A visit. ", f"A page.\n{stated}\nin the guide"]}
    found = against(toy_grid, [FIRST, SECOND, NOTE], [FIRST, SECOND], [whole()], documents)
    assert (found.problems == []) == holds
    if not holds:
        assert len(found.problems) == 1 and "guide" in found.problems[0]
        assert "snow" not in found.problems[0]  # a reason never says the words


@pytest.mark.parametrize(("stated", "holds"), [("All values shown", False), ("All values", True)])
def test_a_text_of_fewer_words_is_searched_whole(toy_grid, stated, holds):
    note = "Note: All values shown."
    found = against(toy_grid, [FIRST, note], [FIRST], [whole("footnote 2", note)],
                    {"sap": [f"{stated} here."]})
    assert (found.problems == []) == holds


THEIRS = f"{FIRST} {SENTENCE}"


def test_one_sentence_of_a_note(toy_grid):
    found = against(toy_grid, [THEIRS], [FIRST], [sentence(THEIRS, FIRST, 2)])
    assert found.problems == [] and found.texts_classified == {"footnote 1": "rule_choice"}


@pytest.mark.parametrize(("theirs", "ours", "number", "said"), [
    (THEIRS, FIRST, 3, "has no sentence 3"),
    (FIRST, SECOND, 1, "has no sentence besides"),
    (THEIRS, FIRST, 1, "without the sentence is not ours"),
    (THEIRS.replace("once", "twice"), FIRST, 2, "without the sentence is not ours"),
])
def test_the_rest_of_the_note_is_ours(toy_grid, theirs, ours, number, said):
    found = against(toy_grid, [theirs], [ours], [sentence(theirs, ours, number)])
    assert len(found.problems) == 1 and said in found.problems[0], found.problems


@pytest.mark.parametrize(("arguments", "said"), [
    ({"documents": None}, "which the check was not given"),
    ({"documents": csr.CsrError("sap cannot be read")}, "sap cannot be read"),
    ({"documents": {}}, "no document"),
    ({"documents": {**DOCUMENTS, "guide": ["  \n"]}}, "guide gives no words"),
    ({"documents": {**DOCUMENTS, "guide": []}}, "guide gives no words"),
    ({"records": ()}, f"no decision record {DECISION}"),
    ({"texts": [whole(**{"class": "reference_error"})]}, "proves a rule_choice"),
    ({"texts": [whole(decision="pop.safety.rule")], "records": ("pop.safety.rule",)},
     "cites a custom decision"),
    ({"texts": [whole(csr_sha256="0" * 64)]}, "another text of the CSR"),
])
def test_a_proof_that_does_not_hold_is_a_problem(toy_grid, arguments, said):
    given = {"texts": [whole()], **arguments}
    found = against(toy_grid, [FIRST, SECOND, NOTE], [FIRST, SECOND], **given)
    assert len(found.problems) == 1 and said in found.problems[0], found.problems
    assert found.texts_classified == {}


def test_a_note_the_table_lacks(toy_grid):
    found = against(toy_grid, [FIRST, SECOND], [FIRST, SECOND], [whole()])
    assert len(found.problems) == 1 and "the CSR has no footnote 3" in found.problems[0]


def test_a_note_gold_prints_is_not_absent(toy_grid):
    """Gold prints a note without a source, and the entry says the CSR's is in no document:
    the proof is no way to accept words of gold."""
    found = against(toy_grid, [FIRST, NOTE], [FIRST, NOTE], [whole("footnote 2")])
    assert any("gold prints it" in problem for problem in found.problems)
    assert found.texts_classified == {}


@pytest.mark.parametrize(("entry", "said"), [
    ({key: value for key, value in sentence(THEIRS, FIRST, 2).items() if key != "ours_sha256"},
     "ours_sha256"),
    (dict(whole(), ours_sha256="0" * 64), "ours_sha256"),
    (whole("title 1"), "a footnote"),
    (dict(sentence(THEIRS, FIRST, 2), proof={"kind": "in_no_document", "sentence": 0}),
     "sentence"),
    (dict(sentence(THEIRS, FIRST, 2), proof={"kind": "in_no_document", "sentence": True}),
     "sentence"),
    (dict(sentence(THEIRS, FIRST, 2), proof={"kind": "in_no_document", "words": "x"}),
     "sentence"),
])
def test_the_loader_refuses_another_form(tmp_path, entry, said):
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"texts": {"Out1": [entry]}}), encoding="ascii")
    with pytest.raises(csr.CsrError, match=said):
        csr.load_text_exceptions(path)
    held = [whole(), sentence(THEIRS, FIRST, 2)]
    path.write_text(yaml.safe_dump({"texts": {"Out1": held}}), encoding="ascii")
    assert csr.load_text_exceptions(path) == {"Out1": held}


def test_the_documents_of_a_kit_are_read_whole(tmp_path, monkeypatch):
    """A PDF in poppler's three orders, an XML by its texts and its attributes' values."""
    (tmp_path / "a.pdf").write_bytes(b"%PDF")
    (tmp_path / "b.xml").write_text('<a t="first value"><b>one <i>two</i> three</b></a>',
                                    encoding="ascii")
    asked = []

    def pdftotext(path, order):
        asked.append(order)
        return f"text {order}"

    monkeypatch.setattr(nodocument, "pdf_text", pdftotext)
    kit = SimpleNamespace(documents=[SimpleNamespace(id="sap", file="a.pdf"),
                                     SimpleNamespace(id="define", file="b.xml")])
    read = nodocument.whole_documents(kit, tmp_path)
    found = read()
    assert read() is found and asked == ["-layout", "", "-raw"] and len(found["sap"]) == 3
    assert "first value" in found["define"][0]
    assert " ".join(found["define"][1].split()) == "one two three"
    kit.documents.append(SimpleNamespace(id="deck", file="c.docx"))
    with pytest.raises(csr.CsrError, match="deck"):
        nodocument.whole_documents(kit, tmp_path)()
    kit.documents[-1] = SimpleNamespace(id="gone", file="gone.xml")
    with pytest.raises(csr.CsrError, match="gone"):
        nodocument.whole_documents(kit, tmp_path)()


def test_the_kit_check_gives_the_comparison_its_documents(tmp_path, monkeypatch):
    """`csr_comparison`, the check of a grid with its CSR table, hands over a reader of the
    kit's own documents (the wiring)."""
    given = {}
    monkeypatch.setattr(build.references, "read", lambda path, reference: {})
    monkeypatch.setattr(build, "write_json", lambda path, data: None)
    monkeypatch.setattr(build, "csr_reference_dir", lambda root, kit_id: tmp_path)
    monkeypatch.setattr(build.references, "cell_signoffs", lambda root, kit: {})
    monkeypatch.setattr(build.references, "problems", lambda kit, display, table: [])
    monkeypatch.setattr(build, "csr_against", lambda *_, **more: given.update(more)
                        or SimpleNamespace(problems=[]))
    (tmp_path / "b.xml").write_text("<a>one text</a>", encoding="ascii")
    kit = SimpleNamespace(id="K", decisions=[], design=None,
                          documents=[SimpleNamespace(id="define", file="b.xml")])
    display = SimpleNamespace(reference=SimpleNamespace(file="csr.pdf", page=1, table="T1"))
    build.csr_comparison(tmp_path, kit, tmp_path, display, None, None, {}, None, [])
    assert list(given["documents"]()) == ["define"]
