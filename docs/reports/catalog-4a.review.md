# catalog-4a: review (rule R7)

- Package: catalog-4 (issues #35, #36, #34 and #42; ADR-029, ADR-030,
  the amendment of catalog-4 to ADR-003), its first part catalog-4a,
  track catalog4
- Commits reviewed: `ba054f6` (the part) against `f7eb999`, the track
  before catalog-4a (`git diff --shortstat f7eb999 ba054f6`: 57 files
  changed, 4299 insertions, 117 deletions), and `e26bf70` (the review
  list's counts, the report, the state, lessons 99 to 104, now 166 to 171) against the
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
  to 104 (now 166 to 171), and the issues #34, #35, #36 and #42 (`gh issue view <n> --repo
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
  Lesson 110 (now 172) says what happened and what changed; its rule (a part that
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

## Last look

- Commits looked at: `abc6ec3..30c5f15` (`git log --oneline
  --first-parent abc6ec3..30c5f15`: `56a054b`, `97612c7`, `ea7a40a`,
  `87c8b7c`, `d00e0aa`, `90c3301`, `3603a84`, `5471ad9`, `30c5f15`).
  `git diff --shortstat abc6ec3 30c5f15`: 251 files changed, 81253
  insertions, 526 deletions, nearly all of it main's. What the branch
  holds over main in src/ and tests/ (`git diff --stat 14c3a6d 30c5f15
  -- src tests`): 25 files, 2226 insertions, 87 deletions; per file the
  same numbers as over main at `97612c7` (`git diff --numstat`), but for
  tests/unit/test_progress.py (`87c8b7c`). `87c8b7c` is the branch's only
  change of code in the range.
- Reviewer: a fresh context (not the author, nor the first or the second
  pass)
- Date: 2026-12-11
- Not covered: the five runs of 2026-12-11 on `3603a84` and the commit of
  documents that will hold their rows, logs and status (the addendum);
  main's own code (each part has its review); the untracked files of
  catalog-4b.

### What I checked and how

Git was read with Windows git in the worktree. No test, gate or Python
ran.

- Question 1. `git show --stat` of the commits that are no merge:
  `ea7a40a` changes CHANGELOG.md and docs/reports/ (the report, eleven
  gate logs); `90c3301` and `30c5f15` change docs/reports/ and
  docs/state/std.md; `87c8b7c` changes docs/lessons.md and
  tests/unit/test_progress.py. `git diff --name-only 3603a84 30c5f15 --
  src tests standard scripts kits env Makefile` prints nothing. The three
  commits called documents only are that.
- Question 2, `87c8b7c` (`git show 87c8b7c`). The first test marked
  open-default@3 in a clone (a `defaults_schema` line and a provisional
  tfl.ae.summary.rows) and asserted: every row's review None before; after,
  tfl-ae-summary pending 1 and confirmed `of - 1 >= 1`, tfl-demographics
  pending 0, the page's "N of M". Now it reads the newest house
  (`progress._newest`, open-default@4: house.yaml:14 `defaults_schema:
  house-defaults.v1`, defaults.yaml:138-143 tfl.ae.summary.rows
  provisional), asserts pending >= 1 and the page's text, asserts that
  `review_counts` of a Tree on open-default@3 (no `defaults_schema`) is
  None, and in a clone replaces that default's six lines by `{rule:
  standard_rows}` (the replacement count asserted to be 1): pending moves
  down by one, confirmed up by one, `of` stays. The second test writes its
  unit into the newest catalog (catalog@4), which is the catalog the page
  reads of a branch (ADR-040, decision 1); its assertions are unchanged.
  The three plants named in the question stand. One assertion is gone
  (H1). `git diff 87c8b7c 30c5f15 -- tests/unit/test_progress.py`: site-2
  changed none of the lines of `87c8b7c`; it changed the second test's
  last assertion, the page's markup of a branch (`/tree/track/example`,
  `/pull/9`), which `d00e0aa`'s message passes over ("site-2 left the two
  tests ... as they were"); the unit tests of `d00e0aa` and `3603a84`
  passed with it.
- Question 2, a fault hidden? `read_tree` (progress.py:166-193) loads the
  newest version of the default house; `review_counts` (228-261) gives
  None unless its `defaults_schema` is house-defaults.v1 or later, and
  counts an entry pending when its default or one of its cases is
  provisional. ADR-040's column Confirmed (line 105) says exactly that,
  "-" until such a version is on the commit, and the page's own note says
  "in the newest house version" (progress.py:986-987). ADR-029,
  decision 3 marks a default or a case. Showing the draft's marks is what
  ADR-040 decided, not a fault the new test hides; no kit, task, run or
  score reads the page. At this commit tfl-ae-summary has one provisional
  default; pop.adsl.subjects and pop.safety.rule are entries of
  mod-populations.
- Question 2, lesson 162 (now 173). The catalog-4a rows of docs/lessons.md, without
  their numbers, have the same md5 at `87c8b7c` (127 to 134), `d00e0aa`
  (149 to 156), `3603a84` and `30c5f15` (155 to 162). What it says
  happened agrees with the report's block of catalog-4a's run on
  `ea7a40a` (the two tests, 1615 s) and with the commit message; that
  repo-1 also failed in its unit tests rests on the author's word (H6).
  Its rule was kept: on `d00e0aa` and `3603a84` catalog-4a ran first and
  the next gates of the commit started after its unit tests (the table's
  times).
- Question 3, the conflicts. `git merge-tree --write-tree --name-only`
  of each merge's parents: `56a054b` CLAUDE.md, docs/lessons.md;
  `97612c7` CLAUDE.md, docs/lessons.md, src/specfirst/schemas.py,
  tests/unit/test_schemas.py; `d00e0aa` CHANGELOG.md, docs/lessons.md,
  standard/BACKLOG.yaml; `3603a84` docs/lessons.md; `5471ad9` none, and
  its tree is the clean merge tree (`f88f4ce`). `git diff <merge-tree
  result> <merge>` for `3603a84` and `d00e0aa` changes only the files of
  the conflicts and, in the report, the review and std.md, the lesson
  numbers.
- `97612c7`: `git show 97612c7 -- src/specfirst/schemas.py
  tests/unit/test_schemas.py`: NAMES and EXAMPLES each hold the twelve
  names once (main's `round` and the three of version 4); the docstring
  keeps both sentences. `git diff 5b02b63 97612c7 -- src tests` adds only
  this part's files. CLAUDE.md: `git diff --word-diff 14c3a6d 30c5f15 --
  CLAUDE.md` adds only `gate catalog-4a`, `status --review` and the
  paragraph on the draft version 4.
- `d00e0aa`: the combined diff keeps main's sentence of site-2 and this
  part's bullet in CHANGELOG.md, and both sides' records in
  standard/BACKLOG.yaml (82 records at the merge base `5b02b63`, 105 on
  each side, 128 at the merge: 23 of catalog-4a, 23 `pv.<slug>`).
  docs/lessons.md at each merge, less the rows of catalog-4a, is main's
  file byte for byte (md5 against `9d41fad`, `5b02b63`, `a257938`,
  `4c86b7c`, `14c3a6d`), and the rows run 1 to 162 without a gap.
- `3603a84`: `git diff --numstat` of the branch over main in src/ and
  tests/ is the same as at `d00e0aa`, so main's change of gates.py and
  test_gates.py came in whole and this part's stayed: GATES holds
  `issue-32` and `catalog-4a`, test_gates.py
  `test_issue32_gate_has_the_checks_of_its_issue` and
  `test_catalog4a_gate_has_the_checks_of_the_standard_on_version_4`, and
  the unit tests of the merge passed (catalog-4a's log of `3603a84`, 2587
  passed).
- The references to this part's lessons: the report names 161 and 162,
  std.md 162, the report's "lessons 149 to 154" are issue-32's; the
  other lesson numbers in this part's files are main's (98, 126 and
  older).
- Question 4, the logs. For each of the 25 files
  docs/reports/catalog-4a.*gate.log at `30c5f15`: the first line, the
  PASS and FAIL lines, `GATE <wp>: ...` and the pytest summary. Each first
  line is `gate <wp> at commit <sha> (clean)` with the table's commit;
  each count of checks, result and count of unit tests is the table's
  (b2bff06: 18, FAIL, 2 failed, 2087 passed; abc6ec3: 2115; 56a054b: 2275;
  d00e0aa: 2561, read-2b 1 failed, 2560 passed; 3603a84: 2587). The 25
  logs are the 25 rows that ended; the rows of `ea7a40a` and of the
  stopped runs have none, as the report says. `git diff --name-status
  ea7a40a 30c5f15 -- 'docs/reports/catalog-4a.*gate.log'` shows only
  added files: no log was changed once committed. repo-1's FAIL line
  (log line 158) is the plant of `repogate.engines_check`
  (repogate.py:156-177: a byte appended to registry.json, the verify must
  fail with one FAIL naming it), followed by "planted: another SHA-256
  ... seen" and `PASS engines fetch`. A search of the logs for a user
  folder, an e-mail address and a key or token finds none (the word token
  is only counts of model tokens and the read-2c plants, which name no
  key).
- Question 5, the gates. GATES has 33 gates; each is in the report's
  lists as run, still to run or not run with a reason. The reasons hold:
  catalog-2b and gen-2b have the checks of catalog-2a and gen-2a
  (`_catalog2()`, `_gen2_checks()`); the part changes no file of
  src/specfirst/gen/; the edit loop imports nothing of
  src/specfirst/harness/, which is what `56a054b` brought. The base
  session's rules are stated (lines 684-687, 773-779, 797-801), but two
  sentences do not say them as given (H3). `5471ad9`: `git diff
  --name-only 4c86b7c 14c3a6d` names docs/reports/sme-review.review.md,
  docs/state/base.md and docs/state/sme-review.md, nothing conflicted,
  and the five commands of the rule are shown with their output.
  read-2b on `d00e0aa`: test_resources.py:218-219 calls `free_bytes`
  twice and holds the results equal; the log (lines 94-95) shows them
  4096 bytes apart; its other 14 checks passed there, and all 15 passed on
  `3603a84`. That is enough for this part.
- Question 6, G2. `_unit_tests` runs `pytest -m "not evidence" -q`
  (gates.py:134-135); pyproject.toml has testpaths `tests` and the one
  marker `evidence`; none of test_records.py, test_records_v1_slice.py,
  test_layout_terms.py, test_layout_std2c.py and test_standard_form.py
  has a `pytestmark`, a mark, a skip or an importorskip, and
  tests/conftest.py adds no marker. Every summary is "N passed, M
  deselected" with no skipped and no failed but the two runs the report
  explains, so the five files ran and passed on the clean clones of
  `abc6ec3`, `56a054b`, `d00e0aa` and `3603a84`.
- Question 7, "The review". Each bullet against the commit it names:
  G1 (report lines 393-401, std.md), G3 (pop.adsl.subjects.md:39-40), G4
  (ADR-029's status), G5 (tfl.columns.arms.md:32), G6
  (test_catalog4.py:144, SME-01), G7 (the run on `56a054b`, 2 failed, 8
  passed, 14 deselected: the ten arm-code tests of the file's 24), G8
  (AE and VS). The F5 list is still whole after the merges: the
  comparisons with version 1 in src/specfirst are the six it names
  (scorer.py:283, oracle.py:80, outputs.py:106, task.py:549,
  gate.py:244, loop.py:269 and 286); read-2c's answers.py and apigate.py
  read the record form without comparing with version 1. G8's account:
  `git log --first-parent -- docs/reports/catalog-4a.review.md` after
  `abc6ec3` lists the four merges only, and each changes only the three
  lines with "now ..." (the first pass's lines 9 and 22, the second's line
  627: "now 107 to 112", "113 after the merge of read-2c"; then 127 to
  132, 133; 149 to 154, 155; 155 to 160, 161). The numbers as signed
  ("lessons 99 to 104", "Lesson 110") stay, and rows 155 to 160 and 161
  are those lessons. The account is true. One bullet claims more than its
  source (H2).
- Question 8: `git diff abc6ec3 30c5f15 -- docs/state/std.md` (H4).
- Light reads for the rest: the slot table's times against the checks'
  seconds in the logs (std-2a, std-2d, read-1a, real-6 agree); the
  version 4 trees (`git rev-parse 3603a84:standard/catalog@4`,
  `5917c2af...`, the tree in the gate's frozen line, unchanged since
  `abc6ec3`); no placeholder is left in the report.

### Findings

#### H1 (should fix; R5): `87c8b7c` dropped the one assertion that held a mark to its own unit

Where: tests/unit/test_progress.py,
`test_confirmed_and_pending_come_from_a_house_that_marks_its_defaults`.

What: before `87c8b7c` the test asserted, after marking only
tfl.ae.summary.rows, `rows["tfl-demographics"]["review"]["pending"] ==
0`. It was the only check of `if unit not in entry.units: continue` in
`review_counts` (progress.py:248): without that line every unit would
count every default of the house. The new test does not see it:
tfl-ae-summary would show the three provisional entries of the house,
pending >= 1 holds, and confirming the fatal row still moves one count.
The assertion would hold on open-default@4 as it is (tfl-demographics has
no provisional default). Fix: after the confirm, assert that a unit
without a provisional default (tfl-demographics) has pending 0, or that
mod-populations' counts do not move; run the file alone.

#### H2 (should fix; docs): the F7 bullet of "The review" says more than catalog.yaml

Where: docs/reports/catalog-4a.md, "The review", F7: "No public source
describes cohorts at ascending doses enrolled one after another (ICH E4
describes parallel, crossover and titration designs); catalog.yaml says
so."

What: standard/catalog@4/catalog.yaml:102-104 says "no public source is
named yet for design.ascending_dose_cohorts". The second pass (question
F7 and G5) held the texts to "named yet", not "none describes", and
named a candidate source for SME-71. The bullet came in `90c3301`. Fix:
"no public source is named yet for design.ascending_dose_cohorts (ICH E4
describes parallel, crossover and titration designs, not sequential
cohorts); catalog.yaml says so".

#### H3 (should fix; docs, question 5): two sentences of "The gate" do not state the base session's rules as given

Where: docs/reports/catalog-4a.md, "The gate", the paragraphs on
`97612c7` and on `3603a84`.

What: (a) "So the gates that load a schema through that list ran again".
Every `schemas.load` reads that list: compile/checks.py,
compile/records.py, machine/ (decisions, graph, grid, results),
gen/kits.py, harness/ (outputs, apigate) and score/roundcheck.py, so
std-1, catalog-2a, std-2c1, std-2a, std-2b, std-2d, std-3 and read-2c
load schemas through it and last ran before `97612c7`. The substance
holds: the resolution is the union, the names both sides had did not
move, and test_schemas.py loads every name through the list
(`test_valid_example_is_accepted`, `test_every_schema_has_planted_defects`
over EXAMPLES) in the unit tests that passed on `d00e0aa` and `3603a84`.
(b) "the gates that write, score or bind kits ran on the merge too:
read-2a, read-1a, gen-2a, gen-3a and real-6". read-1d writes five kits
of the seed gen-2a and scores runs on them (its log, lines 92-104), and
read-2c writes gate kits and replays a kept round (its log, lines
159-212); neither ran on `3603a84` and the report does not say why. The
base session's criterion is narrower: a gate that compares kit bytes. I
found nothing left out: `registry_sha256` is held to committed bytes in
read-2a's kept dry run (src/specfirst/harness/kept/R-task-65d0aae26078/
task.json), and read-2a ran; read-2c's request is built from the notes,
documents, house standard and entries of the task folder
(harness/api.py:193-202), not registry.json, so its kept round's keys do
not move; read-1d's round records hold counts; no kits/*/kit.yaml pins an
engine. But a reader of the report cannot check this. Fix: state each
rule as the base session gave it (for a conflict in src/ or tests/: the
gates the conflict touches; for `3603a84`: the gates that compare kit
bytes), name the gates each reaches (the names either side added:
`round` for read-1d and site-1, the three of version 4 for catalog-4a),
and say in one clause why read-1d and read-2c are outside the second.

#### H4 (should fix; the state): the status says more than the gates show

Where: docs/state/std.md, section catalog-4, "Status (2026-12-11):
catalog-4a's gates pass on clean clones".

What: at `30c5f15` gen-2a, issue-31 and real-5b have passed on no
commit, and read-1a and real-6 have not passed on `3603a84`; the status
itself says further on that the five "were still running". The rest of
the status agrees with the table and the logs. Fix, in the commit of the
five runs: "the gates that have ended pass on clean clones", or the
final result once all five have ended.

#### H5 (note; for the addendum and the base session)

- No logged gate has run tests/pilot on this part's Python files: read-1a's
  "pilot tests" is tests/score (its log, line 383), and the other gates
  run their own folders. gen-2a's "pilot tests" (gates.py:1326) and
  real-5b's run it, with the check of lines shared with the cached
  sources (lessons 147 and 154). Their runs on `3603a84` are the first
  that read src/specfirst/compile/reviewlist.py and the new test files of
  this part there.
- The rule for a merge of documents runs test_progress.py and
  test_gates.py, not test_reviewlist.py, whose
  `test_every_point_of_the_repository_is_a_heading_of_its_review_file`
  holds the points of open-default@4 to the real
  docs/state/sme-review.md, a file such a merge changes (`14c3a6d`: 179
  lines). Here nothing moved: the headings of SME-64 and SME-74 are the
  same at `3603a84` and `5471ad9`, `make ascii` passed and
  `reviewlist.headings` keeps the first heading of a number. For the
  base session: add test_reviewlist.py to that rule's list for this
  branch.

#### H6 (note; small things)

- CHANGELOG.md (`ea7a40a` rewrote the line): "`catalog-entry`: version
  0, version 1 from `catalog@3`". Version 1 is the entry of `catalog@2`
  (standard/catalog@2/catalog.yaml:11, schemas.py's docstring); the slip
  was main's, the rewrite kept it.
- repo-1 on `ea7a40a`: the report ("Both gates failed in their unit
  tests") and lesson 162 (now 173) ("Two gates failed in their unit tests") rest on
  the author's word for repo-1; only catalog-4a's lines are kept. Say
  that repo-1 failed and its log is gone.
- read-2b on `d00e0aa`: "other jobs on the machine wrote to /tmp" is the
  likely cause, not one the log shows; "4096 bytes apart" is what it
  shows.
- "the clean clone of `3603a84`, the last merge of main": `5471ad9` is
  later; "the last merge of main that ran gates".
- "105 records for 30 issues, 2 of them open": the two are records. The
  move from 30 to 31 issues is the `pv.<slug>` records, which name no
  issue and are counted as one (compile/gate.py:240).

### Signature of the last look

Signed on conditions, by a fresh context, for the commits up to
`30c5f15` (`abc6ec3..30c5f15`): the merges' resolutions, `87c8b7c`, the
gate logs and the sections "The gate" and "The review" of
docs/reports/catalog-4a.md.

Nothing must be fixed. G2 is closed: the gate's check "unit tests" runs
the five files, none of them is deselected, and it passed on the clean
clones of `abc6ec3`, `56a054b`, `d00e0aa` and `3603a84`. The conditions
of the first pass are met (F1 to F5 fixed, F5 by G1 and still whole
after the merges; F6 recorded; the targeted tests passing, the nine files
in the report's run and the five by G2), and so are those of the second
pass (G1, G2, G3).

The conditions of this look, before the merge into main: H1, H2, H3 and
H4 (H4 can go with the commit of the last runs). H5 and H6 are notes.

The addendum follows, in this file, for the runs of 2026-12-11 on
`3603a84` (read-1a, gen-2a, real-6, issue-31, real-5b) and the commit of
documents that holds their rows, logs and the final status.

### Addendum 1 (the fixes)

- Commits looked at: `8c05f2a` (tests/unit/test_progress.py, 5
  insertions) and `10e8cd1` (CHANGELOG.md, docs/reports/catalog-4a.md,
  docs/reports/catalog-4a.review.md, docs/state/std.md: 484 insertions,
  37 deletions), against `30c5f15`.
- Reviewer: the same fresh context as the last look
- Date: 2026-12-11

#### What I checked and how

Git was read with Windows git in the worktree. No test, gate or Python
ran.

- This file: `git diff --stat 30c5f15 10e8cd1 --
  docs/reports/catalog-4a.review.md`: 317 insertions, no deletion, and
  `git diff 10e8cd1 -- docs/reports/catalog-4a.review.md` was empty
  before this addendum: the last look stands as written.
- H1, `git show 8c05f2a`. `rows["tfl-demographics"]["review"]["pending"]
  == 0` is asserted on the built repository (line 540 at `8c05f2a`,
  after `confirmed + pending == of`) and again after the clone's edit.
  Without the unit filter tfl-demographics counts the house's three
  provisional entries, pop.adsl.subjects and pop.safety.rule
  (mod-populations) and tfl.ae.summary.rows: the planted "assert 3 == 0"
  at line 540 is that count. The report shows the plant and the clean run
  (1 failed, then 1 passed, each with 69 deselected), with how the plant
  is made. Met.
- H2, the F7 bullet: "For `design.ascending_dose_cohorts` catalog.yaml
  says that no public source is named yet (ICH E4 ...)", the words of
  standard/catalog@4/catalog.yaml:101-104. Met.
- H3, the paragraph on `97612c7`: the rule, the gates it reaches
  (read-1d and site-1 for `round`: score/roundcheck.py loads it, and
  site-1 reaches it through roundfiles.content_check and
  score.rounds.content_problems; catalog-4a for the three schemas of
  version 4), and why std-1, catalog-2a, std-2c1, std-2a, std-2b, std-2d,
  std-3 and read-2c keep their logs. The paragraph on `3603a84`: the
  base session's rule as given, the gates it reaches, and why read-1d,
  read-2c and issue-29 keep theirs. Read against harness/api.py:193-202,
  the kept folder (R-task-65d0aae26078/task.json holds
  "standard/methods/registry.json":
  "00378d07862e...", the registry before issue-32, and read-2a passed on
  `3603a84` with it, as ADR-017 binds by the entries reached), and
  kits/*/kit.yaml (no engine or registry). Met, but for one sentence
  (H7).
- H4, docs/state/std.md: the status names what passed on which commit,
  the five that run again and the three that have passed on no commit,
  and that the last look's addendum is to come. Met; a wording note
  below.
- H6: CHANGELOG.md reads "version 1 from `catalog@2`"; repo-1's run on
  `ea7a40a` is quoted from the lines the scratch script printed (1596.5 s
  of unit tests, about 27 minutes, as the text above it says), and its
  failed tests are said not to be shown; the writes to /tmp are said to
  be inferred, with the overlap of read-1d's run on slot 3 (02:21 to
  03:05 against read-2b's 02:35 to 03:08 in the table); "the last merge
  of main that ran gates"; "2 of the records open". Done.
- "The review" of the report lists H1 to H6 and what became of each. It
  claims no more than the commits show.
- The light set on `8c05f2a` with the fixes of the documents (scratch
  script light_h.sh, 06:16 to 06:22 UTC): its five commands and
  test_reviewlist.py, 147 passed. 131 passed for four files on `5471ad9`.
  test_reviewlist.py has 13 tests, one of them parametrized, and
  `8c05f2a` adds no test, so the count fits. The run's times fall
  between `8c05f2a` (06:14:10 UTC) and `10e8cd1` (06:23:17 UTC).
- The four files of `10e8cd1`: ASCII, no carriage return.

#### Findings

##### H7 (should fix, with the commit of the last runs; docs): one new sentence claims more than its command shows

Where: docs/reports/catalog-4a.md, "The gate", the paragraph on
`3603a84`: "Of the committed files, only read-2a's kept dry run
(src/specfirst/harness/kept/) names the registry's bytes".

What: env/engines.json names them too: line 13 holds the SHA-256 of
standard/methods/registry.json (`6e0b3af7...`), and its superseded entry
holds `00378d07...`. The command quoted with the sentence searches kits,
docs/rounds and src/specfirst/harness/replies only. The conclusion
holds. engines.json is main's: issue-32 wrote it with the registry, the
release check of the light sets on `5471ad9` and `8c05f2a` holds it
("the engine manifest"), and so do the unit tests of `3603a84`. No gate
compares it with kit bytes. Fix: "Of the committed files that a gate
compares with what it builds, only ...", or name env/engines.json and
how it is held.

##### H8 (note): the status's first sentence and read-2b

docs/state/std.md: "the gates of catalog-4a that have ended on clean
clones since the last merges pass". Two sentences later it says that
read-2b ended on `d00e0aa` with FAIL. "The last run of each gate that
has ended passes" says what is meant. The status changes again with the
last runs anyway.

##### A correction of the last look

The last look (question 5 and H3) says that `registry_sha256` is held in
read-2a's kept task.json. The file holds the registry's SHA-256 under the
key "standard/methods/registry.json", not a field `registry_sha256`. The
report's new text says it rightly. Nothing else in the last look changes.

#### The coverage of `8c05f2a`

Acceptable for the merge. `8c05f2a` changes one test file and adds two
assertions and a comment, with no change to code. The plant shows the
new assertion failing on the fault it is for, and the file passed in
the light set on `8c05f2a`. No other test imports a test file, and no
check of a gate reads that file but the unit tests and lint, which ran
there. The one check that reads every Python file, the shared lines of
tests/pilot, runs in gen-2a and real-5b on `3603a84`, not on
`8c05f2a`. The added lines are a dictionary lookup on this page's units
and a comment, so they are unlikely to be shared with a cached source.
CI runs `pytest -m "not evidence" -q` on every push to track/** and to
main (.github/workflows/ci.yml:8-10, 34), so the full suite runs on
`8c05f2a` and later once the branch is pushed, and again on the merge.

#### Signature of addendum 1

The conditions H1, H2, H3 and H4 of the last look are met. H7 is a new
should-fix of one sentence: a condition before the merge into main, and
the commit of the last runs can carry it. H8 is a note. Signed on that
condition, for `8c05f2a` and `10e8cd1`. Part 2 follows for the five runs
on `3603a84`.

### Addendum 2 (the last runs, the merge `8f92f98` and its gate)

- Commits looked at: `7e4d373` (the five logs of 2026-12-11 on
  `3603a84`, docs/reports/catalog-4a.md, this file's addendum 1,
  docs/state/std.md: 8 files changed, 4287 insertions, 25 deletions,
  against `10e8cd1`), the merge `8f92f98` (parents `7e4d373` and main's
  `8facc96`) and `daf9149` (the log of the merge's gate, the report, the
  state: 3 files changed, 321 insertions, 14 deletions). Neither
  `7e4d373` nor `daf9149` changes a file outside docs/.
- Reviewer: the same fresh context as the last look
- Date: 2026-12-11

#### What I checked and how

Git was read with Windows git in the worktree. No test, gate or Python
ran, and no slot of the heavy lock was taken. The light sets light_m8.sh
and light_m9.sh are the author's; they were not run again here.

- The five runs on `3603a84`. Each log,
  docs/reports/catalog-4a.<gate>.3603a84.gate.log, opens with `gate
  <gate> at commit 3603a84eeb2ac84966c41441b863771523f6963a (clean)`
  (the SHA of `git rev-parse 3603a84`). Its summary has as many PASS
  lines as its row has checks (read-1a 14, gen-2a 13, real-6 10,
  issue-31 14, real-5b 19), no FAIL, and `GATE <gate>: PASS`; each
  has "2587 passed, 96 deselected", the count of catalog-4a's run on
  the same commit. The check times of each log add up to 3 to 4
  minutes less than its row (47 of 51 minutes for read-1a, 30 to 32 of
  33 to 35 for the others): the clone, install and fetch. The "FAILS"
  lines of real-6 and the "Error" under gen-2a's and real-5b's method
  vectors are the output of plants, under checks that pass.
- H5, its first part. gen-2a's check "pilot tests" (log lines 167-224)
  and real-5b's (its lines 514-518, A5-adapted) compare 275 Python files
  and 7 R files of ours with the cached sources. The two files recorded
  as adapted are main's (machine/lineage.py, machine/runner.py; this
  part changes neither), and the most lines a file not recorded shares
  is 2, with 2 allowed. So this part's Python files pass the check. The
  excerpt under "The restart" is lines of gen-2a's log. Settled. Its
  second part: light_m8.sh runs test_reviewlist.py on the merge.
- The restart paragraph and the table: read-1a and real-6 stopped on
  `3603a84`, issue-31 on `d00e0aa`; the five ran one after another on
  slot 2 from 06:33 to 09:40 UTC, before `7e4d373` (09:42 UTC). The last
  run of each gate in the table is a PASS: catalog-4a on `8f92f98`;
  read-2b, read-2a, gen-3a, read-1a, gen-2a, real-6, issue-31 and
  real-5b on `3603a84`; repo-1, read-1d, site-1, site-2 and issue-29 on
  `d00e0aa`; std-1, catalog-2a, read-2c, std-2c1, std-2a, std-2b and
  std-2d on `56a054b`; std-3 on `abc6ec3`.
- H7. The paragraph on `3603a84` now names env/engines.json, how it is
  held (the release check, the unit tests) and `specfirst engines
  manifest --check` with its output, run on the worktree at `10e8cd1`;
  `git diff --name-only 3603a84 10e8cd1 -- env standard/methods` prints
  nothing, so the check holds for `3603a84`. A search of the worktree
  for the registry's two SHA-256 values (`6e0b3af7c3f4d9c1`,
  `00378d07862e`) finds env/engines.json and the kept task.json, and
  otherwise documents only (H11). Met.
- H8. The status now opens "every gate of catalog-4a has passed on a
  clean clone (the last run of each passes)", true by the table now
  that every run has ended. The report's account of H8 quotes other
  words (H9).
- The merge `8f92f98`. `git merge-tree --write-tree --name-only 7e4d373
  8facc96` names two conflicts, CLAUDE.md and docs/lessons.md;
  CHANGELOG.md, PLAN.md and src/specfirst/gates.py merge by themselves.
  `git diff <that tree> 8f92f98 -- src tests` is empty, and against that
  tree the merge changes only CLAUDE.md, docs/lessons.md, the report,
  this file and std.md. The branch's diff over main in src/ and tests/
  (`git diff --numstat`, file by file) is the same at `8facc96..8f92f98`
  as at `14c3a6d..30c5f15` but for test_progress.py, which `8c05f2a`
  changed: main's side merged without touching this part's code.
- CLAUDE.md against `8facc96`: three lines differ, all this part's: the
  catalog line, main's text with "; `specfirst gate catalog-4a`: the
  draft version 4 (ADR-029)" after "(ADR-020)"; the sentence of `status
  --review`; the gotcha of catalog@4. The slot line and the reader line
  (lines 12 and 14) are main's, byte for byte.
- docs/lessons.md: the catalog-4a rows without their numbers have the
  same md5 at `3603a84`, `8f92f98` and `daf9149`; the file without them
  is main's file byte for byte; the rows run 1 to 173 without a gap,
  main's last is 165 and this part's are 166 to 173. In the report and
  std.md every reference to this part's lessons moved by 11 (172 for
  `4519a55`'s, 173 for `87c8b7c`'s; the rows say what the references
  say); "lessons 149 to 154" and "147 and 154" are main's. In this file
  the merge changed five lines, the "now ..." notes: 166 to 171, 172,
  and "(now 173)" beside "lesson 162" twice.
- Kit bytes: `git diff --name-only 3603a84 8f92f98 -- standard/methods
  env kits src/specfirst/harness/kept` prints nothing. Of
  src/specfirst/gen/, machine/, compile/ and r/ only gen/gate.py differs:
  main counts the processors of the slot (`os.sched_getaffinity`), which
  writes no kit. No kit's bytes move.
- Main's code (`git diff --stat 14c3a6d 8facc96`): resources.py, the
  harness of read-3a, score/rounds.py, score/report.py, gen/gate.py and
  gates.py, with their tests. Files both sides changed since `14c3a6d`:
  CHANGELOG.md, CLAUDE.md, PLAN.md, docs/lessons.md and
  src/specfirst/gates.py. CI (.github/workflows/ci.yml at `8f92f98`)
  still runs the unit tests on every push to main and track/**.
- `daf9149`. docs/reports/catalog-4a.catalog-4a.8f92f98.gate.log opens
  with `gate catalog-4a at commit
  8f92f98719a5f0821bc812a8d68c7dff5edee243 (clean)` (`git rev-parse
  8f92f98`); 18 PASS, no FAIL; lint "All checks passed!"; "2667 passed,
  96 deselected in 1532.22s (0:25:32)"; ASCII 1715 files; `GATE
  catalog-4a: PASS`. Its doctor lines show slot 2 "held by the caller"
  and the other three slots held by jobs of other checkouts. Its check
  times add up to 26 minutes, its row 30 (10:34 to 11:04); 09:45 and
  the wait of 49 minutes give 10:34.
- Each line of the excerpt of the version's checks in "The gate" and of
  the excerpt under "The merge `8f92f98`" is a line of that log (`grep
  -xF`, line by line); the first excerpt's lines are in the log of
  catalog-4a on `3603a84` too, as the text says. 1715 files and the two
  untracked ones of catalog-4b make light_m8's 1717; the log committed
  in `daf9149` makes light_m9's 1718.
- The paragraph "The merge `8f92f98`" states the base session's rule
  as given, the conflicts, the lessons, the command on kit bytes and the
  gate's two checks. No placeholder is left: a search of the report and
  std.md for "placeholder", "TODO", "TBD" and "to come" finds the
  sentence on the allowed address and std.md's "addendum 2 ... is to
  come" (H10). The "On clean clones" sentence and bullet on `8f92f98`,
  and read-3a under "Not run", say what the rule says.
- docs/state/std.md: the status names the runs on each commit as the
  table does, and the merge with its gate and light checks.
- The six new logs: no Windows user folder, home folder, e-mail address
  or token (grep). The three documents: ASCII, no carriage return,
  checked again after this addendum.

#### Findings

##### H9 (should fix, with the commit of this addendum; docs): the report quotes the status in words it does not hold

Where: docs/reports/catalog-4a.md, the last paragraph of "The review":
"H8, a note: the status now opens with "the last run of each gate ...
that has ended passes"".

What: the status at `7e4d373` and at `daf9149` opens "every gate of
catalog-4a has passed on a clean clone (the last run of each passes)".
The quoted words are addendum 1's suggestion, which the status did not
need once every run had ended. The status is right; the account of it
is not. Fix: "H8, a note: the status now says that the last run of each
gate passes", or quote its words.

##### H10 (note; with the commit of this addendum)

The status in std.md ("its addendum 2 on the last runs and the merge is
to come") and the last sentence of "The review" ("Addendum 2 checks
...") speak of this addendum as to come; with its commit they give its
verdict. If main moves on from `8facc96` before the merge into main, the
base session's rules for a merge of main apply again, with `python -m
specfirst.lessons --against origin/main` and the pushcheck of the new
commits.

##### H11 (note; small things, no condition)

- "Two kinds of committed files name the registry's bytes": documents
  quote the two SHA-256 values too (docs/reports/issue-32.review.md,
  repo-1's report and logs, catalog-4a.repo-1.d00e0aa.gate.log, this
  file). No check reads them; "two kinds of committed files that a check
  reads" would be exact.
- The restart paragraph: "the others run again" covers gen-2a, which was
  queued on `3603a84` and had not started; std.md says it rightly ("for
  the first time in this part").
- The merge put "(now 173)" beside "lesson 162" in the last look twice,
  but not beside its other numbers of that time (this file's lines 874,
  903, 912-913 and 972-973: rows 155 to 162). They describe the tree at
  `30c5f15`, the last look's last commit, and are true of it; "The
  review" says the signed passes keep their numbers. Nothing to change.

#### Signature of addendum 2

The conditions for the merge into main still hold. The five runs of
2026-12-11 on `3603a84` passed, so the last run of every gate this part
reaches passes; H5's open point is settled, H7 is met and H8 is
resolved. The merge `8f92f98` conflicts in CLAUDE.md and docs/lessons.md
only, keeps main's lines and this part's rows with their texts, moves
no kit's bytes, and passed the gate catalog-4a on a clean clone, as the
base session's rule for such a merge asks. Must-fix: none. H9 is a
should-fix of one sentence: a condition before the merge into main, and
the commit of this addendum can carry it. H10 and H11 are notes. Signed
on that condition, for `7e4d373`, `8f92f98` and `daf9149`, with main at
`8facc96`.
