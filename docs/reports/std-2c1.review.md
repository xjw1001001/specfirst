# std-2c1: review (rule R7)

- Package: std-2 (PLAN.md section 13.4), part std-2c, first half std-2c1
  (ADR-024), track std
- Commits reviewed: `44e076a`, `fc56396`, `c249dc1`, `20c77c3`, `96e7a99`,
  `3a325c4` (code and standard) and `9b353a6` (report, gate log, state;
  docs only), against main `5bf0803` (`git diff 5bf0803 9b353a6`, 239
  files)
- Reviewer: a fresh context
- Date: 2026-12-05

## What I checked and how

- Read CLAUDE.md (R1 to R11, the gotchas), PLAN.md 13.4 (std-2) and the
  amended 4.3 and 4.5, ADR-024 (status, decisions 1 to 9, the owner's
  answers), the amendment of std-2c at the end of ADR-003, ADR-025
  (decisions 3 and 4, the sockets), ADR-020 (versions), the report, its
  gate log and the new lines of docs/state/std.md.
- Frozen versions: `git diff 5bf0803 9b353a6 --stat` on
  standard/catalog@1, catalog@2, houses/open-default@1, open-default@2 and
  standard/methods is empty, and `git rev-parse 9b353a6:standard/<folder>`
  gives the four trees standard/versions.yaml records (a25d42c, 1a3dcc6,
  7ac0f4f, 550cb66). standard/schemas/ gains decision-record.v1 and its
  examples only; PLAN.md changes in 4.3 and 4.5 only (ADR-024, point C).
  versions.yaml adds `record` lines, outside the frozen folders.
- Migration and backlog: `git diff --no-index --stat` of catalog@2 against
  catalog@3 and of open-default@2 against @3. Every changed entry or
  template of catalog@3 has its line (20: 8 alternatives added, 9 changed,
  2 units, 1 term, as the gate prints), and every change of the house has
  a record (i04.no-start-choice, i16.ars-from-records, i17.dtype-null,
  i17.positions-refused, i17.timepoint-handling, i17.eot-last-visit,
  i21.no-visitdy, i23.layout-v0; i23.relative-decimals waits).
- Read in full or line by line: machine/layout.py; the diffs of
  machine/grid.py, compile/compiler.py (FRAGMENT_INPUTS, the checks and
  `_drop_checks`, `without_layers`, `_composed`, `_left_out`'s lookups and
  row templates, `_output_id`, `_rows_without`, the wait condition,
  `prune_terms`), compile/checks.py (`_without_problems`, sponsor terms and
  documents in `ars_problems`, `_v0_problems`), compile/template.py,
  house.py, versions.py, catalog.py, cli.py; compile/arstext.py,
  compile/records.py, the SME-37 part of machine/smefacts.py,
  gen/layoutcheck.py and the gate std-2c1 in gates.py; the four layout
  templates of open-default@3, its ADVS and ADAE parents and the
  no-VISITDY layer; the entries and templates of bds.eot.record,
  bds.timepoint.handling, ae.teae.no_start, trt.end.source,
  pop.efficacy.rule, tfl.ae.socpt.sort, tfl.ae.socpt.threshold,
  tfl.columns.total, tfl.decimals.rule, tfl.pvalue.format; the record
  schema v1; tests test_layout_std2c.py, test_arstext.py, test_records.py,
  test_catalog3_on_tiny.py (fixtures, checks and the end-of-treatment
  test) and the changed defect tests.
- Layout draft 0 unchanged: the rows of draft 0 (open-default@1 and @2,
  layout/*.yaml) have the kinds count_percent, continuous and categorical,
  never `header` or `analyses`, and no top-level `layout` key. So
  `_rows_without` and the new wait condition reduce to the old code, and
  `checks.layout_problems` takes the old branch. In grid.py every changed
  path gives the old ARD row and pattern when a layout has no total, zero,
  frequency sort, threshold, `below` or `relative`; `cell_rows` with the
  row's own template names every part, as before.
- Gate evidence: build/gates/{std-2c1,real-3,std-2b}/clone/gate.log each
  begin "at commit 3a325c472d30... (clean)" and end in PASS; the std-2c1
  clone log equals docs/reports/std-2c1.gate.log (diff after stripping CR:
  no difference). `git diff --stat 3a325c4 9b353a6` lists the report, the
  log and docs/state/std.md only.
- One run of mine, under the lock (`flock /run/lock/specfirst-heavy.lock
  taskset -c 0-3 python pending_v3.py`, a scratch script): the base vector
  of (catalog@3, open-default@3) with one decision pending, compiled with
  `pending=True`, its layouts listed and `checks.layout_problems` run.
  `ae.related.values`: the AE summary keeps An_AESUM_ANY, SERIOUS, FATAL,
  DISCONTINUATION, pending `ars:An_AESUM_RELATED`,
  `ars:An_AESUM_SERIOUS_RELATED`; `demo.bmi.rule`: the BMIBL statistics
  block goes, pending its analysis and its twin; `demo.age.groups`: the
  AGEGR1 groups block goes; `pop.safety.rule`, `ae.teae.no_start`: pending
  `output:Out_AESUM`, `output:Out_AESOCPT`; `bds.eot.record`: pending
  `adam:ADVS`, no vital signs layout. Layout problems: none in any case.
- `python -c "print(sorted(['eGFR decreased','Fatigue'])); print(sorted(
  ['eGFR decreased','Fatigue'], key=lambda t:(t.upper(), t)))"` prints
  `['Fatigue', 'eGFR decreased']` then `['eGFR decreased', 'Fatigue']`
  (F3).
- Pilot 7's ADVS specification in the fetch cache, read only
  (cdiscpilot01/spec/yamaa/advs.yaml:863, 900): the end-of-treatment row
  is filtered `_RANK = 1 AND _SRC_AVISITN > 2` and takes `_AVISITN_OUT:
  99.0`, as the report says.
- Searched tests/ for a planted defect of each new check, by its message
  (F4).
- Not run: no gate, no full test suite, no build of the pilot, no kit
  generation, no smefacts, no CDISC CORE.
- Found right, no finding:
  - layout.py: the new keys are validated with every problem reported at
    once; `_total_problems` holds each twin to the same method and the same
    groupings with the column grouping swapped, over the analyses the
    columns of the groups show (`in_group_columns`), denominators and the
    header count included; statistics blocks that list columns, or compare
    the groups, need no twin and leave the total cell empty in the grid.
  - grid.py: the threshold reads the percent at full precision, 0 to 100
    (the toy's 25.0 and 33.3), in the columns of the groups only, and shows
    an organ class when one of its terms is shown, as tfl.ae.socpt.threshold
    defines; `descending` sums over the arms, as descending_frequency_total
    says ("over all arms"); `below` replaces a value under 10^-d (0.0004
    gives "<0.001", 0.001 gives "0.001", tested); `relative` is refused with
    the backlog's name and shows the mask in a shell; the zero cell lists
    only the ARD rows of the parts it names, and `compare_reference` and
    build.csr_against use the same template.
  - compiler: `_drop_checks` takes out one check column at a time, so a VS
    without VSTPT still refuses two positions (`_NPOSVIS` stays, tested);
    ASEQ is unique per subject (PARAMCD, VSSEQ, _ROWKIND; an end-of-treatment
    row repeats one VS record).
  - arstext: the compiled ARS stays value-pure (tested); the reason reaches
    the twins through the LOPA sublists (the report's 32 of 32);
    documentRefs are one per document with NamedDestination anchors;
    unused sponsor terms are pruned; `ars_problems`' two new checks are
    planted in tests/defects/test_std1_checkers.py.
  - records: `to_v1` and the schema's ties follow ADR-024 2a to 2c, 2e to
    2h; 2i is code (`records.problems`), held on the house defaults of
    version 3 by a unit test; 2d's count (11 of the pilot's 22 conflicts
    need evidence) is held by test_records.py.
  - layoutcheck: it builds with the kit's own event and ARD and compares
    whole cells (text and ARD rows), labels, sections, indents, columns,
    titles, footnotes and the shells with the grids of gen.display; both
    plants fail it, and it fails when it compares no kit.
  - SME-37: the printed counts follow from the code; the 69 cells equal
    std-2a's count.

## Findings

### F1 (not blocking for the merge; a condition for the freeze question): the freeze section understates risks the report itself has found

report.md:372-376 calls the risk conditional: "If std-2c2 finds one of
them wrong on the pilot, the fix is a version 4." But report.md:309-323
already says the ADVS records were not tried because "two differences go
beyond form": the pilot's analysis visits leave out the ECG visits and
RETRIEVAL where `nominal_visit` takes every scheduled visit, and the
pilot's end-of-treatment AVISITN is 99 (confirmed above) where the
catalog's is 9999. The 9999 is fixed in the definition of every
alternative of bds.eot.record, `last_analysis_visit` included
(catalog@3/entries/bds.eot.record.yaml:9, 20), although that alternative
was added for the pilot's record (ADR-024, decision 7: "as the pilot's
ADVS has it"). So, on what is known now, `custom:advs-eot-last-visit` and
the ADVS visit records stay custom over version 3 unless the sockets are
amended to bridge them or a version 4 changes the catalog (a slot for the
end-of-treatment visit number, a visit subset); decision 7's "six or
seven" becomes at most four (three held, plus `ae.teae.no_start` with a
sockets amendment). Second, the house defaults of tfl.decimals.rule are
`relative_to_data` for both units (open-default@3/defaults.yaml:108-111),
so the demographics and vital signs templates of version 3 cannot be
built into a grid at all under the defaults (grid.py refuses `relative`).
i23.relative-decimals assumes a code-only fix; if the decimals of the
data have to come through the ARS (an operation per summarized row), the
house's ARS templates change and that is a version 4 too.

Why it matters: the owner decides the freeze from this section; the risk
is known, not hypothetical, and decision 7's expectation is unlikely to be
met by version 3. Fix (docs): state both points in "The risk", say that
whether 99 against 9999 and the visit subset are form (sockets) or rule
(catalog) is not settled, and say what the alternative (hold the freeze)
would buy: a chance to put the end-of-treatment visit number in a slot of
`last_analysis_visit` before it is frozen.

### F2 (not blocking; R8): the pilot by result rests on scratch scripts and an elided output, yet it is the first backing of the freeze

report.md:239-323. The scripts (`byresult3.sh`, `byresult3b.sh`,
`pilot3.py`) are in the session's scratchpad and not shown; the command of
each run is not shown; run 1's output is cut ("...", report.md:255), and
"Every group and probe line equals std-2a's run over version 2, cell count
for cell count" (report.md:261) is not backed by the lines it compares.
The report does not say how the kit's records of version 0 were read under
catalog@3 (record schema v1), nor how `ae.teae.start` (changed in meaning)
and `ae.teae.no_start` were set in run 1. The report is honest that the
runs are scratch and nothing is committed, and it bounds "not held" well;
but report.md:366-367 then uses these runs as the first of three backings
of the freeze. The byte comparison of the pilot's builds (report.md:227-237)
has no command either; there real-3's clean-clone gate on `3a325c4` holds
the pilot's grids independently, so that claim stands.

Fix: put the three scripts in the repository (scripts/, or a test marked
heavy) or paste their commands and the edits made to the kit copy into the
report; show run 1's group and probe lines and the std-2a lines they
equal; say how the records and the two emergence decisions were set.

### F3 (not blocking; code only): terms are sorted by code point, not by the catalog's alphabetical order

src/specfirst/machine/grid.py:287 (`values_of`: `sorted(found)`), 332,
340 and 341 (`ordered`: the order and the "A to Z on a tie" by `item[0]`).
tfl.ae.socpt.sort defines it otherwise: "Alphabetical order compares the
upper-cased text, then the text itself" (catalog@3/entries/
tfl.ae.socpt.sort.yaml:27-30, knowledge/tfl.ae.socpt.sort.md:30). The
house template maps `alphabetical` onto the grid's sort
(open-default@3/layout/ae-soc-pt.yaml). With MedDRA terms that begin in
lower case (eGFR decreased, pH urine increased, aPTT prolonged) the grid
puts "Fatigue" before "eGFR decreased"; the catalog's rule puts it after
(command above). Pre-existing in issue #31's terms block, harmless on the
pilot's upper-case terms; new is that the house's decision now relies on
it, and the data-driven groups block (grid.py:254-255) sorts the same way.
Fix: key `(text.upper(), text)` in `values_of` and `ordered`, a unit test
with a lower-case term, and "A to Z" defined as the catalog's in the
amendment of ADR-003 (items 5 and 7). Nothing of version 3 changes.

### F4 (not blocking; R5): three new checks have no planted defect

- checks.py:623-648 `_without_problems` (the gate's check "house
  standard"): a layer that is missing, writes a key other than columns,
  writes a column the parent does not define, or names a variable that is
  not of an SDTM input. No test plants any of them (grep of tests/ for
  their messages finds nothing).
- compiler.py:484-489: a fragment's `inputs` alias that the house reads
  from another file, or that is an ADaM dataset.
- compiler.py:519-523: a layer of the house that writes a column the parent
  spec does not define.

The positive cases run (the no-VISITDY tests, the efficacy rule on the
tiny study), so these pass; under R5 they do not count yet. Fix: plants in
tests/defects for each message.

### F5 (not blocking): the compiler's new handling of layout v0 in the pending mode has no test; I ran it

compiler.py:974-987 (`_rows_without`) and 1031-1036 (the header block in
the wait condition), stated at report.md:183-185 without output. My run
(see above) shows them right in six cases on the house templates, with no
layout problem. The header condition is redundant with these templates:
every body analysis refers to the header's count through its percent, so
the body goes with the header. Fix: a unit test with two of the cases
above (one decision that keeps part of an analyses block, one that makes
the AE families wait).

### F6 (not blocking): four statements of the report are wrong or incomplete

- report.md:337-338: the stacked vital signs headings are not "<parameter>:
  observed value". The template's heading is "{group}: observed value" in
  a by_groups block by [Grp_VS_PARAMCD, Grp_VS_AVISIT]
  (open-default@3/layout/vitals-by-visit.yaml), and grid.py:437 fills
  {group} with the visit; ADR-003's amendment (item 9) says "<visit>". This
  line is in the list for SME review, so the SME would review a text the
  table does not show.
- report.md:73-74: "by its first cited document". arstext.py:57-61 and 215
  take SPECIFIED IN PROTOCOL whenever the protocol is cited, else the SAP,
  else the answers, whatever the order of the citations (the module
  docstring says so).
- report.md:343-347 (and docs/state/std.md): the readers of compiled
  layouts that stay on version 2 also include score/pilot.py (`labels`,
  `_codes`: `row["analysis"]`, lines 180 and 290) and score/defects.py (the
  plants on `rows[0]`, `rows[1]`, `total_analysis`), which read draft 0 and
  must move in std-2c2 as well.
- "What it does not do" does not list ADR-024 2d: the evidence of the 11
  conflicts of one place is written when the pilot's records move to
  version 1, in std-2c2.

Fix: correct the four places before the owner is asked.

### F7 (not blocking; R3; before the freeze): the public source that decision 7 requires for `last_analysis_visit` is not pinned

catalog@3/sources.yaml:73-78 gives admiral as `version: main branch`,
`confirmed: read 2026-11-11 (R/derive_var_trtemfl.R, R/derive_vars_dt.R)`.
The new citations of inst/templates/ad_advs.R "read 2026-12-05"
(bds.eot.record/last_analysis_visit, bds.timepoint.handling/per_timepoint)
are not recorded there, and nothing says which commit was read; the gate
counts them among the 54 citations "judged and not checked by script".
ADR-024 decision 7 admits `last_analysis_visit` only "if a public source
other than the pilot's own build states it", and that source is this
template. Once catalog@3 is frozen its sources.yaml cannot change.
catalog@2 froze with the same "main branch", so this is precedent, but here
an alternative's admission rests on it. Fix: record in catalog@3's
sources.yaml the admiral commit or release read and the files, before the
freeze. (The citation also says admiral orders by ADT, then AVISITN; the
catalog orders by AVISITN, then date: disclosed as a choice at
report.md:331-334, fine.)

### F8 (note): the layout check does not say which keys the kits exercised

gen/layoutcheck.py prints rows, cells and columns per kit, not whether the
kit has a total column, a cell shown by the zero template, the rounding
rule or the decimals of its percentages. "0 differences on 211 cells"
holds whatever the ten kits sample; from the log I cannot tell whether
`columns.total` or `zero` met a kit at all. Not verified (it needs the
kits). Suggest one line per kit with those four facts.

### F9 (note): compiler changes reach compiles of version 2 too; the generator's gates did not run

`_left_out` now leaves a dataset out when a row template rests on a
variable the SDTM lacks, maps an unresolved lookup field to the lookup's
dataset (compiler.py:415, 446, 561), and `_composed` composes by name
(362). By grep, open-default@2 and catalog@2 have no `verifications`, no
VS_REC lookup and no `without`, and their row templates read standard VS
variables; real-3 and std-2b passed on clean clones and the ten kits of
gen-2a were generated again by the layout check. No gen gate (gen-2a,
gen-3a) ran on `3a325c4`, so a changed compile of version 2 with the
SDTM's columns on a generated kit is not excluded by a run. Not verified.
Suggest a line in the report, or gen-2a's gate before the merge.

### F10 (note): small things in the code

- compiler.py:345-363: `_composed` replaces a column of an earlier layer
  whole; yamaa composes a keyed member field by field, the later layer
  taking precedence (its docs/articles/schema-intro.md, LAYER-3). With the
  one layer there is (type, label and derivation given) the lineage is the
  same; the docstring "as yamaa composes them" is not exact.
- compiler.py:835 `layout_output` is not called anywhere.
- grid.py:138: "`rows` is only read for the groups of a data-driven column
  grouping" is stale; rows now also order and filter terms and list the
  values of a data-driven groups block.

### F11 (note): SME-37 does not print the columns it keeps from the end-of-treatment records

smefacts.eot_cells takes `own`, the union over all end-of-treatment rows
of the columns where the row differs from the record `last()` picks
(`max` by AVISITN, the first on a tie), and keeps them in the replaced
rows. Had one pick been the wrong record of its visit, AVAL or CHG would
be in `own` and the count would fall. The 69 equals std-2a's independent
count, so the result stands; printing `own` would let a reader see it.

Signed, on the condition that before the owner is asked to freeze `catalog@3` and `open-default@3`, the report states the known risks of F1, backs or bounds the pilot by result as F2 asks, corrects the four places of F6, and catalog@3/sources.yaml records the admiral version read (F7); F3, F4 and F5 may go to std-2c2.
