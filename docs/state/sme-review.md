# SME review: the domain judgement points

On 2026-11-23 the owner approved a standing rule. The owner is not a
clinical subject-matter expert (SME). At a domain judgement point, the work
takes the recommended option, backed by a public source, and marks it "per
recommendation, pending SME review". The points that were already waiting
for the owner are handled the same way. This file is the one list an SME
goes through, in one sitting.

Compiled on 2026-11-23 from the documents of `main` at `34bbc14`: the state
files, the ADRs and the reports they name. Nothing else was changed. A
point here is a clinical, statistical or standards question. What stays
with the owner is listed at the end. Added since: SME-32 (2026-11-23),
SME-33 and SME-34 (2026-11-27), SME-35 to SME-42 (2026-12-04), SME-43 to
SME-53 (2026-12-06), SME-54 to SME-74 (2026-12-07), SME-75 to SME-78
(2026-12-08), SME-79 to SME-85, SME-91 and SME-92 (2026-12-09,
-0500), SME-86 to SME-90 (2026-12-11, -0500), SME-120 (2026-12-12), SME-130 (2026-12-14),
SME-140 (2026-12-14), SME-131 (2026-12-16), SME-132 to SME-134 (2026-12-21),
SME-100 to SME-119, SME-121 to SME-129, SME-135, SME-145 to
SME-148 and SME-150 to SME-159 (2026-12-22);
SME-26's recommendation (the owner's answer of 2026-11-23) was recorded
here on 2026-11-27 and is still pending SME review. Checked against
`main` at `8cdb852` (gen-2b and real-3 merged) on 2026-12-04, and again
at `dcc5757` (std-2a merged) the same day: the line numbers of
safety.jsonl, SME-35 to SME-42, and the evidence std-2a gives
for SME-01 to SME-04, SME-18 and SME-19 (docs/reports/std-2a.md). Checked
again at `99b0584` (std-2c2 merged) on 2026-12-06: the pilot's records are
of record schema version 1 over `catalog@3` and `open-default@3`, on the
same lines; four custom records now name catalog entries (SME-35, SME-38,
SME-41, and line 11 with no point of its own); line 56 is new (SME-40);
SME-43 to SME-48 and SME-40's pilot record are std-2c2's choices per
recommendation, and SME-49 to SME-53 std-2c1's (docs/reports/std-2c2.md and
std-2c1.md, "Choices per recommendation, pending SME review").

The base session keeps this list. A session that takes a recommendation
under the rule tells the base session the record or the decision, and the
base session adds it here. A fresh-context review checked every point
against its sources (docs/reports/sme-review.review.md). Each point names
its source: check the source before acting on a point.

An SME's answer is written here first. It does not go into the review log of
a kit (gold/decisions/reviews.log.jsonl) before the BACKLOG record
`i35.kit-review-state` (track/catalog4, not yet on `main`) is done: until
then a build, its stamp and the list of unconfirmed decisions read the
record's own review, not the log (the base session for the owner,
2026-12-21).

143 points: track real 78 (SME-01 to SME-26, SME-33, SME-57 to SME-59,
SME-76 to SME-78, SME-86 to SME-90, SME-100 to SME-119, SME-121 to SME-129,
SME-145 and SME-150 to SME-159), read 5 (SME-27, SME-54 to SME-56,
SME-75), gen 7 (SME-28, SME-29, SME-32, SME-34, SME-91, SME-92 and
SME-120), std 42 (SME-30, SME-31, SME-35 to SME-53, SME-60 to SME-74 and SME-130 to SME-135),
methods 6 (SME-79 to SME-84), rounds 1 (SME-85), fix 1 (SME-140),
import 3 (SME-146 to SME-148).
SME-140 to SME-144 are fix-2's block (the base session, 2026-12-14):
SME-140 is in the list (track/fix2, not yet on `main`); SME-141 to SME-144
are not used. SME-93 to SME-99 are
held for gen-rest; they come into the list once the track sends its points
to the base session. SME-120 is gen-rest's (track/gen, written in
docs/reports/gen-2c.md at `ea2ce4d`). SME-100 to SME-119 are real-4's
block, SME-121 to SME-129 real-4d's and SME-145 real-4c's, all in the list
(track/real4, on `main` with its merge). SME-120 to SME-129 were gen-rest's
second block, of which it used SME-120 alone; real-4c's report and its
review say SME-120 for the point that is SME-145 here (the base session,
2026-12-21). SME-146 to SME-149 are import-1's block: SME-146 to
SME-148 are in the list (track/import), SME-149 is not used. SME-150 to
SME-159 are real-5's block, all in the list. SME-130 to SME-139 are the block of
track catalog4 (the base session, 2026-12-14): SME-130 to SME-135 are in
the list (track/catalog4: SME-130 written before the freeze of version 4,
SME-131 in part catalog-4d2, 2026-12-16, SME-132 to SME-134 for ADR-051,
2026-12-21, SME-135 from the review of catalog-5a, 2026-12-22); SME-136 to
SME-139 are not used.
SME-54 to SME-92 come
from branches not yet on `main` (track/real, track/rounds, track/gen3),
except SME-54 to SME-56 (track/score, on `main` since `377713d`),
SME-57 to SME-59 (track/real, on `main` with the merge of track/real after
`2327578`), SME-60 to SME-74 (track/catalog4, on `main` since `a9f80b1`),
SME-75 (track/read, on `main` since `bad3089`), SME-76 to SME-78
(track/pvkit, on `main` since `37d4aeb`), SME-79 to SME-84 (track/methods,
on `main` since `8ee14f0`, a squash of track/methods at `b1f9dc8`) and
SME-86 to SME-90 (track/phmpt, on `main` with the merge of track/phmpt
after `7d66c71`): each section says which, and at which commit the point
was checked.

Each point gives the question, where it is decided, the options, the
recommended option with its public source, the current state, and whether
a number in an output changes between the options, as far as the
documents say.

## The general order the documents give

The documents name no recommendation for the 19 records of issue #31
(SME-01 to SME-19): ADR-022, decision 7, leaves every `conflict` and
`asked` record of safety.jsonl for a person. For these records, "General
order" says what the project's own rules give. It is derived here from the
rules below; the documents do not name it as the record's recommendation.

- PLAN.md 4.8 (decision 17): the documents decide; where they are silent,
  the reference ADaM decides; where neither speaks, the house default
  decides. The owner confirms each new case at N2.
- PLAN.md 4.5: documents that contradict each other need a person before
  any class is given.
- The owner's answers of 2026-11-20 (ADR-015), each the recommended option,
  applied these rules to the efficacy tables. Where a document states a
  rule and the reference follows another, gold follows the document, and
  the reference's cell is a `rule_choice` difference with a proof (answer
  1). Where the documents contradict each other or are silent, the reading
  under which the reference's numbers are reproduced is taken; the record
  becomes `stated` and cites the answer (answer 2).

### What the rule does with SME-01 to SME-19 now

The "general order" above was derived when this list was compiled. No
session proposed it, and no source names it as the recommendation. So the
base session does not apply it under the rule:

- Each record keeps the build's value, which reproduces the reference.
  Each is marked "pending SME review" here.
- Taking the general order where it differs (SME-04 to SME-17) would change
  gold and several gates. SME-13 alone would take Out14-3-1-1 out of gold.
  That is a change of scope, so it stays with the owner. It is std-2's
  work: std-2 holds the file since std-2a.

## Track real

### Issue #31: the records of safety.jsonl (SME-01 to SME-19)

The file is kits/cdiscpilot01/gold/decisions/safety.jsonl; line numbers
are given below. docs/reports/issue-31.md, "The decision records of the two
tables", and docs/state/real.md, "Handed over by issue #31", list each
record.

- Each record keeps the build's value. The build follows CDISC's ARS
  example (Common Safety Displays) or Pilot 7's specifications. The built
  ADaM equals the reference ADaM (real-1).
- The documents are the pilot's SAP (its text and its mock tables, section
  13.2) and the Define-XML of ADaM. By the owner's answer of 2026-11-22
  (ADR-022), a mock table states what it shows, the decimals of its masks
  included. The SAP itself calls its templates examples only (13.1.3).
- A record that takes the document's value changes the build of the pilot.
  Each cell that then differs from CDISC's example needs one entry in
  gold/exceptions.yaml, class `rule_choice`, with a proof, as for the
  efficacy tables.
- std-2 holds the file since std-2a (in `main` since `dcc5757`): where a
  point of this section says a change is work for track real, it is now
  std-2's. Neither record schema (version 0, nor version 1 since std-2c2) has a
  field for the mark "pending SME review"; docs/reports/std-2a.md,
  docs/reports/std-2c2.md and ADR-025 cite each point instead.
- After std-2a every record keeps the build's value (the owner's answer
  to std-2's second question, 2026-12-04). std-2a gives the data's
  evidence for SME-01 to SME-04, SME-18 and SME-19; for the table records
  (SME-05 to SME-17) its check by result adds nothing.

#### SME-01 `trt.start.source`: the treatment start date

- Question: Is the treatment start date the earliest start date of any
  exposure record (as built), or the date of Visit 3 from SV, as the
  Define-XML describes ADSL.TRTSDT?
- Where: line 3, status `conflict`.
- Options: A, the earliest exposure start (the build; SAP 11.2 counts
  emergence from the date of first dose). B, SV.SVSTDTC at VISITNUM 3
  (Define-XML, ADSL.TRTSDT). The house default of open-default@2 is a
  third reading: the earliest exposure record with a dose.
- Recommended: none for this record in the documents. General order: the
  SAP and the Define-XML contradict each other, so a person decides; the
  precedent of 2026-11-20 takes the reading that reproduces the reference
  ADaM, which is A. Source: SAP 11.2; the reference ADaM of the pilot.
- Current state: follows A in its value. The record is still `conflict`;
  it is cited, not marked (above).
- Numbers: none on the pilot. The date of visit 3 (SV.SVSTDTC at
  VISITNUM 3) equals TRTSDT for all 254 subjects, so B moves no flag of
  treatment emergence; the house default and `dm_rfxstdtc` leave every
  ADaM cell unchanged too (std-2a). The record binds TRTSDT and SAFFL.

#### SME-02 `ae.start.imputation`: a partial AE start date

- Question: Is a partial adverse event start date with a known month
  completed with day 01 (the Define-XML, as built), or "in a conservative
  manner", as SAP 11.2 says?
- Where: line 15, status `conflict`.
- Options: A, day 01 of the month (the build; Define-XML, ADAE.ASTDT). B,
  a conservative imputation (SAP 11.2; the docs give no rule for it). The
  house default of open-default@2 is `first_of_month_not_before_first_dose`.
- Recommended: none for this record. General order: the two documents
  contradict each other; the precedent takes the reading that reproduces
  the reference ADaM: A. Source: Define-XML, ADAE.ASTDT.
- Current state: follows A in its value. The record is still `conflict`;
  it is cited, not marked (above).
- Numbers: the pilot has 15 AE records with a start of a year and month, 6 of
  them treatment-emergent, and 11 with a year alone (SME-41). The house default
  changes no cell; `not_completed` changes 59 cells (ASTDT, ASTDTF and ASTDY 15
  each, TRTEMFL 6, AOCCPFL 5, AOCCSFL 3). These are counted under SME-41's A,
  where the 15 records the value leaves without a start date are N; under
  SME-41's C they would be emergent unless they ended before the first dose. B
  has no rule in the documents, so no count (std-2a).

#### SME-03 `ae.teae.start`: treatment emergence

- Question: Is an adverse event treatment-emergent only when it starts on
  or after the treatment start date (the Define-XML, as built), or also
  when it started before the first dose and worsened or recurred after it
  (SAP 11.2)?
- Where: line 16, status `conflict`.
- Options: A, a start on or after the treatment start date (the build;
  Define-XML, ADAE.TRTEMFL). B, A and the SAP's two criteria of worsening
  and recurrence.
- Recommended: none for this record. General order: the documents
  contradict each other; the precedent: A. Source: Define-XML,
  ADAE.TRTEMFL.
- Current state: follows A in its value. The record is still `conflict`;
  it is cited, not marked (above).
- Numbers: only the 54 AE records of 28 subjects that start before the first
  dose could B add; whether one worsened or recurred, the documents do not say.
  The bound holds under SME-41's A: the 11 records without an analysis start
  date, each in a year before the treatment start, are not among the 54. Such
  an event would change counts of the two AE tables. The catalog's other values
  cannot run on the reference: Pilot 7's ADSL holds no TRTSDTM or TRTSTMF
  (std-2a).

#### SME-04 `custom:demog-baseline-visits`: baseline height and weight

- Question: Is baseline height the height at Visit 1 and baseline weight
  the weight at Visit 3 (SAP 9.2 and the Define-XML), or the first height
  by visit number and the weight flagged VSBLFL = Y (as built)?
- Where: line 52, status `conflict`.
- Options: A, the build's rule. B, Visit 1 for height and Visit 3 for
  weight (SAP 9.2; Define-XML, ADSL.HEIGHTBL and ADSL.WEIGHTBL).
- Recommended: none for this record. General order: the two documents
  agree and decide: B. Source: SAP 9.2; the Define-XML.
- Current state: differs from the general order. Applying it is work for
  track real (std-2 after): the record and the build's rule take the
  visits.
- Numbers: none on the pilot: the SAP's visits give ADSL's own baseline
  height and weight for all 254 subjects, rounded to one decimal as ADSL
  stores them (std-2a). Baseline height is a row of Out14-1-1.

#### SME-05 `tfl.population` (demographics): the analysis set

- Question: Is the demographics table on the intent-to-treat set (SAP
  Template 3) or on the safety set (CDISC's example, as built)?
- Where: line 24, status `conflict`.
- Options: A, the safety set. B, the intent-to-treat set (Template 3; it
  is also the house default, `randomized`).
- Recommended: none for this record. General order: the document decides:
  B. Source: SAP 13.2, Template 3.
- Current state: differs from the general order. Applying it is work for
  track real: the record and the analyses of Out14-1-1 take the
  intent-to-treat set.
- Numbers: none on the pilot. The two sets hold the same 254 subjects
  (docs/state/real.md, "Other open points").

#### SME-06 `tfl.columns.total` (demographics): a total column

- Question: Does the demographics table have a total column (SAP 9.2,
  "across all treatment groups", and Template 3), or none (CDISC's
  example, as built)?
- Where: line 26, status `conflict`.
- Options: A, no total column. B, a total over all arms (also the house
  default, `all_arms`).
- Recommended: none for this record. General order: B. Source: SAP 9.2;
  Template 3.
- Current state: differs from the general order. Applying it is work for
  track real: Out14-1-1 gets the total's analyses and a column.
- Numbers: no existing cell changes; B adds cells, which CDISC's example
  has no value for. The documents give no count.

#### SME-07 `tfl.percent.format` (demographics): decimals of a percent

- Question: Are the percents of the demographics table whole numbers
  (Template 3, "xx (xx%)"), or shown with one decimal (as built)?
- Where: line 28, status `conflict`.
- Options: A, one decimal. B, no decimal.
- Recommended: none for this record. General order: B. Source: Template
  3.
- Current state: differs from the general order. Applying it is work for
  track real: the record and the patterns of the layout of Out14-1-1.
- Numbers: the text of every percent of Out14-1-1 changes (0 decimals in
  place of 1); the counts do not.

#### SME-08 `tfl.pvalue.format` (demographics): decimals of a p-value

- Question: Are the p-values of the demographics table shown with three
  decimals (Template 3, "0.xxx"; also the house default) or four (as
  built)?
- Where: line 31, status `conflict`.
- Options: A, four decimals, below 0.0001 as "<0.0001". B, three decimals.
- Recommended: none for this record. General order: B. Source: Template
  3.
- Current state: differs from the general order. Applying it is work for
  track real: the record and the patterns of Out14-1-1.
- Numbers: every p-value of Out14-1-1 changes its text (3 decimals in
  place of 4).

#### SME-09 `tfl.demog.rows`: the rows of the demographics table

- Question: Are the rows those of CDISC's example (age, age group, sex,
  ethnicity, race group, baseline height; as built), or those SAP 9.2
  lists, which also name the Mini-Mental State, the duration of disease,
  education, weight and BMI?
- Where: line 32, status `conflict`.
- Options: A, the example's six rows. B, the rows of SAP 9.2.
- Recommended: none for this record. General order: B. Source: SAP 9.2.
- Current state: differs from the general order. Applying it is work for
  track real: rows of Out14-1-1 are added or removed, and a new row may
  need an ADaM variable the build does not write today.
- Numbers: rows and their cells change. The documents give no count.

#### SME-10 `tfl.demog.stats`: quartiles in the demographics table

- Question: Do the continuous rows show the first and third quartile
  (CDISC's example, as built), or n, mean, standard deviation, median,
  minimum and maximum only (SAP 7; also the house default)?
- Where: line 33, status `conflict`.
- Options: A, with quartiles. B, without.
- Recommended: none for this record. General order: B. Source: SAP 7.
- Current state: differs from the general order. Applying it is work for
  track real: the quartile lines of age and height leave Out14-1-1.
- Numbers: cells leave the table; the others do not change.

#### SME-11 `custom:demog-age-display`: age groups

- Question: Does the demographics table show two age groups (below 65,
  65 and above; CDISC's example, as built) or three (below 65, 65 to 80,
  above 80; SAP 9.2)?
- Where: line 51, status `conflict`.
- Options: A, two groups, pooled from ADSL.AGEGR1. B, the three groups
  ADSL.AGEGR1 already holds (record `demo.age.groups`, line 12).
- Recommended: none for this record. General order: B. Source: SAP 9.2.
- Current state: differs from the general order. Applying it is work for
  track real: the age group rows of Out14-1-1 and their analyses.
- Numbers: the rows of the age groups and their chi-square p-value change.
  The documents give no values.

#### SME-12 `custom:demog-decimals`: decimals of the minimum and maximum

- Question: Are the minimum and maximum of the demographics table shown
  with one decimal (Template 3, "xx.x"), or with the decimals of the data
  (CDISC's example, as built)? Mean, SD and median agree with Template 3.
- Where: line 53, status `conflict`.
- Options: A, the decimals of the data. B, one decimal.
- Recommended: none for this record. General order: B. Source: Template
  3.
- Current state: differs from the general order for age. Height already
  shows its minimum and maximum with one decimal (pattern `XX.X` in
  kits/cdiscpilot01/gold/layout/Out14-1-1.yaml); age shows the data's.
  Applying B is work for track real: the patterns of Out14-1-1.
- Numbers: the text of the minimum and maximum of age changes; height's
  does not.
- Take with SME-33: there the grid follows the pattern of the example's
  shell over the decimals of the data, the other way round.

#### SME-13 `tfl.output.include` (AE summary): is the table planned?

- Question: Is the adverse event summary a planned output of the study?
  The SAP's list of tables (13.1.1) has none; CDISC's example has one (as
  built).
- Where: line 35, status `conflict`.
- Options: A, included. B, not included.
- Recommended: none for this record. General order: B. B takes
  Out14-3-1-1 out of the study's gold, and the documents do not weigh this
  against the kit's use of the example's output (real-3a, ADR-005).
  ADR-016 notes the same tension: the reader of the pilot read the SAP as
  planning no AE summary. Source: SAP 13.1.1.
- Current state: A. Under the general order it differs. Applying it is
  work for track real: Out14-3-1-1 is no longer gold, and the gates that
  count it (`gates.PILOT_GRIDS`: real-3a, real-3, real-5a, issue-31)
  change.
- Numbers: no number changes its value; the 27 printed numbers of
  Out14-3-1-1 leave gold under B.

#### SME-14 `tfl.ae.summary.rows`: the row of discontinuations

- Question: Does the AE summary show the row of events leading to
  discontinuation? SAP 11.4 says these events are not formally summarized;
  CDISC's example has the row (as built).
- Where: line 41, status `conflict`.
- Options: A, eight rows with DISCONTINUATION. B, the seven rows without
  it.
- Recommended: none for this record. General order: B. Source: SAP 11.4.
- Current state: differs from the general order. Applying it is work for
  track real: the row leaves the layout of Out14-3-1-1. Moot if SME-13
  takes B.
- Numbers: the row's 3 cells leave the table; the other cells do not
  change.

#### SME-15 `tfl.percent.format` (organ class and term): decimals of a percent

- Question: Are the percents of the table by organ class and term whole
  numbers (Template 13, "xx (xx%)"), or shown with one decimal (as built)?
- Where: line 46, status `conflict`.
- Options: A, one decimal. B, no decimal.
- Recommended: none for this record. General order: B. Source: Template
  13.
- Current state: differs from the general order. Applying it is work for
  track real: the patterns of Out14-3-2-1.
- Numbers: the text of every percent of Out14-3-2-1 changes (0 decimals
  in place of 1); the counts do not.

#### SME-16 `tfl.ae.socpt.counts`: subjects, or subjects and events

- Question: Does the table by organ class and term show n (%) of subjects
  and the total number of events per arm (Template 13), or subjects only
  (CDISC's example, as built)?
- Where: line 50, status `conflict`.
- Options: A, subjects. B, subjects and events (the catalog's
  `subjects_and_events`).
- Recommended: none for this record. General order: B. Source: Template
  13 and its note on total events.
- Current state: differs from the general order. Applying it is work for
  track real: Out14-3-2-1 gets the event counts, their analyses and a
  column per arm.
- Numbers: the counts of subjects do not change; B adds cells. The
  documents give no count.

#### SME-17 `custom:socpt-pvalue-format`: decimals of a p-value

- Question: Are the p-values of the table by organ class and term shown
  with three decimals (Template 13, "0.xxx") or four (as built)?
- Where: line 55, status `conflict`.
- Options: A, four decimals. B, three decimals.
- Recommended: none for this record. General order: B. Source: Template
  13.
- Current state: differs from the general order. Applying it is work for
  track real: the patterns of Out14-3-2-1.
- Numbers: every Fisher p-value of Out14-3-2-1 changes its text (3
  decimals in place of 4).

#### SME-18 `trt.date.imputation`: a partial exposure date

- Question: How is a partial exposure date completed? No document of the
  kit says. CDISC's example completes it with the first day of the month
  (as built).
- Where: line 5, status `asked`, scoring `rule_choice` (a gold quirk;
  class `gold_quirk` in record schema version 0).
- Options: A, the first day of the month (the build). B, not completed,
  and left out of the treatment dates (the house default of
  open-default@2).
- Recommended: none for this record. General order: the documents are silent,
  so the reference decides: A. PLAN.md 4.8 classes such a value `gold_quirk`;
  the precedent of 2026-11-20 recorded an answer of this kind as `stated`,
  `study_input`. If the reference has no partial exposure date to go by,
  PLAN.md 4.8 falls to the house default (B); std-2a shows the pilot has none
  (Numbers), so the general order is now B. No number changes either way.
  Source: what CDISC's example does (docs/reports/issue-31.md); no document of
  the kit.
- Current state: follows A in its value. The record is still `asked`; it is
  cited, not marked (above).
- Numbers: none: the pilot has no partial exposure date (EX.EXSTDTC 591
  complete; EX.EXENDTC 585 complete, 6 missing), so `not_completed` changes no
  cell (std-2a). On the pilot at the house vector, the two alternatives give
  the same study: the P4 matrix of docs/reports/issue-31.md lists
  `trt.date.imputation` as unseparated. The record binds TRTSDT and TRTEDT.

#### SME-19 `ae.related.values`: which causalities are related

- Question: Which causality values make an adverse event related to study
  treatment? No document of the kit says, and the house has no default.
  CDISC's example reads POSSIBLE and PROBABLE (as built).
- Where: line 19, status `asked`, scoring `rule_choice` (a gold quirk;
  class `gold_quirk` in record schema version 0).
- Options: A, POSSIBLE and PROBABLE (the data subsets of CDISC's example).
  B, another list a person states (the documents name none).
- Recommended: none for this record. General order: the documents, the
  reference ADaM (it has AEREL and no pooled group) and the house are
  silent, so a person supplies it; the precedent takes the value that
  reproduces the reference: A. Source: CDISC's ARS example, its data
  subsets (docs/reports/read-1a.md, the pilot).
- Current state: follows A in its value. The record is still `asked`; it is
  cited, not marked (above).
- Numbers: A gives the example's related rows. Another list changes the counts
  of the related rows of Out14-3-1-1 (RELATED, SERIOUS_RELATED, FATAL_RELATED).
  The treatment-emergent AEs of the safety population by AEREL: NONE 276
  records of 103 subjects, REMOTE 156 of 72, POSSIBLE 333 of 117, PROBABLE 357
  of 122, missing 4 of 2 (std-2a). The related rows count subjects: a list with
  REMOTE adds those of its 72 subjects not already counted under POSSIBLE or
  PROBABLE, which std-2a does not count.

### The efficacy tables (real-5a, real-5b)

The records are in kits/cdiscpilot01/gold/decisions/efficacy.jsonl.

#### SME-20 `custom:eff-baseline-rows`: the Baseline rows

- Question: Do the Baseline rows of the ANCOVA tables summarize BASE on
  the records of the week of the table (as built), or the records of the
  baseline visit?
- Where: efficacy.jsonl line 7, status `asked` (class `study_input` in
  record schema version 0; version 1 holds source `none`, scoring
  `scored`);
  ADR-015, "For the owner (N2, not blocking real-5a)", item 3;
  docs/state/real.md, "Open".
- Options: A, BASE on the week's records. B, the baseline visit.
- Recommended: A, recorded as the owner's input (review of real-5a, "The
  owner's choices", item 5). No source in the docs.
- Current state: follows A in its value. The record is still `asked`;
  marking it is work for track real.
- Numbers: none on the pilot. Both readings give the same cells: every
  subject of the efficacy population has a baseline record and a record in
  every week (docs/reports/real-5a.md).

#### SME-21 The Toeplitz fallback of SAP 10.1.1

- Question: SAP 10.1.1 falls back on a Toeplitz covariance when the
  unstructured one meets a computational singularity. The machine does not
  implement the fallback; a fit that fails gives missing results. Is that
  acceptable for now?
- Where: efficacy.jsonl line 11 (`custom:eff-mmrm-covariance`); ADR-015,
  amendment of real-5b, "For the owner", item 3; docs/state/real.md,
  "Open".
- Options: A, not implemented until a study needs it. B, implement it now.
- Recommended: A, "accept for real-5b; implement it before a study that
  needs it" (review of real-5b, "The owner's choices", item 6). Source:
  SAP 10.1.1 states the fallback; on the pilot the unstructured fit reaches
  its maximum (docs/reports/real-5b.md).
- Current state: follows the recommendation.
- Numbers: none on the pilot; the fallback is not met.

#### SME-22 The class of the three former conflicts

- Question: `custom:eff-model-terms`, `custom:eff-pairwise` and
  `custom:eff-mmrm-records` were conflicts that the owner answered on
  2026-11-20. Is their class `document_rule` (each value is a reading a
  document states: SAP 10.1.1, template 5, template 10), or `study_input`
  (a person chose between contradicting documents)?
- Where: efficacy.jsonl lines 3, 5 and 9; docs/reports/
  real-5b-answers.review.md, "The owner's choices", item 1;
  docs/state/real.md, "Open".
- Options: A, `document_rule` (now). B, `study_input`.
- Recommended: A, and decide how to score a record whose documents
  contradict when real data are first scored (the same review). No source
  in the docs; PLAN.md 4.5 defines the classes.
- Current state: follows the recommendation.
- Numbers: none in an output. PLAN.md 4.5 scores the two classes
  differently once a reader is scored on these records.

### Results and display (real-2, real-3a, real-3)

#### SME-23 The 24 classes `reference_error` of CDISC's example

- Question: 24 results that CDISC's ARS example embeds differ from the
  pilot data: 22 counts, percents and means of ethnicity, three race groups
  and height, each the value of the other active arm; the median of height
  in the low dose arm; the first quartile of age in the high dose arm. Is
  each an error of the reference?
- Where: kits/cdiscpilot01/gold/exceptions.yaml, section `results`;
  ADR-002, decision 6; docs/reports/real-2.review.md, F9;
  docs/state/real.md, "For the owner, from real-2".
- Options: A, `reference_error` (now). B, another class of PLAN.md 4.8
  (`rule_choice`, `data_difference`).
- Recommended: A. The review of real-2 (F9) finds the 22 and the median
  well supported and the quartile defensible: of 69 embedded quartiles and
  medians where the definitions differ, the example has the averaged value
  in 68, not in this one. Source: the pilot ADSL in both engines and CSR
  Table 14-2.01 (evidence E3 and E24).
- Current state: follows the recommendation.
- Numbers: none; a class changes no number. 14 cells of Out14-1-1 show
  these results (docs/reports/issue-31.md).

#### SME-24 The empty Fisher p-value of CDISC's example

- Question: CDISC's example lists a Fisher p-value for WOUND HAEMORRHAGE,
  placebo against low dose, without a value. Our engines give no result:
  the term has no records in the two arms. Is that an error of the
  reference, or a difference of rule (which groups give results)?
- Where: exceptions.yaml, section `results` (proof `no_records`);
  docs/reports/real-2.review.md, F9; docs/state/real.md.
- Options: A, `reference_error` (now). B, a difference of rule.
  PLAN.md 4.8 offers `rule_choice` for that, which needs another
  alternative of a decision and a build with it; none exists for which
  groups give results.
- Recommended: none in the docs. The review of real-2 finds this class
  the weakest, and the case closer to a difference of rule than to a
  contradiction. No source in the docs.
- Current state: A; no recommendation to follow.
- Numbers: none; neither side has a value.

#### SME-25 Three statements of `display.pattern` read off CDISC's example

- Question: `display.pattern` pads a number with blanks to the length of
  its mask when the mask has a decimal point, does not pad a mask without
  one, and puts the minus sign before the padding (statements 3 to 5). No
  public standard states these; they are read off the formatted values of
  CDISC's example. Should they stay the rule?
- Where: standard/methods/ (`display.pattern`); ADR-003, decision 3;
  docs/state/real.md, "For the owner, from real-3a".
- Options: A, keep them. B, another rule (the docs name none).
- Recommended: A: the example's rule, taken as version 0 of ours (ADR-003,
  decision 3). Source: the 3,734 formatted values of CDISC's ARS example
  (ADR-003, "What the example's formatted values show about a pattern").
- Current state: follows the recommendation.
- Numbers: no value changes; only the blanks and the place of the sign in
  a cell's text. On the example the rule gives the example's text.

#### SME-26 A value that is a half only up to floating error

- Question: Four medians of the change of temperature are a half only up
  to floating error. Each is one record's change of 0.05, such as AVAL
  36.94 - BASE 36.89, which binary floating point holds as
  0.04999999999999716 (three of the cells have an odd n, the fourth two
  equal middle records). The reference ADVS holds the same value in the
  same 56 records as ours. The display rule shows " 0.0"; CDISC's example
  shows " 0.1". Should a value this close to a half round as a half, and
  what class has the difference?
- Where: real-3, record real-3/vs-medians-at-half: 4 entries of `formats`
  in kits/cdiscpilot01/gold/exceptions.yaml; ADR-003, amendment of real-3,
  point 13; docs/reports/real-3.md.
- Options: A, round the value as computed (" 0.0"; the registry today) and
  record the 4 cells as exceptions. B, treat it as a half (" 0.1", as the
  example); that changes `display.pattern` and needs a new dry run of
  read-2a (a model call).
- Recommended: A, with the class `rule_choice` and the new proof
  `half_in_floating_error`; the owner picked the recommended A on
  2026-11-23, and the class is per recommendation, pending SME review.
  Source: PLAN.md 4.8 (`rule_choice`: the reference follows another
  alternative of a decision); the data are the same, and the example's
  rounding absorbs the floating error, most likely SAS's ROUND fuzz (not
  verified).
- Current state: follows the recommendation (real-3, in main since `78deab1`).
- Numbers: 4 medians of the vital signs tables, one digit each.

#### SME-33 The decimals of the minima and maxima of temperature

- Question: CDISC's example shows 119 minima and maxima of temperature (59
  minima, 60 maxima, in An08_01 and An08_02) with the decimals of the data
  ("35.33"), though its own shells give "Min, Max" the pattern "XX, XX".
  The grid follows the pattern. Is the example's text an error of the
  reference?
- Where: real-3, record real-3/vs-minmax-decimals: 119 entries of
  `formats` in kits/cdiscpilot01/gold/exceptions.yaml, proof
  `not_its_own_pattern`; docs/reports/real-3.md.
- Options: A, the shell's pattern, and the 119 are `reference_error`
  (taken). B, a pattern with the decimals of the data (`XX.XX` for the
  values, `X.XX` for the changes): it prints "35.33" in 63 cells of each
  grid and still leaves 10 of the 126 different, where the example drops
  trailing zeros.
- Recommended: A, per recommendation, pending SME review (real-3). Source:
  the example's own shells ("XX, XX"), as issue #31 did for the one Fisher
  p-value of 1. The SAP's Templates 21 and 22, "for example only", show the
  minimum and maximum of blood pressure and heart rate without decimals and
  do not list temperature. The demographics go the other way, because
  their SAP template shows decimals (SME-12).
- Current state: follows the recommendation (real-3, in main since `78deab1`).
- Numbers: none change in a value; 63 cells of each of the two vital signs
  grids print without the data's decimals.
- Take with SME-12: there the documents ask for a fixed decimal and the
  build shows the data's decimals, the other way round.

### Issues #43 and #39 (track real, ADR-032; at `52548be`)

#### SME-57 The wordings that name one analysis set or one method

- Question: Which wordings name the same analysis set, or the same
  method, so that two population lines or two footnotes "say the same"?
- Where: ADR-032, decision 1 (issue #43); standard/accepted@1/accepted.yaml
  on track/real at `52548be`.
- Options: A, the vocabularies of accepted@1 at `52548be`: 8 analysis
  sets, safety (SAF), intent-to-treat (ITT), full analysis (FAS), per
  protocol (PPS), completers, randomized, enrolled, efficacy, where a
  qualifier in front (modified, evaluable, extended, restricted, primary,
  secondary) makes another set that equals none; 18 methods and terms of
  use, ANCOVA, ANOVA, MMRM, CMH and its statistics (row mean scores,
  general association, nonzero correlation), chi-square (also "Pearson
  chi-square"), Fisher's exact, LS means, Kenward-Roger, Satterthwaite,
  LOCF, pairwise, continuous variable, categorical variable, adjusted or
  not adjusted for multiplicity. Each is a fact of a footnote or
  population line that is never accepted when it differs. B, no
  vocabulary: every population line or footnote not equal letter for
  letter needs its own entry. C, a wider list that holds FAS and ITT, or
  "efficacy" and FAS, to be one set.
- Recommended: A, per recommendation, pending SME review (refcheck).
  Sources, as accepted.yaml names them: ADaMIG v1.3, section 3.2.4 (the
  population flags of the sets); ICH E9, sections 5.2 and 5.6, and ICH
  E3, sections 11.1 and 14; the method registry's entries and SAS/STAT,
  the FREQ procedure (the CMH statistics); the pilot's Define-XML (EFFFL)
  and statistical analysis plan (LOCF, multiplicity).
- Current state: follows A in accepted@1, frozen (git tree `fc348fae`),
  on `main` with the merge of track/real after `2327578`; a change is
  accepted@2. What was planned before the freeze (approved on 2026-12-07
  through the base session) is in it: 9 analysis sets (A's 8 and
  "treated"), 53 methods and terms of use (A's 18 among them; also
  t-test, Wilcoxon, log-rank, Kaplan-Meier, Cox, Holm and others), 4
  dose levels, 10 negation words, and the sentence of PLAN.md section 4.8
  that a word the vocabularies do not name is not read.
- Numbers: no number of any output. On the pilot it decides 16 text
  verdicts: 5 population lines and 10 footnotes accepted, and the one
  footnote that differs by its method (SME-58). An SME should look for
  two wordings held to be one set or one method that a study uses as two.

#### SME-58 The class of footnote [1] of CSR Table 14-3.13

- Question: Footnote [1] of CSR Table 14-3.13 names the CMH test and, in
  brackets, a second statistic that is no CMH statistic. Gold's footnote
  names the CMH test of row mean scores (`custom:eff-cmh`, the owner's
  answer of 2026-11-20, ADR-015). Which class is the difference?
- Where: ADR-032, decision 4; kits/cdiscpilot01/gold/exceptions.yaml,
  section `texts`.
- Options: A, `reference_error` with the proof `cells_reproduced`. B,
  `rule_choice` (the CSR is free to name its test so). C, take the CSR's
  wording into gold.
- Recommended: A, per recommendation, pending SME review (refcheck). The
  three p-values the footnote binds are the CSR's once shown with its 4
  decimals, so the CSR's numbers are those of row mean scores and its
  footnote says otherwise. Sources: PLAN.md section 4.8
  (`reference_error`); SAS/STAT, PROC FREQ, the CMH statistics.
- Current state: follows A on `main` with the merge of track/real after
  `2327578`: one entry in the section `texts`.
- Numbers: none changes. One footnote, which binds 3 p-values; they are
  compared as before.
- Take with the owner's answer 2 of ADR-015 (below, "Answered by the
  owner before the rule").

#### SME-59 The efficacy footnotes say what the CSR's say, in our words

- Question: May footnotes [2] and [3] of the three ANCOVA tables and the
  note of Table 14-3.11 state what the CSR's footnotes state and nothing
  more, in our own words?
- Where: ADR-032, decision 4; kits/cdiscpilot01/gold/events/efficacy-adas.json
  (Fn_ANCOVA_2, Fn_ANCOVA_3, Fn_MMRM_1).
- Options: A, reword them so; what they leave out (the doses 0, 54 and
  81; the weeks, covariance structure and degrees of freedom of the mixed
  model; the visit of the LS means; that a comparison shows differences
  of LS means with standard errors and 95% confidence intervals) stays in
  the decision records, which the review page shows. B, keep the longer
  wording and give each difference an entry. C, keep it and widen the
  rule to accept a footnote that says more than the reference.
- Recommended: A, per recommendation, pending SME review (refcheck).
  Sources: the CSR's own footnotes of Tables 14-3.01, 14-3.03, 14-3.05 and
  14-3.11 (CDISC pilot, public); ICH E3, section 11.4.2, for what a table
  states of its method (named by this list, not by ADR-032).
- Current state: follows A on `main` with the merge of track/real after
  `2327578`: 3 footnote texts of the event; 7 footnote places on 4
  outputs change their wording.
- Numbers: none. An SME should judge whether a delivered table would be
  expected to carry any of the left-out facts in its footnotes.

### The reproduction kit pharmaverse-generic (pvkit, real-6, ADR-042)

Checked at `d8684a4` of track/pvkit, on `main` since `37d4aeb`. The
counts come from its gate on the clean clone of `403896e`
(docs/reports/real-6.md, section "Numbers for SME-76 to SME-78").

SME-76 to SME-78 are choices of real-6 per recommendation, pending SME
review. They are decisions of the kit kits/pharmaverse-generic (tier D,
PLAN.md 6.1: never a reading input), cited from the public admiral
templates that built its reference ADaM, pharmaverseadam 1.4.0
(`c7d3881`): admiral v1.5.0 at `3d82115b`, on pharmaversesdtm 1.5.0. The
kit reads pharmaversesdtm 1.6.0 (`0357d9c`), whose data the kit reads
are those of 1.5.0 (ADR-042, decision 4). Where a template's rule is no
alternative of `catalog@3`, the gold takes the nearest one, the kit's
gold/exceptions.yaml explains each difference it makes, and the missing
alternative is a record `pv.<slug>` of standard/BACKLOG.yaml. All three
are on `main` since `37d4aeb`.

#### SME-76 `ae.start.imputation`: a start date with a year only

- Question: How is a partial adverse event start date completed, and is
  a date with a known year only completed too?
- Where: ADR-042, decision 5;
  kits/pharmaverse-generic/gold/decisions/generic.jsonl, record
  `ae.start.imputation`; gold/exceptions.yaml, ADAE, entry 0;
  standard/BACKLOG.yaml, `pv.ae-start-year-only`.
- Options: A, `first_of_month_not_before_first_dose`: a known month is
  completed with its first day, or with the treatment start date when it
  falls in that month; a date with an unknown month is not completed.
  B, `first_of_month`, without the treatment start. C, `not_completed`.
  D, not in the catalog: as the template, an unknown month is completed
  too, with the first of January or the treatment start in that year
  (`highest_imputation = "M"`, `min_dates = exprs(TRTSDT)`).
- Recommended: A, per recommendation, pending SME review (pvkit): the
  alternative nearest the template. Source: admiral v1.5.0,
  inst/templates/ad_adae.R L77-L82.
- Current state: follows A (`main`, `37d4aeb`); D is the backlog record
  `pv.ae-start-year-only`.
- Numbers: 11 of the 1191 ADAE records have a start date with a year
  only (years 1977 to 2007, each before the treatment start:
  gold/exceptions.yaml, ADAE, entry 0). They differ from the reference in
  ASTDT, ASTDTF, ASTDY and TRTEMFL, and those four fields differ in no
  other record: ours leaves ASTDT, ASTDTF and ASTDY missing and flags the
  event emergent (its proof holds on 11 of 11), so 11 events that began
  in a year before the treatment start count as treatment-emergent in
  ours and not in the reference. An SME should judge whether a start
  date with a year only should be completed at all.

#### SME-77 `bds.unscheduled.use`: unscheduled records for baseline only

- Question: Do records of unscheduled visits compete for baseline, for
  analysis visits, or for baseline only?
- Where: ADR-042, decision 5; generic.jsonl, record `bds.unscheduled.use`;
  standard/BACKLOG.yaml, `pv.bds-visits-by-name` (target
  `bds.window.table and bds.unscheduled.use`).
- Options: A, `compete`: they compete for baseline and for analysis
  visits. B, `excluded`: used for neither. C, not in the catalog: as the
  template, they compete for baseline (ABLFL reads every record on or
  before TRTSDT, whatever the visit) but get no analysis visit (no AVISIT
  for a VISIT that holds SCREEN, UNSCHED, RETRIEVAL or AMBUL).
- Recommended: A, per recommendation, pending SME review (pvkit). The
  record's statement is the catalog's rendering of `compete`, which the
  record check requires word for word. A is the alternative nearest the
  template: like it, A lets unscheduled records compete for baseline,
  and under `nominal_visit` (SME-51) a post-baseline unscheduled record
  gets no analysis visit with either; B leaves them out of baseline
  too. Source: admiral v1.5.0, inst/templates/ad_advs.R L133-L137
  (analysis visits) and L185-L195 (baseline).
- Current state: follows A (`main`, `37d4aeb`); C is the backlog record
  `pv.bds-visits-by-name`.
- Numbers: none on this data: `compete` and `excluded` give the same
  ADVS. The one unscheduled visit by the catalog's rule, UNSCHEDULED 3.1
  (10 records), comes after the treatment start and has no analysis
  visit with either alternative, and ABLFL is equal on both sides. The
  cells of the gap `pv.bds-visits-by-name` are not this decision's:
  AVISIT, AVISITN and ANL01FL of the 4310 records of the ambulatory ECG
  and retrieval visits, the 265 baselines from a screening visit and the
  44 end-of-treatment records come from the template's rule by name on
  planned visits (`bds.window.table`, SME-51); the 4320 CHG cells, 10 of
  them on UNSCHEDULED 3.1, come from where each side derives CHG (ours on
  every post-baseline record with a BASE, the template only where
  AVISITN > 0), which neither SME-51 nor this decision moves. An SME
  should judge whether "baseline only" deserves its own alternative.

#### SME-78 `bds.eot.record`: which visits the end-of-treatment record reads

- Question: Which record does the end-of-treatment record repeat?
- Where: ADR-042, decision 5; generic.jsonl, record `bds.eot.record`;
  standard/BACKLOG.yaml, `pv.eot-window`.
- Options: A, `last_analysis_visit` with `after` 5: the last analysis
  visit whose AVISITN is greater than 5, whatever its date (the
  treatment end date is not read). B, `last_on_treatment_value`: the last
  post-baseline value on or before the date of last dose (it reads the
  treatment end date). C, `none`. D, not in the catalog: as the
  template, the last record with 4 < AVISITN <= 13, ANL01FL "Y" (on
  treatment) and no DTYPE, where AVISITN is the week number.
- Recommended: A, per recommendation, pending SME review (pvkit). The
  kit's AVISITN is VISITNUM (`bds.window.table`, nominal visit), and
  WEEK 4 is VISITNUM 5 in pharmaversesdtm's VS, so `after` 5 is the
  template's lower bound. The upper bound (week 13) and the treatment end
  have no slot. Source: admiral v1.5.0, inst/templates/ad_advs.R
  L250-L261 (the filter) and L138-L142 (AVISITN).
- Current state: follows A (`main`, `37d4aeb`); D is the backlog record
  `pv.eot-window`.
- Numbers: ours has 2449 end-of-treatment records of a collected
  parameter, the reference 2079. 370 are ours only: 326 from the gap
  `pv.eot-window` (no upper bound, no treatment end; 160 of them repeat
  a record of the retrieval visit) and 44 from `pv.bds-visits-by-name`
  (they repeat a record of the ambulatory ECG removal visit, an analysis
  visit in ours and none in the template). The other 2079 match every
  one of the reference's; on 1931 of them ours repeats another record
  than the reference's (VSSEQ, ADT, ADY, VISIT and VISITNUM differ), with
  AVAL different on 1726 and CHG on 1726. Each record, ours and the
  reference's, holds the values of the record its VSSEQ names (2449 of
  2449, 2079 of 2079). An SME should judge whether an end-of-treatment
  record should read the treatment end date.

### The kit mrna-1273-p201-d57 (phmpt-1, ADR-047)

Checked at `1fa0db4` of track/phmpt (public); on `main` with the merge
of track/phmpt after `7d66c71`, the track's last merge of main. The gate
phmpt-1 passed on a clean clone of `d5973e9`, and the review signed
passes 1 to 2d (docs/reports/phmpt-1.review.md). The counts come from
the gate's run on the clean clone of `4bff4f2` (docs/reports/phmpt-1.md
at `1fa0db4`, section "Numbers for SME-86 to SME-90", each with the
command that printed it).

SME-86 to SME-90 are choices of phmpt-1 per recommendation, pending SME
review (points P1 to P5 of phmpt-1; ADR-047, decision 8). They are
choices of the kit kits/mrna-1273-p201-d57 (tier D, PLAN.md 6.1: never a
reading input) where a rule of the sponsor's programs is no alternative
of `catalog@3`. The programs are public documents the kit names in
kit.yaml (documents of kind `sponsor`), cited by file and line; the gold
quotes names only (ADR-047, decision 6). The missing alternative is a
record `ph.<slug>` of standard/BACKLOG.yaml. The counts are on the rows
both sides hold (ADSL 600, ADAE 301, ADVS by USUBJID, PARAMCD and VSSEQ,
38439), except SME-88's groups, which take every record of ours with an
analysis visit and a value; they name no subject. A path gold/... below
is in the kit's folder; "ADVS entry n" is the n-th entry of ADVS in
gold/exceptions.yaml, counted from 0.

#### SME-86 `bds.timepoint.handling`: one baseline by parameter

- Question: Where vital signs are taken at time points of a dosing day
  (PRE-DOSE, POST-DOSE), is baseline one record by parameter, whatever the
  time point, or one by parameter and time point?
- Where: ADR-047, decision 8; gold/decisions/p201.jsonl, record
  `bds.timepoint.handling`; gold/exceptions.yaml, ADVS entries 7, 14, 15
  and 16; standard/BACKLOG.yaml, `ph.bds-baseline-across-timepoints`.
- Options: A, `per_timepoint`: a baseline, analysis records and an
  end-of-treatment record for each time point. B, `one_per_visit`: one
  time point per visit; data with records of two time points of one
  parameter in one visit are refused, so the build fails on this data.
  C, not in the catalog, as the program: one baseline by parameter, the
  last record on or before the first dose (on the dose's date only
  PRE-DOSE), and the analysis records by time point.
- Recommended: A, per recommendation, pending SME review (phmpt): the one
  alternative that builds here. Source: 3819306-3819316-a20.txt
  L269-L301 (ABLFL and BASE), L343-L349 (CHG), L366-L379 (ANL01FL).
- Current state: follows A (`main`, phmpt-1); C is the backlog record
  `ph.bds-baseline-across-timepoints`.
- Numbers: the program flags 4800 baselines: 4193 records of Visit 1 Day
  1 at PRE-DOSE and 607 of Screening. Ours flags the same 4193 for the
  time point PRE-DOSE and 4800 for the records of no time point (4755 of
  Screening, 45 of Screening Unscheduled 1), 4193 of which the program
  does not flag. 8288 records (8281 POST-DOSE, 7 PRE-DOSE) have no BASE
  and no CHG in ours and have them in the program's; on the records of
  no time point our BASE differs on 16395, our CHG on 13241. An SME
  should judge whether a baseline across time points deserves its own
  alternative.

#### SME-87 `bds.window.table`: unscheduled records by windows of the study day

- Question: Does a record of an unscheduled visit get an analysis visit,
  by a window of the study day, or none?
- Where: ADR-047, decision 8; gold/decisions/p201.jsonl, records
  `bds.window.table` and `bds.unscheduled.use`; gold/exceptions.yaml,
  ADVS entries 9, 10 and 22; standard/BACKLOG.yaml,
  `ph.bds-unscheduled-windows`.
- Options: A, `nominal_visit`: the analysis visit is the visit's name;
  an unscheduled record gets none (with `bds.unscheduled.use`
  `compete`, it may still be a baseline). B, `protocol_windows`, or C,
  `midpoint_windows`: every post-baseline record by windows of the study
  day, the scheduled ones too. D, not in the catalog, as the program: a
  scheduled record by its visit's name, an unscheduled one by windows of
  the study day, with AWRANGE, AWTARGET and AWTDIFF.
- Recommended: A, per recommendation, pending SME review (phmpt): it
  follows the program for every scheduled record, which B and C do not.
  Source: 3819306-3819316-a20.txt L65-L90 and L307-L363.
- Current state: follows A (`main`, phmpt-1); D is the backlog record
  `ph.bds-unscheduled-windows`.
- Numbers: of the 159 unscheduled records both sides hold, the program
  gives 109 an analysis visit and 60 ANL01FL Y; ours gives none of the
  109 an analysis visit or ANL01FL. Ours gives an analysis visit or
  ANL01FL to 45 unscheduled records, as many as its baselines of
  Screening Unscheduled 1 (SME-86).

#### SME-88 `bds.window.tiebreak`: a scheduled record first, then the earliest

- Question: When two records fall in one analysis visit and time point,
  which one is analysed?
- Where: ADR-047, decision 8; gold/decisions/p201.jsonl, record
  `bds.window.tiebreak` (the house's default, not scored);
  standard/BACKLOG.yaml, `ph.bds-scheduled-then-earliest`.
- Options: A, `last_record`, the house's default. B,
  `closest_then_earlier`, or C, `closest_then_later`: by the distance to
  the window's target day. D, not in the catalog, as the program: a
  scheduled record first, then the earliest.
- Recommended: A, the house's default, not scored: no alternative states
  the program's rule. Source: 3819306-3819316-a20.txt L366-L379.
- Current state: follows A (`main`, phmpt-1); D is the backlog record
  `ph.bds-scheduled-then-earliest`, which no entry cites.
- Numbers: none on this data: of our 38280 groups of a subject,
  parameter, analysis visit and time point with a value, none holds two
  records. An SME should judge whether D deserves an alternative for when
  unscheduled records get windows (SME-87).

#### SME-89 `trt.end.source`: the end of treatment from DM.RFXENDTC

- Question: Is the date of the last dose read from DM.RFXENDTC or from
  the exposure records?
- Where: ADR-047, decision 8; gold/decisions/p201.jsonl, record
  `trt.end.source` (the house's default, not scored);
  standard/BACKLOG.yaml, `ph.trt-end-rfxendtc`.
- Options: A, `last_ex_end_date`, the house's default: the latest end
  date of an exposure record with a dose. B to E, the catalog's other
  alternatives from EX or DS (`last_ex_start_date`,
  `ds_date_when_ex_missing`, `last_ex_record_end`,
  `last_ex_record_end_else_disposition`). F, not in the catalog, as the
  program: DM.RFXENDTC.
- Recommended: A, the house's default, not scored: no alternative reads
  RFXENDTC. Source: 3819344-3819357-ad.txt L355-L358 and L375.
- Current state: follows A (`main`, phmpt-1); F is the backlog record
  `ph.trt-end-rfxendtc`.
- Numbers: none on this data: for each of the 600 subjects of both sides
  our TRTEDT and the program's TR01EDT are the date of DM.RFXENDTC. The
  variables differ by name only (TR01EDT, TR01EDTM and TRTEDTM not built;
  our TRTEDT not in the reference).

#### SME-90 TRTA before the first dose: missing, or TRT01A

- Question: Is the actual treatment (TRTA) of a record before the first
  dose missing, or the subject's TRT01A?
- Where: ADR-047, decision 8; gold/exceptions.yaml, ADAE entry 1 and
  ADVS entries 4 and 5; standard/BACKLOG.yaml, `ph.trta-by-dose`. No
  decision of catalog@3 holds it: the house writes TRT01A on every
  record.
- Options: A, TRT01A on every record (the house's rule). B, not in the
  catalog, as the program: the treatment of the dose MDOSREF names; in
  ADAE the dose AEREFID names (the dose an event is recorded against),
  missing where it names none, and in ADVS the dose a record follows,
  missing before the first.
- Recommended: none taken; the house's rule stands, the gap is recorded.
  Source: 3819489-3819494-mad.txt L143-L263 (the macro trta, which takes
  MDOSREF where a dataset has one, L196-L219); ADAE's MDOSREF from
  AEREFID, 3819222-3819230-a20.txt L171-L173, and its call, L336; ADVS's
  MDOSREF by time, 3819306-3819316-a20.txt L190-L202, and its call, L441.
  (Option B corrected at `d5973e9` of track/phmpt, after phmpt-1's
  review, pass 1, F1: it said the dose a record follows for ADAE too.)
- Current state: follows A (`main`, phmpt-1); B is the backlog record
  `ph.trta-by-dose`.
- Numbers: TRTA is missing in the program's ADVS on 9038 records, 4800 of
  Screening, 45 of Screening Unscheduled 1 and 4193 of Visit 1 Day 1 at
  PRE-DOSE, and in its ADAE on the 2 events that start before the dose on
  day 1, the 2 whose AEREFID names no dose; ours holds TRT01A on all of
  them. An SME should judge whether the catalog needs a decision for
  TRTA by dose.

### The CSR's descriptive tables (real-4, ADR-044; at `56a60487`)

Checked at `56a60487` of track/real4 (public); on `main` with the merge of
track/real4. SME-100 to SME-119, SME-121 to SME-129 and SME-145 are choices
of kits/cdiscpilot01 per recommendation, pending SME review: the 16
descriptive tables of the CSR of CDISCPILOT01, built in four parts
(docs/reports/real-4a.md to real-4d.md, "SME points" and "SME candidates";
docs/reports/real-4.md, "The SME points of real-4"). Each part's review
signed the words of its points, and the entries below give them in the form
of this list; SME-110 is real-4's own. SME-120 is gen-2c's (track gen,
below).

In this section "SAP" is the kit's document of that name, by section or by
the number of a table template (section 13.1.3 calls the templates
examples only); "the metadata" are the analysis results metadata of
define-adam.xml; a table number alone is a table of the CSR. A record
`custom:...` is in kits/cdiscpilot01/gold/decisions/: csr-real-4a.jsonl
(`real4a-`), csr-real-4b.jsonl (`r4b-` and `cm-`), csr-real-4c.jsonl
(`r4c-`) or csr-real-4d.jsonl (`r4d-`), and its citations hold the quotes.
Under "Numbers", a cell that "differs from the CSR" has one class and one
proof in gold/exceptions/csr-real-4a.yaml to csr-real-4d.yaml, as
`specfirst check cdiscpilot01` counts them; no value of the CSR is written
here.

SME-116, SME-128 and SME-129 ask one question of three tables: does gold
print a text of a SAP template that the CSR does not print? The check
cannot class such a text, so gold follows the CSR's printed texts and each
place stays a recorded quirk. An answer of "the template's" to any of the
three leads to the BACKLOG record `i43.text-the-csr-lacks`.

#### SME-100 `custom:real4a-mmse-test`: the test of the baseline MMSE

- Question: Is the p-value of the baseline MMSE total score in 14-2.01
  that of a one-way analysis of variance of the treatments, or that of a
  model with treatment and site?
- Where: `custom:real4a-mmse-test` (status `conflict`); SAP section 9.2;
  the metadata, Table_14-2.01.R.1.
- Options: A, the one-way ANOVA: the metadata list MMSETOT among the
  variables of the ANOVA of the treatment groups. B, an analysis of
  variance with treatment and site as main effects, as SAP section 9.2
  says; the method registry has no ANOVA with a site term, so B needs a
  new method first.
- Recommended: A, per recommendation, pending SME review (real-4a).
  Source: the metadata; the CSR's p-value is that of A.
- Current state: follows A; the record stays a conflict of two documents.
- Numbers: one p-value of 14-2.01. B is not computed.

#### SME-101 `custom:real4a-eos-tests`: the exact tests of the reasons

- Question: What does the exact test of an adverse event, and that of lack
  of efficacy, compare in 14-1.02: the subjects who stopped for that
  reason against all other subjects of the ITT population, or against
  those who stopped for another reason?
- Where: `custom:real4a-eos-tests`; SAP section 9.1 (Fisher's exact test
  for three reasons for discontinuation; it names no comparison group);
  the metadata, Table_14-1.02.R.1.
- Options: A, against all other subjects of the ITT population, one test
  for each reason. B, among the subjects who terminated early only, as the
  code of the metadata selects them.
- Recommended: A, per recommendation, pending SME review (real-4a).
  Source: SAP section 9.1 with the CSR's two p-values, which A reproduces
  and B does not.
- Current state: follows A.
- Numbers: yes, and the reading of the table with them: for lack of
  efficacy the p-value is 0.328 under A and 0.011 under B.

#### SME-102 `custom:real4a-bmi-group`: a subject without a baseline BMI

- Question: One subject of the low dose has no baseline BMI, and the
  reference ADSL puts the subject in the category <25 (BMIBLGR1). Does the
  subject count there?
- Where: `custom:real4a-bmi-group`; SAP section 9.2 (the three
  categories; nothing on a missing BMI); the metadata, Table_14-2.01.R.2
  (ADSL.BMIBLGR1).
- Options: A, the category as ADSL holds it. B, no category without a
  BMI: the subject leaves the row, and the percents of the column no
  longer add up to 100 of N.
- Recommended: A, per recommendation, pending SME review (real-4a).
  Source: the metadata count ADSL.BMIBLGR1 as it is.
- Current state: follows A. Most likely the reference ADaM's program let a
  missing value sort below 25 (not verified); the kit records it and does
  not correct it.
- Numbers: B changes the count and percent of <25 under the low dose, and
  the p-value of the BMI categories.

#### SME-103 `custom:real4a-origin`: race shown as origin

- Question: Which categories does the row block of race have in 14-2.01,
  and from which variables?
- Where: `custom:real4a-origin` (status `asked`); SAP section 9.2 (race)
  and template 3 (an origin); the evidence E15 and E24 of PLAN.md.
- Options: A, Hispanic first, from ETHNIC, then the race of every other
  subject from RACE (Caucasian, African Descent, Other). B, the values of
  RACE alone, with ethnicity apart or not shown.
- Recommended: A, per recommendation, pending SME review (real-4a). No
  source in the documents names the categories; the counts of the CSR
  follow from A.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: B changes the counts, the percents and the p-value of the
  block.

#### SME-104 The identity of a CSR table that CDISC's example also has

- Question: The kit holds CDISC's ARS example and the CSR, and both have a
  table of demographics and a table of adverse events by class and term.
  Two outputs of one variant ID are refused (ADR-033). Is the CSR's table
  a variant of the same family, or a family of its own?
- Where: kits/cdiscpilot01/kit.yaml, the outputs of the events csr-real-4a
  and csr-real-4b; ADR-033 (the output identity); ADR-044.
- Options: A, a family of its own, `custom:csr-<family>`, with the axes of
  the example's (demographics: here the intent-to-treat population). B, one
  family with one more axis that says whose print it is.
- Recommended: A, per recommendation, pending SME review (real-4a and
  real-4b). No public source: it is the naming of this project.
- Current state: follows A: `custom:csr-demographics` and
  `custom:csr-ae-soc-pt`; the vital signs and the laboratory tables are
  named the same way.
- Numbers: none; an identity, not a cell.

#### SME-105 `custom:r4b-ae-sort`, `custom:r4b-cm-sort`: the order of the rows

- Question: In what order do the classes and terms of 14-5.01 and 14-5.02
  and the classes and ingredients of 14-7.04 stand?
- Where: `custom:r4b-ae-sort` (source `house_default`),
  `custom:r4b-cm-sort`; SAP section 11.6 (medications in descending order
  of total incidence; equal ingredients in alphabetical order); the house
  default of `tfl.ae.socpt.sort`.
- Options: A, the adverse events A to Z, where the SAP is silent, and the
  medications as SAP 11.6 says, with classes of the same total A to Z too
  (the SAP's tie rule names ingredients only). B, the CSR's orders: terms
  by their count under the high dose; medication classes A to Z, and
  ingredients by their count under placebo.
- Recommended: A, per recommendation, pending SME review (real-4b).
  Source: SAP section 11.6 for the medications; for the adverse events the
  house default only.
- Current state: follows A.
- Numbers: no cell value. The place of 200 rows of 14-5.01, 2 of 14-5.02
  and 42 of 14-7.04 differs from the CSR's. Two medication classes of the
  pilot tie.

#### SME-106 `custom:r4b-ae-percent`, `custom:r4b-cm-percent`: percents and a count of 0

- Question: Are the percents of 14-5.01, 14-5.02 and 14-7.04 shown without
  decimals, and a count of 0 with its percent, as the SAP's templates draw
  every cell, or as the CSR prints them?
- Where: `custom:r4b-ae-percent`, `custom:r4b-cm-percent`; SAP templates 13
  and 24, "xx (xx%)". The laboratory tables 14-6.02 and 14-6.03 follow the
  same choice (`custom:r4d-freq-display`, SME-126); 14-6.04 does not
  (SME-124).
- Options: A, the templates: whole percents, "0 (0%)". B, the CSR: one
  decimal in 14-5.01 and 14-5.02, and a count of 0 alone in all of them.
- Recommended: A, per recommendation, pending SME review (real-4b).
  Source: SAP templates 13 and 24.
- Current state: follows A.
- Numbers: the display only, no result: 762 cells of 14-5.01 differ from
  the CSR (417 by the decimals, 345 by the count of 0), 12 of 14-5.02
  (7 and 5), 45 of 14-7.04, 45 of 14-6.02 and 45 of 14-6.03 (each by the
  count of 0).

#### SME-107 `custom:r4b-pvalue-display`: the p-values of the adverse events

- Question: Are the p-values of 14-5.01 and 14-5.02 shown with three
  decimals and nothing else, or as the CSR prints them?
- Where: `custom:r4b-pvalue-display`; SAP template 13, "0.xxx"; the
  evidence E25 of PLAN.md; the registry entry display.pvalue.
- Options: A, three decimals, trailing zeros kept, rounded once, with no
  bound and no flag. B, the CSR's display: trailing zeros dropped, a bound
  above 0.99, a flag below 0.15 that a footnote explains, and a rounding in
  two steps (SME-110).
- Recommended: A, per recommendation, pending SME review (real-4b).
  Source: SAP template 13.
- Current state: follows A. At N2 (2026-12-22, ADR-053) the owner took it as
  gold; the SME review stays open.
- Numbers: the display only: 225 p-values of 14-5.01 differ from the CSR,
  none of 14-5.02; one sentence of a footnote in both tables.

#### SME-108 `custom:r4b-label-truncation`: labels cut at 40 and 38 characters

- Question: Are the labels of organ classes cut after 40 characters and
  those of terms after 38, as the CSR prints them, or shown whole?
- Where: `custom:r4b-label-truncation` (status `asked`); the evidence E25
  of PLAN.md; ADAE.AEBODSYS and ADAE.AEDECOD hold them whole.
- Options: A, cut as in the CSR (display.truncate). B, whole.
- Recommended: A, per recommendation, pending SME review (real-4b): gold
  copies the CSR here and does not rule it. No document asks for the cut
  and no house default has one, so it is no pattern for a new study.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: none. 6 labels of classes and 3 of terms are cut.

#### SME-109 `custom:r4b-cm-population`: the population of 14-7.04

- Question: Does the table of concomitant medications count the safety
  population or all subjects?
- Where: `custom:r4b-cm-population` (status `conflict`); SAP template 24
  (all subjects); the CSR's population line (safety).
- Options: A, the safety population. B, all subjects.
- Recommended: A, per recommendation, pending SME review (real-4b).
  Source: the CSR's population line.
- Current state: follows A; the record stays a conflict.
- Numbers: none on the pilot: all 254 subjects of ADSL are in the safety
  population.

#### SME-110 Two roundings of a p-value below the smallest one shown

- Question: When a display rounds a p-value in two steps (first to four
  decimals, then to the pattern's), is a p-value below one unit of the
  pattern's last decimal rounded in two steps too, or once?
- Where: the registry entry display.pvalue, statement 7 (statement 4 gives
  the two steps); ADR-044, "Amendment of 2026-12-14 (2)"; the evidence E25
  of PLAN.md.
- Options: A, once (statement 7): a p-value below 0.0005 shows zero at
  three decimals. B, two steps for every number: 0.00048 is 0.0005 and then
  0.001.
- Recommended: A, per recommendation, pending SME review (real-4; written
  here by the base session). Source: one cell of 14-5.01, as E25 reads it:
  the rule stands on that cell alone.
- Current state: follows A, only where a layout asks for the two steps
  (`rounding_steps: twice`); the default is one step.
- Numbers: none in gold, since no layout of the pilot asks for two steps.
  In the proofs that show our p-values as the CSR prints them, one p-value
  of 14-5.01.

#### SME-111 `custom:real4a-reason-terms`: the reasons for early termination

- Question: Which value of ADSL.DCREASCD is which row of SAP template 2?
- Where: `custom:real4a-reason-terms` (status `asked`); SAP template 2.
- Options: A, each row one value: "Withdrew Consent" is the subject's own
  decision to withdraw, "Physician Decision" the physician's, "I/E Not
  Met" the protocol criteria not met; the other rows have the words of
  their values. B, another mapping, as an SME gives it.
- Recommended: A, per recommendation, pending SME review (real-4a). No
  document maps the values to the rows; the counts of the CSR follow from
  A.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: B moves subjects between rows of 14-1.02.

#### SME-112 `custom:real4a-pvalue-row`: where a p-value stands

- Question: On which row of a continuous characteristic of 14-2.01 does its
  p-value stand: that of n, or that of the mean?
- Where: `custom:real4a-pvalue-row` (status `asked`); SAP template 3 shows
  one on the row of the mean, for age, and no other continuous
  characteristic.
- Options: A, the row of n, as in the CSR for every one. B, the row of the
  mean, as template 3 has it for age.
- Recommended: A, per recommendation, pending SME review (real-4a). No
  source but the CSR's page.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: none; B moves the p-values of the continuous characteristics
  one row down.

#### SME-113 `custom:real4a-display`, `custom:real4a-eos-display`: counts and p-values

- Question: Do 14-1.02 and 14-2.01 show whole percents, a count of 0 with
  its percent and p-values of three decimals, or the CSR's display?
- Where: `custom:real4a-display`, `custom:real4a-eos-display`; SAP
  templates 1 to 3 ("xx (xx%)", "0.xxx"); the house default of
  `tfl.pvalue.format` (a value below 0.001 is shown as <0.001).
- Options: A, the templates, with the house's bound for a small p-value.
  B, the CSR: p-values of four decimals with a bound of its own and, in
  14-2.01, a count of 0 alone and a percent below 1 as a bound.
- Recommended: A, per recommendation, pending SME review (real-4a).
  Source: SAP templates 1 to 3; the bound is the house's, since the
  templates state none.
- Current state: follows A.
- Numbers: the display only: 3 cells of 14-1.02 (p-values) and 15 of
  14-2.01 (12 p-values, 2 counts of 0, 1 percent below 1) differ from the
  CSR.

#### SME-114 `custom:r4b-footnotes`: the footnote on treatment emergence

- Question: Footnote 1 of 14-5.01 and 14-5.02 is the SAP's definition of a
  treatment-emergent event: it starts, worsens or recurs on or after the
  start of treatment. The counts read ADAE.TRTEMFL, which define-adam.xml
  derives from the start date alone. Which of the two is right, and what
  does the footnote say?
- Where: `custom:r4b-footnotes`, `custom:r4b-ae-records`; the notes of SAP
  templates 13 and 14; define-adam.xml, ADAE.TRTEMFL.
- Options: A, the SAP's words, and the counts of the flag. B, a footnote
  that says what the flag does, as the CSR's own does. C, a flag that also
  takes an event that worsens or recurs, which the SDTM of the pilot would
  have to show.
- Recommended: A, per recommendation, pending SME review (real-4b).
  Source: SAP templates 13 and 14, word for word. An SME should know that
  the footnote then states more than the counts do.
- Current state: follows A.
- Numbers: none between A and B. C is not computed.

#### SME-115 `custom:cm-concomitant-records`: which medications are concomitant

- Question: Does 14-7.04 count every medication record of a subject, or
  only those taken during the treatment?
- Where: `custom:cm-concomitant-records`; SAP section 11.6, which says
  nothing of dates; our dataset ADCM (gold/adam/adcm.yaml).
- Options: A, every record of CM, whatever its dates. B, only records that
  overlap the treatment, with a rule for a missing or partial date.
- Recommended: A, per recommendation, pending SME review (real-4b).
  Source: SAP section 11.6 states no limit; the CSR's counts are the same.
- Current state: follows A.
- Numbers: B would take out records. Of 7,510 records, 784 start before the
  first dose (50 of them end before it too, 665 have no full end date) and
  5,475 have no full start date. The counts under B are not computed.

#### SME-116 `custom:r4b-cm-texts`: the note and the stub of 14-7.04

- Question: Does 14-7.04 print the note of SAP template 24 and its stub
  ("ATC Level 1" over "Ingredient"), or no note and the stub of the CSR?
- Where: `custom:r4b-cm-texts` (status `asked`); SAP template 24; the
  BACKLOG record `i43.text-the-csr-lacks`.
- Options: A, the CSR's page. B, the template's texts; the check needs a
  class for a text the CSR lacks first.
- Recommended: A, per recommendation, pending SME review (real-4b; the
  base session, 2026-12-20). The check forces it: it holds a grid's
  footnotes to the CSR's number and its row label header to the CSR's
  stub. SAP section 13.1.3 calls the templates examples.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: none; one note and one label.

#### SME-117 `custom:r4c-vs-eot`, `custom:r4c-footnotes`, `custom:r4d-lab-end`: the end of treatment

- Question: Which record is the end of treatment of a subject and a
  parameter? The documents speak of the last visit on or before Week 24
  (SAP section 11.6), of the Week 24 or early termination visit (section
  8) and of the last value observed on treatment (section 8.3, the note of
  template 15). The comment on AENTMTFL in define-adam.xml opens with the
  last observed value and then gives a rule: the record of Week 24,
  whatever its value, or the last one of a subject who stops earlier. The
  two part where the record of Week 24 has no value.
- Where: `custom:r4c-vs-eot` (`asked`; our dataset ADVSEOT,
  gold/adam/advseot.yaml) and `custom:r4c-footnotes` for the vital signs
  and the weight, 14-7.01 to 14-7.03; `custom:r4d-lab-end` (`conflict`)
  for the laboratory tables, 14-6.01. SME-37 asks the question of the
  reference ADVS itself.
- Options: A, as built, each part by the documents that its rows of the
  CSR follow: for the vital signs and the weight the latest visit from
  Week 2 to Week 24 with a value, for each subject, parameter and time
  point; for the laboratory tables the record the reference ADLBC and
  ADLBH flag, which follows the rule of the comment. B, one reading for
  both: the last value observed. C, one reading for both: the latest
  visit up to Week 24, with a value or not, as the rule has it. D, for the vital signs, the End of
  Treatment records of the reference ADVS, which repeat the latest visit,
  Week 26 included.
- Recommended: A, per recommendation, pending SME review (real-4c and
  real-4d; the review of real-4d, F2). Sources: SAP sections 8, 8.3 and
  11.6; define-adam.xml, ADLBC.AENTMTFL. The footnote of 14-7.01 to
  14-7.03 is the templates' note (the last on-treatment visit), where the
  CSR words its own by parameter; which footnote is right goes with the
  answer.
- Current state: follows A in both parts, the two readings side by side.
  The date of the end of treatment is not read. At N2 (2026-12-22, ADR-053)
  the owner took A as gold for 14-7.01 to 14-7.03; the SME review stays open.
- Numbers: laboratory: 3 pairs of a subject and a parameter (bilirubin)
  have no end of treatment under A and the value of Week 20 under B.
  Vital signs and weight: under A every row of 14-7.01 to 14-7.03 has the
  CSR's numbers (81, 54 and 15 rows). Under C, 5 of 2,496 keys of a
  subject, a parameter and a time point change, and 79, 52 and 15 rows
  agree; with the latest visit of the subject for every parameter, 13
  keys, and 69, 42 and 13 rows; under D, 54, 27 and 9 rows (1,220 of the
  2,496 End of Treatment records repeat Week 26).

#### SME-118 `custom:r4c-adas-display`: the decimals of 14-3.10

- Question: Are the numbers of 14-3.10 shown with the decimals of SAP
  template 9 or with those of the CSR, one fewer each?
- Where: `custom:r4c-adas-display`; SAP template 9.
- Options: A, the template's decimals (mean and median 2, SD 3, minimum
  and maximum 1) in the CSR's columns: the baseline mean and SD in two
  columns, and no n of the change. B, the CSR's decimals. C, the
  template's columns too: the baseline mean and SD in one column, and an n
  of the change.
- Recommended: A, per recommendation, pending SME review (real-4c).
  Source: SAP template 9 for the decimals, read literally as the earlier
  parts read the templates; the columns are the CSR's, so that every cell
  has one to compare with.
- Current state: follows A.
- Numbers: the display only: 231 cells differ from the CSR by one decimal.

#### SME-119 `custom:r4c-vs-display`: minimum and maximum of the vital signs

- Question: Are the minimum and the maximum of 14-7.01 to 14-7.03 shown
  without decimals, as SAP templates 21 to 23, or with one, as the CSR?
- Where: `custom:r4c-vs-display`; SAP templates 21 to 23.
- Options: A, the templates. B, the CSR.
- Recommended: A, per recommendation, pending SME review (real-4c).
  Source: SAP templates 21 to 23. A minimum or maximum of the weight loses
  its decimals so: 2,260 of 2,276 weights are not whole numbers.
- Current state: follows A.
- Numbers: the display only: 300 cells differ from the CSR (162, 108 and
  30).

#### SME-121 `custom:r4d-freq-normal`: a subject with abnormal and normal values

- Question: 14-6.02 counts each subject once for a parameter, as low,
  normal or high. By which value: that of one flagged record, or any value
  during treatment?
- Where: `custom:r4d-freq-normal` (status `conflict`); SAP section 11.5 and
  the note of template 16 (any scheduled value); the metadata,
  Table_14-6.02.R.1, and define-adam.xml, ANL01FL and ALBTRVAL (one record
  of Weeks 2 to 24).
- Options: A, the record flagged ANL01FL: the one furthest beyond the
  threshold range (1.5 times the upper and half the lower limit), the
  first on a tie; its category is that of the normal range. B, the SAP's
  rule: low or high if any scheduled value during treatment is, with a
  rule for a subject who is both.
- Recommended: A, per recommendation, pending SME review (real-4d).
  Source: the metadata and the derivation in define-adam.xml, the specific
  statement for this table; the CSR's counts are those of A.
- Current state: follows A; the record stays a conflict.
- Numbers: B changes counts, and with them p-values: 48 pairs of a subject
  and a parameter count as normal under A and have a high value (47) or a
  low one (1) at another week. An SME should look at this one: under A a
  subject with an abnormal value can count as normal.

#### SME-122 The one mean of 14-6.01 at a half in floating error

- Question: A mean of 14-6.01 is a half at its last decimal in exact
  arithmetic and a little under it in floating point. Does it round down,
  as computed, or up, as in the CSR?
- Where: `custom:r4d-lab-display`; SME-26 (the same question for four
  medians of CDISC's example); ADR-032, "Amendment of 2026-12-16 (real-4,
  S-lab2)".
- Options: those of SME-26: A, round the value as computed and record the
  cell. B, treat it as a half.
- Recommended: A, as the owner picked for SME-26, pending SME review
  (real-4d): class `rule_choice`, proof `half_in_floating_error`.
- Current state: follows A.
- Numbers: one cell, by one unit of its last decimal.

#### SME-123 `custom:r4d-freq-previous`: low and high changes in one subject

- Question: 14-6.03 counts each subject once for a parameter by the change
  from the previous visit: low, normal or high. Where does a subject count
  who has both a low and a high change?
- Where: `custom:r4d-freq-previous`; SAP section 8.3 and the note of
  template 17, which say when a subject is abnormal and nothing on which
  of the two; define-adam.xml, ANL01FL of the parameters whose code begins
  with an underscore.
- Options: A, by the largest absolute change, the first on a tie: the
  record the flag takes. B, another rule, as an SME gives it (one side
  first, or both sides counted).
- Recommended: A, per recommendation, pending SME review (real-4d).
  Source: define-adam.xml; the CSR's counts are those of A.
- Current state: follows A.
- Numbers: 126 pairs of a subject and a parameter have both; B can move
  them between low and high, and change p-values.

#### SME-124 `custom:r4d-shift-display`: a count of 0 in 14-6.04

- Question: Does 14-6.04 show a count of 0 alone or with its percent?
- Where: `custom:r4d-shift-display` (status `asked`); SAP template 18,
  "xx (xx%)"; SME-106.
- Options: A, alone, as the CSR. B, with its percent, as template 18 and
  as gold shows it in 14-5.01, 14-5.02, 14-6.02, 14-6.03 and 14-7.04; a
  column with no subject then needs a text for a percent of none.
- Recommended: A, per recommendation, pending SME review (real-4d). The
  number of subjects high at baseline is often 0, and a percent of no
  subject is no number. No source but the CSR's page; it parts from
  SME-106 on purpose.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: the display only. Under A every cell of 14-6.04 equals the CSR.

#### SME-125 `custom:r4d-lab-display`: the sign of a mean change that rounds to zero

- Question: Does 14-6.01 show a mean change that is negative and rounds to
  zero without its sign, or with a minus sign before the zero, as the CSR?
- Where: `custom:r4d-lab-display`; SAP template 15 ("x.x(x.xx)"); the
  registry entry display.pattern.
- Options: A, without the sign. B, with it (display.pattern.signed).
- Recommended: A, per recommendation, pending SME review (real-4d). The
  template says nothing of a sign; the registry's display.pattern drops
  that of a value that rounds to zero in every table.
- Current state: follows A.
- Numbers: the display only: 182 cells of 14-6.01 differ from the CSR by
  the sign.

#### SME-126 `custom:r4d-freq-display`: what the percents of 14-6.02 and 14-6.03 are of

- Question: Are the percents of 14-6.02 and 14-6.03 of the subjects with a
  category for the parameter, or of all subjects of the arm?
- Where: `custom:r4d-freq-display`; SAP templates 16 and 17, which do not
  say; the footnote of the CSR, which does.
- Options: A, of the subjects of the arm with a category for the
  parameter. B, of the subjects of the safety population in the arm.
- Recommended: A, per recommendation, pending SME review (real-4d).
  Source: the CSR's footnote.
- Current state: follows A.
- Numbers: B makes the percents of a parameter smaller where a subject of
  the arm has no category; not counted. The counts and the p-values are
  the same.

#### SME-127 `custom:r4d-lab-order`: the order of the parameters

- Question: In what order do the laboratory parameters stand?
- Where: `custom:r4d-lab-order` (status `asked`); SAP templates 15 to 18
  show hematology first and give no order of the parameters.
- Options: A, the CSR's: chemistry before hematology; A to Z by label in
  14-6.01 and 14-6.04, by test code in 14-6.02 and 14-6.03. B, one order
  for all four tables.
- Recommended: A, per recommendation, pending SME review (real-4d): gold
  copies the CSR here and does not rule it. SAP section 13.1.3 calls the
  templates examples.
- Current state: follows A in its value; the record is still `asked`.
- Numbers: none; the order of the rows.

#### SME-128 `custom:r4d-lab-texts`: the footnotes of 14-6.02 and 14-6.03

- Question: Do 14-6.02 and 14-6.03 print the notes of SAP templates 16 and
  17, which say how a subject is categorized, or the CSR's one note on the
  percents?
- Where: `custom:r4d-lab-texts` (status `asked`); SAP templates 16 and 17;
  the BACKLOG record `i43.text-the-csr-lacks`; ADR-032, the amendment on
  the two footnotes.
- Options: A, the CSR's note. B, the templates' notes; the check needs a
  class for a text the CSR lacks first, and the note of template 16 states
  the rule of option B of SME-121, not the one the counts follow.
- Recommended: A, per recommendation, pending SME review (real-4d; the
  base session, 2026-12-20). No source but the CSR's page.
- Current state: follows A in its value; the record is still `asked`. The
  label of the column of p-values names a footnote that the CSR does not
  print; gold copies the label.
- Numbers: none; texts.

#### SME-129 The column of the subjects low at baseline in 14-6.04

- Question: SAP template 18 also has a column of the subjects low at
  baseline for each arm. No subject of the pilot is, and the CSR prints
  the columns normal and high and a footnote that says so. Does gold print
  the empty column?
- Where: `custom:r4d-lab-texts`; SAP template 18; the BACKLOG record
  `i43.text-the-csr-lacks`.
- Options: A, no column, with the footnote, as the CSR. B, the column, all
  of its counts 0.
- Recommended: A, per recommendation, pending SME review (real-4d; the
  base session, 2026-12-20). No source but the CSR's page.
- Current state: follows A.
- Numbers: none; a column of zeros.

#### SME-145 `custom:r4c-adas-visits`, `custom:r4c-adas-baseline`: the rows of 14-3.10

- Question: Which records does a row of a week read, windowed or LOCF, and
  do the baseline mean and SD on that row describe the subjects of the row
  or every subject of the arm?
- Where: `custom:r4c-adas-visits`, `custom:r4c-adas-baseline` (status
  `asked`); SAP template 9 and sections 8.1 and 8.2; SME-20 asks the
  question of the baseline for the tables at Weeks 8, 16 and 24.
- Options: A, a windowed row reads the records of the week that are not
  carried forward, a LOCF row all of them, and the baseline columns
  describe the subjects of the row. B, the same records, with the baseline
  of every subject of the arm on each row.
- Recommended: A, per recommendation, pending SME review (real-4c). The
  layout of SAP template 9, with a baseline mean on each row of a week,
  points to it and does not say it.
- Current state: follows A; the record on the baseline is still `asked`.
- Numbers: B changes the baseline mean and SD of each row that lacks a
  subject of the arm. Under A every cell of these rows equals the CSR's
  but for its decimals (SME-118).

## Track read

#### SME-27 The crosswalk of the pilot's AE summary rows

- Question: Which analysis of CDISC's AE summary is which row of the house
  table? The scorer maps all eight by their data subsets: An07_01 ANY,
  An07_02 RELATED, An07_03 SERIOUS, An07_04 SERIOUS_RELATED, An07_05
  FATAL, An07_06 FATAL_RELATED, An07_07 DOSE_MODIFIED, An07_08
  DISCONTINUATION.
- Where: src/specfirst/score/pilot.py (`ROWS`); ADR-008, decision 10 and
  "For the owner", item 3; docs/state/read.md, "Open";
  docs/reports/catalog-2c.md (the eight mapped since catalog@2).
- Options: A, the mapping as written. B, another mapping.
- Recommended: A, as decided (ADR-008, decision 10: "a reading of two
  public definitions"). Source: the data subsets of the analyses of
  CDISC's ARS example and the rows of `tfl.ae.summary.rows` in catalog@2
  (#13).
- Current state: follows the recommendation.
- Numbers: none in a gate; the pilot is a report. Another mapping changes
  how the pilot report classes its cells.

### read-1b and read-1c (track score, ADR-033; at `7a5a9ce`)

#### SME-54 The variant axes of an output and their order

- Question: An output is named by its table family and a variant key.
  The variant key takes values on five closed axes, in this order:
  subset, population, period, cut, component. Are these the right axes?
- Where: ADR-033 (read-1b, issue #38); kit.yaml,
  `results[].outputs[].variant`; `specfirst.outputid` (ADR-033, decision
  1).
- Options: A, the five axes as listed. B, other or more axes an SME
  states.
- Recommended: A, per recommendation, pending SME review (read-1b). No
  outside source states the five axes: issue #38 is this project's own
  request, and CDISC ARS v1 has outputs and `mainListOfContents`, not
  these axes.
- Current state: follows A on `main` since `377713d` (track/score).
- Numbers: none: the names of outputs, no result.

#### SME-55 The family and variant of each of the pilot's 10 outputs

- Question: The pilot kit names a family, and where needed a variant,
  for each of its 10 outputs: tfl-demographics, tfl-ae-summary,
  tfl-ae-soc-pt; tfl-vitals-by-visit with the components horizontal and
  vertical; custom:efficacy-ancova with the periods week-24, week-8 and
  week-16 (ADAS-Cog); custom:efficacy-mmrm; custom:efficacy-categorical.
  The two vital signs outputs are read as two components of one table,
  as CDISC's ARS example has them (Out14-3-3-1a and -1b), where the CSR
  prints two tables. The axis `component` is read as the layouts of one
  delivered table only; the other axes make other tables, so a task may
  take one week of the analysis of covariance and leave the others. Are
  these right?
- Where: ADR-033 (read-1b); kits/cdiscpilot01/kit.yaml.
- Options: A, as listed. B, the vital signs as two families, as the CSR
  prints them; or other families for the efficacy tables.
- Recommended: A, per recommendation, pending SME review (read-1b).
  Sources: CDISC ARS v1 example (Out14-3-3-1a, Out14-3-3-1b); ICH E3,
  section 14.
- Current state: follows A on `main` since `377713d` (track/score).
- Numbers: the planning score counts outputs by these IDs; no cell.

#### SME-56 A row with another label and the same cells is the same row

- Question: The scorer pairs the rows of a made table with those of the
  delivered table, first by section and label. Rows left over in one
  section then pair in order when their cells agree (of all pairings,
  the longest in which no two pairs cross), and such a pair is scored as
  one row whose part `row_labels` differs, its cells counted right, not
  as one missing and one extra row. Is that right? Known limits: two
  different rows with equal cells (two rows of zeros) can pair; a
  reworded row whose label stands twice in its
  section moves the number of the other row of that label, so the first
  pass pairs the wrong one (ADR-033, decision 5, limits b and d).
- Where: ADR-033 (read-1c, issue #50, item 3); `specfirst.score` (parts
  of a grid).
- Options: A, as described. B, rows pair by label only, so a reworded
  label costs every cell of its row.
- Recommended: A, per recommendation, pending SME review (read-1c). No
  outside source states the rule: issue #50, item 3, is this project's
  own request.
- Current state: follows A on `main` since `377713d` (track/score). Columns
  still pair by header only; a second pass for columns is a follow-up of
  ADR-033.
- Numbers: the cells counted right for a candidate whose row label is
  reworded.

### read-2b (track read, ADR-031; at `f44c176`)

#### SME-75 The three questions a person answers before the analysis

- Question: A person's standard inputs to a reader hold a file
  start.yaml with the answers to three fixed questions, each from the
  design of the study and never from data: the comparator (the arm whose
  intervention is the placebo comparator, or `none`); the analysis sets
  the design plans (names only, of the closed list RANDOMIZED, SAFETY,
  EFFICACY, no definitions); the data cut date (`none` for a study
  analysed at its end). Are these the questions a statistician answers
  before the analysis, and is one missing?
- Where: ADR-031, decision 6, and the owner's answer A of 2026-12-07
  (read-2b); `specfirst.gen.person`.
- Options: A, the three questions with closed answers, as listed. B,
  other or more questions an SME states.
- Recommended: A, per recommendation, pending SME review (read-2b); the
  list is also the owner's scope choice. Sources, as ADR-031 names them:
  ICH E9, section 5.1 (the analysis is specified before the data are
  seen); ICH E3, section 14; CDISC ARS v1, `mainListOfContents`.
- Current state: follows A on `main` (track/read, merged in `bad3089`):
  every generated kit holds the file.
- Numbers: none; the answers name, they compute nothing.

## Track gen

#### SME-28 The probe `dosed_but_not_randomized` and SDTMIG v3.4

- Question: The probe plants a DM record with no planned arm, the reason
  NOT ASSIGNED, an actual arm and a reference period. Four CDISC CORE rules
  for SDTMIG v3.4 do not allow such a record. Should the probe be written
  as a conformant record?
- Where: docs/reports/gen-1a.md, "For the owner", item 5;
  docs/reports/gen-1a.review.md, F26; docs/state/gen.md, "For the std
  track"; core_findings.yaml of the generator.
- Options: A, keep it; the four findings are accepted as planted (now). B,
  write a record that v3.4 allows, and change the catalog's recipe
  ("ARMCD is NOTASSGN", older than v3.4) in a new catalog version. One of
  the rules names ARMNRS "UNPLANNED TREATMENT" as the case in which RFSTDTC
  may be filled.
- Recommended: none in the docs. Source of the question: CORE-000192,
  CORE-000758, CORE-000927 and CORE-002099 (SDTMIG v3.4).
- Current state: A; no recommendation to follow.
- Numbers: none in an output of the pilot. B changes the SDTM of generated
  kits; whether the probe then still separates the two rules of the safety
  set, the docs do not say.
- Take with SME-34, which rests on the same DM convention ("NOT
  ASSIGNED").

#### SME-29 A time of the hour alone: collected or not

- Question: For `ae.teae.start/by_time_when_collected`, the template counts
  an event time of the hour alone as collected, but a dose time of the hour
  alone as not. The generator's reference reads both as collected. Which
  reading holds, for the event and the dose alike?
- Where: docs/reports/catalog-2c.review.md, G5; docs/state/gen.md, "From
  catalog-2c" (left open by the review); src/specfirst/gen/reference.py
  and the template of catalog@2.
- Options: A, an hour-only time counts as collected, on both sides. B, it
  does not count, on both sides.
- Recommended: none in the docs. No source in the docs.
- Current state: no recommendation to follow. The two readings differ for
  the dose. Changing the template is a new catalog version (catalog@2 is
  frozen); changing the reference is gen's.
- Numbers: none today: no generated dose or event has an hour-only time.

#### SME-32 A subject in the study without a study-level disposition record

- Question: To separate the study-participation record as the end-of-study
  record, the generator plants a subject without an exposure end date who
  stopped treatment and is still in the study. Its only disposition event
  is the treatment record, and it has no study-level disposition record.
  Is that a valid SDTM shape?
- Where: gen-2b, ADR-023 decision 6(c); the CDISC CORE result on it in the
  gen-1a log of docs/reports/gen-2b.md.
- Options: A, plant such a subject (taken). B, give it a study-level
  disposition record, and separate the decision some other way.
- Recommended: A, per recommendation, pending SME review (2026-11-23).
  Source: SDTMIG v3.4, DS records only disposition events that have
  occurred.
- Current state: follows the recommendation.
- Numbers: in generated kits only. It is what makes the value "STUDY
  PARTICIPATION" of the end-of-study record separable.

#### SME-34 A planned arm without a randomization record

- Question: The decision `pop.safety.rule` stands in `probes.REACHES` as
  never separable in a table by planned treatment (kind (a)); in a table on
  the safety set by actual treatment it is applicable. The first rests on
  a premise: the study records a
  disposition record RANDOMIZED for every subject with a planned arm, so no
  dosed subject has a planned arm and no such record. Data that break the
  premise separate the two rules in a table by planned treatment. Is the
  premise sound for a randomized study? SDTMIG v3.4 does not require the
  record RANDOMIZED (review of gen-2b, H8), so the premise is a property of
  the data the generator writes, not a rule of SDTMIG.
- Where: gen-2b, review findings H2 and H8 (docs/reports/gen-2b.review.md);
  ADR-023, decision 4; docs/state/gen.md; the test
  `test_a_subject_without_a_randomization_has_no_planned_arm`.
- Options: A, the premise holds: the row stays, its premise written down
  (CLAUDE.md: "a randomization recorded for every subject with an arm"),
  and a test checks that generated data keep it (taken). B, it need not
  hold: plant a dosed subject with a planned arm and no record RANDOMIZED,
  and claim the rule wherever a table reads the safety set; this goes
  beyond the recipe of the frozen catalog@2.
- Recommended: A, per recommendation, pending SME review (2026-11-23).
  Source: SDTMIG v3.4 DM: a subject not assigned has ARMCD and ARM null
  and ARMNRS "NOT ASSIGNED", and in a randomized design the arm is
  assigned at randomization. The catalog's recipe for
  `dosed_but_not_randomized` reads "DM.ARMCD is NOTASSGN". Neither makes
  the record RANDOMIZED required; the premise is that the study records it.
- Current state: follows the recommendation (gen-2b, in main since
  `c3676a7`).
- Numbers: in generated kits only. In a kit with a table by planned
  treatment `pop.safety.rule` is read and stays unseparated in gold (kits
  4, 6, 7 and 9 of the gate seed); by actual treatment it is applicable
  (kits 1 and 10; docs/reports/gen-2b.md).
- Take with SME-28: one CORE rule for v3.4 names ARMNRS "UNPLANNED
  TREATMENT" as the case in which RFSTDTC may be filled.

### Phrasing families and documents (gen-3b, ADR-049; at `3d92210`)

Checked at `3d92210` of track/gen3 (public; the head of the branch was
`2782713` when this was written). Not yet on `main`: the review and the
gate gen-3b are still to come. The numbers are in docs/reports/gen-3b.md at
`3d92210`, "Numbers for SME-91 and SME-92", each with the command that
printed it, from the store src/specfirst/gen/rewrites/ at `c51f3b7`.

#### SME-91 The briefs of the phrasing families m1 and m2

- Question: a kit of split train, dev or test states each decision in one
  of two phrasing families, drawn by its seed (a sealed kit in the
  held-out family). A model rewrites each statement template
  under a brief per family. m1: "Reword freely: change the sentence
  structure and the ordinary words; the meaning must stay exactly the
  same. Use the future or the present tense." m2: move well away from the
  template (another sentence structure, placeholders in another order where
  the meaning allows, ordinary words replaced), the meaning exactly the
  same. Would a sponsor's writer follow such briefs; is the future tense
  of m1 ("will be") usual in a SAP or a protocol; do the m2 texts state
  the same rule as the standard form, as a statistician reads them; and
  is m2 far enough from the standard form to test a reader that has
  learned only the standard wording?
- Where: ADR-049, decision 3; src/specfirst/gen/natural_families.py,
  `FAMILY_RULES`; the texts in src/specfirst/gen/rewrites/families/
  (m1.jsonl, m2.jsonl).
- Options: A, the two briefs as written, m2's median likeness to the
  standard form held below m1's and at most 0.75 by the gate (taken). B,
  m1 in the present tense only. C, a third family that moves further than
  m2 (a later part).
- Recommended: A, per recommendation, pending SME review (2026-12-09
  -0500; 2026-12-10 UTC). Every text is read back by a second model, which
  gets the entry's question and alternatives, never the template, and must
  pick the alternative, read its values and judge the text exact, nothing
  added or left out; each call holds planted items it must catch (ADR-049,
  decision 2). A text the verifier reads as another rule is refused.
- Current state: follows A on track/gen3.
- Numbers: on the 105 statement templates of catalog@3, each family has
  105 accepted texts. Likeness (the difflib ratio of the text and the
  statement, both with probe values): m1 median 0.830 (0.344 to 0.974),
  m2 median 0.638 (0.242 to 0.943); m2 moved further than m1 on 86 of
  105. Five m2 texts were written twice: the first gave the m1 text word
  for word and the sameness check refused it. Every accepted text passed
  its first read-back. The m2 text furthest from the standard form, for
  `trt.end.source`: "Only exposure records with a dose are considered, and
  the latest of their end dates is the treatment end date." (standard: "The
  treatment end date is the latest end date of an exposure record with a
  dose.").

#### SME-92 The headings of the natural protocol and SAP

- Question: a kit's protocol and SAP state its decisions under headings.
  Are these the headings a sponsor's documents commonly use, and would a
  reader look for each decision where it stands? Should the analysis
  windows and visit rules (`bds.*`) stand in a SAP section of their own,
  "Analysis visits and baseline values", or under the table of vital signs
  by visit? Should the table decisions of each family (`tfl.*`) stand under
  its output in "Planned outputs", or in the section of their domain (the
  columns of the adverse event tables under "Adverse events")?
- Where: ADR-049, decision 5; src/specfirst/gen/documents.py, `SECTIONS`
  and `home_of`.
- Options: A, as built (taken): protocol: Synopsis, Study design, Study
  treatment, Assessments (Vital signs, Adverse events, Disposition),
  Statistical considerations (Analysis sets); SAP: Introduction, Treatment
  groups, Study treatment and study days, Disposition, Adverse events,
  Baseline characteristics, Analysis visits and baseline values, Planned
  outputs (one subsection per table family). B, `bds.*` under "Vital signs
  by visit". C, each family's `tfl.*` in the section of its domain.
- Recommended: A, per recommendation, pending SME review (2026-12-09
  -0500; 2026-12-10 UTC).
- Current state: follows A on track/gen3.
- Numbers: new in gen-3b are the SAP section "Analysis visits and baseline
  values" (the six `bds.*` decisions) and three subsections of "Planned
  outputs" (demographics, adverse events by organ class and term, vital
  signs by visit). The protocol keeps the analysis sets and the causality
  values that count as related. A section without a decision of the kit is
  left out, so a kit of the slice has the sections it had under gen-3a.

### A count of records (gen-2c, ADR-048; at `ea2ce4d`)

Checked at `ea2ce4d` of track/gen (public), the part gen-2c; on `main`
with the merge of track/gen. The numbers are in docs/reports/gen-2c.md,
"SME-120: which records a number of events counts", from the m1 kits of
the seed gen-2c (scratch `facts.py`, its output in the report).

#### SME-120 Which records a number of events counts

- Question: under `tfl.ae.socpt.counts` `subjects_and_events`, the number
  of events in a cell of the table by organ class and term. Is it every
  treatment-emergent ADAE record of the cell, or events told apart another
  way?
- Where: ADR-048, amendment of gen-2c, "A method for a count of records";
  standard/methods/count.records.yaml, statements 1 to 4; the house
  open-default@3, ars/ae-soc-pt.yaml (`Mth_EventCount` on ADAE.AESEQ, data
  subset `Dss_TEAE`) and ars/common.yaml (`Mth_EventCount`: "Method
  registry: count.records").
- Options: A, every record of the cell whose analysis variable (AESEQ) is
  not missing, one per ADAE record (taken). B, distinct events: records
  told apart by subject, preferred term and analysis start date, so a
  record repeated with the same term and start counts once. C, every
  record of the cell, a missing analysis variable included.
- Recommended: A, per recommendation, pending SME review (2026-12-12;
  approved as written by the base session for the owner). Sources: SDTMIG
  v3.4, AE: one record per adverse event per subject, AESEQ unique within
  a subject; catalog@3, knowledge/tfl.ae.socpt.counts.md: a subject with
  several events of one term counts once as a subject and once per event
  in the number of events.
- Current state: follows A on track/gen (`ac6da2a`: the entry
  `count.records`, Python and R, with vectors and a recompute template).
  No house file changed: the line `Method registry: count.records` is in
  open-default@1 to @3.
- Numbers: in generated kits of the scope m1 only. Of the ten kits of
  gen-2c, five count events (kits 2, 3, 6, 9 and 10: 123, 205, 123, 68 and
  164 cells of events, 31, 47, 27, 5 and 53 of them above their cell of
  subjects); the other five count subjects only. No event cell lacks a
  cell of subjects and no ADAE record lacks AESEQ, so C gives A's numbers
  in every kit. B differs from A in kits 2, 3 and 10 only: kits 2 and 3
  each have one treatment-emergent record with the subject, term and
  start date of another, and kit 10 has two; A counts them, B does not.

## Track std

#### SME-30 `ae.related.values`: a list or a set

- Question: The catalog types the slot of `ae.related.values` as a list,
  and its statement reads "its causality is one of" the values. The
  reading score compares the list in its order, so the same values in
  another order count as a decision to change. Is the list a set?
- Where: ADR-008, "For the owner" (noted for the std track; review of
  read-1a, R4); docs/state/read.md, "Open".
- Options: A, an ordered list (now). B, a set.
- Recommended: none in the docs. No source in the docs.
- Current state: A; no recommendation to follow.
- Numbers: none in a build; only the reading score of a reader changes.

#### SME-31 Two dosed records on the first dose day

- Question: When two dosed exposure records start on the first dose day,
  one with a time and one without, the one without gives the treatment
  start (00:00, with the time flag set). So the collected time of the
  first dose is not used. Is that the right treatment start?
- Where: docs/state/std.md, "Open" (left open after the second pass of the
  review of std-1); docs/reports/std-1.review.md, finding 17.
- Options: A, as built: the record without a time, 00:00 imputed and
  flagged. B, the collected time of the timed record.
- Recommended: none in the docs. No source in the docs.
- Current state: A; no recommendation to follow. The docs do not say
  whether open-default@2 changed this.
- Numbers: none on the pilot, whose build follows Pilot 7's
  specifications. For generated kits the docs do not say.

ADR-024, decision 7, takes each of its new alternatives per
recommendation, pending SME review: `trt.end.source` (SME-35),
`bds.eot.record` (SME-37), `demo.bmi.rule` (SME-38) and `ae.teae.no_start`
(SME-41). The fifth, `pop.efficacy.rule: post_baseline_records_of_scales`,
holds no question of its own: the pilot's SAP (section 6) states it, and
its record `custom:pop-efficacy-scales` (stated) gives the reference's
EFFFL for every subject (0 of 254 differ; std-2a). Since std-2c2 (in
`main` at `8a69dda`) the pilot's records name `catalog@3`: four custom
records became the catalog records on their own lines, `trt.end.source`
(line 4, SME-35), `pop.efficacy.rule` (line 11), `demo.bmi.rule` (line 14,
SME-38) and `ae.teae.no_start` (line 18, SME-41). The three ADVS records
(lines 20 to 22, SME-36, SME-42 and SME-37) stay custom over version 3:
BACKLOG lists `i17.eot-visit-number` and `i17.visit-subset` as candidates
for catalog@4, and whether a sockets amendment (ADR-025) or a version 4
takes them is not settled (SME-50, SME-51).

#### SME-35 `trt.end.source`: the end of treatment

- Question: As built, ADSL.TRTEDT is the end date of the last exposure
  record by EXSEQ; when that record has no end date, it is the date of the
  first disposition event, even when an earlier record has an end date.
  That is the rule of Pilot 7's ADaM. The Define-XML of ADSL.TRTEDT falls
  back to the date of discontinuation only if the subject "discontinued
  after visit 3"; the build always falls back. Which rule?
- Where: std-2a: record `custom:trt-end-last-record`, line 4 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl, status `conflict` (ADR-022
  decision 7); docs/reports/std-2a.md. Since std-2c2 the line is
  `trt.end.source: last_ex_record_end_else_disposition` of `catalog@3`,
  still a `conflict` (docs/reports/std-2c2.md, step 9).
- Options: A, the build's rule: always fall back. B, the Define-XML: fall
  back only for a subject who discontinued after visit 3.
- Recommended: A, per recommendation, pending SME review (std-2a); the owner's
  answer to std-2's second question keeps the build's value. Source of the
  question: the Define-XML, ADSL.TRTEDT. Source of A: Pilot 7's
  specification of ADSL.TRTEDT, in the public pilot repository, and the
  reference ADaM it builds (ADR-024, decision 7); no document of the kit
  states it, so by the general order (the documents decide) B would be
  taken.
- Current state: follows A. std-2a's custom record replaced the record of
  `trt.end.source`: no alternative of catalog@2 gives the build's rule
  (the nearest, `ds_date_when_ex_missing`, changes TRTEDT for 4
  subjects). Version 3 of the standard takes it up (BACKLOG
  `i24.last-record-fallback`): the alternative
  `last_ex_record_end_else_disposition`, which the pilot's line 4 names
  since std-2c2.
- Numbers: none on the pilot. The 6 subjects who fall back all
  discontinued after visit 3 (their first disposition event is at visit
  4 or later), so A and B give the same dates for all 254 subjects; 4 of
  the 6 have an earlier record with an end date (std-2a).
- Take with SME-18, whose record also binds TRTEDT.

#### SME-36 `custom:advs-baseline-visit`: the baseline of vital signs

- Question: Is the baseline record of a vital sign the record flagged in
  SDTM (the Define-XML: ABLFL is VS.VSBLFL), or the record of the visit
  BASELINE, per parameter and time point (as built)?
- Where: std-2a: record `custom:advs-baseline-visit`, line 20 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl, status `conflict`;
  docs/reports/std-2a.md.
- Options: A, the visit BASELINE (as built). B, VS.VSBLFL.
- Recommended: A, per recommendation, pending SME review (std-2a); the owner's
  answer to std-2's second question keeps the build's value. Source of the
  question: the Define-XML, ADVS.ABLFL and ADVS.BASE. A rests on the reference
  ADaM, which it reproduces, not on a document: by the general order B would be
  taken.
- Current state: follows A.
- Numbers: none on the pilot: the two rules give the same 2,783 records.
  The baseline feeds the two vital signs grids (Out14-3-3-1a and 1b).
- Take with SME-04, the same kind of question the other way round: there
  the documents name the visits and the build does not.

#### SME-37 `custom:advs-eot-last-visit`: the end-of-treatment visit

- Question: SAP 11.6 makes the end of treatment of vital signs the "last
  visit on or before Week 24 visit". As built, it is the last visit after
  Week 2, Week 26 included, so 1,220 of the 2,496 end-of-treatment records
  repeat Week 26. Which rule?
- Where: std-2a: record `custom:advs-eot-last-visit`, line 22 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl, status `conflict`;
  docs/reports/std-2a.md.
- Options: A, the build's rule. B, the SAP: the last visit on or before
  Week 24.
- Recommended: A, per recommendation, pending SME review (std-2a); the owner's
  answer to std-2's second question keeps the build's value. B is the SAP's
  reading. Source of the question: SAP 11.6. A rests on the reference ADaM and
  on CDISC's example, whose End of Treatment results it reproduces, not on a
  document: by the general order B would be taken. catalog@3 has the
  alternative `bds.eot.record: last_analysis_visit`, citing admiral's ADVS
  template (std-2c1). The pilot's record stays custom over version 3:
  the pilot numbers the record AVISITN 99 where the catalog numbers it
  9999, and the catalog's fragments read the house's BDS chain, which
  Pilot 7's advs.yaml does not hold (std-2c1; BACKLOG `i17.eot-visit-number`
  leaves form or rule unsettled). How admiral differs from the catalog
  is in SME-50.
- Current state: follows A; the reference ADaM gives the same records.
- Numbers: the End of Treatment rows of both vital signs grids
  (Out14-3-3-1a and 1b; CDISC's example groups AVISIT "End of Treatment"
  as AnlsGrouping_09_Visit_11) read these records. Under B all 1,220
  records that repeat Week 26 take an earlier visit and none is dropped,
  so no n changes; in each grid 69 of the 96 cells of the End of
  Treatment rows Mean (SD), Median, Q1, Q3 and Min, Max change, over the
  four parameters. No other row changes. std-2a computed this with a
  script outside the repository (docs/reports/std-2a.md).
- Take with SME-33: 11 of the 12 End of Treatment minima and maxima of
  temperature are SME-33's `formats` entries, a difference of pattern only.
  Under B the Min, Max row of temperature changes in 2 cells of Out14-3-3-1a
  and in 2 of 1b (std-2a), which would then differ from CDISC's example in
  value. Each of the 69 cells per grid that B changes would need an entry
  `rule_choice` (the rule above, under "Issue #31").

#### SME-38 `demo.bmi.rule`: the baseline BMI

- Question: The Define-XML gives ADSL.BMIBL as
  WEIGHTBL/((HEIGHTBL*100)**2), and its ItemDef has
  `SignificantDigits="1"`, one decimal. As built, the height in cm is
  divided by 100 and the BMI is stored rounded to 1 decimal, a tie half
  away from zero (Pilot 7's specification of ADSL.BMIBL). Is the
  Define-XML's "*100" a slip? Does `SignificantDigits="1"` state a stored
  rounding, and is half away from zero the rule for a tie?
- Where: std-2a: record `custom:demog-bmi-rounded`, line 14 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl, status `conflict` (the
  formula); docs/reports/std-2a.md. Since std-2c2 the line is
  `demo.bmi.rule: derived_rounded` with `decimals` 1, of `catalog@3`,
  still a `conflict` (docs/reports/std-2c2.md, step 9).
- Options: on the formula, A, the build's (the height divided by 100); B, the
  Define-XML's as written, which gives values 10^8 times smaller than A. On the
  storage, A, stored rounded to one decimal (the build; the Define-XML's one
  decimal); B, full precision, rounded once at display, as `demo.bmi.rule` of
  catalog@2 does (BACKLOG `i12.bmi-unrounded`). On a tie, A, half away from
  zero (Pilot 7); B, half to even.
- Recommended: A on each part, per recommendation, pending SME review (std-2a):
  the "*100" is a slip. Source: the Define-XML, ItemDef ADSL.BMIBL (the formula
  and one decimal). SAP 9.2 names the baseline BMI and its categories without a
  precision. No document of the pilot states how a tie rounds: half away from
  zero rests on Pilot 7's specification alone.
- Current state: follows A. ADR-024 (decision 7) gives `demo.bmi.rule` a
  slot `decimals` for a value stored rounded; the pilot's record takes it
  (`derived_rounded`, 1). The house default of `open-default@3` is B of
  the storage (`derived`, full precision).
- Numbers: none in a grid of the kit while SME-09 keeps A: Out14-1-1 has no BMI
  row (docs/reports/issue-31.md). B of the formula changes ADSL.BMIBL of every
  subject with a height and a weight; under B of the storage ADSL holds the
  unrounded value, and one subject's BMIBLGR1 changes (254 cells of ADSL:
  BMIBL 253, BMIBLGR1 1; std-2c2's check by result,
  docs/reports/std-2c2.std-2a.0529164.gate.log). The tie rule changes
  nothing on the pilot: half away from zero and half to even give the same
  BMIBL for all 253 subjects that have one, and no value falls on a half
  (std-2a).
- Take with SME-09: its B adds the rows of SAP 9.2, BMI among them, to
  Out14-1-1. Take with SME-43: a BMI kept at full precision shows its row
  at 10 and 11 decimals under the house default's decimals.

#### SME-39 The ARS terms "HOUSE DEFAULT" and "SAFETY"

- Question: When the house writes the ARS text of an output from the
  decision records, an output that the house's default includes gets the
  reason "HOUSE DEFAULT", and the outputs of the safety families get the
  purpose "SAFETY": two sponsor terms, declared in the ARS file's
  `terminologyExtensions`. Today's purpose, EXPLORATORY OUTCOME MEASURE,
  does not fit the safety families. Are these the right terms?
- Where: ADR-024 (the owner approved its text on 2026-12-04), decision 3;
  std-2c builds it.
- Options: A, the two sponsor terms. B, the ARS terms only, with today's
  purpose.
- Recommended: A, per recommendation, pending SME review (ADR-024). ADR-024
  marks the purpose term only; the list keeps the reason term under review too.
  Source of the form: the ARS model, which takes a sponsor's terms in
  `terminologyExtensions`.
- Current state: accepted (ADR-024, 2026-12-04); built in version 3
  (src/specfirst/compile/arstext.py, in `main` at `99b0584`).
- Numbers: none: the text of the ARS file changes, no result.
- Take with SME-49 (a third sponsor term) and SME-53.

#### SME-40 `bds.timepoint.handling`: several time points in one visit

- Question: The house's ADVS takes one record per parameter and visit.
  Should its default refuse an SDTM with several positions or time points
  in one visit (`one_per_visit`), rather than reduce them silently? The
  other alternative, `per_timepoint`, carries ATPT and ATPTN and keeps the
  baseline, the analysis visits and the end-of-treatment record per
  parameter and time point, as admiral's ADVS template and Pilot 7 do.
  And for the pilot: does the Define-XML's ADVS.ATPT (its comment
  "VS.VSTPT") state `per_timepoint`?
- Where: ADR-024, decision 5 (#17: `i17.positions-refused`,
  `i17.dtype-null`); std-2c1 built it. The pilot's record: line 56 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl (std-2c2, step 9).
- Options: for the house default, A, `one_per_visit` with the refusal; B,
  `per_timepoint`. For the pilot's record, A, `per_timepoint` stated by
  ADVS.ATPT (as built); B, not stated by it (a conflict or a default).
- Recommended: for the house default A, per recommendation, pending SME
  review (ADR-024). Source of A: none in the docs; the refusal is the
  house's own (`i17.positions-refused`). Source of B: admiral's ADVS
  template; Pilot 7. For the pilot's record A, per recommendation,
  pending SME review (std-2c2); source: the Define-XML, ADVS.ATPT.
- Current state: accepted (ADR-024, 2026-12-04); built in version 3: the
  house default of `open-default@3` is `one_per_visit`, refused, not
  reduced (BACKLOG `i17.positions-refused`, done). The pilot takes
  `per_timepoint` (B of the house default; A of its own record): since
  std-2c2 its line 56 is `bds.timepoint.handling: per_timepoint`, status
  `stated`, source `document_rule`, cited to the Define-XML's ADVS.ATPT
  ("VS.VSTPT"); per recommendation, pending SME review
  (docs/reports/std-2c2.md).
- Numbers: the pilot is such an SDTM. Were its record `one_per_visit`
  (the house default, A), its ADVS would be refused: the check of
  positions per visit fails in 26,650 rows (std-2c2's check by result,
  docs/reports/std-2c2.std-2a.0529164.gate.log); its line 56
  (`per_timepoint`) passes. Under A a generated SDTM with several time
  points in one visit is refused; whether the design writes such an SDTM,
  the ADR does not say.

#### SME-41 `ae.teae.no_start`: an AE without a start date

- Question: Is an adverse event without an analysis start date (a start
  date that is missing, or a year alone, which is not imputed)
  treatment-emergent? The Define-XML (ADAE.TRTEMFL) sets the flag to Y only
  "If ASTDT >= TRTSDT > .", so such an event is N (as built). SAP 11.2
  imputes "a completely missing adverse event start date" as the day of
  first dose, which makes the event emergent.
- Where: std-2a: record `custom:teae-no-start-date`, line 18 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl, status `conflict`;
  docs/reports/std-2a.md. Since std-2c2 the line is
  `ae.teae.no_start: not_emergent` of `catalog@3`, still a `conflict`,
  cited to the Define-XML's ADAE.TRTEMFL and SAP 11.2
  (docs/reports/std-2c2.md, step 9).
- Options: A, not emergent (as built; the Define-XML). B, SAP 11.2: a
  completely missing start date is the day of first dose, so the event is
  emergent; a partial one is compared by year and month. C, `emergent`, the
  house default of ADR-024's new entry `ae.teae.no_start` and version 2's
  fixed rule (admiral's `derive_var_trtemfl`): every event without an analysis
  start date is emergent unless it ended before the first dose, a year alone
  included. ADR-024 cites SAP 11.2 for C too; SAP 11.2 imputes only a
  completely missing date.
- Recommended: for the pilot's record A, per recommendation, pending SME review
  (std-2a); the owner's answer to std-2's second question keeps the build's
  value. For the house default of `ae.teae.no_start`, C, per recommendation,
  pending SME review (ADR-024, decision 7). Source of the question: the
  Define-XML, ADAE.TRTEMFL; SAP 11.2; admiral's `derive_var_trtemfl`.
- Current state: follows A. ADR-024 (decision 7) makes the rule a catalog
  entry, `ae.teae.no_start`, whose house default is C; the pilot keeps
  `not_emergent` (A).
- Numbers: none between A and B on the pilot. Its AE start dates are complete
  (1,165), a year and month (15) or a year alone (11); none is missing, so B
  leaves the 11 events N (std-2a). All 11 fall in a year before their subject's
  treatment start, and every one of those subjects has a TRTSDT, so SAP 11.2's
  rule for a partial date ("the year and/or the month is the same as the
  treatment start year and month") leaves them N too. The SAP's imputation to
  the day of first dose meets no event of the pilot. Under C all 11 are
  emergent: 27 cells of ADAE change (TRTEMFL 11, AOCCFL 1, AOCCPFL 8,
  AOCCSFL 7; std-2c2's check by result,
  docs/reports/std-2c2.std-2a.0529164.gate.log).
- Take with SME-02, SME-03 and SME-47.

#### SME-42 `custom:advs-nominal-visits`: visits without an analysis visit

- Question: As built, an ADVS record of a scheduled visit from Baseline to
  Week 26 keeps that visit as its analysis visit. Records of the
  screening, unscheduled, ambulatory ECG placement and removal, and
  retrieval visits get none, and ANL01FL flags every record that has one.
  The Define-XML's comments on ADVS.AVISIT and ADVS.ANL01FL leave AVISIT
  missing for screening, unscheduled and event related visits, with "AMBUL
  ECG REMOVAL" as an example of the last. Its code lists of AVISIT and
  AVISITN have no value for the ambulatory ECG placement visit (2,060
  records) or the retrieval visit (360). Does the closed code list state
  that those two visits have no analysis visit?
- Where: std-2a: record `custom:advs-nominal-visits`, line 21 of
  kits/cdiscpilot01/gold/decisions/safety.jsonl, status `stated`, source
  `document_rule` (a conflict before the second pass of std-2a's review);
  docs/reports/std-2a.md.
- Options: A, yes: the code lists state it, and the record is `stated`
  (as built). B, no: the documents state it only for the visits the
  comments name, and the record is a `conflict`.
- Recommended: A, per recommendation, pending SME review (std-2a).
  Source: the Define-XML, ADVS.AVISIT, ADVS.AVISITN and ADVS.ANL01FL with
  their code lists.
- Current state: follows A.
- Numbers: none: under both the build keeps its value (ADR-022, decision
  7); B changes only the record's status. Were the retrieval visit given
  an analysis visit that the end-of-treatment rule takes (SME-37), 300
  end-of-treatment records of 30 subjects (now Week 4 to Week 20) would
  change and 6 subjects would gain one (60 records); the placement visit
  lies before Week 2 and cannot become it. std-2a read this from the
  reference ADVS and counted no grid cells.

SME-43 to SME-48 are six of the seven choices std-2c2 took per
recommendation (docs/reports/std-2c2.md, "Choices per recommendation,
pending SME review"; its review, docs/reports/std-2c2.review.md, F7, F9
and F10); the seventh, the pilot's `per_timepoint`, is in SME-40.
The review asks that SME-43 and SME-44 be here before std-2d or real-4
builds a table by relative decimals.

#### SME-43 `tfl.decimals.rule: relative_to_data`: the decimals of the data

- Question: Under the alternative `relative_to_data`, the mean and median
  take one more decimal than the data and the SD two more (the catalog
  cites the pilot's CSR, Table 14-2.01). What are "the decimals of the
  data": those of the stored values (as built), those of the collected
  value, or a number capped?
- Where: std-2c2, step 11 (`i23.relative-decimals`; machine/ard.py,
  `DATA_DECIMALS` and `decimals_of`); the house default of
  `open-default@3` for the demographics and the vital signs tables;
  catalog@3 entries/tfl.decimals.rule.yaml.
- Options: A, the stored values, read to 9 decimals at most; the noise of
  binary floating point (98.6 - 97.9) is not a decimal of the data (as
  built). B, the decimals of the collected value. C, a cap on the data's
  decimals.
- Recommended: A, per recommendation, pending SME review (std-2c2). The
  report names B and C as the other readings. No public source is named
  for A; the CSR's Table 14-2.01, which the catalog cites for the rule,
  prints the mean height with 1 decimal (the numbers below).
- Current state: follows A; in code only, no ARS template or layout of
  `open-default@3` changes. No gate builds a derived continuous row or
  the vital signs output on version 3 (the review, F2);
  tests/unit/test_layout_std2c.py holds a derived value and a row
  grouping on small data.
- Numbers: on the pilot under A (the review's F9): the stored heights
  have 2 decimals (137.16 and 185.42 are 54 and 73 inches in
  centimetres), so the height row of Out_DM gives the mean and SD
  "162.571 (11.5231)" for placebo, "163.425 (10.4216)" for low dose and
  "165.819 (10.1308)" for high dose, where the CSR prints the mean height
  of low and high dose with 1 decimal (163.4 and 165.8;
  kits/cdiscpilot01/gold/exceptions.yaml). Age is as the CSR (75.2
  ( 8.59) for placebo). A value derived at full precision (a BMI under
  the house default `derived`, SME-38) shows its whole row at 10 and 11
  decimals, every arm included. real-4 builds Table 14-2.01.
- Take with SME-44, SME-38, SME-12 and SME-33.

#### SME-44 `tfl.decimals.rule`: "the row" is the display row

- Question: The catalog takes the decimals of the data from "the values
  summarized in the row". As built, the row is the display row, so in the
  vital signs table by visit a parameter's decimals are taken visit by
  visit. Should they be taken per parameter?
- Where: std-2c2, step 11 and the review's F2 and F10 (machine/grid.py,
  `_row_decimals`); `open-default@3` layout/vitals-by-visit.yaml (rows by
  parameter and visit) and `tfl.vs.layout: side_by_side`.
- Options: A, the display row (as built): each parameter and visit keeps
  its own decimals; side by side, the observed and change columns of a
  row share the larger. B, per parameter: a block of rows grouped by
  parameter takes one number of decimals for all its visits.
- Recommended: A, per recommendation, pending SME review (std-2c2); it
  follows the catalog's word "row". The report notes that a common
  convention takes the decimals per parameter (B). No public source is
  named for either.
- Current state: follows A; no gate builds the vital signs output on
  version 3 (the review, F2).
- Numbers: under A a visit whose stored values happen to be whole shows
  fewer decimals than the parameter's other visits; the documents count
  no cells.
- Take with SME-43 and SME-33.

#### SME-45 The `evidence` of the pilot's 11 conflicts and 2 quirks

- Question: Record schema version 1 gives a conflict of one citation, and
  a gold quirk, `evidence`: a pointer to what the reference does. Does
  each pointer say rightly what the reference does?
- Where: std-2c2, step 9 and "`evidence.in` takes `ars`"; the lines of
  kits/cdiscpilot01/gold/decisions/safety.jsonl. In the reporting event
  (`ars`, CDISC's example): line 24 (SME-05), 28 (SME-07), 31 (SME-08), 33
  (SME-10), 41 (SME-14), 46 (SME-15), 51 (SME-11), 53 (SME-12), 55
  (SME-17), and the quirk on line 19 (SME-19). In the reference ADaM
  (`adam`): line 20 (SME-36), 22 (SME-37), and the quirk on line 5
  (SME-18).
- Options: A, each pointer as written. B, a pointer corrected where the
  SME reads the reference otherwise.
- Recommended: A, per recommendation, pending SME review (std-2c2): each
  pointer is the executor's reading of CDISC's example and the reference
  ADaM.
- Current state: follows A. The review checked by script that the `ars`
  anchors exist (F7); no script of the repository checks them.
- Numbers: none: `evidence` is not a reader's input and changes no build.

#### SME-46 A generated study holds no questionnaire

- Question: The generator writes no QS domain, so a generated study
  cannot state `pop.efficacy.rule: post_baseline_records_of_scales`, the
  alternative the pilot's SAP states (line 11). Is it right that
  generated kits never state it?
- Where: std-2c2, step 4 (`probes.NOT_WRITTEN`).
- Options: A, no generated study states the alternative (as built). B,
  the generator writes questionnaires so that it can.
- Recommended: A, per recommendation, pending SME review (std-2c2). No
  source is named.
- Current state: follows A.
- Numbers: none on the pilot, whose record states it.

#### SME-47 N for a flag, and a probe held by an other value

- Question: In the check by result, Pilot 7 stores TRTEMFL Y or N and the
  house (admiral's `derive_var_trtemfl`) Y or no value. Is N, for a flag
  whose name ends in FL, a difference of form only? And where a record's
  value means what a missing value means (an event without a start date
  not emergent), its probe changes nothing; may an other value of the
  record that changes a cell show that the fragment reaches the table?
- Where: ADR-025, "Amendment of std-2c2 (2026-12-05)", items 2 and 3;
  kits/cdiscpilot01/gold/sockets.yaml; docs/reports/std-2c2.md, step 10.
- Options: on N, A, form (as built); B, a difference of value. On the
  probe, A, held by an other value (`held_by_others`, with `--others`
  only); B, the record stays `inert`, not covered.
- Recommended: A on both, per recommendation, pending SME review
  (std-2c2). No source is named.
- Current state: follows A: `ae.teae.no_start` is held by an other value
  that changes 27 cells; the check by result passes on the pilot.
- Numbers: none in a build. Under B of the probe the check would count
  `ae.teae.no_start` inert, not held.
- Take with SME-41.

#### SME-48 The EPOCH of a generated adverse event without a start date

- Question: A generated adverse event without a start date keeps its
  EPOCH, taken from its true start. Would such data carry an EPOCH?
- Where: std-2c2, the generator (gen/sdtm.py, `0d4fa12`); the review's
  F7, item 1.
- Options: A, keep EPOCH from the true start (as built). B, leave EPOCH
  empty, which CDISC CORE's rule CORE-000701 flags.
- Recommended: A, per recommendation, pending SME review (std-2c2); a
  choice of the generator's realism. No source is named for A;
  CORE-000701 flags B (`0d4fa12`).
- Current state: follows A.
- Numbers: none on the pilot; the SDTM of generated kits only.

SME-49 to SME-53 are the choices std-2c1 took per recommendation
(docs/reports/std-2c1.md, "Choices per recommendation, pending SME
review" and "The freeze"; ADR-003, the amendment of std-2c, point 9;
src/specfirst/compile/arstext.py). They were added after review pass 7
of this list found them missing.

#### SME-49 The sponsor term STUDY INPUT

- Question: When the house writes the ARS text of an output, a record of
  `tfl.output.include` stated by the study's answers to the asks
  (`answers`) gets the reason "STUDY INPUT", a sponsor term beside
  SME-39's two. Is that the right term?
- Where: std-2c1 (src/specfirst/compile/arstext.py, the reasons);
  docs/reports/std-2c1.md.
- Options: A, the sponsor term STUDY INPUT (as built). B, one of the ARS
  model's own reason terms.
- Recommended: A, per recommendation, pending SME review (std-2c1): such a
  record is neither SPECIFIED IN PROTOCOL nor SPECIFIED IN SAP, and
  ADR-024 names only the protocol, the SAP and the house default. Source
  of the form: the ARS model, which takes a sponsor's terms in
  `terminologyExtensions`.
- Current state: follows A.
- Numbers: none: the text of the ARS file changes, no result.
- Take with SME-39.

#### SME-50 `bds.eot.record: last_analysis_visit`: its slot and its pick

- Question: The catalog's alternative takes the last analysis visit after
  a visit given by its number (`after: 2`, not the visit's name), orders
  the analysis visits by number, then date, then VSSEQ, has no upper
  bound, and numbers the record AVISITN 9999. admiral's ADVS template
  reads 4 < AVISITN <= 13, picks the record by date first (ADT, then
  AVISITN, then AVAL) and numbers it 99, as Pilot 7's ADVS does. Is the
  catalog's alternative right?
- Where: std-2c1 (catalog@3 entries/bds.eot.record.yaml); BACKLOG
  `i17.eot-visit-number` (open, a candidate for catalog@4);
  docs/reports/std-2c1.md.
- Options: A, as in catalog@3. B, slots or alternatives for the number
  of the record, an upper bound of the visits and the order of the pick
  (a version 4).
- Recommended: A for catalog@3, per recommendation, pending SME review
  (std-2c1), which reads that neither public source backs the catalog on
  the end-of-treatment number. Source of the alternative: admiral's ADVS
  template (read at its commit `1a14e9e`); Pilot 7's ADVS.
- Current state: follows A; the pilot's record (SME-37) stays custom over
  version 3.
- Numbers: none on the pilot, whose record is custom; the documents count
  none for generated kits.
- Take with SME-37 and SME-51.

#### SME-51 `bds.window.table: nominal_visit`: which visits, named how

- Question: The catalog's `nominal_visit` keeps every scheduled visit as
  an analysis visit. admiral's ADVS template and Pilot 7's ADVS leave out
  the retrieval and ambulatory ECG visits as well, and name the analysis
  visit in title case with its week. Should the subset of visits, and the
  name and number of the analysis visit, be slots?
- Where: std-2c1, "The freeze"; BACKLOG `i17.visit-subset` (open, a
  candidate for catalog@4); docs/reports/std-2c1.md; BACKLOG
  `pv.bds-visits-by-name` (real-6, ADR-042).
- Options: A, as in catalog@3. B, slots for the subset of visits and for
  the name and number of the analysis visit (a version 4).
- Recommended: A for catalog@3, per recommendation, pending SME review
  (std-2c1), which reads that neither public source backs the catalog on
  the visit subset or the visit's name and number. No public source is
  named for A; source of B: admiral's ADVS template and Pilot 7's ADVS
  (BACKLOG `i17.visit-subset`).
- Current state: follows A; the pilot's record (SME-42) stays custom over
  version 3.
- Numbers: none on the pilot, whose record is custom; the documents count
  none for generated kits. On the reproduction kit pharmaverse-generic
  (real-6, on `main` since `37d4aeb`; docs/reports/real-6.md, "Numbers
  for SME-76 to SME-78", paragraph SME-77): the 4310 records of the
  ambulatory ECG (2060 and 1890) and retrieval (360) visits are each
  their own analysis visit in ours, with ANL01FL Y, and get none in
  admiral's template (AVISIT, AVISITN and ANL01FL differ in 4310 cells
  each); ours derives CHG on them and on the 10 unscheduled records, the
  template does not (4320 cells), and neither option here moves that:
  ours derives CHG whatever the analysis visit; a baseline from a
  screening visit is Baseline in ours (AVISIT and AVISITN in 265 cells
  each); and 44 end-of-treatment records repeat a record of the
  ambulatory ECG removal visit (SME-78). Each is an entry of the backlog
  record `pv.bds-visits-by-name`.
- Take with SME-42 and SME-50.

#### SME-52 The labels and cell templates of the house layout templates

- Question: The four house layout templates of `open-default@3`
  (demographics, AE summary, organ class and term, vital signs by visit)
  choose their labels and cells: "Mean (SD)" as `{mean} ({sd})`; the vital
  signs headings "<visit>: observed value" and "<visit>: change from
  baseline" when stacked; the p-value in the first row of a
  characteristic. Are these right?
- Where: ADR-003, the amendment of std-2c, point 9; std-2c1, the house
  layout templates; docs/reports/std-2c1.md.
- Options: A, as built. B, other labels or cells an SME states.
- Recommended: A, per recommendation, pending SME review (std-2c1,
  ADR-003). No source is named.
- Current state: follows A. The grids of the pilot kit are unchanged
  (ADR-003: each new key of layout version 0 is optional).
- Numbers: none: labels and the place of a value, no result.

#### SME-53 The purpose and the population line in the house's words

- Question: When the house writes the ARS text of an output, the purpose
  (SME-39's SAFETY for the safety tables) and the line of the Title
  section that names the population come from the values of the
  decisions through the house's templates: the line from the analysis
  set of `tfl.population`, in the house's fixed words ("Safety
  Population", "Intent-to-Treat Population", "Efficacy Population").
  They take no text of the records or of the study's documents, unlike
  the reason, the references and the descriptions. Is that right?
- Where: ADR-024, decision 3 (the population line from `tfl.population`);
  std-2c1 (src/specfirst/compile/arstext.py, its opening note; the house
  ARS templates of `open-default@3`, e.g. ars/demographics.yaml).
- Options: A, the house's fixed words, by the value (as built). B, the
  name of the analysis set as the study's documents write it (an option
  this list states; the source names none).
- Recommended: A, per recommendation, pending SME review (std-2c1). No
  source is named.
- Current state: follows A.
- Numbers: none: the text of the ARS file, no result.
- Take with SME-39.

### catalog@4 (track catalog4: ADR-029, ADR-030, the amendment of ADR-003)

SME-60 to SME-74 are choices of the part catalog-4, per recommendation,
pending SME review, checked on track/catalog4 at `e26bf70`, and again on
`main` at `a9f80b1` (2026-12-11; the changes of `b2bff06` and
`abc6ec3`), where catalog@4 and open-default@4 were drafts (frozen on 2026-12-14, ADR-029)
(standard/versions.yaml). "Read" means a public file opened, as
catalog@4's sources.yaml records it; "cited" means named from the
published document, not fetched. The pilot's numbers are from its SDTM:
DM 306 subjects; arm code Scrnfail 52; DS SCREEN FAILURE 52; every
subject has a DISPOSITION EVENT; 254 with an EX record; no RANDOMIZED
record in DS; no ARMNRS in DM. The report of catalog-4a
(docs/reports/catalog-4a.md, section "Which subjects ADSL holds") holds
them with the script that counts them. No kit names catalog@4 yet: no
output of any kit changes until version 4 is frozen and the slice moves
to it (part catalog-4d).

#### SME-60 `pop.adsl.subjects`: the four rules of which subjects ADSL holds

- Question: Are these the rules a statistician meets for the subjects of
  ADSL, and is one missing ("all who signed informed consent", "all
  enrolled")?
- Where: ADR-029; catalog@4 entry `pop.adsl.subjects` (frozen on 2026-12-14).
- Options: all_dm (admiral, inst/templates/ad_adsl.R, read);
  exclude_screen_failures (CDISC Pilot 7, adsl_v1.yaml,
  `DM.ACTARM <> 'Screen Failure'`, read); disposition_or_dosed (ICH E3,
  section 10.1, cited); randomized_or_dosed (ICH E9, sections 5.2.1 and
  6.3, read). ADaMIG 1.3: one record per subject; which subjects is the
  sponsor's choice (cited).
- Recommended: the four as listed; no fifth until a source states one,
  per recommendation, pending SME review (catalog-4).
- Current state: the entry in catalog@4 (frozen on 2026-12-14).
- Numbers: the pilot's ADSL holds 306 / 254 / 306 / 254 subjects under
  the four rules of catalog@4, in the order above (with catalog@4's
  randomized rule; SME-61).

#### SME-61 `pop.adsl.subjects`: what a screen failure is in data

- Question: A subject is a screen failure when any one of the three
  signals below holds. Are these the right signals, and is the exception
  in (c) right: a subject with a disposition event SCREEN FAILURE who
  was randomized later is not a screen failure?
- Where: ADR-029; the entry's definition; the house layer
  adam/adsl-without-armnrs.yaml.
- Options: (a) DM.ARMNRS = SCREEN FAILURE (SDTMIG 3.4, DM, cited); (b) an
  SDTM without ARMNRS: the planned arm code SCRNFAIL, Scrnfail or
  scrnfail (the convention of SDTMIG 3.2; yamaa has no function that
  changes case); (c) a disposition event (a DS record of category
  DISPOSITION EVENT) whose standardized term is SCREEN FAILURE, and the
  subject not randomized.
- Recommended: the three signals, any one of them enough, per
  recommendation, pending SME review (catalog-4).
- Current state: the entry's definition and the house layer above. The
  pilot stays on version 3 until part catalog-4d; there its 52 screen
  failures leave RANDFL and ITTFL (306 to 254 subjects flagged), SAFFL
  (254) and EFFFL (234) stay, and no printed cell of its three compiled
  outputs moves (catalog-4c report).
- Numbers: on the pilot 52 by arm code and 52 by DS. Version 3's fixed
  randomized rule (RANDFL) compares SCRNFAIL in capitals only, and the
  pilot has no RANDOMIZED record, so there its 52 screen failures count
  as randomized. catalog@4 reads SCRNFAIL and NOTASSGN in three spellings
  (standard/BACKLOG.yaml, `i36.randfl-case`, accepted for catalog@4;
  approved 2026-12-07 through the base session). Version 3 stays frozen,
  so the pilot, on version 3 until part catalog-4d, still counts them as
  randomized.

#### SME-62 `pop.adsl.subjects`: a disposition event of the study

- Question: Should a randomization (a protocol milestone) count as
  entering the study for the rule disposition_or_dosed?
- Where: ADR-029; the entry `pop.adsl.subjects`.
- Options: A, a DS record of category DISPOSITION EVENT, the screen
  failure's included. B, also the protocol milestones (RANDOMIZED,
  INFORMED CONSENT).
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Source: SDTMIG, DS, DSCAT (cited; named by this list, not by ADR-029).
- Current state: follows A in catalog@4 (frozen on 2026-12-14).
- Numbers: none on the pilot (all 306 have an event). The options differ
  only for a subject randomized, not yet dosed and without an event.

#### SME-63 `pop.adsl.subjects`: an exposure record

- Question: Is any EX record, whatever its dose, an exposure?
- Where: ADR-029; the entry `pop.adsl.subjects`.
- Options: A, any EX record (placebo with dose 0 included). B, only a
  dose above 0 (this drops the placebo subjects). C, a record with a
  dose as the alternative `first_ex_with_dose` of `trt.start.source`
  (the house default) defines it: EXDOSE above 0, or 0 with PLACEBO in
  EXTRT (admiral, the ADSL vignette, as that entry cites it). Under A a
  subject whose EX records all have dose 0 and no placebo is in ADSL
  with no treatment start date.
- Recommended: A, per recommendation, pending SME review (catalog-4). No
  public source is named.
- Current state: follows A in catalog@4 (frozen on 2026-12-14).
- Numbers: 254 subjects of the pilot have an EX record.

#### SME-64 `pop.adsl.subjects`: the house default all_dm, provisional

- Question: Is all_dm the right default, provisional, decided by the
  study statistician?
- Where: ADR-029 and ADR-030; open-default@4, defaults.yaml.
- Options: all_dm (admiral, read); exclude_screen_failures (CDISC Pilot
  7, read).
- Recommended: all_dm, provisional, per recommendation, pending SME
  review (catalog-4): it is today's ADSL, and the public sources split.
- Current state: open-default@4 defaults.yaml (frozen on 2026-12-14), which names this
  point (`point: SME-64`).
- Numbers: none (the rule of versions 1 to 3).

#### SME-65 ADAE and ADVS hold only the subjects of ADSL (a house rule)

- Question: Should ADAE and ADVS drop the records of subjects that ADSL
  does not hold?
- Where: ADR-029, decision 5 (the fourth addition of catalog-4a,
  approved as text on 2026-12-08); the parent specs adae.yaml and
  advs.yaml (a row filter); a conformance line; standard/BACKLOG.yaml,
  `i36.later-datasets`.
- Options: A, drop them. B, keep them with empty subject-level variables.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Source: ADaMIG 1.3: ADSL gives the subject-level variables of every
  analysis dataset (cited).
- Current state: follows A in open-default@4 (frozen on 2026-12-14).
- Numbers: none under all_dm. On the pilot, 0 of 1191 AE records and 0
  of 29643 VS records belong to a screen failure.

#### SME-66 `tfl.ae.socpt.threshold`: three readings of a threshold that names no arm

- Question: Is "in at least X percent of subjects" or "in any treatment
  group" ambiguous to a statistician, or does "in any treatment group"
  plainly mean at least one arm?
- Where: ADR-029, decision 6; the entry's `ambiguous` item and a reading
  note.
- Options: any arm (tern, has_fraction_in_any_col, read; FDA Standard
  Safety Tables and Figures, Table 15, cited); all arms together
  (cardinal, fda-table_15.R, `sum(n) / sum(N) >= 0.05`, read); per
  comparison (tern, read: has_fraction_in_cols, by the fraction of the
  named columns, and has_fractions_difference, by the difference of two
  columns; no alternative, since no table has one part per comparison).
- Recommended: a known ambiguous wording: the study is asked and the
  reader does not choose, per recommendation, pending SME review
  (catalog-4).
- Current state: the entry in catalog@4 (frozen on 2026-12-14).
- Numbers: none now.

#### SME-67 `tfl.ae.socpt.threshold`: the alternative min_percent_overall

- Question: Is the pooled percentage the subjects with the term in all
  treatment columns over the subjects of those columns, the total column
  excluded, at full precision, compared exactly?
- Where: ADR-029; the amendment of ADR-003 (the layout key
  `threshold.pooled`).
- Options: A, as stated. B, another pooling an SME states.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Source: cardinal, fda-table_15.R (read).
- Current state: a new alternative in catalog@4 (frozen on 2026-12-14).
- Numbers: none now.

#### SME-68 `tfl.ae.socpt.threshold`: what settles the wording without a person

- Question: Do a shell or title that names the arms, a worked example
  with counts, or a sentence elsewhere in the words of one alternative
  settle the wording?
- Where: ADR-029; the entry's `settled_by`.
- Options: A, those three. B, fewer or others.
- Recommended: A, per recommendation, pending SME review (catalog-4). No
  public source is named.
- Current state: the entry in catalog@4 (frozen on 2026-12-14).
- Numbers: none now.

#### SME-69 Design features come from the protocol, never from the records

- Question: A design feature holds when the design section of the
  protocol states it, cited there, and the data never decide it. Agreed?
- Where: ADR-029, decision 7 (the rule); ADR-030, decision 5 (the kit's
  record, and a check of the data that only warns); catalog.yaml,
  `design_rule`; STANDARD.md, "Design:".
- Options: A, as stated; a check of consistency with the data only warns.
  B, a feature may be derived from the records.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Source: ICH E3, section 9.1 (cited; named by this list, not by ADR-029
  or catalog@4).
- Current state: catalog@4 (frozen on 2026-12-14).
- Numbers: none.

#### SME-70 `design.crossover`: its definition

- Question: "The protocol assigns each subject a sequence of two or more
  treatments in planned periods. A titration within one arm, a rescue
  treatment and a switch after the planned treatment period are not
  periods." Is that right?
- Where: ADR-029 and ADR-030; catalog@4, the design features.
- Options: A, as written. B, another definition an SME states.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Source: ICH E9, section 3.1.2, Crossover Design (each subject is
  randomised to a sequence of two or more treatments), as catalog.yaml
  of catalog@4 cites it from `b2bff06` on (track/catalog4). Until then
  this list named section 2.2.2, which is Primary and Secondary
  Variables.
- Current state: catalog@4 (frozen on 2026-12-14); no entry names it yet; catalog.yaml
  names this point (its comment on `applies_when`).
- Numbers: none.

#### SME-71 `design.ascending_dose_cohorts`: its definition

- Question: "The protocol enrols cohorts one after another at ascending
  dose levels. Several dose arms that are randomized together are not
  cohorts." Is that right?
- Where: ADR-029; catalog@4, the design features.
- Options: A, as written. B, another definition an SME states.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  No public source is named, as catalog.yaml of catalog@4 says from
  `b2bff06` on (track/catalog4). ICH E4, which this list named before,
  describes parallel, crossover and titration designs of dose response,
  not cohorts enrolled one after another.
- Current state: catalog@4 (frozen on 2026-12-14); no entry names it yet; catalog.yaml
  names this point (its comment on `applies_when`).
- Numbers: none.

#### SME-72 `tfl.columns.arms`: the columns are the planned arms

- Question: Are the columns the planned arms of the stated design, headed
  by the protocol's names, with an arm nobody entered still a column with
  N = 0?
- Where: ADR-029; the entry's two alternatives (their meaning changes:
  migration lines; standard/BACKLOG.yaml, `i42.planned-arms`).
- Options: A, as stated. B, the columns are the arms found in the data.
- Recommended: A, per recommendation, pending SME review (catalog-4). No
  public source is named for an arm with N = 0; the entry's sources back
  the order of the arms (the ARS grouping, the CSR's column order).
- Current state: catalog@4 (frozen on 2026-12-14); knowledge/tfl.columns.arms.md names
  this point.
- Numbers: none on the pilot (every planned arm has subjects).

#### SME-73 The roles of `review.by` and `decides`

- Question: Are study-team, study-statistician, safety-physician,
  clinical-sme and house the right roles? Is one missing (medical
  monitor, data manager)?
- Where: ADR-029; catalog.yaml, `roles`.
- Options: A, as listed. B, more roles an SME states.
- Recommended: A, per recommendation, pending SME review (catalog-4). No
  public source is named.
- Current state: catalog@4 (frozen on 2026-12-14); open-default@4 defaults.yaml names
  this point, with SME-74, in its header.
- Numbers: none.

#### SME-74 Provisional defaults and who decides: `pop.safety.rule`, `tfl.ae.summary.rows`, `adae.population-flags`

- Question: Are the roles right, and which other defaults should be
  provisional?
- Where: ADR-029, decision 3; ADR-030, decision 1 (what a build does
  with them); open-default@4, defaults.yaml and house.yaml.
- Options: A, as listed, and no others yet:
  `pop.safety.rule`, both cases by design: the study statistician (the
  sentence of the FDA guide has two readings); `tfl.ae.summary.rows`
  standard_rows: the safety physician (the fatal row counts events with
  AESDTH = Y; the subject's death flag and AEOUT = FATAL are other
  rules); the house rule `adae.population-flags` (ADAE carries SAFFL and
  ITTFL): the study statistician. B, other roles, or more provisional
  defaults.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Sources, as defaults.yaml names them for `pop.safety.rule`: CDISC
  Pilot 7's ADSL spec (SAFFL: randomized and dosed), FDA Standard Safety
  Tables and Figures, section 2.1.1 (one reading of an ambiguous
  sentence), and ICH E9, section 6.3; none for the other two.
- Current state: open-default@4 (frozen on 2026-12-14): defaults.yaml (three records)
  and house.yaml (the rule `adae.population-flags`) name this point
  (`point: SME-74`).
- Numbers: none changes; a build on catalog@4 lists these decisions as
  unconfirmed (ADR-030).

#### SME-130 `trt.start.source` and `trt.end.source`: which exposure records have a dose

Written on track/catalog4 on 2026-12-14, before the freeze of version 4
(docs/reports/catalog-4c.md, section "The fix of the zero-dose control");
not on `main` until that part is merged.

- Question: An exposure record has a dose when EXDOSE is above zero; when
  EXDOSE is zero and EXTRT names placebo, written PLACEBO, Placebo or
  placebo; or when EXDOSE is zero and no exposure record of the subject
  has a dose above zero (a zero-dose control under any name: placebo,
  vehicle, saline, a coded name). Is that the right rule for the treatment
  start and end dates "of the records with a dose"?
- Where: ADR-029 (the owner's answer of 2026-12-14, "Fix in v4, then
  freeze (Recommended)", through the base session); catalog@4,
  `trt.start.source/first_ex_with_dose` (its definition) and the notes of
  `trt.end.source` (last_ex_end_date, last_ex_start_date,
  ds_date_when_ex_missing); migration lines; standard/BACKLOG.yaml,
  `i24.placebo-any-name` (issue #24, issue #60).
- Options: A, as stated (this fix). B, a zero-dose record has a dose when
  the subject is in the design's control arm (needs the arms of the
  design in the compile: part catalog-4d or later). C, a zero-dose record
  has a dose only when EXTRT contains the upper-case text PLACEBO, as in
  catalog@3.
- Recommended: A, per recommendation, pending SME review (catalog-4).
  Two known gaps, held by named tests (tests/unit/test_catalog4_zero_dose.py)
  and not refused: a zero-dose control that EXTRT does not name placebo,
  in a subject who also has a record with a dose above zero (a crossover
  or a double-dummy design), takes no part; and a subject of an active
  arm whose every exposure record has EXDOSE 0 counts as dosed, which is
  right for a placebo arm and wrong in a study that writes a dose not
  given as EXDOSE 0 in EX rather than leaving it out (SDTMIG v3.4 puts
  such a dose in EC with ECOCCUR = N; not every study does). Sources:
  the entry cites admiral's ADSL vignette (TRTSDTM from the EX records
  with EXDOSE above zero or a placebo record, matched there on the
  upper-case text PLACEBO), which backs option C, not A; no public source
  states A's extension (a zero-dose record counts when no record of the
  subject has a dose above zero, and the three spellings): it is the
  recommendation itself. SDTMIG v3.4's EX and EC domains (ECOCCUR), named
  for the second gap, are not among the sources the entry cites (it cites
  SDTMIG for DM.RFXSTDTC only); the frozen entry keeps that. yamaa has no
  UPPER or LOWER in an expression, hence three spellings.
- Current state: catalog@4, frozen on 2026-12-14 with this fix (`d058f44`,
  then the freeze `4237f9a`); catalog@3 (frozen) keeps option C, and its
  users are warned in the BACKLOG record.
- Numbers: none on the CDISC pilot: its EX has 226 records PLACEBO with
  EXDOSE 0 and 365 XANOMELINE above zero, no subject with both; TRTSDT,
  TRTSDTM, TRTEDT and SAFFL are the same for all 306 subjects of ADSL
  under the old and the new rule, for each end alternative with a dose
  and both rules of `trt.date.imputation` (the report holds the command
  and its output). On a study whose control is not written PLACEBO, the
  control arm keeps its treatment dates and its safety flag under A and
  loses them under C.

#### SME-131 `pop.adsl.subjects`: which output of a generated kit tells its rules apart

Written on track/catalog4 on 2026-12-16, in part catalog-4d2 (the
generator on version 4); not on `main` until that part is merged.
Number and wording by the base session's answer of 2026-12-16.

- Question: The generator writes, for each decision of the slice, when
  its alternatives can differ in the adverse event summary
  (`specfirst.gen.probes.REACHES`); a kit whose data leave such a pair
  the same is not written. The four rules of `pop.adsl.subjects` hold
  the same dosed subjects (a subject DM names a screen failure is never
  dosed), so a table on the safety set, or on a set within it, is the
  same under all four. On the randomized set they differ only for a
  randomized subject who is never dosed and has no disposition event
  yet: `disposition_or_dosed` does not hold that subject, the other
  three do. No probe of catalog@4 plants such a subject (its two probes
  separate the rules in the records of ADSL). Is it right to say "never"
  for the summary on the slice's studies?
- Where: src/specfirst/gen/probes.py (`REACHES`, the row
  `pop.adsl.subjects`, whose note names this point);
  tests/unit/test_gen_v4.py; catalog@4, `pop.adsl.subjects` and
  probes.yaml (screen_failure_never_dosed,
  subject_without_disposition_or_dose); standard/BACKLOG.yaml,
  `i36.randomized-undisposed-probe`.
- Options: A, "never", with the note "never on the slice's studies: the
  rules differ on the randomized set only for a randomized subject never
  dosed and without a disposition event, which no probe of catalog@4
  plants"; the four rules are told apart in ADSL (dataset level), not in
  the table. B, a condition by pair (a table on the randomized set under
  `all_randomized`, the pairs with `disposition_or_dosed`) with a probe
  that plants that subject: catalog@4 is frozen, so the probe can come
  with catalog@5 at the earliest (the BACKLOG record).
- Recommended: A (Recommended, pending SME review). The note says the one
  case it leaves out. Source: catalog@4's entry (its notes and its
  definition of disposition_or_dosed: "a disposition record of the
  category DISPOSITION EVENT"; RANDOMIZED is a protocol milestone).
- Current state: the row and its note on track/catalog4 (part 4d2); the
  BACKLOG record open for catalog@5.
- Numbers: none; no generated kit's table changes (the row decides which
  pairs a kit must separate, not a cell).

#### SME-132 open-default@5: the cells of a column without subjects

Written on track/catalog4 on 2026-12-21, for part catalog-5a (ADR-051,
decision 3c); not on `main` until that part is merged.
Number and wording by the base session's answer of 2026-12-21.

- Question: From catalog@4 a planned arm without a subject in the
  analysis set is a column of the table, with "(N=0)" under its label.
  The house's default percent format is `one_decimal_always`
  (zero_count count_and_percent) in the three tables with a percentage,
  so in such a column a count with its percentage reads "0 ", its
  percentage missing; under `one_decimal_zero_blank` the cell of a count
  of zero already shows "0". The statistics of a continuous variable
  (mean (SD), median, Q1 and Q3, min and max) read " ()" or ", " under
  either. In such a column, should a count with its percentage show the
  count alone ("0"), and a statistic show nothing?
- Where: ADR-003, amendment under ADR-051 (the layout key `subjects`);
  ADR-051, decision 3c; open-default@5, its four layouts
  (layout/ae-summary.yaml, layout/ae-soc-pt.yaml,
  layout/demographics.yaml and layout/vitals-by-visit.yaml);
  specfirst.machine.grid and
  specfirst.gen.reference; standard/BACKLOG.yaml, `i42.empty-column-cell`
  (issue #42).
- Options: A, as stated: the count alone, and the missing text "" for a
  statistic. B, a mark for what cannot be computed (a dash, or NE for not
  estimable) in place of each missing statistic and percentage, the
  template kept ("0 (-)", "- (-)"). C, as open-default@4. D, the
  percentage written as 0 ("0 (0.0)", the form the house's default gives
  a count of zero in a column with subjects), with the statistics as in
  A.
- Recommended: A (Recommended, pending SME review). No source of the
  catalog states it. A percentage over no subject cannot be computed:
  the count alone is the form `one_decimal_zero_blank` gives a count of
  zero, and the statistics take the house's missing text "".
- Current state: open-default@4 (frozen) shows "0 " under its default
  `one_decimal_always` ("0" under `one_decimal_zero_blank`) and " ()" or
  ", " for a statistic, and the generator's reference follows it
  (catalog-4d2); the change comes with open-default@5 (part catalog-5a).
- Numbers: the gate kits with such a column are counted by part
  catalog-5a. No kit of real data is reached: their layouts are their own
  (gold/layout) and carry no key.

#### SME-133 i34.conflict-tier: which decisions two documents of a generated kit may disagree on

Written on track/catalog4 on 2026-12-21 (ADR-051, decision 2); the tier
lands after part catalog-5d, on version 5.
Number and wording by the base session's answer of 2026-12-21.

- Question: ADR-030, decision 4, scores a conflict: two documents of a
  kit that state different values of one decision. Gold has the status
  `conflict` with both citations; an ask about it is a right ask, and a
  value without the ask is a value error. The generator plants none yet.
  For the tier that plants one: which decisions may take a conflict, and
  how do the two documents differ?
- Where: ADR-030, decision 4; ADR-051, decision 2 (i34.conflict-tier);
  specfirst.gen (the tier, drawn from a stream of its own) and
  specfirst.score.reading; skills/core-reader, sections 3 to 5 (two
  documents that disagree); standard/BACKLOG.yaml, `i34.conflict-tier`
  (issue #34).
- Options: A, a decision of the slice that the protocol and the
  statistical analysis plan both state, each with another alternative of
  the catalog, neither naming the other. B, A, and as a control a pair in
  which the later document names the earlier one and replaces it: no
  conflict, the reader takes the later value. C, any decision of the
  slice, in any two documents drawn at random.
- Recommended: A (Recommended, pending SME review), with B's control left
  for a later step of the tier.
- Current state: no tier; a gold conflict is not scored in generated kits
  (BACKLOG i34.conflict-tier, waits).
- Numbers: none until the tier lands.

#### SME-134 open-default@5: an unscheduled visit not written in capitals

Written on track/catalog4 on 2026-12-21, for part catalog-5a (ADR-051,
decision 3d); not on `main` until that part is merged.
Number and wording by the base session's answer of 2026-12-21.

- Question: The house's ADVS matches UNSCHED in the name of a visit
  twice: in the flag `_SCHED` of the layer for an SDTM without VISITDY,
  and in the parent spec behind `_VISITDY IS NOT NULL` (a visit with a
  planned study day). yamaa's LIKE keeps the case, so a visit written
  "Unscheduled" counts as scheduled today wherever the name decides.
  Should both matches also read Unsched and unsched (three spellings, as
  the zero-dose control reads PLACEBO, Placebo and placebo, SME-130), so
  that such a visit is unscheduled?
- Where: ADR-051, decision 3d; open-default@5,
  adam/advs-without-visitdy.yaml (`_SCHED`) and adam/advs.yaml (the match
  behind `_VISITDY IS NOT NULL`); bds.unscheduled.use, its fixed rule
  `unscheduled_visit`, whose text says UNSCHED in catalog@4 and @5;
  standard/BACKLOG.yaml, `i60.visit-unsched-case` (issue #60).
- Options: A, three spellings (UNSCHED, Unsched, unsched). B, as
  open-default@4: capitals only. C, the visit number in place of the
  name (a decimal VISITNUM for an unplanned visit).
- Recommended: A (Recommended, pending SME review). yamaa has no UPPER or
  LOWER in an expression, hence three spellings; a name in another mixed
  case ("UnScheduled") is still read as scheduled. In an SDTM with
  VISITDY the name decides only for a visit that has a planned study day;
  without VISITDY it always decides.
- Current state: open-default@3 and @4 (frozen) read capitals only; the
  change comes with open-default@5 (part catalog-5a). The catalog's text
  says UNSCHED and stays so in catalog@5. Naming the spellings there would
  be a change of meaning in a later version: two `changed` lines, and the
  kits with this decision not comparable across that step.
- Numbers: none of today's outputs moves. Part catalog-5a counted the 51
  studies of the gate seeds, 102 SDTM datasets: none lacks VISITDY, 68 hold
  an unscheduled visit, all named UNSCHEDULED and without a planned study
  day (docs/state/std.md, part catalog-5a).

#### SME-135 `bds.baseline.rule` and `bds.window.table`: a baseline record dated after the treatment start

Written on track/catalog4 on 2026-12-22, from the review of part catalog-5a
(docs/reports/catalog-5a.review.md, F6); older than that part. Not on `main`
until the part is merged. Number by the base session's answer of 2026-12-22.

- Question: Under `scheduled_baseline_visit` the baseline value is taken at
  a stated visit. When `trt.date.imputation` `first_day_of_month` moves a
  partial treatment start date back, that visit may be dated after the
  treatment start. Does the baseline record then also compete for a
  post-baseline analysis visit, by its study day?
- Where: `bds.baseline.rule` (`scheduled_baseline_visit`),
  `bds.window.table` and `trt.date.imputation` in catalog@4 and @5; the
  house's adam/advs.yaml (AVISIT and `_ANLCAND`);
  specfirst.gen.reference_vitals; standard/BACKLOG.yaml,
  `i17.baseline-in-window` (issue #17).
- Options: A, no: a record is baseline or post-baseline, never both. B, yes,
  by the words of the two entries: a record dated after the treatment start
  is post-baseline, whatever else it is.
- Recommended: A (Recommended, pending SME review). The record is there as
  the value before treatment; the late date comes from the imputed start,
  not from the visit.
- Current state: the two sides of the generator disagree. ADVS follows A
  (the record has the analysis visit Baseline only), the hand calculation
  that checks a kit follows B. A kit where it matters fails that check and
  is not written, so no kit written is wrong.
- Numbers: over catalog@4, three seeds with these decisions: two gave a
  study, and under `midpoint_windows` the tables of vital signs of both
  differ (19 cells in the twin of one; 10 in the visible data and 10 in the
  twin of the other); the third stopped at the limit of Fisher's exact test.
  Under `protocol_windows` and `nominal_visit` no cell differed.

## Track methods

### Survival methods (issue #32, ADR-045; at `e5eaa43`)

Checked at `e5eaa43` of track/methods (review pass 3 signed it;
the clean-clone gate issue-32 passed 11/11 on it). On `main` since
`8ee14f0`, a squash of track/methods at `b1f9dc8` (review pass 7); no
entry, test, engine or ADR a point below cites changed after `e5eaa43`
(the track's commits since then are merges of `main`, documents, and
one unit test's names and root, `e9a63b1`); the numbers stand unchanged
in docs/reports/issue-32.md on `main`.

SME-79 to SME-84 are choices of issue #32 per recommendation, pending SME
review: three methods of the registry, `estimate.km_product_limit`,
`test.logrank` and `model.cox_ph`, written from their public definitions.
The R side cites the documentation of the R package survival. The SAS
side is secondary, cited through the PHUSE CAMIS project's comparison of
R and SAS for survival analysis
(https://psiaims.github.io/CAMIS/Comp/r-sas_survival.html, read
2026-12-09); the SAS/STAT pages were not read. The pilot numbers are those
of the gate's own event (SME-84), each with the command that printed it:
docs/reports/issue-32.md on `main` (`4c86b7c`), "Numbers for the SME
points", lines 169 to 346.

#### SME-79 `model.cox_ph`, option `ties`: tied event times

- Question: Which partial likelihood does the Cox model use where events
  share a time?
- Where: ADR-045, decisions 2 and 3; standard/methods/model.cox_ph.yaml,
  statement 3 and option `ties` (default `breslow`).
- Options: A, `breslow` (Breslow 1974; SAS PROC PHREG's default,
  TIES=BRESLOW, secondary). B, `efron` (Efron 1977; the default of R
  survival::coxph). C, `discrete`, the conditional logistic likelihood
  (SAS TIES=DISCRETE, which is R's ties "exact", per issue-32's review
  and the coxph documentation). Not offered: SAS TIES=EXACT, Kalbfleisch
  and Prentice's exact marginal likelihood, which R survival does not
  compute (ADR-045, decision 2 and "Not decided here").
- Recommended: A, per recommendation, pending SME review (methods): the
  default of SAS PROC PHREG (ADR-045, decision 3), so a reproduction of a
  CSR hazard ratio programmed with that procedure and its default starts
  from the likelihood it used; efron is one option away.
- Current state: follows A (`main`, `8ee14f0`).
- Numbers: with tied event times each option gives a different hazard
  ratio; without ties they agree. Pilot, hazard ratio against placebo:
  Low Dose 4.1191 (A), 4.1477 (B), 4.1757 (C); High Dose 4.9834,
  5.0260, 5.0736 (about 0.7 to 1.8 per cent apart).

#### SME-80 `estimate.km_product_limit`: the transform and level of the limits

- Question: On which scale are the pointwise limits of the Kaplan-Meier
  curve, and so the limits of the median, computed, and at which level?
- Where: ADR-045, decisions 1 and 3;
  standard/methods/estimate.km_product_limit.yaml, statement 6, options
  `ci_transform` (default `log_log`) and `confidence_level` (default 95;
  90, 95 or 99).
- Options: A, `log_log` (SAS PROC LIFETEST's default, CONFTYPE=LOGLOG,
  secondary). B, `log` (R survival::survfit's default, conf.type "log").
  C, `linear` (R "plain"; the SAS name was not checked). The limits of the
  median follow Brookmeyer and Crowley (1982) on the pointwise limits.
- Recommended: A at 95, per recommendation, pending SME review
  (methods): SAS's default, and its pointwise limits stay inside [0, 1]
  without clipping.
- Current state: follows A at 95 (`main`, `8ee14f0`).
- Numbers: the limits of the median change, not the median. Pilot,
  median (limits) in days: Low Dose 33 (27, 48) under A, 33 (28, 51)
  under B, 33 (27, 48) under C; High Dose 36 (23, 46), 36 (25, 47),
  36 (24, 46); Placebo missing (its curve stays above 1/2).

#### SME-81 `estimate.km_product_limit`: a curve that stays at 1/2

- Question: What is the median where the Kaplan-Meier curve stays at
  exactly 1/2 to the last time?
- Where: ADR-045, decision 3 and "Not decided here";
  estimate.km_product_limit.yaml, statement 7 (R's rule in the project's
  own words: the documentation of quantile.survfit and, where it is
  silent, this case among them, the results of survival 3.8-12). Not an
  option value.
- Options: A, R's rule: the time where the line at 1/2 meets the curve,
  the midpoint of a flat part at 1/2 (quantile.survfit's documentation);
  where the curve stays at exactly 1/2 to the last time, the midpoint of
  that last part, which the documentation does not cover: survival
  3.8-12's result (statement 7), as CAMIS, Reason 1, describes R
  (secondary). B, SAS's rule: the first time the curve is below 1/2, so
  where it stays at 1/2 to the last time the median itself is reported
  not estimable, NE (CAMIS, Reason 1, secondary).
- Recommended: A, per recommendation, pending SME review (methods):
  documented, with its tolerance, where the curve meets or lies at 1/2;
  at a last part at 1/2, survival 3.8-12's result, which the
  recomputation scripts check against survival itself. An SME should
  know that in this case A is one version's observed behaviour, not R's
  documented rule.
- Current state: follows A (`main`, `8ee14f0`); B is not an option.
- Numbers: only a curve that ends at exactly 1/2 differs. The vector
  "the curve ends at 1/2" (times 1 to 4, events at 1 and 2) gives 3
  under A and NE under B. No arm of the pilot's event is in that case.

#### SME-82 `model.cox_ph`: limits, test, and results not given

- Question: Which limits and test does the Cox model report, and when are
  its results missing?
- Where: ADR-045, decisions 1 and 3; model.cox_ph.yaml, statements 5 to 8.
- Options: A, Wald limits and the Wald test from the model-based
  (observed information) variance (Cox 1972; ADR-045, decision 1). Not
  offered: a robust (sandwich) variance and Firth's penalized likelihood
  (ADR-045, "Not decided here"); likelihood-ratio and score tests (not
  offered, and not in ADR-045). That PHREG's default output is the same
  was not checked.
- Recommended: A, per recommendation, pending SME review (methods), with
  every result missing when the likelihood has no finite maximum (a group
  with records and no event), when the reference or a second group has no
  records, when there is no event, when a coefficient is not estimable, or
  when coxph warns: a number from a fit that did not converge is not
  given.
- Current state: follows A (`main`, `8ee14f0`).
- Numbers: none on the pilot (nothing is missing there). On the vector
  "a group without an event" coxph warns that it did not converge and
  returns a coefficient of -21.45 with a standard error of 28760; the
  R engine gives every result missing (issue-32.md, lines 305 to 345).

#### SME-83 `test.logrank`: the variance and the strata

- Question: Which variance does the log-rank test use at tied times, and
  how are strata combined?
- Where: ADR-045, decision 1; standard/methods/test.logrank.yaml,
  statements 1 to 5, option `strata`.
- Options: A, the hypergeometric variance at tied times (Mantel 1966; Peto
  and Peto 1972), as R survdiff with rho = 0 computes it; the statistic
  with the Moore-Penrose inverse and its rank as degrees of freedom, as
  `test.cmh`; stratified: U and V summed over the strata. Not offered:
  weighted tests (Peto-Peto, Fleming-Harrington; ADR-045, "Not decided
  here"). That SAS LIFETEST uses the same variance was not checked.
- Recommended: A, per recommendation, pending SME review (methods):
  survdiff's default, the textbook log-rank test.
- Current state: follows A (`main`, `8ee14f0`).
- Numbers: equal to survdiff's on the pilot (3.2e-14 relative
  unstratified, 3.5e-15 by SEX). Pilot p-values: 8.18e-14 unstratified,
  1.36e-13 stratified by SEX.

#### SME-84 The gate's own survival event

- Question: Is the event the gate uses on the pilot a fair test of the
  three methods?
- Where: ADR-045, decision 8; tests/survival/test_survival_pilot.py.
- Options: A, the pilot's ADTTE, PARAMCD TTDE (time to the first
  dermatologic event), the analysis set SAFFL = "Y", groups by TRTA, the
  log-rank test unstratified and stratified by SEX, the Cox model against
  Placebo under each `ties`. Others: TRTP instead of TRTA, another
  analysis set, other strata.
- Recommended: A, per recommendation, pending SME review (methods). It is
  a test design and claims no study number: no CSR table of the pilot is
  a time-to-event table, and Figure 14-1 is not built here.
- Current state: follows A (`main`, `8ee14f0`).
- Numbers: the event has 152 events and 102 censored records in the
  three arms. The other options would change nothing the gate checks
  (the engines agree, the ties apart, the scripts reproduce, the plants
  are seen); they were not run.

## Track rounds

### The layers of ADaM scoring (read-1e, ADR-046; at `1d85b91`)

Checked at `1d85b91` of track/rounds (public). Not yet on `main`: the
part waits for score-parts (ADR-033) to be on `main` before its decisions
5 and 6 are written. The rule is coded at `8f5bf40`; ADR-046 names SME-85
from `06a2ff6`.

#### SME-85 Which ADaM columns are "used" and which "conformance only"

- Question: PLAN.md section 9.3 scores ADaM in three layers: columns that
  reach a printed number, columns used but not printed, and columns there
  for conformance only, checked for compliance and credited to no one.
  Which unprinted columns count as used? Two cases: a column a decision
  reaches but no printed number reads (the issue's example: the baseline
  weight, set by the choice of baseline record, printed by no table of
  the slice), and a column copied from SDTM that no analysis reads.
- Where: ADR-046, decision 1, and its section "For the owner";
  src/specfirst/score/layers.py, `mark`; tests/unit/test_layers.py.
- Options: A (taken): printed: an analysis behind a printed gold cell
  reads it, in any role, or a column such an analysis reads derives from
  it; used: an analysis of the reporting event reads it, or a decision
  reaches it (sets it, one of its working columns, or a column it derives
  from), or a used column derives from it; conformance: every other
  column. The baseline weight is used; an unread SDTM copy is
  conformance. B: used only when an analysis reads it; a column a
  decision reaches and no analysis reads is conformance, so an error in
  the baseline weight is credited to no one. C: as A, but every column
  carried from SDTM other than an identifier or a constant is used
  (traceability as use); conformance keeps only constants and
  identifiers.
- Recommended: A, per recommendation, pending SME review (2026-12-09,
  -0500). A column a decision reaches carries an analysis choice, so an
  error in it is the reader's; a plain SDTM copy carries no choice, and
  the house carries it as ADaMIG v1.3 asks of an ADaM dataset (section 2,
  traceability; ADR-046, decision 1).
  Sources: PLAN.md section 9.3; CDISC ADaMIG v1.3, section 2; CDISC ARS
  v1 (an analysis names the variables it reads).
- Current state: follows A on track/rounds: `layers.mark` codes it, and
  two tests pin the two cases
  (`test_a_column_a_decision_reaches_and_no_printed_number_reads_is_used`,
  `test_every_other_column_is_conformance`). Nothing outside the module
  and its tests calls it yet: `specfirst score kit` is to print the
  shares (ADR-046, "Consequences"), and the round lines carry them
  through decisions 5 and 6, after score-parts is on `main`.
- Numbers: none yet; no output prints a layer share. Under A, B and C the
  printed layer, the ARD share, every printed cell and its attribution are
  the same (ADR-046, decision 4); only columns move between used and
  conformance, which changes the share of each per dataset. Under B a
  wrong value in a decision-reached, unprinted column moves no credited
  share; under C a wrong SDTM copy lowers the used share.

## Track fix

### Rows a missing AE column takes away (fix-2, issue #64; ADR-014, amendment of fix-2)

Checked on track/fix2 (public), from `main` at `cbe417c`; on `main` with
the merge of track/fix2. The numbers are in docs/reports/fix-2.md.

#### SME-140 Which rows a missing Expected or Permissible column takes away, and the footnote

- Question: when the SDTM lacks a variable that SDTMIG v3.4 does not
  require (in AE: AESER, AEREL and AEACN, Expected; AESDTH, Permissible),
  which rows of a table go, and what does the table say about them?
- Where: ADR-014, the amendment of fix-2, points 1 and 2;
  src/specfirst/compile/compiler.py (`_without_what_is_gone`,
  `_rows_taken_out`, `absent_footnote`).
- Options: A, take out the analyses that read what derives from the
  variable (as their variable, analysis set, data subset or grouping), the
  analyses that refer to them (a percent's numerator or denominator) and
  their rows; the table stays unless its header count or every row goes;
  one footnote per missing variable: "Not shown: <the labels of the rows
  taken out>, because the SDTM <DOMAIN> has no <VARIABLE> (<Expected or
  Permissible> in SDTMIG v3.4)."; a row is named as the table shows it (its
  label, else the section of its block, else its analysis's name), and the
  parenthesis is left out for a variable SDTMIG v3.4 does not have as
  `specfirst.gen.sdtm` lists it (taken). B, leave the table out as a
  whole, with a reason that names the variable (ADR-014's point 1 before
  fix-2). C, keep the rows and show their cells empty.
- Recommended: A, per recommendation, pending SME review (2026-12-14;
  approved as written by the base session for the owner). Sources:
  SDTMIG v3.4, the core designation of each variable as
  `specfirst.gen.sdtm` lists it (ADR-014, decision 1); catalog@3,
  knowledge/tfl.ae.summary.rows.md: which variable each row of the
  adverse event summary reads (serious AESER, related AEREL through
  ae.related.values, discontinuation and dose modification AEACN, fatal
  AESDTH).
- Current state: follows A on track/fix2. On HAND01 the summary loses
  "Serious adverse event" and "Serious related adverse event" without
  AESER, "Related adverse event" and "Serious related adverse event"
  without AEREL, the row of discontinuation without AEACN and "Fatal
  adverse event" without AESDTH; without AESEV, AEOUT or AESOC it is built
  as gold (tests/unit/test_sdtm_gaps.py). No generated kit, house file or
  catalog file changes: every generated SDTM has every carried variable,
  and the pilot's AE has all of them.

## Track real, work package real-5

The points of the nine model-based CSR tables of delivery D2 (docs/reports/real-5.md;
ADR-015, amendment of real-5; ADR-053).

#### SME-150 `custom:r5c-npi-mean`: the weeks of the mean NPI-X total score

- Question: over which weeks is the mean NPI-X total score of Table 14-3.12
  taken?
- Where: csr-real-5c.jsonl; gold/adam/adnpimn.yaml; ADR-053, decision 1.
- Options: A, the total scores flagged for Weeks 4 to 24 (the SAP's words, with
  its rule for a week that has more than one score). B, those of Weeks 6 to 12,
  as the reference ADQSNPIX has it. C, every total score of Weeks 4 to 24,
  flagged or not: SAP 10.2.1 speaks of all available ones.
- Recommended: A, pending SME review. Sources: SAP 10.2.1 and 8.2, template
  11, and the Define-XML's description of NPTOTMN.
- Current state: follows A, in ADNPIMN, a dataset of our own. ADQSNPIX is not
  changed. At N2 (2026-12-22, ADR-053) the owner took A as gold; the SME
  review stays open.
- Numbers: 214 of 214 mean records of ADQSNPIX equal B, 39 also equal A; 21
  subjects have a score by A and no mean record (evidence/npix_mean_spike.py).
  By C 37 of 222 subjects have another mean and 10 cells of the table change.
  The CSR's rows of the mean and its model follow A.

#### SME-151 `custom:r5c-npi-baseline`: the Baseline rows of the NPI-X table

- Question: do the Baseline rows of Table 14-3.12 summarize the subjects who
  have a mean of Weeks 4 to 24, or every subject of the efficacy population
  with a baseline score?
- Where: csr-real-5c.jsonl; ADR-053, decision 2.
- Options: A, the subjects with a mean. B, every subject with a baseline score.
- Recommended: A, pending SME review. Source: the Define-XML's metadata of the
  table (14-3.12 R.1) read both from the same records.
- Current state: follows A.
- Numbers: 222 subjects by A, 234 by B; 7 cells differ from the CSR by A, none
  by B.
- With SME-20, the same question for the ANCOVA tables of ADAS-Cog, and SME-159,
  for 14-3.07.

#### SME-152 `custom:r5d-shift-record`: which category on treatment Table 14-6.05 counts

- Question: a subject's category on treatment, per laboratory parameter: that
  of the most extreme value of Weeks 2 to 24, or a shift as soon as one visit
  differs from the baseline? And does a category count that stands on a record
  without a value?
- Where: csr-real-5d.jsonl; ADR-053, decisions 1 and 2.
- Options: A, the record flagged as the most extreme value (ANL01FL = Y), so a
  value is needed. B, the worst category, also of a record without a value. C,
  any visit that differs from the baseline.
- Recommended: A, pending SME review. Sources for A: SAP 11.5 and the metadata
  of the table (14-6.05 R.1). For C: the note of SAP template 19.
- Current state: follows A. At N2 (2026-12-22, ADR-053) the owner took it as
  gold; the SME review stays open.
- Numbers: 4427 pairs of subject and chemistry parameter with a category on
  treatment by A, 4428 by B; with a baseline category too, which the table
  counts, 4385 and 4386. Cells that differ from the CSR: 3 by A, 0 by B, 15 by C.

#### SME-153 `custom:r5d-hy-record`: which status on treatment Table 14-6.06 counts

- Question: a subject's status on treatment, per criterion of Hy's Law: the
  worst of Weeks 2 to 24, or a shift as soon as one visit differs from the
  baseline? And does Week 26 count as on treatment?
- Where: csr-real-5d.jsonl; gold/adam/adlbhyw.yaml.
- Options: A, the worst status of Weeks 2 to 24. B, the same with Week 26. C,
  any visit that differs from the baseline.
- Recommended: A, pending SME review. Sources for A: SAP 11.5. For B: the list
  of visits in the metadata of the table (14-6.06 R.1). For C: the note of SAP
  template 20.
- Current state: follows A.
- Numbers: ADLBHY has no record of a criterion at Week 26, so B gives the same
  table. Cells that differ from the CSR: 6 by A and B, all of the baseline
  (SME-154); 10 by C.

#### SME-154 `custom:r5d-hy-baseline`: the baseline of Table 14-6.06

- Question: is a subject's status at baseline that of Visit 1, or that of the
  last values before the first dose, unscheduled visits included?
- Where: csr-real-5d.jsonl; gold/adam/adlbhyw.yaml; ADR-053, decision 2.
- Options: A, Visit 1; a subject without a result there is in no row. B, the
  last values before the first dose.
- Recommended: A, pending SME review. Sources: SAP 11.5; SAP 8.3, by which
  additional and unscheduled laboratory values enter no analysis.
- Current state: follows A. At N2 (2026-12-22, ADR-053) the owner took it as
  gold; the SME review stays open.
- Numbers: 244 of 246 subjects have a status at Visit 1, and by B it is the
  same one; the 2 others have one by B only. 6 cells differ from the CSR by A,
  none by B. The CSR does not hold B throughout: its Table 14-6.05 leaves the
  same 2 subjects out, who have no category at Visit 1.

#### SME-155 `custom:r5c-texts`, `custom:r5d-texts`: the texts of the tables of real-5

- Question: is it right that these tables take their row and column labels
  from the CSR, their titles from the SAP's list of displays, and their notes
  from the SAP's templates, and leave out one note and one sentence of the CSR
  that no document states?
- Where: csr-real-5c.jsonl and csr-real-5d.jsonl; ADR-053, decision 5.
- Options: A, as built. B, also print those two texts, which would be texts
  without a source.
- Recommended: A, pending SME review. Sources: SAP 13.1.1 and 13.1.3,
  templates 6, 7, 8, 11, 19 and 20.
- Current state: follows A.
- Numbers: the fourth note of Table 14-3.07 says that a week's figures rest on
  assessments made inside the week's window, and our numbers follow that. The
  second sentence of the first note of 14-6.06 is on another liver value of one
  subject, which is no number of the table. The first note of 14-6.05 and the
  first sentence of that of 14-6.06 are printed: they are the text of Table
  14-6.04, the owner's exception (ADR-032, the section on that exception).

#### SME-156 `custom:r5d-hy-criteria`: the bilirubin limit of Table 14-6.06

- Question: is the second criterion a transaminase and a bilirubin above 1.5
  times their upper limits, or a bilirubin above 2 times its limit? And do the
  rows show the status on treatment, or change and no change?
- Where: csr-real-5d.jsonl; gold/adam/adlbhyw.yaml.
- Options: A, 1.5 times, rows by status. B, 2 times. C, rows by change.
- Recommended: A, pending SME review. Sources for A: SAP 8.3 and the
  Define-XML's label of the parameter HYLAW (the limit), template 19 (the
  rows). For B and C: SAP template 20.
- Current state: follows A.
- Numbers: 4 subjects have a bilirubin above 1.5 times the limit in Weeks 2 to
  24, 2 of them above 2 times; the table is the same by A and B.

#### SME-157 `custom:r5d-cmh`, `custom:r5d-hy-cmh`: the test of the shift tables

- Question: are the treatments compared by the Cochran-Mantel-Haenszel test of
  general association with the baseline as strata, or by Fisher's exact test?
- Where: csr-real-5d.jsonl; `decisions.PARAMETERS`.
- Options: A, CMH, general association. B, Fisher's exact test of the category
  on treatment.
- Recommended: A, pending SME review. Sources for A: SAP 11.5, templates 19 and
  20, and the code of the metadata of 14-6.05. For B: the texts of the metadata
  of both tables.
- Current state: follows A.
- Numbers: 13 p-values. By A 10 equal the CSR, and the other 3 do with the
  CSR's records (SME-152, SME-154). By B none does. The metadata's code reads the
  planned treatment, gold the actual one: they are the same in all 254 subjects.

#### SME-158 `custom:r5c-cibic-model`: the model of CIBIC+

- Question: does the linear model of the CIBIC+ value (Tables 14-3.02, 14-3.04
  and 14-3.06) have a covariate?
- Where: csr-real-5c.jsonl; ADR-015, amendment of real-5.
- Options: A, treatment and pooled site group, no covariate. B, a baseline
  value as covariate too.
- Recommended: A, pending SME review. Sources for A: SAP 3.3, 10.1.2 and
  template 6, and the code of the Define-XML's metadata of 14-3.02 (R.1 and
  R.2). For B: the text of the metadata of R.2 alone.
- Current state: follows A. B cannot be built: CIBIC+ rates a change, and
  ADQSCIBC has no baseline value.
- Numbers: by A every printed cell of the three tables equals the CSR but the
  confidence limits, which differ in their decimals only.

#### SME-159 `custom:r5c-completers-baseline`: the Baseline rows of the completers

- Question: do the Baseline rows of Table 14-3.07 summarize the completers with
  an observed record at Week 24, or every completer?
- Where: csr-real-5c.jsonl.
- Options: A, the subjects of the week's records. B, every completer.
- Recommended: A, pending SME review, as SME-20 has it for the other tables of
  the ADAS-Cog. No source in the documents.
- Current state: follows A.
- Numbers: 116 subjects by A, 118 by B; 4 cells differ between the two, and the
  CSR has those of A. In the other ADAS-Cog tables both give the same cells.

## Track import

The points of the importer (import-1, issue #69, ADR-052;
docs/reports/import-1.md, "Domain points"). They concern the draft design
of an imported study, which nobody has confirmed, and no output of a kit in
this repository.

#### SME-146 Whether the dose of an arm is that of one administration

- Question: a kit's design states a dose for each arm. The draft of an
  imported study takes it from EX. Is that the recorded dose of one
  administration, or a daily dose?
- Where: src/specfirst/importing/draft.py (`_arms`, `_arm`); ADR-052,
  decision 4.
- Options: A, EX.EXDOSE as recorded, with the values of EXDOSFRQ beside it
  in the note of the item (taken). B, a daily dose, from EXDOSE and
  EXDOSFRQ.
- Recommended: A (Recommended, pending SME review). SDTMIG v3.4 defines
  EXDOSE as the amount of EXTRT when numeric; a daily dose needs a factor
  for each frequency, and none for "as needed".
- Current state: follows A. The dose only orders the columns, so the choice
  matters when two arms have the same dose at different frequencies.
- Numbers: none on the pilot (one application a day in every arm).

#### SME-147 The order in which the arms of an imported study are proposed

- Question: the SDTM does not state the order of the arms in the protocol.
  In which order does the draft propose them?
- Where: src/specfirst/importing/draft.py (`_arms`);
  src/specfirst/importing/build.py (`order_warning`).
- Options: A, ascending dose, always open for a person, with a warning when
  a decision asks for the order of the protocol (taken). B, the order of the
  records of TA. C, no order: a build stops until a person gives one.
- Recommended: A (Recommended, pending SME review). TAETORD orders the
  elements within an arm, not the arms, so B would read a meaning into the
  order of a file.
- Current state: follows A; `kit confirm` (BACKLOG i69.kit-confirm) will let
  a person correct it.
- Numbers: one of the three generated studies of the gate lists 20 mg before
  10 mg; its table has every cell of the gold in another order of columns.

#### SME-148 Which of the recorded doses is the dose of an arm

- Question: subjects of one arm can have several doses in EX (a titration,
  a reduction, an error). Which one does the draft propose for the arm?
- Where: src/specfirst/importing/draft.py (`_arm`).
- Options: A, of each subject treated as planned (ACTARMCD is ARMCD, or
  blank) the highest dose, and of those the most common in the arm (taken).
  B, the highest dose of the arm. C, the first dose. Under A no dose is
  proposed for a tie, for two treatments with a dose in one arm, for units
  that differ, for a negative dose, and for an arm with several levels when
  another arm comes to the same dose (an extension on one dose); several
  levels alone leave the dose open beside its value. A dose of 0 counts as a
  level when at least half of the subjects of the arm have one; a record
  without a dose counts as one of 0 for a subject who also has a dose, and
  the dose is open. So is a dose above 0 of an arm whose name, or whose
  treatment with that dose, says placebo.
- Recommended: A (Recommended, pending SME review). A titration step does
  not set the dose, as under C, and one subject with an overdose does not,
  as under B.
- Current state: follows A.
- Numbers: the pilot gives 0, 54 and 81 mg, the doses its documents state;
  under C the high-dose arm would read 54 mg, its first titration step.

## Answered by the owner before the rule (not counted above)

These domain points were answered by the owner, each time with the
recommended option, before 2026-11-23. Under the rule they stand as "per
recommendation"; the SME may want to confirm them.

- ADR-004, "Node N1: the owner's answer" (2026-11-17): the 14 questions of
  the reading guide (docs/reports/std-1.md), all "as delivered". The owner
  called the answer provisional.
- ADR-020, "The owner's answer (2026-11-21)": the eight new house defaults
  of open-default@2 (question 2) and two changed answers of N1 (question
  3); "The owner's answer on the three departures" (#17 and #21).
- ADR-015, "The owner's answers (2026-11-20)": the 45 `rule_choice`
  differences and the row labels of the efficacy tables (answer 1); the
  records `custom:eff-model-terms`, `custom:eff-pairwise`,
  `custom:eff-mmrm-records`, `custom:eff-mmrm-df` (Kenward-Roger) and
  `custom:eff-cmh` (row mean scores) (answer 2).
- ADR-022, "The owner's answer (2026-11-22)": a mock table of the SAP
  states what it shows, the decimals of its masks included (option A of
  three). With option B (its layout only), SME-07, SME-08, SME-12, SME-15
  and SME-17 would not be conflicts.

## Not for the SME (stays with the owner)

- Spending money: a probe step on a file beside the task (review of
  read-2a, H6; model use). (The second pilot task of ADR-016 was answered on
  2026-11-19: no more runs. A remake of read-2a's kept dry run was
  answered on 2026-12-04: it runs without asking, at most USD 5 a run, the
  spend reported after; and on 2026-12-06, after std-2c2's review, F1:
  each remake sets its own cap to USD 5 (`135163d`).)
- Publishing: the draft issue for CDISC's ARS repository
  (docs/upstream/ars-issue-common-safety-displays.md); the whole grid of
  Out14-3-1-1 quoted in the report of real-3a. (The typed-in CSR values of
  evidence/csr_hylaw_spike.py: decided on 2026-12-14, replaced by a parse
  of the page from the fetch cache; docs/reports/spike-csr.md.)
- Scope and order of work: what comes next on the track real (real-5, real-4;
  real-3 is in main since `78deab1`); the proposals for catalog@2 in
  docs/reports/real-5a.md and real-5b.md (ADR-015, item 5); ADR-005, items 2 to
  4; ADR-009, items 2 and 3; the seed file of dev and test kits, and a TI
  dataset (docs/state/gen.md; gen-1a and gen-2a reports); a P4 run on the kit's
  own values (issue #31); the approval of judged citation edges, which waits
  for the edit loop of PLAN.md 7.6. (The rework of the probes is done: gen-2b,
  ADR-023.)
- Changes to PLAN.md or standard/schemas/, and readings of PLAN.md: the
  plan's numbers of real-2 (3,711 and 3,710, 24 and 25, 49 and 97; review of
  real-2, F1); the R engine not on cards and cardx (ADR-002; PLAN.md 7.1,
  13.3); the additions to the kit layout of PLAN.md section 8 (ADR-002,
  decision 5; ADR-003, decision 7); a grid field for a count under a column
  header (ADR-003, decision 4); schemas for the registry, the layout, the
  kit manifest and the role of a `reads` edge (docs/state/real.md, "Other
  open points"); the sweep of matrices as a check the gate text does not
  ask for (ADR-008, item 2); the change of the gate real-5a (ADR-015,
  amendment of real-5b, item 4); ADR-000, a proposal until the owner has
  read it. (The record-level description of `evidence` in
  decision-record.v1.schema.json names the CSR and the reference ADaM
  only (std-2c2, "What it does not do"); the owner's answer of
  2026-12-05 took `ars` in `evidence.in` and the anchor's description,
  and on 2026-12-06 the owner approved the new text of the record-level
  description, which std-2 is to make. ADR-024, accepted on 2026-12-04,
  settles the class in the decision record, ADR-019's item 1, and who
  aligns the house layout templates, ADR-007's item 2: std-2c. The
  owner's answer of 2026-12-04 to std-2's third question settles
  ADR-019's items 2 and 3: "separated" is read at the printed outputs,
  and std-2's matrix of the pilot takes the four classes; ADR-025.)
- Technical choices without a domain question: listed groups or a change of
  rule I9 of the engines (ADR-007, item 1; ADR-011); `protocol_order` has
  no slot for the order of the arms (ADR-007, item 3; BACKLOG
  `i17.dose-order`); `display.round.half_even` in the registry (ADR-007,
  item 4); our own layout format, not tfrmt (ADR-003, decision 1); no
  Parquet or YAML reader in the R library (ADR-002); no container
  definition and no Linux user (docs/state/base.md).
