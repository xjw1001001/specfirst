# Issue #43: review (rule R7)

- Package: issue #43 of `xjw1001001/specfirst` (the whole delivered output
  is compared: a closed catalogue of accepted text differences, the header
  rule, footnotes and population lines compared, completeness of the
  parsed reference); ADR-032, decisions 1 to 5; track real
- Commits reviewed: `34eda90` (the work) and `52548be` (the reports),
  against `ba9e1bb` (`main` at the start). `git diff --stat ba9e1bb
  52548be`: 37 files, 4561 insertions, 185 deletions. `git diff --stat
  34eda90 52548be` names docs/reports/issue-43.md and
  docs/reports/issue-39.md only, so the code the pilot was checked with at
  `34eda90` is the code of `52548be`. Issue #39 is reviewer B's; it is
  touched here only where #43 rests on it.
- Reviewer: a fresh context (reviewer A of the brief)
- Date: 2026-12-07

## What I read

CLAUDE.md; PLAN.md sections 2 and 4.8 and the diff of PLAN.md; ADR-032 in
full, with "The owner's answers"; ADR-020 decisions 1, 3 and 4 as they
bear on standard/versions.yaml; issue #43 (`gh issue view 43 --repo
xjw1001001/specfirst`, read only); docs/reports/issue-43.md. Line by line:
src/specfirst/machine/accepted.py; standard/accepted@1/accepted.yaml;
src/specfirst/machine/csrparse.py; src/specfirst/machine/csr.py (`Text`,
`Comparison`, `compare`, `population_of`, `text_sha256`,
`load_text_exceptions`, `_display_only`, `judge_texts`); the diff of
src/specfirst/machine/build.py (`csr_comparison`, `csr_against`,
`display_checks`); the gate issue-43 in src/specfirst/gates.py (`TEXTS`,
`_accepted`, `_texts`, `_completeness`); the diff of
src/specfirst/compile/versions.py; the `texts` section of
kits/cdiscpilot01/gold/exceptions.yaml; the footnotes of
gold/events/efficacy-adas.json and efficacy-cibic.json; the record
`custom:eff-cmh`; D15 and D16 of tests/defects/test_defects.py; the parts
of tests/unit/test_accepted.py, test_csrparse.py, test_csr_texts.py and
test_versions.py that hold the proof, the completeness check and the
freeze; build/refcheck.check.log (the check of `34eda90`). I read the five
parsed CSR grids the check wrote (build/csr/cdiscpilot01/, ignored by git)
to judge the verdicts. No CSR footnote is quoted in this file (rule 4). I
never listed or opened a folder named `reference`: the CSR pages reach me
only through specfirst's own code and the grids it wrote.

SHA-256 at `52548be` (LF) of the files my findings quote:

```text
b9988a970c9a2f47ed7162deba35119d77f71463151fa99ddb6079d0e32af6ed  src/specfirst/machine/accepted.py
3065235810073695c1b39cf6f0eb3e5ad555ae187883cf57db084c572468b4db  src/specfirst/machine/csr.py
86eb4387f74474018c58278b76d21c686ce4d21c58a131d5d6901f089f66d84e  src/specfirst/machine/csrparse.py
c4a5bc33ad636e8da61c57b9276b2b3a1c662d2378b3d1997b8634e3b33cea7d  src/specfirst/machine/build.py
c9a442845ffa9256f0e6e95fb4816ee70c89dd6c11261e8a6fe6e3e77d556ab8  standard/accepted@1/accepted.yaml
128189ce4260c50123b9fa2528b995c0ce6dc870eaacbf525bb50a5ba98c37ee  standard/versions.yaml
d9b901e8b696d5e9083877ca46238433e0cdb94842493a3a3aa79e28799f4290  kits/cdiscpilot01/gold/exceptions.yaml
9bd4cd46fdde689ac39c858c4d83939a3e0f29e3b03d049b55abe4a7f5d426ae  kits/cdiscpilot01/gold/events/efficacy-adas.json
ebb5d5418a33a21b4c1a37caf545e78515571a517ebec834cfe80cad889a5699  kits/cdiscpilot01/gold/events/efficacy-cibic.json
a5ffc8ca2ea40fb487cc9d3d010ee64c3fae52d29a855b380a6732e036cc7b53  kits/cdiscpilot01/README.md
710ba61652191ae9259ca1ecc00d5d11de385adc1d2662d5ddd27ad4790b3476  PLAN.md
5ea5a813dfb13cf82eb121a309a0b0a19ac06687c0fbd5182a42809b8ae18d3f  docs/decisions/ADR-032.md
5e83cb6293fbb0529fe0d92f2120400bba761f24c99589bb2e6f41302bdcd813  docs/reports/issue-43.md
65f4ed7f99c1f84ba86e16448b565ebb6092e29f02ecedfc538bd63b649ec7b5  src/specfirst/gates.py
0b86401b34405447384a4aef47b925050efec073441d338010f732d12736132b  tests/defects/test_defects.py
```

## What I ran

Python ran under WSL (Ubuntu-24.04, root), each script starting `cd
/mnt/d/trial_work/specfirst-real && . scripts/env.sh`. The scripts lie in
a scratch folder outside the worktree and write nothing; every defect was
planted in memory, never in a file of the worktree. I never ran `eval
"$(python -m specfirst.paths)"`, and `env | grep '^GIT_'` after
`. scripts/env.sh` prints nothing, so no test of mine could reach a real
git folder. Runs 1 to 9 are small reads (no build, test suite or gate)
and took no lock; run 10 is the one test run, under the shared lock.

Run 1, the environment:

```text
$ which python; python -c "import specfirst; print(specfirst.__file__)"; pdftotext -v
/root/.local/share/specfirst/venv-specfirst-real-17298088/bin/python
/mnt/d/trial_work/specfirst-real/src/specfirst/__init__.py
pdftotext version 24.02.0
$ env | grep '^GIT_' || echo "(none)"
(none)
```

Run 2, scope (Windows git in the worktree):

```text
$ for p in standard/schemas standard/methods standard/catalog@1 standard/catalog@2 standard/catalog@3 \
    standard/houses/open-default@1 standard/houses/open-default@2 standard/houses/open-default@3; do
    echo "$p $(git rev-parse ba9e1bb:$p) $(git rev-parse 52548be:$p)"; done
standard/schemas 5103b93b83506129dea76cbc9bd7ec1b266b5239 5103b93b83506129dea76cbc9bd7ec1b266b5239
standard/methods 795292bddccea2b814ae381414b244434be93895 795292bddccea2b814ae381414b244434be93895
standard/catalog@1 a25d42c08d37352131b9320a62c7fa2ce266cb9b a25d42c08d37352131b9320a62c7fa2ce266cb9b
standard/catalog@2 1a3dcc6575849a57f47257b8daaf5eb30d995be9 1a3dcc6575849a57f47257b8daaf5eb30d995be9
standard/catalog@3 4e3a7bd1e61b2d0646d93b49d08093b985891832 4e3a7bd1e61b2d0646d93b49d08093b985891832
standard/houses/open-default@1 7ac0f4fc4d76333817b6e3edf21e156afec38ef4 7ac0f4fc4d76333817b6e3edf21e156afec38ef4
standard/houses/open-default@2 550cb664b4d64a304f9d14bbd995379d16602601 550cb664b4d64a304f9d14bbd995379d16602601
standard/houses/open-default@3 c2f4f54558cf046792a3297e5f281f36360153bf c2f4f54558cf046792a3297e5f281f36360153bf
$ git rev-parse 34eda90:standard/accepted@1 52548be:standard/accepted@1
9da4c739c0263deb601116626f8f25bc569ce599
9da4c739c0263deb601116626f8f25bc569ce599
$ git diff -U0 ba9e1bb 52548be -- PLAN.md | grep '^-' | grep -v '^---' | wc -l
0
$ (a script: the added lines of PLAN.md, blanks normalised, against ADR-032's section "PLAN.md":
   the row, the two sentences, the line, the paragraph)
True | `method_not_in_registry` | The reference is made by a meth
True - Elements behind a `method_not_in_registry` are `no_gold` f
True - A text of an output (a title, a column label, a population
True signoffs.jsonl references.log.jsonl
True A kit with a delivered reference (ADR-032) holds one record
left over: ''
line exact: True
```

Run 3, `accepted.verdict(catalogue, kind, delivered, built, arms)` on
invented pairs, `arms` the issue's map (PBO Placebo, DRX10 Drug X 10 mg,
DRX20 Drug X 20 mg) where it says so; each verdict was also computed with
the two sides swapped and was the same every time. Columns: delivered |
built | verdict.

```text
column     | Drug X 10 mg (N=50) | DRX10 (N=50) [map]          | accepted arm_code_vs_name
column     | Drug X 10mg N = 50  | Drug X 10 mg (N=50)         | accepted same_dose_and_n
column     | Drug X 20 mg (N=50) | Drug X 10 mg (N=50) [map]   | differs (arm)
column     | Drug X 10 mg (N=49) | Drug X 10 mg (N=50)         | differs (n)
column     | Placebo (N=86)      | Placebo (n=86)              | accepted same_dose_and_n
column     | Placebo (N=86)      | Placebo N=86)               | accepted same_dose_and_n
column     | Drug X 10 mg (N=50) | Drug X 10.0 mg (N=50)       | accepted same_dose_and_n
column     | Drug X 0.5 mg (N=50)| Drug X .5 mg (N=50)         | differs (dose)
column     | Drug X .5 mg (N=50) | Drug X 5 mg (N=50)          | differs (dose)
column     | Week 24 (N=86)      | Week 26 (N=86)              | differs (text)
column     | Drug X 10 mcg (N=50)| Drug X 10 ug (N=50)         | differs (dose)
column     | Drug X 10 mg BID    | Drug X 10 mg QD (both N=50) | differs (text)
column     | DRX10 (N=50)        | DRX20 (N=50) [map]          | differs (arm)
column     | Drug X 10 mg/kg     | Drug X 10 mg (both N=50)    | differs (dose)
title      | Table 14-3.01       | TABLE 14-3.01               | accepted case_and_punctuation
title      | Doses of .5 and 1 mg| Doses of 5 and 1 mg         | accepted case_and_punctuation
title      | Change -5 or more   | Change 5 or more            | differs (text)
title      | Week 24 (LOCF)      | Week 24 - LOCF              | accepted case_and_punctuation
title      | ADAS-Cog (11)       | ADAS Cog 11                 | accepted case_and_punctuation
title      | p<.05               | p<05                        | accepted case_and_punctuation
title      | Week 2.4            | Week 24                     | differs (number)
title      | Week 2-4            | Week 24                     | differs (number)
title      | Weeks 8-24          | Weeks 8 24                  | differs (number)
population | Efficacy            | Efficacy Population         | accepted same_analysis_set
population | Safety              | Safety Population           | accepted same_analysis_set
population | ITT                 | Modified ITT                | accepted same_analysis_set
population | Intent-to-Treat     | Modified Intent-to-Treat    | differs (analysis_set)
population | ITT                 | ITT Completers              | accepted same_analysis_set
population | Safety              | SAF excluding site 7        | differs (number)
population | Safety              | SAF subjects with a baseline value | accepted same_analysis_set
population | Efficacy            | Efficacy Evaluable          | differs (analysis_set)
population | Per-Protocol        | PPS                         | accepted same_analysis_set
footnote   | [1] Safety population | [1] Full analysis set     | differs (analysis_set)
footnote   | [1] ITT population, ANCOVA. | [1] Modified ITT population, ANCOVA. | accepted footnote_reworded
footnote   | [1] ANCOVA, efficacy population. | [1] ANCOVA, efficacy evaluable population. | differs (analysis_set)
footnote   | [1] Analysis of all randomized subjects by ANCOVA. | [1] Analysis of all treated subjects by ANCOVA. | accepted footnote_reworded
footnote   | [1] p-value from a t-test; efficacy population. | [1] p-value from a Wilcoxon rank-sum test; efficacy population. | accepted footnote_reworded
footnote   | [1] Mantel-Haenszel risk difference; safety population. | [1] Newcombe risk difference; safety population. | accepted footnote_reworded
footnote   | [1] Logistic regression; safety population. | [1] Cox regression; safety population. | accepted footnote_reworded
footnote   | [1] ANCOVA, p < .05 is significant. | [1] ANCOVA, p < .01 is significant. | accepted footnote_reworded
footnote   | [1] ANCOVA at Week24. | [1] ANCOVA at Week26. | accepted footnote_reworded
footnote   | [1] ANCOVA; see Table 14.3.01. | [1] ANCOVA; see Table 14.3.02. | accepted footnote_reworded
footnote   | [1] ANCOVA, 95% CI. | [1] ANCOVA, 90% CI. | differs (number)
footnote   | [1] ANCOVA of Xanomeline High Dose against Placebo. | [1] ANCOVA of Xanomeline Low Dose against Placebo. | accepted footnote_reworded
footnote   | [1] ANCOVA with the dose 54 mg against placebo. | [1] ANCOVA with the dose 81 mg against placebo, 54 subjects. | differs (number)
footnote   | [1] ANCOVA with treatment and site as factors. | [1] ANCOVA with treatment as the only factor. | accepted footnote_reworded
footnote   | [1] p-values are based on ANCOVA. | [1] p-values are not based on ANCOVA. | accepted footnote_reworded
footnote   | [1] Pairwise comparisons, adjusted for multiplicity (Dunnett). | [1] Pairwise comparisons, adjusted for multiplicity (Bonferroni). | accepted footnote_reworded
footnote   | [1] The number 10 and the number 20, CMH. | [1] The number 20, CMH and 10. | accepted footnote_reworded
footnote   | [1] LOCF at week 24; placebo 0, high dose 81. | [1] LOCF at week 81; placebo 0, high dose 24. | accepted footnote_reworded
footnote   | [1] p-value from the CMH test. | the same with two blanks after it | identical
footnote   | [1] ANCOVA, -0.5 is the margin. | [1] ANCOVA, 0.5 is the margin. | differs (number)
footnote   | [1] ANCOVA, margin of -0.5. | [1] ANCOVA, margin of 0.5. | differs (number)
footnote   | [1] ANCOVA, margin (-0.5). | [1] ANCOVA, margin (0.5). | differs (number)
footnote   | [1] ANCOVA, range 1-5. | [1] ANCOVA, range 1 to 5. | accepted footnote_reworded
footnote   | [1] ANCOVA, change of 1,000 points. | [1] ANCOVA, change of 1 000 points. | accepted footnote_reworded
footnote   | [1] ANCOVA, change of 1,000 points. | [1] ANCOVA, change of 1,001 points. | differs (number)
footnote   | [1] ANCOVA, 1e-3 level. | [1] ANCOVA, 1e-4 level. | differs (number)
footnote   | Note: MMRM, unstructured covariance. | Note: MMRM, compound symmetry. | accepted footnote_reworded
footnote   | [1] chi-square test | [1] Fisher's exact test | differs (method)
footnote   | [1] Fisher exact test | [1] Fisher's exact test | accepted footnote_reworded
```

Two column lines are shortened ("(both N=50)": the count stood on both
sides). Four more pairs of that run are left out here because one of
their texts holds a CSR footnote's words (rule 4): two built on footnote [2] of the
ANCOVA tables (another statement of the same shape, and another covariate
in place of the dose), both accepted `footnote_reworded`; one paraphrase
of the CMH footnote without a fact, differs (text); one pilot-shaped pair
of the CMH footnote, differs (method).

Run 4, the catalogue closed both ways (`accepted.parse` on the file with
one change), more pairs, the frozen version:

```text
an entry without its rule: refused: accepted@1: the entry same_meaning has no rule in specfirst.machine.accepted
an entry left out: refused: accepted@1: the code has a rule for footnote_reworded, which the catalogue does not list
an entry listed twice: refused: accepted@1: an entry is listed twice
a wording that names two methods: refused: accepted@1: the wording 'ancova' names the method ancova and anova
column     | Placebo (N=86) | PLACEBO (N=86) | differs (text)
column     | Xanomeline High Dose (N=84) | Xanomeline high dose (N=84) | differs (text)
population | Intent-to-Treat Population | ITT | accepted same_analysis_set
population | Efficacy | Efficacy Analysis Set | accepted same_analysis_set
population | Efficacy | Efficacy population (ITT) | differs (analysis_set)
footnote   | [1] ANCOVA, significance at the 0.05 level. | [1] ANCOVA, significance at the .05 level. | differs (number)
footnote   | [1] ANCOVA, change of 1,000 points. | [1] ANCOVA, change of 1,000,000 points. | accepted footnote_reworded
footnote   | [1] ANCOVA. | [2] ANCOVA. | differs (marker)
footnote   | Note: ANCOVA. | [1] ANCOVA. | differs (marker)
footnote   | [1] ANCOVA, the ITT population. | [1] ANCOVA, the mITT population. | differs (analysis_set)
footnote   | [1] ANCOVA, the safety population. | [1] ANCOVA, the SAF population. | accepted footnote_reworded
footnote   | [1] p-values from the CMH test, ITT population. | [1] ... ITT population, excluding site 701. | differs (number)
footnote   | [1] p-values from the CMH test, ITT population. | [1] ... ITT population, excluding one site. | accepted footnote_reworded
footnote   | [1] LS means from ANCOVA. | [1] Means from ANCOVA. | differs (method)
footnote   | [1] ANCOVA. | [1] ANCOVA; LOCF. | differs (method)
footnote   | [1] ANCOVA; observed cases. | [1] ANCOVA; multiple imputation. | accepted footnote_reworded
title      | Primary Endpoint Analysis: ADAS Cog (11) | Primary Endpoint Analysis ADAS Cog 11 | accepted case_and_punctuation
title      | Summary at Week 24 - LOCF | Summary at Week 24 - OC | differs (text)
frozen_problems: []
PINNED accepted@1: 9da4c739c0263deb601116626f8f25bc569ce599 | versions.yaml: Version(label='accepted@1',
  kind='accepted', status='frozen', date='2026-12-07', by="ADR-032, decision 1, and the owner's answer
  of 2026-12-07 (freeze at the merge of issue", tree='9da4c739c0263deb601116626f8f25bc569ce599', ...)
```

Run 5, defects planted in memory on the pilot's five outputs, the way the
gate compares them (`build.csr_against` with the kit's `cells` and `texts`
entries and decision records; the event and layouts of the kit, the gold
ARD of build/kits/cdiscpilot01, the parsed grids of
build/csr/cdiscpilot01). Each line: the texts by status, the classified
texts, the number of problems, the texts that are not identical.

```text
== P0 unchanged
unchanged Out14-3-01: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems; footnote 1=accepted:footnote_reworded footnote 2=accepted:footnote_reworded footnote 3=accepted:footnote_reworded population=accepted:same_analysis_set
unchanged Out14-3-03: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems; (the same four)
unchanged Out14-3-05: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems; (the same four)
unchanged Out14-3-11: texts 7 {'identical': 5, 'accepted': 2, 'differs': 0} classified {}; 0 problems; footnote 1=accepted:footnote_reworded population=accepted:same_analysis_set
unchanged Out14-3-13: texts 8 {'identical': 6, 'accepted': 1, 'differs': 1} classified {'footnote 1': 'reference_error'}; 0 problems; footnote 1=differs(method) population=accepted:same_analysis_set
== P1-P3: our footnote [1] of Table 14-3.13 changed, the texts entry kept
P1 ours names Fisher's exact test: ... classified {'footnote 1': 'reference_error'}; 0 problems; footnote 1=differs(method)
P1b ours names the Cochran-Mantel-Haenszel general association statistic: ... classified {'footnote 1': 'reference_error'}; 0 problems; footnote 1=differs(method)
P2 ours keeps its method and adds a number (level 0.01) and a week (Week 8): ... classified {'footnote 1': 'reference_error'}; 0 problems; footnote 1=differs(method)
P3 ours names another set as well (control: reason analysis_set): ... classified {}; 1 problems; footnote 1=differs(analysis_set)
    problem: footnote 1: differs from the CSR (analysis_set): the proof does not hold: cells_reproduced is the proof for a footnote that names another method
== P4-P5: a p-value of Table 14-3.13 that does not reproduce
lines with a p-value cell (column 4): 3
P4 the CSR's last p-value replaced by 0.9999: ... classified {}; 2 problems; footnote 1=differs(method)
    problem: cell:Out14-3-13/r18/c4: ours '0.618', CSR '0.9999': the proof does not hold: the entry says the CSR prints '0.6180'; with the other patterns the cell is '0.6180'
    problem: footnote 1: differs from the CSR (method): the proof does not hold: cell:Out14-3-13/r18/c4 differs from the CSR by more than its display
W24 CMH ARD rows: 1
P5 our W24 CMH p-value + 0.05: ... classified {}; 2 problems; footnote 1=differs(method)
    problem: cell:Out14-3-13/r18/c4: ours '0.668', CSR '0.6180': the proof does not hold: with the other patterns the cell is '0.6680'
    problem: footnote 1: differs from the CSR (method): the proof does not hold: cell:Out14-3-13/r18/c4 differs from the CSR by more than its display
P5b P5 with every cells entry of column 4 removed: ... classified {}; 4 problems; footnote 1=differs(method)
    problem: cell:Out14-3-13/r10/c4: ours '0.400', CSR '0.4003': a difference with no class
    problem: cell:Out14-3-13/r18/c4: ours '0.668', CSR '0.6180': a difference with no class
    problem: cell:Out14-3-13/r2/c4: ours '0.273', CSR '0.2727': a difference with no class
    problem: footnote 1: differs from the CSR (method): the proof does not hold: cell:Out14-3-13/r10/c4 differs ... r18/c4 ... r2/c4 ...
== P6: another analysis set by an abbreviation with a qualifier
P6 CSR population 'ITT', ours 'Modified ITT': texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems; ... population=accepted:same_analysis_set
P6b CSR population 'ITT', ours 'ITT Completers': texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems; ... population=accepted:same_analysis_set
P6c control: CSR 'ITT', ours 'Modified Intent-to-Treat': ... 1 problems; ... population=differs(analysis_set)
    problem: population: differs from the CSR (analysis_set): a difference with no class
== P7: another number that the number fact does not read
P7 Fn_ANCOVA_2 + ' Two-sided, at the .05 level.': texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems
P7b control: Fn_ANCOVA_2 + ' Two-sided, at the 0.05 level.': ... 1 problems; ... footnote 2=differs(number)
    problem: footnote 2: differs from the CSR (number): a difference with no class
P7c Fn_ANCOVA_1 + ' At Week16.': texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems
== P8-P10: what footnote_reworded does not read, on the pilot
P8 Fn_ANCOVA_1: treatment as the only factor, no covariate: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems
P8b Fn_ANCOVA_2: the baseline value as a continuous variable: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems
P9 control: Fn_ANCOVA_3 says the p-values are adjusted: ... 1 problems; ... footnote 3=differs(method)
    problem: footnote 3: differs from the CSR (method): a difference with no class
P10 Fn_ANCOVA_3: High Dose against Placebo only: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems
P10b Fn_ANCOVA_3: by Dunnett's test: texts 9 {'identical': 5, 'accepted': 4, 'differs': 0} classified {}; 0 problems
real 0m2.406s
```

The texts of P1 to P10 are ours, changed: P1 replaces "Cochran-Mantel-Haenszel
test of row mean scores, the CIBIC+ values as scores" by "Fisher's exact
test"; P1b replaces "row mean scores" by "general association"; P2 appends
" Two-sided, at the 0.01 level, Week 8 only."; P3 appends " Safety
population."; P8 makes footnote [1] "[1] ANCOVA of the change from baseline
with treatment as its only term."; P8b makes footnote [2] "[2] The baseline
value is taken as a continuous variable."; P10 appends " Xanomeline High
Dose against Placebo only." to footnote [3]; P10b replaces "Pairwise
comparisons" by "Pairwise comparisons by Dunnett's test". The lines
shortened with "..." repeat what P0 prints for the same output.

Run 6, the completeness check (`csrparse.completeness`) on the invented
page of tests/unit/test_csrparse.py, its parsed grid changed in memory:

```text
unchanged: []
two cells of one column exchanged between rows: PASSES
columns 1 and 2 exchanged in every row: PASSES
the second line of a footnote read into the source field: PASSES
a footnote read into the page header (not compared): PASSES
the population line read into the page header: PASSES
a title read into the page header: PASSES
a word of a column label read into the next column: PASSES
control: the last column dropped: fails: 14 words of the page (13 with a digit) are in no field of the parsed grid: (N=21), 1, 1.15, 1.35, 2, 20, 21, 4.2, 4.4, 5.2, 5.4, 8 and 2 more
message of a dropped footnote: ['10 words of the page (1 with a digit) are in no field of the parsed grid: [1], Invented, a, continued, for, line., next, on, test,, the']
```

Run 7, the words in the fields of the five parsed grids the check wrote
(`sum(csrparse.grid_words(grid).values())`):

```text
14-3.01 196    14-3.03 194    14-3.05 194    14-3.11 128    14-3.13 260
```

Run 8, the `csr_sha256` of the one `texts` entry, from the parsed grid of
Table 14-3.13 (`hashlib.sha256` of its first footnote without blanks,
as `csr.text_sha256` makes it):

```text
72254dbe295900ef5613fe638098c230c49f74120fa672d48e65765406353515
```

the entry's value. Run 9: `git check-ignore -v
build/csr/cdiscpilot01/14-3.13.json build/refcheck.check.log` names
`.gitignore:20:/build/` for both.

Run 10, under the lock (the one test run of this review):

```text
$ flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash -c '...'   (lock taken after about 34 minutes)
$ python -m pytest -p no:cacheprovider tests/unit/test_accepted.py tests/unit/test_csrparse.py \
    tests/unit/test_csr_texts.py tests/unit/test_versions.py tests/unit/test_gates.py -q
........................................................................ [ 50%]
........................................................................ [100%]
144 passed in 76.08s (0:01:16)
$ SPECFIRST_STRICT=1 python -m pytest -p no:cacheprovider tests/defects -s -q -k "D15 or D16"

--- D15-texts
unchanged, Out14-3-01: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-03: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-05: 9 texts, 5 identical, 4 accepted {'footnote_reworded': 3, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-11: 7 texts, 5 identical, 2 accepted {'footnote_reworded': 1, 'same_analysis_set': 1}, 0 differ, 0 classified; 0 problems
unchanged, Out14-3-13: 8 texts, 6 identical, 1 accepted {'same_analysis_set': 1}, 1 differ, 1 classified; 0 problems
planted, a footnote that names another method: 1 problems, for example: footnote 1: differs from the CSR (method): a difference with no class
planted, a footnote that names another analysis set: 1 problems, for example: footnote 1: differs from the CSR (analysis_set): a difference with no class
planted, a footnote with another number: 1 problems, for example: footnote 3: differs from the CSR (number): a difference with no class
planted, a footnote left out: 1 problems, for example: the grid has 2 footnotes, the CSR 3
planted, another week in a title: 1 problems, for example: title 2: differs from the CSR (number): a difference with no class
planted, another analysis set behind the cells: 1 problems, for example: population: differs from the CSR (analysis_set): a difference with no class
planted, a dose in a column label: 1 problems, for example: column 2: differs from the CSR (dose): a difference with no class
planted, another population line in the CSR: 1 problems, for example: population: differs from the CSR (analysis_set): a difference with no class
planted, another method in a footnote of the CSR: 1 problems, for example: footnote 1: differs from the CSR (method): a difference with no class
planted, a dose in a column label of the CSR: 1 problems, for example: column 1: differs from the CSR (dose): a difference with no class
planted, the entry left out: 1 problems, for example: footnote 1: differs from the CSR (method): a difference with no class
planted, the entry for another text of the CSR: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: the entry is for another text of the CSR (csr_sha256)
planted, the entry for a decision that binds no cell of the grid: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: custom:eff-mmrm-covariance binds no analysis of a cell of the grid nor its method
planted, the entry for a decision that is no record: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: no decision record custom:none
planted, the entry of another class: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: cells_reproduced proves a reference_error
planted, the p-values of the footnote without their entries: 1 problems, for example: footnote 1: differs from the CSR (method): the proof does not hold: cell:Out14-3-13/r10/c4 differs from the CSR by more than its display; cell:Out14-3-13/r18/c4 differs f
planted, an entry for a text that does not differ: 1 problems, for example: title 1: an exception for a text that does not differ from the CSR by more than the catalogue of accepted differences accepts
planted, an entry for a footnote the catalogue accepts: 1 problems, for example: footnote 2: an exception for a text that does not differ from the CSR by more than the catalogue of accepted differences accepts
.
--- D16-completeness
unchanged, CSR Table 14-3.01 (page 49): 196 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.03 (page 51): 194 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.05 (page 53): 194 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.11 (page 59): 128 words in the fields of the parsed grid, 0 problems
unchanged, CSR Table 14-3.13 (page 61): 260 words in the fields of the parsed grid, 0 problems
planted, the last column dropped: seen on 5 of 5 pages
planted, a line of the body dropped: seen on 5 of 5 pages
planted, a footnote dropped: seen on 5 of 5 pages
planted, the population line dropped: seen on 5 of 5 pages
planted, the source line dropped: seen on 5 of 5 pages
planted, a title read twice: seen on 5 of 5 pages
.
2 passed, 114 deselected in 37.54s
```

The state of the worktree: runs 1 to 9 ran on `52548be` with only
kits/cdiscpilot01/gold/signoffs.jsonl changed (reviewer B's file; `git
status --porcelain` after run 9). Run 10 took the lock at 00:00 UTC, after
another session had changed, uncommitted, src/specfirst/machine/build.py
(`display_checks` loads the catalogue only for a kit with a CSR
reference), src/specfirst/machine/references.py, tests/defects/test_defects.py
(D17 only) and tests/unit/test_references.py (at 23:58 to 23:59 UTC). None
of these is read by D15, D16 or the five unit files I ran, except
build.py, whose changed lines lie in `display_checks`, which D15 does not
call (it calls `csr_against`). The SHA-256 above are of `git show
52548be:<file>`.

D15's plants are all caught. None of them changes our footnote [1] of
Out14-3-13 while its entry stands, none writes a number in a form
`_NUMBER` does not read, and none names a set by an abbreviation with a
qualifier or a method outside the vocabulary: what runs 3 to 5 add (F1 to
F4).

## Findings

### F1 (blocking): the proof `cells_reproduced` does not hold our footnote; with the one `texts` entry in place, footnote [1] of Out14-3-13 may name any other method and any other number

Where: src/specfirst/machine/csr.py, `judge_texts` (the branch
`cells_reproduced`); kits/cdiscpilot01/gold/exceptions.yaml, `texts`.

The proof holds that the CSR's text has the entry's hash, that the
verdict's reason is `method`, and that the cells of the analyses the
record binds reproduce. Nothing holds what our footnote says: neither that
it names the method of the decision record (ADR-032, decision 3: "the
footnote names another method than the decision record the entry names"),
nor that the method is the only fact that differs. The verdict's reason is
the first differing fact in the order marker, analysis_set, method,
number, so a footnote that differs in its method and in a number reports
`method` alone. Run 5, on the pilot, with the entry as committed:

- our footnote [1] of Out14-3-13 naming Fisher's exact test (P1): 0
  problems, classified `reference_error`;
- naming the CMH statistic of general association (P1b), the reading
  under which, by the statement of `custom:eff-cmh`, the CSR's p-values
  are not reproduced: 0 problems, classified `reference_error`;
- keeping its method and adding a level 0.01 and "Week 8 only" (P2): 0
  problems, classified `reference_error`.

Only another analysis set (read before the method) fails (P3). So the one
footnote the check classifies is not compared at all as long as its method
differs, and the gate's count ("1 classified") would not move. D15 plants
the entry's own fields (hash, decision, class, cells) and never our
footnote. Fix: hold that the methods our footnote names are those of the
record (or of the analyses it binds) and that every other fact of the two
footnotes is equal; plant both in D15.

### F2 (blocking): the number fact misses numbers, so another number is accepted

Where: src/specfirst/machine/accepted.py, `_NUMBER` and `numbers_of`
(footnotes, population lines); `_TITLE_NUMBER` and `_case_and_punctuation`
(titles).

`_NUMBER` refuses a number after a letter, a digit or a point. Not read,
so not compared: a decimal with a leading point (".05"; SAS prints
p-values so, "<.0001"), digits joined to letters ("Week24"), the third
group of a dotted number ("14.3.01" is read as 14.3), and comma groups
("1,000" is the set {1, 0}, like "1,000,000"). Runs 3 and 4, each accepted
`footnote_reworded`: ".05" against ".01"; "Week24" against "Week26";
"14.3.01" against "14.3.02"; "1,000" against "1,000,000". On the pilot
(run 5): " Two-sided, at the .05 level." added to our footnote [2] of
Out14-3-01 (P7) and " At Week16." added to our footnote [1] (P7c) pass with
0 problems, while " at the 0.05 level." fails (P7b, as D15 plants it).
Titles: `_case_and_punctuation` drops a point before a number and
`_TITLE_NUMBER` does not keep it, so "Doses of .5 and 1 mg" against "Doses
of 5 and 1 mg" and "p<.05" against "p<05" are accepted (run 3). This
breaks the sentence added to PLAN.md 4.8 ("another number is never
accepted") and item 1 of the issue (`footnote_reworded`: "every number
... of the footnote is the same"). Fix: read a leading-point decimal and
digits inside a word as numbers (or refuse when a digit stands outside
every number read), read a grouped number whole, keep the point before a
title's number.

### F3 (blocking): an abbreviation names its set whatever qualifies it: "Modified ITT" is accepted as "ITT"

Where: src/specfirst/machine/accepted.py, `sets_of`.

The catalogue says "A qualifier in front of a name makes another set,
which no term names", and lists `modified` among its qualifiers. In
`sets_of` an abbreviation counts "anywhere, as written", apart from the
qualifier rule, and on a population line (`alone`) the rest of the line is
not read once an abbreviation is found. Run 3: population "ITT" against
"Modified ITT" or "ITT Completers", and "Safety" against "SAF subjects
with a baseline value", are accepted `same_analysis_set`; footnote "[1] ITT
population, ANCOVA." against "[1] Modified ITT population, ANCOVA." is
accepted `footnote_reworded`. On the pilot (run 5), with the CSR's
population line made "ITT" and the event's set named "Modified ITT" (P6)
or "ITT Completers" (P6b), the comparison passes with 0 problems; the name
"Modified Intent-to-Treat" differs as it should (P6c). mITT against ITT is
the commonest difference of analysis set in efficacy tables, and PLAN.md
4.8 now says another analysis set is never accepted. Fix: apply the
qualifiers to an abbreviation as to a name, and on a population line take
a set only when the whole line is its name or abbreviation (with a set
word).

### F4 (blocking): `footnote_reworded` is open: what the vocabularies do not hold is not compared, while the claims say it is

Where: src/specfirst/machine/accepted.py (`facts`,
`_footnote_reworded`); the claims: the sentence added to PLAN.md 4.8, the
header of standard/accepted@1/accepted.yaml, docs/reports/issue-43.md
("Another arm, dose, N, analysis set, method or number is never
accepted"), kits/cdiscpilot01/README.md.

A footnote's facts are its numbers and the sets and methods of the
vocabularies (8 sets, 18 methods); every other word is ignored, and one
shared fact is enough. Runs 3 and 4, each accepted `footnote_reworded`:
t-test against Wilcoxon rank-sum; logistic against Cox regression; Dunnett
against Bonferroni; Mantel-Haenszel against Newcombe; observed cases
against multiple imputation; unstructured covariance against compound
symmetry; High Dose against Low Dose (a footnote has no arm fact); "all
randomized subjects" against "all treated subjects" (a name without a set
word is no set); "based on ANCOVA" against "not based on ANCOVA". On the
pilot (run 5), each with 0 problems: our footnote [1] of Out14-3-01 cut to
"treatment as its only term" (P8); footnote [2] made a statement about the
baseline value as a continuous variable (P8b); footnote [3] restricted to
High Dose against Placebo (P10) or naming Dunnett's test (P10b). The
module docstring of accepted.py says what the rules do not see; the
PLAN.md sentence the owner approved, the catalogue's header, the report
and the kit's README say "never". Item 1 of the issue asks that "every
number, set name and method name of the footnote is the same", item 4
that "the method words must match"; that is proven for the 18 terms only.
The way out is the owner's (it is PLAN.md text): close the rule (for
instance, the words of the two footnotes outside their facts must match
too, or differ only by a closed list of words), or write the limit into
PLAN.md and the catalogue ("of the vocabularies"; arms in a column label
only) with the planted cases held to it. As it stands the check passes on
defects it says it catches.

### F5 (not blocking): `same_dose_and_n` reads a lowercase n as N

`_COUNT` takes `[Nn]`: "Placebo (n=86)" against "Placebo (N=86)" is
accepted, and so is a label with an unbalanced bracket (run 3). In many
shells N is the arm's count and n the count with data. The issue writes N
only. Hold N alone, or say in the catalogue that n is read as N.

### F6 (not blocking): completeness holds words, not places; the page header and the source line are compared with nothing

The report says a word in the wrong field "is caught by the comparison of
that field". Run 6: cells exchanged between rows, columns exchanged, a
word of a column label read into the next label, the second line of a
footnote read into `source`, and a footnote, a title or the population
line read into `header` all pass the completeness check. The first three
are caught by the comparison of cells and labels. `header` and `source`
are compared with nothing, so text a parser misplaces there is caught only
when a whole footnote or title goes and a count differs; the second line
of a footnote would not be. Correct the report's sentence, or hold
`header` and `source` to what the kit expects.

### F7 (not blocking; rule 4): the completeness message names words of the page

`csrparse.completeness` prints up to 12 words of the page that have no
field; for a dropped footnote they are its words (run 6, last line, on
the invented page). It prints only when the check fails, into ignored
logs, but a report that shows a failing gate's output (R8) would carry CSR
footnote words into git. Name only words with a digit, or the field and
the count.

### F8 (not blocking): the `by` of `accepted@1` in standard/versions.yaml is cut by a comment

`by: ... (freeze at the merge of issue #43)`: " #43)" is a YAML comment,
so the value loads as "... (freeze at the merge of issue" (run 4). Quote
the value. (versions.yaml is not inside the frozen folder.)

### F9 (not blocking): texts that say the same and are refused

Column labels that differ by case only ("PLACEBO (N=86)", "Xanomeline high
dose") differ by `text` (run 4): no entry takes case for columns, and a
house template that writes arm names in capitals is the very build the
issue has in mind. "0.05" against ".05" in a footnote differs by `number`
(the other side of F2). "10 mcg" against "10 ug" and "0.5 mg" against
".5 mg" differ by `dose` (run 3). A footnote without any fact is accepted
only when identical (as ADR-032 says). The first two matter: the first for
the aim of the issue, the second for p-values as SAS prints them; the
others are rare.

### F10 (not blocking): a kit that names no catalogue is compared under accepted@1

`display_checks` loads `kit.accepted or accepted.DEFAULT`; ADR-032,
decision 1, has a kit of real data name its version under
`standard.accepted`. Only the gate issue-43 (`_accepted`) fails a kit
without the key; `specfirst check` falls back without a word.

### F11 (not blocking, for the merge; R8): the report's "Planted defects" and "The gates" are still to be written

docs/reports/issue-43.md says the output of D15 and D16 "is added when the
run has the shared lock" and the gates "after the clean-clone gates of the
final commit". Both must be in the report, with their commands and
outputs, before the merge.

## The questions of the brief

1. Each acceptance point of issue #43, and the check that holds it.
   - A closed, versioned catalogue, one rule per entry: held.
     `accepted.parse` refuses an entry without its rule, a rule without its
     entry, an entry twice and a wording that names two terms (run 4);
     test_versions.py plants a change of accepted.yaml in a copy and
     expects "a frozen version does not change"; `frozen_problems` is
     empty and the tree is pinned (runs 2 and 4).
   - The header rule (another dose, N or arm is never accepted): held for
     column labels: run 3 (20 mg against 10 mg, N=49 against N=50, DRX10
     against DRX20, mg/kg against mg all differ), D15 plants a dose on
     both sides. F5 is the one leak (n read as N). On the pilot there is no
     arm map (BACKLOG `i43.arm-map`); without one, an arm named otherwise
     differs by its text, which is safe.
   - Each accepted difference names its entry and is counted by entry; an
     entry not in the catalogue fails: held. The verdict is computed from
     the catalogue's entries; the `texts` section has no field that could
     name an entry; `Comparison.by_entry` counts; the gate pins the counts
     per output and entry (`gates.TEXTS`).
   - Footnotes and population lines compared ("the analysis set, the
     counts and the method words must match"): compared, and all of D15's
     plants are caught (run 10), but not held: F1, F2, F3, F4.
   - Completeness: held for a word a parser drops or doubles (D16, run 6's
     control, test_csrparse.py); not for a word in the wrong field (F6).
2. The catalogue is closed in what it names: a verdict `accepted` names
   only entries of accepted.yaml (`entry_ids` of the loaded file, and the
   loader holds the file and `RULES` equal), and nothing written by hand
   can name one. It is not closed in what it accepts. Accepted and should
   not be (runs 3, 4, 5): another number (F2), another analysis set (F3),
   another method outside the vocabulary, another arm, another model,
   another covariance, a negation in a footnote (F4), n for N (F5), and in
   a classified footnote anything with another method (F1). Refused and
   say the same: F9; the ones that matter are case in column labels and
   ".05" against "0.05".
3. `footnote_reworded` as a rule a script decides: sound in one direction
   only. A fact of the vocabularies that differs is caught (P7b, P9, D15),
   and a fact on one side only differs. But the rule ignores every word
   that is not one of its facts, and "at least one of them" only keeps out
   the case without facts: any two sentences that share their facts are
   accepted (F4), and the number fact itself is incomplete (F2). On the
   pilot, I read the ten accepted footnotes against the CSR's (in
   build/csr): each says what the CSR's says. Footnote [1] of the ANCOVA
   tables: the same model, factors and covariate. Footnote [2]: the same
   test of the dose as a continuous variable. Footnote [3]: the same
   pairwise comparisons without adjustment. The note of Table 14-3.11: the
   same change and the same MMRM terms; ours says "pooled site group"
   where the CSR has "site group", the same variable (SITEGR1). So nothing
   the rule accepts on the pilot today is wrong. What it would accept on
   the pilot that a statistician would not call the same footnote: P8,
   P8b, P10, P10b, P7, P7c of run 5. The rewording of the event's
   footnotes dropped facts the CSR's do not state (the doses 0, 54, 81,
   the weeks, the covariance structure and degrees of freedom); the rule
   asks for that, and ADR-032 puts them in the decision records.
4. The five outputs (check log of `34eda90`, and run 5, P0): 42 texts, 26
   identical (the 10 titles and the 16 column labels), 15 accepted
   (`footnote_reworded` 10, `same_analysis_set` 5), 1 differs: footnote 1
   of Out14-3-13, reason `method`, classified `reference_error`. The
   report's numbers (42, 26, 15, 10, 5, 1, and per output 9/5, 9/5, 9/5,
   7/5, 8/6) are right, and the gate's `TEXTS` pins them. Footnote [1] of
   Table 14-3.13: the CSR's names the CMH test with a bracketed statistic
   that is no CMH statistic; ours names the CMH test of row mean scores;
   their methods differ (the CSR's read as {cmh, chi_square}, ours as
   {cmh, cmh_row_mean_scores}). The entry's `csr_sha256` is the hash of
   the CSR's footnote (run 8). The three p-value cells the record binds
   (r2, r10, r18 of column 4) differ from the CSR by display only (3
   decimals against 4), each with an `other_build` without other analyses.
   Given the owner's answer of 2026-11-20 (row mean scores) and pending
   SME-58, `reference_error` is the right class: the CSR's numbers are
   those of row mean scores and its footnote names something else. The
   proof does not run the footnote's statistic (it cannot), so the class
   rests on the record's statement that general association gives other
   p-values. The proof fails when a p-value does not reproduce: P4 (the
   CSR's p-value changed), P5 (ours changed), P5b, and D15's plant. It
   does not fail when our own footnote changes: F1.
5. Completeness: the five parsed grids hold 196, 194, 194, 128 and 260
   words (run 7), the report's numbers; the check of `34eda90` parsed all
   five pages without a completeness error (the parse raises otherwise,
   and the grids exist), and D16 parses them again with 0 problems, so the
   pages hold the same words the same number of times (run 10). It fails
   for a dropped column, line, footnote, population line or source line
   and a doubled title (D16; run 6's control). A parser still passes it
   with a word in the wrong field (run 6, F6): exchanged cells or columns
   and label words in the next label are caught by the comparisons; text
   moved into `header` or `source` is caught by nothing unless a count
   moves.
6. Rule 4: the diff adds no CSR footnote to git. A search of `git diff
   ba9e1bb 52548be` for the distinctive words of each of the five CSR
   footnotes finds none; its hits are a wording of the method vocabulary
   and invented test strings (the invented CMH footnote of
   tests/unit/test_csr_texts.py shares four words with the CSR's, words
   that the SAP's template, quoted in the citations of `custom:eff-cmh`
   since real-5b, already holds). The `texts` entry holds a hash. The
   check prints parts and reasons for texts, and cell values and labels
   as before (`Comparison.lines`, `judge_texts`); the counts written to
   build/ are numbers. The parsed grids lie in build/, which git ignores
   (run 9). One exception, on failure only: F7.
7. Scope: PLAN.md changes by exactly ADR-032's text (the row of 4.8, the
   two sentences, the line and the paragraph of section 8) and nothing
   else: no line removed, nothing left over (run 2). standard/schemas/,
   standard/methods/, catalog@1 to @3 and open-default@1 to @3 have the
   same trees at `ba9e1bb` and `52548be` (run 2). `accepted@1`'s tree
   `9da4c739...` is the folder's at `34eda90` and `52548be`, the tree in
   standard/versions.yaml and `versions.PINNED` (runs 2 and 4); its
   status is `frozen`. F8 is a typo in its `by`. CLAUDE.md also changes
   (one gotcha line), which no rule of the brief restricts.

## What I did not check

- Issue #39 (reviewer B): the reference records, the sign-offs, the
  class `method_not_in_registry`, gold/signoffs.jsonl (modified in the
  worktree by reviewer B while I worked; I did not read it).
- The pages as images, and the CSR page text itself: I read the parsed
  grids, not the pages (no folder named `reference` was opened).
- `specfirst build` and `specfirst check cdiscpilot01` again: the code is
  that of `34eda90`, whose check log I read; the gate issue-43 and the
  clean-clone gates were not run by me (the report does not have them yet,
  F11).
- The arm map from a `design` record: no kit has one; `arm_code_vs_name`
  was held on invented pairs only.
- The R engine, and every output other than the five with a CSR reference.

Verdict: NOT SIGNED
