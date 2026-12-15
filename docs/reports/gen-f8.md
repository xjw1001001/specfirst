# gen-f8 The arm of the highest dose in two columns (base's finding F8): report

Branch: `track/gen`, on main cbe417c (merge 25e168e). The fix is 974bab8, its
sharper tests 4e0c4ee (review pass 1, E4). Line numbers of src/ are those of
25e168e, the tree before the fix, unless a line says otherwise.

## The finding

Base, 2026-12-14: a verification session ran `kits.generate(scope="m1")` on
main 9c0066e with a seed of its own (the text "verify-f8-seed", number 1).
It stopped with a KeyError on an arm code at `now.counts.of_arm[arm]` in
src/specfirst/gen/plant_socpt.py (line 262 or 545), on the arm of the highest
dose; the kits of the gate seed of gen-2c (`kit_seed("gen-2c", n)`) are
written. Asks: (1) reproduce with that seed and with a sweep of seeds, (2)
find the cause, (3) a test that fails first, (4) a fix on the plant side or a
refusal of the design with a clear reason. Spend 0. The plan goes to base
first if the fix changes a kit's bytes of the gate seeds.

The scripts of this report lay in a scratch folder of the executor outside
every checkout (here `$F`); they read the checkout given by SPECFIRST_ROOT
and import the source tree given by PYTHONPATH. `$F/base` is `git archive
25e168e` (the tree before the fix), unpacked.

## Reproduction

`$F/repro.py SEED N` runs `kits.m1_design` and `study.generate` (no R, no
CORE) for the seed `kit_seed(SEED, N)`, as `gate2.write_all` names a kit of a
set; `--raw` takes the text itself as the seed, as base's session did.

```text
$ cd /mnt/d/trial_work/specfirst-gen && . scripts/env.sh
$ python $F/repro.py verify-f8-seed 1
verify-f8-seed 1 kit_seed: ok study=SFVDANYS drawn=0 redrawn=0 12.3s
$ python $F/repro.py --raw verify-f8-seed 1
verify-f8-seed 1 raw: KEYERROR KeyError('MVK200') at study.py:222; study.py:122; probes.py:1289; plant_socpt.py:262 arms=['MVK200', 'MVK100', 'MVK50', 'PBO'] dose_order=['PBO', 'MVK50', 'MVK100', 'MVK200'] study=SFFJWFT5 drawn=0 redrawn=0 5.9s
```

## The cause

`$F/diag.py` wraps `probes.spared_column` and prints, at its first failure on
the arm of the highest dose, the view of the table and the arms of DM:

```text
$ python $F/diag.py verify-f8-seed 1
arms [('MVK200', 'High Dose', 200), ('MVK100', 'Medium Dose', 100), ('MVK50', 'Low Dose', 50), ('PBO', 'Placebo', 0)]
dose_order ['PBO', 'MVK50', 'MVK100', 'MVK200']
archetype PG-FIX
  tfl.population {'rule': 'safety'}
  pop.safety.grouping {'rule': 'actual'}
  pop.safety.rule {'rule': 'randomized_and_dosed'}
  pop.randomized.rule {'rule': 'randomized_with_postbaseline', 'test': 'SYSBP'}
  pop.efficacy.rule None
  tfl.columns.total {'rule': 'none'}
  tfl.columns.order None
  DM rows 236 people 236
  ARMCD x ACTARMCD Counter({('MVK100', 'MVK100'): 59, ('MVK200', 'MVK200'): 56, ('MVK50', 'MVK50'): 54, ('PBO', 'PBO'): 48, (None, None): 18, (None, 'MVK200'): 1})
  own 56 planned Counter({'High Dose': 56}) actual Counter({'MVK-530': 55, 'PLACEBO': 1})
  flags Counter({(True, True, False): 56})
  error: the subjects of the arm MVK200 stand in 2 columns under these decisions: ['MVK-530', 'PLACEBO']
FAILED KeyError 'MVK200'
```

The table of organ classes and terms of this kit is on the safety set,
grouped by actual treatment, and its actual treatment is that of the first
exposure record (`trt.actual.source` first_ex_treatment). The probe
`first_exposure_other_treatment` (`probes._first_other`) gives one subject of
an active arm, drawn by `p.rng.child(probe, "arm").choice(p.active)`, a first
exposure record of placebo; DM.ARMCD and DM.ACTARMCD stay its arm. By the
first exposure that subject stands in the placebo column. In this kit's
visible dataset the draw is the arm of the highest dose, MVK200, so the 56
subjects planned for and dosed with MVK200 stand in two columns, `MVK-530`
(55; by the first exposure the three active arms share the name of the drug,
as the note of `tfl.columns.arms` in `probes.REACHES` says) and `PLACEBO`
(1). `probes.spared_column` refuses such an arm (RuntimeError, probes.py:1000);
`plant_socpt.counts_of` leaves an arm it refuses out of `of_arm` (line 97,
`continue`); and every recipe of plant_socpt reads `of_arm` at the arm of the
highest dose (lines 262 `_at_threshold`, the first of RECIPES; 545
`_rounding_half`; 311, 369, 447, 490, 592; `sort_column`, line 131, too), so
the first recipe planted stops with the KeyError.

The slice's recipes, `first_exposure_other_treatment` among them, are planted
before the recipes of the families (`probes.plant` plants in the order of
`all_recipes`, probes.py:1295 and 1184-1199 of 974bab8), so the probe's
subject is always there when the recipes of plant_socpt run. Each dataset
draws the arm with its own stream: the twin of this kit draws MVK50 (review
pass 1, check C3, with its command: "twin: moved subjects
[('SFFJWFT5-106-006', 'MVK50', 'MVK50')]"; the first run of the tests below,
on the twin, failed for that reason before they were moved to the visible
dataset); and `kits.m1_design` plants a study in memory for its
check of Fisher's bound (`fisher_walk`, `_in_memory`, `study.simulate`), so
the KeyError comes out of `study.generate` or out of `kits.m1_design`. The
other arms are not read: `of_arm` is read only at the arm of the highest
dose and at the spared arm (placebo, `_spared_label`, with `.get`), and the
probe draws an active arm only.

Only this case splits an arm here (review pass 1, E2): a subject stands in a
column by DM.ARM or the map of ARMCD (one value an ARMCD), by DM.ACTARM (one
value an ACTARMCD), by the planned value, or by EXTRT of its first exposure
record (reference.py:300-321); only `_first_other` gives an exposure record
the treatment of another arm, and `_actual_differs` changes DM.ACTARMCD too,
so its subject is not one of the arm's own. A kit meets it when the view of
the table has the safety set, the grouping by actual treatment and the first
exposure record as actual treatment, and in one dataset at least the probe is
chosen (the visible dataset takes about half the probes, study.py:118-121)
and draws the arm of the highest dose. How often a seed does is in "The
sweep".

## The test that fails first

Four tests at the end of tests/unit/test_gen_plant_socpt.py, on the design
and vector of the seed "verify-f8-seed", number 1 (`kits.m1_design`, as base's
session drew them); the first holds the case and passes on either tree, the
other three fail before the fix:

- `test_f8_is_a_table_by_first_exposure`: the view of the table is the safety
  set, by actual treatment, from the first exposure record (the case holds);
- `test_f8_both_datasets_are_planted_and_every_record_is_found`: the subject
  of first_exposure_other_treatment of the visible dataset is in the arm of
  the highest dose; both datasets are planted (`study.simulate`), the twin
  carries every recipe of plant_socpt, and `present.find` finds every record
  of the table in the SDTM of its dataset;
- `test_f8_the_column_of_the_highest_dose_is_the_one_the_table_names_it_by`:
  on the visible SDTM `probes.spared_column` alone still refuses the arm
  ("stand in 2 columns"); `counts_of` gives it the column
  `decisions.column_label` names, which holds no subject of the probe; the
  probe's subjects stand in the column of the spared arm; and the other
  active arms, found without `column_label`, stand in that same column;
- `test_f8_a_named_column_is_taken_only_where_the_arm_stands_in_it` (4e0c4ee,
  review pass 1, E4): on the visible SDTM `named` given the placebo column
  gives the placebo column, a name that is no column of the arm is refused,
  and on the twin, where the arm stands in one column, `named` changes
  nothing.

On the tree before the fix (`$F/unfixed`: `git archive 25e168e` with the new
test file copied in; pyproject's `pythonpath = ["src", "tests"]` puts a
checkout's own src first, so the tests run inside the copy):

```text
$ cd $F/unfixed && SPECFIRST_ROOT=$F/unfixed PYTHONPATH=$F/unfixed/src \
    python -m pytest tests/unit/test_gen_plant_socpt.py -k f8 -q --tb=line -p no:cacheprovider
E   KeyError: 'MVK200'
_ ERROR at setup of test_f8_a_named_column_is_taken_only_where_the_arm_stands_in_it _
E   KeyError: 'MVK200'
=========================== short test summary info ============================
ERROR tests/unit/test_gen_plant_socpt.py::test_f8_both_datasets_are_planted_and_every_record_is_found
ERROR tests/unit/test_gen_plant_socpt.py::test_f8_the_column_of_the_highest_dose_is_the_one_the_table_names_it_by
ERROR tests/unit/test_gen_plant_socpt.py::test_f8_a_named_column_is_taken_only_where_the_arm_stands_in_it
1 passed, 14 deselected, 3 errors in 8.50s
MODULE $F/unfixed/src/specfirst/gen/plant_socpt.py
```

(The last line is a one-line test, removed after the run, that printed the
module the run imported.)

## The fix

Plant side, not a refusal: the table of such a kit is well defined. The
column of the highest dose is the one the table names that arm by,
`decisions.column_label` (here `MVK-530`, the column of the three active
arms), the value P4 builds for the column of a sort by frequency
(`decisions.fit_slots`); the probe's subject stands in the placebo column,
where `reference` counts it. A refusal would leave every such design
unwritten.

- `probes.spared_column(..., named=None)`: where the subjects of the arm
  stand in more than one column and one of them is `named`, the column is
  `named`; otherwise as before (RuntimeError). Without `named` nothing
  changes, so the slice's callers (`gate`, `present`, `_column_now`) are as
  they were.
- `plant_socpt.counts_of`: where `spared_column` refuses the arm of the
  highest dose, it asks again with `named=decisions.column_label(design,
  view, high)`. Every other arm is left out as before.

Why no kit written before changes (review pass 1, E1, which corrected the
first wording of this paragraph). The old `counts_of` did not raise; it left
the arm out, and the KeyError came from the recipes. The new code differs
from the old only where `spared_column` refused the arm of the highest dose.
(a) Planting: every recipe of plant_socpt reads `of_arm` at that arm right
after `_now` (974bab8 lines 277, 326, 384, 462, 505, 560, 607), so while
planting, the new code runs only where the old one stopped the kit. (b) The
checks after planting (`_counts_with` and the finders of present.py) read
`columns`, never `of_arm`, and a column is keyed by its label, its members
depending on the label only; and no study written before reaches the case on
its check side: only `_first_other` splits an arm, it is planted before every
recipe of plant_socpt, and no later recipe and no planted defect of a gate
changes an exposure record's treatment. (c) `kits.m1_design` draws a design
again only on KitError, so no seed was drawn into another design because of
the KeyError. (d) The slice never reaches plant_socpt: a study of the slice
chooses none of its probes (`test_a_study_of_the_slice_plants_none_of_them`
in the same test file), and the parts "@" of the slice's probes are planted
only with a vector of m1 (probes.py:1297 of 974bab8); the slice's callers of
`spared_column` pass no `named`. On the seed's visible data the old and
the new columns are equal in content and order (review pass 1, C3). The
compare of "The sweep" checks it on the bytes.

```diff
@@ def spared_column(
-def spared_column(tables: dict[str, list[dict]], values: dict[str, dict], arm: str) -> Column:
+def spared_column(tables: dict[str, list[dict]], values: dict[str, dict], arm: str,
+                  named: str | None = None) -> Column:
@@
     labels = sorted({label for person in own if (label := group(person)) is not None})
+    if named is not None and len(labels) > 1 and named in labels:
+        labels = [named]
     if len(labels) != 1:
@@ def counts_of(
+    high = designs.dose_order(design)[-1]
     for arm in designs.arms(design):
         try:
             column = probes.spared_column(tables, view, arm["name"])
         except RuntimeError:
-            continue
+            if arm["name"] != high:
+                continue
+            try:
+                column = probes.spared_column(
+                    tables, view, high, named=decisions.column_label(design, view, high))
+            except RuntimeError:
+                continue
```

After the fix (4e0c4ee):

```text
$ python -m pytest tests/unit/test_gen_plant_socpt.py -k f8 -q -p no:cacheprovider
....                                                                     [100%]
4 passed, 14 deselected in 35.85s
$ ruff check src/specfirst/gen/probes.py src/specfirst/gen/plant_socpt.py tests/unit/test_gen_plant_socpt.py
All checks passed!
```

### Planted defects (R5)

First, on 974bab8's tests: `$F/plant`, the tree of the fix with the fallback
naming the column of the spared arm instead (`column_label(design, view,
designs.dose_order(design)[0])`). The planting's own size check stops it, at
the setup of the tests:

```text
$ diff $F/plant/src/specfirst/gen/plant_socpt.py src/specfirst/gen/plant_socpt.py
110c110
<                     tables, view, high, named=decisions.column_label(design, view, designs.dose_order(design)[0]))
---
>                     tables, view, high, named=decisions.column_label(design, view, high))
$ cd $F/plant && SPECFIRST_ROOT=$F/plant PYTHONPATH=$F/plant/src \
    python -m pytest tests/unit/test_gen_plant_socpt.py -k f8 -q --tb=line -p no:cacheprovider
_ ERROR at setup of test_f8_the_column_of_the_highest_dose_is_the_one_the_table_names_it_by _
E   RuntimeError: probe term_at_display_threshold: column 'PLACEBO' has 49 subjects, not 64
=========================== short test summary info ============================
ERROR tests/unit/test_gen_plant_socpt.py::test_f8_both_datasets_are_planted_and_every_record_is_found
ERROR tests/unit/test_gen_plant_socpt.py::test_f8_the_column_of_the_highest_dose_is_the_one_the_table_names_it_by
1 passed, 14 deselected, 2 errors in 11.37s
```

Review pass 1 (E4) found that a fallback taking the first label A to Z gives
`MVK-530` on this seed as well, so those assertions could not tell it from the
fix. Second, on 4e0c4ee's tests: `$F/plant` with the fix's plant_socpt.py and
a `spared_column` that takes the first label A to Z wherever `named` is given:

```text
$ diff $F/plant/src/specfirst/gen/probes.py src/specfirst/gen/probes.py
1007,1008c1007,1008
<     if named is not None and len(labels) > 1:
<         labels = [sorted(labels)[0]]
---
>     if named is not None and len(labels) > 1 and named in labels:
>         labels = [named]
$ cd $F/plant && SPECFIRST_ROOT=$F/plant PYTHONPATH=$F/plant/src \
    python -m pytest tests/unit/test_gen_plant_socpt.py -k f8 -q --tb=line -p no:cacheprovider
      - PLACEBO
      + MVK-530
$F/plant/tests/unit/test_gen_plant_socpt.py:256: AssertionError: assert 'MVK-530' == 'PLACEBO'
=========================== short test summary info ============================
FAILED tests/unit/test_gen_plant_socpt.py::test_f8_a_named_column_is_taken_only_where_the_arm_stands_in_it
1 failed, 3 passed, 14 deselected in 40.96s
```

## The whole kit of the seed, R on

`$F/fullkit.py` calls `kits.generate(ROOT, "verify-f8-seed", out, "train",
with_r=True, number=1, scope="m1")` on the tree of the fix, under a slot of
the heavy lock:

```text
$ python -m specfirst.resources hold "f8-kit" -- python $F/fullkit.py $F/kits verify-f8-seed:1:raw
heavy lock /run/lock/specfirst-heavy.3.lock: taken after 15 s (slot 3, processors 12-15)
verify-f8-seed:1:raw: WRITTEN study=SFFJWFT5 identifiability={"applicable": 57, ... } probes=55 1146s
$ python - $F/fullkit.out    # the fields of the identifiability summary on that line
{'decisions': 62, 'read': 57, 'applicable': 57, 'applicable_and_unseparated': [], 'pairs': 119, 'pairs_claimed': 109, 'pairs_separated': 109, 'pairs_refused': 0, 'pairs_not_computed': 0, 'decisions_not_computed': [], 'builds': 149}
$ sed -n 178,240p $F/kits/verify-f8-seed-1/kit.yaml    # properties; the lines R and trace left out
  visible:
    subjects: 244
    events: 338
    vital_signs: 17900
    results: 925
    outputs:
      tfl-ae-soc-pt:
        cells: 84
        reference: true
        cells_equal_to_the_reference: 84
        half_in_floating_error: 0
      tfl-ae-summary:
        cells: 8
        reference: true
        cells_equal_to_the_reference: 8
        half_in_floating_error: 0
      tfl-demographics:
        cells: 128
        reference: true
        cells_equal_to_the_reference: 128
        half_in_floating_error: 0
      tfl-vitals-by-visit:
        cells: 404
        reference: true
        cells_equal_to_the_reference: 404
        half_in_floating_error: 0
    engines_agree: true
  twin:
    subjects: 298
    events: 344
    vital_signs: 21794
    results: 925
    outputs:
      tfl-ae-soc-pt:
        cells: 84
        reference: true
        cells_equal_to_the_reference: 84
        half_in_floating_error: 0
      tfl-ae-summary:
        cells: 8
        reference: true
        cells_equal_to_the_reference: 8
        half_in_floating_error: 0
      tfl-demographics:
        cells: 128
        reference: true
        cells_equal_to_the_reference: 127
        half_in_floating_error: 1
      tfl-vitals-by-visit:
        cells: 404
        reference: true
        cells_equal_to_the_reference: 403
        half_in_floating_error: 1
    engines_agree: true
    p4_half_in_floating_error: 309
```

`kits.generate` writes a kit only when P2, P3 and P4 over every output, the
engines and the probes of the twin (`twin_coverage`) hold, and raises
KitError otherwise (kits.py `_generate_m1`); the kit is written. P2 accepts
every cell of the four outputs on both datasets (two at an exact half, apart),
the engines agree, and the 109 pairs of alternatives the probes claim are all
separated, no applicable decision unseparated.

## The sweep

`$F/hashsweep.py` runs, for each seed, `kits.m1_design` and `study.generate`
(no R, no CORE) into a temporary folder and prints the outcome: `ok` with a
SHA-256 over every file of the study folder (each path and the SHA-256 of its
bytes, sorted; the folder holds gold/design.yaml, gold/probes.jsonl, the
visible SDTM and the twin), `FAIL-design` for a failure inside
`kits.m1_design` (its in-memory plant for Fisher's bound) and `FAIL` for one
inside `study.generate`. `SEED:N,...` takes `kit_seed(SEED, N)`, as
`gate2.write_all` names the kits of a set; `--raw SEED:N` the text itself;
`gate=SEED,...` writes a study of the gates gen-1a and gen-1b as
`gate.generate_all` does (`gate.design_of`, `gate.decided`). It ran once on
`$F/base` (25e168e) and once on the checkout at 4e0c4ee, each under a slot of
the heavy lock, over 199 studies:

- the 30 studies of the gates: gen-1a-1 to gen-1a-10 and gen-1b-1 to
  gen-1b-10 (`gate=`), and `kit_seed("gen-2c", 1..10)` (the ten kits of the
  gate gen-2c);
- `kit_seed("gen-1b", 1..8)`;
- the sweep: `kit_seed("f8-sweep", 1..160)`;
- base's seed: `--raw verify-f8-seed:1`.

The dev and test kits of read-3 and the kits of the seen list come from seed
files outside every checkout, which this work did not open (the seen list
names a kit by the hash of its seed only). Every writer of kits in the code
writes kits of the slice, which never reach plant_socpt (point (d)), except
the gate gen-2c (`gate2c`, `scopes.M1`) and the m1 studies of the gate gen-1b
(`gate.M1_SEEDS`), both in this sample: `specfirst gen kits` and the exam
job pass no scope (review pass 2, F4). A kit of m1 written by calling
`kits.generate(..., scope="m1")` directly, as base's session did, is covered
by the argument of "The fix" and by this sample, not by its own seed. The
kept dry run is on the slice.

```text
$ cd $F/base && SPECFIRST_ROOT=$F/base PYTHONPATH=$F/base/src \
    python -m specfirst.resources hold f8-base -- python $F/hashsweep.py \
    gen-2c:1,...,8 gen-1b:1,...,8 f8-sweep:1,...,160 --raw verify-f8-seed:1 > $F/base.out
$ ... hold f8-base2 -- python $F/hashsweep.py f8-sweep:2,...,160 --raw verify-f8-seed:1 > $F/base2.out
$ ... hold f8-base3 -- python $F/hashsweep.py gate=gen-1a-1,...,gen-1a-10 \
    gate=gen-1b-1,...,gen-1b-10 gen-2c:9,10 > $F/base3.out
$ cd /mnt/d/trial_work/specfirst-gen && python -m specfirst.resources hold f8-after2 -- \
    python $F/hashsweep.py gate=gen-1a-1,...,gen-1a-10 gate=gen-1b-1,...,gen-1b-10 \
    gen-2c:1,...,10 gen-1b:1,...,8 f8-sweep:1,...,160 --raw verify-f8-seed:1 > $F/after.out
$ python $F/compare.py $F/base.part1.out,$F/base2.out,$F/base3.out $F/after.out | grep -v "FAILS BOTH .* same failure"
base 199 studies, after 199; in both 199
NOW WRITTEN ('f8-sweep', '102', 'kit') | before: FAIL-design KeyError: 'TNB10' at probes.py:1289; plant_socpt.py:262 87.6s
NOW WRITTEN ('f8-sweep', '122', 'kit') | before: FAIL-design KeyError: 'PLV50' at probes.py:1289; plant_socpt.py:262 139.0s
NOW WRITTEN ('f8-sweep', '148', 'kit') | before: FAIL KeyError: 'TNB200' at probes.py:1289; plant_socpt.py:262 study=SFBLKZDE arms=4 9.2s
NOW WRITTEN ('f8-sweep', '2', 'kit') | before: FAIL-design KeyError: 'TNB10' at probes.py:1289; plant_socpt.py:262 195.6s
FAILS BOTH ('f8-sweep', '3', 'kit') | before: FAIL KeyError: 'MVK25' at probes.py:1289; plant_socpt.py:545 study=SFJBFHN2 arms=2 1.0s | after: FAIL RuntimeError: probe statistic_at_rounding_half: no column of the demographics table (randomized set by ac
NOW WRITTEN ('verify-f8-seed', '1', 'raw') | before: FAIL KeyError: 'MVK200' at probes.py:1289; plant_socpt.py:262 study=SFFJWFT5 arms=4 1.6s
failed before, written after: 5
fails both: 16
ok, same bytes: 178
```

(The first run on `$F/base` stopped at `f8-sweep` 2, whose KeyError comes out
of `kits.m1_design`, before the script caught a failure there; `base.part1.out`
is its output up to `f8-sweep` 1, and `base2.out` takes the sweep again from
2.)

Every one of the 178 studies written before the fix is written after it with
the same bytes, the 30 studies of the gates among them; no study written
before fails now. The rest of a kit (decisions, specs, gold, ADaM, results,
grids) is computed from the design, the vector and these files; the one call
of the fix's code in that part is `counts_of` again, on the check side
(`kits.twin_coverage`, kits.py:705, through `present.coverage` and the
finders of plant_socpt), which reads `columns` only (point (b) of "The fix";
review pass 2, F1). GENERATOR and GENERATOR_M1 are unchanged. So no kit of
these seeds changes. Five studies the KeyError stopped are written now.
The sixth, `f8-sweep` 3, met the KeyError in `_rounding_half` of plant_socpt
and now meets a limit of plant_demog, planted after it (below).

The sweep's 160 seeds, before and after the fix:

| outcome | before (25e168e) | after (4e0c4ee) | seeds |
| --- | --- | --- | --- |
| written | 140 | 144 | |
| KeyError of F8 | 5 (3.1%) | 0 | 2, 3, 102, 122, 148 |
| no mean age at a rounding half (`plant_demog._rounding_half`) | 7 | 8 | 10, 20, 85, 90, 113, 130, 159; and 3 after the fix |
| no body mass index in the interval (plant_demog.py:549) | 7 | 7 | 17, 66, 82, 92, 96, 141, 143 |
| no term with a column of zero (`category_with_zero_count`, plant_socpt.py:609 of 25e168e, 624 of 974bab8) | 1 | 1 | 100 |
| a limit of a plant, in all | 15 (9.4%) | 16 (10.0%) | |

So the case of F8 meets about one seed in thirty of this sweep (5 of 160),
and the fix writes four of those five; base's seed is the sixth case. The
three limits of the plants are older than F8, raise RuntimeError, and are the
follow-up below; none of them is met by a seed of a gate.

## Gates

On a clean clone at 4e0c4ee (`scripts/clean_clone_gate.sh <wp> "" 4e0c4ee`),
the gates of the work packages whose kits the fix could reach: gen-2c (the
kits of m1), gen-1b (the probes of the slice) and gen-1a (the slice's
studies). Each gate's log is the clone's build/gates/<wp>/gate.log, copied to
docs/reports/gen-f8.<wp>.4e0c4ee.gate.log.

```text
$ scripts/clean_clone_gate.sh gen-2c "" 4e0c4ee
PASS  environment          0.9 s
PASS  pins                 1.6 s
PASS  lint                 0.2 s
PASS  registry             0.1 s
PASS  unit tests        4811.8 s
PASS  method vectors      38.0 s
PASS  kits              5030.8 s
PASS  separation         120.0 s
PASS  engines              4.7 s
PASS  splits               2.4 s
PASS  cache untouched      0.8 s
PASS  ASCII                0.4 s
GATE gen-2c: PASS
clean clone gate gen-2c: PASS (clone: /tmp/specfirst-clean-p7PnvY/specfirst)
$ scripts/clean_clone_gate.sh gen-1b "" 4e0c4ee
PASS  environment          0.7 s
PASS  lint                 0.2 s
PASS  unit tests        5040.7 s
PASS  identical hashes    476.3 s
PASS  CDISC CORE        2400.8 s
PASS  controlled terms      2.0 s
PASS  probes              21.4 s
PASS  ASCII                0.3 s
GATE gen-1b: PASS
clean clone gate gen-1b: PASS (clone: /tmp/specfirst-clean-hgB0WD/specfirst)
```

```text
$ scripts/clean_clone_gate.sh gen-1a "" 4e0c4ee
PASS  environment          0.5 s
PASS  lint                 0.1 s
PASS  unit tests        3705.1 s
PASS  identical hashes     21.7 s
PASS  CDISC CORE        1965.2 s
PASS  controlled terms      1.4 s
PASS  probes               1.5 s
PASS  ASCII                0.3 s
GATE gen-1a: PASS
clean clone gate gen-1a: PASS (clone: /tmp/specfirst-clean-5WUVEW/specfirst)
```

The check of shared lines (A5) and the ASCII check on the checkout at 4e0c4ee:

```text
$ SPECFIRST_STRICT=1 python -m pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 15.40s
$ python -m specfirst.asciicheck
ASCII check: 2088 files checked, 0 with non-ASCII bytes
```

## Follow-ups

Base accepted the fix and gave the gen track three follow-ups, as a second
set of commits after this one lands (so the running gates are not run
again): the three limits of the plants raise KitError with their reason
instead of RuntimeError, so a caller that catches KitError skips the kit;
`plant_demog.table`'s map of an arm to the column of its first subject
(plant_demog.py:161-162, review pass 1, E7) refuses loudly where an arm's
subjects stand in more than one column; and the limits themselves are
recorded in standard/BACKLOG.yaml with the rate of this sweep, not fixed.

## Verdict

The KeyError of F8 is reproduced, its cause found and fixed on the plant
side. Where the table of organ classes and terms is on the safety set by
actual treatment from the first exposure record, and the subject of
first_exposure_other_treatment is drawn from the arm of the highest dose,
that arm's column is now the one the table names it by
(`decisions.column_label`), and the subject is counted in the placebo
column. Three tests fail before the fix and pass after it; two planted
defects in the fallback are seen. On 199 studies no study written before
the fix changes a byte or fails, the 30 studies of the gates among them;
base's seed and four of the five sweep seeds the KeyError stopped are
written, and base's seed gives a whole kit with R (109 of 109 pairs
separated). The fifth stops at an older limit of plant_demog. Gates gen-2c,
gen-1b and gen-1a pass on clean clones of 4e0c4ee; A5 and the ASCII check
hold. Not done here: the three limits of the plants (16 of the 160 sweep
seeds after the fix) and the map of arms in `plant_demog.table`, which are
the follow-ups.
