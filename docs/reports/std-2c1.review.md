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

## Pass 2

Commits reviewed: `ad9ee8f` (catalog@3/sources.yaml and one citation of
entries/bds.eot.record.yaml, F7) and `0eb810e` (the report, the state
file and the gate log; docs only), against `9b353a6`.
Reviewer: the same fresh context as the first pass.
Date: 2026-12-05.

### What I checked and how

- `git diff 9b353a6 0eb810e` of docs/reports/std-2c1.md, docs/state/std.md
  and docs/reports/std-2c1.gate.log; `git diff --stat 3a325c4 ad9ee8f`:
  outside docs/, only catalog@3/sources.yaml and
  entries/bds.eot.record.yaml change.
- F7, against the source itself. admiral's inst/templates/ad_advs.R at
  commit `1a14e9e`, fetched from raw.githubusercontent.com: 9985 bytes,
  SHA-256 `371b4645...a7a8`, the value sources.yaml records. The GitHub
  API (`commits?path=inst/templates/ad_advs.R&sha=1a14e9e...`): the
  file's last change is `69e7e58` (2026-12-02); `1a14e9e` is dated
  2026-12-04 and sets DESCRIPTION to Version 1.5.0.9036. I read its visit
  map (ad_advs.R:129-144), ANL01FL (232-243) and the end-of-treatment
  block (250-262).
- F2's new statements:
  - byresult.py:312-316: `decision_of` reads the id, unit and value of a
    record only.
  - cli.py:76-82: `check --by-result --out`.
  - kits/cdiscpilot01/gold/decisions/safety.jsonl:16: `ae.teae.start` is
    `on_or_after_first_dose_date`.
  - The kit's decisions hold no `ae.teae.no_start` record (grep count 0).
  - gold/sockets.yaml:84 names `custom:teae-no-start-date`.
  - std-2a.md lines 60-100 hold 22 lines that match the report's grep:
    1 "all", 9 group and 12 probe lines, as 12 decisions give.
- F6: arstext.py:57-61 and 215-224 (`reason_of` takes the set of cited
  documents and tries protocol, SAP, answers in that order);
  ADR-024.md:71-75 for 2d.
- The gates:
  - docs/reports/std-2c1.gate.log and build/gates/std-2c1/clone/gate.log
    are identical (`cmp`). The run is at `ad9ee8f` (clean), all 19 checks
    PASS, and its "layout v0" covers 211 cells of 10 kits with 0
    differences.
  - build/gates/gen-2a/clone/gate.log is at `ad9ee8f` (clean), all 13
    checks PASS.
  - The real-3 and std-2b clone logs are still those of `3a325c4`, clean,
    PASS.
- The pilot's AVISIT comment (cache p7 cdiscpilot01/spec/yamaa/advs.yaml:454).
- No gate, build or model run; nothing edited but this file.

### The fixes

- **F1: fixed.** "The freeze" (report.md:409-449):
  - It now lists the known risks: the three ADVS custom records stay
    custom (99 against 9999, the visit subset), `ae.teae.no_start` waits
    for the sockets, and `relative_to_data` does not build a grid (a
    version 4 if the fix needs the ARS).
  - It sets out A and B with what each buys and costs.
  - report.md:351-359 brings decision 7's "six or seven" down to at most
    four, and report.md:393-398 says the demographics and vital signs
    templates compile but do not build under the house defaults.
  - F12 below adds to it.
- **F2: fixed.**
  - report.md:245-265 gives the steps, how version-0 records are read
    under `catalog@3`, and how `ae.teae.start` and `ae.teae.no_start`
    stand in run 1.
  - report.md:279-290 holds run 1's 22 lines to std-2a's by a diff, with
    the command and its output. The log it reads is a scratch file, not
    committed; that is enough for a check the freeze section now calls
    "a scratch run" (report.md:416).
  - report.md:301-302 says run 2 changes nothing else.
- **F6: fixed, all four.** The four statements now match the code and
  the ADR:
  - report.md:73-76: the reason rule matches `reason_of`.
  - report.md:377-379: the vital signs headings show the visit.
  - report.md:385-389: the readers include `score.pilot` and
    `score.defects` (docs/state/std.md:215 too).
  - report.md:399-400: ADR-024 2d is listed as left for std-2c2.
- **F7: fixed.**
  - sources.yaml:78-85 records the commit, the file's last change and
    its SHA-256, all three confirmed above.
  - The corrected citation (bds.eot.record.yaml:26) matches
    ad_advs.R:250-262 word for word: the filter, the order
    ADT, AVISITN, AVAL, AVISITN 99 and DTYPE LOV.
- **F9: closed.** gen-2a passed on a clean clone of `ad9ee8f`, which
  carries all of std-2c1's code.
- **The rest.** docs/state/std.md:203-219 hands F3, F4, F5, F8, F10 and
  F11 to std-2c2. The new section "The review's first pass"
  (report.md:521-560) states the findings and their handling as they
  are.

### F12 (condition for the freeze question): admiral agrees with the pilot on more than 99, and departs from `last_analysis_visit` on more than 99

Where: report.md:344-351 (the two differences), 421-427 (the known
risks) and 436-441 (option B); catalog@3/entries/bds.eot.record.yaml:13-21
(the definition of `last_analysis_visit`, whose only slot is `after`).

What is wrong: the report treats 99 against 9999 as the one point where
admiral, the alternative's public source, sides with the pilot. The file
pinned for F7 shows more:

- **The visits** (ad_advs.R:129-144). AVISIT has no value when VISIT
  matches SCREEN, UNSCHED, RETRIEVAL or AMBUL, and is otherwise
  `str_to_title(VISIT)`. AVISITN is 0 at BASELINE, else the week
  number.
  - This is the pilot's visit subset, its title case and its week
    number; the pilot's spec (advs.yaml:454) names "AMBUL ECG REMOVAL"
    among the visits left out.
  - The report presents these as the pilot's alone (report.md:344-346).
- **The end-of-treatment record** (ad_advs.R:250-262). It is taken from
  visits with `4 < AVISITN & AVISITN <= 13`, and is the last record by
  ADT, then AVISITN, then AVAL.
  - That is an upper bound and an order by date first.
  - `last_analysis_visit` has neither: it has no upper bound and takes
    the last analysis visit "whatever its date".

So admiral departs from the alternative it is cited for on three points,
not one.

The visit texts admiral matches are those of the pilot's SDTM, so its
template was written for data of the pilot's design. Its agreement with
the pilot is not independent evidence of a general rule. But it is the
one public source other than the pilot that the catalog cites for
`last_analysis_visit`, which ADR-024 decision 7 asked for. On the visit
subset and on the end-of-treatment number, neither source backs the
catalog.

Why it matters: the owner chooses A or B on this report. With these
facts, a version 4 for the ADVS alternatives is likely rather than
possible. B's list of what to change is also short: it is missing an
upper bound, and perhaps the order. The case for A (a version 4 is
cheap, std-2d needs a frozen version) still stands, but the owner should
weigh it on all of what is known.

Blocking: a condition on the question to the owner, not on the merge.

Fix, a few sentences:
- In the ADVS differences and in "The freeze", say that admiral's
  template also leaves out the RETRIEVAL and AMBUL visits and names and
  numbers visits as the pilot does.
- Say that its end-of-treatment record is bounded above
  (AVISITN <= 13) and chosen by date first.
- Add the upper bound to B's slots.
- Mark these as domain points pending SME review.

### F13 (note): the log of `3a325c4` named in the report is gone

Where: report.md:462-463.

What is wrong: the report says the std-2c1 log on `3a325c4` is "the
clone's build/gates/std-2c1/clone/gate.log of that run". The run on
`ad9ee8f` overwrote that file: it now begins "gate std-2c1 at commit
ad9ee8f... (clean)" and is byte-identical to docs/reports/std-2c1.gate.log.
The log of `3a325c4` survives only in git:
`git show 9b353a6:docs/reports/std-2c1.gate.log` begins "gate std-2c1 at
commit 3a325c47... (clean)".

Why it matters: a reader who follows the path finds the other run.

Blocking: no.

Fix: point to the git object.

### F14 (note): admiral's `version` still reads "main branch"

Where: catalog@3/sources.yaml:76.

What is wrong:
- Every other source names a version, but admiral keeps
  `version: main branch`. The pin is only in `confirmed` (commit
  `1a14e9e`, package version 1.5.0.9036 by its DESCRIPTION at that
  commit).
- The reads of 2026-11-11 carry no commit. They are
  derive_var_trtemfl.R and derive_vars_dt.R, and the ad_advs.R
  citations of bds.unscheduled.use.yaml:19 and demo.bmi.rule.yaml:46.
  That text is inherited from catalog@2 (frozen, its sources.yaml:73-78).
- Both ad_advs.R citations still hold at `1a14e9e` (ad_advs.R:135 and
  117-123).

Why it matters: R3. A reader of the `version` field alone sees an
unpinned source.

Blocking: no; F7 asked that the read be recorded, and it is.

Fix, while version 3 is a draft:
- set `version: "main at 1a14e9e (1.5.0.9036)"`;
- record the two ad_advs.R citations as read again at `1a14e9e`.

Signed, on the condition that before the owner is asked to freeze `catalog@3` and `open-default@3`, the report carries F12; F13 and F14 are notes, and F3, F4, F5, F8, F10 and F11 stay with std-2c2 as docs/state/std.md lists them.

## Pass 3: the freeze (809d4f6)

Commit reviewed: `809d4f6` ("std-2c1: the freeze of catalog@3 and
open-default@3"), against its parent `1ab4318` and against the merge
`4d539f6` on main.
Reviewer: a fresh context (not that of passes 1 and 2).
Date: 2026-12-05.
Findings continue from F15: F14 is pass 2's.

### What I checked and how

- Read ADR-020 (decisions 1, 3, 4 and "Carried out"), ADR-024
  (decision 9 and "The owner's answers of 2026-12-05"), the report's "The
  freeze", passes 1 and 2 above, the precedent `5d48e21` (the freeze of
  version 2) and its follow-up `87b1e58` (its gates on the freeze and the
  state), src/specfirst/compile/house.py, versions.py and backlog.py.
- History. `4d539f6` is a merge on main (parents `5bf0803`, `4b4e2d9`);
  `git merge-base --is-ancestor 4d539f6 809d4f6` exits 1, but
  `git rev-parse <c>:standard/catalog@3` gives `01b533c4...` and
  `<c>:standard/houses/open-default@3` gives `9d527bca...` for `4d539f6`,
  `4b4e2d9` and `1ab4318` alike: track/std held the folders as merged.
- Content as merged (point 1).
  `git diff --stat 4d539f6 809d4f6 -- standard/catalog@3 standard/houses/open-default@3`:
  5 files, 18 insertions, 14 deletions. The two README files, the comment
  of catalog.yaml, the date of open-default@3 in house.yaml's change log
  (`draft` to `2026-12-05`), and two lines of STANDARD.md. No entry,
  template, phrasing, note, source, default, parent spec or ARS or layout
  template changes. Two README changes go beyond a mark:
  - open-default@3/README.md:21-23 now says the source `house_default`
    where it said the class. STANDARD.md as merged already said "the
    source `house_default`" (`git show 4d539f6:.../STANDARD.md`), so the
    README now agrees with the rendered document of the same version; a
    README is not among the files whose change steps a house (ADR-020,
    decision 4); and the commit, ADR-024 and the report say so.
    Acceptable under "as merged".
  - catalog@3/README.md:30 names `specfirst gate std-2c1` where it named
    `catalog-2b`, the gate of version 2. Right, and acceptable on the same
    ground (5d48e21 made the same change for version 2), but not disclosed
    (F18).
- The trees (point 2). `git rev-parse 809d4f6:standard/catalog@3` is
  `4e3a7bd1e61b2d0646d93b49d08093b985891832` and
  `809d4f6:standard/houses/open-default@3` is
  `c2f4f54558cf046792a3297e5f281f36360153bf`, as standard/versions.yaml
  and `versions.PINNED` record them. `git ls-tree -r` of both folders: 202
  files, all mode 100644, so the Python tree hash (every file 100644)
  equals git's. `git diff 1ab4318 809d4f6` of versions.yaml and
  versions.py touches only the two blocks of version 3 and adds two
  PINNED lines; `git diff --stat 4d539f6 809d4f6` of catalog@1,
  catalog@2, open-default@1, open-default@2, standard/schemas and
  standard/methods is empty.
- One read-only Python run under WSL (a scratch script, `nice -n 19`; no
  gate, no test, no build), on this worktree at `809d4f6`:
  - for each of the six frozen labels, status, date, and
    `tree_hash(folder) == versions.yaml tree == PINNED`: all True;
    `versions.frozen_problems(root)`: `[]`;
  - `backlog.problems(root)`: `[]`; `backlog.summary`: "82 records: 2
    open, 68 done, 12 waits", the two open being `i17.eot-visit-number`
    and `i17.visit-subset`;
  - `house.standards_document(catalog@3, open-default@3)` equals
    STANDARD.md on disk: True (49690 characters); its line "Status: frozen
    on 2026-12-05.".
- STANDARD.md and the date (point 3). house.py:303-315 (`_status`) gives
  "frozen on {date}" from versions.yaml, and house.py:414-418 the change
  log from house.yaml, so the two changed lines are what the renderer
  gives (the run above). The date is 2026-12-05 in versions.yaml (both),
  house.yaml, STANDARD.md (twice), both README files, catalog.yaml, the
  BACKLOG comment and i23.relative-decimals, ADR-024, the report, the
  state and the commit.
- The backlog (point 4). The two new records have id, issue, layer,
  target, kind, status `open`, reason and adr, and no `version`, as
  backlog.py requires of an open record; their IDs match `_ID` and start
  with `i17`; no ID repeats. `grep -c "status: accepted"
  standard/BACKLOG.yaml`: 0, so no record had to move to done (5d48e21
  moved 45; std-2c1 marked its records done as it built them). The
  candidates against the report and the entries: F17.
- ADR-024, the report and the state (point 5): consistent with each
  other and with the relayed answer (option A, as merged in `4d539f6`,
  2026-12-05, the risks as version 4 candidates in the backlog). What is
  not yet true: F15 and F19.
- Tests (point 6). test_arstext.py and test_catalog3_on_tiny.py change a
  docstring only. test_versions.py's two tests now hold the trees of
  version 3 on disk and the PINNED dict, which is what they claim. Grep of
  tests/ for `draft`, `catalog@3`, `open-default@3`, `require_usable` and
  `kit_catalog`: nothing depends on version 3 being a draft (`_drafted`
  makes version 2 a draft; the plant `_copied_folder` lists a `catalog@4`,
  still free). Grep of src/: only two comments (F21).
- ASCII and LF: the 14 changed blobs have 0 bytes above 127 and 0 CR
  (`git show 809d4f6:<file> | tr -d '\000-\177' | wc -c`, and
  `tr -cd '\015'`).
- Tags: `git tag -l 'catalog@*' 'open-default@*'` and `git ls-remote
  --tags origin` list `catalog@1`, `catalog@2`, `open-default@2` only;
  version 2's tags are annotated, on its merge `6cdeded`.
- Against the precedent (point 7): `5d48e21` changed versions.yaml,
  PINNED, the README and catalog.yaml of the catalog, STANDARD.md, the
  backlog, the tests that needed a draft, the ADR and the report; `87b1e58`
  then added the gates on the freeze commit and rewrote the state's "Open".
  `809d4f6` has all of the first list; of the second, F15 and F16.
- Not done: no gate, test suite or build; nothing read outside this
  worktree; nothing edited but this file.

### F15 (should fix; a condition, before the merge): the report points to a section that does not exist

Where: report.md:475-477.

What is wrong: "The gate std-2c1 on a clean clone of the freeze commit is
in "The gate on the freeze" below." The report at `809d4f6` has no such
section (`grep -n "The gate on the freeze" docs/reports/std-2c1.md`: line
476 only, the sentence itself). The gate is running now.

Why it matters: R8. Merged as is, the report cites evidence it does not
hold.

Fix: when the gate ends, add the section with the command, the first
line of the clone's log ("at commit 809d4f6... (clean)"), its verdict,
and the log kept as a file (as `87b1e58` kept
docs/reports/catalog-2b.freeze.*.gate.log); add there
`git diff --stat 4d539f6 809d4f6 -- standard/catalog@3 standard/houses/open-default@3`
and its output, which backs "only the marks changed". If the gate fails,
the freeze commit changes and this pass does not hold.

### F16 (should fix; a condition, before the merge): the state still names version 3 as the next version

Where: docs/state/std.md:142-145.

What is wrong: "`catalog@1`, `open-default@1`, `catalog@2` and
`open-default@2` are frozen. A change ... is a new version (`catalog@3`,
`open-default@3`)". The freeze of version 2 rewrote this bullet
(`87b1e58`); this freeze leaves it. The Passed entry also still says
"pass 2 signed" (line 116-117), and does not name the gate on the freeze.

Why it matters: the state is the handover. A fresh session of std-2c2
reads that a change goes into version 3.

Fix: version 3 in the frozen list, `catalog@4` and `open-default@4` as
the next version; the review's pass 3 and the gate on the freeze in the
Passed entry.

### F17 (should fix; not blocking): two version 4 candidates say more than the report

Where: standard/BACKLOG.yaml:161-166 (the reasons of
`i17.eot-visit-number` and `i17.visit-subset`).

What is wrong:
- `i17.eot-visit-number` ends "Found holding the pilot's ADVS records by
  result over version 3 (std-2c1)". The ADVS records "were not tried"
  (report.md:341); the differences were found by reading Pilot 7's
  advs.yaml and admiral's template (report.md:340-361; F12 above).
- `i17.visit-subset` ends "the pilot's three ADVS custom records stay
  custom over version 3 until a version 4". The report says that whether
  these differences are of form (a socket) or of rule (the catalog) "is
  not settled" (report.md:363-364), and the records also wait for the
  house's BDS chain to be bridged to Pilot 7's ADVS, a sockets amendment
  in std-2c2. "until a version 4" settles it.
- Left out: admiral chooses its end-of-treatment record by date first,
  `last_analysis_visit` by visit number first (report.md:357-359, F12).
  And 9999 is in the definition of every alternative of bds.eot.record
  (bds.eot.record.yaml:9 and 20), not only `last_analysis_visit`, so a
  slot for the number reaches `last_on_treatment_value` too.

Why it matters: these records are what a version 4 starts from; they
should carry the report's facts and its open question, not more.

Fix (BACKLOG.yaml is outside the frozen folders): "found in std-2c1's
reading of the pilot's ADVS and admiral's template (review F12)"; "stay
custom over version 3 on what is known; whether a sockets amendment or a
version 4 closes them is not settled"; add the order by date first; say
that the record number is in every alternative.

### F18 (should fix; not blocking): the list of what changed beyond a mark leaves one out

Where: ADR-024.md:230-235; report.md:467-471; the commit message.

What is wrong: each says that only the marks changed, and names one
exception, the house's README on the source `house_default`. A second
change is not named: catalog@3/README.md:30, `specfirst gate catalog-2b`
to `specfirst gate std-2c1`.

Why it matters: the owner froze version 3 "as merged"; the record of what
differs from `4d539f6` should be complete. The change itself is right and
changes no rule.

Fix: one clause in the ADR and the report (the commit message can stay).

### F19 (note): the tags are stated as set

Where: ADR-024.md:228 ("decision 9 is carried out: both versions are
frozen as std-2c1 merged them, tagged `catalog@3` and `open-default@3`");
the frozen files say "and tagged" too (catalog@3/README.md:5,
catalog.yaml:4, open-default@3/README.md:6); test_versions.py:176-178
reads the trees "at the tag catalog@3".

What is wrong: neither tag exists yet (see the tag lists above). The
state words it right ("tagged ... on the merge of the freeze"). The frozen
files cannot change now, and version 2's said the same before its tag.

Fix: none in the text, if the tags are set on the merge commit (verdict).

### F20 (note): pass 2's F14 is now part of version 3

Where: catalog@3/sources.yaml:76, `version: main branch` for admiral; the
pin (`1a14e9e`) is in `confirmed` only.

What is wrong: F14's fix was for "while version 3 is a draft". Freezing
as merged rightly leaves it, and catalog@2 froze the same way; but no
record carries it forward.

Fix: a version 4 candidate in the backlog or a line in the state, so
that catalog@4 sets the version.

### F21 (note): "draft" wording outside the frozen folders

Each can wait for std-2c2:
- src/specfirst/compile/gate.py:194, "version 3, a draft until the owner
  freezes it"; src/specfirst/gates.py:1165, "version 3 as a draft".
- docs/state/std.md:146-150 (what waits for std-2: done in version 3),
  157-158 (the layout files are draft 0; std-2 aligns them) and 237-249
  (std-2c takes "the gaps std-2a found (standard/BACKLOG.yaml, status
  `open`, adr ADR-025)": no open record has ADR-025). These predate this
  commit; they may go with F16.
- Not to change: the report's title and history (version 3 was built as a
  draft), docs/reports/std-2c1.gate.log ("catalog@3: draft"), and
  CLAUDE.md, which nowhere calls version 3 a draft; its default pair and
  its readers on the @2 pair stay true until std-2c2 (5d48e21 changed
  no CLAUDE.md line either).

### F22 (note): no test holds the frozen status line of open-default@3

`5d48e21` made test_catalog2.py assert "Status: frozen on 2026-11-21.".
No test asserted "Status: draft" for version 3, so nothing broke, and the
gate's check "house standard" holds STANDARD.md to its rendering (equal,
above). A one-line assertion would match the precedent; optional.

Signed: the freeze 809d4f6 may merge, on three conditions:
- the gate std-2c1 passes on a clean clone of `809d4f6` (or of a
  descendant that changes docs only), and the report's section "The gate
  on the freeze" holds it (F15);
- docs/state/std.md lists version 3 as frozen and names version 4 as the
  next (F16);
- the tags `catalog@3` and `open-default@3` are set on the merge commit,
  annotated as version 2's, and `git rev-parse
  catalog@3:standard/catalog@3` and
  `open-default@3:standard/houses/open-default@3` give `4e3a7bd1...` and
  `c2f4f545...` (F19).

F17 and F18 should go in the same docs commit; F20 to F22 are notes.
