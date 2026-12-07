"""Issue #43 (ADR-032): the catalogue of accepted text differences and its verdicts.

Every text here is invented. Each rule is held both ways (R5): the difference
it accepts, and the planted difference it must never accept (another arm,
dose, N, analysis set, method or number).
"""

from __future__ import annotations

import copy
from pathlib import Path

import pytest
import yaml

from specfirst.machine import accepted
from specfirst.machine.accepted import ACCEPTED, DIFFERS, IDENTICAL, Arm, Verdict

ROOT = Path(__file__).resolve().parents[2]
ARMS = (Arm("PBO", "Placebo"), Arm("DRX10", "Drug X 10 mg"), Arm("DRX20", "Drug X 20 mg"))


@pytest.fixture(scope="module")
def catalogue() -> accepted.Catalogue:
    return accepted.load(ROOT)


def test_the_catalogue_of_version_1_lists_the_rules_of_the_code(catalogue):
    assert catalogue.label == "accepted@1"
    assert [entry.id for entry in catalogue.entries] == list(accepted.RULES)
    assert {kind for entry in catalogue.entries for kind in entry.kinds} == set(accepted.KINDS)
    assert all(entry.sources and entry.statement for entry in catalogue.entries)


# ---- the invented example of the issue --------------------------------------------------


@pytest.mark.parametrize(("delivered", "built", "arms", "expected"), [
    ("Drug X 10 mg (N=50)", "DRX10 (N=50)", ARMS, Verdict(ACCEPTED, ("arm_code_vs_name",))),
    ("Drug X 10mg N = 50", "Drug X 10 mg (N=50)", ARMS, Verdict(ACCEPTED, ("same_dose_and_n",))),
    ("Drug X 20 mg (N=50)", "Drug X 10 mg (N=50)", (), Verdict(DIFFERS, reason="dose")),
    ("Drug X 20 mg (N=50)", "Drug X 10 mg (N=50)", ARMS, Verdict(DIFFERS, reason="arm")),
    ("Drug X 10 mg (N=49)", "Drug X 10 mg (N=50)", ARMS, Verdict(DIFFERS, reason="n")),
])
def test_the_column_labels_of_the_issue(catalogue, delivered, built, arms, expected):
    assert accepted.verdict(catalogue, "column", delivered, built, arms) == expected
    # A verdict does not depend on which side is the delivered one.
    assert accepted.verdict(catalogue, "column", built, delivered, arms) == expected


def test_the_footnote_of_the_issue_names_another_analysis_set(catalogue):
    found = accepted.verdict(catalogue, "footnote", "[1] Safety population.",
                             "[1] Full analysis set.")
    assert found == Verdict(DIFFERS, reason="analysis_set")


# ---- column labels: the header rule -----------------------------------------------------


@pytest.mark.parametrize(("delivered", "built", "expected"), [
    ("Placebo  (N=86)", "Placebo (N=86)", Verdict(IDENTICAL)),
    # a code and another way to write N: two entries, in the catalogue's order
    ("Drug X 10 mg (N=50)", "DRX10 N = 50",
     Verdict(ACCEPTED, ("arm_code_vs_name", "same_dose_and_n"))),
    ("Drug X 10.0 MG (N=050)", "Drug X 10 mg (N=50)", Verdict(ACCEPTED, ("same_dose_and_n",))),
    # another arm, by code or by name
    ("Placebo (N=50)", "DRX10 (N=50)", Verdict(DIFFERS, reason="arm")),
    ("Drug X 10 mg (N=50)", "DRX20 (N=50)", Verdict(DIFFERS, reason="arm")),
    # an N or a dose that one side does not state
    ("Placebo (N=50)", "Placebo", Verdict(DIFFERS, reason="n")),
    ("Drug Y 5 mg (N=50)", "Drug Y (N=50)", Verdict(DIFFERS, reason="dose")),
    ("Drug Y 5 mg (N=50)", "Drug Y 5 mcg (N=50)", Verdict(DIFFERS, reason="dose")),
    # the same facts and other words: no entry decides it
    ("Total (N=50)", "All subjects (N=50)", Verdict(DIFFERS, reason="text")),
    # a code inside a longer word is no code
    ("PBOX (N=50)", "Placebo X (N=50)", Verdict(DIFFERS, reason="arm")),
])
def test_column_labels(catalogue, delivered, built, expected):
    assert accepted.verdict(catalogue, "column", delivered, built, ARMS) == expected


def test_without_an_arm_map_a_code_is_only_a_text(catalogue):
    found = accepted.verdict(catalogue, "column", "Placebo (N=50)", "PBO (N=50)")
    assert found == Verdict(DIFFERS, reason="text")


# ---- titles -----------------------------------------------------------------------------


@pytest.mark.parametrize(("delivered", "built", "expected"), [
    ("Summary of Demographics - Safety", "SUMMARY OF DEMOGRAPHICS: SAFETY",
     Verdict(ACCEPTED, ("case_and_punctuation",))),
    ("Score (11) - Change to Week 24", "Score 11, change to week 24",
     Verdict(ACCEPTED, ("case_and_punctuation",))),
    # a number is compared as it is written
    ("Table 14-3.01", "Table 14.3.01", Verdict(DIFFERS, reason="number")),
    ("Change to Week 24", "Change to Week 8", Verdict(DIFFERS, reason="number")),
    ("Dose 1.5 mg", "Dose 15 mg", Verdict(DIFFERS, reason="number")),
    # a mark that carries a value is kept, and so is a sign
    ("Events in >5% of subjects", "Events in <5% of subjects", Verdict(DIFFERS, reason="text")),
    ("CIBIC+ by week", "CIBIC by week", Verdict(DIFFERS, reason="text")),
    ("Change of -5 points", "Change of 5 points", Verdict(DIFFERS, reason="text")),
    ("Summary of Demographics", "Summary of Demography", Verdict(DIFFERS, reason="text")),
])
def test_titles(catalogue, delivered, built, expected):
    assert accepted.verdict(catalogue, "title", delivered, built) == expected


def test_a_dash_of_a_pdf_is_punctuation(catalogue):
    dash = chr(0x2013)
    found = accepted.verdict(catalogue, "title", f"Score {dash} Change", "Score - Change")
    assert found == Verdict(ACCEPTED, ("case_and_punctuation",))


# ---- population lines -------------------------------------------------------------------


@pytest.mark.parametrize(("delivered", "built", "expected"), [
    ("Efficacy", "Efficacy population", Verdict(ACCEPTED, ("same_analysis_set",))),
    ("Full Analysis Set", "FAS", Verdict(ACCEPTED, ("same_analysis_set",))),
    ("Intent-to-Treat", "ITT population", Verdict(ACCEPTED, ("same_analysis_set",))),
    ("Safety", "Efficacy population", Verdict(DIFFERS, reason="analysis_set")),
    ("Safety", "Full analysis set", Verdict(DIFFERS, reason="analysis_set")),
    # a qualifier makes another set; so does a set the vocabulary does not have
    ("Intent-to-Treat", "Modified Intent-to-Treat", Verdict(DIFFERS, reason="analysis_set")),
    ("Safety", "Pharmacokinetic population", Verdict(DIFFERS, reason="analysis_set")),
    ("Screened subjects", "All screened", Verdict(DIFFERS, reason="text")),
    # a line that holds more than the name of a set names none
    ("Safety (N=254)", "Safety population", Verdict(DIFFERS, reason="analysis_set")),
    ("Safety", "Safety 2", Verdict(DIFFERS, reason="analysis_set")),
])
def test_population_lines(catalogue, delivered, built, expected):
    assert accepted.verdict(catalogue, "population", delivered, built) == expected


# ---- footnotes --------------------------------------------------------------------------

FOOTNOTE = ("[1] Based on an analysis of covariance (ANCOVA) with treatment as a factor, in "
            "the safety population, 95% interval.")


@pytest.mark.parametrize(("built", "expected"), [
    (FOOTNOTE.replace("  ", " "), Verdict(IDENTICAL)),
    ("[1] ANCOVA of the change, safety set: treatment as a factor; 95% confidence interval.",
     Verdict(ACCEPTED, ("footnote_reworded",))),
    # the planted differences: another set, method, number, marker
    ("[1] ANCOVA of the change, full analysis set: treatment as a factor; 95% interval.",
     Verdict(DIFFERS, reason="analysis_set")),
    ("[1] ANCOVA of the change, modified safety set: treatment as a factor; 95% interval.",
     Verdict(DIFFERS, reason="analysis_set")),
    ("[1] ANOVA of the change, safety set: treatment as a factor; 95% interval.",
     Verdict(DIFFERS, reason="method")),
    ("[1] ANCOVA and LS means of the change, safety set; 95% interval.",
     Verdict(DIFFERS, reason="method")),
    ("[1] ANCOVA of the change, safety set: treatment as a factor; 90% interval.",
     Verdict(DIFFERS, reason="number")),
    ("[1] ANCOVA of the change at week 24, safety set; 95% interval.",
     Verdict(DIFFERS, reason="number")),
    ("[2] ANCOVA of the change, safety set: treatment as a factor; 95% interval.",
     Verdict(DIFFERS, reason="marker")),
    ("Note: ANCOVA of the change, safety set: treatment as a factor; 95% interval.",
     Verdict(DIFFERS, reason="marker")),
])
def test_footnotes(catalogue, built, expected):
    assert accepted.verdict(catalogue, "footnote", FOOTNOTE, built) == expected


def test_a_footnote_without_a_fact_is_never_accepted_as_reworded(catalogue):
    found = accepted.verdict(catalogue, "footnote", "[1] A subject is counted once.",
                             "[1] Percentages are based on the column header.")
    assert found == Verdict(DIFFERS, reason="text")


def test_the_facts_of_a_footnote(catalogue):
    text = ("[2] CMH test (Pearson Chi-Square), controlling for site group; p < 0.050; "
            "weeks 8-16; change (-2.5) in SITEGR1.")
    found = accepted.facts(catalogue, "footnote", text)
    assert found["marker"] == "[2]"
    assert found["method"] == {"cmh", "chi_square"}
    # the marker is no number, a number inside a name is none, a range has no sign
    assert found["number"] == {"0.05", "8", "16", "-2.5"}
    assert found["analysis_set"] == set()
    long = accepted.facts(catalogue, "footnote", "Cochran-Mantel-Haenszel test of row mean "
                          "scores; Fisher's exact test; least-squares means; Kenward-Roger")
    assert long["method"] == {"cmh", "cmh_row_mean_scores", "fisher_exact", "ls_means",
                              "kenward_roger"}


def test_counts_by_entry(catalogue):
    verdicts = [Verdict(IDENTICAL), Verdict(ACCEPTED, ("arm_code_vs_name", "same_dose_and_n")),
                Verdict(ACCEPTED, ("same_dose_and_n",)), Verdict(DIFFERS, reason="n")]
    assert accepted.counts(verdicts) == {"arm_code_vs_name": 1, "same_dose_and_n": 2}


def test_a_kind_the_catalogue_does_not_have_is_refused(catalogue):
    with pytest.raises(accepted.AcceptedError, match="no kind of part"):
        accepted.verdict(catalogue, "row", "a", "b")


# ---- the catalogue is closed both ways --------------------------------------------------


def raw() -> dict:
    with open(accepted.folder(ROOT, accepted.DEFAULT) / accepted.FILE, encoding="ascii") as handle:
        return yaml.safe_load(handle)


def test_an_entry_without_a_rule_and_a_rule_without_an_entry_are_refused():
    extra = copy.deepcopy(raw())
    extra["entries"].append({"id": "anything_goes", "kinds": ["title"], "statement": "x",
                             "sources": ["y"]})
    with pytest.raises(accepted.AcceptedError, match="anything_goes has no rule"):
        accepted.parse(extra, "accepted@1")
    fewer = copy.deepcopy(raw())
    fewer["entries"] = [entry for entry in fewer["entries"] if entry["id"] != "same_dose_and_n"]
    with pytest.raises(accepted.AcceptedError, match="a rule for same_dose_and_n"):
        accepted.parse(fewer, "accepted@1")


@pytest.mark.parametrize(("change", "message"), [
    (lambda data: data.update(accepted=2), "says version 2, not accepted@1"),
    (lambda data: data.update(note="x"), "unknown key note"),
    (lambda data: data["entries"][0].update(kinds=["cell"]), "a kind is one of"),
    (lambda data: data["methods"]["anova"]["wordings"].append("ANCOVA"),
     "names the method ancova and anova"),
    (lambda data: data["analysis_sets"]["terms"]["efficacy"]["names"].append("Safety"),
     "names the analysis set safety and efficacy"),
])
def test_a_catalogue_of_another_shape_is_refused(change, message):
    data = copy.deepcopy(raw())
    change(data)
    with pytest.raises(accepted.AcceptedError, match=message):
        accepted.parse(data, "accepted@1")


def test_a_label_that_names_no_version_is_refused():
    with pytest.raises(accepted.AcceptedError, match="not a label"):
        accepted.load(ROOT, "catalog@1")
    with pytest.raises(accepted.AcceptedError, match="accepted@9"):
        accepted.load(ROOT, "accepted@9")
