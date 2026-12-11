# phmpt-1 A reproduction kit on mRNA-1273-P201 Day 57 (phmpt.org): report

Date: 2026-12-09. Branch: `track/phmpt` (track phmpt), point B of
ADR-043, on the base session's word of 2026-12-09. Decisions:
docs/decisions/ADR-047.md, accepted: its points A to E approved by the
base session for the owner on 2026-12-09, as recommended. Nothing was
spent: no model was called, and S3 charges the bucket's owner, not the
reader.

## Verdict

Not yet given: the runs on the merge and the review are pending. On a
clean clone of `4bff4f2`, the last commit of track/phmpt that changed
src/, kits/ or standard/ before the merges, the gate phmpt-1 passed. The
commits after it change CHANGELOG.md, ADR-047.md and one unit test file,
then merge main at `4c86b7c` (`308f777`, no conflict in src/ or tests/),
at `2ef068f` (`a365922`) and at `14c3a6d` (`d80fdf8`), the last two docs
only. On the merge, `make lint`, `make ascii`, the base session's other
checks before a push and the checks of the other gates the change
touches that need no slot of the heavy lock pass: repo-1's lessons,
issue forms, sources in CI, study data in git and release, std-2c1's
backlog and real-2's A5-adapted (section "The gate"). Pending, on slot 2
of the heavy lock once the base session frees it: `make test` on the
merge, the gate phmpt-1 on a clean clone of it, real-6's reproduce and
plants, and the kit's report on the merge. In the gate's run on
`4bff4f2`, every difference between our ADSL, ADAE and ADVS and the
sponsor's has an entry whose proof holds: 0 unexplained, 0 proofs
failed, 0 record problems, 0 left out; the nine plants and `ours-stated`
pass (section "Planted defects"). The review has not run yet.

In short, what the kit shows:

- The machine's ADSL, ADAE and ADVS, compiled from 30 decision records
  over catalog@3 and open-default@3, built on the SDTM of the release
  (DM, DS, EX, SV, VS, AE), compared with the sponsor's ADaM by keys,
  have every row of the sponsor's ADSL (600), ADAE (301) and ADVS
  (38439). Ours has more: the 490 subjects who failed screening, 84
  reactogenicity events the program drops, and 11324 VS records the
  program leaves out (section "The comparison and the proofs").
- Equal on every matched row: 21 variables of ADSL, 15 of ADAE, 8 of
  ADVS (the lines `equal:` in section "The comparison and the proofs").
- Every difference has an entry in gold/exceptions.yaml whose proof holds:
  51 entries (311 by variable), 26 `catalog_gap`, 10 `template_rule`, 10
  `form`, 2 `input`, 3 `not_in_reference`. Where a proof leaves our values
  open, 45 pins hold them, and a test holds what the entries' comments say
  they are (section "Our values").
- The catalog gaps are 17 records `ph.<slug>` in standard/BACKLOG.yaml,
  each citing the lines of the sponsor's program; 12 more name the
  datasets of the release the kit does not build.
- The exceptions name no participant: no condition holds a value of an
  identifying column or a date, and no pin stands for fewer than ten
  values (ADR-047, decision 8), each held by a check with its plant. The
  report names rows by masked keys `S<n>`.
- Five domain points, per recommendation, pending SME review: SME-86 to
  SME-90 of the base session's list (sections "Domain points" and
  "Numbers for SME-86 to SME-90").

## What point B asks for, and where it stands

| ADR-043 and the base session ask | Where |
| --- | --- |
| P201 Day 57 fetched by member, by range, from the S3 objects only; each member pinned by SHA-256, its CRC-32 checked first; each zip by URL, size and ETag | `specfirst.sources` (a source of zips), `specfirst.fetch`; third_party/sources.yaml `phmpt-p201`; kit.yaml names the 44 members (ADR-047, decisions 2 and 3) |
| A changed zip fails the fetch, naming the source and the zip and who pins it again | `specfirst.fetch`; tests/unit/test_fetch_zips.py, a synthetic changed ETag (the base's note A) |
| ADR-047's proposals for the owner | approved by the base session for the owner, 2026-12-09 (A to E) |
| SOURCES.md rows before the pin | third_party/SOURCES.md, the row of `phmpt-p201` and Pilot 7's second pin as a candidate |
| PLAN.md appendix A | the row of `phmpt-p201`; tests/unit/test_sources.py reads it |
| `provenance.STUDY_SOURCES` once exam-1 is on main | not yet: exam-1 is not on main (ADR-047, Consequences) |
| Pilot 7's second pin | deferred (ADR-047, decision 4) |
| The kit's ADSL, ADAE and ADVS | kits/mrna-1273-p201-d57; `specfirst reproduce mrna-1273-p201-d57` |
| BACKLOG records for the 12 datasets the kit does not build | standard/BACKLOG.yaml, `ph.adar` to `ph.adslsf` |
| Masked keys | `build.mask: [USUBJID]`; report keys `S<n>`; H8-mask |
| The quote of a sponsor program: names only, with a plant | `reproduce.sponsor_quote_problem`; H4-quote, H5-anchor |
| The refusal of a digest of fewer than ten values, with its own plant | `reproduce.participant_problems`; H6-pin; tests/unit/test_reproduce_participants.py |
| The heavy-slot rule | every heavy run through `python -m specfirst.resources hold`, the gates by `specfirst gate` |
| Deflate64 | none: every member of the two zips is Deflate (method 8); no dependency added |
| Never install an R package | none installed; the kit reads XPT through pandas (in the lock) |
| BNT162-01 held out | nothing of it fetched, listed or read; of the bucket only the two zips' directories and the 44 members were read |

## The data

One source of zips, `phmpt-p201` in third_party/sources.yaml (ADR-047,
decision 2), with a row in PLAN.md appendix A and in
third_party/SOURCES.md: two zips of the Moderna productions FDA released
on phmpt.org, read from the S3 objects phmpt.org links, never from
phmpt.org itself.

| Zip | Bytes | ETag |
| --- | --- | --- |
| md-production-040125.zip | 698950743 | 7a19867c785081d4fe530e5e9f444cb6-41 |
| md-production-050125.zip | 835113192 | dad719eeeb532a16e5f71a466f5468d8-49 |

`specfirst fetch` checks each zip's size and ETag first, reads its
central directory by HTTP range, then each member the kit names by range,
checks its CRC-32 and stores it in the ignored cache; kit.yaml pins each
by SHA-256 (`specfirst kit lock`). The 44 members: the SDTM DM, DS, EX,
SV, VS and AE (XPT); the sponsor's ADSL, ADAE and ADVS (XPT); 35 of the
sponsor's SAS programs as text, named in kit.yaml as documents of kind
`sponsor`. The release has no licence: `ci_fetchable: false`, and nothing
of it is committed. XPT is read by `specfirst.xpt` (pandas' `read_sas`;
IBM's zero, which pandas reads as 2**-260, read as 0).

## The comparison and the proofs

`specfirst reproduce mrna-1273-p201-d57` assembles the kit from the cache,
reads the XPT files, compiles the 30 gold records with the scorer's chain
(`score.candidate.Machine`), builds the three datasets and compares each
with the reference by its keys: ADSL by USUBJID, ADAE by USUBJID and
AESEQ, ADVS by USUBJID, PARAMCD and VSSEQ (`build.keys`: the sponsor's
ADVS has no DTYPE and no ATPTN). Every difference must be explained
(ADR-042, decision 7). The check "reproduce" of the gate's run on the
clean clone:

```
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | grep -E '^(ADAE|ADSL|ADVS): rows|^  (equal|differ):|^exceptions by class|^reproduce|^left out'
reproduce mrna-1273-p201-d57: 30 decision records, 0 problems
left out (a record that does not apply): 1 elements: adam:ADAE.RELGR1
ADAE: rows 301 reference, 385 built, 301 matched (0 only in the reference, 84 only built); variables 15 equal, 3 differ, 106 not built, 8 not in the reference
  equal: AEACN AEBODSYS AEDECOD AENDT AEOUT AEREL AESDTH AESER AESEV AESOC AETERM ASTDT ASTDY SAFFL STUDYID
  differ: ASTDTF in 300 of 301 rows
  differ: TRTA in 2 of 301 rows
  differ: TRTEMFL in 2 of 301 rows
ADSL: rows 600 reference, 1090 built, 600 matched (0 only in the reference, 490 only built); variables 21 equal, 2 differ, 70 not built, 7 not in the reference
  equal: ACTARM AGE AGEU ARM BMIBL EOSDT EOSSTT ETHNIC HEIGHTBL RACE RANDDT RANDFL SAFFL SEX SITEID STUDYID SUBJID TRT01A TRT01P TRTSDTM WEIGHTBL
  differ: AGEGR1 in 600 of 600 rows
  differ: DCSREAS in 600 of 600 rows
ADVS: rows 38439 reference, 49763 built, 38439 matched (0 only in the reference, 11324 only built); variables 8 equal, 7 differ, 81 not built, 9 not in the reference
  equal: ADT ADY AVAL PARAM SAFFL STUDYID VISIT VISITNUM
  differ: ABLFL in 33639 of 38439 rows
  differ: ANL01FL in 4352 of 38439 rows
  differ: AVISIT in 33639 of 38439 rows
  differ: AVISITN in 9102 of 38439 rows
  differ: BASE in 24683 of 38439 rows
  differ: CHG in 21529 of 38439 rows
  differ: TRTA in 9038 of 38439 rows
exceptions by class: catalog_gap 110, form 10, input 2, not_in_reference 24, template_rule 165
reproduce mrna-1273-p201-d57: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
```

ADAE.RELGR1 waits for `ae.related.values`, whose gold record is
`not_applicable` (the program keeps the collected causality, AREL from
AEREL). The line of classes counts an entry once for each variable it
names (311); by entry, gold/exceptions.yaml holds 51, and 19 of them pin
ours by 45 digests (one for each variable):

```
$ python -c "import collections, yaml; d = yaml.safe_load(open('kits/mrna-1273-p201-d57/gold/exceptions.yaml'))['adam']; e = [x for v in d.values() for x in v]; print(len(e), 'entries:', dict(sorted(collections.Counter(x['class'] for x in e).items()))); print(sum('ours' in x for x in e), 'entries pin ours:', sum(len(x['ours']) if isinstance(x.get('ours'), dict) else int('ours' in x) for x in e), 'digests')"
51 entries: {'catalog_gap': 26, 'form': 10, 'input': 2, 'not_in_reference': 3, 'template_rule': 10}
19 entries pin ours: 45 digests
```

The rows only one side has:

- ADSL: ours holds the 490 subjects who failed screening (RANDFL N); the
  program keeps a subject enrolled who is not a screen failure, or is
  dosed (3819344-3819357-ad.txt L332-L333), and writes the others to
  ADSLSF (`ph.adsl-enrolled-subjects`, `ph.adslsf`).
- ADAE: ours holds 84 records more, every one of category REACTOGENICITY
  with SUPPAE REMOVEFL; the program drops them (3819222-3819230-a20.txt
  L107), class `input`.
- ADVS: ours holds the records of VS of category REACTOGENICITY and those
  not done (VSSTAT NOT DONE, PARAMCD VSALL), which the program leaves out
  (3819306-3819316-a20.txt L130-L135, `ph.vs-records-left-out`): 9562
  and 51 records; the 1615 records of subjects outside the reference's
  ADSL (ITTFL N; ADVS keeps the subjects of ADSL, L137-L141); and 96
  records of the visit Previous Screening of subjects in it, every one
  dated before the subject's informed consent, which no line of the
  program drops: class `input`, the reference was made from other input
  for them (32 more records of that visit are of subjects outside ADSL,
  among the 1615).

The differing cells of matched rows, by cause:

- Rules of the program no alternative of catalog@3 states (`catalog_gap`,
  each with its record `ph.<slug>`): TRTA by dose, missing before the
  first; the baseline by parameter across time points, and BASE, CHG,
  ABLFL, ANL01FL with it; the windows of unscheduled records; the
  datetimes, the dose a record follows, the toxicity grades, PCHG; the
  sets, dates and schedule of a vaccine trial in ADSL.
- Variables the program copies or derives outside any decision
  (`template_rule`, `not_built`): the variables of AE, SUPPAE, VS, DM and
  the common ADSL it adds to each record.
- Form (`form`): an empty text where ours is missing (`blank`), the age
  groups and the reasons of discontinuation in other words (`relabel`),
  the analysis visit of a scheduled record as "Day" and its day, and the
  number of the baseline visit (1 for 0).
- Variables of ours the reference does not have (`not_in_reference`).

## The participants (ADR-047, decision 8)

The release holds real participants, so the kit's outputs and its
exceptions must not name one:

- The report and the gate log name a row by its key with the subject
  masked as `S<n>`, the rank of its identifier among those of both sides,
  sorted (`build.mask: [USUBJID]`, `reproduce.masks`). ADR-047, decision
  8, said "the row's place in the reference"; phmpt-1 corrected it to
  what the code does.
- `reproduce.participant_problems` refuses an entry with a condition on an
  identifying column (USUBJID, SUBJID, SITEID, INVID, INVNAM, RANDNUM, or
  a mask column), a condition whose value holds a date, and a pin that
  stands for fewer than `FEWEST_PINNED` (10) values.
- An entry whose share holds fewer than ten values pins its variable's
  whole column in our build instead (`pin: column`): a change of ours in
  the share still fails the entry, and the digest stands for every row.
  One entry needs it: the TRTA of two events of ADAE that start before the
  dose on day 1 (added to ADR-047, decision 8, in phmpt-1).

## Our values

A proof of kind `rows`, `cells` or `not_reference` says where the sides
differ, not what ours holds there. Such an entry pins ours: the digest of
our values in its share (`ours`), so a change of our build there fails
the entry (H1 below fails three pins of ADAE's flags of first
occurrence). What the pinned values are, the entries' comments state;
the test `ours-stated` holds each statement on the rows it names, in the
gate's run:

```
$ grep -oE '[0-9]+ of [0-9]+: (ADAE|ADSL|ADVS)\[.*' build/gates/phmpt-1/clone/gate.log
84 of 84: ADAE[0]: a record only ours has is a record of AE of category REACTOGENICITY
385 of 385: ADAE[1]: ours TRTA is the subject's TRT01A on every record
490 of 490: ADSL[0]: a subject only ours has is not randomized (RANDFL N)
1090 of 1090: ADSL[1]: ours AGEGR1 by the cuts 18 and 55
10 of 10: ADSL[3]: ours DCSREAS of a subject who discontinued is DSDECOD of the end of study
9562 of 9562: ADVS[1]: a record only ours has without a visit is of category REACTOGENICITY
51 of 51: ADVS[2]: a record VSALL is not done (VSSTAT), ours AVAL missing
96 of 96: ADVS[3]: a record of Previous Screening is dated before the subject's informed consent
49763 of 49763: ADVS[4], [5]: ours TRTA is the subject's TRT01A on every record
29287 of 29287: ADVS[6]: ours AVISIT is the visit's name, the sponsor's Day and its day
4193 of 4193: ADVS[7]: a screening record of no time point, ours ABLFL Y, AVISIT Baseline, AVISITN 0, ANL01FL Y
109 of 109: ADVS[9], [10]: an unscheduled record, ours with no analysis visit and no ANL01FL
8288 of 8288: ADVS[14]: ours BASE and CHG missing at a time point with no baseline of its own
16395 of 16395: ADVS[15]: ours BASE is AVAL of our baseline of the records of no time point
13241 of 13241: ADVS[16]: ours CHG is AVAL - BASE
49763 of 49763: ADVS[24]: ours DTYPE is missing on every record
```

`ADVS[n]` is the entry's place in the list of ADVS in
gold/exceptions.yaml, from 0. Most statements are held on the entry's
share; four, of five entries, on every row of ours, as their comments
say: ADAE[1] (its share is two cells and the entry pins the column,
`pin: column`), ADSL[1], ADVS[4] and [5] together, and ADVS[24].

## Domain points (per recommendation, pending SME review)

Points P1 to P5 of phmpt-1, numbered SME-86 to SME-90 by the base
session for docs/state/sme-review.md (ADR-047, decision 8). Each is a
choice of the kit kits/mrna-1273-p201-d57 (tier D, PLAN.md 6.1: never a
reading input) where a rule of the sponsor's programs is no alternative
of catalog@3. The sources are those programs, which the kit names in
kit.yaml (documents of kind `sponsor`) and assembles from the cache into
build/kits/mrna-1273-p201-d57/gold/reference/programs/; each is cited by
file and line (the gold quotes names only, ADR-047, decision 6). The
missing alternative is a record `ph.<slug>` of standard/BACKLOG.yaml. The
counts, each with the command that prints it, are in the next section;
they are on the rows both sides hold (ADSL 600, ADAE 301, ADVS by
USUBJID, PARAMCD and VSSEQ, 38439), except SME-88's groups, which take
every record of ours with an analysis visit and a value, and they name
no subject. "ADVS entry n" is the n-th entry of
ADVS in gold/exceptions.yaml, from 0.

### SME-86 `bds.timepoint.handling`: one baseline by parameter, analysis by time point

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
- Current state: follows A on track/phmpt; C is the backlog record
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

### SME-87 `bds.window.table`: unscheduled records by windows of the study day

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
- Current state: follows A on track/phmpt; D is the backlog record
  `ph.bds-unscheduled-windows`.
- Numbers: of the 159 unscheduled records both sides hold, the program
  gives 109 an analysis visit and 60 ANL01FL Y; ours gives none of the
  109 an analysis visit or ANL01FL. Ours gives an analysis visit or
  ANL01FL to 45 unscheduled records, as many as its baselines of
  Screening Unscheduled 1 (SME-86).

### SME-88 `bds.window.tiebreak`: a scheduled record first, then the earliest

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
- Current state: follows A on track/phmpt; D is the backlog record
  `ph.bds-scheduled-then-earliest`, which no entry cites.
- Numbers: none on this data: of our 38280 groups of a subject,
  parameter, analysis visit and time point with a value, none holds two
  records. An SME should judge whether D deserves an alternative for when
  unscheduled records get windows (SME-87).

### SME-89 `trt.end.source`: the end of treatment from DM.RFXENDTC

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
- Current state: follows A on track/phmpt; F is the backlog record
  `ph.trt-end-rfxendtc`.
- Numbers: none on this data: for each of the 600 subjects of both sides
  our TRTEDT and the program's TR01EDT are the date of DM.RFXENDTC. The
  variables differ by name only (TR01EDT, TR01EDTM and TRTEDTM not built;
  our TRTEDT not in the reference).

### SME-90 TRTA before the first dose: missing, or TRT01A

- Question: Is the actual treatment (TRTA) of a record before the first
  dose missing, or the subject's TRT01A?
- Where: ADR-047, decision 8; gold/exceptions.yaml, ADAE entry 1 and
  ADVS entries 4 and 5; standard/BACKLOG.yaml, `ph.trta-by-dose`. No
  decision of catalog@3 holds it: the house writes TRT01A on every
  record.
- Options: A, TRT01A on every record (the house's rule). B, not in the
  catalog, as the program: the treatment of the dose a record follows,
  missing before the first.
- Recommended: none taken; the house's rule stands, the gap is recorded.
  Source: 3819489-3819494-mad.txt L143-L263 (the macro trta); its call
  for ADVS, 3819306-3819316-a20.txt L441.
- Current state: follows A on track/phmpt; B is the backlog record
  `ph.trta-by-dose`.
- Numbers: TRTA is missing in the program's ADVS on 9038 records, 4800 of
  Screening, 45 of Screening Unscheduled 1 and 4193 of Visit 1 Day 1 at
  PRE-DOSE, and in its ADAE on the 2 events that start before the dose on
  day 1; ours holds TRT01A on all of them. An SME should judge whether
  the catalog needs a decision for TRTA by dose.

## Numbers for SME-86 to SME-90

The counts of the five points, from the gate's run on the clean clone of
`4bff4f2`: the test `ours-stated` prints them (lines `SME-<n>:`, on the
rows both sides hold, ADSL 600, ADAE 301 and ADVS 38439, except SME-88's
groups, which take every record of ours with an analysis visit and a
value; function `sme_numbers` of
tests/phmpt/test_reproduce_phmpt.py), and the check "reproduce" prints
the entries that explain the cells. No line names a subject.

SME-86, `bds.timepoint.handling`. The sponsor has one baseline by
subject and parameter: the record of Visit 1 Day 1 at PRE-DOSE (4193),
or the screening record where there is none (607). Ours, by time point,
has a baseline for the records of no time point (the screening record,
4800, 45 of them of Screening Unscheduled 1) and one for PRE-DOSE (4193),
none for POST-DOSE. So ours flags 4193 screening records the sponsor
does not; at a time point with no baseline of its own ours has no BASE
and no CHG (8288, nearly all POST-DOSE); and on a record of no time
point our BASE, the value of our baseline of those records, differs from
the sponsor's on 16395 records, and CHG on 13241:

```
$ grep -E '^  SME-86:' build/gates/phmpt-1/clone/gate.log
  SME-86: the sponsor's baselines (ABLFL Y) by visit and time point: Screening, (none): 607
  SME-86: the sponsor's baselines (ABLFL Y) by visit and time point: Visit 1 Day 1, PRE-DOSE: 4193
  SME-86: our baselines (ABLFL Y) by visit and time point: Screening Unscheduled 1, (none): 45
  SME-86: our baselines (ABLFL Y) by visit and time point: Screening, (none): 4755
  SME-86: our baselines (ABLFL Y) by visit and time point: Visit 1 Day 1, PRE-DOSE: 4193
  SME-86: our ABLFL Y where the sponsor's is not: 4193
  SME-86: our BASE and CHG missing where the sponsor's BASE is not, by time point: POST-DOSE: 8281
  SME-86: our BASE and CHG missing where the sponsor's BASE is not, by time point: PRE-DOSE: 7
  SME-86: BASE of ours differs from the sponsor's on a record of no time point: 16395
  SME-86: CHG of ours differs from the sponsor's on a record of no time point: 13241
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | grep -E '^exception ADVS\..*\[ph\.bds-baseline-across-timepoints\]'
exception ADVS.ABLFL: catalog_gap, cells, 4193 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.AVISIT: catalog_gap, cells, 4193 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.AVISITN: catalog_gap, cells, 4193 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.ANL01FL: catalog_gap, cells, 4193 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.BASE: catalog_gap, cells, 8288 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.CHG: catalog_gap, cells, 8288 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.BASE: catalog_gap, cells, 16395 [ph.bds-baseline-across-timepoints]: holds
exception ADVS.CHG: catalog_gap, cells, 13241 [ph.bds-baseline-across-timepoints]: holds
$ grep -oE '[0-9]+ of [0-9]+: ADVS\[(7|14|15|16)\]:.*' build/gates/phmpt-1/clone/gate.log
4193 of 4193: ADVS[7]: a screening record of no time point, ours ABLFL Y, AVISIT Baseline, AVISITN 0, ANL01FL Y
8288 of 8288: ADVS[14]: ours BASE and CHG missing at a time point with no baseline of its own
16395 of 16395: ADVS[15]: ours BASE is AVAL of our baseline of the records of no time point
13241 of 13241: ADVS[16]: ours CHG is AVAL - BASE
```

The other cells of ABLFL that differ (29446) are `blank`: the sponsor's
empty text where ours is missing.

SME-87, `bds.window.table`. Of the 159 unscheduled records both sides
hold (a visit whose name holds "Unsch"), the sponsor gives 109 an
analysis visit by its windows and 60 ANL01FL Y; ours gives none of the
109 an analysis visit or ANL01FL (`nominal_visit`). Ours gives an
analysis visit or ANL01FL to 45 unscheduled records, as many as its
baselines of Screening Unscheduled 1 (SME-86):

```
$ grep -E '^  SME-87:' build/gates/phmpt-1/clone/gate.log
  SME-87: unscheduled records: 159
  SME-87: unscheduled records with the sponsor's AVISIT: 109
  SME-87: unscheduled records with the sponsor's ANL01FL Y: 60
  SME-87: unscheduled records with our AVISIT or ANL01FL: 45
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | grep -E '^exception ADVS\..*\[ph\.bds-unscheduled-windows\]'
exception ADVS.AVISIT: catalog_gap, cells, 109 [ph.bds-unscheduled-windows]: holds
exception ADVS.AVISITN: catalog_gap, cells, 109 [ph.bds-unscheduled-windows]: holds
exception ADVS.ANL01FL: catalog_gap, cells, 60 [ph.bds-unscheduled-windows]: holds
exception ADVS.AWRANGE: catalog_gap, not_built, 1 [ph.bds-unscheduled-windows]: holds
exception ADVS.AWTARGET: catalog_gap, not_built, 1 [ph.bds-unscheduled-windows]: holds
exception ADVS.AWTDIFF: catalog_gap, not_built, 1 [ph.bds-unscheduled-windows]: holds
$ grep -oE '[0-9]+ of [0-9]+: ADVS\[9\].*' build/gates/phmpt-1/clone/gate.log
109 of 109: ADVS[9], [10]: an unscheduled record, ours with no analysis visit and no ANL01FL
```

SME-88, `bds.window.tiebreak`. On this data the tie-break decides
nothing in our build: no group of a subject, parameter, analysis visit
and time point holds two records with a value. No cell differs because
of it, so no entry cites its gap; the gap stands in standard/BACKLOG.yaml
for the program's rule:

```
$ grep -E '^  SME-88:' build/gates/phmpt-1/clone/gate.log
  SME-88: our groups of a subject, parameter, analysis visit and time point: 38280
  SME-88: of them with two records or more: 0
$ grep -c 'ph.bds-scheduled-then-earliest' kits/mrna-1273-p201-d57/gold/exceptions.yaml standard/BACKLOG.yaml
kits/mrna-1273-p201-d57/gold/exceptions.yaml:0
standard/BACKLOG.yaml:1
```

The groups take every record of ours with an analysis visit and a
value, those only ours has included, not only the rows both sides hold.

SME-89, `trt.end.source`. On this data the house's default and the
program agree: for each of the 600 subjects of both sides our TRTEDT (the
last date of EX) and the sponsor's TR01EDT are the date of
DM.RFXENDTC. The cells that differ are of names: the sponsor's TR01EDT,
TR01EDTM and TRTEDTM are not built, ours TRTEDT is not in the
reference:

```
$ grep -E '^  SME-89:' build/gates/phmpt-1/clone/gate.log
  SME-89: subjects of both sides: 600
  SME-89: of them with our TRTEDT the date of DM.RFXENDTC: 600
  SME-89: of them with the sponsor's TR01EDT the date of DM.RFXENDTC: 600
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | grep -E '^exception ADSL\..*\[ph\.trt-end-rfxendtc\]|^exception ADSL\.TRTEDT:'
exception ADSL.TR01EDT: catalog_gap, not_built, 1 [ph.trt-end-rfxendtc]: holds
exception ADSL.TR01EDTM: catalog_gap, not_built, 1 [ph.trt-end-rfxendtc]: holds
exception ADSL.TRTEDTM: catalog_gap, not_built, 1 [ph.trt-end-rfxendtc]: holds
exception ADSL.TRTEDT: not_in_reference, not_reference, 1: holds
```

SME-90, TRTA before the first dose. Every cell of TRTA that differs is
one where the sponsor's is missing and ours is TRT01A: in ADVS the 4800
screening records and the 45 of Screening Unscheduled 1 (4845), and the
4193 of Visit 1 Day 1 at PRE-DOSE, 9038 in all; in ADAE the two events
that start before the dose on day 1:

```
$ grep -E '^  SME-90:' build/gates/phmpt-1/clone/gate.log
  SME-90: ADVS: the sponsor's TRTA missing, ours TRT01A, by visit and time point: Screening Unscheduled 1, (none): 45
  SME-90: ADVS: the sponsor's TRTA missing, ours TRT01A, by visit and time point: Screening, (none): 4800
  SME-90: ADVS: the sponsor's TRTA missing, ours TRT01A, by visit and time point: Visit 1 Day 1, PRE-DOSE: 4193
  SME-90: ADAE: the sponsor's TRTA missing, ours TRT01A: 2
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | grep -E '^  differ: TRTA |^exception (ADAE|ADVS)\.TRTA:'
  differ: TRTA in 2 of 301 rows
  differ: TRTA in 9038 of 38439 rows
exception ADAE.TRTA: catalog_gap, cells, 2 [ph.trta-by-dose]: holds
exception ADVS.TRTA: catalog_gap, cells, 4845 [ph.trta-by-dose]: holds
exception ADVS.TRTA: catalog_gap, cells, 4193 [ph.trta-by-dose]: holds
```

## The gate

`scripts/clean_clone_gate.sh phmpt-1` cloned commit `4bff4f2` afresh,
installed and fetched into a new environment, and ran `specfirst gate
phmpt-1 --clean` there, on a slot of the heavy lock it took itself; the
gate's log and junit file are copied to build/gates/phmpt-1/clone/:

```
$ head -1 build/gates/phmpt-1/clone/gate.log; tail -12 build/gates/phmpt-1/clone/gate.log
gate phmpt-1 at commit 4bff4f2fe02c273a41e086506eb43c062e61c2c0 (clean)

PASS  environment          0.4 s
PASS  pins                 0.8 s
PASS  lint                 0.1 s
PASS  unit tests        1073.8 s
PASS  kit                  0.3 s
PASS  reproduce           37.7 s
PASS  P1 determinism      37.5 s
PASS  planted defects    171.2 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.0 s
GATE phmpt-1: PASS
$ tail -5 build/gates/phmpt-1/clean-clone.log
clean clone gate phmpt-1: PASS (clone: /tmp/specfirst-clean-fWmFa1/specfirst)
The log is in build/gates/phmpt-1/ here; the clone is deleted now unless
SPECFIRST_KEEP_CLONE=1 (docs/lessons.md, lesson 73).
copied: the clone's build/gates/phmpt-1/ to build/gates/phmpt-1/clone/ here
clone deleted: /tmp/specfirst-clean-fWmFa1
$ sed -n '/^== \[4\/10\]/,/^-- PASS unit tests/p' build/gates/phmpt-1/clone/gate.log | tail -2
2502 passed, 101 deselected in 1072.77s (0:17:52)
-- PASS unit tests (1073.8 s)
```

After `4bff4f2` come two commits of the branch and three merges of main.
The two commits change no code the gate runs but one unit test file. The
first merge, `308f777`, takes main at `4c86b7c`: issue #32, the survival
methods, in src/, tests/, r/specfirstr/, standard/methods/ and
env/engines.json. One file conflicted, CHANGELOG.md, at the list of
decision records (ADR-045 and ADR-047 both kept); src/specfirst/gates.py
merged without a conflict. So, by the base session's rule for a merge
without a conflict in src/ or tests/, `make test` and `make lint` on the
merge keep the gate. The second and third, `a365922` and `d80fdf8`, take
main at `2ef068f` and `14c3a6d`, docs only (docs/state/ and
docs/reports/), without a conflict. `a2e0e82` adds this report and the
SME numbers to ADR-047. The checks below ran on the checkout at
`a2e0e82` (under WSL, `. scripts/env.sh`). First the base session's
checks before a push:

```
$ git log --oneline --first-parent 4bff4f2..a2e0e82
a2e0e82 phmpt-1: SME-86 to SME-90 in ADR-047 and the report, with the numbers section
d80fdf8 phmpt-1: merge main (14c3a6d: SME-85 to SME-92 in the SME list, base.md; docs only) into track/phmpt
a365922 phmpt-1: merge main (2ef068f: SME-79 to SME-84, base.md; docs only) into track/phmpt
308f777 phmpt-1: merge main (4c86b7c: methods #32, the SME list, base.md) into track/phmpt
f769960 phmpt-1: a unit test holds the mask to its rule (ADR-047, decision 8)
1bc6f79 phmpt-1: ADR-047 in the changelog; decision 8 says how a key is masked
$ git diff --stat 4bff4f2 f769960
 CHANGELOG.md                      |  1 +
 docs/decisions/ADR-047.md         |  6 ++++--
 tests/unit/test_reproduce_mask.py | 13 +++++++++++++
 3 files changed, 18 insertions(+), 2 deletions(-)
$ git diff --name-only 4c86b7c 14c3a6d
docs/reports/sme-review.review.md
docs/state/base.md
docs/state/sme-review.md
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1458 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q -p no:cacheprovider
........................................................................ [ 55%]
..........................................................               [100%]
130 passed in 151.87s (0:02:31)
$ pytest tests/unit/test_reproduce_mask.py -q -p no:cacheprovider
................                                                         [100%]
16 passed in 2.89s
```

Pending, on slot 2 of the heavy lock once the base session frees it:
`make test` on the merge, which the first merge needs (it changes src/,
tests/ and r/); the gate phmpt-1 on a clean clone of it; `specfirst
reproduce mrna-1273-p201-d57` on it, which must write the gate's report
line for line; and real-6's reproduce check and plants, since the change
touches `specfirst.reproduce`. Their outputs come here when they have
run.

The change also touches the code of other gates: the fetch, the
sources, kit.py, the changelog and the kit folders (repo-1),
standard/BACKLOG.yaml and `specfirst.compile.backlog` (std-2c1), and it
adds Python files that real-2's A5-adapted compares with the cached
sources.

repo-1's and std-2c1's checks that read what the change touches, called
as the gates call them, with the checkout and a line printer (each also
plants its own defects and must see them):

```
$ python -c "from pathlib import Path; from specfirst import repogate; from specfirst.compile import gate; r = Path.cwd(); [print('--', c.__module__ + '.' + c.__name__ + ':', c(r, print)) for c in (repogate.lessons_check, repogate.community_check, repogate.sources_check, repogate.tracked_check, repogate.release_check, gate.backlog_check)]" | grep -E '^-- |^lessons:|^sources:|^study data in git:|^release:|^backlog:|^standard/BACKLOG'
lessons: 154 rows, numbered 1 to 154
-- specfirst.repogate.lessons_check: True
-- specfirst.repogate.community_check: True
sources: 17 pinned, 1 with ci_fetchable: false (phmpt-p201)
-- specfirst.repogate.sources_check: True
study data in git: 1458 maintained files checked, 0 problems; kit folders: cdiscpilot01, mrna-1273-p201-d57, pharmaverse-generic
-- specfirst.repogate.tracked_check: True
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
-- specfirst.repogate.release_check: True
standard/BACKLOG.yaml: 134 records for 27 issues; 54 open, 69 done, 11 waits
backlog: 0 problems
-- specfirst.compile.gate.backlog_check: True
```

and real-2's A5-adapted:

```
$ SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 276 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 11.42s
```

The branch adds no lesson, so none is renumbered after main's last (154).
The checks of those gates that the change does not touch (the pilot's
build, the catalog's records and templates, the engines) are not run
again: their unit tests are among those of `make test`.

## Planted defects (rule R5)

The gate's check "planted defects" runs `SPECFIRST_STRICT=1 pytest
tests/phmpt -s -q` and requires each of its tests by name
(`gates.PHMPT_TESTS`): nine plants and `ours-stated`. The docstring of
tests/phmpt/test_reproduce_phmpt.py says what each plants:

| Plant | Planted, and what the check must name |
| --- | --- |
| H1-value | ae.teae.start on the first dose's date where the program compares times: the two events before the dose on day 1 become emergent, the blank of TRTEMFL fails, and the record check names the record |
| H2-cell | SAFFL of the reference's first subject changed: an unexplained difference of ADSL.SAFFL, named by a masked key |
| H3-entry | an entry for ADSL.SEX, which does not differ: it explains nothing |
| H4-quote | a quote of a sponsor's program that is a piece of code: not one to three names (decision 6) |
| H5-anchor | a citation moved to the line above: its names are not in it |
| H6-pin | the entry of ADAE.TRTA pinned by its share of two cells: refused (decision 8) |
| H7-condition | a condition with a value of USUBJID, and one with a date: refused |
| H8-mask | no subject identifier in the kit's report; the cell of H2 explained without the mask names one, which the same scan finds |
| H9-column | the entry of ADAE.TRTA pinned by its column (`pin: column`): ours changed in one of its two cells fails the entry |

H1 builds again and prints the check's report; the others change an
input of the check (the reference, the entries, the records, our build)
and assert the problem it names, so they print only their name. In the
gate's run:

```
$ sed -n '/^== \[8\/10\]/,/^-- PASS planted defects/p' build/gates/phmpt-1/clone/gate.log | grep -E '^--- H|FAIL|^    record:|passed in'
--- H1-value
    record: ae.teae.start (mod-ae-emergence): ae.teae.start: the statement 'An adverse event is treatment-emergent when it starts on or after the first dose, comparing date and time where both were collected and dates otherwise.' is not the rendering of its value, 'An adverse event is treatment-emergent when it starts on or after the treatment start date.'
    record: ae.teae.start (mod-ae-emergence): the statement is not the one the catalog renders: 'An adverse event is treatment-emergent when it starts on or after the treatment start date.'
  exception ADAE.TRTEMFL: form, blank, 2: FAILS: 2 cells differ by more than an empty text: ('S143', 1.0), ('S823', 1.0)
  exception ADAE.AOCCFL: not_in_reference, not_reference, 1: FAILS: our values in its 385 cells are not those pinned: sha256:ea2d3918bd4d24a6, pinned sha256:53944f54cb278b11
  exception ADAE.AOCCSFL: not_in_reference, not_reference, 1: FAILS: our values in its 385 cells are not those pinned: sha256:1988faa35bb9e20e, pinned sha256:603eb2785a011713
  exception ADAE.AOCCPFL: not_in_reference, not_reference, 1: FAILS: our values in its 385 cells are not those pinned: sha256:ff6f59d499a2f76a, pinned sha256:1d7cdb643f170cb4
  reproduce mrna-1273-p201-d57: FAIL (0 unexplained, 4 proofs failed, 2 record problems, 0 left out)
--- H2-cell
--- H3-entry
--- H4-quote
--- H5-anchor
--- H6-pin
--- H7-condition
--- H8-mask
--- H9-column
10 passed in 170.88s (0:02:50)
```

In H1 the two events become emergent in ours: TRTEMFL differs by more
than an empty text, named by masked keys (`S143`, `S823`), and the flags
of first occurrence of ADAE change with it and leave their pins. The
record check names the changed record twice: its statement is no longer
the rendering of its value.

## What the checks do not cover

- An entry is a claim of its writer: a `cells` entry selects cells that
  differ and pins ours, so any change of our build can be filed as one,
  under any class, with a comment that is not true. The check holds that
  every difference has an entry and that our values in it do not move;
  `ours-stated` holds the comments that state our values; the review holds
  the rest (ADR-042, decision 7).
- The kit checks the step from decisions to ADaM on one cut of one trial.
  It says nothing of reading: no reader task is made from it (ADR-041,
  ADR-043).
- The class `input` (the 84 events of ADAE, the 96 records of Previous
  Screening of subjects in ADSL) says the reference was made from other
  input than the
  release's SDTM; the kit cannot show what that input was.
- The variables the program copies are `not_built`: their values are not
  compared.
- The participant checks read the exceptions, not the data: they refuse a
  condition on an identifying column or with a date and a small pin; a
  controlled term or a visit name that one participant alone holds would
  pass them. The review reads the exceptions for that.

## For the base session

- The five domain points, sent to the base session and numbered by it
  SME-86 to SME-90 (sections "Domain points" and "Numbers for SME-86 to
  SME-90").
- `pin: column`, one sentence added to ADR-047, decision 8, in phmpt-1:
  approved by the base session for the owner on 2026-12-09 (it keeps the
  decision's aim, that no pin stands for one participant's value), with
  its own plant, H9-column.
- The wording of the masked key in ADR-047, decision 8 (the identifier's
  rank among both sides, as `reproduce.masks` does, not the row's place
  in the reference): approved by the base session for the owner on
  2026-12-09 as a fix that matches the code;
  tests/unit/test_reproduce_mask.py holds the mask to it.
- main at `4c86b7c` (issue #32, the SME list, base.md) is merged into
  track/phmpt as `308f777`, and main at `2ef068f` (docs only) as
  `a365922`; the checks on the merge are in section "The gate".
- Nothing is merged to main; the base session is told before main is
  pushed.

## Review

Pending: the fresh-context review (rule R7) reads this branch once the
runs on the merge are in; its verdict goes to docs/reports/phmpt-1.review.md.
