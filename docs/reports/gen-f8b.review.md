# gen-f8b review (rule R7), pass 1

Reviewer: a fresh-context reviewer subagent (rule R7). It took no part in the
work and started from the brief alone. It read the code, the git history and
the documents. It ran no test, no kit generation, no CDISC CORE, no gate and
no heavy command, because the heavy slots of the shared machine were full. It
ran only Windows git (`git show`, `git diff`, `git log`), searches inside the
checkout, and a byte count of the new files in Python with no imports.

Branch `track/gen`. Reviewed:

- commit 7c532b6 (parent 3096574): src/specfirst/gen/errors.py (new),
  kits.py, plant_demog.py (`table`, `_arm_column`, the ten callers),
  plant_socpt.py, tests/unit/test_gen_plant_limits.py (new),
  tests/unit/test_gen_plant_demog.py (the F8 section, lines 344-422) and
  tests/unit/test_gen_parts.py;
- the uncommitted documents: docs/reports/gen-f8b.md, except "The byte
  compare", "Gates" and "Verdict", which still hold placeholders
  (COMPARE_RESULT, GATES_RESULT, VERDICT); docs/state/gen.md, "Known limits
  of the plants" (lines 590-619) and the Next paragraph (621 on); and
  docs/lessons.md, row 234.

Not covered: the byte compare of the 199 studies and the gates (gen-2c,
gen-1b and gen-2a on clean clones, A5, ASCII, ruff, lessons, pushcheck) were
still running when this pass was written. A later pass covers them, the three
placeholder sections of the report, and the fixes of the findings below.

## What holds (checked)

1. Item 1 is done as approved. errors.py defines `KitError(RuntimeError)` and
   `PlantLimit(KitError)`. kits.py imports KitError from errors.py and no
   longer defines one, so `kits.KitError is errors.KitError` (the test is at
   test_gen_plant_limits.py:32-37). PlantLimit is raised at exactly the three
   limits: plant_demog.py:571 (`_fit`), plant_demog.py:1677 (`_rounding_half`)
   and plant_socpt.py:624 (`_zero_count`). It is also raised at the refusal of
   item 2 (plant_demog.py:184), which base approved. The joined texts of the
   three limits are, character for character, those at 3096574 (549, 1655 and
   624). No other raise changed. The other RuntimeErrors of the plants stay as
   they were.
2. Item 2 is done as approved. In `_arm_column` (plant_demog.py:176-188), an
   arm in one column gets `next(iter(counts))`. That is the column of the
   arm's first own subject in the order of `members`, because a Counter keeps
   insertion order, and so it is the column `arms.setdefault(ARMCD, group)`
   gave at 3096574:161-162. The dict `own`, and with it `Table.arms`, keeps
   the old order of the arms, which `_arms_of` (1772-1774) reads. An arm in
   more than one column gets the named column if it stands in it. Otherwise
   it raises PlantLimit naming the arm, each column with its count, and the
   named label, as approved. Only the planting side reads the map:
   `_arm_columns` (465), `_arms_of` (1772) and `_hold`/`_Hold` (2081, 1981).
   The finders, which call `table` on the check side, read only the columns,
   so the only change they can see is the new refusal.
3. The ten callers of `table` in plant_demog.py and the six calls in the tests
   all pass the design. src/, tests/ and scripts/ hold no other caller.
4. The report's line references are right: 465, 1772, 2081, 1981, 571, 1677
   and 624 at 7c532b6, and 161-162 at 3096574. The src/ and tests/ of c9860cd
   are the same as those of 3096574, as the report says. The state note's
   numbers (the seeds of each limit, 16 of 160 or 10.0%, 15 or 9.4% before
   the fix, seed 3) match docs/reports/gen-f8.md, "The sweep".
5. The state note does what base's item 3 asks: the heading, the rates and
   seeds, the class the limits raise, and that no gate seed meets one.
   standard/BACKLOG.yaml does not change.
6. The planted defects pA, pB and pC are real failure modes. pA is the old
   rule. pB names a column the arm may not stand in. pC is a PlantLimit
   outside KitError, which every `except kits.KitError` would miss. In the
   output shown, each fails the tests that should catch it.
7. The new and changed files are ASCII with LF line ends: no CR and no byte
   above 127 in the report, gen.md, lessons.md, errors.py, the two test files
   or plant_demog.py. The report, the diff of the documents and the new files
   hold no user path, e-mail address or token.

## Findings

1. BLOCKING (the condition: fix the wording or show the data).
   docs/reports/gen-f8b.md:84-124 ("Where the map met a split arm") and
   docs/state/gen.md:613-619. The recheck of seed 152 does not look where
   seed 152 met the watcher. And the claim "So the rule changes no map the
   corpus reaches" (line 123) is wider than the runs shown.
   - The first run stopped with a KeyError on seeds 43, 75 and 152 (line
     112). It stopped inside the in-memory plant of `kits.m1_design`
     (`_in_memory` calls `study.simulate`, kits.py:405-416, for
     `fisher_walk` and `fisher_variants`). The KeyError hit only 3 of 181
     studies, although many designs get such a plant. That suggests the
     watcher evaluates `column_label` only for an arm that is split. If so,
     those three seeds met a split arm in an in-memory plant.
   - For the design that m1_design returns, the in-memory plant calls
     `study.simulate` with the same arguments as `study.generate`, so for 43
     and 75 the lines of `demog_split2` cover it. Seed 152's study is on
     ('randomized', 'actual', 'same_as_planned') with no split (line 120). No
     plant of its final design can split an arm. So what the first run met
     for seed 152 was in a design that m1_design passed over. This is an
     inference from the report's own description, because the report does
     not say what seed 152 met.
   - `demog_split2` "records nothing there" (line 115). So neither run
     watched, with the right design, a split arm in the plant of a
     passed-over design. That is where the new rule can still change
     something. The map feeds `_arm_columns`, `_arms_of` and `_hold`, so it
     shapes the plant, then the Fisher tables, then whether the design is
     passed over and which design the kit gets. The rule can also raise
     PlantLimit inside m1_design. This is the very question of base's recheck
     of seed 152, and line 116 presents the recheck as its answer.
   - The run also leaves out `kit_seed("gen-1b", 1..8)` without a word.
     Those are eight m1 studies of the 199 (docs/reports/gen-f8.md:373), and
     "the corpus" at line 123 includes them.
   Fix (either one). (a) On the tree before the change, run the watcher again
   with the design taken from the call itself: wrap `study.simulate` and keep
   its `design` argument, so the in-memory plants of `m1_design` are watched
   with the right design. Cover seeds 43, 75 and 152 at least, and
   `gen-1b:1..8`. For each seed, report the designs passed over, the split
   arms, the map and `column_label`. Or (b) say plainly, in the report and to
   base, that the recheck saw seed 152's own study only. Say that what seed
   152 met in the first run was in the plant of a passed-over design, which
   neither run watched, and that only the byte compare covers seed 152 and
   `gen-1b:1..8`. Then narrow line 123 and state note 617-619 ("in the sweep
   and the gates the arm always stood in the named column") to what was
   watched, or tie them to the byte compare once it is done.

2. Non-blocking. docs/reports/gen-f8b.md:48-63 ("Why no kit written before
   changes"). The conclusion holds, but the list of handlers is incomplete.
   It does not name these handlers of gen.kits.KitError:
   - gen/command.py:269 (`specfirst gen kit|kits`, in the same process, kits
     of the slice only);
   - gen/gate2.py:97, 127 and 151, gen/gate2c.py:185, gen/layoutcheck.py:136
     and score/gate.py:397. All of them wrap `generate_apart`, whose parent
     process raised KitError before too. Only the tail of its message
     changes, from a traceback to "cannot write the kit: <reason>". The
     handlers that read the text (gate2.py:153, gate2c.py:187) never read
     the text of a limit.

   It also does not name these other handlers:
   - the `except Exception` of exam/command.py:121, progress.py:190 and 243,
     and score/kit.py:709, and the BaseException handlers of
     resources.py:905 and 958, none of which reaches a plant;
   - tests/unit/test_gen_plant_vitals.py:82, an `except RuntimeError` around
     `study.simulate`, which still catches a PlantLimit.

   The handlers in cli.py:534, edit/, harness/pilot.py, kit.py, machine/,
   recompute/, reproduce.py, score/command.py and score/kit.py:757 catch
   other classes that are also named KitError.
   Fix: add one sentence that names these handlers. Also, the phrase "a
   caller that catches KitError skips the kit" (in the report, and in the
   state note at line 598) is not true of any caller in src/ today: each one
   reports a failure. No caller skips the kit and goes on. Write "can skip",
   or say what each caller does.

3. Non-blocking (R5). Two assertions in the new tests have never been seen to
   fail on a planted defect.
   (a) `assert not out.exists()` (test_gen_plant_limits.py:29).
   `kits.generate` makes the folder only in `study.generate`
   (study.py:213). A limit met inside `kits.m1_design` ends the kit before
   the folder exists, and the assertion then holds whatever the clean-up
   does. In the run of line 107, 9 of the 16 limits were met inside
   m1_design (FAIL-design). The report does not say where seeds 17, 159 and
   100 meet their limits, and no planted defect touches the clean-up
   (kits.py:297-299).
   (b) The text checks of `test_a_split_arm_not_in_the_named_column_is_refused`
   (test_gen_plant_demog.py:421-422). pA and pB both stop at "DID NOT RAISE",
   so the approved content of the message (the arm, the columns with counts,
   the named label) has never failed a run.
   Fix: plant pD (the message without the counts, or without the named label)
   and pE (no `shutil.rmtree` in the except of `kits.generate`), and show
   that the tests fail. Or name, for seeds 17, 159 and 100, where each limit
   is met (with or without a folder). If all three are met before the folder
   exists, drop "leaves no folder" from the test's docstring and from the
   state note at line 599. (Optional: no test has a split arm whose named
   column holds the fewest of its subjects. That is the case where a "most
   subjects" rule would differ from the approved one.)

4. Non-blocking (R8). docs/reports/gen-f8b.md:98, "$ (the studies of a split
   arm, and the count)", is not a command. The summary at line 107 merges two
   runs (`demog_split.py`, with its KeyErrors on 43, 75 and 152, and
   `demog_split2.py`) by a step the report does not show. Fix: show the
   command that filters and counts, and say which output file each line comes
   from.

5. Non-blocking. docs/state/gen.md:603-605 cite plant_demog.py:1677 and 571
   and plant_socpt.py:624, which are lines of 7c532b6, without naming the
   commit. The Next paragraph (lines 631-635) cites the same raises as
   plant_demog.py:1655 and 549, and the old map as 161-162, which are lines
   of 3096574. So one page gives two line numbers for the same raise. Fix:
   name the commit in both places, or cite the functions instead (`_rounding_half`,
   `_fit`, `_zero_count`, `table`).

6. Non-blocking. docs/state/gen.md:592-595. "limits of the plants of m1"
   reads as the whole list. Fix: say that these are the three limits gen-f8's
   sweep met, and that other refusals of the same kind stay RuntimeError, as
   base scoped item 1 to the three. Examples are plant_vitals.py:900 (no cell
   of the vital signs table can carry a mean at a rounding half) and
   plant_socpt.py:585 (no term can reach a rounding half). Also, the sentence
   "If one later needs a real fix, it gets its own issue then, with the text
   put to the owner" is not in item 3 as given to this review. Keep it only
   if it is base's word, and say so.

7. Non-blocking. docs/lessons.md:240 (row 234). Its remedy, "or record
   nothing until the design is known", is what `demog_split2` did. It left
   the in-memory plants of `kits.m1_design` unwatched (finding 1), and those
   plants decide which design a kit gets. Fix: make the remedy "take the
   design from the plant's own call" (the `design` argument of
   `study.simulate`, or `Planter.ctx.design`), so that the draw of a design
   is watched too.

## Verdict

Pass 1: SIGNED on conditions (findings 1)

The code of 7c532b6 does what base approved and nothing more. The condition
is about the corpus claim and the recheck of seed 152 (finding 1): fix the
wording, or show the data. Fix findings 2-7 together with the documents. None
of them needs a change of code. The byte compare and the gates were still
running when this pass was written. A later pass covers them, the three
placeholder sections of the report, and the fixes of these findings.

## Pass 2

Reviewer: the same fresh-context reviewer subagent, with the context of
pass 1. The limits were the same: no heavy command, no pytest, no kit
generation. It read the documents, used Windows git, and ran three short
scripts of the executor's scratch folder (`$F`) on the outputs there. The
scripts were compare.py, reasons.py and demog_summary.py; they read text
files and import only re, sys and collections. In `$F` it read only the
files the coordinator named: after.out, after_b.out, compare.py, reasons.py,
hashsweep.py, demog_summary.py, demog.out, demog2.out, d152.out and
plants2.out.

The code is still 7c532b6: `git log` has no newer commit, and `git status`
shows changes only under docs/. Reviewed, all uncommitted:

- docs/reports/gen-f8b.md, except "Gates" and "Verdict", which are still
  placeholders;
- docs/state/gen.md, "Known limits of the plants" and Next;
- docs/lessons.md, row 234;
- the new file docs/reports/gen-f8b.gen-1b.7c532b6.gate.log.

### The findings of pass 1

1. Fixed, by option (b). "Where the map met a split arm" now says what was
   watched and what was not. It ties the claim about the corpus to the byte
   compare, which can carry that claim: hashsweep.py calls `kits.m1_design`,
   so the in-memory plants of every design drawn run in the same process. A
   PlantLimit there would show as a new failure (KITERROR-design), and a
   changed design as another hash. I checked after_b.out: 199 studies in both
   runs, 183 with the same bytes, 16 failing in both, and seeds 43, 75 and
   152 and `kit_seed("gen-1b", 1..8)` among the 183. The recheck of seed 152
   ended before the compare ran. d152.out was written at 07:45Z. The
   compare's job waited behind the clean clone of gen-1b, which held its slot
   from 07:41:52Z (the lock lines of after_b.out), and took a slot only after
   42 minutes. One sentence is wrong (finding 9).
2. Fixed (report lines 60-74). Every handler I listed is named, and "skips"
   is now "can skip".
3. Fixed. The outputs of pD and pE in plants2.out match the report. In
   after_b.out, seeds 17 and 100 end inside `kits.m1_design`
   (KITERROR-design) and seed 159 ends in `study.generate` (FAIL PlantLimit).
   That fits pE failing only on [rounding-half].
4. Fixed. demog_summary.py, run again on demog.out, demog2.out and d152.out,
   prints exactly the lines shown. The three KeyError lines are lines 67, 99
   and 176 of demog.out.
5. Fixed. The state note gives the functions and the lines at 7c532b6, and
   names the commit. The Next paragraph gives the functions and "161-162 at
   `3096574`".
6. Fixed. The function names are right: `plant_vitals._rounding_half` raises
   at plant_vitals.py:900 and `plant_socpt._rounding_half` at
   plant_socpt.py:585. Base's sentence is now attributed to base, in the
   words the coordinator quoted.
7. Fixed, except for one phrase that has the same error as finding 9.

### The byte compare (checked)

- compare.py and reasons.py, run again on after.out and after_b.out, give
  the output the report shows: "base 199 studies, after 199; in both 199",
  "fails both: 16", "ok, same bytes: 183", and "failing before 16, after 16,
  same reason text 16".
- The failure lines of after.out cite plant_demog.py:1655 and 549, which are
  lines of 4e0c4ee and of 3096574. Those of after_b.out cite 1677 and 571,
  which are lines of 7c532b6. The root printed in after_b.out is `$F/f8b`.
- `git diff --stat 4e0c4ee 3096574 -- src/specfirst/gen` is empty. Apart
  from it, the two commits differ only in compile/gate.py,
  compile/versions.py and gates.py, and in version 4 of the standard, which
  the default pair (catalog@3) does not read.
- The KITERROR-design lines do not print the class of the error. That they
  are PlantLimits follows from their text, which is the same as before, and
  from the unit test, which asserts PlantLimit for seeds 17 and 100.
- The conclusion holds: no byte of the corpus changes, and the refusal of
  item 2 is met by no study of the corpus.

### New findings

8. CONDITION. docs/reports/gen-f8b.md:351 says reasons.py compares "its
   first 90 characters". In fact, hashsweep.py prints `str(error)[:160]`, in
   both its FAIL and its KITERROR-design lines. reasons.py removes the class,
   the place, the study and the time, and compares all that is left. That is
   the whole message for the 8 body-mass-index and zero-count failures. For
   the 8 rounding-half failures it is the first 160 characters, which end
   "can carry a me". Fix: write "its first 160 characters (the whole text
   for 8 of the 16)".

9. CONDITION. docs/reports/gen-f8b.md:146-148, "What was not watched", says
   seed 152 met its split in "a design m1_design passed over, or another
   value of a decision of the demographics table that `fisher_variants`
   tries (kits.py:446)". The second alternative is wrong, for two reasons.
   - `fisher_variants` plants nothing for another value. It reuses the
     in-memory plant of the kit's own vector,
     `_in_memory(catalog, design, seed, vector, which, memo)` at kits.py:479,
     with the memo it shares with `fisher_walk` (kits.py:434). From that
     plant it only computes the Fisher tables of the other values.
   - The in-memory plant of the design that m1_design returns passes the
     same arguments to `study.simulate` as `study.generate` does. Every
     `table` call of a plant uses the kit's own view: `_now` uses
     `p.view(FAMILY)`, and the finders use the `_decisions(view)` copy
     stored in each record. For seed 152 that view is "randomized" and
     splits no arm.
   So the split arm that seed 152 met was in a design that m1_design passed
   over. Fix: drop the second alternative. Lesson 234 has the same error
   (docs/lessons.md:240): change "the plants of the designs and decisions it
   passes over" to "the plants of the designs it passes over".

10. Non-blocking. docs/reports/gen-f8b.md:306 cites docs/reports/gen-f8.md,
    "The byte compare", but gen-f8.md has no section of that name. The 199
    studies are in "The sweep" (gen-f8.md:355, list at 370-375). Fix the
    name.

11. Non-blocking. docs/reports/gen-f8b.md:45-46 says "The other RuntimeErrors
    of the plants are invariants and stay." The state note now names
    refusals of the same kind that stay RuntimeError
    (`plant_vitals._rounding_half`, `plant_socpt._rounding_half`). Those are
    limits, not invariants. Fix: "The other RuntimeErrors of the plants stay:
    invariants, and refusals of the same kind that the sweep did not meet
    (docs/state/gen.md, "Known limits of the plants")."

12. Non-blocking. docs/state/gen.md:624-625 says "each ends as before, byte
    for byte". The 16 studies that fail have no bytes to compare. Fix: "the
    183 studies that are written have the same bytes, and the 16 others fail
    at the same limit with the same reason". Also, line 642 runs to about 110
    characters; wrap it like the lines around it.

13. Non-blocking (housekeeping). $F/d152.out starts with "not stopped: pid
    294360: f8-demog3, waiting for a slot, in fixed: a job of another
    checkout". The attempt to cancel the first job of the seed-152 recheck
    did not stop it, because `resources cancel` stops only a job of the
    checkout it runs in. If f8-demog3 is still waiting, it will take a heavy
    slot when one frees, beyond base's limit of two jobs for this session.
    Fix: confirm that it is gone, or cancel it from its own folder
    (`$F/fixed`).

A note for base, not a finding: the seed-152 recheck and the runs of pD and
pE ran without a slot, about 10 to 20 seconds each. The report says so.
Whether runs this short count as heavy is base's call.

The gate log docs/reports/gen-f8b.gen-1b.7c532b6.gate.log is at 7c532b6
(clean), with 8 of 8 checks PASS, "GATE gen-1b: PASS", and 4315 unit tests
passed. The new and changed files (the report, gen.md, lessons.md, the gate
log and this review) are ASCII with LF line ends. The lines this package
adds hold no user path, e-mail address or token.

Not covered: the gates gen-2c and gen-2a, and the sections "Gates" and
"Verdict" of the report. They were still running or still placeholders. Pass
3 covers them and the fixes of findings 8-13.

### Verdict

Pass 2: SIGNED on conditions (findings 8, 9)

The condition of pass 1 (finding 1) is met. The byte compare supports what
the report and the state note now claim. Findings 8 and 9 are two wrong
sentences about how the evidence was produced (plus one phrase in lesson
234). Neither changes the conclusion. Fix them before the commit; findings
10-13 should go in the same edit.

## Pass 3

Reviewer: the same fresh-context reviewer subagent, with the context of
passes 1 and 2. The limits were the same: no heavy command, no pytest, no
kit, no slot. It used Windows git and read the documents.

The code is still 7c532b6, and origin/main is still 3096574. Reviewed, all
uncommitted in the working tree:

- docs/reports/gen-f8b.md: "Gates", "Verdict", the new paragraph on slots in
  "The tests that fail first", and the fixes of findings 8-12;
- docs/state/gen.md: the gen-f8b entry under "Passed", "Known limits of the
  plants" and "Next";
- docs/lessons.md, row 234;
- the three gate logs docs/reports/gen-f8b.<wp>.7c532b6.gate.log, for
  gen-2c, gen-1b and gen-2a.

### The findings of pass 2

8. Fixed. gen-f8b.md now says reasons.py compares "its first 160
   characters".
9. Fixed. "What was not watched" now places seed 152's split in the plant of
   a design that m1_design passed over. It says that `fisher_variants` reads
   the plant of the kit's own vector (kits.py:479, with the memo of
   kits.py:434). Lesson 234 now reads "the plants of the designs it passes
   over".
10. Fixed. The report now cites gen-f8.md, "The sweep".
11. Fixed. Item 1 now says the other RuntimeErrors of the plants stay, both
    invariants and refusals of the same kind, and points to the state note.
12. Fixed. The state note now says that the 183 written studies are the same
    bytes and that the 16 others fail at the same limit with the same reason.
    No prose line of the new text in gen.md runs past 80 characters.
13. Accepted as reported. The coordinator reports that f8-demog3 (pid
    294360) was confirmed gone, and that no gate or hold job of the session
    was left after the app restarted at about 11:27Z, which stopped every
    heavy job. I could not check processes myself without running a command
    in WSL.

### The gates and the light checks (checked against the logs)

- Each of the three logs starts "gate <wp> at commit
  7c532b647bfe9e4804116cfac3ed4de51ab9ca44 (clean)" and ends "GATE <wp>:
  PASS". The check lines and their seconds in the report match the logs:
  - gen-2c: 12 checks, lines 399-411 of its log;
  - gen-1b: 8 checks, lines 193-201;
  - gen-2a: 13 checks, lines 440-453.
- Unit tests: "4315 passed, 109 deselected" in all three logs (gen-2c line
  139, gen-1b line 90, gen-2a line 139).
- Kits: "10 kits of the set 'gen-2c', scope m1: P1 to P4 hold for every kit"
  (gen-2c line 272) and "10 kits of the set 'gen-2a': P1 to P4 hold for every
  kit" (gen-2a line 337).
- Separation: "0 holes in the matrix of 10 kits" in both (gen-2c line 352,
  gen-2a line 393).
- The logs of gen-2c and gen-2a name other jobs that held slots since
  11:29:51Z to 11:31:22Z. That fits the report's statement that both logs
  come from the runs that started again after the restart at about 11:27Z.
- Light checks: "1 commit, 7 files, 189 lines scanned" in the pushcheck of
  `origin/main..HEAD` fits 7c532b6 (7 files, 189 insertions).
- The two new logs are ASCII with LF line ends, and hold no user path,
  e-mail address or token.
- Every item of base's list of gates is in "Gates": gen-2c, gen-1b and
  gen-2a on clean clones, the byte compare, A5, ASCII, ruff, lessons,
  pushcheck, and this review.
- The claims of "Verdict" match the report's own sections and the logs: the
  three items, 6 of 7 new tests failing first, pA-pE, 183 + 16 of 199, the
  three gates and the light checks.

### New findings (none blocking)

14. Non-blocking. docs/reports/gen-f8b.md:371-373 calls gen-1b "the probes
    of the slice". gen-1b is the gate of gen-1 for every decision of M1: it
    runs the checks of gen-1a on the ten studies of scope m1, gen-1b-1 to
    gen-1b-10 (gates.py, the comment above "gen-1b"; the log's checks are
    identical hashes, CDISC CORE, controlled terms and probes, all on m1).
    Fix: "gen-1b (the studies of m1)". Also, at line 428 the unit-test
    numbers are given for "(gen-2c and gen-2a; ...)", but gen-1b ran the same
    4315 tests (its log, line 90): write "all three". And "0 holes in the
    matrix" is the result of the separation check, not of the kits check.

15. Non-blocking. The paragraph on slots in "The tests that fail first"
    (lines 233-238) does not name `$F/wrongmap.py`. The report shows that
    run as `$ python $F/wrongmap.py`, with no `hold`, and it draws the design
    and the visible data of base's seed. If it ran without a slot, add it to
    the list and to the matching sentence of "Verdict". If it ran under a
    slot, show the `hold`. Otherwise the paragraph is accurate, as far as the
    outputs shown go: the seven tests at 16.47 s and 19.81 s, the six files
    at 1024.54 s, pA-pE at 17 to 31 s, A5 at 16.79 s, the seed-152 recheck
    at 10.7 s. The watcher's two runs (demog.out, demog2.out), the byte
    compare and the gates took a slot.

16. Non-blocking. docs/state/gen.md, "Passed":
    - The gen-f8b entry says "gates passed" but not the review. Once this
      pass is in, add "review signed in pass 3", as the entries above it
      do.
    - The gen-f8 entry just above it (unchanged by this package) still says
      "on `track/gen`, to be merged into `main` after base's check", but
      3096574 is that merge. The new entry itself says it starts "from
      `main` `3096574`". Fix: say gen-f8 is on `main` at `3096574`.

A note for base, not a finding: the list of runs without a slot is now
longer than what pass 2 saw. It includes one pytest run of 17 minutes (the
six files, 199 tests). CLAUDE.md sends "other heavy commands" through
`python -m specfirst.resources hold`, and the report states the runs
plainly. Whether a run of that length on a full machine counts as heavy is
base's call.

### Verdict

Pass 3: SIGNED

The code of 7c532b6 does what base approved and nothing more. Base's
condition (no byte of gen-f8's corpus changes) is shown by the byte compare.
The gates gen-2c, gen-1b and gen-2a pass on clean clones of 7c532b6. The
conditions of passes 1 and 2 (findings 1, 8 and 9) are met, and findings
10-13 are fixed or accepted. Findings 14-16 are small wording fixes in the
documents. They should go into the same commit, and they need no further
pass.
