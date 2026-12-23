# real-5 review (rule R7)

Two passes, each by an independent agent with a fresh context that did not write
the work: the first on `4a89eab9` against `56a60487`, the second on the fixes. The
second reviewer then took a third look, at how their own findings were settled.
Each reviewer changed no file of the checkout and ran no build, gate or push. The
scripts they name lay in a scratch folder outside git, `<scratch>` below; "run
NAME.py" is that script on the checkout under WSL. How each finding was settled is
in docs/reports/real-5.md, "The review". What settled H1 to H6 of the third look
came after it, and no reviewer has read it.

## First pass: 4a89eab9

Date: 2026-12-21.

### Verdict

The numbers are right. I found no wrong value in the nine tables. My own code gives gold's
results to 1e-8 or better, and it gives the CSR's cells with the records the report names.

4a89eab9 is not ready for the gate. Three holes let a wrong table pass (F1, F2, F3), and one
gold record says something that is not so (F4). None is a blocker for the numbers of today.
F1, F2 and F4 are small to settle. F3 is the known missing test file.

### Findings

#### F1 important: other_records does not hold what gold reads

Where: src/specfirst/machine/decisions.py:99 (RECORD_PAIRS), recordpairs.py (`twins`),
build.py (`other_records`), ADR-053 decisions 2 and 3.

What is wrong: a pair names data subsets by ID only. Their conditions stand in the event
file. No code and no test compares the conditions of the two sides. The proof asks only that
the twin's table equals the CSR. So any defect on gold's side is "explained" by the record,
once the cells have entries.

Evidence (run brk.py; the event is changed in memory, entries are made for the differing
cells, the decision is the package's own):

| Plant | Cells that differ | Classified | Problems |
| --- | --- | --- | --- |
| 14-6.05, gold's three ADLBC subsets cut to Weeks 2 to 12 | 128 | 128 | none |
| 14-6.06, gold's three subsets without the placebo arm | 14 | 14 | none |
| 14-3.12, gold's subset without one site group | 27 | 0 | refused |

The third is refused because other rows of the table read the same subset by another
variable. The two laboratory tables have no such rows: every chemistry row and every row of
14-6.06 is swapped.

Limit: somebody has to write the entries. But an entry is what the proof is there to judge.

Settles it: hold the conditions of both sides in code beside the pair (or their hash), so
that a change of a subset fails; and F2's count.

#### F2 important: gold can take the CSR's rule and every table check passes

Where: src/specfirst/gates.py:642 (`_efficacy_of`) and REAL5_GRIDS; ADR-053 decision 1, last
bullet; headers of gold/adam/adlbcw.yaml and adlbhyw.yaml.

What is wrong: the gate pins the cells and the printed cells of a table. It does not pin how
many cells are classified, or by which proof. If a layout names the twins and the entries are
dropped, all cells are equal and there is no problem. Gold then follows the CSR against the
SAP and against its own decision record.

ADR-053 says a test holds this for ADLBCW, with a planted layout. That test does not exist.
The two spec headers and the docstring of tests/pilot_tables.py name the missing file too.
For 14-3.12 such a test does exist (test_the_pairs_of_records_are_the_kits).

Evidence (run brk3.py): 14-6.05 with the ADLBCW analyses and groupings in its layout and no
entry: 714 cells, 440 printed, 0 differ, no problem. 14-6.06 with the other baseline type:
49, 41, 0 differ, no problem. `decisions.problems` gets the events and never a layout, so I
expect no word from the decisions check; I did not run it on a build.
`grep -rn test_real5_5d` finds the name in four text files, and there is no such file.

Settles it: a count of classified cells by proof for each of the 14 tables in the gate (82 in
all), and a test that no layout names an analysis of the other side of any pair.

#### F3 important: what nothing would catch today in 14-6.05 and 14-6.06

Known: tests/unit/test_real5_5d.py is missing. I did not write it.

Evidence: in a copy of the commit I planted eight things at once in csr-real-5d
(plant5d.py) and ran test_kit, test_pilot_v4, test_reviewlist, test_real5_adam_lab and
test_real5_5c: 115 passed, 1 failed. The one failure needs a git repository and fails in the
copy without the plants too. Planted, and not seen by any of these unit tests:

1. another CMH statistic in 14-6.05;
2. no stratum in 14-6.06;
3. the subset of 14-6.05 open to Week 26;
4. a key the ARS schema does not know;
5. a quote that does not stand in the SAP;
6. a bind dropped from a record;
7. an exception entry dropped;
8. a layout that reads ADLBCW.

What a later build and gate would do with them:

- Seen by the comparison with the CSR: no stratum (run brk3.py: 10 cells of 14-6.05 and 6 of
  14-6.06 differ without a class) and a dropped entry. Another CMH statistic stops with an
  error in the engine, since the categories have no scores.
- Seen by the decisions check: a false quote.
- Not seen even by the gate: F1 and F2; an element no record binds (only a helper in
  test_real5_5c.py asks this, and it drops every problem of custom:r5d-); Week 26 in the
  subset (no flagged record there, so the table is the same).
- Not tried on a build: the schema key.

The gate also passes without any planted defect in these two tables, since REAL5_TESTS names
test_real5_5c.py only.

As the files stand now they are clean. I ran what such a test would ask (run own5d.py): 0
schema errors, no layout problem, every quote found, no unbound element.

Settles it: the test file with its plants, then its line in REAL5_TESTS.

#### F4 important: a gold record says something that its new binds make false

Where: kits/cdiscpilot01/gold/decisions/efficacy.jsonl, `custom:eff-baseline-rows`;
docs/state/sme-review.md:479, SME-20.

What is wrong: the record's statement says the other reading (the baseline visit) gives the
same cells on these data. The package binds it to the Baseline rows of 14-3.07. There the
other reading changes 4 cells. The package's report, ADR-015 and SME-151 say so. SME-20 itself
still says "none on the pilot". The report calls the change "new binds and no other change",
which is true, and is the cause.

Evidence (run fin.py): 14-3.07, 4 Baseline cells differ by the other reading. 14-3.08 and
14-3.09: the same subjects either way (106 and 128).

Settles it: correct the sentence, or a record of its own for 14-3.07; and SME-20's numbers.

#### F5 minor: a quoted title loses its signs

Where: src/specfirst/machine/csr.py:1616 (`_quoted`), nodocument.py (`words`).

What is wrong: the titles are compared as runs of letters and digits. Signs are dropped. The
proof holds for two titles that say different things.

Evidence (run title.py, invented titles): ">" against "<" holds; a "+" more holds; a "%" more
holds; and two titles without any abbreviation hold when only a sign differs. Numbers are
safe. ADR-053 decision 4 speaks of words, so the code follows it; the ADR does not name this.
CIBIC+ is in titles of this kit.

Settles it: replace the abbreviation, then compare the whole texts without blanks. The one
entry in use should hold under that.

#### F6 minor: ADR-053 says more is tested than is

Decision 3 says a test shows that `other_build` refuses "these very twins". The tests do it for
the twin of 14-3.12 and for an invented table, not for those of 14-6.05 and 14-6.06. The false
sentence of decision 1 is in F2.

Settles it: the tests, or the sentences.

#### F7 minor: SME-150 leaves out an option

SAP 10.2.1 speaks of all available total scores. The record takes the flagged ones, by SAP 8.2.
That is the better reading, and the Data Guide agrees. But the other plain reading, every score
from Week 4 to Week 24 whether flagged or not, is not an option of the point.

Evidence (run nums.py): 37 of the 222 subjects get another mean, and 10 cells of 14-3.12
change, p-values among them.

Settles it: one more option with these numbers.

#### F8 minor: SME-154 leaves out two pieces of evidence, both for the recommended reading

1. SAP 8.3 says that additional and unscheduled laboratory values do not enter analyses. The
   record cites SAP 11.5 only.
2. The CSR's own 14-6.05 leaves out the two subjects that its 14-6.06 counts. Both have a
   flagged ALT, AST and bilirubin record and no category at baseline (run fin.py), and 14-6.05
   equals the CSR without them.

Settles it: two lines in the point.

#### F9 minor: nine sign-offs by "reviewer" came before any review

Where: kits/cdiscpilot01/gold/signoffs.jsonl, last nine lines.

ADR-032 decision 7 says the fresh-context reviewer holds each parsed grid against an image of
its page. These lines came in with the feature commits cfaa7723, be91d59d and 3de2acdf. The
report does not say who read the images.

I read 6 of the 14 page images: 55, 60, 134, 135, 136 and 138. They agree with the page texts
and the parsed cells. Not read by me: 50, 52, 54, 56, 57, 132, 133, 137.

Settles it: the report says who read them, or the other eight are read by a fresh context.

#### F10 minor: four conditions of the new proof have no test that needs them (R5)

Evidence: mut.py makes one change in the copy and runs the package's own test file.
33 changes: 26 caught, 7 survived. Four of the seven matter:

1. a twin without a result (recordpairs.py, `swapped`);
2. the other table has other rows (build.py, `other_records`);
3. an entry of the same decision with another proof counts in the other table (build.py);
4. the order of rows in the other table (build.py); no table uses it today.

The other three change nothing that I can see: condition 4 of the ADR and "no analysis on
gold's side" follow from condition 3, and one parser change is the same rule in other words.

Settles it: a plant for each, or the code out.

#### Notes

- F11: `custom:r5d-cmh` says the actual treatment, and the metadata code it quotes has the
  planned one. The record and SME-157 do not say so. No effect: the two are equal for all 254
  subjects and on every record of ADLBC and ADLBH.
- F12: the Define-XML's own label of the parameter HYLAW has the limit 1.5 for bilirubin too.
  It is one more source for option A of SME-156, and is not cited.
- F13: ADR-053 says the proof shows that one rule gives every cell of the table. For 14-6.05
  it shows this for the 18 chemistry parameters; the 12 of hematology stay on gold's side. The
  sentence is still true: by my own code the worst category gives all 30 blocks. A variable
  forgotten in a pair leaves no message of its own, unlike a forgotten subset. On today's
  tables it is refused all the same (3 plants of 3, run brk.py).
- F14: tests/defects/test_defects.py:159 counts only "the seven" of csr-real-5c; the list has
  the eight of csr-real-5d too. tests/unit/test_csr_other_records.py:225 gives a change the
  date 2026-12-22; its commit is of 2026-12-21.

### Checked and right

1. Domain choices. Each quote of the 15 records read in the SAP or the Define-XML; own5d.py
   finds them all by script. The status of each record is right: the conflicts are real
   (covariate in 14-3.02 R.2; any change against the most extreme value; bilirubin limit;
   Fisher against CMH). `custom:r5c-npi-baseline` is rightly stated: the metadata of 14-3.12
   has a descriptive result with BASE and AVAL from one selection, and that of 14-3.01 has
   none. Where the documents and the CSR part (SME-150 B, 151, 152, 154) gold follows the
   documents. No choice looks taken from the CSR's numbers.
2. Recomputation with my own code (numpy, scipy, polars on the reference ADaM):
   - eff.py, cmp2.py: all seven efficacy tables. 364 results of gold: largest relative
     difference 5e-13. That includes every model result and the Baseline rows of 14-3.12 by
     both readings; the 7 cells are the 7 that differ.
   - shift.py, cmp3.py: all 30 blocks of 14-6.05 with my own general association test. 2064
     results (gold and ADLBCW): none differs. Against the CSR, by my own reading of the pages:
     3 cells differ by the flag, 0 by the worst category, 15 by the note of template 19.
   - hy.py: all of 14-6.06. 6 cells differ by Visit 1, 0 by the last values before the first
     dose, 10 by the note of template 20.
3. Numbers of the report, the ADRs and SME-150 to 158: 214 of 214, 39, 21, 210, 222, 234; 118
   and 116; 4427 and 4428; 98, 28 and 0; 244 of 246; 4 and 2 subjects with a high bilirubin,
   the same table by both limits; no record of ADLBHY at Week 26; 13 p-values, 10 equal, none by
   Fisher (computed exactly); 52 CMH results, 23 with a value; 82 classified cells and 4 texts
   of N2 (cnt.py); the added binds 2, 9, 7, 14, 3, 6 with nothing else changed; 279 vectors, 22
   entries, 76 model-based.
4. Comparison: goldrun.py for both events: 1057 cells, 698 printed, 37 classified, no problem.
5. Parser: parse.py reads all 30 references with the old and the new parser. 28 are the same
   to the last key. 14-3.07 differs in its footnotes. 14-6.06 could not be read before. All 30
   agree with kit.yaml. A wrapped line that begins with "Note" would become a footnote of its
   own; the count of footnotes would then differ from ours, which is a sign. On page 55 the
   line stands apart in the image.
6. Datasets: ADNPIMN: one record per subject, baseline, site group and arm constant per
   subject, no unscheduled score in the window. ADLBHYW: no two ALT, AST or bilirubin records
   on one day before the first dose, so the order by date leaves no tie; the two subjects
   without Visit 1 are out of gold. ADLBCW: no low and high category in one table parameter.
   ADLBHY's two criteria agree with ADLBC at every visit.
7. in_no_document, the reading the ADR asks of this review. I read SAP 8.2 and 8.3, the Data
   Guide on the three questionnaire datasets, and every text with "window", "alk" or "Hy" in
   the four documents. No document states the fourth note of 14-3.07. The nearest are SAP 8.2
   and the Data Guide, which say how one of several records in a window is chosen. No document
   states the second sentence of 14-6.06; it holds on the public data. Longest shared runs
   (runs.py): 4 words and 1 word, as the ADR says.
8. Rule 4: scan5.py over the 63 changed files but the two logs. The long runs are titles,
   labels, the owner's exception and the `csr:` fields. No CSR sentence elsewhere. The scan
   does not see a single number; I read the report, the ADRs, the records and the SME points and
   saw no CSR cell in them.
9. Tests: t.sh with test_gates, test_real5_adam, test_real5_adam_lab, test_csr_other_records,
   test_csr_texts_absent, test_layout_lead_extra, test_csrparse, test_csr_wide: ruff clean, 242
   passed. In the unplanted copy, test_real5_5c and six more files: 143 passed, 1 failed for
   want of a git repository.

### Not checked

- No build, no gate, no trace, no P1 or P2 on this branch.
- The whole unit suite, tests/defects and tests/pilot.
- Three counts of the plan: 19 cells of 14-3.12 by the reference's mean, 24 and 33 of 14-3.07.
- Eight page images (F9).
- tests/unit/test_recompute.py was run without plants only.

No tool call was denied.

## Second pass: 21ea29b0 and 2d2093e0

Date: 2026-12-21. Fresh context. I changed no file of the checkout, and ran no build, gate or push.
HEAD moved while I worked: 21ea29b0, 2d2093e0, d2b1936a. The last one changes three documents only (`git diff` of src, tests and kits: empty).
"run X" is `wsl ... run.sh python <scratch>/X`. All defects were planted in memory.

### Verdict

**Not ready: F1 is settled for data subsets only (G1). Gold of 14-6.05 and 14-6.06 can still be cut or mixed, with the kit's own entries unchanged. The comparison, the gate's pins and all 43 tests of test_real5_5d.py then pass.**
The kit's numbers of today are right wherever I recomputed them. The other findings are settled.

### F1 to F14

| Finding | State | Evidence |
| --- | --- | --- |
| F1 | partly | The old plant (Weeks 2 to 12) is refused by the conditions (a4.py: 131 problems). The same cut through a group, the analysis set, a denominator or the ADaM spec is not: G1 |
| F2 | settled at the gate | Twins in the layout, no entry: refused in both tables (a3.py, a4.py). Pins read: mutants 19 to 21 are caught. Two ways past `csr_against` alone are left, and the pins stop both: G3 |
| F3 | settled | 43 passed, strict. From the code, each of the eight defects is seen alone. What the file misses: G1, G4, G5, G6 |
| F4 | settled | num.py: 116 and 118 subjects, 4 cells. In 14-3.01, .03, .05, .08 and .09 no cell differs, so the old record is true again |
| F5 | settled | t5.py, 17 invented titles: signs, numbers and relations are refused. What holds differs in case, blanks or a combining mark, or has "WK" as another word: G8 |
| F6 | settled | The sentence now names the twin of 14-3.12 and an invented one. Both tests exist |
| F7 | settled | num.py: 37 of 222 subjects, 10 cells (2 of the mean rows, 8 of the model) |
| F8 | settled | num.py: the 2 subjects have 36 flagged chemistry records in Weeks 2 to 24, none with a baseline category |
| F9 | settled as text | The report says who read the images. I cannot verify that, and read none |
| F10 | settled | Mutants 13 to 16: each caught by one test |
| F11 | settled | num.py: planned is actual for 254 of 254 subjects, and on every record of ADLBC |
| F12 | settled | hy.py: the Define-XML label of HYLAW has 1.5 for bilirubin |
| F13 | no change needed | As ADR-053, decision 2, says |
| F14 | settled | 141 records: 75, 50 and 16. The date is corrected |

### New findings

#### G1 important: gold's cells under other_records are held by nothing (21ea29b0 and 2d2093e0)

Where: recordpairs.py:62 (`problems`), :140 (`refers`), csr.py:431 (`_other_records`), gates.py REAL5_DIFFERENCES.

The pair pins the data subsets. Three other parts of the event, and the spec of our own dataset, also decide which records gold reads.
The proof checks the twin's table against the CSR, and of gold's cell only that it differs. The entry does not hold gold's text, and the pins count cells.

| Plant (kit's entries unchanged) | Table | Gold cells changed | csr_against | Pins | test_real5_5d.py |
| --- | --- | --- | --- | --- | --- |
| A: gold's percents refer to the other side's denominators (An_HYD_BN_n, An_HYD_BH_n) | 14-6.06 | 2 | passes | pass | 43 passed |
| B: the groups of AnlsGrouping_HY_PARAM also ask for BASETYPE LAST BEFORE DOSE, or not one of 5 subjects | 14-6.06 | 6 | passes | pass | 43 passed |
| C: AnalysisSet_SAF has a condition on ADLBC (by record for gold, by subject for the twin): 17 subjects lost in one parameter | 14-6.05 | 3 | passes | pass | 43 passed |
| H: adlbhyw.yaml gives those 5 subjects (8 in a3.py) no baseline at Visit 1 | 14-6.06 | 6 | passes | pass | 43 passed |

- A mixes both alternatives in one cell. `refers` accepts it, because gold and the twin then name the same analysis. `problems` sees only analyses a cell shows, and a denominator is not one.
- Limits: a larger cut changes a seventh cell and is refused (15 subjects in B). A does not work in 14-6.05: the engine stops.
- With entries written for every cell that differs, larger cuts pass `csr_against` too, and only the pins stop them: 138 cells of 14-6.05 (Week 8, by the set), 23 of 14-6.06, 9 Baseline cells of 14-3.12 (a set that reads ADQSNPIX).
- So two sentences are too wide: "gold's side is what the record says" (recordpairs.py, docstring), and the report's "no table of gold can read ADLBCW or, in 14-3.12, ADQSNPIX unseen".

Reproduce: run a5.py (A, B, C), a3.py 3 (H), a1.py and a3.py 4 (larger cuts); `kitmut.sh "a condition in a group" ...` for the test file.

I would change: (1) an `other_records` entry holds gold's text by hash, as a `texts` entry has `ours_sha256`. This alone stops all four plants. (2) `problems` refuses, for each analysis of gold's side: a set with a condition on a dataset of the pair; a group with a condition on such a dataset other than on the grouping's own variable; a reference to an analysis of the other side. (3) The four plants as tests.

#### G2 minor: `conditions` writes different clauses in the same words

Where: recordpairs.py:47. Values are joined by ", " without quotes, so ["L", "N, H"] reads as ["L", "N", "H"].
- Planted in the strata of DS_LBC_T: index clean, words the same, 8 p-values of gold change. With entries `csr_against` passes; the pins fail (a4.py, D2).
- A value that contains the next condition passes everything, with no cell changed (E2).

I would change: compare the clause itself, or write the values as JSON.

#### G3 minor: two ways to the CSR's rule that only the gate's pins stop

- An analysis on gold's dataset by a variable the pair does not name, under a new data subset. By SUBJID in 14-6.05 one cell takes the CSR's rule (a5.py, F). In 14-6.06 four do, with a column added to our dataset (a3.py 2).
- A kit without the pair's record: `name in decisions` is false, no pair is held, and the twins in the layout give no problem (a3.py 2, G). The table tests ask for the record; `specfirst check` alone does not.

I would change: refuse a subset the pair does not name whatever the variable, and make a missing record of a pair a problem.

#### G4 minor: the names in REAL5_TESTS cover the plants, not the tests that hold the kit

`junit_problems` matches only names in brackets. Five tests of test_real5_5d.py have no parameter and are never asked for.
Two of them catch defects 5 and 6 of F3: test_every_quote_stands_in_its_document and test_the_records_fit_and_bind_every_element.
With a report that holds only the 18 named tests, `junit_problems` returns [] (binds.py). So if those two were removed, neither the gate nor test_real5_gate_asks_for_tests_that_exist would notice.
No list names test_csr_other_records.py, test_csr_texts_quoted.py or the two test_real5_adam files either. "unit tests" runs what is there.
The gate's check "decisions" still reads the quotes. The plants that matter are named, except G1's.

I would change: let the gate ask for tests by function name too.

#### G5 minor: a record may say the opposite of its pair

With the `value` of custom:r5d-hy-baseline and custom:r5d-shift-record set to the other alternative, all 43 tests pass (`kitmut.sh "record value"`). By reading, `decisions.problems` compares a value only for the records of PARAMETERS and the last visit.
I would change: the pair names the `value` it stands for.

#### G6 minor: two thresholds of test_real5_5d.py say nothing

PLANTS asks for at least 2 and 6 differing cells of 14-6.06. The table without a plant has 6.
"no stratum for Hy's Law" makes no further cell differ (a4.py, L: still 6). The test passes because gold's test then has no twin.
It is not empty, since `problems != []` fails on the clean kit, but it does not show what its name says. I would compare with the clean table's differing cells.

#### Notes

- G7: of 69 binds of the eight records dropped one at a time, 7 are unseen: methods and outputs that another record also binds (binds.py).
- G8: mutants 8 and 9 survive (a compound in brackets, NOT, in `conditions`). No pair uses either. Titles: a letter with a strike or bar over it equals the plain letter; none is in the kit.
- G9: SME-152's 4427 and 4428 are right for pairs with a category on treatment. Those with a baseline category too, which the table counts, are 4385 and 4386. The point does not say which it means.

### Your questions on 2d2093e0

1. F3 is settled. My own defects it misses are G1's four and G5.
2. No test is empty. The weakest are those of G6.
3. The names cover the eight defects of F3, not the tests of G4.

### Checked

- **Other attacks, all refused:** other_build with the twins, an analysis of another event, a test without strata on gold's side, names of two groups exchanged.
- **Mutants:** 22 changes of recordpairs, build, csr and gates against three test files. 19 caught, 3 survived: 8, 9, and 22 (the build's count of proofs left empty), which the gate's pins would fail.
- **ADR-053:** each case its decisions 3 and 4 list as planted has a test. Decision 5 I left to the first pass.
- **SME numbers recomputed:** 150 (214, 39, 21, 222, 37, 10), 151 (222, 234), 152 (4427, 4428; 3 and 0 cells), 153 (no Week 26 record), 154 (244 of 246, the 2 others; 6 and 0 cells), 156 (4, 2), 157 (254), 159 (116, 118, 4).
- **Rule 4:** r4.py over the 945 added lines to 2d2093e0 and the 317 to d2b1936a. No run of six words that only the CSR has, and none of 191 cell values with decimals or brackets. It does not see plain counts.
- **Pins:** a table with fewer differences, another proof or fewer classified texts fails (mutants 19 to 21).

### Not checked

- No build, gate, trace, P1, P2 or `decision_checks` on a build. "Pins pass" means I compared the counts with REAL5_GRIDS and REAL5_DIFFERENCES in process.
- test_real5_5c.py, tests/defects, tests/pilot and the whole unit suite were not run.
- Not recomputed: 7 cells of SME-151, 15 of SME-152 C, 10 of SME-153 C, that B gives the 244 the same status (SME-154), the same table by both limits (SME-156), the 13 p-values of SME-157, SME-158.
- The coordinator's run of the eight defects: I did not repeat it, as asked.

No tool call was denied.

## Third look: 1c01a78a and 7c2407a6

Verdict: ready. G1 to G9 are settled: every plant of the second pass is refused with the kit's own entries, and no rule refuses a right table. Two minor findings (H1, H2) and four notes, and none lets a wrong table pass the gate but for the last decimal of gold's confidence limits (H4, older than this package).

Date: 2026-12-21. I changed no file of the checkout, and ran no build, gate or push.
HEAD moved to 7c2407a6 while I worked. It changes one line of `csr_against` and one section of the report; I judged both. Some runs were made before that line changed; it gives the same result for a grid built from its layout.
"run X" is `wsl ... run.sh python <scratch>/review3/X`. All defects were planted in memory or in copies there.

### G1 to G9

| Finding | State | Evidence |
| --- | --- | --- |
| G1 gold's own value held by nothing | settled | The four plants, each run through both engines with the kit's entries, are refused (table below). kitmut.sh: test_real5_5d.py has 51 passed without a plant and 1 or 2 failed with each |
| G2 two clauses in the same words | settled | a3.py 1, a4.py: the words now differ, "the conditions of DS_LBC_T are not those the pair states". words.py: 125760 different random clauses, with quotes, brackets and " AND " in the values, no two in the same words |
| G3 other variable; no record | settled | a3.py 2, a5.py: "An_X_n reads ADLBC by SUBJID with a data subset the pair does not name: DS_X"; "the kit has no record custom:r5d-hy-baseline, which says which records gold reads" |
| G4 names the gate asks for | settled but for H2 | ran.py: every required name is met; a test by its own name counts |
| G5 the record says the opposite | settled | kitmut.sh "record value": 2 failed. "the value of the record is not the alternative the pair stands for" |
| G6 thresholds without meaning | settled | The test counts the texts that differ from gold without a plant |
| G7 binds dropped unseen | settled | binds.py: 69 binds dropped alone, 0 unseen (7 before) |
| G8 branches of `conditions` untested | settled | Mutants 12, 13 and 14 are caught |
| G9 which pairs SME-152 counts | settled | 4427 and 4428, 4385 and 4386: my numbers |

The plants of G1 on this code:

| Plant | Cells changed | First message |
| --- | --- | --- |
| A, the other side's denominators (14-6.06) | 2 | An_HYD_BH_n reads the other side of the pair |
| B, a condition in a group (14-6.06) | 6 | the group Prm_HY_TRANS of AnlsGrouping_HY_PARAM asks for ADLBHYW.BASETYPE |
| C, a condition in the analysis set (14-6.05) | 3 | the analysis set AnalysisSet_SAF asks for ADLBC.PARAMCD |
| H, the spec of ADLBHYW (14-6.06) | 6 | the entry is for another text of ours (ours_sha256) than ... |
| I, the set on ADQSNPIX (14-3.12) | 9 | the analysis set AnalysisSet_EFF_B asks for ADQSNPIX.AVISITN |

### New findings

#### H1 minor: with the entries taken out, gold can still take the CSR's rule

src/specfirst/machine/recordpairs.py:106 (`problems`), src/specfirst/machine/build.py:815; ADR-053, decision 2, "A pair is held on every comparison of its table, with an entry or without."

With the kit's own entries I found no way (question 2). With entries removed, `csr_against` passes in three cases:

- b1.py spec6: one condition of adlbhyw.yaml changed (the BASETYPE that takes `_VISIT1`), so the VISIT 1 records carry the last status before dose. 14-6.06 equals the CSR in all 49 cells, no entry, no problem.
- b2.py 5c: ADNPIMN with 19 more records, the subjects without a mean. The 7 baseline cells of 14-3.12 equal the CSR; only the 3 `other_pattern` entries are left; no problem.
- b3.py mix: one criterion of 14-6.06 read from a third dataset, a copy of ADLBHYW, by the other baseline type. Three of the kit's six entries still hold, three are gone; no problem. This is a table made of both alternatives. If the whole table reads the third dataset it is refused ("no analysis the output shows reads gold's side").

Three things outside the comparison do stop them: the gate's pins (all three), the number of proofs in test_real5_5c.py and test_real5_5d.py, and test_real5_adam_lab.py (the first; I ran its data on the changed spec). So no wrong table passes the gate, but `specfirst check` alone passes.
The sentence of the ADR promises more than the pair can hold. Either say that a spec and a third dataset are held by the pins and the tests of the specs, or add two rules: an analysis of the table on a dataset the pair does not name fails (14-6.05 would name ADLBH), and a table with a pair and no cell explained by it fails. The second stops the first two cases, the first the third.

#### H2 minor: the gate no longer asks for the test that holds the cells of 14-6.05 and 14-6.06

src/specfirst/gates.py:979; tests/unit/test_real5_5d.py:285 and 471.

"Out14-6-05" and "Out14-6-06" are met by the parameters of any test. Before 1c01a78a only test_every_cell_equals_the_csr_or_has_its_entry had them. The new test_the_record_of_a_pair_is_the_kits_and_says_golds_side has them too, so the first can vanish and `junit_problems` stays empty (ran.py). It is the test that caught all five plants of kitmut.sh, and the only one that caught three of them. The gate's check "tables" still holds the cells themselves.
Naming the function in the list settles it.
More widely, 60 of the 106 test functions of the seven files can vanish unseen, 24 of 33 in test_csr_other_records.py, and 14 of 33 single cases of test_real5_5c.py. The rules of G1, G3 and G5 are still asked for through test_real5_5d.py. The number of tests per file (33, 51, 63, 34, 96, 8, 19) as a pin would close all of it.

#### Notes

- H3: three mutants survive in test_csr_other_records.py and the gate's tests; I ran the first and the third on the pair tests of test_real5_5d.py as well, and they survive there. recordpairs.py:102 held for gold's dataset only; the same line comparing the variable without its dataset; recordpairs.py:120 for the analyses shown, not those they refer to. No whole rule is without a test.
- H4: `other_pattern` holds gold's value only to the CSR's decimals. The confidence limits have two decimals in gold and one in the CSR, and the second is held by nothing: in 21 of 21 such cells of csr-real-5c another text of ours passes with the kit's entry (dec.py, steps of 0.001 to 0.004). Older than this package. It is the hole of 14-3.11 in small, and a hash would close it too.
- H5: docs/reports/real-5.md:528 says "Seven findings and two notes". The second pass has six findings and three notes (G7 to G9). Lines 542 to 545: the plants in test_gold_reads_its_side_by_nothing_else change the event and not the results, so no cell of gold changes in them. They prove the rules, and the mutants confirm that; "the four plants of G1" is a little more than they are.
- H6: the follow-up on `other_build` (14-3.11) stands in the report only. docs/state/real5.md and standard/BACKLOG.yaml do not have it, so the next session will not see it.

### Your questions

1. Yes: all refused, by the messages above. F1a, F2a, D, D2, E, E2, F, G, J, K, L and M are refused too.
2. With the kit's own entries, no. b2.py changed the text of each of the 805 cells of the three tables alone: 802 are refused. The other 3 are the `other_pattern` cells, which are judged by their value; there H4 is what is left. A set or a group on ADSL or on a third dataset acts by subject on both sides. c1.py, nine plants on ADSL, ADLBHY and ADLBH: the three that pass change no cell; the other six are refused, by a cell that no longer equals the CSR, by the twins' table or for want of a twin. Options: L, refused. Layout: K and the mix of H1. Spec of ADLBCW or of the LAST BEFORE DOSE records: it can only change the twin's table, which must equal the CSR. The hash drops blanks, as every comparison with the CSR does: a blank between two digits passes. With entries removed: H1.
3. No false alarm. The 14 tables have no problem and meet the pins (b3.py all). 576 unit tests of the comparison pass, with their toy events (test_csr*.py and test_arm_map.py). `kit cut` compares nothing with a CSR.
4. 26 mutants, one at a time: 23 caught, 3 survive (H3). Without a mutant 75 passed.
5. True where I checked, but for H1 (ADR-053) and H5 (report). SME-152 is right in A and B; I did not recompute its 15 cells by C. `other_build`: ob.py changes gold's value in each classified cell. 14-3.11: 12 of 12 stay classified. 14-3.13: 0 of 21. "E22 hint" counts equal and classified cells only, so it does not hold the values (read, not run). real-5.review.md, "Second pass", is my text but for heading levels and the sentence on `<scratch>` (diff).
6. Skipped: no. A skip, a failure or an error is a problem whatever the test's name, and pytest's exit code counts as well (mutant 22 is caught). Missing: a named one no, but see H2.

**The line of 7c2407a6** (build.py:816, `made["output_id"]`): right. `grid.build` takes the ID from `layout.output`, `build_displays` refuses a layout of another output than the kit lists, and `specfirst check` builds the grid again from the layout and compares all of it. I gave the table of the twins another ID: `csr_against` then skips the pair and passes, but `display_problems` refuses it, with 49 problems when only the grid's ID is changed and 1 when the cell IDs are changed too (b3.py id, words.py). The build and `specfirst check` cannot skip a pair by it. `other_records` still asks by `layout.output`; if the two differed it would refuse.

### Checked

- Ruff clean on src and tests; the added lines since d2b1936a (678): no run of six words that only the CSR has, none of 191 cell values (r4.py).
- The 16 hashes are those of gold's texts: all 16 cells are classified on the pilot's own data.

### Not checked

- No build, gate, clean clone or CI run. The other unit tests, tests/defects and tests/methods were not run.
- H1's third case only for 14-6.06. The same mix in 14-6.05 needs a layout with three blocks; my simple form of it was refused by the layout, and I did not go on.
- SME-150, 151 and 153 to 159: unchanged since the second pass, not computed again.
