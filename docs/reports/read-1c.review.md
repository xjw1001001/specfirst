# read-1c: review (rule R7)

- Package: read-1c (issue #50, ADR-033 decisions 5 to 7), track score
- Commits reviewed: `b339de6` against `ba9e1bb` (main). `git diff --stat
  ba9e1bb b339de6`: 27 files, 3110 insertions, 67 deletions. The commit
  holds read-1b (issue #38, reviewed apart) and read-1c; this review covers
  read-1c: src/specfirst/score/parts.py (new, 186 lines), the parts and the
  second pass of src/specfirst/score/build.py, `PART_DEFECTS`,
  `_footnote`, `_label`, `_judge_part`, `first_pass_alone` and
  `part_suite` of src/specfirst/score/defects.py, `Case.accept` of
  scorer.py, the key grid and the lines of score/pilot.py, `specfirst score
  defects` (command.py), `part_defects` (score/gate.py), the gate read-1c
  (gates.py), tests/unit/test_score_parts.py (new, 365 lines), the section
  "the plan and the parts of an output" of tests/unit/test_score_hand.py,
  docs/reports/read-1c.md, ADR-033 decisions 5 to 7 and the read-1c lines
  of docs/state/read.md, docs/lessons.md (93) and CLAUDE.md.
- Reviewer: a fresh context
- Date: 2026-12-07

## What I checked and how

- Read CLAUDE.md, docs/reports/read-1c.md, docs/decisions/ADR-033.md in
  full, issue #50 (`gh issue view 50 --repo xjw1001001/specfirst`,
  read-only), ADR-005 decision 4, ADR-008 decision 2, ADR-014 as the code
  uses it (`axes_without`, `pending`), PLAN.md section 9.5 and rule R5, and
  the form of docs/reports/std-2d.review.md.
- Read line by line: parts.py; build.py `table_of`, `OutputScore`
  (`relabelled_rows`, `parts`, `verdict`, `differing`), `_in_order`,
  `second_pass`, `_row_labels`, `_column_headers`, `compare_output`,
  `BuildScore.part_counts`, `verdicts`, `part_lines`, `lines`, `score`;
  defects.py `_footnote`, `_label`, `PART_DEFECTS`, `_judge_part`, `judge`,
  `run_one`, `first_pass_alone`, `part_suite`, `Outcome.passed`;
  scorer.py `Case.accept` and its one use (scorer.py:206; a grep of src for
  `accept=` finds no other); command.py; score/gate.py `part_defects`;
  gates.py, the gate read-1c (12 checks); pilot.py `key_grid`, `lines`;
  tests/unit/test_score_parts.py (22 tests) and the new tests of
  test_score_hand.py. Then what the change can reach: score/kit.py
  (`_marks`, `sweep`, the pair sweep), score/attribute.py (`_Runs.cell`,
  `_Runs.axis`, `_settle`), gen/display.py and machine/grid.py (where the
  titles and footnotes of a grid come from), gen/decisions.py (`sample`,
  `variants`, `slot_values` of tfl.ae.summary.rows), gen/verify.py
  (`options`, the order of the matrix), standard/catalog@3
  (tfl.ae.summary.rows; the order of the entries), harness/runs.py and
  harness/gate.py (how read-2a's check "arm R" reads a score).
- The stamp. `git show a4c6033:docs/decisions/ADR-030.md` (branch
  track/catalog4, "as proposed, not approved"): the build writes as the
  last footnote "Unconfirmed decisions (N): a, b." and a comparison leaves
  it out. `BUILD_STAMP = "Unconfirmed decisions ("` and `without_stamp`
  (last item only) match it (F6 on the wording).
- One light script, no build, no pytest: probe.py in my scratch folder,
  run as `wsl -d Ubuntu-24.04 -- bash .../review-1c/x.sh` (a fresh shell,
  `. scripts/env.sh` only; no `eval` of specfirst.paths, no pytest, no
  make). It calls `compare_output`, `_in_order` and `score` on grids made
  by hand. What it printed (shortened to the numbers):

```text
1 rows decision, zero rows pair_again=False: correct 12/21, shared 12, wrong 9 ['no_row'], extra_rows 1, relabelled [], lenient False, strict False
1 rows decision, zero rows pair_again=True: correct 15/21, shared 15, wrong 6 ['no_row'], extra_rows 0, relabelled [('Discontinuation', 'Fatal related')], lenient False, strict False
2 longest pairing of [A,B,C] with [b,c,a]: {'B': 'b', 'C': 'c'}
3 repeated label, first reworded pair_again=False: correct 3/9, shared 6, wrong 6 ['differs', 'no_row'], extra_rows 1, relabelled []
3 repeated label, first reworded pair_again=True: correct 3/9, shared 6, wrong 6 ['differs', 'no_row'], extra_rows 1, relabelled []
4 reworded label, one column fewer pair_again=True: correct 4/6, shared 6, wrong 2 ['no_column'], extra_rows 0, relabelled [('Any', 'Any event')]
5 stamp last on gold only: footnotes: identical (1 of 1 identical)
5 stamp first on gold: footnotes: differs (0 of 2 identical, 2 differ)
6 twin: parts: titles: identical (1 of 1 identical); column headers: identical (3 of 3 identical); row labels: differs (4 of 7 identical, 3 differ); cells: differs (15 of 21 identical, 6 differ); footnotes: identical (0 of 0 identical)
6 twin: verdict by output: identical 0, accepted 0, differs 1, of 1 outputs in gold (an output takes the strictest verdict of its parts); O differs by its row labels, cells
6 twin: O, row labels: row 7: 'Discontinuation' is shown as 'Fatal related'
```

  Case 1 is gold `standard_rows` (Any, Related, Serious, Serious related,
  Fatal, Discontinuation) against a candidate with the rows of the
  catalog's sixth example list (Any, Related, Fatal, Fatal related), the
  rows Discontinuation and Fatal related all zeros (F1).
- Hard rules. `git diff --stat ba9e1bb b339de6 -- PLAN.md standard/`
  prints nothing. A loop over the 27 changed files at `b339de6` (`git show
  b339de6:<file>` into the scratch folder; `grep -P '[^\x00-\x7F]'` under
  C.UTF-8 and a grep for CR): no non-ASCII byte, no CR. `git diff --check
  ba9e1bb b339de6`: clean. The added lines hold no e-mail address, token,
  password, key or Windows user path (a grep; its only hits are
  `@pytest.mark.parametrize`). `git ls-files` names no folder called
  reference.
- Not run: pytest, any gate, `specfirst score` (the machine lock; the
  author's queued runs and the gates are the evidence the pending sections
  must show). Every git command was Windows git from the Bash tool; none
  failed (the outage of 18:20 did not touch this review).

What holds, item by item of the brief:

1. Issue #50. Acceptance: a changed footnote fails the footnote part only
   (test_score_parts.py:66-75 on a hand grid: footnotes differ 1 of 2,
   every other part identical, 9 of 9 cells, strict); planted on HAND01 as
   W1, one footnote more (F3), judged with every other part identical, the
   build perfect (test_score_hand.py, `PARTS`: 0 wrong, strict 1). A
   renamed row label is one label error and no cell error (hand grid:
   relabelled 1, 9 of 9 correct, no wrong cell, no row more; HAND01 W2:
   row labels 7, 6 identical, 1 differs, 0 more, 28 of 28 cells, the axis
   `rows` owned by L7 and no decision). Two swapped numbers are cell
   errors with labels right (hand grid: 2 cells differ, reason `differs`;
   W3: 26 of 28, 2 wrong owned by L6, row labels identical). Each case is
   in `PART_DEFECTS` (defects.py:520), run by `part_suite`, by `specfirst
   score defects` after the 9.5 suite (command.py) and by the gate check
   "parts". Proposal items 1 to 3: five parts with `NOT_HELD` printed;
   `Part.verdict` and `strictest` (identical < accepted < differs), the
   output's verdict in `OutputScore.verdict` (not produced: differs;
   waiting: none); rows paired in two passes. Out of scope and said so:
   the column pass (ADR-033 decision 5 limit (a), "What it does not do",
   lesson 149) and the round record (ADR-033 Consequences, the report's
   "What it does not do", docs/state/read.md "Left for later"). Clear
   enough; ADR-033's own "What it does not do" could name #47 too.
2. Rule R5. The judge of the parts fails W2 under the scorer without the
   second pass: test_score_hand.py patches `build.compare_output` to
   `pair_again=False` and asserts "a wording error reads as a number error"
   and not passed (the patch reaches `build.score`, which looks the name
   up at call time). The same plant judged as a defect of the footnotes is
   neither detected nor passed. A plant that cannot be planted fails the
   gate check (test_the_parts_check_fails_when_a_defect_of_the_parts_
   cannot_be_planted; `Outcome.passed` needs `planted`; `part_defects`
   needs the label's outcome). The control must be perfect with every part
   identical, and a broken control stops the suite (tested). The hand
   grids plant each part's difference (titles, spanner, indent, order,
   column header, a cell more, a waiting cell, the stamp first). Gap: F4.
3. The four scores. `rows_equal` and `columns_equal` stay key equality,
   so `strict`, `perfect` (changed only by read-1b's `planning`),
   `produced` and the owners of the axes do not move. `correct`,
   `shared_row_cells` (denominator (a)) and `lenient` change for an output
   with a relabelled row, as decision 5 says. The planted defects of
   section 9.5: none of the fourteen entries changes a row label (S1 arms,
   S2 set, S3 window, S4 denominator, S5 column, S7 rounding, S9 order,
   S10 frozen list, S11 and S12 citations), so their numbers on HAND01 and
   on the kits cannot move by the second pass. read-2a's kept dry run: its
   check "arm R" prints the score as report only (harness/gate.py, "score
   (report only)") and binding.json binds registry entries, not score
   lines, so the new lines of `BuildScore.lines()` change no check. The
   sweep of a generated kit's matrix: F1 and F2.
4. Correctness. `_in_order` is the longest common subsequence over the
   relation `agree`, taken greedily where a pair is optimal (with
   `same[i][j]` true, `best[i][j]` is always `best[i+1][j+1] + 1`), ties
   passed over on the gold side first: deterministic (probe 2: the longest,
   two pairs). `second_pass`: gold rows held (a row whose every cell waits
   is out), candidate rows that are no gold row, columns both have; a row
   pairs when the candidate's cells in shared columns, but those where gold
   has a waiting cell, equal the counted gold cells exactly, and there is
   at least one; per section in the order of first appearance. Waiting
   cells, rows without a counted cell and sections are held by tests. The
   cells of a paired row count as shared and right; a gold cell under a
   column the candidate lacks stays wrong with `no_column` (probe 4).
   `extra_rows` leaves out a paired row; `cells.more` maps a candidate row
   back to gold. Titles and footnotes by position (`texts`); the stamp only
   as the last item (probe 5 and the test). The lines (probe 6) read as
   the module texts say. Limits not named: F5.
5. R8: the pending sections are listed below; one count is told and not
   shown (the unit run, see "For the pending sections").
6. Hard rules: hold (above).

## Findings

### F1 (blocks; docs and evidence): the report says read-1a's numbers are read as before, and on one path of the sweep they are not

Where: docs/reports/read-1c.md:12-18 ("The four scores of ADR-005 and
`perfect` do not read the parts, so the sweep of a generated kit's matrix,
the planted defects of section 9.5 and the kept dry run of read-2a are
read as before") and 62-71 ("a generated kit's gold and a candidate built
by the same code name their rows alike, so the first pass pairs them");
docs/state/read.md:415-416. The code: build.py:359-376 (`compare_output`
counts a relabelled row's cells as shared and right and leaves them out of
`wrong`); score/kit.py:349-352 and 406-430 (the sweep counts
`score.wrong()` as "wrong cells and axes").

What: the four scores do not read the parts, but they do read the second
pass (decision 5): `correct` in all three lines, denominator (a) and
`lenient`. The sweep tries each other value of every decision of a kit's
matrix, and one decision changes which rows the table has:
tfl.ae.summary.rows. A kit's gold is `stated_rows` with any of the six
lists of gen/decisions.py:194-198 (`sample`, decisions.py:257-271, draws
among all stated values), and the sweep's other value is `standard_rows`
(gen/verify.py:217-239, one value per alternative). With a gold list that
holds DOSE_MODIFIED or FATAL_RELATED, gold rows are left over and the
candidate shows rows more, all in one section; a row of zeros (or of the
same counts) on both sides pairs (ADR-033 limit (b)). Probe 1 shows it:
correct 12 to 15 of 21, wrong 9 to 6, rows more 1 to 0, and a note
"'Discontinuation' is shown as 'Fatal related'". So a "wrong cells and
axes" figure of read-1a's sweep (docs/reports/read-1a.md:610-629, and its
total 2,307) drops on any of the ten kits whose gold is such a list and
whose data give such rows; the scores of arms S, R and C on generated kits
can move the same way. The unit suite (1877 passed) does not run the ten
kits, so nothing shown so far says whether one of them is such a kit.
ADR-033 itself claims less (decision 5 says strict and perfect do not
move, which holds; its Consequences name read-1a as a gate the change
touches); the report's two passages claim more than holds.

Why it matters: the report is the record of what read-1c did to read-1a's
numbers; the brief and the ADR's Consequences both make that a question,
and the reason the report gives is wrong for the one decision that changes
rows.

Fix: (1) in the report's Verdict paragraph and in "The second pass and the
numbers of read-1a", and in docs/state/read.md, say what holds: strict,
perfect, produced and the owners of the axes are unchanged; cells correct
and lenient change for an output with a relabelled row; on a generated kit
that can happen under tfl.ae.summary.rows when gold and candidate each
have rows the other lacks (a gold list with DOSE_MODIFIED or
FATAL_RELATED against `standard_rows` in the sweep; any two lists in an
arm R run). (2) Show the evidence (see PENDING-GATE): the sweep lines of
read-1a's gate at the final commit against read-1a.md:610-629, equal or
each difference traced to a relabelled row (kit, value, the rows paired).
Blocks signing until (1) is done; (2) is the condition on PENDING-GATE.

### F2 (does not block, unless the sweep shows it): attribution holds a cell by its gold row key, the scorer by two passes

Where: src/specfirst/score/attribute.py:414-419 (`_Runs.cell`:
`table.cells.get((wrong.row, wrong.column))`) and 421-433 (`_Runs.axis`);
score/kit.py:453-479 (the pair sweep: which decision alone marks a cell,
from the scorer; who owns it, from `_settle` over `_Runs`).

What: a claim is confirmed by rebuilding with some decisions at gold and
looking for the gold cell under its gold row key; the scorer counts the
same cell right when the second pass pairs its row under another label.
Scenario in the pair sweep: the rows decision R alone leaves gold row X
over and pairs it by its cells (its cells are right, unmarked); a module
decision M changes X's counts. With both wrong, X does not pair, its cells
are `no_row`. `_settle`: (R,) does not give the gold text (M still
wrong); (M,) does not either, by `_Runs.cell` (X's key is absent), though
the scorer would count it right; both together do: owner {R, M}, JOINT.
The sweep wants {M} (marked by M alone only: `one_cause`), reports a
problem, and the gate read-1a fails. Before read-1c R alone marked X too
(`both_causes`, {R, M} wanted). On gen-2a's ten kits R is unlikely in the
pair sweep (`PAIR_TABLES = 3` table decisions shown on the twin, in
catalog order, and tfl.ae.summary.rows comes after tfl.output.include,
tfl.population, tfl.columns.arms, tfl.columns.total, tfl.percent.format
and tfl.rounding.rule), so this is latent; the clean-clone gate read-1a
says whether it is.

Fix: name it in ADR-033 decision 5 as a limit (attribution runs its
claims by row key: a cell right only by the second pass is not a cell a
claim can give), or let `_Runs.cell` look the cell up in the row the
second pass pairs. If read-1a's sweep reports a problem at the final
commit, this blocks.

### F3 (note; docs): W1 is one footnote more, not a changed footnote

Where: docs/reports/read-1c.md:28; defects.py:521-525; ADR-033:262-264.

What: the issue's acceptance is "a changed footnote fails the footnote
part only" and "each case is a planted defect of score/defects.py". HAND01's
gold has no footnote (the control: footnotes 0 of 0), so W1 plants one
footnote more, and the changed footnote is held only on a hand grid
(test_score_parts.py:66-75). The ADR and the defect's note say so; the
report's table maps the acceptance to W1 without it. Fix: "W1-footnote
(one footnote more; the changed footnote on a hand grid,
test_score_parts.py)". A case whose gold has a footnote would let a
changed one be planted; not needed now.

### F4 (note; R5): no test tells the longest pairing from the first one found

Where: build.py:211-230 (`_in_order`); test_score_parts.py:141-144.

What: the "crossed" case gives one pair under any non-crossing rule. A
greedy walk that pairs each gold row with the first candidate row that
agrees gives one pair for gold [A, B, C] against [b, c, a]; `_in_order`
gives two (probe 2). The code is right; nothing would fail if it were
replaced by the simpler walk. Fix: that case as a test.

### F5 (note; a limit not named): a reworded row whose label repeats in its section

Where: build.py:105-111 (`_numbered`), 233-268; ADR-033 decision 5,
limits (a) to (c).

What: a row is its section, label and n-th occurrence. When the first of
two rows "n" is reworded, the first pass pairs gold "n" 1 with the
candidate's "n" 1, which is gold's second row: its cells differ; gold's
second row is left with the reworded row, which holds the first row's
cells: no pair. Probe 3: 6 wrong cells with and without the second pass.
Rare in the slice (the summary's labels do not repeat; statistic rows
repeat across sections, not within one), but a reader of decision 5 would
expect the pass to take it. Fix: a limit (d) in ADR-033 and the report.

### F6 (note; docs): the stamp is cited as a fact of catalog version 4

Where: ADR-033:236-239; docs/reports/read-1c.md:33-37; parts.py:40-43;
docs/state/read.md:414-416.

What: "From catalog version 4 a build ends the footnotes ... (catalog4,
ADR-030 decision 1)". ADR-030 is on track/catalog4 only (`a4c6033`, "as
proposed, not approved"), not on main or this branch. Its proposed text
matches `BUILD_STAMP`. Fix: "as ADR-030 proposes (track catalog4, not yet
approved)"; when catalog4 lands, the stamp's words and `BUILD_STAMP` should
come from one place or a test should hold them together.

### F7 (note; handover): a marker the brief did not list

Where: docs/state/read.md:396 (`PENDING-STATE`).

What: the state entry has its own placeholder; it must be filled at the
merge, with the gates and the merge commit, and its "Left for later"
should carry F2 (if named as a limit) and F5.

### F8 (note): small things

1. The header row (section `@header`, label "") is one item of the part
   `row_labels` (HAND01: 7 row labels, 6 rows and the counts under the
   headers). The test says so; the report's figures for the parts should
   say it once.
2. A grid keeps Abbreviation and Footnote in one list, so an abbreviation
   moved among the footnotes, or the reverse, is not seen; the issue's
   "source line" has no part of its own (in a grid it is a footnote).
   Neither is wrong; a sentence in decision 6 would close it.
3. The gate check "parts" shows the first pass by its counts (4 wrong, 1
   row not shown, 1 row more) and does not run the judge on it; the unit
   test does. Enough.

## For the pending sections

- PENDING-PARTS (docs/reports/read-1c.md:56): the output of `specfirst
  score defects` or of the gate check "parts", with its command: the
  control line ("every part of every output is identical"); for each of
  W1, W2, W3 on visible and twin the "shows" line, the notes of its part
  and "detected in the ...: yes; in no other part, and attributed to its
  layer: yes". Expected from the tests: W1 "footnotes: differs (0 of 0
  identical, 1 more than gold has); 0 of 28 gold cells wrong, strict 1 of
  1"; W2 "row labels: differs (6 of 7 identical, 1 differs); 0 of 28 gold
  cells wrong, strict 0 of 1", the axis rows owned by L7 with no decision;
  W3 "cells: differs (26 of 28 identical, 2 differ); 2 of 28 gold cells
  wrong", owned by L6; "3 of 3 planted, detected in their part and in no
  other"; the first-pass lines "W2-label by the first pass alone, visible
  (twin): 4 gold cells wrong, 1 rows of gold not shown, 1 rows more than
  gold has". And the 9.5 suite on HAND01 as before: 12 applicable, each
  passed, 2 do not apply.
- PENDING-PILOT (60): `specfirst score pilot` with its command and the
  lines of the parts. The four scores, the cell table and the two axis
  lines equal those of the last pilot report on main except where the
  report explains a change (the key now carries indents and spanners,
  which move no score). I expect no "equal, under the label" line: every
  key row is crosswalked to a house label (pilot.py `ROWS`) and arm S
  shows no row the key lacks; if one appears, say whether it is a
  rewording or limit (b). The differences of titles, column headers,
  row labels and footnotes listed, each with a word on whether it is the
  house's wording or a scorer problem.
- PENDING-GATE (75): `scripts/clean_clone_gate.sh read-1c` at the final
  commit, its end quoted: GATE PASS, 12 of 12 checks, the unit count, the
  last lines of "planted defects" and "parts" ("yes" and "yes"). The gate
  read-1a on a clean clone of the same commit (the report promises it):
  GATE PASS, the ten kits, and the sweep lines held against
  docs/reports/read-1a.md:610-629, equal or each difference traced (F1);
  "0 problems in both sweeps" (F2). The gate read-2a, which scores its
  arms with this scorer (ADR-033 Consequences): "arm R" passes with the
  kept run untouched. The in-place unit run the report cites ("1877
  passed, 60 deselected") with its command and last line, or replaced by
  the clean clone's (R8: a count told, not shown).
- PENDING-VERDICT (10): the gate statement with the commit and the
  clean-clone ends above; the F1 text.
- PENDING-REVIEW (91): what changed for each finding of this pass, and
  the second pass's signature.
- PENDING-APPROVAL (5): the coordinating session's approval of ADR-033
  with its date, in the ADR's status and in the report; if the approval
  changes decisions 5 to 7, the code and tests follow and are reviewed
  again.
- PENDING-STATE (docs/state/read.md:396): F7.

## Verdict

Not signed (pass 1): F1 (the report says the sweep of a generated kit's
matrix is read as before and that the first pass pairs every row of a
kit's gold and a candidate; a value of tfl.ae.summary.rows makes gold and
candidate each have rows the other lacks, and the second pass then changes
cells correct, lenient and the sweep's count of wrong cells; the text must
say what holds, and the gate read-1a must show the sweep's lines against
read-1a's). F2 blocks only if read-1a's sweep reports a problem at the
final commit. F3 to F8 are notes. The design and the code of decisions 5
to 7 are otherwise right in every case I could construct, the three cases
of the issue are planted defects that fail where they should (R5), and
PLAN.md, standard/ and the frozen versions are untouched.

2026-12-07, reviewer: a fresh context.

## Pass 2

- Commit reviewed: `c8f0ddd` ("read-1b, read-1c: the findings of review
  pass 1; ADR-033 approved"), against `b339de6`. `git diff --stat b339de6
  c8f0ddd`: 18 files, 1058 insertions, 60 deletions, most of them the two
  review files. Of read-1c: src/specfirst/score/attribute.py (28 lines),
  tests/unit/test_score_parts.py (42), docs/decisions/ADR-033.md (32),
  docs/reports/read-1c.md (62), docs/state/read.md (6). The rest is
  read-1b's (cli.py, kit.py, edit/rebuild.py, gen/separate.py,
  harness/pilot.py, score/pilot.py, score/scorer.py and their tests); I
  read it for side effects on read-1c and found none: it touches no part of
  the build score, the parts or the attribution. HEAD of the worktree is
  `c8f0ddd`, `git status` clean (the pass-1 text above is the committed
  one).
- Reviewer: the same context as pass 1 (asked to check its own findings)
- Date: 2026-12-07

### What I checked and how

- `git diff b339de6 c8f0ddd` in full for the read-1c files, and the
  read-1b code files for side effects.
- ADR-033 against the base session's approval. The approved text is said
  to be SHA-256 `433aab9164af1cbb...`, 343 lines; the committed ADR is 346
  lines. Taking out the two lines "Approved 2026-12-07 ... through the base
  session." of the status and putting back the old first paragraph of "For
  the owner" ("Nothing to approve: ...") gives 343 lines and SHA-256
  `433aab9164af1cbb`. So the committed ADR is the approved text plus the
  record of the approval, nothing else.
- One light script, no pytest and no build (pass2.py in my scratch folder,
  run in a fresh `wsl -d Ubuntu-24.04 -- bash x2.sh` shell with `.
  scripts/env.sh` only; no `eval` of specfirst.paths). It loads
  tests/unit/test_score_parts.py as a module and calls each test function
  (none takes a fixture, so no conftest is needed); then it calls the F2
  test again with `attribute` replaced by the attribute.py of `b339de6`
  (`git show b339de6:src/specfirst/score/attribute.py` into the scratch
  folder); then a greedy pairing on the F4 case. It printed:

```text
test_score_parts.py as plain functions: 24 of 24 passed
on the attribute.py of b339de6 the F2 test: FAILS, as it should: relabelled
greedy on [A,B,C] / [b,c,a]: {'A': 'a'}
```

- The baseline the report now names for the sweep:
  `git show ba9e1bb:docs/reports/std-2d.read-1a.gate.log` (the gate
  read-1a on a clean clone of `7c9de22`, "GATE read-1a: PASS"). Its ten
  kits' sweep lines are at 401-591, and the totals at 611-612: "2506 wrong
  cells and axes" for the single sweep, "3159" for the pairs, 0 problems.
  That is a better baseline than read-1a.md:610-629, which pass 1 named:
  the kits have changed since read-1a.
- ADR-030's status. `git show track/catalog4:docs/decisions/ADR-030.md`
  (`f7eb999`) and `origin/track/catalog4` (`a4c6033`) both still read
  "proposed ... Not approved"; the stamp's words there match `BUILD_STAMP`.
- Hard rules for the fix commit: the 18 files at `c8f0ddd` have no
  non-ASCII byte and no CR (the same loop as in pass 1); `git diff --check
  b339de6 c8f0ddd` is clean; the added lines hold no e-mail address, token,
  password or Windows user path (the grep's only hits are review text that
  names the patterns); `git diff --stat b339de6 c8f0ddd -- PLAN.md
  standard/` is empty.
- Not run: pytest, a gate, `specfirst score`. The author's check job and
  the clean-clone gates are queued; I did not read their logs.

### The findings of pass 1, one by one

- F1: fixed in the text. read-1c.md's Verdict paragraph (12-24) now says
  the four scores read the second pass (`correct`, denominator (a),
  `lenient` can rise; `strict`, `perfect` and the axes do not move) and
  that a printed count of wrong cells of read-1a's sweep can fall. "The
  second pass and the numbers of read-1a" (70-96) names the path
  (`tfl.ae.summary.rows`, `stated_rows` against `standard_rows`, rows of
  zeros left on both sides, limit (b)) and quotes the probe of pass 1
  rightly (15 of 21 against 12). docs/state/read.md:416-420 says the same.
  No passage claims "read as before" any more (a grep). The evidence is
  for PENDING-GATE (below).
- F2: fixed. `_Runs._table` (attribute.py:396-422) runs `second_pass` on
  each rebuild with the rebuild's own waiting cells taken out, as
  `compare_output` does (`axes_without` for the held rows, the counted
  cells), caches it, and `_Runs.cell` reads the wrong cell at
  `paired.get(wrong.row, wrong.row)`; `_Runs.axis` stays key equality, as
  `rows_equal` does. In the pair-sweep scenario of pass 1, (M,) now holds
  (the rebuild with R still wrong pairs the row by its zeros), so the
  owner is {M}, which is what the sweep wants for a cell marked by M alone.
  In the single sweep and on HAND01 nothing changes: a rebuild with the
  one wrong decision at gold is gold, and no plant of section 9.5 or of
  the parts leaves a cell wrong in a relabelled row. The new test
  (test_score_parts.py: test_a_claim_of_the_attribution_holds_where_the_
  scorer_pairs_the_row) passes on the new code and fails on the old one
  (above): R5 holds. ADR-033 decision 5 says how attribution reads a cell.
- F3: fixed. The report's table says W1 plants one footnote more and
  names the hand-grid test of the changed footnote.
- F4: fixed. test_the_longest_pairing_is_taken_not_the_first_match holds
  `_in_order` and `compare_output` to two pairs where a greedy walk gives
  one (above).
- F5: fixed. Limit (d) in ADR-033 decision 5 and in the report's Limits.
- F6: partly. The report now cites ADR-030 as "approved, on the branch of
  catalog4 and not yet on `main`; its words as the base session relayed
  them". The ADR on that branch (both refs) still says "Not approved", so
  the repository does not bear out "approved"; the words of the stamp
  match. A note (G1), not a block.
- F7: open as before, as expected: docs/state/read.md:396 still holds
  `PENDING-STATE`, to be filled at the merge (below).
- F8: done. The header row as a row label and the one list of Abbreviation
  and Footnote are in the report's Limits; item 3 needed nothing.

### New notes

- G1 (note; docs): read-1c.md:39-42 says ADR-030 is approved; the ADR on
  track/catalog4 says not. Either the catalog4 track records the approval
  in its ADR, or the report says "approved per the base session; the ADR
  on its branch still reads proposed".
- G2 (note; R5): the waiting-cell branch of the new `_Runs._table` (a
  rebuild in which some gold cells wait) has no test of its own; it copies
  the scorer's lines, which tests/unit/test_score_parts.py holds
  (test_a_cell_that_waits_is_left_out_of_the_second_pass). Fine to leave.

### For the pending sections (pass 2)

The list of pass 1 stands, with these changes:

- PENDING-GATE: the sweep lines of the gate read-1a at the final commit
  set against docs/reports/std-2d.read-1a.gate.log of `main` (lines
  401-591; totals 2506 and 3159, "0 problems in both sweeps"): each kit's
  two lines equal, or each difference traced to a relabelled row (kit, the
  value of tfl.ae.summary.rows, the rows paired). The totals of the
  shown, silent and counted values must not change at all (the second pass
  moves no `perfect` and no axis). Any sweep problem, or a gate that does
  not pass, voids this signature.
- PENDING-APPROVAL: done (above).
- PENDING-PARTS, PENDING-PILOT, PENDING-VERDICT, PENDING-REVIEW and
  PENDING-STATE: as listed in pass 1; PENDING-REVIEW names this pass and
  what changed for F1 to F8.

### Verdict (pass 2)

Signed. F1 and F2 are fixed: the report says what the second pass does to
read-1a's numbers, and the attribution reads a cell as the scorer pairs
it, with a test that fails on the old code. F3, F4, F5 and F8 are fixed.
F6 is fixed in part (G1), F7 waits for the merge, and G1 and G2 are notes.
This signature does not cover the pending sections. They are to be filled
from the queued check job and the clean-clone gates as listed above, and
the signature lapses if the gate read-1a shows a sweep difference that is
not traced to a relabelled row, or any sweep problem.

2026-12-07, reviewer: a fresh context (pass 1 and pass 2).
