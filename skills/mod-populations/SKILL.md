---
name: mod-populations
description: Reading notes v0 for the unit mod-populations (Analysis populations and disposition). For each of its 6 catalog questions, where a protocol or a statistical analysis plan states the decision, the words to look for and the traps. Rendered from the decision catalog specfirst-m1 4 and the house standard open-default@4.
---

# Analysis populations and disposition (mod-populations): reading notes v0

Rendered from the decision catalog `specfirst-m1` version 4 and the house standard `open-default@4` by `specfirst run skills --write`; do not edit by hand. Read `core-reader` first: it says how to record a decision. Here, for every question of the unit: its alternatives with the statement each gives, the house default, and where documents state it.

Questions of this unit: `pop.adsl.subjects`, `pop.randomized.rule`, `pop.safety.rule`, `pop.safety.grouping`, `pop.efficacy.rule`, `disp.status.record`.

## `pop.adsl.subjects`: Which subjects does ADSL hold?

Alternatives:

- `all_dm` (the house default): "ADSL holds every subject in DM."
  Meaning: One record per subject of the demographics domain: a screen failure and a subject who was never assigned to an arm are records of ADSL too.
- `exclude_screen_failures`: "ADSL holds every subject in DM except screen failures."
  Meaning: A screen failure is a subject whose reason for having no arm (DM.ARMNRS) is SCREEN FAILURE; in an SDTM without ARMNRS, a subject whose planned arm code is SCRNFAIL, Scrnfail or scrnfail; or a subject who has a disposition event (a disposition record of the category DISPOSITION EVENT) whose standardized term is SCREEN FAILURE and who is not randomized.
- `disposition_or_dosed`: "ADSL holds every subject with a disposition event of the study and every subject with an exposure record."
  Meaning: A disposition event of the study is a disposition record of the category DISPOSITION EVENT, the one of a screen failure included. An exposure record is any record of the subject in EX.
- `randomized_or_dosed`: "ADSL holds every randomized subject and every subject with an exposure record."
  Meaning: A subject is randomized as the fixed rule of pop.randomized.rule says. An exposure record is any record of the subject in EX.

House default: `all_dm`.

The answer fixes the records of ADSL. Every flag, every later dataset and every count of
"all subjects" starts from them. The alternatives differ for screen failures and for
subjects in DM who never entered the study.

### Where it is stated

- SAP: the section on analysis datasets or on analysis populations ("all enrolled
  subjects", "screen failures are not included in the analysis datasets").
- Data guide or define document of the analysis data, when the kit has one: the description
  of ADSL.
- Protocol: rarely. The definition of "enrolled" in the statistical section can settle it.
- Often not stated at all: many documents define the analysis sets and never say which
  subjects the dataset holds.

### Words to look for

- `all_dm`: "one record per subject in DM", "all subjects in the demographics domain,
  including screen failures", "all screened subjects".
- `exclude_screen_failures`: "screen failures are excluded from ADSL", "all subjects except
  screen failures", "screen failure data are listed only and are not part of the analysis
  datasets".
- `disposition_or_dosed`: "all subjects with a disposition record or exposure to study
  treatment", "all subjects who entered the study".
- `randomized_or_dosed`: "all randomized subjects and all treated subjects", "all subjects
  randomized or dosed".

### Traps

- This is not a population flag. "The safety set holds all treated subjects" says who has
  SAFFL = Y (`pop.safety.rule`), not which subjects ADSL holds. A subject can be a record
  of ADSL with every flag N.
- "Enrolled" is not one of the alternatives by itself. Documents use it for subjects who
  signed consent, for subjects who passed screening and for randomized subjects. Use it only
  where the document defines it in the words of one alternative; otherwise report the
  passage.
- A screen failure is known by the reason for having no arm (DM.ARMNRS = SCREEN FAILURE),
  in an older SDTM by the arm code SCRNFAIL (also written Scrnfail or scrnfail), or by a disposition
  event SCREEN FAILURE (a disposition record of the category DISPOSITION EVENT) without a
  randomization. Do not decide it from the absence of a
  dose.
- Do not decide the rule from the number of records of a reference dataset: two rules can
  give the same count with other subjects.
- Silent documents: use the house default and cite the house standard. The house marks this
  default provisional: the study statistician decides it, so the record stays proposed
  until a person confirms it.

## `pop.randomized.rule`: Who is in the randomized set?

Alternatives:

- `all_randomized` (the house default): "The randomized set holds every randomized subject."
  Meaning: The randomized set is written to ITTFL: the FDA guide calls it the randomized population, often referred to as the intent-to-treat population.
- `randomized_with_postbaseline`, slots test: "The randomized set holds every randomized subject with at least one post-baseline value of the vital sign {test}."
  Meaning: A post-baseline value is a non-missing result dated after the treatment start date. The set is a modified intent-to-treat set (mITT): a predefined part of the randomized set, still written to ITTFL.

House default: `all_randomized`.

The answer fixes the subjects and the column counts of every output on the randomized set,
which documents usually call the intent-to-treat set or the full analysis set.

### Where it is stated

- SAP: section on analysis populations or analysis sets.
- Protocol: statistical section, "analysis populations".
- Almost always stated, under names such as ITT, FAS, randomized set or all randomized.

### Words to look for

- `all_randomized`: "all randomized subjects", "all subjects assigned to a treatment arm",
  "regardless of whether study treatment was received".
- `randomized_with_postbaseline`: "randomized subjects with at least one post-baseline
  assessment of ...", often called modified intent-to-treat. The slot `test` is the test code
  of the vital sign named in that sentence (systolic blood pressure gives SYSBP).

### Traps

- "Randomized and received at least one dose" is a dosing condition, not a post-baseline
  value. It matches no alternative here; report the passage (compare `pop.safety.rule`).
- Post-baseline means dated after the treatment start date. A value on the day of the first
  dose does not count, and "after randomization" is not the same condition.
- The second alternative needs a vital sign. If the required assessment is a questionnaire,
  a laboratory test or "any efficacy assessment", report the passage.
- When the SAP defines both an all-randomized set and a narrower evaluable set, this entry is
  the all-randomized one; the narrower set belongs to `pop.efficacy.rule`.
- Silent documents: use the house default and cite the house standard.

## `pop.safety.rule`: Who is in the safety set?

Alternatives:

- `at_least_one_dose` (the house default): "The safety set holds every subject who received at least one dose of study treatment."
- `randomized_and_dosed` (the house default): "The safety set holds every randomized subject who received at least one dose of study treatment."

House default: it depends on the design: `randomized_and_dosed` for a study where design.randomized holds; `at_least_one_dose` for any other study.

The answer fixes the subjects and the column counts of every safety output. The alternatives
differ only for a subject who was dosed without being randomized.

### Where it is stated

- SAP: section on analysis populations or analysis sets.
- Protocol: statistical section, definition of the safety population.
- Almost always stated; the wording is usually close to ICH E9 section 6.3 (subjects who
  received at least one dose).

### Words to look for

- `at_least_one_dose`: "all subjects who received at least one dose of study treatment", "all
  treated subjects", "all subjects exposed to study drug".
- `randomized_and_dosed`: "all randomized subjects who received at least one dose",
  "randomized and treated subjects".
- Ambiguous between the two: "all subjects exposed to at least one dose of randomized
  treatment" (the FDA guide, section 2.1.1). "Randomized treatment" may mean the trial's
  treatment rather than a test of randomization; report the passage and say which reading
  was taken.
- A protocol written to ICH M11 says "participant" for subject and "study intervention" for
  study treatment: "all participants who received at least one dose of study intervention".

### Traps

- The word "randomized" in the sentence is the whole difference. It means assigned to an arm:
  a planned arm code that is neither screen failure nor not assigned. Pick by the text, even
  though both alternatives give the same set when nobody was dosed without randomization.
- "Received a dose" means that the subject has a treatment start date (`trt.start.source`,
  `trt.date.imputation`). Dispensing of study drug alone is not a dose.
- Added conditions such as "and at least one post-dose safety assessment" match no
  alternative; report the passage.
- Whether the set is grouped as treated or as randomized is `pop.safety.grouping`.
- Silent documents: use the house default and cite the house standard.

## `pop.safety.grouping`: Which treatment groups the safety analyses?

Alternatives:

- `actual` (the house default): "Safety analyses group subjects by actual treatment."
- `planned`: "Safety analyses group subjects by planned treatment."

House default: `actual`.

The answer decides under which column a subject counts in every output on the safety set,
when the treatment received differs from the treatment assigned.

### Where it is stated

- SAP: section on analysis sets, usually the sentence after the definition of the safety set.
- SAP: general conventions on treatment groups; titles or footnotes of the safety shells.
- Protocol: statistical section, safety analyses. Often stated, sometimes only implied.

### Words to look for

- `actual`: "as treated", "according to the treatment actually received", "by actual
  treatment", "by treatment received".
- `planned`: "as randomized", "according to the randomized treatment", "by planned
  treatment", "by assigned treatment", when said of the safety analyses.

### Traps

- "As randomized" said of the efficacy or intent-to-treat analyses says nothing about safety.
  Outputs on another analysis set group by planned treatment whatever is chosen here.
- This entry says which treatment is used, not how the actual treatment is found; that is
  `trt.actual.source`.
- A sentence that all analyses use the randomized treatment does cover safety: choose
  `planned`.
- If protocol and SAP disagree, cite both passages; the SAP, as the later and more detailed
  document, normally governs the analysis.
- Silent documents: use the house default and cite the house standard.

## `pop.efficacy.rule`: Who is efficacy-evaluable?

Alternatives:

- `baseline_and_postbaseline`, slots test: "The efficacy-evaluable set holds every subject of the safety set with a baseline value and at least one post-baseline value of the vital sign {test}."
  Meaning: A baseline value is a non-missing result dated on or before the treatment start date; a post-baseline value is one dated after it.
- `attended_visit`, slots visit: "The efficacy-evaluable set holds every subject of the safety set who attended the visit {visit}."
  Meaning: A subject attended a visit when the subject visits domain (SV) has a record of it.
- `post_baseline_records_of_scales`, slots scales: "The efficacy-evaluable set holds every subject of the safety set with at least one post-baseline record of each of the questionnaires {scales}."
  Meaning: A questionnaire is named by its category (QSCAT), compared exactly; a post-baseline record of it is a record of the questionnaires domain (QS) dated after the treatment start date, whatever its result. No baseline value is asked for.

House default: none. A document states it, or it is asked.

The answer fixes who is in the efficacy-evaluable set, a subset of the safety set, and so
the subjects and column counts of every output on that set.

### Where it is stated

- SAP: section on analysis populations, under names such as efficacy-evaluable, evaluable,
  completers or modified intent-to-treat.
- Protocol: statistical section, "analysis populations".
- The set has no standard definition, so it must be read from the documents.

### Words to look for

- `baseline_and_postbaseline`: "subjects with a baseline and at least one post-baseline
  measurement of ...". The slot `test` is the test code of the vital sign named there
  (systolic blood pressure gives SYSBP, weight gives WEIGHT).
- `attended_visit`: "subjects who attended the Week 8 visit", "subjects who completed the
  Week 24 visit", "completers through Week 24". The slot `visit` is the visit name as the
  schedule of assessments writes it.
- `post_baseline_records_of_scales`: "subjects with at least one post-baseline measure of
  both ADAS-Cog and CIBIC+", "at least one record in QS for each scale after baseline". The
  slot `scales` lists the questionnaire categories (QSCAT) as the questionnaires data write
  them, one per named scale.

### Traps

- Baseline is a value on or before the treatment start date; post-baseline is a value dated
  after it. A value on the day of the first dose is baseline, not post-baseline.
- "Completed the study" or "completed treatment" is a disposition status, not attendance of
  a named visit. Attended means that the subject visits data hold a record of that visit.
- Every alternative starts from the safety set. Sets built on protocol deviations or
  compliance limits match no alternative; report the passage.
- A post-baseline measure of a questionnaire is a record dated after the treatment start
  date, whatever its result; a rule that names a visit number instead ("VISITNUM > 3") gives
  the same set when that visit is the baseline visit, which a reader should check.
- The visit name is compared exactly with the collected visit name; copy it as written.
- Silent documents: when the house standard states no default for this entry, do not guess;
  a person must be asked.

## `disp.status.record`: Which record gives the end-of-study status?

Alternatives:

- `disposition_event` (the house default): "The end-of-study record is the disposition event record of the subject."
  Meaning: The DS record with DSCAT equal to DISPOSITION EVENT. Of several such records the last by DSSEQ is taken.
- `disposition_event_by_subcategory`, slots subcategory: "The end-of-study record is the disposition event record of the subject with the subcategory {subcategory}."
  Meaning: The DS record with DSCAT equal to DISPOSITION EVENT and DSSCAT equal to the named subcategory. Of several such records the last by DSSEQ is taken.

House default: `disposition_event`.

The chosen record gives the end-of-study date and the status completed, discontinued or
ongoing. Rules that fall back on the end-of-study date use the same record.

### Where it is stated

- SAP: section on subject disposition, and definitions of study completion.
- Protocol: sections on completion, discontinuation of treatment and withdrawal from study.
- The choice of record is rarely spelled out; look for whether the study collects separate
  end-of-treatment and end-of-study forms.

### Words to look for

- `disposition_event`: one completion or discontinuation form per subject, "study completion
  status as recorded on the end-of-study page", no split between treatment and study.
- `disposition_event_by_subcategory`: separate records for end of treatment and end of
  study, "disposition is summarized separately for treatment and for study". The slot
  `subcategory` is the subcategory text of the end-of-study record, for example END OF STUDY.

### Traps

- Discontinuation of treatment is not discontinuation from the study. With both collected,
  the plain rule takes the last disposition event by sequence number, which may be either.
- Protocol milestones such as informed consent or randomization are not disposition events
  and never compete.
- Status is COMPLETED only for the term COMPLETED; any other term gives DISCONTINUED, and a
  subject with no such record is ONGOING.
- The subcategory is compared exactly. Use the text the documents or annotated forms give;
  if none is given, report that instead of inventing one.
- Silent documents: use the house default and cite the house standard.
