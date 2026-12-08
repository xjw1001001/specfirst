# catalog-4a: review (rule R7)

- Package: catalog-4 (issues #35, #36, #34 and #42; ADR-029, ADR-030,
  the amendment of catalog-4 to ADR-003), its first part catalog-4a,
  track catalog4
- Commits reviewed: `ba054f6` (the part) against `f7eb999`, the track
  before catalog-4a (`git diff --shortstat f7eb999 ba054f6`: 57 files
  changed, 4299 insertions, 117 deletions), and `e26bf70` (the review
  list's counts, the report, the state, lessons 99 to 104, now 104 to 109) against the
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
  to 104 (now 104 to 109), and the issues #34, #35, #36 and #42 (`gh issue view <n> --repo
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
