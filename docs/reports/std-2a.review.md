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
