# read-1c The parts of an output, each scored apart: report

Date: 2026-12-07. Branch: `track/score`, from `main` `ba9e1bb`. Issue #50.
Decisions: docs/decisions/ADR-033.md, decisions 5 to 7 (decisions 1 to 4
are read-1b's, issue #38, docs/reports/read-1b.md). ADR-033 was approved
2026-12-07 by the owner's standing answer, through the base session.

## Verdict

Issue #50 holds as it asks. An output has five parts named after the
display sections of ARS v1, each with a verdict, and the output takes the
strictest. Rows pair in two passes, and every build score keeps the counts
of each part. The three cases of its acceptance are planted defects of
`score/defects.py` (W1-footnote, W2-label, W3-numbers); the gate's check
"parts" holds each in its part and in no other, and fails on each plant
(rule R5). On a clean clone of `66a3fe7`, the last commit that changes
code or a test, the gates read-1c, read-1a and read-2a pass. The sweep of
read-1a prints, kit by kit and in its totals, the lines it prints on
`main` (below, "The gate"). A fresh-context review signed in pass 2, and
its condition on the sweep holds. Not covered: a second pass for columns,
the catalogue of accepted differences (issue #43), titles and footnotes
paired in order, the display sections a grid has no place for, and the
round record (issue #47) (below, "What it does not do" and "Limits").

`PLAN.md`, `standard/schemas/` (the grid schema already holds `titles` and
`footnotes`) and every frozen version of the standard are not changed; nor
is `specfirst.machine.grid` or `specfirst.machine.csr` (the compare of a
delivered reference is issue #43's). The four scores of ADR-005 and
`perfect` do not read the parts. They do read the second pass: a row of
gold shown under another label with the same cells counts its cells as
right (`correct`, denominator (a), `lenient`), while `strict`, `perfect`
and the axes stay as they were. So a number of read-1a's sweep that counts
wrong cells can fall where a decision of the rows leaves rows over on both
sides with equal cells (below, "The second pass and the numbers of
read-1a"); what the sweep holds (`perfect` against the matrix, the owner
of every wrong cell and axis) does not move. No model was called and
nothing was spent.

## What issue #50 asks for, and where it is

| Item of the issue | State | Where |
| --- | --- | --- |
| 1. Parts, named after the display sections of ARS v1 | Five parts a grid of version 0 holds: `titles` (the section Title), `column_headers` (with the spanner), `row_labels` (with the indent), `cells`, `footnotes` (the sections Abbreviation and Footnote). Header, Footer, Rowlabel Header and Legend have no place in a grid: the score says so in a line; a field for them is a schema change, not proposed | `src/specfirst/score/parts.py`; `src/specfirst/score/build.py` (`compare_output`, `OutputScore.parts`) |
| 2. A verdict per part; the output takes the strictest | `identical`, `accepted`, `differs`; `accepted` is a plug (`Accept`) for the closed catalogue of #43, connected to nothing yet; an output not produced differs, one that waits as a whole has none | `src/specfirst/score/parts.py` (`Part.verdict`, `strictest`); `OutputScore.verdict`; `tests/unit/test_score_parts.py` |
| 3. Row pairing in two passes | First by section, label and count; then the rows left over in one section, in order, when every counted cell of the gold row has the same text in the candidate's row in the columns both have, there is at least one, and the candidate shows no cell more there (SME-56). Such a pair is one label that differs; its cells count as shared and right. Columns: no second pass (a follow-up, ADR-033 decision 5, limit a) | `src/specfirst/score/build.py` (`second_pass`, `_in_order`); `tests/unit/test_score_parts.py` |
| 4. The score keeps per-part counts | `BuildScore.part_counts()`, `verdicts()`, `part_lines()` in the lines of every build score; the round record (#47) is not this part | `src/specfirst/score/build.py` |
| Acceptance: a changed footnote fails the footnote part only | W1-footnote plants one footnote more (the house's table has no footnote to change); a changed footnote is held on a grid made by hand (`test_a_changed_footnote_fails_the_footnote_part_only`) | `src/specfirst/score/defects.py`; `tests/unit/test_score_parts.py`; below |
| Acceptance: a renamed row label is one label error, not cell errors | W2-label | as above |
| Acceptance: two swapped numbers are cell errors, labels right | W3-numbers | as above |
| Acceptance: each case a planted defect of `score/defects.py` | `PART_DEFECTS`, with its own judge and suite, run by `specfirst score defects` after the twelve defects of section 9.5 | as above; `tests/unit/test_score_hand.py` |

From catalog version 4 a build ends the footnotes of a grid with a stamp,
"Unconfirmed decisions (N): ..." (ADR-030 decision 1, on the branch of
catalog4 and not yet on `main`, where its file still reads "Not approved";
its words as the base session relayed them). It is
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

`specfirst score defects`, in place on `c8f0ddd` under the lock
(2026-12-07), after the twelve defects of section 9.5 ("12 of 12 planted
here; 12 of 12 detected and attributed; 0 silent on these data", as on
`main`). The lines of the twin are those of the visible data but for the
cells of W3, and the line of each plant that says how it is planted is
left out here; the gate log has both:

```
planted defects of the parts on the case hand01, stage C
  control: the gold decisions, through the parser, score 100%, and every part of every output is identical
  W1-footnote: a changed footnote fails the footnote part only
    visible: parts that differ: footnotes; footnotes: differs (0 of 0 identical, 1 more than gold has); 0 of 28 gold cells wrong, strict 1 of 1
    visible: Out_AESUM: footnote 1: 'Percentages are of the subjects of each column.' is shown, and gold does not have it
    detected in the footnotes: yes; in no other part, and attributed to its layer: yes
  W2-label: a renamed row label is one label error, not cell errors
    visible: parts that differ: row labels; row labels: differs (6 of 7 identical, 1 differs); 0 of 28 gold cells wrong, strict 0 of 1
    visible: Out_AESUM: row 2: 'Any adverse event' is shown as 'Any adverse event (reworded)'
    visible: the axis rows owned by layer L7, unit -, decision -
    detected in the row labels: yes; in no other part, and attributed to its layer: yes
  W3-numbers: two swapped numbers are cell errors, with the labels right
    visible: parts that differ: cells; cells: differs (26 of 28 identical, 2 differ); 2 of 28 gold cells wrong, strict 0 of 1
    visible: Out_AESUM: cell cell:Out_AESUM/r2/c2: '1 ( 50.0)' is shown as '2 (100.0)'
    visible: Out_AESUM: cell cell:Out_AESUM/r2/c3: '2 (100.0)' is shown as '1 ( 50.0)'
    visible: 2 cells owned by layer L6, unit -, decision -
    detected in the cells: yes; in no other part, and attributed to its layer: yes
planted defects of the parts on hand01: 3 of 3 planted, detected in their part and in no other
```

W1 is a footnote more: the house table of open-default@3 has no footnote
to change, so a changed footnote is held on a grid made by hand
(`tests/unit/test_score_parts.py`). Its output stays strict (1 of 1): the
four scores do not read the parts (ADR-033, decision 6). W2 pairs the
reworded row in the second pass, so no cell is wrong; the output is not
strict, because the axis of rows is still compared by key, and that axis
is owned by the layout (L7). The gate's check "parts" runs the three and
holds that each is seen in its part and in no other.

## The pilot, report only

`specfirst score pilot`, in place on `c8f0ddd` under the lock
(2026-12-07): arm S (the house standard alone) on the reference ADaM of
CDISCPILOT01, against the results CDISC's ARS example embeds for its
adverse event summary. The lines of the cells and of the trace are those of
`main`; the parts are new:

```
  reference ADaM: cells correct: 15 of 15 gold cells of the rows that gold and the candidate both have
  reference ADaM: cells correct: 15 of 27 gold cells of the outputs produced
  reference ADaM: whole output, strict: 0 of 1 outputs in gold (both axes equal and every cell equal)
  reference ADaM: parts: titles: differs (0 of 3 identical, 3 differ); column headers: identical (3 of 3 identical); row labels: differs (1 of 9 identical, 8 differ); cells: differs (15 of 27 identical, 12 differ); footnotes: differs (0 of 2 identical, 2 differ)
  reference ADaM: verdict by output: identical 0, accepted 0, differs 1, of 1 outputs in gold (an output takes the strictest verdict of its parts); Out_AESUM differs by its titles, row labels, cells, footnotes
  reference ADaM: Out_AESUM, titles: title 1: 'Table 14.3.1.<x>.<y>' is shown as 'Summary of Treatment-Emergent Adverse Events'
  reference ADaM: Out_AESUM, titles: title 2: 'Overall Summary of Treatment-Emergent Adverse Events' is shown as 'Safety Population'
  reference ADaM: Out_AESUM, titles: title 3: 'Safety Population' is not shown
  reference ADaM: Out_AESUM, row labels: row 2: 'Any adverse event' is indented by 1 and shown indented by 0
  reference ADaM: Out_AESUM, row labels: row 3: 'Related adverse event' is not shown
  reference ADaM: Out_AESUM, row labels: row 4: 'Serious adverse event' is indented by 1 and shown indented by 0
  reference ADaM: Out_AESUM, row labels: row 5: 'Serious related adverse event' is not shown
  reference ADaM: Out_AESUM, row labels: row 6: 'Fatal adverse event' is indented by 1 and shown indented by 0
  reference ADaM: Out_AESUM, row labels: row 7: 'Fatal related adverse event' is not shown
  reference ADaM: Out_AESUM, row labels: row 8: 'Adverse event leading to dose modification' is not shown
  reference ADaM: Out_AESUM, row labels: row 9: 'Adverse event leading to discontinuation of study treatment' is indented by 1 and shown indented by 0
  reference ADaM: Out_AESUM, footnotes: footnote 1: 'Note: TEAE=Treatment-Emergent Adverse Events.' is not shown
  reference ADaM: Out_AESUM, footnotes: footnote 2: '[a] Dose Modification includes Dose Reduced; Drug Interrupted in the AE action taken with study treatment.' is not shown
  reference ADaM: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
```

How to read it. The key takes its titles, footnotes and indents from the
kit's layout (ADR-033, Consequences), and arm S shows the house's. The
column headers are the key's. Of the row labels only the header row is
identical: four rows arm S does not build (three read ADAE.RELGR1, which
the reference ADaM lacks; one the house's standard rows leave out), and
four that the layout indents and the house does not. The cells are those
of read-1a: 15 of 27, every cell of the rows both have right. The
footnotes of the layout are not shown: the house table has none. Titles go
by position (decision 6): the key's first title is the number of the
output, so each title of arm S stands one place up and all three differ,
though arm S shows "Safety Population". Case P1 of
`tests/score/test_score_pilot.py` holds these counts.

## The second pass and the numbers of read-1a

The second pass pairs only rows that are left over after the first, and
only when their cells agree. Where a candidate differs from gold by a
decision of the rows (`tfl.ae.summary.rows`, `stated_rows` against
`standard_rows`), each side can keep rows the other lacks, and two such
rows whose cells are all zero pair (limit (b) of ADR-033 decision 5): the
review's probe on such a pair counted 15 of 21 cells right where the first
pass alone counted 12, and printed "'Discontinuation' is shown as 'Fatal
related'". The output still differs by its row labels, is not strict, and
its axis of rows is owned by that decision. So the sweep of read-1a holds
what it held, and the counts it prints of wrong cells and axes may fall:
the gate read-1a on a clean clone of the final commit prints them, set
against the gate log of `main` before this change (below).

The attribution proves a claim by building the candidate again with the
claimed decisions at gold. It read a cell by the row key of gold, where
the scorer now pairs a reworded row: in the sweep of pairs a cell could be
owned by both decisions where the sweep wants one (the review, F2). The
attribution now follows the row the second pass pairs
(`attribute._Runs.cell`; `test_a_claim_of_the_attribution_holds_where_the_scorer_pairs_the_row`).

The whole unit suite, with the hand-derived numbers of read-1a (21 wrong
cells on an axis of columns owned by the data behind it), passed in place
on `c8f0ddd`, the fixes of the review's pass 1: `1883 passed, 60
deselected in 3152.25s` (`python -m pytest -m "not evidence" -q -p
no:cacheprovider` under the lock, 2026-12-07); the evidence tests of the
scorer, `SPECFIRST_STRICT=1 pytest tests/score -m evidence -s -q`: `4
passed`.

## The gate

`scripts/clean_clone_gate.sh read-1c` on a clean clone of `66a3fe7`, the
last commit of this branch that changes code or a test (the commits after
it change documents only): `GATE read-1c: PASS`, 12 of 12 checks
(docs/reports/read-1c.gate.log, 2026-12-08). The unit tests, `pytest -m
"not evidence" -q`: `2195 passed, 77 deselected in 942.27s (0:15:42)`;
this count replaces the in-place run of `c8f0ddd` above. The end of
"planted defects" and of "parts":

```
planted defects on hand01: 14 entries for the twelve defects of section 9.5 (two are planted in two ways); 2 do not apply to the slice; 12 of 12 planted here; 12 of 12 detected and attributed; 0 silent on these data
every defect that applies is planted on HAND01, detected and attributed: yes
-- PASS planted defects (19.5 s)
...
planted defects of the parts on hand01: 3 of 3 planted, detected in their part and in no other
  W2-label by the first pass alone, visible: 4 gold cells wrong, 1 rows of gold not shown, 1 rows more than gold has
  W2-label by the first pass alone, twin: 4 gold cells wrong, 1 rows of gold not shown, 1 rows more than gold has
every defect of the parts is planted on HAND01 and shows in its part and in no other: yes; without the second pass the reworded label reads as a row that is missing, a row more and wrong cells: yes
-- PASS parts (5.6 s)
```

The lines of each plant on the visible data and the twin are those quoted
above ("The planted defects of the parts on HAND01"), with the twin's own
two cells of W3. "pilot" prints the lines of the parts quoted above, and
"pilot tests" (`SPECFIRST_STRICT=1 pytest tests/score -s -q`): `4 passed
in 5.33s`.

The gate read-1a on a clean clone of `66a3fe7`: `GATE read-1a: PASS`, 14
of 14 checks (docs/reports/read-1c.read-1a.gate.log, 2026-12-08). It is
set against the last log of that gate on `main`,
docs/reports/std-2d.read-1a.gate.log, check by check, by
docs/reports/read-1b.compare.sh, which reads the two text files and masks
times and temporary folders; its output for every gate of this part is
docs/reports/read-1b.compare.log:

```
$ bash docs/reports/read-1b.compare.sh docs/reports/std-2d.read-1a.gate.log docs/reports/read-1c.read-1a.gate.log
checks: old 14, new 14; only old: []; only new: []
environment: lines old 16, new 18; only old 0, only new 2
pins: lines old 21, new 21; only old 0, only new 0
lint: lines old 4, new 4; only old 0, only new 0
unit tests: lines old 30, new 35; only old 19, only new 24
hand-made study: lines old 21, new 21; only old 0, only new 0
separation: lines old 28, new 28; only old 0, only new 0
parser control: lines old 14, new 14; only old 0, only new 0
standard alone: lines old 93, new 117; only old 0, only new 24
    +  visible: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
    +  visible: parts: titles: identical (2 of 2 identical); column headers: differs (3 of 4 identical, 1 differs); row labels: differs (5 of 7 identical, 2 differ); cells: differs (15 of 22 identical, 7 differ); footnotes: identical 
    +  visible: verdict by output: identical 0, accepted 0, differs 1, of 1 outputs in gold (an output takes the strictest verdict of its parts); Out_AESUM differs by its column headers, row labels, cells
    +  visible: Out_AESUM, column headers: column 4: 'Total' is not shown
    +  visible: Out_AESUM, row labels: row 3: 'Related adverse event' is not shown
    +  visible: Out_AESUM, row labels: row 5: 'Serious related adverse event' is not shown
planted defects: lines old 88, new 88; only old 0, only new 0
pilot: lines old 48, new 64; only old 0, only new 16
    +  reference ADaM: parts: titles: differs (0 of 3 identical, 3 differ); column headers: identical (3 of 3 identical); row labels: differs (1 of 9 identical, 8 differ); cells: differs (15 of 27 identical, 12 differ); footnotes: dif
    +  reference ADaM: verdict by output: identical 0, accepted 0, differs 1, of 1 outputs in gold (an output takes the strictest verdict of its parts); Out_AESUM differs by its titles, row labels, cells, footnotes
    +  reference ADaM: Out_AESUM, titles: title 1: 'Table 14.3.1.<x>.<y>' is shown as 'Summary of Treatment-Emergent Adverse Events'
    +  reference ADaM: Out_AESUM, titles: title 2: 'Overall Summary of Treatment-Emergent Adverse Events' is shown as 'Safety Population'
    +  reference ADaM: Out_AESUM, titles: title 3: 'Safety Population' is not shown
    +  reference ADaM: Out_AESUM, row labels: row 2: 'Any adverse event' is indented by 1 and shown indented by 0
pilot tests: lines old 5, new 5; only old 0, only new 0
kits of gen-2a: lines old 253, new 253; only old 0, only new 0
cache untouched: lines old 21, new 21; only old 0, only new 0
ASCII: lines old 19, new 19; only old 4, only new 4
```

No check loses a line. "standard alone" adds, to each of its four build
scores of HAND01, the line of the plan and those of the parts (24 lines in
all), and "pilot" adds the 16 lines of the parts quoted above: the report
of arm S on the pilot differs from `main`'s by the lines of the parts
only. "kits of gen-2a" prints its 253 lines as on `main`: every line of
the ten kits, the two sweeps of each kit among them, and the totals of the
sweeps, which read in both logs:

```
sweep of the matrices: 323 other values, each as the one wrong decision of a candidate: 247 shown on the twin, 0 on the visible data only, 76 silent; 2506 wrong cells and axes owned by the changed decision at its layer; the cells of the twin counted against the matrix for 266 values
sweep of pairs: 120 candidates with two wrong decisions: 3159 wrong cells and axes; 2413 owned by the one decision that changes them alone, 746 by both, 0 by one of the two where neither does alone
problems of the sweeps: 0
```

No kit of gen-2a has a pair of the second pass that moves a printed
count, so there is no difference to trace and no problem of the sweeps:
the condition of the review's pass 2 holds.

The gate read-2a, which scores its arms with this scorer (ADR-033,
Consequences), on a clean clone of `66a3fe7`: `GATE read-2a: PASS`, 19 of
19 checks (docs/reports/read-1b.read-2a.gate.log, 2026-12-09). Against
`main`'s last log of it, docs/reports/read-2c.merged.read-2a.gate.log (in
docs/reports/read-1b.compare.log), no check loses a line; the build scores
of arm S, arm C, the stub reader and the kept dry run add the lines of the
plan and of the parts (16, 8, 8 and 8 lines). "arm R, kept dry run" finds
the kept run "the same on every bound part (ADR-017)" and passes; its
build score, the cells and the strict and lenient lines as on `main`:

```
      visible: valid: yes
      visible: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
      visible: produced: 1 of 1 outputs in gold
      ...
      visible: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
      visible: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
      visible: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
      visible: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
```

The twin's lines are the same (lines 458 to 468 of the log).

## What it does not do

- No second pass for columns: a column whose header is worded another way
  is a column that is missing and its cells are wrong (ADR-033, decision
  5, limit a). A follow-up.
- No catalogue of accepted differences: issue #43 builds it; an adapter
  maps titles to its kind `title`, footnotes to `footnote` and column
  headers to `column` once it is on `main`.
- Titles and footnotes go by position (ADR-033, decision 6): a candidate
  that leaves out one line differs at every line after it. On the pilot
  all three titles differ, though arm S shows the key's third. Pairing
  lines in order, as the second pass pairs rows, is a follow-up.
- No change of the grid schema for Header, Footer, Rowlabel Header,
  Legend.
- No round record (issue #47).

## The review

docs/reports/read-1c.review.md, by a fresh context. Pass 1 (on `b339de6`)
did not sign: F1, the report said the sweep of a generated kit reads as
before, where rows of zeros left on both sides may pair; F2, the
attribution read a cell by the row key of gold where the scorer pairs a
reworded row; and six notes (F3 to F8). The fixes are `c8f0ddd`. Pass 2
(on `c8f0ddd`) signed: F1 to F5 and F8 fixed, F6 fixed in part (ADR-030's
status, then mended in `14b22e0`), F7 (the state file) at the merge. It
does not cover the pending sections, and it lapses if the gate read-1a
shows a difference of the sweep that is not traced to a relabelled row, or
any problem of the sweep. Neither happened: the sweep prints on a clean
clone of `66a3fe7` what it prints on `main`, with no problem (above, "The
gate"). The merges of main `d55fd4e` (std-3) and `790cfc5` (read-2c)
were checked by the review of read-1b, pass 3: every file git merged
holds the changes of both sides.

## For the owner

Nothing to approve beyond ADR-033, approved 2026-12-07 by the owner's
standing answer, through the base session. For the review of a subject matter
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
- The sections Abbreviation and Footnote are one list: a text moved from
  one to the other is not seen.
- The header row of a grid (the counts under the column headers) is one
  row label among the others.
- A reworded row whose label stands twice in its section is not paired
  (limit (d) of ADR-033 decision 5).
