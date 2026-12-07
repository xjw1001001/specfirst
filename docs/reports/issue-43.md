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
  `footnote_reworded`), 13 dose units, 8 analysis sets and 18 methods in its
  vocabularies. It is a version of the standard (ADR-020): frozen, git tree
  `9da4c739c0263deb601116626f8f25bc569ce599`. Another arm, dose, N,
  analysis set, method or number is never accepted.
- On the pilot's five efficacy outputs: 42 texts, 26 identical, 15 accepted
  (`footnote_reworded` 10, `same_analysis_set` 5), 1 differs, with its
  class: footnote [1] of Table 14-3.13, `reference_error`, proof
  `cells_reproduced` (SME-58).
- Completeness: every word of each of the five CSR pages stands in exactly
  one field of the parsed grid (196, 194, 194, 128 and 260 words). A column,
  a line, a footnote or the population line the parser drops fails the
  check, before any comparison.
- The gate issue-43 holds all of it; the planted defects D15 (texts) and
  D16 (completeness) fail on every plant. The gate runs on clean clones are
  in "The gates".

## What the issue asks for, and where it stands

| The issue asks | Where |
| --- | --- |
| A closed catalogue of accepted text differences, versioned with the standard, one rule a script decides per entry | `standard/accepted@1/accepted.yaml`, frozen (ADR-032, decision 1; `standard/versions.yaml`, `versions.PINNED`); the rules are `specfirst.machine.accepted.RULES`, one per entry, and `accepted.load` refuses an entry without its rule and a rule without its entry |
| First entries `arm_code_vs_name`, `same_dose_and_n`, `case_and_punctuation`, `footnote_reworded` | all four, and a fifth, `same_analysis_set`, for the population line (ADR-032, decision 1) |
| The header rule: another dose, N or arm is never accepted | `accepted._NEVER`: per kind, the facts that no entry may change (column: arm, dose, n; footnote: marker, analysis set, method, number; population: analysis set, method, number; title: number) (decision 2) |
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
  more than its display (D15).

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
their own (format 1): they are counted, and not compared. The check holds
words, not places: a word put into the wrong field of the grid is not
caught by it, but by the comparison of that field (a cell, a label, a
text). The issue's example, a Total column dropped, fails it: D16 drops the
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

## Planted defects

`SPECFIRST_STRICT=1 python -m pytest tests/defects -s -q -k "D15 or D16 or D17"`:
the output is added when the run has the shared lock.

## The gates

Added after the clean-clone gates of the final commit.

## Not done here

- The arm map from `design.arms` (BACKLOG `i43.arm-map`), waiting for
  catalog-4's part 4c.
- A word in the wrong field of a parsed grid is caught by the comparison
  of that field, not by the completeness check (above).
