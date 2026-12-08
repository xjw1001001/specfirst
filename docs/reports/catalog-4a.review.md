# catalog-4a: review (rule R7)

- Package: catalog-4 (issues #35, #36, #34 and #42; ADR-029, ADR-030,
  the amendment of catalog-4 to ADR-003), its first part catalog-4a,
  track catalog4
- Commits reviewed: `ba054f6` (the part) against `f7eb999`, the track
  before catalog-4a (`git diff --shortstat f7eb999 ba054f6`: 57 files
  changed, 4299 insertions, 117 deletions), and `e26bf70` (the review
  list's counts, the report, the state, lessons 99 to 104, now 107 to 112) against the
  merge `ab9c58a` (`git diff --shortstat ab9c58a e26bf70`: 5 files
  changed, 348 insertions, 12 deletions). `ab9c58a` merges main (ops-1,
  ADR-034) and is not reviewed here, except CLAUDE.md.
- Reviewer: a fresh context
- Date: 2026-12-08

## What I checked and how

- Read CLAUDE.md, ADR-029 and ADR-030 in full, the amendment of
  catalog-4 at the end of ADR-003, the diff of PLAN.md sections 4.3, 4.4,
  5.1 and 5.2, the report docs/reports/catalog-4a.md at `e26bf70`, the
  section "catalog-4 (track catalog4)" of docs/state/std.md, lessons 99
  to 104 (now 107 to 112), and the issues #34, #35, #36 and #42 (`gh issue view <n> --repo
  xjw1001001/specfirst`). The worktree holds uncommitted work of the
  author (docs/reports/catalog-4a.md modified; src/specfirst/compile/
  unconfirmed.py and tests/unit/test_unconfirmed.py untracked): every file
  read below was read at `e26bf70` with `git show`, not from the worktree.
- Frozen versions and schemas. `git diff --stat f7eb999 e26bf70 --
  standard/catalog@1 standard/catalog@2 standard/catalog@3
  standard/houses/open-default@1 standard/houses/open-default@2
  standard/houses/open-default@3` prints nothing. `git diff --name-status
  f7eb999 e26bf70 -- standard/schemas/` prints six lines, all `A`: the
  three schemas and their three example files. Outside the two draft
  folders and the schemas only standard/BACKLOG.yaml and
  standard/versions.yaml change; no file under kits/, skills/ or
  src/specfirst/harness/ changes. Every `$id` follows
  `schemas.schema_id` (`specfirst:schemas/2/decision-record`,
  `.../2/catalog-entry`, `.../1/house-defaults`). `git diff --no-index`
  of v1 against v2 of the record schema shows only the title, the
  description and the optional `review` ($defs `review`: `state` enum,
  `by` pattern, `point` pattern, `additionalProperties: false`); v1
  against v2 of the entry schema only the optional `ambiguous` and its
  $defs `ambiguous` and `reading`. The example files have 6/8, 2/5 and
  3/7 valid/invalid cases.
- Question 1, the content against ADR-029 decisions 2 to 7, read entry
  by entry in `git diff f7eb999 ba054f6 -- standard/`: the roles (five,
  each with a line), the record schema named in versions.yaml, the entry
  and defaults schemas named in catalog.yaml and house.yaml; the four
  provisional marks and the provisional rule, and nothing else marked
  (the review list below lists exactly these five); the entry
  `pop.adsl.subjects` (question, `applies_when`, the four statements word
  for word as the ADR's table, the sources of the table, the definitions
  as amended); the probes; the house default; the row templates; the
  layer without ARMNRS; ARMNRS in the tiny DM; the fixed rule
  `randomized_subject` in three spellings; `min_percent_overall` (the
  statement word for word, the definition, cardinal's template as source);
  the ambiguous item with three readings, the third without an
  alternative; the probe text; `pooled` in layout v0; the design rule,
  the two definitions word for word, the definitions of both
  alternatives of `tfl.columns.arms`. Every other change of the two
  folders is what those decisions need (sources.yaml: cardinal, tern, the
  admiral line; the reading notes; STANDARD.md, rendered; the change log
  of house.yaml; a conformance line). The fourth addition of catalog-4a
  (ADAE and ADVS on the subjects of ADSL) is in the ADR's text; its
  approval is F6.
- The public sources, light and outside the lock:
  `specfirst catalog --sources --catalog catalog@4 --house
  open-default@4` printed "46 entries, 0 without a public source", "116
  citations: 61 to pinned sources, checked on the fetch cache (46 with a
  text that must stand in the file); 55 to published documents, judged
  and not checked by script", "public sources: 0 problems": the `find`
  of cardinal's `inst/templates/fda-table_15.R` and of Pilot 7's
  `adsl_v1.yaml` stand in the pinned files. tern, ICH E3, ICH E9, SDTMIG
  and ADaMIG are cited documents; what they are said to hold matches what
  I know of them (tern's `has_fraction_in_any_col`, `has_fraction_in_cols`
  and `has_fractions_difference` in R/prune_occurrences.R; admiral's
  ad_adsl.R starts from `dm` and derives a screen failure date; E3 10.1
  and E9 5.2.1 and 6.3 as cited); they stay pending SME review.
- Question 3, which subjects ADSL holds. I worked each rule out by hand
  on the tiny study with S5 to S10 (tests/unit/test_catalog4_on_tiny.py,
  `more_subjects`), from the template conditions
  (`_SCRNFAILDM <> 'Y' AND (_ADSLSFSEQ IS NULL OR RANDFL = 'Y')`;
  `_ADSLEVSEQ IS NOT NULL OR _ADSLEXSEQ IS NOT NULL` with DSCAT
  DISPOSITION EVENT; `RANDFL = 'Y' OR _ADSLEXSEQ IS NOT NULL`) and the
  parent's RANDFL (the study has RANDOMIZED records, so S1, S7, S8 and
  S10 are Y and every other subject N): all_dm S1 to S10;
  exclude_screen_failures all but S5 and S9; disposition_or_dosed all but
  S3, S6 and S10; randomized_or_dosed all but S3, S5, S6 and S9. That is
  the test's `HELD` and the report's table. The two probes: by hand,
  `screen_failure_never_dosed` separates (all_dm, exclude), (all_dm,
  randomized), (exclude, disposition), (disposition, randomized), and
  `subject_without_disposition_or_dose` the other two and two of those;
  together all six pairs, as probes.yaml says. The layer: house.yaml
  `without: {DM.ARMNRS: adam/adsl-without-armnrs.yaml}` goes through the
  existing `compiler.without_layers` (included only when the compile
  knows the SDTM's columns and DM lacks ARMNRS); the test builds with
  `known=True` with and without ARMNRS and finds the layer in the
  compiled entry spec only without it. The row filters of ADAE
  (`events`, base AE) and ADVS (`collected`) on `_ADSLSUBJ IS NOT NULL`,
  a working column `ADSL.USUBJID`; the end-of-treatment row of ADVS
  needs TRTSDT, which only ADSL gives; the default `bds.eot.record`
  (`last_on_treatment_value`) adds a `collected` row template without a
  filter, and the test of the later datasets passes with it, so the row
  templates merge by key and keep the parent's filter.
- Question 4, RANDFL. `git grep -n -i "scrnfail\|notassgn" e26bf70 --
  standard/catalog@4 standard/houses/open-default@4`: the term of
  catalog.yaml, the fixed rule of pop.randomized.rule, the conformance
  line of house.yaml, STANDARD.md (rendered) and the RANDFL condition of
  adsl.yaml all name the three spellings of each code; the layer names
  the three of SCRNFAIL; migration.yaml has three lines (both
  alternatives and the term) for `i36.randfl-case`, which is accepted for
  `catalog@4`. Version 3 is untouched (above).
- Question 5, the pooled threshold. layout.py: the keys of `threshold`
  are `{part, at_least}` or those and `pooled`, and `pooled` is exactly
  `{analysis, operation}`, both non-empty strings; `_terms_problems`
  holds the analysis to the event, the operation to its method and its
  split to the column grouping alone. grid.py `kept`: without `pooled`
  the code is the old expression over the same list of groups (EXTRA and
  TOTAL left out); with it, sums of `Fraction(repr(float(count)))` and
  the comparison `100 * have >= Fraction(repr(at_least)) * subjects`,
  with `subjects > 0`: exact for whole counts and for a threshold written
  with up to 15 significant digits. `result` already returns 0.0 where
  the ARD has no row. No layout of open-default@1 to @3 and no file of
  kits/cdiscpilot01/gold/layout has `pooled` (`git grep -n -A3
  threshold e26bf70 -- kits/cdiscpilot01/gold/layout
  standard/houses/open-default@3/layout` finds only the @3 template,
  without it), and no other module reads a threshold (`git grep -n
  threshold e26bf70 -- src/specfirst/gen src/specfirst/score
  src/specfirst/edit src/specfirst/machine`, grid.py and layout.py left
  out, prints nothing). The gate check "ARS schema" runs
  `layout_problems` on every compiled variant, so the house layout with
  `min_percent_overall` is checked there.
- Question 6, read line by line: records.py (`split`, `review_state`,
  `default_review`, `review_problems`, `problems`), house.py
  (`defaults_schema`, `provisional_rules`, `case_of`, `provisional`,
  `_review`, `_document`, `_provisional_line`), standard_form.py
  (`ask_statement`, `asked`, `parse_full`, `parse_asked`,
  `decision_record`), checks.py (roles, `ambiguous_problems`, the sources
  of readings, the reading note's section, `ask_problems`, the review of
  default records, `provisional_rule_problems`), reviewlist.py, catalog.py,
  versions.py, schemas.py, cli.py, gates.py (`_catalog4`), tiny.py,
  arstext.py. For versions 0 to 3: every new branch is gated on the
  record schema (`split`, `REVIEWED`), the defaults schema, `roles`,
  `ambiguous`, `design_rule` or `provisional_rules`, none of which a
  version 0 to 3 has; `parse_full` is `parse_asked` with an empty list of
  asks; `decision_record` takes the same path for v0 and v1; the house
  document of @3 is held byte-equal by a test. Two changes reach every
  version and change no output: "Provisional: " joins NOTE_PREFIXES, and
  the tiny DM gains an all-null ARMNRS (F10).
  `git show e26bf70:kits/cdiscpilot01/kit.yaml` has `standard: {catalog:
  catalog@3, house: open-default@3}` and `build: decisions:` (two files),
  the fields `kit_items` reads.
  The other readers of `record_schema` still compare with version 1 only
  (F5).
- Question 7, the migration and the backlog. `migration.meanings` hashes
  question, applies_when, notes, fixed rules, statement, definition,
  slots and fragment: the test's sets (5 added, 4 changed, 1 unit, 1
  term) are what the content changes, and each line names a record
  accepted for `catalog@4`. `backlog.problems` already refuses an
  accepted record for a frozen version; the new assertion of
  test_versions.py (every accepted record names a draft version) is the
  same rule and right. The statuses: F4.
- Question 2, the tests, read in full (test_catalog4.py,
  test_catalog4_on_tiny.py, test_layout_catalog4.py, test_reviewlist.py,
  and the changes of test_schemas.py, test_versions.py, test_gates.py).
  For each check of the part I looked for its plant: roles, reviews,
  provisional defaults and rules, ambiguous wording, the reading note, the
  sentence that asks, the probe gap, the migration line, the review list's
  points, the keys and names of `pooled`, the exact comparison (removing
  `subjects > 0` or reading `at_least` as the binary float fails
  `test_columns_without_subjects_show_no_term` or the 1.1-percent case;
  `1.1 * 3000 > 3300` holds in Python, the test asserts it), the RANDFL
  case (before the fix S5's `Scrnfail` is not in the list, so RANDFL was
  Y), and the row filters of ADAE and ADVS (without them S3's event is in
  ADAE under disposition_or_dosed and S5's vital sign in ADVS under
  exclude_screen_failures). Findings F1, F2 and F8.
- The review list, light and outside the lock: `specfirst status
  --review` printed the five items (4 provisional defaults, 1 provisional
  rule, 0 records), each with "Where", "Stated", "State", "Decides",
  "Reason" and (for the defaults) "Sources", then "review list: items
  from the data 5 (provisional defaults 4, provisional rules 1, records
  nobody confirmed 0); with a point of docs/state/sme-review.md: 0", the
  five "no number yet" lines, "review list: 0 problems", exit 0. The
  points the report plans: `git show
  a83a058:docs/state/sme-review.md` (on track/base) has "#### SME-64
  `pop.adsl.subjects`: the house default all_dm, provisional" and
  "#### SME-74 Provisional defaults and who decides: `pop.safety.rule`,
  `tfl.ae.summary.rows`, `adae.population-flags`", so the planned points
  will pass the check's heading test.
- `ruff check` of the changed modules and the four new test files: "All
  checks passed!".
- CLAUDE.md after the merge: `git diff ba054f6 ab9c58a -- CLAUDE.md`
  adds only main's lines (make hooks, the heavy lock of `gate`, pushcheck,
  lesson 98), and `git diff e432f91 ab9c58a -- CLAUDE.md` adds only
  catalog-4a's (`specfirst gate catalog-4a`, the paragraph on the draft
  version 4): both sides kept.
- Not run: the targeted tests and the builds. I queued one hold of the
  heavy lock for a scratch comparison (the base build of `catalog@3` and
  `catalog@4` on the tiny study, with the SDTM's columns unknown and
  known, and a variant like the pilot: arm code `Scrnfail`, no
  RANDOMIZED, no ARMNRS, RANDFL and ITTFL compared) and then for
  `python -m pytest -q -p no:cacheprovider` on test_catalog4.py,
  test_catalog4_on_tiny.py, test_layout_catalog4.py, test_reviewlist.py,
  test_schemas.py, test_versions.py, test_records.py,
  test_records_v1_slice.py, test_layout_terms.py, test_layout_std2c.py,
  test_standard_form.py and
  `test_gates.py::test_catalog4a_gate_has_the_checks_of_the_standard_on_version_4`.
  After about 13 minutes it was still behind nine other holds,
  among them four clean-clone gates, and a fifth such gate held the lock.
  I stopped my own queued process by its PID. What this review says of
  the tests' outcomes therefore comes from reading the tests, the hand
  table of ADSL and the probes. No outcome was observed. The second pass
  must see the targeted files pass, or the gate on a clean clone, before
  it signs the claims of R5 and R8.

## Findings

### F1 (should fix; R5, a test that does not hold its name): no two rules hold the same number of subjects on the tiny study

Where: tests/unit/test_catalog4_on_tiny.py:4-7 (module docstring) and
166-177 (`test_two_rules_hold_the_same_number_of_other_subjects`).

What: the docstring says "two of the rules hold seven subjects here, and
not the same seven", and the test's docstring "a count cannot tell these
two rules apart". On these data the four rules hold 10, 8, 7 and 6
subjects (the report's own table): every count differs, and the test
asserts `len(one) == len(other) + 1`, the opposite of its name. The
claim that the probes must be read as subjects is right (issue #36's
example, A against E), but no test shows it on data, and the name says
one does. Fix: add one subject like S9 (a screen failure by its
disposition event alone, S11): exclude_screen_failures and
disposition_or_dosed then hold 8 subjects each, not the same 8, and the
test can assert equal counts and unequal sets; or rename the test and
mend the docstring.

### F2 (should fix; R5): five of the six spellings have no test

Where: tests/unit/test_catalog4_on_tiny.py:82-99 (`before_armnrs`,
`without_randomization`) and 218-243; standard/houses/open-default@4/
adam/adsl.yaml:146; adam/adsl-without-armnrs.yaml:18.

What: the part's change of meaning is "SCRNFAIL, Scrnfail or scrnfail"
and "NOTASSGN, Notassgn or notassgn". The tests plant `Scrnfail` only,
for the layer and for RANDFL. Taking `scrnfail` or `SCRNFAIL` out of the
layer, or `Notassgn`, `notassgn` or `NOTASSGN` out of RANDFL's list,
fails no test of the part (S4's NOTASSGN is read only in builds whose
study has RANDOMIZED records, where the arm code decides nothing). Fix:
parametrize `without_randomization` and `before_armnrs` over the
spellings (S5 with each spelling of SCRNFAIL; S4 with each of NOTASSGN),
RANDFL N and S5 out of ADSL under exclude_screen_failures each time.

### F3 (should fix; the handover): docs/state/std.md names a module that is in no commit

Where: docs/state/std.md:448-451.

What: "`compile.unconfirmed.is_stamp` is the one test of the stamp
(score/parts.py and machine/csr.py use it once catalog-4b merges)".
src/specfirst/compile/unconfirmed.py is untracked in the worktree and is
not in `e26bf70` (the report says so, line 267). Another track that
reads the state today finds no such function. Fix: "will be" (catalog-4b
adds `compile.unconfirmed.is_stamp`), or move the line to catalog-4b.

### F4 (should fix; the backlog): `i35.review-list` waits for what this part delivered

Where: standard/BACKLOG.yaml:304-306.

What: the record says the review list "waits, for: catalog-4b", with the
reason "the review list from the records and the defaults, held against
docs/state/sme-review.md". `e26bf70` has both: `specfirst status
--review` writes the list and `reviewlist.check` holds the points to
that file (std.md and the report count it in catalog-4a). Only the gate
check "review list" waits. Fix: split it, an accepted record for the
generator and its check (a code record needs a version, as
`i34.layout-pooled` names `open-default@4`) and a waiting one for the
gate check; or mark it accepted and say in the reason what waits.

### F5 (should fix; docs, what the later parts must pick up): the report does not name what still reads version 4 wrongly

Where: docs/reports/catalog-4a.md:264-277 ("What it does not do"),
standard/catalog@4/entries/tfl.columns.arms.yaml:8-20,
src/specfirst/score/scorer.py:283, src/specfirst/harness/oracle.py:80,
src/specfirst/harness/outputs.py:97, src/specfirst/harness/task.py:62
and 252, src/specfirst/harness/gate.py:244,
src/specfirst/machine/decisions.py:342-346.

What: three things are true at `e26bf70` and in neither "What it does
not do" nor standard/BACKLOG.yaml:
- The new definitions of both alternatives of `tfl.columns.arms` say
  the columns are the planned arms, headed by the protocol's names, and
  an arm nobody entered is a column with N = 0. The house's ARS
  templates still take a data-driven grouping (ADR-007, decision 1), so
  a build of version 4 does not do what its text says until ADR-030,
  decision 5 lands (`i42.kit-design` names the kit record, not the
  columns).
- `split()` replaced the comparisons with version 1 in records.py,
  cli.py, arstext.py and house.py, but six places still test
  `record_schema == V1` (or `"decision-record.v1"`): the scorer's arm C
  writes a version 0 record (`class`) for an oracle answer, the oracle
  leaves out the citation, `harness.outputs` checks a reader's record
  against version 0's machine fields (and so would not refuse a reader's
  `review`, which ADR-029 decision 2 says a reader never writes), and the
  task's schema list has no version 2. On a catalog of version 2 each
  behaves as for version 0.
- The review check of a record (`records.review_problems`: the role is
  one of the catalog's, `house` confirms only a non-provisional default)
  runs only on the house's default records (`house_problems`).
  `machine.decisions` holds a kit's records to the schema alone, and
  `records.problems` has no caller outside the tests.
None is wrong for a draft that no kit names; each is a trap for
catalog-4b to 4d. Fix: name them in "What it does not do" (or as
BACKLOG records), so the parts that move the slice change them.

### F6 (should fix before the merge; the approval): the fourth addition to ADR-029 is in an approved ADR without its answer

Where: docs/decisions/ADR-029.md:3-12 (status) and 170-174 (decision 5);
standard/BACKLOG.yaml:320-322 (`i36.later-datasets`, accepted);
docs/reports/catalog-4a.md:105-109.

What: the status says the restriction of ADAE and ADVS to the subjects
of ADSL "was sent with the report of catalog-4a", that is, not yet
answered, while the decision's text, the house's parent specs, a
conformance line and an accepted backlog record already hold it.
track/base's docs/state/sme-review.md has SME-65 for it ("Recommended:
A, per recommendation, pending SME review"; "Current state: follows A
in open-default@4 (draft)"), which reads as the base session's
acceptance but is not on this branch and not in the ADR. Fix: before
the merge, the status line records the base session's answer and its
date (as for the other additions), or the record stays `open`.

### F7 (note; domain marks and sources, question 9)

Where: standard/catalog@4/catalog.yaml:88-117,
standard/catalog@4/entries/tfl.columns.arms.yaml:8-20,
standard/BACKLOG.yaml:357-359, standard/houses/open-default@4/
defaults.yaml.

What: ADR-029 says the definitions of decision 7 are "per
recommendation, pending SME review". The entry files of decisions 5 and
6 carry that sentence; catalog.yaml (the design rule and the two
features), tfl.columns.arms.yaml and `i42.planned-arms` do not
(`i42.design-definitions` does; track/base has SME-69 to SME-72). The
provisional marks of defaults.yaml and house.yaml do not either
(`i35.first-marks` does). The two design definitions and the planned
arms with N = 0 cite no public source; issue #42 names ICH E9 section
2.3 and SDTMIG's trial design (an arm is a planned sequence of
elements). Every reading and every rule of ADSL has a public source.
Fix, optional: the sentence in a comment of catalog.yaml and of
tfl.columns.arms.yaml, the sources in that comment.

### F8 (note; R5): three plants that do not stand on their own

- `test_a_planted_other_rule_gives_other_subjects`
  (tests/unit/test_catalog4_on_tiny.py:199-205) compares each rule's
  build with the other rules' expected sets. Once
  `test_adsl_holds_the_subjects_its_rule_names` passes and the four sets
  differ, it cannot fail: it shows that the expected sets differ, not
  that the check fails on a wrong template. A plant in the template
  (for example `RANDFL = 'N'` in exclude_screen_failures) would.
- The pair (min_percent_any_arm, min_percent_overall) is held by
  `separates: tfl.ae.socpt.threshold: all` (standard/catalog@4/
  probes.yaml:535), which covers any alternative added later without a
  word of the recipe changing. The new text of the recipe is right (6, 4
  and 3 of 100 at 5: 6 percent in one arm, 13 of 300 together); no test
  builds the house layout on those numbers (the toy test shows the two
  rules differ on other numbers). catalog-4d's generator will plant it.
- `test_the_house_document_prints_what_is_provisional`
  (tests/unit/test_catalog4.py:262-265): the comment says "the same line
  without its prefix is no longer a note", but the plant removes the
  anchor of the statement, not the prefix "Provisional: ".

### F9 (note; R8 and the placeholders)

Where: docs/reports/catalog-4a.md.

What: open, for the second pass: FIXCOMMIT (line 21; it is `e26bf70`),
FACTS (146), SCRIPT (153), GATE (290), REVIEW (294). The block of
`specfirst status --review` (52-80) says "the reasons and sources cut
here"; it also cuts the intro paragraph and the lines "Where:" and
"State:" of every item; say so. Line 173: "plants one term at the
threshold in one arm" is "above the threshold in one arm" (6 percent at
5), as probes.yaml says ("at or above").

### F10 (note; small things)

- PLAN.md:336-337 and the description of `review` in
  decision-record.v2.schema.json (line 93) put the history of a review in
  `decisions.log.jsonl`; ADR-029 decision 2, as amended, puts the lines
  of a kit's records in `gold/decisions/reviews.log.jsonl`. Both are
  "the decision log of section 7.6", but the file names differ; the
  schema's sentence changes only through an ADR.
- ADR-029:97-99 says `point` is "held by code, not by the schema";
  decision-record.v2 holds the pattern in the schema. Stricter, harmless;
  the ADR's sentence is wrong.
- A screen failure by disposition: ADR-029 decision 5 and the probe say
  "a disposition event SCREEN FAILURE"; the entry's definition, the
  reading note and the template (`DS_HELDSF`: `DS.DSDECOD = 'SCREEN
  FAILURE'`, no DSCAT) read any disposition record. On SDTMIG data
  SCREEN FAILURE is a disposition event, so the results agree; the texts
  should too.
- A pooled threshold sums the part's results; the amendment says the
  part is then a count, and nothing checks it (layout.py:121). A layout
  that pools `pct` would sum percentages. The house layout pools `n`.
- Two changes reach every version and change no output: "Provisional: "
  in NOTE_PREFIXES (a line "Provisional: <statement>" is now skipped
  where it was refused; no document of versions 0 to 3 has one) and the
  all-null ARMNRS in the tiny DM (no parent spec of @1 to @3 reads it).
- CLAUDE.md:18 does not name `specfirst status --review`.
- `backlog.ISSUES` does not list #34, #35, #36 and #42, so a missing
  record of these issues fails no check (optional).

## Signature

Signed on conditions, by a fresh context, for ba054f6 and e26bf70
against f7eb999.

I found nothing that must be fixed. I read the content against ADR-029
decisions 2 to 7, and it does what the ADR says. Checked and holding:

- The frozen versions and the schemas: unchanged, only additions.
- The merge of CLAUDE.md: both sides kept.
- The ADSL table and the probes.
- The three spellings of RANDFL.
- The exact pooled threshold.
- The migration lines and the review list.

The conditions, before the merge into main:

1. F1 to F5 fixed: the tiny test's equal counts or its name, the other
   spellings planted, the module that is in no commit, the backlog
   status, and the three gaps the report should name.
2. F6: the base session's answer on the ADAE/ADVS restriction recorded
   in ADR-029's status with its date, or `i36.later-datasets` left open.
3. The targeted tests listed above, which this review did not run,
   pass, with the command and output in the report.

F7 to F10 are notes; fix them where it is cheap.

This signature does not cover the following, which stay for the second
pass:

- The gate catalog-4a on a clean clone.
- The placeholders FIXCOMMIT, FACTS, SCRIPT, GATE and REVIEW of
  docs/reports/catalog-4a.md.

## Second pass

- Commits reviewed, each against the one before it:
  - `b2bff06` (the fixes of F1 to F10 and the SME points) against
    `38df336`: `git diff --shortstat 38df336 b2bff06`: 19 files changed,
    701 insertions, 127 deletions (442 of the insertions are the first
    pass). `38df336` merges main's SME review list and is not reviewed.
  - `4519a55` (the plants of test_versions_checkers.py take catalog@9)
    against `b2bff06`: 2 files changed, 7 insertions, 6 deletions.
  - `3467677` (the pilot's facts and their script; the state's note on
    the review log's file name) against `4519a55`: 2 files changed, 103
    insertions, 7 deletions.
  - `277106f` (merges main: std-3) against `3467677`: 24 files changed,
    7459 insertions, 36 deletions. Reviewed: the resolution of
    docs/lessons.md and docs/state/std.md, and what std-3's code reads of
    this part. std-3's code itself is not reviewed here (it has its own
    review, docs/reports/std-3.review.md).
  - The working tree (`git diff --shortstat`: 1 file changed, 59
    insertions, 3 deletions): docs/reports/catalog-4a.md, the commits
    line and the section "The tests of the review's fixes".
- Reviewer: a fresh context (neither the author nor the first reviewer)
- Date: 2026-12-08

### What I checked and how

- Read CLAUDE.md, ADR-029 and ADR-030 in full, the first pass, the
  report in the worktree, docs/state/sme-review.md from "### catalog@4"
  to SME-74, and the catalog-4 and std-3 sections of docs/state/std.md.
  Git was read with Windows git in the worktree; Python ran under WSL
  from scratch scripts that source scripts/env.sh and never evaluate
  `python -m specfirst.paths`.
- Nothing frozen moved since the first pass: `git diff --stat 38df336
  277106f -- standard/catalog@1 standard/catalog@2 standard/catalog@3
  standard/houses/open-default@1 standard/houses/open-default@2
  standard/houses/open-default@3 standard/schemas/*.schema.json kits
  skills src/specfirst/harness` prints nothing. The source files that
  changed are src/specfirst/compile/backlog.py (b2bff06) and, from the
  merge, cli.py, gates.py and src/specfirst/edit/.
- F1. I worked the table out again with S11 (no arm, one DISPOSITION
  EVENT SCREEN FAILURE, no randomization, no dose). Randomized (the study
  has RANDOMIZED records): S1, S7, S8, S10. Dosed: S1, S2, S4.
  Disposition event: S1, S2, S4, S5, S7, S8, S9, S11. Screen failures:
  S5 (ARMNRS), S9 and S11 (event, not randomized). So all_dm holds 11,
  exclude_screen_failures 8 ({S1, S2, S3, S4, S6, S7, S8, S10}),
  disposition_or_dosed 8 ({S1, S2, S4, S5, S7, S8, S9, S11}) and
  randomized_or_dosed 6. Two rules hold eight subjects, not the same
  eight. That is `HELD`, the module docstring ("eight subjects here, and
  not the same eight"), the test (`len(one) == len(other) == 8 and one
  != other`; `[11, 8, 8, 6]`), and the report's table and paragraph.
  `test_adsl_holds_the_subjects_its_rule_names` holds each build to
  `HELD`, so the constants are not only asserted against themselves.
  S5 and S6 still separate all six pairs.
- F2. `before_armnrs(code)` gives S5 the arm code `code`, drops ARMNRS
  and removes S5's DS records; `without_randomization(code)` also
  removes every RANDOMIZED record. Each change has its own `__name__`,
  so the build's cache key differs by spelling. Layer: with a spelling
  taken out of adsl-without-armnrs.yaml:18, S5 has no other signal of a
  screen failure, is held, and the parametrized
  `test_without_armnrs_a_screen_failure_is_known_by_its_arm_code` fails
  for that spelling. RANDFL: with a spelling taken out of adsl.yaml:146,
  S5 reaches the third `when` (no RANDOMIZED record anywhere) and gets
  Y, and `test_an_arm_code_that_is_no_arm_is_no_randomization` fails for
  it (`randfl["S5"] == "N"`). Read, not run (G7).
- F3. docs/state/std.md now says "catalog-4b adds
  `compile.unconfirmed.is_stamp`"; the report says the module is not in
  this part.
- F4. standard/BACKLOG.yaml:304-309: `i35.review-list` accepted for
  catalog@4 (the generator and its check), `i35.review-list-gate`
  waits for catalog-4b. `backlog.problems` accepts both shapes (an
  accepted record names a listed version that is not frozen; a waiting
  one says for what); test_versions.py:255 holds the repository's
  backlog to it, and it is in the report's run.
- F5. The report's "What it does not do" and std.md name the planned
  arms, the readers of `record_schema` and the review checks. After the
  merge the list is stale: `git grep -n "record_schema == \|\"decision-record.v1\"" -- src/specfirst`
  prints the comparisons of five of the six readers the list names
  (scorer.py:283, oracle.py:80, outputs.py:97, task.py:252, gate.py:244;
  task.py:62 lists V0 and V1 only), the constants of records.py,
  versions.py and schemas.py, standard_form.py:631, which takes both
  versions, and two lines that `277106f` brought:
  src/specfirst/edit/loop.py:269 and :286 (G1). machine/decisions.py has
  no such line: line 342 takes the schema its catalog names.
- F6. ADR-029's status lists four answers of 2026-12-08; each is in the
  ADR's text (decision 5: the arm code in three spellings, ADAE and ADVS
  on the subjects of ADSL, randomized_subject in the same spellings;
  decision 2: gold/decisions/reviews.log.jsonl). The report (lines
  109-113) and `i36.later-datasets` agree. `git log --all --
  docs/decisions/ADR-029.md` shows a4c6033 (proposed), ba054f6 and
  b2bff06; `git diff a4c6033 ba054f6` shows that the text approved on
  2026-12-07 said "SCRNFAIL in any case". Two dates read as a
  contradiction (G4).
- F7. catalog.yaml's comment names SME-70 and SME-71, ICH E9 section
  3.1.2 for design.crossover, and no source for
  design.ascending_dose_cohorts. ICH E9 section 3.1.2 is "Cross-over
  Design" and opens with the sentence quoted (from my knowledge of the
  guideline; not fetched; SME-70 named section 2.2.2 until `b2bff06`).
  The texts say no source "is named yet", not that none describes such
  cohorts. defaults.yaml's comment names SME-73 and SME-74,
  tfl.columns.arms.md SME-72, `i42.planned-arms` the mark. The ARS
  example the entry tfl.columns.arms cites, read in the fetch cache
  (read only): `"id": "AnlsGrouping_01_Trt"` has `"dataDriven": false`,
  groups by condition (`TRT01A EQ Placebo`, ...); 7 groupings of the
  file are `false`, 2 `true` (G5).
- F8. `test_a_planted_other_rule_gives_other_subjects` is gone; the plant
  that replaces it is in the template (F10, below). probes.yaml:535
  names the three pairs of `term_at_display_threshold`; the entry has
  exactly the three alternatives none, min_percent_any_arm and
  min_percent_overall, so the pairs are all of them, and
  `test_catalog4.py:85` (`probe_problems(catalog) == []`) is in the run.
  The comment of the house document's plant now says what it plants.
- F9. FIXCOMMIT, FACTS and SCRIPT are filled; the caption of the review
  list's block says it cuts the opening paragraph and the lines Where:
  and State:; "above the threshold" at lines 267-268. GATE and REVIEW
  stay.
- F10. `git grep -n -i "screen failure"` over catalog@4 and
  open-default@4, read with the template: the filter of `DS_HELDSF`
  reads DSCAT; the entry's definition, the probe
  `screen_failure_never_dosed`, ADR-029 decision 5 and the report say a
  disposition event. The reading note
  standard/catalog@4/knowledge/pop.adsl.subjects.md:38-40 does not
  (G3). The ADR's sentence on `point` is corrected; CLAUDE.md names
  `status --review`; `backlog.ISSUES` lists #34, #35, #36 and #42, and
  each has records. The file name of the review log is a note in
  std.md, left for catalog-4b and an ADR.
- Question 3, the points. reviewlist.problems holds a point to
  `^SME-[0-9]+$`, to a heading `#### SME-<n> ...` of the file, and to
  the decision's ID in backticks in that heading. The file has
  "#### SME-64 `pop.adsl.subjects`: the house default all_dm,
  provisional" and "#### SME-74 Provisional defaults and who decides:
  `pop.safety.rule`, `tfl.ae.summary.rows`, `adae.population-flags`":
  the points of defaults.yaml (SME-64 once, SME-74 three times) and of
  house.yaml (SME-74) are the headings of the same decisions. Light,
  outside the lock: `specfirst status --review` printed the five
  headings `### SME-64: ...` and `### SME-74: ...` with "State:
  proposed", "review list: items from the data 5 (provisional defaults
  4, provisional rules 1, records nobody confirmed 0); with a point of
  docs/state/sme-review.md: 5", "review list: 0 problems", exit 0. The
  report's block is that output with the lines its caption names cut.
  The schema examples: decision-record.v2 gives SME-74 to a default
  record of pop.safety.rule, house-defaults.v1 SME-64 to
  pop.adsl.subjects, both right; test_schemas.py validates every example
  file (`examples(root, name)`) and is in the report's run. The tests:
  test_catalog4.py and test_reviewlist.py name SME-64 and SME-74 as the
  file has them; test_reviewlist.py's plants (SME-54, 55, 60, 61) stand
  in a copy with a review file of its own and say nothing of the real
  one; test_catalog4.py:144 names SME-12 for trt.start.source (G6).
- Question 4, the pilot's facts. Against the template and the house:
  `sf_arm` is the layer's `DM.ARMCD IN ('SCRNFAIL', 'Scrnfail',
  'scrnfail')`; `sf_ds` is `DS_HELDSF` (DSCAT DISPOSITION EVENT and
  DSDECOD SCREEN FAILURE); exclude_screen_failures is `_SCRNFAILDM <>
  'Y' AND (_ADSLSFSEQ IS NULL OR RANDFL = 'Y')`; `randomized` is RANDFL
  of adsl.yaml (DS_RAND and DS_RANDSTUDY filter `DS.DSDECOD =
  'RANDOMIZED'` without a category, as the script does; otherwise the
  arm code, present, not empty and none of the six spellings);
  version 3's list is `('SCRNFAIL', 'NOTASSGN')` (open-default@3
  adsl.yaml:140); `event` is DSCAT DISPOSITION EVENT and `dosed` any EX
  record, as `DS_HELDEVENT` and `EX_HELD`. The script takes the arm code
  without testing for ARMNRS: right for the pilot, whose first output
  line says it has none. The paragraph under the block says what the
  output shows, except one name (G8).
- Question 5, the tests of the fixes. `specfirst.paths.repo_root` reads
  SPECFIRST_ROOT first (paths.py:21-25) and the `root` fixture calls it
  (tests/conftest.py:29-30), so the plant in the copy is what the test
  reads. The file has 24 tests (1 + 4 + 1 + 1 + 1 + 1 + 4 + 3 + 1 + 6 +
  1), so "1 failed, 23 deselected" is the one test `-k
  disposition_event` selects. Line 229 of the file at `277106f` is
  `assert subjects(found["ADSL"]) == HELD["exclude_screen_failures"] |
  {"S9"}`, after the assertion that the build has no problems: the
  failure is the set, as the report says, and the planted filter is the
  one of `38df336`. The nine files cover what the fixes changed: the
  three changed test files, test_versions.py and
  tests/defects/test_versions_checkers.py (backlog.py, BACKLOG.yaml, the
  plants of 4519a55), test_schemas.py (the examples), test_catalog4.py
  (the probes, the default records' points), test_gates.py, and
  test_edit.py (the merge). Five files of the first pass's list are in
  no run (G2).
- Question 6, catalog@9. `git grep -n -E "@(9|[5-8])\b" -- src tests
  standard scripts kits skills .claude Makefile docs/decisions` finds
  only the plants and test_records.py:41, which asks
  `versions.record_schema(root, "catalog@9")` of the real repository to
  raise. The plants write into `work`, a copy of standard/ under
  tmp_path (fixtures `clean` and `work`), never into the repository, so
  the two uses cannot meet; standard/ has catalog@1 to catalog@4 only.
  Lesson 110 (113 after the merge of read-2c) says what happened and what changed; its rule (a part that
  adds a version runs tests/defects first) is what the report's run
  does.
- The merge. docs/lessons.md: `git show --cc 277106f --
  docs/lessons.md` keeps main's 99 to 103 (std-3) and renumbers
  catalog-4a's to 104 to 110, text unchanged; the table has rows 1 to
  110 with no gap or repeat; every reference to 104 to 110 (the report,
  lines 24 and 466; the first pass, lines 9 and 21) names the new
  numbers, and the references to 98 and 100 (conftest.py,
  clean_clone_gate.sh, test_edit.py) are main's own. docs/state/std.md:
  the catalog-4 section, then main's std-3 section, both whole. CLAUDE.md
  has std-3's `specfirst edit` and catalog-4a's `status --review` and
  `gate catalog-4a`. What std-3 reads of this part:
  `houses.default_decisions` (loop.known_records), `StandardForm`
  (parse_full), `records.problems` (loop.folder_problems), and
  `record_schema` (loop.edited_record, loop.custom_record). On versions
  0 to 3 each takes the path it took before this part (the first pass
  read those functions; test_edit.py passes in the report's run). On
  catalog@4 the loop would write records of the wrong version (G1); no
  study of the loop names catalog@4 today (`rebuild.study`: the pilot's
  kit.yaml and Machine(root) are on catalog@3, a generated kit on the
  default pair).
- Light, outside the lock, `nice taskset -c 8-11`: `ruff check` of the
  changed test files and backlog.py: "All checks passed!"; a grep for
  non-ASCII bytes in the report and this file: none.
- Not run: any test. A non-blocking probe of the heavy lock (`flock -n
  /run/lock/specfirst-heavy.lock true`) printed "held", and I had no
  doubt that only a run could settle:
  the spellings (F2) and the points (question 3) were settled by
  reading and by `status --review`.

### Findings

#### G1 (should fix; docs, F5 after the merge): the list of readers of `record_schema` is stale and names one that is not one

Where: docs/reports/catalog-4a.md, "What it does not do" (the bullets
"Six readers ..." and "The checks of a review beyond the schema ...");
docs/state/std.md, section catalog-4 ("Readers of `record_schema` ...").

What: the merge brought src/specfirst/edit/loop.py, which compares the
record schema with version 1 alone in two places: `edited_record`
(line 269) and `custom_record` (line 286) write `class: study_input`, a
field of version 0, for every catalog that is not version 1. On a
catalog of record version 2 the loop's own folder check
(`folder_problems`, which now calls `records.problems`, so that function
has a caller outside the tests) would refuse what the loop wrote.
machine/decisions.py does not compare with version 1: it holds a kit's
records to the schema the catalog names, without `review_problems`,
which is the next bullet's point. And ADR-030, decision 1 names
`specfirst compile`, `build` and `rebuild` as refusing an unconfirmed
vector: `specfirst edit` rebuilds through the same compile and is named
nowhere, nor is the review an edit record carries (a person's answer).
Nothing reaches catalog@4 today. Fix: name edit/loop.py (both functions)
in both lists and move machine/decisions.py to the bullet on the review
checks; say that the edit loop's folder check runs `records.problems`
without the house; add the edit loop to what catalog-4b decides
(`--allow-proposed`, the review of an edit record).

#### G2 (should fix before the merge; the first pass's condition 3): five targeted files are in no run

Where: docs/reports/catalog-4a.md, "The tests of the review's fixes"
and "The gate".

What: the first pass listed twelve targeted files. The report's run has
seven of them and two more (388 passed). Not in it: test_records.py,
test_records_v1_slice.py, test_layout_terms.py, test_layout_std2c.py,
test_standard_form.py. They hold the part's own changes of records.py,
standard_form.py, layout.py and grid.py (`ba054f6`), which no run in the
report shows passing. The gate's check "unit tests" (`pytest -m "not
evidence" -q`, gates.py:304) runs them. Fix: the section "The gate"
shows that check passed on the clean clone of `277106f`, and says it is
what meets condition 3; or the five files run, with the command and
output in the report.

#### G3 (should fix; F10 not finished): the reading note still says "disposition record"

Where: standard/catalog@4/knowledge/pop.adsl.subjects.md:38-40.

What: "or by a disposition record SCREEN FAILURE without a
randomization". The template, the entry's definition, the probe,
ADR-029 decision 5 and the report now say a disposition event (a record
of the category DISPOSITION EVENT), and the commit message of
`b2bff06` counts F10 as done. The note is the text a reader of arm R
gets once a kit names version 4; a reader that follows it takes S9's
planted record of another category for a screen failure, which the new
test says it is not. Fix: "or by a disposition event SCREEN FAILURE (a
record of the category DISPOSITION EVENT) without a randomization". The
entry is new in catalog@4, so no migration line. For the base session,
not this branch: SME-61, option (c), reads "a DS record SCREEN FAILURE"
without the category.

#### G4 (note; F6): two dates of the same approvals

ADR-029's status dates to 2026-12-08 "the reading of the fixed rule
`randomized_subject` in the same spellings" and "in decision 2, the file
of a kit's review lines". Decision 5's body (and the report, lines
117-118, `i36.randfl-case`, SME-61) dates the case fix of randomized_subject
2026-12-07, and ADR-030 says the file was "Agreed on 2026-12-07". They
fit if 2026-12-07 approved the substance (a4c6033 said "SCRNFAIL in any
case"; ADR-030 the file) and 2026-12-08 the three spellings and
ADR-029's own sentence, but the status does not say so. Fix, optional:
one clause, "(2026-12-07 approved the arm code in any case; yamaa reads
three spellings)". The repository holds no other record of either
answer, as for the approvals of 2026-12-07.

#### G5 (note; F7): one sentence claims more than the review can hold

standard/catalog@4/knowledge/tfl.columns.arms.md: "no public source
names a column for an arm that no subject entered". That is a claim
about every source, and the source the entry cites points the other
way: the ARS example's treatment grouping `AnlsGrouping_01_Trt` is
prespecified (`"dataDriven": false`, groups by condition), so its
columns do not come from the data, though it shows no empty arm.
catalog.yaml and SME-72 say "no public source is named"; the note
should too. The design rule's comment in catalog.yaml (SME-69) has no
"pending SME review" (optional, as F7 was). For
design.ascending_dose_cohorts the texts say only that no source is
named yet; a candidate for SME-71 is EMA's guideline on first-in-human
and early clinical trials (2017 revision), which describes cohorts
dosed one after another at ascending doses (from my knowledge; not
fetched).

#### G6 (note): a point of a test names another decision's heading

tests/unit/test_catalog4.py:144 confirms a record of trt.start.source
with `"point": "SME-12"`. SME-12 of docs/state/sme-review.md is
`custom:demog-decimals`; trt.start.source is SME-01. `records.problems`
does not read the file, so the test passes and shows nothing wrong;
SME-01 would say the same and not mislead.

#### G7 (note; R5 and R8): the spellings' plant is reasoned, not shown

The report's "Planted defects" opens "Each check of the part was first
run on a planted defect and failed on it", and says of the spellings
"so a spelling left out of the rule or the layer fails". No output in
the report shows a spelling taken out of adsl.yaml or the layer. My
reading (above, F2) says each would fail, so the claim is right, but it
is a conclusion. Fix, optional: one more plant in the scratch run of
"The tests of the review's fixes" (take `'notassgn'` out of adsl.yaml:146
and `'scrnfail'` out of the layer in the copy; `-k arm_code`; expect 2
failed), or say "would fail" in the sentence.

#### G8 (note; small things)

- The merge edited the signed first pass (lines 9 and 21-22, "now 104
  to 109"). The renumbering is right; a signed review is better left as
  signed, with the renumbering said here or in the report.
- The paragraph under the pilot's facts: "ADAE and ADVS hold no record
  of a screen failure"; the output counts the pilot's SDTM AE and VS
  (the records ADAE and ADVS are built from). Say "AE and VS".
- For the base session: SME-64 and SME-74 still say open-default@4
  "names this point once this heading is on main"; it does now.

### Signature of the second pass

Signed on conditions, by a fresh context, for `b2bff06`, `4519a55`,
`3467677`, the resolution of the merge `277106f`, and the working tree's
section "The tests of the review's fixes".

Nothing must be fixed. The first pass's conditions:

1. F1 to F5 fixed: F1, F2, F3 and F4 are fixed as the first pass asked
   and hold; F5 was fixed at `b2bff06` and is stale after the merge
   (G1).
2. F6 recorded: yes, in ADR-029's status, with a note on its dates (G4).
3. The targeted tests pass with the command and output in the report:
   met for the fixes (nine files, 388 passed, and a plant that fails at
   the assertion the report names); not yet for five files of the first
   pass's list (G2).

The conditions of this pass, before the merge into main: G1, G2 and G3.
G4 to G8 are notes; fix them where it is cheap.

This pass does not cover the sections "The gate" (GATE) and "The
review" (REVIEW) of docs/reports/catalog-4a.md, the fifteen gates on
clean clones of `277106f` and their logs, std-3's code beyond what it
reads of this part, or anything the author changes after this pass. A
short last look at GATE and REVIEW, by this reviewer or another fresh
context, closes G2.
