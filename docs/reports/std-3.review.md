# std-3: review (rule R7)

- Package: std-3 (PLAN.md section 13.4, deliverable D1), track std, with
  issue #45 (how the gate reads "equal"; ADR-028)
- Commits reviewed: `5d23e1f` against main `ba9e1bb`
  (`git diff ba9e1bb 5d23e1f`), every file read as it is in `5d23e1f`
  (`git show 5d23e1f:<path>`), the report draft docs/reports/std-3.md as
  committed; its placeholders (LIST-OUTPUT, SHOW-OUTPUT, DEMO-OUTPUT,
  FOLDER-OUTPUT, LINE-OUTPUT, PROPOSAL-OUTPUT, PAGE-OUTPUT, GATE, REVIEW)
  are known and not a finding by themselves
- Reviewer: a fresh context
- Date: 2026-12-07

## What I checked and how

- Read CLAUDE.md (R1 to R11, the gotchas), PLAN.md sections 2, 4.3, 7.5,
  7.6 and 13.4, ADR-026, ADR-028, the report draft, std-2b.review.md for
  the form, and the text of issue #45 as the brief gives it.
- Read the whole change: rebuild.py (the diff line by line, and `diff`,
  `predicted_cells`, `cell_changes`, `same`, `main` around it), loop.py,
  page.py, the std-3 part of gates.py, cli.py, the three test files, the
  skill, scripts/edit_demo.sh and its fragment, lessons 93 to 95,
  docs/state/std.md. Held them against: `StandardForm.check_value` and
  `render` (what `classify` accepts), `compiler.other_values` (the order
  `sample_edits` draws from), compile/records.py (the record of a person's
  answer in version 0 and 1), decision-record.v1.schema.json and the
  version 0 schema, the template of `ae.teae.end/end_of_study` in
  catalog@1, standard/BACKLOG.yaml (i03), tests/rebuild and
  tests/unit/test_rebuild.py (they call `problems` without `strict`, so
  its default is unchanged for them), std-2d.md (the 136 values, the
  matrix made both ways), the pilot's kit records of the three edited
  decisions, docs/state/real.md (real-4 has not passed).
- Read the logs under build/: std3-edit-tests.log (16 cases, the first
  run: 2 failed, 14 passed), std3-try/e1-before.log, e1-after.log,
  e3-tests.log, loop-tests.log (11 passed), unit.log (1829 passed, 76
  deselected), random-pilot.log, random-sep01.log, demo.log and demo/
  (the folder: log, diffs, views, proposal, page), and build/std3-measure/
  (the diffs of the scripted edits written by std-2b's code, not named in
  the brief). Not there when I read: build/std3-try/gate-demo.log,
  build/gates/std-3-try/ (demo-1, demo-2), list.log, list-all.log,
  show.log. So the gate's checks "three edits" and "P1 of the loop" run
  in place, and the output of `--list` and `--show`, are not evidenced to
  me; P1 across processes (hash seed) is not evidenced at all yet (L11
  writes both folders in one process).
- Ran, read-only, under WSL from PowerShell, two short Python scripts kept
  outside the worktree: one listed, for each diff of build/std3-measure/,
  the predicted and changed cells, the surplus, `not_predicted`, `full`
  and `whole`; one read build/std3-try/demo/ (the log lines,
  changes/0002.json and 0002.view.json of the age groups) and split the
  changed cells by place and by row label. In Git Bash: `git cat-file` of
  every changed file of `5d23e1f` through `od`, counting bytes above 127
  and CR. Nothing else was run: no gate, no test, no build, no rebuild,
  no edit.

## Findings

### F1 (blocking): the block of the strict reading is not the output of the command the report names

docs/reports/std-3.md:67-106 and docs/decisions/ADR-028.md:47-50. The
report: "measured before anything was built on either reading:
`specfirst rebuild cdiscpilot01 --edit all --full --diff --strict`", then
a block. The block holds lines that only the code of this commit writes
(`run again:`, `sound:`, `surplus:`, the lines by output), and `--strict`
did not exist before it. Nor is it what that command prints:
`rebuild.main` (rebuild.py:1352-1363) prints, after each edit's lines,
`  problem (strict): predicted and unchanged: ...` (the strict reading
fails all three, as the report says), then `  seconds: ...`, with a
header line first and `rebuild: FAIL` last. None of these is in the block
and no "..." stands where they would. The block is E1-pilot's output
(e1-after.log, the same lines but the elided cells and the
Decisions-view lines). ADR-028 names a third form, `--edit all --full
--diff` without `--strict`, and says "the report gives the output". No
log of either command is among the logs. Rule R8, and a claim that is not
true as written.

What is true, and what I checked: the measurement before the code exists.
build/std3-measure/cdiscpilot01/*.json were written by std-2b's code (no
`surplus`, no `referee`, no `rerun`); counted from `predicted.cells` and
`changed.cells` they give teae-window 786 predicted, 0 changed; age-groups
84, 55, whole `Out_DM`; total-column 36, 9, whole `Out_AESUM`; `full`
empty and nothing not predicted in all three. These are the numbers of
both tables.

Fix: say that the table was counted from the diffs of std-2b's `rebuild
cdiscpilot01 --edit all --full --diff` (build/std3-measure, before the
code), and quote the block as E1-pilot's (e1-after.log); or run the
strict command on the commit and paste its whole output. ADR-028 names
the same command and log.

### F2 (blocking): several checks of the folder were never seen failing; the report says every check was

docs/reports/std-3.md:347: "Every check was seen failing before it was
let count." Rule R5. No plant, in tests/unit/test_edit.py or tests/edit,
makes these fail:

- loop.py:158-159, a log line not in the canonical form (every plant
  rewrites the log through `_line`);
- loop.py:579-580, a catalog edit logged sound with problems (the rebuild
  unlike its full build; L10 plants the other branch, not sound);
- loop.py:581-582, a catalog edit with no diff;
- loop.py:584-585, a custom edit whose ID is no `custom:<slug>`;
- loop.py:586-587, a custom edit with no `proposal` field (L7 removes the
  file, which `log_problems` sees, not this branch);
- loop.py:588-591, the custom record missing from decisions.jsonl or not
  `asked`;
- page.py:508-511, changed cells of a diff that are in no grid of the
  page.

Two more fired once in loop-tests.log (L7: "no record of ae.teae.end
(mod-ae-emergence) with the value of edit 3", "edit 3: its diff or its
grids are not in the folder") and are asserted nowhere. Scenario: a later
change of `write_records` writes the custom record `stated`, and a slip
in 588-591 (the key read from the wrong field) keeps that branch silent:
L1 and every plant stay green. The gate's own text is not hit: the
proposal file is held by `log_problems` (planted in L7), and the gate's
"three edits" reads `entry['proposal']`, which would raise without it.
The gap is in the folder check as ADR-028 decision 5 and the report claim
it.

Fix: plant each, with its message asserted, on a copy of L1's folder in
tests/edit or on a folder by hand in test_edit.py (`folder_problems`
takes a study, and `rebuild.study(root, "sep01")` builds nothing); or
narrow the sentence and list the checks that have no plant.

### F3 (blocking): the pilot's row of the random edits counts random-7 as sound

docs/reports/std-3.md:280-282, the column "Sound, the rebuild its full
build" = 8 for cdiscpilot01. `rebuild.sound` (rebuild.py:909-912) is
false for a diff with a `failure`, and random-7 is one
(random-pilot.log: "the edited vector fails: results: operation
'Mth_EventCount_n' ... is not bound to the method registry"; it has no
`sound:` line). So 7 of 8 are sound and 8 of 8 are their full builds. The
prose under the table says random-7 does not build, but the count is
false as written. Fix: two columns, or "7 (random-7 does not build), 8".

### F4 (should fix): a random edit whose vector does not build passes the gate and E5

rebuild.py:922-933: `problems` reads `not_predicted` and `full`, not
`failure`; when both builds fail alike `full` is empty and the edit
passes. gates.py:887-893 (`_edit_random`) passes on exit 0.
tests/edit/test_edit_reading.py:159-163 (E5) asserts `full == []` and
`problems == []`, not `rebuild.sound(made)`, while its docstring (25-26)
and the report's table (360) say "each is sound". Scenario: a change of
the method registry or of the compiler makes every combined vector fail
the way random-7 does; both builds fail alike, every random edit passes,
and the check of issue #45 item 4 holds nothing while it prints PASS.
Today 1 of 20 does not build. Fix: E5 asserts `rebuild.sound(made)`; the
gate's check counts the random edits that build (and those that change a
printed cell) and fails below a floor, or names the ones that are
expected not to build.

### F5 (blocking): the unit test said to hold the records of both kinds of edit to the schema holds a hand-written copy of the catalog edit's record

docs/reports/std-3.md:399-402 and docs/lessons.md lesson 94;
tests/unit/test_edit.py:223-239. `custom` and `words` come from
`loop.custom_record`; `edited` (231-234) is a literal dict, not
`loop.edited_record`'s output. Lesson 94's own rule, "a test of a thing
that has a schema asks the schema, not a copy of the thing", is broken
for that kind, and the report's sentence is not true for it. The records
a catalog edit writes are held to the schema only by tests/edit L1
(`folder_problems`, `record_checks.problems` on SEP01), which `make test`
and CI do not run. Scenario: `edited_record` drops `scoring`: the unit
test passes, CI passes, only the evidence run sees it. Fix: build the
record in the test with `loop.edited_record(rebuild.study(repo_root(),
"sep01"), 1, ("demo.age.groups", "mod-demographics"), {"rule":
"lt65_ge65"}, "why")`, which builds nothing; or reword the report and
the lesson.

### F6 (should fix): `page.problems` holds the kinds of the cells, not what the page prints

page.py:468-512 reads back the class and `data-key` of each `<td>`, the
section of each edit and the row of each decision. It does not hold what
a cell prints (the text after, the struck-through text before, the
"(before: label)"), the labels of rows and columns, the statements, or
the Decisions view against the vector of the log (the view's decisions
are taken as given; a decision missing from decisions.view.json has no
row and nothing misses it). Scenario: a later change of `_grid` takes
the struck-through text from the wrong side, or prints the after text
twice; every kind is right, the folder check and the gate's "three
edits" pass, and the page shows wrong before and after numbers. The only
text assertions are two cells (test_edit.py:301, 339-342). Fix: in
`problems`, hold each drawn cell's text, and the before text of a
changed cell, to changes/<n>.view.json, and the view's decisions to
`loop.current` of the log; a plant in L9.

### F7 (should fix): by place, most of the age groups' "55 changed cells" are rows that moved

The cells of a grid are places (std-2b, `rebuild.cell_changes`, not
changed here). Measured on build/std3-try/demo/changes/0002.json (the
demo before the last fixes; none of them changes `cell_changes`): of the
55 changed cells, 51 carry `row_before` (another row stood at the place:
F at the place of >80, M at that of F, the ethnicity, race and height
rows each one place up) and 4 are the places of the last row, which the
table no longer has. Read by row label, the edit changes the
age-category rows (65-80 and >80 gone, >=65 new; <65 prints 14, 8, 11
before and after) and the p-value of that block; sex, ethnicity, race
and height print the same. The page draws the 51 as changed with
"(before: label)" and the paragraph on places, and ADR-028 and the
report say that rows are not aligned. But the heading "Out_DM: 55
changed, 29 predicted, 0 not reached" (page.py:289-291), the log line's
`cells.changed` and the tables of ADR-028:55 and the report:111 ("Changed
cells 55") read, to a statistician, as 55 numbers that changed. The
heading's "29 predicted" also reads as "predicted to change"; the legend
says "predicted, unchanged". Fix: count the changed cells at a moved
place apart in the heading, the lines and the log ("55 changed, 51 of
them at a place another row held before"), write "predicted, unchanged"
in the heading, and say in the tables that cells are places.

### F8 (should fix): two claims rest on runs that are not named, or on the code before the fixes

- docs/reports/std-3.md:472-474: "std-2b's gate compares a diff with its
  own second run and passes." No run of the gate std-2b on `5d23e1f` is
  among the logs. The change touches what that gate reads (`lines`, the
  diff's fields); its planted tests call `problems` without `strict`, so
  I expect it to pass, but the report says it does.
- docs/reports/std-3.md:155-177 (E2's two blocks) and 359-360 (E2, E5):
  the only run of E2 and E5 is build/std3-edit-tests.log, the first run,
  before the fixes of the custom record, of E3's plant, of `static_cells`
  and of `cell_line`. The quoted E2 lines match that log, and I found no
  fix that reaches E2's or E5's assertions; but the report does not say
  which code each block was made on.

Fix: name the log of each quoted block and the code it ran on; quote E2,
E5 and the gate std-2b from the clean-clone runs once they are in, or say
that they are to be run.

### F9 (note): the record of an edited decision says `scoring: scored`

loop.py:268-271. compile/records.py maps a person's answer to
`study_input`, `scored`, so this follows the convention; the schema's
text for `scored` is "the reference follows the value". On the pilot the
reference does not follow the age groups' edit (the kit's record cites
the SAP's "<65, 65-80, >80"). A reader of decisions.jsonl who takes the
field at its word would score the reference against the person's value.
ADR-028 decision 5 names the status, source and citation of the record,
not its scoring: say it there, or write `excluded` where the study has a
reference.

### F10 (note): what the seal does not see, beyond what ADR-028 names

- A line added at the end of the log, with the right `previous`, is the
  state "logged, views not written" (loop.py:118, `finished=False`): the
  next edit takes it, applies its `new` to the vector without a build or
  a diff, and seals it; the folder check then says only "no diff" (an
  unplanted branch, F2). ADR-028 decision 5 first says that "a changed,
  removed or added line ... all show ... and the next edit refuses such a
  folder" and then names the exception; an added last line is that
  exception, and the first sentence could say so.
- The diff and the grids a line names are bound to it by SHA-256, not by
  content: nothing holds `diff` to `changes/<n>.json`, or the diff's
  `decisions` to the line's id, old and new. `page.problems` reads
  `changes/<n>.json` by number (page.py:495-497) while the gate reads the
  file the line names (gates.py:839); L7's output shows the two apart.
  Three lines in `folder_problems` would hold them together.
- decisions.jsonl is not sealed; it is written again from the log by the
  next edit, so this only matters between edits.

### F11 (note): ADR-028 puts the reading fairly; two sentences could be narrower

The reading of decision 1 is put fairly: the measured table, the owner's
question in full, both readings in the code (`sound`, `equal`,
`problems(made)`, `problems(made, strict=True)`, `--strict`), PLAN.md not
changed, and the gate holds the approved reading (gates.py:848-850: a
full build that the rebuild equals and no change unpredicted; the surplus
printed by output, failing nothing). "No static graph can pass it" is
right. The ADR could name the middle reading it does not take: an early
cutoff on what the rebuild itself observes (ADAE rebuilt and equal gives
0 cells for the window), which is not "from the graph", so the decision
stands.

Decision 3 (and the report:248-251): "The full build stays the check: ...
on every single-decision edit of the pilot (std-2d's matrix, made both
ways)". std-2d holds the matrix rebuilt to the matrix built in full
(std-2d.md:499, 544: "137 builds ... the same bytes as the rebuilt
matrix"), not each rebuild to its full build byte for byte, as the
scripted and the random edits are. Say "the matrix is the same both
ways".

### F12 (note): small things

- page.py:22 names tests/rebuild/test_edit_loop.py; the file is
  tests/edit/test_edit_loop.py.
- docs/reports/std-3.md:436, "five, the arm and four keys": the five
  targets were STUDYID, TRT01A, TRTSDTM, TRTSTMF and USUBJID
  (std3-edit-tests.log:463), two keys and two treatment-start columns,
  unless the merge keys on them; check the words.
- The demo's custom edit proposes `end_of_study`, which catalog@2 removed
  on the owner's answer (standard/BACKLOG.yaml, i03.end-of-study-removed,
  status done). The fragment's comment says so; the proposal
  (proposals/0004-ae-teae-end-end_of_study.yaml) does not. A proposal
  could name a backlog record of the same target.

## Found right, no finding

- `sound`, `equal`, `problems(strict)`, `surplus` (rebuild.py:872-933):
  sound is "nothing observed outside the prediction" over cells, results,
  ADaM columns and output parts, and false on a failure; `equal` is sound
  and no surplus cell, the strict reading of the cells; with `--full` the
  observed set is the full build's and `full` holds the rebuild to it.
  The default of `problems` is unchanged, so std-2b's tests are not
  touched. `rerun` counts what `_adam` and `_tables` made again.
- The numbers of the report against the logs: E1 before and after
  (e1-before.log: "10 cells reached by 4 other values; 55 standing cells
  changed, 45 of them not reached", 1 failed; e1-after.log: 84, 0, and
  "2 passed, 3 deselected in 137.05s"); E2 (std3-edit-tests.log: 870
  cells, surplus 815 of 870, runs again 2 of 3 datasets, 13 of 26
  analyses, 3 of 3 outputs); E3 (e1-after.log and e3-tests.log, both
  problems); E4 (27 of 36); the first run (2 failed, 14 passed; the
  `scoring` problem; `assert 5 == 1`); the random edits (pilot 5, 1, 2 /
  5 / 1; SEP01 3, 7, 2 / 3 / 0 / 12; the quoted random-1 and random-8
  lines); the table of the strict reading (906, 64, 842, 93%); 22 unit
  tests; std-2d's 136 values.
- Each L case of loop-tests.log prints the message its row of the report
  quotes, and each test asserts its own message; L10 fails for the one
  cell it plants. E2 can fail (ADAE not run again, the surplus by output
  not risen); E3 asserts the one dropped edge, both problems and not
  sound.
- The gate's checks can fail: test_edit.py:447-506 plants every
  condition of "three edits" (exit, folder problem, order, no full build,
  unlike its full build, a miss, no custom, two, no fragment), of "P1 of
  the loop" (differ, missing, exit, no first folder) and of "random
  edits", each failing for its own reason only. "three edits" holds the
  gate text of PLAN.md 13.4 under the approved reading, the custom flag
  with its proposal and fragment, and the log.
- The custom edit: `classify` goes through `check_value` (entry, unit,
  exactly the slots) and `render` (slot types), so a near value is not
  taken as a catalog value; a custom edit needs its statement, a
  fragment must be an ASCII YAML mapping, nothing is logged otherwise
  (L8); its record (`asked`, `none`, `excluded`, citing `answers`) and
  the edited record fit decision-record.v1, and the version 0 branch
  follows records.py (`asked` with `study_input`). The fragment is
  catalog@1's template of `end_of_study`.
- The page: every printed cell of every output of a catalog edit, old or
  new, gets the kind `cell_kinds` gives it from the diff, and
  `page.problems` holds each against the diff (L9, L10); text from the
  log is escaped, so a reason cannot forge a cell or a section; the
  Decisions view orders edited, stated, without record, defaults
  (PLAN.md 7.5 "non-default decisions first"), with status, source,
  scoring, P4 class, quotes and the cells reached; the Changes view gives
  the decision, the reason, both statements, before and after, and the
  trace of every changed cell (7.5, 7.6 step 3).
- The skill follows the four steps of 7.6 (find, show, edit with the
  reason and `--full`, report from the output) and the custom path; its
  commands parse (unit test); the paths it names exist.
- R4: no clock in anything built (the log's time is `--time` or the
  clock, and the view and the page carry the log's own text, as ADR-028
  says); `sample_edits` seeds `random` with a text (SHA-512 in every
  process), draws over sorted keys from `other_values`, which is ordered;
  no path in the diffs, views, proposal or log; sets are sorted before
  they are written.
- Scope and R10: no change under standard/, PLAN.md, the generator, the
  harness or the kept dry run; all 17 changed files have no byte above
  127 and no CR, and end with LF; scripts/edit_demo.sh is 100755;
  CLAUDE.md has 59 lines. "Run it again on the CSR tables when real-4
  has passed" is left for then, and real-4 has not passed.

## Verdict

SIGNED on conditions:

1. F1, F3 and F5 fixed as said (text, or one test line for F5), and F2
   either planted (preferred) or the sentence at report:347 narrowed
   with the checks that have no plant listed.
2. F8: the report names the log and the code of each quoted block, and
   either shows the gate std-2b on the commit or says that it is to be
   run.
3. The clean-clone gate std-3 passes on the commit that carries these
   fixes, its output fills the placeholders, "P1 of the loop" gives the
   same bytes there, and the random-edit table matches its output.

F4, F6 and F7 are recommended before the merge; F9 to F12 are notes.

## Second pass

- Commits: the fixes `61a1446` (`git diff 5d23e1f 61a1446`, 11 files;
  its message maps them to F1 to F12), and the merge of main into
  track/std `b20a0af` (`git diff 61a1446 b20a0af`; main's side is ops-1,
  ADR-034), on which the gates of record run. Files read as
  `git show <commit>:<path>`.
- Reviewer: the reviewer of the first pass, checking its own conditions
- Date: 2026-12-08
- Part 1 (this section): the fixes, the clean-clone gate std-3 on
  `61a1446`, the merge. Part 2 (to come): the docs commit with the
  placeholders filled and the gate logs copied; the signature waits for
  it.

### What I checked and how

- Read the whole diff `5d23e1f..61a1446`: code and tests (647 lines),
  docs, ADR-028, lessons and the skill (522 lines). Read around the
  changes in `61a1446`: loop.py (`log_problems`, `seal_problems`,
  `folder_problems`, `view_problems`, `_bound`, `_catalog`, `_study`),
  page.py (`_output`, `_grid`, `change_section`, `_files`, `render`,
  `drawn`, `problems`, `printed_problems`), rebuild.py (`place_counts`,
  `places_text`, `random_problems`, `main`), gates.py (`_edit_demo`,
  `_edit_demo_again`), and the plants of L12-folder and of
  tests/unit/test_edit.py.
- Read the gate log of the clean-clone gate std-3 on `61a1446` whole:
  build/std3-fix/gate-61a1446/clone/gate.log (1038 lines; the same bytes,
  sha256 `78c20ff1...`, as build/gates/std-3/clone/gate.log when I first
  read it there), and clean-clone.log beside it (a clone of `61a1446`, a
  fresh install, the same gate lines, `GATE std-3: PASS`, the clone
  deleted).
- Ran, read-only, under WSL from PowerShell, one Python script kept
  outside the worktree (`python3 -I`, importing nothing from the
  repository), over build/std3-fix/gate-61a1446/clone/: the SHA-256 of
  the 12 files of demo-1 and of demo-2 against the 12 lines "P1" of the
  gate log; bytes above 127 and CR; each log line (canonical form, its
  cell counts) against its diff, the changed cells counted again as
  moved, gone and new; the records; the seal of the Decisions view
  against the log; the headings and the first paragraph of each edit's
  section of the page; the drawn cells by edit, side and kind.
- The merge, in Git Bash with Windows git: the merge base is `ba9e1bb`.
  The 25 files only main changed are in `b20a0af` as in `e432f91`; the
  13 files only std-3 changed are as in `61a1446`, but
  tests/unit/test_edit.py (one line: "lesson 94" to "lesson 100"). For
  the four files both sides changed I made the three-way merge again with
  `git merge-file` from `ba9e1bb`, `61a1446` and `e432f91`: CLAUDE.md,
  src/specfirst/cli.py and src/specfirst/gates.py merge without a
  conflict to exactly the bytes of `b20a0af`; docs/lessons.md conflicts,
  and `b20a0af` holds main's file (ops-1's 93 to 98, its additions to 32
  and 73) with std-3's five rows after it as 99 to 103, their texts the
  same bytes as 93 to 97 of `61a1446`. Read main's diff of gates.py and
  cli.py: progress.jsonl, the gate ops-1, `end()` in `run_gate`, the heavy
  lock around `gate` and `build`. None of it changes a check of std-3,
  `specfirst edit` or `specfirst rebuild`; the gate runner still counts a
  check that raises as a failing check. `git grep` at `b20a0af` for
  lesson numbers in std-3's files.
- Nothing else was run: no gate, test, build, rebuild or edit; no git
  under WSL; nothing written but this file. Not evidenced to me: the unit
  run of 78 and the runs of L1 to L12 and E5 on the worktree (no log);
  the gate log stands for them. The gates std-2b and std-2d on `61a1446`
  were stopped and run again on `b20a0af`: they belong to Part 2.

### The findings of the first pass

- F1, fixed in the text; it closes in Part 2. The block is gone. The
  report and ADR-028 now say the table counts the `predicted.cells` and
  `changed.cells` of the diffs that std-2b's code wrote to
  build/std3-measure/cdiscpilot01 (true: those diffs have `row_before`
  and `not_predicted` and none of `surplus`, `rerun` or `referee`, which
  std-3 added), and the block to quote is the case E1-pilot of the gate
  log of the final commit (placeholder E1-GATE). The gate on `61a1446`
  prints the table's numbers (gate.log:795, 814, 832: 786 of 786, 29 of
  84 and 27 of 36 predicted cells unchanged). Lesson 102 (was 96) keeps
  the rule.
- F2, fixed, with two small branches left (F14 below). L12-folder plants
  the seven branches, each on its own copy, and the unit test plants the
  canonical form; every plant's assertion matches the message of its own
  branch, and each message is in the gate log (gate.log:733-784). The
  plant "sound-with-problems" reaches the `elif` (loop.py:580), not the
  branch of an unsound line: its message has no "a change was not
  predicted". The new checks are planted too: `_bound` (another-diff,
  diff-of-another-edit; L6 and L7 fire it as well), `view_problems`
  (view-vector, view-custom; L4 and L7), `printed_problems` (printed, and
  two plants in the unit test), `random_problems` (both branches, and
  `rebuild.main` exits 1 on them).
- F3, fixed: "7 sound; 8 their full builds" for the pilot; the gate says
  "random edits: 8; 7 build, 7 of them sound; 5 change a printed cell; 1
  do not build" (gate.log:373) and "12; 12 build, 12 of them sound; 3
  change a printed cell" for SEP01 (534). The columns of one, two and
  three decisions (5, 1, 2 and 3, 7, 2) match the edits of the log.
- F4, fixed: `random_problems` fails a sample where fewer than half
  build or none changes a printed cell, prints the counts, and is the
  gate's (through `rebuild.main`'s exit); E5 asserts `rebuild.sound`.
  The floor is low (one printed change of twelve passes), but it is a
  floor, and the counts are printed for the reader.
- F5, fixed: the unit test holds `loop.edited_record` and
  `loop.custom_record`, as they write them, to the schema, and each
  without `scoring` fails; lesson 100 (was 94) says the first version was
  the mistake it names.
- F6, fixed for what the cells print: `printed_problems` holds the body
  of every drawn cell (the text after; for a changed or missed cell the
  text before, the "(before: label)" and the text after; on the table
  before, the text before) against the grids, and `view_problems` holds
  decisions.view.json to the vector of the log and its custom edits.
  What it still does not hold is F13 below.
- F7, fixed: `place_counts` in the lines, the log line's `cells`, the
  page (the heading of each output and the paragraph of each edit), the
  gate's line, ADR-028 (the sentence above its table), the report's
  table and paragraph, and the skill. On demo-1 the log says `moved 51,
  gone 4, new 0` for the age groups and `new 9` for the Total column,
  and my count from the diffs agrees; the heading reads "55 changed (51
  at a place another row or column held before; 4 at a place the table
  no longer has); 29 predicted, unchanged; 0 not reached".
- F8, open until Part 2: every quoted block now names
  docs/reports/std-3.gate.log, which is not yet there, and the claim on
  std-2b's gate (report:445-447) waits for its log.
- F9, settled as a note: ADR-028 decision 5 now says the records are
  `scored` as compile/records.py writes a person's answer, although the
  reference does not follow an edit and nothing scores an edit folder.
- F10, fixed: `_bound` holds each catalog line to the diff and grids of
  its number, which the page now reads through the files the line names
  (`_files`), and the diff to the line's decision, old and new value;
  ADR-028 names the added last line and that decisions.jsonl is not
  sealed. An added last line without a diff is taken by the next edit,
  which then fails on its page ("its diff or its grids are not in the
  folder") after writing; the ADR says the folder check names it.
- F11, fixed: the middle reading is named and set aside; the sentence on
  std-2d's matrix now says the two matrices are the same bytes and that
  each rebuild there is not held to its own full build (ADR-028 decision
  3, report:210-213).
- F12, fixed: page.py:22 names tests/edit/test_edit_loop.py; the five
  targets are named; "What it does not do" says that a proposal does not
  name the backlog record of its target (i03, whose reason is "no public
  source; the owner's answer to question 3").

### The gate on `61a1446`, read against the conditions

- `GATE std-3: PASS` on a clean clone of `61a1446`, all ten checks; unit
  tests 1831 passed, 77 deselected (the first run: 1829 and 76; the two
  new unit tests, and L12, which carries the marker `evidence`); planted
  defects 17 passed.
- P1 across processes: demo-1 and demo-2 are written by two runs of
  scripts/edit_demo.sh, each edit its own process, with no
  PYTHONHASHSEED set anywhere in the scripts or the code of std-3. The 12
  files have the same list, and each file's SHA-256 in both folders is
  the one the gate prints (gate.log:235-246). The page has no `<script>`,
  no byte above 127, no CR; the log lines are canonical, the seal fits
  the whole log, the records are `stated`, `study_input`, `scored` for
  the three edits and `asked`, `none`, `excluded` for the custom one.
- The random tables of the report match the gate's output (F3 above).

### New findings

#### F13 (note): what `page.problems` still does not hold

The cells' kinds and bodies are held; where a cell stands is not. A
`<td>` with the right `data-key` and body under the wrong row or column
passes, and so do the row and column labels (`<th class="stub">`, the
column heads), the counts in the headings and in the paragraph "Every
observed change predicted", and the statement and value of each row of
the Decisions section (only that each decision has a row). After F7,
the labels are what a reader goes by: holding each drawn grid's labels,
and the column of each `<td>`, against changes/<n>.view.json would close
it. Two small things in the same code: the heading's place counts take
the changed cells of the diff, missed ones included, while its "N
changed" counts the kind `changed` only (they can disagree on an unsound
edit); and a drawn cell in no grid is reported as "is drawn changed, and
is None" (gate.log:776), where "and is in no grid" is meant. ADR-028 and
the report claim the kind and the printed text of every cell, which is
true, so this is a note.

#### F14 (blocking, mended in the text or by two plants): two branches without a plant; the sentence of R5 is again a little too wide

report:293-295 at `61a1446`: "Every check of the gate, of the diff, of
the log, of the folder and of the page was seen failing on a plant of
its own". Two branches have no plant:

- page.py:497-499, `index.html: not written`: no test removes the page.
  If this returned nothing, `folder_problems` would pass a folder
  without its page, and nothing else in the gate looks for it ("P1 of
  the loop" compares the files that are there).
- loop.py:635-638, the field `view` of `_bound` ("names the view ...,
  not changes/<n>.view.json"): L12 "another-diff" changes `diff` only.

Either plant both (two lines in L12: unlink index.html; give edit 2 the
`view` and `view_sha256` of edit 1), which is code and needs the gate
again, or name the two in the sentence in the docs commit. By the rule
of this review a false sentence of the report is blocking; the fix is
one sentence.

#### F15 (should fix, in the docs commit): the lesson numbers after the merge

At `b20a0af` the report still cites std-3's lessons by their old
numbers, which now name ops-1's: report:60 ("lessons 93 to 97", now 99
to 103), report:364 ("lesson 94", now 100), report:401 ("lesson 95", now
101). No other file of std-3 cites one (`git grep` over src, tests,
ADR-028, the skill, docs/state/std.md, scripts); the unit test follows
(lesson 100). The coordinator says the docs commit moves them; Part 2
checks it.

#### F16 (note): two excerpts of logs are cut without a mark

report:373-379 and 390-397 quote build/std3-try/e1-before.log (4 of its
93 lines) and e1-after.log (6 of 90) with the lines between left out and
no "...", and the command that wrote those logs is not named. Every line
quoted is in its log. Lesson 102 asks that a block name its log and be
taken from it: mark the cuts and name the pytest command.

#### F17 (note): a line without an integer `n` raises instead of being named

`_bound` (loop.py:634-636) formats `entry.get("n")` with `:04d`, and
`_files` (page.py:433) and `page.problems` (page.py:510) read
`entry["n"]`. A line whose `n` is missing or not an integer makes
`folder_problems` raise (TypeError, ValueError or KeyError) after
`log_problems` has named it ("numbered None"). Nothing passes wrongly:
`specfirst edit` refuses the folder first (`_study`), and the gate
counts a check that raises as failed (gates.py, "a crashing check is a
failing check"). Returning the problems found so far when a line has no
integer `n` would keep the message.

### For Part 2

- The placeholders filled from the clean-clone gate log of the commit of
  record (`b20a0af`), each block as it stands there and cut only with a
  mark; the gate log copied to docs/reports/std-3.gate.log, and the
  report's commit and sentence ("run in place ... on the tree of this
  commit", report:262-264) said as they are.
- LIST-OUTPUT and SHOW-OUTPUT: the gate does not run `--list` or
  `--show` (none of their lines is in the gate log), so those blocks need
  a log of their own, named with its command and commit.
- The gates std-2b and std-2d on `b20a0af` passing, their logs copied
  (std-3.std-2b.gate.log, std-3.std-2d.gate.log) and cited where the
  report claims them (F8).
- F14 and F15 mended; docs/state/std.md brought to the fixes; the docs
  commit changing no code after `b20a0af` (or the gates run on the commit
  that does).

### Verdict of Part 1

Not signed yet, as agreed. Of the conditions of the first pass: 1 is
met in the code and tests (F1's block waits for E1-GATE); 2 waits for
Part 2; 3 is met on `61a1446` (the gate passes, P1 gives the same bytes
across processes, the random table matches), and is to be met again by
the gate of record on `b20a0af`. The merge is clean: main's changes sit
beside std-3's without touching them, and the lessons are renumbered
with their texts intact. F14 must be mended (text or plants) and F15
done in the docs commit; F13, F16 and F17 are notes.

### Part 2

- Commits: `156596f` (the code of the second pass: F14, F17, F13's
  message; `git diff b20a0af 156596f`, 3 files) and `32cd878` (the docs
  commit: the report, docs/state/std.md and the three gate logs;
  `git diff --stat 156596f 32cd878` names 5 files, none under src, tests
  or scripts). Files read as `git show <commit>:<path>`.
- Date: 2026-12-08

#### What I checked and how

- Read the diff of `156596f` whole, the two new unit tests and the helper
  `log` they use; read the logs it names (build/std3-fix/
  f14-f17-before.log, f14-f17-after.log, unit-all.log, lint.log, list.log,
  show.log).
- Read the report of `32cd878` whole (868 lines), and the diff of
  docs/state/std.md.
- The three gate logs: each committed file is the same bytes as
  build/gates/<wp>/clone/gate.log; each first line is `gate <wp> at
  commit 156596f80bb0b18e4db8fc8bc561967f06e0aaf8 (clean)`, its
  clean-clone.log checks that commit out from a fresh clone, and each ends
  `GATE <wp>: PASS` (std-3: 10 checks, std-2b: 9, std-2d: 11; each with
  the unit suite at `1959 passed, 77 deselected`). The std-3 log of
  `156596f` against that of `61a1446`, with times, clone paths and the
  pytest folder set aside: the commit line, the two lines of ops-1's
  resources, the unit test counts, the F13 message line and the ASCII
  count differ, nothing else; so the P1 hashes, the random edits and
  every plant's output are the same. std-2d's matrix and its build in
  full are `c9de2262...` (std-2d.gate.log:428, 433), as in std-2d's
  report.
- Ran, read-only, under WSL from PowerShell, one Python script kept
  outside the worktree (`python3 -I`, importing nothing from the
  repository). For each quoted block of the report: are its lines, the
  "..." and the `$` commands set aside, lines of the log it names, in
  order, and does each run of lines left out stand at a "..."? All 15 log
  blocks pass. Two flags were artefacts of the script: the line
  `ls: cannot access ...` is the output of the block's own `ls`, and
  std-2b's `rebuild: PASS` is the second of two in that log (line 289,
  just before line 290), not the first. The line numbers the report gives
  for the cut logs (e1-before: 2, 14, 32, 78, 93 of 93; e1-after: 2, 14,
  32, 50, 52, 90 of 90; f14-f17-before: 1, 20, 28, 29, 41, 44, 46, 48, 49
  of 49) are those the script found. Against
  build/gates/std-3/clone/demo-1 (the folder of the `156596f` gate): the
  12 lines of the folder listing (SHA-256 and size), line 2 of the log,
  the proposal, and the headings of the page are the same; the page has
  no `src=`, no `http`, no `<script` and no `<link`.
- In Git Bash: every file of `156596f` and `32cd878` through `od`: no
  byte above 127, no CR, each ends with LF (the gate's ASCII check ran on
  `156596f`, before the docs commit). The added lines of
  `b20a0af..32cd878` hold no home folder, user path, e-mail address or
  token. `git diff --name-only e432f91 13681a1`: main's three commits
  since the merge touch docs/reports/sme-review.review.md,
  docs/state/base.md and docs/state/sme-review.md only, none of which
  track/std changed.
- Nothing else was run: no gate, test, build, rebuild or edit; no git
  under WSL.

#### The findings of Part 1

- F13, done as asked: the message reads "and is in no grid"
  (std-3.gate.log:780), and what the page check does not hold is under
  "What it does not do" and in docs/state/std.md.
- F14, fixed by plants: the unit test
  `test_a_line_that_names_the_files_of_another_edit_or_a_folder_without_its_page_shows`
  holds `_bound` on a line naming another number's view and diff, and
  `page.problems` on a folder without its page, each to its exact
  message. The test passes on the code before as after, which is right
  for a plant of checks that were there. The sentence of R5
  (report:491-499) names the two and is true now.
- F15, done: the report cites lessons 99 to 103 (report:60, 217, 570,
  620, 827, 843, 859); none cites ops-1's by mistake.
- F16, done: both cut logs name their command and the lines kept, and
  mark each cut; the script above agrees with the line numbers.
- F17, fixed: `log_problems` names a line whose `n` is not an `int`
  (`True` included, which `!=` let pass as 1), and `folder_problems`
  stops after `log_problems` when any line has no integer `n`. The test
  fails on `b20a0af`'s loop.py with the TypeError of `_bound`
  (f14-f17-before.log:44-49) and passes on `156596f`; dropping either
  change would fail it (the case `None` raises without the early return;
  the case `True` is not named without the type test). One corner is
  left, not worth a fix before the merge: `specfirst edit --page` on a log
  with `"n": null` reaches `page._files` and raises a TypeError, which
  `main` does not catch (a KeyError or ValueError it does); it writes
  nothing wrong and exits non-zero.

#### The conditions of the first pass

1. F1, F3 and F5 fixed and F2 planted: met. The strict-reading block is
   the case E1-pilot of docs/reports/std-3.gate.log, cut with marks
   (report:82-116); the table is std-2b's diffs counted, as the text
   says.
2. F8: met. Every block names its log and the code it ran on; the gates
   std-2b and std-2d pass on clean clones of `156596f`, their logs in
   docs/reports, and the report quotes their ends (report:726-760).
   `--list` and `--show` come from their own logs with their commands
   (report:337-358).
3. Met on `156596f`, the code of record (`b20a0af` with the code of the
   second pass): the clean-clone gate std-3 passes, its output fills the
   placeholders (none is left), "P1 of the loop" gives the same bytes
   across processes, and the random table matches "random edits: 8; 7
   build, 7 of them sound; 5 change a printed cell; 1 do not build" and
   "12; 12 build, 12 of them sound; 3 change a printed cell".

F4, F6 and F7 were done; F9 to F12 and F13, F16, F17 are settled as above.
What stays, as notes the report states itself: the page check does not
hold where a cell stands or the counts of its headings (F13), rows are
not aligned by label, and the floor of the random sample is low.

#### On merging into main without a new gate

I agree. The docs commit changes no code after `156596f`, and main's
commits since `e432f91` change three documents that track/std does not
touch, so the merged tree's code and tests are the ones the three gates
ran on. The check of the merged tree is CI on main (`make test`, lint,
ASCII, `pushcheck`) and the pre-push hook's scan of the commits the push
sends; if either fails, that is the place to stop.

### Verdict

SIGNED, of `32cd878` (code `156596f`), on 2026-12-08. Every condition of
the first pass and every blocking finding of the second (F14) is met, and
the report's claims hold against the gate logs of the final code.

## The edit on the CSR tables (catalog4): fresh review

A reviewer with a fresh context (rule R7), 2026-12-22. Nothing was fixed in
the author's branch.

### What was read

- `cec1ea15` (scripts/csr_edit.py, tests/unit/test_csr_edit.py) and
  `eb3ee568` (ADR-028's amendment, PLAN.md 13.4, the backlog record
  i45.edit-own-build, the last section of std-3.md), on `8010ca27`.
- What the script calls: machine/build.py, graph.py, byresult.py, runner.py,
  compare.py, grid.py, edit/rebuild.py, separation.py, gen/gold.py
  (`resolve_groupings`); the reporting events, layouts, sockets and decision
  records of kits/cdiscpilot01; ADR-025, ADR-026, docs/reports/std-2a.md.

### What was run

In a detached worktree at `eb3ee568`, under WSL:

- `python -m pytest -q tests/unit/test_csr_edit.py`: 6 passed.
- `python scripts/csr_edit.py`, once, unchanged: the lines of the report,
  `csr edit: 0 problems`, exit 0.
- `ruff check` on the two files: passed.
- A harness of the reviewer that calls the script's own functions, builds the
  kit's own specifications, the recorded value and 7 days, and keeps both
  sides for the experiments below:

```
tables of `after` (7 days) equal to a build of everything: 10 of 10
built again: ADAE, ADTTE
grids of the kit's own specifications = grids of the recorded splice: 3 of 3
columns with a gap in the trace: 0
methods used that only R has: none
7 days: ARD rows changed 43, all of the 18 analyses reached (of 22)
cells of 14-5.01 not predicted: 5, all of the header row
```

- 19 defects planted one at a time in the script, the unit tests run on each
  (table below), and six runs of `main()` on the kept sides, the builds stood
  in for:

```
as is                                                          exit 0
the graph without An_TEAE_Soc_PboLow                           exit 1
3 p-values go, rows stay, graph without their analysis (V1)    exit 0
a title and a row label of 14-7.04 change (V2)                 exit 0
--build on the grids of the kit's own specifications           exit 0
--build, one cell of them changed                              exit 1
```

### Findings

**V1, should fix. The rule for an empty cell can hide a true miss.**
scripts/csr_edit.py:89-92. A cell without a result is predicted with its row
when it is empty in either build. A cell that has a result in one build and
none in the other has a path, that of its result, and the rule passes over
it. Scenario: a Fisher comparison has no result for a term neither of its
arms has (grid.py, `extra_cell`, `optional`), so a window can take a p-value
away while the row stays for the third arm. If the graph does not know that
analysis, this is a miss. Planted on the pilot's grids: three p-values of
An_TEAE_SocPt_PboLow go, their rows stay, the graph lacks the analysis. The
script prints changed 3, changed and NOT predicted 0, and ends with 0. In the
7-day run the rule also makes misses fewer when the graph loses one analysis
(missed with the rule / with the rule below):

```
An_TEAE_SocPt_PboHigh 72 / 129    An_TEAE_Soc_PboHigh 3 / 13
An_TEAE_SocPt_PboLow  65 / 131    An_TEAE_Soc_PboLow  2 / 8
```

Fix: apply the rule only to a cell ID that has a result in neither build.

```
held = {cell["id"] for grid in both for row in grid["rows"]
        for cell in row["cells"] if cell["ard"]}
... cells |= {cell["id"] for cell in row["cells"]
              if cell["id"] not in held}
```

Tried: the 7-day run keeps its numbers (predicted 1,270, missed 0), and the
planted case gives missed 3. So the reported result stands; the check does
not yet hold what it says. Add the planted case to the tests.

**V2, should fix. What the loop holds besides cells is dropped.**
scripts/csr_edit.py:98 takes `cell_changes(...)[0]` and drops `[1]`, the
titles, column labels, row labels and footnotes that differ. A change of one
of them is not reported: planted in Table 14-7.04, exit 0. In the 7-day run
the row labels of 14-5.01 do change, and no line says so. The loop fails on
such a change in an output it did not reach (rebuild.py:885). It also holds
the results by their ARD ID (rebuild.py:883), which no shift of rows can
hide; the script counts changed results and holds none. A cell ID is a place
and the prediction is the union of both builds, so a place reached in one
build hides a miss at the same place in the other. Measured by ID, the run is
sound: 43 changed ARD rows, none of an analysis the graph does not reach.
Fix: hold the changed ARD rows to the reached analyses, and print and hold
the other parts per output; or say in the docstring and in the amendment that
only cells are held. Beside it: `judge` walks `sorted(old)`, so an output
only the new build has is skipped, and one only the old build has ends in a
KeyError. Neither can happen here: both sides list the same outputs.

**V3, should fix. The tests do not see the script lose its purpose.**
tests/unit/test_csr_edit.py:81. The only case of `run` with a miss has a
missed cell and a lost column at once, so either half of
`if lost or missed` (csr_edit.py:178) can go unseen: with `if lost:` a
changed cell that was not predicted no longer fails the run, and 6 tests
pass. `main` returning 0 always passes too. So the sentence "ends with 1 when
a changed cell was not predicted" rests on no test (rule R5). Also unseen:
the rule of V1 widened to every cell of the row, the new build's grids or the
old graph's edges left out, the grids of `--build` not held, and the stale
list of `after` not extended. The last is not seen by the run on the pilot
either: the only other dataset it adds is ADTTE, which has no changed cell
and which no CSR table reads. Fix: one case with a missed cell alone, one
with a lost column alone, one through `main` for the exit code, one with a
`--build` folder, one row of the toy table with a reached and an unreached
result; and in `after`, stop when `outcome.changed` names a dataset that is
not in `stale`.

**V4, should fix. The reason given for the age groups is not the first one.**
docs/decisions/ADR-028.md:366-369 and standard/BACKLOG.yaml:461 say that the
edit stops at the three groups the reporting event lists. On this build it
does not get so far: Pilot 7's ADSL maps AGEGR1 to AGEGR1N by its own labels
and the build fails on `lt65_ge65`. docs/reports/std-2a.md:218 records it,
and it was seen again here (`unmapped_value` at AGEGR1N). The conclusion, and
the sentence in PLAN.md, hold. Who takes up the backlog record would plan for
the event's list only. Fix: name both obstacles in both places.

**V5, note. How little the run could have called missed.**
docs/decisions/ADR-028.md:359-362 says the prediction is wide. It can say it
plainly: it is every cell of the two adverse event tables below the header.
Only the five header cells of each and the cells of 14-7.04 could have been
called missed. Proposed: add that sentence; with V2's results by ID the claim
no longer rests on places.

**V6, note. The planted defect of the run is empty by construction.**
csr_edit.py:84-86. TRTEMFL is the only element, so the graph "without it" has
no element, predicts nothing, and all 777 changed cells are missed. It shows
that `judge` counts, not that a gap in the graph is found. Proposed: plant the
loss of one analysis (An_TEAE_Soc_PboLow gives 2 as is, 8 with V1's rule).

**V7, note. Steps of `specfirst build` the script leaves out.**
"By the same steps" (ADR-028.md:356) is a little strong. Left out: the check
of the pinned yamaa version, the refusal of unconfirmed records and the stamp
(a footnote; `separation.printed` leaves it out), the planned-arm warnings,
the schema checks of the ARD and of the ARS file with results, the R engine
and `gold_rows`, `add_displays` and `add_citations`. None changes a printed
cell here: no method used is R only, and the grids of the kit's own
specifications are those of the recorded splice. Proposed: "by the same
functions". For the run with `--build`, name the commit of the finished build
and that `specfirst check` passed on it; the script reads its grids and
neither its build.json nor whether it was checked.

**V8, note. Two messages of a failed run can name a term.**
Rule 4 holds for what a passing run prints. csr_edit.py:133 prints yamaa's
first issue, and an uncaught GridError names an ARD ID, which holds the organ
class or term (grid.py, `fill`). `specfirst build` prints the same. Proposed:
print the kind of the error only, or say in the docstring that the output of
a failed run is not to be pasted.

**V9, note. Small points of the texts.**
- std-3.md:913 cites ADR-025 for the finding at 30 days. The ADR has the
  check, not the finding; that is docs/reports/std-2a.md:219 (220 for the
  7-day counts, which agree with this run).
- "20 of its results change" counts printed results (8 go, 12 differ). The
  loop calls ARD rows results, and 43 of those change. One word would keep
  the two apart.
- 777 = 20 cells that hold a changed result + 757 that hold none.
- The docstring says three and a half minutes, the report three and a
  quarter.

**V10, note. Missing for a reader.**
The script builds csr-real-4b only. Why that is enough is not said: the graph
reaches 15 columns (8 of ADAE, 7 of ADTTE), and of the kit's eight reporting
events for CSR tables only csr-real-4b reads one of them (TRTEMFL).
docs/state/std.md does not name the script or the backlog record.

### Answers to the other questions

- `changed_columns`: sound for this edit. A child spec holds columns only
  (here), and the hash covers the column, its row templates and every working
  column, lookup and template it passes through; an output column between has
  its own node and an edge. No column has a gap. A changed ADaM column that
  no element reaches is caught apart, from the data (`lost`).
- `after`: the stale list is complete. `run_project` refuses a dataset listed
  before its input, so one pass is enough; a dataset of the kit's own project
  that reads a stale one stops the run. Checked by a full build: 10 of 10
  tables equal.
- `run`: the recorded value leaves ADaM and the three grids as the kit's own
  specifications build them. The exit code is 1 for every problem listed; the
  false 0 are those of V1 and V2.
- Facts found true: 1,270 of 1,275 and 20 of 25; AGEGR1 read by csr-real-4a
  alone, in Table 14-2.01, by three listed groups; TRTEMFL by csr-real-4b
  alone; the Total columns written by hand (29 analyses `_Tot` in
  csr-real-4a, and `total:` in four layouts), no decision writes them; the
  loop builds three outputs of the pilot.
- The backlog record on `rebuild.predicted_cells` is right: a cell without a
  result has a path without analyses, and organ classes and terms never make
  an output "whole", since `resolve_groupings` lists groupings on ADSL only.
  It holds for a row that comes as well as for one that goes.
- No word or value of the CSR was found in the output, the tests or the
  texts.

### Plants

| | defect | tests |
| --- | --- | --- |
| P1 | `changed_columns`: a column one side lacks is not named | not seen |
| P2 | `changed_columns`: SDTM nodes taken too | seen |
| P3 | `predict`: the old build's grids left out | seen |
| P4 | `predict`: the new build's grids left out | not seen |
| P5 | `predict`: the old graph's edges left out | not seen |
| P6 | `predict`: no rule for an empty cell | seen |
| P7 | `predict`: every cell of a reached row predicted | not seen |
| P8 | `predict`: every cell without a result predicted | seen |
| P9 | `judge`: missed is always 0 | seen |
| P10 | `judge`: results of the old side only | seen |
| P11 | `run`: a lost column alone is no problem | not seen |
| P12 | `run`: a missed cell alone is no problem | not seen |
| P13 | `run`: the planted defect not found is no problem | not seen |
| P14 | `run`: the grids of `--build` are not held | not seen |
| P15 | `after`: the stale list is not extended | not seen |
| P16 | `window`: the edit takes the recorded value | not seen |
| P17 | `main`: always 0 | not seen |
| P18 | `run`: the recorded value is not held | seen |
| P19 | `run`: no window changes a cell is no problem | seen |

Read from the code, not run: the script on the pilot would stop at P16 ("no
window changes a cell"). The copy was restored after each plant and is clean.

### Not checked

- The run with `--build` against a finished build (known to be open), and so
  that the build before the edit is the one held to the CSR. That `--build`
  tells equal from unequal grids was checked on stand-ins.
- A full run of the script with a defect planted in it; the exit codes above
  are of `main()` on kept sides.
- The gate, `specfirst build` and `check`, the whole unit suite, CI.
- The approval of the two texts by the base session, which the files state.

### Verdict

Signed on conditions: V1 (the rule for an empty cell, with its planted case),
V2 (hold the results by ID and the other parts of a grid, or say that only
cells are held), V3 (at least a missed cell alone, a lost column alone and
the exit code of `main`), V4 (both obstacles of the age groups in ADR-028 and
the backlog record). The run with `--build` comes before the merge, as the
report says. The reported result itself stands: with V1's rule corrected and
by ARD ID, nothing the edit changed was missed.

### How the review was settled (by the author, 2026-12-22)

- V1: the rule holds for a place that shows no result in either build
  (`predict`); the planted case is `test_planted_cells_without_a_result`.
- V2: `hold` holds the changed results by their ID to the reached analyses,
  and the other parts of a grid to the outputs with a reached cell. An output
  that one build lacks counts with all its cells.
- V3: tests for a missed cell, result, column and title alone, for the exit
  code of `main`, for `--build` and for the stale list; `after` stops when a
  dataset changed that is not stale. The defects P1 to P19 were planted again
  without P16, and four more (V1's rule, the results, the other parts, the
  new stop): each is seen.
- V4: both obstacles are in the backlog record and in ADR-028 (text approved
  by the base session for the owner, 2026-12-22).
- V5, V7, V10: in the same text of ADR-028, and in the report.
- V6: the report says what the planted defect of the run shows.
- V8: the docstring says that the output of a build that fails may name a
  term and is not to be pasted.
- V9: the report cites std-2a.md; a result is an ARD row, as in the loop.

### Addendum: the fixes (050aad0a)

The same reviewer, 2026-12-22. Nothing was fixed in the author's branch.

**Read.** `git diff eb3ee568..050aad0a`, "How the review was settled", and the
corrected text of ADR-028 as a diff that is not committed. The review stands
in std-3.review.md as it was written.

**Run**, in the worktree at `050aad0a`:

- `python -m pytest -q tests/unit/test_csr_edit.py`: 10 passed; `ruff check`
  on the two files: passed.
- The script's own `main()` once, with no option: the lines of the report, 0
  problems, exit 0. Its two sides at 7 days were kept for the experiments.
- 28 defects planted one at a time, the unit tests run on each: 23 seen, 5
  not (W2, W5, and P16, which the report names).

#### The findings of the review

- V1: met. The planted case (3 p-values go, their rows stay) now gives 3
  missed cells. The first rule, planted again, is seen. The run keeps 1,270
  predicted and 0 missed.
- V2: met. Results are held by ID. A title and a footnote changed in 14-7.04
  give 2 missed parts. An output one build lacks is counted, no KeyError.
- V3: met in `hold` and `main`; W2 is what is left.
- V4: met in the backlog record; in ADR-028 once the diff is committed.
- V5: met in the diff ("every cell below the header").
- V6: met: the report says what the plant shows; but see W3.
- V7: met in the diff. The commit of the finished build is still to be named,
  with the run with `--build`.
- V8: met by the docstring.
- V9: met, but for one new sentence (W6).
- V10: met in the docstring, the report and the diff. docs/state/std.md still
  does not name the script or the record.

With one analysis taken out of the graph, the script now calls missed every
changed result of it, by ID, for each of the eight analyses that have one:

```
Any_PboHigh 1   Any_Summ 4      Soc_PboHigh 2   Soc_PboLow 1
Soc_Summ 10     SocPt_PboHigh 2 SocPt_PboLow 1  SocPt_Summ 22
```

#### What was asked

- **Data-driven groupings left out of `analyses`** (csr_edit.py:95-97). No
  miss can hide there, and not even the false alarm occurs. `ars.reads` names
  the variable of every grouping an analysis uses, so an analysis with a
  grouping on a reached column is reached without following the grouping.
  Tried from TRTEMFL, AEDECOD, AEBODSYS and ADCM.CMDECOD: the same analyses
  as `kit_cells` finds, each time.
- **The lines printed** hold column names, output IDs, the four names of the
  parts of a grid, and counts. None of the 300 row labels of the two builds
  occurs in them. The problem line prints counts by kind.

#### New findings

**W1, should fix before the text is approved. "The finer half" is stronger
than the evidence.** The diff of ADR-028 says of the results, held by their
ID, that they "are the finer half of it". They are not finer: the graph
reaches 18 of the 22 analyses, which is every one on adverse events, so every
result below the header is predicted, as every cell is. What the ID gives is
another thing: no shift of rows can hide a miss. Proposed: "the results are
held by their ID, so no shift of rows can hide a miss among them, but they
are predicted as widely: 18 of the 22 analyses, every one on adverse events."

**W2, should fix. Two sentences on the tests say more than the tests.**
std-3.md:929 says a column, a result, a cell and a title are each planted
alone. The column and the title are planted together
(test_csr_edit.py:99). std-3.md:933 and std-3.review.md:1003 say that all of
P1 to P19 but P16 are seen. P11 and P12 are seen when planted in `hold`. In
`run`, where they were first planted, they are not: with the problem raised
for missed cells only, or for missed columns only, 10 tests pass, since the
one case of `run` with a miss has every kind at once. Fix: assert
`missed(script, sides[0], sides[0], ()) == {"columns": 1}`, and give `run`
one case for a missed cell alone and one for a lost column alone (a stand-in
for `hold` is enough); or word the sentences to what is tested.

**W3, should fix, one line. The plant of the run became weaker.**
csr_edit.py:199 takes any missed kind as "found". The first version counted
missed cells. TRTEMFL taken out always loses the changed columns, so the
plant is found whatever happens to cells and results. Shown: `run` with a
`hold` that never counts a missed cell or result ends with no problem, and
prints NOT predicted {'columns': 4, 'other parts': 1}. The unit tests do see
that defect. Fix: ask for columns, results and cells, each, in `planted`.

**W4, note.** The comment at csr_edit.py:95-97 is true but names a false
alarm that cannot occur. Proposed: "an analysis reads the variable of its
groupings (`ars.reads`), so a grouping on a reached column needs no step of
its own".

**W5, note.** Two more plants the tests do not see: an output one build lacks
is skipped (`&` for `|` at csr_edit.py:123), and the elements not passed to
`affected_analyses`. The code is right in both. The first was tried on the
pilot's sides, both ways (5 missed cells for 14-5.01, 138 for 14-7.04 and its
4 parts); the second changes nothing, as the elements are ADaM columns.

**W6, note.** std-3.md:914 says the 43 results are printed in 20 cells,
counted by the reviewer. The reviewer's 20 are the printed results whose text
changes. They hold 42 of the 43 ARD rows; the last stands in a 21st whose
text stays the same. Proposed: "the text of 20 printed results changes".

**W7, note.** The other parts of a grid are held only in an output with no
reached cell. A title and a footnote planted in 14-5.01 are printed ("other
parts changed") and are no problem. The loop does the same, and the diff of
ADR-028 says so. The docstring (lines 13-18) reads as if all were held; it
lacks "of an output with no reached cell".

#### Not checked

- The run with `--build` against a finished build (known to be open).
- A full run with a defect planted in it; the gate, the whole unit suite, CI.
- How the author planted P1 to P19 again: only the reviewer's own plants
  were run.

#### Verdict

The conditions V1 to V4 are met, V4 with the diff of ADR-028 once it is
committed. Signed on two small conditions: W1 (the sentence, before the text
is approved) and W2 (the two cases, or the sentences). W3 is recommended with
them. Done as proposed, they need no further pass. The run with `--build`
comes before the merge, as before.

### How the addendum was settled (by the author, 2026-12-22)

- W1: the base session had the sentence taken out before the text was
  committed (`88d5f326`). ADR-028 says: the results are held by their ID, so
  a row that goes does not move them; the edit reaches 18 of the event's 22
  analyses.
- W2: `run` has a case with a missed cell alone and one with a missed column
  alone, and `hold` one with a column alone.
- W3: the planted defect counts as found only when it misses columns, results
  and cells, each; the case "half a plant" holds that.
- W4: the comment says what `ars.reads` does.
- W5: a build without the output is a case of the tests. The elements are
  passed to `affected_analyses` as they were.
- Planted again on the last code: the reviewer's P1 to P19 without P16, in
  `hold` and in `run`, V1's rule, W3 and W5 and others of the author's, 26 in
  all; the 13 tests see each. The run on the pilot prints the lines of the
  report.
- W6, W7: the report and the docstring say it so. docs/state/std.md names the
  script and the backlog record.
