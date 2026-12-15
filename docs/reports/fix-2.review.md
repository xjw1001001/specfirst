# fix-2: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-14. Subject: `git diff cbe417c e3a17fd`
on `track/fix2` (one commit, `e3a17fd`), and the draft docs/reports/fix-2.md
in the worktree (not committed). File and line numbers are those of `e3a17fd`,
and of the worktree for the report. The report's placeholders (GATED_COMMIT,
VERDICT, MAKE_TEST, GATES, MERGE_NOTE) are not findings.

## Scope and method

Read in full: CLAUDE.md, the diff, src/specfirst/harness/knowledge.py, the
three test files, docs/state/fix2.md and the report draft. Read in part:
compiler.py (the left-out part of `_compile_adam`, `analysis_reads`,
`_compile_tables`, `rows_without`, `_without_what_is_gone`, `absent_footnote`,
`_row_labels`, `_add_footnotes`, `bind_tables`, `Compiled.manifest`),
cli.py `_compile`, harness/gate.py (check "skills"), harness/units.py (what a
unit hash covers), harness/task.py (which skills a task ships), gen/sdtm.py
(`domain_of`), compile/backlog.py, the house templates of open-default@3 (ARS
and layout of the four families, ars/common.yaml, adam/adae.yaml), ADR-014
(amendment of fix-2), ADR-049 (second amendment of decision 10),
docs/state/sme-review.md (header and SME-140), CHANGELOG.md, BACKLOG.yaml.

Commands (Windows git in the checkout; Python under WSL after
`. scripts/env.sh`; nothing written to the checkout, the cache or a kit;
spend 0):

```text
$ git log --oneline -2; git status --short; git diff --stat cbe417c..e3a17fd
e3a17fd on cbe417c; worktree: ?? docs/reports/fix-2.md; 20 files changed, 2534 insertions(+), 55 deletions(-)
$ git diff --stat --summary cbe417c..e3a17fd
create mode: skills/{mod-bds-visits,mod-demographics,tfl-ae-soc-pt,tfl-demographics,tfl-vitals-by-visit}/SKILL.md;
nothing else under skills/, nothing under src/specfirst/harness/kept/ or src/specfirst/gen/
$ specfirst run skills
skills: rendered, Agent Skill format, no leak of the store
notes: every item has its evidence, and no new item of a draft was learned from held-out evidence alone
exit 0
$ pytest -q -p no:cacheprovider tests/unit/test_m1_notes.py::<the three tests that need no kit:
    test_the_skills_of_the_slice_are_those_the_kept_dry_run_read,
    test_the_items_to_prune_of_the_new_units_are_rendered_as_catalog_3_states_them,
    test_a_run_only_a_note_of_a_frozen_version_said_is_named_with_that_note>
3 passed in 18.33s
$ for u in <the nine units> core machine; do specfirst unit hash $u; done
the nine hashes equal the report's "fix" column (fix-2.md:192-209); core 57a75acf..., machine 05493eee...
$ specfirst unit current src/specfirst/harness/kept/R-task-6cf99148646a
mod-ae-emergence, mod-populations, mod-treatment, tfl-ae-summary, core: current;
machine: not current (older code); exit 1
$ git log --oneline a65aa76..cbe417c -- src/specfirst/compile src/specfirst/machine | wc -l
33      (binding.json last changed in a65aa76: machine was not current on main already)
$ git log --reverse -S "<run>" --format='%h %ad %s' --date=short e3a17fd -- src/specfirst/gen/rewrites
  (for "next to each other", "two are equally" and the 5-word starts of both runs)
c51f3b7 2026-12-09 gen-3b ... (first), then 3fccdb0 2026-12-10; nothing earlier in the store
$ the same over standard/catalog standard/catalog@1/knowledge standard/catalog@2/knowledge standard/catalog@3/knowledge
9a4b09f 2026-11-11 std-1 (first); 869b8c0 2026-11-21; 44e076a 2026-12-05
$ git show 9a4b09f:standard/catalog/knowledge/<note> | grep; the same for catalog@3 at e3a17fd
the sentence of each run is the same line in both: tfl.vs.layout.md:4, bds.window.tiebreak.md:15
$ the same -S for the phrasings of the six new CATALOG_RUNS (demo.bmi.rule, tfl.tests.include, tfl.vs.layout)
each first in 9a4b09f (2026-11-11), before the first text of the store that holds it
(a315689 2026-11-18 or c51f3b7 2026-12-09)
$ every file of the diff and the report draft: bytes outside printable ASCII, CR bytes
0, 0
```

Probes, by scripts in `<scratch>` outside the checkout, compile only
(`compiler.compile_decisions` in memory: no binds, no ADaM run, nothing
written), on the report's two kits read as they are:

```text
m1-kit-001: its gold decisions with the house defaults, its SDTM columns minus one variable
  DM.ETHNIC (Perm)   ADSL.ETHNIC left out; no table reads it; all four families built
  DM.RACE (Exp)      Out_DM: "Not shown: Summary of Race, because the SDTM DM has no RACE
                     (Expected in SDTMIG v3.4)."
  DM.AGE (Exp)       Out_DM: "Not shown: Summary of Age (years); Summary of Age group, because
                     the SDTM DM has no AGE (Expected in SDTMIG v3.4)."
  AE.AESOC (Exp)     Out_AESOCPT: "2 analyses are left out" (the SOC analysis and the PT analysis
                     nested in its row); "Not shown: Subjects with an event by system organ
                     class, because the SDTM AE has no AESOC (Expected in SDTMIG v3.4)."
  AE.AESER, AE.AEREL, AE.AESDTH
                     Out_AESUM loses the rows of HAND01's list that the kit has; footnote in the
                     words of ADR-014's point 2
  VS.VSSTRESN (Exp)  ADVS left out as a whole; Out_VS not produced ("its analysis An_VS_Value
                     reads ADVS.ANL01FL, which is left out: ..."); Out_DM loses weight, height
                     and BMI, with a footnote
slice-kit-004: its SDTM columns (no QS), each other value of pop.efficacy.rule
  post_baseline_records_of_scales: ADSL.EFFFL left out ("the SDTM QS has no QSSEQ (not a
  variable of QS in SDTMIG v3.4 as specfirst.gen.sdtm lists it)"); Out_AESUM not produced:
  its header An_AESUM_N reads ADSL.EFFFL (the kit's AE summary is on the efficacy set)
```

Not run: the three test files on `main` (rule R5). All four slots of the
heavy lock were held by other sessions' jobs for the length of this review;
a light run of seven tests waited, and I cancelled it (my own job) and ran
the three above directly. The failures on main are checked by reading
(question 3).

## The questions of the brief

1. **#64 code.** Correct on the paths the tests and probes reach.
   - Without `--sdtm-columns` the compile is main's. In the CLI's compile
     (not pending) a decision without a value is an error, so nothing waits;
     with no SDTM columns nothing is absent, `gone` stays empty and
     `_without_what_is_gone` is never called (compiler.py:972); `options` is
     `{}`, so `bind_tables` is called as before (cli.py:385-395). In the
     scorer's pending mode without columns, `absent` stays empty and `first`
     None. The function then takes main's steps in main's order. `labels` is
     computed and not used, and no footnote is added.
   - With an SDTM that lacks nothing a table reads, `absent` is empty and the
     ARS and layouts are those of a compile without the columns.
     `test_the_columns_of_an_sdtm_no_row_needs_take_out_no_row` holds this on
     kit 4 (analyses, displays, layout bytes). compile.json can still differ
     in its binds (finding 3).
   - The output still goes as a whole when its header count, a column or
     every body row goes, as not produced with the first direct read as
     reason (compiler.py:1076-1091). Every row:
     `test_a_missing_column_that_every_row_reads_takes_the_table`. The header
     count: the probes (Out_VS; slice-kit-004's efficacy set). The reason and
     `left_out["output:..."]` keep main's words.
   - referencedAnalysisOperations: the loop (compiler.py:1061-1072) runs to a
     fixed point for each cause, so chains are followed and a self-reference
     is skipped. It looks only within the family's analyses; the common ARS
     holds no analyses, so nothing crosses families. Its absent half is
     untested (finding 6).
   - Not a finding of this diff: terms a method reads through its
     `programmingCode` parameters (model covariates) are not in
     `analysis_reads`, on main as here. No family of the slice or of M1
     uses a model method.
   - Two limits on edge paths: the wording for a variable `specfirst.gen.sdtm`
     does not list (finding 1), and the row labels of the layout kinds other
     than `analyses` (finding 2).
2. **#68 code.** It does what ADR-049's second amendment says.
   - `UNITS` holds the nine units in catalog order, and the test holds it to
     `scopes.units_of`. `CATALOG_RUNS["catalog@3"]` holds 22 runs: 16 plus
     the six new, four of demo.bmi.rule, one of tfl.tests.include, one of
     tfl.vs.layout. Each stands in its phrasing, by test_gen_families.py:780.
   - `NOTE_RUNS` names the two runs one by one with their notes.
     `note_runs` gives `{}` unless versions.yaml marks the version frozen,
     and `problems` merges the two lists. There is no blanket rule.
   - As with `CATALOG_RUNS`, a named run is exempt in every skill of that
     version, not only in the skill of its note. This is harmless while the
     version is frozen.
   - The four slice skills, core-reader and src/specfirst/harness/kept/ are
     byte for byte main's: the diff stat; the kept task's SHA-256 of each
     skill (test above); the five unit hashes "current". The task builder
     ships a kit's own units only (task.py:524), so slice tasks are main's.
3. **Tests (R5).**
   - The count holds. Failing on main: test_m1_notes 7 of 8,
     test_ae_column_gaps 6 of 9, test_sdtm_gaps 4 of 17, so 17. Passing on
     main: 1 + 3 + 13 = 17. The passing one of test_m1_notes (the kept dry
     run's skills) is left out of the report's list at fix-2.md:66-68.
   - They fail for the right reasons. #64: main returns "not produced" at the
     first absent read (the removed lines), and argparse refuses
     `--sdtm-columns` (SystemExit 2). #68: no SKILL.md for the five units,
     `UNITS` of four, no `NOTE_RUNS`.
   - The leak-check test plants two defects that main's code would not
     catch: the runs named for another version, and catalog@3 read as a
     draft.
   - Branches without a test: finding 6.
4. **The report (R8).**
   - The #68 repro, the skills check, the unit hashes, the provenance list
     and the gates' frame show their commands and outputs. The two git dates
     are right: notes 9a4b09f, 2026-11-11; family line c51f3b7, 2026-12-09.
     The family is also the first text of the whole store to hold either
     run. The explanation of `-S` skipping 869b8c0 for the second run holds:
     with catalog@2/knowledge in the path list, 869b8c0 appears for both.
   - The #64 evidence leans on two scripts that the report does not give,
     and some outputs are paraphrased (finding 5).
   - Nothing stated goes beyond the evidence, except as in findings 4 and 5.
5. **The texts.**
   - ADR-049's second amendment, SME-140, BACKLOG (i25.sdtm-columns done for
     catalog@3, as other code records carry a version; i25.gen-sdtm-columns
     open), CHANGELOG, docs/state/fix2.md and the gate text agree with the
     code.
   - The point count of sme-review.md holds:
     38 + 5 + 7 + 36 + 6 + 1 + 1 = 94.
   - ADR-014's amendment and the CLAUDE.md line agree on rows and footnotes
     for the AE case. Exceptions: findings 1, 3, 4 and 7.

## Findings

### 1 (does not block): the footnote for a variable gen.sdtm does not list says more than the code knows

compiler.py:1123-1124: when `_sdtmig_core` gives no core, `absent_footnote`
writes "(not a variable of <DOMAIN> in SDTMIG v3.4)". `absent_reason`
(compiler.py:374) hedges the same case with "as specfirst.gen.sdtm lists
it". The difference matters because "not listed" covers whole SDTMIG domains
the generator does not write. The probe's QS is one: QSSEQ is a variable of
QS in SDTMIG v3.4, yet a table footnote would say it is not. ADR-014's point
2 (ADR-014.md:263-268) and SME-140's option A (sme-review.md:2380-2386) give
only the Expected and Permissible forms, so this wording is not in the
approved text.

Today no path reaches it: generated kits carry every AE variable, the
pilot's AE has all of them, and the one unlisted gap seen (QS) takes the
header and so the whole output. Fix: one line, for example "(not listed for
<DOMAIN> by specfirst.gen.sdtm)" or absent_reason's words, and the third
form named in point 2 and in SME-140.

### 2 (does not block): footnote labels for the layout kinds other than `analyses`

`_row_labels` (compiler.py:1128-1147) reads `label` from an item of an
`analyses` block and from a row of draft 0 (`analysis`, `total_analysis`).
Other layout v0 rows carry no `label`:
- `statistics` and `groups` in demographics name themselves by `section`,
  so the footnote gives the ARS analysis name instead of the row label. The
  probe prints "Not shown: Summary of Age (years); Summary of Age group";
  the table's rows read "Age (years)" and "Age group".
- An analysis nested in a row gives no label at all: `terms.nested`, the
  analyses of `by_groups`, `parts.*.analysis`. Without AESOC the SOC/PT
  table loses its PT rows with the SOC row, and the footnote names only the
  SOC analysis.
- When no removed analysis has a label, `shown` is empty and no footnote is
  written (compiler.py:1109-1110). The rows then go with a warning only.

ADR-014's point 2 promises "the labels of the rows taken out". No generated
kit or pilot reaches this today: only the AE summary loses rows on a
realistic gap, and its labels are right (tests and probes). Fix:
- read `section` before the analysis name;
- or say in point 2 and in SME-140 that rows of those kinds are named by
  their analysis.

### 3 (does not block): ADR-014 does not say that `--sdtm-columns` also proves the binds on that SDTM

cli.py:394-395 passes the columns to `bind_tables`, so each mutation compile
is made on the given SDTM. The report says what follows (fix-2.md:300-304)
and the probe confirms it on slice-kit-004:
- the kit lacks QS and its AE summary is on the efficacy set;
- pop.efficacy.rule's alternative post_baseline_records_of_scales leaves
  ADSL.EFFFL out, and with it the header of Out_AESUM;
- so with the option pop.efficacy.rule also binds Out_AESUM (the report's
  words; the probe shows the mutation compile behind it).

The bind is true for that data. But ADR-014.md:273-289 says only that the
compile reads the columns "as the scorer does". The scorer never calls
`bind_tables`: its compile binds ADaM columns only (score/rounds.py:650). And "every compile whose SDTM has every variable the
specs read, gives the files it gave before" holds for the ADaM, ARS and
layout files, not for compile.json and the ARS descriptions: there an
alternative the study did not take can read a gap. The CLAUDE.md line
(CLAUDE.md:14) says nothing of binds either.

Fix: a sentence in point 3, for example: "the binds of compile.json are
proven on the same columns, so an alternative that reads what the SDTM lacks
binds what it would take out".

### 4 (does not block): two statements of ADR-014's amendment are loose

- ADR-014.md:249, "for any of the six carried variables of AE that SDTMIG
  does not require": the house's ADAE parent (adam/adae.yaml) reads nine AE
  variables that SDTMIG v3.4 does not require as gen.sdtm lists them
  (AEACN, AEBODSYS, AEENDTC, AEOUT, AEREL, AESDTH, AESER, AESEV, AESOC), and
  test_sdtm_gaps.CARRIED lists seven. Name the six, or say "each".
- ADR-014.md:286, "(it writes every variable it lists; ...)": gen/sdtm.py:305
  (`_M1_ONLY`) leaves VSTPT and VSTPTNUM out of every slice study, and
  test_ae_column_gaps.py:218 asserts that kit 4's VS lacks VSTPT. Say "every
  AE variable it lists", which is what the argument needs.

### 5 (does not block): rule R8, the #64 evidence rests on scripts the report does not give

- fix-2.md:116 (`python scorer64.py ...`) and fix-2.md:333
  (`python pilotreach.py <checkout>`) run scratch scripts whose text is
  neither in the report nor in the repository. fix-2.md:140 and 154 put a
  description where a command should be: "(the ADaM run ... as
  score.candidate runs it)".
- Some outputs are paraphrased rather than printed: fix-2.md:184
  "(nothing: ...)", 311-315 "the same bytes" (cmp prints nothing),
  340-341 "(no difference)".
- Two claims show no output: fix-2.md:109-110 (the task of condition
  `catalog` is the same on main) and 158-159 (the fix's plain compile fails
  the same way).

The unit tests hold the same claims, so nothing rests on these alone. Fix:
give each script's few lines, or the functions it calls, in a text block,
and print what the tools print (`cmp ...; echo $?`; `sha256sum` of both task
manifests).

### 6 (does not block): rule R5, branches no test reaches

- The absent half of the propagation through referencedAnalysisOperations
  (compiler.py:1061-1072, `for causes in (dropped, absent)`). In every house
  template a percent's numerator is the analysis itself, and its denominator
  reads the same variable or none (An_AESUM_N, An_DM_<var>_N). So the loop
  never adds an analysis in any of the three test files: a plant that drops
  `absent` from that tuple would pass them all.
- The draft-0 branch of `_row_labels` (compiler.py:1144-1146).
- The refusal of `sdtm_columns` for a folder without Parquet files
  (compiler.py:356-358).

Fix: one test that plants, in a compiled family, an analysis that refers to
one reading a missing column, and asserts that it goes and that its row is
named. The other two are one line each.

### 7 (does not block): details

- (a) `knowledge.SLICE` (knowledge.py:38) is read by nothing, and
  test_m1_notes.py:36 keeps its own copy. Use it in the test, or drop it.
- (b) cli.py:399-400 now prints every warning of the compile. This includes
  those `arstext.annotate` adds without the option (arstext.py:237), so
  stdout changes for some compiles without `--sdtm-columns`; their files do
  not. "Without the option nothing changes" (ADR-014.md:276-277) holds for
  files: say so, or leave it.
- (c) score/candidate.py:52-53 says "a table left with no row is not
  produced". The code also leaves it out when its header count goes. The
  same holds for the CLAUDE.md line.

### 8 (does not block): for information, the six items to prune now reach M1 runs with notes

The base session approved rendering the six items as catalog@3 states them
(fix-2.md:215-235). The report's Limits (fix-2.md:363-375) could add one
consequence: until catalog@4 drops them (point D), a run of condition
`notes` on an M1 kit reads six items whose only evidence is held out (Tier C
pilot). A held-out M1 score with notes should be read with that in mind, as
for the three items already in the slice's notes.

## Verdict

SIGNED (pass 1) of `e3a17fd`, with docs/reports/fix-2.md as it stands in the
worktree: no finding blocks. The merge still waits for the gates and
`make test` of the commit of record, with the report's placeholders filled
(Pass 2). Findings 1, 3 and 4 are a line of code and a few sentences each,
and are worth taking in this track. The rest are recommendations.

Signed: fresh-context reviewer, 2026-12-14

# Pass 2

Reviewer: the same agent, 2026-12-14. Subject: `git diff e3a17fd 0eb1457`
(the fixes after pass 1) and the merge `0ef1a52` (origin/main at `eb99e42`,
catalog@4 frozen), with docs/reports/fix-2.md as it stands in the worktree
(not committed). Line numbers are those of `0ef1a52`, and of the worktree
for the report. The report's placeholders are still not findings.

## Scope and method

Read in full: the diff `e3a17fd..0eb1457`. That is compiler.py
(`_rows_taken_out` in place of `_row_labels`, and `absent_footnote`), the
three new tests, test_m1_notes.py, candidate.py, ADR-014, SME-140 and
CLAUDE.md. Also read: the merge's side of CLAUDE.md and
docs/state/sme-review.md, and the report draft.

Commands (light only; nothing written to the checkout, the cache or a kit):

```text
$ git log --oneline -3; git status --short
0ef1a52 (merge of eb99e42) on 0eb1457 on e3a17fd; ?? docs/reports/fix-2.md, ?? docs/reports/fix-2.review.md
$ git diff --stat e3a17fd 0eb1457
7 files changed, 158 insertions(+), 40 deletions(-)
$ git diff --stat eb99e42 0ef1a52
the 20 files of fix-2 and nothing else (2654 insertions, 57 deletions); under skills/ only the
five new SKILL.md; nothing under src/specfirst/harness/kept/ or src/specfirst/gen/
$ git diff eb99e42 0ef1a52 -- CLAUDE.md docs/state/sme-review.md
CLAUDE.md: the compile line only; sme-review.md: SME-140 beside SME-130 in the header,
"95 points" (38 + 5 + 7 + 37 + 6 + 1 + 1), the section "Track fix"
$ specfirst run skills
skills: rendered, Agent Skill format, no leak of the store
notes: every item has its evidence, and no new item of a draft was learned from held-out evidence alone
exit 0
$ specfirst run provenance
catalog@1 to catalog@4 (catalog@4: 542 items, 25 new, 5 removed; held out 20); to prune: the same 9; provenance: ok; exit 0
$ grep -n "    <item>:" standard/provenance/catalog@4.yaml   (the six items to prune of the new units)
710, 1143, 1175, 1618, 1638, 1646: all six are items of catalog@4 (its list `removed:` starts at 2235)
```

Probes, by scripts in `<scratch>`, in memory:

```text
the three new tests of test_ae_column_gaps.py, called on the code and on three plants (the
compiler's source changed in memory and run again in its own namespace; no file written):
                                     refers_to_one   named_by_its_section   without_sdtm_files
  0ef1a52 as it is                   passed          passed                 passed
  no propagation of the absent       FAILED (279)    passed                 passed
  no "section" in the label          passed          FAILED (317)           passed
  pass 1's "(not a variable of ...)" passed          FAILED (317)           passed
m1-kit-001, compile only, its SDTM columns minus one variable (as in pass 1):
  DM.RACE      "Not shown: Race, because the SDTM DM has no RACE (Expected in SDTMIG v3.4)."
  DM.AGE       "Not shown: Age (years); Age group, because the SDTM DM has no AGE (...)."
  VS.VSSTRESN  "Not shown: Weight (kg); Height (cm); Body mass index (kg/m2), because ...";
               Out_VS not produced, as before
  AE.AESER     as in pass 1
  AE.AESOC     "Not shown: Subjects with an event by system organ class, because ..."
               (a block of terms has no label or section: its analysis's name)
```

## The findings of pass 1

- 1: settled. `absent_footnote` (compiler.py:1116-1125) gives no
  parenthesis for a variable gen.sdtm does not list. The warnings keep
  `absent_reason`'s hedged words. ADR-014's point 2 (ADR-014.md:276-278)
  and SME-140 name the form. The test of the block (test_ae_column_gaps.py,
  the QS case) fails on pass 1's wording (probe).
- 2: settled. `_rows_taken_out` (compiler.py:1128-1163) takes out what
  `rows_without` takes out: the same test per row, and per item of a block
  with the block's other keys. It names each row as the table shows it:
  label, else section, else its analysis's name, also when the reader is a
  p-value part or a nested term.
  - Every row taken out has a name, so a variable that costs a row always
    gets its footnote.
  - The probe now prints the demographics rows by their sections.
  - A block of terms is named by its analysis. Its nested preferred terms
    go with it and are not named apart; they are data-driven, and point 2
    says so.
- 3: settled. ADR-014's point 3 (ADR-014.md:281-290) says the binds are
  proven on the same columns and that compile.json can differ when no row
  goes. The CLAUDE.md compile line says "proves the binds on them too".
  See N2 for the last sentence that still reads otherwise.
- 4: settled. ADR-014.md:252-253 ("any variable of AE that the house ADAE
  reads") and 297-298 ("no generated SDTM lacks a variable of AE").
- 5: partly settled; does not block.
  - The two scratch scripts are now described where their output stands
    (fix-2.md:134-141, 349-355).
  - Still descriptions or paraphrases, not printed output: fix-2.md:168 and
    182 (the ADaM run), 212, 341-344 and 371-372. Still without output:
    131-132 and 186-187.
  - The report records this in its Limits (fix-2.md:409-411). The unit
    tests hold the same claims.
- 6: settled. Three tests (test_ae_column_gaps.py:241-325), on a family
  made by hand, so no kit is needed.
  - They cover: the propagation of the absent through
    referencedAnalysisOperations; a block named by its section, with the
    no-core form; `sdtm_columns` refusing a folder without Parquet files,
    and a missing folder.
  - Each fails on main (fix-2.md:80-85) and on its own plant (probe above;
    the report shows the first plant at fix-2.md:86-89).
  - The draft-0 branch of pass 1 is gone. A row with `label` and
    `analysis` is the first test's case.
- 7: settled.
  - (a) test_m1_notes.py:72 holds `knowledge.SLICE`.
  - (b) fix-2.md:328-329 says that stdout changes and the files do not.
  - (c) candidate.py:53 and CLAUDE.md:14 say "no row or no header count".
- 8: settled, at fix-2.md:406-408, but see N1: the line names catalog@4.

## New in pass 2

### N1 (does not block): the texts that wait for catalog@4 to prune were overtaken by the merge

The merge brings catalog@4 frozen, and catalog@4 keeps all six items to
prune of the new units (standard/provenance/catalog@4.yaml: 710, 1143,
1175, 1618, 1638, 1646; none under `removed:`). A frozen version never
changes, so dropping them now takes a later version. Several lines still
say catalog@4 will do it:
- fix-2.md:9, "stays with catalog@4 (point D of the review list)";
- fix-2.md:406, "Until catalog@4 drops them";
- test_m1_notes.py:41, "point D of catalog@4 drops them";
- docs/state/fix2.md:18, and line 48 of its uncommitted edit in the
  worktree.

The notes render from the default pair (catalog@3, open-default@3)
whatever catalog@4 holds, so the code and the skills are unaffected. Fix:
say that the six stay until a version after catalog@4 drops them and the
default pair moves to it.

Report details in the same pass:
- fix-2.md:390-392 gives the light set before the merge (2092 files, 231
  rows). The coordinator's run on `0ef1a52` gives 2097 and 232.
- fix-2.md:68-70 still leaves out the one test of test_m1_notes that
  passes on main (the kept dry run's skills).

### N2 (does not block): one sentence of ADR-014's "What stays" still reads against point 3

ADR-014.md:294-296 says "every compile whose SDTM has every variable the
specs read, gives the files it gave before". Point 3 now says compile.json
can differ even when no row goes. The two agree only if "files" means the
ADaM, ARS and layout files, or if "before" means the scorer's build, which
writes no compile.json. Saying "the ADaM, ARS and layout files" removes the
doubt.

For information: the status line (ADR-014.md:241-244) records that the
approved text was made more precise after the review and that the base
session was told. The base session confirms that text when it merges.

## Verdict of pass 2

SIGNED (pass 2) of `0ef1a52`, with docs/reports/fix-2.md as it stands in
the worktree: no finding blocks. Findings 1 to 4 and 6 to 8 of pass 1 are
settled, and 5 is recorded. N1 and N2 are a few words each in the report,
one test comment, docs/state/fix2.md and ADR-014. The merge still waits
for `make test` and the clean-clone gates of the commit of record, with the
report's placeholders filled (below).

Signed: fresh-context reviewer, 2026-12-14

## Gate logs

(Left open for the logs of `make test` and of the clean-clone gates
read-2a, read-2b, exam-1, read-1a and std-2d on the commit of record.)

# Pass 3

Reviewer: the same agent, 2026-12-15. Subject: `git log 42f8b26..0386295`:
`4e05ecf` (the footnote step), the merges `9255205` (main `3096574`,
gen-f8) and `96014f9` (main `5c7bef6`, gen-f8b), and `0386295` (exam-1's
seen-list plant); the claim that the runs on `9255205` stand for
`0386295`; and, not committed, docs/reports/fix-2.md, docs/state/fix2.md,
CHANGELOG.md and the three gate logs of `9255205`. Line numbers are those
of `0386295`, and of the worktree for the uncommitted files. The report's
placeholders (VERDICT, EXAM1B, READ1A, STD2D) are not findings.

## Scope and method

Read in full: `git show 4e05ecf`, `git show 0386295` (gate1.py, the test,
lesson 236), `git diff 3096574 5c7bef6 -- src/specfirst/gen/` (the code
the second merge brings), the report's sections Tests first, Gates, Limits
and Merge note, the diffs of CHANGELOG.md and docs/state/fix2.md, and the
summaries and the sections seen list, skills and kept run of the three
logs.

Commands (light only; nothing written to the checkout, the cache or a kit;
the probes run from `<scratch>`):

```text
$ git diff eb99e42 4e05ecf -- . ':!docs/lessons.md'   against   git diff 5c7bef6 96014f9 -- . ':!docs/lessons.md'
3052 lines each; the same patch once the index lines and hunk offsets are dropped
$ git diff --stat 3096574 9255205; git diff --stat eb99e42 4e05ecf
21 files changed, 2659 insertions(+), 57 deletions(-)   (both)
$ git diff --stat 96014f9 0386295
docs/lessons.md (1 +), src/specfirst/exam/gate1.py (25 +-), tests/unit/test_exam1_seen_plant.py (70 +)
$ git diff --stat 9255205 0386295
16 files: the three above and gen-f8b's: src/specfirst/gen/errors.py (new), kits.py,
plant_demog.py, plant_socpt.py, tests/unit/test_gen_parts.py, test_gen_plant_demog.py,
test_gen_plant_limits.py, docs/reports/gen-f8b.*, docs/state/gen.md, lessons row 234
$ git show -s c6bd75b; git merge-base --is-ancestor c6bd75b cbe417c
c6bd75b 2026-12-14 #37: the four dev kits of ADR-016 marked seen (kits/seen.yaml only); in cbe417c: yes
$ pytest -q -p no:cacheprovider tests/unit/test_exam1_seen_plant.py          # 0386295
3 passed in 7.22s
$ (gate1.py of 5c7bef6 put in place of the module by a pytest plugin) pytest -q -p swapgate1 tests/unit/test_exam1_seen_plant.py -rf
E       assert (1 == 1 and False)
E        +  where 1 = len(['  planted, a row with a kit ID, a train split and no date: NOT REFUSED: '])
E       AttributeError: <module 'specfirst.exam.gate1' from '<scratch>/gate1_main.py'> has no attribute 'plant_seen_row'
FAILED tests/unit/test_exam1_seen_plant.py::test_the_plant_adds_its_row_whether_the_list_is_empty_or_not[rows]
FAILED tests/unit/test_exam1_seen_plant.py::test_a_plant_that_changes_nothing_fails_the_check_by_name
2 failed, 1 passed in 4.57s
$ (plant: gate1.py with "== good" made "is None", so NOT PLANTED never fires) the same command
E       AssertionError: assert ('  planted, a row with a kit ID, a train split and no date: ' + 'NOT PLANTED: kits/seen.yaml did not change') in [...]
FAILED tests/unit/test_exam1_seen_plant.py::test_a_plant_that_changes_nothing_fails_the_check_by_name
1 failed, 2 passed in 4.66s
$ SPECFIRST_STRICT=1 python -m pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider   # 0386295
compared 376 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
1 passed, 5 deselected in 12.56s
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 2113 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main      # origin/main is 5c7bef6
lessons: 236 rows, numbered 1 to 236, and none of the new ones is on origin/main
$ python -m specfirst.release check                      # with the worktree's CHANGELOG.md
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 8 commits, 40 files, 2797 lines scanned; 0 findings
$ (each uncommitted file, and this review) non-ASCII bytes, CR bytes, a home folder or an e-mail address
0 in each; the logs name only /tmp/specfirst-clean-*, the report /root/scratch/*
```

Each exited 0, except the two probe runs, which fail as shown. I did not
check the CI run numbers (no gh in this session); they are the
coordinator's.

## What changed since pass 2

- `4e05ecf` (lesson 235): correct. `_add_footnotes` already returned when
  there were no notes (compiler.py:1169-1170), so the guard at
  compiler.py:1110-1111 changes no compile that ran before. It only stops
  the lookup `elements["outputs"]` that raised on the family made by hand
  in test_pending_v0 (the pending path, which writes no note). See P3 for
  the `.get`.
- The merges: each takes main as it is and adds fix-2's patch unchanged
  (the compare above). The only file with a conflict, docs/lessons.md, has
  fix-2's rows renumbered after main's last (234, gen-f8b; then 235 and
  236), and the lessons check passes. The merges lost or changed nothing
  of fix-2.
- `0386295` (lesson 236): correct, and in scope.
  - `plant_seen_row` (gate1.py:369-375) loads the rows, appends
    `PLANTED_SEEN_ROW` (gate1.py:55-57, the row the old text held) and
    writes them back with `splits.write`.
  - `seen_list` (gate1.py:378-392) fails the check by name, "NOT
    PLANTED", when the planted file equals the copy, and restores the
    copy afterwards.
  - Nothing else in src/specfirst/exam/ changed: only `seen_list`, the
    new function and the new constant.
  - R5 holds, and I reproduced it. On main's gate1.py the case `[rows]`
    fails on NOT REFUSED, and the second test fails because
    `plant_seen_row` does not exist. `[empty]` passes there (the old plant
    still worked on `seen: []`). A plant that removes the NOT PLANTED
    branch fails the second test.
  - Lesson 236's facts check out: c6bd75b (2026-12-14) changed only
    kits/seen.yaml, and it is in fix-2's own base `cbe417c`, so exam-1
    failed there too.
- The three logs (`9255205dd8fb`, clean) agree with the report's table and
  its make test line:
  - read-2a: 19 checks PASS;
  - read-2b: 15 checks PASS;
  - exam-1: 10 checks PASS and 1 FAIL (`seen list`: its first plant NOT
    REFUSED);
  - `4328 passed, 109 deselected` in the unit-test check of each.

## The findings of pass 2

- N1: settled. fix-2.md:11 and :577-579, docs/state/fix2.md:23-25 and
  test_m1_notes.py:40-42 now say that catalog@4, frozen, keeps the six
  items and that a later version prunes them. The light-set numbers are
  those of `9255205`. fix-2.md:76-79 names the slice skills of
  test_m1_notes among the 17 tests that pass on main.
- N2: settled. ADR-014.md:292-298 now says that a compile whose SDTM has
  every variable keeps the ADaM specs, analyses, outputs and layouts, and
  that its binds follow point 3. The status line (ADR-014.md:238-244)
  covers this change as "the last paragraph".

## New in pass 3

### P1 (does not block): the runs on `9255205` stand, but the report gives a weaker reason than the real one

The claim, as the base session put it, is that `0386295` touches only
gate1.py, its test, the lesson and docs.
- That is true of the commit `0386295` itself.
- `git diff 9255205 0386295` also holds gen-f8b's code from main
  5c7bef6: src/specfirst/gen/errors.py (new), kits.py, plant_demog.py,
  plant_socpt.py, and three tests.
- fix-2.md:515-520 covers that code with gen-f8b's byte compare ("every
  study written again with the same bytes"). That compare is over
  gen-f8b's corpus of 199 studies: those of the gates gen-1a, gen-1b and
  gen-2c, 160 sweep seeds and the base session's seed
  (docs/reports/gen-f8b.md:317-368).
- The corpus holds none of the kits that fix-2's gates write: kit 4 of
  the seed gen-2a (read-2a, read-2b), the ten kits of that seed (read-1a)
  and kit 6 of it (exam-1). std-2d reads only the pilot.

The runs stand all the same. I checked each of these reasons:

- The kits of the seed gen-2a are slice kits. `probes.chosen` picks the
  probes that the slice units need, and no slice probe is a key of
  `plant_demog.RECIPES`, `plant_demog.LATE` or `plant_socpt.RECIPES`. A
  part `<probe>@<family>` is planted only in a study of the scope m1
  (probes.py:1295-1297). So no recipe that gen-f8b changed runs in these
  kits.
- Where such a recipe does run, `_arm_column` (plant_demog.py:176-188)
  returns the same column as before whenever an arm's own subjects stand
  in one column. Its result differs only when they stand in two.
- Callers still use the name `kits.KitError` (now imported from
  gen/errors.py), and it is still a RuntimeError. `PlantLimit` is a
  RuntimeError, like the errors it replaces.
- `GENERATOR` (gen/__init__.py:42) does not change. The unit hashes cover
  neither src/specfirst/gen nor src/specfirst/exam (harness/units.py:67-69).
  src/specfirst/compile and src/specfirst/machine are the same at both
  commits, so the machine hash is the same too.
- Every gate's check `unit tests` is the same `pytest -m "not evidence"
  -q`. On `0386295`, the exam-1 rerun on a clean clone runs it, with
  gen-f8b's tests and test_exam1_seen_plant.py. Lesson 231's A5 check
  passes on `0386295` (above).

Suggested wording for fix-2.md:516-517: "gen-f8b, gated on its own
track: every study of its corpus of 199 written again with the same
bytes; the kits of the seed gen-2a, which read-2a, read-2b and read-1a
write, are slice kits and run none of the recipes it changed; GENERATOR
and the unit hashes unchanged".

### P2 (does not block): texts ahead of their results, or stale

- docs/state/fix2.md:13-15 says read-1a and std-2d are gated on
  `9255205`, and exam-1 on `0386295`. Those runs have not ended. Make the
  line true, or reword it, before the commit.
- fix-2.md:127 says "`make test` at the commit of record:" above a run
  on `9255205`. The commit of record is `0386295` (fix-2.md:4).
- fix-2.md:522-540 shows the light set on `9255205`, with 234 lessons. On
  `0386295` the lessons check gives 236 rows, and A5 compares 376 files
  (above). Show these, or say that the set stands for `9255205` only.
- fix-2.md:580-583 says pass 1's findings were fixed in `42f8b26`. They
  were fixed in `0eb1457`. `42f8b26` holds N1's test comment and N2; N1's
  other texts are in the worktree's report and state.
- fix-2.md:592 says "CHANGELOG.md (two lines under Fixed)". It now has
  three bullets.
- fix-2.md:450-451: the excerpt of exam-1's log drops the four lines per
  unit between "16 rows, 4 kits" and "seen list: ok", without a cut mark.
  Pass 1's finding 5 asked for cut lines to be marked.
- For information: the commit message of `4e05ecf` says "Lesson 233". The
  row is 235, after the two merges renumbered it as CLAUDE.md asks. No
  need to rewrite history for this.

### P3 (does not block): the `.get("outputs") or []` of `4e05ecf` tolerates more than the test needs

The guard `if notes:` alone fixes the failing test, because the pending
path writes no note. `elements.get("outputs") or []` (compiler.py:1111)
goes further. In elements without outputs, a footnote "Not shown: ..."
would leave the ARS without a word, while the layout still gets it
(compiler.py:1112-1113). No compile builds such elements today: every
compile writes outputs. But lesson 236, in the same branch, asks that a
step that does nothing fail by name. With `elements["outputs"]` inside the
guard, that case would fail loudly. This change is optional and needs no
new gate, since it changes nothing on any input that runs today.

## Verdict of pass 3

SIGNED (pass 3) of `0386295`, with docs/reports/fix-2.md,
docs/state/fix2.md, CHANGELOG.md and the three logs of `9255205` as they
stand in the worktree. No finding blocks.
- `4e05ecf`, the two merges and `0386295` are correct.
- N1 and N2 of pass 2 are settled.
- The runs on `9255205` stand for `0386295` (P1).

The merge still waits for these:
- read-1a and std-2d pass on `9255205`;
- exam-1 passes on `0386295`, with its check `seen list`;
- CI passes on `0386295`;
- the placeholders are filled, and P2's first point is made true.

Signed: fresh-context reviewer, 2026-12-15

## Gate logs (pass 3 addendum)

Reviewer: the same agent, 2026-12-15. Subject: the three logs that were
still running at pass 3, and the lines of docs/reports/fix-2.md and
docs/state/fix2.md written for them and for pass 3's findings. All of it
is uncommitted. HEAD is still `0386295` and origin/main is still
`5c7bef6`, so there is no new merge.

```text
$ head -1; tail -1; the summary lines (PASS / FAIL) of each log
fix-2.read-1a.9255205.gate.log  gate read-1a at commit 9255205dd8fb9f6e674de6978cf5038bc12da71c (clean)
                                GATE read-1a: PASS; 14 PASS, 0 FAIL; unit tests: 4328 passed, 109 deselected
fix-2.std-2d.9255205.gate.log   gate std-2d at commit 9255205dd8fb9f6e674de6978cf5038bc12da71c (clean)
                                GATE std-2d: PASS; 11 PASS, 0 FAIL; unit tests: 4328 passed, 109 deselected
fix-2.exam-1.0386295.gate.log   gate exam-1 at commit 0386295c0610868c2204cf9d7bfa9e7ef4a31915 (clean)
                                GATE exam-1: PASS; 11 PASS, 0 FAIL; unit tests: 4338 passed, 109 deselected
$ sed -n 161,175p fix-2.exam-1.0386295.gate.log   (cut: the four lines per unit, three long lines)
== [7/11] seen list: specfirst gen seen; kit 6 of a throwaway seed marked seen in a scratch list
seen list kits/seen.yaml: 16 rows, 4 kits
seen list: ok
  planted, a row with a kit ID, a train split and no date: refused (kits/seen.yaml: row 17: the kit is not 64 hexadecimal digits (its seed_sha256))
  planted, a seed file of fewer than 32 characters (the gate seed): refused (...)
  planted, the wrong seed file: refused (...)
  planted, a unit no catalog has: refused (...)
  planted, the same kit and unit again: refused (the kit is already seen for tfl-ae-summary)
-- PASS seen list (0.3 s)
$ (each of the three logs, fix-2.md, docs/state/fix2.md, CHANGELOG.md, this review)
  non-ASCII bytes, CR bytes, a home folder or an e-mail address; final newline
0 in each; each ends in LF; the logs name only /tmp/specfirst-clean-* and /tmp/specfirst-exam1-*
```

Other things I read in the logs:
- read-1a, check "kits of gen-2a": the 10 kits of the seed gen-2a, with
  generator gen-1b.1. It reports "disagreements with the matrices of the
  kits: 0" and "the checks fail on their planted defects: yes".
- std-2d: "by result" passes, twice with the same problems. "reproducible"
  rebuilds 137 builds with the same bytes as the matrix. "planted
  defects" gives `4 passed`.
- The unit counts agree with CI: 4328 = 4290 + 38 skipped on `9255205`,
  and 4338 = 4300 + 38 skipped on `0386295`. The difference of 10 is
  gen-f8b's tests and test_exam1_seen_plant.py.

The report's new lines match the logs:
- The Verdict (fix-2.md:13-15).
- The gate table's rows for exam-1 (`0386295`), read-1a and std-2d. Each
  check the table names is in the log's summary.
- The excerpt of exam-1's log on `0386295`. Its lines 1, 161 to 175 and
  237 are as quoted, with the cuts marked.
- The unit-test counts.
- I did not check the CI run numbers (no gh in this session).

docs/state/fix2.md:13-19 now says "(pass)" for each run, and so it holds.

Pass 3's findings:
- P1: settled. fix-2.md:536-544 gives the reason the runs on `9255205`
  stand: the corpus of 199, slice kits that run no changed recipe,
  GENERATOR and the unit hashes, std-2d on the pilot, and the exam-1
  rerun with the whole unit suite.
- P2: settled, every point.
  - The state line holds (above).
  - make test is labelled `9255205` (fix-2.md:129).
  - The light set ran on `0386295`, with 236 lessons and 2113 files, as
    in pass 3.
  - The Limits give each fix its commit.
  - The merge note says three bullets under Fixed.
  - The cuts of the exam-1 excerpt on `9255205` are marked
    (fix-2.md:451-461).
  - The message of `4e05ecf` is recorded under Limits.
- P3: not taken, and the reason holds. The compile builds every family's
  elements with each list of `ARS_LISTS`, `outputs` among them
  (compiler.py:947). `_without_what_is_gone` has one caller in src/
  (compiler.py:973). Only test_pending_v0 calls it with a family made by
  hand. Leaving compiler.py as gated is the better choice.
- For information: "line 373" at fix-2.md:463 is a line of gate1.py at
  `9255205`, where the old replacement stood. The paragraph is about
  that run, so it is correct as written.

The signature of pass 3 stands. SIGNED of `0386295`, with the report,
the state file, CHANGELOG.md and the six logs as they stand in the
worktree. No finding blocks the merge: every gate the brief names passes
on its commit, and CI passes on `9255205` and `0386295`.

Signed: fresh-context reviewer, 2026-12-15
