# Issue #43 The whole delivered output is compared: report

Date: 2026-12-07. Branch: `track/real`. Issue #43 of `xjw1001001/specfirst`:
"[check] Compare the whole delivered output: a closed catalogue of accepted
text differences, with a header rule, so that titles, column headers,
population lines and footnotes can be checked; and a completeness check of
the reference". Decisions: docs/decisions/ADR-032.md, approved 2026-12-07
by the owner's standing answer, through the base session; `accepted@1` is
frozen with the merge (the owner's answer of the same day). Per
recommendation, pending SME review: SME-57 (the vocabularies), SME-58 (the
class of footnote [1] of Table 14-3.13), SME-59 (three footnotes reworded).

## Verdict

- The titles, the column labels, the population line and the footnotes of
  every output with a CSR reference are compared with the CSR's. Each text
  gets a verdict a script computes: `identical`, `accepted` with the entries
  of the catalogue it needed, or `differs` with the fact that differs. A
  text that differs needs one entry of the section `texts` of
  gold/exceptions.yaml, with one class of PLAN.md 4.8 and a proof that holds.
- The catalogue is `standard/accepted@1/`: five entries (`arm_code_vs_name`,
  `same_dose_and_n`, `case_and_punctuation`, `same_analysis_set`,
  `footnote_reworded`), 13 dose units, 9 analysis sets, 53 methods, 4 dose
  levels and 10 negation words in its vocabularies, and two lists of 39
  words of a relation or a sign and 37 words of a number. It is a version of
  the standard (ADR-020): frozen, git tree
  `fc348fae4a18f16cc3e683d103235fe13dd532cd`. Another arm, dose, N or
  number, another analysis set or method of the vocabularies, and a negation
  more or less, are never accepted. What a footnote or a population line
  holds besides the facts read (its numbers, a mark that may carry a value,
  a word of the two lists) is compared as it stands, in one sequence in the
  order of the text, so a form the readers miss still differs and "4 or
  more" is not "more than 4". The limit: a word outside the vocabularies and
  the lists is not read, a number said again is read once (a bound, a sign,
  a mark or a word of the lists around it where it stands again is not read:
  BACKLOG `i43.read-once`), a word of a relation after "and" is read apart
  from it, so "4 points and more", a bound, is accepted against "4 points
  more than at baseline", a false acceptance (BACKLOG `i43.and-bound`), a
  comma joins groups of three digits only after a first group that does not
  begin with 0, a count needs "=", ":" or a blank after its letter, and
  facts are read, not their roles (ADR-032, decision 1; the catalogue's
  header).
- On the pilot's five efficacy outputs: 42 texts, 26 identical, 15 accepted
  (`footnote_reworded` 10, `same_analysis_set` 5), 1 differs, with its
  class: footnote [1] of Table 14-3.13, `reference_error`, proof
  `cells_reproduced` (SME-58).
- Completeness: every word of each of the five CSR pages stands in exactly
  one field of the parsed grid (196, 194, 194, 128 and 260 words). A column,
  a line, a footnote or the population line the parser drops fails the
  check, before any comparison.
- The gate issue-43 holds all of it and passed on a clean clone of
  `36c343a`; the planted defects D15 (texts, 31 plants) and D16
  (completeness, 6 plants) fail on every plant there, and again on the
  final code after the merge of main `377713d`. Fifteen clean-clone gates
  passed: nine on `36c343a`, six on `b911b6d`, the merge with its review
  ("The merge of main 377713d", "The gates").

  Correction of 2026-12-13 (real-4): the gates issue-43 and issue-39 hold
  the texts, the completeness and the records of the five outputs of
  `gates.TEXTS` only; they failed on any other output with a CSR
  reference, which the parts of real-4 add. `specfirst check` still
  compares every output with a CSR reference, the sign-offs and the log of
  every record are still checked, and the gate real-4 holds the sixteen
  tables (ADR-044, amendment of 2026-12-13, item 5).

## What the issue asks for, and where it stands

| The issue asks | Where |
| --- | --- |
| A closed catalogue of accepted text differences, versioned with the standard, one rule a script decides per entry | `standard/accepted@1/accepted.yaml`, frozen (ADR-032, decision 1; `standard/versions.yaml`, `versions.PINNED`); the rules are `specfirst.machine.accepted.RULES`, one per entry, and `accepted.load` refuses an entry without its rule and a rule without its entry |
| First entries `arm_code_vs_name`, `same_dose_and_n`, `case_and_punctuation`, `footnote_reworded` | all four, and a fifth, `same_analysis_set`, for the population line (ADR-032, decision 1) |
| The header rule: another dose, N or arm is never accepted | `accepted._NEVER`: per kind, the facts that no entry may change (column: arm, dose, n with its letter; footnote: marker, analysis set with its qualifiers, method, arm, dose, n, number, mark, negation; population: analysis set, method, number, mark, negation; title: number) (decision 2) |
| Each accepted difference names its entry and is counted by entry; an entry not in the catalogue fails | the verdict names its entries; `Comparison.by_entry()`; the check's line counts by entry; an entry cannot be written by hand: the verdict is computed (decision 3) |
| Footnotes and population lines compared; the CSR's text stays in the cache | `csr.compare` (titles, footnotes, columns, population); the section `texts` names the CSR's text by its SHA-256, never by its words; the check prints verdicts and reasons, never a CSR footnote (decision 3, rule 4) |
| Completeness of the reference | `csrparse.completeness`: every word of the page in exactly one field (decision 5) |
| Adding an entry is a standard change (BACKLOG record, ADR) | `accepted@2`, with a record in standard/BACKLOG.yaml (`i43.*` records) and an ADR; the gate check "frozen" fails on any change of `accepted@1` |
| The invented example | `tests/unit/test_accepted.py`, `test_the_column_labels_of_the_issue` and `test_the_footnote_of_the_issue_names_another_analysis_set` (below) |

## The pilot

`specfirst build cdiscpilot01` and `specfirst check cdiscpilot01` on the
worktree at `34eda90` (2026-12-07; under the shared lock). The lines of the
texts, from build/refcheck.check.log:

```text
grid Out14-3-01: 9 texts (titles, column labels, population line, footnotes): 5 identical, 4 accepted (footnote_reworded 3, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
  footnote 2: accepted, footnote_reworded
  footnote 3: accepted, footnote_reworded
  population: accepted, same_analysis_set
grid Out14-3-03: 9 texts (titles, column labels, population line, footnotes): 5 identical, 4 accepted (footnote_reworded 3, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
  footnote 2: accepted, footnote_reworded
  footnote 3: accepted, footnote_reworded
  population: accepted, same_analysis_set
grid Out14-3-05: 9 texts (titles, column labels, population line, footnotes): 5 identical, 4 accepted (footnote_reworded 3, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
  footnote 2: accepted, footnote_reworded
  footnote 3: accepted, footnote_reworded
  population: accepted, same_analysis_set
grid Out14-3-11: 7 texts (titles, column labels, population line, footnotes): 5 identical, 2 accepted (footnote_reworded 1, same_analysis_set 1), 0 differ, 0 of them with one class and a proof that holds
  footnote 1: accepted, footnote_reworded
  population: accepted, same_analysis_set
grid Out14-3-13: 8 texts (titles, column labels, population line, footnotes): 6 identical, 1 accepted (same_analysis_set 1), 1 differ, 1 of them with one class and a proof that holds
  population: accepted, same_analysis_set
  footnote 1: differs (method) (reference_error)
grids: 10 outputs, pass
```

After the review's fixes (wider vocabularies, numbers by value, the
population line read name first; then, after pass 2, numbers with their
sign and relation and in order, sets anywhere in a footnote, possessives)
the verdicts are the same: D15's "unchanged" lines (section "Planted
defects") give the same counts for each output, 15 accepted and 1 that
differs, with its class.

The cells are compared as before (real-5a, real-5b): the same 3, 3, 3, 12
and 24 cells differ, each with its one class. The check as a whole failed
on that run for one reason only, the sign-offs of issue #39, which did not
exist yet (docs/reports/issue-39.md).

- The 10 titles are identical on all five (2 each).
- The 16 column labels are identical: the layouts name the arms as the CSR
  does. `arm_code_vs_name` therefore accepts nothing on the pilot; its arm
  map (code, name) is read from `design.arms` of kit.yaml once catalog-4's
  part 4c writes that record (BACKLOG `i43.arm-map`). Until then
  `build.csr_against` passes no map, and a label that names an arm by its
  code differs by its text.
- The five population lines print the set's short name; the reporting
  event names the analysis set in full. Both name one set of the
  vocabulary, the same one, and no number: `same_analysis_set`.
- Footnotes: three of the efficacy event are reworded in our own words to
  state what the CSR's state, and no more (SME-59): footnotes [2] and [3]
  of the three ANCOVA tables and the note of Table 14-3.11. With footnote
  [1] of the ANCOVA tables, which was already so, the ten are
  `footnote_reworded`: the same numbers, the same analysis sets, the same
  methods. What the old wording added (doses, weeks, the mixed model's
  covariance and degrees of freedom, what a comparison shows) stands in the
  decision records the review page shows.
- Footnote [1] of Table 14-3.13 differs by its method: gold names the CMH
  test of row mean scores (`custom:eff-cmh`, the owner's answer of
  2026-11-20), the CSR's footnote names a second statistic as well. Its
  entry, class `reference_error`, proof `cells_reproduced`: the three
  p-values the footnote binds are the CSR's once shown with the CSR's 4
  decimals (their cells are `rule_choice` differences of display), so the
  CSR's own numbers are those of row mean scores and its footnote says
  otherwise. The proof fails when a cell it binds differs from the CSR by
  more than its display, and when the two footnotes differ in any fact
  besides the method (review, pass 2, F15; D15).

## Completeness

The words of each page against the fields of its parsed grid (parser
format 1, poppler 24.02.0), from a read of the five pages of the pinned
PDF in build/:

```text
Out14-3-01 14-3.01 page 49 words 196 in fields 196 problems 0 fields: {'titles': 2, 'columns': 3, 'lines': 19, 'footnotes': 3}
Out14-3-03 14-3.03 page 51 words 194 in fields 194 problems 0 fields: {'titles': 2, 'columns': 3, 'lines': 19, 'footnotes': 3}
Out14-3-05 14-3.05 page 53 words 194 in fields 194 problems 0 fields: {'titles': 2, 'columns': 3, 'lines': 19, 'footnotes': 3}
Out14-3-11 14-3.11 page 59 words 128 in fields 128 problems 0 fields: {'titles': 2, 'columns': 3, 'lines': 7, 'footnotes': 1}
Out14-3-13 14-3.13 page 61 words 260 in fields 260 problems 0 fields: {'titles': 2, 'columns': 4, 'lines': 27, 'footnotes': 1}
```

The parser keeps the page's header lines and its source line as fields of
their own (format 1): they are counted for the completeness, and not
compared with any text of ours. A message of the check names the words
with a digit and only counts the others, so no word of a footnote reaches
a log (review, F7). The check holds
words, not places: a word put into the wrong field of the grid is not
caught by it. A word moved into a cell, a label, a title, the population
line or a footnote is caught by the comparison of that field, when it
changes a fact the comparison reads; a word moved into `header` or
`source`, which nothing compares, is caught by nothing (review, pass 2,
F6: the last words of a footnote moved into `source` pass both checks). The issue's example, a Total column dropped, fails it: D16 drops the
last column, a line of the body, a footnote, the population line and the
source line from each of the five parsed grids, and reads a title twice;
each plant must fail on every page.

## The catalogue and its rules

`tests/unit/test_accepted.py` holds every entry on pairs that it accepts
and pairs it must refuse, the issue's invented example among them (with
the arm map PBO Placebo, DRX10 Drug X 10 mg, DRX20 Drug X 20 mg; each
verdict is the same with the two sides swapped):

| Delivered | Built | Verdict |
| --- | --- | --- |
| `Drug X 10 mg (N=50)` | `DRX10 (N=50)` | accepted, `arm_code_vs_name` |
| `Drug X 10mg N = 50` | `Drug X 10 mg (N=50)` | accepted, `same_dose_and_n` |
| `Drug X 20 mg (N=50)` | `Drug X 10 mg (N=50)` | differs (arm); without the map, differs (dose) |
| `Drug X 10 mg (N=49)` | `Drug X 10 mg (N=50)` | differs (n) |
| footnote "Safety population" | footnote "Full analysis set" | differs (analysis_set) |

Two points found while writing it, both held by tests and in
docs/lessons.md: `footnote_reworded` first accepted two footnotes with no
number, set or method at all (the empty set of facts equals itself); it
now asks for at least one fact, and a footnote with none is accepted only
when it is the reference's. And an arm whose dose was written two ways was
not found in the arm map; doses are now read in one form on both sides.

Three review passes each found forms of a fact the rules did not read (a
number's sign behind "+/-" or a no-break space, a qualifier apart from its
set, a possessive, a set after a colon): lessons 213 and 214. After pass 3
the readers take those forms, and what they do not take is compared as it
stands (`accepted.marks_of`): the marks that may carry a value and the
words of a relation or a number, in their order. A form a reader misses
then makes the texts differ rather than pass; the cost is that some texts
saying the same are refused (a range "8-16" against "8 to 16", "treated
as" read as the set `treated`), which a new version of the catalogue or
our own footnote can follow. `test_what_pass_3_of_the_review_found_differs`
holds each form of pass 3 both ways. The first run of the pilot under these
rules refused two of its own footnotes (Table 14-3.11's "minus" against our
"less", and the "+" of the name "CIBIC+" in ours for Table 14-3.13); "less"
with no "than" after it now reads as "minus", "minus" and "plus" count as
words of a sign, and a plus written onto a word with no digit after it is
part of the word, each held by a unit test both ways.

Pass 4 found the marks read apart from the numbers: "4 points or more"
was "more than 4 points", and "4 or less" was the sign "minus" (F23). The
numbers, the marks and the words now stand in one sequence in the order
of the text, "less" after "or" is a bound, and the words are two lists of
the catalogue (`relation_words`, `number_words`; F25), wider than the
code's were. `test_what_pass_4_of_the_review_found_differs` holds 15
pairs of the forms of pass 4 both ways (the words of the lists are held
by the pinned tree), and the plant "a footnote with a bound around
another side of its number" in D15. One gap is kept: a number said again
is read once, where it first stands, so "Week 4: 4 points or more"
against "Week 4: more than 4 points" was accepted at pass 4 (pass 5
reads it; the gap's example is now another, below). Reading every number
where it stands refuses that pair, but refuses footnote 1 of Table
14-3.11 too, where the CSR says a number twice and ours once, accepted
today; the base session's answer of 2026-12-09 was to keep read-once
then, and record the gap (standard/BACKLOG.yaml, `i43.read-once`;
`test_a_number_said_again_is_read_once_the_known_gap`). The two
readings on the pilot's 42 texts, in memory (scratch script, no CSR
text printed):

```text
read-once total: {'identical': 26, 'accepted': 15, 'differs': 1}
strict total: {'identical': 26, 'accepted': 14, 'differs': 2}
verdicts that moved: 1
    ('Out14-3-11', 'footnote 1') ('accepted', '', ('footnote_reworded',), ()) -> ('differs', 'mark', (), ('mark',))
```

Pass 5 found a decimal comma before three digits read as a comma between
groups of three: "p 0,050" was "p 50", against what the header and
ADR-032 said (F29). A comma now joins groups of three only after a first
group that does not begin with 0: "0,050" is 0, a comma and 050; "1,000"
is still 1000, and "1,500" written with a decimal comma is 1500 (the
limit). A word of a relation after "or" is read with it, so "4 points or
more" is not "4 points more than at baseline", nor "4 points or less" "4
points less than at baseline" (F27). That also reads the gap's example
of pass 4; the gap is wider than a bound (F28): around a number said
again, a bound, a sign or a mark is not read where it stands again, so
"Weeks 2 and 4: more than 2 and 4 points" against "Weeks 2 and 4: 2 and
more than 4 points" is accepted, and so are a "minus" and a percent
moved the same way
(`test_a_number_said_again_is_read_once_the_known_gap` holds the three
today, and each differs with the weeks apart). A count written onto its
letter or with a bracket ("N86", "N (86)") is no count: the limit names
it (F30), as it names "than" and "percent".
`test_what_pass_5_of_the_review_found_differs` holds the pairs of F29
and F27 both ways, and
`test_a_comma_joins_groups_of_three_after_a_first_group_that_is_not_0`
holds "1,000". Planted first: on the code of `f876276` the new tests
fail (4 of the first 5 pairs, the comma test, and the marks test with
"or less"; the sixth pair, the gap's example of pass 4, was the case the
test of the gap held accepted there), and pass on the fix (in memory,
calling the tests, no lock). The two fixes move no verdict of the
pilot's 42 texts (in memory, the code of `f876276` against the fix):

```text
today total: {'identical': 26, 'accepted': 15, 'differs': 1}
fixed total: {'identical': 26, 'accepted': 15, 'differs': 1}
verdicts that moved: 0
```

Pass 6 found a qualifier of a set ("primary", "secondary", "restricted")
taken for the one fact `footnote_reworded` asks for: two footnotes with
the same qualifier and no number, set, method, arm or dose were accepted
as reworded (F32). The rule now asks for a fact besides a qualifier; a
qualifier is still a fact that must be the same. The tree of
`accepted@1` does not move.
`test_a_qualifier_alone_is_no_fact_the_rule_holds` holds four such pairs
both ways, `test_a_qualifier_beside_another_fact` a qualifier with a
method and a number, and D15 plants such a pair on the pilot ("a
footnote of a qualifier of a set and other words"). Planted first: the
four pairs fail on the rule of `e8bf4db` and pass on the fix (in memory,
no lock), and D15 with the rule of `e8bf4db` put back in memory misses
the new plant and fails, while on the fix it passes with all 31 of its
plants each refused with one problem (under the slot hold). The limit
names two more gaps (F33, F34): "and" before a word of a relation is
read apart from it, so "4 points and more", a bound, is accepted against
"4 points more than at baseline" (BACKLOG `i43.and-bound`;
`test_a_word_of_a_relation_after_and_is_read_apart_the_known_gap`), and
around a number said again a word of the lists is not read either. The
fix moves no verdict of the pilot's 42 texts (in memory, the rule of
`e8bf4db` against the fix):

```text
today total: {'identical': 26, 'accepted': 15, 'differs': 1}
fixed total: {'identical': 26, 'accepted': 15, 'differs': 1}
verdicts that moved: 0
```

The two readings of the gap, run again on the fixed code (the strict
reading taking the same "or" rule), give the totals above: the strict
reading still refuses footnote 1 of Table 14-3.11, so read-once stays.

## Numbers for SME-57 and SME-58

The counts the base session cites in SME-57 (the wordings that name one
analysis set or one method) and SME-58 (the class of footnote 1 of
Table 14-3.13), each printed by the code from the catalogue as it is on
disk in the commit that holds this section (after the fifth review
pass; the tree is git's tree hash of the folder, `versions.tree_hash`).
Run from the worktree, no lock (the script reads the catalogue and calls
`accepted.methods_of` on strings of our own):

```bash
. scripts/env.sh && unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
python - <<'PY'
from specfirst.compile import versions
from specfirst.machine import accepted
from specfirst.paths import repo_root
cat = accepted.load(label="accepted@1")
print("analysis sets:", len(cat.sets))
print("methods:", len(cat.methods))
print("negation words:", len(cat.negations))
print("relation_words:", len(cat.relation_words))
print("number_words:", len(cat.number_words))
for term, wordings in cat.methods:
    for words in wordings:
        if "mantel" in words:
            print("Mantel Haenszel wording:", term, "<-", " ".join(words))
for text in ("Cochran-Mantel-Haenszel test", "Mantel-Haenszel test",
             "Mantel-Haenszel chi-square test", "Cochran-Mantel-Haenszel chi-square test"):
    print("read:", repr(text), "->", sorted(accepted.methods_of(cat, text)))
print("tree of standard/accepted@1:", versions.tree_hash(repo_root() / "standard" / "accepted@1"))
PY
```

```text
analysis sets: 9
methods: 53
negation words: 10
relation_words: 39
number_words: 37
Mantel Haenszel wording: cmh <- cochran mantel haenszel
Mantel Haenszel wording: cmh <- mantel haenszel
Mantel Haenszel wording: mantel_haenszel_chi_square <- mantel haenszel chi square
Mantel Haenszel wording: mantel_haenszel_chi_square <- mantel haenszel chi squared
read: 'Cochran-Mantel-Haenszel test' -> ['cmh']
read: 'Mantel-Haenszel test' -> ['cmh']
read: 'Mantel-Haenszel chi-square test' -> ['mantel_haenszel_chi_square']
read: 'Cochran-Mantel-Haenszel chi-square test' -> ['cmh', 'mantel_haenszel_chi_square']
tree of standard/accepted@1: fc348fae4a18f16cc3e683d103235fe13dd532cd
```

`methods` counts the method terms of the catalogue (each with one or
more wordings), the terms of use among them (pairwise, adjusted for
multiplicity, ...). The Mantel-Haenszel wordings are two terms: the CMH
test (`cmh`), which "Mantel-Haenszel" alone names, and the
Mantel-Haenszel chi-square (`mantel_haenszel_chi_square`), a test of
linear association and no CMH statistic. A wording that stands inside
a longer one found there is not read (`accepted._phrases`), so
"Mantel-Haenszel chi-square" is not also read as `cmh`; but two
wordings that only overlap are both read, so "Cochran-Mantel-Haenszel
chi-square test", a usual name of the CMH statistic, names both terms
and differs from "CMH test" (review of issue #43, pass 5, F31; for
SME-57). All are per recommendation, pending SME review.

The pilot's text verdicts these vocabularies decide, from D15 (the
authors' run before pass 5, under the slot hold;
`SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q -p no:cacheprovider --tb=short -k "D9 or D11 or D15 or D16 or D17"`;
the fixes of pass 5 move none of them, above):

```text
unchanged, Out14-3-01: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-03: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-05: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-11: 7 texts, 5 identical, 2 accepted {'footnote_reworded': 1, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-13: 8 texts, 6 identical, 1 accepted {'same_analysis_set': 1}, 1 differ, 1 classified; 0 problems
```

So 16 of the 42 texts: 5 population lines accepted (`same_analysis_set`),
10 footnotes accepted (`footnote_reworded`), and the one footnote that
differs by its method and is classified (footnote 1 of Table 14-3.13,
SME-58; its entry binds 3 p-values, compared as before).

## Planted defects

The gate issue-43 on a clean clone of `36c343a` (2026-12-10; "The
gates") ran `SPECFIRST_STRICT=1 pytest tests/defects -s -q`: `116 passed
in 190.17s`, after its unit tests (`2783 passed, 99 deselected in
1123.41s`). D15 and D16 as it printed them, from the gate's log
(build/gates/issue-43/clone/gate.log; each "planted" line ends with the
first of its problems; long lines cut here at the proof):

```text
--- D15-texts
unchanged, Out14-3-01: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-03: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-05: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-11: 7 texts, 5 identical, 2 accepted {'footnote_reworded': 1, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-13: 8 texts, 6 identical, 1 accepted {'same_analysis_set': 1}, 1 differ, 1 classified; 0 problems
planted, a footnote that names another method: 1 problems, for example: footnote 1: differs from the CSR (method): a difference with no class
planted, a footnote that names another analysis set: 1 problems, for example: footnote 1: differs from the CSR (analysis_set): a difference with no class
planted, a footnote with another number: 1 problems, for example: footnote 3: differs from the CSR (number): a difference with no class
planted, a footnote naming another analysis set after a colon: 1 problems, for example: footnote 1: differs from the CSR (analysis_set): a difference with no class
planted, a footnote naming a method in the possessive: 1 problems, for example: footnote 3: differs from the CSR (method): a difference with no class
planted, a footnote left out: 1 problems, for example: the grid has 2 footnotes, the CSR 3
planted, another week in a title: 1 problems, for example: title 2: differs from the CSR (number): a difference with no class
planted, another analysis set behind the cells: 1 problems, for example: population: differs from the CSR (analysis_set): a difference with no class
planted, a dose in a column label: 1 problems, for example: column 2: differs from the CSR (dose): a difference with no class
planted, another population line in the CSR: 1 problems, for example: population: differs from the CSR (analysis_set): a difference with no class
planted, another method in a footnote of the CSR: 1 problems, for example: footnote 1: differs from the CSR (method): a difference with no class
planted, a dose in a column label of the CSR: 1 problems, for example: column 1: differs from the CSR (dose): a difference with no class
planted, a footnote with a number without its sign: 1 problems, for example: footnote 3: differs from the CSR (number): a difference with no class
planted, a footnote with a minus where the CSR's has a plus-minus: 1 problems, for example: footnote 1: differs from the CSR (number): a difference with no class
planted, a footnote naming a qualifier of a set apart from its name: 1 problems, for example: footnote 1: differs from the CSR (analysis_set): a difference with no class
planted, a footnote with another bound in words: 1 problems, for example: footnote 3: differs from the CSR (mark): a difference with no class
planted, a footnote with a bound around another side of its number: 1 problems, for example: footnote 3: differs from the CSR (mark): a difference with no class
planted, a footnote of a qualifier of a set and other words: 1 problems, for example: footnote 3: differs from the CSR (text): a difference with no class
planted, the entry left out: 1 problems, for example: footnote 1: differs from the CSR (method): a difference with no class
planted, the entry for another text of the CSR: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the entry is for another text of the CSR (csr_sha256)
planted, the entry for a decision that binds no cell of the grid: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: custom:eff-mmrm-covariance binds no analysis of a cell of the grid nor its method
planted, the entry for a decision that is no record: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: no decision record custom:none
planted, the entry of another class: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: cells_reproduced proves a reference_error
planted, the p-values of the footnote without their entries: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: cell:Out14-3-13/r10/c4 differs from the CSR by more than its display; ...
planted, an entry for a text that does not differ: 1 problems, for example: title 1: an exception for a text that does not differ from the CSR by more than the catalogue of accepted differences accepts
planted, an entry for a footnote the catalogue accepts: 1 problems, for example: footnote 2: an exception for a text that does not differ from the CSR by more than the catalogue of accepted differences accepts
planted, our footnote naming Fisher's exact test: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the entry is for another text of ours (ours_sha256): ...
planted, our footnote naming the CMH test of general association: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the entry is for another text of ours (ours_sha256): ...
planted, our footnote with a level: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the entry is for another text of ours (ours_sha256): ...
planted, our footnote with a week: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the entry is for another text of ours (ours_sha256): ...
planted, the entry made again for our footnote with a week: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the footnotes differ in more than their method (number, mark), which cells_reproduced does not prove
--- D16-completeness
unchanged, CSR Table 14-3.01 (page 49): 196 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.03 (page 51): 194 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.05 (page 53): 194 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.11 (page 59): 128 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.13 (page 61): 260 words in the fields of the parsed grid, 0 problems
planted, the last column dropped: seen on 5 of 5 pages
planted, a line of the body dropped: seen on 5 of 5 pages
planted, a footnote dropped: seen on 5 of 5 pages
planted, the population line dropped: seen on 5 of 5 pages
planted, the source line dropped: seen on 5 of 5 pages
planted, a title read twice: seen on 5 of 5 pages
```

After the merge of main `377713d`, on the worktree at `b911b6d` (the code
of `1cd7ad5`), the planted defects of this work and of the tables ran
again: `SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q -p
no:cacheprovider --tb=short -k "D9 or D11 or D15 or D16 or D17"`:
`5 passed, 111 deselected in 126.69s` (2026-12-11, ended 21:51:45Z,
under a slot of the heavy lock). Each of its 109 lines that begin
"unchanged" or "planted" is a line the gate issue-43 printed on
`36c343a`, the hash of D17's temporary commit aside: the code after the
merge finds the same problems on the same plants. The full unit suite of
that code is in "The merge of main 377713d".

Earlier runs: after review pass 2 (2026-12-08), D9, D11 and D15 to D17
`5 passed, 111 deselected in 110.90s`; at `3ab771f` (the review's first
fixes, merged with main's read-2c), D15 to D17 `3 passed, 113 deselected
in 55.00s`, the full unit suite `2312 passed, 80 deselected in
3263.03s`. After pass 2 D15 had 26 plants; the later passes added five:
a minus against a plus-minus, a qualifier apart from its set, a bound in
words, a bound on another side of its number, and a qualifier with other
words.

D9 and D11 (the cells of the five tables, real-5a and real-5b) are in the
gate too and are unchanged by this work.

## The merge of main 377713d

Main reached `377713d` (score-parts, ADR-033: the outputs of kit.yaml
carry a `family` and a `variant`, `design.features`, `kit cut
--outputs`; its lessons 174 to 179) after the nine gates of `36c343a`.
It was merged as `ebeb0f2` (parents `87d2179` and `377713d`) on
2026-12-11; the base session approved the resolution before it was made.

- Conflicts: CHANGELOG.md, docs/lessons.md, kits/cdiscpilot01/kit.yaml,
  src/specfirst/cli.py and src/specfirst/kit.py (seen first with `git
  merge-tree --write-tree HEAD origin/main`). CLAUDE.md,
  src/specfirst/gates.py and tests/unit/test_kit.py merged without one.
- Every file keeps both sides. CHANGELOG.md: both lines, ADR-032 then
  ADR-033. docs/lessons.md: main's 174 to 179, then this work's ("Lesson
  numbers"). kit.yaml: each reference's `produced_by`, and main's
  `family` and `variant`. kit.py: the kit's fields `accepted`,
  `references`, `signoffs`, `reference_log` and main's `features`, and
  both sides' arguments of `CsrTable` and `Display`. cli.py: `--references`
  and `--reason` beside main's `--outputs`, the cut dispatched before
  `--references`. `git show --remerge-diff --format= --stat ebeb0f2`, the
  resolution against git's own merge with its conflict markers: `9 files
  changed, 32 insertions(+), 74 deletions(-)`.
- The order of the dispatch is behavior, so it has a test,
  `test_kit_cut_with_references_cuts_and_re_pins_nothing`
  (tests/unit/test_references.py, `5e7c130`). Its plant, the block of
  `--references` moved before the cut, failed it first (`1 failed in
  5.25s`; the call recorded was the re-pin, not the cut); the merge's code
  passes it (`1 passed in 3.48s`).
- The reviewer read the resolution against git's own merge:
  docs/reports/issue-43.review.md, pass 7, addendum 2, on `ebeb0f2` and
  `5e7c130`, SIGNED. Its F38, not blocking: `kit cut` and `kit assemble`
  took `--references` and `--reason`, and `kit lock` took `--reason`
  without `--references`, and the option did nothing. Answered in
  `1cd7ad5`, test first: the test, changed to expect exit 2, failed on the
  code of `5e7c130` (`assert 0 == 2` for `kit cut demo --references
  --outputs Out1`), then passed with the refusal in `cli.main` (`1 passed
  in 3.19s`; tests/unit/test_references.py and test_kit.py `88 passed in
  33.94s`). Addendum 3, on `1cd7ad5`: SIGNED, no finding. Lesson 218.
- The pins. The base session's condition: run `specfirst kit lock
  cdiscpilot01` only if the check says the pins no longer match. At
  `5e7c130`, `specfirst kit assemble cdiscpilot01`: `70 files match their
  pinned SHA-256 (26 inputs, 44 gold)`; each of the five reference records
  against a parse made now: 0 problems (grids `bb796f877f7e`,
  `eab44485ab6d`, `3622626110ec`, `d08558c106ab`, `3417b204c4ce`);
  `references.checks`: pass (5 records, 5 signed off at their present
  grid, role `reviewer`). So `kit lock` was not run.
- At `5e7c130`: `ruff check .` `All checks passed!`; `python -m
  specfirst.asciicheck` `1760 files checked, 0 with non-ASCII bytes`;
  `python -m specfirst.lessons --against origin/main` `193 rows, numbered
  1 to 193, and none of the new ones is on origin/main`; `python -m
  specfirst.release check` exit 0; `pytest` of test_versions,
  test_accepted, test_gates, test_release, test_sources, test_progress,
  test_reviewlist, test_kit and test_references: `474 passed in 498.27s`.
- At `1cd7ad5` (`b911b6d` adds the review's text only), under a slot of
  the heavy lock (`python -m specfirst.resources hold refcheck-make-test`;
  2026-12-11, 14:32:54Z to 16:31:02Z): `make test` `3096 passed, 99
  deselected in 6810.80s`; `make lint` `All checks passed!`; `make ascii`
  `1760 files checked, 0 with non-ASCII bytes`.

The branch's own code changed after `36c343a` only by this merge, its
test and F38 (`ebeb0f2`, `5e7c130`, `1cd7ad5`); the rest of the code
between `36c343a` and `b911b6d` is main's (catalog-4a, read-3a, ops-1's
four slots, score-parts), with the hand-resolved standard/versions.yaml
and standard/BACKLOG.yaml of the merge `161bc0e`.

## The merge of main 7d59929

Main moved on to `7d59929` (read-3a's second amendment, ADR-038: the
harness, specfirst.resources, the gate read-3a's checks) and was merged
as `ee29dc4`, on `d0a5c61` (this report with the gates of `b911b6d`).
Only docs/lessons.md conflicted: main's lessons 180 to 182 first, then
this work's renumbered 183 to 197 ("Lesson numbers"); CHANGELOG.md,
src/specfirst/gates.py and standard/BACKLOG.yaml merged without
conflict, main's lines added to this work's. Main changed nothing under
kits/, src/specfirst/machine/, standard/accepted@1/ or tests/defects/,
nor src/specfirst/cli.py or src/specfirst/kit.py (`git diff --stat
377713d 7d59929 -- ...` is empty), so the pins and the planted defects
stand as above. On `ee29dc4` (2026-12-12):

- `python -m specfirst.lessons --against origin/main`: `197 rows,
  numbered 1 to 197, and none of the new ones is on origin/main`;
  `python -m specfirst.release check`: exit 0.
- Under a slot of the heavy lock (`python -m specfirst.resources hold
  refcheck-make-test`; 10:30:01Z to 12:16:53Z): `make test` `3144
  passed, 99 deselected in 5892.34s`; `make lint` `All checks passed!`;
  `make ascii` `1774 files checked, 0 with non-ASCII bytes`.

The merge has no hand-written resolution of code (the comments of
src/specfirst/machine/accepted.py name the new lesson numbers), so the
six gates of `b911b6d` were not run again.

## The merge of main 2327578

Main reached `2327578` (exam-1 and exam-2, read-1e, phmpt-1, catalog-4b
and gen-3b; its lessons up to 203). The base session gave this work slot
6 of its merge queue. Main was merged as `4d15138` (parents `a372c26` and
`2327578`) on 2026-12-13.

- Conflicts: CHANGELOG.md, docs/lessons.md and src/specfirst/kit.py.
  Every file keeps both sides. CHANGELOG.md: the line of gate names holds
  both sides' names. docs/lessons.md: main's 183 to 203, then this work's,
  renumbered 204 to 219 ("Lesson numbers"). kit.py: the end of
  `parse_kit`'s call `Kit(...)` passes this work's `accepted`,
  `references`, `signoffs` and `reference_log` and main's `compile`,
  `mask` and `keys` (phmpt-1, ADR-047). The dataclass merged without a
  conflict, with both sides' fields and main's `keys_of`. The base session
  agreed to the resolution of kit.py. `git show --remerge-diff --format=
  --stat 4d15138` (the resolution against git's own merge with its
  conflict markers, and the renumbered references to lessons): `9 files
  changed, 65 insertions(+), 70 deletions(-)`.
- docs/state/sme-review.md, the base session's file, in the merge: the
  "Current state" lines of SME-57, SME-58 and SME-59 say that each point
  follows A on `main` with the merge of track/real after `2327578`, and
  the list of points names them.
- On `4d15138` (2026-12-13, 03:59:24Z to 04:06:23Z): `make install` exit
  0, `doctor: ok` (pyrage imports); `python -m specfirst.lessons
  --against origin/main` `219 rows, numbered 1 to 219, and none of the new
  ones is on origin/main`; `python -m specfirst.release check` exit 0;
  `pytest tests/unit/test_release.py tests/unit/test_sources.py
  tests/unit/test_progress.py tests/unit/test_gates.py
  tests/unit/test_reviewlist.py -q` `150 passed in 346.06s`; `make lint`
  `All checks passed!`; `make ascii` `1973 files checked, 0 with
  non-ASCII bytes`.

### The test that failed on the merge

Three gates ran on `4d15138` first, one chain each: issue-43, issue-39
and phmpt-1. Each failed at its unit tests and passed every other check:
`FAILED
tests/unit/test_efficacy.py::test_the_stamp_of_unconfirmed_decisions_is_not_compared_with_the_csr`,
`1 failed, 3659 passed, 109 deselected`. The test is catalog-4b's and
holds ADR-030's decision 1, that no comparison reads the stamp of
unconfirmed decisions, on the comparison of an efficacy grid with the
CSR. On main, `machine.csr.compare` read the titles only; ADR-032 made it
read the footnotes too, and the stamp is a footnote. Neither side failed
alone; the merge did, with no conflict in the text of csr.py or of the
test.

The fix, `71eebd6`:

- src/specfirst/machine/csr.py: the grid's footnotes are compared
  without the stamp (`unconfirmed.without_stamp`, catalog-4b's helper),
  and the module's docstring says so.
- tests/unit/test_efficacy.py: the test put the stamp in the place of the
  grid's footnotes; a build adds it after them (`machine.build`), so the
  test now appends it. With the stamp alone, the grid had no footnote
  left against the CSR's one: a difference made by the test, not by a
  build.
- The plants (R5), each put in the worktree for its run and restored
  after it (`cmp`): the new test on the merge's csr.py fails (`the grid
  has 2 footnotes, the CSR 1`); main's test on the fix fails (`the grid
  has 0 footnotes, the CSR 1`); the new test on the fix: `1 passed`.
  `pytest` of test_efficacy, test_efficacy_5b, test_csr_method,
  test_csr_texts, test_csrparse, test_kit, test_references and
  test_unconfirmed: `263 passed in 121.79s`; `ruff check .` `All checks
  passed!`.
- Lesson 220: after a merge, hold each helper main added for data that
  this work's new code also reads against each reader this work added,
  before the gates start.
- The base session was told of both conflicts and of the fix. The
  reviewer read `71eebd6` and the resolution of kit.py in `4d15138`:
  docs/reports/issue-43.review.md, addendum 4 to pass 7, SIGNED. Its F39
  and F40 are not blocking ("Not done here").

### The gates run again

On `71eebd6`, ten gates, in three chains that ran at once, each gate
under its own slot of the heavy lock ("The gates"):

- the six of `b911b6d` (std-2a, std-2b, std-2d, read-2a, std-2c1,
  catalog-2a): kit.py conflicted, and main changed code they run;
- issue-43 and issue-39, this work's own gates: csr.py changed;
- phmpt-1 and real-6, at the base session's request: their kits are read
  through `parse_kit`. The kit of phmpt-1 carries main's `mask` and
  `keys`; real-6's `specfirst reproduce pharmaverse-generic` reads its
  kit through `reproduce.load_kit`.

Each clone ran the unit suite of `make test` (`pytest -m "not evidence"
-q`, also `ruff check .` and the ASCII check) on `71eebd6`: `3660 passed,
109 deselected`. The clone of issue-43 stands for `make test` on
`71eebd6`.

Of the seven gates of other work packages that ran on `36c343a`, the
base session asked for those that read a file this work changed
(`git diff --stat 2327578 71eebd6 -- src`: cli.py, compile/versions.py,
gates.py, kit.py, machine/accepted.py, machine/build.py, machine/csr.py,
machine/csrparse.py, machine/references.py; also kits/cdiscpilot01/).
There this work's code meets main's new code in
src/specfirst/machine/build.py (the stamp in `build`), grid.py,
separation.py and src/specfirst/reproduce.py, with no gate between
them. Six of them were run again on `71eebd6`. real-5b, real-3,
issue-29 and real-5a ran while std-2a to std-2d ran, each started only
in a slot that those gates did not need; real-3a and issue-31 ran after
std-2d ended, with the base session's go-ahead:

- real-5a and real-5b: `specfirst check cdiscpilot01` and the check
  "efficacy" compare the efficacy grids with the CSR
  (`machine.build.display_checks`, `machine.csr.compare`, both changed
  here) on grids that main's `machine.build.build` makes.
- real-3, real-3a and issue-31: `specfirst check cdiscpilot01`, its
  parts "trace" and "grids" (`display_checks`), on the kit of this work's
  kit.yaml through `parse_kit`.
- issue-29: `specfirst check cdiscpilot01 --twice` (P1, main's
  `build`) on this work's kit.yaml through `parse_kit`, then the
  recomputation of that build.

Not run again:

- issue-32: it reads src/specfirst/kit.py only through `kit.load_kit`,
  for one file's entry of the kit (tests/survival/test_survival_pilot.py,
  lines 151 and 304). It does not build or check the kit, so main's
  changes to `machine.build`, grid.py, separation.py and reproduce.py do
  not reach this work's code there. The merged `Kit(...)` call is run
  by each of the ten gates above, and by tests/unit/test_kit.py and
  test_references.py in their unit suites.

## The gates

`scripts/clean_clone_gate.sh <wp> "" <commit>`: each gate on a fresh full
clone of the commit, with a fresh install and fetch, under a slot of the
heavy lock; one at a time. Every gate log names its commit and `(clean)`.
The logs are the clones' build/gates/<wp>/, copied to
build/gates/<wp>/clone/ of the worktree (not committed).

| Gate | Commit | Ended (UTC) | Exit | Checks |
| --- | --- | --- | --- | --- |
| issue-43 | `36c343a` | 2026-12-10 05:14 | 0 | 15 of 15 PASS; unit tests `2783 passed, 99 deselected`; texts: 5 outputs, 42 texts, accepted by entry `footnote_reworded` 10, `same_analysis_set` 5; planted defects `116 passed` |
| issue-39 | `36c343a` | 2026-12-10 05:55 | 0 | 11 of 11 PASS; references and method class; planted defects `116 passed` |
| issue-32 | `36c343a` | 2026-12-11 06:39 | 0 | 11 of 11 PASS |
| real-5b | `36c343a` | 2026-12-11 08:45 | 0 | 19 of 19 PASS |
| real-5a | `36c343a` | 2026-12-11 09:21 | 0 | 18 of 18 PASS |
| real-3 | `36c343a` | 2026-12-11 09:59 | 0 | 19 of 19 PASS |
| real-3a | `36c343a` | 2026-12-11 10:55 | 0 | 16 of 16 PASS |
| issue-29 | `36c343a` | 2026-12-11 11:54 | 0 | 12 of 12 PASS |
| issue-31 | `36c343a` | 2026-12-11 12:29 | 0 | 14 of 14 PASS |
| std-2a | `b911b6d` | 2026-12-11 18:39 | 0 | 11 of 11 PASS; unit tests `3096 passed, 99 deselected`; by result; planted defects `9 passed` |
| std-2b | `b911b6d` | 2026-12-11 20:25 | 0 | 9 of 9 PASS; unit tests `3096 passed, 99 deselected`; rebuild, P1 of the diff; planted defects `9 passed` |
| std-2d | `b911b6d` | 2026-12-12 05:26 | 0 | 11 of 11 PASS; unit tests `3096 passed, 99 deselected`; matrix, reproducible; planted defects `4 passed` |
| read-2a | `b911b6d` | 2026-12-12 07:27 | 0 | 19 of 19 PASS; unit tests `3096 passed, 99 deselected`; arm R, stub reader and kept dry run |
| std-2c1 | `b911b6d` | 2026-12-12 07:57 | 0 | 19 of 19 PASS; unit tests `3096 passed, 99 deselected`; frozen, layout v0 |
| catalog-2a | `b911b6d` | 2026-12-12 08:27 | 0 | 17 of 17 PASS; unit tests `3096 passed, 99 deselected`; frozen, migration, backlog |
| phmpt-1 | `4d15138` | 2026-12-13 04:54 | 1 | unit tests FAIL, `1 failed, 3659 passed, 109 deselected` ("The test that failed on the merge"); the other 9 PASS |
| issue-39 | `4d15138` | 2026-12-13 04:55 | 1 | unit tests FAIL, the same test; the other 10 PASS |
| issue-43 | `4d15138` | 2026-12-13 04:56 | 1 | unit tests FAIL, the same test; the other 14 PASS |
| phmpt-1 | `71eebd6` | 2026-12-13 05:51 | 0 | 10 of 10 PASS; unit tests `3660 passed, 109 deselected`; reproduce, P1; planted defects `10 passed` |
| issue-39 | `71eebd6` | 2026-12-13 05:53 | 0 | 11 of 11 PASS; unit tests `3660 passed, 109 deselected`; references and method class; planted defects `116 passed` |
| issue-43 | `71eebd6` | 2026-12-13 05:53 | 0 | 15 of 15 PASS; unit tests `3660 passed, 109 deselected`; completeness 5 pages, 0 problems; texts: 5 outputs, 42 texts, accepted by entry `footnote_reworded` 10, `same_analysis_set` 5; planted defects `116 passed` |
| read-2a | `71eebd6` | 2026-12-13 06:43 | 0 | 19 of 19 PASS; unit tests `3660 passed, 109 deselected`; arm R, stub reader and kept dry run |
| std-2c1 | `71eebd6` | 2026-12-13 07:33 | 0 | 19 of 19 PASS; unit tests `3660 passed, 109 deselected`; frozen, layout v0 |
| real-6 | `71eebd6` | 2026-12-13 07:34 | 0 | 10 of 10 PASS; unit tests `3660 passed, 109 deselected`; reproduce pharmaverse-generic, P1; planted defects `14 passed` |
| catalog-2a | `71eebd6` | 2026-12-13 08:16 | 0 | 17 of 17 PASS; unit tests `3660 passed, 109 deselected`; frozen, migration, backlog |
| std-2a | `71eebd6` | 2026-12-13 08:59 | 0 | 11 of 11 PASS; unit tests `3660 passed, 109 deselected`; by result; planted defects `9 passed` |
| std-2b | `71eebd6` | 2026-12-13 09:54 | 0 | 9 of 9 PASS; unit tests `3660 passed, 109 deselected`; rebuild, P1 of the diff; planted defects `9 passed` |
| real-5b | `71eebd6` | 2026-12-13 10:30 | 0 | 19 of 19 PASS; unit tests `3660 passed, 109 deselected`; efficacy, E22 hint, CMH; planted defects `116 passed` |
| real-3 | `71eebd6` | 2026-12-13 11:22 | 0 | 19 of 19 PASS; unit tests `3660 passed, 109 deselected`; trace of the grids, grids, recompute, review; planted defects `116 passed` |
| issue-29 | `71eebd6` | 2026-12-13 12:08 | 0 | 12 of 12 PASS; unit tests `3660 passed, 109 deselected`; recompute, independence, export; planted break `6 passed` |
| std-2d | `71eebd6` | 2026-12-13 12:54 | 0 | 11 of 11 PASS; unit tests `3660 passed, 109 deselected`; by result, matrix, reproducible; planted defects `4 passed` |
| real-5a | `71eebd6` | 2026-12-13 12:59 | 0 | 18 of 18 PASS; unit tests `3660 passed, 109 deselected`; grids, efficacy; planted defects `116 passed` |
| real-3a | `71eebd6` | 2026-12-13 13:47 | 0 | 16 of 16 PASS; unit tests `3660 passed, 109 deselected`; trace, grids; planted defects `116 passed` |
| issue-31 | `71eebd6` | 2026-12-13 13:48 | 0 | 14 of 14 PASS; unit tests `3660 passed, 109 deselected`; trace, grids, recompute, review; planted defects `116 passed` |

The first chain on `36c343a` ended during issue-32's install on a hangup
of its WSL shell (no check had run); the second chain ran issue-32 to
issue-31. `36c343a` is the branch before the merges of main `a9f80b1`,
`8f37da8` and `377713d`; the six gates of `b911b6d` ran on the code of
the last merge, its test and F38, with the full unit suite of that code
in "The merge of main 377713d". From `4d15138` the gates ran in three
chains at once, each gate under its own slot; a chain stopped at its
first failure. The three of `4d15138` failed on one test ("The merge of
main 2327578"); the ten of `71eebd6` ran on the fix.

## Lesson numbers

The lessons of issues #43 and #39 were written as 107 to 120. At the
merge with main `a257938` they became 149 to 162 (plus 42), at the merge
with main `4c86b7c` (issue #32's lessons 149 to 154) 155 to 168 (plus
6), and at the merge with main `a9f80b1` (catalog-4a; main's lessons up
to 173) 174 to 187 (plus 19), and at the merge with main `377713d`
(score-parts' lessons 174 to 179) 180 to 193 (plus 6), and at the
merge with main `7d59929` (read-3a's lessons 180 to 182) 183 to 196
(plus 3), and at the merge with main `2327578` (main's lessons up to
203) 204 to 217 (plus 21), with their references in ADR-032, this
report, docs/state/real.md and the comments of
src/specfirst/machine/accepted.py. Lesson 218 (the merge of `377713d`,
F38; written as 194, then 197) and lesson 219 (CI's two cases on the
first push, issue-39.md; written as 198) are new, and so is lesson 220
(the test that failed on the merge of `2327578`). The review files keep
the numbers they had when written: 107 to 120 in passes 1 to 7, 149 to 162 in the addendum to
pass 7; addendum 2 of pass 7 checked this renumbering, with the old and
the new numbers side by side.

## Not done here

- The arm map from `design.arms` (BACKLOG `i43.arm-map`), waiting for
  catalog-4's part 4c.
- A word in the wrong field of a parsed grid is not caught by the
  completeness check; a word moved into `header` or `source` is caught by
  nothing, and a word moved into another compared field only when it
  changes a fact (above). Holding the place of every word would need a
  second parse of the page; the pilot's five grids were held against
  their pages by the reviewer of issue #39 (the sign-offs, role
  `reviewer`).
- The old wording of the comma, "a first group that is not 0", stays in
  the name of a unit test of tests/unit/test_accepted.py, in the frozen
  header of `standard/accepted@1/accepted.yaml` and in ADR-032's
  amendments after the fifth review pass. The code joins groups of three
  only after a first group that does not begin with 0 ("012,500" is 12, a
  comma and 500). The old wording claims more numbers joined than the code
  joins, so its error falls on the side of `differs`, never of `accepted`
  (review of issue #43, the addendum to pass 7, F37, not blocking). The
  frozen header changes only with `accepted@2`; the test's name and the
  approved ADR text stay with it.
- `machine.build.display_problems` (line 582, through `display_checks`;
  the review names it `display_check`) compares the grid of the second
  engine's rows with the whole built grid, the stamp of unconfirmed
  decisions included (review of issue #43, addendum 4 to pass 7, F39,
  not blocking). A build over a
  catalog of record version 2 that adds the stamp would fail there. No
  kit can be stamped yet: every kit is on `catalog@3`, and `catalog@4`
  is a draft. The line came with real-3a and neither the merge of
  `2327578` nor `71eebd6` touched it. A follow-up: compare without the
  stamp (`unconfirmed.without_stamp`, as src/specfirst/machine/grid.py
  line 801 does), with a test of a stamped grid.
- No light unit test holds main's `mask` and `keys` in the resolved
  `Kit(...)` call (the same review, F40, not blocking). Without them,
  tests/unit/test_references.py and test_kit.py still pass; only
  tests/phmpt, which the gate phmpt-1 runs, reads them, and phmpt-1
  passed on `71eebd6`. A follow-up: a unit test of `mask` and
  `keys_of("ADVS")` on the kit of phmpt-1.
