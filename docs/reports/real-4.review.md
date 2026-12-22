# real-4: final review (rule R7)

Date: 2026-12-20.

Reviewers: fresh-context agents, none of whom wrote the work.

- First pass, on `26c236a5`: four areas, one reviewer each: R (the CSR
  reader and the kit), C (the comparison and the proofs), L (layout and
  grid), M (methods, results and the build).
- Second pass, on `ea1996f5`: three of the areas again (R, C, M), each
  limited to its first pass's findings and their fixes. L had no second
  pass.
- The lead reviewer, on `ca4e3875`
  (ca4e38750e108c9800befa22286180033059ef0a, the pushed tip of
  track/real4, equal to origin/track/real4): findings with the prefix I,
  below.

Commits read: `26c236a5` (first pass), `ea1996f5` (second pass),
`ca4e3875` (lead). Merge base with origin/main: `5da260d`. The file and
line numbers of section I are those of `ca4e3875`; those of each area
file are of the commit it read.

The lead's scope:

1. The fix of C2-1 (`fa8d2c3a`, plant `1d2ad622`) against the second
   pass's run 7, on the checkout's src/ and on a copy with the fix taken
   out; ADR-032's amendment of 2026-12-20 against the code.
2. The fixes of area L, which had no second pass: L1, L2, and the tests of
   L3, L4 and L5, each fixed or pinned and planted.
3. Integration: the gate real-4 and test_gates_real4.py; test_kit.py;
   tests/defects/test_defects.py (D13, D16, D17); the merges `54eeb22`
   and `ccdf64d`; kit.yaml; ADR-044 (decision 5, the amendment "E28 after
   real-4d"); PLAN.md since `5da260d`; the BACKLOG records
   i32.engine-floor-generator and i43.text-the-csr-lacks; the rows of
   docs/lessons.md; docs/state/real4.md.
4. The report docs/reports/real-4.md: Status, the merges of real-4c and
   real-4d, tests/defects on the merged tip, E28, the wording of
   custom:r4c-vs-eot, the clean-clone dry run, the two final-review
   sections, the SME list (SME-100 to SME-129): each claim true, and
   resting on a command and its output.
5. The two end-of-treatment readings side by side: the report's paragraph
   in E28, custom:r4c-vs-eot, custom:r4d-lab-end, SME-117.
6. Rule 4 over the package: scripts/real4_rule4_scan.py, and the report,
   ADRs, tests and commit messages of `5da260d..ca4e3875`.

Known and decided, so not reported: SME-100 to SME-129 stay out of
docs/state/sme-review.md on the track; R4 (CLAUDE.md's sentence on the
kit folder) is the base session's at the merge; the package end is still
ahead (a merge of main after catalog-4d2, every gate on a clean clone with
a strict run of all of tests/defects, a delta review, A5, then "ready"),
and the dry run on `c4bb552` is not the final gate; C2-5, C2-7, the half
of M2-2 on test_build's toy build and the area notes the report leaves
open wait; the 13 printed labels the scan lists stay; `f852fa32` is an
unpushed object in no ref.

How the lead worked. The checkout was not changed: `git status --short |
wc -l` gave 0 before and after every run, and this file is the only one
written. Scripts lie in a scratch folder outside every checkout (`$R`
below) and run under WSL from the checkout's root with scripts/env.sh;
nothing heavy was run (no build, check, gate, make test, clean clone or
tests/defects; one unit-test file, or a few small ones, at a time).
Every output was filtered of the lines that print a value of the CSR
(rule 4) before it was read; no word of the CSR, the SAP or other
third-party documents and no value of the data is written here: places,
counts and hashes only. A plant is a copy of src/ in the scratch folder
with one rule broken, run as `pytest -o "pythonpath=<copy>/src tests"`
(the method of the passes; each run prints which specfirst it imported).

## The lead reviewer's findings (prefix I)

### I1, must fix: two whole footnotes of the CSR in gold, printed by the build, and a report that says the scan finds none

Where: kits/cdiscpilot01/gold/events/csr-real-4d.json:4825-4830
(globalDisplaySections[0].subSections[1], id Fn_LB_Shift, and
subSections[2], id Fn_LB_Pct); docs/reports/real-4.md:146-147 and
5714-5719; docs/state/real4.md:305-307; scripts/real4_rule4_scan.py:
112-127.

What is wrong.

- Fn_LB_Shift is, word for word, footnote 1 of CSR 14-6.04 (21 words).
  Fn_LB_Pct is footnote 1 of CSR 14-6.02 (31 words by the scan's word
  rule), which 14-6.03 prints too. The longest part of either that stands
  in a document of the kit is 4 and 9 words. The build prints both:
  Out14-6-04, and Out14-6-02 and Out14-6-03 (grids and pages).
- The base session's ruling of 2026-12-20, as the report gives it
  (5574-5579, 5714-5716): gold's texts come from the kit's documents or
  our own words, never from the CSR; the line rule 4 draws for gold is a
  passage that stands in the CSR alone, a footnote among them. These two
  are such passages.
- The scan takes gold's strings from gold/decisions/*.jsonl and
  gold/layout/*.yaml only (lines 114 and 123; lines 131 to 138 read the
  built texts and the data it compares against). The footnotes of the
  real-4 tables, and every other display text of the four real-4 events,
  stand in gold/events/, which it never reads. So "the scan finds none"
  and "every footnote's run stands in a document of the kit"
  (5716-5718), Status's "finds no passage of the CSR alone in gold"
  (146-147) and the state file's same words claim more than the scan
  read, and are false of gold.
- The same day the base session ruled, for SME-116, SME-128 and SME-129,
  that gold follows the CSR's printed texts where a SAP template has more
  (real-4.md:3894-3901; BACKLOG i43.text-the-csr-lacks), and SME-128
  (3887-3889) says the footnotes of 14-6.02 and 14-6.03 are the CSR's
  note. The two rulings collide on these two footnotes; neither the
  report nor an ADR reconciles them.
- Seven places of the events hold printed labels equal to a text of the
  CSR, outside the 13 the ruling names (it names runs of layouts only):
  the stub of 14-5.01 in csr-real-4b.json outputs[0] and outputs[1] (5
  words, 3 of them in a document), the stub of 14-7.01 in csr-real-4c.json
  outputs[1] and outputs[2] (7 words, 6 in a document), and a row label of
  14-6.01 as the name of a group in csr-real-4d.json
  analysisGroupings[5].groups[2], [13].groups[6] and [15].groups[6] (5
  words, 3 in a document). And csr-real-4a.json's Fn_DEM_1 (19 words)
  holds a run of 5 words of footnote 1 of 14-2.01, 4 of them in a
  document.

How I know (i_events.py: every string of gold/events/*.json of 5 words or
more against each parsed CSR text separately and against the four kit
documents; places and counts only; lines trimmed at 200 characters):

```
$ bash $R/i_events.sh
csr-real-4b.json:outputs[0].displays[0].display.displaySections[1].orderedSubSections[0].subSection.text: 5 words; longest run with the CSR 5 words (14-5.01, stub); equal to a CSR text: True; its longest part in a document 3 words; printed in 12 built files (O
csr-real-4b.json:outputs[1].displays[0].display.displaySections[1].orderedSubSections[0].subSection.text: 5 words; longest run with the CSR 5 words (14-5.01, stub); equal to a CSR text: True; its longest part in a document 3 words; printed in 12 built files (O
csr-real-4c.json:outputs[1].displays[0].display.displaySections[1].orderedSubSections[0].subSection.text: 7 words; longest run with the CSR 7 words (14-7.01, stub); equal to a CSR text: True; its longest part in a document 6 words; printed in 8 built files (Ou
csr-real-4c.json:outputs[2].displays[0].display.displaySections[1].orderedSubSections[0].subSection.text: 7 words; longest run with the CSR 7 words (14-7.01, stub); equal to a CSR text: True; its longest part in a document 6 words; printed in 8 built files (Ou
csr-real-4d.json:analysisGroupings[5].groups[2].name: 5 words; longest run with the CSR 5 words (14-6.01, lines[242].label); equal to a CSR text: True; its longest part in a document 3 words; printed in 16 built files (Out14-6-01.html, Out14-6-01.json, Out14-6
csr-real-4d.json:analysisGroupings[13].groups[6].name: 5 words; longest run with the CSR 5 words (14-6.01, lines[242].label); equal to a CSR text: True; its longest part in a document 3 words; printed in 16 built files (Out14-6-01.html, Out14-6-01.json, Out14-
csr-real-4d.json:analysisGroupings[15].groups[6].name: 5 words; longest run with the CSR 5 words (14-6.01, lines[242].label); equal to a CSR text: True; its longest part in a document 3 words; printed in 16 built files (Out14-6-01.html, Out14-6-01.json, Out14-
csr-real-4d.json:globalDisplaySections[0].subSections[1].text: 21 words; longest run with the CSR 21 words (14-6.04, footnotes[0]); equal to a CSR text: True; its longest part in a document 4 words; printed in 4 built files (Out14-6-04.html, Out14-6-04.json, O
csr-real-4d.json:globalDisplaySections[0].subSections[2].text: 31 words; longest run with the CSR 31 words (14-6.02, footnotes[0]); equal to a CSR text: True; its longest part in a document 9 words; printed in 8 built files (Out14-6-02.html, Out14-6-02.json, O
$ grep -n "glob" scripts/real4_rule4_scan.py
114:    for path in sorted((KIT / "gold" / "decisions").glob("*.jsonl")):
123:    for path in sorted((KIT / "gold" / "layout").glob("*.yaml")):
131:    for path in sorted((BUILT / "gold" / "grid").glob("*.json")):
134:    for path in sorted((BUILT / "gold" / "out").glob("*.html")):
138:    for path in sorted((BUILT / "inputs" / "data" / "sdtm").glob("*.parquet")):
```

The Fn_DEM_1 run comes from a second form of the same script that, for
csr-real-4a.json, takes the longest run found in no document:
`csr-real-4a.json:globalDisplaySections[0].subSections[4].text: 19 words;
longest run with the CSR 5 words (14-2.01, footnotes[0]); equal to a CSR
text: False; its longest part in a document 4 words; printed in 4 built
files (Out14-2-01.html, Out14-2-01.json, O` (trimmed there).

The lead's wider probe (i_rule4.py, 5-word windows, below under I2)
flagged csr-real-4a.json's Fn_SITE_1 too, with two runs of 9 words. Held
against each CSR text alone (i_ev4a.py), every run of it stands in a kit
document (runs of 8 and 6 words, "whole run in a document True"): the
windows of two CSR texts joined, not a finding.

To fix (the base session's call): reconcile the two rulings for the texts
of gold/events: reword the two footnotes from the kit's documents or in
our own words (the comparison then needs an entry in `texts` for each,
and the three grids new sign-offs), or record them as an exception with
its reason, as for the 13 labels; extend the scan to gold/events/ (and
gold/adam/, whose strings it does not read either) and name every label
it finds; correct Status, the section on rule 4 and docs/state/real4.md.

### I2, must fix: a test holds the whole last sentence of a CSR footnote and calls it invented

Where: tests/unit/test_csr_texts_flag.py:22 (`FLAG`), :82 and :93,
against the docstring at :11; tests/unit/test_csr_texts_flag_unmarked.py:27
imports `FLAG`.

What is wrong: `FLAG` is, word for word, the whole last sentence of
footnote 4 of CSR 14-5.01 (13 words; footnotes[3] counted from 0); line
82 holds 8 words of it in a row, line 93 holds 5. The docstring says the
footnotes are invented (rule 4). The file came in with `bdaa9d6c`
(2026-12-15) and is on origin. The S5 sentences of the same commit were
reworded at `fa8d2c3a` (real-4.md:5581-5582); these were not. The report
gives the ruling that the guard of C3 covers what we write about the
CSR, tests included (5576-5577). The first pass of area C copied words of
the same sentence from this test into its file; those five lines are
withheld below.

How I know (i_flag.py: each string of a line against each parsed CSR text
separately):

```
$ bash $R/i_areas.sh        (its first part)
tests/unit/test_csr_texts_flag.py:22: a string of 13 words; longest run in a CSR text 13 words (14-5.01, footnotes[3]); the whole string stands in a CSR text: True
tests/unit/test_csr_texts_flag.py:82: a string of 10 words; longest run in a CSR text 8 words (14-5.01, footnotes[3]); the whole string stands in a CSR text: False
tests/unit/test_csr_texts_flag.py:91: a string of 11 words; longest run in a CSR text 4 words (14-5.01, footnotes[3]); the whole string stands in a CSR text: False
tests/unit/test_csr_texts_flag.py:93: a string of 11 words; longest run in a CSR text 5 words (14-5.01, footnotes[3]); the whole string stands in a CSR text: False
$ git log --format='%h %ad %s' --date=short --diff-filter=A -- tests/unit/test_csr_texts_flag.py
bdaa9d6c 2026-12-15 real-4: piece 3, S5 and S6, two more proofs of a footnote
$ git branch -r --contains bdaa9d6c
  origin/track/real4
  origin/track/real4b
  origin/track/real4c
```

The lead's probe over the package (5-word windows of the CSR's parsed
texts, 627 of them; runs found in no kit document are "CSR only"):

```
$ bash $R/i_rule4.sh        (its last part)
CSR 5-word windows: 627; documents: sap 13169 words, dataguide 1996 words, define-adam 3446 words, define-sdtm 1594 words
kit files: CSR only 12, also in a kit document 163, files 17, runs 175
track's added lines: CSR only 8, also in a kit document 17, files 75, runs 25
commit messages: commits 139
  track's added lines; PLAN.md:1628; 13 words; in sap
  track's added lines; docs/reports/real-4.md:221; 8 words; in sap
  track's added lines; docs/reports/real-4d.md:85; 8 words; in sap
  track's added lines; tests/unit/test_csr_texts_flag.py:22; 13 words; CSR only
  track's added lines; tests/unit/test_csr_texts_flag.py:82; 8 words; CSR only
  track's added lines; tests/unit/test_csr_texts_flag.py:93; 5 words; CSR only
  track's added lines; tests/unit/test_real4_real-4b.py:112; 7 words; CSR only
  track's added lines; tests/unit/test_real4_real-4b.py:323; 7 words; CSR only
  track's added lines; tests/unit/test_real4_real-4d.py:307; 5 words; CSR only
  track's added lines; tests/unit/test_real4_real-4d.py:66; 5 words; CSR only
  track's added lines; tests/unit/test_real4_real-4d.py:76; 5 words; CSR only
```

Of the 12 places in kit files, 10 are those of I1 and 2 are Fn_SITE_1's
joined windows. The commit messages of `5da260d..ca4e3875` hold no run
(the line "commit messages: commits 139" lists none); the report and the
ADRs hold none found in no document. The five lines of
test_real4_real-4b.py and test_real4_real-4d.py are I11.

To fix: words of our own for `FLAG` and lines 82 and 93, as `fa8d2c3a`
did for S5, with the tests still failing on their plants. Whether the
public history is rewritten is the owner's call (rule 6).

### I3, must fix: SME-117 in the report keeps the wording the report says was corrected

Where: docs/reports/real-4.md:3823-3826 (SME-117, the bullet of the
vital signs), against 5159-5161 and 5167-5180.

What is wrong: the bullet still calls the build's reading (the latest
visit with a value) the meaning of the pilot's AENTMTFL in ADLBC and
ADLBH. The section "The wording of custom:r4c-vs-eot" says that wording
was wrong, since the pilot's own laboratory records flag the record of
Week 24 even without a value (3 pairs, bilirubin), and that the record
and gold/adam/advseot.yaml now say the meaning the Define-XML gives the
flag; the E28 paragraph says "The point now says the meaning the
Define-XML gives the flag" (5160-5161). The record (csr-real-4c.jsonl:6)
and advseot.yaml:9-11 were changed (`5e350df3`); the report's SME list,
the text an SME reads, was not. So the report describes the first of the
two readings in two ways, one of which it calls wrong.

Both bullets of SME-117 carry "(Recommended, pending SME review)", so do
the statements of both records (each ends with it), and the E28
paragraph says "each by recommendation, pending SME review": that part
holds.

How I know (lines read):

```
$ grep -n "AENTMTFL" docs/reports/real-4.md | cut -c1-60
217:| 14-6.01 Lab continuous by visit | 80 to 94 (15) | safe
3825:    the pilot's AENTMTFL in ADLBC and ADLBH, and the re
3836:    24 has none (3 pairs, bilirubin), as the Define-XML
5155:the 81, 54 and 15 rows), in the laboratory tables the r
5158:reading the meaning of AENTMTFL in the pilot's own ADLB
5171:the meaning of AENTMTFL of the pilot's own ADLBC and AD
5175:Define-XML gives AENTMTFL of ADLBC and ADLBH, and the s
```

To fix: the bullet as the record now says it.

### I4, should fix: each record calls its own reading the Define-XML's

Where: kits/cdiscpilot01/gold/decisions/csr-real-4c.jsonl:6
(custom:r4c-vs-eot, statement), csr-real-4d.jsonl:4 (custom:r4d-lab-end,
statement); docs/reports/real-4.md:3834-3837 and 5172-5173.

What is wrong: custom:r4c-vs-eot calls the latest visit with a value
"the meaning the Define-XML gives AENTMTFL of ADLBC and ADLBH", and cites
only the variable's label in define-adam (10 words). custom:r4d-lab-end
says "the Define-XML's AENTMTFL flags the record of Visit 12 whatever its
value", and cites the label and the derivation (39 words). SME-117's
laboratory bullet says no value "as the Define-XML's AENTMTFL and the CSR
have it", and the report says of the vital signs' reading "It is the
meaning the Define-XML gives the flag (the record cites its label)". One
entry of the Define-XML is thus said to back two readings that part on a
record of Week 24 without a value, and nowhere is the SME told that its
label and its derivation part there, nor which half each record cites.
The quoted phrases are the records' and the report's own words.

How I know: the two statements read, and (a python loop over the two
files, printing no third-party word):

```
$ python - (for each record: status, length of the statement, whether it ends with the mark, the document of each citation, the words of the define-adam citations)
custom:r4c-vs-eot status asked ; statement chars 1603 ; ends with the mark: True ; citations by document ['sap', 'sap', 'sap', 'sap', 'define-adam'] ; words of the define-adam citations [10]
custom:r4d-lab-end status conflict ; statement chars 840 ; ends with the mark: True ; citations by document ['sap', 'sap', 'sap', 'define-adam'] ; words of the define-adam citations [39]
```

To fix: in both statements and in SME-117, say that the label of
AENTMTFL in the Define-XML reads as real-4c's reading and its derivation
as real-4d's, and that the pilot's laboratory records follow the
derivation; each reading stays (Recommended, pending SME review). Text
only, as `5e350df3` was.

### I5, must fix: three gates count 69 recomputed analyses; the pilot now has 214

Where: src/specfirst/gates.py:1087 (`RECOMPUTE_ANALYSES = 69`), 1106-1116
(`_recompute`), and the gates real-3 (1844), issue-29 (1994) and issue-31
(2023) that call it; src/specfirst/recompute/generate.py:166;
src/specfirst/recompute/bundle/compare.py:118-135;
docs/reports/real-4.md:381-391, 484-486, 927-930.

What is wrong: `_recompute` passes only if the recomputation's counts
equal `{"reproduced": 69}`. generate writes a plan entry for every
analysis of every result set of kit.yaml (line 166, no filter), and
compare.py counts every entry under its status (reproduced, differs, or
`not covered`, lines 63-64 and 133-135). The pilot's kit now lists 7
result sets with 214 analyses. Whatever each script gives, the counts
cannot equal `{"reproduced": 69}`: the check "recompute" of the three
gates fails on track/real4 as it stands, and would on main after the
merge. The report's plan put this at integration ("Every new event
changes it, and the gates that count it (issue-29, real-3) with it",
381-384; "`RECOMPUTE_ANALYSES` and the other gates' counts updated, the
review page measured", 484-486) and left "an analysis of a dataset of
our own" (ADCM, ADVSEOT) for real-4b and real-4d to settle (927-930:
recompute runs on the reference ADaM). None of it is done, reported, or
named among what the package end still does; no part's report mentions
recompute; the review page of issue #31, which "needs a measurement
before the gate" (389-391), is not reported either. Not run as a gate
(heavy); by the code and the count:

```
$ bash $R/i_rc2.sh   (recompute.run.analysis_numbers on the built pilot: the analyses the recomputation reads)
RECOMPUTE_ANALYSES 69 ; analyses of the kit's result sets 214 {'common-safety-displays': 31, 'csr-real-4a': 79, 'csr-real-4b': 22, 'csr-real-4c': 11, 'csr-real-4d': 33, 'efficacy-adas': 28, 'efficacy-cibic': 10}
1844:              _recompute),
1994:              _recompute),
2023:              _recompute),
$ grep -n -i "recompute" docs/reports/real-4a.md docs/reports/real-4b.md docs/reports/real-4c.md docs/reports/real-4d.md
(no output)
```

To fix: decide which analyses of the pilot the recomputation covers (the
comment at gates.py:1085-1086 still says the pilot's three reporting
events) and how an analysis of a dataset of our own enters its sealed
run, by an amendment of ADR-021 if what issue #29 promises changes; set
the count; measure the review page; name real-3, issue-29 and issue-31
among the package end's gates.

### I6, note: C2-1's message says "fires nowhere" also where a flag fires in a cell not classified

src/specfirst/machine/csr.py:1706-1726. `named` takes only a cell entry
whose cell is classified and whose flag fires; `barred` takes every cell
entry of the output that cites the decision with a flag. A flag that
fires in a cell that is not classified therefore gets the message "a flag
of the output's own that fires nowhere". It fails closed (the footnote
is refused); the words only overstate. Read, not run.

### I7, note: the gate's descriptive check as it now stands has not run as a gate

The clean-clone dry run is on `c4bb552`; R2's fix (`68ce6549`), by which
`_descriptive` also returns `references.checks(...)`
(gates.py:697-734), came after it. Its unit test passes (below); the
package end's clean-clone run covers it.

### I8, note (R8): the CI claims show no command or output

docs/reports/real-4.md:5269-5273, 5464-5466 and 5476-5478 say `ci` and
`reader` succeed on `c4bb552`, `a1597349`, `26c236a5` and `ea1996f5`
("read through the GraphQL API"), with no command and no output; CI on
`ca4e3875` is not stated. Not checked here (no gh in this shell, and the
REST limit is shared).

### I9, note: the E28 paragraph's counts read two ways

docs/reports/real-4.md:5153-5155: "with or without a value they give 79,
52 and 15 of the 81, 54 and 15 rows" can be read as both readings giving
those counts. SME-117 (3825-3827) and the record say the reading "with or
without a value" gives 79, 52 and 15, and the build's reading all 81, 54
and 15. Suggest "the reading with or without a value gives ...".

### I10, note: ADR-002's amendment does not list the PLAN.md edit it brought

`a99953d6` changed the gate of real-2 in PLAN.md (R11's floor near zero,
"ADR-002's amendment of 2026-12-16"). ADR-044's amendment lists its four
PLAN.md edits (ADR-044.md:503-505); ADR-002's amendment (236-309), which
the edit follows and the base session approved for the owner, names no
PLAN.md edit. The edit says what the amendment decided.

```
$ git log --format='%h %ad %s' --date=short 5da260d..ca4e3875 -- PLAN.md | cut -c1-100
a99953d6 2026-12-17 real-4: S-lab3's docs, ADR-002's amendment, PLAN.md, BACKLOG; ADR-044's wording
11c5f165 2026-12-16 real-4: ADR-044's amendment of 2026-12-16 (E28 after real-4d) and its PLAN.md ed
96294811 2026-12-14 Merge origin/main 57442fe into track/real4: exam-testonly (730c041) and catalog-
f9a51899 2026-12-13 Merge origin/main f4086c6 into track/real4: refcheck (ADR-032), ops four slots,
1c50d368 2026-12-09 Merge origin/main into track/real4: methods (issue #32, ADR-045), real-6, ops an
```

### I11, note: tests hold printed labels the ruling on the 13 does not name

tests/unit/test_real4_real-4b.py:112 and :323 (7 words: the row label of
Out14-7-04 the ruling keeps), test_real4_real-4d.py:307 (the column
label of Out14-6-01 the ruling keeps; i_flag.py: "the whole string stands
in a CSR text: True", 14-6.01 columns[2].label), :66 and :76 (5 words
each, found by the window probe; not in one CSR text's titles, column
labels or footnotes, so by place row labels of the laboratory tables).
Of the kind the ruling keeps; it names runs of layouts only.

### I12, note: REAL4_TABLES' pages are read by no check of the gate

src/specfirst/gates.py:662-672. The gate takes the 16 tables' names from
REAL4_TABLES and their counts from REAL4_COUNTS (676-684); the page
ranges are read only by tests (test_gates_real4.py sums them to 89,
test_real4_real-4a.py ties them to the references). Harmless while those
tests hold.

### What holds (lead)

1. **C2-1 is fixed, fails closed, and is planted.** Run 7 of the second
   pass (c2_widen.py) on the checkout refuses the footnote; with the three
   lines of the fix taken out of a copy of ca4e3875's src/ it classifies
   it, as on `ea1996f5`; the two tests that hold the fix fail on both
   copies and pass on the checkout:

   ```
   $ bash $R/i_c21.sh
   ca4e38750e108c9800befa22286180033059ef0a
   0
   diff -r .../i_src/head/src/specfirst/machine/csr.py .../i_src/nofix/src/specfirst/machine/csr.py
   1724,1726d1723
   <     if not named and barred:
   <         return reasons + [given + ", and a flag of the output's own that fires nowhere bars "
   <                           "S7's way too: " + ", ".join(barred)]
   == run 7 (c2_widen.py) on the checkout's src (ca4e3875)
   specfirst from /mnt/d/trial_work/specfirst-real4/src
   problems of footnote 4: 1 ; S6's refusal of the number: False ; S7 named: False
   texts classified: {}
   == run 7 on ca4e3875 with the fix of C2-1 taken out
   specfirst from .../i_src/nofix/src
   problems of footnote 4: 0 ; S6's refusal of the number: False ; S7 named: False
   texts classified: {'footnote 4': 'rule_choice'}
   == run 7 on ea1996f5's src
   specfirst from .../i_src/ea/src
   problems of footnote 4: 0 ; S6's refusal of the number: False ; S7 named: False
   texts classified: {'footnote 4': 'rule_choice'}
   == run 7 on 26c236a5's csr.py (the second pass's c2_old)
   specfirst from .../c2_old/src
   problems of footnote 4: 1 ; S6's refusal of the number: True ; S7 named: False
   texts classified: {}
   == tests/unit/test_csr_texts_flag_unmarked.py and test_csr_texts_flag.py against head
   52 passed in 12.79s
   == ... against nofix
   FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_that_fires_in_no_cell_of_its_own_bars_both_ways
   FAILED tests/unit/test_csr_texts_flag_unmarked.py::test_a_flag_of_the_output_over_a_p_value_the_decision_does_not_bind_bars_s7
   2 failed, 50 passed in 8.45s
   == ... against ea
   (the same two FAILED lines)
   2 failed, 50 passed in 8.06s
   0
   ```

   (SPECFIRST_STRICT=1. Run 7 is the toy footnote of the second pass,
   with a flag of its own.) ADR-032's amendment of 2026-12-20
   (ADR-032.md:1137-1186) says what the code does: S7's way is barred
   when a cell entry of the output cites the decision with a flag and
   none fires in a classified cell. Every case the fix adds is a refusal,
   so "none widens it" holds by the code.

2. **L1 and L2 are fixed and planted; the tests of L3, L4 and L5 fail on
   their plants.** The probes of L's first pass on the checkout: P1 (L2)
   is refused, P4 (L1) gives one problem that names the other method, and
   the build names that cause; P2, P3 (L7), P5 (L8) and P8 (L9) behave as
   the first pass found and stay notes; P6 leaves the lead row's extra
   cell empty.

   ```
   $ bash $R/i_l.sh
   == the four test files on the checkout
   250 passed in 9.44s
   == the first pass's probes P1 to P8 on the checkout (L_probe.py)
   P1 statistics with labels, values, order: parse refuses: layout: columns: a layout with 'statistics' has no labels, values or order, the keys of a column grouping
   P2 columns.statistics: 5: parse raises TypeError: 'int' object is not iterable
   P3 columns.sets: 5: parse raises TypeError: 'int' object is not iterable
   P4 a set's twin of another method: parse accepts; problems: 1 ["columns.sets: the set 'm' shows 'A_AGE_M' in place of 'A_AGE', which is of another method (M_N, not M_CONT)"]
   P4 build: GridError: the layout does not fit the reporting event: columns.sets: the set 'm' shows 'A_AGE_M' in
   P5 statistics without a header block: parse accepts; problems: 0 []
   P6 K2 lead row with K10 extra: parse accepts; problems: 0 []
   P6 rows: ['n', 'Sex_F', 'Sex_M'] lead row's extra cell empty: True other rows' extra cell has an ARD row: True
   P7 truncate on a groups block: parse refuses: layout: rows[1]: unknown key 'truncate'
   P8 occurring named as the extra cell's part: parse accepts; problems: 0 []
   == plant control: 83 failed, 151 passed, 16 errors in 10.57s
   == plant L1-twin-method: 1 failed, 249 passed in 10.63s
       FAILED tests/unit/test_layout_kinds.py::test_a_sets_twin_of_another_method_is_refused
   == plant L2-grouping-keys: 3 failed, 247 passed in 10.62s
       (three cases of test_a_planted_form_of_statistics_as_columns_is_refused)
   == plant L3-statistics-extra-taken: 1 failed, 249 passed in 10.94s
       (one case of test_a_planted_form_of_statistics_as_columns_is_refused)
   == plant L4-lead-fills-extra: 1 failed, 249 passed in 10.71s
       FAILED tests/unit/test_layout_within_extra.py::test_a_lead_row_leaves_the_extra_column_empty
   == plant L5-item-cell-under-statistics: 1 failed, 249 passed in 10.90s
       FAILED tests/unit/test_layout_kinds.py::test_a_planted_form_of_statistics_as_columns_is_refused[<lambda>-message9]
   == plant L9-occurring-reads-extra: 250 passed in 9.70s
   0
   ```

   (The four files: test_layout_kinds.py, test_layout_lab.py,
   test_layout_real4.py, test_layout_within_extra.py. The control breaks
   the statistics columns outright, to show the copy is the one imported.
   L9 is still unplanted, as the report leaves it.) layout.py:1350-1352
   (L2) and 1591-1598 (L1) are the fixes; ADR-003's paragraph "After the
   final review (2026-12-20)" says what they do.

3. **The gate real-4 and the kit's pins.** REAL4_COUNTS
   (gates.py:676-684) equals the counts the report gives for the 16
   tables; `_descriptive` (697-734) ends `return references.checks(ctx.root,
   PILOT, ctx.out) and passed`; the comment of GATES["real-4"] names it
   (R2-1, `fa8d2c3a`).

   ```
   $ bash $R/i_units.sh     (SPECFIRST_STRICT=1, one file at a time)
   ca4e38750e108c9800befa22286180033059ef0a
   0
   == tests/unit/test_gates_real4.py (STRICT)
   10 passed in 2.76s
   == tests/unit/test_kit.py (STRICT)
   43 passed in 23.82s
   == tests/unit/test_csr_texts_flag_unmarked.py (STRICT)
   24 passed in 4.84s
   == ruff and ASCII of the files of the second pass's fix
   All checks passed!
   lessons: 266 rows, numbered 1 to 266
   0
   ```

4. **The merges keep both parts.** In both, the two append-only files are
   the first parent's file whole, then the second parent's added lines;
   the other files the merges edited beyond both parents are the report,
   the lessons and, in `ccdf64d`, kit.yaml, test_kit.py and a comment of
   three layouts (F7: "PLAN.md decision 17" for "decision 17 of ADR-044";
   no other change). `git show --cc` of kit.yaml and test_kit.py: the
   decision files real-4c then real-4d, the references in output order,
   seven result sets, 26 variants and the cut's "2 of 26" pinned.

   ```
   $ (for each merge: line counts of the base, both parents and the merge; "p1 whole first" compares the merge's first lines with the first parent's file, "p2's added lines last" its last lines with the second parent's added lines)
   merge 54eeb223: parents 20bb1128 ac8dd0cc, base c0da64e
     references.log.jsonl: base 28, p1 28, p2 32, merge 32; p1 whole first yes; p2's added lines last yes
     signoffs.jsonl: base 13, p1 13, p2 17, merge 17; p1 whole first yes; p2's added lines last yes
   merge ccdf64d0: parents 8f812abb 6d8a7f10, base a99953d
     references.log.jsonl: base 28, p1 32, p2 32, merge 36; p1 whole first yes; p2's added lines last yes
     signoffs.jsonl: base 13, p1 17, p2 17, merge 21; p1 whole first yes; p2's added lines last yes
   $ git show --cc --format= --name-only 54eeb223
   docs/lessons.md
   docs/reports/real-4.md
   docs/reports/real-4c.md
   $ git show --cc --format= --name-only ccdf64d0
   docs/lessons.md
   docs/reports/real-4.md
   docs/reports/real-4d.md
   kits/cdiscpilot01/gold/layout/Out14-5-01.yaml
   kits/cdiscpilot01/gold/layout/Out14-5-02.yaml
   kits/cdiscpilot01/gold/layout/Out14-7-04.yaml
   kits/cdiscpilot01/gold/references.log.jsonl
   kits/cdiscpilot01/gold/signoffs.jsonl
   kits/cdiscpilot01/kit.yaml
   tests/unit/test_kit.py
   ```

   The real-4c merge's kit check shows 22 outputs and 17 references, the
   real-4d merge's 26 and 21, as the report says.

5. **tests/defects/test_defects.py** (read, not run: heavy): the
   exceptions read through the kit's loaders of several files; D13 plants
   in the one file that holds the entry; D16's `_pages_read` reads the
   pages as the check reads them. The report's STRICT runs (116 passed on
   `c4bb552` and on the fixes of the first pass) are its evidence.

6. **The clean-clone dry run's logs agree with the report.**
   build/gates/real-4/clean-clone.log (2697 lines) and clone/gate.log
   (2617), filtered: commit `c4bb5520`, "(clean)", 13 checks PASS, "GATE
   real-4: PASS"; the unit tests "5012 passed, 109 deselected in
   3896.88s"; "descriptive: 16 tables built against the CSR; classified
   differences: 1 reference_error, 1866 rule_choice"; the three notes of
   the system lock; the job real4-defects2 beside it in slot 0. The
   report's excerpt is a faithful cut.

7. **The package's rule-4 scan reproduces the report's block.**
   `python scripts/real4_rule4_scan.py` on the built pilot (its kit.yaml
   equal to the checkout's: `cmp` printed "same") gives the 52 lines of
   real-4.md:5620-5671 unchanged ("same (first 200 columns of each
   line)" by diff). What it reads is I1.

8. **PLAN.md since `5da260d`**: 12 lines in, 7 out, in five places: four
   under ADR-044's amendment "E28 after real-4d" (E28's row, the item of
   real-4, the risk of section 15, appendix D.1's row of 14-6.03; listed
   at ADR-044.md:503-505), one under ADR-002's (I10). The real-4 gate's
   text is unchanged. ADR-044's decision 5 and the amendment agree with
   the build: 14-6.03 is built from the reference ADLBC and ADLBH, with no
   spec of our own; ADCM and ADVSEOT are the two specs of our own.

9. **BACKLOG, lessons, state.** i32.engine-floor-generator (waits for
   catalog-4d2) says what ADR-002's amendment of 2026-12-16 leaves to the
   generator; i43.text-the-csr-lacks (waits for an SME's answer) carries
   "(Recommended, pending SME review.)" and the base session's option A.
   docs/lessons.md: 266 rows numbered 1 to 266, the track's 240 to 266.
   docs/state/real4.md says the state through `1c40b509` and names the
   lead review next; its sentence on the scan is I1.

10. **SME list.** SME-100 to SME-129 each stand once (29 as bullets;
    SME-110 in a sentence, its entry the base session's), real-4c's
    SME-117 to SME-120 and real-4d's SME-121 to SME-129 as the merges say;
    the two readings stand side by side in SME-117, each "(Recommended,
    pending SME review)". Its wording is I3 and I4.

## First pass: R, the reader and the kit

The area file follows verbatim; only its top heading is demoted one level (## to ###).

### Area R: the CSR reader and the kit

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: 26c236a532d775f823bb494a35338e1900a645db (track/real4 at 26c236a5).
Checkout: D:/trial_work/specfirst-real4, nothing in it changed. Scripts and their
output are in the scratch folder (r_tests.sh, r_probe.sh, r_probe.py).

### What I read

- The track's changes, `git diff 5da260d 26c236a5 -- <path>`, then the files in full:
  src/specfirst/machine/csrparse.py (838 lines; format 1 and the wide reader),
  src/specfirst/machine/references.py (522 lines, the append-only code included),
  src/specfirst/machine/kitexceptions.py, the diff of src/specfirst/kit.py (CsrTable,
  ReferenceRecord, OwnProject, `_reference_problem`, `_own_project`, the exceptions
  list), and where they are called: build.py (`build`, `run_own_project`,
  `csr_comparison`, `display_checks`, `reproduction`, `check`), runner.py (its diff),
  reproduce.py (`load_exceptions`, its use at 1149), the loaders of results.py and
  csr.py, gates.py (`_completeness`, `_references`, `_descriptive`, GATES["real-4"]).
- Tests: tests/unit/test_csr_wide.py, test_csr_wide_pages.py, test_references.py,
  test_exceptions_parts.py, test_own_project.py, test_csr_efficacy_grids.py,
  tests/toy_kit.py (diff), and for context test_kit.py (the reference and the kit
  folder), test_gates_real4.py, tests/defects/test_defects.py (D16, D17).
- Decisions: ADR-044 decisions 2, 3, 5, 6, the amendments "after refcheck",
  "(2): the wide reader", "14-1.01, 14-1.02 and 14-4.01 by the wide reader" and
  "E28 after real-4d"; ADR-032 decisions 5 to 8.
- Report docs/reports/real-4.md: Status, "Shared piece 2", "Shared piece 2b",
  "Piece 1: the wide reader", the last section (the clean-clone gate).
- kits/cdiscpilot01/kit.yaml (build block, references), the file list of
  kits/cdiscpilot01/gold/, the `compared` field of gold/signoffs.jsonl (our own
  text), build/gates/real-4/clone/gate.log (lines without a cell ID only).

### What I ran

1. The unit tests of the area, one file at a time, under SPECFIRST_STRICT=1
   (r_tests.sh, WSL, poppler 24.02.0):

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -u root -- bash .../review/r_tests.sh
26c236a532d775f823bb494a35338e1900a645db
pdftotext version 24.02.0
== tests/unit/test_csr_wide.py            60 passed in 1.81s
== tests/unit/test_csr_wide_pages.py      13 passed in 4.72s
== tests/unit/test_references.py          51 passed in 5.09s
== tests/unit/test_exceptions_parts.py     7 passed in 2.08s
== tests/unit/test_own_project.py         17 passed in 3.52s
== tests/unit/test_csr_efficacy_grids.py   1 passed in 2.68s
```

2. Probes (r_probe.sh SECTION, which runs r_probe.py and drops any line with a
   cell ID; counts and verdicts only). Outputs, trimmed:

```
$ ... r_probe.sh boxes
== A. every <word> element of each page the wide reader reads matches the box regex
pages 89; <word> elements 26977; matched by _BOX 26977; pages where elements,
matches or placed words differ: []

$ ... r_probe.sh plants
== B. a <word> whose box the regex does not match is dropped, and completeness passes
<word> elements: 58 matched: 57
parse_wide of the planted page: no error; completeness on its own text: []
cells of row 1, unplanted vs planted (None = empty): [False, False, False, False]
  [False, False, True, False]
== C. a body line that starts like a note turns the rows under it into a footnote
lines of the body: 1 (3 printed rows and one note line); footnotes: 2 ; completeness: []
== C2. a wrong reading `footnotes` turns the last body row into a footnote
{'stub': 1} lines: 2 footnotes: 1 completeness: []
{'stub': 1, 'footnotes': 2} lines: 1 footnotes: 2 completeness: []
== C3. a wrong reading `stub` takes a column into the row labels
{'stub': 1} columns: 2 cells of row 1: 2 completeness: []
{'stub': 2} columns: 1 cells of row 1: 1 completeness: []

$ ... r_probe.sh kit
== F. the readings and pages of test_csr_wide_pages.TABLES against kit.yaml
13 of 13 tables: "same" (pages and reading)
tables the wide reader reads by kit.yaml: 16 ; not in the test's TABLES:
  ['14-1.01', '14-1.02', '14-4.01']
== G. the records: one page keeps `page`, a table over pages names `pages`
21 of 21 "ok" (5 of format 1; 16 of format 2, of which 7 of one page name `page`
  and 9 over pages name `pages`)
== K. the exceptions files of the kit: every listed file read, entries per section
gold/exceptions.yaml {'results': 25, 'cells': 45, 'texts': 1, 'rows': 0}
gold/exceptions/csr-real-4a.yaml {'results': 0, 'cells': 18, 'texts': 0, 'rows': 0}
gold/exceptions/csr-real-4b.yaml {'results': 0, 'cells': 1045, 'texts': 6, 'rows': 3}
gold/exceptions/csr-real-4c.yaml {'results': 0, 'cells': 531, 'texts': 0, 'rows': 0}
gold/exceptions/csr-real-4d.yaml {'results': 0, 'cells': 273, 'texts': 0, 'rows': 0}
exceptions files on disk not listed: []
merged without a refusal: {'results': 1, 'formats': 1, 'cells': 17, 'texts': 3, 'rows': 3}
== J. a rows entry for one output in two files
rows in two files: refused: gold/exceptions/csr-x.yaml: Out1: its rows is also in
  gold/exceptions.yaml

$ ... r_probe.sh merge      (a git repository in a temporary folder; two branches
                             append one line each, then a real merge commit)
both appends kept: merge commit has 2 parents; versions listed 4; problems: []
both appends kept, side's first: ... versions listed 4; problems: []
the merge keeps main's version only: ... problems: ['log.jsonl: a line of commit
  a0f74c2f50 is changed or removed ({"side":']
the merge keeps side's version only: ... problems: [... is changed or removed ({"main":']
an evil merge edits the first line: ... problems: [... is changed or removed ({"n": 1}']
a later commit drops side's line: ... versions listed 5; problems: [... ({"side":']

$ ... r_probe.sh checks     (references.checks on the checkout, WSL git)
references: 21 records for 21 outputs with a reference; 21 of them signed off at
their present grid (grid sign-offs by role: reviewer 21; by a person's role: 0);
0 cells signed off by a person's role;   (the probe cuts a line at 200 characters)
checks: True
```

3. Git and the gate log (Git Bash, in the checkout):

```
$ git rev-list --full-history --reverse 26c236a5 -- kits/cdiscpilot01/gold/signoffs.jsonl | wc -l
37
$ git rev-list --full-history --reverse 26c236a5 -- kits/cdiscpilot01/gold/references.log.jsonl | wc -l
47
$ git log --oneline --graph 26c236a5 -- kits/cdiscpilot01/gold/signoffs.jsonl
  (two merges, ccdf64d0 and 7610cc57, each joining two branches that appended)
$ grep -n "no reference\|P2 reproduction" build/gates/real-4/clone/gate.log
318:ADCM: no reference (a dataset of our own, ADR-044 decision 5)
319:ADVSEOT: no reference (a dataset of our own, ADR-044 decision 5)
333:P2 reproduction: 10 of 10 datasets equal their reference (numeric tolerance 1e-10)
$ grep -c "references:" build/gates/real-4/clone/gate.log
0
$ head -c 120 build/kits/cdiscpilot01/gold/build.json
{"datasets":["ADSL","ADAE","ADLBC","ADLBH","ADLBHY","ADQSADAS","ADQSCIBC","ADQSNPIX",
"ADTTE","ADVS","ADCM","ADVSEOT"], ...
```

### The five questions

1. Drop or invent without completeness seeing it. Completeness counts words
   (a multiset, with a word joined at its hyphen counted as its pieces on both
   sides). Every word of `printed_text` lands in exactly one field of a page's grid,
   and `join` keeps every page's header and lines and holds the rest equal across
   pages, so a dropped or doubled word of the text is seen (planted per page by D16:
   a column, a body line, a footnote, the population and source lines, a title read
   twice; a dropped spanner by test_csr_wide.py:199). Two gaps: (a) the baseline of
   format 2 is `printed_text`'s own output, and a `<word>` element the box regex does
   not match never reaches it (R1, probe B; no test); (b) a word moved to another
   field is not a completeness matter at all: a row into a footnote, a column into
   the row labels by a wrong reading (R5, probes C to C3). (b) is held downstream by
   the comparison's count of lines (csr.py:1214-1217) and by the image sign-offs.
2. Yes. The re-pin (references.py:187), the check (build.py:640, `csr_comparison`)
   and D16/D17 (test_defects.py:2275-2292, which asserts its own reading equals
   `references.read`) all read through `references.read` -> `read_reference`: format 1
   by `read_table` for one `page` without a reading, otherwise the wide reader page by
   page and `join`. kit.py refuses `pages: [n, n]`, `reading: {}` over pages, both
   `page` and `pages`. Probe G: every record has the form its reference asks. The
   refcheck gates read only gates.TEXTS by `read_table`; those five are format 1.
3. Yes, with one test missing. `kitexceptions._merged` keys every entry by (its
   key, its thing) across the listed files and refuses a second file (planted for
   results, formats, cells, texts; `rows` works, probe J, but is not planted: R3).
   Every listed file is read: build.py:493 and 864-868, reproduce.py:1149 for the
   `adam` section; probe K reads all five files of the pilot. An unlisted file is
   refused by `kit.tracked_data_problems` (planted, test_kit.py:451) and is never
   copied by `assemble`, so never read.
4. In the code, yes, across a real merge too (probe D: a merge that drops either
   side's line, an evil merge, and a later drop are each refused; a merge that keeps
   both holds), and on the checkout (probe E, 37 and 47 versions). But the package's
   gate does not run this check at all (R2), and no committed test makes a real git
   merge (R6).
5. Yes. The runner refuses an own dataset with a first-project name
   (runner.py:141-145, planted by test_own_project.py ADAE case), gives the own
   project the first project's immutable arrow tables, and the pilot's P2 shows the
   10 datasets equal their references with ADCM and ADVSEOT listed as "no
   reference". One narrow case in R9.

### Findings

R1 - should fix - src/specfirst/machine/csrparse.py:311-312 and 378-380.
`printed_text` reads the words with `_BOX.findall`; a `<word>` element whose box
the regex does not match (a negative coordinate, an exponent, another attribute
order) is dropped silently. Completeness for format 2 counts the words of
`printed_text`'s own output, so it cannot see the drop: probe B moves one cell's
xMin to a negative number, 58 elements, 57 matched, `parse_wide` raises nothing,
completeness is [], and the cell is empty in the grid. ADR-044 amendment (2) item 2
says "The words are poppler's own, and completeness counts them as before"; that
holds only for matched elements. On the CSR it does not bite today (probe A: 89
pages, 26977 elements, all matched and all placed). Fix: refuse a page whose count
of `<word ` elements differs from the matches, with a planted test.

R2 - must fix - src/specfirst/gates.py:1921-1942 (GATES["real-4"]) and 697-733
(`_descriptive`). No check of the gate real-4 calls `references.checks`: the
sign-off of each of the 16 records at its present grid, the append-only history of
gold/signoffs.jsonl and gold/references.log.jsonl, the log's last line equal to the
record, and the files never moved (ADR-032 decisions 6 and 7) are held by
`specfirst check` (build.py:1227) and by the gate issue-39 (gates.py:1062), not by
the package's gate. `_descriptive` reaches `references.problems` only (record
against the parse, build.py:650). The clean-clone gate log has no such line
(`grep -c "references:"` gives 0). The gate's own comment (gates.py:1922-1926) says
that at integration it gains "the records of the 16" and "its planted defects";
D16 and D17 live in tests/defects, marked `evidence` (test_defects.py:124), which
the gate's `pytest -m "not evidence"` deselects. So the gate real-4 passes a kit
whose grid of one of the 16 has no sign-off, or whose sign-offs lost a line. (The
check belongs to gates.py; the lead reviewer may hold it under the gate's area.)

R3 - should fix - tests/unit/test_exceptions_parts.py:113-129. The refusal of an
entry for the same thing in two files is planted for `results`, `formats`, `cells`
and `texts`, not for `rows` (kitexceptions.py:65-68, added with S2). It works
(probe J), but rule R5 asks for its planted case; the module docstring and the
report's piece 2 name four sections only.

R4 - should fix (a condition of the merge) - CLAUDE.md:49. ADR-044, Consequences:
when decisions 5 and 6 are carried out, the kit-folder sentence "must name
`gold/adam/` and `gold/exceptions/`". At REVIEW_HEAD it still lists
(gold/exceptions.yaml, gold/layout/<output>.yaml, gold/events/, gold/decisions/)
and says a differing cell needs its entry in gold/exceptions.yaml. The report
(lines 815-821) records the owner's approval of the new text and that the base
session applies it at the merge; it must not be forgotten there.

R5 - note - csrparse.py:515-776, `completeness` 258-281. Completeness cannot see
a word moved to another field, by design: a body line starting with `NOTE:` turns
every row under it into the footnote (probe C, 3 rows read as 1); a reading
`footnotes` one too large, or `stub` one too large, moves a row into the footnotes
or a column into the row labels (C2, C3), each with completeness []. The comparison
holds the count of lines (csr.py:1214-1217), and the readings are part of the grid
hash and its image sign-off. No change asked; the answer to question 1 rests on
those two, not on completeness.

R6 - note - tests/unit/test_references.py:310-314. The "merge" of the sign-off test
is a prepended line in a linear history; no test makes a real merge commit, where
`rev-list --full-history` and a merge that keeps one side are what matter. Probe D
shows the check right on six such cases; a unit test of them would hold it.
(The code predates real-4: issue #39.)

R7 - note - tests/unit/test_csr_wide_pages.py:1-2 and 28-42. The docstring says
"the thirteen tables of real-4 that refcheck's parse does not read"; since the
amendment of 2026-12-14 all 16 are read by the wide reader, and 14-1.01, 14-1.02,
14-4.01 are read from the CSR only in test_real4_real-4a.py. The TABLES are not held
to kit.yaml's pages and readings (they agree today, probe F).

R8 - note - docs/reports/real-4.md:802-804. "The build, the reproduction kits and
the tests read the kit's exceptions through it" (kitexceptions): reproduce.py:1149-
1150 reads each listed file itself for the `adam` section (its `explain` still
refuses two entries that select one key, whatever the file), and gates.py:747
(`_e22_hint`) reads gold/exceptions.yaml only (it fails closed if a 14-3.11 entry
moves to another file).

R9 - note - src/specfirst/machine/runner.py:141 and build.py:134. The refusal of a
first-project name compares names exactly, while every dataset is written as
`plan.name.lower()`. An own dataset whose name differed only in case would write
over the first project's file; P2 would then compare the reference with it and
fail, so nothing passes, but the refusal could name it first.

R10 - note - references.py:416. ADR-044's amendment after refcheck, item 1, asks a
sign-off's `compared` to name every page held against the grid; the code checks
only that it is a text. The 16 lines of real-4 name their pages (read: e.g. "pages
63 to 78", "pages 99 to 131").

### What holds

- Format 1 is unchanged byte for byte: the five efficacy grids keep their record
  hashes under the new parser (test_csr_efficacy_grids.py, STRICT, 1 passed); the
  hyphen rule of `completeness` changes no grid.
- `read_reference` picks the reader as ADR-044 amendment (2) item 1 says; kit.py
  enforces the shapes (one of `page`/`pages`, last after first, closed readings,
  no `reading: {}` over pages); a record names `pages` only over pages (probe G).
- The tolerances of `printed_text` are the ADR's numbers with planted cases just
  inside and outside (2.1%/1.9%, 1.24/1.26/1.74/1.76, 0.9/1.1 points).
- `join` refuses a table over pages unless every header numbers its page, from 1,
  in order, the last total equal to the pages read; a single page that names a
  number must be 1 of 1; repeated parts must be equal on every page.
- `references.read` is the one reader of the re-pin, the check and D16/D17.
- kitexceptions: one entry per thing across files for all five sections (probe J
  for rows); all five files of the pilot load and merge (probe K); no unlisted file
  under gold/exceptions/.
- Append-only: holds on the checkout (21 of 21 signed at present grids, both files
  through two real merges of the parts) and on planted real merges (probe D).
- own_project: shape checks (gold/adam/, .yaml, each once, not beside
  build.compile, not a layout, event, exceptions or decision file), listed specs
  must run, first-project names refused, P2 lists own datasets as "no reference"
  and the 10 others equal their references in the clean-clone gate.
- The unit tests of the area pass: 149 in all, under SPECFIRST_STRICT=1.

### Verdict

pass with conditions:
1. R2: the gate real-4 holds `references.checks` for the kit (sign-offs at present
   grids, append-only files, log, never moved), or the lead reviewer records why
   the gate issue-39 or `specfirst check` stands in for it at the package gate.
2. R4: the approved kit-folder sentence of CLAUDE.md is applied at the merge.
3. R1 and R3: a guard and a planted test each, or a dated line in the report that
   defers them.

## First pass: C, the comparison and the proofs

The area file follows verbatim; only its top heading is demoted one level (## to ###). Five of its lines (69 to 72 and 204 of the file) are withheld: they quote words of footnote 4 of CSR 14-5.01, as tests/unit/test_csr_texts_flag.py holds them (I2).

### Area C: the comparison and the proofs

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: 26c236a532d775f823bb494a35338e1900a645db (track/real4 at 26c236a5).
Merge base: 5da260d.

### What I read

- The rules file; CLAUDE.md.
- docs/decisions/ADR-032.md in full: decisions 1 to 8, the amendments up to the seventh
  review pass, and the amendments of real-4 (2026-12-13 as_printed; 2026-12-14
  display.pvalue in an other_build proof, rows in another order, footnotes worded as the
  documents word them, a relation word one footnote lacks, a footnote that states the CSR's
  flag; 2026-12-15 a footnote whose flag marks nothing on its page; 2026-12-16
  half_in_floating_error). docs/decisions/ADR-003.md item 11 (K4, third part), lines 990
  to 1014, which the comparison's stacked lines carry out.
- docs/reports/real-4.md: "Piece 1, first steps" (lines 961 to 1036), S3 (2220 to 2328),
  S2 (2330 to 2430), S4 (2432 to 2531), S5 and S6 (2634 to 2788), S7 (3241 to 3377),
  S-lab2 (4261 to 4434).
- Code: `git diff 5da260d 26c236a5 -- src/specfirst/machine/csr.py
  src/specfirst/machine/accepted.py` (837 and 23 lines added), then csr.py in full (1733
  lines); build.py 600 to 930 (`csr_comparison`, `document_pages`, `csr_against`,
  `in_other_order`); layout.py 740 to 783 (`pvalue_keys`) and 997 to 1015 (`resorted`);
  methods.py 520 to 640 (`pattern_text`, `bound_of`, `pvalue_text`); grid.py 405 to 520
  (the rank of a terms row) and 900 to 990 (`other_rule_text`, `half_problem`); accepted.py
  600 to 700 (`facts`); standard/accepted@1/accepted.yaml lines 375 to 383 (the two lists).
- Tests, in full: tests/unit/test_csr_as_printed.py, test_csr_half_proof.py,
  test_csr_proof_kinds.py, test_csr_pvalue_proof.py, test_csr_rows_order.py,
  test_csr_texts_flag.py, test_csr_texts_flag_unmarked.py, test_csr_texts_quoted.py; and
  tests/unit/test_layout_kinds.py 1150 to 1262 (the planted pages of stub levels).
- The pilot's exceptions: the forms of the `pvalue` keys and the `rows` sections of
  kits/cdiscpilot01/gold/exceptions/csr-real-4*.yaml, and the sort keys of the three
  layouts those rows entries name (no `csr:` line read into this file).

### What I ran

Every script is in the scratch folder of the review (c_*.py, c_*.sh); each .sh does
`cd /mnt/d/trial_work/specfirst-real4 && . scripts/env.sh >/dev/null && python ...` and
runs as `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -u root -- bash <scratch>/c_X.sh`.
Every output below is filtered with grep -v on the prefix of a cell ID, as the rules ask
(so the probes print no cell ID; a line with one is dropped). All texts and values of the probes
are invented (rule 4); the pilot runs print counts only.

1. The tests of the area and the two comparison tests from before the track
   (`c_tests.sh`):

   ```
   26c236a532d775f823bb494a35338e1900a645db
   0                                   (git status --short | wc -l: the tree is clean)
   $ python -m pytest -p no:cacheprovider -q tests/unit/test_csr_as_printed.py
       tests/unit/test_csr_half_proof.py tests/unit/test_csr_proof_kinds.py
       tests/unit/test_csr_pvalue_proof.py tests/unit/test_csr_rows_order.py
       tests/unit/test_csr_texts_flag.py tests/unit/test_csr_texts_flag_unmarked.py
       tests/unit/test_csr_texts_quoted.py tests/unit/test_csr_texts.py
       tests/unit/test_csr_method.py
   217 passed in 21.06s
   ```

2. The narrowest inputs a proof should refuse (`c_probe.sh`, csr.judge and
   csr.judge_texts called as the tests call them):

   ```
   == other_build with pvalue: texts that carry the CSR's own text
   P1 above carries another number: classified=['rule_choice'] problems=0
   P2 below carries any text: classified=['rule_choice'] problems=0
   P3 a mean by above: classified=['rule_choice'] problems=0
   P4 flag text carries a number: classified=['rule_choice'] problems=0
   == display_flag (S6): a negation in the flag's sentence
   [line withheld by the lead reviewer: it quotes words of a footnote of the CSR (rule 4, I2)]
   [line withheld by the lead reviewer: it quotes words of a footnote of the CSR (rule 4, I2)]
   [line withheld by the lead reviewer: it quotes words of a footnote of the CSR (rule 4, I2)]
   [line withheld by the lead reviewer: it quotes words of a footnote of the CSR (rule 4, I2)]
   == quoted (S5): a sign word one footnote lacks
   S5 theirs '[5] Events are counted within each group.' : marks ('within',) facts=('mark',) classified={'footnote 5': 'rule_choice'} problems=[]
   S5 theirs '[5] A negative change is an improvement.'  : marks ('negative', 'improvement') facts=('mark',) classified={'footnote 5': 'rule_choice'} problems=[]
   S5 theirs '[5] A positive change is an improvement.'  : marks ('positive', 'improvement') facts=('mark',) classified={'footnote 5': 'rule_choice'} problems=[]
   S5 theirs '[5] Events are counted minus each group.'  : marks ('minus',) facts=('mark',) classified={'footnote 5': 'rule_choice'} problems=[]
   S5 theirs '[5] Events are counted less in each group.': marks ('minus',) facts=('mark',) classified={'footnote 5': 'rule_choice'} problems=[]
   S5 theirs '[5] A decrease is an improvement.'         : marks ('decrease', 'improvement') facts=('mark',) classified={'footnote 5': 'rule_choice'} problems=[]
   ```

   P1: a p-value 0.95 (ours "0.950") against a CSR "0.123", proof `{kind: other_build,
   pvalue: {p: {above: "0.123"}}}`. P2: the same value against a CSR "0.5", proof
   `{patterns: {p: "X"}, pvalue: {p: {below: "0.5"}}}`. P3: a mean 12.34 (ours "12.3",
   pattern "XX.X") against a CSR "11.9", proof `{pvalue: {m: {above: "11.9"}}}`. P4: ours
   "0.123" against a CSR "0.123 (0.45)", proof `{pvalue: {p: {flag: {below: 1, text:
   " (0.45)"}}}}`. In the S5 rows our footnote is the shorter text, which stands on the
   invented page; the S6 rows hold the cell entry of test_csr_texts_flag.py.

3. S6 with a flag that fires in no cell (`c_inert.sh`): two p-value cells of one output,
   c3 differs by trailing zeros only and its entry also gives a flag below 0.15, which does
   not fire there (0.5); c4 is 0.01, below the flag's number, printed without the flag (it
   equals ours, no entry):

   ```
   cells classified: 1 cell problems: 0
   a CSR cell carries the flag's text: False
   texts classified: {'footnote 4': 'rule_choice'} problems: 0
   ```

4. compare before the track (csr.py of 5da260d, `git show 5da260d:src/specfirst/machine/
   csr.py` into the scratch folder) and at REVIEW_HEAD, on invented format-1 pages (no
   spanners, so no stub columns) (`c_compare.sh`):

   ```
   C1 a row above its section's heading: track: problems=0 differing=0 stacked=1 continued=1; before the track: problems=2
   C2 stub levels in another vertical order: track: problems=0 differing=0 stacked=1 continued=1; before the track: problems=2
   C0 the same structure: track: problems=0 differing=0 stacked=0 continued=0; before the track: problems=0
   ```

   C1: the grid's rows r1 and r2 under the section heading A; the CSR prints r1 (with its
   cells), then A on a line without cells, then r2. C2: the grid's heading "Systolic" over
   its row "Standing"; the CSR prints "Standing" with the cells and "Systolic" on the line
   after it.

5. The same `_woven` with every text begun on the CSR's line of cells, on every built grid
   of the pilot and on C1 (`c_strict.sh`):

   ```
   14-6.04: stacked=300, the same under the strict reading
   14-7.01: stacked=39, the same under the strict reading
   14-7.02: stacked=39, the same under the strict reading
   14-7.03: stacked=8, the same under the strict reading
   done
   C1 under the loose reading: problems=0
   C1 under the strict reading: problems=2
   ```

6. The built pilot's grids (build/kits/cdiscpilot01/gold/grid) against their parsed CSR
   grids (build/csr/cdiscpilot01), by compare before the track and at REVIEW_HEAD, without
   the rows entries and the population (`c_same.sh`; trimmed to the format-1 pages, which
   are the five pre-track efficacy tables):

   ```
   14-3.01 (format 1): track problems=0 differing=3 joined=0 stacked=0 rules=0; before the track problems=0 differing=3; same=True
   14-3.03 (format 1): track problems=0 differing=3 joined=0 stacked=0 rules=0; before the track problems=0 differing=3; same=True
   14-3.05 (format 1): track problems=0 differing=3 joined=0 stacked=0 rules=0; before the track problems=0 differing=3; same=True
   14-3.11 (format 1): track problems=0 differing=12 joined=0 stacked=0 rules=0; before the track problems=0 differing=12; same=True
   14-3.13 (format 1): track problems=0 differing=24 joined=0 stacked=0 rules=0; before the track problems=0 differing=24; same=True
   ```

   (`same` holds the problems, the differing cells and the verdict of every text equal.)

7. An other_order entry whose keys are the layout's own sort (`c_order.sh`): the toy event
   of test_csr_rows_order.py with its layout sorted `descending` by `n`, the CSR's lines
   SKIN, RASH, CARD, MI, AF (the two runs of equal rank in another order than A to Z), the
   entry `{sort: descending, by: n}`:

   ```
   the build's order: ['CARD', 'AF', 'MI', 'SKIN', 'RASH']
   no rows entry: problems 5
   rows entry with the layout's own keys: problems 0 reordered 5 ties 2
   ```

8. The pilot's own uses (Git Bash, numbers masked, CSR lines left out):

   ```
   $ grep -rhn -o -E "(below|above|text|trailing_zeros|rounding_steps): *[^,}]*"
       kits/cdiscpilot01/gold/exceptions/ | sed -E 's/^[0-9]+://; s/[0-9]*\.?[0-9]+/<num>/g'
       | sort | uniq -c
       225 above: '><num>'
         2 below: "<<num>"
         1 below: "<<num>%"
       225 below: <num>
       225 rounding_steps: twice
       225 text: '*'
       225 trailing_zeros: dropped
   ```

   (`below: <num>` is the number of a flag.) The three rows entries of the pilot
   (Out14-5-01, Out14-5-02, Out14-7-04) give `descending_in_column`; their layouts sort
   `alphabetical`, `alphabetical` and `descending`.

### Findings

**C1, must fix. An other_build proof with `pvalue` accepts any text of the CSR, another
number included.** src/specfirst/machine/csr.py 905-921 (`_pvalue_parts`) and 886-888,
with src/specfirst/machine/layout.py 757-783 (`pvalue_keys`) and
src/specfirst/machine/methods.py 615-628 (`pvalue_text`). `below` is any text, shown when
the value is under one unit of the pattern's last decimal; `above` is any text that names
one number, shown when the value is over that number; a `flag` text is any text, appended
when the value is under the flag's number (which the proof also picks). Nothing ties these
texts to the value or the pattern, and the part need not be a p-value. So the proof can
carry the CSR's own text, which review of real-5b's G1 (other patterns: the text around the
mask is the cell's own) and H1 (another template adds no text) rule out for the other keys
of the same proof. Run 2: a p-value 0.950 against a CSR "0.123" (P1, `above: "0.123"`),
the same against "0.5" (P2, a mask of no decimals makes any p-value fall under `below`), a
mean 12.3 against 11.9 (P3), and a second number added by a flag (P4) are each classified
`rule_choice` with no problem. Through `_display_only` (csr.py 1399-1406) such a cell also
counts as "differs by display only" for a `cells_reproduced` footnote. No test plants a
`below`, `above` or flag text that carries another number (test_csr_pvalue_proof.py plants
only the shapes and types of the keys); ADR-032's amendment of 2026-12-14 (display.pvalue)
lists the same shape checks under "What fails". The pilot's own entries use the narrow forms
of run 8 (a bound after "<" or ">", a flag "*"), so no verdict of the pilot is wrong today.
To fix: hold each text to what display.pvalue means by it, e.g. `below` a "<" before the
smallest number the part's pattern shows and no other number, `above` a ">" before its
bound and no other number, a flag's text without a digit, and the keys on a part of a
p-value only; then plant P1 to P4 (R5), and amend the ADR's "What fails".

**C2, must fix. display_flag (S6) takes a flag's sentence that negates the relation.**
csr.py 1601-1633 (`_display_flag`). The last sentence is held to no fact but one number
and to the marks [a relation of below, the number] besides the flag's text, but its
negations (`accepted.facts(...)["negation"]`, read at 1601 and never looked at) are not
[line withheld by the lead reviewer: it quotes words of a footnote of the CSR (rule 4, I2)]
p-values below 0.15" and "... appended to no p-value below 0.15" (one negation each) are
classified `rule_choice`, though each states the flag otherwise or not at all. The
amendment's own planted case refuses "greater" ("the flag above its number",
test_csr_texts_flag.py line 85); "not less" is that claim and passes. S7 reads the sentence
through the same code (point 4), so it takes it too. No test plants a negation. To fix:
refuse a last sentence with a negation (`found["negation"] != 0`), plant it for S6 and S7.

**C3, must fix. quoted (S5) takes a sign word one footnote lacks, against the ADR and the
code's own docstring.** csr.py 1409-1424 (`_relation_words_apart`, the test at 1424) and
standard/accepted@1/accepted.yaml 375-379. ADR-032's amendment "a relation word one
footnote lacks" says a relation word in another's place fails, "and so does a word of a
number ('once') or a sign"; the docstring (1412-1413) says "a word of a number or a sign is
no relation word". But the catalogue's `relation_words` hold the sign words "minus", "plus",
"negative" and "positive", and `marks_of` reads "less" with no "than" after it as "minus";
the code takes any word of the list. Run 2: "A negative change ...", "A positive change
...", "... minus ..." and "... less ..." against footnotes without the word are each
classified `rule_choice` (marks ('negative', ...), ('minus',)). No test plants a sign word
(test_csr_texts_quoted.py 252-266 plants another relation word, a number and "once"). To
fix: leave the sign words (and "less" read as "minus") out of the words S5 accepts and plant
one; or, if the base session meant a sign character only, correct the ADR's sentence and
the docstring. Beside it, for the owner's eye: the rule takes every word of the list
missing on one side, "increase", "decrease", "improvement" and "worsening" too (run 2, the
last row), each of which states a direction; the ruling's example was "within".

**C4, must fix. compare takes a section heading that the CSR prints below its row, which
it refused before the track, on any page.** csr.py 946-995 (`_woven`: at 986 a text's part
on a line may be empty, on the first line too), used by `_stacked` (998-1035) from
`_paired` (1072). ADR-003, item 11 (K4, third part): the levels of the stub stand "each on
the line of the first row under it, and a label too long for its stub column goes on to the
next line". `_woven` lets a text begin on a line after the line of cells, so the grid's
heading A over its rows r1 and r2 holds against a CSR that prints r1, then A, then r2 (run
4, C1: no problem now, 2 before the track), and a heading against a CSR that prints it under
its row's label (C2). `_stacked` is tried on every page, not only on pages of the wide
reader, so a format-1 page is judged otherwise than before; the five pre-track efficacy
grids are judged as before (run 6) only because they have no such line. The planted pages
of test_layout_kinds.py 1222-1238 swap levels on one line and insert a line after a whole
row, never a level that begins on a continuation line. Run 5: with every text begun on the
line of cells, every comparison of the pilot is unchanged and C1 is refused, so the narrower
reading costs nothing. To fix: a text of `_woven` has its first part on the line of cells
(or `_stacked` only on pages of the wide reader, and both); plant C1 and C2.

**C5, must fix. An other_order entry with the layout's own sort holds whenever the CSR
breaks a tie otherwise than A to Z.** src/specfirst/machine/build.py 756-833
(`in_other_order`; the refusal at 831-832) and layout.py 997-1015 (`resorted`). ADR-032's
amendment "rows in another order": the proof "fails when ... the other order is the grid's
own (it changes nothing)". The code tests whether rows moved after the runs of equal rank
took the CSR's order, which reads the CSR; keys equal to the layout's own are never
refused. Run 7: a layout sorted `descending` by `n`, a rows entry `{sort: descending, by:
n}` and a CSR whose ties stand otherwise: no problem, "rows in another order: 5 ... ties
2". The entry then classes a difference of the tie-break as the other alternative of a
decision while it names none. The tests plant the build's own order only where no tie
moves (test_csr_rows_order.py 153-157). The pilot's three rows entries give another sort
than their layouts (run 8). To fix: refuse an entry whose keys are those of every terms
block of the layout (or whose other plan, before the CSR's order of the ties, is the
build's), and plant run 7.

**C6, should fix. display_flag (S6) takes a flag that fires in no cell of the output, and
so skips the conditions of S7.** csr.py 1608-1613. S6 needs a classified cell entry of the
same decision whose other_build gives a flag; that the flag changes the entry's text is not
asked, and `_other_build` does not see a key that changes nothing. Run 3: the entry's cell
differs by trailing zeros only, its flag does not fire (0.5), no CSR cell carries the flag,
and another p-value of the page (0.01) is below the flag's number and printed without it:
the footnote is classified. S7 would refuse it (point 3: a p-value below the number;
ADR-032 of 2026-12-15: "S7 applies only where no flag was printed and none was due"), but
S7 is asked only when no cell entry of the output gives a flag. To fix: S6 counts only an
entry whose flag fires in its own cell (the CSR's text ends with the flag's text, the value
under its number), else the footnote goes to S7; plant run 3.

**C7, note.** build.py 756-771: `in_other_order` reads neither the entry's class nor its
proof's kind (`resorted` reads `sort`, `by`, `column` only). load_row_exceptions refuses
another class or kind, and every kit entry reaches the check through it, so nothing is
affected; it is the gap S-lab2 closed for csr.judge ("csr.judge, called directly,
classified a differing cell whose proof names no kind"), left open for the rows.

**C8, note.** csr.py 1448-1449 and 1601: `_quoted` and `_display_flag` read the facts of a
footnote without the arm map, while compare's verdict reads them with it (1132-1133). The
check gives no map today (BACKLOG `i43.arm-map`); once it does, a footnote that names an arm
by the map holds no fact for these proofs.

**C9, note.** csr.py 1164 compares a spanner's label as a text "spanner N", while
load_text_exceptions admits only "population" and title, column or footnote parts
(1368-1369): a spanner that differs can never be classified. It fails closed; the
docstring of compare and ADR-003 K8 do not say so.

**C10, note.** csr.py 492: `_as_printed` reads marks with the default catalogue
(`accepted.load()`), not the kit's `standard.accepted`, which the texts use. The same today
(one version); a second version would split them.

### What holds

- The classes: other_pattern, other_build, half_in_floating_error and other_order prove a
  `rule_choice`, as_printed and cells_reproduced a `reference_error`, quoted and
  display_flag a `rule_choice`, printed_counts and `method_not_in_registry` go together
  both ways; each as the ADR names it, held by the judge (csr.py 439, 472, 488, 814, 1434,
  1587, 1695; half via grid.half_problem) and, for as_printed, half and other_order, also by
  the loader (372-379, 1325). Each is planted in the area's tests.
- An unknown proof kind: csr.judge refuses it (470-471, test_csr_proof_kinds.py), and so
  does csr.judge_texts (1728-1729, test_csr_texts_flag.py 126-131); the loaders refuse it
  first.
- as_printed: only a cell of the header row (`found.header`), only blanks and the
  punctuation `accepted` calls neutral may differ, and marks_of must read the same sequence;
  digits, a point inside a number, a mark added, dropped or changed, a letter's case, the
  same numbers in another order and a body cell are refused and planted. I found no text
  that passes both tests and changes a value (a thousands comma reads as the same value).
- half_in_floating_error: every changed part must pass real-3's half_problem at 12
  significant digits, the rebuilt cell must be the CSR's and differ from ours; no other key,
  no part by display.pvalue, `relative` or `below`; the 12-digit part without a half and
  equal texts are refused and planted.
- other_build without `pvalue` and printed_counts are unchanged by the track
  (`_pvalue_parts({})` adds nothing), and the 217 tests of run 1 pass, the comparison tests
  from before the track included.
- compare on a grid built before real-4: the five efficacy grids give the same problems,
  differing cells and text verdicts as the csr.py of 5da260d (run 6).
- quoted: a custom decision, a footnote, no fact on either side (qualifiers count, as
  analysis_set), our footnote on the named page of a PDF of the kit read from the build;
  a marker, a mark, a negation or a fact that differs is refused.
- S7 (`_Unmarked`): points 1, 2, 3, 3' and 5 are each refused when broken and planted; a
  decision given as a list in a cell entry never matches, so it fails closed.
- The report's counts of tests in the sections read (17, 22, 22, 18 and 25, 22, 21, 17)
  match the files.

### Verdict

fail. Five must-fix findings (C1 to C5): four proofs and the comparison accept a difference
they should refuse, and no test plants it (R5). No verdict of the pilot is wrong today: its
`pvalue` keys use narrow forms (run 8), the narrower stacked reading leaves every pilot
comparison as it is (run 5), and its rows entries give other sorts than their layouts (run
8). Conditions for a pass: C1 to C5 fixed with their planted cases; C6 fixed or recorded
with the owner's answer.

## First pass: L, layout and grid

The area file follows verbatim; only its top heading is demoted one level (## to ###).

### Area L: layout and grid

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: 26c236a532d775f823bb494a35338e1900a645db (track/real4 at 26c236a5).
Scope: layout spec v0 and the grid builder as real-4 changed them
(src/specfirst/machine/layout.py, src/specfirst/machine/grid.py), their four
test files, ADR-003's amendment of real-4 (points 1 to 14, the kinds K1 to
K10) read against layout v0 as ADR-003 and its earlier amendments define it,
and the "Piece 3" sections of docs/reports/real-4.md on K5/K4, K6/K8,
K6's second half/K5/K1/K4, K3, K2/K7/K9 and K10.

### What I read

- `git diff 5da260d 26c236a5 -- src/specfirst/machine/layout.py` (1387 lines
  of diff) and `-- src/specfirst/machine/grid.py` (590 lines), then in full
  at REVIEW_HEAD: grid.py lines 1-1159; layout.py lines 600-1560 and
  1564-2210 (parse, problems, the K-checks, block_analyses,
  in_group_columns, _total_problems, _extra_problems, _repeated_problems).
  No change to either file on origin/main after 5da260d
  (`git log 5da260d..origin/main -- <both files>`: empty).
- methods.py lines 540-640 (pattern_text, bound_of, pvalue_text,
  truncate_text), since display.pvalue now carries std-2c's `below`.
- The four test files in full: tests/unit/test_layout_kinds.py (1405
  lines), test_layout_lab.py (618), test_layout_real4.py (144),
  test_layout_within_extra.py (390).
- ADR-003 lines 843-1094 (the amendment of real-4); the report sections
  at lines 1457-1675, 1816-2034, 2035-2219, 2790-2954, 4094-4260.
- The built pilot: build/kits/cdiscpilot01/kit.yaml (equal to the
  committed one), gold/layout/*.yaml, gold/grid/*.json, gold/ard/*.jsonl,
  the events the kit names. Hashes only; no cell value read into this file.

### What I ran (scripts in my scratch folder; the checkout untouched:
`git status --short | wc -l` -> 0 after the plants and again at the end,
HEAD still 26c236a5)

1. The four test files of the area:

```
$ python -m pytest -q -p no:cacheprovider tests/unit/test_layout_kinds.py \
    tests/unit/test_layout_lab.py tests/unit/test_layout_real4.py \
    tests/unit/test_layout_within_extra.py
239 passed in 8.48s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_layout_std2c.py \
    tests/unit/test_grid.py tests/unit/test_layout_terms.py
167 passed in 13.79s
```

2. Q3 and R4 on the pilot (L_q3.sh / L_q3.py): the grid code of the merge
base, extracted with `git archive 5da260d src | tar -x -C <scratch>/L_old`,
and the code of REVIEW_HEAD, each rebuilding every grid and mock shell from
the built kit's layouts, events and gold ARD; the sha256 (12 hex) of the
canonical JSON against the file in gold/grid/. The ten layouts of the
outputs built before real-4 are byte-equal at 5da260d and in the build
(`git show 5da260d:kits/cdiscpilot01/gold/layout/<f>.yaml | sha256sum` =
the built file's, for all ten).

```
== old code (5da260d), the 10 pre-real-4 outputs
specfirst from .../review/L_old/src
Out14-1-1      grid c41fec5b0e90 disk c41fec5b0e90 SAME | shell 01033a518df0 disk 01033a518df0 SAME
Out14-3-1-1    grid d9f4fd283013 disk d9f4fd283013 SAME | shell 66cc3f41f701 disk 66cc3f41f701 SAME
Out14-3-2-1    grid 20899fefd937 disk 20899fefd937 SAME | shell efd66903d6a1 disk efd66903d6a1 SAME
Out14-3-3-1a   grid 5e0dc4af97af disk 5e0dc4af97af SAME | shell 2993e727a7f6 disk 2993e727a7f6 SAME
Out14-3-3-1b   grid add46ea61870 disk add46ea61870 SAME | shell 9afe073bc0ad disk 9afe073bc0ad SAME
Out14-3-01     grid 24effdae3fed disk 24effdae3fed SAME | shell 31fa3372cef6 disk 31fa3372cef6 SAME
Out14-3-03     grid 6bcb07b29427 disk 6bcb07b29427 SAME | shell a0d5b1f4895e disk a0d5b1f4895e SAME
Out14-3-05     grid 3c8db2715898 disk 3c8db2715898 SAME | shell 56a654080919 disk 56a654080919 SAME
Out14-3-11     grid ab70b95a8a05 disk ab70b95a8a05 SAME | shell 34411b9488d4 disk 34411b9488d4 SAME
Out14-3-13     grid 9499b533a7db disk 9499b533a7db SAME | shell bd3ab54d2ded disk bd3ab54d2ded SAME
== new code (checkout), the 10 pre-real-4 outputs
specfirst from /mnt/d/trial_work/specfirst-real4/src
(the same ten lines, the same 20 hashes, all SAME)
== new code, all outputs, PYTHONHASHSEED=1
(26 lines: the ten above and Out14-1-01, -1-02, -1-03, -2-01, -4-01,
 -5-01, -5-02, -7-04, -3-10, -7-01, -7-02, -7-03, -6-01, -6-02, -6-03,
 -6-04; grid and shell SAME on every line)
== new code, all outputs, PYTHONHASHSEED=2
(the same 26 lines, the same 52 hashes, all SAME)
```

3. std-2c's `below` alone, the rule the grid applied before real-4 against
methods.pvalue_text that now applies it (L_below.py; 6 patterns, both
rounding rules, `below` absent or two texts, 11 edge values and 4000 seeded
draws):

```
below alone: 144396 cases (patterns 6, rounding rules 2), 0 differ
```

4. Probes of layouts that use a kind wrongly, on the toy events of the
unit tests (L_probe.py, L_probe2.py):

```
P1 statistics with labels, values, order: parse accepts; problems: 0 []
P2 columns.statistics: 5: parse raises TypeError: 'int' object is not iterable
P3 columns.sets: 5: parse raises TypeError: 'int' object is not iterable
P4 a set's twin of another method: parse accepts; problems: 0 []
P4 build: GridError: 6 results of the layout are not in the ARD, for example ard:A_AGE_M/M_CONT_mean/Arm_A
P5 statistics without a header block: parse accepts; problems: 0 []
P6 K2 lead row with K10 extra: parse accepts; problems: 0 []
P6 rows: ['n', 'Sex_F', 'Sex_M'] lead row's extra cell empty: True other rows' extra cell has an ARD row: True
P7 truncate on a groups block: parse refuses: layout: rows[1]: unknown key 'truncate'
P8 occurring named as the extra cell's part: parse accepts; problems: 0 []
== probe 2 on the checkout
refused: layout: rows[1], cell 'extra_item': under columns.statistics a cell names its 'analysis' and 'operation', and may have a 'pattern' and a row grouping 'at'
```

5. Plants (L_plant.py): src/ copied into the scratch folder, one rule
broken in the copy, the four test files run against the copy
(`-o pythonpath=<copy>/src tests`). The control plant proves the copy is
the code under test (it drops group_rows from KINDS).

```
== plant control: 81 failed, 143 passed, 15 errors in 24.00s
== plant statistics-extra-taken: 239 passed in 12.05s
== plant lead-fills-extra: 239 passed in 11.82s
== plant occurring-reads-extra: 239 passed in 11.23s
== plant item-cell-under-statistics: 239 passed in 13.36s
== probe 2 on the plant's copy
problems: []
built: 24 body cells, 0 with a text
```

### Findings

**L1 (should fix)** layout.py:1569-1587 (`problems`, the K3 check). A
column set's twin is held to "in the event" and "split as the analysis
is", not to the analysis's method. ADR-003 point 12 defines the twin as
the same analysis "split the same way on the set's records"; the total
column's twin check (`_total_problems`, layout.py:1727) does hold the
method. Probe P4: a twin of another method with the same groupings passes
`layout.problems` with 0 problems; only the build stops it, with "6 results
of the layout are not in the ARD", which names no cause. No wrong grid can
come out (an operation belongs to one method, so the ARD row cannot
exist), but the check accepts what point 12 refuses and the refusal comes
late and misleading. Fix: compare `methodId` as `_total_problems` does,
with a planted test.

**L2 (should fix)** layout.py:1328-1349 (`parse`, columns.statistics). A
K1 layout keeps `columns.labels`, `columns.values` and `columns.order`,
keys of a column grouping it does not have, and ignores them; `problems`
returns early for K1 (layout.py:1588-1592) before the check that refuses a
misplaced `values` (layout.py:1598). Probe P1: parse accepts, 0 problems.
A key in the wrong place is taken silently (question 2). Fix: refuse them
beside `statistics`, with a planted test.

**L3 (should fix, R5)** layout.py:1347; tests/unit/test_layout_kinds.py:839-840,
test_layout_lab.py:219-220. The refusal "a layout with 'statistics' has no
total, extra or within columns" is planted for `total` and `within` only.
Plant statistics-extra-taken (drop "extra" from the set): 239 passed. With
the plant, an extra column beside columns.statistics is read and silently
left out of the grid (K1's columns are the statistics only). Fix: plant
`columns.extra` beside `statistics`.

**L4 (should fix, R5)** grid.py:602-612 (`group_rows`, `lead`). ADR-003
point 14 and the report (line 4120: "A heading row, a lead row, a total
row and the header leave them empty") state that a lead row of a K2 block
leaves the K10 extra columns empty. The code does (probe P6: the lead row's
extra cell has no text and no ARD row, the other rows' have theirs), but no
test holds it: test_layout_within_extra.py builds no group_rows block with
a lead row, and plant lead-fills-extra (the lead row filled by the block's
`extra`) passes 239. The K10 plants in the report (lines 4164-4182) list
heading-filled and total-unguarded, no lead-row plant. Fix: a test of a
K2 block with `lead` and `extra`.

**L5 (should fix, R5)** layout.py:1467-1469 (`parse`). The refusal of a
cell of an item (K2 form: analysis, template, parts) in a group_rows block
under columns.statistics has no planted test. Plant
item-cell-under-statistics (the refusal removed): 239 passed; and on the
plant's copy probe 2 (a K1 block whose cells cover every statistics column
plus one item cell) gives 0 problems and a grid of 24 body cells, none
with a text: the item path of `group_rows.row` takes over every cell
(grid.py:586-593) and finds no item for any statistics column. On the
checkout the layout is refused, as it must be. This is a kind combined
with one it excludes (K1 with K2) whose guard stands between the layout
and a silently empty grid. Fix: plant it.

**L6 (note, R5)** Four form refusals of the new code have no test that
plants them: layout.py:1050 ("'cells' gives the statistic of each
column"), :1038 ("'labels' must map a group to its text", group_rows),
:1116 ("'zero' gives a 'part' and a 'cell'", group_rows), :1272-1275 (a
label-only header whose label is not text). Found by grepping the four
test files (and tests/unit/) for each message: 0 hits each. The first is
also covered by the coverage checks ("every column ... has its cell",
"every item has its cell"); the others are plain form checks.

**L7 (note)** layout.py:1333 and :1394. `columns.statistics` or
`columns.sets` given as a number makes `parse` raise TypeError, not
LayoutError (probes P2, P3); callers that catch LayoutError get a
traceback. The pattern `enumerate(x or [])` is the one `extra` and
`within` used before real-4.

**L8 (note)** layout.py:1440-1470. ADR-003 point 10 says a K1 layout "has
a header block with a label only"; parse neither requires one nor refuses
its absence (probe P5: accepted, 0 problems). The grid then has no header
row. Harmless if intended; then point 10 should say "may have".

**L9 (note, R5)** grid.py:619-620 (`occurs`). The guard that a K10 extra
cell never counts for `occurring` ("a test is no count") is untested:
plant occurring-reads-extra (guard removed) passes 239. It matters only
when an extra cell's part has the same name as the `occurring` part
(probe P8 shows such a layout is accepted).

**L10 (note)** grid.py:794 and :815-818 (`_our_texts`). The text of a
result is keyed by (ARD row, pattern), not by the part's display.pvalue
keys. The same p-value shown twice in one output with the same pattern
and different keys (one with `flag`, one without) is refused with "stands
in two rows whose data have other decimals", a message about another
cause. Never a silent wrong text (the builder raises); read from the code.

**L11 (note)** docs/decisions/ADR-003.md:925-927 (point 6, K6) still says
"Under columns.within a groups block has no lead row and no extra cells
(such a layout has no extra column)"; point 14 (K10) reverses the second
half. Point 6 read alone states a rule the code no longer holds; a
parenthesis "(point 14 adds extra columns)" would do.

**L12 (note)** ADR-003 point 13 (K2) names `cells`, `lead`, `zero`,
`occurring` for a group_rows block under columns.within but not `skip`,
`only`, `labels`, `section`, `indent`, which the code takes there
(layout.py `_group_rows`) and the pilot uses (Out14-6-01's layout has
`skip` under within; test_layout_lab.py's values_layout too). Reading
point 13 as "the block of points 10 and 11, under within" covers it; the
text could say so.

**L13 (note)** grid.py:168-189. Under columns.sets with a data-driven
column grouping, the groups are the values of the analyses the layout
names (`used`), not of their twins: a value only a twin has results for
gets no column and nothing names it. The pilot's 14-4.01 uses a grouping
with defined groups, so nothing is affected; K3 could refuse a data-driven
column grouping or add the twins to `used`.

### What holds

- Q1, each kind as the amendment says. Read point by point against the
  code: display.pvalue keys on a part (point 1: `above` naming one number,
  `flag`, `trailing_zeros`, `rounding_steps`; none with `relative`;
  `leading_zero` refused), `truncate` on a level of a terms block (point 2:
  labels cut, rows ordered, kept and filled by the whole value), K5 (`lead`
  as first row holding `extra`, `extra_rows` on a grouping that lists its
  groups, the first row's cell not given twice, an analysis's `extra` in an
  analyses block), K6 (`analyses` by item, `total_row` of the item's
  records, union of values on a data-driven row grouping, a missing result
  refused), K1 (statistics columns, label-only header, group_rows, `skip`),
  K4 third part (sections, heading rows, `at` columns first, `only` in the
  grouping's order, indents), K3 (columns set by set, twin by suffix in
  header and statistics rows), K2/K7 (item cells, lead row split by the
  groupings above the last, `zero` per cell, `occurring` with headings only
  above a shown row or a lead row, every row in a mock shell), K10 (extra
  columns after every group's, the total's included; filled per row by
  groups and group_rows blocks; empty in heading, lead, total and header
  rows). Nothing found that a kind does beyond its point, apart from L12.
- Q2, refusals. Every refusal the amendment names is in the code (parse or
  problems), and all but those of L3, L5 and L6 are planted in the four
  files (the parametrized "planted form" and "planted analysis" tests);
  test_layout_real4.py plants each display.pvalue and truncate form. The
  gaps are L1, L2 (no refusal) and L3, L5, L6 (refusal without plant).
- Q3, old grids unchanged. The ten pre-real-4 grids and shells of the
  pilot are byte-equal under the code of 5da260d, under REVIEW_HEAD and on
  disk (run 2). Code paths read: Part's new keys default to "kept"/"once"
  and `Part.pvalue` is false without them; a cell without its own template
  takes its row's template and zero as before (`template_of`); the old
  groups block orders data-driven values A to Z as before (values_of was
  already a_to_z-sorted); terms rows sort by (rank, A to Z) = the old key;
  `PlannedRow.rank` is compare=False and never serialized (no asdict in
  src/); extra columns of old layouts stay empty (`extra_cell(None)`);
  `placed` adds no suffix outside column sets. The one path old layouts
  take anew is std-2c's `below` through pvalue_text, equal to the old rule
  on 144396 cases (run 3; the house templates open-default@3 and @4
  demographics use `below`). test_layout_std2c.py, test_grid.py and
  test_layout_terms.py pass (167).
- Q4, R4. No clock, randomness, environment or hash() in either module
  (grep: none). New sets are used for membership only; outputs come from
  sorted() or from the grouping's order (`ordered_groups`, `product`); the
  data-driven union is sorted by a_to_z, a total order. All 26 grids and
  shells are equal under PYTHONHASHSEED 1 and 2 and equal to the build
  (run 2).
- The report's Piece 3 sections describe what the code does for K5, K6,
  K1, K4 third part, K3, K2/K7/K9 and K10; their test counts are of their
  dates and not re-checked; the K10 claim about the lead row holds in the
  code but rests on no test (L4).

### Verdict

pass with conditions:

1. L3, L4, L5: plant the three unplanted rules (an extra column beside
   columns.statistics; a K2 lead row beside K10 extra columns; an item cell
   under columns.statistics), each failing on its plant (R5).
2. L1: hold a column set's twin to the analysis's method, with a planted
   test (or say in ADR-003 point 12 that the build refuses it).
3. L2: refuse `labels`, `values` and `order` beside `columns.statistics`,
   with a planted test (or say in point 10 that they are ignored).

The notes (L6 to L13) need no change before the merge.

## First pass: M, methods, results and the build

The area file follows verbatim; only its top heading is demoted one level (## to ###).

### Area M: methods, results and the build

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: 26c236a532d775f823bb494a35338e1900a645db (track/real4 at 26c236a5).
Merge base with main: 5da260d.

### What I read

- `git diff 5da260d 26c236a5 --` src/specfirst/machine/results.py, methods.py,
  runner.py, build.py; src/specfirst/compile/checks.py; src/specfirst/reproduce.py;
  standard/methods/ (display.pvalue.yaml, display.truncate.yaml, README.md,
  registry.json, BACKLOG.yaml); env/engines.json; PLAN.md; CLAUDE.md (no change);
  r/ (no change on the track).
- In full at REVIEW_HEAD: results.py lines 680-790 (the two engines),
  build.py `build`, `run_own_project`, `result_checks`, `reproduction`, `trace`;
  runner.py's diff; kitexceptions.py; registry.py `json_problems` and `run`;
  tests/unit/test_results_agreement_floor.py, test_count_records_house.py,
  test_registry.py (diff), tests/reproduce/test_reproduce_pharmaverse.py (diff);
  the R11 parts of test_results.py (lines 432-456), test_ard.py (290-306),
  test_build.py (315-326).
- History of the registry on the track: `git log 5da260d..26c236a5 --
  standard/methods/` (1c50d368, 9687141f, a9710a40, 43c4c53b) and
  `git diff 9687141f 43c4c53b -- standard/methods/ src/specfirst/machine/methods.py
  tests/methods/display_pvalue.json`.
- docs/decisions/ADR-002.md, amendment of 2026-12-16 (S-lab3); ADR-044 decision 7,
  its narrowing note and its amendment of 2026-12-14 (2); docs/state/base.md lines
  236-262 (the owner's standing delegation).
- docs/reports/real-4.md: "Shared piece 4: the registry entries" (543-724), "Piece 3:
  S3 ..." (2220-2328), "Piece 3: S-lab3 ..." (4436-4665); the merge of main 27b8869
  (1676-1816) for the fate of count.records.
- The engines lines and verdicts of build/gates/real-4/*.log and
  build/gates/real-4/clone/gate.log (filtered with `grep -v "cell[:]"`); the layouts
  gold/layout/Out14-5-01.yaml and Out14-5-02.yaml (the patterns of their parts) and
  the proofs of gold/exceptions/csr-real-4b.yaml that set `rounding_steps`.

### What I ran (under WSL unless said; scripts in the scratch folder)

```
$ git rev-parse HEAD; git status --short          (Git Bash)
26c236a532d775f823bb494a35338e1900a645db
                                                  (no output: clean tree)

$ specfirst methods
count.records                      descriptive  4 statements  python+r operations: n; options: -
display.pvalue                     display      7 statements  python   operations: text; options: rounding=half_away_from_zero, rounding_steps=once, trailing_zeros=kept
display.truncate                   display      2 statements  python   operations: text; options: -
summary.continuous                 descriptive 10 statements  python+r operations: n, mean, sd, median, q1, q3, min, max; options: quantile_definition=sas5, sd_denominator=n_minus_1
... (22 lines)
methods: 22 entries
exit 0
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
exit 0
$ sha256 of standard/methods/registry.json
16c93d8506313ee76d078e4ba79775d340f0aa4a3c5d3b753f860bcbbf306038

$ python -m pytest -q -p no:cacheprovider tests/unit/test_results_agreement_floor.py tests/unit/test_count_records_house.py tests/unit/test_registry.py
41 passed in 13.77s
$ SPECFIRST_STRICT=1 python -m pytest -q -p no:cacheprovider tests/methods/test_methods.py
8 passed in 31.91s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_results.py -k "agree or engines"
2 passed, 30 deselected in 7.07s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_own_project.py tests/unit/test_build.py
38 passed in 25.80s
```

Planted defects, in memory only (a pytest plugin, plants/m_plants.py, that
replaces a function of specfirst.machine.results before the tests run; no file of
the checkout changed), against tests/unit/test_results_agreement_floor.py:

```
== plant none
12 passed in 2.28s
== plant every-method          (results.SCALED equal to every method)
FAILED ...::test_p_values_stay_relative_only
FAILED ...::test_another_method_near_zero_stays_relative_only
2 failed, 10 passed in 2.34s
== plant counts-in-scale       (_scales called with no counts)
FAILED ...::test_a_mean_of_zero_agrees_within_the_floor_of_its_cell
FAILED ...::test_a_large_count_does_not_widen_the_floor
FAILED ...::test_a_cell_of_the_statistic_alone_gets_no_wider_than_relative
3 failed, 9 passed in 2.37s
== plant first-engine-only     (_scales over the first engine's rows)
FAILED ...::test_the_scale_is_taken_over_both_engines
1 failed, 11 passed in 2.41s
== plant floor-without-counts  (counts=None read as no counts)
FAILED ...::test_a_mean_of_zero_agrees_within_the_floor_of_its_cell
FAILED ...::test_without_the_counts_no_result_has_a_floor
2 failed, 10 passed in 2.43s
== plant counts-by-name        (counts_of by the name n)
FAILED ...::test_an_integer_result_by_another_name_is_a_count_too
1 failed, 11 passed in 2.38s
```

The counts of failures equal those the report gives for the same five plants.

```
== plant build-no-counts (results.agreement drops the counts its caller gives),
   against tests/unit/test_build.py tests/unit/test_results.py tests/unit/test_ard.py
79 passed in 57.84s
```

Probes of results.agreement with invented values (m_probe.py):

```
probe 1 (n 12 vs 13, scale 2e9): [] ['engines: 3 results in both, 0 disagree; largest relative difference 0.0e+00 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 5.0e-10 of it)']
probe 2 (sd 1 vs 1.0001, max 1e5): [] ['engines: 3 results in both, 0 disagree; largest relative difference 0.0e+00 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 1.0e-09 of it)']
probe 5: registry integer results: [('count.records', 'n'), ('count.subjects', 'n'), ('estimate.km_product_limit', 'n_censored'), ('estimate.km_product_limit', 'n_events'), ('summary.continuous', 'n')]
```

The pilot's agreement lines (Git Bash):

```
$ grep -h "engines:" build/gates/real-4/*.log build/gates/real-4/clone/*.log | grep -v "cell[:]" | sort | uniq -c
  2 results common-safety-displays, engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
  2 results csr-real-4a, engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
  2 results csr-real-4b, engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
  2 results csr-real-4c, engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
  2 results csr-real-4d, engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
  2 results efficacy-adas, engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
  2 results efficacy-cibic, engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
$ grep -v "cell[:]" build/gates/real-4/clone/gate.log | grep -E "^(GATE|gate real-4)"
gate real-4 at commit c4bb5520c40b704255f8d87c6838c1a475851af2 (clean)
GATE real-4: PASS
$ git diff --stat c4bb552 26c236a5 -- src/ standard/ tests/ env/ r/
 standard/BACKLOG.yaml | 5 +++++
```

Callers (Git Bash, Grep over src/ and tests/ of the checkout):

```
$ grep agreement( / counts_of in src/
src/specfirst/gen/gate2.py:679, 691, 692   results.agreement(..)            no counts
src/specfirst/gen/gold.py:668              results.agreement(..)            no counts
src/specfirst/gen/kits.py:929, 1054        results.agreement(..)            no counts
src/specfirst/machine/build.py:543-545     results.agreement(.., counts=results.counts_of(inputs.binding, inputs.registry))
$ git diff --stat 5da260d 26c236a5 -- src/specfirst/gen/
                                           (no output)
```

### Findings

**M1 (should fix)** src/specfirst/machine/results.py:760-761. The floor keeps the
counts out of the scale but still applies to the counts themselves. A result whose
operation is in `counts` (the `n` of summary.continuous) agrees whenever its
absolute difference is within 1e-9 times its cell's scale: probe 1 above, `n` of 12
in one engine and 13 in the other, agrees in a cell whose largest non-count value is
2e9 and is counted as "1 near zero". An integer count carries no floating error,
which is the whole reason for the floor (ADR-002 line 248 ff., "The bound"), and
PLAN.md line 1211 gives the floor to "a statistic of summary.continuous" against
"its cell's results that are not counts". The ADR's rule text ("A result of
summary.continuous agrees when ...") reads wide enough to cover `n`, so the code
follows the letter; neither its "What fails" list nor test_results_agreement_floor.py
has the case, so no test holds the limit (R5). No effect on the pilot: the build's
floor accepts one result there, a mean (log above), and it needs a cell scale of at
least 1e9 to reach a count. Fix: skip the floor when `one["operation_id"] in counts`
(a count is held to the relative rule, in effect equality), plant "a count off by one
in a cell of scale 1e9", and say it in the ADR's rule.

**M2 (should fix)** docs/decisions/ADR-002.md:274-276; tests/unit/test_ard.py:299,
tests/unit/test_build.py:323. The ADR says the line is unchanged when no result
needs the floor and that "three tests pin it (test_results, test_ard, test_build)".
Only test_results.py:434-437 holds the whole line, and it calls without counts, where
there is no floor anyway; test_ard and test_build assert a prefix ("67 results in both,
0 disagree" in lines[0]; "results event, engines: 8 results in both, 0 disagree" in
text), which a clause added to the line would not fail. The test that does pin the
unchanged line with counts, test_results_agreement_floor.py::test_the_line_is_
unchanged_when_no_result_needs_the_floor, is not named. Further, no unit test holds
that build.result_checks gives the counts at all: with results.agreement made to drop
them (plant build-no-counts) test_build, test_results and test_ard pass, 79 passed.
Only the pilot's kit check would fail (csr-real-4d's one floored mean), in a gate
of hours. Fix: correct the ADR's sentence; in test_build hold the whole engines line
and add a toy cell of summary.continuous that needs the floor (or assert that
result_checks passes `counts_of(binding, registry)`).

**M3 (note)** src/specfirst/machine/results.py:771 and ADR-002's heading. The
line counts the floored results as "near zero", but the floor accepts any result
of the cell within 1e-9 times the scale, near zero or not: probe 2, an SD of 1 in
one engine and 1.0001 in the other beside a maximum of 1e5 (relative difference
1e-4), agrees and is reported as "1 near zero". The ADR's rule text says so exactly
and the bound argument covers it; the word in the log can mislead a reader into
thinking only results close to 0 were let through. "within the floor of its cell"
would say what happens.

**M4 (note)** tests/unit/test_count_records_house.py:96 cites "count.records,
statement 1" for a subject's second record of a term counting too. At REVIEW_HEAD the
entry is main's (the merge of 27b8869 took it byte for byte), where statement 1 is the
count of records whose variable is not missing and statement 4 says that two records
with the same value count twice. A comment only; the test holds the right thing.

**M5 (note)** standard/methods/display.pvalue.yaml:31-35 (statement 4) and
src/specfirst/machine/methods.py:621. Statement 4 says that with `twice` the number
is rounded first to four decimals and then to the pattern's, and then that under a
pattern with four decimals or more both options give the same text. For five
decimals or more the first sentence read literally gives another text than once
(a number rounded to four decimals, then shown with five); the code (`decimals < 4`)
follows the second sentence. No vector has a pattern of five decimals or more under
`twice` (of the six `twice` vectors five are X.XXX, one X.XXXX). No layout of the pilot
sets `rounding_steps`; the 225 proofs of gold/exceptions/csr-real-4b.yaml that set it
name the part `p`, whose pattern is "X.XXX" in gold/layout/Out14-5-01.yaml and
Out14-5-02.yaml (lines 56 and 60; the proofs' own `patterns` give `pct` only), so
nothing printed changes. A vector of five decimals under `twice`, or "the first step is
taken under a pattern of fewer than four decimals only" in a later statement, would
close it without moving any number.

**M6 (note)** docs/reports/real-4.md:550-552, the table of "Shared piece 4" (dated
2026-12-10): count.records 3 statements, display.pvalue 6 statements and 22 cases.
At REVIEW_HEAD count.records is main's with 4 statements (the report's section on the
merge of 27b8869 says so) and display.pvalue has 7 statements and 24 cases (section
S3 says so). The section is a dated record and the later ones correct it; a pointer
under the table would spare a reader of the section alone.

### What holds

- Question 1, the width of the floor: `_scales` takes only rows whose method is
  summary.continuous (results.py:93, 718); a cell is (analysis, method, groups), the
  scale the largest absolute finite value over both engines' rows (bools out, whole
  numbers in), the operations in `counts` out; `counts=None` gives an empty scale map,
  so no floor (results.py:744); a row of any other method finds no scale (0.0), so its
  floor accepts only equal values, which the relative test already accepts: every
  other method stays relative 1e-9. The floored results leave `largest`. Each limit
  has a test, and the five plants I ran fail the tests the report says. The only
  limit without a test is M1's.
- For the row that sets its cell's scale the floor equals the relative test, so a
  defect that inflates a value cannot widen the floor enough to pass itself.
- ADR-002's arithmetic: the absolute difference 3.75e-19 and the relative 1.9e-03 of
  the two engine values; n * 2.2e-16 <= 1e-9 gives about 4.5 million; with
  max|x| <= sqrt(n - 1) * SD, n^1.5 * 2.2e-16 <= 1e-9 gives about 27,000. The pilot's
  csr-real-4d line shows one floored result at the share the ADR states.
- Question 4: build.result_checks is the only caller with counts, and gives those of
  the result set's own binding; the generator's four calls and every test call give
  none; src/specfirst/gen/ is unchanged since 5da260d; BACKLOG record
  i32.engine-floor-generator holds the rest. The rest of build.py's change keeps the
  callers: a kit without `build.own_project` gets the same manifest record (the key
  `own_datasets` only with one); reproduction leaves own datasets out and says so;
  trace keeps them (they have a graph); csr_against's new arguments (order, pages,
  kit_cells) default to None, and the catalogue it now hands to csr.judge_texts is read
  only by the proofs real-4 adds (quoted, display_flag; csr.py, judge_texts);
  `kit.exceptions` is always a tuple (kit.py:470-478), and reproduce.py
  and the pharmaverse test read every file. test_own_project.py and test_build.py:
  38 passed.
- runner.py: a project of our own reads the first project's tables in memory and
  refuses a dataset name of the first project (test_own_project.py:111);
  `unused_specs` refuses a listed spec the project does not run.
- compile/checks.py: `set_twins` adds the twins of the column sets; a layout with
  sets has no total column (layout.py:1407-1409), so the order of the two twin steps
  cannot miss a name.
- Question 3: `specfirst methods` compares registry.json byte for byte with what
  the YAML gives (registry.py:304-311) and exits 0; `specfirst engines manifest
  --check` exits 0; the manifest's registry entry is 16c93d85..., the sha256 of the
  file, and its superseded chain runs c803841 (main) -> b00a40c -> 16c93d8.
- Question 2: the entries new on the track are display.pvalue and display.truncate,
  display rules applied once where the grid is built, Python only by design; R11
  (descriptive methods, simple tests, CMH) does not reach them. Their vectors cite
  every statement (24 cases, statements 1 to 7; 5 cases, statements 1 and 2) and pass
  under STRICT. count.records at REVIEW_HEAD is main's (no diff 5da260d..26c236a5),
  and the R engine agrees with Python on the house's events by term
  (test_count_records_house.py::test_the_r_engine_gives_the_same_events, run, not
  skipped). No file under r/ changes on the track. summary.continuous is unchanged;
  only how its results are compared changed.
- Question 5: display.pvalue's statements 1 to 6 are those of 9687141f; 43c4c53b
  appends statement 7 and changes statement 1's cross-reference from "2 to 6" to
  "2 to 7" only, which moves no number; display.truncate is unchanged since 9687141f;
  no other entry differs from main. csr.py's comments cite display.pvalue's
  statements 4 and 6 as they still stand.
- methods.pvalue_text follows statements 1 to 7 (the bound tests on the number
  itself, the flag after a bound's text, zeros kept on a number shown as zero), and
  truncate_text statements 1 and 2.
- PLAN.md's gate of real-2 (line 1211) says the floor as the ADR does; the approval
  by the base session stands under the owner's delegation recorded in
  docs/state/base.md.
- The files of this area are unchanged between c4bb552, the commit of the
  clean-clone gate (GATE real-4: PASS), and REVIEW_HEAD.

### Verdict

pass with conditions: M1 and M2 are fixed, or each is recorded (a BACKLOG record, and
ADR-002's sentence on the three tests corrected) before the merge to main. No must-fix
finding in this area.

## Second pass: R

The area file follows verbatim; only its top heading is demoted one level (## to ###).

### Area R, second pass: the CSR reader and the kit

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: ea1996f57b8e319b59d022caaee26ad0678c2883 (track/real4 at ea1996f5); the
first pass read 26c236a5. Checkout D:/trial_work/specfirst-real4, nothing in it changed
(`git status --short` empty, under WSL through specfirst.paths). Scripts and their output
are in the scratch folder: r2_unfix.py, r2_plants.sh, r2_probe.py, r2_probe.sh,
r2_lint.sh, and the copies of src/ under r2_src/ (ctrl, nor1, nor2, nor3, old).

Scope: the first pass's R1, R2, R3 and the note R7; R4 (CLAUDE.md's kit-folder
sentence) is the base session's at the package merge and is not read here.

### What I read

- `git diff 26c236a5 ea1996f5` for src/specfirst/machine/csrparse.py, src/specfirst/gates.py,
  src/specfirst/machine/kitexceptions.py (unchanged), the four test files of the area,
  docs/decisions/ADR-044.md, kits/cdiscpilot01/kit.yaml, gold/references.log.jsonl,
  gold/signoffs.jsonl (no diff), docs/state/real4.md; `git diff --stat 5e90ee24 ea1996f5
  -- tests/` (only test_csr_wide_pages.py's docstring and one file of another area move
  after the plants).
- In full at REVIEW_HEAD: csrparse.printed_text (362-418) and read_reference (826-843);
  gates._descriptive (697-734), gates._references (1031-1065), GATES["real-4"]
  (1923-1944); references.checks and what it calls (references.py 254-522);
  kitexceptions.py; tests/defects/test_defects.py `_pages_read` (2274-2293, D16 reads
  every page of the wide reader through printed_text); scripts/clean_clone_gate.sh:268
  (`git clone --no-local`: a full clone, so `references.checks` has its history).
- docs/reports/real-4.md: Status (lines 120-143) and "The final review, first pass: the
  fixes (2026-12-20)" (5270-5461).
- `git diff f852fa32 68ce6549`: csr.py, one comment, and test_csr_texts_quoted.py; the
  csrparse.py of f852fa32 and of ea1996f5 have one SHA-256.

### What I ran

1. Each fix removed in its own scratch copy of src/ (r2_unfix.py changes one place in
   each copy; the checkout is never edited), the test file at REVIEW_HEAD run against the
   copy with `-o "pythonpath=<copy>/src tests"`, SPECFIRST_STRICT=1. `old` is the src/ of
   26c236a5.

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -u root -- bash .../review/r2_plants.sh
ea1996f57b8e319b59d022caaee26ad0678c2883
0                                   (git status --short | wc -l)
nor1: machine/csrparse.py: one place changed        (the guard's `if` made `if False:`)
nor2: gates.py: one place changed                   (`return passed` without references.checks)
nor3: machine/kitexceptions.py: one place changed   (`rows` names no thing)
== ctrl: tests/unit/test_csr_wide.py         63 passed in 1.87s
== nor1: tests/unit/test_csr_wide.py         3 failed, 60 passed in 1.85s
   (the three cases of test_a_word_of_poppler_whose_box_the_reader_cannot_read_refuses_the_page)
== old:  tests/unit/test_csr_wide.py         3 failed, 60 passed in 1.89s (the same three)
== ctrl: tests/unit/test_gates_real4.py      10 passed in 4.43s
== nor2: tests/unit/test_gates_real4.py      2 failed, 8 passed in 4.15s
   FAILED ...::test_the_descriptive_check_holds_the_pinned_tables_and_fails_on_planted_defects
   FAILED ...::test_the_descriptive_check_holds_the_sign_offs_and_the_change_log
== old:  tests/unit/test_gates_real4.py      2 failed, 8 passed in 4.46s (the same two)
== ctrl: tests/unit/test_exceptions_parts.py 9 passed in 2.57s
== nor3: tests/unit/test_exceptions_parts.py 1 failed, 8 passed in 2.82s
   FAILED ...::test_an_entry_for_the_same_thing_in_two_files_fails[rows-first4-second4-CsrError]
== old:  tests/unit/test_exceptions_parts.py 9 passed in 2.65s   (R3: the rule held)
specfirst imported by default from: /mnt/d/trial_work/specfirst-real4/src/specfirst/__init__.py
```

   (The failures on nor1, nor2, nor3 show the copies, not the checkout's src/, were
   imported.)

2. Probes on the checkout (r2_probe.sh all; counts, hashes and verdicts only, lines with
   a cell ID dropped), then the four test files of the area, STRICT:

```
$ MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -u root -- bash .../review/r2_probe.sh all
== L. the 21 lines the re-lock appended to the change log
lines: 57 appended: 21 parser of the checkout: 1e05b54ecfb3
{'keys': 21, 'grid same': 21, 'only parser moves': 21, 'was old parser': 21,
 'now new parser': 21, 'reason names R1': 21, "now is kit.yaml's record": 21}
distinct outputs appended: 21 records in kit.yaml: 21 same set: True
distinct reasons appended: 1
each new line's `was` is the output's last line before: 21 of 21
== G. the grids parsed into build/csr/cdiscpilot01 against kit.yaml's records
files 21; equal to the record's grid 21; other 0 []
== P. one page of the wide reader through printed_text (the guard of R1)
page 99: <word elements 232, read 232; printed_text: 40 lines, no refusal
elements by '<word\b': 232
== E. references.checks on the checkout (sign-offs, log, append-only, never moved)
references: 21 records for 21 outputs with a reference; 21 of them signed off at their
present grid (grid sign-offs by role: reviewer 21; by a person's role: 0); 0 cells signed
off by a person's role;   (the probe cuts a line at 200 characters)
checks: True
== tests/unit/test_csr_wide.py (checkout, STRICT)          63 passed in 1.90s
== tests/unit/test_gates_real4.py (checkout, STRICT)       10 passed in 2.81s
== tests/unit/test_exceptions_parts.py (checkout, STRICT)   9 passed in 2.26s
== tests/unit/test_csr_wide_pages.py (checkout, STRICT)    13 passed in 4.64s
```

3. Lint and form of the files of the area's fixes (r2_lint.sh):

```
$ ruff check --no-cache <csrparse.py gates.py kitexceptions.py and the four test files>
All checks passed!
ASCII: none of the files has a non-ASCII byte   (also ADR-044, kit.yaml, the log)
LF: no CR in the files
```

4. Git (Git Bash, in the checkout):

```
$ git diff 26c236a5 ea1996f5 -- kits/cdiscpilot01/kit.yaml | grep "^[-+]" | <hex masked> | sort | uniq -c
     21 +    parser: {"module":"specfirst.machine.csrparse","poppler":"24.02.0","sha256":"<HEX>"}
     21 -    parser: {"module":"specfirst.machine.csrparse","poppler":"24.02.0","sha256":"<HEX>"}
     (plus the two file header lines; minus: 4a5efd76a273, plus: 1e05b54ecfb3)
$ git show ea1996f5:src/specfirst/machine/csrparse.py | sha256sum
1e05b54ecfb333e92fd8b58b38dad637fce436d55660fa8088d698cbfaeb5468
$ git show 26c236a5:src/specfirst/machine/csrparse.py | sha256sum
4a5efd76a27311b186ff25ba4836d4d62d6752000fcf5733d28d4f5b49ff0bbf
$ git show f852fa32:src/specfirst/machine/csrparse.py | sha256sum
1e05b54ecfb333e92fd8b58b38dad637fce436d55660fa8088d698cbfaeb5468
$ cmp <(git show 26c236a5:<log>) <(git show ea1996f5:<log> | head -36) && echo identical
first 36 lines identical          (36 lines at 26c236a5, 57 at ea1996f5)
$ git diff 26c236a5 ea1996f5 -- kits/cdiscpilot01/gold/signoffs.jsonl | wc -l
0                                 (21 lines)
$ git rev-list --full-history ea1996f5 -- <log> | wc -l ; ... -- <signoffs> | wc -l
48                                (47 at 26c236a5: one version more, the re-lock)
37                                (37 at 26c236a5)
$ cmp build/kits/cdiscpilot01/kit.yaml kits/cdiscpilot01/kit.yaml && echo same
built kit.yaml == checkout kit.yaml
$ ls --time-style=full-iso build/csr/cdiscpilot01/ ; git log -1 --format=%cI 68ce6549
21 files written 2026-12-20 12:42:17 to 12:42:26 -0500; 68ce6549 committed 12:35:53 -0500
```

### The findings of the first pass

R1 (should fix at the first pass): fixed as the report and ADR-044 say. printed_text
(csrparse.py:379-383) counts `"<word "` in poppler's output against the matches of `_BOX`
and raises a CsrError naming both counts (counts only, no text of the page); read_reference
adds the page number. A match of `_BOX` starts at one `<word ` and cannot cross a tag
(`[^<]*`), so the matches are a subset of the elements and equal counts mean every element
was read. Past the guard the words are built from the same matches as before, so no grid
can change; the re-lock is only for the parser's hash. Planted: the three cases (a
negative coordinate, a box without its lower edge, an exponent) fail on nor1 and on the
src/ of 26c236a5 and pass on the fix (run 1). ADR-044 amendment (2) item 2 now says what
the code does. Refuses no page of the pilot: printed_text is reached only by read_reference
(the 89 pages of the 16 wide references; format 1 reads its 5 pages by page_text) and by
D16; the 21 grids under build/csr/cdiscpilot01, written after 68ce6549 by the guarded
parser, equal the 21 records (probe G); page 99 parsed now reads 232 of 232 elements
(probe P); the first pass's probe A, with the guard's own counts, found 26977 of 26977 on
the 89 pages; and the report's STRICT D16 at 68ce6549 reads its 94 pages with 0 problems.

The re-lock holds: exactly 21 lines appended after 36 unchanged ones, one per record,
each with `was` equal to that output's last line before, the grid and every field but
`parser` unchanged, the old parser hash in `was` and the checkout's in `now`, `now`
equal to kit.yaml's record, one reason that names R1 (probe L). kit.yaml moves 21 parser
hashes and nothing else; the new hash is csrparse.py's at ea1996f5 (and at f852fa32, the
tree of the built pilot, whose kit.yaml is the checkout's). gold/signoffs.jsonl is
unchanged; since no grid moved, its 21 lines still sign the present grids.
`references.checks` on the checkout passes: the log is append-only against its 48
versions in git history, the sign-offs against their 37, neither file moved (probe E).

R2 (must fix at the first pass): fixed. `_descriptive` (gates.py:734) returns
`references.checks(ctx.root, PILOT, ctx.out) and passed`: the check is always called
(not short-circuited by an earlier failure, except the early return for a missing or
doubled table, which fails anyway) and covers what the first pass asked: a sign-off of
each record at its present grid, both files append-only against git history, the log's
last line equal to each record, neither file moved (references.py 392-522). It reads no
CSR page, so the gate gains no parse. The clean-clone gate clones in full
(clean_clone_gate.sh:268), so the history is there; on the checkout the check passes
(probe E). Planted: both tests of test_gates_real4.py that name it fail without the call
(nor2) and on 26c236a5's src/. The test stands in a stub for `references.checks`; the
check itself is planted by D17 and test_references.py, which this fix does not touch.

R3 (should fix): fixed as a test only, as the report says (the rule held: the new case
passes on 26c236a5's src/). The `rows` case fails when `rows` names no thing (nor3), and
a second test holds that rows of two outputs in two files are both read. The module
docstring of the test names the five sections.

R7 (note): the docstring of test_csr_wide_pages.py now says the test reads thirteen of
the 16, that the other three are read from the CSR in test_real4_real-4a.py (they are:
references.read at its line 249, with their readings at 46-51), and that TABLES is not
held to kit.yaml. True as written.

### New findings brought by the fixes

R2-1 - note - src/specfirst/gates.py:1924-1928 and 1940. The comment of GATES["real-4"]
still calls the gate a skeleton that "at integration gains" the records of the 16 and its
planted defects, and the check's label names "the 16 tables of the CSR" only. After R2
the check `descriptive` also holds the sign-offs and the change log of all 21 reference
records (not only the 16), which neither the comment nor the label says; D16 and D17
still run in no check of the gate real-4 (tests/defects is `evidence`). The condition R2
set is met; the wording, and whether the gate should run its planted defects, are for the
lead reviewer.

No must-fix and no should-fix.

### What holds

- Each fix of the area is planted (R5): R1 3 cases, R2 2 tests, R3 1 case, each failing
  with its fix removed in a scratch copy and passing on REVIEW_HEAD; on 26c236a5's src/
  R1's and R2's tests fail and R3's passes, as the report's plant table and "the rule
  held" say.
- R1 changes no grid by construction, refuses no page of the pilot (four lines of evidence
  above), and its message holds counts only (rule 4 in the logs).
- The guard counts the literal `"<word "`; poppler 24.02.0, pinned in every record's
  parser, spells all 232 elements of page 99 that way (`<word\b` gives 232 too).
- The re-lock: 21 lines appended, grids unchanged, only the parser hash moves in kit.yaml,
  sign-offs unchanged, the log still append-only against git history (references.checks
  True on the checkout).
- R2: the gate real-4's `descriptive` now calls the same `references.checks` as
  `specfirst check` and the gate issue-39, on a full clone.
- The area's four test files pass at REVIEW_HEAD under SPECFIRST_STRICT=1 (63, 10, 9,
  13); ruff passes; the files are ASCII with LF.

### Verdict

pass (second pass, area R). The first pass's conditions of this area are met: R2 by the
call in `_descriptive`, R1 and R3 by a guard and planted tests. R4 stays with the base
session at the package merge, outside this pass. R2-1 is a note for the lead reviewer.

## Second pass: C

The area file follows verbatim; only its top heading is demoted one level (## to ###). One of its lines (34 of the file) is withheld: it names the filter string of rule 4, which no review file may hold; it said how the outputs were filtered.

### Area C, second pass: the comparison and the proofs

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: ea1996f57b8e319b59d022caaee26ad0678c2883 (track/real4 at ea1996f5; the tree is
clean). The first pass read 26c236a5. Scope: the fixes of C1 to C6 of the first pass
(compare.md) and what they bring; the notes C7 to C10 wait in the review file.

### What I read

- rules2.md; compare.md (my area's first pass).
- `git diff 26c236a5 ea1996f5` for src/specfirst/machine/csr.py, build.py and the six test
  files of the area (test_csr_pvalue_proof.py, test_csr_texts_flag.py,
  test_csr_texts_flag_unmarked.py, test_csr_texts_quoted.py, test_csr_rows_order.py,
  test_layout_kinds.py); `git show --stat` of 5e90ee24, 68ce6549, ea1996f5.
- docs/reports/real-4.md, "The final review, first pass: the fixes (2026-12-20)" (5270 to
  5461). docs/decisions/ADR-032.md, "Amendment of 2026-12-20 (real-4, the final review): five
  proofs narrowed" (1137 to 1184). ADR-003 item 11 (990 to 1014) and its new paragraph.
- Code at REVIEW_HEAD: csr.py 805 to 1133 (`_other_build`, `_pvalue_parts`,
  `_pvalue_text_problems`, `_woven`, `_stacked`, `_paired`), 1459 to 1490 (S5), 1557 to 1830
  (`_Unmarked`, `fires`, `_display_flag`, `judge_texts`); build.py 630 to 839
  (`csr_comparison`, `csr_against`, `in_other_order`); layout.py 757 to 783 (`pvalue_keys`)
  and 910 to 1015 (terms block, `_sort_problems`, `resorted`); methods.py 541 to 547
  (`pattern_mask`) and 597 to 629 (`pvalue_text`).
- The pilot: the `pvalue` forms of kits/cdiscpilot01/gold/exceptions/*.yaml (no `csr:`
  line), the terms blocks of the pilot's layouts, the result patterns of the ARS method of a
  percent, the built grids (build/kits/cdiscpilot01/gold/grid) and parsed CSR grids
  (build/csr/cdiscpilot01), by script, counts only.

### What I ran

Scripts are in the scratch folder (c2_*.py, c2_*.sh). Each .sh does
`cd /mnt/d/trial_work/specfirst-real4 && . scripts/env.sh >/dev/null && python ...` and runs
as `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -u root -- bash <scratch>/c2_X.sh`. Outputs
[line withheld by the lead reviewer: it names the filter string of rule 4]
printed into this file; the probes use toy values.

1. R5, each fix taken out of a scratch copy of src/ of the checkout and the fix's test files
   run against the copy with `-o pythonpath=<copy>/src tests` (`c2_plant.sh`, after
   L_plant.py of area L; a control plant shows the copy is the code under test):

   ```
   ea1996f57b8e319b59d022caaee26ad0678c2883
   0
   == the six test files on the checkout
   336 passed in 24.57s
   == plant control (test_csr_texts_quoted.py): 3 failed, 75 passed      (S5's list + one word)
   == plant noC1 (test_csr_pvalue_proof.py): 8 failed, 22 passed
        7 test_a_text_of_display_pvalue_that_is_not_its_meaning_fails
        1 test_an_other_build_by_display_pvalue_that_proves_nothing      (the old <.001 case)
   == plant noC2 (test_csr_texts_flag.py, test_csr_texts_flag_unmarked.py): 4 failed, 47 passed
        3 test_a_display_flag_proof_that_does_not_hold_is_a_problem       (the 3 negations, S6)
        1 test_a_flag_that_marks_nothing_does_not_hold_otherwise          (the negation, S7)
   == plant noC3 (test_csr_texts_quoted.py): 52 failed, 26 passed
        4 sign, 1 less read as minus, 8 direction, 1 comparison,
       38 test_every_relation_word_outside_s5s_list_fails
   == plant noC4 (test_layout_kinds.py): 3 failed, 151 passed
        2 test_a_stub_text_that_begins_below_its_line_of_cells_on_a_page_of_format_1
        1 test_a_heading_printed_below_its_first_row_on_a_page_of_the_wide_reader
   == plant noC5 (test_csr_rows_order.py): 1 failed, 22 passed
        1 test_the_layouts_own_sort_fails_when_the_csr_breaks_ties_otherwise
   == plant noC6 (test_csr_texts_flag.py, test_csr_texts_flag_unmarked.py): 4 failed, 47 passed
        3 test_a_display_flag_proof_that_does_not_hold_is_a_problem       (the 3 firing cases)
        1 test_a_flag_that_fires_in_no_cell_of_its_own_leaves_the_footnote_to_s7
   ```

   The plants taken out: noC1 the call of `_pvalue_text_problems` (csr.py 849 to 851); noC2
   the negation test (1700 to 1702); noC3 `and mark in S5_RELATION_WORDS` (1488); noC4
   `sizes = [0] if line and not part else ...` back to the full range (1038); noC5 the keys
   test of in_other_order (build.py 775 to 777); noC6 `and unmarked is not None and
   unmarked.fires(...)` (csr.py 1711).

2. The wide reader's test of C4 stops at its first assertion, so its second plant on its own
   (`c2_c4.sh`, the test module's own helpers):

   ```
   == the checkout (ea1996f5)
   as printed: 0 problems
   plant 1, a heading below its first row: 13 problems
   plant 2, a level under its row's label: 13 problems
   a stub count on the line after its labels: 0 problems, 0 differing
   == the copy without the fix of C4
   as printed: 0 problems
   plant 1, a heading below its first row: 0 problems
   plant 2, a level under its row's label: 0 problems
   a stub count on the line after its labels: 0 problems, 0 differing
   ```

3. Run 5 of the first pass again, on the new build: every built grid against its parsed CSR
   grid by csr.compare at ea1996f5 (the strict `_woven`) and by csr.py of 26c236a5 (the loose
   one), without the rows entries and the population (`c2_strict.sh`; trimmed to the pages
   with stacked lines and the summary):

   ```
   14-6.04: problems 0, differing 0, stacked 300 (26c236a5: 300), continued 5; same=True
   14-7.01: problems 0, differing 162, stacked 39 (26c236a5: 39), continued 9; same=True
   14-7.02: problems 0, differing 108, stacked 39 (26c236a5: 39), continued 9; same=True
   14-7.03: problems 0, differing 30, stacked 8 (26c236a5: 8), continued 1; same=True
   21 grids compared          (same=True on all 21)
   ```

   (`same` holds problems, differing cells, stacked, joined and continued counts and every
   text verdict equal. The problems of 14-5.01, 14-5.02 and 14-7.04 without their rows
   entries are the same on both.)

4. Run 8 of the first pass again (Git Bash, numbers masked):

   ```
   $ grep -rhn -o -E "(below|above|text|trailing_zeros|rounding_steps): *[^,}]*"
       kits/cdiscpilot01/gold/exceptions/ | sed -E 's/^[0-9]+://; s/[0-9]*\.?[0-9]+/<num>/g'
       | sort | uniq -c
       225 above: '><num>'
         2 below: "<<num>"
         1 below: "<<num>%"
       225 below: <num>
       225 rounding_steps: twice
       225 text: '*'
       225 trailing_zeros: dropped
   $ git diff --stat 26c236a5 ea1996f5 -- kits/cdiscpilot01/gold/exceptions kits/cdiscpilot01/gold/layout | wc -l
   0
   $ awk '/^cells:/{s="cells"} /^texts:/{s="texts"} /^rows:/{s="rows"} /^  Out/{o=$1}
       s=="cells" && /flag:/{c[o]++} s=="texts" && /display_flag/{t[o]++} END{...}'
       kits/cdiscpilot01/gold/exceptions/csr-real-4b.yaml
   cells with a flag Out14-5-01: 225
   display_flag texts Out14-5-01: 1
   display_flag texts Out14-5-02: 1
   ```

   Read against the C1 rule: the two `below` of csr-real-4a.yaml are "<" before a four-decimal
   number under the proof's `patterns: {p: X.XXXX}`; the percent's is "<" before 1 and
   "%" under the pattern XX% (the ARS method's result pattern of Mth_CatPct_2_pct, read from
   build/kits/cdiscpilot01/gold/ars/csr-real-4a.json); the 225 `above` are ">" before one
   two-decimal number; the 225 flags' text holds no digit. The three rows entries and
   the layouts (one terms block each; sorts alphabetical, alphabetical, descending) are
   unchanged, so the entries' sort (descending_in_column) is still another than their
   layouts'.

5. C3, the pilot's quoted entries, each footnote's marks as `_relation_words_apart` reads
   them (`c2_s5.sh`):

   ```
   csr-real-4b.yaml Out14-5-01 footnote 1: status differs, facts (); extra marks 0; ...
   csr-real-4b.yaml Out14-5-01 footnote 5: status differs, facts ('mark',); extra marks 1 (each 'within'); one side a subsequence True; all relation words True; all in S5's list True
   csr-real-4b.yaml Out14-5-02 footnote 1: status differs, facts (); extra marks 0; ...
   csr-real-4b.yaml Out14-5-02 footnote 5: status differs, facts ('mark',); extra marks 1 (each 'within'); one side a subsequence True; all relation words True; all in S5's list True
   ```

6. Rule 4 for C3 (`c2_rule4.sh`): footnote 5 of 14-5.01 and 14-5.02 as the CSR prints it
   (14 words, no "within") and as our grids print it (17 words, one "within"), all four
   texts, against the 28 files changed in 26c236a5..ea1996f5 (their content at ea1996f5) and
   the three commit messages. Sought: every run of three words or more of any of them, every
   pair with a word that is no stopword, and every content word (no stopword, not "within")
   on a line that speaks of S5, footnote 5, a relation word or the quoted proof. Locations
   and counts only (the first two lines as printed, the last three a summary of the
   location lines):

   ```
   footnote 5 words: 14-5.01 CSR 14 (within 0), Out14-5-01 ours 17 (within 1), 14-5.02 CSR 14 (within 0), Out14-5-02 ours 17 (within 1)
   files 28, commit messages 3; lines with an n-gram 281 (by longest size {2: 279, 3: 2}); lines of S5 with a content word 24
   lines the range adds with a pair: ADR-002.md:276, ADR-003.md:1099, csr.py:1601, layout.py:1593, test_layout_kinds.py:1383
   lines with a run of three: ADR-032.md:265, csrparse.py:28 (both from before the range)
   commit messages: none
   ```

   `c2_which.sh` and `c2_lcs.sh` on those lines: each pair the range adds is a common pair of
   English in a text about another thing (the agreement of results, a column set's twin, the
   docstring of `fires`); the runs of three are a phrase about counting words, written before
   the range. The S5 lines the range adds (test_csr_texts_quoted.py 270 to 331, csr.py 1475
   and 1476) hold one common word of footnote 5 each (two on line 331) and no pair; the new
   invented sentences share at most 1 word in order with the CSR's footnote 5 and at most 3
   with ours. The rule works as a probe: on f852fa32 (see C2-4) it finds a run of four
   (`c2_rule4b.sh 26c236a5 f852fa32`: "src/specfirst/machine/csr.py:1464 (added) longest 4
   words").

7. C6 against the ADR's "none widens it" (`c2_widen.sh`): a cell entry of the output, of the
   decision, whose flag (below 0.05) fires nowhere (its value 0.3102, the CSR prints it with
   its zeros dropped), over a p-value of an analysis the decision does not bind; the kit's
   other output gives the flag of the sentence (below 0.15); the bound p-value of the output
   is 0.52; no CSR cell carries the flag:

   ```
   == ea1996f5
   problems of footnote 4: 0 ; S6's refusal of the number: False ; S7 named: False
   texts classified: {'footnote 4': 'rule_choice'}
   == ea1996f5 with csr.py of 26c236a5
   problems of footnote 4: 1 ; S6's refusal of the number: True ; S7 named: False
   texts classified: {}
   ```

8. C1, more texts on ea1996f5 (`c2_c1.sh`, the judge of test_csr_pvalue_proof.py):

   ```
   below with another number beside it: classified False, problems 1
   above with another number beside it: classified False, problems 1
   above with a blank after the relation: classified False, problems 1
   an above on a mean, its relation written: classified True, problems 0
   a flag text of letters: classified True, problems 0
   ```

9. The tree the pilot was built from, and the refs:

   ```
   $ git diff --stat f852fa32 68ce6549
    src/specfirst/machine/csr.py        |  7 ++++---
    tests/unit/test_csr_texts_quoted.py | 10 +++++++---
   $ git for-each-ref --contains f852fa32 --format="%(refname)"
   (nothing)
   $ git merge-base --is-ancestor f852fa32 ea1996f5 && echo yes || echo no
   no
   $ git rev-parse origin/track/real4
   ea1996f57b8e319b59d022caaee26ad0678c2883
   ```

### Findings

**C2-1, should fix. C6 lets S7 hold a footnote S6 refused before, so ADR-032's "none widens
it" is not exact.** docs/decisions/ADR-032.md 1140-1141; csr.py 1705-1722 (`named` keeps only
a flag that fires; with none, S7) and 1582-1596 (S7's flags come from other outputs; point 5
sees a cell entry only over a p-value the decision binds). Before the fix a cell entry of the
output with a flag kept the footnote on S6's way, which refused it when the sentence's number
was not that flag's. Now such an entry, when its flag fires nowhere, is dropped, and S7 may
hold the footnote by another output's flag. Run 7: refused at 26c236a5 (S6's refusal: the
sentence's number is no cell entry's flag), classified at ea1996f5. It needs a cell entry
whose decision does not bind its own p-value (else point 5 refuses) and whose flag is
inert and of another number, so the kit gives one decision two flags; no verdict of the pilot
changes (run 3; the report's check of f852fa32, which I did not rerun). The code does what the
ADR's operative text says ("When no cell entry does, the footnote is judged by the way of
2026-12-15, with all its points"); only the summary sentence is wrong for this case, and no
test plants it. To fix, either: correct the sentence (S6 is narrowed; a footnote it no longer
counts is judged by S7, which may hold it); or, failing closed, have S7 refuse when a cell
entry of the output cites the decision with a flag that does not fire, and plant run 7. I
recommend the second: it keeps "narrowed" true and costs the pilot nothing (its S7 footnote,
14-5.02's, has no cell entry of its output with a flag; all 225 are of Out14-5-01, run 4).

**C2-2, note. ADR-003 item 11 still words the reading C4 narrowed.** docs/decisions/ADR-003.md
1010-1012: the stacked lines "hold each text in order, each broken over them at any place",
which reads as allowing a text to begin on a later line. The code (csr.py 997-1000, 1037-1038)
now holds every text to begin on the line of the cells, after the sentence before it in the
same item. ADR-032's amendment of 2026-12-20 records C1, C2, C3, C5 and C6, and ADR-003's new
paragraph L1 and L2; C4 is recorded only in the report and the docstring. A clause ("each
begun on the line of the cells") would align it.

**C2-3, note. Docstrings and one comment behind the fixes.** csr.py 1675-1677: `_display_flag`
takes S7's way "with no cell entry of the output that gives the flag"; now "that fires in its
own cell". csr.py 1763-1764: `judge_texts` says `values` are what "a display_flag proof of
S7 reads"; S6 reads them too now (`fires`), and without them S6 never holds (planted:
`{"values": None}` in test_csr_texts_flag.py). tests/unit/test_csr_pvalue_proof.py 125: "with
another number beside it" stands over two texts that carry no other number; the rule refuses
such a text all the same (run 8, the first two rows), but the comment names a case the test
does not plant.

**C2-4, note. f852fa32, the commit the pilot was built from, holds four words of footnote 5
in a comment.** git show f852fa32:src/specfirst/machine/csr.py, line 1464 (the comment above
S5_RELATION_WORDS, which 68ce6549 rewrote to name only "within"). Run 9: no ref contains
f852fa32 and origin/track/real4 is ea1996f5, so nothing pushed holds it; the report names it
(5388 to 5392) as the build's commit, rightly, for R8. Keep it unpushed and untagged; it goes
with the reflog. The same words stand in the kit's committed decision records anyway (C2-6).

**C2-5, note. A stub count may still stand on a line after its labels.** csr.py 1024-1034: a
field None of `_woven` (a cell of a stub column, read as a number) may be read on any line;
C4 narrowed the texts only. Run 2, last row: a count printed on the line after its arm's
labels gives no problem, with and without the fix. ADR-003 item 11 prints such a cell "after
the label of their row". The count is still held to its own cell's number, so no value can be
wrong; only its line is not held.

**C2-6, note, outside the range, for the base session under its rule for C3.** The range
adds no fragment of footnote 5 (run 6). Before the range: test_csr_texts_quoted.py lines 212,
227, 229 and 254 (commit bdaa9d6c, 2026-12-15) hold, in invented sentences, "within" with the
word our footnote 5 has after it, and two or three of its content words (`c2_which.sh`); and
the kit itself commits the texts: our footnote 5 (17 words) stands whole in
kits/cdiscpilot01/gold/decisions/safety.jsonl, and a run of 9 of the 14 words of the CSR's
footnote 5 in kits/cdiscpilot01/gold/decisions/csr-real-4b.jsonl (`c2_kitrun.sh`). Our
footnote is the SAP's wording, as S4 (quoted) requires. Whether "the repo may name only the
word within" reaches the kit's own decision texts is the base session's to say.

**C2-7, note. C5 holds the case of every terms block only.** build.py 772-777 with
layout.py 1007-1014 and build.py 803-826: `resorted` gives every terms block the entry's keys,
and the runs of equal rank of every block take the CSR's order. In a layout of two terms blocks
of which one already sorts by the entry's keys, that block's ties follow the CSR while the
entry names no change for it, which is C5 within one block. ADR-032 words the rule for
"every terms block", so the code is as approved; every pilot layout has one terms block (run
4), so nothing is affected.

### What holds

- C1 fixed as ADR-032 says (csr.py 927-969, called at 849 once the shapes hold): a `below` is
  the pattern's text before its mask, "<", the pattern's smallest number (zero before the
  point or not), and the pattern's text after; an `above` the same with ">" and any one
  number; a flag's text has no digit. pvalue_text replaces the whole part by the `below` or
  `above` text (methods.py 615-618), so the pattern's own text around it is right. Planted:
  8 fail without it (run 1). The P1 to P4 of the first pass are among the 7 cases. Another
  number beside a bound and a blank after the relation are refused (run 8); the rule goes by
  the pattern, not the operation, as the ADR decides (an above on a mean and a flag of letters
  hold, run 8). The pilot's forms fit it (run 4) and the check of f852fa32 passed (report).
- C2 fixed: a negation of the last sentence (`accepted.facts`) refuses before S6 and S7 part
  (csr.py 1700-1702). Planted: 3 for S6, 1 for S7, each failing without it (run 1).
- C3 fixed: `S5_RELATION_WORDS = ("within",)` (csr.py 1468), and an extra mark must be in it
  and in accepted@1's list (1487-1488). Planted: 52 fail without it, on either side (run 1);
  the list test pins the constant to the ADR's list. The pilot needs only "within": S5 is
  asked for footnote 5 of Out14-5-01 and of Out14-5-02 only, each with one extra mark,
  "within" (run 5), as the report says. ADR-032 names only that word and that it states
  membership; the range adds no fragment of footnote 5 and the commit messages hold none
  (run 6).
- C4 fixed: a text of the stub that has not begun on the line of the cells cannot begin
  later (csr.py 1037-1038; `_stacked` starts on a line with cells, 1057). Planted: 3 tests
  fail without it, and the wide reader's second plant fails on its own (runs 1, 2). Every
  comparison of the new build is the same as under 26c236a5's csr.py, stacked counts 300, 39,
  39 and 8 as at the first pass (run 3): my run 5 holds.
- C5 fixed: an entry whose sort, by and column equal every terms block's is refused after
  `resorted`'s own checks (build.py 772-777); `_sort_problems` puts the keys of both sides in
  one form, so the tuple test is exact. Planted: 1 fails without it (run 1). A layout with no
  terms block is refused before by `resorted`. The pilot's three entries give another sort
  than their layouts (run 4): my run 8 holds.
- C6 fixed: S6 counts a cell entry only when `fires` holds: the part's number, read from the
  other analysis where the proof names one as `_other_build` reads it, is below the flag's
  number
  and the CSR's cell ends with the flag's text (csr.py 1599-1625). Planted: 3 for S6 and the
  run-3 case of the first pass for S7, each failing without it (run 1). It fails closed
  without values; the one production caller, build.csr_against, always passes them
  (build.py 715-718), and `_Unmarked` is always built (csr.py 1823).
- Tests first: 5e90ee24 holds tests only, and the area's test files of 68ce6549 are those of
  5e90ee24 (`git diff 5e90ee24 68ce6549 --stat -- tests/` names two files of other areas).
  The six test files pass on the checkout (336, run 1). The report's counts of the plants by
  test for C1 to C6 (7+1, 3+1, 4+1+8+1+38+1, 2+1, 1, 3+1) match run 1 (the list test aside,
  which fails at 5e90ee24 because the constant did not exist).
- The build read: f852fa32 differs from 68ce6549 in one comment of csr.py and the parametrize
  of one test file (run 9), so the pilot's build stands for REVIEW_HEAD's code.

### Verdict

pass with conditions. C1 to C6 are fixed as the report and ADR-032 say, each fix is planted
(its tests fail without it), and the pilot is unaffected (runs 3 and 4: my first pass's runs
5 and 8 hold on the new build). No must-fix finding. Condition: C2-1 settled, either ADR-032's
sentence corrected or S7 made to refuse a cell entry of the output whose flag does not fire,
with run 7 planted. The notes C2-2 to C2-7 are for the review file.

## Second pass: M

The area file follows verbatim; only its top heading is demoted one level (## to ###).

### Area M, second pass: methods, results and the build

Reviewer: a fresh-context agent, 2026-12-20.
REVIEW_HEAD: ea1996f57b8e319b59d022caaee26ad0678c2883 (track/real4 at ea1996f5).
First pass read 26c236a5. Scope: the fixes of M1 and M2 and the notes M4 and M6.

### What I read

- `git diff 26c236a5 ea1996f5 --` src/specfirst/machine/results.py, build.py,
  tests/unit/test_results_agreement_floor.py, test_build.py, test_count_records_house.py,
  docs/decisions/ADR-002.md, docs/reports/real-4.md (the M6 pointer under the table of
  "Shared piece 4", and the section "The final review, first pass: the fixes").
- `git show --stat` of 5e90ee24 (12 test files, test_build.py and
  test_results_agreement_floor.py among them, no src/), 68ce6549 (results.py, build.py,
  ADR-002, ...) and ea1996f5 (docs/reports/real-4.md, docs/state/real4.md only).
  `git diff --stat 5e90ee24 ea1996f5 -- tests/unit/test_build.py
  tests/unit/test_results_agreement_floor.py` is empty: the tests of M1 and M2 were
  committed before the code and not touched after.
- In full at REVIEW_HEAD: results.py 88-93 and 690-780 (`counts_of`, `_cell`, `_scales`,
  `agreement`); build.py `result_checks` (476-573); test_results_agreement_floor.py;
  test_build.py 1-60 and 285-377; test_results.py 432-456; test_ard.py 288-306;
  ADR-002 236-309; PLAN.md 1205-1216; standard/methods/count.records.yaml.

### What I ran

Scratch copies of src/ (git archive, never the checkout) under
`review/m2_src/`: `head` (ea1996f5), `old` (26c236a5), `nofix` (ea1996f5 with the M1
line put back to `cell = scales.get(_cell(one), 0.0)`), `nocounts` (ea1996f5 with
build.py line 545 `counts=results.counts_of(...)` removed) and `emptycounts` (the same
line as `counts=frozenset()`). The diffs of the planted copies against `head` are one
line each:

```
$ diff -r head/src nocounts/src
545c545
<                 counts=results.counts_of(inputs.binding, inputs.registry))
---
>                 )
$ diff -r head/src nofix/src
762c762
<         cell = 0.0 if one.get("operation_id") in (counts or ()) else scales.get(_cell(one), 0.0)
---
>         cell = scales.get(_cell(one), 0.0)
```

m2_tests.sh (WSL):

```
$ (eval "$(python -m specfirst.paths)" && git rev-parse HEAD && git status --short)
ea1996f57b8e319b59d022caaee26ad0678c2883
$ python -m pytest -q -p no:cacheprovider -o "pythonpath=head/src tests" tests/unit/test_results_agreement_floor.py
13 passed in 9.93s
$ python -m pytest -q -p no:cacheprovider -o "pythonpath=old/src tests" tests/unit/test_results_agreement_floor.py
FAILED tests/unit/test_results_agreement_floor.py::test_a_count_off_by_one_in_a_cell_of_scale_1e9_disagrees
1 failed, 12 passed in 3.03s
$ python -m pytest -q -p no:cacheprovider -o "pythonpath=nofix/src tests" tests/unit/test_results_agreement_floor.py
FAILED tests/unit/test_results_agreement_floor.py::test_a_count_off_by_one_in_a_cell_of_scale_1e9_disagrees
1 failed, 12 passed in 3.19s
$ python -m pytest -q -p no:cacheprovider -rs tests/unit/test_results_agreement_floor.py tests/unit/test_count_records_house.py
16 passed in 7.75s
```

m2_build.sh (WSL; R present, nothing skipped):

```
$ python -m pytest -q -p no:cacheprovider -rs -o "pythonpath=head/src tests" tests/unit/test_build.py -k 'the_build_gives_rule_r11 or results_are_built_by_both_engines'
2 passed, 20 deselected in 10.75s
$ ... -o "pythonpath=old/src tests" ...
2 passed, 20 deselected in 11.19s
$ ... -o "pythonpath=nocounts/src tests" ...
E       assert [None] == [frozenset({'...n', 'M_N_n'})]
1 failed, 1 passed, 20 deselected in 10.88s
$ ... -o "pythonpath=emptycounts/src tests" ...
E       assert [frozenset()] == [frozenset({'...n', 'M_N_n'})]
1 failed, 1 passed, 20 deselected in 10.10s
$ python -m pytest -q -p no:cacheprovider -rs tests/unit/test_build.py
22 passed in 22.73s
```

Probes of results.agreement with invented values (m2_probe.py; the module path is
printed first, so the copy read is the one named):

```
== probes on the checkout's src (ea1996f5)
A count 12 vs 13, scale 2e9, counts given: 1 problems; ... 1 disagree; largest relative difference 7.7e-02
B count 12 vs 13, scale exactly 1e9, counts given: 1 problems; ... 1 disagree; largest relative difference 7.7e-02
C count 73 vs 73.0 beside a mean near zero, counts given: 0 problems; ... 1 near zero ... (largest 3.8e-20 of it)
D count None in both, mean near zero, counts given: 0 problems; ... 1 near zero ... (largest 3.8e-20 of it)
F counts None: n 12 vs 13 at scale 2e9: 1 problems
G count within 1e-9 relative (1e10 vs 1e10+1), counts given: 0 problems; largest relative difference 1.0e-10
== probes on 26c236a5's src
A ...: 0 problems; ... 1 near zero within 1e-09 of the scale of its cell (largest 5.0e-10 of it)
B ...: 0 problems; ... 1 near zero within 1e-09 of the scale of its cell (largest 1.0e-09 of it)
C, D, F, G: as on ea1996f5
```

Rule R11 on the built pilot, read only (m2_pilot.py: the kit's binding, `counts_of`, the
two ARD files of each result set under build/kits/cdiscpilot01/gold/ard, the R-only
methods left out as build.result_checks does; only the lines and counts printed):

```
== python m2_pilot.py src                      (ea1996f5)
common-safety-displays: 3 count operations, 1101 count rows; 0 disagreements; engines: 4238 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
efficacy-adas: 2 count operations, 30 count rows; 0 disagreements; engines: 165 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
efficacy-cibic: 2 count operations, 75 count rows; 0 disagreements; engines: 141 results in both, 0 disagree; largest relative difference 9.7e-16 (allowed 1e-09)
csr-real-4a: 3 count operations, 406 count rows; 0 disagreements; engines: 749 results in both, 0 disagree; largest relative difference 5.0e-13 (allowed 1e-09)
csr-real-4b: 4 count operations, 1686 count rows; 0 disagreements; engines: 3015 results in both, 0 disagree; largest relative difference 2.4e-13 (allowed 1e-09)
csr-real-4c: 2 count operations, 255 count rows; 0 disagreements; engines: 1470 results in both, 0 disagree; largest relative difference 2.1e-16 (allowed 1e-09)
csr-real-4d: 3 count operations, 9183 count rows; 0 disagreements; engines: 18603 results in both, 0 disagree; largest relative difference 7.0e-13 (allowed 1e-09); 1 near zero within 1e-09 of the scale of its cell (largest 3.8e-20 of it)
== python m2_pilot.py m2_src/old/src           (26c236a5)
(the same seven lines, byte for byte)
```

These equal the seven engines lines of the check the report quotes for f852fa32.

M6's facts (Git Bash):

```
$ grep -c "^  - " standard/methods/display.pvalue.yaml
7
$ grep -o '"statement' tests/methods/display_pvalue.json | wc -l; grep -o '"name"' tests/methods/display_pvalue.json | wc -l
24
24
$ git diff --stat 5da260d ea1996f5 -- standard/methods/count.records.yaml
                                   (no output: main's entry, 4 statements)
```

### The first pass's findings

- **M1: fixed and planted.** results.py:762 sets the cell's scale to 0 for a row whose
  operation is in `counts`, so a count is held to the relative rule alone; with
  `counts=None` nothing changes (`counts or ()`, and `_scales` is not called). The test
  test_a_count_off_by_one_in_a_cell_of_scale_1e9_disagrees came in 5e90ee24, fails on
  26c236a5's src and on ea1996f5's src with the line put back, and passes at
  REVIEW_HEAD (runs above). The fix refuses nothing it should not: a count equal in both
  engines as 73 and 73.0, or None in both, still agrees, and the near-zero mean beside it
  is still floored (probes C, D; test_results.py's 4 vs 4.0 case passes); a count within
  1e-9 relative still agrees (probe G); only summary.continuous has a scale, so other
  integer operations in `counts` (count.subjects, the KM counts) are where they were. On
  the built pilot the seven engines lines are the same with and without the fix. PLAN.md
  line 1211 ("a statistic of summary.continuous ... its cell's results that are not
  counts") reads as the fixed code does; no PLAN change is needed. ADR-002's paragraph
  "After the final review" says the rule as the code does.
- **M2: fixed; the plant is real.** ADR-002:274-276 now points to the paragraph below,
  which names the tests correctly: test_results.py:436 and
  test_results_agreement_floor.py:57 and :67 hold the whole line, test_ard.py:299 holds
  its start, test_build.py:324 holds the whole line of the plain toy build (no floor,
  counts given) and test_build.py:370 the whole line with one floored result. The new
  test asserts the counts the build hands results.agreement (`given ==
  [frozenset({"M_AGE_n", "M_N_n"})]`) and, with `counts_of` made to give None in the
  test, that the check fails on the mean with relative difference 1.9e-03. A build that
  gives no counts fails the test (copy `nocounts`: `assert [None] == [...]`), and so does
  one that gives empty counts (copy `emptycounts`), while both of the test's R11 tests
  pass on 26c236a5's src: the report's "M2: none (the build gave the counts)" and "pins
  pass on both commits" hold.
- **M4: done.** test_count_records_house.py:96-98 now cites statements 1 and 4 of main's
  count.records, which say what the comment says (records whose variable is not missing;
  two records of the same value count twice). The entry is unchanged since 5da260d.
- **M6: done.** docs/reports/real-4.md:560-562, under the table, says count.records is
  main's with 4 statements and display.pvalue has 7 statements and 24 cases; both match
  the files (above).

### Findings brought by the fixes

**M2-1 (note)** src/specfirst/machine/results.py:91-92. The comment over `SCALED` still
says that "a result of this method also agrees within RELATIVE times the scale of its
cell". Since M1 a count of that method does not; `agreement`'s docstring (733-738) says it
right. The module docstring of tests/unit/test_results_agreement_floor.py (lines 5-8)
states the rule the same pre-M1 way; its new test's docstring corrects it. Fix: "a result
of this method but a count (`counts_of`)".

**M2-2 (note)** docs/decisions/ADR-002.md:299-306. Two wordings of the new paragraph do
not match the tests exactly. (a) "test_build holds the whole line of a toy build whose
cell of summary.continuous needs the floor": no cell the toy builds needs the floor; the
test changes the rows on their way to results.agreement (a wrapper sets one mean to
real-4d's two values and adds a result of 10.0 to its cell), as its docstring says. (b)
"a count off by one in a cell whose scale is 1e9": the planted case holds a scale of 2e9
(test_results_agreement_floor.py:150-151), as the report's table says, while the test's
name says 1e9. The 1e9 case is floored by 26c236a5's code too (probe B, "largest 1.0e-09
of it"), so no claim is false; the ADR and the test name just do not name the case the
test holds.

### What holds

- The order of R5: the tests of M1 and M2 are in 5e90ee24 (tests only) and unchanged to
  REVIEW_HEAD; the code of M1 is in 68ce6549.
- results.py's diff 26c236a5..ea1996f5 is the M1 line and the docstring only; nothing
  else in agreement, `_scales` or `counts_of` moved.
- build.result_checks is still the only caller that gives counts (build.py:543-545); the
  generator's calls (gate2, gold, kits) give none and keep the relative rule.
- test_build.py's M2 test leaves the module as it found it (monkeypatch), runs only with
  R (`need_r()`), and here ran (22 passed, nothing skipped).
- tests/unit/test_results_agreement_floor.py (13) and test_count_records_house.py (3)
  pass at REVIEW_HEAD; test_build.py 22 passed.

### Verdict

pass. M1 and M2 are fixed as the report and ADR-002 say, each with a planted test that
fails without it (M1 on 26c236a5's code; M2 on a build without counts or with empty
counts); M4 and M6 are done. Two notes (M2-1, M2-2) of wording; no must-fix and no
should-fix finding.

## Verdict

Over the whole package at `ca4e3875`: **pass with conditions.** It is not
ready to merge into main as it stands.

What holds: the 16 tables, both engines and the comparison with their
proofs; every must fix of the first pass is closed (R2 by R's second
pass, C1 to C5 by C's), and the second pass raised none; C2-1 is fixed,
fails closed and is planted; L's fixes hold and are planted; the merges
keep both parts; the gate real-4's pins and the kit's pass on the
checkout; the dry run's logs say what the report says.

Must fix before the merge into main, still open (all from the lead; none
of the passes before it left one open):

- I1: two whole CSR footnotes in gold/events/csr-real-4d.json, printed in
  Out14-6-02, Out14-6-03 and Out14-6-04, against the rule-4 ruling; the
  report's "the scan finds none" is false, since the scan never reads
  gold/events/. Reconcile the ruling with SME-116/128/129's, extend the
  scan, correct Status, the rule-4 section and the state file.
- I2: tests/unit/test_csr_texts_flag.py:22 (`FLAG`, with :82 and :93) is
  the last sentence of footnote 4 of CSR 14-5.01, word for word, and the
  docstring calls it invented. Reword; the public history is the owner's
  call.
- I3: SME-117's bullet of the vital signs (real-4.md:3823-3826) keeps the
  wording on AENTMTFL the report says was corrected.
- I5: `RECOMPUTE_ANALYSES` is 69 and the pilot's result sets hold 214
  analyses, so the check "recompute" of real-3, issue-29 and issue-31
  fails; decide what the recomputation covers (datasets of our own
  included), set the count, measure the review page of issue #31.

Should fix with them: I4 (each record calls its own reading the
Define-XML's; say that its label and its derivation part, in both
records and in SME-117).

Already planned by the package end, not conditions of this review, listed
for the delta review: the merge of main after catalog-4d2; every gate on
a clean clone, with a strict run of all of tests/defects (and, after I5,
real-3, issue-29 and issue-31 among them), which is also the first gate
run of the descriptive check that calls references.checks (I7); R4 at
the merge (the base session's); the delta review; A5; "ready". The notes
(I6, I8 to I12, and the areas' notes the report leaves open) wait.

The areas' own verdicts, as their files give them: R first pass, pass
with conditions; C first pass, fail; L first pass, pass with conditions;
M first pass, pass with conditions; R second pass, pass; C second pass,
pass with conditions (C2-1, since fixed); M second pass, pass.

## Delta review at 85d8c490 (2026-12-20)

Reviewer: a fresh-context agent (R7). Scope: I1 to I5 of the lead review and the tree scan.

Read: the commits `ca4e3875..85d8c490` (865755ea, 30fdba55, 9723de09, 0071556b, 3916bbff,
24e1497d, 4d08264f, 8c5d5ab8, 4a00f9b8, 85d8c490) on the checkout of track/real4 at
85d8c4902806b8d35ecd87d990b21db30f7a1fe3; docs/reports/real-4.review.md (I1 to I5 and the
verdict); the report's Status, its sections "Rule 4: gold's texts against the CSR" and "The lead
review and its fixes"; docs/state/real4.md; the code, tests, records and files the brief names.
The base session's rulings of 2026-12-20 are taken as given; none is re-opened here.

How I worked. The checkout was not changed: `git status --short | wc -l` gave 0 before and
after every run. Scripts lie in a scratch folder outside every checkout (`$D` below) and run
under WSL from the checkout's root after scripts/env.sh, with PYTHONDONTWRITEBYTECODE=1 and
pytest's cache off. A plant is a copy of src/ in `$D`, run as `pytest -o "pythonpath=<copy>/src
tests"` with PYTHONPATH on the copy; the plants of I2 print whether csr was imported from the
copy, and the copy of I5 shows itself by its four failures (the checkout's src/ passes all 20).
Light runs only: no build, check, gate, recompute, view or tests/defects. Their outputs on
4a00f9b8 are judged from the report: after 4a00f9b8, 85d8c490 changes only
docs/reports/real-4.md and docs/state/real4.md, and nothing under src/ changed after 9723de09
(`git diff --name-only 4a00f9b8 85d8c490`; `git diff --name-only 9723de09 85d8c490 -- src | wc
-l` gives 0). Every output was filtered of the lines rule 4's brief bars (a cell key and its
colon; none came). This file quotes no word of the CSR: tables, parts, places and counts only.
Output lines longer than 100 characters are wrapped, the rest of the line indented by four more
spaces. CI on 85d8c490, read by the lead session through `gh api graphql` on the commit's check
suites and cited as given: ci run 50691636648 COMPLETED SUCCESS, reader run 50691636673
COMPLETED SUCCESS. This file, held to the scan before it was handed over:

```
$ python scripts/real4_rule4_scan.py --tree - < <this file>   ($D/d_self.sh)
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
CSR-only runs: 0
```

### I5, the recomputation's scope: fixed

`git show --stat 30fdba55`: one file, tests/unit/test_recompute.py (+61, -1), tests only. Its
four tests are what the ruling asks: the pilot's covered result sets are the three reporting
events and real-4's four are left out (generate.covered_results); a scope that names an event
the kit lacks is refused; a kit the scope does not name is covered whole; compare.py's report
names each event left out, with its number of analyses, after the counts, which hold only the
plan's analyses. 9723de09: `generate.COVERED_EVENTS` names the three events for cdiscpilot01,
`covered_results` raises GenerateError on a name the kit lacks, generate writes "left_out" into
plan.json, README.txt and its output, `run.analysis_numbers` reads the covered events only,
compare.py carries "left_out" into the report and prints a line each after the counts,
`gates.RECOMPUTE_ANALYSES` stays 69 (and its comment, gates.py:1085-1086, still holds), and
standard/BACKLOG.yaml gains i29.recompute-real4. The tests and the record:

```
$ bash $D/d_light.sh   (its parts on I5)
== head and status
85d8c490
0
== backlog problems
[]
== test_recompute
20 passed in 11.24s
$ bash $D/d_i5red.sh   (the tests at HEAD against a copy of src/ whose generate.py, run.py and
                        bundle/compare.py are those of 30fdba55: the fix taken out)
FAILED tests/unit/test_recompute.py::test_the_pilot_recomputes_its_three_reporting_events_only
FAILED tests/unit/test_recompute.py::test_a_scope_that_names_an_event_the_kit_lacks_is_refused
FAILED tests/unit/test_recompute.py::test_a_kit_the_scope_does_not_name_is_covered_whole
FAILED tests/unit/test_recompute.py::test_compare_names_the_events_left_out
4 failed, 16 passed in 11.81s
```

The same four fail as in the report's red run on 865755ea (5811-5824). The counts, by the
generator's own reading of the built ARS files, and the bundle and run that the fix's
recomputation left in build/recompute/cdiscpilot01 (read only; its manifest names the
generator's commit):

```
$ bash $D/d_i5.sh
covered: {'common-safety-displays': 31, 'efficacy-adas': 28, 'efficacy-cibic': 10} sum 69
left out: {'csr-real-4a': 79, 'csr-real-4b': 22, 'csr-real-4c': 11, 'csr-real-4d': 33} sum 145
analysis_numbers: analyses 3 events (keys are not event/analysis)
bundle plan.json: analyses 69 events ['common-safety-displays', 'efficacy-adas', 'efficacy-cibic']
    left_out [('csr-real-4a', 79), ('csr-real-4b', 22), ('csr-real-4c', 11), ('csr-real-4d',
    33)] generator commit 9723de09
README.txt: line of the left-out header [25] lines under it 4
run report.json: counts {'reproduced': 69} left_out [('csr-real-4a', 79), ('csr-real-4b', 22),
    ('csr-real-4c', 11), ('csr-real-4d', 33)]
gates.RECOMPUTE_ANALYSES 69
status after: 0
```

(The line "analysis_numbers" counts the distinct first members of its keys, which are the event
IDs: 3, the covered events; my label for them is wrong, the count is not.) 69 = 31 + 28 + 10 and
145 = 79 + 22 + 11 + 33 agree with the report's recompute output (5842-5851: 69 scripts of 69
analyses, the four left-out lines, reproduced 69) and with the lead's 214 = 69 + 145. The
ruling's other items stand in the report: each left-out event with its count (5843-5851), the
BACKLOG record (problems: none), real-3, issue-29 and issue-31 among the package end's gates
(Status, 157-158; docs/state/real4.md:323-325), the review page measured (5865-5870: 16,092,776
bytes, 0 problems). An observation, not a finding: no unit test covers generate's writing of
"left_out" into plan.json and README.txt (the tests cover covered_results and compare's reading);
the report's run and the bundle above show it.

Verdict: fixed.

### I2, the flag tests: fixed

0071556b rewords `FLAG` of tests/unit/test_csr_texts_flag.py, the sentences built on it, the
negation case of test_csr_texts_flag_unmarked.py and ADR-032's example; 4d08264f makes the
example an invented one. Each case keeps its condition: every target of a `FLAG.replace(...)`
occurs in the new `FLAG`, so no case falls back to `FLAG` itself, and the plants below fail the
cases of their guard. Public history is not rewritten (bdaa9d6c stays on origin), as ruled.

```
$ bash $D/d_light.sh   (its parts on I2)
== flag tests
52 passed in 10.66s
== scan of the I2 files
CSR texts: 2213 of 21 tables; documents: sap 13169 words, dataguide 1996 words, define-adam 3446
    words, define-sdtm 1594 words
files read: 3; runs of 4 words or more shared with a text of the CSR, by area:
  docs: runs 11, also in a kit document 1, in the kit's data 0, the table's number alone 10, CSR
    only 0
CSR-only runs: 0
```

The two test files share no run of 4 words with any CSR text (the area "tests" is not printed);
ADR-032's 11 runs are 10 table numbers and 1 run that stands in a kit document. Below the scan's
floor, against footnote 4 of 14-5.01 (footnotes[3]) alone:

```
$ bash $D/d_i2run.sh
14-5.01 footnotes[3] words 33
tests/unit/test_csr_texts_flag.py lines 151 longest run of a line 3 lines with a run of 3+: [90]
   whole file as one run of words: longest 3
tests/unit/test_csr_texts_flag_unmarked.py lines 272 longest run of a line 3 lines with a run of
    3+: [150]
   whole file as one run of words: longest 3
ADR-032 line 1168 example words 4 longest run with it 1 | the whole line 1
```

(The report counts the example as 7 words, the quoted words and the three after them; the
longest shared run is 1 either way.) Four of the report's six plants, made again, one guard of
csr._display_flag taken out of a copy of src/ at a time. Test names are shortened: P is
test_csr_texts_flag.py::test_a_display_flag_proof_that_does_not_hold_is_a_problem, U is
test_csr_texts_flag_unmarked.py::test_a_flag_that_marks_nothing_does_not_hold_otherwise:

```
$ bash $D/d_plants.sh
== control: 52 passed in 10.44s; csr imported from the copy: True
== negation-taken: 4 failed, 48 passed in 9.90s; csr imported from the copy: True
    P[arguments4-the CSR's last sentence holds a negation]
    P[arguments5-the CSR's last sentence holds a negation]
    P[arguments6-the CSR's last sentence holds a negation]
    U[arguments17-the CSR's last sentence holds a negation]
== fact-besides-taken: 1 failed, 51 passed in 9.36s; csr imported from the copy: True
    P[arguments12-holds a fact besides its number (analysis_set)]
== second-number-taken: 1 failed, 51 passed in 8.71s; csr imported from the copy: True
    P[arguments10-holds one number, not 2]
== relation-taken: 1 failed, 51 passed in 9.06s; csr imported from the copy: True
    P[arguments11-no relation of below]
status after: 0
```

The same cases fail as in the report's plants (5895-5906); its other two plants (flag-number,
flag-text) were not made again.

Verdict: fixed.

### I3, SME-117's bullet of the vital signs: fixed

docs/reports/real-4.md:3823-3846 (the bullet of the vital signs) no longer calls the build's
reading the meaning of the pilot's AENTMTFL: 3916bbff gave it the record's wording, and 8c5d5ab8
the wording of I4 (below). Both bullets of SME-117 (3823-3846, 3847-3854) keep "(Recommended,
pending SME review)". Read at 85d8c490.

Verdict: fixed.

### I4, which half of the Define-XML each record reads: fixed

`git show 8c5d5ab8 -- kits/`: one line changes in each decision file, and the comment of
gold/adam/advseot.yaml (lines 9-12). The two records before and after:

```
$ bash $D/d_i4.sh   (its part on the records: 4d08264f against 8c5d5ab8)
custom:r4c-vs-eot lines 9 9 lines changed [6]
  id custom:r4c-vs-eot custom:r4c-vs-eot keys equal True fields changed ['statement']
  old line == new record with the old statement, dumped as the file does: True True False
  statement ends with the mark: True | words 309 -> 359
custom:r4d-lab-end lines 13 13 lines changed [4]
  id custom:r4d-lab-end custom:r4d-lab-end keys equal True fields changed ['statement']
  old line == new record with the old statement, dumped as the file does: True True False
  statement ends with the mark: True | words 164 -> 198
```

(The three booleans are three ways of dumping: `separators=(", ", ": ")`, the default, and the
compact one; the first two are the same, the file's.) Only `statement` changed, and every other
field and the line's serialization are held. The part of d_i4.sh on define-adam read the wrong
attributes (Define-XML 1.0 keeps the label in `def:Label` and the comment in `Comment`) and gave
nothing; d_i4b.sh reads them:

```
$ bash $D/d_i4b.sh
ADLBC.AENTMTFL comment words 40
ADLBC.AENTMTFL label words 5
ADLBH.AENTMTFL comment words 40
ADLBH.AENTMTFL label words 5
ADLBC and ADLBH comments equal: False
comment sentences (split at . or ;): 1 [40]
custom:r4c-vs-eot citations[4] words 10 anchor ADLBC.AENTMTFL whole quote in ['ADLBC.AENTMTFL
    comment'] | comment sentences it covers or lies in: [0]
custom:r4d-lab-end citations[3] words 40 anchor ADLBC.AENTMTFL whole quote in ['ADLBC.AENTMTFL
    comment'] | comment sentences it covers or lies in: [0]
r4c quote starts at word 0 of 40
ADLBC vs ADLBH comment: words differing at positions [6]
```

So custom:r4c-vs-eot cites the opening 10 words of the 40-word comment and custom:r4d-lab-end
the whole comment; neither cites the 5-word label. The fix's account (the comment opens with a
description and then gives a rule; neither record cites the label; real-4.md:5924-5934) is
right, and it corrects the lead's I4, which took the 10 words for the label. The texts agree with
each other: custom:r4c-vs-eot (the build reads the description; the rule flags Visit 12 whatever
its value; the pilot's laboratory records follow the rule), custom:r4d-lab-end (the SAP's 8.3,
template 15's footnote and the description read as Week 20; the rule, which the reference ADLBC
and ADLBH follow; custom:r4c-vs-eot reads the description), SME-117's two bullets (3834-3838,
3847-3854) and advseot.yaml:9-12 say the same, each record and bullet with the mark. Grids and
pages unchanged: the report's 104 hashes on 4a00f9b8 (6083-6084). What the fix left in older
sections of the report is D1.

Verdict: fixed.

### I1, two footnotes of the CSR in gold: fixed as ruled (recorded, not reworded)

The two footnotes, by the scan's word rule, against the parsed CSR and the built grids, and the
facts `accepted.facts` reads in them (keys and counts only):

```
$ bash $D/d_i1.sh
Fn_LB_Pct words 31
   equal to CSR 14-6.02 footnotes [0]
   equal to CSR 14-6.03 footnotes [0]
   equal to CSR 14-6.04 footnotes []
   printed whole in Out14-6-02 True
   printed whole in Out14-6-03 True
   printed whole in Out14-6-04 False
   facts held: ['mark', 'marker', 'negation'] | quoted facts held: []
Fn_LB_Shift words 21
   equal to CSR 14-6.02 footnotes []
   equal to CSR 14-6.03 footnotes []
   equal to CSR 14-6.04 footnotes [0]
   printed whole in Out14-6-02 False
   printed whole in Out14-6-03 False
   printed whole in Out14-6-04 True
   facts held: ['marker', 'negation'] | quoted facts held: []
```

This agrees with the I1 subsection (5942-5967): which footnote of which table each is, where
the build prints it, the facts each holds, and that neither holds a fact of csr.QUOTED_FACTS
(what footnote_reworded could hold). The tree scan gives the longest part of each in a kit
document as 9 and 4 words (csr-real-4d.json:4830 and 4826, below), as fn_docs.py does in the
report (5950-5951). Not checked here: the bullets on the notes of SAP templates 16 to 18 (pages,
word counts, verdicts), for which the report shows no command or output (D2).

The records: Status (148-158), the I1 subsection (5940-5979), docs/state/real4.md:315-320 and
BACKLOG i43.text-the-csr-lacks (standard/BACKLOG.yaml:701-704) each say that the two stay as the
CSR prints them, the one exception to rule 4's line for gold, with the owner's say before the
merge into main; they name them by ID and output; the report gives the counts; "their agreement
with the CSR proves nothing about the reproduction" stands in the I1 subsection (5971-5973) and
in the BACKLOG reason; no proof kind is added (4a00f9b8 changes only standard/BACKLOG.yaml, and
nothing under src/ changed for I1); SME-128 keeps its ruling (5784). No passage of either
footnote is in them:

```
$ bash $D/d_i1runs.sh   (the longest run each footnote shares with each place, whole)
report Status (lines 137-158): 22 lines; longest run with Fn_LB_Pct 2, with Fn_LB_Shift 1
report, section 'The lead review and its fixes' (to the end): 382 lines; longest run with
    Fn_LB_Pct 2, with Fn_LB_Shift 2
state file lines 300-330: 31 lines; longest run with Fn_LB_Pct 1, with Fn_LB_Shift 1
BACKLOG i43.text-the-csr-lacks: 1 lines; longest run with Fn_LB_Pct 3, with Fn_LB_Shift 2
lessons 267-268: 2 lines; longest run with Fn_LB_Pct 2, with Fn_LB_Shift 1
```

The old claims are qualified, not left false: the rule-4 paragraph says what the scan read and
points to I1 (5729-5735); Status speaks of "the scan of gold's decision records and layouts"
(145-147); the state file the same (306-307). What is left of the old words is the I1
subsection's own account of them:

```
$ grep -n -i "finds none\|finds no passage\|no passage of the CSR alone" docs/reports/real-4.md
    docs/state/real4.md standard/BACKLOG.yaml | cut -c1-90
docs/reports/real-4.md:5976:found no passage of the CSR alone in gold. That held for what
standard/BACKLOG.yaml:682:     reason: "ADR-038, second amendment, item 5: a CLI run of ar
```

(BACKLOG.yaml:682 is a record of ADR-038 that matches "finds none" in another sense.)

Verdict: fixed, as ruled; the owner's say on the exception stands before the merge into main.

### The tree scan: holds

24e1497d adds `--tree`: every file git tracks, none under a folder named reference, that holds
no NUL byte, read as one run of words a file, against the parsed texts of the 21 tables with a
reference. The whole tree at 85d8c490, then the lines 85d8c490 adds, the lines and the commit
messages of `ca4e3875..85d8c490`:

```
$ bash $D/d_tree.sh
start 2026-12-21T00:15:52Z at 85d8c490
CSR texts: 2213 of 21 tables; documents: sap 13169 words, dataguide 1996 words, define-adam 3446
    words, define-sdtm 1594 words
files read: 2202; runs of 4 words or more shared with a text of the CSR, by area:
  (nine lines, set as a table below)
CSR-only runs: 230
  (230 places)
scan exit 0 at 2026-12-21T00:16:24Z
== lines 85d8c490 adds
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
CSR-only runs: 0
== lines ca4e3875..85d8c490 adds
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
  standard input: runs 11, also in a kit document 9, in the kit's data 0, the table's number
    alone 2, CSR only 0
CSR-only runs: 0
== commit messages ca4e3875..85d8c490
files read: 1; runs of 4 words or more shared with a text of the CSR, by area:
CSR-only runs: 0
status after: 0
```

The nine area lines (columns: runs; also in a kit document; in the kit's data; the table's
number alone; CSR only), each equal to the report's on 4a00f9b8 (5996-6004):

```
.github       1     1  0    0   0
docs       1401   686  0  655  60
evidence      7     1  0    6   0
kits        850   444  0  349  57
skills       70    58  0   10   2
src        1882  1755  0   61  66
standard    835   673  0  139  23
tests       133    83  5   26  19
top level    47    35  0    9   3
```

The lines 85d8c490 adds share no run of 4 words with a CSR text at all. The sorting, each place
against the lines `git diff -U0 5da260d HEAD` adds (5da260d is the merge base with origin/main):

```
$ bash $D/d_sort.sh
places parsed: 230
on lines 5da260d..HEAD adds: 66 | on lines from before: 164
  (the 66 places by file and line: the report's list, place for place)
from before, by folder: {'PLAN.md': 3, 'docs/decisions': 2, 'docs/reports': 9, 'docs/reports
    (gate logs)': 46, 'docs/state': 1, 'kits/cdiscpilot01': 6, 'skills/tfl-demographics': 2,
    'src/specfirst': 65, 'standard/catalog@1': 3, 'standard/catalog@2': 6, 'standard/catalog@3':
    6, 'standard/catalog@4': 5, 'standard/houses': 3, 'tests/unit': 7}
from before, printed by the build: 78
gate-log places: 46 files 25 tables/parts [(('14-5.01', 'footnotes[0]', 4), 46)]
```

The 66 are the report's (6018-6022), and the 164 by folder are the report's (6023). Each place
sorted "stays" is of a kind the ruling keeps:

- I1's two, csr-real-4d.json 4826 and 4830: the exception.
- The 48 labels: every one "printed by the build"; the parts are column labels and spanners,
  stubs and row labels of 14-1.03, 14-5.01, 14-6.01, 14-7.01 and 14-7.04, the parts the
  comparison holds. The three of csr-real-4d.json are names of groups printed as row labels of
  14-6.01. The two of gold/exceptions/csr-real-4b.yaml (5270, 5274) are the `proof` fields of the
  `rows` entries of Out14-5-01 and Out14-5-02 (S2's descending_in_column), which name a column by
  the label gold prints (read by YAML key only).
- Fn_DEM_1, csr-real-4a.json 4450: 5 words, 4 of them in a kit document.
- The 6 test places are code: lists of expected labels (test_real4_real-4b.py 112, 323;
  test_real4_real-4d.py 66, 76), an assertion on printed labels (test_real4_real-4d.py 308) and a
  plant that sets a proof's column (test_real4_real-4b.py 378) (read with strings masked).
- The 9 page-header places, by the scan's own run finding:

```
$ bash $D/d_kinds.sh   (its part on the page form; the pattern of the generic page-header form,
                        two numbers, is written here as <the page-header pattern>)
page form? docs/decisions/ADR-044.md:385: 4 words; matches <the page-header pattern>: True
page form? docs/decisions/ADR-044.md:392: 4 words; matches <the page-header pattern>: True
page form? src/specfirst/machine/csrparse.py:796: 4 words; matches <the page-header pattern>: True
page form? tests/unit/test_csr_wide.py:178: 4 words; matches <the page-header pattern>: True
page form? tests/unit/test_csr_wide.py:235: 4 words; matches <the page-header pattern>: True
page form? tests/unit/test_csr_wide.py:340: 4 words; matches <the page-header pattern>: True
page form? tests/unit/test_csr_wide.py:340: 4 words; matches <the page-header pattern>: True
page form? tests/unit/test_csr_wide.py:440: 4 words; matches <the page-header pattern>: True
page form? tests/unit/test_csr_wide.py:504: 4 words; matches <the page-header pattern>: True
```

Nothing the ruling says to reword is left among the 66: no place on added lines stands in
docs/reports, and those in docs, code and tests are the page form or pins of printed labels. The
46 gate-log places are one run of 4 words in 25 logs:

```
$ bash $D/d_kinds.sh   (its part on the gate logs)
gate logs: 380 files; shared runs 700; of them within an ae.teae.start alternative ID 0; CSR only
    46, of them within such an ID 0
distinct CSR-only runs in the gate logs: 1
$ bash $D/d_logrun.sh   (the run against what a log line prints: "ae.teae.start = <ID>")
RESULT run words 4 | within the alternative ID alone: False | within 'ae.teae.start' + the ID: True
```

So the run is the last word of the entry's name and the first words of the alternative ID the
logs print after it, in planted-defect and migration lines (read with words masked); the
report's "the ID of an alternative of the catalog entry ae.teae.start" is that, loosely put.
They are counted and stay, as ruled. Scope: the scan holds a file against the parsed texts of
the 21 tables with a reference, not other pages of the CSR; the report says so (5985-5986), so
its CSR-only counts are bounded to those texts.

Verdict: holds.

### New findings

None must be fixed.

- D1, note (should fix, text only): docs/reports/real-4.md:5175-5178 and 5185-5188. The E28
  paragraph says "The point now says the meaning the Define-XML gives the flag", and the section
  "The wording of custom:r4c-vs-eot" says the record "cites its label". After 8c5d5ab8 the point
  says otherwise, and the record never cited the label (d_i4b.sh above: its define-adam citation
  is the opening 10 words of the comment). The I3/I4 subsection (5924-5938) says so and keeps
  the section "as the record of its day", but neither old place points to it, unlike the rule-4
  paragraph (5732-5735), which got a pointer for I1. A reader meets a present-tense claim that is
  now false and a false one about the citation. One parenthesis in each, as for rule 4.
- D2, note (R8): four claims of 85d8c490's section show no command or output. (a) The scan's
  block (6005-6012) prints "CSR-only runs: 230" and then 6 places, taken from the middle of the
  list (places 181 to 186 of my run, equal word for word), with no mark of the cut. (b) The
  sorting into 66 and 164 and the counts by folder (6017-6023) show no command. (c) The I1
  bullets on the notes of SAP templates 16 to 18 (5954-5967; "counts from accepted.facts,
  accepted.verdict and csr.QUOTED_FACTS") show none. (d) I3/I4's "the edit's script held every
  other field of every record and the serialization of every line" (5935-5936) shows none. (a),
  (b) and (d) are reproduced above and hold; (c) I did not check beyond the footnotes' own facts.
  A line under (a) such as "(224 places not shown; sorted below)" and the commands of (b) to (d)
  would do.
- D3, note: docs/lessons.md:273 (lesson 267) says gold/events/ is "where two whole footnotes of
  the CSR stood"; they still stand there, as the ruled exception. docs/state/real4.md:320-322
  names the kinds of the 66 places as "labels gold prints, their pins, the page form, I1's two",
  which leaves out Fn_DEM_1 (48 + 6 + 9 + 2 = 65).
- D4, note: standard/BACKLOG.yaml:701-704, i43.text-the-csr-lacks keeps `for: "an SME's answer
  to SME-116, SME-128 or SME-129"`, while its reason now also holds I1's two footnotes, which
  wait for the owner's say and, for words of our own, an amendment of ADR-032 and accepted@2
  (real-4.md:5781-5784). The record does not name that wait where `for` is read.
- D5, note: the recomputation's scope is not said where its use is described: CLAUDE.md's line
  on `specfirst recompute <kit>` and src/specfirst/cli.py:182-183 still say one script per
  analysis of a built kit, and the module docstring of src/specfirst/recompute/generate.py
  (lines 8-9) lists plan.json without "left_out". CLAUDE.md is the base session's at the merge.

### Verdict

pass. The fixes of I1 to I5 do what the lead review's findings and the base session's rulings
ask: I5's tests fail without the fix and pass with it, and its counts (69 covered, 145 left out)
agree with the report's output; I2's files hold no run of the CSR and each guard's plant still
fails its cases; I3 and I4 change text only and the records, SME-117 and advseot.yaml agree; I1
is recorded as the ruled exception, without the footnotes' words, and the old claims are
qualified; the tree scan's counts and sorting are reproduced place for place, and the lines
85d8c490 adds hold no CSR-only run. D1 to D5 are notes; D1 is worth folding into the next edit
of the report. The package may go on to the merge of main after catalog-4d2 and the package end
(every gate on a clean clone, real-3, issue-29 and issue-31 among them, a strict run of all of
tests/defects, A5, "ready"). The owner's say on I1 stands before the merge into main, and the
owner's call on the public history of I2 (bdaa9d6c) stays open.

## Final review at 53edd58f (2026-12-21)

Reviewer: a fresh-context agent (R7), working read-only. Scope: `03cc5057..53edd58f` on track/real4, questions A to I of the brief.

Read: the first-parent commits 03cc5057, 07ddf8ae, c6f2778b, 28dd692d, cf41dd14, 93af9f73 and 53edd58f at 53edd58f, plus `git show --cc 28dd692d`. For the eight files both sides changed, and for the four conflicted files, I read each side's diff against the merge. Code: build.py's comparison code (`csr_comparison`, `csr_against`, `display_problems`, the stamp at build.py:282), `csr.compare`, and every caller of `csr_against` in src and tests. Tests: tests/defects D18, test_arm_map.py, test_pilot_v4.py, test_reviewlist.py, test_count_records_house.py, tests/r_engine.py and test_r_guard.py. Also gates.py (P1 and the pilot builds), scripts/real4_rule4_scan.py, the report's sections from 03cc5057 on, its Status, its SME list, E28 and "The wording of custom:r4c-vs-eot". Also docs/state/real4.md, docs/lessons.md, the part reports' lesson headings, the delta review, the two end-of-treatment records, and the numbering lines of docs/state/sme-review.md.

How I worked: `git status --short | wc -l` gave 0 before and after every run. Scripts ran under WSL from a scratch folder outside every checkout (`$D`), with scripts/env.sh, PYTHONDONTWRITEBYTECODE=1 and pytest's cache off. I ran light tests only. Outputs are filtered of the lines rule 4 bars; none came. This review quotes no word of the CSR. Some lines of output below are joined; the values are as printed.

```
$ bash $D/run1.sh
53edd58f / status 0
lessons: 276 rows, numbered 1 to 276
lessons: 276 rows, numbered 1 to 276, and none of the new ones is on origin/main
(test_lessons.py, test_arm_map.py) 25 passed in 6.08s
(SPECFIRST_STRICT=1: test_r_guard.py, test_count_records_house.py) 6 passed in 22.27s
status after: 0
```

### What holds

- **A, the conflicts:** each of the four keeps both sides.
  - Nothing is lost. The six files that merged by themselves are CHANGELOG.md, PLAN.md, kit.yaml, cli.py, test_methods.py and test_build.py. For each, a side's diff equals the merge's diff against the other parent, hunk bodies compared. gates.py and test_kit.py differ only by the merge's own hunks: `P1_COMMAND` and the pin of `kit.standard`. build.py, test_defects.py and BACKLOG.yaml differ only in their conflict hunks. Each of main's 8 new BACKLOG records and each of real-4's 3 stands once in the merge.
  - `csr_against(..., signed, order, pages, kit_cells, arms=())` (build.py:761-770). Every caller lines up:
    - `csr_comparison` passes all 14 arguments by position (build.py:724-726).
    - test_defects.py:1213 and 2178 pass `arms=` by keyword.
    - test_csr_rows_order passes `order=`, test_csr_texts_quoted passes `texts=` and `pages=`, test_csr_texts_flag_unmarked passes `kit_cells=`.
    - The four part tests pass up to 12 arguments by position (`order` and `pages` in places 11 and 12).
    - test_arm_map passes `arms=`.
  - `arms` reaches `csr.compare` (build.py:794-795).
  - The stamp: `csr.compare` leaves it out (csr.py:1187-1193), `grid.compare_reference` too (grid.py:1045), and the second engine's grid drops it on both sides (build.py:680-685). The stamp is written only into `display.grid` and its page (build.py:281-286), so the shells carry none, and the page check compares the stamped grid with its own stamped page.
- **B, catalog-4d2's changes:** they hold.

```
$ bash $D/run1.sh   (its part checks.py: IDs and counts only)
kit.yaml decisions: efficacy, safety, csr-real-4a, csr-real-4b, csr-real-4c, csr-real-4d
PILOT_UNCONFIRMED entries: 126 distinct: 126 rules: 1
csr-real-4a..4d: records 15, 13, 9, 13; with review 0; all custom:
real-4 names: 50 distinct 50; not pinned: [] | pinned others: 75, all of safety/efficacy
custom:cm-concomitant-records is in gold/decisions/csr-real-4b.jsonl
safety[0]: trt.planned.source mod-treatment, no review | safety[1]: trt.actual.source
    mod-treatment, no review, pinned: True | planted name collides with a record: False
SME list (real-4.md 3742-3929): backticked tokens 9; of them safety/efficacy IDs: []
```

  - D18's plants take the same two records as before (test_defects.py:2677, 2691-2693). Reading every file is needed for the screen to equal the manifest's 126.
  - The stubs of test_arm_map stay honest:
    - `against` (:72) takes the 14 parameters by position, so an arm map that is missing or shifted still fails its assertion.
    - `references.read` (:66) is the call real-4's `csr_comparison` makes.
    - `documents=[]` (:79) only feeds `document_pages`.
    - The `**__` on `judge_texts` (:40) stubs a no-op.
  - test_pilot_v4.py:112 and test_reviewlist.py's pins (130 items, 125 records, 97 unnamed) follow from the counts above.
  - Every build of the pilot passes the flag: gates `_p1` and `_build_pilot` (via `_allowing`), the rebuild, and the fixtures of tests/defects and tests/recompute. The real-4 part tests build nothing.
- **C, lessons:** they hold except for F1, F2 and F9.
  - Main's 240 to 246 come first, then real-4's 247 to 275. Lesson 273's cross-reference reads 257 and 260, which is right.
  - The part reports' headings read 248-254, 256-259, 261-267 and 268-273.
  - The state file and the Status lines follow.
  - `git grep` finds no lesson number from 240 to 279 in src, tests, scripts, kits, standard or docs/decisions.
- **D, SME-145:** consistent in the SME list, at real-4.md 3742, 3821-3825 and 3880, and at docs/state/real4.md:282 and :336.
  - real-4c.md keeps SME-120 at :495 and :530. Its only change is the lesson heading.
  - real-4.review.md is unchanged.
  - No kit file names SME-120.
  - i32.engine-floor-generator is open, and that is right: the generator's calls of `results.agreement` (gate2.py, gold.py, kits.py) still give no counts. Its reason still says catalog-4d2 "lands on main" in the future tense; wording only.
- **E, `--since`:** right on a clean tree (but see F3). The summary line is the one `tree()` prints, and the report marks its cut.
- **F, D1 to D5:** met as the delta review asked. I ran the lead session's helper i1_routes.py, and a field check of 8c5d5ab8 written like i4_fields.py. Their outputs equal the report's blocks at 6191-6205 and 6221-6224 line for line.
- **G, SME-117:** each record says which half of the Define-XML's comment on AENTMTFL it reads. custom:r4c-vs-eot reads the opening description. custom:r4d-lab-end reads the rule that follows it, which the reference follows.
  - SME-117's bullets, E28 and the wording section agree with the records, and both bullets say where the two readings part.
  - The counts agree: 79, 52 and 15 rows with or without a value give 2, 2 and 0 rows that differ, out of 27, 27 and 6.
  - See F8.
- **H, the R guard:** `r_engine.need()` (test_count_records_house.py:109) is main's guard. It returns where the library loads, and the strict run above passes with no skip.
  - test_recompute.py:28 and test_recompute_survival.py:28 skip on `shutil.which("Rscript")` alone, but they run standalone recompute scripts that use base R and survival, not the engine. They predate the merge base (694709b9, 8ee14f0d).
  - Every test file that calls `rengine.run` imports r_engine.
  - The claim not to rerun the suite is fair. 53edd58f changes one guard plus docs, and the only reader of the changed docs is the lessons check, which passes above.
- **I, rule 4:** no CSR text and no fragment of either footnote is in what the commits add.

```
$ bash $D/run2.sh   (scan --tree - of: lines 03cc5057..c6f2778b adds; the merge's own `++`
                     lines; every line --cc shows added to either parent; lines
                     28dd692d..53edd58f adds; the first-parent messages)
each: files read: 1; ...; CSR-only runs: 0   (no area line: no shared run of 4 words)
the 17 files the commits touch, whole: CSR-only runs: 0
$ bash $D/run3.sh   (longest run of words each footnote shares; numbers only)
{'Fn_LB_Pct': 31, 'Fn_LB_Shift': 21}; in each of the four inputs: 2, 2
```

  R10: across the 246 files the commits add or change, and their messages, `LC_ALL=C grep '[^[:print:][:space:]]'` flags 0.

### Findings

None is must-fix.

- **F1, should fix (text).** docs/reports/real-4.md:164 (Status) says the work's lessons are "247 to 275". The subsection "The strict runs before the push" (6448-6555) never names lesson 276, the one 53edd58f adds. Lesson 276 points to that subsection, and docs/state/real4.md:334 says "247 to 276". Evidence: `grep -n 276 docs/reports/real-4.md` hits only 1174, an unrelated number. The Status also has no line for the strict runs or the fix of the guard.
- **F2, should fix (text).** real-4.md:6326-6327 says a lesson from 240 to 268 named in a section dated before 2026-12-21 is "that number plus 7 now". That rule holds only from "The merge of main 5da260d (2026-12-16)" on. The sections dated 2026-12-15 used the numbers from before that merge:
  - 3126 and 3129 (in "The merges of main eb99e42 and 3096574") name lesson 242.
  - 3544 (in "The merge of real-4b and the full make test") names lesson 243.
  - real-4b.md:362 names lesson 242.

  All four mean the lesson on the pins of test_kit.py, which is row 255 now. The rule sends readers to 249 and 250. The rule needs a bound.
- **F3, note.** scripts/real4_rule4_scan.py:147-151 runs `git diff -U0 REV..HEAD`, while :195 reads the working tree. With uncommitted edits, line numbers can shift. The report's run was on such a tree (real-4.md:6174, "7 changed"). Its split (66 and 164, by folder) equals the delta review's on a clean tree, so the printed result holds. Two suggestions: diff against the working tree (`git diff -U0 REV -- FILE`), and say in the docstring that after the merge `--since 5da260d` also marks main's lines. The package's own lines are now `--since f5ccd41f`.
- **F4, note.** The docstring at scripts/real4_rule4_scan.py:23 still says "after `specfirst build cdiscpilot01`". Over catalog@4 that build refuses without `--allow-proposed` (gates.py:33; the report's own build).
- **F5, note (R8).** Four places in the new report text:
  - 6477-6479 shows 2 FAILED lines under "3 failed" with no mark of a cut.
  - 6436-6439, the `diff` of the 335 verdict lines, shows no command.
  - 6358 ("No kit file names SME-120") and 6360-6362 (no backticked record of safety.jsonl or efficacy.jsonl in the SME list) show no command. I verified both above, and both are true.
  - After lesson 276, the block at 6540-6550 has no lessons check. It passes above.
- **F6, note.** The part tests (test_real4_real-4a.py:250, -4b.py:568, -4c.py:757, -4d.py:742) call `csr_against` without `arms`, while the check passes `arm_map(kit)`. On the pilot the map changes no verdict: the report's 335 verdict lines are equal before the merge, when real-4's check gave no map, and after it. Still, the tests' "as the check does" (for example test_real4_real-4b.py:495) no longer holds for the map.
- **F7, note (for the base session).** docs/state/sme-review.md:48-51, on main, keeps SME-120 to SME-129 as gen-rest's second block and says "SME-121 to SME-129 are not used". real-4.md:6359 says "SME-121 to SME-129 stay real-4d's" without naming that reservation. The ruling of 2026-12-21 moved SME-120 alone. At the merge into main, either that line changes or real-4d's nine numbers move.
- **F8, note.** SME-117's laboratory bullet (real-4.md:3859-3866) and custom:r4d-lab-end (csr-real-4d.jsonl:4) carry "(Recommended, pending SME review)" but no sentence that names the recommended reading. The vital-signs bullet ("Recommended: the build's reading", from 3855) and custom:r4c-vs-eot ("Recommended: the build's value") have one. An SME can still choose between the two readings.
- **F9, note.** Lesson 276 is numbered right. Two points of its wording:
  - It says "only the strict unit suite found it". But test_r_guard.py:79 is a grep and fails in any run of the suite, strict or not; what found it was the first whole run.
  - "2 h 42 min later" is the suite's length (08:02:20 to 10:50:17), not the time since the light set, which ended at 07:40:51.
- **F10, note (for the base session).** docs/decisions/ADR-030.md:354-357 (main's) says D18 holds "75 records and 1 provisional rule". After the merge the count is 125 and 1, as D18's docstring and comment say.

### Not checked

- Heavy runs: no build, check, gate, tests/defects, strict suite or full-tree scan.
- Light tests I did not run: test_pilot_v4, test_reviewlist, test_gates, test_kit and the part tests.
- stampblind.py and the 335-line diff, which are not available to me.
- Whether every engine call is preceded by `need()`; I checked imports per file only.
- CI on 53edd58f.
- Main's own changes beyond the files both sides touched.

### Verdict

pass with conditions.

- The conflict resolutions keep both sides, the stamp is left out wherever grids are compared, D18's pin and the plants are sound, the R guard is right, and the commits add no CSR text.
- Conditions: F1 and F2, both text in docs/reports/real-4.md. Neither changes code, so no gate needs to run again.
- The notes are the lead's to take or leave. F7 and F10 are for the base session at the merge into main.
