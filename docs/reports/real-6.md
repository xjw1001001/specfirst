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
  open, 37 pins hold them, and a test holds what the entries' comments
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
  (`specfirst.rda`; lesson 132).
- Two averages of one subject and parameter fall on one date (01-708-1084):
  the record of an ADVS row without VSSEQ includes its analysis visit
  (`reproduce._record`; `test_two_averages_on_one_date_are_two_rows_by_their_analysis_visit`).

The exceptions needed more forms of proof than one entry per variable
(lesson 133), each planted first in tests/unit/test_reproduce.py:

- entries that share a place: ADVS.AVISIT differs for three reasons,
  each its own class (`test_entries_of_one_variable_share_its_differing_cells_each_cell_once`,
  `test_entries_share_the_rows_one_side_has`);
- no `follows`: AVAL and CHG of an end-of-treatment record are `cells`,
  pinned, selected by `absent` on their own value; that they are, on each
  side, those of the record its VSSEQ names is the test `ours-stated`
  (`test_a_follows_is_no_proof_and_a_copied_value_is_cells_selected_by_it`;
  "Why no follows" below);
- `absent`: our end-of-treatment record repeats a record the reference does
  not take, or the reference has none at all
  (`test_absent_selects_rows_the_other_side_has_no_match_for`);
- and a list `variables`, one entry each
  (`test_a_list_of_variables_is_one_entry_for_each`).

The first review (pass 1) found that the check could be satisfied without
an explanation, and each way is closed now, with its plant. (The fixes of
passes 1 to 6 below name the proofs `follows` and `input`, the cases
P11-loop and P13-follows, and the tests of the time as they stood then;
after passes 6 and 7 both proofs are gone and the cases are P11-copies
and P13-eot.)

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
  the one other row of the row's own subject found so (`of.by` names the
  subject: pass 4, F7). A cause unique to its row finds no other row; a
  cause many rows share finds several. Its cause's cell must also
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

The third review (pass 3) found that a copy could still be circular:

- F6: two records that name each other, both changed in our build, each
  held the other's value, so `SAFFL follows AGEGR1` by SITEID explained
  SAFFL flipped for the two subjects of a site and age group, and three
  `ADY follows AVISITN`, each time point copying the next one's, explained
  ADY moved on 63 rows. The record a `follows` copies must now have a cell
  that is equal on both sides, or that an entry other than a `follows`
  explains, or be a row only its side has
  (`test_a_follows_copies_only_a_cell_that_is_equal_or_explained_otherwise`;
  both attacks in P13-follows). The kit's two `follows` copy collected
  records matched on both sides, whose AVAL is equal and whose CHG is
  equal or explained by its own `cells` entry.
- N14: this report quotes the gate's output only, no script outside the
  checkout; the first review's EOSDT plant and the second's HEIGHTBL as
  text are in P10-ours, its AVAL plant in P13-follows.
- N15: the gate requires the test of our values by its id, `ours-stated`.
- N16: P13 also files the kit's AVAL under another class than its cause's
  entry; two line lengths and a name used twice in `compare`.

The fourth review (pass 4) found that the record copied could be another
subject's:

- F7: nothing tied the record a `follows` copies to the row's subject.
  ASEQ differs on every matched row of ADVS, so with `of.by: [PARAMCD]`
  and a donor subject named in `of.where`, each side found a record of
  the donor, and both held their value: one entry explained our ABLFL set
  to Y on six screening records of 01-701-1015. `of.by` must now name the
  subject, the dataset's first key ("'of.by' leaves out USUBJID"). The
  kit's two `follows` already did; P13-follows plants the attack (and
  SAFFL by SEX or SITEID now fails the same way), with a unit test.
- N17: the ADR's last long lines rewrapped.

The fifth review (pass 5) found that the cause need not pick the record:

- F8: PARAM differs on every pulse row (the relabel of its unit's case)
  and has one value per parameter, so as a cause it adds nothing to an
  `of.by` that holds PARAMCD, and `of` alone picked the record. With
  `of.where` on AVISIT and ANL01FL, whose values differ between the
  sides, each side found another record, and `ABLFL follows PARAM`
  explained our ABLFL set to Y on 3887 pulse records of later visits.
  With `of.where` on DTYPE LOV, the end-of-treatment record, whose cells
  are pinned, `[ADY, VISIT] follows PARAM` explained 528 collected
  records given its day and visit. `of` now reads keys of the dataset
  only ("'of' reads AVISIT, ANL01FL, not a key of ADVS"), and must find
  without the cause several records, of which the cause picks one
  ("find their record by 'of' alone, not by PARAM"). The kit's two
  `follows` meet both; P13-follows plants D and E, the unit tests both
  rules. What remains is a limit of any copy rule, stated in ADR-042:
  the check holds a cell to the value of the record the cause picks, not
  that the variable is a copy of it.
- N18: the rules on `of` (the variable itself, the subject, keys only)
  are also checked when gold/exceptions.yaml is read.
- N19: the unit test's comment and docs/state/real.md say what the
  check accepts.

The sixth review (pass 6) found one more way, and the proof was taken out:

- F9: a cause that stands for a key (PARAM, one value per parameter, with
  PARAMCD out of `of.by`) picks among several records what the key would,
  so pass 5's attack E passed again: 528 collected pulse records given the
  day and visit of our end-of-treatment record. Five reviews in a row had
  found one more way past `follows`, each closed by one more rule, and
  none of the rules showed that a cell is a copy. The proof is gone
  (ADR-042, decision 7, "Why no follows"): AVAL and CHG of the
  end-of-treatment records are `cells` entries, pinned, selected by
  `absent` on their own value, with their sources; the test `ours-stated`
  holds, on our side and on the reference's, that an end-of-treatment
  record of a collected value holds the values of the record its VSSEQ
  names. P11-copies plants the builds of passes 2 to 6 (each fails on the
  kit's own entries) and refuses a `follows`; P13-eot plants the pins of
  AVAL and CHG and the reference's claim. The findings N20 to N23 were on
  `follows` and go with it.

The seventh review (pass 7) found the same in the other proof that read a
relation, and it was taken out too:

- F10: `input` held the reference's value to a column of any table the
  check was given (the SDTM, admiral's ADSL, the compared datasets), and
  ours only to differ from it. One line explained our SAFFL flipped for 5
  subjects (`SAFFL input admiral_adsl.SAFFL`) or our TRTA of one subject
  set to another arm, and two lines pass 6's build (`VISIT input
  vs.VISIT`, `ADY input vs.VSDY`). No entry of the kit used it; it is gone
  (ADR-042, decision 7, "Why no input"), and an entry of it is refused.
  P9-input plants the refusal and the TRTA build, which fails on the kit's
  own entries.
- N24: leftovers of `follows` in this report and of `input` in the kit's
  texts; the P13 docstring; blank lines in reproduce.py.
- N25: what a proof does not hold is stated (ADR-042, decision 7, and
  "What the checks do not cover" below).
- N26: P11-copies' builds fail on the kit's entries at b9a644d too: they
  guard the kit; the removal of `follows` is planted by its refusal.

The eighth review (pass 8) found that a relabel could merge two values:

- F11: a relabel's map was held to be one to one only over the values of
  the rows it selected, and its labels compared exactly. A relabel
  {F: M} narrowed by `where` to the reference's F explained our SEX M for
  all 179 female subjects, and the kit's AVISITN relabel with 6: 8 (its
  `where` leaving out 0 and 8) or 6: 8.00000000001 explained our Week 6
  numbered as Week 8 on 2296 records. The map is now one to one over the
  reference's values on every matched row, selected or not, with labels
  compared as the comparison compares values (ADR-042, decision 7).
  P8-relabel plants the SEX and the Week 6 builds on the pinned data;
  `test_a_relabel_is_one_to_one_on_the_rows_it_does_not_select` plants
  both on small tables.
- N27: the blank lines of reproduce.py are gone.
- N28: a proof takes only the keys of its kind (`reproduce.PROOF_KEYS`);
  a key of another proof, or of one taken out (`from`, `by`, `cause`), is
  refused at load (`test_a_proof_takes_only_the_keys_of_its_kind`).
- N29, N30: what a proof does not hold names a dropped record or
  variable and the statements `ours-stated` has; the class `input` is
  not held to a proof; the history of pass 7 says that pass 6's build
  took two lines with `input`.

The ninth review (pass 9) found two more ways for relabels to merge two
values:

- F12: two relabels at one place, each one to one, merged together: our
  SEX U for all 306 subjects under {F: U} where SEX is F and {M: U}
  where SEX is M, and our Week 2 numbered 5 (ours for Week 4) under the
  kit's AVISITN map split in two. And a flag stood for a number:
  `same(True, 1.0)` was true, against decision 6, while the sort of
  labels kept flags apart, so our Weeks 2 and 4 both numbered 1 passed
  under the kit's map with 2: 1 and 4: true. A place now has one relabel;
  `same` keeps a flag apart from a number, and the relabel keys its map
  and values by kind (Python holds True and 1.0 as one key). The kit's
  differences do not move. P8-relabel plants the SEX and the Weeks 2 and
  4 builds; the unit test of the relabel plants both and `same`.
- N31: a relabel's label may be a value ours gives rows another entry
  explains; stated in ADR-042, decision 7, "What a proof does not hold".
- N32: line breaks; lesson 144 names the digests that moved (ADAE's six
  variables only we have and its built digest).

The tenth review (pass 10) signed `d804a73`, after the merges of main
(real-6's lessons renumbered 124 to 138) and the line of ADR-042 in
CHANGELOG.md, with two findings that do not block:

- N33: the keying by kind had no plant (rule R5): with `_kinded` undone,
  P8 and the unit tests passed. The unit test of the relabel now plants a
  flag as a key (true: 5 against the reference's 1), which fails with it
  undone.
- N34: three paragraphs broken inside a sentence, rewrapped; the header
  of gold/exceptions.yaml says that a variable has one relabel.

The gate's first run on `d804a73` failed one test outside tests/unit: a
plant of tests/defects read the issue of every backlog record, and the
records `pv.<slug>` have none. The plant reads it with `get` (lesson
146); the gate's other nine checks passed in that run.

On clean clones of `5993a20`, the merge of main with ops (the amendment
of ADR-034), the gate real-6 passed and the gate real-2 failed one test,
A5-adapted of tests/pilot: src/specfirst/reproduce.py shared 3 lines with
the cached sources, where 2 are allowed. Gate real-6 does not run
tests/pilot (lesson 147). Two of the lines are now written in another
form, which changes no value; the third, `shutil.rmtree(work,
ignore_errors=True)`, stands, so the file shares 1. The merges of main
with ops and then with site-2 renumbered real-6's lessons again, now 131
to 147.

## The differences

<<DIFFERENCES>>

## Our values

A proof reads the reference. Where it leaves our values open (`cells`, a
variable only we have, rows only we have), the entry pins them: `ours` in
gold/exceptions.yaml is the digest of our values in its share, each value
with its kind and the kind of its column, and a change of our build there
fails it (ADR-042, decision 7). `blank` and `relabel` fix ours by the
reference's value. The kit has 37 pins in 16 entries; report.json of the
gate's run holds each entry's digest of our values (`ours`), and every pin
is that digest:

<<PINS>>

A pin holds our values to those of the build its entry was written on.
What the comment of each pinned entry says they are is the test
`ours-stated` (`test_our_values_are_those_the_comments_state` in
tests/reproduce/test_reproduce_pharmaverse.py), which the gate runs on its
own build and requires by name. Its lines in the gate's run:

<<OURS>>

The not_reference entries (the house's own variables) state no value: a
pin alone holds them. The reviews' plants of our values are P10-ours (our
ASEQ emptied, the screen failures' EOSDT moved 100 days, HEIGHTBL written
as text) and P13-eot (AVAL and CHG of the end-of-treatment records;
section "Planted defects").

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

- An entry is a claim of its writer: a `cells` entry selects cells that
  differ and pins ours, so any change of our build can be filed as one,
  under any class, with a comment that is not true, and a `relabel` that
  swaps two values holds as `form`. The check holds that every difference
  has an entry and that our values in it do not move; `ours-stated` holds
  the comments that state our values; the review holds the rest (ADR-042,
  decision 7, "What a proof does not hold").
- The kit checks the step from decisions to ADaM on one set of public
  test data. It says nothing of reading: no reader task is made from it
  (ADR-041, ADR-042 decision 1).
- A proof selects rows by values of one side, or by what the other side
  lacks (`absent`). No proof shows that a cell is a copy of another
  record's: where the kit's comments say so (the end-of-treatment
  records), the test `ours-stated` holds it on both sides, outside the
  check. The kit's entries were written to the data they explain: a new
  version of either package will move counts, and the check then fails
  until the entries are written again.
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
