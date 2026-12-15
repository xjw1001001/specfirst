# gen-f8 review

Reviewer: a fresh-context subagent (rule R7). Pass 1, on `974bab8` and the draft report.

## Pass 1

Line numbers are those of `974bab8` unless a line says `25e168e`. `$S` is a scratch
folder of the reviewer outside every checkout.

### Findings

E1. The byte-safety argument is right for planting but incomplete for the checks.
What: the report (section "The fix") says the label is asked for only after the
refusal, so a study whose counts had the column before gets the same `Counts`. On
`25e168e`, `counts_of` itself never raised: it caught the RuntimeError and went on
(`continue`). The KeyError came later, from the recipes. On the check side
(`_counts_with`, plant_socpt.py:675-679, then the finders) the old call returned
normally in exactly the case where the fallback now runs.
Evidence: on the visible SDTM of the F8 seed, `counts_of` as on `25e168e` gives
of_arm without MVK200, and the new one gives MVK200 -> MVK-530. The columns are equal
in content and order (Checks run, C3). Bytes are still safe, for these reasons:
(a) Planting: every recipe reads `of_arm[high]` right after `_now` (lines 277, 326,
384, 462, 505, 560, 607). So in planting, the fallback runs only where `25e168e`
raised.
(b) Checks: the finders read `columns`, never `of_arm` (grep, C5). A column is keyed
by its label, and its members depend on the label only (probes.py:1012-1013).
(c) Only `probes._first_other` makes the high arm's own subjects stand in two columns
(E2), and it is planted before every plant_socpt recipe (probes.py:1202-1205). No
later recipe creates such a split: the Dose copies at plant_vitals.py:199 and 734
keep the treatment. No planted defect of the gates does either: gate*.py edits no EX
row (C5). So no kit written before reaches the fallback on its check side either.
(d) `kits.m1_design` draws a design again only on KitError (kits.py:528-532), and
`fisher_walk` catches only CannotCalculate (kits.py:438-441). So no seed that raised
before was ever drawn again into another design.
Severity: non-blocking (wording).
To do: replace the sentence with the argument for planting and for the checks above.

E2. The cause is right, and the stated condition is the only way to reach it here,
with one precondition missing from the wording.
Evidence: `spared_column` groups a subject by `person.planned` or `person.actual`
(probes.py:1000-1001). These come from DM.ARM or the ARMCD map (one value per ARMCD),
from DM.ACTARM (one value per ACTARMCD; sdtm.py:463-466), from the planned value, or
from the EXTRT of the first EX record (reference.py:300-321). So only
`first_ex_treatment` can split the subjects whose ARMCD and ACTARMCD are both the arm.
It does so only through `_first_other`, the only code that gives an EX record a
treatment other than the arm's (probes.py:499). `_actual_differs` changes ACTARMCD
too, so its subject is not one of these "own" subjects of an arm (probes.py:482-490).
The probe draws from `p.active` (probes.py:361, 495), so the placebo (spared) arm never
splits. When another active arm splits, it is left out of of_arm, as before. That is
harmless: `of_arm` is read only at the highest dose and with `.get` at the spared arm
(plant_socpt.py:146, 210 and the lines of E1). Confirmed on the seed: the visible
dataset moves a subject of MVK200 and the twin one of MVK50 (C3).
Missing precondition: the probe must also be chosen in that dataset. The visible
dataset samples probes at share 0.5 (study.py:118-121).
Severity: non-blocking.
To do: add "the probe is chosen in that dataset" to the condition in "The cause".

E3. The fix is correct (no defect).
Evidence: under the safety set, by actual treatment, from `first_ex_treatment`,
`decisions.column_label` returns `sdtm.treatment_name` of the arm's intervention
(decisions.py:300-303). That is the EXTRT on every regular record of the arm
(subjects.py:212-214; sdtm.py:410-412, 553). Only one subject per dataset is moved, so
this label is always one of the arm's labels when the fallback fires. It is the
pooled active column, the column the lower active arms get, and the value `fit_slots`
writes for the column of the sort (decisions.py:333; read at plant_socpt.py:146). The
fallback cannot pick a column in which no own subject of the arm stands: `named` is
taken only when it is among the labels (probes.py:1007-1008). On the seed:
- of_arm[MVK200] = of_arm[MVK100] = of_arm[MVK50] = 'MVK-530';
- `named='PLACEBO'` gives 'PLACEBO', and a name that is not a column raises;
- with one column (the twin), `named` is ignored (C3).
The recipes already handled a column shared by several active arms. The twin of this
same kit (probe in MVK50) runs the pooled column through the unchanged code path: old
and new are identical there (C3). The new test 2 finds every plant_socpt record in both
datasets, and the whole test file passes (C1). The check side `_counts_with` and the
callers in present.py:536 and gate.py:867 use the spared arm without `named`.
Severity: none.

E4. The tests do not pin that `named` decides, rather than sort order.
What: test 3 asserts `counts.of_arm[high] == decisions.column_label(...)`, which
restates the fix. On this seed, two other fallbacks give the same 'MVK-530' (C3):
"the first label A to Z" and "the label most subjects stand in". "First A to Z"
would be wrong for a drug whose name sorts after PLACEBO. The report's R5 plant (the
spared arm's label) is caught at fixture setup by the planting's own size check
(RuntimeError in `_at_threshold`), not by an assertion of the new tests.
Severity: non-blocking.
To do: in test 3, add:
(a) `counts.of_arm[high] == counts.of_arm[designs.dose_order(design)[1]]`, the pooled
column, derived without `column_label`;
(b) `probes.spared_column(tables, view, high, named="PLACEBO").label == "PLACEBO"`,
and `named="NO SUCH COLUMN"` raises "stand in 2 columns";
(c) on the twin's SDTM (one column), `named` does not change the label.
Check (b) with a plant of `spared_column` that takes `sorted(labels)[0]` instead of
`named`: it must fail.

E5. The commit message overstates the failing tests.
What: the message says "Three tests on the seed fail before (KeyError 'MVK200')". The
report's run on the unfixed tree shows `1 passed, 14 deselected, 2 errors`:
`test_f8_is_a_table_by_first_exposure` is a precondition, and it passes on `25e168e`.
The report's output is right.
Severity: non-blocking.
To do: in the report's section "The test that fails first", say that test 1 checks the
case and passes before. Leave the commit as it is (no history rewrite), or correct the
text at the merge.

E6. Some claims in the report have no command or output (R8).
(a) "the twin of this kit draws MVK50": no output in the report. C3 confirms it; add an
output.
(b) The line numbers 262, 545, 311, 369, 447, 490 and 592 are those of `25e168e`
(confirmed, C4). Say so. `sort_column` (line 131 on `25e168e`) also reads
`of_arm[high]`, but only after a recipe has read it; mention it or say why it is left
out.
(c) "The kits of the gate seeds did not": no command. It waits for the sweep.
(d) Full kit: the claim that P2, P3, P4, the engines and twin_coverage hold rests on an
elided line ("..."). Either show those lines, or say that WRITTEN implies them: a
failing kit raises and its folder is removed (kits.py:297-302).
(e) The claims about planting order and the in-memory plant cite no file:line
(probes.py:1202-1205, 1295-1302; kits.py:408-446).
The report is ASCII and LF, and it names no user path or e-mail address (C6).
Severity: non-blocking.
To do: add (a) to (e).

E7. A similar pattern outside this fix (follow-up, not gen-f8).
What: `plant_demog.table` maps an arm to the column of its first subject in DM order
(`arms.setdefault(row["ARMCD"], group)`, plant_demog.py:161-162). That is the same
"one arm, one column" assumption, but it fails silently instead of raising. In this
kit all four family views are safety set, actual, `first_ex_treatment` (C3). The arm
the probe draws then maps to 'PLACEBO' whenever the moved subject is the first of its
arm in USUBJID order (site, then consent; subjects.py:533-542). The map is used by
`_arm_columns` (443), `_arms_of` (1750-1752) and `_Hold.label_of` (1959, the
`on_fresh` hook).
Evidence that it is not hit here: the moved subject is number 57 of 64 (visible) and
49 of 63 (twin), and the map is right in both datasets (C3).
plant_vitals keeps no map from arm to column: its cells group person by person
through `reference.columns` (plant_vitals.py:815-829). `_separated` (1600-1601)
groups logged subjects by ACTARMCD, which is finer than a pooled column. That is not
the F8 pattern and is noted only.
Severity: non-blocking for gen-f8.
To do: a follow-up. Map an arm to the label most of its own subjects stand in, or use
`decisions.column_label` as `counts_of` does. Add a sweep check that `Table.arms`
equals `counts_of(...).of_arm` for the arms both have.

Slice kits (question 3): unchanged.
- A slice study plants no plant_socpt probe: `needed` over the slice's units lists
  none of them (test `test_a_study_of_the_slice_plants_none_of_them`, C1), and the
  "@" parts need a vector (probes.py:1297).
- Every `spared_column` call outside the fallback passes no `named` (probes.py:1030,
  present.py:536, gate.py:867, plant_socpt.py:104 and 220). With `named=None`, the new
  line (probes.py:1007) is skipped.
- The exam writes slice kits (`genkits.generate` with no `scope`, exam/job.py).

### Checks run

C1. Ruff and the test file (WSL, `$S/r1.sh`):

```text
$ ruff check src/specfirst/gen/probes.py src/specfirst/gen/plant_socpt.py tests/unit/test_gen_plant_socpt.py
All checks passed!
$ python -m pytest tests/unit/test_gen_plant_socpt.py -q -p no:cacheprovider
.................                                                        [100%]
17 passed in 134.98s (0:02:14)
```

C2. The source tree imported: `$S/diag.py` prints the module it imports
(SPECFIRST_ROOT and PYTHONPATH point at this checkout):

```text
module src/specfirst/__init__.py
```

C3. `$S/diag.py`: `kits.m1_design` for ("verify-f8-seed", 1), as the test fixture
calls it. Then `study.simulate` of both datasets, the soc-pt view, and `counts_of` as
on `974bab8` and as on `25e168e` (a copy of the old loop with no fallback). The output
is shortened:

```text
arms ['MVK200', 'MVK100', 'MVK50', 'PBO'] dose_order ['PBO', 'MVK50', 'MVK100', 'MVK200'] drawn 0 redrawn 0
view tfl-ae-summary included True safety actual first_ex_treatment tests
view tfl-ae-soc-pt included True safety actual first_ex_treatment tests
view tfl-demographics included True safety actual first_ex_treatment anova_chisq
view tfl-vitals-by-visit included True safety actual first_ex_treatment tests
== visible: moved subjects [('SFFJWFT5-106-052', 'MVK200', 'MVK200')]
  visible socpt own labels MVK200 {'MVK-530': 63, 'PLACEBO': 1}
  visible new of_arm {'MVK200': 'MVK-530', 'MVK100': 'MVK-530', 'MVK50': 'MVK-530', 'PBO': 'PLACEBO'}
  visible old of_arm {'MVK100': 'MVK-530', 'MVK50': 'MVK-530', 'PBO': 'PLACEBO'}
  visible new columns [('MVK-530', 176), ('PLACEBO', 49)]
  visible old columns [('MVK-530', 176), ('PLACEBO', 49)]
  visible columns equal (content and order) True
  visible column_label(high)='MVK-530' sorted own labels of high=['MVK-530', 'PLACEBO'] first A to Z='MVK-530' most subjects=[('MVK-530', 63)]
  visible of_arm[high] == of_arm[lower active arms] {'MVK50': True, 'MVK100': True}
  visible spared_column(high, named='PLACEBO') -> PLACEBO
  visible spared_column(high, named='MVK-530') -> MVK-530
  visible spared_column(high, named='NO SUCH COLUMN') -> RuntimeError: the subjects of the arm MVK200 stand in 2 columns under these decisions: ['MVK-530', 'PLACEBO']
  visible plant_demog.table arms {'MVK200': 'MVK-530', 'PBO': 'PLACEBO', 'MVK50': 'MVK-530', 'MVK100': 'MVK-530'}
  visible moved SFFJWFT5-106-052 is number 57 of 64 of arm MVK200 in DM order
== twin: moved subjects [('SFFJWFT5-106-006', 'MVK50', 'MVK50')]
  twin socpt own labels MVK50 {'MVK-530': 62, 'PLACEBO': 1}
  twin new of_arm {'MVK200': 'MVK-530', 'MVK100': 'MVK-530', 'PBO': 'PLACEBO'}
  twin old of_arm {'MVK200': 'MVK-530', 'MVK100': 'MVK-530', 'PBO': 'PLACEBO'}
  twin columns equal (content and order) True
  twin spared_column(high, named='PLACEBO') -> MVK-530
  twin spared_column(high, named='NO SUCH COLUMN') -> MVK-530
  twin plant_demog.table arms {'MVK100': 'MVK-530', 'PBO': 'PLACEBO', 'MVK200': 'MVK-530', 'MVK50': 'MVK-530'}
  twin moved SFFJWFT5-106-006 is number 49 of 63 of arm MVK50 in DM order
```

The visible arm MVK200 has 64 own subjects here, against 56 in the report's
diagnostic. This run reads the data after `_at_threshold` padded the column. The
report's diagnostic stopped at the first refusal, before the padding (target 64, as
the report's plant message says).

C4. The lines that read `of_arm` on the tree before the fix:

```text
$ git show 25e168e:src/specfirst/gen/plant_socpt.py | grep -n "of_arm"
131:    return counts.of_arm[designs.dose_order(design)[-1]]
195:    return now.counts.of_arm.get(p.parameters.spared_arm)
262:    label = now.counts.of_arm[arm]
311:    label = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
369:    high = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
447:    high = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
490:    label = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
545:    label = now.counts.of_arm[arm]
592:    label = now.counts.of_arm[designs.dose_order(p.ctx.design)[-1]]
```

(The declaration and assignment lines 58, 92, 98 and 108 are left out.)

C5. Callers and data edits (searches limited to src/specfirst):

```text
$ grep -rn "counts_of\|of_arm\|_counts_with" src/specfirst --include=*.py   (outside plant_socpt.py)
(no gen caller; only machine/accepted.py's own counts_of, an unrelated function)
$ grep -n "spared_column" -r src/specfirst
gate.py:867, present.py:536, probes.py:1030, plant_socpt.py:104, 109-110, 220
$ grep -n '"EX"\]\|\["EX"\|EXSTDTC\|EXTRT' src/specfirst/gen/gate*.py
(no output)
$ grep -n "Dose(\|treatment_of\|\.treatment, " src/specfirst/gen/*.py
plant_vitals.py:199, 734; probes.py:438, 451, 487-489, 499, 693; subjects.py:212, 403, 409
```

Every Dose copy keeps the treatment of the record it copies. Only probes.py:499
(`_first_other`) sets a placebo record in an active arm.

C6. The report's text:

```text
$ for f in docs/reports/gen-f8.md src/specfirst/gen/probes.py src/specfirst/gen/plant_socpt.py tests/unit/test_gen_plant_socpt.py; do LC_ALL=C tr -d '\000-\177' < "$f" | wc -c; done
0 0 0 0
$ grep -c $'\r' docs/reports/gen-f8.md
0
$ grep -nE '<a Windows user folder, a home folder, an e-mail address>' docs/reports/gen-f8.md
(no output)
```

Not run, as the brief says: the before/after hash compare over a corpus of seeds,
`specfirst gate`, the clean-clone gate, and kit generation with R.

Result: NOT SIGNED (pass 1; the sweep and the gates are pending). Nothing found
blocks. E1, E5 and E6 ask for changes to the report. E4 asks for sharper assertions
in test 3 (recommended before signing). E7 is a follow-up outside gen-f8.

## Pass 2

On `4e0c4ee` (the tests of E4), the report as it now stands (the sweep, the gates
gen-2c and gen-1b, A5 and ASCII, the follow-ups) and the uncommitted lesson 232 in
docs/lessons.md. gen-1a is still running. `$F` is the executor's scratch folder,
as in the report.

### Pass 1 findings, as addressed

- E1: points (a) to (d) of "The fix" carry the argument for planting and for the
  checks. Addressed.
- E2: the precondition that the probe is chosen is in "The cause". Addressed.
- E4: `test_f8_a_named_column_is_taken_only_where_the_arm_stands_in_it` and the
  new assertion of test 3 (`git show 4e0c4ee`). The test checks three things: a
  named placebo column is taken, an absent name is refused, and on the twin
  `named` changes nothing (`Column` equality). The report's plant that takes the
  first label A to Z fails it at line 256. Addressed.
- E5: the report says that test 1 passes on either tree. Its unfixed run shows
  `1 passed, 14 deselected, 3 errors`. Addressed.
- E6: line references now name 25e168e, and `sort_column` is listed. The
  kit.yaml properties and the identifiability fields are shown, and the
  file:line references are given. Addressed, except F3 below.
- E7: item 2 of "Follow-ups". Recorded.

### Findings

F1. "The rest of a kit ... computed ... by code the fix does not touch" is not
exact.
What: writing an m1 kit runs `counts_of` again on its check side.
`kits.twin_coverage` calls `present.coverage` (kits.py:705), which calls the
finders of plant_socpt through `_counts_with`. The conclusion still holds:
- the study bytes are equal, and the finders read `columns`, never `of_arm`
  (point (b));
- the fallback cannot fire on these data, or the old plant would have stopped;
- a finder's result enters a kit only as pass or refuse.
Severity: non-blocking (wording).
To do: say "by code whose results on these files the fix does not change (point
(b))", or name this call.

F2. "plant_socpt.py:609, 624 of 974bab8" (the sweep's table, the row of
category_with_zero_count) mixes two trees.
What: line 609 is the raise on 25e168e; line 624 is the same raise on
974bab8/4e0c4ee. Evidence: C8; `$F/after.out` shows `plant_socpt.py:624` for
`f8-sweep 100`.
Severity: non-blocking.
To do: write "609 (25e168e), 624 (974bab8)".

F3. "The twin of this kit draws MVK50" still rests on a quoted assertion
fragment from an earlier test run, with no command (R8).
What: review pass 1, C3 shows it with its command:
`twin: moved subjects [('SFFJWFT5-106-006', 'MVK50', 'MVK50')]`.
Severity: non-blocking.
To do: cite C3, or quote that line.

F4. The dev and test kits of read-3 and the kits of the seen list can be
covered outright, not only by the sample.
What: the report says those kits are covered "by the argument of 'The fix' and
by this sample". The kit writers outside gen-2c and gen-1b write slice kits:
- `specfirst gen kits`: `generate_set`, then `generate_checked` with the default
  scope SLICE (kits.py:1117-1123, 1183-1189);
- the exam job (exam/job.py:441);
- layoutcheck.py:133, harness/gate.py:67, harness/gate3a.py:88,
  harness/apigate.py:308, harness/apicommand.py:89, score/gate.py:394,
  score/roundgate.py:83 and exam/gate1.py:339.
Only gen-2c passes `scopes.M1` (gate2c.py:182, 286 and 292, the last through
`gate2.planted_p1`'s `scope`, gate2.py:124), and only `gate.M1_SEEDS` (gen-1b)
writes m1 studies (C9). If the kits of read-3 and of the seen list came from one
of these slice writers, point (d) covers them outright. The sweep's m1 sample
also holds every m1 study a gate writes: gen-1b-1 to gen-1b-10 and the ten kits
of gen-2c.
Severity: non-blocking.
To do: add one sentence. State the writer as the report knows it; do not claim
it if unknown.

F5. Gate choice (no defect).
The gates that write m1 studies or reach plant_socpt are gen-2c, gen-1b and
gen-1a (C9). gen-1a's slice studies are in the sweep with identical bytes (C7).
The gates that run tests/pilot are covered by the A5 run (lesson 231):
reproduced, 2 shared lines, allowed 2 (C10). Both gate logs:
- are at commit 4e0c4ee (clean) and end in PASS;
- show `4270 passed, 109 deselected` in their unit tests;
- are ASCII, LF, and hold no user path (C11).
The note "system lock: ... 3 differ" in both logs is the doctor's note, not a
failure: environment PASS.
Severity: none.

F6. The sweep and its compare reproduce (no defect).
- `hashsweep.py` calls `kits.m1_design` and `study.generate(root, design, seed,
  out, vector=vector)`, as `kits._generate_m1` does (kits.py:740-742).
- Its `gate=` path makes the same calls as `gate.generate_all` (gate.py:150-157).
- The digest covers every file of the study folder, the generator stamp of
  gold/design.yaml included.
- Between 25e168e and 4e0c4ee only the three files of the fix change, and
  GENERATOR ("gen-1b.1") and GENERATOR_M1 ("gen-2c.1") do not (C8).
- My rerun of `compare.py` over the four outputs prints the report's lines and
  counts (C7). The counts add up: 17 + 139 + 22 = 178 written before (3 base
  files), 183 = 178 + 5 written after, and 178 + 5 + 16 = 199.
- The table of the 160 sweep seeds matches the failures in `$F/base2.out` and
  `$F/after.out`, seed by seed: 5 KeyError, 7 + 1 mean age, 7 body mass index,
  1 zero count.
Severity: none.

F7. Lesson 232 (no defect).
`python -m specfirst.lessons` gives 232 rows, numbered 1 to 232 (C10). The
row's numbers match the sweep (5 of 160 KeyError, 15 other limits before the
fix). docs/lessons.md is not committed yet: it goes in with the report.
Severity: none.

### Checks run (pass 2)

C7. The compare again, and three keys from both trees (WSL, `$S/r3.sh`):

```text
$ python $F/compare.py $F/base.part1.out,$F/base2.out,$F/base3.out $F/after.out | grep -v "FAILS BOTH .* same failure"
base 199 studies, after 199; in both 199
NOW WRITTEN ('f8-sweep', '102', 'kit') | before: FAIL-design KeyError: 'TNB10' at probes.py:1289; plant_socpt.py:262 87.6s
NOW WRITTEN ('f8-sweep', '122', 'kit') | before: FAIL-design KeyError: 'PLV50' at probes.py:1289; plant_socpt.py:262 139.0s
NOW WRITTEN ('f8-sweep', '148', 'kit') | before: FAIL KeyError: 'TNB200' at probes.py:1289; plant_socpt.py:262 study=SFBLKZDE arms=4 9.2s
NOW WRITTEN ('f8-sweep', '2', 'kit') | before: FAIL-design KeyError: 'TNB10' at probes.py:1289; plant_socpt.py:262 195.6s
FAILS BOTH ('f8-sweep', '3', 'kit') | before: FAIL KeyError: 'MVK25' at probes.py:1289; plant_socpt.py:545 study=SFJBFHN2 arms=2 1.0s | after: FAIL RuntimeError
NOW WRITTEN ('verify-f8-seed', '1', 'raw') | before: FAIL KeyError: 'MVK200' at probes.py:1289; plant_socpt.py:262 study=SFFJWFT5 arms=4 1.6s
failed before, written after: 5
fails both: 16
ok, same bytes: 178
$ grep -h "^gen-1a-1 gate\|^gen-1b-10 gate\|^gen-2c 10 kit" $F/base3.out $F/after.out
gen-1a-1 gate: ok d804b882edf89d9b3107e6e55ed863279dc2cf28591369382b9b8105cad7b246 study=SFATXTPG arms=2 2.9s
gen-1a-1 gate: ok d804b882edf89d9b3107e6e55ed863279dc2cf28591369382b9b8105cad7b246 study=SFATXTPG arms=2 2.7s
gen-1b-10 gate: ok bc29839141c80e80cc4407c4dd707c11746c9df8378be45882f03447f36161fc study=SFLWQTHG arms=3 11.2s
gen-1b-10 gate: ok bc29839141c80e80cc4407c4dd707c11746c9df8378be45882f03447f36161fc study=SFLWQTHG arms=3 17.6s
gen-2c 10 kit: ok 8e7fd7d41fac8022bd455747160243c00a0acd01ad0f14af270073ea2abb95a9 study=SF4B2JJ2 arms=4 23.0s
gen-2c 10 kit: ok 8e7fd7d41fac8022bd455747160243c00a0acd01ad0f14af270073ea2abb95a9 study=SF4B2JJ2 arms=4 23.5s
$ grep -c " ok " $F/base.part1.out $F/base2.out $F/base3.out    # and $F/after.out
17, 139, 22    (after.out: 183)
```

The first line of each pair is from `$F/base3.out` (25e168e), the second from
`$F/after.out`. `$F/after.out` names the checkout's src as the module it ran.

C8. The trees and the line references:

```text
$ git diff --stat 25e168e 4e0c4ee
 src/specfirst/gen/plant_socpt.py   |  21 ++++++--
 src/specfirst/gen/probes.py        |  13 ++++-
 tests/unit/test_gen_plant_socpt.py | 100 +++++++++++++++++++++++++++++++++++++
 3 files changed, 129 insertions(+), 5 deletions(-)
$ grep -rn "^GENERATOR" src/specfirst/gen/*.py
src/specfirst/gen/__init__.py:42:GENERATOR = "gen-1b.1"
src/specfirst/gen/__init__.py:55:GENERATOR_M1 = "gen-2c.1"
$ git show 25e168e:src/specfirst/gen/probes.py | sed -n 1000p      # the refusal
        raise RuntimeError(f"the subjects of the arm {arm} stand in {len(labels)} columns "
$ git show 25e168e:src/specfirst/gen/plant_socpt.py | sed -n '97p;609p'
            continue
        raise RuntimeError(f"probe {probe}: no term can be shown with a column of zero")
```

C9. Who writes kits, and with which scope (searches limited to src/specfirst):

```text
$ grep -rn "write_all(\|generate_set(\|generate_apart(\|genkits.generate(\|kits.generate(" src/specfirst --include=*.py
(callers) exam/gate1.py:339, exam/job.py:441, gen/command.py:268, gen/gate.py:267-278,
gen/gate2.py:92-149, gen/gate2c.py:182 and 286 (scope=scopes.M1), gen/kits.py:1192,
gen/layoutcheck.py:133, harness/apicommand.py:89, harness/apigate.py:308,
harness/gate.py:67, harness/gate3a.py:88, score/gate.py:394, score/roundgate.py:83
$ grep -n "^SEEDS\|^M1_SEEDS" src/specfirst/gen/gate.py
52:SEEDS = tuple(f"gen-1a-{number}" for number in range(1, 11))
56:M1_SEEDS = tuple(f"gen-1b-{number}" for number in range(1, 11))
```

The defaults are `scope: str = SLICE` in `generate`, `generate_checked` and
`generate_apart`, and `"ae-summary-first"` in `gate2.write_all` and
`gate2.planted_p1`. None of the callers above passes a scope, except gen-2c's
(gate2c.py:182, 286, and 292 through `gate2.planted_p1`) and the pass-through
`scope=scope` at gate2.py:124 and kits.py:1192.

C10. Light checks on the checkout at 4e0c4ee (WSL, `$S/r3.sh`):

```text
$ python -m pytest tests/unit/test_gen_plant_socpt.py -k f8 -q -p no:cacheprovider
....                                                                     [100%]
4 passed, 14 deselected in 28.02s
$ SPECFIRST_STRICT=1 python -m pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 370 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 11.46s
$ python -m specfirst.asciicheck
ASCII check: 2088 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons
lessons: 232 rows, numbered 1 to 232
```

C11. The two gate logs and the report's text:

```text
$ head -1 docs/reports/gen-f8.gen-2c.4e0c4ee.gate.log; head -1 docs/reports/gen-f8.gen-1b.4e0c4ee.gate.log
gate gen-2c at commit 4e0c4ee51ff904e9b40a82884fdd09ee364febd1 (clean)
gate gen-1b at commit 4e0c4ee51ff904e9b40a82884fdd09ee364febd1 (clean)
$ grep -n "passed, .* deselected" docs/reports/gen-f8.gen-2c.4e0c4ee.gate.log docs/reports/gen-f8.gen-1b.4e0c4ee.gate.log
gen-f8.gen-2c.4e0c4ee.gate.log:139:4270 passed, 109 deselected in 4809.01s (1:20:09)
gen-f8.gen-1b.4e0c4ee.gate.log:90:4270 passed, 109 deselected in 5037.51s (1:23:57)
$ tail -1 of each log
GATE gen-2c: PASS
GATE gen-1b: PASS
$ (for the two logs, docs/reports/gen-f8.md and the diff of docs/lessons.md) non-ASCII bytes, CR, user folders or e-mail addresses
0, 0, none
```

Result: SIGNED, on these conditions:
(1) The clean-clone gate gen-1a at 4e0c4ee ends in `GATE gen-1a: PASS`.
(2) Its log is copied to docs/reports/gen-f8.gen-1a.4e0c4ee.gate.log.
(3) GEN1A_RESULT and GEN1A_VERDICT are replaced with that gate's own summary
lines and a verdict that claims nothing beyond the evidence in the report.
(4) F1 to F3 are fixed as wording only. F4 is optional.
(5) Nothing under src/ or tests/ changes after 4e0c4ee.
If gen-1a fails, or anything beyond (3) and (4) changes, a short pass 3 is
needed.

## Pass 3

On `5217324`: `bfe3542` (the docs) and the merge of main `eb99e42`. The working
tree was clean.

### Findings

G1. The gen-1a parts and the verdict (no defect).
- The gen-1a log is at commit 4e0c4ee (clean) and holds `4270 passed, 109
  deselected`. It ends in 8 checks PASS and `GATE gen-1a: PASS`. It is ASCII and
  LF, names no user folder, and the committed copy equals the working copy (C12).
- The report's gen-1a block quotes those summary lines.
- Each claim of the verdict has its evidence in the report:
  - 3 tests fail before the fix (the unfixed run: 1 passed, 3 errors);
  - two planted defects are seen;
  - 199 studies, 178 of them with the same bytes, the 30 gate studies among them;
  - 4 of 5 sweep seeds plus base's seed now written, and 109 of 109 pairs
    separated;
  - the fifth seed stops at plant_demog;
  - the three gates PASS at 4e0c4ee;
  - 16 of 160 sweep seeds hit limits after the fix.
- The verdict says nothing about 5217324. It does not need to; see G3.
- F1 to F4 are fixed as wording only (report lines 85-89, 377-386, 418-423, 436).
Severity: none.

G2. The state note (docs/state/gen.md), accurate with one stale word.
- The entry under Passed matches the report: the cause, 974bab8 and 4e0c4ee,
  199 studies with no byte changed, GENERATOR and GENERATOR_M1 unchanged, the
  three gates on 4e0c4ee, and 5 of 160 before against 16 of 160 after.
- The follow-ups in Next match base's three items in "Follow-ups". Their line
  references hold on 5217324: plant_demog.py:549 is the body-mass-index raise,
  plant_demog.py:1655 is the frame `f8-sweep 10` names in `$F/after.out`, and
  plant_socpt.py:624 is the raise of the zero count (C12).
- The stale word: "Review: ... (signed in pass 2)". Pass 2 signed on conditions;
  this pass confirms them.
Severity: non-blocking.
To do: in your next commit, write "signed in pass 2 on conditions, confirmed in
pass 3". Add that the gates ran on 4e0c4ee, before the merge of main
(5217324), and were not run again.

G3. The merge of main does not need the gates run again.
Evidence (C13):
- In src/, tests/ and standard/, 5217324 is eb99e42 plus exactly the three files
  of the fix.
- Against the gated 4e0c4ee, main brings:
  - no change under src/specfirst/gen, harness, machine or score;
  - no change in standard/catalog@3, standard/houses/open-default@3,
    standard/methods, standard/accepted@1 or env/;
  - DEFAULT_CATALOG and DEFAULT_HOUSE stay `catalog@3` and `open-default@3`.
  So the studies and kits of gen-1a, gen-1b and gen-2c read the same code and
  the same inputs.
- Main's changes in src/ are comments in gates.py and compile/gate.py, and two
  PINNED entries in compile/versions.py. Those entries equal the trees of
  standard/catalog@4 and standard/houses/open-default@4 at 5217324.
- Of main's changed tests, five changed docstrings only. The three that changed
  assertions (test_versions, test_catalog4_zero_dose, test_catalog4) pass on
  5217324: 74 passed (yours), 61 passed (mine).
- The gen-f8 tests pass on it (yours, 74 above).
- The one conflict, docs/lessons.md, resolves to main's 232 then gen-f8's 233,
  and the lessons check passes against origin/main.
What is not shown: the whole unit suite on the combination (4270 tests,
about 80 min). Nothing found makes a failure there likely.
Severity: non-blocking.
To do: before base merges, let CI's `make test` on the pushed branch, or one
`make test` on 5217324, stand for it. No gate needs to run again.

### Checks run (pass 3)

C12. The gen-1a log and the lesson rows:

```text
$ head -1 docs/reports/gen-f8.gen-1a.4e0c4ee.gate.log
gate gen-1a at commit 4e0c4ee51ff904e9b40a82884fdd09ee364febd1 (clean)
$ grep -n "passed, .* deselected" docs/reports/gen-f8.gen-1a.4e0c4ee.gate.log
90:4270 passed, 109 deselected in 3702.92s (1:01:42)
$ tail -1 docs/reports/gen-f8.gen-1a.4e0c4ee.gate.log
GATE gen-1a: PASS
$ (non-ASCII bytes, CR, user folders or e-mail addresses in that log)
0, 0, none
$ git show 5217324:docs/reports/gen-f8.gen-1a.4e0c4ee.gate.log | cmp - docs/reports/gen-f8.gen-1a.4e0c4ee.gate.log && echo same
same
$ grep -n "no weight up to" src/specfirst/gen/plant_demog.py
549:    raise RuntimeError(f"no weight up to {cap} kg and height give a body mass index in "
$ grep "^f8-sweep 10 kit" $F/after.out | grep -o "at probes.py[^ ]* [^ ]*"
at probes.py:1298; plant_demog.py:1655
$ git show 5217324:docs/lessons.md | tail -2 | cut -c1-30
| 232 | catalog-4 | catalog@3 an
| 233 | gen-f8 | A verification
```

C13. What the merge brings (WSL for pytest and lessons, `$S/r4.sh`):

```text
$ git diff --stat eb99e42 5217324 -- src tests standard
 src/specfirst/gen/plant_socpt.py   |  21 ++++++--
 src/specfirst/gen/probes.py        |  13 ++++-
 tests/unit/test_gen_plant_socpt.py | 100 +++++++++++++++++++++++++++++++++++++
 3 files changed, 129 insertions(+), 5 deletions(-)
$ git diff --stat 4e0c4ee 5217324 -- src/specfirst/gen src/specfirst/harness src/specfirst/machine src/specfirst/score
(no output)
$ git diff --stat 4e0c4ee 5217324 -- standard/catalog@3 standard/houses/open-default@3 standard/methods standard/accepted@1 env
(no output)
$ grep -n "^DEFAULT" src/specfirst/compile/versions.py
47:DEFAULT_CATALOG = "catalog@3"
48:DEFAULT_HOUSE = "open-default@3"
$ git diff 4e0c4ee 5217324 -- src/specfirst/compile/versions.py | grep "^+ "
+    "catalog@4": "9cd2f65796657b5cb0be438b3494faf0002aaae2",
+    "open-default@4": "3391e89a46dc9e0c3174c4784a57de520e730f7b",
$ git rev-parse 5217324:standard/catalog@4 5217324:standard/houses/open-default@4
9cd2f65796657b5cb0be438b3494faf0002aaae2
3391e89a46dc9e0c3174c4784a57de520e730f7b
$ git diff 4e0c4ee 5217324 -- src/specfirst/gates.py src/specfirst/compile/gate.py
(comment and docstring lines only)
$ git diff 4e0c4ee 5217324 -- tests/unit/test_gates.py tests/unit/test_kit_review.py tests/unit/test_progress.py tests/unit/test_review_loaders.py tests/unit/test_two_scores.py
(docstring and comment lines only)
$ python -m pytest tests/unit/test_catalog4.py -q -p no:cacheprovider     # on 5217324
61 passed in 48.32s
$ python -m specfirst.lessons --against origin/main
lessons: 233 rows, numbered 1 to 233, and none of the new ones is on origin/main
```

Result: SIGNED (pass 3) at 5217324.
- The conditions of pass 2 are met: gen-1a PASS at 4e0c4ee, its log is in
  docs/reports, the placeholders are filled from it, F1 to F4 are fixed as
  wording, and nothing under src/ or tests/ changed after 4e0c4ee except what
  the merge of main brings.
- The merge needs no gate run again (G3).
- Two recommendations, neither blocking:
  - G2: one stale word in the state note;
  - G3: let CI's or one `make test` on 5217324 stand for the whole unit suite
    before base merges.
