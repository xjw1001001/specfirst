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
- The round records of the four units, round 1, split dev: see "The round
  records".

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

(Written after the preview; see below.)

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

(Below.)
