# catalog-5a: version 5 of the standard

ADR-051, decisions 1 to 3, and the merge of the part with real-5 and
import-1 (its step 4). `catalog@5` and `open-default@5` are drafts up to
`5820835f` and frozen by the commit after it (below, "The freeze of version
5"); the default pair, the slice and every kit stay on version 4 until part
catalog-5d. What the part did, commit by commit, is in docs/state/std.md
("ADR-051, part catalog-5a"); its review, signed with three
addenda of 2026-12-22, in docs/reports/catalog-5a.review.md.

## What version 5 changes

| Change | What | Point |
| --- | --- | --- |
| a | the phrasings 'plain' of `all_dm` and `exclude_screen_failures` name DM | none |
| b | a third probe of `pop.adsl.subjects`, and its rows by pair of rules | SME-131 |
| c | a column without subjects shows the parts that have a value (`subjects`) | SME-132 |
| d | UNSCHED in three spellings in both matches of ADVS | SME-134 |

SME-133 and the other records of ADR-051 are in its table.

## The counts over the gate seeds

In memory, no kit written; each study under both pairs, with the same counts
under each: the ten studies of gen-1a and of gen-1b, the ten kits of gen-2a
and of gen-2c, kit 1 of read-1d, and the ten kits of the exam gate's jobs.

| Count | Result |
| --- | --- |
| tables with a column of (N=0) | 0 of 215 |
| SDTM datasets whose VS lacks VISITDY | 0 of 102 |
| SDTM datasets with an unscheduled visit | 68 of 102, all named UNSCHEDULED, none with a planned study day |
| kits whose documents take the phrasing 'plain' | 0 of 31 |
| sets of documents of gen-3b that take it | 0 of 26 |

Not counted: three demographics tables above the bound of the hand
calculation of Fisher's exact test, and the vital signs of two studies whose
vector leaves that table out. So no kit of a gate reaches change c or d.

How it was counted: by scripts of the author that are not in the repository,
over studies made in memory; nothing was built, and a column of (N=0) is one
of the hand calculation (specfirst.gen.reference), not of the machine's grid.
The gate import-1 builds three slice kits more, from seeds of its own
(import-1/train/a, b and c); the reviewer counted them under both pairs: no
column of (N=0), VISITDY in every VS, every unscheduled visit named
UNSCHEDULED and without a planned day (second addendum, T5).

## The gate catalog-5a

The checks of catalog-4b on the pair of version 5, the migration from version
4, and "columns without subjects" (`specfirst.gen.emptyarms`): a study of 321
subjects and four planned arms in memory, an arm emptied in four ways, ten
decision vectors each, the machine's four tables against the hand
calculation. By itself, on processors 16 to 31, on `46163ffb`:

```
  the last arm is gone: 10 vectors, 9 built, 1 refused (1 Fisher's exact test over its bound); 36 tables, 35 with a column of (N=0), 0 differ, 1 known cell
  the first arm is gone: 10 vectors, 10 built, 0 refused; 40 tables, 34 with a column of (N=0), 0 differ
  the control alone is left: 10 vectors, 9 built, 1 refused (1 refused by the hand calculation too); 36 tables, 36 with a column of (N=0), 0 differ
  the last arm is never dosed: 10 vectors, 9 built, 1 refused (1 Fisher's exact test over its bound); 36 tables, 29 with a column of (N=0), 0 differ
  planted, tfl-ae-summary without the key 'subjects': found
  planted, tfl-ae-soc-pt without the key 'subjects': found
  planted, tfl-demographics without the key 'subjects': found
  planted, tfl-vitals-by-visit without the key 'subjects': found
columns without subjects: 0 problems
```

The known cell is a mean of body mass indexes with ten decimals, in a column
with subjects: 26.77349964554999827 in exact arithmetic, 26.77349964555 as
the engines' double, so the last digit printed is 5 or 6. ADR-048 lets P2
accept the other neighbour of an exact half only, and a kit of m1 that meets
such a cell is not written. BACKLOG `pv.p2-beside-a-half`.

"0 differ" leaves out one thing that the check does not print: 24 cells in 13
of the 148 tables (20 cells in ten tables of vital signs, 4 in three of
demographics) whose value lies exactly on a half, which the grid and the hand
calculation print as its two neighbours, 126.1 beside 126.2 for example. P2
accepts such a cell and asks that it be named and counted (ADR-048, P2 at an
exact half); the check hands `verify.p2_output` no list to put them in. Found
by the review (second addendum, S2) and counted again by the author. Each is
a mean, a median or a quartile, which a column without subjects does not
have, so none touches the rule of version 5 and the verdict stands. The count
in the line of each way comes with part catalog-5d.

## Which gates (the derivation)

As in docs/reports/read-3d.md: a changed unit is a function, class or
constant at the top of a module under src/specfirst whose syntax tree,
docstrings left out, differs; the call graph leads from the function of each
check to the units it reaches; what the graph does not see (test files run
with pytest, commands started as a process) is looked up by hand. It is an
upper bound by names: a gate on the list may reach a unit that does the same
as before for it.

The gates of real-5, import-1 and this part run once, together, on the merge.
So the list is made against track/base at `76f1ae63`, which the three grew
from: 426 changed units in 48 modules, and all 51 gates are reached. Against
import-1's tip `3945d580`, this part's own 139 units in 25 modules reach 50,
all but base-0.

"The standard" below stands for compile.catalog, compile.versions and
repoyaml (versions.yaml read once, the C reader of YAML) and machine.layout
(both keys); "the generator" for gen.{kits, probes, reaches, present,
plant_vitals, reference, reference_demog, reference_socpt, reference_vitals,
verify}, keyed by the version a design names; "the grid" for machine.grid and
machine.layout; "the CSR" for real-5's machine.{build, csr, csrparse,
decisions, nodocument, recordpairs}; "the harness" for import-1's changes of
harness.{task, runs, api}, score.kit and score.rounds.

| Gate | Its checks that reach a change | Through |
| --- | --- | --- |
| std-1 | catalog, public sources, round trip, yamaa check, yamaa run, ARS schema, house standard | the standard |
| catalog-2a, catalog-2b | the same, frozen, migration, backlog, defaults, templates | the standard |
| std-2c1 | the same, layout v0 | the standard, the generator, the grid |
| catalog-4a, catalog-4b, catalog-4c | the same as catalog-2a; review list; stated design | the standard; their list of checks is now shared with catalog-5a |
| catalog-5a | the same, review list, columns without subjects | new |
| gen-1a, gen-1b | identical hashes, CDISC CORE, controlled terms, probes | the generator |
| gen-2a, gen-2b, gen-2c | kits, separation, engines, splits, registry | the generator; coverage by pair in gate2 and gate2c |
| gen-3a, gen-3b | kits, parser, slots, read-back, tiers, anchors, visible probes, summary; store, loop, documents, likeness, held out | the generator, the standard |
| read-1a | hand-made study, separation, parser control, standard alone, planted defects, pilot, kits of gen-2a | the generator, the grid, score.kit |
| read-1b, read-1c | output identity, planning, pilot; hand-made study, parser control, planted defects, parts | the grid, the standard |
| read-2a | kit, skills, task, oracle, output files, canary scan, arm S, arm C, arm R (stub and kept) | the generator, the harness |
| read-2b | unit hashes, person inputs, input sets, allow list, scrambled gold, trace, run record, kept dry run | the generator, the harness |
| read-2c | answer schema, conversion, read back, request, cache, round, replay, failures, ledger, no key | the generator, the harness |
| read-3a | record 2, asks, failures, provenance, repeats, budget, read back, cap, unpriced, plants | the generator, the harness |
| read-1d, read-1e | content check, round record, rounds frozen; layers on kits, end-to-end rows | the generator, the harness |
| exam-1, exam-2 | provenance, seen list, seen column; seeds, not run, refusals, the job | the generator, the harness |
| std-2a | kit, by result, build, decisions, planted defects | machine.byresult (the socket of rows), the grid, edit.loop |
| std-2d | kit, by result, matrix, reproducible | machine.byresult, the grid |
| std-2b, std-3 | rebuild, P1 of the diff; three edits, random edits | the generator, edit.rebuild, edit.loop, the grid |
| real-3, real-5a, real-5b, issue-31 | kit, P2 reproduction, trace, results, grids or efficacy, review, decisions, planted defects | the CSR, the grid, edit.loop (one parser of the review log) |
| real-5 | the same, table tests, tables, CMH | new with this merge |
| real-3a, real-4, issue-39, issue-43 | grids or descriptive, references, method class, texts | the CSR, the grid |
| real-1, real-2 | kit, P2 reproduction, trace, results, method vectors | the kit's manifest (`build.reviews`); the registry's reader |
| real-6, phmpt-1 | reproduce, P1 determinism | specfirst.xpt (import-1), the grid, the standard |
| issue-29 | kit, recompute, export | recompute.generate (real-5) |
| issue-32 | registry, method vectors, survival | the registry's reader |
| import-1 | plants, public files, folder to table | new with this merge; by hand: its checks run test files, and the last builds generated studies through the compiler, the generator and the grids |
| site-1, site-2 | workflow, same bytes, round files, page | the generator, the standard |
| ops-1, repo-1 | pushed tree, hook, planted defects; study data in git | the kit's manifest |
| base-0 | evidence tests | the helper that reads a test report (`gates.junit_problems`, real-5): the weakest reason of the list |

The commands and checks shared by every gate (environment, pins, lint, unit
tests, ASCII) run in each of them. gen-1a and gen-1b do not run side by side:
both wait for the one lock of CDISC CORE.

## Gates

All 51 passed on clean clones of `8010ca27`, on 2026-12-22 and 2026-12-23, each
with 6164 unit tests passed. In the order of their ends (UTC); "Start" is the
start that passed. The last 13, from 12-23 07:21 on, ran with
`SPECFIRST_HOST_DRIVE` set (ADR-034), which spares a call of a Windows
program.

| Gate | Checks | End | Start |
| --- | --- | --- | --- |
| catalog-5a | 20 | 12-22 11:18 | 1 |
| real-5 | 20 | 12-22 11:39 | 1 |
| std-3 | 10 | 12-22 13:25 | 1 |
| std-2a | 11 | 12-22 14:08 | 1 |
| real-3 | 19 | 12-22 14:42 | 1 |
| read-1a | 14 | 12-22 15:32 | 1 |
| gen-2a | 13 | 12-22 15:46 | 1 |
| import-1 | 9 | 12-22 16:18 | 1 |
| gen-1b | 8 | 12-22 18:14 | 1 |
| gen-2c | 12 | 12-22 18:37 | 1 |
| read-1d | 10 | 12-22 19:07 | 1 |
| gen-1a | 8 | 12-22 20:46 | 1 |
| read-1e | 12 | 12-22 21:12 | 1 |
| std-2d | 11 | 12-22 21:23 | 1 |
| real-3a | 16 | 12-22 22:33 | 1 |
| issue-39 | 11 | 12-22 22:51 | 1 |
| read-2a | 19 | 12-22 22:51 | 1 |
| issue-31 | 14 | 12-22 23:41 | 1 |
| gen-2b | 13 | 12-22 23:47 | 1 |
| issue-43 | 15 | 12-23 00:03 | 1 |
| exam-2 | 12 | 12-23 00:16 | 1 |
| std-2b | 9 | 12-23 00:46 | 1 |
| real-5a | 18 | 12-23 00:47 | 1 |
| issue-29 | 12 | 12-23 00:55 | 1 |
| read-3a | 18 | 12-23 01:08 | 1 |
| real-4 | 13 | 12-23 01:38 | 1 |
| real-5b | 19 | 12-23 01:49 | 1 |
| read-2c | 18 | 12-23 01:53 | 1 |
| real-2 | 15 | 12-23 01:58 | 1 |
| catalog-4c | 20 | 12-23 02:54 | 1 |
| read-1b | 10 | 12-23 03:51 | 1 |
| phmpt-1 | 10 | 12-23 03:56 | 1 |
| gen-3b | 20 | 12-23 04:01 | 2 |
| exam-1 | 11 | 12-23 05:00 | 1 |
| real-6 | 10 | 12-23 05:41 | 2 |
| read-1c | 12 | 12-23 06:11 | 1 |
| read-2b | 15 | 12-23 06:13 | 1 |
| real-1 | 11 | 12-23 06:15 | 1 |
| std-2c1 | 19 | 12-23 07:21 | 2 |
| issue-32 | 11 | 12-23 07:22 | 1 |
| gen-3a | 15 | 12-23 07:23 | 3 |
| site-1 | 8 | 12-23 07:48 | 1 |
| repo-1 | 12 | 12-23 08:09 | 1 |
| ops-1 | 8 | 12-23 08:12 | 1 |
| base-0 | 7 | 12-23 09:02 | 1 |
| site-2 | 11 | 12-23 09:02 | 1 |
| catalog-4b | 19 | 12-23 09:06 | 1 |
| catalog-4a | 18 | 12-23 09:06 | 1 |
| catalog-2a | 17 | 12-23 09:39 | 1 |
| std-1 | 12 | 12-23 09:40 | 1 |
| catalog-2b | 17 | 12-23 09:41 | 1 |

Four needed more than one start (times of 2026-12-23):

- gen-3b, 2: the first failed at 02:29Z, on
  `test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed[0]`.
- real-6, 2: the first failed at 03:49Z, on `[0]` and `[1]` of the same test.
- std-2c1, 2: the first failed at 05:14Z, on
  `test_term_to_the_group_during_the_gate_deletes_the_clone_and_frees_the_lock`.
- gen-3a, 3: the first stopped at 02:41Z in its install, before any check,
  since github.com was not resolved. The second failed at 05:09Z, on the two
  cases of real-6, on
  `test_of_two_heavy_jobs_the_second_waits_then_runs[hand-code]` and on
  `test_a_process_left_behind_keeps_neither_the_script_nor_the_lock[False]`.

In the four runs that failed, "unit tests" was the only check that did. The
tests gave right code a fixed time, and the machine was slower than that: up
to four gates ran and, from 03:50Z at the latest, a program outside this
project used all its processors. The rest is in docs/reports/ops-3.md, section
10, and in lesson 297, which come with the merge of track/ops.

## The freeze of version 5

ADR-051, "The freeze of version 5", has the conditions and who approves. The
freeze commit changes:

- standard/versions.yaml: `catalog@5` and `open-default@5` frozen on
  2026-12-23 with their trees; `versions.PINNED` holds the same two:

  | folder | draft, at `8010ca27` | frozen |
  | --- | --- | --- |
  | `standard/catalog@5` | `99d25b26d98a0c41d02b79d47abfbabf1f1ff3fa` | `7e972e8aa1d2cfea7fe834d25006084d126fd873` |
  | `standard/houses/open-default@5` | `088168863c5cc122e43f30fee296d877414284c2` | `e3998353f89d80aecf5c28f5550bb126e568318a` |

- In the two folders only marks (the review's second addendum, S1): the
  READMEs and the comment of catalog.yaml say frozen; the catalog's README
  lists `specfirst gate catalog-5a`; the comment of catalog.yaml says that
  migration.yaml has no line, and where the changes are told; the comment of
  migration.yaml says "were accepted" of the two records, which are done now;
  the change log of house.yaml has the date of the freeze, not of the draft;
  STANDARD.md is rendered with `house.standards_document` once versions.yaml
  says frozen (`specfirst house --write` refuses a frozen version).
- The two trees from both sides: `versions.tree_hash` and git's
  `git write-tree --prefix=<folder>/` of the staged folders give the same.
- standard/BACKLOG.yaml: the four records accepted for version 5 are done.
- tests/unit/test_versions.py: the frozen folders, the pins, and
  `test_version_5_says_it_is_frozen`, which finds the word "draft" in any
  file of the two folders; tests/unit/test_catalog5.py: the records are done.
- The comments of `FIFTH` (specfirst.compile.gate) and of
  standard/provenance/catalog@5.yaml, and the line of CHANGELOG.md.

The gate catalog-5a on clean clones of the freeze commit `58dd6488`
(2026-12-23, `SPECFIRST_HOST_DRIVE` set):

- The first run failed at 07:01:48Z, on `[0]` and `[1]` of
  `test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed`, for
  the cause above; the other 19 checks passed.
- The second passed at 08:14:37Z: 20 of 20 checks, 6165 unit tests passed,
  one more than on `8010ca27` (`test_version_5_says_it_is_frozen`). From its
  log (cut: "frozen as" and the same tree again; why a vector was refused,
  which is as above):

```
catalog@5: frozen 2026-12-23, tree 7e972e8aa1d2cfea7fe834d25006084d126fd873
open-default@5: frozen 2026-12-23, tree e3998353f89d80aecf5c28f5550bb126e568318a
  the last arm is gone: 10 vectors, 9 built, 1 refused; 36 tables, 35 with a column of (N=0), 0 differ, 1 known cell
  the first arm is gone: 10 vectors, 10 built, 0 refused; 40 tables, 34 with a column of (N=0), 0 differ
  the control alone is left: 10 vectors, 9 built, 1 refused; 36 tables, 36 with a column of (N=0), 0 differ
  the last arm is never dosed: 10 vectors, 9 built, 1 refused; 36 tables, 29 with a column of (N=0), 0 differ
  planted, tfl-ae-summary without the key 'subjects': found
  planted, tfl-ae-soc-pt without the key 'subjects': found
  planted, tfl-demographics without the key 'subjects': found
  planted, tfl-vitals-by-visit without the key 'subjects': found
columns without subjects: 0 problems
```

## Not covered

- The R engine on a column without subjects: the check builds with Python
  (the rule is one of the display).
- "columns without subjects" checks change c alone, and not that the rule is
  keyed on N rather than on a denominator. That and changes a, b and d are
  held by unit tests, which the gate runs; the coverage by pair on kits of
  version 5 comes with part catalog-5d (second addendum, T6).
- P2 beside a half (above), and SME-131, SME-132, SME-134 and SME-135, which
  wait for a clinical SME.
