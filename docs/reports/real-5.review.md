# real-5 review (rule R7)

Two passes, each by an independent agent with a fresh context that did not write
the work: the first on `4a89eab9` against `56a60487`, the second on the fixes.
Each reviewer changed no file of the checkout and ran no build, gate or push. The
scripts they name lay in a scratch folder outside git, `<scratch>` below; "run
NAME.py" is that script on the checkout under WSL. How each finding was settled is
in docs/reports/real-5.md, "The review".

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
