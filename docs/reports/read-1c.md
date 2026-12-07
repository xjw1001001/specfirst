# read-1c The parts of an output, each scored apart: report

Date: 2026-12-07. Branch: `track/score`, from `main` `ba9e1bb`. Issue #50.
Decisions: docs/decisions/ADR-033.md, decisions 5 to 7 (decisions 1 to 4
are read-1b's, issue #38, docs/reports/read-1b.md). ADR-033: PENDING-APPROVAL
(sent to the base session under the owner's standing answer of 2026-12-07).

## Verdict

PENDING-VERDICT

`PLAN.md`, `standard/schemas/` (the grid schema already holds `titles` and
`footnotes`) and every frozen version of the standard are not changed; nor
is `specfirst.machine.grid` or `specfirst.machine.csr` (the compare of a
delivered reference is issue #43's). The four scores of ADR-005 and
`perfect` do not read the parts, so the sweep of a generated kit's matrix,
the planted defects of section 9.5 and the kept dry run of read-2a are
read as before. No model was called and nothing was spent.

## What issue #50 asks for, and where it is

| Item of the issue | State | Where |
| --- | --- | --- |
| 1. Parts, named after the display sections of ARS v1 | Five parts a grid of version 0 holds: `titles` (the section Title), `column_headers` (with the spanner), `row_labels` (with the indent), `cells`, `footnotes` (the sections Abbreviation and Footnote). Header, Footer, Rowlabel Header and Legend have no place in a grid: the score says so in a line; a field for them is a schema change, not proposed | `src/specfirst/score/parts.py`; `src/specfirst/score/build.py` (`compare_output`, `OutputScore.parts`) |
| 2. A verdict per part; the output takes the strictest | `identical`, `accepted`, `differs`; `accepted` is a plug (`Accept`) for the closed catalogue of #43, connected to nothing yet; an output not produced differs, one that waits as a whole has none | `src/specfirst/score/parts.py` (`Part.verdict`, `strictest`); `OutputScore.verdict`; `tests/unit/test_score_parts.py` |
| 3. Row pairing in two passes | First by section, label and count; then the rows left over in one section, in order, when every counted cell of the gold row has the same text in the candidate's row in the columns both have, there is at least one, and the candidate shows no cell more there (SME-56). Such a pair is one label that differs; its cells count as shared and right. Columns: no second pass (a follow-up, ADR-033 decision 5, limit a) | `src/specfirst/score/build.py` (`second_pass`, `_in_order`); `tests/unit/test_score_parts.py` |
| 4. The score keeps per-part counts | `BuildScore.part_counts()`, `verdicts()`, `part_lines()` in the lines of every build score; the round record (#47) is not this part | `src/specfirst/score/build.py` |
| Acceptance: a changed footnote fails the footnote part only | W1-footnote | `src/specfirst/score/defects.py`; below |
| Acceptance: a renamed row label is one label error, not cell errors | W2-label | as above |
| Acceptance: two swapped numbers are cell errors, labels right | W3-numbers | as above |
| Acceptance: each case a planted defect of `score/defects.py` | `PART_DEFECTS`, with its own judge and suite, run by `specfirst score defects` after the twelve defects of section 9.5 | as above; `tests/unit/test_score_hand.py` |

From catalog version 4 a build ends the footnotes of a grid with a stamp,
"Unconfirmed decisions (N): ..." (catalog4, ADR-030 decision 1). It is
left out on both sides when footnotes are compared (`parts.without_stamp`);
the same line anywhere but last is a footnote like another. Nothing
scored today has it.

Gate: `specfirst gate read-1c` (`src/specfirst/gates.py`): environment,
pins, lint, unit tests, hand-made study, parser control, planted defects,
parts, pilot, pilot tests, cache untouched, ASCII.

## The issue's example, worked by hand

Gold prints "Any treatment-emergent adverse event", a candidate "Any TEAE"
with every cell right. In `tests/unit/test_score_parts.py`, on a grid of
three columns: before the second pass (`compare_output(...,
pair_again=False)`, the scorer of read-1a) the row is one missing and one
more, and its 3 cells are wrong; with it, row labels 1 differs, cells 9 of
9 identical, the output differs by its row labels, and no cell is wrong.
The output is not strict (`rows_equal` is still key equality) and its
cells count as right in `correct` and `lenient`.

## The planted defects of the parts on HAND01

PENDING-PARTS

## The pilot, report only

PENDING-PILOT

## The second pass and the numbers of read-1a

The second pass pairs only rows that are left over after the first, and
only when their cells agree; a generated kit's gold and a candidate built
by the same code name their rows alike, so the first pass pairs them. The
full unit suite, with the hand-derived numbers of read-1a (21 wrong cells
on an axis of columns owned by the data behind it; the sweep's counts),
passed unchanged: `1877 passed, 60 deselected` in place
(2026-12-07, before the commit). The gate read-1a on a clean clone of the
final commit runs the ten kits of gen-2a and the sweep again (below).

## The gate

PENDING-GATE

## What it does not do

- No second pass for columns: a column whose header is worded another way
  is a column that is missing and its cells are wrong (ADR-033, decision
  5, limit a). A follow-up.
- No catalogue of accepted differences: issue #43 builds it; an adapter
  maps titles to its kind `title`, footnotes to `footnote` and column
  headers to `column` once it is on `main`.
- No change of the grid schema for Header, Footer, Rowlabel Header,
  Legend.
- No round record (issue #47).

## The review

PENDING-REVIEW

## For the owner

Nothing to approve beyond ADR-033. For the review of a subject matter
expert, per recommendation until then: SME-56 (a row with another label
and the same cells is the same row, with its limit (b) of ADR-033
decision 5: two rows that are not the same row and have the same cells,
two rows of zeros, pair when each is left over in the same section; the
output still differs, by its row labels).

## Limits

- A row of zeros, or any row whose cells equal another row's, may pair by
  its cells with a row of another meaning, left over in the same section
  and in the same order.
- Titles and footnotes pair by position: a footnote inserted first makes
  every later footnote differ.
