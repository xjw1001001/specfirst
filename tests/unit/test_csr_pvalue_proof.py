"""real-4, S3 (asked by real-4a and real-4b, 2026-12-14): a cell the CSR shows by
display.pvalue's keys, which gold does not use, is proved by other_build with the key
`pvalue`: the parts it names are shown by display.pvalue with the keys given (`below`,
`above`, `flag`, `trailing_zeros`, `rounding_steps`), the other parts by `display`. And
statement 7 of display.pvalue: a number below one unit of the pattern's last decimal is
rounded once, also under rounding_steps twice (E25; found by real-4b on 14-5.01)."""

import pytest

from specfirst.machine import csr, grid, methods

CELL = "cell:Out1/r2/c4"
P = (grid.Shown("p", "ard:A_P/M_p/G_2", "X.XXX", "A_P"),)
PCT = (grid.Shown("n", "ard:A_N/M_n/G_2", "X", "A_N"),
       grid.Shown("pct", "ard:A_N/M_pct/G_2", "XX", "A_N"))
OURS = {"ard:A_P/M_p/G_2": 0.00003, "ard:A_N/M_n/G_2": 1, "ard:A_N/M_pct/G_2": 0.39}


def judged(proof: dict, ours: str, theirs: str, shown=P, template: str = "{p}",
           values: dict | None = None) -> csr.Comparison:
    entry = {"cell": CELL, "csr": theirs, "class": "rule_choice", "decision": "custom:d",
             "proof": proof}
    found = csr.Comparison("Out1", "9-1.02", differing={CELL: (ours, theirs)})
    csr.judge(found, [entry], {CELL: (template, shown)}, values or OURS, {"custom:d"})
    return found


def test_a_bound_of_four_decimals_is_proved_by_display_pvalue():
    """14-1.02: gold "<0.001" (the house's bound under the SAP's "0.xxx"), the CSR "<.0001"."""
    proof = {"kind": "other_build", "patterns": {"p": "X.XXXX"}, "pvalue": {"p": {
        "below": "<.0001"}}}
    found = judged(proof, "<0.001", "<.0001")
    assert found.problems == [] and found.classified == {CELL: "rule_choice"}
    # The other pattern is that of the part shown by display.pvalue: 0.00012 is "0.0001".
    found = judged(proof, "<0.001", "0.0001", values={"ard:A_P/M_p/G_2": 0.00012})
    assert found.problems == [] and found.classified == {CELL: "rule_choice"}


def test_the_ae_p_values_are_proved_with_every_key():
    """14-5.01: gold "0.123" (rounded once, zeros kept), the CSR "0.123*", ">0.99" and
    "0.25" (rounded twice, zeros dropped, a flag below 0.15)."""
    keys = {"above": ">0.99", "flag": {"below": 0.15, "text": "*"},
            "trailing_zeros": "dropped", "rounding_steps": "twice"}
    proof = {"kind": "other_build", "pvalue": {"p": keys}}
    for value, ours, theirs in ((0.12341, "0.123", "0.123*"), (0.995, "0.995", ">0.99"),
                                (0.24996, "0.250", "0.25"), (0.00048074, "0.000", "0.000*")):
        found = judged(proof, ours, theirs, values={"ard:A_P/M_p/G_2": value})
        assert found.problems == [] and found.classified == {CELL: "rule_choice"}, value


def test_a_percent_under_one_is_proved_by_a_bound_of_its_part_alone():
    """14-2.01: gold "1 (0%)", the CSR "1 ( <1%)"; the count stays display.pattern."""
    proof = {"kind": "other_build", "pvalue": {"pct": {"below": "<1"}}}
    found = judged(proof, "1 (0%)", "1 ( <1%)", shown=PCT, template="{n} ({pct}%)")
    assert found.problems == [] and found.classified == {CELL: "rule_choice"}


@pytest.mark.parametrize(("proof", "message"), [
    ({"kind": "other_build", "pvalue": {"q": {"below": "<.0001"}}},
     "'pvalue' must give parts of the cell (p) the keys of display.pvalue"),
    ({"kind": "other_build", "pvalue": {"p": {"bellow": "<.0001"}}},
     "'pvalue' must give parts of the cell (p) the keys of display.pvalue"),
    ({"kind": "other_build", "pvalue": {"p": "<.0001"}},
     "'pvalue' must give parts of the cell (p) the keys of display.pvalue"),
    ({"kind": "other_build", "pvalue": []},
     "'pvalue' must give parts of the cell (p) the keys of display.pvalue"),
    ({"kind": "other_build", "pvalue": {"p": {"below": 0.0001}}}, "p: 'below' is a text"),
    ({"kind": "other_build", "pvalue": {"p": {"above": ">x"}}}, "p: above: the text '>x'"),
    ({"kind": "other_build", "pvalue": {"p": {"above": 0.99}}}, "p: 'above' is a text"),
    ({"kind": "other_build", "pvalue": {"p": {"flag": [0.15, "*"]}}},
     "p: 'flag' gives the number it is 'below' and its 'text'"),
    ({"kind": "other_build", "pvalue": {"p": {"flag": {"below": 0.15, "text": "*", "at": 1}}}},
     "p: 'flag' gives the number it is 'below' and its 'text'"),
    ({"kind": "other_build", "pvalue": {"p": {"trailing_zeros": "cut"}}},
     "p: 'trailing_zeros' must be one of kept, dropped"),
    ({"kind": "other_build", "pvalue": {"p": {"rounding_steps": "thrice"}}},
     "p: 'rounding_steps' must be one of once, twice"),
    ({"kind": "other_build", "pvalue": {"p": {"below": "<0.001"}}},
     "with the other build the cell is '<0.001'"),
    # a below whose number is not the smallest the part's pattern shows (the final review,
    # C1)
    ({"kind": "other_build", "patterns": {"p": "X.XXXX"}, "pvalue": {"p": {"below": "<.001"}}},
     "pvalue, p: a 'below' is '<' before the smallest number its pattern shows (0.0001)"),
])
def test_an_other_build_by_display_pvalue_that_proves_nothing(proof, message):
    found = judged(proof, "<0.001", "<.0001")
    assert any(message in problem for problem in found.problems), found.problems


def test_display_pvalue_by_the_proof_changes_something():
    proof = {"kind": "other_build", "pvalue": {"p": {"below": "<0.001"}}}
    found = judged(proof, "<0.001", "<0.001 ")
    assert any("the other build changes nothing" in problem for problem in found.problems)


def test_the_pilots_forms_of_display_pvalue_hold():
    """The final review of real-4, C1: the forms the pilot's proofs use hold under the
    narrower rule: a bound of the pattern's smallest number, its zero written or not, a
    percent's bound with the pattern's own text after its mask ("XX%"), an above and a flag
    "*" (the other cases above)."""
    proof = {"kind": "other_build", "pvalue": {"pct": {"below": "<1%"}}}
    shown = (PCT[0], grid.Shown("pct", "ard:A_N/M_pct/G_2", "XX%", "A_N"))
    found = judged(proof, "1 (0%)", "1 (<1%)", shown=shown, template="{n} ({pct})")
    assert found.problems == [] and found.classified == {CELL: "rule_choice"}
    proof = {"kind": "other_build", "pvalue": {"p": {"below": "<0.001"}}}
    found = judged(proof, "0.000", "<0.001")
    assert found.problems == [] and found.classified == {CELL: "rule_choice"}


# The final review of real-4, C1 (ADR-032, amendment of 2026-12-20): the texts a proof's
# keys add are held to what display.pvalue means by them, under the part's pattern. Each
# case shows the CSR's own text by the key, so it would hold without the rule (the review's
# runs P1 to P4 among them).
@pytest.mark.parametrize(("keys", "patterns", "value", "theirs", "message"), [
    # an above without its relation: any CSR text above a number (P1)
    ({"above": "0.123"}, None, 0.95, "0.123",
     "pvalue, p: an 'above' is '>' before its one number"),
    # a below without its relation, under a mask of no decimals, so any p-value is under it
    # (P2)
    ({"below": "0.5"}, {"p": "X"}, 0.95, "0.5",
     "pvalue, p: a 'below' is '<' before the smallest number its pattern shows (1)"),
    # a below of another number than the pattern's smallest
    ({"below": "<0.01"}, {"p": "X.XXXX"}, 0.00003, "<0.01",
     "pvalue, p: a 'below' is '<' before the smallest number its pattern shows (0.0001)"),
    # a text of its own around the bound, with another number beside it
    ({"below": "<0.001 (n.s.)"}, None, 0.00003, "<0.001 (n.s.)",
     "pvalue, p: a 'below' is '<' before the smallest number its pattern shows (0.001)"),
    ({"above": ">0.99 n.s."}, None, 0.995, ">0.99 n.s.",
     "pvalue, p: an 'above' is '>' before its one number"),
    # a mean shown by an above of its own number (P3)
    ({"above": "11.9"}, {"p": "XX.X"}, 12.3, "11.9",
     "pvalue, p: an 'above' is '>' before its one number"),
    # a flag's text with a digit: a second number added to the cell (P4)
    ({"flag": {"below": 0.5, "text": " (0.2)"}}, None, 0.123, "0.123 (0.2)",
     "pvalue, p: a flag's text holds no digit"),
])
def test_a_text_of_display_pvalue_that_is_not_its_meaning_fails(keys, patterns, value, theirs,
                                                                message):
    proof = {"kind": "other_build", "pvalue": {"p": keys}}
    if patterns:
        proof["patterns"] = patterns
    found = judged(proof, "0.950", theirs, values={"ard:A_P/M_p/G_2": value})
    assert any(message in problem for problem in found.problems), found.problems
    assert found.classified == {}


@pytest.mark.parametrize(("value", "steps", "text"), [
    (0.00048074, "twice", "0.000"),  # below 0.001: once (statement 7)
    (0.00048074, "once", "0.000"),
    (0.00149996, "twice", "0.002"),  # from 0.001 on: twice, 0.0015 then 0.002
    (0.00149996, "once", "0.001"),
    (0.0009996, "twice", "0.001"),  # below 0.001, once to three decimals
])
def test_a_number_below_the_smallest_shown_is_rounded_once(value, steps, text):
    assert methods.pvalue_text(value, "X.XXX", rounding_steps=steps) == text
