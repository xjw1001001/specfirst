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
spike-csr), and `bbb5cb3` (a kit of the round marked seen for
tfl-ae-summary; the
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
    bbb5cb3 read-3b: kit <n> marked seen for tfl-ae-summary; the report's fixes of review pass 1 (R3B-1 to R3B-13)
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
  ran and failed is the run the "Seen" section names;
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
- What: the report and the state name the seen kit by its number, as seen
  for tfl-ae-summary,
  by person, read transcript, 2026-12-14; the seen list has one such row,
  the only kit listed for tfl-ae-summary alone. So the repository ties a
  dev kit's number to its seed_sha256, which PLAN.md 6.7 and ADR-041
  decision 7 keep beside the seed file ("its number and ID stay beside its
  seed file"; `gen seen add` printed the same).
- Why it is no leak by the code: seed_sha256 is the SHA-256 of the kit's
  seed string, the dev seed plus `/kit-<n>` (gen.kits.kit_seed,
  gen.rng.seed_sha256), so the number gives nothing without the dev seed;
  the kit ID is the design's study name (gen.design.study_id), not taken
  from the hash. No value, ID or seed is committed.
- Blocking: no (base rule 2: no leak).
- Fix: the base session's call: accept it and say so in the state, or name
  the kit of the seen mark in the repository as "one kit of the round".
- base, 2026-12-16: fixed by naming it one kit of the round; history keeps the old text, which is no leak by the code (pass 2).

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
session with the "ready" message; the repository keeps the kit's number
until it answers.

## Pass 3

Commit reviewed: `db9f391` (track/read). Its parent `8ba40de` is not the
commit I signed in pass 2: I signed `bbb5cb3`. `git log --oneline
bbb5cb3..db9f391` gives two commits:

    db9f391 read-3b: a repository made for the progress page's checks holds the records given only
    8ba40de read-3b: the review (R7, signed in pass 2) and the report's wording of R3B-14 to R3B-16

`8ba40de` changes two files: docs/reports/read-3b.review.md (my pass-2
text, byte for byte, plus a section "The author, after pass 2" at its end,
lines 550-557) and docs/reports/read-3b.md (+19 -7: the wording of R3B-14,
R3B-15 and R3B-16). I read both, so pass 3 covers `bbb5cb3..db9f391`.

### What I read

- `git diff bbb5cb3 8ba40de -- docs/reports/read-3b.md`; `git show
  db9f391` (docs/lessons.md, docs/reports/read-3b.md, docs/state/read.md,
  src/specfirst/progressgate.py, tests/unit/test_progress.py).
- src/specfirst/progressgate.py: `repository_with_rounds` (380-412),
  `_drop_round_records` (414-425), its callers `unreadable_check` (327),
  `rounds_check` (457, 467), `scored_repository` (1534, 1553), the
  template plant of `page_check` (1828), `_two_pages` (1572-1586) and the
  other builds of `root` (283-287, 1616, 1811).
- src/specfirst/progress.py: `EXPORTED` (57-58) and `collect` (455-477);
  src/specfirst/roundfiles.py: `FOLDER`, `FILE` (43-45).
- tests/unit/test_progress.py: every call of `repository_with_rounds`
  (291, 362, 364, 368, 409, 426, 437, 445, 461, 475, 494, 664), the fixture
  `built` and the test that holds its counts (286-310), the clones of a
  made repository (563-565, 585-587).
- Other code that reads or copies docs/rounds/: src/specfirst/exam/job.py
  (`recorded`, `write_kits` 370-430, `record_round`),
  src/specfirst/exam/sealgate.py (`_state`, `_freeze_repo`, `job_check`),
  src/specfirst/score/roundgate.py (`frozen`), tests/unit/test_rounds.py
  (1174), tests/unit/test_exam_freeze.py (`UNHELD`, 28),
  tests/unit/test_exam_job.py (`_record`, 105-109); src/specfirst/gates.py
  (2555-2602: the checks of site-1 and site-2).

### What I ran (R8)

    $ git log -1 --format='%h %cI' 81cc211
    81cc211 2026-12-14T18:24:33-05:00
    $ git show 81cc211:docs/reports/read-3b.md | grep -n "exited 1\|31 calls"
    226:- `bin/check`: 31 calls; 6 by the absolute path, all denied; the others,
    228:  call exited 1 (a problem it found in out/).

    $ git ls-tree -r --name-only db9f391 docs/rounds
    docs/rounds/README.md
    docs/rounds/mod-ae-emergence/round-001.json
    docs/rounds/mod-populations/round-001.json
    docs/rounds/mod-treatment/round-001.json
    docs/rounds/tfl-ae-summary/round-001.json

    $ grep -rn "repository_with_rounds\|\.export(\|EXPORTED\|_drop_round_records" src/ tests/ scripts/
    (progress.py 57, 468, 477, 489; progressgate.py 327, 380, 392, 393, 414,
    457, 467, 1534, 1553, 1828; test_progress.py the twelve lines above;
    gates.py 1087 and recompute/run.py 249 are `generate.export`, and
    test_reproduce.py 786 `rda.export`: other functions)

    $ git merge-base --is-ancestor <c> origin/track/read   (bbb5cb3, 8ba40de, db9f391)
    not on origin/track/read (each; origin/track/read is 5ad0a84)

The added lines of `db9f391` (97), scanned with a scratch Python script:
non-ASCII 0, CR 0; no `sf` plus six characters, no R-task ID, no user path,
no e-mail address, no 64-character hex run.

My own run of the test file got no slot of the heavy lock:

    $ python -m specfirst.resources hold read3-rev3 -- python -m pytest -q \
        -p no:cacheprovider tests/unit/test_progress.py
    heavy lock /run/lock/specfirst-heavy.lock: held by ... (all four slots
    held by other checkouts' jobs)
    $ python -m specfirst.resources cancel read3-rev3     (after 31 minutes)
    SIGTERM sent to pid ...: read3-rev3, waiting for a slot, in specfirst-read; and to every process under it

So this pass has no test result of its own: the code is reviewed by
reading, and the run of the file rests on the author's output (report,
1227-1256) and on the gates that run on `db9f391`.

### Pass 2's findings

| Finding | Now | Where |
| --- | --- | --- |
| R3B-14 | Closed: "Which decision it is was not read"; the kit is given from the last lines of the scores, "a score, not a reading of a decision". | read-3b.md:189-194 |
| R3B-15 | Closed: "called `bin/ask` once". | read-3b.md:46 |
| R3B-16 | Closed: the script's date is given as its date ("its run's time is not recorded"), and the order rests on the draft commit `81cc211` (23:24:33Z), whose report already gives the script's counts, before the records (from 23:24:44Z); output above. | read-3b.md:430-434, 1005-1019 |
| R3B-17 | Open, with the base session (the author's note in this file, 550-557); not blocking. | - |

### The coordinator's questions on db9f391

- Does a caller of `repository_with_rounds` need HEAD's own records? No.
  Each caller plants its records or none and holds the page to those:
  `rounds_check` wants `rounds == 1` for its one planted record (466);
  `built` and `test_a_committed_round_record_is_scored_on_its_row` want
  `rounds == 1` and every other row "not scored" (308-310);
  `scored_repository` plants seven records on four rows and reads its
  hashes from a made repository with none (`current_hashes`; no unit, core
  or machine hash names docs/rounds/, and docs/rounds/ is not a held path
  of a freeze, test_exam_freeze.py `UNHELD`); `unreadable_check`, the
  template plant of `page_check` and the remaining tests plant no record
  and hold no record count. With HEAD's four records, `rounds_check` alone
  would have read 4 records for 1 (tfl-ae-summary round 1 is the one the
  example writes over), so site-1's and site-2's check "round files" would
  have failed as well, not only the unit tests.
- Another path that copies HEAD's docs/rounds/ into a test repository?
  None found. `progress.EXPORTED` has two users: `progress.collect`, the
  build itself, which exports into its own temporary folder (the real
  read), and `repository_with_rounds`. The clones in test_progress.py
  (563, 585) clone the repository of `built`, made by
  `repository_with_rounds`. The exam gate's state is a scratch folder
  without docs/rounds/ (`sealgate._state`); `job.recorded` reads that
  state, and `exam record` writes into an empty folder outside every
  checkout; `_freeze_repo` copies the held paths only. `roundgate.frozen`
  and test_rounds.py:1174 read the checkout's records on purpose (no
  committed record changed; `round check` passes). One effect outside the
  tests, by design: on the checkout, `exam kits --round 1` is now refused
  ("round 1 is recorded already", job.py:422-424, rule at job.py:18).
- Does the page of the checkout still read the committed records? By the
  code, yes: `collect` exports `EXPORTED`, which holds
  `roundfiles.FOLDER`, at the head into its own folder and reads the
  records from there; `_drop_round_records` is called only in
  `repository_with_rounds`, and the gates build `root` itself (the two
  builds of `twice_check`, "the checkout's page" of `_two_pages`, the
  builds of the contrast and page checks). No output of this pass or of the
  report shows a build of the checkout (R3B-20).
- `_drop_round_records` removes, in each unit folder of docs/rounds/, the
  files `roundfiles.FILE` matches (`^round-([0-9]{3})\.json$`), then the
  folder if it is empty; README.md at the top and any other file stay. A
  record outside `<unit>/` stays, but `round check` refuses such a file
  in a commit. The planted records are written after it, so a planted
  record of the same unit and round is no longer written over HEAD's.

### R3B-18: the plant is caught by the first assertion, not by the planted commit's

- Where: docs/reports/read-3b.md:457-461 and 1245, 1255; the commit
  message of `db9f391`.
- What: "the new test ... plants a commit with a record of its own and
  holds the repository made from it to no record; with
  `_drop_round_records` planted away it fails". The test has two
  assertions: line 363 holds the repository made from the checkout's HEAD
  (which holds the four committed records) to the one planted record;
  line 364 holds the repository made from the planted commit to none. The
  plant's output shows the failure at line 363, so the assertion on the
  planted commit was not reached. By the code it fails too (the second
  repository would export the first's records), and while the checkout
  holds records (ADR-039: they never go) line 363 catches the plant on its
  own; but what the output shows is the first assertion.
- Blocking: no.
- Fix: "it fails at its first assertion (line 363: the repository made
  from the checkout, whose four records are not dropped)"; or plant the
  drop away for the second assertion alone.

### R3B-19: "4 tests ... failed" without its output

- Where: docs/reports/read-3b.md:443-445; lesson 234; docs/state/read.md:1067.
- What: the count of failed tests and the name
  `test_the_tiles_are_counted_from_progress_json` come from the light
  checks on `bbb5cb3`; the report shows no line of that run (R8). The
  cause is shown by the code and by the plant; the count is not.
- Blocking: no (it is the reason for the fix, which has its own output).
- Fix: show the short summary of that run (the `FAILED ...` lines of
  pytest), or say the count is from the light checks' log, not shown.

### R3B-20: "still reads the committed records" is by the code only

- Where: docs/reports/read-3b.md:461-463.
- What: true by the code (above), but no output shows it: no unit test
  builds the checkout itself (every build in test_progress.py is of a made
  repository or its clone), and the report shows no build of the
  checkout after the fix.
- Blocking: no.
- Fix: "by the code: `progress.collect` exports docs/rounds/ at the head,
  and `repository_with_rounds` is not on that path", or show one build of
  the checkout with its `rounds` count (4).

### Checked and found right (pass 3)

- Lesson 234: four cells, numbered after 233; its check names the new test
  and a rule for a first file of a kind that a fixture copies from HEAD.
  "the light checks found it before a push": none of `bbb5cb3`, `8ba40de`,
  `db9f391` is on origin/track/read (output above).
- The report's cause (443-452): the four committed records are
  mod-ae-emergence, mod-populations, mod-treatment and tfl-ae-summary,
  round 1 each; the scored repository plants tfl-ae-summary round 1 and
  mod-ae-emergence round 1, so those two would be written over, as said;
  "add rows" reads as rows with a score (the Overall block counts
  `rows` with a score, progress.py 839-848).
- The output section (1227-1256): `ruff`, the plant and the full file
  (71 passed) at 01:37:07Z to 03:09:06Z, the plant again at 03:09:36Z to
  03:09:50Z; `db9f391` is dated 03:10:15Z; the plant's line 363 is the
  first assertion of the new test at `db9f391`. The paraphrase in the
  first block (1245-1246) is said to be one (1231-1235).
- The state paragraph (docs/state/read.md:1067-1070) says what the report
  says.

## Verdict (pass 3)

Signed: on `db9f391` (with `8ba40de`) the fix is right by the code:
`repository_with_rounds` leaves HEAD's round records out, no caller needed
them, no other path copies them into a test repository, and the
checkout's own page still exports and reads docs/rounds/; R3B-14 to R3B-16
are closed; R3B-18 to R3B-20 are not blocking (the report says a little
more than its output shows: which assertion caught the plant, the count of
failed tests, the checkout's page); R3B-17 stays with the base session; the
added lines hold no leak under base rule 2. My own run of
test_progress.py got no slot and was cancelled.

## The author, after pass 3

R3B-18 to R3B-20 are folded into the report's section "The first committed
round records and the progress page's checks", in docs/reports/read-3b.md
only:
- R3B-18: the plant fails at the test's first assertion (the repository
  made from the checkout's HEAD); the second is not reached, and the
  report says the second is the one that holds on a HEAD without records
  of its own.
- R3B-19: the count rests on the light checks' output, now in the report
  ("### The light checks on `bbb5cb3`"): "4 failed, 409 passed" and one
  name; the report says the other three names were not printed.
- R3B-20: "still reads the committed records" is now worded as by the
  code (`progress.collect` exports docs/rounds/ at HEAD; the drop is
  called only in `repository_with_rounds`), with "No output here shows it."

## The author, after merging main `5c7bef6`

Main's lessons now end at 234 (catalog-4, gen-f8, gen-f8b). track/read's
rows 232, 233 and 234 are renumbered 235, 236 and 237 in docs/lessons.md
and in docs/state/read.md. The review's own text above, the commit messages
it quotes and the outputs of the report keep the numbers they had: lesson
233 above is now 236, and lesson 234 above is now 237.

## Pass 4

Commit reviewed: `490f749` (track/read), the merge of origin/main
`5c7bef6` into `c5180ff`; the merge base is `cbe417c` (`git merge-base
c5180ff 5c7bef6`). `c5180ff` is not a commit I reviewed: it is `db9f391`
plus my pass-3 text, byte for byte, the author's note "The author, after
pass 3" (lines 766-780) and the report's wording of R3B-18 to R3B-20. I
read that wording too, so pass 4 covers `db9f391..490f749`.

### What I read

- `git diff db9f391 c5180ff -- docs/reports/read-3b.md` (the wording of
  R3B-18 to R3B-20 and the new output "The light checks on `bbb5cb3`").
- `git show 490f749` and `git diff c5180ff 490f749 --stat` (56 files);
  the merge message; `git log --first-parent cbe417c..5c7bef6` (four
  merges: track/catalog4, track/base, track/gen twice).
- docs/lessons.md at `c5180ff`, `5c7bef6` and `490f749`;
  docs/state/read.md and tests/unit/test_progress.py on both sides and
  merged; the author's note "after merging main `5c7bef6`" (lines 782-788).
- Main's changes to code: src/specfirst/compile/gate.py,
  src/specfirst/compile/versions.py, src/specfirst/gates.py,
  src/specfirst/gen/kits.py, standard/versions.yaml,
  standard/catalog@4/catalog.yaml, CLAUDE.md.

### What I ran (R8)

The lesson rows, with a scratch Python script over the three files:

    rows track 234 234 main 234 234 merged 237 237
    dup numbers in merged []
    head same (track/main/merged) True
    rows 1-231 differing []
    main 232 kept | 232 | catalog-4 | ...
    main 233 kept | 233 | gen-f8 | ...
    main 234 kept | 234 | gen-f8b | ...
    track 232 -> 235 same text
    track 233 -> 236 same text
    track 234 -> 237 same text
    non-row lines same True
    merged order [230, 231, 232, 233, 234, 235, 236, 237]
    trailing LF True CR False

("same text" compares each row after its number cell.)

Which files the merge leaves unlike both parents, and which files both
sides changed since `cbe417c`:

    differs from both: docs/lessons.md
    differs from both: docs/reports/read-3b.review.md
    differs from both: docs/state/read.md
    differs from both: tests/unit/test_progress.py
    --- main changed on track's files since base:
    docs/lessons.md
    tests/unit/test_progress.py

(read-3b.review.md and docs/state/read.md are not changed by main: the
first differs from `c5180ff` by the author's note, the second by the
three renumbered citations.)

    $ git grep -n -i -E "lesson(s)? 23[2-7]\b|lessons [0-9]+ (to|and) 23[2-7]" 490f749 -- . ':!docs/lessons.md'
    (main's own reports cite main's 232 and 234: catalog-4c.md,
    catalog-4c.review.md, gen-f8.review.md, gen-f8b.md, gen-f8b.review.md,
    and two gate logs of gen-2c ("planted: lesson 232 after lesson 230");
    track/read: docs/state/read.md 1048 "Lesson 235", 1070 "lesson 237",
    1083 "lesson 236", and this file's old numbers, 4, 43, 169, 362, 713,
    736, with the author's note at 788)
    $ git grep -n -E "\b23[2-7]\b" 490f749 -- docs/state/read.md docs/reports/read-3b.md src/specfirst/progressgate.py tests/unit/test_progress.py
    docs/reports/read-3b.md:1247:    lessons: 233 rows, numbered 1 to 233, and none of the new ones is on origin/main
    docs/state/read.md:1048:Lesson 235 (a push piped into `tail` hides the hook's failure) is on
    docs/state/read.md:1070:HEAD's records out (lesson 237).
    docs/state/read.md:1083:  lesson 236); the CLI's scratch folder among the default protected roots;

    $ git diff cbe417c 5c7bef6 --stat -- src/specfirst/harness src/specfirst/score src/specfirst/exam \
        src/specfirst/progress.py src/specfirst/progressgate.py src/specfirst/roundfiles.py \
        src/specfirst/runs.py src/specfirst/schemas.py standard/schemas
    (no output)
    $ git grep -n "^GENERATOR\s*=" 490f749 -- src/specfirst/gen/
    src/specfirst/gen/__init__.py:42:GENERATOR = "gen-1b.1"
    $ git grep -l "progressgate\|repository_with_rounds" 490f749 -- tests/
    tests/unit/test_progress.py

No pytest (the coordinator's rule for this pass).

### Pass 3's findings

| Finding | Now | Where |
| --- | --- | --- |
| R3B-18 | Closed: the plant fails at the first assertion, the second is not reached, and the second is named as the one that holds on a HEAD without records. | read-3b.md:463-469 (fails at the first: 466-469) |
| R3B-19 | Closed in the report: the light checks' output is shown ("4 failed, 409 passed" on 11 test files, one name printed, the other three said not printed). The lesson and the state keep "4 tests of test_progress.py" (R3B-21). | read-3b.md:443-448, 1239-1256 |
| R3B-20 | Closed: "By the code, ... No output here shows it." | read-3b.md:471-474 |

### The coordinator's questions on 490f749

- Lesson rows: nothing lost or changed but the number. Main's 232
  (catalog-4), 233 (gen-f8) and 234 (gen-f8b) stand as on `5c7bef6`;
  track/read's 232, 233 and 234 follow as 235, 236 and 237, each with its
  text unchanged; rows 1 to 231 and every line outside the rows are the
  same in all three files; no number twice. None of the three moved rows
  cites another lesson by number.
- Citations: docs/state/read.md has the three renumbered (1048, 1070,
  1083), each pointing at the row it meant. docs/reports/read-3b.md,
  src/specfirst/progressgate.py and tests/unit/test_progress.py cite no
  lesson from 232 up; the one "233" in the report is the output of the
  lessons check on `bbb5cb3` (a row count then, right as output). This
  file keeps its old numbers, as the author's note says. Main's own
  reports cite main's 232 and 234, which did not move. Commit messages
  (`81cc211` "lesson 233", `db9f391` "Lesson 234") cannot change; the note
  covers them.
- tests/unit/test_progress.py: main changed two comments (the words
  "the draft" dropped before open-default@4 and catalog@4, now frozen), at
  542 and 592 of the merged file; track/read added the new test
  at 352-364. The merged file is main's plus that test (`git diff 5c7bef6
  490f749` is the test alone) and track/read's plus the two comments
  (`git diff c5180ff 490f749` is the comments alone). No line of either
  side is undone.
- What main brings: no change to src/specfirst/harness, score, exam,
  progress.py, progressgate.py, roundfiles.py, runs.py, schemas.py or
  standard/schemas (the stat above is empty). `GENERATOR` is still
  "gen-1b.1". The rest is catalog@4 and open-default@4 frozen
  (versions.yaml, versions.PINNED, comments in compile/gate.py and
  gates.py; catalog@4/catalog.yaml changes only its header comment, so no
  unit is added or dropped), the zero-dose templates of catalog@4, and
  gen's plant fixes (`KitError` moved to gen/errors.py and imported back
  into gen/kits.py). The slice stays on version 3 until catalog-4d
  (gates.py). The report names no catalog@4 file, no draft status, no
  current or not-current unit hash and no generator version, so nothing
  it claims rests on what main changed.

### R3B-21: the lesson and the state name the test file of all four failures

- Where: docs/lessons.md:243 (lesson 237, "4 tests of test_progress.py
  failed"); docs/state/read.md:1067 ("broke 4 tests of
  test_progress.py").
- What: the output now in the report (1239-1256) gives "4 failed, 409
  passed" over 11 test files and names one failed test, in
  test_progress.py; that the other three are in that file too is by the
  code (of the tests, only test_progress.py uses progressgate, output
  above) and by the light checks on `db9f391` passing, which the report
  does not show. The report's own wording (443-448) is careful; the two
  summaries are not.
- Blocking: no (the cause and the fix stand either way).
- Fix: "4 tests failed (one named, in test_progress.py, the only test file
  that uses progressgate)", or leave it with this note.

### Checked and found right (pass 4)

- `c5180ff`'s new output block (1239-1256) is the start of the light
  script and its last two pytest lines, as said (1241-1243); the 71 tests
  (455) are the full run of test_progress.py in the block of 01:37:07Z.
- The merge message says what the merge did; the author's note in this
  file (782-788) says which numbers moved and which kept theirs.
- The added lines of the merge on track/read's side (three citations, the
  note) hold no kit ID, task ID, seed, hash, user path or e-mail address.

## Verdict (pass 4)

Signed: the merge `490f749` loses nothing: main's lessons 232 to 234
stand, track/read's three rows follow as 235 to 237 with their text
unchanged, docs/state/read.md cites the new numbers and no other file of
track/read cites the old ones outside this review (whose note says so);
the auto-merge of test_progress.py keeps main's two comments and the new
test; main changes no code read-3b's report rests on. R3B-18 to R3B-20
are closed on `c5180ff`; R3B-21 is not blocking; R3B-17 stays with the base
session. No pytest was run in this pass.

## The author, after pass 4

R3B-21 is folded in as the pass proposed: lesson 237 and
docs/state/read.md now say "4 tests failed (one named in the output, in
test_progress.py, the only test file that uses progressgate)". The report
gains the section "Gates" and the output of the gates and of make test:
read-1e, site-1 and site-2 passed on `db9f391`, and the base session
dropped their reruns on the merge; read-1d passed on `db9f391` and on
`490f749`; exam-1 on `490f749` fails only "seen list" (the dead plant of
c6bd75b, fixed by fix-2); make test passed on `c5180ff` and on `490f749`.

## Pass 5

Commit reviewed: `4474735` (track/read), one commit on `490f749`, which
pass 4 signed. It changes docs and logs only (`git show --stat 4474735`:
9 files, 1488 insertions, 6 deletions): lesson 237 in docs/lessons.md,
the read-3b part of docs/state/read.md, the section "Gates" (497-538) and
the output "The gates and make test (2026-12-15)" (1332-1426) in
docs/reports/read-3b.md, the author's note in this file (955-964), and
five logs docs/reports/read-3b.<gate>.gate.log (read-1e, site-1, site-2,
read-1d, exam-1). exam-2 on `490f749` is still running; its row
"(running)" is not counted here. No pytest and no gate in this pass.

### What I read

- `git diff 490f749 4474735` of docs/lessons.md, docs/state/read.md and
  docs/reports/read-3b.md.
- The five logs: first lines, check lines, closing tables, unit-test
  lines, environment checks, and the checks of exam-1 ("provenance
  plants", "seen list", "seen column"), of read-1e and read-1d ("layers
  on kits", "content check", "round record", "rounds frozen") and of
  site-1 ("same bytes, no network", "round files", "page").
- src/specfirst/exam/gate1.py: `_holds` (83-88), `_seen_root` (322-332),
  `seen_list` (368-413, the replace at 373); src/specfirst/gen/splits.py,
  `lines` (244-257); src/specfirst/progress.py, `_newest` (160-163) and
  the versions written into progress.json (618-621, 635); the Makefile's
  `test` (34-35).
- `git log -- kits/seen.yaml`, `git show --stat c6bd75b`; origin/track/fix2
  at `0386295`: its change of gate1.py and its lesson row.
- The two make-test outputs, their first and last lines only:
  C:/Users/<user>/AppData/Local/Temp/claude/.../scratchpad/mt210.out and
  .../scratchpad/gates-db9f391/make-test-c5180ff.out.
- In this checkout: build/gates/<gate>/clone/gate.log (the copies the
  clean-clone script leaves) and the first and last lines of
  build/gates/read-1d/clean-clone.log.

### What I ran (R8)

The logs, one line each (first line | checks | last line):

    $ for g in read-1e site-1 site-2 read-1d exam-1; do f=docs/reports/read-3b.$g.gate.log; \
        echo "$(head -1 $f) | checks $(grep -cE '^-- (PASS|FAIL) ' $f), PASS $(grep -cE '^-- PASS ' $f), FAIL: ... | $(tail -1 $f)"; done
    gate read-1e at commit db9f3916f87875282224abd5703e35a0d65f2d2c (clean) | checks 12, PASS 12, FAIL: | GATE read-1e: PASS
    gate site-1 at commit db9f3916f87875282224abd5703e35a0d65f2d2c (clean) | checks 8, PASS 8, FAIL: | GATE site-1: PASS
    gate site-2 at commit db9f3916f87875282224abd5703e35a0d65f2d2c (clean) | checks 11, PASS 11, FAIL: | GATE site-2: PASS
    gate read-1d at commit 490f749b43f2ccee9de8b611e6bb3d91ae2b47f3 (clean) | checks 10, PASS 10, FAIL: | GATE read-1d: PASS
    gate exam-1 at commit 490f749b43f2ccee9de8b611e6bb3d91ae2b47f3 (clean) | checks 11, PASS 10, FAIL: seen list | GATE exam-1: FAIL
    $ git rev-parse db9f391 490f749
    db9f3916f87875282224abd5703e35a0d65f2d2c
    490f749b43f2ccee9de8b611e6bb3d91ae2b47f3

Each block of the output section against its log: the block from "gate
<g> at commit" to "GATE <g>:", its indent removed, by `cmp` against the
log's first line and its last n+1 lines (n its checks); and each line
"-- PASS|FAIL <name> (<time> s)" of a log against the block's lines (name,
verdict, time; 52 lines, `diff` empty for all five):

    read-1e: report block = log line 1 + its last 13 lines (14 lines)
    site-1: report block = log line 1 + its last 9 lines (10 lines)
    site-2: report block = log line 1 + its last 12 lines (13 lines)
    read-1d: report block = log line 1 + its last 11 lines (12 lines)
    exam-1: report block = log line 1 + its last 12 lines (13 lines)

The excerpt of "seen list" (1415-1426) against the log's lines 161-174:
the same lines, with the dev counts by unit, the "marked seen" line and
the line after it, and the ends of two refusals, cut as "..." and "(...)"
(the log's "NOT REFUSED: " has a trailing space the report drops).

The committed logs against the clean-clone copies:

    $ cmp -s build/gates/$g/clone/gate.log docs/reports/read-3b.$g.gate.log   (each gate)
    read-1d: same bytes
    read-1e: same bytes
    site-1: same bytes
    site-2: same bytes
    exam-1: same bytes
    $ head -1 build/gates/read-1d/clean-clone.log; tail -1 build/gates/read-1d/clean-clone.log
    clean clone gate read-1d
    clone deleted: /tmp/specfirst-clean-GGsoia

The unit tests in the logs (their check "unit tests" runs `pytest -m "not
evidence" -q`, the command of make test, Makefile 35):

    $ grep -n "passed.*deselected" docs/reports/read-3b.*.gate.log
    docs/reports/read-3b.exam-1.gate.log:115:4316 passed, 109 deselected in 3750.07s (1:02:30)
    docs/reports/read-3b.read-1d.gate.log:115:4316 passed, 109 deselected in 3815.56s (1:03:35)
    docs/reports/read-3b.read-1e.gate.log:115:4267 passed, 109 deselected in 4730.14s (1:18:50)
    docs/reports/read-3b.site-1.gate.log:90:4267 passed, 109 deselected in 4946.59s (1:22:26)
    docs/reports/read-3b.site-2.gate.log:90:4267 passed, 109 deselected in 3626.92s (1:00:26)

The make-test outputs, `head -1` and `tail -1` (each first line cut by me
after its first lock):

    mt210.out (64 lines)
    heavy lock /run/lock/specfirst-heavy.lock: held by pid 36760: clean-clone catalog-4c in specfirst-catalog4, since 2026-12-15T17:15:55Z; ... waiting up to 360 min
    4316 passed, 109 deselected in 11136.99s (3:05:36)
    make-test-c5180ff.out (64 lines)
    heavy lock /run/lock/specfirst-heavy.lock: held by pid 443: clean-clone gen-2c in specfirst-gen, since 2026-12-15T11:29:51Z; ... waiting up to 360 min
    4267 passed, 109 deselected in 10724.81s (2:58:44)

Neither first line names a commit. The environment checks of the logs
show a job "read-mt210 in specfirst-read, since 2026-12-15T19:06:03Z"
(read-1d, exam-1; the name of the first output) and a job "read-mt206 in
specfirst-read, since 2026-12-15T14:01:18Z" (site-2; after the second
output began to wait, 11:29:51Z). `c5180ff` is dated
2026-12-15T03:50:20Z, `490f749` 17:50:43Z and `4474735` 22:46:31Z;
14:01:18Z plus 2:58:44 ends before `490f749`, and 19:06:03Z plus 3:05:36
before `4474735`. So by the times, each ran while this checkout's HEAD
was the commit the report names.

The merge:

    $ git merge-base 490f749^1 490f749^2
    cbe417c85ae3519ca9ec816a774ec2a233257586
    $ git diff --name-only cbe417c 490f749^1 | sort > p1; git diff --name-only cbe417c 490f749^2 | sort > p2; comm -12 p1 p2
    docs/lessons.md
    tests/unit/test_progress.py
    $ git diff --name-only cbe417c 490f749^2   (main's side, counted by folder)
    CLAUDE.md 1; docs 21; src/specfirst/compile 2; src/specfirst/gates.py 1;
    src/specfirst/gen 5; standard 12; tests 12
    $ git merge-tree cbe417c c5180ff 5c7bef6   (the old, read-only form; conflict blocks in the files changed in both)
    docs/lessons.md: conflict blocks 1
    tests/unit/test_progress.py: conflict blocks 0
    $ git diff cbe417c 5c7bef6 -- tests/unit/test_progress.py   (its changed lines)
    -    # The newest house is the draft open-default@4 of ADR-029, which marks its defaults
    +    # The newest house is open-default@4 of ADR-029, which marks its defaults
    -    # The page reads the newest catalog: the draft catalog@4 from catalog-4a (ADR-029).
    +    # The page reads the newest catalog: catalog@4 from catalog-4a (ADR-029).

Main's 12 files under standard/ are 7 of catalog@4, 3 of
houses/open-default@4, BACKLOG.yaml and versions.yaml (both versions from
`status: draft` to `status: frozen`); its change of gates.py is two
comments.

exam-1:

    $ grep -n 'seen: \[\]' src/specfirst/exam/gate1.py
    373:    bad.write_text(good.replace("seen: []", "seen:\n- {kit: ...   (cut by me before the planted ID)
    $ git log --format='%h %ad %s' --date=iso -- kits/seen.yaml
    bbb5cb3 2026-12-14 19:12:26 -0500 read-3b: kit <n> marked seen for tfl-ae-summary; the report's fixes of review pass 1 (R3B-1 to R3B-13)
    c6bd75b 2026-12-14 18:12:06 -0500 #37: the four dev kits of ADR-016 marked seen (ADR-041, For the owner, C)
    d71c64e 2026-12-08 15:29:47 -0500 exam-1: where each reading rule was learned, the seen list, seen counts (issue #37, ADR-041)
    $ git show c6bd75b^:kits/seen.yaml | grep -n seen   (its last line)
    8:seen: []
    $ git show c6bd75b:kits/seen.yaml | grep -c "^- "
    16
    $ git merge-base --is-ancestor c6bd75b 5c7bef6 && echo "c6bd75b on main 5c7bef6"
    c6bd75b on main 5c7bef6
    $ git log --oneline -1 origin/main; git merge-base --is-ancestor 0386295 origin/main || echo "fix-2 not on origin/main"
    5c7bef6 Merge track/gen: gen-f8b, limits of the plants raise PlantLimit; a split arm's demographics column
    fix-2 not on origin/main
    $ git log --oneline -3 origin/track/fix2   (first line)
    0386295 fix-2: exam-1's seen-list plant adds its row to any list (lesson 236)

R3B-21:

    $ git grep -l "progressgate" 4474735 -- tests
    4474735:tests/unit/test_progress.py
    (read-3b.md 1297-1298, the light checks on bbb5cb3)
    FAILED tests/unit/test_progress.py::test_the_tiles_are_counted_from_progress_json
    4 failed, 409 passed in 3825.13s (1:03:45)

(tests/unit/test_gate_progress.py is about a gate's resume points,
build/gates/<wp>/progress.jsonl, and does not import progressgate.)

The added text and logs:

    $ (each of the 9 files at 4474735: git show | python -I) CR, bytes over 127, last byte
    all 9: CR 0, non-ASCII 0, ends with LF
    $ git diff 490f749 4474735 | grep '^+' | grep -v '^+++'   (1488 lines), then grep for:
    e-mail addresses: 0
    C:/Users, /c/Users, /mnt/c/Users, /home/, /root/, AppData: 0
    ghp_, gho_, github_pat_, sk-ant, xoxb-/xoxp-, AKIA, AGE-SECRET, age1: 0
    64 hexadecimal digits: 3 values, the pinned SHA-256 of the ARS example
      "Common Safety Displays.json" and of the pilot's CSR and SAP (check
      "pins"; each in third_party/sources.yaml on main)
    12 hexadecimal digits and "...": 2 values, the seed_sha256 prefix of
      kit 6 of the gate seed and of kit 6 of the throwaway seed; both in
      docs/reports/exam-1.gate.log on main
    kit IDs: 8 values, kits 1 to 5 of the seed 'gen-2a', kit 1 of the seed
      'read-1d', kit 6 of the gate seed and the throwaway kit's fixed ID;
      each in logs on main (`git grep -l <id> 5c7bef6 -- docs/reports`:
      2 to 188 files)
    $ grep -n -E "kits? (16|17|25|26|27)\b|ledger" docs/reports/read-3b.*.gate.log
    (two lines: the plant "a dev or test round names how its kit sets are
    held" of read-1d and of read-1e)

### Pass 4's finding

| Finding | Now | Where |
| --- | --- | --- |
| R3B-21 | Closed: lesson 237 and the state say "4 tests failed (one named in the output, in test_progress.py, the only test file that uses progressgate)"; the lesson marks the cause "by the code". Both rest on the output (one FAILED line, "4 failed, 409 passed") and the code (the grep above). | docs/lessons.md:243; docs/state/read.md:1067-1071 |

### R3B-22: read-1d on `db9f391` is claimed, not shown

- Where: docs/reports/read-3b.md:531 ("read-1d also passed on `db9f391`");
  docs/state/read.md:1077-1078 ("read-1d passed on `db9f391` and on
  `490f749`") with "Logs: docs/reports/read-3b.<gate>.gate.log"
  (1080-1081); this file, 962-963.
- What: no output of that run is in the commit. The one read-1d log names
  `490f749` in its first line, the output section shows read-1d only on
  the merge, and build/gates/read-1d/clone/gate.log here is the run on
  `490f749` (same bytes as the committed log), so the clone copy of a
  run on `db9f391` was written over. Nothing else rests on it: the pass
  on `490f749` is shown.
- Blocking: no.
- Fix: show its first line and its GATE line from wherever its log was
  kept, or say that its log was not kept, or drop the claim.

### R3B-23: the three gates stand on the base session's drop, not on the rule as quoted

- Where: docs/reports/read-3b.md:526-530; docs/state/read.md:1075-1077
  ("their reruns on the merge were dropped on the base session's rule for
  merges of main").
- What: the rule as the report quotes it lets a gate stand "unless they
  read a file both sides changed". Each of read-1e, site-1 and site-2 has
  the check "unit tests" (`pytest -m "not evidence" -q`, 4267 passed in
  each log), which ran tests/unit/test_progress.py on `db9f391`, and both
  sides changed that file. So by the rule as quoted they would not stand;
  they stand because the base session dropped their reruns. The report
  says that (528-530); the state says the rule dropped them. The merged
  test_progress.py ran on `490f749` in make test (4316) and in the check
  "unit tests" of read-1d and of exam-1 (4316 each, in their logs); the
  report names make test only. A known miss of the rule, by its shape: a
  file one side changed that a gate of the other side reads is not a file
  "both sides changed". Here main changed standard/versions.yaml (catalog@4
  and open-default@4 frozen), which the progress page reads (progress.py
  618-621 and 635 put each version's status and date into progress.json),
  and no site gate ran on `490f749`. I did not check whether any site check
  turns on that.
- Blocking: no (the base session decided the drop; the merged unit tests
  passed).
- Fix: in the state, "dropped by the base session" for "dropped on the
  base session's rule"; in the report, one clause: their check "unit
  tests" ran test_progress.py before the merge, and the merged file
  passed in make test and in the unit tests of read-1d and exam-1 on
  `490f749`.

### R3B-24: "fixed by fix-2" does not say where fix-2 is, and "What is left" does not carry exam-1's FAIL

- Where: docs/reports/read-3b.md:534-536; docs/state/read.md:1078-1079
  and 1085-1086.
- What: fix-2 is `0386295` on origin/track/fix2; it is not on origin/main
  (`5c7bef6`, output above) and not in `490f749`. So on main and on
  track/read the plant is still the text replace, and exam-1 on
  track/read fails until fix-2 is on main and main is merged again; "is
  fixed by fix-2" reads as done. The gate replaces the text in a scratch
  copy of the list (`_seen_root`, gate1.py 322-332, copies kits/seen.yaml),
  not in kits/seen.yaml as the report says (536). "What is left of
  read-3" names exam-2, CI and the base session's go, not exam-1's FAIL:
  nothing says whether the go is to come with exam-1 failing, or after
  fix-2 lands and exam-1 runs again.
- Blocking: no (the cause is right by the code and the log; the go is
  the base session's).
- Fix: "fixed on track/fix2 by fix-2 (`0386295`), not yet on main"; "in a
  scratch copy of kits/seen.yaml"; and in "What is left": exam-1 fails on
  `490f749` until fix-2 is on main, with what the base session decides
  for it.

### R3B-25: the section "Gates" leaves kits/seen.yaml out of what read-3b changes

- Where: docs/reports/read-3b.md:499-504.
- What: "read-3b changes src/specfirst/progressgate.py and its test ...,
  and adds the first files of docs/rounds/. The gates that read them:
  ... exam-1 and exam-2 (the seen list ...)". read-3b also adds a row to
  kits/seen.yaml (`bbb5cb3`; `git diff --stat cbe417c c5180ff`:
  kits/seen.yaml, 6 lines added), and that list is what exam-1's checks
  "seen list" and "seen column" read; as written, "them" does not hold
  the seen list.
- Blocking: no.
- Fix: "... adds the first files of docs/rounds/ and a row of
  kits/seen.yaml" (without the kit's number, given R3B-17).

### R3B-26: a label stands as the first line of make test's output

- Where: docs/reports/read-3b.md:1385 ("make test at 490f749").
- What: in the block "On the merge `490f749`" the line stands as output,
  but the output's first line is the wait for a slot (above) and its last
  line the count. I read only those two lines, so it is either the
  author's label or a line from inside the file, and it is marked as
  neither; the block of `c5180ff` (1381) has no such line.
- Blocking: no.
- Fix: put the label in the prose before the block, as for `c5180ff`, or
  mark the lines left out with "...".

### Checked and found right (pass 5)

- The table "Gates" (508-515): each row's commit is its log's first line,
  its verdict the log's GATE line, its count the log's check lines; the
  output section's five blocks are the logs' first lines and closing
  tables byte for byte; the committed logs are the clean-clone copies
  byte for byte, each from a fresh clone (/tmp/specfirst-clean-* in the
  environment check, "clean clone gate read-1d" and "clone deleted" in
  read-1d's clean-clone log).
- make test: "4267 passed, 109 deselected" on `c5180ff` and "4316 passed,
  109 deselected" on `490f749` (517-518, 1381, 1386) are the last lines
  of the two outputs; the times (2:58:44, 3:05:36) too.
- The merge paragraph (520-531): the base is `cbe417c`; both sides changed
  exactly docs/lessons.md and tests/unit/test_progress.py; the one
  conflict is in docs/lessons.md; main's change of test_progress.py is
  the two comments without "the draft", merged without a conflict; main's
  code folders are src/specfirst/gen/, src/specfirst/compile/ and
  src/specfirst/gates.py, as named, and its standard/ files are of
  catalog@4 and open-default@4 (BACKLOG.yaml and versions.yaml with them).
- exam-1 (533-538): "seen list" is its only FAIL; the plant NOT REFUSED is
  "a row with a kit ID, a train split and no date", the first plant of
  `seen_list`, written by `replace("seen: []", ...)` at gate1.py 373;
  `_holds` prints "NOT REFUSED: " and the problems found, here none, so
  the planted list was the copy unchanged. `c6bd75b` (2026-12-14) took the
  list from `seen: []` to 16 rows and is on main; `bbb5cb3` added the
  17th. fix-2 replaces the text replace by load, add and write
  (`plant_seen_row`). The other four plants are refused and the other 10
  checks pass. Two results of `seen_list` print nothing (the throwaway's
  entry beside its seed file, and the scratch list's problems after the
  add); the report claims nothing of them, and by the code the plant
  alone explains the FAIL. The wording is the base session's.
- R3B-21: the new wording of lesson 237 and of the state says only what
  the output shows (one name, four failures) and what the code shows (the
  one test file that uses progressgate; the cause, marked "by the code"
  in the lesson).
- The added logs and text: ASCII, LF, no e-mail address, user folder or
  token; the only seeds are the named gate seeds ('gen-2a', 'read-1d',
  the gate seed of exam-1) and the throwaway seed, whose kit IDs and hash
  prefixes are already in logs on main; the dev seed's kits show only as
  counts (the seen list by unit, 4 round files); no kit of the round is
  named in a log. The text names kits by number only.
- The base session's rule 1 for words: the new prose says what the logs
  and the code show, names what ran where (gate, commit, check), and
  names exam-1's miss by its shape (a plant by text that a list with rows
  does not hold), except as R3B-22 to R3B-24 say.
- For the base session, no finding: fix-2's lesson row on track/fix2 is
  numbered 236, as is track/read's renumbered row of read-3b; whichever
  lands on main second renumbers its rows (CLAUDE.md, `python -m
  specfirst.lessons --against origin/main`), and the state's citations of
  lessons 236 and 237 move with them.

## Verdict (pass 5)

Signed, on `4474735`: the table "Gates" and the output section match the
five logs line for line and byte for byte, the logs are the clean-clone
copies, the make-test counts are the last lines of the two outputs, the
merge paragraph's files, conflict and folders hold, and exam-1's one
failing check is the dead plant of `c6bd75b` by the log and the code.
R3B-21 is closed. R3B-22 to R3B-26 are not blocking: a pass claimed
without output, the state crediting the rule with the base session's
drop, where fix-2 is and what is left for exam-1, the seen list left out
of what read-3b changes, and a label inside an output block. R3B-17 stays
with the base session. This signature does not decide whether the merge
may go with exam-1 failing (the base session's go), and it does not cover
exam-2, which is still running. No pytest and no gate ran in this pass.

## The author, after pass 5

R3B-22 to R3B-26 are folded in:
- R3B-22: the log of read-1d on `db9f391` was kept outside the checkout
  before the run on the merge wrote over the clone copy; it is now
  docs/reports/read-3b.db9f391.read-1d.gate.log, with a row of its own in
  the table and its block in the output section.
- R3B-23: the state says "the base session dropped their reruns"; the
  report says their unit tests ran test_progress.py before the merge,
  that the merged file passed in make test and in the unit tests of
  read-1d and exam-1 on `490f749`, and names the rule's miss by its shape
  (standard/versions.yaml, changed by main alone, read by the progress
  page; no site gate on `490f749`).
- R3B-24: "fixed on track/fix2 by fix-2 (`0386295`), not yet on main nor in
  `490f749`", "a scratch copy of kits/seen.yaml", and in the state's "What
  is left": the base session's go also decides on exam-1.
- R3B-25: "and a row of kits/seen.yaml".
- R3B-26: the label is in the prose before the block, which names where
  the commit comes from.

## The author, after merging main `67fdb33`

Main `67fdb33` (fix-2) is merged into track/read as `44b302b`; the one
conflict was docs/lessons.md. Main's rows 235 and 236 (fix-2) stand, and
track/read's rows 235, 236 and 237 are now 237, 238 and 239 in
docs/lessons.md and docs/state/read.md. The review's own text above keeps
the numbers it had: lesson 237 in passes 4 and 5 is now 239, and the
note after merging `5c7bef6` maps 233 and 234 to 236 and 237, now 238
and 239. The report's
paragraph on exam-1 now says that fix-2 reached main and track/read after
the run on `490f749`, and that exam-1 was not run again.

exam-2 then passed on `490f749` (12 of 12 checks); its log is
docs/reports/read-3b.exam-2.gate.log, with its row in the report's table
and its block in the output section.

## The author, after the base session's answer to R3B-17

On the base session's word of 2026-12-16, the tree names the seen kit
"one kit of the round" and no line says which kit of the round it is:
- docs/reports/read-3b.md: the sections "What ran", "Seen", "Limits" and
  "Open points" and the output of the seen list name it so; the command
  of the mark writes its number as `<n>`; the other four kits are named
  "the other four kits". The 30 per-run lines of the output "The calls of
  `bin/ask` and `bin/check`" are left out (the totals stay): one of them
  showed the round's one `bin/check` call that ran and failed, which the
  section "Seen" names as the source of the mark.
- docs/state/read.md and lesson 238: the same wording.
- This file: the quotes of `bbb5cb3`'s subject write the number as `<n>`;
  R3B-17's text and pass 2's tally no longer give the number or the run.
  The kit's number still stands beside its scores, its asks and its
  denials, where nothing ties it to the mark.
