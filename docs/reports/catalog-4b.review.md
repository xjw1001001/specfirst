# catalog-4b: review (rule R7)

- Package: catalog-4 (issues #35, #36, #34 and #42; ADR-029, ADR-030),
  its second part catalog-4b (ADR-030, decisions 1 to 3 and the review
  lines of "What does not change"), track catalog4
- Commits reviewed: `c6885dc` (the refusal of the compile), `c26b0ac`
  (the rest of the part), `1751c1c` (two older test fakes get a machine)
  and `1d0d1e9` (the report and the state), against `a8376d7`, the track
  before catalog-4b. `git diff --shortstat a8376d7 1d0d1e9 -- .
  ':!docs/state/sme-review.md' ':!docs/state/base.md'
  ':!docs/reports/sme-review.review.md'`: 34 files changed, 1698
  insertions(+), 80 deletions(-). The merge `66677b4` (main `8f37da8`,
  documents only) is not reviewed here, except that the check "review
  list" holds against its docs/state/sme-review.md (below).
- Reviewer: a fresh context
- Date: 2026-12-11

## What I checked and how

- Read CLAUDE.md; ADR-030 in full; ADR-029 decisions 2 and 3; ADR-026,
  decisions 1 and 3 (what the graph predicts, the elements of a
  decision); the diff of PLAN.md sections 7.6 and 9.3; the report
  docs/reports/catalog-4b.md; the section "catalog-4 (track catalog4)"
  of docs/state/std.md; lessons 174 to 176; issue #35 (`gh issue view
  35`). Then every changed source file in `git show c6885dc`, `git show
  c26b0ac` and `git show 1751c1c`, and the callers named below. The
  worktree is at `1d0d1e9` with nothing changed (`git diff --stat HEAD`
  prints nothing), so files were read there.
- Frozen versions, schemas, kits: `git diff --name-only a8376d7 1d0d1e9
  -- standard/schemas standard/catalog@1 standard/catalog@2
  standard/catalog@3 standard/houses/open-default@1
  standard/houses/open-default@2 standard/houses/open-default@3 kits`
  prints nothing. In the draft pair only open-default@4/house.yaml
  changes (`binds` of the provisional rule).
- Every caller of `compile_decisions` (`grep -n "compile_decisions("`
  under src/): cli.py (the flag of the command), checks.py (three: the
  structural probes, the variants and `shown_with`, all with the flag),
  compiler.py (`bind_tables`, the proof by mutation, with the flag),
  gen/gold.py and gen/layoutcheck.py (with the flag), score/candidate.py
  (`Machine.compile`, with the flag always). The users of
  `Machine.build` (`grep -rn "machine.build("`): score/scorer.py,
  score/defects.py, score/pilot.py (harness/pilot.py through it),
  score/rounds.py, gen/separate.py, edit/rebuild.py (and the loop
  through it), reproduce.py. The loaders of the vectors that reach the
  screens and the scorer's gold:
  `scorer.Case.gold_vector` (scorer.py:81-83), `rebuild.pilot_vector`
  (rebuild.py:1158-1184), `sep01.records` (`separate.house_vector`),
  `rebuild.Study.edited` (rebuild.py:1097-1106), `rebuild.read_changes`
  (rebuild.py:1368-1375), `loop.current` (loop.py:131-140),
  `reproduce.vector` (reproduce.py:850-853). Each keeps `id`, `unit` and
  `value` only.
- What each alternative of catalog@4 writes (a script of mine over
  standard/catalog@4/templates, under WSL with `nice -n 19`): every
  alternative writes ADaM columns or parameters, but one:
  `bds.eot.record  none  (nothing)`.
- The reach on HAND01 over the draft pair (a script of mine, through
  `python -m specfirst.resources hold review4b-reach`, which waited 95 s
  for slot 1): the 36 gold decisions of `hand.gold_values`, every one
  `proposed`, built at stage C on `hand/visible` and again at stage T on
  that build's ADaM, `made.reached` printed per decision:

  ```
  gold decisions: 36 ; pop.adsl.subjects in gold: True
  stage C build ok: True None
  outputs: ['Out_AESUM'] cells: 28
  cells without an ARD row: 0
    C reach decision trt.planned.source             0 of 28
    C reach decision trt.actual.source             28 of 28
    C reach decision trt.start.source              28 of 28
    C reach decision trt.end.source                24 of 28
    ... (36 lines; pop.adsl.subjects 28, pop.safety.rule 28,
         ae.teae.start 24, tfl.ae.summary.rows 28, the bds.* 0)
    C reach rule     adae.population-flags          0 of 28
  edges at C: 255 through at C: 60
  stage T build ok: True None
  edges at T: 0 through at T: 0
    T reach decision trt.start.source               0 (C: 28)
    T reach decision trt.end.source                 0 (C: 24)
    T reach decision trt.date.imputation            0 (C: 28)
    T reach decision pop.adsl.subjects              0 (C: 28)
    T reach decision ae.start.imputation            0 (C: 24)
    T reach decision ae.teae.start                  0 (C: 24)
    T reach decision ae.teae.end                    0 (C: 24)
    T reach decision ae.teae.no_start               0 (C: 24)
  gold_vector keeps review: False
  stamp of first grid: ['Unconfirmed decisions (19): trt.actual.source, ...']
  ```

  The numbers of the report hold: 36 decisions, 28 cells, the rule
  reaches 0 cells, 19 names. The row template of `pop.adsl.subjects`
  (`all_dm` binds the working value `_ADSLHELD`) reaches every cell at
  stage C through `Build.through`.
- Five more probes (a script of mine, `nice -n 19`, no lock: no build):

  ```
  == 1. the review list against docs/state/sme-review.md
  review list: items from the data 5 (provisional defaults 4, provisional rules 1, records nobody confirmed 0); with a point of docs/state/sme-review.md: 5
  review list: 0 problems
  check: True
  == 2. an empty alternative binds nothing (bds.eot.record)
    last_on_treatment_value: compiled.binds[('bds.eot.record', 'mod-bds-visits')] = ['adam:ADVS._EOTRN']
    none: compiled.binds[('bds.eot.record', 'mod-bds-visits')] = None
  == 3. the vectors of rebuild.study carry no review (sep01 over the draft pair)
    records: 37 ; with a review: 0
    refusals without the flag: 37 ; first: ['trt.planned.source (mod-treatment): unconfirmed, it has no review; --allow-proposed compiles it (ADR-030, decision 1)']
    Study.edited({}) keeps a review: False
  == 4. the edit page compares footnotes with the stamp
    _parts(plain, stamped): ['<p>The footnotes differ: before [&quot;Note.&quot;], after [&quot;Note.&quot;, &quot;Unconfirmed decisions (1): pop.safety.rule.&quot;].</p>']
  == 5. a review line in an edit log passes log_problems; write_records then reads it
    log_problems: []
    write_records: KeyError 'statement'
  ```

  Probe 1 is the check "review list" on the merged
  docs/state/sme-review.md: it holds, with the report's numbers.
- A sixth probe, `scorer.run` on HAND01 with gold records that carry
  reviews, needs full builds; all four slots of the heavy lock stayed
  held by other checkouts' jobs for over an hour, so I cancelled it
  (`resources cancel`, my own job). G1 rests on the reach probe's
  `gold_vector keeps review: False` and on reading scorer.py, not on
  that run.
- The test files of the part, with `nice -n 19` and no lock:

  ```
  $ nice -n 19 python -m pytest -q -p no:cacheprovider
      tests/unit/test_review_log.py tests/unit/test_kit_review.py
      "tests/unit/test_gates.py::test_catalog4b_gate_adds_the_review_list"
      "tests/unit/test_grid.py::test_the_stamp_of_unconfirmed_decisions_is_left_out_of_the_comparison"
      "tests/unit/test_efficacy.py::test_the_stamp_of_unconfirmed_decisions_is_not_compared_with_the_csr"
  ...........................                                              [100%]
  27 passed in 13.69s
  ```

  ```
  $ nice -n 19 python -m pytest -q -p no:cacheprovider
      tests/unit/test_unconfirmed.py tests/unit/test_two_scores.py
  ......................                                                   [100%]
  22 passed in 117.40s (0:01:57)
  ```
- Question 1 (the refusal). `compile_decisions` screens first
  (compiler.py:259-263): a rejected record always, an unconfirmed one
  without the flag; the problem names the decision, its unit and the role
  of `review.by`, or "it has no review". `specfirst compile`, `build`,
  `rebuild` and `edit` take the flag and pass it; `build` screens the
  kit's records (`reviewed_records`), `rebuild.main` and `loop.main`
  screen `made.records` and `study.records`. The callers that pass the
  flag are those ADR-030 names (the scorer, the generator, the checks of
  the standard, the proof by mutation inside a compile), with two that it
  does not name: `Machine.compile` passes it for every user of the
  scorer's chain, so reproduce.py (real-6) builds a kit's records
  unscreened (G10); and the screens of `rebuild` and `edit` see vectors
  that the loaders above stripped of `review` (G2).
- Question 2 (the lists). `compile.json`'s `unconfirmed` is
  `listed(proposed)` then `rules_reached(house, result.adam_columns)`;
  the build's manifest the same over the columns of the built plans. A
  rule is listed exactly when one of its `binds` names a column the
  compile (or the build) writes: `rules_reached` tests each bind against
  the written columns of its dataset; both ways are held by tests
  (test_a_confirmed_vector_compiles_and_lists_the_provisional_rule_it_reaches,
  test_a_kit_whose_records_are_confirmed_and_writes_no_ruled_column_lists_nothing).
  `checks.provisional_rule_problems` holds `binds` to the form and to the
  parent specs' columns (five plants in the test). No compile.json
  schema exists, so the new key breaks none.
- Question 3 (the stamp). `Machine.stamp`, `Rebuilder.rebuild` (after its
  tables, on the grids it takes from the old build too) and
  `review_stamp` write the stamp last and take it off any grid nobody
  reaches; `stamp_grids` replaces a grid, never changes it (lesson 174;
  the test compares the old grids before and after). `rebuild.same`
  compares the grids, so a partial rebuild is held to the full build's
  stamp. The reach: parameters reach every cell of the unit's outputs (or
  every output: `pop.safety.grouping` 28 of 28 above); a percent's
  denominator analysis is in the cell's path (`cell_paths` adds
  `referenced_analyses`); a data-driven grouping on a reached column
  moves its outputs whole; a kit record without `binds` reaches every
  cell. Where the reach calls a cell confirmed that an unconfirmed
  decision reaches: G3 (stage T) and G4 (a value that binds nothing).
- Question 4 (comparisons). `separation.printed` (the separation
  classes, the rebuild's cell changes and parts), `grid.compare_reference`
  and `csr.compare` (no footnote) leave the stamp out, each with a test;
  `score.build.table_of` reads axes and cells only; P1 compares two
  stamped builds of the same kit. `grep -n footnotes src/specfirst` finds
  two more that read it: the edit page's `_parts` (G7) and
  `gen.layoutcheck.compare` (generator, catalog-4d).
- Question 5 (two scores). `two_scores` counts the counted gold cells
  (pending cells are not counted: `compare_output` leaves them out of
  `counted`), the confirmed-only group, the catalog group with its names
  and the custom group apart; the line has the ADR's form with the
  dataset in front. The scorer passes `unconfirmed_cells(gold)`, None
  for a catalog without review. But gold is built from a vector without
  reviews (G1), at stage T without a graph (G3), and the custom group
  has no producer (G9). The report's reading of "by class and by unit
  as now" (G11).
- Question 6 (review lines). `review_line_problems` holds the agreed
  fields and nothing else, `from` to the state the earlier lines leave
  (a record's own review at the start, proposed without one), `to`
  another state, `by` a role of the catalog, `time` in UTC (the form
  `_now` writes), `point` SME-n; the chain of `previous` starts at
  `start`. For logs of catalog and custom lines nothing changes: with
  the default `name` and `start` every message and check is the old
  one. Gaps: G6, G12.
- Question 7 (versions 0 to 3). Read the branch a version 3 input takes
  in every changed function: the screen returns `([], [])`, so nothing is
  refused and `unconfirmed` stays empty (compile.json keeps its bytes,
  `test_version_3_compiles_as_before`); `Build.reviewed` is false, so
  `Machine` and `Rebuilder` stamp nothing; `reviewed_records` is None, so
  `specfirst build` neither screens nor stamps
  (`test_a_kit_of_version_3_builds_as_before`); `without_stamp` returns
  the footnotes unchanged when none starts with "Unconfirmed decisions
  ("; `two_scores` is None, so the lines are the old ones;
  `OutputScore.counted` is in no serialized output (no `asdict` of a
  score); `log_problems` with its defaults is the old check; the tuple
  of the gate catalog-4a is unchanged. The only cost on version 3:
  `specfirst build` of a kit with a `standard` and decisions (the pilot)
  now loads its pair once. GENERATOR and the frozen files do not change.
- Question 8 (plants). The plant script is a scratch file of the author
  and not in the repository; I judged the 26 plants from the table by
  reading the code at each place and the test named, and each test
  fails on its plant as described. Plants that are missing: G1, G2, G3,
  G4, G5.
- Question 9 (the gate and the report). `_catalog4(review=True)` is the
  gate catalog-4a with "review list" after "templates", held by
  `test_catalog4b_gate_adds_the_review_list`; the shown command
  `specfirst status --review` runs the same `reviewlist.check`. The
  report's outputs agree with my probes. "What it does not do" is
  honest in what it says and incomplete (G1, G2, G3, G6, G7, G10, G12).
  The section "The gate" still holds GATES: the gates on clean clones of
  `1751c1c` are open, for a second pass.

## Findings

### G1 (must fix; ADR-030 decision 2, R5): the scorer's gold is built without its reviews, so the two scores never see a confirmed decision

Where: src/specfirst/score/scorer.py:81-83 (`Case.gold_vector`), 110-123
(`staged`), 166-169 (`run`); tests/unit/test_two_scores.py
(`test_the_score_report_carries_the_line_of_the_two_scores`).

What: `staged` builds gold from `case.gold_vector()`, which keeps `id`,
`unit` and `value`. Gold's `review` never reaches `Machine.build`, so
`unconfirmed.screen` counts every gold decision as "no review",
`unconfirmed_cells(gold)` maps every reached cell to every decision that
reaches it, and the line of `specfirst score` names them all. Once a
kit's gold records carry reviews (a kit over catalog@4: confirmed by
`study-team` or `house` but for the provisional defaults, ADR-029,
decision 2), no cell would ever be "confirmed only" and the names would
be every decision that reaches a cell: on HAND01 the 19 of the reach
probe, whatever gold's reviews say. The test that holds the scorer's
line uses HAND01, whose gold has no review, so it passes whether or not
the reviews reach gold; the demo of the report ("the confirmed build
scored against gold with two proposed decisions") builds gold by hand,
outside `scorer.run`. Fix: `gold_vector` (or `staged`) keeps `review`
where the catalog's records carry one (version 3 gold has none, so its
vector and the T stage's `content_hash` keep their bytes), and a test
through `scorer.run` with gold records that carry reviews asserts the
names of the proposed ones only and a confirmed-only count above zero
(on HAND01 `pop.safety.rule` and `tfl.ae.summary.rows` reach all 28
cells, `ae.related.values` 8 of them: gold with only that one proposed
leaves 20 cells confirmed only). Or, if this waits for catalog-4d, say
so by name in "What it does not do", the acceptance table and a BACKLOG
record, and correct the report's "Where gold's records carry a review,
the scorer passes the cells its unconfirmed decisions ... reach"
(section "Two scores"), which does not hold through `scorer.run`.

### G2 (must fix; ADR-030 decision 1): the screens of `rebuild` and `edit` read vectors stripped of their reviews

Where: src/specfirst/edit/rebuild.py:1158-1184 (`pilot_vector`),
1187-1215 (`study`: the pilot, `sep01.records`, a kit folder's
`case.gold_vector()`), 1097-1106 (`Study.edited`), 1368-1375
(`read_changes`), 1395 (the screen); src/specfirst/edit/loop.py:131-140
(`current`), 529-541 (`_study`), 745 (the screen);
tests/unit/test_unconfirmed.py
(`test_rebuild_and_edit_refuse_a_vector_nobody_confirmed`).

What: every study `rebuild.study` loads is a vector of `id`, `unit` and
`value`, and `loop._study` passes it through `current`, which builds the
same three keys even with an empty log. So on a study of version 4:
every record is "unconfirmed, it has no review" whatever the kit's
records say (probe 3: 37 refusals on SEP01 over the draft pair), and a
`rejected` record is never seen, so `--allow-proposed` builds it.
`--decisions FILE` keeps only each record's value, so a rejected record
in the file is built too. `Study.edited` drops every review, not only
the edited decision's, so the stamp of every rebuilt grid names every
decision that reaches it. The test fakes `rebuild.study` with records
that carry reviews, which hides all of this; the report names only
`loop.current`. Fix: carry `review` through `pilot_vector` (the kit
record's, and `records.default_review` for a house default), the kit
folder's gold vector (G1), `sep01.records`, `Study.edited` (drop it for
the edited decisions only) and `current`; screen the records of
`--decisions FILE` (a rejected one refused); a test through the real
`rebuild.study` of a folder or of SEP01 with one rejected record. Or
defer by name (report, std.md, a BACKLOG record) and say in the
acceptance table that `rebuild` and `edit` refuse a rejected record only
when the loader keeps it.

### G3 (should fix; ADR-030 decision 2, "never"): at stage T the reach follows no edge

Where: src/specfirst/score/candidate.py:516-517 (`Machine._build`:
`data.adam` given, `edges` and `through` left empty), the same in
`Rebuilder.rebuild` (rebuild.py:409-410); scorer.py:118-122 (stage T).

What: a build on delivered ADaM has no graph, so `static_cells` seeds the
decision's own columns and follows nothing. Probe above: eight decisions
that reach 24 to 28 of the 28 cells at stage C reach none at stage T
(trt.start.source, trt.end.source, trt.date.imputation,
pop.adsl.subjects, the four ae.* entries). Their values made gold's ADaM,
so an unconfirmed one reaches those cells; at stage T they count as
"confirmed only" and the stamp of gold's grids leaves them out. Fix: at
stage T take gold's reach (and the stamp's names) from gold's stage C
build, whose layouts and cell IDs are the same, or carry that build's
`edges` and `through` into the T build; a test at stage T.

### G4 (should fix; ADR-030 decision 2): a value that binds nothing reaches nothing in the scorer's chain

Where: src/specfirst/edit/rebuild.py:1282-1305 (`unconfirmed_reach`);
compare src/specfirst/machine/build.py:216-236 (`review_stamp`: a record
without `binds` reaches every cell) and loop.py:401-423 (`reach_of`, the
reach by the other values).

What: `unconfirmed_reach` starts from `compiled.binds`, the columns the
chosen value's fragment writes. ADR-026's elements of a decision are
what changes when the value changes (`bind_tables`, `reach_of`). The
two differ where the chosen value writes nothing: `bds.eot.record:
none` has no binds (probe 2), so an unconfirmed `none` stamps no grid
and counts no cell as unconfirmed, though another value adds the
end-of-treatment records to ADVS and every table that reads them. The
kit path does the opposite with a record without binds. Fix: a decision
whose compile binds nothing and whose entry writes no parameters reaches
every cell (`EVENT`), as in the kit path ("too many, never too few"),
or its reach is `reach_of`'s; a test with `bds.eot.record: none`
proposed on a build with ADVS (SEP01, or the tiny study).

### G5 (should fix; R5): three checks no test can fail

- The reach of a provisional rule in the scorer's chain: the only
  assertion is `made.reached == {("rule", "adae.population-flags", ""):
  set()}` (test_two_scores.py, HAND01 reads neither ADAE.SAFFL nor
  ADAE.ITTFL). A plant that drops a rule's `binds` in
  `unconfirmed_reach` (`elements = set()`) gives the same set and fails
  nothing. (In the kit path the same plant gives `EVENT` and is caught.)
  Fix: a test where a rule reaches a cell (a house view whose rule binds
  `adam:ADSL.SAFFL`, or a toy analysis that reads ADAE.SAFFL).
- "Pending in none": no test of `two_scores` has a pending cell; a plant
  that puts the waiting cells into `OutputScore.counted` fails nothing.
  Fix: one pending cell in `test_a_wrong_cell_counts_in_its_group`.
- G1 and G2: the scorer's line and the screens of `rebuild` and `edit`
  are tested on vectors that bypass the real loaders.

### G6 (should fix; std-3's log): a review line is accepted in an edit log that the loop cannot read

Where: src/specfirst/edit/loop.py:143-190 (`log_problems`), 345-357
(`write_records`); src/specfirst/edit/page.py:356-373 and 509-513.

What: `log_problems` reads a line of the kind `review` in any log,
decisions.log.jsonl included. The rest of the loop reads every line that
is not `catalog` as `custom`: `write_records` fails with `KeyError
'statement'` on a review line (probe 5), and the page reads
`old_statement`. Conversely a reviews.log.jsonl may hold catalog and
custom lines, whose diff files are looked for beside the kit's records.
Fix: `review` lines only in `REVIEW_LOG` and only they there (the ADR puts
them in the kit's file), or the loop's readers skip them; a test each
way.

### G7 (should fix; ADR-030 decision 1): the edit page compares the stamp

Where: src/specfirst/edit/loop.py:426-434 (`_grid_view` keeps every
footnote), src/specfirst/edit/page.py:269-277 (`_parts`).

What: on a study of version 4, an edit that changes which unconfirmed
decisions reach a grid changes only its stamp; the diff
(`separation.printed`) says no part differs, and the page says "The
footnotes differ: before [...], after [..., 'Unconfirmed decisions
(1): ...']" (probe 4). The report and CLAUDE.md say no comparison reads
the stamp. Fix: `_parts` compares `without_stamp` of both, or says that
only the stamp changed. `gen.layoutcheck.compare` (a generated kit's
grid against its rebuilt one) also reads footnotes: name it with
`i35.generator-stamp` for catalog-4d.

### G8 (note): `kit_cells` is not quite the rule of `static_cells`

Where: src/specfirst/machine/build.py:187-213; the report, "The stamp".

What: `kit_cells` passes no `through` to `reach_columns`, so a bind to a
working column (not an output column of its plan) reaches nothing, and
it has no case for `layout:` elements, where `static_cells` takes the
output whole. No record of kits/ binds either today (74 records of the
pilot, none with `layout:` or `adam:<X>._`), so nothing is missed now.
Fix: treat both, or say in the docstring and the report that the kit's
reach takes neither.

### G9 (note): the custom group of the two scores has no producer

What: the compile refuses a custom record, so `compiled.unconfirmed`
never names one and `unconfirmed_cells` never maps a cell to
`custom:<slug>`; only the hand-made map of
`test_a_wrong_cell_counts_in_its_group` fills the group. The pilot's
custom records reach cells only in `specfirst build`, which gives no
score. Say so in the report (decision 2: "custom records that are
unconfirmed are counted apart").

### G10 (note): a path ADR-030 does not name builds a kit's records unscreened

What: `reproduce.build` (real-6) compiles a kit's records through
`Machine`, which always passes the flag, after `reproduce.vector` drops
`review`. For a reproduction kit on version 4 nothing refuses a
rejected record there. `byresult` takes each record's fragment
(`fragment_of`), a check of a record, which is fine. Name reproduce in
"What it does not do" for catalog-4d, or screen its records.

### G11 (note; the report)

- The commit list names "COMMIT4 (this report and the state)": it is
  `1d0d1e9`. GATES and REVIEW are open (the gates for the second pass).
- "the same rule as `static_cells`" (The stamp): see G8.
- "by class and by unit as now" (decision 2; issue #35, item 4): the
  build score reports no class or unit today, and PLAN.md 9.3 as
  approved says "of all gold cells and of each group", so one line a
  dataset is a defensible reading. The other reading, each group split
  by the class and the unit of the decisions behind it, is not done; the
  report should say it chose a reading.
- open-default@4's house.yaml gains `binds` with no word in its
  change_log; the draft's change_log names its provisional rule, and
  could name the field.

### G12 (note; the review lines for catalog-4d)

- ADR-030: the first line follows "the records file it reviews"; the
  pilot has two records files (safety.jsonl, efficacy.jsonl) beside one
  reviews.log.jsonl, and no caller computes `start` yet. Catalog-4d must
  say which (one log a file, or the files in a fixed order).
- `point` is held to the form SME-n, not to a heading of
  docs/state/sme-review.md; `time` to the form, so 2026-13-45T99:99:99Z
  passes. Optional.
- No gate or kit check reads a kit's reviews.log.jsonl yet, and `kit
  lock` does not know the file. The report says the file comes with
  catalog-4d; the check should come with it.

## Signature

Not signed, by a fresh context, for `c6885dc`, `c26b0ac`, `1751c1c` and
`1d0d1e9` against `a8376d7`.

The refusal of `compile_decisions` and `specfirst compile` and `build`,
the lists, the provisional rule's `binds` and its check, the stamp in a
full build, a partial rebuild and `specfirst build`, the comparisons of
the scorer and of the separation classes, the line of the two scores, the
review lines and the gate do what ADR-030 says, and versions 0 to 3 keep
their bytes. But the two scores in `specfirst score` (G1) and the screens
of `rebuild` and `edit` (G2) do not work on any real study, because the
vectors that reach them carry no review, and their tests use vectors
that bypass the loaders.

For a signature:

1. G1 and G2 fixed, or deferred by name in the report, std.md and
   BACKLOG with the acceptance table corrected.
2. G3 to G7 fixed, or each deferred by name.
3. The gates on clean clones of the reviewed code pass (GATES of the
   report), and the targeted tests of the fixes pass, with the command
   and output in the report.

G8 to G12 are notes; fix them where it is cheap. The plant script of the
report, if the author can share it, would let the second pass rerun the
plants.
