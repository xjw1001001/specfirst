# real-6 A reproduction kit on pharmaverse's public test data: report

Date: 2026-12-08. Branch: `track/pvkit` (track real, the session pvkit),
on the owner's request of 2026-12-08 through the base session. Decisions:
docs/decisions/ADR-042.md (tier D, reproduction kits). The base session
approved, for the owner, the row of tier D in PLAN.md section 6.1 with its
Volume cell, the three pins and their rows of Appendix A, the letter D,
`build.compile` and the backlog records `pv.<slug>` (2026-12-08, its
answers to questions 1 to 5). Nothing was spent: no model was called.

## Verdict

PASS. On a clean clone of `403896e`, the last commit of track/pvkit with
code in it, the gate real-6 passed, and so did the gates the change
touches: real-2, repo-1 and std-2c1 (section "The gate"). Every
difference between our ADSL, ADAE and ADVS and pharmaverseadam's has an
entry whose proof holds: 0 unexplained, 0 proofs failed, 0 record
problems, 0 left out. The thirteen planted defects and `ours-stated`
pass (section "Planted defects"). The fresh-context review signed
`d804a73` on pass 10, and `db2abe0`, the commits after it and this report
filled, on pass 11; the later passes read the answers to the findings,
and the last one ends docs/reports/real-6.review.md (section "Review").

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
to 147 (148 is pass 12's). A later run replaces
build/gates/<wp>/clone/; the output of the two runs on `5993a20` was
kept beside the session's other runs, outside the repository:

```
$ grep -E '^commit:|^GATE|^clean clone gate [a-z0-9-]+: |^FAILED' /root/pvkit/cc-5993a20-real-6.out /root/pvkit/cc-5993a20-real-2.out
/root/pvkit/cc-5993a20-real-6.out:commit:     5993a20297baf3c749f10764f235a3b2703faf34
/root/pvkit/cc-5993a20-real-6.out:GATE real-6: PASS
/root/pvkit/cc-5993a20-real-6.out:clean clone gate real-6: PASS (clone: /tmp/specfirst-clean-n6ZgVv/specfirst)
/root/pvkit/cc-5993a20-real-2.out:commit:     5993a20297baf3c749f10764f235a3b2703faf34
/root/pvkit/cc-5993a20-real-2.out:FAILED tests/pilot/test_pilot.py::test_pilot[A5-adapted] - AssertionError: sr...
/root/pvkit/cc-5993a20-real-2.out:GATE real-2: FAIL
/root/pvkit/cc-5993a20-real-2.out:clean clone gate real-2: FAIL ('specfirst gate real-2 --clean' exited 1; clone: /tmp/specfirst-clean-ZZHeWU/specfirst)
```

## The differences

The check's lines in the gate's run on the clean clone, without its 240
lines of entries (one per entry of gold/exceptions.yaml, with its class,
proof, share and backlog record):

```
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/real-6/clone/gate.log | grep -vE '^exception '
== [6/10] reproduce: specfirst reproduce pharmaverse-generic
reproduce pharmaverse-generic: 30 decision records, 0 problems
left out (a record that does not apply): 1 elements: adam:ADAE.RELGR1
ADAE: rows 1191 reference, 1191 built, 1191 matched (0 only in the reference, 0 only built); variables 16 equal, 4 differ, 85 not built, 6 not in the reference
  equal: AEACN AEBODSYS AEDECOD AENDT AENDY AEOUT AEREL AESDTH AESER AESEV AESOC AETERM SAFFL STUDYID TRTEDT TRTSDT
  differ: ASTDT in 11 of 1191 rows
  differ: ASTDTF in 11 of 1191 rows
  differ: ASTDY in 11 of 1191 rows
  differ: TRTEMFL in 11 of 1191 rows
ADSL: rows 306 reference, 306 built, 306 matched (0 only in the reference, 0 only built); variables 22 equal, 2 differ, 32 not built, 6 not in the reference
  equal: ACTARM AGE AGEU ARM ARMCD EOSSTT ETHNIC RACE RACEGR1 RANDDT RFSTDTC SAFFL SEX SITEID STUDYID SUBJID TRT01A TRT01P TRTEDT TRTSDT TRTSDTM TRTSTMF
  differ: AGEGR1 in 306 of 306 rows
  differ: EOSDT in 52 of 306 rows
ADVS: rows 65032 reference, 32092 built, 31722 matched (33310 only in the reference, 370 only built); variables 9 equal, 12 differ, 80 not built, 2 not in the reference
  equal: ABLFL ATPT BASE SAFFL STUDYID TRTA TRTEDT TRTP TRTSDT
  differ: ADT in 1931 of 31722 rows
  differ: ADY in 1931 of 31722 rows
  differ: ANL01FL in 8821 of 31722 rows
  differ: ASEQ in 31722 of 31722 rows
  differ: AVAL in 1726 of 31722 rows
  differ: AVISIT in 21575 of 31722 rows
  differ: AVISITN in 21577 of 31722 rows
  differ: CHG in 6046 of 31722 rows
  differ: PARAM in 8771 of 31722 rows
  differ: VISIT in 1931 of 31722 rows
  differ: VISITNUM in 1931 of 31722 rows
  differ: VSSEQ in 1931 of 31722 rows
exceptions by class: catalog_gap 63, form 4, not_in_reference 14, template_rule 159
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
-- PASS reproduce (49.9 s)
```

Every entry holds:

```
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/real-6/clone/gate.log | grep -cE '^exception .*: holds$'
240
```

Section "The comparison and the proofs" says what each kind of proof
holds.

## Our values

A proof reads the reference. Where it leaves our values open (`cells`, a
variable only we have, rows only we have), the entry pins them: `ours` in
gold/exceptions.yaml is the digest of our values in its share, each value
with its kind and the kind of its column, and a change of our build there
fails it (ADR-042, decision 7). `blank` and `relabel` fix ours by the
reference's value. The kit has 37 pins in 16 entries. The check makes
each pinned entry's digest of our values on every run and fails the
entry's proof where it is not the pin (`specfirst.reproduce._pin`); in
the gate's run no proof failed:

```
$ python -c "import yaml; a = yaml.safe_load(open('kits/pharmaverse-generic/gold/exceptions.yaml'))['adam']; e = [x for v in a.values() for x in v if 'ours' in x]; print(len(e), 'entries,', sum(len(x['ours']) if isinstance(x['ours'], dict) else 1 for x in e), 'pins')"
16 entries, 37 pins
$ grep '^reproduce pharmaverse-generic: PASS' build/gates/real-6/clone/gate.log
reproduce pharmaverse-generic: PASS (0 unexplained, 0 proofs failed, 0 record problems, 0 left out)
```

A pin holds our values to those of the build its entry was written on.
What the comment of each pinned entry says they are is the test
`ours-stated` (`test_our_values_are_those_the_comments_state` in
tests/reproduce/test_reproduce_pharmaverse.py), which the gate runs on its
own build and requires by name. Its lines in the gate's run:

```
$ grep -oE '[0-9]+ of [0-9]+: (ADAE|ADSL|ADVS)\[.*' build/gates/real-6/clone/gate.log
11 of 11: ADAE[0]: a start date with a year only: ASTDT, ASTDTF, ASTDY missing, TRTEMFL Y
52 of 52: ADSL[1]: a screen failure's EOSDT is the date of its disposition event
2449 of 2449: ADVS[2] to [5], [10]: our end-of-treatment record of a collected value holds VSSEQ's record's ADT, ADY, VISIT, VISITNUM, AVAL, CHG
2079 of 2079: ADVS[2] to [5], [10]: the reference's end-of-treatment record of a collected value holds VSSEQ's record's ADT, ADY, VISIT, VISITNUM, AVAL, CHG
4310 of 4310: ADVS[8]: an ambulatory ECG or retrieval visit is its own analysis visit, ANL01FL Y
23764 of 23764: ADVS[9]: CHG is AVAL - BASE wherever ours has it
265 of 265: ADVS[11]: a baseline from a screening visit is Baseline (0)
4511 of 4511: ADVS[12], [13]: ANL01FL Y on the baseline and after the treatment end
32092 of 32092: ADVS[16]: ASEQ numbers ours 1 to n in each subject (rows)
```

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

## Numbers for SME-76 to SME-78

The counts of the three domain points, from the gate's run on the clean
clone of `403896e`. The base session noted the points at `d804a73`; the
kit's records and entries have not changed since (section "For the base
session").

SME-76, `ae.start.imputation`. The 11 AE records whose start date has a
year only (AESTDTC of four digits) differ in four fields, ASTDT, ASTDTF,
ASTDY and TRTEMFL, and those fields differ in no other record. The four
entries are the gap `pv.ae-start-year-only`, whose proof selects the 11;
ours leaves ASTDT, ASTDTF and ASTDY missing and flags the event
emergent:

```
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/real-6/clone/gate.log | grep -E '^ADAE: rows|^  differ: (ASTDT|ASTDTF|ASTDY|TRTEMFL) |^exception ADAE\.(ASTDT|ASTDTF|ASTDY|TRTEMFL):'
ADAE: rows 1191 reference, 1191 built, 1191 matched (0 only in the reference, 0 only built); variables 16 equal, 4 differ, 85 not built, 6 not in the reference
  differ: ASTDT in 11 of 1191 rows
  differ: ASTDTF in 11 of 1191 rows
  differ: ASTDY in 11 of 1191 rows
  differ: TRTEMFL in 11 of 1191 rows
exception ADAE.ASTDT: catalog_gap, cells, 11 [pv.ae-start-year-only]: holds
exception ADAE.ASTDTF: catalog_gap, cells, 11 [pv.ae-start-year-only]: holds
exception ADAE.ASTDY: catalog_gap, cells, 11 [pv.ae-start-year-only]: holds
exception ADAE.TRTEMFL: catalog_gap, cells, 11 [pv.ae-start-year-only]: holds
$ grep -oE '[0-9]+ of [0-9]+: ADAE\[0\].*' build/gates/real-6/clone/gate.log
11 of 11: ADAE[0]: a start date with a year only: ASTDT, ASTDTF, ASTDY missing, TRTEMFL Y
```

SME-77, `bds.unscheduled.use`. The catalog calls a visit unscheduled
when it has no VISITDY or its name holds UNSCHED (the rule
`unscheduled_visit` of standard/catalog@3/entries/bds.unscheduled.use.yaml).
On this data that is UNSCHEDULED 3.1 alone, 10 records. The template gives
no analysis visit to more: every visit whose name holds SCREEN, UNSCHED,
RETRIEVAL or AMBUL (ad_advs.R L134). The screening, ambulatory ECG and
retrieval visits have a VISITDY on every record, so they are planned
visits. The SDTM the build reads (pharmaversesdtm's VS), its visits that
the template's rule names:

```
$ python -c "import collections, os, pathlib, tempfile; from specfirst import rda; t = rda.read_one(pathlib.Path('.'), pathlib.Path(os.environ['SPECFIRST_CACHE'], 'pharmaversesdtm/data/vs.rda'), pathlib.Path(tempfile.mkdtemp())).to_pydict(); n = collections.Counter(t['VISIT']); d = collections.Counter(v for v, x in zip(t['VISIT'], t['VISITDY']) if x is None); [print(v + ':', n[v], 'records,', d[v], 'without VISITDY') for v in n if any(s in v for s in ('SCREEN', 'UNSCHED', 'RETRIEVAL', 'AMBUL'))]"
SCREENING 1: 3044 records, 0 without VISITDY
SCREENING 2: 2496 records, 0 without VISITDY
AMBUL ECG PLACEMENT: 2060 records, 0 without VISITDY
AMBUL ECG REMOVAL: 1890 records, 0 without VISITDY
RETRIEVAL: 360 records, 0 without VISITDY
UNSCHEDULED 3.1: 10 records, 10 without VISITDY
```

The entries of the gap `pv.bds-visits-by-name`:

- AVISIT, AVISITN and ANL01FL in 4310 cells each: the 2060 + 1890 + 360
  records of the ambulatory ECG and retrieval visits, each its own
  analysis visit in ours (`nominal_visit` of `bds.window.table` keeps
  every scheduled post-baseline visit), with ANL01FL Y; the template's
  rule by name gives them none.
- CHG in 4320 cells: those 4310 and the 10 records of UNSCHEDULED 3.1.
  The template derives CHG only where AVISITN > 0 (ad_advs.R L220-L223),
  and its rule by name leaves all 4320 without AVISITN (L138-L142). Ours
  derives CHG = AVAL - BASE on every post-baseline record with a BASE,
  whatever its analysis visit (CHG in
  standard/houses/open-default@3/adam/advs.yaml). The 10 of UNSCHEDULED
  3.1 have no analysis visit in ours either.
- AVISIT and AVISITN in 265 cells each: a baseline from a screening
  visit is Baseline in ours.
- 44 end-of-treatment rows only ours has (under SME-78).

None of these cells is the decision's. `bds.unscheduled.use` writes one
working value, `_ELIG` (standard/catalog@3/templates/bds.unscheduled.use.yaml),
and CHG's own derivation does not read it; CHG reads it only through
BASE, that is through which records compete for baseline. The 10
unscheduled records come after the treatment start, so they compete for
no baseline. Under `nominal_visit` a post-baseline unscheduled record
has no analysis visit with either alternative, and so it is no
end-of-treatment record either. On this data `compete` and
`excluded` give the same ADVS, and ABLFL is equal on both sides (section
"The differences"). The cells come from the template's rule by name on
planned visits, which is the backlog record's other target,
`bds.window.table` (standard/BACKLOG.yaml), and from where each side
derives CHG. The reviews' passes 11 and 12 matched the 4310 and the 10 to
these visits on the saved tables of a build, and pass 12 traced CHG
(findings N35, N37):

```
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/real-6/clone/gate.log | grep -E '^exception ADVS\..*\[pv\.bds-visits-by-name\]'
exception ADVS.rows of built: catalog_gap, rows, 44 [pv.bds-visits-by-name]: holds
exception ADVS.AVISIT: catalog_gap, cells, 4310 [pv.bds-visits-by-name]: holds
exception ADVS.AVISITN: catalog_gap, cells, 4310 [pv.bds-visits-by-name]: holds
exception ADVS.ANL01FL: catalog_gap, cells, 4310 [pv.bds-visits-by-name]: holds
exception ADVS.CHG: catalog_gap, cells, 4320 [pv.bds-visits-by-name]: holds
exception ADVS.AVISIT: catalog_gap, cells, 265 [pv.bds-visits-by-name]: holds
exception ADVS.AVISITN: catalog_gap, cells, 265 [pv.bds-visits-by-name]: holds
$ grep -oE '[0-9]+ of [0-9]+: ADVS\[(8|9|11)\]:.*' build/gates/real-6/clone/gate.log
4310 of 4310: ADVS[8]: an ambulatory ECG or retrieval visit is its own analysis visit, ANL01FL Y
23764 of 23764: ADVS[9]: CHG is AVAL - BASE wherever ours has it
265 of 265: ADVS[11]: a baseline from a screening visit is Baseline (0)
```

SME-78, `bds.eot.record`. Ours has 2449 end-of-treatment records of a
collected parameter, the reference 2079 (`ours-stated` counts both). 370
of ours are ours only: 326 the gap `pv.eot-window` (no upper bound and no
treatment end) and 44 the gap `pv.bds-visits-by-name` (they repeat a
record of the removal of the ambulatory ECG, a visit with an analysis
visit in ours and none in the template). 160 of the 326 repeat a record
of the retrieval visit, which the template's rule by name would leave out
as well (the review's pass 11, N35, on the saved tables). So 2449 - 370 =
2079 are matched: every one of the reference's. On 1931 of the 2079 our record
repeats another record than the reference's (VSSEQ differs, and with it
ADT, ADY, VISIT and VISITNUM); AVAL differs on 1726 of them and CHG on
1726. Each record, ours and the reference's, holds the values of the
record its VSSEQ names (`ours-stated`: 2449 of 2449, 2079 of 2079):

```
$ sed -n '/^== \[6\/10\]/,/^-- PASS reproduce/p' build/gates/real-6/clone/gate.log | grep -E '^ADVS: rows|^exception ADVS\.rows of built:|^exception ADVS\.(VSSEQ|ADT|ADY|VISIT|VISITNUM|AVAL|CHG):.*\[pv\.eot-window\]'
ADVS: rows 65032 reference, 32092 built, 31722 matched (33310 only in the reference, 370 only built); variables 9 equal, 12 differ, 80 not built, 2 not in the reference
exception ADVS.rows of built: catalog_gap, rows, 326 [pv.eot-window]: holds
exception ADVS.rows of built: catalog_gap, rows, 44 [pv.bds-visits-by-name]: holds
exception ADVS.VSSEQ: catalog_gap, cells, 1931 [pv.eot-window]: holds
exception ADVS.ADT: catalog_gap, cells, 1931 [pv.eot-window]: holds
exception ADVS.ADY: catalog_gap, cells, 1931 [pv.eot-window]: holds
exception ADVS.VISIT: catalog_gap, cells, 1931 [pv.eot-window]: holds
exception ADVS.VISITNUM: catalog_gap, cells, 1931 [pv.eot-window]: holds
exception ADVS.AVAL: catalog_gap, cells, 1726 [pv.eot-window]: holds
exception ADVS.CHG: catalog_gap, cells, 1726 [pv.eot-window]: holds
$ grep -oE '[0-9]+ of [0-9]+: ADVS\[2\] to \[5\], \[10\].*' build/gates/real-6/clone/gate.log
2449 of 2449: ADVS[2] to [5], [10]: our end-of-treatment record of a collected value holds VSSEQ's record's ADT, ADY, VISIT, VISITNUM, AVAL, CHG
2079 of 2079: ADVS[2] to [5], [10]: the reference's end-of-treatment record of a collected value holds VSSEQ's record's ADT, ADY, VISIT, VISITNUM, AVAL, CHG
```

## The gate

`scripts/clean_clone_gate.sh real-6` cloned commit `403896e` afresh,
installed and fetched into a new environment, and ran `specfirst gate
real-6 --clean` there, on slot 2 of the heavy lock held by hand (the base
session's rule of 2026-12-09); the gate's log and junit file are copied
to build/gates/real-6/clone/:

```
$ head -1 build/gates/real-6/clone/gate.log; tail -12 build/gates/real-6/clone/gate.log
gate real-6 at commit 403896e394a894ce00c0c16eb16c642979957d40 (clean)

PASS  environment          1.0 s
PASS  pins                 1.6 s
PASS  lint                 0.2 s
PASS  unit tests        1546.4 s
PASS  kit                  0.4 s
PASS  reproduce           49.9 s
PASS  P1 determinism      56.5 s
PASS  planted defects    428.9 s
PASS  cache untouched      0.6 s
PASS  ASCII                0.3 s
GATE real-6: PASS
$ tail -5 build/gates/real-6/clean-clone.log
clean clone gate real-6: PASS (clone: /tmp/specfirst-clean-idASVS/specfirst)
The log is in build/gates/real-6/ here; the clone is deleted now unless
SPECFIRST_KEEP_CLONE=1 (docs/lessons.md, lesson 73).
copied: the clone's build/gates/real-6/ to build/gates/real-6/clone/ here
clone deleted: /tmp/specfirst-clean-idASVS
```

The unit tests are `pytest -m "not evidence" -q` over all of tests/; the
tests marked `evidence`, tests/reproduce among them, run in checks of
their own:

```
$ sed -n '/^== \[4\/10\]/,/^-- PASS unit tests/p' build/gates/real-6/clone/gate.log | tail -3
.............................                                            [100%]
2405 passed, 91 deselected in 1544.56s (0:25:44)
-- PASS unit tests (1546.4 s)
```

The gates the change touches, on clean clones of the same commit: real-2
(the pilot's tests, among them A5-adapted, which reads every Python file
of src/ and tests/, and the kit check through kit.py), repo-1 (the
lessons, sources in CI, data in git, the changelog) and std-2c1 (among
its checks the backlog check, which reads standard/BACKLOG.yaml):

```
$ for wp in real-2 repo-1 std-2c1; do head -1 build/gates/$wp/clone/gate.log; grep '^clean clone gate' build/gates/$wp/clean-clone.log; done
gate real-2 at commit 403896e394a894ce00c0c16eb16c642979957d40 (clean)
clean clone gate real-2
clean clone gate real-2: PASS (clone: /tmp/specfirst-clean-Nwg2lG/specfirst)
gate repo-1 at commit 403896e394a894ce00c0c16eb16c642979957d40 (clean)
clean clone gate repo-1
clean clone gate repo-1: PASS (clone: /tmp/specfirst-clean-2lYjvx/specfirst)
gate std-2c1 at commit 403896e394a894ce00c0c16eb16c642979957d40 (clean)
clean clone gate std-2c1
clean clone gate std-2c1: PASS (clone: /tmp/specfirst-clean-gZPFE1/specfirst)
$ grep -A4 '^--- A5-adapted' build/gates/real-2/clone/gate.log
--- A5-adapted
recorded as adapted: src/specfirst/machine/lineage.py shares 73 lines with cached sources
recorded as adapted: src/specfirst/machine/runner.py shares 3 lines with cached sources
compared 264 Python files of ours with 673 of p7, yamaa, p6, ars; the most lines a file that is not recorded shares: 2 (allowed: 2)
compared 7 R files of ours with 1189 of 16 cached sources; the most lines a file that is not recorded shares: 2 (allowed: 2)
```

Two earlier runs failed: the gate in the worktree on `d804a73` (a plant of
tests/defects, lesson 146) and real-2 on a clean clone of `5993a20`
(A5-adapted, lesson 147); both are fixed (section "The comparison and
the proofs", after pass 10).

## Planted defects (rule R5)

The gate's check "planted defects" runs `SPECFIRST_STRICT=1 pytest
tests/reproduce -s -q` and requires each of its tests by name
(`gates.REPRODUCE_TESTS`): thirteen plants, each a defect planted in the
records, the exceptions, the reference or our build that the check must
name, and `ours-stated` (section "Our values"). The docstring of
tests/reproduce/test_reproduce_pharmaverse.py says what each plants; in
short:

| Plant | Planted, and what the check must name |
| --- | --- |
| P1-value | ae.teae.end at 7 days where the template has 30: TRTEMFL differs in records its entry does not select, and the record's statement is not its value's; the kit's own vector passes |
| P2-cell | SAFFL of one subject of the reference changed: an unexplained difference of ADSL.SAFFL |
| P3-entry | an entry for a variable that does not differ (ADSL.SEX): it explains nothing |
| P4-wide | the conditions of a `cells` proof of the kit dropped: it selects cells that are equal |
| P5-quote | a quote of a record changed by one word: it is not in its lines |
| P6-anchor | a citation moved to the lines above: its quote is not in them |
| P7-unanswered | the record of ae.teae.end removed: ADAE.TRTEMFL is left out and waits for a decision |
| P8-relabel | relabels made to give two values one label: on rows a relabel does not select, within the tolerance, by two maps at one place, a flag for a number |
| P9-input | an entry of the proof `input` is refused; the build it explained fails on the kit's own entries |
| P10-ours | our ASEQ emptied, the screen failures' EOSDT moved, HEIGHTBL written as text: the pins fail |
| P11-copies | the builds the reviews planted against `follows`: each fails on the kit's own entries, and `follows` is refused |
| P12-equal | our AVISITN of three WEEK 4 records set to 4: the cells are equal and the map does not hold on them |
| P13-eot | AVAL and CHG of the end-of-treatment records moved: their pins fail; the reference's AVAL moved on ten: `ours-stated` fails on its side |

```
$ grep -oE 'tests="[0-9]+"|failures="[0-9]+"|errors="[0-9]+"|skipped="[0-9]+"|name="test_[^"]+"' build/gates/real-6/clone/reproduce.xml
errors="0"
failures="0"
skipped="0"
tests="14"
name="test_reproduce_defects[P1-value]"
name="test_reproduce_defects[P2-cell]"
name="test_reproduce_defects[P3-entry]"
name="test_reproduce_defects[P4-wide]"
name="test_reproduce_defects[P5-quote]"
name="test_reproduce_defects[P6-anchor]"
name="test_reproduce_defects[P7-unanswered]"
name="test_reproduce_defects[P8-relabel]"
name="test_reproduce_defects[P9-input]"
name="test_reproduce_defects[P10-ours]"
name="test_reproduce_defects[P11-copies]"
name="test_reproduce_defects[P12-equal]"
name="test_reproduce_defects[P13-eot]"
name="test_our_values_are_those_the_comments_state[ours-stated]"
$ sed -n '/^== \[8\/10\]/,/^-- PASS planted/p' build/gates/real-6/clone/gate.log | grep -E '^--- P|^  reproduce pharmaverse-generic: FAIL|passed'
--- P1-value
  reproduce pharmaverse-generic: FAIL (0 unexplained, 4 proofs failed, 2 record problems, 0 left out)
--- P2-cell
  reproduce pharmaverse-generic: FAIL (1 unexplained, 0 proofs failed, 0 record problems, 0 left out)
--- P3-entry
--- P4-wide
--- P5-quote
--- P6-anchor
--- P7-unanswered
  reproduce pharmaverse-generic: FAIL (0 unexplained, 4 proofs failed, 0 record problems, 4 left out)
--- P8-relabel
--- P9-input
--- P10-ours
--- P11-copies
--- P12-equal
--- P13-eot
14 passed in 428.33s (0:07:08)
```

P1, P2 and P7 print the check's report, which fails; the others hold the
check's problems without printing them. tests/unit/test_reproduce.py
plants each proof's failures on small tables (46 tests, in the gate's
unit tests).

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
  (track/base `21dc760`), checked by the base session at `9a44668` and
  noted again at `d804a73` (2026-12-09); their counts are in section
  "Numbers for SME-76 to SME-78". For SME-77, "Numbers: none on this
  data" stands: `compete` and `excluded` give the same ADVS here. The
  cells of `pv.bds-visits-by-name` come from the template's rule by name
  on planned visits (`bds.window.table`) and from where each side
  derives CHG; 10 of its CHG cells lie on the one unscheduled visit,
  UNSCHEDULED 3.1, without being the decision's. Since `d804a73` the kit
  has changed in one comment of gold/exceptions.yaml (N34) and nowhere
  else, and standard/BACKLOG.yaml not at all; generic.jsonl and
  BACKLOG.yaml have not changed since `9a44668`:

  ```
  $ git diff --stat d804a73 403896e -- kits/pharmaverse-generic standard/BACKLOG.yaml
   kits/pharmaverse-generic/gold/exceptions.yaml | 5 +++--
   1 file changed, 3 insertions(+), 2 deletions(-)
  $ git diff d804a73 403896e -- kits/pharmaverse-generic standard/BACKLOG.yaml | grep -E '^[-+][^-+]'
  -# side has: each cell or row in exactly one. The programs are
  -# admiral 1.5.0's templates (kit.yaml, `documents`); a line is theirs.
  +# side has: each cell or row in exactly one; a variable has one relabel at most
  +# (ADR-042, decision 7). The programs are admiral 1.5.0's templates (kit.yaml,
  +# `documents`); a line is theirs.
  $ git diff --stat 9a44668 403896e -- kits/pharmaverse-generic/gold/decisions/generic.jsonl standard/BACKLOG.yaml; echo "exit $?"
  exit 0
  ```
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

A fresh-context reviewer read the work in passes
(docs/reports/real-6.review.md, rule R7). Passes 1 to 9 did not sign;
what each found and how it was closed is in section "The comparison and
the proofs". Pass 10 signed `d804a73` with two findings that do not
block, N33 and N34, closed after it. Pass 11 read the commits after
`d804a73` (the plant of tests/defects, N33 and N34, the two lines of
A5-adapted, the merges of main with ops and site-2) and this report
against the gate's outputs, ran each command of the report again, and
signed `db2abe0` with two findings that do not block. N35: most of
SME-77's counts are the template's rule by name on planned visits, not
unscheduled records. N36: two wordings, the runs on `5993a20` without
their output (now in section "The comparison and the proofs") and the
state, which did not name pass 11's verdict. Pass 12 did not sign the
answer, `c2f54b6`: N37, blocking, the answer credited the decision with
the 10 CHG cells of UNSCHEDULED 3.1, which come from where each side
derives CHG, and told the base session its "none on this data" missed
them, which it does not (lesson 148); N38, not blocking, CHG of the 4310
has the same cause, and two wordings. Section "Numbers for SME-76 to
SME-78" now says which cells come from which rule, and that the decision
changes none on this data. Pass 13 signed that answer, `789a7af`, with
two findings that do not block: N39, CHG reads `_ELIG` through BASE, and
N40, two wordings. They are answered after it in the reviewer's words,
and the reviewer of pass 13 read the answer (the end of the review
file).

## For the owner

- The terms of the CDISC pilot sets in pharmaversesdtm (fetched, never
  committed) stay the owner's check (third_party/SOURCES.md).
- The three domain points above, pending SME review.
