# Review of read-3b (rule R7)

Reviewed: track/read at `7a773c3` (HEAD), the three commits after the merge
`5ad0a84`: `81cc211` (report draft, lesson 233), `480d95f` (the four round
records), `7a773c3` (report finished, docs/state/read.md). A fresh-context
session, 2026-12-14. Measured against PLAN.md 13.6 (read-3 and its gate),
ADR-038 ("The cost of the first live round", decisions 5 and 6, "For the
owner"), base rule 1 (words) and base rule 2 (blocking).

Not opened: any run, task, kit, seed, ledger or transcript, and nothing
outside the worktree (ADR-041). The review rests on the repository and the
report only; what the report says of the runs is held to its own quoted
output and to the code.

## What I read

- docs/reports/read-3b.md (all 800 lines); the diff `5ad0a84..HEAD` of
  docs/lessons.md and docs/state/read.md; the four round records.
- PLAN.md 13.6 (read-3, its gate); docs/decisions/ADR-038.md ("The cost of
  the first live round", "For the owner"); docs/rounds/README.md.
- src/specfirst/harness/adapter.py (`ALLOWED_TOOLS`, `settings`,
  `command`); harness/runs.py (`HOME_DENIED`, `required_roots`,
  `protected_roots`, `charged`, `spent`, `cap_budget`, `cap_problem`,
  `no_score`, `score_reasons`, `_candidate`); harness/repeats.py (header,
  `collect`, `spread`, `difference`, `_changing`); harness/command.py (the
  parser of `run pilot`); harness/pilot.py (header); score/reading.py
  (header); score/rounds.py (header, `build_counts`, `changed_outside`);
  score/layers.py (`score`); gen/kits.py (`SPLIT_PLAN`, `split_of`);
  gen/documents.py (`TIER_PLAN`); gen/splits.py (`SEEN`).
- kits/cdiscpilot01/gold/decisions/safety.jsonl and efficacy.jsonl;
  docs/reports/slice-ae-summary.md (pilot table, "Checks", the pilot score
  of arm R); kits/seen.yaml at HEAD, at `5ad0a84`, `81cc211` and on main.

## What I ran (R8)

Windows git from the worktree; `specfirst` under WSL as root with
`. scripts/env.sh`. Scratch scripts lay outside the repository.

    $ git rev-parse --short HEAD; git log --oneline 5ad0a84..HEAD; git diff --stat 5ad0a84..HEAD
    7a773c3
    7a773c3 read-3b: the report with the round records and its commands; state
    480d95f read-3b: round 1 of the four units of the slice, split dev
    81cc211 read-3b: the first live round's report (draft) and lesson 233
     docs/lessons.md                             |   1 +
     docs/reports/read-3b.md                     | 800 ++++++++++++++++++++++++++++
     docs/rounds/mod-ae-emergence/round-001.json | 722 +++++++++++++++++++++++++
     docs/rounds/mod-populations/round-001.json  | 684 ++++++++++++++++++++++++
     docs/rounds/mod-treatment/round-001.json    | 684 ++++++++++++++++++++++++
     docs/rounds/tfl-ae-summary/round-001.json   | 662 +++++++++++++++++++++++
     docs/state/read.md                          |  46 +-
     7 files changed, 3582 insertions(+), 17 deletions(-)

    $ specfirst round check; echo exit $?
    round check: 0 problems
    exit 0
    $ specfirst round show docs/rounds/*/round-001.json; echo exit $?
    round 001 of mod-ae-emergence (module), dev: one end-to-end row per line
      docs R C catalog claude-code claude-opus-5-5: runs 15
        visible  decisions 73/75  ADaM printed 39862/39862  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
        twin     decisions 73/75  ADaM printed 44599/44599  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
      docs R C notes claude-code claude-opus-5-5: runs 15
        visible  decisions 74/75  ADaM printed 40020/40020  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
        twin     decisions 74/75  ADaM printed 44766/44766  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
      units on the path: mod-ae-emergence 230d80ceb478, mod-populations f2d0afb04259, mod-treatment 66ba06a232a6, tfl-ae-summary 4a79d4512ced
    round 001 of mod-populations (module), dev: one end-to-end row per line
      ... (decisions 69/69 catalog, 66/69 notes; the other columns as above)
    round 001 of mod-treatment (module), dev: ... (decisions 90/90, 90/90)
    round 001 of tfl-ae-summary (table_family), dev: ... (decisions 105/105, 105/105)
    exit 0

The rows are those of the report (lines 767 to 798), line for line.
`round check` ran without `--ledger` (the ledger lies outside the worktree).

    $ specfirst pushcheck commits 5ad0a84..HEAD
    pushcheck: 5ad0a84..HEAD: 3 commits, 8 files, 3586 lines scanned; 0 findings
    $ python -m specfirst.lessons --against origin/main
    lessons: 233 rows, numbered 1 to 233, and none of the new ones is on origin/main

Secrecy scan of the added lines (`git diff 5ad0a84..HEAD -U0 | grep '^+'`)
and of the seven files:

    kit ID form (sf + 6 of [a-z0-9]):     no match
    (R-)task-<hex>:                       R-task-3fbe9c111394 (6), task-3fbe9c111394 (1): the pilot's, public
    [A-Z]:/Users/<name>:                  C:/Users/<user> (14), C:\\Users\\<user> (1): placeholders only
    e-mail form:                          no match
    non-ASCII bytes, CR:                  0 in each file
    hex runs of 12 or more, report:       unit hashes, core 57a75acf07a8, machine d3ff01b7d7a0,
                                          the pilot's task hex, two float tails of the CLI's cost
    hex runs of 12 or more, records:      the same hashes in full, and the commit 81cc211

The costs, recomputed from the report's run table (lines 444 to 473):

    total 22.6701   (the 4-decimal values; the records' 22.6702 sums the unrounded costs)
    notes   n 15 sum 11.2910 mean 0.7527 min 0.6801 max 0.8997 turns 18 to 26
    catalog n 15 sum 11.3791 mean 0.7586 min 0.6606 max 0.8653 turns 35 to 39
    wall 60.2 to 115.1 s
    runs 28, 29, 30: left of the cap 9.6003, 8.8610, 8.1090: budgets 9.6, 8.86, 8.11 (min(10, cap - spent), runs.cap_budget)
    before the pilot 22.6702 + 2 x 0.8997 = 24.47 <= 30 (runs.cap_problem: max(2 x dearest, FLOOR_USD 1.0))
    the spend table (lines 123 to 129) equals the run table, kit by kit

The round records, counts read with a scratch script:

    every record: cost.usd 22.6702, calls live 30, provenance fresh 30, kits by_split dev 5,
                  left_out all 0, failed {}, seen {seen 0, of 5} on both lines
    catalog line: not_scored.pending 20; build.visible.adam.waiting 317, twin 350; ard 463/463; cells 257/257; usd 11.3791, turns 548
    notes line:   not_scored.pending 0;  build.visible.adam.waiting 159, twin 183; ard 483/483; cells 267/267; usd 11.2911, turns 316
    mod-ae-emergence, reading.asks: catalog given 4, gold 6, hits 4; notes given 5, gold 6, hits 5

The seen list:

    $ git show 5ad0a84:kits/seen.yaml | grep -v '^#'      (81cc211 and HEAD the same)
    format: 1
    seen: []
    $ git show main:kits/seen.yaml | grep -c 'kit:'        (4 distinct kits, 4 units each)
    16
    $ git log -1 --format='%h %ad %s' --date=iso c6bd75b
    c6bd75b 2026-12-14 18:12:06 -0500 #37: the four dev kits of ADR-016 marked seen (ADR-041, For the owner, C)
    $ git merge-base --is-ancestor c6bd75b HEAD; echo $?
    1

## Checked and found right

- The spread table (lines 145 to 166) and the changing decisions (168 to
  170) agree with the `run repeats` output (490 to 591); each claim
  "`catalog` above" is one of the code's lines (561 to 563, 569, 570, 577
  to 579), and no other is claimed.
- Cost per run: mean and range per condition (output 589, 591; recomputed
  above); ADR-038's USD 23.40; mean USD 0.7557; USD 23.3813 in all.
- The cap: `cap_problem` holds max(2 x dearest, USD 1); `cap_budget` gives
  min(budget, cap - spent); `run pilot` has no `--cap` (command.py,
  `p_pilot`). Report lines 110 to 112 and 133 to 136 hold.
- The adapter: `ALLOWED_TOOLS` is Read, Glob, Grep, Write, Edit and
  `Bash(bin/ask *)`, `Bash(./bin/ask *)`, `Bash(bin/check *)`,
  `Bash(./bin/check *)` with the `:*` forms; `command` passes
  `--permission-mode manual --permission-prompts none`. Lines 212 to 216
  hold.
- Protected roots: `HOME_DENIED` is .claude, Desktop, Documents, Downloads;
  `protected_roots` adds the kit's parent, the runs folder, the folder of
  the checkouts, the store, the seed's folder, SPECFIRST_DENY and the other
  task folders; no temp folder.
- The ask demo: 9 given, 12 in gold, 9 right, as the mod-ae-emergence
  record counts it (4 of 6 and 5 of 6); the table (196 to 201) matches the
  output (601 to 612); a study_input value counts only when asked
  (reading.py header); asks are read from the oracle's log
  (`runs._candidate`, `oracle.read_asks`).
- Denials: 53 in 30 of 30 runs, 44 and 9; the nine lines name 6 runs, the
  3 of `bin/ask` in kit 17 `notes` r3, kit 17 `catalog` r3, kit 27
  `catalog` r3.
- Splits and tiers: `SPLIT_PLAN` makes places 4 to 6 dev; `TIER_PLAN` gives
  16 full, 17 ask, 25 standard, 26 full, 27 ask.
- The pilot record against std-2 (safety.jsonl lines 35 to 41):
  `tfl.output.include` included, `conflict`, source `none`, two citations
  of SAP 13.1.1 (the heading; items 18 and 19); `tfl.ae.summary.rows`
  `stated_rows`, eight rows, `conflict`, `none`, citing SAP 11.4 (the
  sentence of `16/p13`), evidence the ARS example's eight analyses;
  `tfl.columns.arms`, `tfl.columns.total`, `tfl.rounding.rule` `default`
  with the values the report names. Unmapped: `16/p3` against
  `custom:socpt-fisher` (SAP 11.2), `32/p46` against `tfl.ae.socpt.counts`
  (`conflict`, subjects, SAP 13.2 Template 13), `10/p17` against
  `custom:eff-visit-record` and `custom:eff-mmrm-records` (SAP 8.1) are
  right; no record speaks of dermatologic events or the medication sort
  (`16/p9`, `18/p3`).
- The slice's pilot run listed 3 unmapped paragraphs and met `bin/check` by
  its absolute path once (slice-ae-summary.md lines 415 to 417, 823).
- Secrecy: no kit ID, no dev task or run ID, no seed or seed hash, no kit
  value, no user path, no e-mail in the committed files; kits by number
  only; the content check passes (`round check` 0 problems) and so does the
  push scan. Nothing here is a leak under base rule 2.
- Lesson 233: 4 cells, number 233 after origin/main's 231 and track/read's
  232. docs/state/read.md (read-3b paragraph, "What is left") agrees with
  the report but for R3B-1.

## Findings

### R3B-1: the seen list the report cites is empty in this checkout

- Where: docs/reports/read-3b.md:84-86; the round records' `seen`;
  docs/state/read.md:1075-1076.
- What: "No kit of the round is on the seen list (`kits/seen.yaml` and the
  seed's list of seen kits name kits 5, 6, 7 and 15 only), and each line of
  `run repeats` says "seen 0 of 5 kits"." kits/seen.yaml is `seen: []` at
  `5ad0a84`, `81cc211` and HEAD: it names no kit. Main's `c6bd75b`
  (23:12:06Z, after the merge `27b8869` into track/read, not in HEAD) marks
  four kits by seed_sha256. kits/seen.yaml never names a kit by number
  (its header). So the "seen 0 of 5" of `run repeats` and the `seen {0,
  5}` of the four records were counted against an empty list.
- Why: repeats.py header and `summary` (seen from the checkout's
  kits/seen.yaml), rounds.py header (`seen` from the checkout's list),
  gen/splits.py `SEEN = "kits/seen.yaml"`; the `git show` output above.
- Blocking: yes, report accuracy (a wrong statement and evidence that
  cannot show what it is cited for). Not a leak under base rule 2 as far as
  the repository shows: main's four kits are, by `c6bd75b`'s message,
  those of ADR-016, not of this round's numbers.
- Fix: say what was counted against what. Before the round records go to
  main, merge main's kits/seen.yaml (or main) and hold the five kits'
  seed_sha256 against it (`specfirst gen seen check`, or a seen count on
  the merged checkout), and quote that output. If any of the five is
  marked, the committed records are wrong and cannot be changed (ADR-039):
  say so and plan a new round number. Add one line to the state.

### R3B-2: the range is described as the code does not compute it, and two summaries over-read it

- Where: docs/reports/read-3b.md:33-35, 40-41, 142-143, 174-175.
- What: line 142-143 says a mean and range is "over the three repeats of
  the count of decisions right, summed over the five kits". The code sums,
  over the kits, each kit's lowest and each kit's highest count over its
  runs (repeats.py, `spread`; header: "the sums of the means, of the
  lowest and of the highest (a range never narrower than that of the
  totals of any one repeat)"). So line 33-35, "right on 111 to 113 of 113
  decisions per repeat and condition", reads a per-repeat total that the
  output does not give; and 111 to 113 is the value dimension only: status
  under `notes` is 110 to 112 of 113, span 109 to 110 of 111 (output 537,
  538). "Each of these differences is one or two decisions" (40-41, and
  174-175): the differences of the means are 1.0 to 1.7, but status in
  total is 113 against a range of 110 to 112, up to three.
- Why: repeats.py lines 245-254; output lines 506, 537, 538, 570.
- Blocking: yes, report accuracy.
- Fix: describe the range as `spread` makes it; give the per-dimension
  ranges ("value 111 to 113 of 113; status 110 to 113; span 109 to 111 of
  111"), drop "per repeat", and say "differences of the means of 1.0 to
  1.7 decisions" or give the ranges.

### R3B-3: "The same as the slice's run" is not what the slice's report shows

- Where: docs/reports/read-3b.md:286-290.
- What: the pilot trace here: with `tfl.output.include` = `included`, 15
  cells have the key's text, 0 differ, 3 are explained by one more
  decision, 9 lie in rows for ADAE.RELGR1, 0 in rows the catalog lacks
  (output line 718). The slice's arm R run: 10 have the key's text, 5
  differ and are explained by `tfl.percent.format`, 3 for ADAE.RELGR1, 9
  in rows the catalog does not have (slice-ae-summary.md lines 402 and
  895). The record (`not_included`, the same three anchors) and "produced
  0 of 1, 0 of 27" are the same; the trace is not, because the build now
  takes `open-default@3` (`tfl.columns.total` none, `tfl.percent.format`
  `one_decimal_always`, the eight rows; output line 677, against the
  slice's `all_arms` and `one_decimal_zero_blank`).
- Blocking: yes, report accuracy.
- Fix: "The record and the score (0 of 1, 0 of 27) are the slice's run's;
  the trace differs (slice: 10, 5 by `tfl.percent.format`, 3 RELGR1, 9
  rows not in the catalog), since the house of the build changed."

### R3B-4: the count of unmapped paragraphs std-2 has records for does not match the table

- Where: docs/reports/read-3b.md:54-55 against 300-306.
- What: "std-2 has records for 4 of them, 3 of those custom." The table
  shows records for `16/p3` (custom), `32/p46` (catalog entry) and `10/p17`
  (custom): 3, of which 2 custom; `16/p12` is "no record of its own" and
  `10/p5` "no record of the pooling". 4 and 3 hold only if `10/p5` counts
  by `custom:eff-model-terms`, which the table says is no record of it.
  Besides, std-2 cites the SAP's pooling paragraph, "a new pooled site
  identifier assigned for the purpose of analysis" (SAP 7.1), in three
  records: `custom:eff-model-terms`, `custom:eff-mmrm-terms`,
  `custom:eff-cmh` (efficacy.jsonl lines 3, 10, 17). If `10/p5` is that
  paragraph (it lies before `10/p17`, section 8.1, on the same page), the
  row names one of three.
- Blocking: yes, report accuracy (an internal inconsistency in a count).
- Fix: name the paragraphs counted; make line 55 and the row of `10/p5`
  agree, and name the three records that cite SAP 7.1, or say the section
  of `10/p5` was not found.

### R3B-5: the totals of the two lines are explained by pending cells alone, and "change no ADaM value" claims more than was compared

- Where: docs/reports/read-3b.md:346-353.
- What: the records leave out of the counts not only pending cells but
  ADaM values that wait (`build.<dataset>.adam.waiting`: `catalog` 317
  visible and 350 twin, `notes` 159 and 183) and ARD rows whose analysis
  waits (463 against 483). The ADaM totals differ by 158 and 167, exactly
  the difference of `waiting`; the `notes` line has 159 and 183 waiting
  values with 0 pending cells, which the explanation (the two denied asks
  of `catalog` repeat 3) does not cover. "So the decisions the reader got
  wrong change no ADaM value, result or cell on these data" holds for the
  values compared only: what waits is not compared.
- Why: score/layers.py `score` (a waiting column "is in no layer's count",
  held ARD rows left out); score/rounds.py `build_counts` (`pending` counts
  cells); the counts above.
- Blocking: yes, report accuracy.
- Fix: "no compared ADaM value, result or cell"; quote `adam.waiting` and
  the ARD totals per line; say the waiting values of the `notes` line are
  not explained here.

### R3B-6: numbers in the prose with no output behind them (R8)

- Where: docs/reports/read-3b.md:225-231, 220-224 with 631, 92, 93-95,
  316-319.
- What: "`bin/check`: 31 calls; 6 by the absolute path ...; One allowed call
  exited 1"; "`bin/ask`: 12 calls ... 9 by the relative path (`bin/ask
  ...` or `cd <task folder> && bin/ask ...`)" (the forms of the allowed
  calls); "make test 4194 passed"; "ANTHROPIC_API_KEY was unset in WSL and
  in the Windows process, user and machine environments"; "the same four
  with `--out` ... on `5ad0a84`: the same counts". None of these is in
  "Commands and output": the denials script prints denials only. The 6
  absolute calls of `bin/check` count the line of kit 16 `catalog` r1,
  whose command is masked as `<text>` (line 631): which tool, and that it
  named a Windows path, is not in the output.
- Blocking: yes, report accuracy (R8).
- Fix: add the output of the counts (calls of each tool by form, allowed
  or denied, exit status) and of the other checks, or drop the numbers;
  name the masked call as masked.

### R3B-7: "no run read a sealed file" is not what the check checks

- Where: docs/reports/read-3b.md:362-363.
- What: the check behind it is the reason `sealed` of `runs.score_reasons`:
  "the steps before the run opened what is sealed" (the trace of the
  harness before the reader starts), held for all 30 by `run repeats`
  counting them. It says nothing of what the reader read. The 30 runs'
  output quoted has no trace line at all (lines 429 to 436).
- Blocking: yes, report accuracy (small).
- Fix: "no run's steps before the reader opened a sealed file (no run left
  out for `sealed`); the reader's file tools were denied the kit's folder
  (`protected_roots`) and every canary scan was clean."

### R3B-8: the ask demo's lines name no provenance

- Where: docs/reports/read-3b.md:193-207 and 597-612; "Checks", 371.
- What: the gate asks that the report name "on every line the provenance
  of the runs it reads". The scratch script printed only the `asks:` and
  `unmapped:` lines of `runs.score` and dropped its first and last lines,
  which name the provenance (runs.py `score`). The ask table and its 12
  output lines carry none, while "Checks" says yes.
- Blocking: yes, the gate as written (small); not a leak.
- Fix: print the provenance with each line (the score's first line), or
  add "provenance fresh" to the table and the output, from the output.

### R3B-9: an inference stated as fact

- Where: docs/reports/read-3b.md:182-183.
- What: "The `catalog` range 0 to 2 and the 2 changing decisions of
  mod-ae-emergence under `catalog` are those denials". It is read from the
  counts (the asks table, the study_input rule of reading.py, the class
  counts) and fits them; no run was read for it. Line 353 marks the same
  kind of reading ("read from the counts, not from the runs"); this line
  does not.
- Blocking: no.
- Fix: add "(read from the counts)".

### R3B-10: the pilot table leaves out two of std-2's records, and one sentence is absolute

- Where: docs/reports/read-3b.md:279, 285-286.
- What: std-2 has seven records of tfl-ae-summary (safety.jsonl 35 to 41);
  the table names five. `tfl.population` (`default`, `safety`) and
  `tfl.percent.format` (`default`, `one_decimal_always`) are also defaults
  the build used (output line 677). "The status `conflict` cannot be
  reached from the SAP alone" claims a property of every reading; what the
  record shows is that std-2's `conflict` rests on the ARS example
  (`binds` Out14-3-1-1, source `none`), which the task does not give.
- Blocking: no.
- Fix: add the two records to the last row; "std-2's `conflict` rests on
  the ARS example, which a reader of the SAP alone does not have."

### R3B-11: an untested counterfactual about the CLI

- Where: docs/reports/read-3b.md:256-257.
- What: "Without it the Write would have been allowed". The adapter's
  rules would not deny it (`ALLOWED_TOOLS` holds `Write` with no path;
  `settings` denies the file tools on the protected roots only, and they
  do not name the temp folder); how the CLI treats a Write outside its
  working directory under these rules was not tested here.
- Blocking: no (it errs toward naming a miss).
- Fix: "the adapter's rules do not deny it; not tested".

### R3B-12: lesson 233, two words

- Where: docs/lessons.md:239.
- What: "on the ask kits 3 runs never asked (none called `bin/ask` again)":
  each of the 3 called `bin/ask` once and was denied (report 42-49, 225-228);
  the oracle never saw the question. The check proposes counting denials
  in the transcripts of every live round; whether reading transcripts this
  way makes a kit seen is the report's open point 3 (ADR-041).
- Blocking: no.
- Fix: "3 runs' one call of `bin/ask` was denied (none called it again)";
  add to the check "IDs and quoted strings masked; whether this reading
  marks a kit seen is ADR-041's".

### R3B-13: a note inside an output block

- Where: docs/reports/read-3b.md:413.
- What: "kit 5's seed file is kits.kit_seed(seed, 5)" stands in the
  output of `gen kits` but is no line that command prints.
- Blocking: no.
- Fix: move it into the prose above the block.

## Verdict (pass 1)

Not signed: R3B-1 to R3B-8 (report accuracy: the seen list cited is empty
in this checkout, the range misdescribed, the pilot trace called the
slice's, an unmapped count against its own table, the totals and "no ADaM
value changed" beyond what was compared, numbers without output, a claim
about sealed files, the ask lines without provenance). None is a leak
under base rule 2; the secrecy and canary checks found nothing.

## Pass 2

Reviewed: track/read at `bbb5cb3` (HEAD), against pass 1's `7a773c3`:
`ff5ff96`, a merge of origin/main `cbe417c` (the seen list of #37, `c6bd75b`;
spike-csr), and `bbb5cb3` (kit 17 marked seen for tfl-ae-summary; the
report's fixes of R3B-1 to R3B-13). Same rules as pass 1: nothing outside
the worktree, no run, task, kit, seed, ledger or transcript opened.

### What I read

`git diff 7a773c3 bbb5cb3` of docs/reports/read-3b.md (now 1189 lines),
docs/lessons.md, docs/state/read.md and kits/seen.yaml; the new sections
of the report ("Seen", "The calls of `bin/ask` and `bin/check`", "The seen
list", "The environment of the round", the ask demo's new output, the
preview diff); docs/decisions/ADR-041.md decisions 6 and 7 and its text
of PLAN.md 6.7; src/specfirst/score/report.py (the `pending:` line, the
first and last lines of a score); src/specfirst/gen/kits.py (`kit_seed`),
gen/rng.py (`seed_sha256`), gen/design.py (`study_id`).

### What I ran (R8)

    $ git log --oneline 7a773c3..bbb5cb3 | head -2; git show -s --format=%P ff5ff96
    bbb5cb3 read-3b: kit 17 marked seen for tfl-ae-summary; the report's fixes of review pass 1 (R3B-1 to R3B-13)
    ff5ff96 Merge origin/main cbe417c into track/read (the seen list of #37, spike-csr)
    7a773c3e62be67ee49a58e14ca7715b8a4730fd5 cbe417c85ae3519ca9ec816a774ec2a233257586
    $ git diff --stat cbe417c ff5ff96 -- kits/seen.yaml docs/lessons.md
     docs/lessons.md | 2 ++
     1 file changed, 2 insertions(+)

The merge takes main's seen list as it is; bbb5cb3 adds one row
(tfl-ae-summary, dev, by person, read transcript, 2026-12-14).

    $ specfirst gen seen check
    seen list kits/seen.yaml: 17 rows, 5 kits
      mod-ae-emergence: dev 4, test 0
      mod-populations: dev 4, test 0
      mod-treatment: dev 4, test 0
      tfl-ae-summary: dev 5, test 0
    seen list: ok
    $ specfirst round check
    round check: 0 problems
    $ specfirst pushcheck commits 7a773c3..bbb5cb3
    pushcheck: 7a773c3..bbb5cb3: 9 commits, 18 files, 3050 lines scanned; 0 findings
    $ python -m specfirst.lessons --against origin/main
    lessons: 233 rows, numbered 1 to 233, and none of the new ones is on origin/main

Secrecy scan of the lines bbb5cb3 and the merge add to the report, the
lesson, the state and the seen list (597 lines): no kit ID form, no
`(R-)task-<hex>`, no e-mail; user paths only as `<user>`; non-ASCII 0 and
CR 0 in each file. The hex runs are the five kits' seed_sha256 in
kits/seen.yaml (four from main, one new; by ADR-041 decision 6) and the
commits `5ad0a84` and `81cc211` in the preview diff; none of the five
hashes is in the report, the state or the lessons (`grep -c`: 0, 0, 0).
The snake_case words of "Commands and output" outside the pilot's lines
are class and function names only (study_input, house_default,
document_rule, seen_count, seen_units, seed_sha256, no_score, kit_seed,
tool_use_error, bash_profile): no alternative's name of a dev kit.

From the report's own new output:

- `counts190.py`, tallied line by line: `bin/ask` relative ok 5, cd-relative
  ok 4, absolute denied 3, other denied 1 (13); `bin/check` relative ok
  16, cd-relative ok 8, cd-relative error 1, absolute denied 6, other
  denied 1 (32); 30 runs, each listed once. These are the totals the
  script prints and the prose of lines 242 to 255 (12 and 31 commands that
  run a tool, one more each that names it). The one `bin/check` call that
  ran and failed is kit 17 `catalog` r2's, the run the "Seen" section names;
  every other failed `bin/check` call was a denial.
- `asks191.py`: 30 first lines and 30 last lines, each "provenance fresh";
  5 last lines "not every score is 100%" (kit 17 `catalog` r3, kit 17
  `notes` r1, r2, r3, kit 27 `catalog` r3), 25 "every score is 100%";
  `pending:` lines in kit 17 `catalog` r3 (0 gold cells), kit 17 `notes` r3
  (0), kit 27 `catalog` r3 (20: the score's line counts the cells of the
  visible data and of the twin, report.py, so 10 each, as the records'
  257 against 267).

### Pass 1's findings

| Finding | Now | Where |
| --- | --- | --- |
| R3B-1 | Closed. The report says the round and its records counted an empty list, and that main's list (merged) gives 0 of 5 for every unit over the five kits; the output is the author's (I cannot run a seen count without the kits); `gen seen check` above agrees with it. The records stay as written (ADR-039), said in "Seen". | 87-95, 409-435, 936-981 |
| R3B-2 | Closed: the range as `repeats.spread` makes it, ranges per dimension, "one to three decisions". | 33-44, 153-157, 188-189 |
| R3B-3 | Closed: both traces and both builds' house defaults named, each from its report's lines. | 309-327 |
| R3B-4 | Closed: line 57-58 and the row of `10/p5` agree (4 of 7: 3 by custom records only, 1 by a catalog entry); the three custom records cite SAP 7.1 (efficacy.jsonl 3, 10, 17). That the reader's `10/p5` is that sentence I cannot check (its unmapped.jsonl is in the run folder). | 57-58, 341 |
| R3B-5 | Closed: ADaM waiting and the results and cells left out per line; the claim narrowed to what was compared; per run, the pending lines. | 375-405 |
| R3B-6 | Closed: the calls by form and result, the environment check (said to be after the round), make test on `5ad0a84`, the preview diff (the commit only). | 242-255, 880-934, 983-1002, 1160-1189 |
| R3B-7 | Closed. | 440-446 |
| R3B-8 | Closed: every ask line now has the score's first and last lines. | 206-218, 683-846 |
| R3B-9 | Closed. | 197-198 |
| R3B-10 | Closed. | 305, 309-314 |
| R3B-11 | Closed. | 280-284 |
| R3B-12 | Closed: the lesson's check now prints counts only and points to `gen seen add`. | lessons.md:239 |
| R3B-13 | Closed. | 497-500 |

### R3B-14: a sentence the new output contradicts

- Where: docs/reports/read-3b.md:189-192.
- What: "Under `notes` one decision of mod-populations (class
  house_default) is wrong in every repeat ...; Which kit and which decision
  is not read here (it would read the kits beyond their scores)." The ask
  demo's new output (lines 741 to 831) shows the kit from scores alone:
  under `notes` only kit 17's three runs end "not every score is 100%",
  and a miss in every repeat sits on a kit none of whose runs is at 100%.
  No decision and no value is given, and by the base session's rule these
  are aggregate lines, not a reading; but the parenthesis is no longer
  true.
- Blocking: no (it changes no number, no claim of the code, no secrecy
  state).
- Fix: "Which decision is not read; the last lines of the scores show the
  kit (kit 17)", or drop the parenthesis.

### R3B-15: "ran" for three calls that were denied

- Where: docs/reports/read-3b.md:46.
- What: "every one of the 12 runs ran `bin/ask` once"; the same bullet
  (49-51) and `counts190.py` ("absolute, denied: 3") say 3 of them were
  denied, so they did not run.
- Blocking: no.
- Fix: "called `bin/ask` once" (pass 1's word), or "issued one command
  that runs `bin/ask`".

### R3B-16: when the error result was printed rests on a file's time

- Where: docs/reports/read-3b.md:428-429 against 977-981.
- What: "That error result was printed at 23:12Z". The output shows the
  modification time of `tools179.py` (written 23:12:32Z); "run right after"
  is not output. Nothing in the report depends on the minute: the records
  stand either way.
- Blocking: no.
- Fix: "the script was written at 23:12:32Z (its time) and run right
  after; its run was not logged", or show the run's time if it is kept.

### R3B-17: the repository now ties a seen kit's number to its row (for the base session)

- Where: docs/reports/read-3b.md:409-426; docs/state/read.md:1063-1066;
  kits/seen.yaml (the row of 2026-12-14).
- What: the report and the state name kit 17 as seen for tfl-ae-summary,
  by person, read transcript, 2026-12-14; the seen list has one such row,
  the only kit listed for tfl-ae-summary alone. So the repository ties a
  dev kit's number to its seed_sha256, which PLAN.md 6.7 and ADR-041
  decision 7 keep beside the seed file ("its number and ID stay beside its
  seed file"; `gen seen add` printed the same).
- Why it is no leak by the code: seed_sha256 is the SHA-256 of the kit's
  seed string, the dev seed plus `/kit-17` (gen.kits.kit_seed,
  gen.rng.seed_sha256), so the number gives nothing without the dev seed;
  the kit ID is the design's study name (gen.design.study_id), not taken
  from the hash. No value, ID or seed is committed.
- Blocking: no (base rule 2: no leak).
- Fix: the base session's call: accept it and say so in the state, or name
  the kit of the seen mark in the repository as "one kit of the round".

## Verdict (pass 2)

Signed: R3B-1 to R3B-13 are closed on `bbb5cb3`; R3B-14 to R3B-17 are not
blocking (three wordings the author may fold into the final commit, and
one question for the base session); the secrecy and canary checks found
no leak under base rule 2, `round check`, `gen seen check` and the push
scan pass.

## The author, after pass 2

R3B-14, R3B-15 and R3B-16 are folded into the final commit as proposed
(R3B-16 with the draft commit `81cc211`, whose report already gives the
script's counts, as the evidence of the order). R3B-17 is put to the base
session with the "ready" message; the repository keeps "kit 17" until it
answers.
