# phmpt-1 A reproduction kit on mRNA-1273-P201 Day 57 (phmpt.org): report

Date: 2026-12-09; the runs on the merges and on the fix commit
2026-12-11 to 2026-12-12 (UTC). Branch: `track/phmpt` (track phmpt), point B of
ADR-043, on the base session's word of 2026-12-09. Decisions:
docs/decisions/ADR-047.md, accepted: its points A to E approved by the
base session for the owner on 2026-12-09, as recommended. Nothing was
spent: no model was called, and S3 charges the bucket's owner, not the
reader.

## Verdict

The gate phmpt-1 passed on a clean clone of `d5973e9`:
track/phmpt with main merged at `cf80a27` and the text fixes of the
review's pass 1. The merge had one conflict, in src/specfirst/kit.py,
where both sides added fields to the `Kit`; all are kept. On the
checkout at `d5973e9`, `make test`, real-6's reproduce
and plants and the kit's report passed; the kit's report is the gate's
line for line, and the same byte for byte as on the merges before. The
base session's checks before a push pass, with the checks of the other
gates the change touches that need no slot of the heavy lock: repo-1's
lessons, issue forms, sources in CI, study data in git and release,
std-2c1's backlog and real-2's A5-adapted (section "The gate"). main
was merged in once more, at `c1ee7b5` (read-3a's amendment), as
`b69b373`, without a conflict; on it `make test` (2863 passed), the
kit's report (the same byte for byte) and those checks passed again.
The merge at `6a68fdf` as `e8acfe3` takes docs only. The last merge,
at `7d59929` (read-3a's second amendment) as `158d4ef`, had one
conflict, in standard/BACKLOG.yaml, where both sides appended records
at the end; both are kept whole. On it `make test` (2889 passed), the
kit's report (the same byte for byte), real-6's reproduce and those
checks passed again. At the base session's merge queue, main was
merged in at `b9ff762` (exam-1, exam-2, read-1e) as `7d66c71`, with one
conflict, in CHANGELOG.md's list of decision records, and `adec999`
puts SME-86 to SME-90 on main in docs/state/sme-review.md. exam
changed src/specfirst/kit.py, which the gate's check "kit" calls, so
the gate phmpt-1 passed again on a clean clone of `adec999` (3213 unit
tests); its kit's report and its plants are the same as before, and on
the checkout real-6's reproduce and those checks passed. main's
`2dc1291` (docs only) is merged in as `d9c2b0f`, git's own merge
(section "The merges `7d66c71` and `d9c2b0f`"). In the gate's run every
difference between our
ADSL, ADAE and ADVS and the sponsor's has an entry whose proof holds:
0 unexplained, 0 proofs failed, 0 record problems, 0 left out; the nine
plants and `ours-stated` pass (section "Planted defects"). The fresh-context review (rule R7)
signed pass 1 at `faff084` with 13 findings, none blocking; its findings
of text are fixed in `d5973e9` and its findings of code wait for phmpt-2
as records of standard/BACKLOG.yaml (section "Review, pass 1"). Pass 2
signed `71b7efa` with six findings, none blocking: five of text, fixed
in `bac37b5`, and SME-90's option B in docs/state/sme-review.md, which
the base session corrected on main (`c2de71d`, merged in as `e8acfe3`).
Pass 2b signed `bac37b5` with two findings of text, fixed in `2abd454`,
pass 2c signed `22a216b` with two findings of text, fixed in
`2936ea0`, and pass 2d signed `75a782f`, the merge `158d4ef`, with one
finding of layout, fixed in the commit after it (section "Review").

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
  open, 45 pins hold them, and a test holds what the comments of most
  pinned entries say they are, not yet those of ADSL[12], ADAE[12] and
  ADVS[0], nor that of ADVS[24] beyond DTYPE (section "Our values").
- The catalog gaps are 17 records `ph.<slug>` in standard/BACKLOG.yaml,
  each citing the lines of the sponsor's program; 12 more name the
  datasets of the release the kit does not build, and 6 the findings of
  the review that wait for phmpt-2 (section "Review, pass 1").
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
| BNT162-01 held out | nothing of it fetched, listed or read; of the bucket only the two zips' directories and the byte ranges of the 44 members were read, in blocks of 256 KiB, so up to 256 KiB around each, and only the 44 members are written to the cache; after the review the two directories were read once more, printing only P201 Day 57's members with "supp" in the name (section "Review, pass 1") |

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
- ADAE: ours holds 84 records more, of category REACTOGENICITY, that the
  program drops by REMOVEFL of SUPPAE (3819222-3819230-a20.txt L64-L72,
  L107), which the kit does not hold: class `input`.
- ADVS: ours holds the records of VS of category REACTOGENICITY and those
  not done (VSSTAT NOT DONE, PARAMCD VSALL), which the program leaves out
  (3819306-3819316-a20.txt L130-L135, `ph.vs-records-left-out`): 9562
  and 51 records; the 1615 records of subjects outside the reference's
  ADSL (ITTFL N; ADVS keeps the subjects of ADSL, L137-L141); and 96
  records of the visit Previous Screening of subjects in it, every one
  dated before the subject's informed consent, which no line of the
  programs the kit holds drops: class `input`. The program reads VS and
  SUPPVS of its own library by the macro revsupp
  (3819306-3819316-a20.txt L121-L128), whose code the kit does not hold
  (32 more records of that visit are of subjects outside ADSL, among the
  1615).

The differing cells of matched rows, by cause:

- Rules of the program no alternative of catalog@3 states (`catalog_gap`,
  each with its record `ph.<slug>`): TRTA by the dose a record refers to,
  missing where it refers to none; the baseline by parameter across time points, and BASE, CHG,
  ABLFL, ANL01FL with it; the windows of unscheduled records; the
  datetimes, the dose a record refers to, the toxicity grades, PCHG; the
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
the test `ours-stated` holds the statements below on the rows they name,
in the gate's run. It does not yet hold the comments of the pinned
entries ADSL[12], ADAE[12] and ADVS[0], nor that of ADVS[24] beyond DTYPE
(review, pass 1, F4):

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
  and no CHG in ours, where the program's BASE is set; on the records of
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
  catalog, as the program: the treatment of the dose MDOSREF names; in
  ADAE the dose AEREFID names (the dose an event is recorded against),
  missing where it names none, and in ADVS the dose a record follows,
  missing before the first.
- Recommended: none taken; the house's rule stands, the gap is recorded.
  Source: 3819489-3819494-mad.txt L143-L263 (the macro trta, which takes
  MDOSREF where a dataset has one, L196-L219); ADAE's MDOSREF from
  AEREFID, 3819222-3819230-a20.txt L171-L173, and its call, L336; ADVS's
  MDOSREF by time, 3819306-3819316-a20.txt L190-L202, and its call, L441.
  (Option B corrected after the review, pass 1, F1: it said the dose a
  record follows for ADAE too.)
- Current state: follows A on track/phmpt; B is the backlog record
  `ph.trta-by-dose`.
- Numbers: TRTA is missing in the program's ADVS on 9038 records, 4800 of
  Screening, 45 of Screening Unscheduled 1 and 4193 of Visit 1 Day 1 at
  PRE-DOSE, and in its ADAE on the 2 events that start before the dose on
  day 1, the 2 whose AEREFID names no dose; ours holds TRT01A on all of
  them. An SME should judge whether
  the catalog needs a decision for TRTA by dose.

## Numbers for SME-86 to SME-90

The counts of the five points, from the gate's run on the clean clone of
`d5973e9`: the test `ours-stated` prints them (lines `SME-<n>:`, on the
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

`scripts/clean_clone_gate.sh phmpt-1` cloned commit `d5973e9` afresh,
installed and fetched into a new environment, and ran `specfirst gate
phmpt-1 --clean` there, on a slot of the heavy lock it took itself; the
gate's log and junit file are copied to build/gates/phmpt-1/clone/:

```
$ head -1 build/gates/phmpt-1/clone/gate.log; tail -12 build/gates/phmpt-1/clone/gate.log
gate phmpt-1 at commit d5973e98667c51c87d337e845d4819b7dc112122 (clean)

PASS  environment          0.5 s
PASS  pins                 1.9 s
PASS  lint                 0.1 s
PASS  unit tests        2025.1 s
PASS  kit                  0.8 s
PASS  reproduce           52.6 s
PASS  P1 determinism      48.4 s
PASS  planted defects    226.2 s
PASS  cache untouched      0.4 s
PASS  ASCII                0.1 s
GATE phmpt-1: PASS
$ tail -5 build/gates/phmpt-1/clean-clone.log
clean clone gate phmpt-1: PASS (clone: /tmp/specfirst-clean-Kh6IwV/specfirst)
The log is in build/gates/phmpt-1/ here; the clone is deleted now unless
SPECFIRST_KEEP_CLONE=1 (docs/lessons.md, lesson 73).
copied: the clone's build/gates/phmpt-1/ to build/gates/phmpt-1/clone/ here
clone deleted: /tmp/specfirst-clean-Kh6IwV
$ sed -n '/^== \[4\/10\]/,/^-- PASS unit tests/p' build/gates/phmpt-1/clone/gate.log | tail -2
2845 passed, 106 deselected in 2023.39s (0:33:43)
-- PASS unit tests (2025.1 s)
```

The branch's history since `4bff4f2`: its own commits change
CHANGELOG.md, ADR-047.md, tests/unit/test_reproduce_mask.py, this report
and docs/state/phmpt.md; `d5973e9` makes the text fixes of the review's
pass 1 (the comments of gold/exceptions.yaml, the kit's README,
`fetch.REPIN` and its unit test, standard/BACKLOG.yaml, ADR-047,
third_party/SOURCES.md; section "Review, pass 1") and adds the review's
verdict; `71b7efa` fills this report and the state from the runs on
`d5973e9`; `bac37b5`, `2abd454`, `2936ea0` and `a6a558d` fix the
findings of the review's passes 2, 2b, 2c and 2d; `22a216b` and
`75a782f` add the merges `e8acfe3` and `158d4ef` to this report;
`adec999` puts SME-86 to SME-90 on main in docs/state/sme-review.md
(the base session's word at the merge queue's slot), and the commit
after `d9c2b0f` adds the slot's merges and the clean clone of
`adec999` to this report and the state; main is merged into it eleven
times:

```
$ git log --oneline --first-parent 4bff4f2..d9c2b0f
d9c2b0f phmpt-1: merge main (2dc1291: read-1e's state, the gates read-1e, exam-1 and exam-2 in CHANGELOG.md; docs only) into track/phmpt
adec999 phmpt-1: SME-86 to SME-90 on main with the merge of track/phmpt
7d66c71 phmpt-1: merge main (b9ff762: exam-1 and exam-2, ADR-041; read-1e, ADR-046) into track/phmpt
a6a558d phmpt-1: the review's pass 2d, signed at 75a782f; its nit fixed
75a782f phmpt-1: the merge 158d4ef in the report and the state
158d4ef phmpt-1: merge main (7d59929: read-3a's second amendment, K17 to K27 and item 4, ADR-038) into track/phmpt
2936ea0 phmpt-1: the review's pass 2c, signed at 22a216b; its two nits fixed
22a216b phmpt-1: the merge e8acfe3 (docs only) in the report and the state
e8acfe3 phmpt-1: merge main (6a68fdf: SME-90's option B corrected, the review's P2-6; docs only) into track/phmpt
2abd454 phmpt-1: the review's pass 2b, signed at bac37b5; its two text findings fixed
bac37b5 phmpt-1: the fixes of the review, pass 2; the merge b69b373 in the report
b69b373 phmpt-1: merge main (c1ee7b5: read-3a's amendment, K11 to K14 of its review, ADR-038) into track/phmpt
71b7efa phmpt-1: the report and the state on the fix commit d5973e9
d5973e9 phmpt-1: the text findings of the review, pass 1; the code findings as BACKLOG records for phmpt-2
faff084 phmpt-1: merge main (cf80a27: read-1b and read-1c, ADR-033; ops-1's K2; the base session's SME list) into track/phmpt
e24497f phmpt-1: merge main (8f37da8: catalog-4a, the draft catalog@4 and open-default@4; read-3a; the base session's SME list and BACKLOG records) into track/phmpt
ba7fa23 phmpt-1: merge main (40d4b1d: ops-1's four slots of the heavy lock, SME-86 to SME-90 in the SME list) into track/phmpt
832f93f phmpt-1: the report says which rows the SME counts take (base review pass 22)
1fa0db4 phmpt-1: the report and the state say what has run on the merge and what waits for slot 2
a2e0e82 phmpt-1: SME-86 to SME-90 in ADR-047 and the report, with the numbers section
d80fdf8 phmpt-1: merge main (14c3a6d: SME-85 to SME-92 in the SME list, base.md; docs only) into track/phmpt
a365922 phmpt-1: merge main (2ef068f: SME-79 to SME-84, base.md; docs only) into track/phmpt
308f777 phmpt-1: merge main (4c86b7c: methods #32, the SME list, base.md) into track/phmpt
f769960 phmpt-1: a unit test holds the mask to its rule (ADR-047, decision 8)
1bc6f79 phmpt-1: ADR-047 in the changelog; decision 8 says how a key is masked
```

- `308f777` takes main at `4c86b7c`: issue #32, the survival methods, in
  src/, tests/, r/specfirstr/, standard/methods/ and env/engines.json.
  One file conflicted, CHANGELOG.md, at the list of decision records
  (ADR-045 and ADR-047 both kept).
- `a365922` and `d80fdf8` take main at `2ef068f` and `14c3a6d`, docs only.
- `ba7fa23` takes main at `40d4b1d`: ops-1's second amendment of ADR-034
  (four slots of the heavy lock, in src/specfirst/resources.py, gates.py,
  gen/gate.py and their tests) and the base session's SME list; without
  a conflict.
- `e24497f` takes main at `8f37da8`: catalog-4a (the draft catalog@4 and
  open-default@4, in src/specfirst/compile/ and its tests), read-3a
  (src/specfirst/harness/) and the base session's docs and BACKLOG
  records. It is git's own merge, without a conflict: its tree is the
  one `git merge-tree` writes.
- `faff084` takes main at `cf80a27`: read-1b and read-1c (ADR-033, the
  output identity: src/specfirst/kit.py, outputid.py, edit/, score/,
  gen/separate.py, harness/pilot.py, cli.py, gates.py and their tests,
  and kits/cdiscpilot01/kit.yaml), ops-1's K2 (resources.py) and the
  base session's SME list and BACKLOG record. One file conflicted, src/specfirst/kit.py, at the
  call that makes the `Kit`: both sides added fields to it (`mask` and
  `keys` from phmpt-1, `features` from read-1b; all three have a default
  in the dataclass), and all three are kept. The merge differs from the
  tree `git merge-tree` writes only by the four lines of the conflict's
  markers.
- `b69b373` takes main at `c1ee7b5`: read-3a's amendment (ADR-038, K11
  to K14 of its review: src/specfirst/gates.py, harness/gate3a.py,
  outputs.py, record.py, runs.py, four unit tests, and docs). It is
  git's own merge, without a conflict: its tree is the one `git
  merge-tree` writes.
- `e8acfe3` takes main at `6a68fdf`: the base session's correction of
  SME-90's option B in docs/state/sme-review.md (the review's P2-6),
  docs only; git's own merge, without a conflict.
- `158d4ef` takes main at `7d59929`: read-3a's second amendment
  (ADR-038, K17 to K27 and item 4 of its review: src/specfirst/gates.py,
  harness/binding.py, canary.py, gate3a.py, outputs.py, pilot.py,
  record.py, repeats.py, runs.py, three unit tests, two records of
  standard/BACKLOG.yaml, `i40.canary-escapes` and `i40.canary-forms`,
  and docs). One file conflicted, standard/BACKLOG.yaml, at its end:
  both sides appended records after `pv.bds-percent-change`, the
  branch its block of `ph.` records, main its two `i40.` records.
  Both are kept whole, the branch's first; the merge adds to main's
  side only the branch's lines and to the branch's side only main's 8
  lines. It differs from the tree `git merge-tree` writes only by the
  three lines of the conflict's markers.
- `7d66c71` takes main at `b9ff762`, the merge queue's slot: exam-1 and
  exam-2 (ADR-041: src/specfirst/exam/, gen/splits.py,
  harness/provenance.py, kit.py, kits/seeds/, kits/seen.yaml,
  standard/provenance/, pyrage in env/requirements.lock) and read-1e
  (ADR-046: src/specfirst/score/, standard/schemas/round.schema.json),
  with their tests and docs. One file conflicted, CHANGELOG.md, at the
  list of decision records: both sides added a line after ADR-045
  (ADR-046 and ADR-047), and both are kept, in order. The merge differs
  from the tree `git merge-tree` writes only by the three lines of the
  conflict's markers and that order.
- `d9c2b0f` takes main at `2dc1291`: read-1e's state and the gates
  read-1e, exam-1 and exam-2 under "Gates passed" in CHANGELOG.md, docs
  only; git's own merge, without a conflict.

Of env/, r/, scripts/ and third_party/, main changed only
env/engines.json and r/specfirstr/ (with #32, in `308f777`), and
env/requirements.in, env/requirements.lock and env/engines.json (with
exam's pyrage, in `7d66c71`): the one merge that needs `make install` is
`7d66c71`, and it ran on it (section "The merge `7d66c71`").

```
$ git merge-tree --write-tree --name-only ba7fa23 8f37da8; git rev-parse e24497f^{tree}
c96fee3b6ed712d840c3d0dc2cc8a67ad229924b
c96fee3b6ed712d840c3d0dc2cc8a67ad229924b
$ git merge-tree --write-tree --name-only e24497f cf80a27 | head -2
a06676825f92ce31b625d3fb6bad979ccae2c4ac
src/specfirst/kit.py
$ git diff a06676825f92ce31b625d3fb6bad979ccae2c4ac faff084 --stat
 src/specfirst/kit.py | 4 ----
 1 file changed, 4 deletions(-)
$ git merge-tree --write-tree --name-only 71b7efa c1ee7b5; git rev-parse b69b373^{tree}
37ffc38c6c410cfd05e58aa41c02ce0ae98b5126
37ffc38c6c410cfd05e58aa41c02ce0ae98b5126
$ git merge-tree --write-tree --name-only 2abd454 6a68fdf; git rev-parse e8acfe3^{tree}
d6af90bbb717c579c18f9b4dfb5a1f483f578b81
d6af90bbb717c579c18f9b4dfb5a1f483f578b81
$ git merge-tree --write-tree --name-only 2936ea0 7d59929 | head -2
a93e1bf73b60ac70e20367d15585b8690b02ec02
standard/BACKLOG.yaml
$ git diff a93e1bf73b60ac70e20367d15585b8690b02ec02 158d4ef --stat
 standard/BACKLOG.yaml | 3 ---
 1 file changed, 3 deletions(-)
$ git diff --stat 158d4ef^2 158d4ef -- standard/BACKLOG.yaml; git diff --stat 158d4ef^1 158d4ef -- standard/BACKLOG.yaml
 standard/BACKLOG.yaml | 116 ++++++++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 116 insertions(+)
 standard/BACKLOG.yaml | 8 ++++++++
 1 file changed, 8 insertions(+)
$ git merge-tree --write-tree --name-only a6a558d b9ff762 | head -2
b7776f49bcabe2a6221d38aaf0f084f222ac4471
CHANGELOG.md
$ git diff --stat b7776f49bcabe2a6221d38aaf0f084f222ac4471 7d66c71
 CHANGELOG.md | 5 +----
 1 file changed, 1 insertion(+), 4 deletions(-)
$ git merge-tree --write-tree --name-only adec999 2dc1291; git rev-parse d9c2b0f^{tree}
08c5d2a64fa6539de16195155553843eacea261d
08c5d2a64fa6539de16195155553843eacea261d
$ for m in 308f777 a365922 d80fdf8 ba7fa23 e24497f faff084 b69b373 e8acfe3 158d4ef 7d66c71 d9c2b0f; do echo "$m: $(git diff --name-only $m^1...$m^2 -- env/ r/ scripts/ third_party/ Makefile | paste -sd' ' -)" | sed 's/ *$//'; done
308f777: env/engines.json r/specfirstr/R/engine.R r/specfirstr/R/methods.R r/specfirstr/R/models.R r/specfirstr/R/vectors.R r/specfirstr/README.md r/specfirstr/run.R
a365922:
d80fdf8:
ba7fa23:
e24497f:
faff084:
b69b373:
e8acfe3:
158d4ef:
7d66c71: env/engines.json env/requirements.in env/requirements.lock
d9c2b0f:
```

Since a merge conflicted in src/ and `d5973e9` changes src/, kits/ and
standard/, the base session's rule asks for the gates they touch: the
gate phmpt-1 on a clean clone (above), `make test`, and real-6's
reproduce check and plants, whose kit kit.py also reads. On the checkout
at `d5973e9` (under WSL,
`. scripts/env.sh`), one after another, each on a slot of the heavy lock
it took itself (`python -m specfirst.resources hold JOB -- CMD`, ADR-034's
second amendment; no `flock` or `taskset` by hand); the last lines of
each. `report.json` and `report.txt` of the kit's run on `ba7fa23` were
kept in a folder outside the checkout, `$KEPT` below, for the
comparison:

```
$ python -m specfirst.resources hold phmpt-make-test -- make test
2845 passed, 106 deselected in 6399.61s (1:46:39)
$ python -m specfirst.resources hold phmpt-real6-reproduce -- specfirst reproduce pharmaverse-generic
exceptions by class: catalog_gap 63, form 4, not_in_reference 14, template_rule 159
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ python -m specfirst.resources hold phmpt-real6-plants -- env SPECFIRST_STRICT=1 pytest tests/reproduce -s -q -p no:cacheprovider
14 passed in 442.32s (0:07:22)
$ python -m specfirst.resources hold phmpt-p201-reproduce -- specfirst reproduce mrna-1273-p201-d57
exceptions by class: catalog_gap 110, form 10, input 2, not_in_reference 24, template_rule 165
reproduce mrna-1273-p201-d57: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | sed '1d;$d' | diff - build/reproduce/mrna-1273-p201-d57/report.txt && echo "same, $(wc -l < build/reproduce/mrna-1273-p201-d57/report.txt) lines"
same, 333 lines
$ cmp build/reproduce/mrna-1273-p201-d57/report.json $KEPT/report.json
$ cmp build/reproduce/mrna-1273-p201-d57/report.txt $KEPT/report.txt
```

`cmp` prints nothing when the two files are the same; each exited 0 in
the chain's log.

The kit's report on the checkout is the gate's check "reproduce" line
for line, the 333 lines between the check's header and its PASS line,
and the same byte for byte as on `ba7fa23` and on `e24497f`. The base
session's checks before a push (its docs-only set with
tests/unit/test_reviewlist.py, run here on top of `make test`) and the
mask test, on `d5973e9`:

```
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1757 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ nice -n 10 pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q -p no:cacheprovider
........................................................................ [ 48%]
........................................................................ [ 97%]
...                                                                      [100%]
147 passed in 376.57s (0:06:16)
$ nice -n 10 pytest tests/unit/test_reproduce_mask.py -q -p no:cacheprovider
................                                                         [100%]
16 passed in 3.61s
```

The same runs passed on the merges before (their logs are kept outside
the checkout): on `ba7fa23` the gate phmpt-1 on a clean clone (10 checks,
PASS; unit tests 2536 passed, 106 deselected), `make test` (2536 passed,
106 deselected), real-6's reproduce (PASS) and plants (14 passed) and
the kit's report (PASS); on `e24497f` `make test` (2765 passed, 106
deselected), the kit's report (PASS, the same byte for byte as on
`ba7fa23`) and the base session's checks before a push (147 passed).
The same chain on `faff084` was stopped before it ran, for the fixes of
the review.

The change also touches the code of other gates: the fetch, the
sources, kit.py, the changelog and the kit folders (repo-1),
standard/BACKLOG.yaml and `specfirst.compile.backlog` (std-2c1), and it
adds Python files that real-2's A5-adapted compares with the cached
sources.

repo-1's and std-2c1's checks that read what the change touches, called
as the gates call them, with the checkout and a line printer (each also
plants its own defects and must see them), on `d5973e9`:

```
$ python -c "from pathlib import Path; from specfirst import repogate; from specfirst.compile import gate; r = Path.cwd(); [print('--', c.__module__ + '.' + c.__name__ + ':', c(r, print)) for c in (repogate.lessons_check, repogate.community_check, repogate.sources_check, repogate.tracked_check, repogate.release_check, gate.backlog_check)]" | grep -E '^-- |^lessons:|^sources:|^study data in git:|^release:|^backlog:|^standard/BACKLOG'
lessons: 179 rows, numbered 1 to 179
-- specfirst.repogate.lessons_check: True
-- specfirst.repogate.community_check: True
sources: 17 pinned, 1 with ci_fetchable: false (phmpt-p201)
-- specfirst.repogate.sources_check: True
study data in git: 1757 maintained files checked, 0 problems; kit folders: cdiscpilot01, mrna-1273-p201-d57, pharmaverse-generic
-- specfirst.repogate.tracked_check: True
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
-- specfirst.repogate.release_check: True
standard/BACKLOG.yaml: 168 records for 33 issues; 58 open, 17 accepted, 69 done, 24 waits
backlog: 0 problems
-- specfirst.compile.gate.backlog_check: True
```

and real-2's A5-adapted:

```
$ SPECFIRST_STRICT=1 nice -n 10 pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 288 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 14.62s
```

The branch adds no lesson, so none is renumbered after main's last
(179). The checks of those gates that the change does not touch
(the pilot's build, the catalog's records and templates, the engines)
are not run again: their unit tests are among those of `make test`.

### The merge `b69b373`

main's side of `b69b373` changes src/ and tests/ (read-3a's harness and
gates.py), but nothing of the branch's in src/ or tests/ conflicts, so
by the base session's rule the gates above stand; before "ready" it
asks for the full `make test` on the last merge. On the checkout at
`b69b373`, the same way (the slot taken after 82 minutes of waiting;
`$KEPT` as above):

```
$ python -m specfirst.resources hold phmpt-make-test -- make test
2863 passed, 106 deselected in 6018.30s (1:40:18)
$ python -m specfirst.resources hold phmpt-p201-reproduce -- specfirst reproduce mrna-1273-p201-d57
exceptions by class: catalog_gap 110, form 10, input 2, not_in_reference 24, template_rule 165
reproduce mrna-1273-p201-d57: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ cmp build/reproduce/mrna-1273-p201-d57/report.json $KEPT/report.json
$ cmp build/reproduce/mrna-1273-p201-d57/report.txt $KEPT/report.txt
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1764 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ nice -n 10 pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q -p no:cacheprovider
........................................................................ [ 48%]
........................................................................ [ 97%]
...                                                                      [100%]
147 passed in 258.04s (0:04:18)
$ python -c "from pathlib import Path; from specfirst import repogate; from specfirst.compile import gate; r = Path.cwd(); [print('--', c.__module__ + '.' + c.__name__ + ':', c(r, print)) for c in (repogate.lessons_check, repogate.community_check, repogate.sources_check, repogate.tracked_check, repogate.release_check, gate.backlog_check)]" | grep -E '^-- |^lessons:|^sources:|^study data in git:|^release:|^backlog:|^standard/BACKLOG'
lessons: 179 rows, numbered 1 to 179
-- specfirst.repogate.lessons_check: True
-- specfirst.repogate.community_check: True
sources: 17 pinned, 1 with ci_fetchable: false (phmpt-p201)
-- specfirst.repogate.sources_check: True
study data in git: 1764 maintained files checked, 0 problems; kit folders: cdiscpilot01, mrna-1273-p201-d57, pharmaverse-generic
-- specfirst.repogate.tracked_check: True
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
-- specfirst.repogate.release_check: True
standard/BACKLOG.yaml: 168 records for 33 issues; 58 open, 17 accepted, 69 done, 24 waits
backlog: 0 problems
-- specfirst.compile.gate.backlog_check: True
$ SPECFIRST_STRICT=1 nice -n 10 pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 288 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 9.62s
$ nice -n 10 pytest tests/unit/test_reproduce_mask.py -q -p no:cacheprovider
................                                                         [100%]
16 passed in 2.18s
```

Each `cmp` exited 0: the kit's report is the same byte for byte as on
`ba7fa23`. While these ran, the review's pass 2 and the fixes of its
findings were written into the working tree, uncommitted (docs, and two
reasons of standard/BACKLOG.yaml); the checks before a push and those
that read the backlog ran again on the final tree (below). `make test`
counts 18 tests more than on `d5973e9`, all from main's side: the
branch's only commit after `d5973e9`, `71b7efa`, changes docs. The
ASCII check and the check of study data count seven files more, main's.

The fixes of the review's pass 2 (section "Review") come after the
merge, in the commit that adds this section: text in docs/ and in the
reasons of two records of standard/BACKLOG.yaml (`ph.participant-checks`,
`ph.input-members`). On its tree, before the outputs below were written
into this section, the base session's checks before a push, the unit
tests that read standard/BACKLOG.yaml and repo-1's and std-2c1's checks
(the same call as above):

```
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1764 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ nice -n 10 pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q -p no:cacheprovider
........................................................................ [ 48%]
........................................................................ [ 97%]
...                                                                      [100%]
147 passed in 258.73s (0:04:18)
$ nice -n 10 pytest tests/unit/test_versions.py tests/unit/test_catalog4.py tests/unit/test_reproduce.py tests/unit/test_reproduce_participants.py tests/defects/test_versions_checkers.py tests/defects/test_catalog2_checkers.py -q -p no:cacheprovider
........................................................................ [ 38%]
........................................................................ [ 77%]
...........................................                              [100%]
187 passed in 153.80s (0:02:33)
$ python -c "..." | grep -E '^-- |^lessons:|^sources:|^study data in git:|^release:|^backlog:|^standard/BACKLOG'
lessons: 179 rows, numbered 1 to 179
-- specfirst.repogate.lessons_check: True
-- specfirst.repogate.community_check: True
sources: 17 pinned, 1 with ci_fetchable: false (phmpt-p201)
-- specfirst.repogate.sources_check: True
study data in git: 1764 maintained files checked, 0 problems; kit folders: cdiscpilot01, mrna-1273-p201-d57, pharmaverse-generic
-- specfirst.repogate.tracked_check: True
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
-- specfirst.repogate.release_check: True
standard/BACKLOG.yaml: 168 records for 33 issues; 58 open, 17 accepted, 69 done, 24 waits
backlog: 0 problems
-- specfirst.compile.gate.backlog_check: True
```

The commit changes no code, no test and no kit file, and of
standard/BACKLOG.yaml only two reasons: the kit's check reads the file
for its record IDs alone (`reproduce.backlog_problems`), so `make test`
and the kit's report on `b69b373` stand for it.

### The merge `e8acfe3`

main's side of `e8acfe3` (main at `6a68fdf`) changes only
docs/state/sme-review.md: by the base session's rule a merge of docs
only needs the checks before a push, not `make test`. Its src/ and
tests/ are those of `b69b373`:

```
$ git diff --stat b69b373 e8acfe3 -- src tests
```

The command prints nothing. On the checkout at `e8acfe3`, with the
changes of this report and the state for the merge in the working tree
but the outputs below:

```
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1764 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ nice -n 10 pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q -p no:cacheprovider
........................................................................ [ 48%]
........................................................................ [ 97%]
...                                                                      [100%]
147 passed in 258.82s (0:04:18)
```

### The merge `158d4ef`

main's side of `158d4ef` (main at `7d59929`) changes src/ and tests/
(read-3a's harness and gates.py) and standard/BACKLOG.yaml. Nothing of
the branch's in src/ or tests/ conflicts; the one conflict is in
standard/BACKLOG.yaml, which the kits' reproduce checks read for record
IDs (`reproduce.backlog_problems`) and std-2c1's backlog check reads
whole. So by the base session's rule the gates it touches run again,
and the full `make test` runs on this merge, the last before "ready".
The branch's commits after `b69b373` change no file in src/, tests/ or
kits/:

```
$ git diff --stat b69b373 2936ea0 -- src tests kits
```

The command prints nothing. On the checkout at `158d4ef`, the same way
as on `b69b373` (the slot taken after 125 minutes of waiting; `$KEPT`
as above), one after another, before any change of this report or the
state:

```
$ python -m specfirst.resources hold phmpt-make-test -- make test
2889 passed, 106 deselected in 5806.74s (1:36:46)
$ python -m specfirst.resources hold phmpt-p201-reproduce -- specfirst reproduce mrna-1273-p201-d57
exceptions by class: catalog_gap 110, form 10, input 2, not_in_reference 24, template_rule 165
reproduce mrna-1273-p201-d57: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ python -m specfirst.resources hold phmpt-real6-reproduce -- specfirst reproduce pharmaverse-generic
exceptions by class: catalog_gap 63, form 4, not_in_reference 14, template_rule 159
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ cmp build/reproduce/mrna-1273-p201-d57/report.json $KEPT/report.json
$ cmp build/reproduce/mrna-1273-p201-d57/report.txt $KEPT/report.txt
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1770 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 182 rows, numbered 1 to 182, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ nice -n 10 pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q -p no:cacheprovider
........................................................................ [ 48%]
........................................................................ [ 97%]
...                                                                      [100%]
147 passed in 263.74s (0:04:23)
$ python -c "from pathlib import Path; from specfirst import repogate; from specfirst.compile import gate; r = Path.cwd(); [print('--', c.__module__ + '.' + c.__name__ + ':', c(r, print)) for c in (repogate.lessons_check, repogate.community_check, repogate.sources_check, repogate.tracked_check, repogate.release_check, gate.backlog_check)]" | grep -E '^-- |^lessons:|^sources:|^study data in git:|^release:|^backlog:|^standard/BACKLOG'
lessons: 182 rows, numbered 1 to 182
-- specfirst.repogate.lessons_check: True
-- specfirst.repogate.community_check: True
sources: 17 pinned, 1 with ci_fetchable: false (phmpt-p201)
-- specfirst.repogate.sources_check: True
study data in git: 1770 maintained files checked, 0 problems; kit folders: cdiscpilot01, mrna-1273-p201-d57, pharmaverse-generic
-- specfirst.repogate.tracked_check: True
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
-- specfirst.repogate.release_check: True
standard/BACKLOG.yaml: 170 records for 34 issues; 60 open, 17 accepted, 69 done, 24 waits
backlog: 0 problems
-- specfirst.compile.gate.backlog_check: True
$ SPECFIRST_STRICT=1 nice -n 10 pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 289 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 8.44s
$ nice -n 10 pytest tests/unit/test_reproduce_mask.py -q -p no:cacheprovider
................                                                         [100%]
16 passed in 2.64s
$ nice -n 10 pytest tests/unit/test_versions.py tests/unit/test_catalog4.py tests/unit/test_reproduce.py tests/unit/test_reproduce_participants.py tests/defects/test_versions_checkers.py tests/defects/test_catalog2_checkers.py -q -p no:cacheprovider
........................................................................ [ 38%]
........................................................................ [ 77%]
...........................................                              [100%]
187 passed in 158.69s (0:02:38)
```

Each `cmp` exited 0: the kit's report is the same byte for byte as on
`ba7fa23`. real-6's reproduce gives the class counts of
docs/reports/real-6.md. The counts that differ from those on `b69b373`
are main's: `make test` counts 26 tests more, all from main's side,
whose src/ and three unit tests changed while the branch's did not; A5
counts one Python file more, main's new
tests/unit/test_canary_lines.py; the ASCII check and the check of
study data count six files more, main's new test and the five gate logs
of read-3a's second amendment in docs/reports/; the lessons are main's
182, as the branch adds none; the backlog holds main's two records of
issue #40 more, both open.

### The merges `7d66c71` and `d9c2b0f`, at the merge queue's slot

The base session gave track/phmpt its slot of the merge queue after
exam-1, exam-2 and read-1e, with its rule for this merge: `make test`,
lint and the checks before a push on it, and the gate phmpt-1 again on
a clean clone if the merge conflicts in src/ or tests/ or if main's new
code since the gate's commit `d5973e9` (main at `cf80a27`) touches a
file the gate reads. The conflict of `7d66c71` is in CHANGELOG.md only.
Of main's code since `cf80a27`, the gate reads src/specfirst/kit.py,
which exam changed: `tracked_data_problems` leaves kits/seeds/ (the
exam's encrypted seeds) out of the kit folders, and the gate's check
"kit" calls it (`gates._kit_assembles`, L724):

```
$ git diff --stat cf80a27 b9ff762 -- src/specfirst/kit.py
 src/specfirst/kit.py | 7 ++++++-
 1 file changed, 6 insertions(+), 1 deletion(-)
$ git grep -n "tracked_data_problems" src/specfirst/gates.py
src/specfirst/gates.py:383:    problems = kit.tracked_data_problems(ctx.root, names)
src/specfirst/gates.py:724:        problems = kit.tracked_data_problems(ctx.root, names)
src/specfirst/gates.py:2250:        Check("study data in git", "specfirst.kit.tracked_data_problems on the maintained "
```

So the gate phmpt-1 ran again, on a clean clone of `adec999` (the
merge and the SME lines; `d9c2b0f` after it adds docs only). The other
files of src/ main changed since `cf80a27` are none the gate's checks
import: a script kept outside the checkout walked every specfirst import
(in functions too) of the modules the gate's checks and tests/phmpt
load (kit, reproduce, fetch, doctor, asciicheck, paths, resources,
pushcheck, repogate, compile.gate and score.candidate), 63 files, and of
main's changed files found kit.py alone; gates.py itself changed only
outside the gate phmpt-1's checks.

On the checkout at `adec999` (under WSL, `. scripts/env.sh` after
`make install`, which pyrage in the lock needs; `$KEPT` as above), one
after another, before any change of this report or the state:

```
$ make install
doctor: ok
$ specfirst doctor
doctor: ok
$ python -m specfirst.resources hold phmpt-p201-reproduce -- specfirst reproduce mrna-1273-p201-d57
exceptions by class: catalog_gap 110, form 10, input 2, not_in_reference 24, template_rule 165
reproduce mrna-1273-p201-d57: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ python -m specfirst.resources hold phmpt-real6-reproduce -- specfirst reproduce pharmaverse-generic
exceptions by class: catalog_gap 63, form 4, not_in_reference 14, template_rule 159
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
$ cmp build/reproduce/mrna-1273-p201-d57/report.json $KEPT/report.json
$ cmp build/reproduce/mrna-1273-p201-d57/report.txt $KEPT/report.txt
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1814 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 195 rows, numbered 1 to 195, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ nice -n 10 pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q -p no:cacheprovider
........................................................................ [ 48%]
........................................................................ [ 97%]
...                                                                      [100%]
147 passed in 404.88s (0:06:44)
$ python -c "from pathlib import Path; from specfirst import repogate; from specfirst.compile import gate; r = Path.cwd(); [print('--', c.__module__ + '.' + c.__name__ + ':', c(r, print)) for c in (repogate.lessons_check, repogate.community_check, repogate.sources_check, repogate.tracked_check, repogate.release_check, gate.backlog_check)]" | grep -E '^-- |^lessons:|^sources:|^study data in git:|^release:|^backlog:|^standard/BACKLOG'
lessons: 195 rows, numbered 1 to 195
-- specfirst.repogate.lessons_check: True
-- specfirst.repogate.community_check: True
sources: 17 pinned, 1 with ci_fetchable: false (phmpt-p201)
-- specfirst.repogate.sources_check: True
study data in git: 1814 maintained files checked, 0 problems; kit folders: cdiscpilot01, mrna-1273-p201-d57, pharmaverse-generic, seeds
-- specfirst.repogate.tracked_check: True
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
-- specfirst.repogate.release_check: True
standard/BACKLOG.yaml: 171 records for 35 issues; 61 open, 17 accepted, 69 done, 24 waits
backlog: 0 problems
-- specfirst.compile.gate.backlog_check: True
$ SPECFIRST_STRICT=1 nice -n 10 pytest tests/pilot -k A5-adapted -s -q -p no:cacheprovider
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 310 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
.
1 passed, 5 deselected in 20.84s
$ nice -n 10 pytest tests/unit/test_reproduce_mask.py -q -p no:cacheprovider
................                                                         [100%]
16 passed in 4.10s
$ nice -n 10 pytest tests/unit/test_versions.py tests/unit/test_catalog4.py tests/unit/test_reproduce.py tests/unit/test_reproduce_participants.py tests/defects/test_versions_checkers.py tests/defects/test_catalog2_checkers.py -q -p no:cacheprovider
........................................................................ [ 38%]
........................................................................ [ 77%]
...........................................                              [100%]
187 passed in 253.99s (0:04:13)
```

`make test` on the checkout came between the doctor and the kit's
reproduce: it waited for a slot (all four were held by other tracks)
and was stopped while it waited, by `python -m specfirst.resources
cancel phmpt-make-test` (its exit 143 in the log), since the gate's
check "unit tests" on the clean clone runs the same command, `pytest -m
"not evidence" -q`, on the same commit. Each `cmp` exited 0: the kit's
report is the same byte for byte as on `ba7fa23`. The counts that
differ from those on `158d4ef` are main's: 44 files added (the ASCII
check and the check of study data), 21 of them Python files (A5); 13
lessons; one record of the backlog, with one issue more; the check of
study data now lists kits/seeds/ among the kit folders it reads.

`scripts/clean_clone_gate.sh phmpt-1`, started on the checkout at
`adec999` after the runs above, fixed that commit before it waited,
took slot 1 after 127 minutes and ran the gate there; the log of the
gate on `d5973e9` (section "The gate") was kept first in a folder
outside the checkout, `$GATE0` below. After it, on the checkout:

```
$ head -1 build/gates/phmpt-1/clone/gate.log; tail -12 build/gates/phmpt-1/clone/gate.log
gate phmpt-1 at commit adec999383c9dcc30dddad947ab1659b1d94c101 (clean)

PASS  environment          0.6 s
PASS  pins                 1.8 s
PASS  lint                 0.2 s
PASS  unit tests        2171.7 s
PASS  kit                  0.3 s
PASS  reproduce           36.3 s
PASS  P1 determinism      38.1 s
PASS  planted defects    196.5 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.1 s
GATE phmpt-1: PASS
$ tail -5 build/gates/phmpt-1/clean-clone.log
clean clone gate phmpt-1: PASS (clone: /tmp/specfirst-clean-BMXBLr/specfirst)
The log is in build/gates/phmpt-1/ here; the clone is deleted now unless
SPECFIRST_KEEP_CLONE=1 (docs/lessons.md, lesson 73).
copied: the clone's build/gates/phmpt-1/ to build/gates/phmpt-1/clone/ here
clone deleted: /tmp/specfirst-clean-BMXBLr
$ sed -n '/^== \[4\/10\]/,/^-- PASS unit tests/p' build/gates/phmpt-1/clone/gate.log | tail -2
3213 passed, 106 deselected in 2170.02s (0:36:10)
-- PASS unit tests (2171.7 s)
$ sed -n '/^== \[5\/10\]/,/^-- PASS kit/p' build/gates/phmpt-1/clone/gate.log | sed '1d;$d'
data in git (E20): 1814 maintained files checked, 0 problems
kit mrna-1273-p201-d57: 44 files match their pinned SHA-256 (6 inputs, 38 gold) in /tmp/specfirst-clean-BMXBLr/specfirst/build/kits/mrna-1273-p201-d57
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/phmpt-1/clone/gate.log | sed '1d;$d' | diff - build/reproduce/mrna-1273-p201-d57/report.txt; echo "exit $?"
exit 0
$ plants() { sed -n '/^== \[8\/10\]/,/^-- PASS/p' "$1" | grep -v -E 'passed in|^-- PASS'; }
$ diff <(plants $GATE0/clone/gate.log) <(plants build/gates/phmpt-1/clone/gate.log); echo "exit $?"
exit 0
$ plants build/gates/phmpt-1/clone/gate.log | wc -l
721
```

The check "unit tests" on the clone ran the 3213 tests `make test`
would have run on the checkout: 324 more than on `158d4ef`, all from
main's side (exam-1, exam-2, read-1e). The check "kit" ran
`tracked_data_problems` as main has it. The reproduce section of the
gate's log is the kit's report.txt line for line, and the plants'
section (the nine plants and `ours-stated`, with the numbers of SME-86
to SME-90) is the same as in the gate on `d5973e9`, all 721 lines but
the time of pytest's summary line. `d9c2b0f`, the merge of `2dc1291`
after it, takes CHANGELOG.md and docs/state/read.md from main and
changes no code: its tree is git's own merge.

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
10 passed in 225.69s (0:03:45)
```

In H1 the two events become emergent in ours: TRTEMFL differs by more
than an empty text, named by two masked keys, and the flags
of first occurrence of ADAE change with it and leave their pins. The
record check names the changed record twice: its statement is no longer
the rendering of its value.

## What the checks do not cover

- An entry is a claim of its writer: a `cells` entry selects cells that
  differ and pins ours, so any change of our build can be filed as one,
  under any class, with a comment that is not true. The check holds that
  every difference has an entry and that our values in it do not move;
  `ours-stated` holds most comments that state our values (not yet those
  of ADSL[12], ADAE[12] and ADVS[0], nor that of ADVS[24] beyond DTYPE:
  section "Review, pass 1"); the review holds the rest (ADR-042, decision
  7).
- The kit checks the step from decisions to ADaM on one cut of one trial.
  It says nothing of reading: no reader task is made from it (ADR-041,
  ADR-043).
- The class `input` (the 84 events of ADAE, the 96 records of Previous
  Screening of subjects in ADSL) says, as gold/exceptions.yaml defines
  it, that the program read an input the kit does not hold: SUPPAE and
  SUPPVS, through the macro revsupp. The release holds SUPPAE and SUPPVS
  of the cut and the macro as a PDF; the kit holds none of them, so it
  cannot show that they drop these records (`ph.input-members`, for
  phmpt-2).
- The variables the program copies are `not_built`: their values are not
  compared.
- The participant checks read the exceptions, not the data: they refuse a
  condition on an identifying column or with a date and a small pin; a
  controlled term or a visit name that one participant alone holds would
  pass them. The review reads the exceptions for that.

## Review, pass 1: the findings and what was done

The fresh-context review (rule R7) signed pass 1 at `faff084`, with 13
findings, none blocking (docs/reports/phmpt-1.review.md). By the base
session's word for the owner (2026-12-11, its option A), every finding
of text is fixed in `d5973e9` (the blocks of F11 filled in the commit
after it), and the findings of code wait for
phmpt-2 as records of standard/BACKLOG.yaml:

| Finding | What was done |
| --- | --- |
| F1 ADAE's TRTA is the treatment of the dose AEREFID names (MDOSREF), not of the dose an event follows | fixed in the comment of the entry in gold/exceptions.yaml, in `ph.trta-by-dose` and `ph.dose-reference`, in ADR-047 (SME-90) and in SME-90 above; ADVS's rule (the dose a record follows) stands; the base session corrected SME-90's option B in docs/state/sme-review.md (`c2de71d` on main, merged in as `e8acfe3`) |
| F2 the class `input` says more than the kit shows | the text says what the programs read (SUPPAE, SUPPVS, by the macro revsupp) and that the kit holds none of it; the release does hold SUPPAE and SUPPVS of the cut and the macro as a PDF (below): `ph.input-members`, for phmpt-2 |
| F3 gaps of the participant checks | `ph.participant-checks`, for phmpt-2; nothing leaks in this kit (the record says how the review checked it) |
| F4 `ours-stated` does not hold four pinned comments | the text names them ("In short", "Our values", "What the checks do not cover") |
| F5 three stated gold records cite part of a rule | `ph.gold-citations`, for phmpt-2 |
| F6 a tree id the command does not print | fixed: the id is the one `git merge-tree` prints with the label `e24497f` |
| F7 the words of a changed object miss the kit's pins.sources | fixed in `fetch.REPIN`, its unit test and ADR-047 |
| F8 "only the directories and the 44 members were read" | fixed: up to 256 KiB around each member is read, only the members are written (ADR-047, the README, the table above) |
| F9 the web side of the fetch has no unit test | `ph.fetch-web-tests`, for phmpt-2 |
| F10 two plants use a date participants hold | `ph.plant-dates`, for phmpt-2 |
| F11 the gate blocks of the draft and its markers | filled from the runs on the fix commit; checked in pass 2 |
| F12 the mask is a pseudonym anyone with the release can reverse | said in ADR-047, decision 8, and the kit's README; H1's two keys left out of the text above (the log keeps them) |
| F13 small points | the row of Pilot 7 in third_party/SOURCES.md and SME-86's sentence fixed; SAS keywords in a quote: `ph.quote-keywords`, for phmpt-2 |

Whether the release holds SUPPAE and SUPPVS (F2): the two zips'
directories were read once more by range, through `fetch.RangeFile` with
the pinned ETag, by a script that printed only the members of P201 Day
57 with "supp" in their name, and no other member's name:

```
$ python - <<'PY'
import io, zipfile
from pathlib import Path
from specfirst import sources
from specfirst.fetch import RangeFile, UrlHttp, RANGE_BLOCK, object_problem
manifest = sources.load_manifest(sources.manifest_path(Path.cwd()))
src = [s for s in manifest.sources if s.name == "phmpt-p201"][0]
http = UrlHttp()
for item in src.zips:
    status, headers = http.head(item.url)
    problem = object_problem(src.name, item, status, headers)
    if problem:
        raise SystemExit(problem)
    with zipfile.ZipFile(io.BufferedReader(RangeFile(http, item), RANGE_BLOCK)) as archive:
        names = archive.namelist()
    d57 = [n for n in names if "mrna-1273-p201-d57" in n.lower()]
    supp = sorted(n for n in d57 if "supp" in n.lower())
    print(f"{item.file}: {len(d57)} members of P201 Day 57; with 'supp' in the name: {len(supp)}")
    for n in supp:
        print("  " + n)
PY
md-production-040125.zip: 53 members of P201 Day 57; with 'supp' in the name: 17
  FDA-CBER-2022-1614-3243244-3248520_125752_S3_M5_mrna-1273-p201-d57_S_suppface.xpt
  FDA-CBER-2022-1614-3249830-3258055_125752_S3_M5_mrna-1273-p201-d57_S_supplb.xpt
  FDA-CBER-2022-1614-3318805-3318854_125752_S3_M5_mrna-1273-p201-d57_S_suppae.xpt
  FDA-CBER-2022-1614-3318855-3319176_125752_S3_M5_mrna-1273-p201-d57_S_suppce.xpt
  FDA-CBER-2022-1614-3319177-3319892_125752_S3_M5_mrna-1273-p201-d57_S_suppcm.xpt
  FDA-CBER-2022-1614-3319893-3319977_125752_S3_M5_mrna-1273-p201-d57_S_suppdm.xpt
  FDA-CBER-2022-1614-3319978-3320005_125752_S3_M5_mrna-1273-p201-d57_S_suppds.xpt
  FDA-CBER-2022-1614-3320006_125752_S3_M5_mrna-1273-p201-d57_S_supper.xpt
  FDA-CBER-2022-1614-3320007-3320041_125752_S3_M5_mrna-1273-p201-d57_S_suppfaae.xpt
  FDA-CBER-2022-1614-3320042-3320047_125752_S3_M5_mrna-1273-p201-d57_S_suppfaot.xpt
  FDA-CBER-2022-1614-3320048_125752_S3_M5_mrna-1273-p201-d57_S_suppho.xpt
  FDA-CBER-2022-1614-3320049-3320780_125752_S3_M5_mrna-1273-p201-d57_S_suppis.xpt
  FDA-CBER-2022-1614-3320781-3320915_125752_S3_M5_mrna-1273-p201-d57_S_suppmb.xpt
  FDA-CBER-2022-1614-3320916-3321065_125752_S3_M5_mrna-1273-p201-d57_S_suppmh.xpt
  FDA-CBER-2022-1614-3321066_125752_S3_M5_mrna-1273-p201-d57_S_supppr.xpt
  FDA-CBER-2022-1614-3321067_125752_S3_M5_mrna-1273-p201-d57_S_suppve.xpt
  FDA-CBER-2022-1614-3321068-3321319_125752_S3_M5_mrna-1273-p201-d57_S_suppvs.xpt
md-production-050125.zip: 97 members of P201 Day 57; with 'supp' in the name: 4
  125752_S3_M5_mrna-1273-p201-d57_A_P_revsupp.pdf
  FDA-CBER-2022-1614-3822174-3822197_125752_S3_M5_mrna-1273-p201-d57_S_suppdv.xpt
  FDA-CBER-2022-1614-3822198-3822213_125752_S3_M5_mrna-1273-p201-d57_S_supprp.xpt
  FDA-CBER-2022-1614-3822214-3822215_125752_S3_M5_mrna-1273-p201-d57_S_suppxm.xpt
```

gold/exceptions.yaml and the README are not in the kit's manifest (its
`files` names only members of the release), so the fixes of their text
need no `specfirst kit lock`. The kit's gold/reference/ is the project's
kit layout and holds only the public release; it is not the employer
folder that CLAUDE.md rule 2 means. The phmpt session read it (the
programs by hand, the ADaM by script); the reviewer of pass 1 read the
sponsor's ADSL there by script (its identifier scan), printing counts
only, and the programs and the other tables from the
fetch cache. Rule 2 says, word for word, "a folder named reference/";
the base session puts its wording to the owner.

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
- The fix commit `d5973e9` (section "Review, pass 1"): SME-90's option
  B now says the dose AEREFID names for ADAE (MDOSREF), the dose a
  record follows for ADVS; the base session corrected SME-90 in
  docs/state/sme-review.md to match (`c2de71d` on main, merged in as
  `e8acfe3`). Six records `ph.<slug>` wait for phmpt-2.
- main is merged into track/phmpt eleven times: at `4c86b7c` (issue #32,
  the SME list, base.md) as `308f777`, at `2ef068f` and `14c3a6d` (docs
  only) as `a365922` and `d80fdf8`, at `40d4b1d` (ops-1's four slots) as
  `ba7fa23`, at `8f37da8` (catalog-4a, read-3a) as `e24497f`, at
  `cf80a27` (read-1b and read-1c, ops-1's K2) as `faff084`, with one
  conflict in src/specfirst/kit.py, at `c1ee7b5` (read-3a's
  amendment) as `b69b373`, without a conflict, and at `6a68fdf` (SME-90's
  option B corrected, docs only) as `e8acfe3`, and at `7d59929`
  (read-3a's second amendment) as `158d4ef`, with one conflict in
  standard/BACKLOG.yaml, both appended blocks kept whole, and at the
  slot of the merge queue at `b9ff762` (exam-1, exam-2, read-1e) as
  `7d66c71`, with one conflict in CHANGELOG.md, and at `2dc1291` (docs
  only) as `d9c2b0f`; the runs and checks on the merges are in section
  "The gate". `make test` and the gates the conflict touches passed on
  `158d4ef`; the gate phmpt-1 passed again on a clean clone of
  `adec999`, because exam changed src/specfirst/kit.py, which the
  gate's check "kit" calls.
- The sections on the slot's merges and the clean clone of `adec999`
  came after the review's pass 2d; the base session's steps for the
  slot name no review pass.
- track/phmpt is merged to main at slot 3 of the base session's merge
  queue, on its word of 2026-12-12, in the merge commit after this
  report's last commit; the base session gets its SHA.

## Review

The fresh-context review (rule R7) is in docs/reports/phmpt-1.review.md.
Pass 1 signed `faff084` with 13 findings, none blocking; what was done
for each is in section "Review, pass 1". Pass 2 signed `71b7efa`, the
fix commit and this report as filled, with six findings, none blocking:

| Finding | What was done |
| --- | --- |
| P2-1 the pinned entry of ADAE that `ours-stated` does not hold is ADAE[12], not ADAE[9] | fixed in section "Verdict" (its list "In short") and sections "Our values" and "What the checks do not cover" |
| P2-2 `ph.participant-checks` said the review counted every condition, map and pin by script; pass 1 counted part, pass 2 the rest | the record says passes 1 and 2, and names ADAE[1]'s condition (an empty text on 2 events, a form, its column pinned) |
| P2-3 the reviewer of pass 1 read the programs from the fetch cache, not in gold/reference/ | fixed in section "Review, pass 1"; the report quotes rule 2's wording, which the base session puts to the owner |
| P2-4 the calls of revsupp also read a mapping spec (`mapspec`, an xlsx) | `ph.input-members` names it |
| P2-5 "in this commit": the fixes are in `d5973e9`, the blocks of F11 in `71b7efa` | fixed here and in docs/state/phmpt.md |
| P2-6 SME-90's option B in docs/state/sme-review.md still says the dose a record follows for ADAE | corrected by the base session on main (`c2de71d`), merged in as `e8acfe3` |

Pass 2 reran the report's 24 commands that read the gate's log, git or
the checkout and got the outputs shown, and found no marker left and no
identifier of the sponsor's DM in the logs, the report, the review, the
state or the changed files. The fixes of pass 2 and the section on the
merge `b69b373` (section "The gate") are in `bac37b5`. Pass 2b signed
`bac37b5` with two findings of text, none blocking, both fixed in the
commit after it: P2b-1, the reviewer of pass 1 read only the sponsor's
ADSL in gold/reference/ (section "Review, pass 1"), and P2b-2, "In
short" is a list of section "Verdict" (the table above). It also noted
that pass 2's text was in the working tree, uncommitted, during the runs
on `b69b373`; with the fixes of pass 2, which were there too, section
"The merge `b69b373`" now says so, and shows the commands in the order
they ran. Pass 2c signed `22a216b` (the fixes of pass 2b and the merge
`e8acfe3`, docs only) with two findings of text, none blocking: this
sentence and the wrapping of a line, both fixed in the commit after it.
Pass 2d signed `75a782f` (the merge `158d4ef` and section "The merge
`158d4ef`") with one finding of layout, none blocking: two lines left
unwrapped, wrapped in the commit after it. It found the conflict
resolved as a union of both sides' records and the reruns covering
every check that reads standard/BACKLOG.yaml. It ran no Python (WSL
did not answer it), so the parse of the backlog rests on the backlog
check of the chain's log and the count of tests on git and the text.
