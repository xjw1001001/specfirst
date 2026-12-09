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
  open, 35 pins hold them, and a test holds what the entries' comments
  say they are (section "Our values").
- The catalog gaps are sixteen records `pv.<slug>` in
  standard/BACKLOG.yaml, each citing the line of admiral 1.5.0's template;
  seven more name the therapeutic groups no unit of catalog@3 reaches.
- Three gold records are domain points, taken per recommendation, pending
  SME review: SME-76 to SME-78 in docs/state/sme-review.md.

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
- `follows`: AVAL and CHG of an end-of-treatment record are, on each side,
  those of the record its VSSEQ names, and differ where that record does
  (`test_a_follows_is_the_value_of_the_record_its_cause_names_on_each_side`,
  `test_a_follows_holds_where_its_cause_has_a_proof_of_its_class_and_backlog`);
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
  chain (`test_a_follows_holds_where_its_cause_has_a_proof_of_its_class_and_backlog`;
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

The second review (pass 2) found one more way, closed the same way:

- F5: a `follows` asked of its cause only that it differ on the row, and
  ADVS.ASEQ and ADSL.AGEGR1 differ on every row, so one line such as
  `BASE follows ASEQ` explained any regression of its dataset. A
  `follows` now states the relation it claims: `of` names the record its
  cause names (`by`, the columns it shares with the row; `where`, the
  conditions it meets), and on each side the cell must be the value of
  the one other row found so. A cause unique to its row finds no other
  row; a cause many rows share finds several. Its cause's cell must also
  be explained by an entry of the same class and backlog. The kit's two
  `follows` (AVAL and CHG of the end-of-treatment records, each following
  VSSEQ to the collected record) hold it on both sides, and take no pin
  since the relation fixes ours. The two attacks of the review are
  P13-follows on the kit, and the loop of P11 is now two `follows` whose
  relations hold, VSSEQ and ADT each found by the other.
- N9: a relabel's map now also holds on every matched row whose
  reference value it names, whether its `where` selects it or not, and a
  relabel cannot read our side
  (`test_a_relabel_holds_its_map_on_every_row_of_a_value_it_names`).
- N10: a digest writes each value with its kind and the kind of its
  column, so our HEIGHTBL written as text fails its pin and changes the
  build's digest; a value of a type it does not know (a decimal) is
  refused by name (`test_a_digest_holds_the_kind_of_each_value_and_of_its_column`).
- N11: what the comments of the pinned entries say ours holds is now a
  test on every build of the gate (section "Our values"), not a script
  outside the checkout; the F3 plants below are the review's own.
- N12: the infinities, a POSIXct below a microsecond, and r/rda_export.R's
  stop on a class it does not export are planted
  (`test_an_export_reads_the_infinities_and_refuses_a_part_microsecond`,
  `test_the_r_export_stops_on_a_class_it_does_not_export`, which runs R).

## The differences

<<DIFFERENCES>>

## Our values

A proof reads the reference. Where it leaves our values open (`cells`,
`input`, a variable only we have, rows only we have), the entry pins
them: `ours` in gold/exceptions.yaml is the digest of our values in its
share, each value with its kind and the kind of its column, and a change
of our build there fails it (ADR-042, decision 7). `blank` and `relabel`
fix ours by the reference's value, and `follows` by the record its cause
names. The kit has 35 pins in 14 entries, written from the build the
entries were made on (its Parquet tables, the same the reviews read):

```text
$ python pins.py <worktree> <saved tables>   (WSL, the project's environment)
adam.ADAE[0].ASTDT: cells 11 sha256:d319602d90191684
adam.ADAE[0].ASTDTF: cells 11 sha256:aae27d65a44ab374
adam.ADAE[0].ASTDY: cells 11 sha256:6029456ea5253af8
adam.ADAE[0].TRTEMFL: cells 11 sha256:104a23ce8809f5a6
adam.ADAE[7].TRTP: not_reference 1 sha256:0a0b7d536bfa1c1d
adam.ADAE[7].TRTA: not_reference 1 sha256:478413d8205175dd
adam.ADAE[7].ITTFL: not_reference 1 sha256:e9a7f3438b267215
adam.ADAE[7].AOCCFL: not_reference 1 sha256:8a9493cccba0bf7c
adam.ADAE[7].AOCCSFL: not_reference 1 sha256:f8b9f69db456a9eb
adam.ADAE[7].AOCCPFL: not_reference 1 sha256:f84606aa84a45468
adam.ADSL[1]: cells 52 sha256:6f165c85346de92e
adam.ADSL[6].RANDFL: not_reference 1 sha256:fb68869af9c8263c
adam.ADSL[6].ITTFL: not_reference 1 sha256:fb68869af9c8263c
adam.ADSL[6].DCSREAS: not_reference 1 sha256:7d234eb5a261f86f
adam.ADSL[6].HEIGHTBL: not_reference 1 sha256:b458c1e0c27ef07a
adam.ADSL[6].WEIGHTBL: not_reference 1 sha256:0777a1328d7643d8
adam.ADSL[6].BMIBL: not_reference 1 sha256:6bacc9cae176444b
adam.ADVS[2]: rows 326 sha256:38ba00686e98357f
adam.ADVS[3]: rows 44 sha256:8a432912e6d0e481
adam.ADVS[4].VSSEQ: cells 1931 sha256:e2891201fc09b8ba
adam.ADVS[4].ADT: cells 1931 sha256:8f91e667331272eb
adam.ADVS[4].ADY: cells 1931 sha256:db7c223973d4e32d
adam.ADVS[4].VISIT: cells 1931 sha256:3084465b2fbffb89
adam.ADVS[4].VISITNUM: cells 1931 sha256:d244c51667b83a30
adam.ADVS[8].AVISIT: cells 4310 sha256:9419ce4fdf46f69f
adam.ADVS[8].AVISITN: cells 4310 sha256:90c5a0f9ade1c05f
adam.ADVS[8].ANL01FL: cells 4310 sha256:4b65a14759438c98
adam.ADVS[9]: cells 4320 sha256:d8ff03fce98a6745
adam.ADVS[11].AVISIT: cells 265 sha256:ab7f52ac72407603
adam.ADVS[11].AVISITN: cells 265 sha256:7b5e8189f11fc429
adam.ADVS[12]: cells 3048 sha256:a66eb75a0e59285b
adam.ADVS[13]: cells 1463 sha256:dc8e602b7a33680d
adam.ADVS[16]: cells 31722 sha256:f10c84f44c6e1b62
adam.ADVS[23].ITTFL: not_reference 1 sha256:2a0ece2a7984e7cb
adam.ADVS[23].AVALU: not_reference 1 sha256:15e90f932c74a31b
ADSL built sha256:981f65c0429779fb
ADAE built sha256:8af20790f60e3d23
ADVS built sha256:32226caea3e7e8cd
```

A pin holds our values to those of that build. What the comment of each
pinned entry says they are is the test
`test_our_values_are_those_the_comments_state` of
tests/reproduce/test_reproduce_pharmaverse.py, which the gate runs on its
own build (section "Planted defects"); its function `our_values` on the
saved tables:

```text
$ python facts2.py <worktree> <saved tables>   (calls our_values of the test module)
check: ok True
  11 of 11: ADAE[0]: a start date with a year only: ASTDT, ASTDTF, ASTDY missing, TRTEMFL Y
  52 of 52: ADSL[1]: a screen failure's EOSDT is the date of its disposition event
  2449 of 2449: ADVS[2], [3], [4]: an end-of-treatment record holds VSSEQ's record's ADT, ADY, VISIT, VISITNUM, AVAL, CHG
  4310 of 4310: ADVS[8]: an ambulatory ECG or retrieval visit is its own analysis visit, ANL01FL Y
  23764 of 23764: ADVS[9]: CHG is AVAL - BASE wherever ours has it
  265 of 265: ADVS[11]: a baseline from a screening visit is Baseline (0)
  4511 of 4511: ADVS[12], [13]: ANL01FL Y on the baseline and after the treatment end
  32092 of 32092: ADVS[16]: ASEQ numbers ours 1 to n in each subject (rows)
```

The not_reference entries (the house's own variables) state no value: a
pin alone holds them.

The plants of the reviews' F3, F5 and N10 on these tables, each against
the kit's entries with one dataset of ours changed (and, for F5, the
review's entry added):

```text
$ python saved_check.py <worktree> <saved tables> plants
check: ok True; 0 problems
entries 240: {'catalog_gap': 63, 'form': 4, 'not_in_reference': 14, 'template_rule': 159}; pinned 35
--- D1 BASE follows ASEQ: ok False
    adam.ADVS[D1]: 40 cells of the reference name no other record by ASEQ and USUBJID, PARAMCD: ...
    adam.ADVS[D1]: 40 cells of our build name no other record by ASEQ and USUBJID, PARAMCD: ...
--- D2 SAFFL follows AGEGR1: ok False
    adam.ADSL[D2]: 5 cells of the reference name no other record by AGEGR1 and USUBJID: ...
    adam.ADSL[D2]: 5 cells of our build name no other record by AGEGR1 and USUBJID: ...
--- D2b SAFFL follows AGEGR1 by SEX: ok False
    adam.ADSL[D2]: 5 cells of the reference name several records by AGEGR1 and SEX: ...
    adam.ADSL[D2]: 5 cells of our build name several records by AGEGR1 and SEX: ...
--- AVAL + 0.123 on the 1931 LOV rows: ok False
    adam.ADVS[5]: 1931 cells of our build are not the AVAL of the record their VSSEQ names: ...
--- AVAL + 0.123 on every LOV row: ok False
    adam.ADVS[2]: our values in its 326 rows are not those pinned: sha256:c0de322be3f5f664, pinned sha256:38ba00686e98357f
    adam.ADVS[3]: our values in its 44 rows are not those pinned: sha256:20d3875cc0ed5c5b, pinned sha256:8a432912e6d0e481
    adam.ADVS[5]: 148 cells differ where VSSEQ does not: ...
    adam.ADVS[5]: 2079 cells of our build are not the AVAL of the record their VSSEQ names: ...
--- EOSDT +100 days (screen failures): ok False
    adam.ADSL[1]: our values in its 52 cells are not those pinned: sha256:745045ccf00cff26, pinned sha256:6f165c85346de92e
--- HEIGHTBL as text: ok False
    adam.ADSL[6].HEIGHTBL: our values in its 306 cells are not those pinned: sha256:7c0b3d27d2b31bf6, pinned sha256:b458c1e0c27ef07a
built ADSL digest sha256:981f65c0429779fb text sha256:56337ecd17b9d2ba
--- P12 plant: ok False
    adam.ADVS[7]: 3 cells differ under the map, selected or of a value it names: ...
```

(Keys after the colon are cut here; the lines are the check's.)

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
  lacks (`absent`). A `follows` shows that a cell is a copy of the record
  its cause names, on each side; that the record ours names is the wrong
  one is its cause's entry's claim (here a `cells` with `absent`). The
  kit's entries were written to the data they explain: a new version of
  either package will move counts, and the check then fails until the
  entries are written again.
- Our values in an explained cell are held by a pin, not by a rule: a
  pin says they have not changed since the entry was written. The test of
  section "Our values" holds what each comment says they are, on every
  build of the gate; that what the comments say is the house's intent is
  the comment's claim, not the gate's. A pin writes a number to 12
  significant digits, coarser than the comparison's 1e-10 above 100.
- The variables the template copies (from DM, AE, VS and admiral's ADSL)
  are `not_built`: their values are not compared.
- The gold records of decisions for which the reference has no variable
  (the randomized set, baseline height, weight and BMI) take the house's
  default and are not scored; their variables are `not_in_reference`.

## For the base session

- The three domain points are SME-76 to SME-78 in docs/state/sme-review.md
  (track/base `21dc760`), checked by the base session at `9a44668`.
  kits/pharmaverse-generic/gold/decisions/generic.jsonl and
  standard/BACKLOG.yaml have not changed since (`git diff --stat 9a44668
  HEAD` on both prints nothing).
- PLAN.md changes as approved on 2026-12-08: the row of tier D in section
  6.1, with its Volume cell naming the phmpt.org trials of ADR-043, and the
  three rows of Appendix A. The heading of section 6 still says "three
  tiers" over the table of four (the first review, N2h): one word, left
  for the base session.
- standard/BACKLOG.yaml: 23 records `pv.<slug>` with no issue, as the
  base session answered (question 4): seven for the groups no unit of
  catalog@3 reaches, sixteen for the Generic gaps. They are open for the
  track std; no issue was opened.

## Review

<<REVIEW>>

## For the owner

- The terms of the CDISC pilot sets in pharmaversesdtm (fetched, never
  committed) stay the owner's check (third_party/SOURCES.md).
- The three domain points above, pending SME review.
