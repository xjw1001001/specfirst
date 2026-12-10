"""Issue #43 (ADR-032): the catalogue of accepted text differences and its verdicts.

Every text here is invented. Each rule is held both ways (R5): the difference
it accepts, and the planted difference it must never accept (another arm,
dose, N, analysis set, method or number).
"""

from __future__ import annotations

import copy
import dataclasses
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
    # N counts the column's subjects, n another count (review of issue #43, F5)
    ("Placebo (N=86)", "Placebo (n=86)", Verdict(DIFFERS, reason="n")),
    ("Drug Y 5 mg (N=50)", "Drug Y (N=50)", Verdict(DIFFERS, reason="dose")),
    ("Drug Y 5 mg (N=50)", "Drug Y 5 mcg (N=50)", Verdict(DIFFERS, reason="dose")),
    # the same facts and other words: no entry decides it
    ("Total (N=50)", "All subjects (N=50)", Verdict(DIFFERS, reason="text")),
    # a code inside a longer word is no code
    ("PBOX (N=50)", "Placebo X (N=50)", Verdict(DIFFERS, reason="arm")),
    # case and a dose without a digit before its point (review of issue #43, F9)
    ("PLACEBO (N=86)", "Placebo (N=86)", Verdict(ACCEPTED, ("case_and_punctuation",))),
    ("PLACEBO (N=86)", "Placebo (n=86)", Verdict(DIFFERS, reason="n")),
    ("Drug Y .5 mg (N=50)", "Drug Y 0.5 mg (N=50)", Verdict(ACCEPTED, ("same_dose_and_n",))),
    ("Drug Y .5 mg (N=50)", "Drug Y 5 mg (N=50)", Verdict(DIFFERS, reason="dose")),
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
    ("Dose .5 mg", "Dose 5 mg", Verdict(DIFFERS, reason="number")),
    ("Shift at p<.05", "Shift at p<05", Verdict(DIFFERS, reason="number")),
    # a mark that carries a value is kept; a relation and a sign are part of the number
    # (review of issue #43, pass 2, F12)
    ("Events in >5% of subjects", "Events in <5% of subjects",
     Verdict(DIFFERS, reason="number")),
    ("CIBIC+ by week", "CIBIC by week", Verdict(DIFFERS, reason="text")),
    ("Change of -5 points", "Change of 5 points", Verdict(DIFFERS, reason="number")),
    ("Responders (Change <=-4)", "Responders (Change <=4)", Verdict(DIFFERS, reason="number")),
    ("Responders (Change <= -4)", "Responders (change <=-4)",
     Verdict(ACCEPTED, ("case_and_punctuation",))),
    (f"Change of {chr(0x2013)}4", "Change of 4", Verdict(DIFFERS, reason="number")),
    (f"Change of {chr(0x2212)}4", "Change of -4", Verdict(ACCEPTED, ("case_and_punctuation",))),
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
    ("Screened subjects", "All screened", Verdict(DIFFERS, reason="analysis_set")),
    # one set the vocabulary does not have, the same on both lines, is not accepted:
    # the entry asks for a set of the vocabulary
    ("Screened subjects", "Screened population", Verdict(DIFFERS, reason="text")),
    ("Modified safety", "Modified safety population", Verdict(DIFFERS, reason="text")),
    # a name that ends with a set word's first word ("full analysis", "analysis set")
    ("Full analysis set", "Full Analysis population", Verdict(ACCEPTED, ("same_analysis_set",))),
    # a line that holds more than the name of a set names none
    ("Safety (N=254)", "Safety population", Verdict(DIFFERS, reason="analysis_set")),
    ("Safety", "Safety 2", Verdict(DIFFERS, reason="analysis_set")),
    # an abbreviation with a qualifier before it or another set after it (F3)
    ("ITT", "Modified ITT", Verdict(DIFFERS, reason="analysis_set")),
    ("ITT", "ITT Completers", Verdict(DIFFERS, reason="analysis_set")),
    ("ITT population", "ITT", Verdict(ACCEPTED, ("same_analysis_set",))),
    ("All randomized", "All treated", Verdict(DIFFERS, reason="analysis_set")),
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


# The review of issue #43, F2 to F4: what a footnote states, each a fact that never
# differs.
@pytest.mark.parametrize(("delivered", "built", "reason"), [
    # a number as the text writes it: no leading zero, joined to a word, dotted, grouped
    ("[1] Two-sided at .05.", "[1] Two-sided at .01.", "number"),
    ("[1] ANCOVA at Week24.", "[1] ANCOVA at Week26.", "number"),
    ("[1] See Table 14.3.01.", "[1] See Table 14.3.02.", "number"),
    ("[1] ANCOVA; 1,000 resamples.", "[1] ANCOVA; 1,000,000 resamples.", "number"),
    # a qualifier before an abbreviation, another set after it, another name
    ("[1] ANCOVA in the ITT population.", "[1] ANCOVA in the modified ITT population.",
     "analysis_set"),
    ("[1] ANCOVA in the ITT population.", "[1] ANCOVA in the ITT completers population.",
     "analysis_set"),
    ("[1] ANCOVA, all randomized subjects.", "[1] ANCOVA, all treated subjects.",
     "analysis_set"),
    # methods of the widened vocabulary
    ("[1] p-value from a t-test.", "[1] p-value from a Wilcoxon rank sum test.", "method"),
    ("[1] Odds ratio from logistic regression.", "[1] Odds ratio from Cox regression.",
     "method"),
    ("[1] Adjusted by Dunnett.", "[1] Adjusted by Bonferroni.", "method"),
    # a dose level, a dose, a negation
    ("[1] High Dose against placebo.", "[1] Low Dose against placebo.", "arm"),
    ("[1] Drug X 10 mg against placebo.", "[1] Drug X 20 mg against placebo.", "dose"),
    ("[1] Based on ANCOVA.", "[1] Not based on ANCOVA.", "negation"),
    # the "no" of a wording of a method is that method's, not a negation of its own
    ("[1] ANCOVA, adjusted for multiplicity.", "[1] ANCOVA, no adjustment for multiplicity.",
     "method"),
])
def test_what_a_footnote_states_never_differs(catalogue, delivered, built, reason):
    found = accepted.verdict(catalogue, "footnote", delivered, built)
    assert found == Verdict(DIFFERS, reason=reason)


# The review of issue #43, pass 2: forms of a fact the rules did not read (F12 to F14,
# F16), each a pair that must differ.
@pytest.mark.parametrize(("delivered", "built", "reason"), [
    # F12: the sign and the relation of a number, however they are written
    ("[1] Margin =-0.5.", "[1] Margin =0.5.", "number"),
    ("[1] Responders: change <=-4.", "[1] Responders: change <=4.", "number"),
    ("[1] Margin:-0.5.", "[1] Margin:0.5.", "number"),
    ("[1] Change <-2.", "[1] Change <2.", "number"),
    (f"[1] Change of {chr(0x2212)}2.5.", "[1] Change of 2.5.", "number"),
    (f"[1] Change of {chr(0x2013)}2.5.", "[1] Change of 2.5.", "number"),
    ("[1] Change of - 0.5.", "[1] Change of 0.5.", "number"),
    ("[1] Significant at p<0.05.", "[1] Significant at p>0.05.", "number"),
    ("[1] Responders: change <= -4.", "[1] Responders: change >= -4.", "number"),
    # F16: the numbers in their order
    ("[1] Allocated 2:1 to drug and comparator.", "[1] Allocated 1:2 to drug and comparator.",
     "number"),
    # F13: a name of the vocabulary wherever it stands, plural set words, a qualifier
    # after the name, a word joined to an abbreviation
    ("[1] ANCOVA. Analysis population: Efficacy.", "[1] ANCOVA. Analysis population: Safety.",
     "analysis_set"),
    ("[1] ANCOVA. Population: Efficacy.", "[1] ANCOVA.", "analysis_set"),
    ("[1] ANCOVA in the efficacy and per-protocol populations.",
     "[1] ANCOVA in the safety and per-protocol populations.", "analysis_set"),
    ("[1] ANCOVA, efficacy analysis sets.", "[1] ANCOVA, safety analysis sets.",
     "analysis_set"),
    ("[1] ANCOVA, efficacy evaluable population.", "[1] ANCOVA, efficacy population.",
     "analysis_set"),
    ("[1] ANCOVA in the m-ITT population.", "[1] ANCOVA in the ITT population.",
     "analysis_set"),
    ("[1] ANCOVA in the ITT evaluable population.", "[1] ANCOVA in the ITT population.",
     "analysis_set"),
    # F14: a method in the possessive, with either apostrophe
    ("[1] Adjusted by Dunnett's test.", "[1] Adjusted by Tukey's test.", "method"),
    ("[1] Holm's procedure.", "[1] Hochberg's procedure.", "method"),
    ("[1] Scheffe's test.", "[1] Bonferroni's correction.", "method"),
    ("[1] ANCOVA; McNemar's test.", "[1] ANCOVA.", "method"),
    (f"[1] By Dunnett{chr(0x2019)}s test.", "[1] By Tukey's test.", "method"),
    # F16: a marker, a count, two wordings that overlap, dose levels joined by "and"
    ("[a] ANCOVA.", "[b] ANCOVA.", "marker"),
    ("* ANCOVA.", "** ANCOVA.", "marker"),
    ("[1] ANCOVA; N=86.", "[1] ANCOVA; n=86.", "n"),
    ("[1] Clopper-Pearson chi-square.", "[1] Exact; chi-square.", "method"),
    ("[1] The high and low doses against placebo.", "[1] The high dose against placebo.",
     "arm"),
])
def test_what_pass_2_of_the_review_found_differs(catalogue, delivered, built, reason):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        DIFFERS, reason=reason)
    assert accepted.verdict(catalogue, "footnote", built, delivered) == Verdict(
        DIFFERS, reason=reason)


# ... and the same facts written otherwise, which stay accepted.
@pytest.mark.parametrize(("delivered", "built"), [
    ("[1] Two-sided p < .05.", "[1] Two-sided at p<0.050."),
    ("[1] Change of -2.5.", f"[1] A change of {chr(0x2212)}2.5."),
    ("[1] Responders: change <= -4.", f"[1] Responders: a change {chr(0x2264)} -4."),
    ("[1] ANCOVA; analysis population: efficacy.", "[1] ANCOVA in the efficacy population."),
    ("[1] Fisher's exact test.", "[1] Fisher exact test."),
    ("[1] By Dunnett's test.", "[1] By the test of Dunnett."),
    ("[1] The high and low doses against placebo.",
     "[1] High dose and low dose, each against placebo."),
])
def test_the_same_facts_written_otherwise_stay_accepted(catalogue, delivered, built):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        ACCEPTED, ("footnote_reworded",))


NB, THIN, MINUS, PM = chr(0xA0), chr(0x2009), chr(0x2212), chr(0xB1)


# Review of issue #43, pass 3: forms the rules of pass 2 did not read (F18 to F21).
@pytest.mark.parametrize(("delivered", "built", "reason"), [
    # F18: a plus-minus in ASCII, a sign or a relation behind a no-break or thin space
    ("[1] Margin +/-0.5 at Week 24.", "[1] Margin -0.5 at Week 24.", "number"),
    ("[1] Margin +-0.5 at Week 24.", "[1] Margin -0.5 at Week 24.", "number"),
    ("[1] Day 168 +/- 14 visit window.", "[1] Day 168 -14 visit window.", "number"),
    (f"[1] Margin of {MINUS}{NB}0.5 at Week 24.", "[1] Margin of 0.5 at Week 24.", "number"),
    (f"[1] Margin of -{THIN}0.5 at Week 24.", "[1] Margin of 0.5 at Week 24.", "number"),
    (f"[1] p{NB}<{NB}0.05 at Week 24.", "[1] The 0.05 level at Week 24.", "number"),
    # F19: a qualifier anywhere in a footnote
    ("[1] Subjects evaluable for safety at Week 24.", "[1] Safety population at Week 24.",
     "analysis_set"),
    ("[1] The ITT population (modified), Week 24.", "[1] The ITT population, Week 24.",
     "analysis_set"),
    ("[1] Intent-to-treat population, modified, Week 24.",
     "[1] Intent-to-treat population, Week 24.", "analysis_set"),
    # F20: glued and lower-case abbreviations, contractions, "none", diacritics, markers,
    # two wordings of methods
    ("[1] mITT population, Week 24.", "[1] ITT population, Week 24.", "analysis_set"),
    ("[1] itt population, Week 24.", "[1] saf population, Week 24.", "analysis_set"),
    ("[1] ANCOVA isn't adjusted at Week 24.", "[1] ANCOVA adjusted at Week 24.", "negation"),
    (f"[1] ANCOVA isn{chr(0x2019)}t adjusted at Week 24.", "[1] ANCOVA adjusted at Week 24.",
     "negation"),
    ("[1] ANCOVA cannot be adjusted at Week 24.", "[1] ANCOVA can be adjusted at Week 24.",
     "negation"),
    ("[1] ANCOVA; none at Week 24.", "[1] ANCOVA; all at Week 24.", "negation"),
    (f"[1] Scheff{chr(0xE9)} test at Week 24.", "[1] Tukey test at Week 24.", "method"),
    ("(a) ANCOVA at Week 24.", "(b) ANCOVA at Week 24.", "marker"),
    ("a) ANCOVA at Week 24.", "b) ANCOVA at Week 24.", "marker"),
    ("[1] Mantel-Haenszel chi-square test.", "[1] Pearson chi-square test.", "method"),
    ("[1] Welch's t-test.", "[1] Student's t-test.", "method"),
    # F21: the count's letter whatever stands between it and the number
    ("[1] ANCOVA; N: 86.", "[1] ANCOVA; n: 86.", "n"),
    # what the readers do not read is compared as it stands (`marks_of`)
    ("[1] p less than 0.05, ANCOVA.", "[1] p greater than 0.05, ANCOVA.", "mark"),
    ("[1] One-sided ANCOVA, p 0.05.", "[1] Two-sided ANCOVA, p 0.05.", "mark"),
    ("[1] ANCOVA at 1e-3.", "[1] ANCOVA at 1e3.", "mark"),
    ("[1] ANCOVA from Day-1.", "[1] ANCOVA from Day 1.", "mark"),
    ("[1] ANCOVA, 0.05 > p.", "[1] ANCOVA, 0.05 < p.", "mark"),
    ("[1] ANCOVA, p != 0.05.", "[1] ANCOVA, p = 0.05.", "mark"),
    ("[1] ANCOVA, 5% level.", "[1] ANCOVA, 5 level.", "mark"),
    ("[1] ANCOVA, p 0,05.", "[1] ANCOVA, p 0 05.", "mark"),
    # a range written with a dash and in words: refused, toward `differs`
    ("[1] ANCOVA, weeks 8-16.", "[1] ANCOVA, from week 8 to week 16.", "mark"),
    # a sign in words, which the number does not carry; a bound against a difference; a
    # plus before a number, written onto a word
    ("[1] ANCOVA, a change of minus 4.", "[1] ANCOVA, a change of 4.", "mark"),
    ("[1] ANCOVA, a score less than 4.", "[1] ANCOVA, a score minus 4.", "mark"),
    ("[1] ANCOVA, a score of plus 4.", "[1] ANCOVA, a score of 4.", "mark"),
    ("[1] ANCOVA, score+4.", "[1] ANCOVA, score 4.", "mark"),
])
def test_what_pass_3_of_the_review_found_differs(catalogue, delivered, built, reason):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        DIFFERS, reason=reason)
    assert accepted.verdict(catalogue, "footnote", built, delivered) == Verdict(
        DIFFERS, reason=reason)


@pytest.mark.parametrize(("delivered", "built"), [
    ("[1] Margin +/- 0.5 at Week 24.", f"[1] Margin {PM}0.5 at Week 24."),
    ("[1] Modified ITT population, Week 24.", "[1] ITT population (modified), Week 24."),
    (f"[1] Scheff{chr(0xE9)} test at Week 24.", "[1] Scheffe test at Week 24."),
    ("NOTE: ANCOVA at Week 24.", "Note: ANCOVA at Week 24."),
    ("Notes: ANCOVA at Week 24.", "Note: ANCOVA at Week 24."),
    ("[1] LS means from ANCOVA, Week 24.", "[1] Least squares means from ANCOVA, Week 24."),
    (f"[1] ANCOVA, p{NB}<{NB}0.05.", "[1] By ANCOVA, p < 0.05."),
    # a difference in words, as the pilot's CSR and our footnote write it; a plus written
    # onto a name, the instrument "CIBIC+" (a word no vocabulary names: the limit)
    ("Note: The change at Week 24 is the score at the visit minus the baseline score.",
     "Note: The change at Week 24 is the score at the visit less the baseline score."),
    ("[1] ANCOVA of the CIBIC+ values at Week 24.", "[1] ANCOVA of the values at Week 24."),
])
def test_the_same_facts_written_otherwise_stay_accepted_pass_3(catalogue, delivered, built):
    found = accepted.verdict(catalogue, "footnote", delivered, built)
    assert found == Verdict(ACCEPTED, ("footnote_reworded",))


@pytest.mark.parametrize(("kind", "delivered", "built", "reason"), [
    ("column", "Placebo (N: 86)", "Placebo (n: 86)", "n"),
    ("column", "Placebo N:86", "Placebo n:86", "n"),
    ("column", "Placebo (N 86)", "Placebo (n 86)", "n"),
    ("column", "Placebo N 86", "Placebo n 86", "n"),  # pass 4, cn5
    ("title", "Margin +/-0.5 at Week 24", "Margin -0.5 at Week 24", "number"),
    ("title", f"Change {MINUS}{NB}4 at Week 24", "Change 4 at Week 24", "number"),
])
def test_a_column_label_or_a_title_of_pass_3(catalogue, kind, delivered, built, reason):
    assert accepted.verdict(catalogue, kind, delivered, built) == Verdict(DIFFERS, reason=reason)
    assert accepted.verdict(catalogue, kind, built, delivered) == Verdict(DIFFERS, reason=reason)


def test_the_marks_of_a_footnote(catalogue):
    # the numbers (each once), the marks and the listed words, in the order they stand
    assert accepted.marks_of(catalogue, "Margin +/-0.5, 95% CI, Week-24, 8-16, CIBIC+, "
                             "p<=0.05, chi-square, least squares means, less than one, "
                             "score+4, post less base, minus 2, 4 or less") == (
        PM, "0.5", "95", "%", "-", "24", "8", "-", "16", chr(0x2264), "0.05", "less", "one",
        "+", "4", "minus", "minus", "2", "or less")
    assert accepted.numbers_of(f"+/-0.5, {PM} 1, -/+2, +3, <= -4, x-2, 1-5, 8 - 16, -0") == (
        "+-0.5", "+-1", "-+2", "3", "<=-4", "2", "1", "5", "8", "-16", "0")


# Review of issue #43, pass 4: a bound, a sign or a number in words read apart from its
# number (F23); a negated relation and a superscript after the fold (F24); words of a
# relation or a number the lists lacked (F25); digits after a decimal comma (o9); a count
# with a blank (cn6).
@pytest.mark.parametrize(("delivered", "built", "reason"), [
    ("[1] ANCOVA; a response is 4 points or more.",
     "[1] ANCOVA; a response is more than 4 points.", "mark"),
    ("[1] ANCOVA; 4 points or greater.", "[1] ANCOVA; greater than 4 points.", "mark"),
    ("[1] ANCOVA; p less than or equal to 0.05.", "[1] ANCOVA; p less than 0.05.", "mark"),
    ("[1] ANCOVA; a change of 4 points or less.", "[1] ANCOVA; a change of minus 4 points.",
     "mark"),
    ("[1] ANCOVA; 5% or 10 points.", "[1] ANCOVA; 5 points or 10%.", "mark"),
    ("[1] ANCOVA; minus 4 at Week 8 and 2 at Week 24.",
     "[1] ANCOVA; 4 at Week 8 and minus 2 at Week 24.", "mark"),
    ("[1] ANCOVA; at least 4 points at Week 8 and 2 points at Week 24.",
     "[1] ANCOVA; 4 points at Week 8 and at least 2 points at Week 24.", "mark"),
    (f"[1] ANCOVA, p {chr(0x2260)} 0.05.", "[1] ANCOVA, p = 0.05.", "mark"),
    (f"[1] ANCOVA at 10{chr(0x207B)}{chr(0xB3)}.", f"[1] ANCOVA at 10{chr(0x207B)}{chr(0xB2)}.",
     "mark"),
    (f"[1] ANCOVA, {chr(0xBD)} dose.", f"[1] ANCOVA, {chr(0xBC)} dose.", "mark"),
    ("[1] ANCOVA, subjects aged under 65.", "[1] ANCOVA, subjects aged over 65.", "mark"),
    ("[1] ANCOVA, the first 2 visits.", "[1] ANCOVA, the last 2 visits.", "mark"),
    ("[1] ANCOVA, fourteen days.", "[1] ANCOVA, thirty days.", "mark"),
    ("[1] ANCOVA, p 0,05.", "[1] ANCOVA, p 0,5.", "mark"),
    ("[1] ANCOVA; N 86.", "[1] ANCOVA; n 86.", "n"),
])
def test_what_pass_4_of_the_review_found_differs(catalogue, delivered, built, reason):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        DIFFERS, reason=reason)
    assert accepted.verdict(catalogue, "footnote", built, delivered) == Verdict(
        DIFFERS, reason=reason)


# Review of issue #43, pass 5: a decimal comma before three digits read as a comma between
# groups of three, "0,050" as 50 (F29); a word of a relation after "or" read apart from it,
# "4 points or less" as "4 points less than at baseline" (F27).
@pytest.mark.parametrize(("delivered", "built", "reason"), [
    ("[1] ANCOVA, p 0,050 at Week 24.", "[1] ANCOVA, p 50 at Week 24.", "number"),
    ("[1] ANCOVA, a margin of 0,500.", "[1] ANCOVA, a margin of 500.", "number"),
    ("[1] ANCOVA, p 0,050.", "[1] ANCOVA, p 0,05.", "number"),
    ("[1] ANCOVA; a change of 4 points or less.",
     "[1] ANCOVA; a change of 4 points less than at baseline.", "mark"),
    ("[1] ANCOVA; a response is 4 points or more.",
     "[1] ANCOVA; a response is 4 points more than at baseline.", "mark"),
    ("[1] ANCOVA at Week 4: responders improve by 4 points or more.",
     "[1] ANCOVA at Week 4: responders improve by more than 4 points.", "mark"),
])
def test_what_pass_5_of_the_review_found_differs(catalogue, delivered, built, reason):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        DIFFERS, reason=reason)
    assert accepted.verdict(catalogue, "footnote", built, delivered) == Verdict(
        DIFFERS, reason=reason)


def test_a_comma_joins_groups_of_three_after_a_first_group_that_is_not_0(catalogue):
    assert accepted.numbers_of("0,050 and 1,000") == ("0", "50", "1000")
    assert accepted.marks_of(catalogue, "0,050 and 1,000") == ("0", ",", "050", "1000")
    assert accepted.verdict(catalogue, "footnote", "[1] ANCOVA, 1,000 subjects.",
                            "[1] ANCOVA, 1000 subjects.") == Verdict(
        ACCEPTED, ("footnote_reworded",))


# Review of issue #43, pass 6: a qualifier of a set alone was taken for the fact the rule
# asks for (F32). It is a fact that must be the same, not one that lets the rule decide.
@pytest.mark.parametrize(("delivered", "built"), [
    ("[1] Primary endpoint: change from baseline in the total score.",
     "[1] Primary endpoint: percent change from baseline in the subscale."),
    ("[1] Secondary analysis: subjects who completed the study.",
     "[1] Secondary analysis: subjects who discontinued early."),
    ("[1] Primary analysis.", "[1] Primary analysis with imputation of missing values."),
    ("[a] Data restricted to the pooled sites.", "[a] Data restricted to the largest sites."),
])
def test_a_qualifier_alone_is_no_fact_the_rule_holds(catalogue, delivered, built):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        DIFFERS, reason="text")
    assert accepted.verdict(catalogue, "footnote", built, delivered) == Verdict(
        DIFFERS, reason="text")


def test_a_qualifier_beside_another_fact(catalogue):
    assert accepted.verdict(catalogue, "footnote", "[1] Primary endpoint: ANCOVA at Week 24.",
                            "[1] Primary endpoint, ANCOVA, Week 24.") == Verdict(
        ACCEPTED, ("footnote_reworded",))
    assert accepted.verdict(catalogue, "footnote", "[1] Primary endpoint: ANCOVA at Week 24.",
                            "[1] Secondary endpoint: ANCOVA at Week 24.") == Verdict(
        DIFFERS, reason="analysis_set")


# Review of issue #43, pass 7, F36: a set, with or without a qualifier, is a fact the rule
# holds, so a footnote whose only fact is a set stays accepted.
@pytest.mark.parametrize(("delivered", "built"), [
    ("[1] Analysis on the safety population.", "[1] Safety population analysis."),
    ("[1] Analysis of the ITT population.", "[1] ITT population: analysis."),
    ("[1] Primary analysis of the ITT population.", "[1] ITT population, primary analysis."),
])
def test_a_set_alone_is_a_fact_the_rule_holds(catalogue, delivered, built):
    assert accepted.verdict(catalogue, "footnote", delivered, built) == Verdict(
        ACCEPTED, ("footnote_reworded",))
    assert accepted.verdict(catalogue, "footnote", built, delivered) == Verdict(
        ACCEPTED, ("footnote_reworded",))


@pytest.mark.parametrize(("delivered", "built"), [
    ("[1] ANCOVA, p != 0.05.", f"[1] ANCOVA, p {chr(0x2260)} 0.05."),
    ("[1] ANCOVA; 4 points or more at Week 24.", "[1] By ANCOVA; 4 points or more, Week 24."),
    ("[1] ANCOVA; p less than or equal to 0.05.", "[1] By ANCOVA, p less than or equal to 0.05."),
])
def test_the_same_facts_written_otherwise_stay_accepted_pass_4(catalogue, delivered, built):
    found = accepted.verdict(catalogue, "footnote", delivered, built)
    assert found == Verdict(ACCEPTED, ("footnote_reworded",))


def test_the_words_of_a_relation_or_a_number_are_the_catalogue_s(catalogue):
    """Review of issue #43, pass 4, F25: the lists stand in the frozen version, not in the
    code: a word they lack is not read (the limit)."""
    pair = ("[1] ANCOVA, subjects aged under 65.", "[1] ANCOVA, subjects aged over 65.")
    assert accepted.verdict(catalogue, "footnote", *pair).reason == "mark"
    fewer = dataclasses.replace(catalogue, relation_words=tuple(
        word for word in catalogue.relation_words if word not in ("under", "over")))
    assert accepted.verdict(fewer, "footnote", *pair) == Verdict(ACCEPTED, ("footnote_reworded",))


def test_a_number_said_again_is_read_once_the_known_gap(catalogue):
    """The limit of the catalogue (ADR-032, amendments after the fourth and fifth review
    passes; BACKLOG i43.read-once): a number is read where it first stands, so a bound, a
    sign or a mark around a number said before is not read where it stands (pass 5,
    F28). Every number read where it stands would read it, but would also take the
    pilot's accepted footnote 1 of Table 14-3.11 (the CSR says a number twice, ours
    once). The verdict it gets today: accepted; with the weeks apart, the mark differs."""
    for one, other in (("[1] ANCOVA at Weeks 2 and 4: more than 2 and 4 points.",
                        "[1] ANCOVA at Weeks 2 and 4: 2 and more than 4 points."),
                       ("[1] ANCOVA at Weeks 2 and 4: minus 2 and 4 points.",
                        "[1] ANCOVA at Weeks 2 and 4: 2 and minus 4 points."),
                       ("[1] ANCOVA at Weeks 2 and 4: 2% or 4 points.",
                        "[1] ANCOVA at Weeks 2 and 4: 2 points or 4%.")):
        assert accepted.verdict(catalogue, "footnote", one, other) == Verdict(
            ACCEPTED, ("footnote_reworded",)), one
        apart = (one.replace("Weeks 2 and 4", "Weeks 8 and 24"),
                 other.replace("Weeks 2 and 4", "Weeks 8 and 24"))
        assert accepted.verdict(catalogue, "footnote", *apart).reason == "mark", one


def test_a_word_of_a_relation_after_and_is_read_apart_the_known_gap(catalogue):
    """The limit of the catalogue (ADR-032, amendments after the sixth review pass; BACKLOG
    i43.and-bound): "and" before a word of `relation_words` is not read with it as "or" is
    (pass 6, F33), so a bound written "4 points and more" is accepted against a difference,
    "4 points more than at baseline": they differ only by words the lists lack. The
    verdict it gets today: accepted; written with "or", the mark differs."""
    bound, difference = ("[1] ANCOVA; responders improve by 4 points and more.",
                         "[1] ANCOVA; responders improve by 4 points more than at baseline.")
    assert accepted.verdict(catalogue, "footnote", bound, difference) == Verdict(
        ACCEPTED, ("footnote_reworded",))
    assert accepted.verdict(catalogue, "footnote", bound.replace(" and ", " or "),
                            difference).reason == "mark"


def test_an_arm_code_in_a_footnote_is_its_arm(catalogue):
    arms = (*ARMS, Arm("XANH", "Xanomeline High Dose"))
    found = accepted.verdict(catalogue, "footnote", "[1] XANH against PBO; ANCOVA.",
                             "[1] Xanomeline High Dose against placebo; ANCOVA.", arms)
    assert found == Verdict(ACCEPTED, ("footnote_reworded",))
    other = accepted.verdict(catalogue, "footnote", "[1] DRX10 against PBO; ANCOVA.",
                             "[1] Drug X 20 mg against placebo; ANCOVA.", arms)
    assert other == Verdict(DIFFERS, reason="arm")


def test_a_verdict_names_every_fact_that_differs(catalogue):
    found = accepted.verdict(catalogue, "footnote", "[1] ANCOVA at Week 24.",
                             "[1] ANOVA at Week 16, not adjusted.")
    assert found == Verdict(DIFFERS, reason="method")
    # the numbers stand in the sequence of marks too (review of issue #43, pass 4, F23)
    assert found.facts == ("method", "number", "mark", "negation")


def test_a_number_is_its_value_however_it_is_written(catalogue):
    found = accepted.verdict(catalogue, "footnote", "[1] Two-sided at .05.",
                             "[1] Two-sided at 0.050.")
    assert found == Verdict(ACCEPTED, ("footnote_reworded",))
    unadjusted = accepted.verdict(catalogue, "footnote",
                                  "[1] ANCOVA, not adjusted for multiplicity.",
                                  "[1] ANCOVA without adjustment for multiplicity.")
    assert unadjusted == Verdict(ACCEPTED, ("footnote_reworded",))
    assert accepted.numbers_of("1,000 and 2.50 and 14.3.01 and -3") == (
        "1000", "2.5", "14.3.01", "-3")
    # the order each first stands in; a relation and a sign before it; a range has none
    assert accepted.numbers_of("p <= -4 at Week 8-16, 8 again, 0.5:1, x-2, -0") == (
        "<=-4", "8", "16", "0.5", "1", "2", "0")


def test_a_footnote_without_a_fact_is_never_accepted_as_reworded(catalogue):
    found = accepted.verdict(catalogue, "footnote", "[1] A subject is counted in its group.",
                             "[1] Percentages are based on the column header.")
    assert found == Verdict(DIFFERS, reason="text")


def test_the_facts_of_a_footnote(catalogue):
    text = ("[2] CMH test (Pearson Chi-Square), controlling for site group; p < 0.050; "
            "weeks 8-16; change (-2.5) in SITEGR1.")
    found = accepted.facts(catalogue, "footnote", text)
    assert found["marker"] == "[2]"
    assert found["method"] == {"cmh", "chi_square"}
    # the marker is no number, a range has no sign, a number joined to a word is one
    # ("Week24", review of issue #43, F2), and the relation before a number is part of it
    # (pass 2, F12)
    assert found["number"] == ("<0.05", "8", "16", "-2.5", "1")
    assert found["analysis_set"] == set()
    assert (found["negation"], found["arm"], found["dose"], found["n"]) == (
        0, set(), set(), set())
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
    (lambda data: data["dose_levels"]["high_dose"]["wordings"].append("low dose"),
     "names the dose level low_dose and high_dose"),
    (lambda data: data.update(dose_levels={}), "'dose_levels' maps a term to its wordings"),
    (lambda data: data.update(negations=[]), "negations"),
    (lambda data: data.update(relation_words=[]), "relation_words"),
    (lambda data: data["number_words"].append("one hundred"), "'number_words' lists single"),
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
