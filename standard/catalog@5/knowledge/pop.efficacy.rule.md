# Who is efficacy-evaluable? (`pop.efficacy.rule`)

The answer fixes who is in the efficacy-evaluable set, a subset of the safety set, and so
the subjects and column counts of every output on that set.

## Where it is stated

- SAP: section on analysis populations, under names such as efficacy-evaluable, evaluable,
  completers or modified intent-to-treat.
- Protocol: statistical section, "analysis populations".
- The set has no standard definition, so it must be read from the documents.

## Words to look for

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

## Traps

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
