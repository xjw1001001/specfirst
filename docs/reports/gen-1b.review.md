# gen-1b: independent review (rule R7)

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write gen-1b,
2026-12-11, pass 1. Correctness only, no style (PLAN.md 2.2, R7).

Commit reviewed: `005aad5` (HEAD of `track/gen`, "gen: the gen-1b report:
specfirst gen check and the units of a study's scope"); the diff
`git diff origin/main...HEAD` (merge base `cf80a27`) for the files of
gen-1b. The generating code is the same as at `c0eca9d`, where the author's
ten studies were written: `git diff --stat c0eca9d..HEAD -- src/` touches
only edit/rebuild.py, resources.py and, in src/specfirst/gen/, command.py,
gate.py, layoutcheck.py, reaches.py (one row of `REACHES_M1`, read by no
generating code) and smefacts.py.

Result: NOT SIGNED. 3 blocking findings (J1, J2, J3), 7 that do not block
(J4 to J10).

## How I reviewed

Read: CLAUDE.md; PLAN.md 2.2, 2.3, 6.4 to 6.8 and 13.5;
docs/decisions/ADR-048.md (all of it, with decisions 1, 4, 8, 9 and 10 in
detail) and ADR-023 decisions 1 to 5; docs/state/gen.md ("Where gen-1b and
gen-2c stand", "What M1 is" to "Parts and gates"); the draft report
docs/reports/gen-1b.md; standard/catalog@3/probes.yaml and the entries
bds.timepoint.handling, bds.eot.record, tfl.percent.format,
tfl.rounding.rule, tfl.decimals.rule, tfl.pvalue.format, tfl.tests.include.

Code, by the diff against `origin/main`: src/specfirst/gates.py ("gen-1b");
src/specfirst/gen/gate.py (M1_SEEDS, design_of, decided, units_of,
nothing_to_check, planted_probe_defects, probes_line, probes_check and the
four `*_m1` checks, with determinism_check and the parts of the CORE and
terms checks they call); pgfix.py (extend_m1), design.py, subjects.py,
sdtm.py, define.py, study.py, terms.py, scopes.py, probes.py, present.py,
command.py (`gen check`), smefacts.py, reaches.py; the three recipe modules
plant_demog.py, plant_vitals.py, plant_socpt.py; core_findings.yaml
(unchanged on the branch). Tests: test_gen_scopes.py, test_gen_subjects.py,
test_gen_gate.py, test_gen_smefacts.py, test_gen_plant_demog.py,
test_gen_plant_vitals.py, test_gen_plant_socpt.py.

Question 1 (each recipe and finder against its catalog probe, and its
planted defect in the tests) was read in two parts by two forks of this
reviewer (same fresh context, no contact with the author): one for
plant_demog, one for plant_vitals and plant_socpt. Their findings are
folded into J5 to J8 below after I checked each cited line myself; their
scripts and outputs are under /root/gen-rest/review-1b/demog and
/root/gen-rest/review-1b/vitals.

The ten studies of the gate seeds that the author kept,
/root/gen-rest/g1b/scratch/first/gen-1b-1 .. gen-1b-10, and their CORE
reports in /root/gen-rest/g1b/core were only read. Every script of mine is
under /root/gen-rest/review-1b/main, outside the checkout; every plant is a
monkeypatch in such a script, in memory. Nothing in the checkout was
changed but this file.

## What I ran, with output

All under WSL, `cd /mnt/d/trial_work/specfirst-gen && . scripts/env.sh`.

Unit tests of the gen files (single files, no hold):

```text
$ pytest -q -p no:cacheprovider tests/unit/test_gen_scopes.py
11 passed in 6.81s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_subjects.py
19 passed in 6.48s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_smefacts.py
8 passed in 3.47s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_gate.py
28 passed in 72.22s (0:01:12)
$ pytest -q -p no:cacheprovider tests/unit/test_gen_plant_demog.py     (fork)
24 passed in 36.54s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_plant_vitals.py    (fork)
60 passed in 167.04s
$ pytest -q -p no:cacheprovider tests/unit/test_gen_plant_socpt.py     (fork)
14 passed in 28.71s
$ python -m specfirst.asciicheck
ASCII check: 1774 files checked, 0 with non-ASCII bytes
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 36 commits, 135 files, 13078 lines scanned; 0 findings
```

The gate's probe check at HEAD on the kept studies (`probecheck.py as-is`:
`gate.probes_check(root, out, /root/gen-rest/g1b/scratch, gate.M1_SEEDS)`;
the folder `first` exists, so nothing is generated):

```text
planted defect: no unit, so no decision of the study to check: nothing to check: 0 decisions apply, 0 pairs of alternatives
planted defect: the records of a logged probe are removed from the data: 2 problems, for example: ae.teae.start: ...
planted defect: a probe is left out of the log: probe two_disposition_events: the twin does not carry it
planted defect: one serious event less in the calibrated column: probe statistic_at_rounding_half: column 'Placebo': the data give 32, 25 and 0 subjects, the log says 'Placebo' with 32, 25 and 1
planted defect: the events of the term at the display threshold are removed: probe term_at_display_threshold: Slow heart rate: 0 subjects in 'High Dose', not 8
seed gen-1b-1: 44 decisions apply, 76 pairs of alternatives; twin: 55 of 55 probes logged and found in the data, and 2 parts of a probe for one table; visible: 25 probes logged and found, and 2 parts of a probe for one table; 0 problems
seed gen-1b-2: 45 decisions apply, 79 pairs of alternatives; twin: 57 of 57 probes logged and found in the data, and 2 parts of a probe for one table; visible: 43 probes logged and found, and 1 parts of a probe for one table; 0 problems
(... seeds 3 to 10 alike: 44 or 45 decisions, 76 or 79 pairs, 0 problems each)
probes_check (as-is): True
```

The same with a plant: every line of a part of a probe for one table
(`<probe>@<family>`) left out of the log (`probecheck.py without-parts`,
`study.read_probes` patched):

```text
(the same five planted defects seen)
seed gen-1b-1: 44 decisions apply, 76 pairs of alternatives; twin: 55 of 55 probes logged and found in the data; visible: 25 probes logged and found; 0 problems
(... every seed: 0 problems)
probes_check (without-parts): True
```

Pairs by entry against pairs by (entry, unit), and the decisions of a
family with no line planted for that family's table (`units.py`; a line of
a part names its family, a line of a recipe of plant_demog, plant_vitals or
plant_socpt is that family's, a line of `probes.RECIPES` the adverse event
summary's, a structural or design line every family's):

```text
gen-1b-1: entries 44, (entry, unit) keys 62 (37 of a family), pairs by entry 76, pairs by (entry, unit) 100; twin lines 57 = 57 found, parts ['category_with_zero_count@tfl-ae-soc-pt', 'statistic_at_rounding_half@tfl-ae-soc-pt']; needed 55; visible lines 27 (parts 2); problems 0
   (entry, unit) of a family with no line planted for that table: tfl.population@tfl-demographics (...randomized_never_dosed); ...; tfl.percent.format@tfl-demographics (pairs met only by ['category_with_zero_count', 'category_with_zero_count@tfl-ae-soc-pt']); tfl.rounding.rule@tfl-demographics (pairs met only by ['statistic_at_rounding_half', 'statistic_at_rounding_half@tfl-ae-soc-pt']); tfl.rounding.rule@tfl-vitals-by-visit (pairs met only by ['statistic_at_rounding_half', 'statistic_at_rounding_half@tfl-ae-soc-pt']); tfl.decimals.rule@tfl-demographics (pairs met only by ['data_decimals_differ_from_stated'])
   planted: the 2 parts left out of the log -> pairs 76, found 55, problems 0 []
(... the same four gaps in every seed; seeds 2, 3, 4, 5, 7, 9: 45 entries, 63 keys, 79 and 109 pairs)
```

(tfl.population is subject-level: the never-dosed subject and the dosed
subject outside the efficacy-evaluable set stand in every table on the set,
so I do not count it as a gap.)

The vital signs table by its hand calculation (`verify.reference_of`, the
reference of gen-2c) under the two rounding rules, on each kept twin
(`vsround.py`):

```text
gen-1b-1: rounding half_even; under half_away_from_zero: differs; 2 differences [...]
gen-1b-2: rounding half_even; under half_away_from_zero: differs; 9 differences [...]
gen-1b-3: rounding half_even; under half_away_from_zero: differs; 1 differences [...]
gen-1b-4: rounding half_even; under half_away_from_zero: identical; 0 differences []
gen-1b-5: rounding half_even; under half_away_from_zero: identical; 0 differences []
gen-1b-6: rounding half_even; under half_away_from_zero: identical; 0 differences []
gen-1b-7: the vital signs table is not included
gen-1b-8: rounding half_even; under half_away_from_zero: identical; 0 differences []
gen-1b-9: rounding half_even; under half_away_from_zero: identical; 0 differences []
gen-1b-10: rounding half_even; under half_away_from_zero: differs; 5 differences [...]
```

The demographics table by plant_demog's hand calculation (`rounding.py`):
the rounding rule changes 1 to 8 cells and the percent format 1 to 9 cells
in every twin (gen-1b-10: one cell, RACEGR1 ASIAN Placebo, for the
rounding), by the base data, not by a probe of that table.

`specfirst gen check` (the report's command):

```text
$ specfirst gen check /root/gen-rest/g1b/scratch/first/gen-1b-2 --no-core
50 files against the hashes of study.json: 0 differ
visible: 43 probes and 1 parts of a probe for one table logged, 79 pairs of alternatives, 0 problems
twin: 57 probes and 2 parts of a probe for one table logged, 79 pairs of alternatives, 0 problems
study: ok
exit 0
```

The SME numbers (the report's command; the folder exists, so it only reads)
and their sums over the 80 lines (`totals.py`):

```text
$ python -m specfirst.gen.smefacts --gen-1b /root/gen-rest/g1b/scratch/first
(80 lines SME-94 to SME-97, then SME-98 and SME-99; exit 0)
SME-97 gen-1b-1 twin: 175 subjects; without a race 1 (1 planted by missing_characteristic_value); ETHNIC NOT REPORTED 0; without a sex 0
SME-97 gen-1b-4 twin: 155 subjects; without a race 3 (3 planted by missing_characteristic_value); ETHNIC NOT REPORTED 0; without a sex 0
SME-97 gen-1b-10 twin: 236 subjects; without a race 1 (1 planted by missing_characteristic_value); ETHNIC NOT REPORTED 0; without a sex 0
(the other seven twins: ETHNIC NOT REPORTED 2)
$ python totals.py sme.out
('94', 'tp1', 'visible') 35821    ('94', 'tp1', 'twin') 46176
('94', 'tp2', 'visible') 6        ('94', 'tp2', 'twin') 15
('94', 'wrong', ...) 0; 0
('95', 'visits', 'visible') 23    ('95', 'visits', 'twin') 36
('95', 'vs', 'visible') 38        ('95', 'vs', 'twin') 58
('95', 'misnamed', ...) 0; 0
('96', 'records', 'visible') 1604 ('96', 'records', 'twin') 2019
('96', 'equal', 'visible') 1596   ('96', 'equal', 'twin') 2003
('96', 'not', 'visible') 5        ('96', 'not', 'twin') 10
('96', 'alone', 'visible') 3      ('96', 'alone', 'twin') 6
('97', 'norace', 'visible') 6     ('97', 'norace', 'twin') 13
('97', 'planted', 'visible') 6    ('97', 'planted', 'twin') 13
('97', 'ethnic_nr', 'visible') 6  ('97', 'ethnic_nr', 'twin') 14
('97', 'nosex', ...) 0; 0
```

CDISC CORE findings on VS in the kept reports (`core.py`, Issue_Details of
the 20 reports):

```text
findings by dataset over 20 reports: [('AE', 14943), ('DM', 272), ('DS', 80), ('EX', 17948), ('SE', 80), ('SV', 27176), ('TA', 60), ('TE', 80), ('TS', 420), ('TV', 80), ('VS', 100)]
20 ('CORE-000510', 'fully executable', 'Split dataset name is not 3 or 4 characters in length.')
20 ('CORE-002061', 'fully executable', 'rule execution error - An unknown exception has occurred')
20 ('CORE-002101', 'fully executable', 'rule evaluation error - preprocessing failed - Error occurred during d')
20 ('CORE-002120', 'fully executable', 'rule evaluation error - operation failed - Error occurred during opera')
20 ('CORE-002121', 'fully executable', 'rule execution error - Rule format error')
```

Define-XML of gen-1b-1, `grep` (`def3.sh`, `def4.sh`):

```text
using: inputs/data/sdtm/define.xml
<ItemRef ItemOID="IT.VS.VSLOBXFL" OrderNumber="13" Mandatory="No" MethodOID="MT.LOBXFL_TIME"/>
<ItemRef ItemOID="IT.VS.VISITNUM" OrderNumber="14" Mandatory="No" KeySequence="4"/>
<ItemRef ItemOID="IT.VS.VSDTC" OrderNumber="18" Mandatory="No" KeySequence="6"/>
<ItemRef ItemOID="IT.VS.VSTPT" OrderNumber="20" Mandatory="No"/>
<ItemRef ItemOID="IT.VS.VSTPTNUM" OrderNumber="21" Mandatory="No" KeySequence="5"/>
<ItemDef OID="IT.VS.VSTPT" Name="VSTPT" DataType="text" Length="30" SASFieldName="VSTPT">
<ItemDef OID="IT.VS.VSTPTNUM" Name="VSTPTNUM" DataType="integer" Length="1" SASFieldName="VSTPTNUM">
<MethodDef OID="MT.LOBXFL_TIME" Name="Method LOBXFL_TIME" Type="Computation">
  <TranslatedText xml:lang="en">Y for the last result of the test on or before the date of first study treatment; on that date a result collected at a time after the time of first study treatment does not count.</TranslatedText>
CL.POSITION: CodedValue="SUPINE"
CL.VSTESTCD: CodedValue="BMI" CodedValue="DIABP" CodedValue="HEIGHT" CodedValue="PULSE" CodedValue="SYSBP" CodedValue="TEMP" CodedValue="WEIGHT"
gen-1b-1 twin CL.POSITION: CodedValue="STANDING" CodedValue="SUPINE"
gen-1b-2 inputs CL.POSITION: CodedValue="STANDING" CodedValue="SUPINE"
```

(The visible data of gen-1b-1 have no standing record; the code list holds
the values the data use.)

The decisions of the tables' analysis sets in the kept studies (`pop.sh`,
the manifest's `tfl.population` by unit):

```text
gen-1b-2: ... tfl-demographics=randomized; tfl-ae-summary=randomized; tfl-ae-soc-pt=safety; tfl-vitals-by-visit=efficacy
gen-1b-3: ... tfl-demographics=efficacy; tfl-ae-summary=safety; tfl-ae-soc-pt=safety; tfl-vitals-by-visit=efficacy
gen-1b-4: ... efficacy for all four tables
gen-1b-7: ... tfl-demographics=randomized; tfl-ae-summary=efficacy; tfl-ae-soc-pt=randomized; tfl-vitals-by-visit=efficacy
gen-1b-9: ... tfl-demographics=randomized; tfl-ae-summary=efficacy; tfl-ae-soc-pt=efficacy; tfl-vitals-by-visit=safety
(gen-1b-1, -5, -6, -8, -10: no table on the efficacy-evaluable set)
```

The note of pop.safety.rule in the logs of probes of the m1 studies
(`h8c.sh`: each line's `reaches["pop.safety.rule"]["note"]` against
`probes.REACHES` (the slice's) and the rows of `reaches.REACHES_M1`):

```text
gen-1b-1: lines with a pop.safety.rule reach: {'slice': 2}
gen-1b-2: lines with a pop.safety.rule reach: {'slice': 4}
gen-1b-3: lines with a pop.safety.rule reach: {'slice': 3}
gen-1b-4: lines with a pop.safety.rule reach: {'slice': 3}
gen-1b-5: lines with a pop.safety.rule reach: {'slice': 3}
gen-1b-6: lines with a pop.safety.rule reach: {'slice': 3}
gen-1b-7: lines with a pop.safety.rule reach: {'slice': 3}
gen-1b-8: lines with a pop.safety.rule reach: {'slice': 3}
gen-1b-9: lines with a pop.safety.rule reach: {'slice': 2}
gen-1b-10: lines with a pop.safety.rule reach: {'slice': 4}
```

Plants and counts of the forks, run again by me from
/root/gen-rest/review-1b/main (in memory, the studies only read):

```text
$ python probe3.py      # the two roles of only_unscheduled_predose_value the unit test does not break (gen-1b-1)
original: []
role two broken: ['SFRUYQ7X-101-037: a value of SYSBP at BASELINE']
role three broken: ['SFRUYQ7X-105-047: the last value of SYSBP on treatment is not unscheduled']
$ python probe4.py      # delta over the size of the vital signs table's own column
smallest delta / own column size: [(0.234, 'gen-1b-6', 'only_unscheduled_predose_value', 22, 'High Dose', 94), ...]
below 0.2: 0 of 80
$ python demog-pairs.py # the by-hand pair test of test_gen_plant_demog.py without each probe's subjects
age_at_cut_points                      pairs checked  30; still different without the probe's subjects: 30
collected_bmi_differs_from_derived     pairs checked  20; still different without the probe's subjects: 20
derived_bmi_with_more_decimals         pairs checked  10; still different without the probe's subjects: 10
group_size_separating_quantiles        pairs checked  10; still different without the probe's subjects: 10
missing_characteristic_value           pairs checked  10; still different without the probe's subjects: 0
race_value_the_map_regroups            pairs checked  10; still different without the probe's subjects: 10
sparse_categorical_row                 pairs checked  10; still different without the probe's subjects: 10
weight_at_screening_and_day_1          pairs checked  10; still different without the probe's subjects: 10
$ python demog-largest.py
gen-1b-4 twin: ... planted BMI 41.496907 rank 2; top three [(42.742, '103-023'), (41.497, '104-019'), ...]
gen-1b-5 twin: ... planted BMI 39.496528 rank 2; top three [(40.2, '102-022'), (39.497, '107-029'), ...]
gen-1b-7 twin: ... planted BMI 49.496547 rank 2; top three [(54.098, '107-014'), (49.497, '106-033'), ...]
(the other nine lines: rank 1)
```

The time points of the public CDISC pilot in the fetch cache
(acdc/ac-dc-app/data/sdtm/vs.xpt, read only, `pilotvs.sh`):

```text
DIABP AFTER LYING DOWN FOR 5 MINUTES     815.0   SUPINE
DIABP    AFTER STANDING FOR 1 MINUTE     816.0 STANDING
DIABP   AFTER STANDING FOR 3 MINUTES     817.0 STANDING
VSTPTREF present: True, VSELTM present: True
```

From the forks (scripts in /root/gen-rest/review-1b/demog and vitals): every
demographics, vital signs and SOC/PT line of the ten twins gives
`present.find(...) == []`, and `detail["decisions"]` equals the study's
view of its table; over the ten twins 0 records of SYSBP, DIABP or PULSE
without VSTPTNUM, 0 positions other than their time point's, 0 repeated VS
keys (USUBJID, VSTESTCD, VISITNUM, VSTPTNUM, VSDTC), 0 visits of VS without
an SV record, 0 unscheduled visits named otherwise than "UNSCHEDULED n.n";
the day-1 probe: RFXSTDTC timed, the screening record VSLOBXFL Y and EPOCH
SCREENING, the day-1 record one hour after the dose with VSLOBXFL empty.

Not finished: a regeneration of gen-1b-1 and gen-1b-7 at HEAD under
`python -m specfirst.resources hold gen-rest-review1b-regen` (to compare
every hash with the kept studies) waited for a heavy slot while all four
were held by other checkouts ("waiting up to 360 min"); I cancelled it,
and it is not counted here.

## Findings

### J1. BLOCKS: the parts of decision 4 for the demographics and vital signs tables are missing, and the probe check counts pairs by entry, so the gate cannot see it

Where: docs/decisions/ADR-048.md:156-164 (decision 4: the recipes that
serve the adverse event summary "serve every table the kit includes, each
for that table's own analysis set, grouping, rounding rule and decimals (a
percentage of a term for SOC/PT; a mean of an integer measurement at a half,
exact in binary, for demographics and vital signs ...)"); ADR-048.md:79
(decision 2: a decision is keyed by its entry and its unit) and decision 9
(a probe "for every pair of alternatives of every M1 decision");
src/specfirst/gen/plant_socpt.py:620-628 (the only parts,
`statistic_at_rounding_half@tfl-ae-soc-pt` and
`category_with_zero_count@tfl-ae-soc-pt`; probes.py:1145 merges no part for
tfl-demographics or tfl-vitals-by-visit); plant_vitals.py:490
(`data_decimals_differ_from_stated` plants for the vital signs table only,
though docs/state/gen.md lists it "also demographics");
src/specfirst/gen/present.py:699-711 (a pair is met when any found line
claims it for `entry.id`, over `probes.slice_entries`, probes.py:1176,
which lists entries, not (entry, unit)).

Failure scenario: the gate counts 44 or 45 entries and 76 or 79 pairs per
seed, where the study decides 62 or 63 (entry, unit) keys with 100 or 109
pairs. Four keys of every seed have no line planted for their table:
tfl.rounding.rule of tfl-demographics and of tfl-vitals-by-visit,
tfl.percent.format and tfl.decimals.rule of tfl-demographics (gen-1b-7
does not include the vital signs table); their pairs are counted as met by
the lines of the adverse event summary or of the other family. With every part left out of the log the gate's own probe
check still passes on all ten seeds (above). On gen-1b-4, -5, -6, -8 and -9
the vital signs table gives the same cells under both rounding rules (its
hand calculation), while REACHES_M1 claims the pair for that table (no row:
always) and the probe check reports 0 problems: the gate gen-1b passes with
an applicable pair of an M1 decision that no probe separates in the twin.
P4 (`verify.mutate_outputs`, which changes one (entry, unit) at a time,
verify.py:497-510) would find that pair unseparated, and a kit on such
data is not written (decision 7). The
demographics pairs are separated in the ten twins by the base data alone
(1 to 8 cells, one cell in gen-1b-10), by chance. The report does not
mention this.

What would settle it: recipes for the parts decision 4 names (a mean of an
integer measurement at a half for demographics and for vital signs, a zero
count for demographics, and a decision whether the decimals probe must
serve demographics), and a probe check that, for an entry of every family,
meets a pair of a family only by a line planted for that family's table
(or a structural or design line), first failing on a plant that leaves the
parts out of the log. An amendment of decisions 4 and 9 through base (pairs
by entry here, per table in P4 of gen-2c) would settle the gate's wording,
but not the vital signs table, unseparated on five of the nine twins that
include it.

### J2. BLOCKS: a number of the report is wrong (R8)

Where: docs/reports/gen-1b.md:212-213, "ETHNIC NOT REPORTED: 6; 16".

Failure scenario: the 80 lines of `smefacts` on the same ten studies sum to
6 in the visible data and 14 in the twin (twins 2, 3, 5, 6, 7, 8 and 9 have
2 each; twins 1, 4 and 10 have 0; `totals.py` above). Every other total of
the section matches (35821; 46176, 6; 15, 23; 36, 38; 58, 1604; 2019,
1596; 2003, 5; 10, 3; 6, 6; 13, range 7.8 to 60.5).

What would settle it: 14 in place of 16.

### J3. BLOCKS: an m1 study's log of probes carries the note of pop.safety.rule that finding H8 found wrong and that m1 corrects

Where: src/specfirst/gen/probes.py:1301 (`"reaches": {entry_id:
REACHES[entry_id] ...}`, the slice's table, for every study);
src/specfirst/gen/reaches.py:39-49 (`_SAFETY_RULE`, the m1 row with the
corrected note); ADR-048.md:114-116 (decision 3: the two texts of H8 "are
corrected with this change") and docs/state/gen.md (base's choice A:
"NO_PROBE_M1 and REACHES_M1's own row of `pop.safety.rule` for m1").

Failure scenario: every line of the ten m1 logs (generator gen-1b.1)
that names pop.safety.rule carries the slice's note, which ends "and only a
table on the safety set reads the rule"; none carries the m1 row's note
(`h8c.sh` above). In gen-1b-2, -3, -4, -7 and -9 a table of the study is on
the efficacy-evaluable set, which reads the rule (the m1 row says so); in
-4, -7 and -9 it is the adverse event summary itself, the table the probes
of `probes.RECIPES` are planted for. So the note is false for those
studies. The file is generated gold of every m1 study and kit. No check
reads this field for m1 (`verify.mutate_outputs` reads REACHES_M1), so no
gate result moves; the generated text is wrong.
`test_the_slice_keeps_the_texts_of_gen_2a_and_m1_has_its_own`
(tests/unit/test_gen_scopes.py:185) pins REACHES_M1, not the m1 log.

What would settle it: `probes.log` takes the m1 rows for a study with a
vector (the row of the family each line serves, or at least `_SAFETY_RULE`),
a unit test that holds the note in an m1 log, and GENERATOR_M1 as decision
8 says.

### J4. Does not block: ADR-048's text is behind base's choice A

Where: ADR-048.md:62-66 (decision 1: "A kit's manifest names its scope
(`scope`)"), ADR-048.md:114-116 (decision 3, H8 corrected "with this
change"), ADR-048.md:241-245 (decision 8: "gen-1b makes the one change of a
slice kit's bytes (the version, decision 1's `scope`, the texts of H8 ...)");
the code: study.py:249 writes `scope` for m1 only, the slice keeps the
texts of gen-2a, and src/specfirst/gen/__init__.py:39 keeps
`GENERATOR = "read-2b.1"` (GENERATOR_M1 = "gen-1b.1", :44). The report's
"Still to come" (gen-1b.md:247-248) names "one `GENERATOR`, "gen-1b.1"",
the string of the m1 version, for a slice version that gen-1b no longer
needs to change.

Failure scenario: a reader of the accepted ADR expects slice manifests with
`scope`, corrected H8 texts in slice kits and a new GENERATOR at the merge
of gen-1b; none is so since 1bc14a5 (base, 2026-12-11), and the ADR has no
amendment saying it.

What would settle it: an amendment of ADR-048 by base that records choice
A, and one sentence in the report on which GENERATOR changes at the merge
and why.

### J5. Does not block: a logged probe can count as found where it cannot separate its pair in the kit's table

Where and scenario:

- sparse_categorical_row: plant_demog.py:977-984 (`_sparse_rows`: "else
  ETHNIC, not shown") and the finder :1060-1083, which checks the p-values
  of the logged row whether the table shows it or not. gen-1b-2 twin (the
  probe on ETHNIC, which the kit's rows do not include): the finder returns
  [] though the probe changes no shown cell; the pair is told apart by the
  p-values of AGEGR1, SEX and RACEGR1 (AGEGR1: chi-square 0.0009 against
  Fisher 0.0008; SEX: 0.0007 against 0.0006) with or without the probe's
  subjects (fork, /root/gen-rest/review-1b/demog/weak.out).
- term_order_differs_between_columns: plant_socpt.py:391 logs `separable:
  False` with no subjects when the sort column pools every treatment
  column, and the finder (:691-694) returns [] for it. Not met in the ten
  twins; soc_frequency_order_not_alphabetical claims the same pair.
- the structural probes (present.py FINDERS: output_shape,
  end_of_treatment_visit_shown, pvalue_column_shown, `_nothing_to_find`)
  are found for any data; every pair of tfl.pvalue.format and the pair
  (last_on_treatment_value, none) of bds.eot.record rest on them alone.
  That is the catalog's kind structural and P4 of gen-2c holds them, but
  the gate gen-1b checks nothing of them.

What would settle it: such lines reported as problems, or the three cases
named in the report's Limits.

### J6. Does not block: finders weaker than the catalog text or than the recipe's own docstring (the kept data are right)

- `_find_after_end` (plant_vitals.py:776) checks a planned visit after the
  last dose with another value, not that the record lies in an analysis
  visit: with the follow-up records moved in memory to study day 92, in no
  window of gen-1b-2, it still returns [] (fork).
- derived_bmi_with_more_decimals (plant_demog.py:789, `_top_bmi` :489):
  the docstring's largest body mass index of the study is not kept once
  later recipes add subjects (the planted value ranks second in the twins
  of gen-1b-4, -5 and -7, for example 39.4965 behind 40.2 in gen-1b-5); the
  finder (:879) checks the dropped digit only.
- `_find_ages` (:565), `_find_races` (:621), `_find_weight` (:742) and
  `_find_collected` (:942) do not check that the subject stands in a
  column of the kit's analysis set (all do, on the ten twins).
- term_frequency_order_not_alphabetical (plant_socpt.py:303, `_measures`
  :345) enforces the order in the highest dose's column, the sort column
  and the sum, not "in every arm" as the catalog says;
  category_with_zero_count@tfl-ae-soc-pt (:583) does not plant an arm whose
  size makes the percentage not a whole number (`varies: decimals`).

What would settle it: the finders check what the catalog asks (or the
docstrings and the report say what is planted).

### J7. Does not block: gaps of R5 in the tests

- The table-level parts of `_find_collected` (plant_demog.py:942) and
  `_find_bmi_decimals` (:879) never decide on the ten twins (the table
  differs with the planted subject removed), and no plant covers them.
- `test_every_pair_a_probe_claims_shows_different_cells_by_hand`
  (tests/unit/test_gen_plant_demog.py:144) passes for 7 of its 8 probes
  with the probe's subjects removed (the base data separate the pairs), so
  it does not test the recipes; their R5 rests on the finders' per-subject
  plants.
- `_undo_only_unscheduled` (tests/unit/test_gen_plant_vitals.py:633)
  breaks only the role only_unscheduled; the finder's two other roles
  (plant_vitals.py:644-658) have no plant in the tests (both fail on a
  plant in memory, `probe3.py` above).
- The m1 branch of `gate.planted_probe_defects` (gate.py:871-894: the
  rounding plant by probe name, the plant of term_at_display_threshold) is
  run by no unit test (`test_the_gate_checks_see_their_planted_defects`
  uses slice seeds); the gate requires the plants at run time (seen above).

What would settle it: plants for these, or a line in the report.

### J8. Does not block: the bound behind `plant_vitals._delta` is not guaranteed

Where: plant_vitals.py:58 (`MARGIN = 40`) and :111-117. `_delta` takes a
fifth of the size of the subject's arm plus 40, "so that the mean of the
column moves by at least 0.2". Nothing holds that the column the table
shows (its own analysis set and grouping, with the subjects of the recipes
planted later) stays within that bound, and the finders check the
difference of the values against delta, not the move of the mean. On the
ten twins the smallest delta over the column size is 0.229 by arm
(fork, probe2) and 0.234 by the table's own column, none below 0.2 of 80
(`probe4.py` above), so no kept probe is lost. What would settle it: the
bound checked by the finder, or a note.

### J9. Does not block: public sources of the SME points

Decision 10 asks for the recommended option "with its public source". The
report gives one for SME-94 (CDISC's public pilot; checked above: the names
and positions match, while the pilot's VSTPTNUM are 815 and 816 and it has
VSTPTREF, which the generator does not take) and for SME-97 (DM RACE
Expected), none for SME-95 (decimal VISITNUM after the planned visit,
"UNSCHEDULED n.n") or SME-96 (a body mass index collected at screening in
every m1 design). What would settle it: the source of each, or "no public
source" said, and the numbers 1, 2 and the missing VSTPTREF named under
SME-94.

### J10. Does not block (as before gen-1b): EPOCH on the first dose date is decided by date

Where: sdtm.py:362-379 (`epoch_of`), SE by date (`_se`). Untimed base
records of the first dose date carry VSLOBXFL Y with EPOCH TREATMENT (fork,
all twins), and in m1 the flag compares times (LOBXFL_TIME) while the epoch
does not. The slice did the same; worth a note for the SME and std tracks,
not a change in this part.

## The questions of the brief

1. Recipes and finders. Every recipe of plant_demog (9), plant_vitals (11)
   and plant_socpt (5 and two parts) reads the view of its own family
   (`p.view(FAMILY)`; plant_socpt reads the summary's view only in
   `_takers`, on purpose, for the column of the count probes) and plants in
   the kit's analysis set, grouping and arms; every line of the ten twins
   is found by its finder and its detail repeats the study's view.
   two_time_points_of_one_parameter_in_one_visit follows the gold value of
   bds.timepoint.handling as decision 4 says (per_timepoint in seeds 1, 3,
   5, 7, 9; one_per_visit in 2, 4, 6, 8, 10). Weaker finders and
   plantings: J5, J6, J8. R5: every finder has a planted defect in the
   tests except two roles of only_unscheduled_predose_value and two
   table-level checks (J7); the recipes' R5 rests on the finders. The per
   table parts of decision 4 for demographics and vital signs do not exist
   (J1).
2. Decision 1. Yes. `pgfix.sample` keeps the slice by default and
   `extend_m1` draws nothing; `subjects.measure` adds no draw for the body
   mass index or the time points; the truth leaves the m1-only fields out
   while empty (`M1_ONLY`); the VS writer gives a slice study the same order,
   flags and texts (time None, time point None). The recipes of m1 take
   named child streams (`p.rng.child(probe, ...)`, for example
   plant_socpt.py:225 and :521), and the recipes of m1 plant nothing in a
   slice study (the log of slice kit 4 keeps its bytes). Held by
   test_gen_scopes.py (11
   passed): the slice vectors of gen-2a by hash, the slice design's fields
   with a planted sampler, and the SDTM, design, truth, study.json and log
   of gen-2a kit 4 by hash.
3. SDTM. VS keys (STUDYID, USUBJID, VSTESTCD, VISITNUM, VSTPTNUM, VSDTC)
   are unique on the ten twins; VSTPT, VSTPTNUM and VSPOS agree with the
   time points; VSLOBXFL follows LOBXFL_TIME, which Define-XML states; an
   unscheduled visit has VISITNUM the planned visit before it plus 0.1 (the
   next free tenth), VISIT "UNSCHEDULED n.n", no VISITDY and an SV record
   with SVUPDES; BMI (C16358, kg/m2 C49671) equals the weight over the
   square of the height of the visit except where a probe plants otherwise
   or removes the weight (3; 6, `baseline_value_of_other_test_only`, said in
   the report); Define-XML has ItemDefs for VSTPT and VSTPTNUM, the keys
   5 and 6, the method and the new terms (the position code list holds
   the values the data use); CORE's only findings on VS are the five rules
   at 20 each that fire once per report (the split-name rule and four
   execution errors), as the report says. Notes: J10; VSLOBXFL is per test, not per time point, as the
   stated method says; no VSTPTREF (Perm in SDTMIG v3.4).
4. The gate. Each check sees its planted defects: the probe check's five
   at HEAD on the kept studies (above), the other three in the author's
   run (not rerun here). It tests the words of PLAN.md 13.5, but
   not decision 9 read with decision 2: the probe check can pass while a
   pair has no probe that separates it, by entry for the entries of every
   family (J1, shown by a plant and by five twins where the vital signs
   table does not separate the rounding rules), and by lines that are
   found without separating (J5). `nothing_to_check` closes the empty
   coverage.
5. Determinism. No clock, no unseeded randomness and no hash-dependent
   order in the new modules (grep; sets are sorted before use, for example
   `_takers`); the author's determinism check passed across hash seed,
   time zone, locale and folder on the ten seeds (report). My own
   regeneration did not get a slot (above).
6. The report. The probe check and `gen check` lines reproduce at HEAD; the
   CORE counts on VS reproduce from the kept reports; the SME totals
   reproduce except ETHNIC NOT REPORTED in the twin (J2). SME-94 to SME-97
   are stated per recommendation, pending SME review; sources are missing
   for two (J9). The Limits are honest on CORE, the spread of the body mass
   index and the probe that cannot be planted, and silent on J1 and J5.
7. Other: J3 (the m1 log's note of pop.safety.rule), J4 (the ADR behind
   choice A).

## What I could not see

- I did not run the gate gen-1b, its determinism check, its CORE check or
  its terms check (heavy; CORE only in a gate or a hold); I relied on the
  author's output and on the kept CORE reports. My regeneration of two
  seeds at HEAD waited for a heavy slot; I cancelled it
  (`python -m specfirst.resources cancel gen-rest-review1b-regen`) when
  this review was written, so it is not counted.
- The vital signs result of J1 uses the reference of gen-2c
  (`verify.reference_of`), not a built grid; P2 holds the two equal on
  the kits the gen-2c report shows.
- Kits of gen-2c, P2, P3 and P4 were not reviewed beyond what gen-1b's
  data feed them.
- The recipes were read in two parts by forks of this reviewer; I checked
  every line they cite that a finding here rests on, not every line they
  read.

## Verdict

NOT SIGNED. J1 makes the gate gen-1b pass where decisions 2, 4 and 9 of
ADR-048 ask for more (and five of the nine twins with a vital signs table
leave its rounding rule unseparated), J2 is a wrong number in the report,
and J3 writes into every m1 study a text that the m1 code itself corrects.
J4 to J10 do not block; most need one line in the report or a plant.

## Pass 2 (2026-12-11, commit ff13ecf)

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-1b; pass 2 of R7. Correctness only, no style.

Commit reviewed: `ff13ecf` (HEAD of `track/gen`), by the diff
`git diff 005aad5..ff13ecf` (16 files): `bdd2965` is the code, `017b45f`
changes comments of probes.py only, `ff13ecf` changes gen-1b.md, gen-2c.md
and docs/state/gen.md only. At this commit the report's J1 section still
holds the placeholder `<<J1-OUTPUT>>` and its SME totals are those of the
studies of `c0eca9d`; the author is making both again (robustness run,
the gate's checks by hand, smefacts). I could not check those numbers
(section "Not checked in pass 2").

Result: NOT SIGNED. Blocking: J11 (a crash in a path of the vital signs
part), J12 (wrong pilot numbers in the report) and pass 1's J2, still
open. J13 to J16 do not block.

### What I read (pass 2)

- CLAUDE.md; PLAN.md 2.2, 2.3, 6.8 and 13.5; docs/decisions/ADR-048.md,
  all of it, with the amendment of gen-1b (proposed: decisions 1, 3 and 8
  for base's choice A); docs/reports/gen-1b.md (J1 to J10, the SME
  numbers, the Limits); docs/reports/gen-2c.md (the compare of slice kits
  after J1); the diff of docs/state/gen.md; pass 1 above.
- Code, all of the diff: plant_demog.py (`_more_decimals`, `_zero_count`,
  `_rounding_half`, `_half_in_columns`, `_resize`, `_move_ages`,
  `_ages_kept`, their finders, `_Hold.ages_hold`); plant_vitals.py
  (`_rounding_half`, `_half_in_cells`, `_resizable`, `_drop_values`,
  `_candidates`, `cells`, `_find_rounding_half`, `_find_after_end`);
  probes.py (`Planter.taken`, `Planter.results`, `at_half`, `PER_TABLE`,
  `all_recipes`, `lines_hold`, `_reach_rows`, `log`); present.py (`keys`,
  `serves`, `coverage`); gate.py (`planted_probe_defects`,
  `probes_check`); terms.py; smefacts.py (`--pilot`). For context:
  `Planter.fresh`, exact.py, reference.py, reaches.py, the finders of
  plant_socpt.py, define.py `_enumerated`, core_findings.yaml.
- Tests: tests/unit/test_gen_parts.py (all of it) and the diffs of
  test_gen_plant_demog.py, test_gen_plant_vitals.py,
  test_gen_reference_vitals.py and test_gen_smefacts.py.

Every script of mine is under /root/gen-rest/review-1b2, outside the
checkout, and every plant is a monkeypatch in memory. The author's folders
under /root/gen-rest/g1b were only read (nothing there is newer than
`c0eca9d`'s run). No gate, kit build, CORE run or study folder was made.
Nothing in the checkout was changed but this file.

### What I ran, with output (pass 2)

All under WSL, `cd /mnt/d/trial_work/specfirst-gen && . scripts/env.sh`,
at `ff13ecf`. Unit tests, single files:

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_parts.py
28 passed in 84.90s (0:01:24)
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_smefacts.py
9 passed in 3.12s
$ python -m pytest -q -p no:cacheprovider \
    tests/unit/test_gen_reference_vitals.py
20 passed in 48.32s
$ python -m pytest -q -p no:cacheprovider \
    tests/unit/test_gen_plant_demog.py
24 passed in 50.27s
$ python -m pytest -q -p no:cacheprovider \
    tests/unit/test_gen_plant_vitals.py
63 passed in 267.97s (0:04:27)
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_gate.py
28 passed in 93.44s (0:01:33)
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_scopes.py
11 passed in 8.44s
```

The twin of each gate seed at HEAD, in memory, as the gate and
test_gen_parts.py make it (`gate.design_of`, `gate.decided`,
`study.simulate`, `sdtm.build`), kept as pickles outside the checkout:

```text
$ python twins.py
gen-1b-1 subjects 176 lines 61
gen-1b-2 subjects 145 lines 63
gen-1b-3 subjects 158 lines 63
gen-1b-4 subjects 155 lines 63
gen-1b-5 subjects 149 lines 63
gen-1b-6 subjects 323 lines 61
gen-1b-7 subjects 220 lines 63
gen-1b-8 subjects 289 lines 61
gen-1b-9 subjects 184 lines 63
gen-1b-10 subjects 255 lines 61
```

J1 on those twins (`j1.py`): `present.keys` and `present.coverage` per
seed; every key whose entry has a pair checked for a serving line
(`present.serves`); then `verify.reference_of` (reference_demog,
reference_vitals) under the view and under the other value of
tfl.rounding.rule, tfl.percent.format and tfl.decimals.rule, with the part
and with its values undone. "Own cell" is the part's cell, the table cut
to the AGE row (demographics) or to the line's parameter and visit (vital
signs); its texts under the view's rule, then the other rule. Condensed
from j1.out (each line of the output names seed, keys, entries, pairs,
lines and problems; the list is the keys with a pair and no line):

```text
seeds 1, 6, 8, 10: keys 62 (25 per table), entries 44, pairs 100,
  lines 61 found 61, problems 0; keys with a pair and no line: []
seeds 2, 3, 4, 5, 7, 9: keys 63 (25 per table), entries 45, pairs 109,
  lines 63 found 63, problems 0; keys with a pair and no line: []
demographics, own cell Mean (SD) of AGE (part's column, n, mean):
  1  Placebo n 32 197/4    '49.3 (13.88)'   '49.2 (13.88)'
  2  Placebo n 16 185/4    '46.2 (10.02)'   '46.3 (10.02)'
  3  TNB-397.. n 44 209/4  '52.3 (15.96)'   '52.2 (15.96)'
  4  Placebo n 16 241/4    '60.3 (10.64)'   '60.2 (10.64)'
  5  Placebo n 32 213/4    '53.2 (14.17)'   '53.3 (14.17)'
  6  Placebo n 48 205/4    '51.2 (12.68)'   '51.3 (12.68)'
  7  High Dose n 48 201/4  '50.2 (14.74)'   '50.3 (14.74)'
  8  High Dose n 64 213/4  '53.3 (14.39)'   '53.2 (14.39)'
  9  Placebo n 52 209/4    '52.2 (12.919)'  '52.3 (12.919)'
  10 Placebo n 64 209/4    '52.3 (13.24)'   '52.2 (13.24)'
vital signs, own cell Mean (SD) (column, test, visit, n, mean):
  1  High Dose PULSE FOLLOW-UP n 60 281/4   '70.2 (10.21)'  '70.3 (10.21)'
  2  Placebo SYSBP WEEK 2 n 16 525/4    '131.2 (14.406)'  '131.3 (14.406)'
  3  Placebo SYSBP WEEK 8 n 32 505/4    '126.2 (13.26)'   '126.3 (13.26)'
  4  Placebo SYSBP WEEK 2 n 16 1041/8 '130.12 (16.970)' '130.13 (16.970)'
  5  Active DIABP WEEK 24 n 100 329/4   '82.2 ( 9.14)'    '82.3 ( 9.14)'
  6  High Dose SYSBP WEEK 24 n 84 493/4 '123.2 (13.58)'   '123.3 (13.58)'
  7  the study does not plan the table (line planted, shown False)
  8  Low Dose PULSE WEEK 4 n 64 285/4   '71.2 (10.55)'    '71.3 (10.55)'
  9  Placebo SYSBP WEEK 24 n 48 533/4   '133.2 (10.86)'   '133.3 (10.86)'
  10 Placebo PULSE WEEK 4 n 64 289/4    '72.2 (10.74)'    '72.3 (10.74)'
whole demographics table under the other rule, cells apart (part undone):
  rounding 4 (3), 3 (3), 4 (3), 4 (4), 8 (7), 11 (10), -, 3 (2), 5 (4),
  3 (2); percent 6 (4), 1 (1), 4 (2), 4 (3), 2 (1), 6 (3), -, 6 (3),
  3 (2), 5 (3); decimals 24 (24), 32 (32), 48 (32), 16 (16), 24 (18),
  60 (40), -, 40 (40), 21 (21), 24 (24)
gen-1b-7, whole table: cannot calculate: Race: Fisher's exact test: the
  table [[0, 1, 0, 0], [1, 6, 6, 4], [5, 10, 6, 4], [1, 0, 0, 0],
  [4, 1, 1, 2], [43, 35, 35, 22]] is too large for an exact sum: the walk
  has a size of 31229288 partial tables, more than 2000000
```

None of the ten twins resizes a column or cell (no `resized` in any
detail). The percent part of gen-1b-2 lies on ETHNIC, which the kit's
rows do not show (1 cell apart with and without it: the Limits say so).

The demographics reference of gen-1b-7 before gen-1b's parts
(`fisher7.py`: the kept twin of `c0eca9d`, /root/gen-rest/g1b/scratch/
first/gen-1b-7, against the twin at HEAD; the nine others are "ok" in
both):

```text
gen-1b-7: kept at c0eca9d: cannot calculate: Race: Fisher's exact test:
  the table [[0, 1, 0, 0], [1, 6, 6, 4], [5, 10, 6, 4], [1, 0, 0, 0],
  [3, 1, 1, 2], [42, 35, 35, 22]] is too large for an exact sum: the walk
  has a size of 26206328 partial ta[bles]
    HEAD: cannot calculate: ... a size of 31229288 partial ta[bles]
```

J11, a plant in memory (`j11.py gen-1b-1`): `plant_vitals._half_in_cells`
answers None for the cells as they are and for the first resized cell,
and runs as written for every later call:

```text
raised TypeError: unsupported operand type(s) for -: 'set' and 'list'
  File ".../src/specfirst/gen/plant_vitals.py", line 725, in
  _half_in_cells
    lost = set(probes.lines_hold(p)) - before
calls of _half_in_cells (only, type of before):
   None set
   ('DIABP', 'FOLLOW-UP', 'Placebo') set
   ('DIABP', 'WEEK 10', 'High Dose') list
```

J14, a plant in memory (`cell.py`): in the row of the vital signs part
(same parameter and analysis visit), one value of another column gets
two decimals more (+0.01); then the own cell and the finder
(`present.find`):

```text
gen-1b-1: own cell before ('70.2 (10.21)', '70.3 (10.21)'), after
  ('70.250 (10.2107)', '70.250 (10.2107)'); the finder: []
gen-1b-3: ... after ('126.250 (13.2568)', '126.250 (13.2568)');
  the finder: []
gen-1b-4: ... after ('130.125 (16.9701)', '130.125 (16.9701)'); the
  finder: ['the table shows the same under both rules of
  tfl.rounding.rule']
gen-1b-6: ... after ('123.250 (13.5850)', '123.250 (13.5850)');
  the finder: []
gen-1b-8: ... after ('71.250 (10.5469)', '71.250 (10.5469)'); the
  finder: ['the table shows the same under both rules of
  tfl.rounding.rule']
gen-1b-2, -5, -9, -10: own cell unchanged (the row's decimals do not
  follow the data); the finder: []
```

The kits of test_gen_parts.py whose part resizes (`resized.py`; the sets
are `reference.people` under the table's view):

```text
gen-1b 2: lines 61, not found []
  statistic_at_rounding_half@tfl-vitals-by-visit: resized {'dropped': 1};
  population randomized, pop.randomized.rule randomized_with_postbaseline
    one subject: dropped DIABP WEEK 4; sets safety True, randomized True,
    efficacy False
gen-1b 9: lines 63, not found []
  statistic_at_rounding_half@tfl-demographics: resized {'lever':
  'withdrawn', 'subjects': 3}; population safety, pop.efficacy.rule
  baseline_and_postbaseline, pop.randomized.rule all_randomized
    three subjects added, stop_day 4; each: safety True, randomized True,
    efficacy False
gen-1b-v3 3: lines 63, not found []
  statistic_at_rounding_half@tfl-vitals-by-visit: resized {'dropped': 2};
  population randomized, pop.efficacy.rule attended_visit
    two subjects: dropped SYSBP WEEK 4; each: safety, randomized and
    efficacy True
gen-1b-v3 10: lines 63, not found []
  statistic_at_rounding_half@tfl-demographics: resized {'lever':
  'not_evaluable', 'subjects': 3}; population efficacy,
  pop.efficacy.rule baseline_and_postbaseline
    three subjects: left efficacy (SYSBP); each: safety True, randomized
    True, efficacy False
```

J8 at HEAD (`j8.py`, as pass 1's probe4.py: delta of each probe of
plant_vitals over the size of the vital signs table's own column):

```text
gate twins: smallest delta / own column size: 0.234 (gen-1b-6,
  delta 22, High Dose 94); below 0.2: 0 of 80
kit 9 of gen-1b (3 subjects added by the part): smallest 0.25
  (delta 26, Active 104); below 0.2: 0 of 8
```

The new term (`ct.py`: `cdisccore.terminology` of CORE's cache, read
only, and `gate.package_problems`):

```text
RACE C74457 UNKNOWN in the package: C17998 extensible False
ETHNIC C66790 UNKNOWN in the package: C17998 extensible False
package_problems: []
terms in terms.CT: 74 of 22 codelists
```

R4 (`det.py`, run twice in separate processes): the SHA-256 (first 16
hex) of the JSON of (log, tables) of the twin, and of the pickle that
twins.py kept in a third process:

```text
$ PYTHONHASHSEED=1 python det.py      $ PYTHONHASHSEED=2 python det.py
gen-1b-1 8a828252abf1b0af kept by twins.py 8a828252abf1b0af   (both)
gen-1b-7 2d0858e0c07d22a6 kept by twins.py 2d0858e0c07d22a6   (both)
gen-1b 9 7edaf9d5549c73aa                                      (both)
gen-1b-v3 3 0a84e8fd1d0f8ec1                                   (both)
```

The pilot's facts (J9, J12):

```text
$ python -m specfirst.gen.smefacts --pilot          (exit 0; wrapped)
SME-94 cdiscpilot01: at a time point: 815 AFTER LYING DOWN FOR 5 MINUTES
  SUPINE VSTPTREF PATIENT SUPINE VSELTM PT5M: 8208; 816 AFTER STANDING
  FOR 1 MINUTE STANDING VSTPTREF PATIENT STANDING VSELTM PT1M: 8204; 817
  AFTER STANDING FOR 3 MINUTES STANDING VSTPTREF PATIENT STANDING VSELTM
  PT3M: 8207
SME-95 cdiscpilot01: 863 visits of a fractional number, 122 named
  UNSCHEDULED and the number (1.1, 1.2, 1.3, 3.1, 4.1, 4.2, 5.1, 6.1,
  7.1, 8.2, 9.2, 9.3, 10.2, 11.2, 12.1, 13.1); the others: 3.5 AMBUL ECG
  PLACEMENT: 208; 8.1 WEEK 10 (T): 156; 9.1 WEEK 14 (T): 141; 10.1 WEEK
  18 (T): 124; 11.1 WEEK 22 (T): 112; VS records at them: 2070, 10 at an
  unscheduled visit; SV has SVUPDES: no
SME-96 cdiscpilot01: 0 VS records of BMI
```

### Findings (pass 2)

#### J11. BLOCKS: the vital signs part crashes after a resize that fails

Where: src/specfirst/gen/plant_vitals.py:638, in `_rounding_half`:

```python
        for subject, _, before in dropped:
            subject.vitals = before
```

The loop rebinds `before`, the set of problems of the lines before the
part (line 621), to a subject's list of records.

Failure scenario: no cell fits as it is, and the first cell of
`_resizable` that `_drop_values` resizes does not give a half. Its undo
leaves `before` a list; the next resized cell reaches
`set(probes.lines_hold(p)) - before` (line 725) and raises TypeError, so
a design where only a later cell fits cannot be generated (a crash, not
wrong data). Shown by j11.py on gen-1b-1 above. No gate twin resizes,
and the two RESIZED kits of the vital signs table fit at their first
cell, so no test reaches it.

What would settle it: another name for the loop variable, and a unit
test with this plant (the first resized cell refused) that reaches a
later cell.

#### J12. BLOCKS: two wrong pilot numbers, not the command's output (R8)

Where: docs/reports/gen-1b.md, SME-95: "1.1 to 13.1, 21 numbers"; the
pilot block at the end of the section: "SV unscheduled 863 of 3559", from
"a script of the session in its scratch folder, not committed", while
J9's text says `smefacts --pilot` gives these facts.

Failure scenario: `smefacts --pilot` names 16 numbers of visits called
UNSCHEDULED, not 21 (21 counts also the planned 3.5, 8.1, 9.1, 10.1 and
11.1), and the 863 SV records are those of a fractional VISITNUM, of
which 122 are named UNSCHEDULED. An SME reading SME-95 gets the wrong
count.

What would settle it: the block replaced by the command
`python -m specfirst.gen.smefacts --pilot` and its output (above), and
the SME-95 text made to agree with it.

#### J13. Does not block: gen-1b-7's demographics table is not calculable

Where: reference_demog's Fisher test, bounded by `exact.MAX_TABLES`
(2,000,000; exact.py:71); gen-1b-7's Race table (6 by 4) needs a walk of
31,229,288 partial tables at HEAD and of 26,206,328 at `c0eca9d`: the
refusal predates gen-1b's parts.

Failure scenario: a J1 output that claims the hand calculation of the
demographics table for every seed cannot hold for gen-1b-7; there, the
own cell is apart only with the table cut to the AGE row (above).

What would settle it: the J1 output saying how gen-1b-7's table is
compared, or a line in the Limits. (What P2 of gen-2c does with a kit of
this design I did not check.)

#### J14. Does not block: the vital signs part's finder does not check its cell

Where: plant_vitals.py:843-860 (`_find_rounding_half`): the cell's mean
is held at a half at `detail["decimals"]`, the logged number, and then
only `one.rows == two.rows` over the whole table is tested.
tests/unit/test_gen_parts.py:116
(`test_the_mean_of_a_vital_sign_lies_at_a_half_and_prints_apart`) holds
the logged decimals too and does not compare the cell. The demographics
finder compares its own cell (plant_demog.py:1876).

Failure scenario: data where the row's decimals grow (a value of another
column with more decimals, under relative_to_data): the part's cell
prints alike under both rules and the finder still returns [] whenever
another cell differs. cell.py above: 3 of the 9 twins with the table
(gen-1b-1, -3, -6). The kept twins are right: the own cell prints apart
in all nine (j1.py). The recipe itself is sound: at a half at the row's
decimals (`_row_decimals`), with the even digit `probes.at_half` asks,
the two rules print the cell apart.

What would settle it: the finder computes the row's decimals and
compares the part's cell (as the demographics finder does), with this
plant in the tests; or a line in the Limits beside J5.

#### J15. Does not block: age moves after a demographics lever are not rechecked

Where: plant_demog.py:1685 (`_half_in_columns` keeps a move when
`held.ages_hold(p.people)`), 1934 (`ages_hold`) and 1898/2007
(`_Hold.column_of`, taken when the hold is made). `lines_hold` runs after
the lever (`problems` in `_rounding_half`), not after the age moves that
follow it.

Failure scenario: after "not_evaluable", the subjects who left the
efficacy set still count in their column for `ages_hold`, so a move can
pass it while the quartile line (group_size_separating_quantiles) of the
actual table no longer holds. The gate's probe check would then report
the line not found: a failed gate, not wrong data. Not met: no gate twin
uses a lever, and the RESIZED kits find every line (resized.py above).

What would settle it: `lines_hold` after the moves in the lever branch
(as `_half_in_cells` of plant_vitals does), or a line in the Limits.

#### J16. Does not block: smaller points

- The "withdrawn" lever (plant_demog.py `_resize`) checks
  tfl.population, not pop.randomized.rule: under
  randomized_with_postbaseline its subjects (no value after day 1) do not
  enter the column, the size does not fit and the lever is undone.
  Harmless; a wasted try.
- No test holds which lever a RESIZED kit takes (resized.py: gen-1b 9
  withdrawn, gen-1b-v3 10 not_evaluable, gen-1b 2 and gen-1b-v3 3
  dropped); a change that stops a lever from ever applying would pass
  `test_a_column_or_cell_gets_the_size_a_half_needs` as long as another
  lever fits.
- The report's J3 says the m1 log writes "the row of REACHES_M1 of the
  table each line serves"; `probes._reach_rows` writes, per entry, the
  row of every family of REACHES_M1 that has one (entry -> family ->
  row), as ADR-048's amendment says.

### The questions of the brief (pass 2)

1. J1 to J10: J1 and J3 are settled in code, J4 by an amendment that
   waits for base, J5 to J10 by fixes, plants or lines of the Limits
   (verdicts below). J2 is not settled at `ff13ecf`.
2. J1 in detail. Every gate twin at HEAD carries a line for every
   (entry, table) key whose entry has a pair, and every line is found
   (62 or 63 keys, 25 of them per table; 0 problems; no key with a pair
   and no line). The probe check counts by (entry, table):
   `present.keys` gives an entry read by several families one key per
   family, `present.serves` lets a line of a `PER_TABLE` probe serve only
   its own family, `gate.probes_check` counts over those keys, and
   `gate.planted_probe_defects` plants a log without the parts and
   requires "tfl.rounding.rule (tfl-demographics)". The rounding parts
   print their own cell apart under the two rules in the demographics
   table of all ten twins and in the vital signs table of all nine that
   include it (reference_demog, reference_vitals; gen-1b-7's
   demographics table only cut to the AGE row, J13). Pass 1's "five of
   the nine leave the rounding rule unseparated" no longer holds.
3. The levers. `_resize` and `_drop_values` keep a size only when
   `lines_hold` holds; what `lines_hold` cannot see is what the finders
   do not check: J8's bound (measured 0.25 on gen-1b kit 9 with three
   subjects added; 0.234 on the gate twins; none below 0.2), and the
   age moves of J15. The undo is complete: "withdrawn" removes the added
   subjects (`Planter.fresh` changes nothing else; the only `on_fresh`
   hook, `_Hold.keep`, changes the new subject only); "not_evaluable"
   and `_drop_values` put back the lists they replaced (one record per
   subject and cell, `_candidates`). J11 is a slip in the loop variable
   of that undo, which clobbers `before`; the records are put back.
   Premises and sets: the added subjects are in the safety and
   randomized sets and not the efficacy-evaluable set, those of
   "not_evaluable" leave the efficacy-evaluable set only, the subjects
   of the dropped values stay in the table's set (resized.py); no
   premise of
   REACHES_M1 (a randomization for every subject with an arm, among
   others) is touched; core_findings.yaml ties no explanation to these
   subjects and needs none unless CORE reports them (not run, below).
   R5: `test_a_size_that_is_undone_is_missed` fails the finders on each
   undo of the four RESIZED kits (both levers and the dropped values).
4. R4: the twins of gen-1b-1 and gen-1b-7 and of the kits gen-1b 9 and
   gen-1b-v3 3 hash the same under PYTHONHASHSEED 1 and 2 and in a third
   process (det.py). By reading: sets are used for membership or sorted,
   each new random draw is a seeded child stream
   (`p.rng.child(probe, "withdrawn")`), the dicts are built in a fixed
   order. The gate's determinism check itself I did not run.
5. Slice kits: the parts are planted in m1 only (`"@" not in probe or
   vector is not None`), `Planter.taken` and `Planter.results` are read
   by m1 code only, `_reach_rows` gives a slice study REACHES, and
   define.xml lists only the terms the data use (`_enumerated`), so the
   new UNKNOWN of RACE and ETHNIC reaches no slice file. The author's
   compare at `bdd2965` (gen-2c.md: "files: 1326 and 1326; only in one:
   0; differ: 0") stands for `ff13ecf`, whose two later commits change
   comments and documents only. I did not run the compare again.
6. The report's numbers: not yet committed (below).

### Verdicts on pass 1's findings

- J1: settled in code (question 2). The report's J1 output is still a
  placeholder; J13 and J14 are notes on it.
- J2: NOT settled. At `ff13ecf` the SME section still gives the totals of
  `c0eca9d`'s studies, "ETHNIC NOT REPORTED: 6; 16" among them, while
  J2's text says they were recomputed on `bdd2965`. Waiting for the
  author's numbers; still BLOCKS.
- J3: settled (`probes._reach_rows`, held by
  `test_an_m1_log_names_the_rows_of_its_tables`); a wording point in J16.
- J4: settled as far as gen-1b goes: the amendment is written and the
  code agrees with it (`GENERATOR` "read-2b.1", `GENERATOR_M1`
  "gen-1b.1"); it waits for base's approval.
- J5: settled by a line of the Limits; J14 is a further case of it.
- J6: settled: `_find_after_end` holds the window, with a plant
  (`test_a_value_after_the_end_outside_every_window_is_missed`); the
  other weak finders are in the Limits.
- J7: settled: plants for the two roles of
  `only_unscheduled_predose_value` and for the m1 branch of
  `gate.planted_probe_defects`; the rest is in the Limits.
- J8: settled by a line of the Limits; my measure at HEAD agrees (0.234,
  and 0.25 with the "withdrawn" lever).
- J9: settled in code (`smefacts --pilot`, tested; sources or "no public
  source" given); the report does not show its output and has the wrong
  count of J12.
- J10: settled by a line of the Limits.

### Not checked in pass 2

- The report's `<<J1-OUTPUT>>`, the SME totals on the studies of
  `bdd2965` or later, the robustness run and the gate's checks by hand:
  not in the report at `ff13ecf`, and nothing newer than `c0eca9d`'s run
  under /root/gen-rest/g1b. A reviewer must hold them to their output
  files when they come (J2; J13 for gen-1b-7).
- The gate gen-1b at HEAD with its determinism, CORE and terms checks;
  CORE on data with the subjects the levers add (withdrawn on day 3 to
  5) or with RACE UNKNOWN (in the package, ct.py; not run through CORE).
- P2 of gen-2c on a kit of gen-1b-7's design (J13).

### Verdict (pass 2)

NOT SIGNED. J11 is a crash in the retry path of the vital signs part (a
one-line fix and a plant), J12 two wrong pilot numbers in the report
from an uncommitted script, and pass 1's J2 is still open; the J1 output
and the SME totals are not yet in the report and were not checked. J13
to J16 do not block. To sign: J11 fixed with its test, and the report's
numbers (J1 output, SME totals, the pilot block by `smefacts --pilot`)
committed and held to their output files.

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-1b

## Pass 3 (2026-12-11, commit 67d9f0d)

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-1b; pass 3 of R7. Correctness only, no style.

Commit reviewed: `67d9f0d` (HEAD of `track/gen`). Its code is that of
`379d35d`: `git diff ff13ecf..HEAD -- src/ tests/` lies in 379d35d
(plant_demog.py, plant_vitals.py, tests/unit/test_gen_parts.py); 67d9f0d
changes docs/ only.

Result: NOT SIGNED. Blocking: J17 (the vital signs part, as changed for
J14, takes a cell that the kit's planned table does not show before it
gives a shown cell a size, and the probe check counts it; the report gives
a wrong reason for the change it made to kit 2 of gen-1b). J18 and J19 do
not block. J2 and J11 to J16 are settled; J14's change of the recipe is
the cause of J17.

### What I read (pass 3)

- CLAUDE.md; PLAN.md 13.5 (gen-1, gen-2); ADR-048 decisions 4, 5, 7, 9
  and the amendment of gen-1b; docs/state/gen.md (the lines of 379d35d);
  passes 1 and 2 above.
- docs/reports/gen-1b.md, all of it; docs/reports/gen-2c.md (the slice
  compares after J1 and after 379d35d).
- `git diff ff13ecf..HEAD -- src/ tests/ docs/` and around it:
  plant_vitals.py (`cells`, `_row_decimals`, `_rounding_half`,
  `_half_in_cells`, `mean_texts`, `_resizable`, `_drop_values`,
  `_candidates`, `_move_values`, `_find_rounding_half`, `_shown`,
  `_scope`); plant_demog.py (`_rounding_half`, `_half_in_columns`,
  `_resize`, `_move_ages`, `_Hold`, the line of `_pvalue_limit` and
  `_find_pvalue`, `texts`, `pvalue`, `_SPARSE_WALK`); probes.py
  (`lines_hold`, `all_recipes`, `plant`, `PER_TABLE`); present.py
  (`keys`, `serves`, `coverage`); reference_vitals.py (`table`,
  `analysis_records`); tests/unit/test_gen_parts.py, all of it.
- The author's files, read only: in the gen session's scratch folder
  g1bdry.py, g1bdry2.out, all2.sh, all2_inner.sh, all2.out, robust.py,
  robust.sh, robust.out, robust1.out, robust2.out, robsum.txt,
  smetotals.py, smetotals.out, sme2.txt, smepilot.txt, slicecmp.py,
  slicecmp_diff.py, slicecmp5.sh, slicecmp5.out, ut1.sh, ut1.out,
  walk.out, plants/plant_j3.py, plant_j11.py, plant_j14.py,
  plant_j15.py; /root/gen-rest/g1b/sme2.txt and smepilot.txt (the same
  bytes); the kept studies /root/gen-rest/g1b/scratch2/first (379d35d)
  and /root/gen-rest/g1b/scratch/first (c0eca9d).

Every script of mine is under /root/gen-rest/review-1b3, outside the
checkout; every plant is in memory. No gate, kit build, CORE run or study
folder was made; nothing on GitHub; no model call. Nothing in the checkout
was changed but this file.

### What I ran, with output (pass 3)

All under WSL, `cd /mnt/d/trial_work/specfirst-gen && . scripts/env.sh`,
at `67d9f0d`; every output is a file of /root/gen-rest/review-1b3.

The unit tests and the author's four plants, one test each (`units.sh`;
P is the folder plants/ of the gen session's scratch):

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_parts.py
32 passed in 112.97s (0:01:52)
$ PYTHONPATH=P python -m pytest -q -p no:cacheprovider --tb=line \
    -p plant_j11 tests/unit/test_gen_parts.py::\
test_a_cell_given_a_size_that_takes_no_half_gets_its_values_back
.../src/specfirst/gen/plant_vitals.py:719: TypeError: unsupported
  operand type(s) for -: 'set' and 'list'
1 failed in 9.00s
$ ... -p plant_j14 ...::test_a_cell_that_prints_alike_is_missed
tests/unit/test_gen_parts.py:174: AssertionError: ('gen-1b-4', [])
1 failed in 48.49s
$ ... -p plant_j15 ...::\
test_a_move_that_loses_a_line_planted_before_is_passed_over
tests/unit/test_gen_parts.py:530: Failed: DID NOT RAISE RuntimeError
1 failed in 10.83s
$ ... -p plant_j3 ...::test_an_m1_log_names_the_rows_of_its_tables
tests/unit/test_gen_parts.py:562: AssertionError: gen-1b-2
1 failed in 51.97s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_scopes.py
11 passed in 7.80s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_smefacts.py
9 passed in 3.78s
```

The SME totals by my own script (`tot3.py`: one regular expression per
point over the whole line, each line must match; not smetotals.py), on
/root/gen-rest/g1b/sme2.txt, visible; twin:

```text
$ python3 tot3.py /root/gen-rest/g1b/sme2.txt
lines parsed 80
94 tp1 36103; 46956          94 tp2 6; 15
94 other position 0; 0       94 later subjects 4; 10
94 no position 21184; 28003  94 datasets with tp2 4; 10
95 visits 23; 36             95 other 0; 0           95 vs 38; 58
96 rec 1615; 2054            96 eq 1607; 2038
96 ne 5; 10                  96 wo 3; 6
97 subj 1615; 2054           97 norace 6; 13         97 pl 6; 13
97 enr 6; 17                 97 nosex 0; 0
visible range (10.5, 60.5)   twin range (7.8, 56.5)
unscheduled numbers, both: 1.1, 2.1, 3.1, 5.1, 7.1, 13.1
twin per seed: unscheduled [3, 4, 4, 4, 4, 3, 4, 3, 4, 3];
  norace [1, 2, 1, 3, 1, 1, 1, 1, 1, 1];
  ETHNIC NR [0, 2, 2, 0, 2, 3, 2, 2, 2, 2]
visible per seed: unscheduled [1, 3, 2, 2, 4, 3, 3, 0, 3, 2];
  norace [0, 2, 1, 2, 0, 0, 0, 0, 1, 0]
probes of the subjects, SME-95: only_unscheduled_predose_value 14; 20,
  unscheduled_record_inside_window 5; 10,
  postbaseline_value_but_visit_missed 4; 6 (23; 36), and lines that
  name the same subjects (term_at_display_threshold 1; 3, ...)
SME-96 not equal: collected_bmi_differs_from_derived 5; 10 (and lines
  naming the same subjects); without: baseline_value_of_other_test_only
  3; 6
```

The report's blocks against their files, and the sparse row of each kept
study against its ETHNIC NOT REPORTED (`quotes3.py`; a quoted line ending
"(...)" must start a line of the file):

```text
$ python3 quotes3.py
gate checks run again (g1bdry2.out): 58 lines quoted, 0 not found
pilot (smepilot.txt): 4 lines quoted, 0 not found
totals (smetotals.out): 24 lines quoted, 0 not found
smefacts (sme2.txt): 6 lines quoted, 0 not found
robustness (robsum.txt): 8 lines quoted, 0 not found
ut1.out has '370 passed in 690.47s (0:11:30)': True
robust.out == robust1.out: True
gen-1b-2 twin: sparse row [('ETHNIC', 'NOT REPORTED', 2, 2)];
  ETHNIC NOT REPORTED 2
gen-1b-6 twin: sparse row [('ETHNIC', 'NOT REPORTED', 3, 3)];
  ETHNIC NOT REPORTED 3
(20 datasets: equal where the row is on ETHNIC, 0 where it is on
RACEGR1 (gen-1b-1, gen-1b-4) or not planted)
```

The walk sizes of the refused tables, past the report's 150 characters
(robust1.out):

```text
REFUSED gen-1b-v3 2 tfl-demographics Race: ... the walk has a size of
  2767806500 partial
REFUSED gen-1b-v3 5 tfl-demographics Age group: ... the walk has a size
  of 88149056 partial tables, more than 2000
```

The subjects of the kept studies, c0eca9d (scratch/first) against 379d35d
(scratch2/first), and every line that carries `resized` (`subjects3.py`):

```text
$ python3 subjects3.py
gen-1b-1 twin 175 -> 176 ... gen-1b-10 twin 236 -> 255
(each seed, visible and twin) resized lines: []
total 3623 3669
```

Kit 2 of the set gen-1b (resized by `dropped` at ff13ecf, pass 2; no
longer in RESIZED) made in memory with HEAD's modules and with
plant_vitals or plant_demog of ff13ecf exec'd into the module, as the
author's plants do (`kit2.py`; the vital signs part, condensed):

```text
$ python kit2.py head
  DIABP FOLLOW-UP 'TNB-108 50 mg once daily' n 60 resized None
  shown False
$ python kit2.py old-vitals
  DIABP WEEK 4 'TNB-108 100 mg once daily' n 64 resized {'dropped': 1}
  shown True
$ python kit2.py old-demog
  DIABP FOLLOW-UP 'TNB-108 50 mg once daily' n 60 resized None
  shown False
$ python kit2.py old-both
  DIABP WEEK 4 'TNB-108 100 mg once daily' n 64 resized {'dropped': 1}
  shown True
(in all four: 235 subjects, 61 lines; the demographics part AGE,
'TNB-108 100 mg once daily', n 80, no lever; sparse_categorical_row on
ETHNIC, 2 added)
```

Where the vital signs part lies, and whether the kit's own table (its
view, its lists) prints apart under the two rules of tfl.rounding.rule
(`vis3.py`: the ten kept twins of 379d35d, then the twins of kits 1 to 10
of gen-1b, gen-1b-v3 and gen-2c made in memory):

```text
$ python vis3.py gen-1b gen-1b-v3 gen-2c
gate gen-1b-1 .. gen-1b-10: shown True, the table apart (1 to 9
  cells); gen-1b-7: shown False, the study does not plan the table
gen-1b 2: part DIABP FOLLOW-UP TNB-108 50 mg once daily n 60 resized
  None shown False the table does not show the visit FOLLOW-UP; own
  cell ('80.2', '80.3'); the kit's table under the two rules: ALIKE
the other 29 kits: shown True and the table apart (1 to 11 cells), or
  the study does not plan the table (gen-1b 7, gen-1b-v3 7, gen-2c 7)
vis3 done
exit 0
```

`mean_texts` against the whole table (`cells3.py`): first the part's cell
of each kept twin under its own view against the cell of the whole
vital signs table cut to its parameter (its own lists when shown, every
analysis visit when not), both rules; then views made of every
combination of the values of tfl.vs.layout, tfl.decimals.rule and
tfl.columns.total that the ten logs carry, the part's parameter at four
analysis visits, every column, both rules:

```text
$ python cells3.py
values met in the ten logs: tfl.vs.layout side_by_side, stacked;
  tfl.decimals.rule relative_to_data and two stated_decimals; ...
gen-1b-1: PULSE FOLLOW-UP High Dose shown True layout side_by_side
  decimals relative_to_data total none: mean_texts ('70.2', '70.3')
  whole table ('70.2', '70.3') same
(gen-1b-2 to gen-1b-10 the same way: same; gen-1b-4 ('130.12',
'130.13') with total active_arms, gen-1b-6 stacked, gen-1b-7 shown
False, gen-1b-9 stacked, stated_decimals, total all_arms)
cells checked 4822 mismatches 0
combinations met (layout, decimals, Total column, visit listed):
  the 16 of {side_by_side, stacked} x {relative_to_data,
  stated_decimals} x {False, True} x {False, True}
exit 0
```

R4 of the new code on the kits whose parts take a lever and on kit 2 of
gen-1b (`det3.py`, SHA-256 of the JSON of log and SDTM, first 16 hex):

```text
$ PYTHONHASHSEED=1 python det3.py
gen-1b 9 7edaf9d5549c73aa resized [{'lever': 'withdrawn',
  'subjects': 3}]
gen-1b-v3 3 0a84e8fd1d0f8ec1 resized [{'dropped': 2}]
gen-1b-v3 10 155583ba52e12090 resized [{'lever': 'not_evaluable',
  'subjects': 3}]
gen-1b 2 11d219daf999dca2 resized []
$ cd /tmp && PYTHONHASHSEED=2 TZ=Pacific/Kiritimati LC_ALL=C \
    python det3.py
(the same four lines)
```

The digests of gen-1b 9 and gen-1b-v3 3 are those pass 2 had at ff13ecf
(det.py, same digest): 379d35d changed neither kit.

### Findings (pass 3)

#### J17. BLOCKS: the vital signs part in a cell its planned table hides

The part takes a cell that a planned table does not show before it gives
a shown cell a size, and the probe check counts it.

Where: src/specfirst/gen/plant_vitals.py, `_rounding_half` (:621-625:
`_half_in_cells` on every cell as it stands first, `_resizable` only
after) and `_half_in_cells` (:707-719: a cell the table does not show is
sorted after the shown ones, but taken as it stands whenever `mean_texts`
of the table cut to that cell prints it apart); `_find_rounding_half`
(:872-881: the same test, so such a line is found);
tests/unit/test_gen_parts.py:402 (`RESIZED` without kit 2 of gen-1b);
docs/reports/gen-1b.md:339-340 (J16: "Kit 2 of gen-1b needs no lever
since the sparse row moved off RACEGR1 (J13)").

Failure scenario: at ff13ecf a cell as it stands was kept only when the
whole table printed apart under the two rules or could not be made
(`one is None or one.rows != two.rows`, ff13ecf plant_vitals.py:724), so
for a planned table a hidden cell was kept only when
that table separated the pair anyway. 379d35d put the part's own cell
of the cut table in its place, which a hidden cell passes. Kit 2 of the
set gen-1b: at ff13ecf the part left one value out of DIABP WEEK 4
(shown); at HEAD it plants DIABP FOLLOW-UP, "the table does not show the
visit FOLLOW-UP", and the kit's own vital signs table prints the same
under both rules of tfl.rounding.rule (vis3.py: ALIKE). The finder gives
[] and `present.coverage` counts tfl.rounding.rule (tfl-vitals-by-visit)
met by the part: J1's failure scenario on this kit (P4 of gen-2c finds
the pair unseparated and the kit is not written, decision 7). The cause
is plant_vitals of 379d35d (kit2.py: with plant_vitals of ff13ecf the kit
takes `{'dropped': 1}` again; with plant_demog of ff13ecf alone nothing
changes), not the sparse row, which lies on ETHNIC under both. Taking
kit 2 out of RESIZED removed the one test that failed on it. Not met on
the ten gate seeds (their parts are shown wherever the study plans the
table, as test_the_mean_of_a_vital_sign_lies_at_a_half_and_prints_apart
holds, and every such table prints apart) nor on the other 29 kits of
vis3.py; the robustness run cannot see it, it runs the finders.

What would settle it: for a table the study plans, a cell it does not
show only when no shown cell can carry the half, a cell given a size
included (or, as at ff13ecf, only when the kit's table prints apart under
the two rules); the finder reports a part in a cell a planned table does
not show unless that table prints apart; a test on kit 2 of gen-1b (back
in RESIZED, or `shown` held for the kits of the sets as the gate seeds
hold it) that fails on the code of 379d35d; the J16 sentence corrected.

#### J18. Does not block: the reason the report gives for 3669 subjects

Where: docs/reports/gen-1b.md:437-438, "The levers add subjects (3669 a
build, 3623 before)".

Failure scenario: no study of that run takes a lever: no line of the ten
logs of scratch2/first, visible or twin, carries `resized`
(subjects3.py), and the twins of the gate seeds had their 2054 subjects
already at ff13ecf (pass 2, twins.py: 176, 145, 158, 155, 149, 323, 220,
289, 184, 255, as now). The 46 came with the parts of bdd2965 and the
choices of the recipes that moved with them (gen-1b-10's twin alone has
19 more). A reader takes the gate for a run of the levers; only the unit
tests and the robustness run reach them.

What would settle it: the sentence corrected.

#### J19. Does not block: small slips of the report

- docs/reports/gen-1b.md:640-641: "kits 2 and 5 of the set gen-1b-v3 (88
  million and 2.8 billion partial tables)": robust1.out gives kit 2
  2,767,806,500 (Race) and kit 5 88,149,056 (Age group); swapped.
- docs/reports/gen-1b.md:561-562: the block of
  tests/unit/test_gen_smefacts.py says "8 passed in 4.27s"; the file has
  9 tests at HEAD (9 passed above, and at ff13ecf in pass 2), so the
  output predates the section that says it is recomputed.
- The robustness run stopped at its 51st case, before its summary
  ("parts planted: ..."), so "every part planted in every design" rests
  on 0 FAILED and 0 PROBLEMS, not on a count; the 20 designs of gen-rob
  11 to 30 waited for a slot when the report was committed (robust2.out)
  and are in no number.

What would settle it: the three corrected.

### Verdicts on pass 2's findings (and J2)

- J11: settled. The loop variable is `records` (plant_vitals.py:637);
  `test_a_cell_given_a_size_that_takes_no_half_gets_its_values_back`
  refuses the first cell given a size in kit 3 of gen-1b-v3, holds that
  its values come back and that a later cell carries the half, and fails
  on plant_j11 with the TypeError (above).
- J12: settled. The pilot block is the output of `python -m
  specfirst.gen.smefacts --pilot` line for line (quotes3.py); SME-95
  says 863 visits of a fractional number, 122 named UNSCHEDULED with 16
  numbers, the five planned fractional visits, 2070 VS records with 10
  at an unscheduled visit and no SVUPDES, as the output does.
- J13: settled by the Limits (31,229,288 and 26,206,328 as in pass 2 and
  robust1.out).
- J14: settled as asked: `mean_texts` gives the part's own cell under
  both rules to the recipe and to the finder;
  `test_a_cell_that_prints_alike_is_missed` fails on plant_j14
  (gen-1b-4). The same change in the recipe causes J17.
- J15: settled: `lines_hold` after each move `_half_in_columns` would
  keep, with the ages and the p-value line put back when a line is lost;
  `test_a_move_that_loses_a_line_planted_before_is_passed_over` fails on
  plant_j15. The demographics part is planted before the vital signs
  part (`probes.all_recipes`), so the RuntimeError it expects is the
  demographics part's.
- J16: settled for the lever (`_resize` gives None for "withdrawn" under
  randomized_with_postbaseline), for the test of the levers
  (`test_each_lever_is_taken_where_it_is_needed`) and for the wording of
  J3; its sentence on kit 2 is wrong (J17).
- J2 (pass 1): settled. My own sums of the 80 lines agree with every
  total of the report and of smetotals.out, and the readings beside them
  hold: time point 2 in every twin and in 4 visible datasets, one subject
  each; the unscheduled visits only of the three probes named; each body
  mass index not equal a subject of collected_bmi_differs_from_derived,
  each without a weight or height one of
  baseline_value_of_other_test_only; ETHNIC NOT REPORTED the sparse row's
  subjects on ETHNIC in all 20 datasets (2 or 3, in 8 twins); 0 to 3
  subjects without a race a dataset; 7.8 to 60.5 kg/m2.

J1 and J3 to J10 at HEAD: J3 to J10 stay settled (the new code touches
none of their places; the plant of J3 still fails its test; the moves of
the vital signs part, J8's, are those of ff13ecf). J1 holds on the gate
seeds (62 or 63 decisions, 0 problems, every vital signs part in a cell
its planned table shows, each such table apart) and is reopened by J17
for designs outside them.

### The questions of the brief (pass 3)

1. J11 to J16: above. Each test the report names passes; each of the
   four plants makes its test fail (R5).
2. J2 and J12: every number of "Numbers for SME-94 to SME-97" and every
   pilot line agrees with sme2.txt and smepilot.txt (tot3.py,
   quotes3.py).
3. `lines_hold` runs after every move either part keeps and after every
   lever (the vital signs part checks the cell left out and the moves
   together); what it cannot see is what the finders do not check (J5,
   J6, J8 of the Limits). Every undo is complete: the values and ages
   moved, the p-value line, the lists of records and visits, the
   subjects added (`Planter.fresh` and its hook change only the new
   subject); kits 9 of gen-1b and 3 of gen-1b-v3 keep pass 2's digests.
   `mean_texts` is right as a function (cells3.py), but a right own cell
   in a cell the table does not show is J17.
4. R4: det3.py, the same digests across hash seed, time zone, locale and
   folder; the gate's own determinism check in g1bdry2.out (10 seeds, 0
   problems). Slice: the parts are planted only with a vector
   (`probes.plant`), `mean_texts`, `_resize` and `_half_in_columns` are
   reached only from them and from their finders, which no slice line
   names; test_gen_scopes.py passes (slice kit 4 by hash) and
   slicecmp5.out gives "differ: 0" on the kits of gen-2a 1 to 10 made
   from branch5.tar (its plant_vitals.py, plant_demog.py, probes.py and
   present.py hash as at 379d35d).
5. The gate's checks again: the quoted block is in g1bdry2.out line for
   line (the "planted for" lines left out, as said); the counts that
   changed hold (62 or 63 decisions, 100 or 109 pairs, 6 parts a twin,
   103 terms by UNKNOWN in RACE and ETHNIC, git diff c0eca9d..HEAD of
   terms.py; CORE: 18 entries, 0 findings unexplained), but not the
   reason for 3669 subjects (J18). The robustness run: 50 done, 0 FAILED,
   0 PROBLEMS, the four REFUSED as quoted (J19 for the walk sizes). The
   refusals do not touch the gate gen-1b: none of its four checks
   calculates a reference table, the demographics finders take a walk
   above the bound as "refused" (`plant_demog.texts` catches
   `exact.TableTooLarge`), the demographics part compares the mean of
   AGE, which needs no p-value, and gen-1b-7 passes (g1bdry2.out). They
   are gen-2c's (P2 refuses such a kit; kit 2 of the seed gen-2c), as
   docs/state/gen.md records.

### Not checked in pass 3

- The gate gen-1b, its determinism, CORE and terms checks: not run (the
  author's g1bdry2.out only).
- How often J17 occurs beyond the 40 designs of vis3.py; P4 of gen-2c on
  kit 2 of gen-1b (its alike table is the reference's, not a build).
- The 20 designs of gen-rob 11 to 30 (not run by the author either).
- Uncommitted changes. While this section was being written (22:41,
  after my last run ended at 22:40), the working tree took changes to
  src/specfirst/gen/plant_vitals.py and tests/unit/test_gen_parts.py
  that name J17 (`table_apart`, kit 2 of gen-1b back in RESIZED). They
  are not in 67d9f0d and were not reviewed. None of my runs loaded them:
  each imported the code before 22:38, and kit2.py and vis3.py show the
  behaviour of 379d35d.

### Verdict (pass 3)

NOT SIGNED. J17: the change made for J14 lets the vital signs part sit in
a cell that a planned table does not show, where ff13ecf gave a shown
cell a size, and the probe check counts the pair met while the kit's
table does not separate it (kit 2 of gen-1b); the report gives a wrong
reason for it. J18 and J19 do not block. To sign: J17 fixed with a test
that fails on the code of 379d35d, and the three sentences of J17 to J19
corrected.

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-1b

## Pass 4 (2026-12-12, commit a3b28cf)

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-1b; pass 4 of R7. Correctness only, no style.

Commit reviewed: `a3b28cf` (HEAD of `track/gen`, a clean tree). Its code
is that of `3e4ec01`: `git diff 67d9f0d..HEAD -- src/ tests/` lies in
3e4ec01 (plant_vitals.py: `_rounding_half`, `_half_in_cells`,
`_resizable`, the new `table_apart`, `_find_rounding_half`;
tests/unit/test_gen_parts.py: kit 2 of gen-1b back in RESIZED and LEVERS,
two new tests, the stand-in of the J11 test takes `hidden`), which also
adds pass 3 to this file; `e1ba922` and `a3b28cf` change
docs/reports/gen-1b.md only. I began on e1ba922; a3b28cf came while I
reviewed and puts the output of the robustness run on 3e4ec01 into the
report (the J1 paragraph "Robustness" and a line of the Limits); I held
it to robust3.out.

Result: SIGNED. J17, J18 and J19 are settled. J20 and J21 do not block.

### What I read (pass 4)

- CLAUDE.md; PLAN.md 2.2, 2.3, 6.8 and 13.5; docs/decisions/ADR-048.md,
  decisions 1 to 10 and the amendment of gen-1b; passes 1 to 3 above, J17
  in detail.
- docs/reports/gen-1b.md at a3b28cf, all of it: "The findings of the
  third review (J17 to J19)", the J16 item, the J1 paragraph
  "Robustness", "The checks of the gate run again", the Limits.
- `git diff 67d9f0d..a3b28cf -- src/ tests/ docs/`, and around it:
  plant_vitals.py (`_view`, `_scope`, `_shown`, `cells`, `_row_decimals`,
  `_values_kept`, `_candidates`, `_drop_values`, `_move_values`,
  `mean_texts`, FINDERS, LATE) and its `_rounding_half` of 379d35d;
  reference_vitals.py (`table`, `refused`); probes.py (`all_recipes`,
  `plant`, `Planter.view`, `Planter.included`); scopes.py (`view`,
  `included`); `subjects.assign_identifiers`; study.py (`simulate`,
  `generate`: the log is visible, then twin); catalog@3 tfl.vs.scope (one
  alternative, stated_lists) and tfl.vs.layout;
  tests/unit/test_gen_parts.py, the tests of the parts and of the sizes.
- The author's files, read only, in the gen session's scratch folder:
  ut4.sh, ut4.out, ut5.sh, ut5.out, robust1.out (the walk sizes),
  robust3.py, robust3.sh, robust3_launch.sh, robust3.out,
  fill_robust3.py, g1bdry2.out (the visible parts by seed),
  plants/plant_j17.py and plants/plant_vitals_379d35d.txt; the ten
  gold/probes.jsonl of /root/gen-rest/g1b/scratch2/first.

Every script of mine is under /root/gen-rest/review-1b4, outside the
checkout; every plant is a pytest plugin there that changes the module in
memory. No gate, kit build, CORE run or study folder was made; nothing on
GitHub; no model call. Nothing in the checkout was changed but this file.

### What I ran, with output (pass 4)

All under WSL, `cd /mnt/d/trial_work/specfirst-gen && . scripts/env.sh`,
on the code of 3e4ec01; the outputs are units4.out and units4b.out of
/root/gen-rest/review-1b4. Unit tests, single files:

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_parts.py
34 passed in 155.08s (0:02:35)
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_scopes.py
11 passed in 5.65s
```

The author's plant_j17 (plant_vitals.py of 379d35d executed over the
module; the text it reads has the SHA-256 of `git show
379d35d:src/specfirst/gen/plant_vitals.py`, dddbde7b...) and two plants
of mine, one test each. plant_order379: the order of attempts of 379d35d
(every cell as it is, then every cell given a size), `table_apart` kept
in the recipe and the finder. plant_norecipe: the order of 3e4ec01 kept,
`_half_in_cells` no longer asks `table_apart`, the finder still does.
T is tests/unit/test_gen_parts.py; A, B and C the tests
test_a_shown_cell_is_given_a_size_before_a_hidden_cell_is_taken,
test_a_hidden_cell_of_a_table_that_prints_alike_is_missed and
test_each_lever_is_taken_where_it_is_needed:

```text
$ PYTHONPATH=<plants> python -m pytest -q -p no:cacheprovider \
    --tb=line -p plant_j17 T::A
.../tests/unit/test_gen_parts.py:551: assert (False)
1 failed in 50.35s
$ ... -p plant_j17 T::B
.../tests/unit/test_gen_parts.py:565: assert False
1 failed in 42.37s
$ ... -p plant_j17 T::C
.../tests/unit/test_gen_parts.py:480: AssertionError: assert
  {('gen-1b', 9...ot_evaluable'} == {('gen-1b', 2...ot_evaluable'}
1 failed in 49.06s
$ ... -p plant_order379 T::A, T::B, T::C
1 passed in 52.29s; 1 passed in 45.62s; 1 passed in 47.99s
$ ... -p plant_norecipe T::A, T::B, T::C
1 passed in 48.25s; 1 passed in 39.89s; 1 passed in 48.74s
$ ... -p plant_order379 -p plant_norecipe T::A
.../tests/unit/test_gen_parts.py:551: assert (False)
1 failed in 49.32s
```

Logs and R4 (`logs4.py`): for a gate seed, the log of the probes made in
memory (visible, then twin, written as study.generate writes
probes.jsonl) against gold/probes.jsonl of the gate run of 379d35d; for
kit 2 of gen-1b, made as test_gen_parts.py makes it, the SHA-256 (first
16 hex) of the JSON of its log and twin SDTM, its part, the finder and
`table_apart`; twice, in separate processes:

```text
$ PYTHONHASHSEED=1 python logs4.py gen-1b-7 kit:gen-1b,2
gen-1b-7: lines 99 sha 3b3070074a033096 the same as the gate run of
  379d35d: True; part twin SYSBP WEEK 10 'Placebo' n 32 shown False
  resized None the study does not plan the table; visible SYSBP WEEK 14
  'Medium Dose' n 40 shown False resized None the study does not plan
  the table
gen-1b 2: subjects 235 lines 61 digest cb78cd57950b11ab; part DIABP
  WEEK 4 'TNB-108 100 mg once daily' n 64 shown True resized
  {'dropped': 1}; finder []; table apart True
$ cd /tmp && PYTHONHASHSEED=2 TZ=Pacific/Kiritimati LC_ALL=C \
    python logs4.py gen-1b-7 kit:gen-1b,2
(the same two lines, the same digests)
```

(A first run that also took gen-1b-2 stopped in my script, which looked
for the vital signs part in gen-1b-2's visible log, where the sample
leaves it out; robust3.out covers gen-1b-2.)

The kept studies and the report's robustness block (`resized_grep.sh`,
`quotes4.py`):

```text
$ grep -c '"resized"' .../scratch2/first/<seed>/gold/probes.jsonl
gen-1b-1 0 ... gen-1b-10 0          (0 in each of the ten)
$ python3 quotes4.py
robustness block: lines 20 not in robust3.out []
block equals the grep of robust3.out, in order: False
parts total 458
visible parts per seed (g1bdry2.out): [('gen-1b-1', 5), ('gen-1b-2', 2),
  ('gen-1b-3', 3), ('gen-1b-4', 3), ('gen-1b-5', 5), ('gen-1b-6', 6),
  ('gen-1b-7', 5), ('gen-1b-8', 6), ('gen-1b-9', 3), ('gen-1b-10', 0)]
  sum 38
$ grep "^REFUSED" robust3.out | sed 's/.*a size of \([0-9]*\).*/\1/'
31229288 2767806500 88149056 5214434 1016902128 94361619
$ grep -c "^done" robust3.out; tail -1 robust3.out
70
robust3 done
```

(The order of the block differs from the file in one line: J21.)

### Findings (pass 4)

#### J20. Does not block: where `table_apart` cannot calculate, nothing decides

Where: src/specfirst/gen/plant_vitals.py:748-759 (`table_apart`: "True
when the study does not plan it or it cannot be calculated, where the
part's own cell decides (`mean_texts`)"), :727-729 (`_half_in_cells`)
and :899-910 (`_find_rounding_half`).

Failure scenario: `mean_texts` builds the same table cut to one parameter
and visit, with the same rule of tfl.vs.scope, the same layout and the
same rows of VS, so when `reference_vitals.table` raises CannotCalculate
in `table_apart` for a planned table, `mean_texts` gives None too. For a
cell that table does not show, the recipe then keeps the part (`texts is
None`, `table_apart` True) and the finder reports nothing (its third
branch): neither the cell nor the table is compared. Not reachable at
HEAD: tfl.vs.scope has one alternative (stated_lists), both layouts are
built, and `refused` does not fire on data planted for the view's
bds.timepoint.handling (two_positions_at_one_time_point_in_one_visit is
not plantable; two_time_points_of_one_parameter_in_one_visit follows the
gold value); the robustness run refuses no vital signs table in 70
designs.

What would settle it: the docstring says that nothing decides there, or
the finder reports a part in a hidden cell of a planned table that cannot
be calculated, as it does for a shown cell.

#### J21. Does not block: the robustness block is not in its command's order

Where: docs/reports/gen-1b.md (a3b28cf), the J1 paragraph "Robustness":
the command `grep -E '^(log of|REFUSED|...)' robust3.out` and below it
the ten "log of" lines before every REFUSED line.

Failure scenario: in robust3.out "REFUSED gate gen-1b-7 ..." (line 15)
stands before "log of gen-1b-7 ..." (line 16), so the command prints it
seventh, not eleventh (`fill_robust3.py` groups the lines by kind). Every
line of the block is a line of the file (quotes4.py); no number changes.

What would settle it: the block as the command prints it, or the command
named as abridged and grouped.

### Verdicts on pass 3's findings

- J17: settled, as its "What would settle it" asks.
  - Order: `_rounding_half` tries, for `hidden` False then True,
    `_half_in_cells` on the cells as they are, then `_resizable(p,
    hidden)` with `_drop_values`; a cell a planned table does not show is
    tried only after every cell it shows, as it is and given a size.
    `_resizable` keeps `hidden in (None, unseen)`, `_half_in_cells`
    skips `unseen != hidden`; a cell given a size is tried with `only`,
    which computes `unseen` again.
  - The planned table: such a cell is kept only when `table_apart` (the
    whole table under the view and under the other rule, with the view's
    layout and Total column) finds rows that differ. It answers True for
    a table the study does not plan (`reference_vitals.table` gives None;
    it reads the family's tfl.output.include, as `Planter.included`
    does), so an unplanned table plants as before (gen-1b-7: the same log
    as at 379d35d).
  - Finder: a line with `shown` False is reported when `table_apart` is
    False on the data ("..., and the table prints alike under both rules
    of tfl.rounding.rule").
  - Tests: kit 2 of gen-1b plants DIABP WEEK 4, shown, one value left out
    (as at ff13ecf, pass 3's kit2.py), its table apart, its finder [];
    test A and the lever test fail on the plant of 379d35d, and test B
    fails on it at :565, the finder's new branch. A remark, not a
    finding: test A fails only when both guards go (plant_order379 and
    plant_norecipe alone pass it, together they fail it), which is the
    "or" of J17's settlement; the finder's check has its own plant (B).
  - The J16 sentence is gone, with a note that points to J17; the J17
    item says the old reason was wrong.
- J18: settled. "The 46 subjects more a build (3669, 3623 before) came
  with the parts of `bdd2965` and the choices of the recipes that moved
  with them, not with the levers": 0 lines with `resized` in each
  probes.jsonl of scratch2/first, and the twins had their 2054 subjects
  at ff13ecf (pass 2).
- J19: settled. The walk sizes in the Limits are those of robust1.out and
  robust3.out (Race 2,767,806,500 for kit 2 and Age group 88,149,056 for
  kit 5 of gen-1b-v3; Race 5,214,434 for kit 2 of gen-2c; Age group
  1,016,902,128 and 94,361,619 for kits 12 and 14 of gen-rob, "1.0
  billion and 94 million"); the block of test_gen_smefacts.py is "9
  passed in 3.37s", the line of ut5.out; the robustness run on 3e4ec01
  ended (70 "done" lines; "cases 70 failed 0 with problems 0 references
  refused 6"; "robust3 exit 0"; "robust3 done"), and "6 in each of the
  70 twins" holds: 458 parts counted, 38 of them in the visible data of
  the gate seeds (g1bdry2.out, by seed as the report says), so 420 in
  the twins, where each recipe of `all_recipes` runs once a study. The
  order of the block: J21.

J1 to J16 at HEAD: J2 and J11 to J16 stay settled, J3 to J10 too (the
change touches none of their places). J1, reopened by J17 for designs
outside the gate seeds, holds again: the probe check per table finds no
problem in the 70 designs of the robustness run.

### The questions of the brief (pass 4)

1. J17: settled (above). The order of attempts, `table_apart`, its use in
   `_half_in_cells` for a cell as it is and for a cell given a size, and
   the finder's branch agree with the docstring of `_rounding_half` and
   with the report's J17 item. The plant of 379d35d fails the three tests
   the report names (units4.out), as in ut4.out.
2. Nothing J1 to J16 settled breaks.
   - Lost line: every cell kept still passes `probes.lines_hold` against
     `before`, after `table_apart`.
   - Undo: a refused cell gets its moved values back (the loop after the
     if/else in `_half_in_cells` runs for a lost line and for a refusal by
     the rules or by `table_apart`); a cell given a size and refused gets
     its lists back (`subject.vitals = records`) before the next cell and
     before any hidden cell is tried; the J11 test passes (34 passed). A
     refusal by `table_apart` is counted in `why` as "the two rules print
     the cell alike", which only the message of a RuntimeError shows.
   - RuntimeError: a design planted at 379d35d in a cell a planned table
     shows is planted the same (the same shown cells come first, in the
     same order, under the same tests); one planted in an unplanned table
     the same (`table_apart` True); only a design whose part sat in a
     hidden cell of a planned table that prints alike (J17's defect) now
     takes a shown cell given a size, a hidden cell whose table prints
     apart, or raises. The robustness run: 0 FAILED, 0 PROBLEMS in 70
     designs (gen-rob 11 to 30 included).
   - A table the study does not plan: as before (gen-1b-7, above).
   - Side by side layout and Total column: `table_apart` builds the whole
     table under the view, with its layout and Total column; `mean_texts`
     is unchanged.
   - Gate seeds: the ten logs equal those of the gate run of 379d35d byte
     for byte (robust3.out, "gate logs the same: 10 of 10"; gen-1b-7 also
     by logs4.py). The part is planted last and its line names every
     value it moves or leaves out, so the same log gives the same data,
     and the gate checks of 379d35d's run stand for 3e4ec01, as the
     report says.
3. J18 and J19: corrected, and the corrected sentences hold against the
   files (above); J21 is a small slip of the new block.
4. R4: the new code draws nothing and iterates sorted cells and a fixed
   tuple (False, True); kit 2 of gen-1b and gen-1b-7 give the same
   digests under hash seeds 1 and 2, another folder, time zone and locale
   (logs4.py). Slice: the part is planted only with a vector
   (`probes.plant`: `"@" not in probe or vector is not None`), and
   `table_apart`, `_resizable` and `_half_in_cells` are reached only from
   the part and its finder; test_gen_scopes.py passes (slice kit 4 by
   hash).

### Not checked in pass 4

- The gate gen-1b itself (determinism, CORE, terms, probes) on 3e4ec01 or
  on a clean clone: not run; the report's checks are those of the run of
  379d35d, carried to 3e4ec01 by the equal logs.
- P4 of gen-2c on kit 2 of gen-1b (its table apart is the reference's,
  not a build).
- The studies of robust3.py's run: I read its output, not its data.
- make test and the 372 tests of ut5.out: only test_gen_parts.py and
  test_gen_scopes.py were run here.

### Verdict (pass 4)

SIGNED. J17 is settled in code and tests (a test on kit 2 of gen-1b that
fails on the code of 379d35d, and a plant of the finder's new check), J18
and J19 in the report, and nothing J1 to J16 settled moves (the gate
seeds keep their logs; 70 designs plant every part with no problem). J20
and J21 do not block. Still to come, as the report says: the gate gen-1b
on a clean clone after the merge of gen-3b.

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-1b
