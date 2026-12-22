# real-4a review (rule R7)

Reviewer: an independent agent with a fresh context, which did not write the
work. Date: 2026-12-15. Correctness only, no style.

Under review: commit `00ade55` on branch `track/real4a`, the part's commits
`5ecd479`, `7b807fe`, `d05c468`, `16e29e0`, `b9e9073` and `00ade55` (the
merges `6ac0b6c` and `6d84bc3` bring real-4's shared pieces, which are not
reviewed here). Read: CLAUDE.md; ADR-044, decisions 1 to 3 and the
amendments of 2026-12-13, 2026-12-13 (2), 2026-12-14 and 2026-12-14 (2);
ADR-032, decisions 2 and 4 and the rejected options on footnotes;
docs/reports/real-4a.md; the diff `e876823..00ade55` of the files the brief
names; the SAP (pdftotext, plain and -layout) at sections 6, 7.1, 9.1, 9.2,
11.1 and templates 1 to 4 and 12; define-adam.xml at Table_14-1.01,
Table_14-1.02 and Table_14-2.01; the house's line of tfl.pvalue.format; the
author's check4a.log and build4a.log (at `16e29e0`); the five parsed CSR
grids in build/csr/cdiscpilot01/ and our grids in
build/kits/cdiscpilot01/gold/grid/; the images of pages 43 to 48 and 62.

## Files I quote, with their SHA-256

At `00ade55` (`git show 00ade55:<path> | sha256sum`):

```text
85a86937264f532bb91b18639b7dadbdf92ce0d475e14b5f2b63154759a50910  docs/reports/real-4a.md
734d48a7ad00985ec2cc577392f2c6975e7375f4640ac06726410e3e7afd6b58  docs/decisions/ADR-044.md
4377d857a5593c87d183516347839ae01cc9fad447fa0abb88354d53e6b90604  kits/cdiscpilot01/gold/events/csr-real-4a.json
f433477196cf95772678ee994e9bd0cf7a41627bd3ff3a88807b7851048c221f  kits/cdiscpilot01/gold/layout/Out14-1-01.yaml
5f6364304eacff8c43fa779b63781459283d50d1d2294b42a83b60f12bf026af  kits/cdiscpilot01/gold/layout/Out14-1-02.yaml
6c74f782e0352453029b049c75aa0a0341958b09ad52470b2232e4e77efa4cee  kits/cdiscpilot01/gold/layout/Out14-1-03.yaml
c7911f8b80a1f38c1a128fb9594edd150688d105b503ed72a9960fbfd82eb25e  kits/cdiscpilot01/gold/layout/Out14-2-01.yaml
a64a300428d5ab5a1c5866557f5f8ed61ab0c27d3ca1591687b2247782abf51a  kits/cdiscpilot01/gold/layout/Out14-4-01.yaml
9df44953e03538e94ba3092e061b6cd117cd570accd461cc4a5a012bf2e46bb8  kits/cdiscpilot01/gold/decisions/csr-real-4a.jsonl
85763499fba58a3724f482988e94aa7ce548b61daa9198a5fe9dbc9b2a1296ae  kits/cdiscpilot01/gold/exceptions/csr-real-4a.yaml
f12c8adc799998b4e38c5320ab7ae6e3cc29f9ae6d618e243ad16b16f1e3e0a2  kits/cdiscpilot01/kit.yaml
0f7d273b82c0bb15227549ecacd238a13358ff6cffa8ec423d8e9da630298122  kits/cdiscpilot01/gold/references.log.jsonl
f3a0f4193703b1bb9690cb830d9296e67aea2aa515d496e851c7398e4fc3b386  kits/cdiscpilot01/gold/signoffs.jsonl
57922a041d0c2b607b742b0ad8f8951159b6830c68328638236ad11ab25b3ef4  tests/unit/test_real4_real-4a.py
4a5efd76a27311b186ff25ba4836d4d62d6752000fcf5733d28d4f5b49ff0bbf  src/specfirst/machine/csrparse.py
```

Outside git (the author's scratch folder; nothing of them is committed):

```text
bc784d44fb7e368cdacbbea291a32840c66909f0b80fda8c5a361fd51fc117d0  check4a.log
abc74ece710aef81159c476d801aa6061908025aca8ccb932712f01cbbb7ff25  build4a.log
5aa3a66cd9e3cbd363a32524aedd83d6ecb92a6697a9dac5f7ca9c2946d77ec0  csr/sap.txt
0cab016c76abb3dcaef31110611c95dbd9cd00df083b35e6d28fd69fca0d842d  CSR.pdf (fetch cache, read only)
7e6d580e0839564f6f119c4ba7e15963d3cf7cd0c88e9f3d7da5ad396221b1cd  define-adam.xml (build/kits copy, equal to its pin)
```

## Commands I ran, with their output (rule R8)

Under WSL Ubuntu-24.04 in the checkout after `. scripts/env.sh`, or with
Windows git and python in the checkout. My scripts are in my own scratch
folder (`<scratch>/review/`), outside every checkout; nothing was written
to the fetch cache or the checkout but the two files of this review.

### C1. The parsed CSR grids are those the records hash

```text
$ python -c '... grid_sha256(json.load(open("build/csr/cdiscpilot01/"+t+".json"))) ...'
14-1.01 524c38603446856394d69537481d18b0d0b40bb41a3e0dec3e9b3ea19f64ad7f
14-1.02 cfaf6987b6a98e53e30af31e38f39996c25e29d6f58a1813e70c46c8130521ad
14-1.03 80fa5bcfdac169719fee96d091d48e3e29ce24499d1d5eedd0eddbd3da4a458c
14-2.01 b500778f800e6d53ffa8fdde026c5dc314d995ab89069a68f6e0c25a0170e4d5
14-4.01 a44aae8dfc6757959a76f6d2591fee3c8c00df21c9b84e7c9e95b87b954722de
```

Each equals the `grid` of its record under `references` in kit.yaml and the
`now.grid` of its line in gold/references.log.jsonl. The parser's hash in
the five records, 4a5efd76..., is the SHA-256 of csrparse.py at `00ade55`.

### C2. The page images made again from the pinned PDF

```text
$ python <scratch>/review/render4a.py <scratch>/review/img <author's img folder>
pdf sha256 0cab016c76abb3dcaef31110611c95dbd9cd00df083b35e6d28fd69fca0d842d pinned 0cab016c...d842d
pdftoppm version 24.02.0
p43-043.png 7dd1e95d1f1604b0 same as supplied
p44-044.png 3f78f8ceecf67453 same as supplied
p45-045.png 25b7d18174a71a24 same as supplied
p46-046.png db457bbcd7e4f8c8 same as supplied
p47-047.png f17792851b9aa62a same as supplied
p48-048.png e660d321c2bb4411 same as supplied
p62-062.png c473ccf3045737e9 same as supplied
```

(`pdftoppm -png -r 110 -f N -l N`.) The images I read are byte for byte
those of the pinned PDF.

### C3. Facts of the reference ADSL behind claims of the report and records

(Abbreviated: the values of DCREASCD are given by count, and the three
lines that repeat the COMP24FL = N lines for the subjects with COMP24FL not
Y and VISNUMEN below 12 are left out; the two sets are the same 136
subjects, with the same numbers.)

```text
$ python <scratch>/review/facts4a.py
subjects 254
TRT01PN != TRT01AN: 0
ITTFL counts Counter({'Y': 254})
no BMIBL: 54.0 '<25' Y
COMP24FL values Counter({'N': 136, 'Y': 118})
ET24 subjects 136 COMP24FL=N 136
DCREASCD among COMP24FL=N [9 values; counts 91, 2, 3, 4, 1, 3, 3, 4, 25]
COMP24FL=Y not SAFFL=Y 0 not EFFFL=Y 0
Lack of Efficacy against all other ITT [[3, 0, 1], [83, 84, 83]] 0.32812598226792916
Lack of Efficacy among COMP24FL=N [[3, 0, 1], [23, 56, 53]] 0.011394450422222162
Adverse Event against all other ITT [[8, 44, 39], [78, 40, 45]] 1.2940285198544995e-10
Adverse Event among COMP24FL=N [[8, 44, 39], [18, 12, 15]] 9.079721868848974e-05
```

(Fisher's exact test by `specfirst.machine.methods.fisher_exact_p`.)

### C4. The other evidence

- `git diff --stat 16e29e0 00ade55`: the report, references.log.jsonl (+5)
  and kit.yaml (+20) only, so the author's logs at `16e29e0` hold for the
  gold at `00ade55`.
- The raw p-values of the built ARS file
  (build/kits/cdiscpilot01/gold/ars/csr-real-4a.json): 0.59344, 0.14392,
  0.14086, 0.64767, 0.59466, 0.15296, 0.78854, 0.38751, 0.0030401,
  0.12622, 0.013319, 0.23262 (14-2.01); 6.06e-07, 1.29e-10, 0.32813
  (14-1.02).
- define-adam.xml: Table_14-1.02.R.1 selects ITTFL = Y, documents the
  reasons for subjects discontinuing before Week 24 (COMP24FL not Y and
  VISNUMEN below 12), and its code tests COMP24FL by TRT01P and then
  DCREASCD by TRT01P where COMP24FL = N; Table_14-2.01.R.1 (ANOVA) lists
  AGE, MMSETOT, DURDIS, EDUCLVL, WEIGHTBL, HEIGHTBL, BMIBL; R.2 (chi-square)
  lists AGEGR1, SEX, RACE, DURDSGR1, BMIBLGR1; Table_14-1.01.R.1's code
  crosses ITTFL, SAFFL, EFFFL, COMP24FL, DISCONFL with TRT01PN.
- A byte scan of the part's files (the twelve of the brief and
  signoffs.jsonl): 0 non-ASCII bytes, 0 CR, every file ends in LF; no drive
  path, /mnt/ path, user folder, e-mail address or token (the only `@` are
  pytest decorators).

Not run by me (the WSL machine is shared and busy): pytest, `make lint`,
`make ascii`, `specfirst check`. The test file holds 18 tests by count (6
on the files, 5 tables, 7 plants), the report's "18 passed".

## Task 1: the parsed grids against the page images

Each parsed grid was read field by field against its image: the page
header (with the page's number), the titles, the population line, the
column labels and counts, the spanners (label, count, rule, first and last
column), the stub, every row label and cell, the footnotes and the source
line.

- 14-1.01 (page 43): four columns with their counts, five rows of four
  cells, one footnote, no spanner. Holds.
- 14-1.02 (page 44): five columns (the last without a count), two heading
  lines without cells, 13 rows of four cells, the three p-values on their
  rows (<.0001, <.0001, 0.3281), two footnotes. Holds.
- 14-1.03 (page 45): four spanners, each with its count and its rule over
  three columns; twelve column labels; the stub of two fields; 17 site rows
  and the total row, 12 cells each. The site rows of the nine arm columns
  add up to the total row. Holds.
- 14-2.01 (pages 46 to 48): the three headers number the pages 1 to 3;
  titles, population line, columns, footnotes and source are the same on
  every page and held once; 58 rows in page order (the two rows that
  continue a block on page 47 included), 12 p-values each on its row; the
  word of footnote 1 broken at its hyphen is joined. Every number of the
  three pages is in its place. Holds.
- 14-4.01 (page 62): two spanners with their rules over three columns each,
  six columns with their counts, 12 rows of six cells, two footnotes.
  Holds.

Nothing extra is in any grid. All five hold; I appended one line each to
kits/cdiscpilot01/gold/signoffs.jsonl (role `reviewer`, keys sorted, the
form of the five lines before them; `compared` also names the spanners,
which grids of format 2 carry):

```text
Out14-1-01  524c38603446856394d69537481d18b0d0b40bb41a3e0dec3e9b3ea19f64ad7f  its page 43
Out14-1-02  cfaf6987b6a98e53e30af31e38f39996c25e29d6f58a1813e70c46c8130521ad  its page 44
Out14-1-03  80fa5bcfdac169719fee96d091d48e3e29ce24499d1d5eedd0eddbd3da4a458c  its page 45
Out14-2-01  b500778f800e6d53ffa8fdde026c5dc314d995ab89069a68f6e0c25a0170e4d5  its pages 46 to 48
Out14-4-01  a44aae8dfc6757959a76f6d2591fee3c8c00df21c9b84e7c9e95b87b954722de  its page 62
```

## Task 2: the 18 classified cells

For every entry of gold/exceptions/csr-real-4a.yaml: the CSR value is the
text the image prints in that cell (rows counted as our grid counts them:
r1 the counts, headings not counted), the class and record fit, and the
proof, applied to our raw value, gives the page's text.

| Cell | Page prints | Ours | Proof | Our raw value under the proof |
| --- | --- | --- | --- | --- |
| Out14-1-02 r2 c5 (completion status) | <.0001 | <0.001 | other_build, X.XXXX, bound <.0001 on p | 6.06e-07: <.0001 |
| Out14-1-02 r5 c5 (adverse event) | <.0001 | <0.001 | the same | 1.29e-10: <.0001 |
| Out14-1-02 r7 c5 (lack of efficacy) | 0.3281 | 0.328 | other_pattern X.XXXX | 0.32813: 0.3281 |
| Out14-2-01 r2, r8, r11, r14, r19, r25, r31, r33, r39, r45, r51, r57 c5 | 0.5934, 0.1439, 0.1409, 0.6477, 0.5947, 0.1530, 0.7885, 0.3875, 0.0030, 0.1262, 0.0133, 0.2326 | 3 decimals | other_pattern X.XXXX | each the page's text (C4) |
| Out14-2-01 r18 c1, c2 (race, the last category) | 0 | 0 (0%) | other_build, template {n} | 0 |
| Out14-2-01 r18 c4 | 1 ( <1%) | 1 (0%) | other_build, bound <1% on pct | 1 of 254, 0.39 percent: 1 (<1%), equal without blanks |

- Class: `rule_choice` fits all 18. SAP templates 2 and 3 show p-values as
  0.xxx and counts as xx (xx%); the page's four decimals, its bound below
  0.0001, its count of 0 without a percent and its bound below 1 percent
  are display choices no document states.
- Records: the 3 cells of 14-1.02 name `custom:real4a-eos-display` (unit
  tfl-disposition), the 15 of 14-2.01 `custom:real4a-display`; r19 c5 also
  names `custom:real4a-mmse-test`, harmless (the difference is the display
  alone; the one-way ANOVA gives the page's 0.5947).
- Proof kinds: `other_pattern` where only the decimals differ,
  `other_build` where the text around the number changes, as ADR-032's
  proofs and real-4's S3 provide.
- check4a.log: for these five outputs 0 differing cells without a class
  (3 and 15 differ, each "with one class and a proof that holds") and 0
  texts that differ.

All 18 hold. I sign the part's exceptions here (ADR-044, amendment of
2026-12-13, item 1).

## Task 3: the report and the gold

Against the files and logs, these claims of docs/reports/real-4a.md hold:
the event's counts (3 analysis sets, 8 data subsets, 12 groupings, 6
methods, 79 analyses, 5 outputs); 749 results in both engines, 0 disagree,
5.0e-13; 695 cells, 677 equal, 18 classified (24/24, 67/70, 228/228,
280/295, 78/78); printed 24, 59, 220, 248, 78; texts 7+1, 9+1, 19+1, 9+1,
11+2, none that differ; every cell with a result has a complete path to
SDTM; the build lines and the kit lock lines (grid hashes 524c3860...,
cfaf6987..., 80fa5bcf..., b500778f..., a44aae8d...); the five lines of
references.log.jsonl appended by `b9e9073` match the records; the readings
match ADR-044's amendments; 17 site groups; the Fisher p-values of 14-1.02
(0.3281 against all other ITT subjects, 0.0114 among those who terminated
early, C3); the one subject without a baseline BMI in the low dose with
category <25 (C3); TRT01PN equal to TRT01AN for every subject (C3); nine
values of DCREASCD among the early terminators (C3).

The event, layouts and records against the SAP and the Define-XML: the
analysis sets match the templates' population lines (all subjects for
templates 1 and 4, ITT for 2 and 3, safety for 12); the rows, columns,
statistics and decimals follow templates 1 to 4 and 12; the tests follow
sections 9.1 and 9.2, and the departures (the MMSE model, the Fisher tests
of the reasons, the place of the p-value, the origin categories, the reason
terms) are records in conflict or asked, or stated with the conflicting
source named. Every quote I looked up stands where cited and means what the
record says, except the anchors of F2 and F3 and the citation of F4. The
analysis results metadata say what the records say they say (C4).

Rule 4 and the scan: no CSR-only text is committed; the CSR's numbers
(allowed) stand in the exceptions file, one record's statement and the
report; see F10 for footnotes whose words the CSR shares with the SAP. No user path, e-mail address or token
(C4).

## Findings

### F1 (minor): the report counts 14 records

docs/reports/real-4a.md line 155: "The 14 records of
gold/decisions/csr-real-4a.jsonl"; the file holds 15 lines and the table
below lists 15 (line 30 also says 15). Fix: 15.

### F2 (minor): a quote cited under the wrong SAP section

gold/decisions/csr-real-4a.jsonl line 2 (`custom:real4a-sites`) cites the
pooling of small sites with anchor "6"; the sentence stands in section 7.1
(multi-center studies). The report's table repeats "SAP section 6" (line
163). The quote test finds a quote anywhere in the document, so it cannot
see a wrong anchor. Fix: anchor "7.1" and the report's text.

### F3 (minor): the MMSE p-value is on page 46, not 47

gold/decisions/csr-real-4a.jsonl line 10 (`custom:real4a-mmse-test`),
evidence anchor "Table 14-2.01, page 47, MMSE, the column of the
p-values": the MMSE block and its p-value start on page 46; page 47 holds
only the block's last two rows. Fix: page 46.

### F4 (minor): the house rule cited for 14-1.02 speaks of the demographics table

gold/decisions/csr-real-4a.jsonl line 13 (`custom:real4a-eos-display`)
gives "a value below 0.001 is shown as <0.001 (the house's
tfl.pvalue.format)" for Table 14-1.02 and quotes that rule, whose text
names the demographics table only. SAP template 2 shows 0.xxx and no
bound, so for 14-1.02 the bound is the house rule extended, not stated.
The report lists this record among the SME candidates (lines 212 to 215),
but neither it nor `custom:real4a-display` carries "(Recommended, pending
SME review.)", which lines 153 to 155 say each point a person must still
decide carries. Fix:
say in the statement that the rule is extended to 14-1.02, and mark both
display records pending SME review.

### F5 (minor): a layout comment names the other display record

kits/cdiscpilot01/gold/layout/Out14-1-02.yaml lines 13 to 14 give the 3
decimals and the bound <0.001 of 14-1.02 as `custom:real4a-display`; the
record of 14-1.02's display is `custom:real4a-eos-display`, which its
exceptions name. Fix the comment.

### F6 (note): the event's description predates 14-4.01

kits/cdiscpilot01/gold/events/csr-real-4a.json line 4, `description`:
"from the SAP (sections 6, 9.1, 9.2 and templates 1 to 4)"; the event also
follows section 11.1 and template 12 since `16e29e0`, as kit.yaml's comment
and the report say. Fix: add them.

### F7 (note): the check excerpt is reordered and partial

docs/reports/real-4a.md lines 268 to 327 show the check's lines of this
part in another order than check4a.log (the "grid ...: N cells, N print a
number" lines stand before the ARS and engine lines in the log) and leave
out three lines of this part (the two "reproduced as printed, but not at
the precision of the result pattern: 0" lines and the "749 results of ours
that the reference does not list" line); line 260 shortens the build's
output path. Every number agrees with the logs. Fix: show the lines in the
log's order, or say that the excerpt is reordered.

### F8 (note): the Status states the sign-offs before they exist

docs/reports/real-4a.md lines 19 to 21 say the grids "are signed off by
the reviewer"; at `00ade55` signoffs.jsonl has no line for them and lines
354 and 358 are TODO. With this review's five lines it becomes true; the
check after the sign-offs (`specfirst check cdiscpilot01`, expected to
pass for these outputs) still has to be run and shown (R8).

### F9 (note): SME-100 to SME-104 are written only here

The five numbers stand only in this report and in one comment of kit.yaml
(SME-104); docs/state/sme-review.md does not list them yet and no record
names its number. Not this part's file: real-4 carries them to the base
session (docs/state/real4.md, "Next").

### F10 (note): two footnotes in git are the words the CSR also prints

`Fn_EOS_2` and `Fn_DEM_2` of the event are the words of SAP templates 2
and 3, cited by `custom:real4a-footnotes`, and identical to the page's
footnotes; `Fn_POP_1`, `Fn_SITE_1` and `Fn_DEM_1` are close rewordings of
the templates' notes, which the CSR repeats; the titles, column labels and
row labels are the CSR's, as ADR-032 decision 2 requires. I find no breach
of rule 4 (the words are the public SAP's, cited, and the comparison needs
them), but ADR-032 rejected copying the CSR's footnotes into git, so the
final review of real-4 should know that this part holds two footnotes
equal to the page's through the SAP.

### F11 (note): "entered" read as the subjects of ADSL

`custom:real4a-populations` (line 1) reads the template's N, the subjects
entered, as every subject of ADSL. Section 6 counts screen failures among
the entered and keeps them out of the analysis datasets, so ADSL's 254 are
the randomized subjects. The page prints 254, so gold equals it, but the
record is `stated` and gives no hint that the template's wording and the
data differ. Fix: say so in the statement, or mark it pending SME review.

## Verdict

- Task 1, the grids against the images: pass. Five sign-off lines
  appended.
- Task 2, the exceptions: pass. All 18 entries hold; no differing cell is
  left without a class.
- Task 3, the report and the gold: pass with minor findings (F1 to F5;
  notes F6 to F11).
- Overall: pass with minor findings. None blocks the merge into
  `track/real4`; F1 to F5 are one-line fixes of a record, a comment or the
  report.

## Pass 2

Reviewer: the same agent, at `531d57e` on `track/real4a` (commits
`4b2fa92` and `531d57e`, `git diff 00ade55..531d57e`). Date: 2026-12-15.

Files the two commits change, at `531d57e` (`git show 531d57e:<path> |
sha256sum`):

```text
73efdee8c5c12cc9979e7b28eaaa8e156595c43dd970e135445f54ded4946539  docs/reports/real-4a.md
7afe02cc26e935b4e1382400630cba8aea80d7f27e874a4f679d82cf9431c56f  docs/reports/real-4a.review.md
378d5d19b57b98d81fca9d6583b1a05201a6ed86cbc5e58a9503b135ec7f2ac0  kits/cdiscpilot01/gold/decisions/csr-real-4a.jsonl
b15776ad139e00e4d8de4ad386430cf41a8bf59508a9eeecae76287df6cb1d79  kits/cdiscpilot01/gold/events/csr-real-4a.json
32d12666ff62105149670b6e9a2f9576b20f14feb194b31a29bcdb4f8024efec  kits/cdiscpilot01/gold/layout/Out14-1-02.yaml
3dbf6f0ba256df9a3e80b90e47e496a4d1d57a797e3b6c8d2881dc4b2a3774a7  kits/cdiscpilot01/gold/signoffs.jsonl
```

The review file and signoffs.jsonl at `531d57e` are byte for byte those
of pass 1 (the five sign-off lines unchanged). The author's logs at
`4b2fa92`, outside git:

```text
0b5813d08e403726e7df3c496df78f8dfc25b249238a2509e2d7979ae21b964e  check4a.log
9c5bdf82f3392f584d4c93990affac49f0ca61891753ca8bcd5a3d94554a8840  build4a.log
```

### The findings of pass 1

- F1: fixed. The report counts 15 records (line 155).
- F2: fixed. `custom:real4a-sites` cites anchor 7.1; the report's table
  says section 7.1; the event's description names 7.1.
- F3: fixed. `custom:real4a-mmse-test` names page 46.
- F4: fixed. `custom:real4a-eos-display` now says the bound is the one the
  house rule gives the demographics table and that template 2 states
  none; both display records end "(Recommended, pending SME review.)".
- F5: fixed. The comment of Out14-1-02.yaml names
  `custom:real4a-eos-display`.
- F6: fixed. The event's description names sections 6, 7.1, 9.1, 9.2 and
  11.1 and templates 1 to 4 and 12.
- F7: fixed in substance; the note stands for two small points. The report
  now says how each block is cut. The cut of the first check block names
  the left-out line of the 749 results but not the two indented lines
  "reproduced as printed, but not at the precision of the result pattern:
  0", also left out; and the build at `4b2fa92` is said to give "the same
  lines as above" while its R engine line takes 1.08 s, not 1.4 s. No
  number of a result or cell differs.
- F8: fixed. The check after the sign-offs is shown and passes (below).
- F9: the note stands as it is: the SME numbers belong to real-4's list,
  and the report now says real-4 adds them at the integration of the parts.
- F10: the note stands as it is, for the final review of real-4; the
  report's section "Review" repeats it.
- F11: fixed. `custom:real4a-populations` says that the template's
  subjects entered are read as every subject of ADSL, pending SME review
  (the quoted phrase is the SAP's, already in its citation).

### The check after the sign-offs

check4a.log ends in `exit 0`: "results: pass", "grids: 15 outputs,
pass", "references: 10 records for 10 outputs with a reference; 10 of them
signed off at their present grid (grid sign-offs by role: reviewer 10 ...);
pass"; no line FAIL. Each of the five grids of this part: 0 problems, the
same counts as at `16e29e0` (24/24, 67/70, 228/228, 280/295, 78/78; 18
cells rule_choice, each with a proof that holds; texts 7+1, 9+1, 19+1, 9+1,
11+2, none that differ).

The report's last check block (lines after "After the sign-offs"): each of
its 22 lines is a line of check4a.log, byte for byte and in the log's
order. It leaves out, as it says, the cells and texts of each grid; it also
leaves out the five lines of the paths to SDTM, the engine lines of the
result set and the section-heading lines. Every left-out line of this part
is identical to a line of the report's earlier check block at `16e29e0`,
whose only lines that the new log lacks are the five missing-record
problems. build4a.log: exit 0, the five display lines and the Python line
as in the report's build block (see F7 for the R line's time).

### What came in with the two commits

A scan of the 430 added lines: no drive path, /mnt/ path, user folder,
e-mail address or token (the only hits are the words of this review that
say so); 0 non-ASCII bytes and 0 CR in the six files. No new CSR text: the
added record wording, comments and description are ours or the SAP's, and
the added check lines are the tool's own text.

### Verdict of pass 2

Pass. F1 to F6, F8 and F11 are fixed; F7 is fixed but for two small
points of wording in the report; F9 and F10 are notes for real-4. Nothing
blocks the merge of real-4a into `track/real4`.
