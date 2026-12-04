# std-2a: review (rule R7)

- Package: std-2 (PLAN.md section 13.4), part std-2a (ADR-025), track std
- Commits reviewed: `d6fb19a` against main `6d44688`
  (`git diff 6d44688 d6fb19a`); the uncommitted docs/reports/std-2a.md and
  docs/reports/std-2a.gate.log; the working-tree change of
  docs/decisions/ADR-024.md (for consistency only)
- Reviewer: a fresh context
- Date: 2026-12-04

## What I checked and how

- Read CLAUDE.md, ADR-025, ADR-022 decision 7, the report draft, the gate
  log, the machine report of the check (byresult.json, outside the
  checkout) and ADR-024.
- Read the whole change: src/specfirst/machine/byresult.py line by line,
  kits/cdiscpilot01/gold/sockets.yaml, safety.jsonl, gates.py, kit.py,
  cli.py, smefacts.py, the three test files, standard/BACKLOG.yaml.
- Read the compile templates of `catalog@2` for the 12 covered records and
  the two `outside` records, and the parent specs of `open-default@2`
  (adam/adae.yaml, adam/adsl.yaml), and held each socket against the
  house's own rule.
- Compared every number of the report with the gate log and the JSON.
- Light reads, no build, gate or test: the gate run's own files under WSL,
  /root/scratch/std2a-gate/build/kits/cdiscpilot01: the built ADaM
  (gold/data/adam/adae, advs, adsl .parquet), the kit's SDTM
  (inputs/data/sdtm/ex, ds, vs, qs .parquet) and the kit's yamaa project
  file, read with pyarrow (the worktree's venv, `python -I`). The kit's
  documents were read only through the records' quotes. What these reads
  gave, used below:

  ```
  ADAE 1191 records: ASTDT null on 11; on all 11 TRTSDT set, AENDT null,
    TRTEMFL 'N', ASTDTF ''; TRTEMFL Y 1126, N 65
  EX: EXENDTC empty on 6 records, each the subject's last record; the
    subjects' records all have EXDOSE > 0 or EXTRT PLACEBO with EXDOSE 0;
    4 of the 6 subjects have an earlier record with an end date
    (01-704-1233, 01-705-1031, 01-705-1303, 01-705-1377), 2 have one
    record (01-705-1018, 01-705-1382); all 6 have a DISPOSITION EVENT
    (discontinued) at VISITNUM 4 to 12
  ADVS 32139 records: End of Treatment 2496 (AVISITN 99), of which VISIT
    WEEK 26 1220; ANL01FL Y on every record with an AVISIT (22279), ''
    on the others (9860); ABLFL Y 2783, all at VISIT BASELINE
  VS: VSBLFL Y 2783 records, VISIT BASELINE 2783 records, same keys
    (USUBJID, VSTESTCD, VSTPT)
  ADSL 254 subjects: SAFFL Y 254; EFFFL Y 234, equal to the statement of
    custom:pop-efficacy-scales for all 254; BMIBL equals
    round(WEIGHTBL / (HEIGHTBL/100)^2, 1) for all 253 with both, half up
    and half to even alike; HEIGHTBL and WEIGHTBL have one decimal
  ```

- Validated the 54 records of safety.jsonl against
  standard/schemas/decision-record.schema.json (jsonschema, Draft 2020-12):
  0 errors; the six new or changed records are well formed.
- ASCII and LF (R10): the 16 changed files at `d6fb19a` and the three
  working-tree documents: 0 CR bytes, 0 bytes above 127, each ends with LF.
- Planted defects (R5): each of B1 to B5 fails for the reason it names, and
  each rule it plants against is needed: without B1 nothing shows the
  check sees a wrong value; without the rule of B2 a given column would
  hide a catalog fragment; without B3's rule an untaken fragment would hold
  for any value; without B4's a socket could ignore the fragments; B5 shows
  that an empty text and a missing value are compared apart. What they do
  not reach is in F2, F3 and F5.
- The report's incident (a `find /` under WSL) is the executor's account;
  I did not verify it, and nothing in the change depends on it.

## Findings

### F1 (blocking): the socket of TRTEMFL is not a difference of form

kits/cdiscpilot01/gold/sockets.yaml:71-80;
standard/houses/open-default@2/adam/adae.yaml:165-178; ADR-025.md:57-68
(decision 3); docs/reports/std-2a.md:120-129.

The house's fixed rule flags an event without a start date: `ASTDT IS NULL`
gives 'Y' (admiral's derive_var_trtemfl, the file's header). The socket
writes 'Y' only when `ASTDT IS NOT NULL AND TRTSDT IS NOT NULL AND
_TESTART = 'Y' AND _TEEND = 'Y'`, else 'N'. So beyond Y/null against Y/N it
drops the house's branch for an unknown start date and puts Pilot 7's in
its place. On the pilot, 11 ADAE records have no ASTDT (the 11 start dates
with a year alone, SME-02), with TRTSDT set and AENDT null: Pilot 7 writes
'N', the house's rule writes 'Y'. A compile of the pilot's records over
`open-default@2` changes TRTEMFL on those 11 records, and the flags that
read it (AOCCFL, AOCCSFL, AOCCPFL, as B1 shows). The check says "every cell
unchanged" only because the socket carries Pilot 7's rule. That rule is a
pilot decision that is neither a catalog record nor a custom record, so the
count of what stays custom (29) misses it; the socket's `why` ("only the
value written outside it differs") and the worked example ("Pilot 7 writes
Y or N, the house Y or no value") are wrong; and the evidence for SME-02
(`not_completed`: TRTEMFL 6) is computed under Pilot 7's rule, not the
house's (under the house's, the 15 records that value leaves without a
date would be 'Y' unless they ended before TRTSDT). ADR-025 decision 6
deals with exactly this kind of difference for TRTEDT by a custom record;
here it is hidden.

Fix: write the socket as the house's case with only its null mapped to 'N'
(keep `ASTDT IS NULL` -> 'Y'); the check then names the 11 cells. Record
the pilot's rule as a custom record (an event whose start date cannot be
completed is not treatment-emergent: the Define-XML's "Otherwise
TRTEMFL='N'" against SAP 11.2's conservative handling; status by ADR-022
decision 7, pending SME review), and let a socket that carries a rule of
the reference name the custom record it stands for, as `give` does
(`record`, held by `problems`), so that `ae.teae.start` and `ae.teae.end`
are held for their window and the custom count grows by one. Add the gap
to ADR-025 point B, standard/BACKLOG.yaml and ADR-024 decision 7.

### F2 (should fix): a socket's reads are words; no fragment is shown to move a cell

src/specfirst/machine/byresult.py:105-109, 143-145, 346-348;
tests/byresult/test_byresult_pilot.py:141-148.

`Take.reads()` is every identifier in every string of the derivation,
literals and dead branches included. Scenario: TRTEMFL taken by
`case: [{when: "_TESTART = 'never'", then: "'N'"}, {when: "ASTDT >= TRTSDT
AND TRTSDT IS NOT NULL", then: "'Y'"}, {otherwise: "'N'"}]` (and `_TEEND`
in another dead branch): `problems` is empty, `groups` joins the three
records, and `ae.teae.start` and `ae.teae.end` are covered for every value
of theirs that builds. B4 plants only a socket that names no fragment
column. On the pilot, 7 of the 12 covered records have no other value that
changed a cell (`trt.start.source`, `trt.date.imputation`,
`date.studyday.origin`, `pop.safety.rule`, `disp.status.record`,
`demo.age.groups`, `ae.teae.start`: all `same` or `fails`), so nothing
mechanical shows their fragments reach a compared cell; it rests on
reading the sockets.

Fix: a sensitivity probe per covered record: build its group with each
column its fragment writes replaced by null (or a flag inverted) and
require a changed cell; a record with none is reported `inert`, not
covered. Plant the dead-branch socket above as a defect. Better still, let
a socket of form be a value map over the house's own column (brought under
a working name), which is form by construction, and keep free derivations
for sockets that name a custom record (F1).

### F3 (should fix): `outside` is an unchecked way out, and it feeds `reached`

src/specfirst/machine/byresult.py:374-384, 403-423, 705;
kits/cdiscpilot01/gold/sockets.yaml:90-98; src/specfirst/gates.py:680.

(a) `outside: {ae.teae.end: "the ARS data subset Dss01_TEAE"}` is accepted
(a record of the vector with an ADaM fragment): the record is counted
`outside`, never built, and the gate passes (it requires
`adam_not_covered == 0` only). (b) `outside: {trt.date.imputation: "..."}`:
`problems` still finds `trt.start.source` reached through the imputation,
because `reached` runs over every record with ADaM, `outside` ones
included; but `check` builds `checked` without it, so `_TRTSDTC` and
`_TRTSDTCM` are written and read by nothing and group 3 is `same` for any
value of `trt.start.source`. Nothing holds the `where` text either: the two
entries are plausible, but no script compares the record's values with the
data subsets' condition (`ae.related.values`) or the grouping variable
(`demo.race.pooling`).

Fix: compute `reached` over the checked records only; refuse an outside
record that a checked fragment or socket reads, or that reads a checked
fragment; hold each `where` against the kit's ARS file (the condition
values of Dss02, Dss04, Dss06 equal the record's list; AnlsGrouping_04_Race
groups on RACE); pin the expected outside IDs or the counts in the gate or
a test; plant (a) as a defect.

### F4 (should fix): a child spec that cannot be placed is dropped silently

src/specfirst/machine/byresult.py:557-566.

The dataset of a project spec is found by `Path(entry).name == name`,
`name` being the project's spec string. A project that lists `sub/adsl.yaml`,
or two specs with one file name, gives `None` or the wrong dataset: no
child is written for it, the project runs the parent alone, and every group
that writes only there is `same` whatever its value. Not hit on the pilot:
its project lists ten bare file names (read in the gate run's
gold/spec/cdiscpilot01/spec/yamaa/project.yaml).

Fix: return `fails` when a dataset of `children` was not placed, and refuse
a project spec with a folder part (the child's `parent` is a bare name).

### F5 (should fix): no planted defect runs through the check itself

tests/byresult/test_byresult_pilot.py:110-155; tests/unit/test_byresult.py;
src/specfirst/machine/byresult.py:628-631, 642-729;
src/specfirst/gates.py:662-680.

B1 to B5 call `problems`, `child_specs` and `spliced` directly; no test
runs `check` or `run`, `Report.passed`, the `adam_not_covered` count of
`classify`, or the gate's `_by_result` on a defect. A regression such as
`passed` ignoring a `changed` group, `covered` taken from the joint build
only, or `classify` counting an uncovered record as covered passes every
test and the gate (R5: a checker counts only after it fails on a planted
defect).

Fix: unit tests of `Report.passed` and `classify` with a `changed` group
and a `fails` joint; one defect run end to end through `byresult.check`
(the kit's records with `ae.teae.end` at 7 days), asserting
`passed` false and `adam_not_covered` above 0.

### F6 (should fix): the finding on `trt.end.source` names the wrong difference

docs/decisions/ADR-025.md:87-93 and 160-162;
docs/reports/std-2a.md:105-112; standard/BACKLOG.yaml:233-235;
docs/decisions/ADR-024.md:23-24 and 125-128.

The 6 exposure records without EXENDTC are each the subject's last; every
record of those subjects has a dose or is PLACEBO with EXDOSE 0, which the
catalog's filter admits. The 4 subjects whose TRTEDT changes have an
earlier record with an end date: `ds_date_when_ex_missing` takes that
latest present end date and falls back to the disposition date only when
no dosed record has one; Pilot 7 falls back whenever the last record has
none. The 2 subjects with one record agree. On the pilot the dose plays no
part, so "whatever its dose" and "`ds_date_when_ex_missing` takes the last
record with a dose" name the wrong cause, and the backlog item
`i24.last-record-any-dose` and ADR-024's proposed alternative are built on
it.

Fix: state the gap as the fallback condition (the end date of the last
record by sequence, else the disposition date, even when an earlier record
has an end date); rename or re-reason the backlog item; keep "whatever its
dose" only as a further property of Pilot 7's rule, if its spec says so.

### F7 (should fix): numbers and placeholders of the report (R8)

docs/reports/std-2a.md.

- Lines 122 and 157: the record of `ae.teae.end` is `no_end`
  (safety.jsonl:17), not `last_dose_plus_days` with 30 days; the 30-day
  example is an other value that changes no cell, so "the example equals
  the record's value" is false. It is evidence in its own right: on the
  pilot's ADaM, no end and 30 days after the last dose are not separated.
- Line 253 (B2): the log (gate log line 164) also has ADAE TRTEDT 5 and
  ADTTE TRTDUR 4; ADAE is not a BDS dataset.
- Lines 254-255 (B3, B4): the messages quoted are the tests' assertions;
  the log shows only a pass mark for these two. Print the problems in the
  tests so that the log carries them.
- Lines 166-223: no command output stands for the SME numbers, and
  src/specfirst/machine/smefacts.py does not compute three of them: the
  1,220 of 2,496 end-of-treatment records at Week 26, VSBLFL against the
  visit BASELINE, and the agreement of the treatment end dates with the
  Define-XML's rule. The three hold on the gate run's data (above), but
  R8 needs the command and its output in the report: add them to
  smefacts and paste its output. SME-04 also compares a re-implementation
  of the build's rule; comparing with ADSL.HEIGHTBL and WEIGHTBL would
  hold the build itself.
- Line 258: "Clean clones: CLEAN_BLOCK" is a placeholder.

### F8 (should fix): `custom:advs-nominal-visits` misstates the build

kits/cdiscpilot01/gold/decisions/safety.jsonl:20.

In ADVS, AVISIT is the visit's name in title case ('Baseline', 'Week 2' for
VISIT 'BASELINE', 'WEEK 2'), and AVISITN is the week (0, 2, 4, ..., 26),
equal to VISITNUM on 2,077 of the 19,783 collected records with an analysis
visit (Week 8 only). Besides SCREENING 1 and 2 (5,540 records) and
UNSCHEDULED 3.1 (10), the build leaves AVISIT empty for AMBUL ECG PLACEMENT
(VISITNUM 3.5, 2,060), AMBUL ECG REMOVAL (6, 1,890) and RETRIEVAL (201,
360). "A record keeps its collected visit as its analysis visit (AVISIT,
AVISITN)" says neither, and the quotes do not say the ambulatory ECG visits
are "event related"; as `stated` the record claims a document states what
the build does.

Fix: state the mapping (name, week) and the excluded visits; if the
Define-XML's "event related visits" does not take in the ambulatory ECG
visits, the status is `conflict` (ADR-022 decision 7); pending SME review
either way.

### F9 (should fix): `custom:pop-efficacy-scales` quotes two of its three parts

kits/cdiscpilot01/gold/decisions/safety.jsonl:11 (status `stated`).

"least 1 post-baseline measure for both ADAS-Cog and CIBIC+" and "subject
has at least one record in QS for ADAS-Cog with VISITNUM" carry the two
scales, but neither "within the safety population" nor "> 3" (the Define
quote stops before the comparison). The statement holds on the pilot (234
EFFFL Y, 0 subjects differ; all 254 are SAFFL Y, so the population part is
not separated).

Fix: extend the quotes to the words that state the population and the
visit condition, so that the decisions check holds them.

### F10 (note): the wording of `custom:demog-bmi-rounded`

kits/cdiscpilot01/gold/decisions/safety.jsonl:14.

"the baseline height in m, each as stored with one decimal" reads as a
height stored in m; HEIGHTBL is in cm with one decimal, divided by 100.
"half away from zero" is not separated from half to even on the pilot (no
tie among the 253 values) and no quote states it: say where it comes from
(Pilot 7's spec, if so). The status `conflict` fits ADR-022 decision 7.

### F11 (note): smaller points of the sockets and of `problems`

kits/cdiscpilot01/gold/sockets.yaml; src/specfirst/machine/byresult.py:148-210,
316-385, 468-529.

- DCDECOD's `why` (sockets.yaml:51-53) says the house's own DCDECOD reads
  `_EOSDECOD`; `open-default@2`'s ADSL has no DCDECOD (its EOSSTT and
  DCSREAS read it). The take itself is a name bridge, which is form.
- The ADAE and ADVS `bring` of `_RFSTDTC`, `_RFSTDT` (sockets.yaml:55-58,
  82-84) serve only the other value `dm_rfstdtc`, which still fails: no
  build uses them. `problems` does not refuse a brought name no fragment
  reads.
- `type` and `missing` are free: nothing holds `type` to the reference's
  type of the variable (a `type: int` on a fragment column with fractions
  would cast a difference away) or `missing` to the reference's text for a
  missing value (`missing: "'Y'"` would turn every null into a flag).
  `compare_tables` treats int and float as one kind, so the three `type`
  sockets matter only if yamaa refuses the child's int; say which.
- A brought name is not held against what a fragment writes, and two
  fragments that write one name are not refused (the child would hold the
  column twice). Neither happens on the pilot.

### F12 (note): `reached` crosses datasets

src/specfirst/machine/byresult.py:403-423, 676-681.

A record takes the whole reach of any record that reads one of its names
in any dataset: `ae.start.imputation` is listed as reaching ADVS.ADY,
through `date.studyday.origin`, which reads ASTDT in ADAE but ADT in ADVS.
The JSON's `variables` and `datasets_without_record` can so name a dataset
a record does not feed. Fix: propagate per dataset.

### F13 (note): answers to the brief and loose ends

- `trt.date.imputation` is not made vacuous by the give: its TRTSDT (from
  `trt.start.source`'s fragment) and TRTEDT replace Pilot 7's and are
  compared in ADSL and every dataset that carries them. But for TRTEDT the
  give hands over Pilot 7's own text, so that half holds only "a complete
  date text is that date"; the pilot has no partial exposure or
  disposition date, and `not_completed` changes nothing. `_TRTEDTC` is a
  complete-only variant made for that other value. The report could say
  that the record's partial-date rule is unseparated on the pilot.
- R4: the gate's second check (gates.py:676-679) compares problems,
  counts, decisions, groups and joint, not `others`; the reproducibility
  of the evidence is not held. Say so, or compare `others` too.
- ADR-025 point B names four gaps; BACKLOG gets records for two;
  `pop.efficacy.rule`'s gap has none (ADVS has `i17.positions-refused`).
- The new `build.sockets` of kit.py (kit.py:284-288) has no unit test of
  its refusal.
- ADR-024 (working tree) agrees with ADR-025, except as F1 (a fifth gap)
  and F6 (the wording of the `trt.end.source` alternative) would change
  it.

Not signed: blocking findings F1.

## Pass 2

- Commits reviewed: `eebc994` (the fixes of pass 1: code, records,
  sockets, tests, ADRs) and `7013d98` (the report, the gate log, the ADR
  edits, lessons 88 and 89), against `d6fb19a`: `git diff d6fb19a
  eebc994` read in full, `git diff eebc994 7013d98`
- Reviewer: a fresh context (not the one of pass 1)
- Date: 2026-12-04

### What I checked and how

- Read pass 1, CLAUDE.md, ADR-025, ADR-024 (for consistency only),
  lessons 88 and 89, the report and the gate log of the clean clone of
  `eebc994`.
- Read the change of `eebc994` line by line, and byresult.py whole: the
  probe in `judge`, `NULL`, `child_specs(nulled=...)`,
  `outside_problems`, `reached`, `spliced`, `parse_sockets`; sockets.yaml;
  safety.jsonl; tests/unit/test_byresult.py,
  tests/byresult/test_byresult_pilot.py, test_gates.py, test_kit.py,
  test_safety_records.py; gates.py; smefacts.py; BACKLOG.yaml. Held the
  socket of TRTEMFL against the house's rule
  (standard/houses/open-default@2/adam/adae.yaml:165-178) branch by
  branch, and the fragments against the templates of `catalog@2`
  (ae.teae.start, ae.teae.end, trt.end.source, demo.race.pooling,
  ae.related.values).
- Every number of docs/reports/std-2a.md against the gate log: check 6
  line by line, the counts, the 23 other values (8 changed, 6 same, 9
  fails, counted line by line), the table of other values, B1 to B8 (log
  lines 173-245), the decisions check (165-167), the summary. All agree.
  The line table of the SME list against safety.jsonl at `6d44688` and
  `7013d98` and against docs/state/sme-review.md (G3); the SME numbers 35
  to 42 against track/base (`git show 23d5907:docs/state/sme-review.md`,
  read only): they agree.
- No build, test or gate (the heavy lock is held by the clean clones).
  Light reads under WSL in the worktree's environment (`python -I`, a
  script in the session's scratch folder) of the files of pass 1's gate
  run, /root/scratch/std2a-gate/build/kits/cdiscpilot01, assembled by
  `kits.assemble` (its pinned inputs, Pilot 7's specifications and the
  reference ADaM are those of `eebc994`): the built ADAE and ADVS, the
  SDTM AE, Pilot 7's adsl_v1.yaml and adae_v1.yaml, the kit's ARS file,
  and the named ItemDefs and code lists of the assembled define-adam.xml.
  What they gave:

  ```
  ADAE without ASTDT: 11; TRTEMFL N 11; AESTDTC a year alone 11; that
    year before the year of TRTSDT 11; AENDT null 11. AE records without
    AESTDTC: 0
  the socket of TRTEMFL (with the window of on_or_after_first_dose_date
    and no_end) against ADAE.TRTEMFL: 0 of 1191 differ; the house's rule
    with its null as N: 11 differ
  adsl_v1.yaml: LAST_EX is EX by EXSEQ, the last, no filter; TRTEDT is
    LAST_EX.EXENDTC, else DS_DISP.DSSTDTC (DSCAT DISPOSITION EVENT, the
    first by DSSEQ); BMIBL is round_half_away_from_zero(BMIBL_RAW, 1).
    adae_v1.yaml: TRTEMFL Y when ASTDT and TRTSDT are set and
    ASTDT >= TRTSDT, else N
  ARS: Dss02 and Dss04 AEREL IN [POSSIBLE, PROBABLE]; Dss06 AEREL EQ
    POSSIBLE OR EQ PROBABLE; AnlsGrouping_04_Race on RACE, nine groups,
    each RACE EQ one value; AnlsGrouping_09_Visit_11 is End of Treatment
  ADVS: ANL01FL Y on the 22279 records with an AVISIT, '' on the 9860
    others; End of Treatment 2496, of which VISIT WEEK 26 1220; ATPTN is
    a column
  define-adam.xml: ItemDef ADSL.BMIBL has SignificantDigits="1" (so have
    HEIGHTBL and WEIGHTBL); the comments of ADVS.AVISIT and ADVS.ANL01FL
    give the event related visits an example, e.g. "AMBUL ECG REMOVAL";
    CodeList AVISIT: Baseline, Week 2, ..., Week 26, Weeks 4-24, End of
    Treatment; CodeList AVISITN: 0, 2, ..., 26, 98, 99
  ```

- Read the SME-37 script outside the repository and held the report's
  account of it against its code (G4).
- R10: the 17 files changed from `d6fb19a` to `7013d98`: 0 CR bytes, 0
  bytes above 127, each ends with LF.
- Not verified by a run: the 69 cells of SME-37 (it needs a build and
  the grids) and the smefacts output (its code read; where it meets the
  reads above, the numbers agree).

### The findings of pass 1

- F1 fixed. sockets.yaml:69-91: the house's case branch by branch, its
  null written N, and the branch `ASTDT IS NULL` written N, carried by
  `record: custom:teae-no-start-date`; the record at safety.jsonl:18
  (conflict, binds ADAE.TRTEMFL); byresult.py:225-231 (a derivation
  names a custom record), 412-414 (one the kit holds), 838-841 (the
  record counts its socket; 30 custom); `i04.no-start-choice`
  (BACKLOG.yaml:46); ADR-025 decisions 3 and 7 and point B; ADR-024's
  context and decision 7. The reads above confirm that the socket gives
  Pilot 7's flag on all 1,191 records and that the house's rule differs
  on exactly the 11. The SME-02 evidence is restated under Pilot 7's rule
  (report 295-302). The socket may name any custom record of the kit:
  G5.
- F2 fixed. byresult.py:629 (`NULL`), 665-675 (the probed record's
  columns written missing), 873-902 (`judge`: covered only when the probe
  changes a cell), 806-811 (`passed` needs every probe changed),
  1006-1012 (the count of probes). B6-inert plants the dead-branch socket
  (test_byresult_pilot.py:170-189; log 194-199); a unit test of `judge`
  with an inert column (test_byresult.py:432). What the probe does not
  show: G6.
- F3 fixed. `outside` names ARS elements (byresult.py:245-256);
  `outside_problems` holds each against the kit's ARS files (486-528,
  called from `check` through `vector_problems`, 943-963); an outside
  record may not write a variable of the reference, be read by a checked
  fragment or a socket, or read a checked working column (466-482);
  `reached` runs over the checked records (455-457, 826-827); other
  values only of checked records (957-960). B7 plants (a) and (b)
  (test_byresult_pilot.py:192-206; log 201-210). The two entries of the
  pilot hold against the file (reads above). The expected outside IDs are
  not pinned; on my reading each of the 12 covered fragments writes a
  variable of the reference or a working column that a socket or a
  checked fragment reads, so the new rules refuse each as outside. Weak
  spots of `outside_problems`: G7.
- F4 fixed. byresult.py:727-744: a project spec with a folder part, or
  two specs of one file name, take no child, and a child not placed
  fails the build; test_byresult.py:387.
- F5 fixed. B8-end-to-end runs the kit's records with ae.teae.end at 7
  days through `byresult.check` (test_byresult_pilot.py:209-221; log
  212-244: not passed, adam_not_covered 12); unit tests of `judge` and
  `Report.passed` (test_byresult.py:432), `classify` (452), and the
  gate's `_by_result` on a failed run, an uncovered record and a second
  check whose other values differ (test_gates.py:415).
- F6 fixed. ADR-025:110-124, ADR-024:127-134, BACKLOG.yaml:236-238
  (`i24.last-record-fallback`), safety.jsonl:4 and report 137-160 state
  the fallback condition. "whatever its dose" stays in the record:
  Pilot 7's LAST_EX has no dose filter (reads above), so it is a property
  of Pilot 7's rule, as pass 1 allowed.
- F7 partly. Fixed: `ae.teae.end` is `no_end` (report 180-191); B2's row
  (447, as log 180); B3 and B4 print their problems (log 182-189); the
  SME numbers come from `python -m specfirst.machine.smefacts` with its
  output (236-289), SME-04 against ADSL.HEIGHTBL and WEIGHTBL. Not fixed:
  "Clean clones: CLEAN_BLOCK" stands at report line 458, while the table
  of fixes (line 473) lists "the clean clones". It waits for the clean
  clones of catalog-2a, issue-31, issue-29 and real-3 on `eebc994`; the
  signature below holds on that condition.
- F8 partly. The record (safety.jsonl:21) now states the build: names in
  title case, week numbers, every visit left out, ANL01FL; status
  conflict. But its quote stops before the Define-XML's example, which
  names AMBUL ECG REMOVAL an event related visit: G1.
- F9 fixed. safety.jsonl:11: the SAP's quote takes in "randomized and
  took drug", the Define-XML's the population and VISITNUM>3.
- F10 fixed. safety.jsonl:14 (the height in cm over 100); the source of
  the rounding, Pilot 7's specification, in the report (376-380) and
  ADR-024 (144-149), as adsl_v1.yaml has it. The Define-XML's
  SignificantDigits is missed: G2.
- F11 fixed. DCDECOD's reason (sockets.yaml:50-55; the house's EOSSTT and
  DCSREAS read `_EOSDECOD`, adsl.yaml:162-181); the brings of ADAE and
  ADVS removed, and a brought name that nothing reads, that a fragment
  writes or that the reference has is refused (byresult.py:419-441);
  `missing` the empty text only (233-235); `type` the reference's
  (415-418, `Reference.type_of` 337-343), with the reason in
  ADR-025:63-68 (yamaa refuses the child's integers,
  `producer_contract_mismatch`); two writers of one name refused
  (394-397); each with a unit test.
- F12 fixed. byresult.py:559-584 carries reach dataset by dataset;
  test_byresult.py:368.
- F13 fixed. The second check compares the other values (gates.py:660,
  677); `i28.efficacy-scales` (BACKLOG.yaml:257-259); a test of
  `build.sockets` (test_kit.py:251); the unseparated partial-date half of
  `trt.date.imputation` (report 153-157).

### New findings

#### G1 (should fix): the Define-XML names AMBUL ECG REMOVAL an event related visit

kits/cdiscpilot01/gold/decisions/safety.jsonl:21;
docs/reports/std-2a.md:338-342; docs/decisions/ADR-025.md:200-203.

The comment of ADVS.AVISIT in define-adam.xml goes on after the record's
quote: it gives the event related visits an example, e.g. "AMBUL ECG
REMOVAL", not included in a per visit analysis; the comment of ANL01FL
gives the same example. Its code lists AVISIT and AVISITN state the
build's names in title case and its week numbers (Baseline 0, Week 2 2,
..., Week 26 26, End of Treatment 99). So "which the Define-XML does not
name" (report; ADR-025 point A) is false for the removal visit (1,890 of
the 4,310 records); only AMBUL ECG PLACEMENT (2,060) and RETRIEVAL (360)
are not named. The status `conflict` and SME-42 on track/base (`23d5907`:
"it does not name the ambulatory ECG and retrieval visits") rest on the
quote cut short. Failure: the SME is asked about three visits left out,
one of which the document itself names, and is not shown the code lists
that state the names and numbers. Fix: extend the quote to the example;
cite the code lists; state the point as the two visits not named (whether
"e.g." takes them in is the SME's); set the status by ADR-022 decision 7
on that reading, per recommendation, pending SME review; correct the
report and ADR-025 point A, and give base the corrected premise for
SME-42.

#### G2 (should fix): the Define-XML gives BMIBL one decimal

kits/cdiscpilot01/gold/decisions/safety.jsonl:14;
docs/reports/std-2a.md:376-380; docs/decisions/ADR-024.md:144-149.

The ItemDef ADSL.BMIBL of define-adam.xml carries SignificantDigits="1",
as HEIGHTBL and WEIGHTBL do. The record cites only the formula; the
report says "no document states the rounding"; ADR-024 says that no
document of the pilot states a stored rounding and that the slot's one
source is Pilot 7's specification. Only the tie rule (half away from
zero) rests on Pilot 7's specification alone. Failure: version 3's
`decimals` slot is proposed on the pilot's build alone while the pilot's
own document gives the one decimal, and SME-38 is framed without it. Fix:
cite the attribute in the record (a quote of the ItemDef's attributes, as
for TRT01P), and say in the report and ADR-024 that the Define-XML gives
one decimal and only the tie rule rests on Pilot 7's specification;
whether SignificantDigits states a stored rounding is for the SME.

#### G3 (should fix): two rows of the SME line table name the wrong records

docs/reports/std-2a.md:401 and 410.

SME-20 is `custom:eff-baseline-rows` (efficacy.jsonl line 7) and SME-21
the Toeplitz fallback (efficacy.jsonl line 11), docs/state/sme-review.md
lines 399-431. The table puts SME-20 on `pop.randomized.rule`
(safety.jsonl line 7) and SME-21 on `demo.age.groups` (line 11): lines of
efficacy.jsonl read as lines of safety.jsonl. Failure: whoever moves the
SME list's line numbers by this table moves SME-20 and SME-21 onto the
wrong records. Fix: drop the two (efficacy.jsonl does not change);
`demo.age.groups` stays with SME-11.

#### G4 (should fix): the SME-37 count cannot be run again, and its block is not its output

docs/reports/std-2a.md:343-375; docs/decisions/ADR-025.md:206-210.

The report says the 69 cells come from a script of the session outside
the repository, and calls them evidence, not a gate claim; that is fair.
Its method is sound on reading: it rebuilds the build's rule and matches
all 2,496 records, which differ from their source in AVISIT and AVISITN
only; it replaces only the 1,220 Week 26 repeats; its lower bound "after
Week 2" changes no choice, since none is dropped. But the block given as
"Its output" is an edited summary: the script prints the key it groups
by, per grid "cells in End of Treatment rows" and one line per changed
row with its label; the row ranges and the denominators (96) are not
printed by it. The ranges disagree with one another: in Out14-3-3-1b
Systolic's are r118-r121 and r124-r127, leaving out r122-r123 (by the
order of rows of gold/layout/Out14-3-3-1b.yaml, the heading of the change
from baseline and its n), while Diastolic's r244-r253, Pulse's r370-r379
and Temperature's r496-r505 take in the matching rows. Either an n
changed there, against "no n changes", or the ranges are loose; the
reader cannot tell, and ADR-025 point A gives the number to the owner.
Fix: put the count in the repository (in smefacts or beside it, R8) and
paste its output as printed; or else quote the script's lines as printed
and drop the derived ranges and denominators.

#### G5 (should fix): a socket's custom record is not held to the variable it takes

src/specfirst/machine/byresult.py:225-231, 412-414.

A socket with a derivation must name a custom record of the kit, any
one. Failure: the socket of ADAE.TRTEMFL with a rule of its own beside
the window (it reads `_TESTART` and `_TEEND`, so `problems` is empty and
the probe changes cells) and `record: custom:demog-bmi-rounded` passes:
the rule is counted under a record whose statement says nothing of it,
which is F1's hidden rule with a wrong label. Fix: require
`adam:<dataset>.<variable>` in the binds of the socket's record
(`custom:teae-no-start-date` binds `adam:ADAE.TRTEMFL`), with a unit test
that names an unrelated record; a given column can be held the same way
to a bind in its dataset.

#### G6 (note): the probe shows reach, not that the value is read

src/specfirst/machine/byresult.py:629, 665-675, 873-902;
docs/decisions/ADR-025.md:98-108.

The probe writes every column of a record's fragment missing at once and
asks for one changed cell. A socket that reads a fragment column only for
being missing (`_TESTART IS NULL`, where on_or_after_first_dose_date
writes Y or N, never null) passes the probe, so the record is covered
though no value of it that writes Y or N could change a cell; and a
fragment with one column that reaches a cell and one that does not is
covered for both. Only a socket with a derivation, now named for a custom
record, can read so; the pilot's reads `_TESTART = 'Y' AND _TEEND = 'Y'`.
ADR-025's words ("the probe shows that the fragment reaches a compared
cell") are right. If wanted: a second probe that inverts a Y/N column, or
mark a record whose other values all change nothing (seven on the pilot,
as pass 1's F2 lists) as held by reach only.

#### G7 (note): `outside_problems` reads no comparator and no pooling

src/specfirst/machine/byresult.py:506, 513-527.

(a) The values of every condition on a variable the fragment reads are
collected whatever the comparator: an element `AEREL NOTIN [POSSIBLE,
PROBABLE]` passes for the record's list. (b) For `demo.race.pooling`
(`not_pooled`, no list) only the grouping variable is held, not that each
group selects one value; on the pilot each of the nine groups is RACE EQ
one value, so the record holds. (c) A value with a list of mappings
(`fixed_groups`'s `map`) makes `set(v)` raise TypeError, which `run` does
not catch. Fix: accept IN and EQ only (refuse or complement NOTIN and
NE); for `not_pooled`, one EQ value per group; a problem, not a
TypeError, for a list of mappings.

#### G8 (note): an `outside` that is not a mapping raises instead of a problem

src/specfirst/machine/byresult.py:246.

`(data.get("outside") or {}).items()` raises AttributeError on a list;
at `d6fb19a` the same file gave the problem "`outside` maps an entry ID
to where the reference takes it". The error escapes `run`, which catches
ByResultError and KitError only. Fix: check the type and report it (the
same holds, from before, for `datasets`).

### Verdict

No blocking finding remains. F1 is fixed: the socket of TRTEMFL carries
Pilot 7's rule under its own custom record, the probe holds every covered
record to a compared cell, and the reads above confirm the rule and the
11 events. G1 to G5 should be fixed before the merge, or each left open
with a line in docs/state/std.md; G1 also changes the premise of SME-42
on track/base. The signature holds on the condition of the gates of the
merge: the clean clones of catalog-2a, issue-31, issue-29 and real-3 on
`eebc994` pass, and their results replace CLEAN_BLOCK (F7).

Signed.

## Pass 3

Reviewer: a fresh-context agent, the same as pass 2. Reading only: no
build, test or gate was run, because the heavy lock was held by the clean
clones of `ea42e2d`. Read: `git diff 7013d98 9a2695d`, that is `ea42e2d`
(code and records) and `9a2695d` (report, ADR-024, ADR-025,
docs/state/std.md, lesson 90), and ADR-022 decision 7 again. One light
check: the six Define-XML quotes of `custom:advs-nominal-visits` and the
new quote of `custom:demog-bmi-rounded`, run through
`specfirst.machine.decisions.Quotes` on the assembled define-adam.xml,
are all found. The ten changed files are ASCII and LF.

### Pass 2 findings

| Finding | State | Where |
|---|---|---|
| G1 visits record | fixed | safety.jsonl line 21; report SME-42; ADR-025 decision 8 and point A |
| G2 BMIBL digits | fixed | safety.jsonl line 14 quotes `SignificantDigits="1"`; ADR-024 decision 7; report SME-38 |
| G3 SME line table | fixed | report: the rows of SME-20 and SME-21 are gone (they cite efficacy.jsonl) |
| G4 SME-37 script | fixed as output | report: the block is now the printed output; the script moves into smefacts in std-2c (std.md "Open") |
| G5 binds of a record | fixed | byresult.py: a socket's record must bind `adam:<dataset>.<variable>`, a given column's record a variable of its dataset; `custom` maps ID to binds (`vector_problems`); unit tests plant both |
| G6, G7 notes | open | docs/state/std.md "Open" |
| G8 non-mapping keys | fixed for `datasets` and `outside` | byresult.py, a problem and an empty mapping; unit tests plant both |

The arithmetic of the printed SME-37 block holds: the per-row changed
cells sum to 69 for each output. The changed rows are End of Treatment
rows by their place: Out14-3-3-1a has 265 = 1 + 4 x 66 rows and the
changed rows are the last four of each of the four parameters;
Out14-3-3-1b has 505 = 1 + 4 x 126 rows and the changed rows lie in the
last twelve of each parameter, with the heading of the change and its n
unchanged.

### (a) The status of the visits record

stated, class document_rule, is right under ADR-022 decision 7. The
record now quotes what the build does from the kit's own documents: the
AVISIT comment to its end, with its example of a visit that keeps no
analysis visit, ANL01FL, and the closed code lists AVISIT (Baseline,
Week 2 to Week 26, Weeks 4-24, End of Treatment) and AVISITN (0, 2 to
26, 98, 99). No kit document says other than the build, so conflict no
longer fits; nothing is a default the house chose, and nothing is
asked. That the code lists are closed, so a visit outside them (the
PLACEMENT and RETRIEVAL visits) takes no AVISIT, is a reading; the
report and ADR-025 leave that reading to the SME (SME-42), which is the
right place for it. The class matches the other stated records.

### (b) G4, G6 and G7 left open

Acceptable for the merge. G4's block is now the printed output of a
script run outside the repository, not a claim of the gate; the count
is evidence for SME-37, and the move of the script into smefacts in
std-2c is written in docs/state/std.md "Open". G6 and G7 are notes and
stand in the same list. None of the three changes a number the gate
checks.

### (c) The new code

Correct as far as I read it. The two binds checks test the record the
sockets file names against the binds of that record, not against the
socket's own variable list, and a record without binds fails both. A
`datasets` or `outside` that is not a mapping is a problem and is read
as empty, so the checks that follow still run.

### New findings

H1 (condition). The gate log docs/reports/std-2a.gate.log and the
report's gate numbers are of the run on `eebc994`: report line 64
("the clean clone of `eebc994`"), line 476 (the gate on `eebc994`) and
lines 495 to 497 (the decisions check: 114 quotes; 23 conflict,
35 stated). `ea42e2d` changes those numbers: the visits record moves
from conflict to stated (22 conflict, 36 stated), and the two records
gain quotes. Replace the log with the std-2a run on `ea42e2d` and take
the numbers from it.

H2 (should fix). ADR-024 line 71 says "12 of the pilot's 23 conflicts
are of that kind". There are 22 conflicts now, and
`custom:advs-nominal-visits` was one of that kind (one document against
the build), so the line should read 11 of 22, or be checked against
the records.

H3 (note). The SME-37 block prints "cells in End of Treatment rows 24"
next to "changed cells 69" (report lines 372 and 389). The 24 are the
cells of the visit heading rows, the only printed rows that name the
visit; the 69 lie in the statistics rows below them, End of Treatment
rows by their place. One sentence under the block would save a reader
the arithmetic above.

H4 (note). G8 covers the top-level keys only. A list under a dataset's
`give` or `take` still raises AttributeError (byresult.py lines 197 and
219, `(part.get(...) or {}).items()`), where a problem would be the
better answer. Not blocking: the pilot's sockets file is a mapping
throughout, and the error stops the check rather than passing it.

### Verdict

No blocking finding. G1, G2, G3, G5 and G8 are fixed; G4 is fixed as
printed output, and G6 and G7 stay open with lines in
docs/state/std.md, which is acceptable for the merge. The signature
holds on condition that the clean-clone gates std-2a, issue-31, real-3
and issue-29 on `ea42e2d` pass, that their results replace CLEAN_BLOCK,
CLEANLIST and REVIEWSTATE, and that the std-2a gate log and the
report's gate numbers are those of the `ea42e2d` run (H1). H2 should be
fixed in the same commit; H3 and H4 may wait.

Signed.
