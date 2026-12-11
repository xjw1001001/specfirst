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
review lines of a log; the gate catalog-4b; PLAN.md; BACKLOG; lessons 174
and 175), `66677b4` (merges main `8f37da8`: SME-60 to SME-74, documents
only), `1751c1c` (two older test fakes of a study get a machine; lesson
176), COMMIT4 (this report and the state).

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

A provisional rule of the house names the ADaM columns it governs
(`binds`, open-default@4: `adae.population-flags` binds `adam:ADAE.ITTFL`
and `adam:ADAE.SAFFL`); `checks.provisional_rule_problems` holds each
bind to a column of the house's parent specs. A provisional rule never
stops a compile (ADR-029, point D): no vector holds it, and it is listed.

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
  A partial rebuild stamps as the full build of the same vector does
  (`rebuild.same` holds the two), and replaces a grid it takes from the
  old build rather than changing it (lesson 174).
- `specfirst build` of a kit whose `standard` names a catalog of record
  version 2 (`machine.build.review_stamp`): the reach goes through the
  kit's graph from each record's `binds` (`machine.build.kit_cells`, the
  same rule as `static_cells`); a record without `binds` reaches every
  cell. The grid and its page are written again with the stamp, before
  the manifest hashes them.
- No comparison reads the stamp: `separation.printed` (the separation
  classes, the rebuild's cell changes and the parts of a grid that
  differ), the grid's check against its layout (`grid.compare_reference`),
  the CSR comparison (`csr.compare` reads no footnote) and the build score
  (`score.build.table_of` reads the axes and the cells).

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

Where gold's records carry a review, the scorer passes the cells its
unconfirmed decisions and provisional rules reach
(`candidate.unconfirmed_cells`) to the build score, and
`BuildScore.two_scores` counts the cells correct of all gold cells, of
the cells only confirmed decisions reach and of the others, with the
names of what reaches them; a cell that an unconfirmed custom record
(`custom:<slug>`) reaches is counted apart. Pending cells (ADR-014) are
in no group. The reading score keeps its report by class and by unit;
the new groups are one line a dataset, after the build score's lines.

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
follows the SHA-256 of the records file (`loop.REVIEW_LOG`). The edit
loop passes the catalog's roles to both of its checks. No kit has the
file yet: the part that writes the pilot's review lines is catalog-4d.

### PLAN.md

Section 7.6 gets item 5 (a review line; the refusal; the stamp), section
9.3 a bullet on the two scores, in the words sent to the base session.
Sections 8 and 9.1 are catalog-4c's.

## The acceptance points

| ADR-030 | Acceptance point | Where |
| --- | --- | --- |
| 1 | `compile_decisions`, `specfirst compile`, `build`, `rebuild` (and `edit`) refuse a rejected record and an unconfirmed decision; the refusal names the decision and its role | here: test_unconfirmed.py, test_kit_review.py |
| 1 | `--allow-proposed` compiles; `compile.json` and the build's manifest list the unconfirmed decisions and the provisional rules reached | here: test_unconfirmed.py, test_kit_review.py |
| 1 | The stamp on every grid one of them reaches by the graph | here, for the scorer's chain, a rebuild and `specfirst build`; the generator's gold at catalog-4d (BACKLOG `i35.generator-stamp`) |
| 1 | The scorer and the generator pass the flag | here (`c6885dc`) |
| 1 | Comparisons leave the stamp out; the score line carries the list | here: test_grid.py, test_unconfirmed.py, test_efficacy.py, test_two_scores.py |
| 2 | Two scores, one line, custom records apart, the reach static | here: test_two_scores.py |
| 3 | `specfirst status --review` (catalog-4a) and the gate check "review list" | here: the gate catalog-4b |
| What does not change | The review line in std-3's log check, with planted defects | here: test_review_log.py |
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
  (ADR-020). BACKLOG `i35.generator-stamp` waits for catalog-4d.
- No kit, task, run or edited study is on version 4, so no gate output
  carries the stamp or the new score line; they show on HAND01 over the
  draft pair, on the toy event of the grid tests and in the unit tests.
  When the pilot's records take the state `proposed` (catalog-4d),
  `specfirst build cdiscpilot01` refuses them unless the flag is given:
  the gates that build the pilot, and the two builds of the check P1
  (`build.determinism`, which runs `specfirst build` in a new process),
  then need `--allow-proposed`, which catalog-4d decides with the base
  session.
- The round record's `review` counts (ADR-039, `score.rounds`) stay empty:
  they count a reading's decisions on kits of version 4.
- `loop.current` takes the values of a log and drops a record's `review`,
  so an edited decision of a study on version 4 counts as proposed; and
  the readers of `record_schema` named in catalog-4a's report still take
  version 2 as version 0. Both are catalog-4d's, with the slice.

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
has (lesson 176):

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

## The gate

GATES

## The review

REVIEW
