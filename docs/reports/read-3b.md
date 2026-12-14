# read-3b: the first live round, the real SAP report and the ask demo (report)

Track read, worktree `specfirst-read`, branch `track/read`, session read-3.
Date: 2026-12-14. PLAN.md 13.6, read-3. Choices: docs/decisions/ADR-038.md
("The cost of the first live round"). Review: docs/reports/read-3b.review.md
(rule R7).

The owner approved the round on 2026-12-14 in the base session's question
dialog, word for word: "CLI, subscription (Recommended)" and "USD 30". The
path: the CLI reader on the owner's subscription, no API key. The scope:
ADR-038's plan, the next five dev kits of the split plan not yet seen, x 2
conditions x 3 repeats = 30 runs. The cap: USD 30, set in each run's own
flag (`--cap 30`).

Kits are named by their number in the set of the dev seed, never by their ID
(ADR-016, decision 4). No run folder, task, transcript, kit value, seed or
seed hash is in the repository.

## Result

- 30 runs of arm R started and 30 finished: kits 16, 17, 25, 26 and 27 of
  the dev seed, stage C, conditions `notes` and `catalog`, repeats 1 to 3,
  repeat by repeat, from 22:08:02Z to 23:05:37Z. Every run passed its own
  checks (`RUN ...: PASS`): within budget, valid output files, the task
  folder holds only what a reader may see, the canary scan clean. Every
  run is fresh and has a score: `run repeats` counted 30 of 30.
- Spend: USD 22.6702 for the 30 runs, as the CLI's `cost.usd` (its estimate
  at API prices, not a charge, on a subscription; ADR-038, "For the
  owner", item 2), then USD 0.7111 for the run on the pilot: USD 23.3813 of
  the cap of USD 30. Dearest run USD 0.8997. Cost per run: `catalog` mean
  USD 0.76, range 0.66 to 0.87; `notes` mean USD 0.75, range 0.68 to 0.90
  (15 runs each). No run met a usage limit.
- The spread (`specfirst run repeats`, below): the reader is right on 111
  to 113 of 113 decisions per repeat and condition, summed over the five
  kits. The code shows a difference between the conditions where the ranges
  do not overlap: `catalog` above `notes` on status (113.0 against 111.3)
  and span (111.0 against 109.7) in total, on span, status and value of the
  class house_default, and on span, status and value of the unit
  mod-populations (23.0 against 22.0 of 23). Each of these differences is
  one or two decisions. 2 of 113 decisions change between fresh runs in each
  condition.
- The ask demo (kits 17 and 27, each with one decision whose gold status is
  `asked`): every one of the 12 runs called `bin/ask` once. 9 calls, by
  the relative path, reached the oracle, each about the decision gold
  marks `asked` (precision 1.00, recall 9 of 12; the score does not read
  the question of a call the oracle never saw). The other 3 called the tool by the absolute path of the
  task folder, which the rules of the adapter do not allow: the CLI denied
  them, and none of the 3 runs called it again (section "The permission
  rules").
- The real SAP (pilot CDISCPILOT01, stage T, report only): the reader wrote
  `tfl.output.include` = `not_included`, stated, citing the same three
  passages of the SAP that std-2's records cite. std-2 records the table as
  included with the status `conflict` (the ARS example has it; the SAP does
  not plan it). It listed 7 paragraphs as unmapped; std-2 has records for 4
  of them, 3 of those custom.
- The round records: round 1 of the four units of the slice, split dev,
  docs/rounds/<unit>/round-001.json, two lines of 15 runs on 5 kits each,
  nothing left out; `specfirst round check --ledger`: 0 problems. Every
  output of every run is identical to gold on the visible data and on the
  twin. They merge into main only on the base session's go.

## What ran

### The kits

The split plan (`gen.kits.SPLIT_PLAN`) gives kit n of a set the split at
place (n - 1) mod 10, so kits 5, 6 and 7 of every ten are dev. ADR-016 ran
kits 5, 6, 7 and 15 of the dev seed; the next five dev numbers are 16, 17,
25, 26 and 27 (ADR-038). They were written outside every checkout from the
dev seed (`specfirst gen kits --seed-file FILE --out DIR --first 16 --count
2`, then `--first 25 --count 3`) under the heavy lock (slot 2, 12 min 52 s),
each kit's own seed in a file beside the dev seed (kit 5's file gives the
form, `kits.kit_seed`). Tiers by `documents.TIER_PLAN`: kits 16 and 26
full, kit 25 standard, kits 17 and 27 the ask demo.

| Kit | Files | Decisions separated on the twin | Canaries per run |
| --- | --- | --- | --- |
| 16 | 132 | 16 of 23 | 28,023 from 182 files |
| 17 | 131 | 18 of 22 | 36,141 (`notes`), 36,143 (`catalog`) from 180 files |
| 25 | 132 | 16 of 23 | 32,934 from 181 files |
| 26 | 132 | 15 of 23 | 78,672 from 182 files |
| 27 | 131 | 17 of 22 | 30,248 from 182 files |

No kit of the round is on the seen list (`kits/seen.yaml` and the seed's
list of seen kits name kits 5, 6, 7 and 15 only), and each line of
`run repeats` says "seen 0 of 5 kits".

### The runs

On the owner's machine, the CLI 2.1.327 (`claude.exe`, a Windows program
run through WSL interop), model `claude-opus-5-5`, from track/read at
`5ad0a84` (main `27b8869` merged; make test 4194 passed on it). The task
and run folders lie under `C:/Users/<user>/AppData/Local/`, outside every
checkout. ANTHROPIC_API_KEY was unset in WSL and in the Windows process,
user and machine environments. The run's deny list (SPECFIRST_DENY) added
the folders of the Claude apps and the CLI under the Windows user's
AppData (Local/Temp/claude among them), the slice's old task folders and the
folder of the seed files, besides the roots the code protects
(`runs.protected_roots`).

Per run, as ADR-038 plans it:

    specfirst run arm KITS/kit-NNN --arm R --stage C --condition COND \
        --repeat N --cap 30 --seed-file SEEDS/kit-NNN.seed

with SPECFIRST_TASKS, SPECFIRST_RUNS and SPECFIRST_READER set, for N in 1,
2, 3 (outer), kit NNN in 016, 017, 025, 026, 027, COND in `notes`,
`catalog`, all 30 runs in one folder of runs, so the cap held over all of
them. The driver stopped at the first run that exited nonzero; none did, so
no run was made again. Each run's own USD budget is the smaller of its
budget (USD 10) and what is left of the cap: the last three runs had USD
9.60, 8.86 and 8.11. A run took 18 to 26 turns under `notes` and 35 to 39
under `catalog`, 60 to 115 s wall.

`run arm` was run without `--score`: `run repeats` scores every counted run
on its kit itself. The reader's tools in a run are `bin/ask` and `bin/check`
(light); `run repeats`, the scores of the ask demo, the pilot's score and
the round records ran under the heavy lock (`python -m specfirst.resources
hold`).

## Spend against the cap

| Kit | `notes` r1, r2, r3 (USD) | `catalog` r1, r2, r3 (USD) |
| --- | --- | --- |
| 16 | 0.6985, 0.7537, 0.7616 | 0.7913, 0.7288, 0.7243 |
| 17 | 0.7153, 0.7454, 0.7334 | 0.8653, 0.7730, 0.8125 |
| 25 | 0.7646, 0.8461, 0.7411 | 0.7450, 0.7266, 0.7515 |
| 26 | 0.6983, 0.7858, 0.6801 | 0.7665, 0.7209, 0.7393 |
| 27 | 0.7154, 0.8997, 0.7520 | 0.7944, 0.6606, 0.7791 |

Runs started 30, finished 30 (each with run.json), charged 30 (fresh, of a
model): USD 22.6702. ADR-038 estimated USD 23.40 at the dry run's USD 0.78;
the mean run cost USD 0.7557. Before the pilot run (which `run pilot` holds
to no cap) the same rule was checked by hand over both folders of runs: USD
22.6702 spent plus USD 1.80 held (twice the dearest run) is within USD 30.
The pilot run cost USD 0.7111: USD 23.3813 in all.

## The spread of the fresh runs

`specfirst run repeats --runs RUNS --kits KITS`, full output in "Commands
and output". Every line names the provenance of the runs it reads: fresh
30. A mean and range is over the three repeats of the count of decisions
right, summed over the five kits ("of" the decisions scored on it).

| Scope | Dimension | `catalog` mean (range) | `notes` mean (range) | Of | The code's claim |
| --- | --- | --- | --- | --- | --- |
| all | value | 112.3 (111 to 113) | 111.7 (111 to 112) | 113 | none (overlap) |
| all | status | 113.0 (113 to 113) | 111.3 (110 to 112) | 113 | `catalog` above |
| all | quote | 111.0 (111 to 111) | 111.0 (111 to 111) | 111 | none |
| all | span | 111.0 (111 to 111) | 109.7 (109 to 110) | 111 | `catalog` above |
| document_rule | each of value, status, quote, span | 69.0 (69 to 69) | 69.0 (69 to 69) | 69 | none |
| house_default | value | 42.0 (42 to 42) | 41.0 (41 to 41) | 42 | `catalog` above |
| house_default | status | 42.0 (42 to 42) | 40.7 (40 to 41) | 42 | `catalog` above |
| house_default | quote | 42.0 (42 to 42) | 42.0 (42 to 42) | 42 | none |
| house_default | span | 42.0 (42 to 42) | 40.7 (40 to 41) | 42 | `catalog` above |
| study_input | value | 1.3 (0 to 2) | 1.7 (1 to 2) | 2 | none |
| study_input | status | 2.0 (2 to 2) | 1.7 (1 to 2) | 2 | none |
| study_input | quote, span | 0.0 | 0.0 | 0 | none |
| mod-ae-emergence | value | 24.3 (23 to 25) | 24.7 (24 to 25) | 25 | none |
| mod-ae-emergence | status | 25.0 (25 to 25) | 24.7 (24 to 25) | 25 | none |
| mod-ae-emergence | quote, span | 23.0 | 23.0 | 23 | none |
| mod-populations | value, status, span | 23.0 (23 to 23) | 22.0 (22 to 22) | 23 | `catalog` above |
| mod-populations | quote | 23.0 | 23.0 | 23 | none |
| mod-treatment | each | 30.0 (30 to 30) | 30.0 (30 to 30) | 30 | none |
| tfl-ae-summary | status, span | 35.0 (35 to 35) | 34.7 (34 to 35) | 35 | none |
| tfl-ae-summary | value, quote | 35.0 | 35.0 | 35 | none |

Decisions that change between fresh runs: `catalog` 2 of 113 (unit
mod-ae-emergence 2; class study_input 2); `notes` 2 of 113 (mod-ae-emergence
1, tfl-ae-summary 1; house_default 1, study_input 1).

What these numbers rest on, read from the aggregate lines only:

- The scores are near the ceiling: every difference the code shows is one
  or two decisions of 113. Under `notes` one decision of mod-populations
  (class house_default) is wrong in every repeat (22 of 23, range 22 to
  22); under `catalog` it is right in every repeat. Which kit and which
  decision is not read here (it would read the kits beyond their scores).
- The class study_input is the asked decision of the two ask kits. Its
  value counts only when the reader asked (section 9's rule); the runs whose
  `bin/ask` was denied (below) score it wrong. The `catalog` range 0 to 2
  and the 2 changing decisions of mod-ae-emergence under `catalog` are those
  denials: in repeat 3 both ask kits' `catalog` runs had the ask denied.
- The rule of the code: a difference only where the ranges do not overlap
  (ADR-038). With three repeats and ranges this narrow, a decision wrong in
  every repeat of one condition and right in every repeat of the other
  makes a difference by itself.

## The ask demo (PLAN.md 13.6)

Kits 17 and 27 are of the ask tier: one decision each is left out of the
documents and answered by the oracle when asked. Per run, the aggregate
lines `asks:` and `unmapped:` of its score (`runs.score`, every other line
of the score dropped unread; scratch script, under the heavy lock):

| Kit | Condition | r1 | r2 | r3 |
| --- | --- | --- | --- | --- |
| 17 | `notes` | asked, right | asked, right | not asked (denied) |
| 17 | `catalog` | asked, right | asked, right | not asked (denied) |
| 27 | `notes` | asked, right | asked, right | asked, right |
| 27 | `catalog` | asked, right | asked, right | not asked (denied) |

"Denied": the run's one call of `bin/ask` named the tool by its absolute
path and the CLI denied it, so the oracle never saw the question. Asks
(as the score counts them, from the oracle's log): 9 given, 12 in gold over
the 12 runs, 9 right: precision 1.00, recall 9 of 12. No run asked about a
decision that gold does not mark `asked`. On kits 16, 25 and 26 no run asked (0 in gold).
Unmapped: 0 given and 0 in gold in every run.

## The permission rules: 53 denials, 9 of them a tool by its absolute path

The adapter runs the CLI with `--permission-mode manual --permission-prompts
none`: a Bash command that no rule allows is denied (ADR-010, decision 1).
The rules allow the two tools by their relative path only:
`Bash(bin/ask *)`, `Bash(./bin/ask *)`, `Bash(bin/check *)`, `Bash(./bin/check
*)` and the older `:*` forms (`adapter.ALLOWED_TOOLS`). Counted over the 30
transcripts (counts only; every ID and quoted string masked in what was
printed):

- 53 denials, in every run: 44 Bash commands other than the two tools (a
  listing, `cat` of files, a heredoc into out/, a loop over files), and 9
  calls of `bin/ask` or `bin/check` by the absolute Windows path of the
  task folder (`C:/Users/<user>/AppData/Local/.../tasks/task-<hex>/bin/ask
  ...`), in 6 runs.
- `bin/ask`: 12 calls, one in each run of kits 17 and 27; 9 by the
  relative path (`bin/ask ...` or `cd <task folder> && bin/ask ...`), all
  allowed; 3 by the absolute path, all denied (kit 17 `notes` and
  `catalog`, kit 27 `catalog`, each in repeat 3).
- `bin/check`: 31 calls; 6 by the absolute path, all denied; the others,
  as `bin/check` or `cd <task folder> && bin/check`, allowed. One allowed
  call exited 1 (a problem it found in out/).
- Every run's output files were valid when the harness checked them,
  denied `bin/check` or not.

So the misses of the ask demo come from the form of the command, not from
the reader's choice to ask: every call of `bin/ask` by the relative path
was answered, every call by the absolute path was denied, and no reader
called the tool again after a denial. That all three are in repeat 3 is
not explained here. The slice of ADR-016 met the same shape once
(`bin/check` by its absolute path, docs/reports/slice-ae-summary.md,
"Checks"); here it cost three asks.
A fix (an allow rule for the absolute path of the run's own task folder, or
a line of TASK.md that names the relative form) is a change of the harness,
outside this round: proposed, not made (see "Open points").

### Paths outside the task folder

Two tool uses of the 30 runs name a path outside their task folder, both
the reader CLI's own scratch folder under the Windows temp folder
(`C:/Users/<user>/AppData/Local/Temp/claude/<hex>/<session>/scratchpad/`):
a Write of a script, refused by the deny list ("File is in a directory that
is denied by your permission settings"), and a Bash command, denied by the
permission mode. Neither ran. The roots the code protects
(`runs.protected_roots`, `HOME_DENIED`: .claude, Desktop, Documents,
Downloads of the Windows home) do not name the temp folder; this round's
SPECFIRST_DENY did. Without it the Write would have been allowed: a known
miss by shape, named under "Open points".

## The real SAP report (PLAN.md 13.6)

`specfirst run pilot --arm R --folder DIR --runs PILOTRUNS` (stage T,
condition `notes`; the pilot folder from the fetch cache, outside every
checkout; its run in a folder of its own, so that `run repeats` and `round
record` never read it), then `specfirst score pilot --run RUN` under the
heavy lock. Run `R-task-3fbe9c111394`: 15 turns, 50.0 s wall, USD 0.7111,
within budget, valid output files, the task folder holds only what a reader
may see, canary scan 11,980 canaries from 115 files clean, 1 permission
denial, no ask; allow list 20 files of the kit taken, 5 refused; nothing
sealed opened.

### Its record against std-2's

The reader wrote one record, as the slice's run did:

| Decision | Reader (SAP alone) | std-2 (kits/cdiscpilot01/gold/decisions/safety.jsonl) |
| --- | --- | --- |
| `tfl.output.include` (the AE summary, Out14-3-1-1) | `not_included`, stated; cites SAP `18/p9` (the heading of the list of data displays), `19/p8` (the list's item 18, the incidence of treatment-emergent adverse events), `16/p13` (no formal summary of adverse events leading to discontinuation) | `included`, status `conflict`, source `none`; cites SAP 13.1.1 twice (the heading of the list, and its items 18 and 19); the record of `tfl.ae.summary.rows` cites SAP 11.4, the sentence of `16/p13` |
| `tfl.ae.summary.rows` | no record (the catalog: no other decision of the family applies to a table not included) | `stated_rows`, eight rows, status `conflict`, source `none`; evidence: the ARS example's eight analyses |
| `tfl.columns.arms`, `tfl.columns.total`, `tfl.rounding.rule` | no record; the build takes the house default | `default` records with the same values the build used (`ascending_dose_placebo_first`, `none`, `half_away_from_zero`) |

The reader and std-2 cite the same three passages (the reader by page and
paragraph of the PDF text, std-2 by section). They differ in the value and
the status: std-2 records the table the ARS example builds and marks that
the SAP does not plan it (`conflict`, source `none`); a reader of the SAP
alone has no example to conflict with and records what the SAP says. The
status `conflict` cannot be reached from the SAP alone. The score: arm R
built no output (produced 0 of 1, 0 of 27 cells); with
`tfl.output.include` = `included` the trace explains 15 cells, 3 more by
`tfl.ae.summary.rows`, and 9 lie in rows for ADAE.RELGR1, which the
reference ADaM lacks; 0 unexplained. The same as the slice's run.

### What it could not map

Its unmapped.jsonl lists 7 paragraphs of the SAP (the slice's run listed
3), each outside the unit of the task (tfl-ae-summary), held here against
std-2's records:

| SAP | The reader's note, shortened | std-2 |
| --- | --- | --- |
| `16/p3` (11.2) | AE incidence by preferred term, each active arm against placebo by Fisher's exact test | `custom:socpt-fisher`: a custom record, the catalog has no entry |
| `16/p12` | a table of serious AEs by organ class and term, Fisher's exact test against placebo | no record of its own (the test of the organ class and term table is `custom:socpt-fisher`) |
| `32/p46` (template 13) | the organ class and term table shows total events beside subject counts | `tfl.ae.socpt.counts`, status `conflict` (counts subjects): a catalog entry of a unit the task does not ask |
| `16/p9` | dermatologic AEs flagged as of special interest; time to the first event | no record |
| `10/p5` | sites with fewer than 3 patients in a group pooled | no record of the pooling; `custom:eff-model-terms` uses the pooled site group SITEGR1 |
| `10/p17` (8.1) | LOCF for missing post-baseline efficacy values; no imputation of safety data | `custom:eff-visit-record`, `custom:eff-mmrm-records`: custom records |
| `18/p3` | the sort order of the concomitant medication table | no record (the pilot kit has no such output) |

The pilot has no gold list of unmapped paragraphs, so none of this is
scored (report only, ADR-005, decision 5).

## The round records

`specfirst round record --unit U --round 1 --runs RUNS --kits KITS
--ledger LEDGER` for each of the four units of the slice, one after another
under the heavy lock, on `81cc211` (a record written into the checkout
names its commit, and `round record` refuses a tree with other changes);
then `specfirst round check --ledger LEDGER`: 0 problems. Before that the
same four with `--out` and a scratch copy of the ledger, on `5ad0a84`: the
same counts; the records differ only in the commit they name. The files:
docs/rounds/<unit>/round-001.json (commit `480d95f`), split dev,
`kit_sets` "ledger". The ledger of kit sets (it names the kit IDs) lies
beside the dev seed, outside every checkout, mode 600; this round started
it.

Each record has two lines, `catalog` and `notes`, of 15 fresh runs on 5
kits, nothing left out (`left_out` all 0, no failed run), `seen` 0 of 5,
cost USD 22.6702 (30 live calls).

| Unit | Kind | Decisions right, `catalog` | Decisions right, `notes` |
| --- | --- | --- | --- |
| mod-treatment | module | 90/90 | 90/90 |
| mod-populations | module | 69/69 | 66/69 |
| mod-ae-emergence | module | 73/75 | 74/75 |
| tfl-ae-summary | table family | 105/105 | 105/105 |

The build rows are the same in the four records, on the visible data and
on the twin alike: every output of every run identical to gold (15 of 15
per line; accepted 0, differs 0), and every ADaM value printed, every
result and every cell right:

| Line | ADaM printed (visible / twin) | Results | Cells |
| --- | --- | --- | --- |
| `catalog` | 39,862 / 44,599 of the same | 463/463 | 257/257 |
| `notes` | 40,020 / 44,766 of the same | 483/483 | 267/267 |

So the decisions the reader got wrong change no ADaM value, result or
cell on these data. The totals of the two lines differ because a cell that
waits for a decision recorded without a value is not scored (ADR-014):
`not_scored.pending` is 20 on each `catalog` line, over both datasets, and
0 on each `notes` line. That agrees with the two `catalog` runs of repeat
3 whose ask was denied recording the asked decision without a value (its
status is right in every `catalog` repeat, its value counts only when
asked); this is read from the counts, not from the runs.

The round records merge into main only on the base session's go: main's
progress page (`pages.yml`, `specfirst.progress`) reads docs/rounds/.

## Checks

- The canary scan of every run is clean: 30 runs on the dev kits (28,023 to
  78,672 canaries per run) and the pilot run (11,980).
- Every run's task folder holds only what a reader may see; no tool of
  `bin/` was rewritten; no run read a sealed file.
- No run failed, so none was made again and none is left out of the set.
- PLAN.md 13.6, the gate of read-3, point by point: scores by dimension,
  class and unit, and the cost per run, each as the mean and range of three
  fresh runs per kit and condition (yes: 3 per kit and condition, 30 fresh);
  a difference claimed only where the ranges do not overlap (the code's
  rule; the claims above are its lines); the decisions that change between
  fresh runs counted by unit and class (yes); every line names the
  provenance of the runs it reads (yes: fresh 30); the canary scan clean
  (yes). Then N3: the owner's node.

## Limits

- Five kits, three repeats: a range of three draws. A difference of one
  decision summed over five kits passes the code's rule when that decision
  is wrong in every repeat of one condition.
- The ask demo's recall is held down by the permission rules, not measured
  free of them: 3 of 12 runs could not ask.
- The cost is the CLI's estimate at API prices. On the subscription it is
  not a charge; how much of the plan's limits the round used is not
  measured.
- Which decisions were wrong is not read: only the aggregate lines of the
  scores. The transcripts were read for counts of tool uses, permission
  denials and paths outside the task folder, every ID and quoted string
  masked.

## Open points (for the base session)

1. The absolute path of `bin/ask` and `bin/check` (section "The permission
   rules"): an allow rule for the run's own task folder by its absolute
   path, or a line of TASK.md that names the relative form. A change of
   src/specfirst/harness (adapter or task), its tests and the gates read-2a
   and read-2b; outside this round.
2. The CLI's own scratch folder under the Windows temp folder is not among
   the roots the code protects; on this machine SPECFIRST_DENY named it.
3. Whether kits 16, 17, 25, 26 and 27 count as seen (ADR-041): read here
   only through aggregate lines and the masked counts above; not added to
   the seen list.

## Commands and output

Every command ran in WSL (Ubuntu 24.04, as root) from the worktree with
`. scripts/env.sh`; the scripts that drove them lie outside the repository.
KITS, SEEDS, TASKS and RUNS are folders outside every checkout. Kit IDs are
written as kit numbers and task IDs as `<hex>` here.

### The kits (19:03:51Z to 19:16:43Z)

    $ python -m specfirst.resources hold read3-kits -- specfirst gen kits \
        --seed-file SEEDS/dev.seed --out KITS --first 16 --count 2   # then --first 25 --count 3
    kit 5's seed file is kits.kit_seed(seed, 5)
    heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
    kit 16 of the set: <ID>, dev, 132 files; 16 of 23 decisions separated on the twin
    kit 17 of the set: <ID>, dev, 131 files; 18 of 22 decisions separated on the twin
    kit 25 of the set: <ID>, dev, 132 files; 16 of 23 decisions separated on the twin
    kit 26 of the set: <ID>, dev, 132 files; 15 of 23 decisions separated on the twin
    kit 27 of the set: <ID>, dev, 131 files; 17 of 22 decisions separated on the twin

### The round (22:08:02Z to 23:05:37Z)

    $ specfirst run arm KITS/kit-NNN --arm R --stage C --condition COND \
        --repeat N --cap 30 --seed-file SEEDS/kit-NNN.seed      # 30 times, repeat by repeat

The first run's lines as the driver printed them:

    == kit-016-notes-r1 start 22:08:02 end 22:09:43 exit 0
    run R-task-<hex>-r1: arm R, stage C, condition notes, task task-<hex> (23 decisions)
      cost: 20 turns, 70.2 s wall, 64.1 s API, tokens in 18 out 6343 cache write 63359 cache read 323373, USD 0.6985 (CLI: 0.6984786000000001)
      budget: {'turns': 100, 'seconds': 2700, 'usd': 10.0}: within
      outputs: decisions.jsonl 23 lines, questions.jsonl 0 lines, unmapped.jsonl 0 lines
      output files: valid
      task folder: holds only what a reader may see
      canary scan: 28023 canaries from 182 files; clean
      RUN R-task-<hex>-r1: PASS
    == kit-016-catalog-r1 start 22:09:43 end 22:11:34 exit 0
    run R-task-<hex>-r1: arm R, stage C, condition catalog, task task-<hex> (23 decisions)

Every run, from the same lines:

| Repeat | Kit | Condition | Start | End | Exit | Turns | Wall s | API s | USD | Budget USD | Files | Task folder | Canaries / files | Scan | Run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 16 | `notes` | 22:08:02 | 22:09:43 | 0 | 20 | 70.2 | 64.1 | 0.6985 | 10.0 (within) | valid | clean | 28023 / 182 | clean | PASS |
| 1 | 16 | `catalog` | 22:09:43 | 22:11:34 | 0 | 37 | 78.6 | 80.9 | 0.7913 | 10.0 (within) | valid | clean | 28023 / 182 | clean | PASS |
| 1 | 17 | `notes` | 22:11:34 | 22:13:17 | 0 | 21 | 70.7 | 63.8 | 0.7153 | 10.0 (within) | valid | clean | 36141 / 180 | clean | PASS |
| 1 | 17 | `catalog` | 22:13:17 | 22:15:48 | 0 | 38 | 115.1 | 109.3 | 0.8653 | 10.0 (within) | valid | clean | 36143 / 180 | clean | PASS |
| 1 | 25 | `notes` | 22:15:48 | 22:17:35 | 0 | 21 | 71.7 | 68.4 | 0.7646 | 10.0 (within) | valid | clean | 32934 / 181 | clean | PASS |
| 1 | 25 | `catalog` | 22:17:35 | 22:19:30 | 0 | 35 | 82.1 | 82.3 | 0.7450 | 10.0 (within) | valid | clean | 32934 / 181 | clean | PASS |
| 1 | 26 | `notes` | 22:19:30 | 22:21:25 | 0 | 18 | 65.3 | 62.4 | 0.6983 | 10.0 (within) | valid | clean | 78672 / 182 | clean | PASS |
| 1 | 26 | `catalog` | 22:21:25 | 22:23:31 | 0 | 36 | 85.1 | 78.5 | 0.7665 | 10.0 (within) | valid | clean | 78672 / 182 | clean | PASS |
| 1 | 27 | `notes` | 22:23:31 | 22:25:19 | 0 | 20 | 76.4 | 68.5 | 0.7154 | 10.0 (within) | valid | clean | 30248 / 182 | clean | PASS |
| 1 | 27 | `catalog` | 22:25:19 | 22:27:28 | 0 | 38 | 92.1 | 85.0 | 0.7944 | 10.0 (within) | valid | clean | 30248 / 182 | clean | PASS |
| 2 | 16 | `notes` | 22:27:28 | 22:29:02 | 0 | 21 | 64.6 | 61.2 | 0.7537 | 10.0 (within) | valid | clean | 28023 / 182 | clean | PASS |
| 2 | 16 | `catalog` | 22:29:02 | 22:30:59 | 0 | 36 | 84.1 | 79.6 | 0.7288 | 10.0 (within) | valid | clean | 28023 / 182 | clean | PASS |
| 2 | 17 | `notes` | 22:30:59 | 22:32:57 | 0 | 20 | 83.4 | 76.0 | 0.7454 | 10.0 (within) | valid | clean | 36141 / 180 | clean | PASS |
| 2 | 17 | `catalog` | 22:32:57 | 22:35:11 | 0 | 39 | 96.4 | 84.0 | 0.7730 | 10.0 (within) | valid | clean | 36143 / 180 | clean | PASS |
| 2 | 25 | `notes` | 22:35:11 | 22:37:11 | 0 | 26 | 82.2 | 85.2 | 0.8461 | 10.0 (within) | valid | clean | 32934 / 181 | clean | PASS |
| 2 | 25 | `catalog` | 22:37:11 | 22:38:59 | 0 | 36 | 75.4 | 73.7 | 0.7266 | 10.0 (within) | valid | clean | 32934 / 181 | clean | PASS |
| 2 | 26 | `notes` | 22:38:59 | 22:41:02 | 0 | 20 | 82.4 | 81.2 | 0.7858 | 10.0 (within) | valid | clean | 78672 / 182 | clean | PASS |
| 2 | 26 | `catalog` | 22:41:02 | 22:43:00 | 0 | 35 | 73.7 | 72.6 | 0.7209 | 10.0 (within) | valid | clean | 78672 / 182 | clean | PASS |
| 2 | 27 | `notes` | 22:43:00 | 22:45:20 | 0 | 23 | 104.1 | 100.1 | 0.8997 | 10.0 (within) | valid | clean | 30248 / 182 | clean | PASS |
| 2 | 27 | `catalog` | 22:45:20 | 22:47:06 | 0 | 35 | 79.1 | 68.7 | 0.6606 | 10.0 (within) | valid | clean | 30248 / 182 | clean | PASS |
| 3 | 16 | `notes` | 22:47:06 | 22:48:47 | 0 | 23 | 67.5 | 65.3 | 0.7616 | 10.0 (within) | valid | clean | 28023 / 182 | clean | PASS |
| 3 | 16 | `catalog` | 22:48:47 | 22:50:35 | 0 | 35 | 76.4 | 73.3 | 0.7243 | 10.0 (within) | valid | clean | 28023 / 182 | clean | PASS |
| 3 | 17 | `notes` | 22:50:35 | 22:52:19 | 0 | 22 | 71.8 | 73.9 | 0.7334 | 10.0 (within) | valid | clean | 36141 / 180 | clean | PASS |
| 3 | 17 | `catalog` | 22:52:19 | 22:54:32 | 0 | 38 | 97.3 | 101.6 | 0.8125 | 10.0 (within) | valid | clean | 36143 / 180 | clean | PASS |
| 3 | 25 | `notes` | 22:54:32 | 22:56:15 | 0 | 20 | 70.5 | 67.9 | 0.7411 | 10.0 (within) | valid | clean | 32934 / 181 | clean | PASS |
| 3 | 25 | `catalog` | 22:56:15 | 22:58:07 | 0 | 37 | 77.3 | 80.6 | 0.7515 | 10.0 (within) | valid | clean | 32934 / 181 | clean | PASS |
| 3 | 26 | `notes` | 22:58:07 | 22:59:51 | 0 | 19 | 60.2 | 56.4 | 0.6801 | 10.0 (within) | valid | clean | 78672 / 182 | clean | PASS |
| 3 | 26 | `catalog` | 22:59:51 | 23:01:50 | 0 | 36 | 78.9 | 76.8 | 0.7393 | 9.6 (within) | valid | clean | 78672 / 182 | clean | PASS |
| 3 | 27 | `notes` | 23:01:50 | 23:03:31 | 0 | 22 | 73.5 | 68.1 | 0.7520 | 8.86 (within) | valid | clean | 30248 / 182 | clean | PASS |
| 3 | 27 | `catalog` | 23:03:31 | 23:05:37 | 0 | 37 | 89.5 | 93.2 | 0.7791 | 8.11 (within) | valid | clean | 30248 / 182 | clean | PASS |

### The spend (23:05:54Z)

A scratch script over RUNS (`runs.charged`, `runs.spent`, `runs.provenance`,
`runs.no_score`), one row per run (kit, condition, repeat | `cost.usd` |
charged | provenance | score), the last line:

    runs started 30, finished (run.json) 30; charged 30, USD 22.6702 of the cap of USD 30, dearest USD 0.8997

Every row: provenance `fresh`, `scored`.

### The spread (23:05:58Z to 23:06:58Z)

    $ python -m specfirst.resources hold read3-repeats -- specfirst run repeats --runs RUNS --kits KITS

    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    line: arm R, stage C, reader claude-code claude-opus-5-5 (cli 2.1.327), inputs "docs", core 57a75acf07a8, machine d3ff01b7d7a0: 30 runs, 30 fresh runs counted; provenance fresh 30
      the set: 5 kits with 3 fresh runs or more under each of catalog, notes; provenance fresh 30
      catalog: quote, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      catalog: span, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      catalog: status, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      catalog: value, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      catalog: quote, class house_default: mean 42.0, range 42 to 42 of 42; provenance fresh 30
      catalog: span, class house_default: mean 42.0, range 42 to 42 of 42; provenance fresh 30
      catalog: status, class house_default: mean 42.0, range 42 to 42 of 42; provenance fresh 30
      catalog: value, class house_default: mean 42.0, range 42 to 42 of 42; provenance fresh 30
      catalog: quote, class study_input: mean 0.0, range 0 to 0 of 0; provenance fresh 30
      catalog: span, class study_input: mean 0.0, range 0 to 0 of 0; provenance fresh 30
      catalog: status, class study_input: mean 2.0, range 2 to 2 of 2; provenance fresh 30
      catalog: value, class study_input: mean 1.3, range 0 to 2 of 2; provenance fresh 30
      catalog: quote: mean 111.0, range 111 to 111 of 111; provenance fresh 30
      catalog: span: mean 111.0, range 111 to 111 of 111; provenance fresh 30
      catalog: status: mean 113.0, range 113 to 113 of 113; provenance fresh 30
      catalog: value: mean 112.3, range 111 to 113 of 113; provenance fresh 30
      catalog: quote, unit mod-ae-emergence: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      catalog: span, unit mod-ae-emergence: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      catalog: status, unit mod-ae-emergence: mean 25.0, range 25 to 25 of 25, seen 0 of 5 kits; provenance fresh 30
      catalog: value, unit mod-ae-emergence: mean 24.3, range 23 to 25 of 25, seen 0 of 5 kits; provenance fresh 30
      catalog: quote, unit mod-populations: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      catalog: span, unit mod-populations: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      catalog: status, unit mod-populations: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      catalog: value, unit mod-populations: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      catalog: quote, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      catalog: span, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      catalog: status, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      catalog: value, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      catalog: quote, unit tfl-ae-summary: mean 35.0, range 35 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      catalog: span, unit tfl-ae-summary: mean 35.0, range 35 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      catalog: status, unit tfl-ae-summary: mean 35.0, range 35 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      catalog: value, unit tfl-ae-summary: mean 35.0, range 35 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      notes: quote, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      notes: span, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      notes: status, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      notes: value, class document_rule: mean 69.0, range 69 to 69 of 69; provenance fresh 30
      notes: quote, class house_default: mean 42.0, range 42 to 42 of 42; provenance fresh 30
      notes: span, class house_default: mean 40.7, range 40 to 41 of 42; provenance fresh 30
      notes: status, class house_default: mean 40.7, range 40 to 41 of 42; provenance fresh 30
      notes: value, class house_default: mean 41.0, range 41 to 41 of 42; provenance fresh 30
      notes: quote, class study_input: mean 0.0, range 0 to 0 of 0; provenance fresh 30
      notes: span, class study_input: mean 0.0, range 0 to 0 of 0; provenance fresh 30
      notes: status, class study_input: mean 1.7, range 1 to 2 of 2; provenance fresh 30
      notes: value, class study_input: mean 1.7, range 1 to 2 of 2; provenance fresh 30
      notes: quote: mean 111.0, range 111 to 111 of 111; provenance fresh 30
      notes: span: mean 109.7, range 109 to 110 of 111; provenance fresh 30
      notes: status: mean 111.3, range 110 to 112 of 113; provenance fresh 30
      notes: value: mean 111.7, range 111 to 112 of 113; provenance fresh 30
      notes: quote, unit mod-ae-emergence: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      notes: span, unit mod-ae-emergence: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      notes: status, unit mod-ae-emergence: mean 24.7, range 24 to 25 of 25, seen 0 of 5 kits; provenance fresh 30
      notes: value, unit mod-ae-emergence: mean 24.7, range 24 to 25 of 25, seen 0 of 5 kits; provenance fresh 30
      notes: quote, unit mod-populations: mean 23.0, range 23 to 23 of 23, seen 0 of 5 kits; provenance fresh 30
      notes: span, unit mod-populations: mean 22.0, range 22 to 22 of 23, seen 0 of 5 kits; provenance fresh 30
      notes: status, unit mod-populations: mean 22.0, range 22 to 22 of 23, seen 0 of 5 kits; provenance fresh 30
      notes: value, unit mod-populations: mean 22.0, range 22 to 22 of 23, seen 0 of 5 kits; provenance fresh 30
      notes: quote, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      notes: span, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      notes: status, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      notes: value, unit mod-treatment: mean 30.0, range 30 to 30 of 30, seen 0 of 5 kits; provenance fresh 30
      notes: quote, unit tfl-ae-summary: mean 35.0, range 35 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      notes: span, unit tfl-ae-summary: mean 34.7, range 34 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      notes: status, unit tfl-ae-summary: mean 34.7, range 34 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      notes: value, unit tfl-ae-summary: mean 35.0, range 35 to 35 of 35, seen 0 of 5 kits; provenance fresh 30
      catalog against notes: quote, class document_rule: means 69.0 and 69.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: span, class document_rule: means 69.0 and 69.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: status, class document_rule: means 69.0 and 69.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: value, class document_rule: means 69.0 and 69.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: quote, class house_default: means 42.0 and 42.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: span, class house_default: means 42.0 and 40.7: catalog above (the ranges do not overlap); provenance fresh 30
      catalog against notes: status, class house_default: means 42.0 and 40.7: catalog above (the ranges do not overlap); provenance fresh 30
      catalog against notes: value, class house_default: means 42.0 and 41.0: catalog above (the ranges do not overlap); provenance fresh 30
      catalog against notes: quote, class study_input: means 0.0 and 0.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: span, class study_input: means 0.0 and 0.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: status, class study_input: means 2.0 and 1.7: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: value, class study_input: means 1.3 and 1.7: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: quote: means 111.0 and 111.0: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: span: means 111.0 and 109.7: catalog above (the ranges do not overlap); provenance fresh 30
      catalog against notes: status: means 113.0 and 111.3: catalog above (the ranges do not overlap); provenance fresh 30
      catalog against notes: value: means 112.3 and 111.7: no difference shown (the ranges overlap); provenance fresh 30
      catalog against notes: quote, unit mod-ae-emergence: means 23.0 and 23.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: span, unit mod-ae-emergence: means 23.0 and 23.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: status, unit mod-ae-emergence: means 25.0 and 24.7: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: value, unit mod-ae-emergence: means 24.3 and 24.7: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: quote, unit mod-populations: means 23.0 and 23.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: span, unit mod-populations: means 23.0 and 22.0: catalog above (the ranges do not overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: status, unit mod-populations: means 23.0 and 22.0: catalog above (the ranges do not overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: value, unit mod-populations: means 23.0 and 22.0: catalog above (the ranges do not overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: quote, unit mod-treatment: means 30.0 and 30.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: span, unit mod-treatment: means 30.0 and 30.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: status, unit mod-treatment: means 30.0 and 30.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: value, unit mod-treatment: means 30.0 and 30.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: quote, unit tfl-ae-summary: means 35.0 and 35.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: span, unit tfl-ae-summary: means 35.0 and 34.7: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: status, unit tfl-ae-summary: means 35.0 and 34.7: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog against notes: value, unit tfl-ae-summary: means 35.0 and 35.0: no difference shown (the ranges overlap), seen 0 of 5 kits; provenance fresh 30
      catalog: 2 of 113 decisions change between fresh runs; by unit: mod-ae-emergence 2; by class: study_input 2; provenance fresh 30
      catalog: cost per run: mean USD 0.76, range 0.66 to 0.87 (15 runs); provenance fresh 30
      notes: 2 of 113 decisions change between fresh runs; by unit: mod-ae-emergence 1, tfl-ae-summary 1; by class: house_default 1, study_input 1; provenance fresh 30
      notes: cost per run: mean USD 0.75, range 0.68 to 0.90 (15 runs); provenance fresh 30

### The ask demo (23:07:51Z to 23:10:07Z)

    $ python -m specfirst.resources hold read3-asks -- python SCRATCH/asks177.py RUNS KITS

A scratch script: per run, `runs.score` on its kit, of which only the lines
that match `^  (asks|unmapped): \d+ given, \d+ in gold ` are printed.
Kits 17 and 27 (the other kits: `asks: 0 given, 0 in gold` in every run):

    kit 17 catalog r1 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (decisions with the status asked), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 17 catalog r2 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 17 catalog r3 | asked in run.json 0, answered 0 | asks: 0 given, 1 in gold (...), 0 of them right; precision none to judge, recall 0.00 | unmapped: 0 given, 0 in gold ...
    kit 17 notes r1 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 17 notes r2 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 17 notes r3 | asked in run.json 0, answered 0 | asks: 0 given, 1 in gold (...), 0 of them right; precision none to judge, recall 0.00 | unmapped: 0 given, 0 in gold ...
    kit 27 catalog r1 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 27 catalog r2 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 27 catalog r3 | asked in run.json 0, answered 0 | asks: 0 given, 1 in gold (...), 0 of them right; precision none to judge, recall 0.00 | unmapped: 0 given, 0 in gold ...
    kit 27 notes r1 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 27 notes r2 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...
    kit 27 notes r3 | asked in run.json 1, answered 1 | asks: 1 given, 1 in gold (...), 1 of them right; precision 1.00, recall 1.00 | unmapped: 0 given, 0 in gold ...

### The permission denials

    $ python SCRATCH/denials180.py RUNS

A scratch script over the transcripts: a tool result that starts
"Permission for this tool use was denied", by tool and by the form of the
command; each denial that involves `bin/ask` or `bin/check` printed with
every ID (`a.b...`), quoted string and hex run masked:

    kit 25 catalog r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/check
    kit 17 catalog r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/ask <text> --decision <id> --unit mod-ae-eme
    kit 17 catalog r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/check
    kit 27 notes r2 | Bash: another command | cd C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex> && mkdir -p out && cat > out/<id> <<<text> {<
    kit 27 notes r3 | Bash: another command | D=C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>; for f in <id> <id> <id> <id> <id> <id> <id> <
    kit 25 notes r2 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/check
    kit 27 catalog r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/ask <text> --decision <id> --unit mod-ae-eme
    kit 27 catalog r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/check
    kit 16 catalog r1 | Bash: bin/ask or bin/check by its absolute path | <text>
    kit 17 notes r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/ask <text> --decision <id> --unit mod-ae-eme
    kit 17 notes r3 | Bash: bin/ask or bin/check by its absolute path | C:/Users/<user>/AppData/Local/specfirst-read3/tasks/task-<hex>/bin/check
    permission denials 53 in 30 of 30 runs; naming a path outside the run's task folder: 1
      Bash: another command: 44
      Bash: bin/ask or bin/check by its absolute path: 9

Every tool use (any tool) naming a path outside its task folder, paths
masked (`SCRATCH/outside181.py RUNS`; the two `x:\n` matches are pieces of
JSON, not paths):

    Write | C:\\Users\\<user>\\AppData\\Local\\Temp\\claude\\<hex>\\<hex>-...\\scratchpad\\make.py f:\n | error: <tool_use_error>File is in a directory that is denied by your permissi
    Bash | C:/Users/<user>/AppData/Local/Temp/claude/<hex>/<hex>-.../scratchpad/gen.py R:\n f:\n | error: Permission for this tool use was denied. It requires approval, and thi
    tool uses naming a path outside the run's task folder: 2

### The pilot (23:13:17Z to 23:14:43Z)

    $ specfirst run pilot --arm R --folder DIR --runs PILOTRUNS
    $ python -m specfirst.resources hold read3-pilot-score -- specfirst score pilot --run PILOTRUNS/R-task-3fbe9c111394

    == before the pilot: 30 charged runs, USD 22.6702 spent, dearest USD 0.8997: within the cap of USD 30
    == pilot start 2026-12-14T23:13:17Z
    == pilot run exit 0 end 2026-12-14T23:14:31Z
    pilot folder: DIR
    run R-task-3fbe9c111394: arm R, stage T, condition notes, kit cdiscpilot01 (pilot), task task-3fbe9c111394 (7 decisions)
      reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
      cost: 15 turns, 50.0 s wall, 47.8 s API, tokens in 20 out 3616 cache write 69774 cache read 402366, USD 0.7111 (CLI: 0.7110652000000001)
      budget: {'turns': 100, 'seconds': 2700, 'usd': 10.0}: within
      inputs: selection docs
      allow list: 20 files of the kit taken (adam 2, documents 1, house 17), 5 refused (answers 1, gold_decisions 1, manifest 1, results 2)
      trace: 22 files of the kit opened before the run, of gold ['gold/data/adam/adae.parquet', 'gold/data/adam/adsl.parquet', 'gold/oracle.yaml']; nothing sealed
      units: tfl-ae-summary 4a79d4512ced, core 57a75acf07a8, machine d3ff01b7d7a0
      outputs: decisions.jsonl 1 lines, questions.jsonl 0 lines, unmapped.jsonl 7 lines
      asks: 0, answered 0
      output files: valid
      task folder: holds only what a reader may see
      canary scan: 11980 canaries from 115 files; clean
      permission denials: 1
      RUN R-task-3fbe9c111394: PASS
    == pilot score exit 0 end 2026-12-14T23:14:43Z
    heavy lock /run/lock/specfirst-heavy.2.lock: taken (slot 2, processors 8-11)
    run R-task-3fbe9c111394, arm R, provenance fresh; a single run
    the reader's records: 1
      tfl.output.include (tfl-ae-summary): {"rule": "not_included"}, stated; cites sap [18/p9] "Table of Contents for Data Display Specifications"; sap [19/p8] "Incidence of Treatment Emergent Adverse Events by Treatme..."; sap [16/p13] "For this submission, no formal summarization of adverse e..."
    pilot CDISCPILOT01, arm R (a reader's table decisions, the house default where it wrote none), stage T (table decisions on the reference ADaM); report only
    key: the results CDISC's ARS example embeds for its adverse event summary (Out14-3-1-1), as the kit's layout places them
      the table decisions built: tfl.output.include = {"rule": "not_included"}; tfl.population = {"rule": "safety"}; tfl.columns.arms = {"rule": "ascending_dose_placebo_first"}; tfl.columns.total = {"rule": "none"}; tfl.percent.format = {"decimals": 1, "rule": "one_decimal_always"}; tfl.rounding.rule = {"rule": "half_away_from_zero"}; tfl.ae.summary.rows = {"rule": "standard_rows"}
      arm R built no output: its decisions leave it out. The trace sets tfl.output.include = {"rule": "included"} first and explains each cell against that build (the column 'with tfl.output.include = {"rule": "included"}')
      row | column | key | arm R | with tfl.output.include = {"rule": "included"} | state
      (column header) | Placebo | (N=86) | - | (N=86) | missing; explained by tfl.output.include = {"rule": "included"}
      (column header) | Xanomeline Low Dose | (N=84) | - | (N=84) | missing; explained by tfl.output.include = {"rule": "included"}
      (column header) | Xanomeline High Dose | (N=84) | - | (N=84) | missing; explained by tfl.output.include = {"rule": "included"}
      Any adverse event | Placebo | 65 ( 75.6) | - | 65 ( 75.6) | missing; explained by tfl.output.include = {"rule": "included"}
      Any adverse event | Xanomeline Low Dose | 77 ( 91.7) | - | 77 ( 91.7) | missing; explained by tfl.output.include = {"rule": "included"}
      Any adverse event | Xanomeline High Dose | 76 ( 90.5) | - | 76 ( 90.5) | missing; explained by tfl.output.include = {"rule": "included"}
      Related adverse event | Placebo | 43 ( 50.0) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Related adverse event | Xanomeline Low Dose | 72 ( 85.7) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Related adverse event | Xanomeline High Dose | 70 ( 83.3) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Serious adverse event | Placebo | 0 (  0.0) | - | 0 (  0.0) | missing; explained by tfl.output.include = {"rule": "included"}
      Serious adverse event | Xanomeline Low Dose | 1 (  1.2) | - | 1 (  1.2) | missing; explained by tfl.output.include = {"rule": "included"}
      Serious adverse event | Xanomeline High Dose | 2 (  2.4) | - | 2 (  2.4) | missing; explained by tfl.output.include = {"rule": "included"}
      Serious related adverse event | Placebo | 0 (  0.0) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Serious related adverse event | Xanomeline Low Dose | 1 (  1.2) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Serious related adverse event | Xanomeline High Dose | 1 (  1.2) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Fatal adverse event | Placebo | 2 (  2.3) | - | 2 (  2.3) | missing; explained by tfl.output.include = {"rule": "included"}
      Fatal adverse event | Xanomeline Low Dose | 1 (  1.2) | - | 1 (  1.2) | missing; explained by tfl.output.include = {"rule": "included"}
      Fatal adverse event | Xanomeline High Dose | 0 (  0.0) | - | 0 (  0.0) | missing; explained by tfl.output.include = {"rule": "included"}
      Fatal related adverse event | Placebo | 1 (  1.2) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Fatal related adverse event | Xanomeline Low Dose | 0 (  0.0) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Fatal related adverse event | Xanomeline High Dose | 0 (  0.0) | - | - | missing; with tfl.output.include = {"rule": "included"}, the row is not built: the reference ADaM has no ADAE.RELGR1, which the house standard writes by ae.related.values
      Adverse event leading to dose modification | Placebo | 0 (  0.0) | - | - | missing; explained by tfl.output.include = {"rule": "included"} together with tfl.ae.summary.rows = {"rows": ["ANY", "RELATED", "SERIOUS", "SERIOUS_RELATED", "FATAL", "FATAL_RELATED", "DOSE_MODIFIED", "DISCONTINUATION"], "rule": "stated_rows"}
      Adverse event leading to dose modification | Xanomeline Low Dose | 0 (  0.0) | - | - | missing; explained by tfl.output.include = {"rule": "included"} together with tfl.ae.summary.rows = {"rows": ["ANY", "RELATED", "SERIOUS", "SERIOUS_RELATED", "FATAL", "FATAL_RELATED", "DOSE_MODIFIED", "DISCONTINUATION"], "rule": "stated_rows"}
      Adverse event leading to dose modification | Xanomeline High Dose | 0 (  0.0) | - | - | missing; explained by tfl.output.include = {"rule": "included"} together with tfl.ae.summary.rows = {"rows": ["ANY", "RELATED", "SERIOUS", "SERIOUS_RELATED", "FATAL", "FATAL_RELATED", "DOSE_MODIFIED", "DISCONTINUATION"], "rule": "stated_rows"}
      Adverse event leading to discontinuation of study treatment | Placebo | 0 (  0.0) | - | 0 (  0.0) | missing; explained by tfl.output.include = {"rule": "included"}
      Adverse event leading to discontinuation of study treatment | Xanomeline Low Dose | 0 (  0.0) | - | 0 (  0.0) | missing; explained by tfl.output.include = {"rule": "included"}
      Adverse event leading to discontinuation of study treatment | Xanomeline High Dose | 0 (  0.0) | - | 0 (  0.0) | missing; explained by tfl.output.include = {"rule": "included"}
      reference ADaM: valid: yes
      reference ADaM: produced: 0 of 1 outputs in gold
      reference ADaM: cells correct: 0 of 0 gold cells of the rows that gold and the candidate both have
      reference ADaM: cells correct: 0 of 0 gold cells of the outputs produced
      reference ADaM: cells correct: 0 of 27 gold cells (an output that was not produced counts as wrong)
      reference ADaM: whole output, strict: 0 of 1 outputs in gold (both axes equal and every cell equal)
      reference ADaM: whole output, lenient: 0 of 1 outputs in gold (every gold cell present and equal)
      reference ADaM: parts: no output was produced
      reference ADaM: verdict by output: identical 0, accepted 0, differs 1, of 1 outputs in gold (an output takes the strictest verdict of its parts); Out_AESUM differs: it was not produced
      reference ADaM: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
      the rows are not the key's (the key has 4 rows that arm R with tfl.output.include = {"rule": "included"} lacks): no other value of one table decision makes them equal
      cells of the key that differ or are missing: 27, every one missing: arm R built no output. With tfl.output.include = {"rule": "included"}, 15 have the key's text, 0 differ and are explained by one more table decision, and 0 are unexplained. 12 are in rows that this build does not have: 3 explained by one more table decision, 9 for a variable the reference ADaM lacks, 0 in rows the catalog does not have, 0 in rows the table decisions do not ask for that no one table decision gives; the open cells and those without a row are classed by the crosswalk of rows, not by a build
      variables the house template reads: 9; in the reference ADaM under the same name: ADAE.AEACN, ADAE.AESDTH, ADAE.AESER, ADAE.TRTEMFL, ADAE.USUBJID, ADSL.SAFFL, ADSL.TRT01A, ADSL.USUBJID
      variables the house template reads and the reference ADaM does not have: 1
        ADAE.RELGR1: the house standard writes it by ae.related.values; rows not built: RELATED, SERIOUS_RELATED, FATAL_RELATED
      analyses of the example with no row in the catalog: none
      the crosswalk of rows (example analysis = house row): An07_01_TEAE_Summ_ByTrt = ANY, An07_02_RelTEAE_Summ_ByTrt = RELATED, An07_03_SerTEAE_Summ_ByTrt = SERIOUS, An07_04_RelSerTEAE_Summ_ByTrt = SERIOUS_RELATED, An07_05_TEAELd2Dth_Summ_ByTrt = FATAL, An07_06_RelTEAELd2Dth_Summ_ByTrt = FATAL_RELATED, An07_07_TEAELd2DoseMod_Summ_ByTrt = DOSE_MODIFIED, An07_08_TEAELd2TrtDsc_Summ_ByTrt = DISCONTINUATION
    run R-task-3fbe9c111394, arm R, provenance fresh; a single run
    

### The round records (23:24:44Z to 23:35:12Z)

    $ for U in mod-treatment mod-populations mod-ae-emergence tfl-ae-summary; do
        python -m specfirst.resources hold read3-round-$U -- specfirst round record --unit $U \
          --round 1 --runs RUNS --kits KITS --ledger LEDGER; done
    $ specfirst round check --ledger LEDGER
    $ specfirst round show docs/rounds/*/round-001.json

    == round records (write) start 2026-12-14T23:24:44Z at 81cc211
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    round record: the ledger rounds.ledger.jsonl is started with this round
    round 001 of mod-treatment (module): 5 dev kits, 2 lines
      docs                               R C catalog claude-code runs  15  values 90/90  twin cells 257/257
      docs                               R C notes   claude-code runs  15  values 90/90  twin cells 267/267
      left out: none; cost USD 22.6702
    written: docs/rounds/mod-treatment/round-001.json
    == mod-treatment exit 0 23:27:18
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    round 001 of mod-populations (module): 5 dev kits, 2 lines
      docs                               R C catalog claude-code runs  15  values 69/69  twin cells 257/257
      docs                               R C notes   claude-code runs  15  values 66/69  twin cells 267/267
      left out: none; cost USD 22.6702
    written: docs/rounds/mod-populations/round-001.json
    == mod-populations exit 0 23:29:54
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    round 001 of mod-ae-emergence (module): 5 dev kits, 2 lines
      docs                               R C catalog claude-code runs  15  values 73/75  twin cells 257/257
      docs                               R C notes   claude-code runs  15  values 74/75  twin cells 267/267
      left out: none; cost USD 22.6702
    written: docs/rounds/mod-ae-emergence/round-001.json
    == mod-ae-emergence exit 0 23:32:33
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    round 001 of tfl-ae-summary (table_family): 5 dev kits, 2 lines
      docs                               R C catalog claude-code runs  15  values 105/105  twin cells 257/257
      docs                               R C notes   claude-code runs  15  values 105/105  twin cells 267/267
      left out: none; cost USD 22.6702
    written: docs/rounds/tfl-ae-summary/round-001.json
    == tfl-ae-summary exit 0 23:35:12
    round check: 0 problems
    == check exit 0
    round 001 of mod-ae-emergence (module), dev: one end-to-end row per line
      docs R C catalog claude-code claude-opus-5-5: runs 15
        visible  decisions 73/75  ADaM printed 39862/39862  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
        twin     decisions 73/75  ADaM printed 44599/44599  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
      docs R C notes claude-code claude-opus-5-5: runs 15
        visible  decisions 74/75  ADaM printed 40020/40020  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
        twin     decisions 74/75  ADaM printed 44766/44766  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
      units on the path: mod-ae-emergence 230d80ceb478, mod-populations f2d0afb04259, mod-treatment 66ba06a232a6, tfl-ae-summary 4a79d4512ced
    round 001 of mod-populations (module), dev: one end-to-end row per line
      docs R C catalog claude-code claude-opus-5-5: runs 15
        visible  decisions 69/69  ADaM printed 39862/39862  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
        twin     decisions 69/69  ADaM printed 44599/44599  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
      docs R C notes claude-code claude-opus-5-5: runs 15
        visible  decisions 66/69  ADaM printed 40020/40020  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
        twin     decisions 66/69  ADaM printed 44766/44766  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
      units on the path: mod-ae-emergence 230d80ceb478, mod-populations f2d0afb04259, mod-treatment 66ba06a232a6, tfl-ae-summary 4a79d4512ced
    round 001 of mod-treatment (module), dev: one end-to-end row per line
      docs R C catalog claude-code claude-opus-5-5: runs 15
        visible  decisions 90/90  ADaM printed 39862/39862  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
        twin     decisions 90/90  ADaM printed 44599/44599  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
      docs R C notes claude-code claude-opus-5-5: runs 15
        visible  decisions 90/90  ADaM printed 40020/40020  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
        twin     decisions 90/90  ADaM printed 44766/44766  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
      units on the path: mod-ae-emergence 230d80ceb478, mod-populations f2d0afb04259, mod-treatment 66ba06a232a6, tfl-ae-summary 4a79d4512ced
    round 001 of tfl-ae-summary (table_family), dev: one end-to-end row per line
      docs R C catalog claude-code claude-opus-5-5: runs 15
        visible  decisions 105/105  ADaM printed 39862/39862  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
        twin     decisions 105/105  ADaM printed 44599/44599  results 463/463  cells 257/257  outputs identical 15, accepted 0, differs 0
      docs R C notes claude-code claude-opus-5-5: runs 15
        visible  decisions 105/105  ADaM printed 40020/40020  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
        twin     decisions 105/105  ADaM printed 44766/44766  results 483/483  cells 267/267  outputs identical 15, accepted 0, differs 0
      units on the path: mod-ae-emergence 230d80ceb478, mod-populations f2d0afb04259, mod-treatment 66ba06a232a6, tfl-ae-summary 4a79d4512ced
    == show exit 0
    == round records (write) end 2026-12-14T23:35:48Z
