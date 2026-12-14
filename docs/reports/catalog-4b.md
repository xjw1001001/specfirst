# catalog-4b: the compile refuses what nobody confirmed, the stamp, two scores (ADR-030)

Work package catalog-4 (track catalog4; issues #35, #36, #34 and #42),
its second part: ADR-030, decisions 1 to 3, and the review lines of its
section "What does not change". ADR-029 and ADR-030 were approved on
2026-12-07 by the owner's standing answer, through the base session. The
part starts from main `a9f80b1` (catalog-4a merged), as the base session
asked on 2026-12-11.

Everything here acts only where a catalog names the record schema of
version 2, which only the draft `catalog@4` does. A build, a kit, a task
or a score on version 3 or earlier keeps its bytes: the refusal finds
nothing to refuse (`unconfirmed.reviewed` is false), no build stamps a
grid, and no score has the new line. No frozen version, no file of
`standard/schemas/` and no kit changed. PLAN.md sections 7.6 and 9.3 are
amended as ADR-030, decision 8 says, in the two texts the owner approved
through the base session on 2026-12-11 before the commit.

Commits: `c6885dc` (the refusal of the compile, `--allow-proposed`,
`compile.json`'s list, the `binds` of a provisional rule), `c26b0ac` (the
refusal of `rebuild`, `edit` and `build`; the stamp; the two scores; the
review lines of a log; the gate catalog-4b; PLAN.md; BACKLOG; lessons 196
and 197), `66677b4` (merges main `8f37da8`: SME-60 to SME-74, documents
only), `1751c1c` (two older test fakes of a study get a machine; lesson
198), `1d0d1e9` (this report and the state, for the first pass of the
review), `708c16c` (the fixes of the review's findings G1 to G7, G8's
docstring and G12's time; lesson 199), `3ac8586` (this report of the
fixes and the review's first pass), `bc79492` (merges main `cf80a27`:
read-1b, read-1c and ops-1 K2, with code; see "The merge of main
`cf80a27`"), `1015407` (merges main `c1ee7b5`, read-3a's amendment), `fc6dc26`
(the gates and the review's signature), `b7b1278` (merges main
`7d59929`, read-3a's second amendment, ahead of the merge into main),
`3a9a0e0` (this report of that merge), `00b274d` (merges main `5d3a10f`:
exam, read-1e and phmpt, with the conflict in scorer.py the base session
approved; see "The merge of main `5d3a10f`"), `a9aa894` (a test of the
combined stage-T path of `scorer.staged`; lesson 200), `cee7276` (merges
main `151a4ac`, documents only), and `fb1ec4d` (this report and the
state). Merged into main as `e28212b` (parents `151a4ac` and `fb1ec4d`),
in slot 4 of the base session's queue.
The lessons of catalog-4b were 174 to 177 until `bc79492`, then 180 to
183, follow main's 182 as 183 to 186 from `b7b1278`, and follow main's 195
as 196 to 199 from the merge of main `5d3a10f`; the review's
passes cite the numbers of their time.

## What the part makes

### The refusal (#35, item 3; ADR-030, decision 1)

For a catalog of record version 2, `compiler.compile_decisions` refuses a
vector that holds a `rejected` record, always, and an unconfirmed
decision (no `review`, or the state `proposed`) unless `allow_proposed`.
Each refusal names the decision, its unit and the role that decides it.
`specfirst compile`, `specfirst build`, `specfirst rebuild` and
`specfirst edit` take `--allow-proposed` (`unconfirmed.refused` screens
the vector of a rebuild and of an edit before anything is built, and the
records of a kit before `specfirst build` runs). With the flag, the
compile lists the unconfirmed decisions and the provisional house rules
whose columns it writes in `compile.json` (`unconfirmed`); `specfirst
build` lists them in the build's manifest (`gold/build.json`).

The vectors those screens read keep their reviews (review, G2). Each
study `rebuild.study` loads carries the reviews of its records: the
pilot's vector (`rebuild.pilot_vector`) and SEP01's (`separate.house_vector`)
give a value the kit's records state the review of that record, a value
taken from the house the review of its default
(`house.review_of_default`: confirmed by `house`, or proposed by the role
of a provisional default), and a value marked `not_included` none; a kit
folder's gold vector keeps its records' reviews (`Case.gold_vector`).
`Study.edited` and `loop.current` keep the review of every decision an
edit does not set and drop the edited one's, so an edited decision is
proposed. `rebuild --decisions FILE` refuses a rejected record of the
file; a record of the file that says confirmed is an edit all the same,
so it is unconfirmed too: refused without the flag, and named in the
stamp (the strict side; review, second pass, G14). `rebuild` screens the loader's vector and the vector of each edit,
`edit` the vector with its edit: on a study of version 4 an edit is an
unconfirmed decision, so `specfirst edit` and `specfirst rebuild --edit`
need `--allow-proposed` there.

A provisional rule of the house names the ADaM columns it governs
(`binds`, open-default@4: `adae.population-flags` binds `adam:ADAE.ITTFL`
and `adam:ADAE.SAFFL`); `checks.provisional_rule_problems` holds each
bind to a column of the house's parent specs. A provisional rule never
stops a compile (ADR-029, point D): no vector holds it, and it is listed.
The draft's change_log names the field (review, G11), and its
STANDARD.md is rendered again (`specfirst house --write --house
open-default@4`: "house standard: 0 problems").

The scorer, the generator (`gen.gold.compile_records`), the layout check
and the checks of the standard pass the flag: a reader's vector is
unconfirmed by definition, and the gold of a generated kit holds the
provisional defaults.

On HAND01 over the draft pair, its 36 gold decisions confirmed by the
study-statistician but for two:

```
$ python demo_4b.py   # a script of the session, through `resources hold catalog4b-demo`
HAND01 on catalog@4 / open-default@4: 36 decisions, two of them proposed
compile without the flag: refused
  pop.safety.rule (mod-populations): unconfirmed, the study-statistician decides it; --allow-proposed compiles it (ADR-030, decision 1)
  tfl.ae.summary.rows (tfl-ae-summary): unconfirmed, the study-statistician decides it; --allow-proposed compiles it (ADR-030, decision 1)
compile with --allow-proposed: unconfirmed =
  kind=decision, id=pop.safety.rule, unit=mod-populations, by=study-statistician
  kind=decision, id=tfl.ae.summary.rows, unit=tfl-ae-summary, by=study-statistician
  kind=rule, id=adae.population-flags, by=study-statistician, point=SME-74, binds=['adam:ADAE.ITTFL', 'adam:ADAE.SAFFL']
a rejected record, with the flag: refused: pop.safety.rule (mod-populations): rejected by the study-statistician; a rejected record is never compiled (ADR-030, decision 1)
```

### The stamp

Every grid that an unconfirmed decision or a provisional rule reaches by
the graph gets the last footnote "Unconfirmed decisions (N): a, b.",
naming them in the compile's order (`unconfirmed.stamp`).

- The scorer's chain (`Machine.stamp`; `rebuild.unconfirmed_reach` and
  `rebuild.stamp_grids`): the reach is ADR-026's static reach
  (`rebuild.static_cells`) from the elements the compile binds to the
  decision (`compiled.binds`), or to the rule (its `binds`); a decision
  whose entry writes the parameters of a table family reaches every cell
  of the outputs of its unit, and of every output when its unit has none.
  A decision whose value writes nothing (`bds.eot.record: none`) reaches
  every column of the build's datasets that another value of its entry
  writes (`rebuild.decision_elements`; review, G4), and a rule that names
  no column reaches every cell (G5): too many cells, never too few.
  A partial rebuild stamps as the full build of the same vector does
  (`rebuild.same` holds the two), and replaces a grid it takes from the
  old build rather than changing it (lesson 196).
- At stage T a build reads gold's delivered ADaM and has no graph, so
  the reach of gold there is that of gold's stage C build, whose ADaM it
  is, with its stamp (`candidate.with_reach`; review, G3).
- `specfirst build` of a kit whose `standard` names a catalog of record
  version 2 (`machine.build.review_stamp`): the reach goes through the
  kit's graph from each record's `binds` (`machine.build.kit_cells`); a
  record without `binds` reaches every cell. Unlike `static_cells`, it
  follows no working column (`through`) and reads no `layout:` element;
  no record of kits/ binds either today (review, G8; the docstring says
  so). The grid and its page are written again with the stamp, before
  the manifest hashes them.
- No comparison reads the stamp: `separation.printed` (the separation
  classes, the rebuild's cell changes and the parts of a grid that
  differ), the grid's check against its layout (`grid.compare_reference`),
  the CSR comparison (`csr.compare` reads no footnote), the build score
  (`score.build.table_of` reads the axes and the cells) and the parts of
  a grid the edit page says differ (`page._parts`; review, G7).

The same vector built in the scorer's chain, and the vector with every
decision confirmed (the provisional rule is listed and reaches no cell:
the safety analysis set of open-default@4 reads ADSL.SAFFL,
ars/common.yaml, and no analysis of HAND01 reads ADAE.SAFFL or
ADAE.ITTFL):

```
(continued)
build, two proposed: ok=True; unconfirmed: pop.safety.rule, tfl.ae.summary.rows, adae.population-flags
  Out_AESUM: 28 cells; last footnote: 'Unconfirmed decisions (2): pop.safety.rule, tfl.ae.summary.rows.'
  reach of decision pop.safety.rule (mod-populations): 28 cells
  reach of decision tfl.ae.summary.rows (tfl-ae-summary): 28 cells
  reach of rule adae.population-flags: 0 cells
build, all confirmed: ok=True; unconfirmed: adae.population-flags
  Out_AESUM: 28 cells; last footnote: None
  reach of rule adae.population-flags: 0 cells
```

### Two scores (#35, item 4; ADR-030, decision 2)

Over a catalog of record version 2 the scorer builds gold from its
records with their reviews (`Case.gold_vector` keeps `review`; review,
G1; a gold of version 3 has none, so its vector keeps its bytes), passes
the cells gold's unconfirmed decisions and provisional rules reach
(`candidate.unconfirmed_cells`) to the build score, and
`BuildScore.two_scores` counts the cells correct of all gold cells, of
the cells only confirmed decisions reach and of the others, with the
names of what reaches them; a cell that an unconfirmed custom record
(`custom:<slug>`) reaches is counted apart. Pending cells (ADR-014) are
in no group. The compile refuses a custom record, so today no compile
lists one and the custom group is filled only by a test's map of cells
(review, G9): it waits for a path that builds a custom record and scores
it. The reading score keeps its report by class and by unit; the new
groups are one line a dataset, after the build score's lines. ADR-030,
decision 2, has the build score report both groups "by class and by
unit as now"; the build score reports no
class or unit, and PLAN.md 9.3 as approved says "of all gold cells and of
each group", so this part reads the words as one line a dataset; the
other reading, each group split by the class and the unit of the
decisions behind it, is not done (review, G11).

The confirmed build scored against the gold with two proposed decisions;
then `specfirst score hand`'s chain on the draft pair, whose gold records
carry no review, so every decision counts as proposed:

```
(continued)
build score of the confirmed build against gold with two proposed decisions:
  visible: cells 28 of 28; confirmed only 0 of 0; unconfirmed 28 of 28: pop.safety.rule, tfl.ae.summary.rows
specfirst score hand on the draft pair, the gold vector as the candidate (no review):
    visible: cells 28 of 28; confirmed only 0 of 0; unconfirmed 28 of 28: trt.actual.source, trt.start.source, ... (19 names)
    twin: cells 28 of 28; confirmed only 0 of 0; unconfirmed 28 of 28: trt.actual.source, trt.start.source, ... (19 names)
```

### One list in a gate (#35, item 5; ADR-030, decision 3)

The gate catalog-4b is the gate catalog-4a with the check "review list"
(`reviewlist.check`, catalog-4a): every point the data name is a heading
of docs/state/sme-review.md that names the same decision; the check reads
the file and never writes it.

On the merge `66677b4`, with main's docs/state/sme-review.md (SME-60 to
SME-74); the gate catalog-4b runs the same check on its clean clone:

```
$ python -c "reviewlist.check(repo_root(), print)"
review list: items from the data 5 (provisional defaults 4, provisional rules 1, records nobody confirmed 0); with a point of docs/state/sme-review.md: 5
review list: 0 problems
```

### Review lines in a log (ADR-030, "What does not change")

`loop.log_problems` reads a line of the kind `review` as a branch of its
own: the fields of the agreed line and nothing else (no value, no diff),
`from` the state the earlier lines leave (a record's own review at the
start), `to` another state, `by` a role of the catalog, `time` an ISO
time in UTC, `point` a point of the review list. With `name` and `start`
it reads a kit's `gold/decisions/reviews.log.jsonl`, whose first line
follows the SHA-256 of the records file (`loop.REVIEW_LOG`). A review
line stands only in that file and that file holds only review lines
(review, G6): the rest of the loop reads every line that is not
`catalog` as `custom`. `time` is held to the form `_now` writes and to a
date and time of the calendar (G12). The edit loop passes the catalog's
roles to both of its checks. No kit has the file yet: the part that
writes the pilot's review lines is catalog-4d, with the check of the kit
that reads them (BACKLOG `i35.kit-review-lines`).

### PLAN.md

Section 7.6 gets item 5 (a review line; the refusal; the stamp), section
9.3 a bullet on the two scores, in the words sent to the base session.
Sections 8 and 9.1 are catalog-4c's.

## The acceptance points

| ADR-030 | Acceptance point | Where |
| --- | --- | --- |
| 1 | `compile_decisions`, `specfirst compile`, `build`, `rebuild` (and `edit`) refuse a rejected record and an unconfirmed decision; the refusal names the decision and its role | here: test_unconfirmed.py, test_kit_review.py; `rebuild` and `edit` through the real loaders of the pilot and SEP01, each edit and `--decisions FILE` (test_review_loaders.py) |
| 1 | `--allow-proposed` compiles; `compile.json` and the build's manifest list the unconfirmed decisions and the provisional rules reached | here: test_unconfirmed.py, test_kit_review.py |
| 1 | The stamp on every grid one of them reaches by the graph | here, for the scorer's chain, a rebuild and `specfirst build`; the generator's gold at catalog-4d (BACKLOG `i35.generator-stamp`) |
| 1 | The scorer and the generator pass the flag | here (`c6885dc`) |
| 1 | Comparisons leave the stamp out; the score line carries the list | here: test_grid.py, test_unconfirmed.py (the edit page too), test_efficacy.py, test_two_scores.py; `gen.layoutcheck.compare` with the generator's stamp at catalog-4d |
| 2 | Two scores, one line, custom records apart, the reach static | here: test_two_scores.py, with gold built through `scorer.run` with its reviews, the reach at stage T, a rule's reach and a value that writes nothing; the custom group has no producer yet (G9) |
| 3 | `specfirst status --review` (catalog-4a) and the gate check "review list" | here: the gate catalog-4b |
| What does not change | The review line in std-3's log check, with planted defects; only in a kit's reviews.log.jsonl | here: test_review_log.py; the kit's check of the file at catalog-4d (`i35.kit-review-lines`) |
| 8 | PLAN.md 7.6 and 9.3 | here; 8 and 9.1 in catalog-4c |

## Planted defects (R5)

Each defect is planted alone in a copy of the source the script writes back at
once, and the test that must catch it runs; then every test runs again on the
clean source. The script is a scratch file of the session (26 plants), run as:

```
$ . scripts/env.sh && nice -n 19 python plant_4b.py
== start 13:07:22
...
== plants exit 0
== end 13:17:02
```

| Plant | What it breaks | File | Test | Planted | Clean |
| --- | --- | --- | --- | --- | --- |
| refusal | the compile lets an unconfirmed vector through | compile/compiler.py | test_the_compile_refuses_what_nobody_confirmed | 1 failed in 5.93s; caught | 1 passed in 4.15s |
| rejected | a rejected record is not refused | compile/unconfirmed.py | test_a_rejected_record_stops_the_compile_even_with_the_flag | 1 failed in 5.84s; caught | 1 passed in 4.64s |
| rule-listed | no provisional rule is listed | compile/unconfirmed.py | test_a_confirmed_vector_compiles_and_lists_the_provisional_rule_it_reaches | 1 failed in 5.76s; caught | 1 passed in 5.72s |
| rule-binds | a rule's bind to no column of the parent specs passes | compile/checks.py | test_each_provisional_rule_binds_columns_of_the_parent_specs | 1 failed in 4.64s; caught | 1 passed in 4.58s |
| cli-flag | `specfirst compile` always passes the flag | cli.py | test_specfirst_compile_refuses_and_the_flag_lists | 1 failed in 95.66s (0:01:35); caught | 1 passed in 99.91s (0:01:39) |
| rebuild-screen | `rebuild` skips its screen | edit/rebuild.py | test_rebuild_and_edit_refuse_a_vector_nobody_confirmed | 1 failed in 7.66s; caught | 1 passed in 6.65s |
| edit-screen | `edit` skips its screen | edit/loop.py | test_rebuild_and_edit_refuse_a_vector_nobody_confirmed | 1 failed in 7.48s; caught | 1 passed in 6.75s |
| build-screen | `specfirst build` skips its screen | machine/build.py | test_specfirst_build_refuses_a_kit_nobody_confirmed | 1 failed in 5.97s; caught | 1 passed in 5.53s |
| scorer-stamp | the scorer's build never stamps | score/candidate.py | test_a_grid_an_unconfirmed_decision_reaches_carries_the_stamp | 1 failed in 10.59s; caught | 1 passed in 10.51s |
| stamp-grids | the stamp is never written | edit/rebuild.py | test_a_grid_an_unconfirmed_decision_reaches_carries_the_stamp | 1 failed in 10.44s; caught | 1 passed in 10.00s |
| rebuild-stamp | a partial rebuild never stamps | edit/rebuild.py | test_a_rebuild_stamps_as_the_full_build_and_leaves_the_old_grids_alone | 2 failed in 12.72s; caught | 2 passed in 12.23s |
| stamp-in-place | the stamp changes a grid the old build shares | edit/rebuild.py | test_a_rebuild_stamps_as_the_full_build_and_leaves_the_old_grids_alone | 2 failed in 12.32s; caught | 2 passed in 12.40s |
| params-reach | a parameter writer reaches no output | edit/rebuild.py | test_a_grid_an_unconfirmed_decision_reaches_carries_the_stamp | 1 failed in 10.32s; caught | 1 passed in 14.04s |
| kit-stamp | `specfirst build` stamps no grid | machine/build.py | test_the_stamp_goes_on_the_grid_a_proposed_record_reaches | 1 failed in 6.37s; caught | 1 passed in 6.13s |
| kit-no-binds | a record without binds reaches nothing | machine/build.py | test_a_record_without_binds_reaches_every_grid | 1 failed in 6.17s; caught | 1 passed in 6.17s |
| kit-output | a named output does not reach its cells | machine/build.py | test_the_reach_in_a_kit_goes_from_a_column_to_the_cells_of_what_reads_it | 1 failed in 4.87s; caught | 1 passed in 5.47s |
| printed-stamp | the separation classes read the stamp | machine/separation.py | test_a_comparison_of_two_builds_leaves_the_stamp_out | 1 failed in 2.49s; caught | 1 passed in 2.46s |
| grid-stamp | the layout check reads the stamp | machine/grid.py | test_the_stamp_of_unconfirmed_decisions_is_left_out_of_the_comparison | 1 failed in 3.98s; caught | 1 passed in 4.21s |
| two-scores | the groups are swapped | score/build.py | test_a_wrong_cell_counts_in_its_group | 1 failed in 4.05s; caught | 1 passed in 3.95s |
| custom-apart | custom records are not counted apart | score/build.py | test_a_wrong_cell_counts_in_its_group | 1 failed in 3.92s; caught | 1 passed in 3.79s |
| scorer-reach | the scorer passes no reach | score/scorer.py | test_the_score_report_carries_the_line_of_the_two_scores | 1 failed in 10.22s; caught | 1 passed in 12.55s |
| review-from | `from` is not held to the state | edit/loop.py | tests/unit/test_review_log.py | 1 failed, 16 passed in 5.68s; caught | 17 passed in 5.62s |
| review-roles | `by` is not held to the roles | edit/loop.py | tests/unit/test_review_log.py | 2 failed, 15 passed in 5.75s; caught | 17 passed in 5.46s |
| review-time | `time` is not held to UTC | edit/loop.py | tests/unit/test_review_log.py | 1 failed, 16 passed in 5.80s; caught | 17 passed in 5.45s |
| review-branch | review lines are read as edit lines | edit/loop.py | tests/unit/test_review_log.py | 13 failed, 4 passed in 6.18s; caught | 17 passed in 5.51s |
| review-gate | the gate has no check "review list" | gates.py | test_catalog4b_gate_adds_the_review_list | 1 failed in 3.51s; caught | 1 passed in 3.29s |

## What it does not do

- The generator's gold is not stamped yet: `gen.gold.show` builds the
  grids of a generated kit outside the scorer's chain, and the generator
  moves to version 4 in catalog-4d (ADR-030, decision 7; point B chose
  the stamp in a kit's gold). No kit names a draft version before then
  (ADR-020). BACKLOG `i35.generator-stamp` waits for catalog-4d; with it,
  `gen.layoutcheck.compare` (a generated kit's grid against its rebuilt
  one, which reads footnotes) leaves the stamp out (review, G7).
- No kit, task, run or edited study is on version 4, so no gate output
  carries the stamp or the new score line; they show on HAND01 over the
  draft pair, on the toy event of the grid tests and in the unit tests.
  When the pilot's records take the state `proposed` (catalog-4d),
  `specfirst build cdiscpilot01` refuses them unless the flag is given:
  the gates that build the pilot, and the two builds of the check P1
  (`build.determinism`, which runs `specfirst build` in a new process),
  then need `--allow-proposed`, which catalog-4d decides with the base
  session. So do `specfirst edit` and `specfirst rebuild --edit` on such
  a study, since an edited decision is proposed.
- `reproduce.build` (real-6) compiles a kit's records through `Machine`,
  which passes the flag, after `reproduce.vector` drops each record's
  `review`: a reproduction kit on version 4 would build a rejected record.
  No kit is on version 4; catalog-4d screens those records (review, G10).
- The review lines of a kit (BACKLOG `i35.kit-review-lines`, catalog-4d):
  the pilot has two records files (safety.jsonl, efficacy.jsonl) beside
  one log, and no caller computes the `start` of the log yet; a line's
  `point` is held to the form SME-n, not to a heading of
  docs/state/sme-review.md; no check of a kit reads the log, and `kit
  lock` does not know the file (review, G12).
- The round record's `review` counts (ADR-039, `score.rounds`) stay empty:
  they count a reading's decisions on kits of version 4.
- The readers of `record_schema` named in catalog-4a's report still take
  version 2 as version 0: catalog-4d's, with the slice.

## The tests

The test files the part touches, on `66677b4` (a script of the session
under WSL; ruff and the ASCII check with `nice`, pytest through `python -m
specfirst.resources hold catalog4b-tests`, which waited for a slot):

```
$ ruff check .
All checks passed!
$ make ascii
ASCII check: 1722 files checked, 0 with non-ASCII bytes
$ pytest tests/unit/test_unconfirmed.py tests/unit/test_two_scores.py
    tests/unit/test_kit_review.py tests/unit/test_review_log.py
    tests/unit/test_grid.py tests/unit/test_separation.py
    tests/unit/test_score_build.py tests/unit/test_score_hand.py
    tests/unit/test_score_kit.py tests/unit/test_score_reading.py
    tests/unit/test_rebuild.py tests/unit/test_edit.py tests/unit/test_build.py
    tests/unit/test_efficacy.py tests/unit/test_gates.py
    tests/unit/test_reviewlist.py tests/unit/test_catalog4.py
    tests/unit/test_compile.py tests/unit/test_versions.py
    tests/defects/test_versions_checkers.py -q
E           AttributeError: 'types.SimpleNamespace' object has no attribute 'machine'
src/specfirst/edit/rebuild.py:1395: AttributeError
FAILED tests/unit/test_rebuild.py::test_the_command_fails_without_a_traceback
FAILED tests/unit/test_edit.py::test_a_sample_of_random_edits_that_holds_little_fails
2 failed, 565 passed in 1787.45s (0:29:47)
```

The screen of `rebuild.main` reads the catalog of the study's machine
first; two older tests fake a study without one. `1751c1c` gives each fake
a machine whose catalog is of record version 1, as a study on version 3
has (lesson 198):

```
$ ruff check tests/unit/test_rebuild.py tests/unit/test_edit.py
All checks passed!
$ pytest tests/unit/test_rebuild.py::test_the_command_fails_without_a_traceback
    tests/unit/test_edit.py::test_a_sample_of_random_edits_that_holds_little_fails -q
..                                                                       [100%]
2 passed in 5.97s
```

The whole unit suite runs in the gate catalog-4b on a clean clone of
`1751c1c` (below).

The merge `66677b4` of main `8f37da8` changed documents only (docs/state/
sme-review.md, docs/state/base.md, docs/reports/sme-review.review.md), so
the base session's checks for such a merge ran on it, with the check
"review list" against the merged docs/state/sme-review.md:

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1722 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 175 rows, numbered 1 to 175, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py
    tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
148 passed in 365.51s (0:06:05)
$ python -c "reviewlist.check(repo_root(), print)"
review list: items from the data 5 (provisional defaults 4, provisional rules 1, records nobody confirmed 0); with a point of docs/state/sme-review.md: 5
review list: 0 problems
```

## The review's first pass and its fixes

The fresh reviewer did not sign the first pass (docs/reports/
catalog-4b.review.md, findings G1 to G12). `708c16c` fixes what it asked:

| Finding | What was wrong | What changed |
| --- | --- | --- |
| G1 (must) | the scorer built gold from `id`, `unit` and `value`, so every gold decision counted as proposed | `Case.gold_vector` keeps `review`; a test through `scorer.run` with gold's reviews |
| G2 (must) | every loader of `rebuild` and `edit` dropped the reviews, `Study.edited` dropped all of them, `--decisions FILE` built a rejected record, and the test faked the loader | the loaders keep the reviews (the kit record's, or the house's for a default), `Study.edited` and `loop.current` drop only the edited one's, `read_changes` refuses a rejected record, each edit is screened; tests through the real loaders of the pilot and SEP01 |
| G3 | at stage T the reach followed no edge, so an unconfirmed value that made gold's ADaM reached no cell | gold at stage T takes the reach and the stamp of its stage C build (`candidate.with_reach`) |
| G4 | a value that writes nothing (`bds.eot.record: none`) reached no cell | it reaches what another value of its entry writes (`rebuild.decision_elements`) |
| G5 | a rule's reach, "pending in none" and G1/G2 had no test that could fail | a rule that reaches cells (and one that names no column); a pending cell in the groups' test; G1 and G2 above |
| G6 | a review line was accepted in an edit log, which the loop reads as custom | review lines only in reviews.log.jsonl, and only they there |
| G7 | the edit page compared the stamp | `page._parts` compares `without_stamp` of both |
| G8 (note) | `kit_cells` is not quite `static_cells` | the docstring and "The stamp" say what it does not follow |
| G9 (note) | the custom group has no producer | "Two scores" says so |
| G10 (note) | `reproduce.build` builds a kit's records unscreened | "What it does not do", for catalog-4d |
| G11 (note) | the report's commits, the reading of "by class and by unit", `binds` in the change_log | the commits, "Two scores", the change_log of open-default@4 |
| G12 (note) | the review lines for catalog-4d; `time` held to the form only | `time` held to the calendar (`loop._utc`); the rest in BACKLOG `i35.kit-review-lines` |

The plants of the fixes (a second scratch script of the session, the same
mechanism as the first; 23 plants):

```
$ . scripts/env.sh && nice -n 19 python plant_4b_fix.py
== start 22:56:33
...
== plants exit 0
== end 23:01:48
```

| Plant | What it breaks | File | Test | Planted | Clean |
| --- | --- | --- | --- | --- | --- |
| g1-gold-review | a case's gold vector drops `review` | score/scorer.py | test_the_gold_vector_of_a_case_keeps_its_reviews | 1 failed in 4.05s; caught | 1 passed in 3.47s |
| g1-scorer-line | the same, seen through `scorer.run` | score/scorer.py | test_the_scorer_builds_gold_with_its_reviews | 1 failed in 6.05s; caught | 1 passed in 12.29s |
| g3-stage-t | gold at stage T keeps the T build's empty reach | score/scorer.py | test_at_stage_t_gold_takes_the_reach_of_the_build_its_adam_came_from | 1 failed in 8.67s; caught | 1 passed in 7.45s |
| g3-shared-grids | `with_reach` stamps the cached T build's grids in place | score/candidate.py | test_at_stage_t_gold_takes_the_reach_of_the_build_its_adam_came_from | 1 failed in 9.19s; caught | 1 passed in 7.75s |
| g4-writes-nothing | a value that writes nothing reaches nothing | edit/rebuild.py | test_a_value_that_writes_nothing_reaches_what_another_value_writes | 1 failed in 5.51s; caught | 1 passed in 4.50s |
| g5-rule-binds | a rule reaches every cell whatever it binds | edit/rebuild.py | test_a_rule_reaches_the_cells_of_what_reads_its_columns | 1 failed in 8.78s; caught | 1 passed in 8.34s |
| g5-rule-none | a rule that names no column reaches nothing | edit/rebuild.py | test_a_rule_reaches_the_cells_of_what_reads_its_columns | 1 failed in 9.32s; caught | 1 passed in 9.05s |
| g5-pending | pending cells are counted in the groups | score/build.py | test_a_wrong_cell_counts_in_its_group | 1 failed in 4.07s; caught | 1 passed in 3.23s |
| g2-edited-keeps | `Study.edited` drops every review | edit/rebuild.py | test_an_edit_keeps_the_reviews_of_what_it_does_not_set | 1 failed in 4.16s; caught | 1 passed in 3.23s |
| g2-edited-drops | `Study.edited` keeps the edited decision's review | edit/rebuild.py | test_an_edit_keeps_the_reviews_of_what_it_does_not_set | 1 failed in 4.14s; caught | 1 passed in 3.48s |
| g2-current | `loop.current` keeps the review of an edited decision | edit/loop.py | test_an_edit_keeps_the_reviews_of_what_it_does_not_set | 1 failed in 4.18s; caught | 1 passed in 3.68s |
| g2-pilot-kit | the pilot's vector drops the kit record's review | edit/rebuild.py | test_the_pilots_vector_keeps_the_kit_records_review_and_the_houses | 1 failed in 5.16s; caught | 1 passed in 6.98s |
| g2-pilot-house | the pilot's vector drops the house's review of a default | edit/rebuild.py | test_the_pilots_vector_keeps_the_kit_records_review_and_the_houses | 1 failed in 5.13s; caught | 1 passed in 6.39s |
| g2-house-vector | SEP01's vector drops the house's reviews | gen/separate.py | test_the_vector_of_sep01_carries_the_reviews_of_the_house | 1 failed in 6.01s; caught | 1 passed in 7.24s |
| g2-stated | a stated value takes the house's review | gen/separate.py | test_a_stated_value_has_no_review_even_where_it_is_the_houses | 1 failed in 6.65s; caught | 1 passed in 6.36s |
| g2-default-review | a catalog without reviews gets a default review | compile/house.py | test_a_review_of_a_default_is_the_houses | 1 failed in 4.73s; caught | 1 passed in 6.66s |
| g2-read-changes | `--decisions FILE` builds a rejected record | edit/rebuild.py | test_a_rejected_record_of_a_decisions_file_is_refused | 1 failed in 3.85s; caught | 1 passed in 4.06s |
| g2-rebuild-edits | `rebuild` screens no vector | edit/rebuild.py | test_rebuild_and_edit_screen_the_loaders_vector_and_each_edit | 1 failed in 6.33s; caught | 1 passed in 7.30s |
| g2-loop-edit | `edit` does not screen its edit | edit/loop.py | test_rebuild_and_edit_screen_the_loaders_vector_and_each_edit | 1 failed in 6.42s; caught | 1 passed in 7.61s |
| g6-review-in-log | a review line passes in an edit log | edit/loop.py | test_a_review_line_stands_only_in_the_review_log | 1 failed in 4.83s; caught | 1 passed in 5.32s |
| g6-other-in-review-log | a catalog line passes in reviews.log.jsonl | edit/loop.py | tests/unit/test_review_log.py | 1 failed, 19 passed in 5.72s; caught | 20 passed in 6.39s |
| g12-time | `time` is held to the form only | edit/loop.py | tests/unit/test_review_log.py | 1 failed, 19 passed in 5.79s; caught | 20 passed in 6.35s |
| g7-page | the edit page compares the stamp | edit/page.py | test_the_edit_page_leaves_the_stamp_out_of_the_footnotes_it_compares | 1 failed in 3.29s; caught | 1 passed in 3.26s |

The tests of the fixes, on the working tree that became `708c16c` (ruff with
`nice`; the older test files through `python -m specfirst.resources hold
catalog4b-fix-tests`):

The first run of the four test files of the fixes failed three tests,
each a fault of the new tests or of an older fake, and all three were
fixed before the commit: a fake study of test_unconfirmed.py had no
`edited` (it is now a `rebuild.Study`); the test of SEP01's vector keyed
the provisional defaults by decision, while pop.safety.rule has several
cases (it keys them by value now); the test of stage T took
`ae.related.values`, which reads its column itself and so has a reach at
stage T too (it takes `trt.start.source`). Then the two new test files
on the final tree, and the 25 older test files that reach the changed
functions (lesson 198):

```
$ ruff check .
All checks passed!
$ pytest tests/unit/test_review_loaders.py tests/unit/test_two_scores.py -q
20 passed in 34.73s
$ pytest tests/unit/test_catalog4.py tests/unit/test_edit.py tests/unit/test_gates.py
    tests/unit/test_pending.py tests/unit/test_rebuild.py tests/unit/test_reproduce.py
    tests/unit/test_safety_records.py tests/unit/test_schemas.py
    tests/unit/test_score_hand.py tests/unit/test_score_kit.py
    tests/unit/test_sdtm_gaps.py tests/unit/test_separation.py
    tests/unit/test_harness_pilot.py tests/unit/test_kit_review.py
    tests/unit/test_records_v1_slice.py tests/unit/test_repeats.py
    tests/unit/test_rounds.py tests/unit/test_score_build.py
    tests/unit/test_score_pilot_pins.py tests/unit/test_score_reading.py
    tests/unit/test_soc_pt_pairs.py tests/unit/test_release.py
    tests/unit/test_progress.py tests/defects/test_catalog2_checkers.py
    tests/defects/test_std1_checkers.py -q
799 passed in 3599.08s (0:59:59)
```

Each test of the fixes also passed on the clean source after its plant
(the column "Clean" above). The whole unit suite runs in the gate
catalog-4b on a clean clone of the merge (below).

The second pass of the review signed on the condition that the eight
gates pass (below), with three notes:

- G13: no test scores at stage T through `scorer.run` with reviewed gold;
  the test holds `staged`. If the cell IDs of gold's grids at stages C
  and T ever differed, every cell at T would count as confirmed only. An
  assertion that they are equal comes with catalog-4d, when kits of
  version 4 are scored (docs/state/std.md).
- G14: said under "The refusal" above.
- G15: `score.parts.BUILD_STAMP` is read by no code since the merge; it
  stays as main has it, as the base session asked, and goes or is used
  with BACKLOG `i35.one-stamp-rule`.

## The merge of main `cf80a27`

Main moved by read-1b and read-1c (track score: the plan as a score, the
parts of an output, `kit cut`; ADR-033) and ops-1 K2, with code. The merge
`bc79492` conflicted in three source files, CLAUDE.md and the lessons; the
base session approved the resolution before it was made (2026-12-11), on
these terms:

- `rebuild.pilot_vector` imports the house module (the reviews of the
  defaults) beside main's `score.pilot` (whose `features(root)` replaced
  `PILOT_FEATURES`).
- `score/build.py`: the module text keeps both paragraphs (the two scores,
  the plan); `OutputScore` keeps `counted` beside main's `relabelled_rows`,
  `parts`, `verdict` and `differing`; `BuildScore` keeps `unconfirmed`
  beside main's `planning`; `score(...)` takes main's `planning` and
  `accept`, then `unconfirmed`, keyword-only with the default None. Every
  caller was read on the merge: `score.pilot` and `score.rounds` pass
  neither, the scorer passes main's two by place and `unconfirmed` by
  keyword, its `_alone` none; the tests pass `pending=` and `planning=` by
  keyword; one test of catalog-4b passed the reach by place and now names
  it (test_two_scores.py).
- `score/scorer.py`: both import lists; the call as above.
- The stamp: main's `score.parts.without_stamp` keeps its rule (the stamp
  only as the last footnote, which test_score_parts.py holds) and tests
  that footnote with `compile.unconfirmed.is_stamp`, the same prefix as its
  `BUILD_STAMP`, which stays. `unconfirmed.without_stamp` leaves the stamp
  out wherever it stands. One rule for both waits for BACKLOG
  `i35.one-stamp-rule` (catalog-4d), with a test of a stamp that is not
  last.
- CLAUDE.md is main's text with catalog-4b's two additions (the gate
  catalog-4b; the refusal, the stamp and the two scores); the lessons of
  catalog-4b follow main's 179 as 180 to 183 (183 to 186 since `b7b1278`, 196 to 199
  since the merge of `5d3a10f`).

On the merge, resolved in the tree before its commit (a script of the
session; lint, ASCII and lessons with `nice`, pytest through `python -m
specfirst.resources hold catalog4b-merge-tests`):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1752 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 183 rows, numbered 1 to 183, and none of the new ones is on origin/main
$ specfirst status
136 records: 29 open, 19 accepted, 69 done, 19 waits
$ pytest tests/unit/test_review_loaders.py tests/unit/test_two_scores.py
    tests/unit/test_review_log.py tests/unit/test_unconfirmed.py
    tests/unit/test_score_parts.py tests/unit/test_score_hand.py
    tests/unit/test_pending.py tests/unit/test_score_build.py
    tests/unit/test_rebuild.py tests/unit/test_edit.py tests/unit/test_rounds.py
    tests/unit/test_score_pilot_pins.py tests/unit/test_kit_review.py
    tests/unit/test_catalog4.py tests/defects/test_versions_checkers.py -q
E           specfirst.kit.KitError: no kit 'cdiscpilot01': <tmp_path>/kits/cdiscpilot01/kit.yaml does not exist
FAILED tests/unit/test_review_loaders.py::test_the_pilots_vector_keeps_the_kit_records_review_and_the_houses
1 failed, 327 passed in 2069.11s (0:34:29)
```

Main's `pilot_vector` reads the features of the design from the root's
kits/cdiscpilot01/kit.yaml (issue #38), and the new test gave its root
only the records file. It now copies the manifest too; the test and its
two plants again:

```
$ ruff check .
All checks passed!
$ pytest tests/unit/test_review_loaders.py -q
8 passed in 14.26s
$ python plant_4b_fix.py g2-pilot-kit g2-pilot-house
g2-pilot-kit: ...: 1 failed in 7.48s; caught
g2-pilot-house: ...: 1 failed in 7.16s; caught
g2-pilot-kit: clean: 1 passed in 7.67s
g2-pilot-house: clean: 1 passed in 7.23s
```

Main moved once more while this ran, to `c1ee7b5` (read-3a's amendment,
code in src/specfirst/harness and gates.py); its merge `1015407` had no
conflict and keeps the lessons as they are (main still ends at 179). The
full suite of both merges runs in the gate catalog-4b on a clean clone of
`1015407`.

## The merge of main `7d59929`

While catalog-4b waits for its slot in the base session's queue of
merges into main, main moved by read-3a's second amendment (code in
src/specfirst/harness and gates.py). The base session asked for this
merge ahead of the slot. It conflicted in docs/lessons.md only;
catalog-4b's lessons follow main's 182 as 183 to 186. On `b7b1278` (a
script of the session; lint, ASCII and lessons with `nice`, `make test`
through `python -m specfirst.resources hold catalog4b-make-test`):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1765 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 186 rows, numbered 1 to 186, and none of the new ones is on origin/main
$ make test
2856 passed, 96 deselected in 6528.53s (1:48:48)
```

The base session asked for `make test` and `make lint` on this merge, and
nothing in src/ or tests/ conflicted; no gate was run again here. When
the slot comes, main will hold more (exam, read-1e, phmpt); the gates to
run again are chosen then by the base session's rule (a conflict in src/
or tests/, or new code of main in a file a gate reads), and named to it
before main is pushed.

## The merge of main `5d3a10f`

In slot 4 of the base session's queue of merges into main, main held
exam-1 and exam-2 (src/specfirst/exam/, gen/splits.py, kit.py,
harness/provenance.py, harness/repeats.py, score/rounds.py, scorer.py),
read-1e (score/rounds.py, scorer.py, roundcheck.py, the layers) and
phmpt-1 (its kit, reproduce.py, xpt.py, sources.py, fetch.py) beyond
`7d59929`. exam added pyrage to env/requirements.lock, so `make install`
ran once in the worktree first (`R packages: 99 wanted, 0 to install`;
`doctor: ok`; pyrage imports).

The merge `00b274d` conflicted in docs/lessons.md, CLAUDE.md and
src/specfirst/score/scorer.py; cli.py, gates.py, PLAN.md and BACKLOG
merged by themselves. The conflict in src/ went to the base session
before it was resolved, and it approved the resolution as described:

- scorer.py, the imports: both sides (read-1e's `layers`, catalog-4b's
  `unconfirmed_cells` and `with_reach`).
- scorer.py, `staged` at stage T. Both sides filled the same gap, a
  build on given ADaM has no graph: read-1e copies the stage-C gold's
  `derives_from` edges and working columns into the cached build (the
  layers and the path read them, ADR-046); catalog-4b gives gold the
  stage-C reach and stamp on a copy (`with_reach`, ADR-030, decision 2).
  read-1e's lines stay first, then
  `gold = with_reach(given, gold) if given.reviewed else given`; the
  copy is made by `dataclasses.replace`, so it keeps the edges. On
  catalog@3 (`reviewed` false) stage T is main's code byte for byte.
- CLAUDE.md: main's text with catalog-4b's two additions.
- docs/lessons.md: catalog-4b's lessons follow main's 195 as 196 to 199,
  and this report cites the new numbers.

Every caller of `build.score` keeps its arguments, with `unconfirmed`
keyword-only and None by default: score/pilot.py, score/rounds.py,
scorer.py (twice), read-1e's score/layergate.py, and the tests that pass
`pending=` and `planning=`.

As the base session asked, `a9aa894` adds a test of the one path neither
side's tests reached, `test_at_stage_t_gold_keeps_the_edges_and_the_reach_of_its_stage_c_build`
(tests/unit/test_two_scores.py): HAND01 on the draft pair, gold reviewed
with `trt.start.source` proposed; at stage T the build `staged` returns
holds the stage-C gold's edges and working columns and its reach, and
every grid carries the stamp. Each line planted away alone fails it (a
script of the session plants, runs and puts the file back):

```
merge-edges: planted in src/specfirst/score/scorer.py; test_at_stage_t_gold_keeps_the_edges_and_the_reach_of_its_stage_c_build: 1 failed in 13.02s; caught
merge-reach: planted in src/specfirst/score/scorer.py; test_at_stage_t_gold_keeps_the_edges_and_the_reach_of_its_stage_c_build: 1 failed in 8.41s; caught
clean: test_at_stage_t_gold_keeps_the_edges_and_the_reach_of_its_stage_c_build: 1 passed in 8.66s
```

(`merge-edges` puts `pass` for read-1e's line, `merge-reach` puts
`gold = given` for catalog-4b's.) Before the commit, the resolution in
the tree passed `ruff check src/specfirst/score/scorer.py` and
`pytest tests/unit/test_two_scores.py tests/unit/test_review_loaders.py
tests/unit/test_unconfirmed.py tests/unit/test_layers.py
tests/unit/test_score_hand.py`: 132 passed; the one failure of that run
was the new test's own first assertion of the data's name (HAND01's
data is `hand01/visible`), corrected before the plants.

Main then moved by documents only to `151a4ac` (phmpt's state and the
CHANGELOG's gates passed); its merge `cee7276` had no conflict. The
checks below are on `cee7276`, whose code is that of `a9aa894` (a
script of the session; the light checks with `nice`, the tests that
build through `python -m specfirst.resources hold`):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1822 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 199 rows, numbered 1 to 199, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
148 passed in 343.74s (0:05:43)
$ python -c "... specfirst.compile.gate.backlog_check ..."   # the check "backlog" of std-2c1 and catalog-4b
standard/BACKLOG.yaml: 174 records for 35 issues; 61 open, 19 accepted, 69 done, 25 waits
backlog: 0 problems
$ python -c "... specfirst.compile.reviewlist.check ..."   # the check "review list" of catalog-4b
review list: items from the data 5 (provisional defaults 4, provisional rules 1, records nobody confirmed 0); with a point of docs/state/sme-review.md: 5
review list: 0 problems
$ python -c "... specfirst.exam.gate1.provenance_check ..."   # the check "provenance" of exam-1, on catalog-4b's draft
catalog@1: 479 items, 479 new, 0 removed; items with evidence that is public 478, train 0, held out 1
catalog@2: 494 items, 97 new, 82 removed; items with evidence that is public 489, train 0, held out 7
catalog@3: 522 items, 32 new, 4 removed; items with evidence that is public 513, train 0, held out 16
catalog@4: 542 items, 25 new, 5 removed; items with evidence that is public 533, train 0, held out 20
to prune (items of catalog@1 to catalog@3, whose provenance was reconstructed, with held-out evidence alone): 9
provenance: ok
$ python -c "... kit.tracked_data_problems over asciicheck.maintained_files ..."   # the data-in-git part of the checks "kit" of std-2d and real-6
data in git (E20): 1822 maintained files checked, 0 problems
$ SPECFIRST_STRICT=1 pytest tests/rebuild -s -q   # the check "planted defects" of std-2b
9 passed in 121.96s (0:02:01)
$ make test
FAILED tests/unit/test_registry.py::test_a_folder_of_entries_is_checked_as_a_whole
1 failed, 3278 passed, 106 deselected in 8754.09s (2:25:54)
$ pytest tests/unit/test_registry.py -q   # alone, right after
26 passed in 13.96s
```

The one failure of `make test` was the machine's, not the code's:
`OSError: [Errno 12] Cannot allocate memory` in `shutil.copytree` of
standard/methods on the Windows drive, while the shared machine ran four
clean clones besides. The file passes alone, and the same suite
(`pytest -m "not evidence" -q`, which `make test` runs and which is the
check "unit tests" of every gate) passed on the clean clones of
`cee7276` below: catalog-4b in 2039.6 s, read-1e in 2194.8 s, read-1a
in 2105.8 s and real-6 in 1936.3 s.

### The gates run again, and those that were not

The base session's rule: a whole gate runs again on a clean clone where
the merge conflicts in src/ or tests/, or where main's new code is in a
file the gate reads; for this conflict, every gate that runs the
scorer's stage T or its layers, read-1e among them, and any of the eight
that calls `build.score`. The checks every gate has (environment, pins,
lint, unit tests, cache untouched, ASCII) are covered by `make test`,
`make lint` and `make ascii` on `cee7276` and by the four clean clones
below, each of which installs, fetches and verifies the merged tree.
Main's new code that a gate's own checks reach was found from what each
check imports, then read.

Run again on clean clones of `cee7276`:

- catalog-4b: the gate of this part. Its unit tests run the scorer's
  stage T (tests/unit/test_two_scores.py, the new test among them); its
  check "backlog" reads compile/backlog.py (main: the IDs `ph.<slug>`)
  and the merged BACKLOG.yaml; its check "review list" reads
  docs/state/sme-review.md, which main changed, and the kits' records
  (main added mrna-1273-p201-d57).
- read-1a: it calls `build.score` and the scorer's stage T on HAND01, on
  the pilot and on the kits of gen-2a (`score kits` prints read-1e's
  layers); the conflict is in scorer.py.
- read-1e: main's gate; its layers and its path read the edges and the
  working columns on the stage-T path the conflict joins.
- real-6: it calls no `build.score`, but main changed the code of its
  own checks "kit", "reproduce" and "P1 determinism": gates.py
  (`_kit_assembles`, `_reproduces`, `_reproduces_again`), reproduce.py,
  xpt.py, and `kit.tracked_data_problems`, which now leaves kits/seeds/
  out of a tree that holds it.

Not run again:

- std-3: its edit demo, P1 of the loop, random edits and tests/edit run
  edit.loop, edit.rebuild and score.candidate on the pilot and sep01,
  none of which main changed; of the scorer they call only
  `score.pilot.features` (not changed), never `build.score` or
  `staged`.
- std-2b: its rebuild and P1 of the diff run on the pilot and sep01 with
  code main did not change; its planted defects also rebuild a generated
  kit through `score.kit.case`, which main changed (a kit's split and
  seen units, exam-1) and whose gold vector and arms alone the rebuild
  reads; tests/rebuild was run on `cee7276` (above): 9 passed.
- std-2d: by result, matrix and reproducible run machine.byresult and
  gen.separate on the pilot, which main did not change (they call only
  `score.pilot.features` of the scorer); its check "kit" scans the maintained
  files with `kit.tracked_data_problems`, the same function on the same
  tree as real-6's check "kit", run again, and run alone above: 0
  problems.
- gen-2a: gen.gate2 writes and checks the kits of its seed with code of
  specfirst.gen that main did not change (it does not import
  gen/splits.py), and runs tests/methods and tests/pilot; no scorer.
- std-2c1: the checks of catalog@3 and "layout v0" (gen.layoutcheck, no
  scorer) read nothing main changed; its check "backlog" is the same
  function on the same tree as catalog-4b's, run again, and run alone
  above: 0 problems.

Run again, on clean clones of `cee7276` (a script of the session runs
`scripts/clean_clone_gate.sh` for each, in two chains; the script takes
a free slot itself, and the waits were for slots that other checkouts
held):

```
$ bash scripts/clean_clone_gate.sh catalog-4b <shared repository> cee7276   # 20:58:10 to 22:07:14 UTC; slot taken after 29 min (slot 2, processors 8-11)
gate catalog-4b at commit cee7276a26f1586510a99bccece5ae04e5d51179 (clean)
PASS  environment          0.8 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests        2039.6 s
PASS  frozen               0.2 s
PASS  catalog              1.2 s
PASS  public sources       0.0 s
PASS  round trip           0.5 s
PASS  yamaa check         20.6 s
PASS  yamaa run           14.1 s
PASS  ARS schema           1.3 s
PASS  house standard       0.8 s
PASS  migration            0.5 s
PASS  backlog              0.2 s
PASS  defaults             0.0 s
PASS  templates            0.3 s
PASS  review list          0.1 s
PASS  cache untouched      0.6 s
PASS  ASCII                0.1 s
GATE catalog-4b: PASS

$ bash scripts/clean_clone_gate.sh read-1e <shared repository> cee7276   # 22:07:14 to 23:11:22 UTC; slot taken (slot 2, processors 8-11)
gate read-1e at commit cee7276a26f1586510a99bccece5ae04e5d51179 (clean)
PASS  environment          0.5 s
PASS  pins                 1.6 s
PASS  lint                 0.1 s
PASS  unit tests        2194.8 s
PASS  layers on kits     116.4 s
PASS  end-to-end rows    171.3 s
PASS  content check       27.9 s
PASS  round record      1028.6 s
PASS  rounds frozen        2.1 s
PASS  scratch removed      0.2 s
PASS  cache untouched      0.9 s
PASS  ASCII                0.2 s
GATE read-1e: PASS

$ bash scripts/clean_clone_gate.sh read-1a <shared repository> cee7276   # 20:58:10 to 00:00:58 UTC; slot taken after 112 min (slot 0, processors 0-3)
gate read-1a at commit cee7276a26f1586510a99bccece5ae04e5d51179 (clean)
PASS  environment          0.7 s
PASS  pins                 1.1 s
PASS  lint                 0.1 s
PASS  unit tests        2105.8 s
PASS  hand-made study      2.5 s
PASS  separation          70.6 s
PASS  parser control       3.2 s
PASS  standard alone       4.9 s
PASS  planted defects     18.8 s
PASS  pilot                1.8 s
PASS  pilot tests          6.2 s
PASS  kits of gen-2a    1416.6 s
PASS  cache untouched      0.5 s
PASS  ASCII                0.1 s
GATE read-1a: PASS

$ bash scripts/clean_clone_gate.sh real-6 <shared repository> cee7276   # 00:00:58 to 00:45:45 UTC; slot taken (slot 0, processors 0-3)
gate real-6 at commit cee7276a26f1586510a99bccece5ae04e5d51179 (clean)
PASS  environment          0.6 s
PASS  pins                 1.4 s
PASS  lint                 0.1 s
PASS  unit tests        1936.3 s
PASS  kit                  0.3 s
PASS  reproduce           51.7 s
PASS  P1 determinism      50.4 s
PASS  planted defects    340.4 s
PASS  cache untouched      0.4 s
PASS  ASCII                0.1 s
GATE real-6: PASS
```

Each clone was deleted when its gate ended; its build/gates/<wp>/ is
copied to build/gates/<wp>/clone/ (ignored by git).

## The gate

The eight gates on clean clones of the merge `1015407` (a script of the
session runs `scripts/clean_clone_gate.sh` for each, in two chains, and
the script takes a free slot itself; the waits were for slots that other
checkouts held). The gate catalog-4b runs the full unit suite (`pytest -m
"not evidence"`), which covers `make test` on both merges of main. Four
of them ran again on `cee7276`, after the merge of main `5d3a10f`, and
the section of that merge says why the other four did not:

```
$ bash scripts/clean_clone_gate.sh catalog-4b <shared repository> 1015407   # 00:23:35 to 00:58:40 UTC; slot taken after 30 s (slot 1, processors 4-7)
gate catalog-4b at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.7 s
PASS  pins                 1.5 s
PASS  lint                 0.2 s
PASS  unit tests        1713.1 s
PASS  frozen               0.2 s
PASS  catalog              1.7 s
PASS  public sources       0.0 s
PASS  round trip           0.8 s
PASS  yamaa check         30.3 s
PASS  yamaa run           16.1 s
PASS  ARS schema           1.3 s
PASS  house standard       0.8 s
PASS  migration            0.3 s
PASS  backlog              0.1 s
PASS  defaults             0.0 s
PASS  templates            0.2 s
PASS  review list          0.1 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.0 s
GATE catalog-4b: PASS

$ bash scripts/clean_clone_gate.sh std-3 <shared repository> 1015407   # 00:58:40 to 01:54:17 UTC; slot taken (slot 1, processors 4-7)
gate std-3 at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.6 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests        1863.6 s
PASS  three edits        223.9 s
PASS  P1 of the loop     245.7 s
PASS  random edits       359.2 s
PASS  planted defects    270.5 s
PASS  cache untouched      0.9 s
PASS  ASCII                0.7 s
GATE std-3: PASS

$ bash scripts/clean_clone_gate.sh std-2b <shared repository> 1015407   # 01:54:17 to 03:37:43 UTC; slot taken after 42 min (slot 3, processors 12-15)
gate std-2b at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.9 s
PASS  pins                 1.2 s
PASS  lint                 0.1 s
PASS  unit tests        2323.2 s
PASS  rebuild            321.0 s
PASS  P1 of the diff     351.9 s
PASS  planted defects     72.7 s
PASS  cache untouched      0.3 s
PASS  ASCII                0.1 s
GATE std-2b: PASS

$ bash scripts/clean_clone_gate.sh std-2d <shared repository> 1015407   # 03:37:43 to 09:47:29 UTC; slot taken after 203 min (slot 0, processors 0-3)
gate std-2d at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.5 s
PASS  pins                 1.1 s
PASS  lint                 0.1 s
PASS  unit tests        1491.3 s
PASS  kit                  0.2 s
PASS  by result         2255.4 s
PASS  matrix             887.5 s
PASS  reproducible      3195.0 s
PASS  planted defects    192.9 s
PASS  cache untouched      0.3 s
PASS  ASCII                0.3 s
GATE std-2d: PASS

$ bash scripts/clean_clone_gate.sh read-1a <shared repository> 1015407   # 00:23:35 to 04:25:43 UTC; slot taken after 154 min (slot 1, processors 4-7)
gate read-1a at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          1.0 s
PASS  pins                 1.6 s
PASS  lint                 0.1 s
PASS  unit tests        2203.6 s
PASS  hand-made study      3.6 s
PASS  separation          86.3 s
PASS  parser control       3.9 s
PASS  standard alone       6.2 s
PASS  planted defects     18.6 s
PASS  pilot                1.6 s
PASS  pilot tests         10.8 s
PASS  kits of gen-2a    1721.4 s
PASS  cache untouched      0.3 s
PASS  ASCII                0.2 s
GATE read-1a: PASS

$ bash scripts/clean_clone_gate.sh real-6 <shared repository> 1015407   # 04:25:43 to 07:08:43 UTC; slot taken after 115 min (slot 1, processors 4-7)
gate real-6 at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.5 s
PASS  pins                 1.5 s
PASS  lint                 0.1 s
PASS  unit tests        1562.7 s
PASS  kit                  0.1 s
PASS  reproduce           42.0 s
PASS  P1 determinism      37.1 s
PASS  planted defects    293.6 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.0 s
GATE real-6: PASS

$ bash scripts/clean_clone_gate.sh gen-2a <shared repository> 1015407   # 07:08:43 to 10:56:30 UTC; slot taken after 176 min (slot 0, processors 0-3)
gate gen-2a at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.6 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  registry             0.1 s
PASS  unit tests        1441.6 s
PASS  method vectors      20.5 s
PASS  pilot tests         63.0 s
PASS  kits               304.8 s
PASS  separation          58.5 s
PASS  engines              0.1 s
PASS  splits               0.8 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE gen-2a: PASS

$ bash scripts/clean_clone_gate.sh std-2c1 <shared repository> 1015407   # 10:56:30 to 11:31:17 UTC; slot taken after 2 min (slot 2, processors 8-11)
gate std-2c1 at commit 10154077a8606c191fd2c2444ade54827d7677fa (clean)
PASS  environment          0.7 s
PASS  pins                 1.2 s
PASS  lint                 0.1 s
PASS  unit tests        1570.2 s
PASS  frozen               0.1 s
PASS  catalog              0.8 s
PASS  public sources       0.0 s
PASS  round trip           0.3 s
PASS  yamaa check         14.9 s
PASS  yamaa run            9.2 s
PASS  ARS schema           0.9 s
PASS  house standard       0.6 s
PASS  migration            0.2 s
PASS  backlog              0.1 s
PASS  defaults             0.0 s
PASS  templates            0.2 s
PASS  layout v0           59.1 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE std-2c1: PASS
```

## The review

docs/reports/catalog-4b.review.md, by a fresh context. The first pass
(on `1751c1c` and `1d0d1e9`) did not sign: findings G1 to G12, of which G1
and G2 had to be fixed and G3 to G7 should be. The second pass (on
`708c16c`, `bc79492`, `1015407`, `3ac8586` and `c1c0ded`) found them fixed
or deferred by name, read the resolution of the merge of main `cf80a27`
and the change of `score.parts.without_stamp`, ran the tests of the fixes
(65 passed), and signed on one condition: the eight gates on clean clones
of `1015407` pass, with their lines here. They pass (above). Its three new
notes, G13 to G15, are answered under "The review's first pass and its
fixes"; none is a condition.
