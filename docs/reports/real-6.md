# real-6 A reproduction kit on pharmaverse's public test data: report

Date: 2026-12-08. Branch: `track/pvkit` (track real, the session pvkit),
on the owner's request of 2026-12-08 through the base session. Decisions:
docs/decisions/ADR-042.md (tier D, reproduction kits). The base session
approved, for the owner, the row of tier D in PLAN.md section 6.1 with its
Volume cell, the three pins and their rows of Appendix A, the letter D,
`build.compile` and the backlog records `pv.<slug>` (2026-12-08, its
answers to questions 1 to 5). Nothing was spent: no model was called.

## Verdict

<<VERDICT>>

In short, what the kit shows (ADR-042, decision 12):

- The machine's ADSL, ADAE and ADVS, compiled from 30 decision records
  over catalog@3 and open-default@3, have every row of pharmaverseadam's
  ADSL (306) and ADAE (1191). Of its ADVS they have every collected
  record (29643) and every end-of-treatment record of a collected
  parameter (2079): 31722 of 65032 rows. The others are the template's
  averages of the time points and its derived parameters MAP, BMI and
  BSA with their end-of-treatment records. Ours has 370 end-of-treatment
  records more.
- Equal on every matched row: 22 variables of ADSL, 16 of ADAE, 9 of
  ADVS. Among them the treatment dates, the safety set, the actual and
  planned treatment, the race and age, ABLFL and BASE. TRTEMFL differs on
  the 11 records whose start date has a year only.
- Every other difference has an entry in gold/exceptions.yaml whose proof
  holds: 240 entries, 63 `catalog_gap`, 159 `template_rule`, 4 `form`,
  14 `not_in_reference`, none `input`. Where a proof leaves our values
  open, 37 pins hold them (section "Our values").
- The catalog gaps are sixteen records `pv.<slug>` in
  standard/BACKLOG.yaml, each citing the line of admiral 1.5.0's template;
  seven more name the therapeutic groups no unit of catalog@3 reaches.
- Three gold records are domain points, taken per recommendation, pending
  SME review, and were sent to the base session for
  docs/state/sme-review.md.

## What real-6 asks for, and where it stands

| The brief asks | Where |
| --- | --- |
| pharmaversesdtm 1.6.0 and pharmaverseadam 1.4.0 pinned, SDTM and ADaM only; the CDISC pilot sets fetched, never committed | third_party/sources.yaml and SOURCES.md, PLAN.md Appendix A; admiral v1.5.0 as the third source (ADR-042, decision 4) |
| First the Generic sets ADSL, ADAE, ADVS | kits/pharmaverse-generic, `build.compile: {datasets: [ADSL, ADAE, ADVS]}` |
| Other groups: backlog records with their public source, no catalog entry | standard/BACKLOG.yaml `pv.oncology` to `pv.generic-other` (ADR-042, decision 10) |
| .rda read with base R, no R package installed; the choice in the ADR (R2) | r/rda_export.R, `specfirst.rda` (ADR-042, decision 3) |
| Gold decisions from admiral's templates at a pinned commit, cited by file and line | gold/decisions/generic.jsonl, 30 records; the record check holds each quote to its lines |
| A template rule no alternative fits is a finding | the sixteen Generic records `pv.<slug>`, each a `catalog_gap` in the exceptions |
| Domain points per recommendation, pending SME review, to the base session | three records (section "Domain points") |
| The kit holds kit.yaml, README.md and our gold files | kits/pharmaverse-generic: kit.yaml, README.md, gold/decisions/generic.jsonl, gold/exceptions.yaml |
| Compare by dataset and variable; every difference fixed or explained with a proof | `specfirst.reproduce` (section "The comparison and the proofs") |
| Its own gate and report | the gate real-6; this report |
| Tier and use in the ADR: a check of the machine, never a reading source (ADR-041) | ADR-042, decision 1; PLAN.md 6.1, row D |

## The data

Three public sources, each fetched by `specfirst fetch` into the ignored
cache and pinned by commit in third_party/sources.yaml (ADR-035 format),
with a row each in PLAN.md Appendix A and third_party/SOURCES.md:

| Source | Tag | Commit | Licence | What the kit takes |
| --- | --- | --- | --- | --- |
| pharmaversesdtm | v1.6.0 | 0357d9c44f22d2665db2c746fc7aa13b01be736b | Apache-2.0; the CDISC pilot sets under CDISC's terms | data/dm, ex, ds, sv, vs, ae (.rda) |
| pharmaverseadam | v1.4.0 | c7d3881173b01504286cf6784622420401ddaa41 | Apache-2.0 | data/adsl, adae, advs (.rda) |
| admiral | v1.5.0 | 3d82115b59ffc8ed1b1e15a39f0a96021ec85f4a | Apache-2.0 | data/admiral_adsl.rda; inst/templates/ad_adsl.R, ad_adae.R, ad_advs.R; R/derive_var_trtemfl.R, R/derive_vars_dtm.R |

kit.yaml names each of the 15 files by source, path and SHA-256;
`specfirst kit assemble` copies them into build/kits/pharmaverse-generic/
and refuses a file whose hash differs. Git holds none of them (the gate's
check "kit", E20). The SDTM of pharmaversesdtm that comes from the CDISC
pilot, and what pharmaverseadam and admiral_adsl derive from it, stay
under CDISC's terms: fetched, never committed; whether those terms allow
even that is the owner's check (section "For the owner").

The .rda files are read through base R (`r/rda_export.R`, ADR-042
decision 3): base R's `load()` reads each file, and jsonlite from the
locked R library writes its columns as JSON with their types, labels and
missing values (a double as its exact hexadecimal text); `specfirst.rda`
makes Arrow tables of them. No R package was installed.

## The comparison and the proofs

`specfirst reproduce pharmaverse-generic` assembles the kit from the
cache, reads every .rda through base R, compiles the 30 records with the
scorer's chain (`score.candidate.Machine`: the compiler and yamaa), builds
the three datasets on the kit's SDTM and compares each with the reference
by its keys (ADR-042, decisions 6 and 9). Every difference must be
explained (decision 7).

Two fixes came out of the first run on the real data, each with a test:

- yamaa refused the DS of pharmaversesdtm (SCHEMA-12, DSSEQ an int32):
  an R integer is now read as int64, as the pilot's Parquet holds
  (`specfirst.rda`; lesson 120).
- Two averages of one subject and parameter fall on one date (01-708-1084):
  the record of an ADVS row without VSSEQ includes its analysis visit
  (`reproduce._record`; `test_two_averages_on_one_date_are_two_rows_by_their_analysis_visit`).

The exceptions needed more forms of proof than one entry per variable
(lesson 121), each planted first in tests/unit/test_reproduce.py:

- entries that share a place: ADVS.AVISIT differs for three reasons,
  each its own class (`test_entries_of_one_variable_share_its_differing_cells_each_cell_once`,
  `test_entries_share_the_rows_one_side_has`);
- `follows`: AVAL of an end-of-treatment record differs where the record
  it repeats does (`test_a_consequence_follows_a_cause_that_differs_on_its_rows`);
- `absent`: our end-of-treatment record repeats a record the reference does
  not take, or the reference has none at all
  (`test_absent_selects_rows_the_other_side_has_no_match_for`);
- and a list `variables`, one entry each
  (`test_a_list_of_variables_is_one_entry_for_each`).

The first review (pass 1) found that the check could be satisfied without
an explanation, and each way is closed now, with its plant:

- F1: two `follows` that name each other explained any two variables that
  differ together. A `follows` now holds only where its cause's cell is
  explained by an entry that is not `follows`, directly or through a
  chain (`test_a_consequence_follows_a_cause_that_differs_on_its_rows`;
  P11-loop on the kit).
- F2: a relabel held its map on the differing cells only, so a code the
  map gives to another visit passed as an equal cell. The map now holds
  on every selected matched row, and its one-to-one test compares values
  as the comparison does (4 and 4.0 are one), with the values it does not
  name left as they are
  (`test_a_relabel_holds_its_map_on_equal_cells_and_compares_values`;
  P12-equal).
- F3: no proof held our value in a cell it explains. An entry whose proof
  leaves ours open now pins it (section "Our values";
  `test_our_values_where_a_proof_leaves_them_open_are_pinned`; P10-ours).
- F4: the record check's "answered twice", "not the pinned SHA-256",
  "cites no program", "no document of the kit" and the house quote, and
  the relabel's "differ under the map", now each have a plant
  (`test_the_record_check_holds_each_citation_and_each_decision_once`,
  `test_a_relabel_is_one_to_one_and_names_only_values_that_differ`).
- N3 and N5: a condition on a column its side lacks, `absent`'s `by` on a
  column of one side, an unknown `proof.side`, a cause of no variable, a
  `rows` entry where its side has no row of its own, an input that ours
  has too, and a kit of another tier are planted
  (`test_a_condition_names_a_column_of_the_side_it_reads`,
  `test_proofs_that_explain_nothing_or_read_ours_as_the_input`).
- N4: report.json holds the digest of each dataset built, so the gate's
  P1 compares the build itself, not only its counts.

## The differences

<<DIFFERENCES>>

## Our values

A proof reads the reference. Where it leaves our values open (`cells`,
`follows`, `input`, a variable only we have, rows only we have), the entry
pins them: `ours` in gold/exceptions.yaml is the digest of our values in
its share, and a change of our build there fails it (ADR-042, decision 7).
The kit has 37 pins in 16 entries. A pin holds our values to those of the
build it was written on; that those values are what each entry's comment
says was checked once, by a script outside the checkout on the Parquet
tables of that build (the same tables the first review read). Each line is
an entry: the cells it explains, then the most frequent pairs of the
reference's value and ours.

```text
$ python facts.py <worktree> <saved tables>   (WSL, the project's environment)
check: ok True; pinned entries 37
adam.ADAE[0].ASTDT (cells, 11): '1986-01-01' -> None x2; '2001-01-01' -> None x2; '1977-01-01' -> None x2; 5 more pairs
adam.ADAE[0].ASTDTF (cells, 11): 'M' -> None x11
adam.ADAE[0].ASTDY (cells, 11): -10011.0 -> None x2; -4218.0 -> None x2; -13469.0 -> None x2; 5 more pairs
adam.ADAE[0].TRTEMFL (cells, 11): None -> 'Y' x11
adam.ADSL[1] (cells, 52): None -> '2014-02-14' x3; None -> '2013-01-14' x2; None -> '2013-12-20' x2; 45 more pairs
adam.ADVS[4].VSSEQ (cells, 1931): 71.0 -> 83.0 x89; 114.0 -> 126.0 x89; 28.0 -> 40.0 x89; 174 more pairs
adam.ADVS[4].VISIT (cells, 1931): 'WEEK 12' -> 'WEEK 26' x1220; 'WEEK 8' -> 'WEEK 12' x157; 'WEEK 12' -> 'RETRIEVAL' x130; 8 more pairs
adam.ADVS[5] (follows, 1726): 80.0 -> 76.0 x18; 80.0 -> 70.0 x13; 68.0 -> 70.0 x13; 1066 more pairs
adam.ADVS[8].AVISIT (cells, 4310): None -> 'AMBUL ECG PLACEMENT' x2060; None -> 'AMBUL ECG REMOVAL' x1890; None -> 'RETRIEVAL' x360
adam.ADVS[8].AVISITN (cells, 4310): None -> 3.5 x2060; None -> 6.0 x1890; None -> 201.0 x360
adam.ADVS[8].ANL01FL (cells, 4310): None -> 'Y' x4310
adam.ADVS[9] (cells, 4320): None -> 0.0 x438; None -> -2.0 x212; None -> 4.0 x211; 153 more pairs
adam.ADVS[10] (follows, 1726): 0.0 -> -4.0 x13; 0.0 -> -8.0 x13; 0.0 -> -10.0 x12; 1020 more pairs
adam.ADVS[11].AVISIT (cells, 265): None -> 'Baseline' x265
adam.ADVS[11].AVISITN (cells, 265): None -> 0.0 x265
adam.ADVS[12] (cells, 3048): None -> 'Y' x3048
adam.ADVS[13] (cells, 1463): None -> 'Y' x1463
adam.ADVS[16] (cells, 31722): 92.0 -> 33.0 x116; 91.0 -> 32.0 x116; 96.0 -> 36.0 x109; 3265 more pairs
ADVS ASEQ is 1..n in each subject: 254 of 254
ADVS LOV rows that copy AVAL, ADT, VISITNUM, VISIT and CHG of their VSSEQ record: 2449 of 2449
ADVS CHG = AVAL - BASE: 23764 of 23764 rows with CHG
ADSL EOSDT of the screen failures is their DS disposition date: 52 of 52
```

(ADT, ADY and VISITNUM of entry ADVS[4] are left out above; they follow
VISIT.) So: ours leaves a start date with a year only missing and flags
its event emergent; dates a screen failure's end of study by its
disposition event; repeats in an end-of-treatment record the values of
the record it takes; gives the ambulatory ECG and retrieval visits their
own analysis visit and flag; names a baseline from a screening visit
Baseline (0); flags the baseline and the records after the treatment end
ANL01FL; and numbers ASEQ 1 to n in each subject. CHG is AVAL - BASE
wherever ours has it.

The plants of the review's F3 on these tables, each failing with the
pins (the same script with one dataset changed):

```text
P10 ASEQ empty: adam.ADVS[16]: our values in its 31722 cells are not those pinned (and the two rows entries)
F3 EOSDT +100: ['adam.ADSL[1]: our values in its 52 cells are not those pinned: sha256:5766c13be080fc9e, pinned sha256:e54e2c46d1f83df0']
F3 AVAL+0.123 on LOV: adam.ADVS[2], adam.ADVS[3] (rows not those pinned); adam.ADVS[5]: 148 cells differ where VSSEQ does not
```

## Domain points (per recommendation, pending SME review)

Sent to the base session on 2026-12-08 with their public sources (admiral
v1.5.0, commit 3d82115b59ffc8ed1b1e15a39f0a96021ec85f4a); it numbered them
SME-76 to SME-78 in docs/state/sme-review.md.

1. SME-76: `ae.start.imputation` takes `first_of_month_not_before_first_dose`.
   The template (inst/templates/ad_adae.R L77-L82) completes a missing
   day and a missing month; the catalog a missing day only. The 11 start
   dates with a year only are the gap `pv.ae-start-year-only`.
2. SME-77: `bds.unscheduled.use` takes `compete`. The template's baseline
   reads every record on or before the treatment start (ad_advs.R
   L185-L195); its analysis visits leave unscheduled visits out
   (L133-L137). The record's statement is the catalog's rendering of
   `compete` ("for baseline and for analysis visits"), which the record
   check requires; the template's rule, for baseline only, is no
   alternative of the entry and is the gap `pv.bds-visits-by-name`.
3. SME-78: `bds.eot.record` takes `last_analysis_visit` with `after` 5. The
   template takes the last record with 4 < AVISITN <= 13 and ANL01FL
   (L250-L261), AVISITN the week; our AVISITN is VISITNUM and WEEK 4 is
   VISITNUM 5. The upper bound and the treatment end are the gap
   `pv.eot-window`.

## The gate

<<GATE>>

## Planted defects (rule R5)

<<PLANTED>>

## What the checks do not cover

- The kit checks the step from decisions to ADaM on one set of public
  test data. It says nothing of reading: no reader task is made from it
  (ADR-041, ADR-042 decision 1).
- A proof selects rows by values of one side, or by what the other side
  lacks (`absent`); `follows` holds a consequence to rows where its cause
  differs, not to every such row. The kit's entries were written to the
  data they explain: a new version of either package will move counts,
  and the check then fails until the entries are written again.
- Our values in an explained cell are held by a pin, not by a rule: a
  pin says they have not changed since the entry was written, and the
  section "Our values" shows what they were then. That they are right is
  the comment's claim and that check's, not the gate's.
- The variables the template copies (from DM, AE, VS and admiral's ADSL)
  are `not_built`: their values are not compared.
- The gold records of decisions for which the reference has no variable
  (the randomized set, baseline height, weight and BMI) take the house's
  default and are not scored; their variables are `not_in_reference`.

## For the base session

<<BASE>>

## Review

<<REVIEW>>

## For the owner

- The terms of the CDISC pilot sets in pharmaversesdtm (fetched, never
  committed) stay the owner's check (third_party/SOURCES.md).
- The three domain points above, pending SME review.
