"""real-4, S6 (asked by real-4b for 14-5.01 and 14-5.02; ruled by the base session on
2026-12-14; ADR-032, amendment of 2026-12-14 (real-4): a footnote that states the CSR's
flag): the CSR's footnote is ours and one sentence more, which states the flag the CSR's
p-values carry and gold's do not.

The texts proof `display_flag` (class rule_choice) holds when the CSR's footnote without
its last sentence is ours under the catalogue; that sentence holds no fact but one number,
with a relation of "below" before it, and names the flag's text (or, for one character, its
name in the Unicode standard: "asterisk" for "*"); and a cell entry of the output, of the
same decision, whose proof holds, shows a part by display.pvalue with that flag. The
footnotes are invented (rule 4). Every check is planted (R5).
"""

from __future__ import annotations

import pytest
import yaml

from specfirst.machine import accepted, csr

OURS = "[4] Each p-value is from a two-sided test."
FLAG = " An asterisk is appended to p-values that are less than 0.15."
DECISION = "custom:pvalue-display"
CELL = "cell:Out1/r3/c3"
CELL_ENTRY = {"cell": CELL, "csr": "0.123*", "class": "rule_choice", "decision": DECISION,
              "proof": {"kind": "other_build",
                        "pvalue": {"p": {"flag": {"below": 0.15, "text": "*"}}}}}
ENTRY = {"part": "footnote 4", "class": "rule_choice", "decision": DECISION,
         "proof": {"kind": "display_flag"}}


def judged(theirs=OURS + FLAG, ours=OURS, entry=ENTRY, cells=(CELL_ENTRY,),
           classified=(CELL,), kind="footnote", records=(DECISION,)) -> csr.Comparison:
    """`judge_texts` on one footnote, after `judge` held the cells in `classified`."""
    part = entry["part"] if kind == "footnote" else "title 1"
    found = csr.Comparison("Out1", "9-1.01", classified={cell: "rule_choice"
                                                          for cell in classified})
    found.texts.append(csr.Text(part, kind, ours, theirs, accepted.verdict(
        accepted.load(), kind, theirs, ours)))
    entry = dict(entry, part=part, csr_sha256=csr.text_sha256(theirs),
                 ours_sha256=csr.text_sha256(ours))
    csr.judge_texts(found, [entry], {}, list(cells), set(records))
    return found


@pytest.mark.parametrize("flag", [
    FLAG,
    # the flag's text, and a relation word after which it stands
    " P-values below 0.15 are flagged with *.",
    # a sign of the relation
    " * marks a p-value < 0.15.",
])
def test_a_footnote_that_is_ours_and_a_sentence_on_the_csrs_flag(flag):
    assert accepted.verdict(accepted.load(), "footnote", OURS + flag, OURS).reason == "number"
    found = judged(theirs=OURS + flag)
    assert found.problems == [] and found.texts_classified == {"footnote 4": "rule_choice"}
    assert "footnote 4: differs (number) (rule_choice)" in "\n".join(found.lines())


OTHER_DECISION = dict(CELL_ENTRY, decision="custom:other")
DAGGER_ENTRY = dict(CELL_ENTRY, proof={"kind": "other_build", "pvalue": {
    "p": {"flag": {"below": 0.15, "text": chr(0x2020)}}}})


def test_a_flag_named_by_its_name_in_the_unicode_standard():
    found = judged(theirs=OURS + FLAG.replace("An asterisk", "A dagger"),
                   cells=(DAGGER_ENTRY,))
    assert found.problems == [] and found.texts_classified == {"footnote 4": "rule_choice"}


@pytest.mark.parametrize(("arguments", "message"), [
    # the number is not the flag's
    ({"theirs": OURS + FLAG.replace("0.15", "0.10")}, "no flag of a cell entry"),
    # a sentence without the flag's text, or naming another mark
    ({"theirs": OURS + " P-values that are less than 0.15 are marked."},
     "names no flag's text"),
    ({"theirs": OURS + FLAG.replace("An asterisk", "A dagger")}, "names no flag's text"),
    # a name that is part of the name of another mark: the dagger is not the double dagger
    ({"theirs": OURS + FLAG.replace("An asterisk", "A double dagger"),
      "cells": (DAGGER_ENTRY,)}, "names no flag's text"),
    # a second number
    ({"theirs": OURS + FLAG.replace("0.15.", "0.15 or 0.05.")},
     "holds one number, not 2"),
    # the flag above its number
    ({"theirs": OURS + FLAG.replace("less", "greater")}, "no relation of below"),
    # a fact besides the number
    ({"theirs": OURS + FLAG.replace("p-values", "p-values of the safety population")},
     "holds a fact besides its number (analysis_set)"),
    # the sentence is not the last
    ({"ours": OURS + " Values are rounded.", "theirs": OURS + FLAG + " Values are rounded."},
     "the CSR's footnote without its last sentence is not ours"),
    ({"theirs": OURS.replace("two", "one")}, "the CSR's footnote has no sentence after "
                                             "ours"),
    # the cell entry
    ({"cells": (OTHER_DECISION,)}, "no cell entry of the output cites custom:pvalue-display"),
    ({"cells": ()}, "no cell entry of the output cites custom:pvalue-display"),
    ({"classified": ()}, "no cell entry of the output cites custom:pvalue-display"),
    # a flag in a proof of another kind (the loader refuses it there)
    ({"cells": (dict(CELL_ENTRY, proof=dict(CELL_ENTRY["proof"], kind="other_pattern")),)},
     "no cell entry of the output cites custom:pvalue-display"),
    ({"entry": dict(ENTRY, **{"class": "reference_error"})}, "display_flag proves a "
                                                              "rule_choice"),
    ({"kind": "title"}, "display_flag is the proof for a footnote"),
    ({"entry": dict(ENTRY, decision="custom:none"), "records": ()},
     "no decision record custom:none"),
])
def test_a_display_flag_proof_that_does_not_hold_is_a_problem(arguments, message):
    found = judged(**arguments)
    assert len(found.problems) == 1 and message in found.problems[0], found.problems
    assert found.texts_classified == {}


def test_a_display_flag_entry_of_the_texts_section(tmp_path):
    entry = dict(ENTRY, csr_sha256=csr.text_sha256(OURS + FLAG), ours_sha256=csr.text_sha256(
        OURS))
    path = tmp_path / "exceptions.yaml"
    path.write_text(yaml.safe_dump({"texts": {"Out1": [entry]}}), encoding="ascii")
    assert csr.load_text_exceptions(path) == {"Out1": [entry]}
    path.write_text(yaml.safe_dump({"texts": {"Out1": [dict(entry, proof={
        "kind": "display_flag", "below": 0.15})]}}), encoding="ascii")
    with pytest.raises(csr.CsrError, match="'proof' is a 'kind' out of cells_reproduced, "
                                           "quoted, display_flag"):
        csr.load_text_exceptions(path)


def test_a_proof_the_judge_does_not_know_is_a_problem():
    """The loader refuses another kind of proof; the judge does not take one either."""
    found = judged(entry=dict(ENTRY, proof={"kind": "trust_me"}))
    assert len(found.problems) == 1 and "no proof of a text is called trust_me" in \
        found.problems[0]
    assert found.texts_classified == {}
