# gen-f8b The limits of the plants and the demographics column of a split arm (base's follow-up of gen-f8): report

Branch: `track/gen`, from `main` 3096574 (the merge of gen-f8). The change is
7c532b6. Line numbers of src/ are those of 7c532b6 unless a line says
otherwise. The scripts of this report lay in the executor's scratch folder
outside every checkout (here `$F`), as in docs/reports/gen-f8.md; `$F/f8b`
is `git archive 7c532b6`, unpacked.

## The follow-up

Base accepted gen-f8 and gave the gen track three follow-ups, as a second
set of commits after gen-f8 landed, and approved the plan on 2026-12-15:

1. The three limits of the plants raise KitError with their reason, not
   RuntimeError, so a caller that catches KitError can skip the kit instead
   of crashing. Tests first. Approved as planned: `PlantLimit(KitError)` in
   `specfirst.gen.errors`, `kits.KitError` the same class, raised at the
   three limits only.
2. `plant_demog.table`'s assumption of one column an arm fails loudly, not
   silently: "a silent wrong plant is worse than a refused kit". Choice A,
   approved on the condition that no byte of gen-f8's corpus changes: a
   split arm takes the column `decisions.column_label` names when the arm
   stands in it, and raises PlantLimit naming the arm, its columns with
   counts and the named label otherwise. Both tests first; the recheck of
   seed 152 before the compare.
3. The limits are not fixed. Base's word changed from standard/BACKLOG.yaml
   (which holds what a version of the standard accepts) to docs/state/gen.md,
   "Known limits of the plants": the rates and seeds of gen-f8's sweep, the
   class they raise, and that no seed of a gate meets one.

Gates: gen-2c, gen-1b and gen-2a on clean clones, the byte compare of the
199 studies, A5, ASCII, ruff, lessons, pushcheck, and a fresh review.

## Item 1: the limits raise PlantLimit, a KitError

- New module src/specfirst/gen/errors.py: `KitError(RuntimeError)`, moved
  from kits.py, which imports it (`from specfirst.gen.errors import
  KitError`), so `kits.KitError` is the same class and every `except
  kits.KitError` is as it was; and `PlantLimit(KitError)`.
- Raised at the three limits only, each with its text unchanged:
  plant_demog.py:1677 (`statistic_at_rounding_half`: no column of the
  demographics table can carry a mean age at a rounding half), 571 (`_fit`:
  no weight up to the cap and height give a body mass index in the
  interval), plant_socpt.py:624 (`category_with_zero_count`: no term can be
  shown with a column of zero). The other RuntimeErrors of the plants stay:
  invariants, and refusals of the same kind that the sweep did not meet
  (for example `plant_vitals._rounding_half` and `plant_socpt._rounding_half`;
  docs/state/gen.md, "Known limits of the plants").

Why no kit written before changes. PlantLimit is still a RuntimeError, so
every handler of RuntimeError or Exception behaves as before: in the gen
package the two of `plant_socpt.counts_of` around `spared_column` (which
raises none of the three), `plant_socpt._counts_with` and
`present._rounding_half` on the check side (around `counts_of` and
`spared_column`, which call none of the three), gate2c's skip of a value the
reference cannot take, and `kits.generate`'s removal of the folder; outside
it, the exam job and gates.py catch Exception (the exam job writes kits of
the slice, which reach no plant of m1). The handlers of KitError that could
now meet a limit: `kits.m1_design` catches KitError around `sample_design` only, which
plants nothing, so a limit inside `fisher_walk` (its in-memory plant) still
ends the kit and no seed is drawn into another design; `kits.generate`
removes the folder on any exception, as before; the child of
`generate_apart` now prints `cannot write the kit: <reason>` instead of a
traceback, and its parent raises KitError either way. The other handlers of
`kits.KitError` are gen/command.py:269 (`specfirst gen kit|kits`, in the
same process, kits of the slice only) and the callers of `generate_apart`,
gen/gate2.py:97, 127 and 151, gen/gate2c.py:185, gen/layoutcheck.py:136 and
score/gate.py:397, whose KitError came from the parent before too; only the
tail of its text changes, and the two that read the text (gate2.py:153,
gate2c.py:187) never read the text of a limit. The `except Exception` of
exam/command.py:121, progress.py:190 and 243 and score/kit.py:709 and the
BaseException handlers of resources.py:905 and 958 reach no plant, and the
`except RuntimeError` of tests/unit/test_gen_plant_vitals.py:82 still takes
a PlantLimit. Each of these callers reports the failure; none skips the kit
and goes on today, so "can skip" is what the class allows. So only the way a
limit ends a kit changes; a kit that was written meets none of them.

## Item 2: the column of a split arm in the demographics table

`plant_demog.table` mapped an arm to the column of its first own subject
(DM.ARMCD = DM.ACTARMCD = the arm), `arms.setdefault(ARMCD, group)`
(plant_demog.py:161-162 of 3096574, review pass 1 of gen-f8, E7), and used
the map in three places (lines 465, 1772 and 2081 of 7c532b6, the last
through `_Hold.arms`, line 1981). Where the arm's subjects stand in two columns
(only first_exposure_other_treatment does that, under the view safety, by
actual treatment, from the first exposure record; docs/reports/gen-f8.md,
"The cause"), the map takes whichever column its first subject is in.

Now `table(tables, view, design)` counts each arm's own subjects by column;
an arm in one column keeps it; an arm in more than one takes the column
`decisions.column_label(design, view, arm)` names (`_arm_column`), as
plant_socpt does since gen-f8; and an arm that does not stand in that column
raises PlantLimit naming the arm, its columns with counts and the named
label. Its ten callers in plant_demog.py and six calls in the tests pass the
design they have.

### Where the map met a split arm (before the change)

`$F/demog_split.py` wraps `plant_demog.table` during the planting of both
datasets of each study (`study.simulate`) on the tree of gen-f8 (4e0c4ee)
and prints, per study, the distinct (dataset, arm, columns with counts, the
map's column, `column_label`) of the calls that met a split arm, and how many
of them had a map other than `column_label`. Over the 20 studies of m1 of the
gates (gen-1b-1 to gen-1b-10 by `gate.decided`, `kit_seed("gen-2c", 1..10)`),
base's seed and the 160 seeds of gen-f8's sweep (the gate gen-1a's studies
are of the slice, without a demographics table). The eight m1 kits
`kit_seed("gen-1b", 1..8)` of the corpus were not run. The first run left
three seeds (43, 75, 152) with a KeyError of the script itself: its wrapper
also ran during the in-memory plants of `kits.m1_design` (`_in_memory`,
kits.py:405, for `fisher_walk` and `fisher_variants`) and looked the arm up
in the design of the study before. `$F/demog_split2.py` records nothing in
those plants; it ran again on 43 and 75, and on 152 (base's ask: before the
compare; run without a slot, 10.7 s, after its job had waited for one and
was cancelled).
`$F/demog_summary.py` merges the three outputs, a later line of a study
replacing an earlier one:

```text
$ python -m specfirst.resources hold f8-demog -- python $F/demog_split.py \
    --raw verify-f8-seed:1 gate=gen-1b-1,...,gen-1b-10 gen-2c:1,...,10 f8-sweep:1,...,160 > $F/demog.out
$ grep KeyError $F/demog.out
f8-sweep 43 kit: FAIL-design KeyError: 'ZQR10' at 75
f8-sweep 75 kit: FAIL-design KeyError: 'TNB5' at 75
f8-sweep 152 kit: FAIL-design KeyError: 'MVK5' at 75
$ python -m specfirst.resources hold f8-demog2 -- python $F/demog_split2.py f8-sweep:43,75 > $F/demog2.out
$ python $F/demog_split2.py f8-sweep:152 > $F/d152.out
$ tail -n 1 $F/d152.out
f8-sweep 152 kit: ok study=SF5SEYWW demog=('randomized', 'actual', 'same_as_planned') splits=0 wrong=0  10.7s
$ python $F/demog_summary.py $F/demog.out $F/demog2.out $F/d152.out
verify-f8-seed 1 raw demog=('safety', 'actual', 'first_ex_treatment') splits 4 wrong 0
f8-sweep 43 kit demog=('safety', 'actual', 'first_ex_treatment') splits 9 wrong 0
f8-sweep 61 kit demog=('safety', 'actual', 'first_ex_treatment') splits 20 wrong 0
f8-sweep 63 kit demog=('safety', 'actual', 'first_ex_treatment') splits 5 wrong 0
f8-sweep 75 kit demog=('safety', 'actual', 'first_ex_treatment') splits 6 wrong 0
f8-sweep 95 kit demog=('safety', 'actual', 'first_ex_treatment') splits 5 wrong 0
f8-sweep 148 kit demog=('safety', 'actual', 'first_ex_treatment') splits 5 wrong 0
181 {'ok': 165, 'wrong': 0, 'with splits': 7, 'fail: FAIL RuntimeError': 7, 'fail: FAIL-design RuntimeError': 9}
```

In the plants watched, the study's own plant of each dataset: no study of a
gate splits an arm; seven studies do, all on the view safety, by actual
treatment, from the first exposure record; in every call the map already
named the column `column_label` names. The 16 failures are the limits of
item 1.

What was not watched. The script's KeyError is raised only where an arm is
split, so seeds 43, 75 and 152 met a split arm in an in-memory plant of
`kits.m1_design`. The study of seed 152 is on the view randomized and splits
none, so what it met lay in the plant of a design m1_design passed over
(`fisher_variants` plants nothing of its own: it reads the plant of the
kit's own vector, kits.py:479, with the memo of kits.py:434). Whether the
map there named another column than `column_label` was not recorded, and
neither run watched those plants with the right design, nor the eight kits
of gen-1b. There the
new rule could change a map, and with it which design a kit gets, or refuse.
The byte compare below covers all of them on the bytes: a changed design or
a refusal would show as another hash or a new failure.

### The silent wrong map, on the tree before

`$F/wrongmap.py`, on the tree before the change, takes the visible SDTM of
base's seed and gives the first own subject of the arm of the highest dose,
in the order of the table, a first exposure record of placebo:

```text
$ python $F/wrongmap.py
module src/specfirst/gen/plant_demog.py
column_label MVK-530
as planted {'MVK-530': 63, 'PLACEBO': 1} first: MVK-530 table.arms[high]: MVK-530
first subject moved {'PLACEBO': 2, 'MVK-530': 62} first: PLACEBO table.arms[high]: PLACEBO
```

The arm of 64 subjects, 62 of them in the drug's column, was mapped to the
placebo column without a word.

## The tests that fail first

- tests/unit/test_gen_plant_limits.py: `kits.generate(..., with_r=False,
  scope="m1")` on `kit_seed("f8-sweep", n)` for 17 (body mass index), 159
  (mean age at a half) and 100 (zero count) raises KitError with the
  plant's reason, a PlantLimit, and leaves no folder; and `kits.KitError is
  errors.KitError`, PlantLimit a KitError and a RuntimeError. Seeds 17 and
  100 meet their limit inside `kits.m1_design`, before the folder exists
  (KITERROR-design in the byte compare); seed 159 meets it in
  `study.generate`, after the folder is made, so the folder check bites on
  159 (planted defect pE).
- tests/unit/test_gen_plant_demog.py, at the end, on base's seed:
  `test_f8_the_demographics_table_is_by_first_exposure` (the case holds;
  passes on either tree); `test_a_split_arm_takes_the_column_the_table_names_it_by`
  (the constructed case above: the arm's column is `column_label`'s, not its
  first subject's); `test_a_split_arm_not_in_the_named_column_is_refused`
  (with `column_label` patched to a name the arm is not in, PlantLimit names
  the arm, "NO SUCH COLUMN" and each column with its count).

On the tree before (the checkout at c9860cd, whose src is that of 3096574,
with the new tests in):

```text
$ python -m pytest tests/unit/test_gen_plant_limits.py tests/unit/test_gen_plant_demog.py::test_f8_the_demographics_table_is_by_first_exposure \
    tests/unit/test_gen_plant_demog.py::test_a_split_arm_takes_the_column_the_table_names_it_by \
    tests/unit/test_gen_plant_demog.py::test_a_split_arm_not_in_the_named_column_is_refused -q --tb=line -p no:cacheprovider
src/specfirst/gen/plant_socpt.py:624: RuntimeError: probe category_with_zero_count: no term can be shown with a column of zero
E   ImportError: cannot import name 'errors' from 'specfirst.gen' (src/specfirst/gen/__init__.py)
E   TypeError: table() takes 2 positional arguments but 3 were given
...
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[bmi]
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[rounding-half]
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[zero]
FAILED tests/unit/test_gen_plant_limits.py::test_the_error_of_a_kit_is_one_class
FAILED tests/unit/test_gen_plant_demog.py::test_a_split_arm_takes_the_column_the_table_names_it_by
FAILED tests/unit/test_gen_plant_demog.py::test_a_split_arm_not_in_the_named_column_is_refused
6 failed, 1 passed in 16.47s
```

The tests of item 1 fail because the plants raise a RuntimeError that
`pytest.raises(kits.KitError)` does not take. Those of item 2 fail on the
signature, which says nothing of the map; the map's own failure is the run
of `wrongmap.py` above, and the planted defects below hold the tests to it.

After the change (7c532b6):

```text
$ ruff check src tests
All checks passed!
$ python -m pytest (the same seven) -q --tb=short -p no:cacheprovider
.......                                                                  [100%]
7 passed in 19.81s
$ python -m pytest tests/unit/test_gen_plant_demog.py tests/unit/test_gen_parts.py tests/unit/test_gen_plant_socpt.py \
    tests/unit/test_gen_plant_limits.py tests/unit/test_gen_kits.py tests/unit/test_gen_probes.py -q --tb=short -p no:cacheprovider
199 passed in 1024.54s (0:17:04)
```

The pytest runs of this report ran in WSL without a heavy slot, one process
each: the seven tests on either tree (about 20 s), the six files above (17
minutes), the planted defects pA to pE below (about 20 s each), and A5 (17 s);
so did `$F/wrongmap.py` above and the seed-152 recheck (10.7 s). The
demographics watcher, the byte
compare and the gates took a slot (`specfirst.resources hold`,
`scripts/clean_clone_gate.sh`).

### Planted defects (R5)

Three trees `git archive 7c532b6`, each with one defect, the seven tests run
inside each:

- `$F/pA`: the first subject's column again (`if len(counts) >= 1: return
  next(iter(counts))` in `_arm_column`);
- `$F/pB`: the named column without the check that the arm stands in it
  (`if True: return named`);
- `$F/pC`: `class PlantLimit(RuntimeError)`, not a KitError.

```text
$ for d in pA pB pC; do (cd $F/$d && SPECFIRST_ROOT=$F/$d PYTHONPATH=$F/$d/src python -m pytest (the seven) -q --tb=line); done
== pA
E   AssertionError: assert 'PLACEBO' == 'MVK-530'
pA/tests/unit/test_gen_plant_demog.py:407: AssertionError: assert 'PLACEBO' == 'MVK-530'
E   Failed: DID NOT RAISE PlantLimit
FAILED tests/unit/test_gen_plant_demog.py::test_a_split_arm_takes_the_column_the_table_names_it_by
FAILED tests/unit/test_gen_plant_demog.py::test_a_split_arm_not_in_the_named_column_is_refused
2 failed, 5 passed in 31.08s
== pB
E   Failed: DID NOT RAISE PlantLimit
FAILED tests/unit/test_gen_plant_demog.py::test_a_split_arm_not_in_the_named_column_is_refused
1 failed, 6 passed in 18.00s
== pC
E   specfirst.gen.errors.PlantLimit: no weight up to 104.4 kg and height give a body mass index in [(45.4955, 45.4995), (47.4955, 47.4995), (49.4955, 49.4995)]
E   specfirst.gen.errors.PlantLimit: probe statistic_at_rounding_half: no column of the demographics table (randomized set by actual; the summary of adverse events: efficacy by actual) can carry a mean age at a rounding half: Acti
E   specfirst.gen.errors.PlantLimit: probe category_with_zero_count: no term can be shown with a column of zero
E   AssertionError: assert False
pC/tests/unit/test_gen_plant_limits.py:36: AssertionError: assert False
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[bmi]
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[rounding-half]
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[zero]
FAILED tests/unit/test_gen_plant_limits.py::test_the_error_of_a_kit_is_one_class
4 failed, 3 passed in 16.71s
```

pA and pB stop at "DID NOT RAISE", so the text of the refusal and the
folder check had not yet failed a run (review pass 1, finding 3). Two more
trees, the same way (each run without a slot, about 20 s):

- `$F/pD`: the refusal without the counts (`f"{label}"` for
  `f"{label} ({count})"` in `_arm_column`);
- `$F/pE`: no `shutil.rmtree(out, ignore_errors=True)` in the `except` of
  `kits.generate`.

```text
$ for d in pD pE; do (cd $F/$d && SPECFIRST_ROOT=$F/$d PYTHONPATH=$F/$d/src python -m pytest (the seven) -q --tb=line); done
== pD
E   AssertionError: the subjects of the arm MVK200 stand in the columns MVK-530, PLACEBO of the demographics table, none of them the column the table names it by (NO SUCH COLUMN)
    assert False
pD/tests/unit/test_gen_plant_demog.py:422: AssertionError: the subjects of the arm MVK200 stand in the columns MVK-530, PLACEBO of the demographics table, none of them the column the table names it by (NO SUCH COLUMN)
FAILED tests/unit/test_gen_plant_demog.py::test_a_split_arm_not_in_the_named_column_is_refused
1 failed, 6 passed in 19.98s
== pE
E   AssertionError: assert not True
pE/tests/unit/test_gen_plant_limits.py:29: AssertionError: assert not True
FAILED tests/unit/test_gen_plant_limits.py::test_a_limit_of_a_plant_is_a_kit_error_with_its_reason[rounding-half]
1 failed, 6 passed in 20.19s
```

pE fails on seed 159 only, the limit met after the folder is made; 17 and
100 end the kit before it exists.

## Item 3: the limits in the state note

docs/state/gen.md, "Known limits of the plants": the three limits the sweep
of gen-f8 met, by function and line at 7c532b6, the seeds of
`kit_seed("f8-sweep", n)` that meet each (8, 7 and 1; 16 of 160, 10.0%,
after gen-f8's fix; 15 before), the class they raise, that no seed of a gate
meets one, that refusals of the same kind elsewhere stay RuntimeError, and
the refusal of item 2, which no study of the corpus meets (each of the 199
ends as before, "The byte compare"). standard/BACKLOG.yaml does not change.

## The byte compare

Base's condition for item 2: no byte of gen-f8's corpus changes. The corpus
is the 199 studies of gen-f8 (docs/reports/gen-f8.md, "The sweep"):
the gates' studies (gen-1a-1..10 and gen-1b-1..10 by `gate.decided`,
`kit_seed("gen-2c", 1..10)`, `kit_seed("gen-1b", 1..8)`), the 160 seeds of
the sweep and base's seed. `$F/hashsweep.py` (gen-f8's script) runs
`kits.m1_design`, so the in-memory plants of item 2's "What was not watched"
too, and `study.generate` without R or CORE for each, and prints the SHA-256
over every file of the study folder. The run before is gen-f8's at 4e0c4ee
(`$F/after.out`); src/specfirst/gen is the same at 4e0c4ee and 3096574
(`git diff --stat 4e0c4ee 3096574 -- src/specfirst/gen` is empty). The run
after is at 7c532b6 (`$F/f8b`):

```text
$ (cd $F/f8b && SPECFIRST_ROOT=$F/f8b PYTHONPATH=$F/f8b/src python -m specfirst.resources hold f8b-after -- \
    python $F/hashsweep.py gate=gen-1a-1,...,gen-1a-10 gate=gen-1b-1,...,gen-1b-10 gen-2c:1,...,10 gen-1b:1,...,8 \
    f8-sweep:1,...,160 --raw verify-f8-seed:1 > $F/after_b.out)
$ python $F/compare.py $F/after.out $F/after_b.out \
    | sed -E 's/\| before: ([A-Za-z-]+( [A-Za-z]+:)?)[^|]*\| after: ([A-Za-z-]+( [A-Za-z]+:)?).*/| before: \1 | after: \3/'
base 199 studies, after 199; in both 199
FAILS BOTH ('f8-sweep', '10', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '100', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '113', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '130', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '141', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '143', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '159', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '17', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '20', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '3', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '66', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '82', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '85', 'kit') | before: FAIL RuntimeError: | after: FAIL PlantLimit:
FAILS BOTH ('f8-sweep', '90', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '92', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
FAILS BOTH ('f8-sweep', '96', 'kit') | before: FAIL-design RuntimeError: | after: KITERROR-design
fails both: 16
ok, same bytes: 183
$ python $F/reasons.py $F/after.out $F/after_b.out
failing before 16, after 16, same reason text 16
classes after: ['FAIL PlantLimit:', 'KITERROR-design']
```

Every study written before is written again with the same bytes (183: the
178 of gen-f8's compare and the 5 its fix wrote); no study changes from
written to failed or back. The 16 that fail fail at the same limit with the
same reason (`$F/reasons.py` compares the text as the sweep prints it, its
first 160 characters, without the class and the place), now as a PlantLimit:
in `study.generate` (FAIL PlantLimit) or inside `kits.m1_design`
(KITERROR-design: hashsweep.py names a KitError of m1_design so; before, the
RuntimeError went through). Seeds 43, 75 and 152 and the eight kits of
gen-1b, which item 2's watcher did not cover in full, are among the 183. So
base's condition holds: no byte of the corpus changes.

## Gates

On clean clones at 7c532b6 (`scripts/clean_clone_gate.sh <wp> "" 7c532b6`),
the three gates of base's list: gen-2c (the kits of m1), gen-1b (the studies
of m1) and gen-2a (the kits of the slice). Each log is the clone's
build/gates/<wp>/gate.log, copied to docs/reports/gen-f8b.<wp>.7c532b6.gate.log.
The first runs of gen-2c and gen-2a stopped when the Claude app restarted for
an update at about 11:27Z (base's word: every heavy job of the machine
stopped and the clean clones were deleted; WSL was not restarted). Both ran
again from the start on fresh clones, two jobs at a time under base's rule,
and their logs are those of the second runs. gen-1b's run had ended before
the restart. An earlier gen-2a that still waited for a slot was cancelled
under base's rule of two heavy jobs at a time and queued again later.

```text
$ scripts/clean_clone_gate.sh gen-2c "" 7c532b6
PASS  environment          0.7 s
PASS  pins                 2.9 s
PASS  lint                 0.2 s
PASS  registry             0.1 s
PASS  unit tests        3941.6 s
PASS  method vectors      27.7 s
PASS  kits              4102.1 s
PASS  separation         114.9 s
PASS  engines              4.5 s
PASS  splits               2.4 s
PASS  cache untouched      0.8 s
PASS  ASCII                0.3 s
GATE gen-2c: PASS
clean clone gate gen-2c: PASS (clone: /tmp/specfirst-clean-5mikBZ/specfirst)
$ scripts/clean_clone_gate.sh gen-1b "" 7c532b6
PASS  environment          0.8 s
PASS  lint                 0.2 s
PASS  unit tests        4782.7 s
PASS  identical hashes    321.8 s
PASS  CDISC CORE        2650.6 s
PASS  controlled terms      2.8 s
PASS  probes              33.5 s
PASS  ASCII                0.4 s
GATE gen-1b: PASS
clean clone gate gen-1b: PASS (clone: /tmp/specfirst-clean-naJK4p/specfirst)
$ scripts/clean_clone_gate.sh gen-2a "" 7c532b6
PASS  environment          0.6 s
PASS  pins                 1.7 s
PASS  lint                 0.1 s
PASS  registry             0.1 s
PASS  unit tests        3921.4 s
PASS  method vectors      34.1 s
PASS  pilot tests        108.7 s
PASS  kits               517.5 s
PASS  separation         106.6 s
PASS  engines              0.1 s
PASS  splits               1.8 s
PASS  cache untouched      0.7 s
PASS  ASCII                0.3 s
GATE gen-2a: PASS
clean clone gate gen-2a: PASS (clone: /tmp/specfirst-clean-bXKVOI/specfirst)
```

The unit tests of each run: 4315 passed, 109 deselected (all three; the new
tests of items 1 and 2 among them). gen-2c's kits: "10 kits of the set
'gen-2c', scope m1: P1 to P4 hold for every kit", and its separation: 0 holes
in the matrix of 10 kits; gen-2a's kits: "10 kits of the set 'gen-2a': P1 to
P4 hold for every kit", and its separation: 0 holes.

The light checks on the working tree at 7c532b6 with this report, the review,
the three logs, docs/state/gen.md and lesson 234 (origin/main is 3096574):

```text
$ SPECFIRST_STRICT=1 python -m pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
compared 373 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 16.79s
$ python -m specfirst.asciicheck
ASCII check: 2099 files checked, 0 with non-ASCII bytes
$ python -m ruff check .
All checks passed!
$ python -m specfirst.lessons --against origin/main
lessons: 234 rows, numbered 1 to 234, and none of the new ones is on origin/main
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 1 commit, 7 files, 189 lines scanned; 0 findings
$ specfirst pushcheck files docs/lessons.md docs/state/gen.md docs/reports/gen-f8b.md docs/reports/gen-f8b.review.md docs/reports/gen-f8b.gen-1b.7c532b6.gate.log docs/reports/gen-f8b.gen-2c.7c532b6.gate.log docs/reports/gen-f8b.gen-2a.7c532b6.gate.log
pushcheck: the named files: 0 commits, 7 files, 3574 lines scanned; 0 findings
```

The commit of these documents is scanned again by `specfirst pushcheck
commits origin/main..HEAD` and by the pre-push hook before the push.

## Verdict

The three follow-ups of gen-f8 are done as base approved them. Item 1: the
three limits of the plants of m1 that gen-f8's sweep met raise PlantLimit, a
KitError (src/specfirst/gen/errors.py; `kits.KitError` is the same class),
with their texts unchanged; every other error of the plants stays as it was.
Item 2, choice A: `plant_demog.table` gives an arm whose subjects stand in more
than one column the column `decisions.column_label` names when the arm stands
in it, and raises PlantLimit naming the arm, its columns with counts and the
named label otherwise. Item 3: the limits are recorded in docs/state/gen.md,
"Known limits of the plants" (16 of 160 seeds, 10.0%; no seed of a gate meets
one); standard/BACKLOG.yaml does not change. Six of the seven new tests fail
on the tree before the change (the seventh, the F8 case, passes on either),
and each of the five planted defects pA to pE fails at least one of them.
Base's condition holds: of gen-f8's 199 studies, the 183 written before are
written again with the same bytes, and the 16 others fail at the same limit
with the same reason, now as PlantLimit. Gates gen-2c, gen-1b and gen-2a pass
on clean clones of 7c532b6; A5, ASCII, ruff, lessons and pushcheck hold. The
targeted pytest runs, `wrongmap.py` and the seed-152 recheck ran without a
heavy slot ("The tests that fail first"). Review: docs/reports/gen-f8b.review.md,
signed in pass 3; its wording findings 14 to 16 are fixed in this text and in
docs/state/gen.md.
