---
name: mod-bds-visits
description: Reading notes v0 for the unit mod-bds-visits (Baseline and analysis visits). For each of its 6 catalog questions, where a protocol or a statistical analysis plan states the decision, the words to look for and the traps. Rendered from the decision catalog specfirst-m1 4 and the house standard open-default@4.
---

# Baseline and analysis visits (mod-bds-visits): reading notes v0

Rendered from the decision catalog `specfirst-m1` version 4 and the house standard `open-default@4` by `specfirst run skills --write`; do not edit by hand. Read `core-reader` first: it says how to record a decision. Here, for every question of the unit: its alternatives with the statement each gives, the house default, and where documents state it.

Questions of this unit: `bds.timepoint.handling`, `bds.baseline.rule`, `bds.window.table`, `bds.window.tiebreak`, `bds.unscheduled.use`, `bds.eot.record`.

## `bds.timepoint.handling`: Are the records of one parameter in one visit analyzed by time point?

Alternatives:

- `one_per_visit` (the house default): "A parameter is analyzed with one time point and one position per visit; vital signs data with records of two time points or two positions of one parameter in one visit are refused."
  Meaning: Baseline, the analysis visits and the end-of-treatment record are taken per parameter. The analysis data set is not built when a subject has, for one parameter in one visit, records of more than one time point (VSTPT) or more than one position (VSPOS); a record without a time point or a position adds none. Several records of one parameter in one visit are otherwise analyzed as bds.window.tiebreak says.
- `per_timepoint`: "A parameter is analyzed per time point: baseline, the analysis visits and the end-of-treatment record are taken for each time point of the parameter."
  Meaning: ATPT and ATPTN carry the collected time point and its number (VSTPT, VSTPTNUM). Each time point of a parameter has its own baseline, its own analysis record of a visit and its own end-of-treatment record; the records without a time point form one more group. The analysis data set is not built when a subject has, for one parameter and time point in one visit, records of more than one position (VSPOS).

House default: `one_per_visit`.

Some studies measure a vital sign several times in one visit: blood pressure lying down
after 5 minutes, then standing after 1 and after 3 minutes. The answer decides whether
those are kept apart, each time point with its own baseline and visits, or whether the
study has one time point per visit.

### Where it is stated

- SAP: section on vital signs or on analysis visits; a by-time-point summary ("supine and
  standing blood pressure are summarized separately").
- Table shells: a column or a row group by position or time point.
- Protocol: the schedule of assessments says how often and in which position a vital sign
  is measured at a visit.
- Define-XML or a dataset specification: ATPT and ATPTN in ADVS.

### Words to look for

- `per_timepoint`: "by time point", "for each position", "supine and standing values are
  summarized separately", ATPT or ATPTN in the analysis data set.
- `one_per_visit`: one measurement per visit, no time point or position in the shells or
  the data; with several records in one visit the SAP names which one is analyzed
  (`bds.window.tiebreak`).

### Traps

- Several records of one time point in one visit are not several time points: a repeated
  measurement goes to `bds.window.tiebreak` under either alternative.
- Under `one_per_visit` data with two time points or two positions of a parameter in one
  visit are refused, not reduced to one record. If the data hold them, the documents
  almost always say how they are analyzed: look again before you keep the default.
- A position that comes with the time point ("after lying down for 5 minutes") is part of
  the time point; two positions at one time point are refused under either alternative.
- Silent documents: use the house default and cite the house standard.

## `bds.baseline.rule`: Which record is the baseline of each parameter?

Alternatives:

- `last_before_first_dose`: "Baseline is the last non-missing value before the first dose, comparing times where both were collected and dates otherwise."
  Meaning: A value is before the first dose when its date is before the treatment start date. A value on that date is before the first dose unless both its time and the time of the first dose were collected and its time is not earlier; such a value, timed at or after the dose, is post-baseline.
- `last_on_or_before_first_dose_date` (the house default): "Baseline is the last non-missing value on or before the treatment start date."
  Meaning: Dates are compared; times are ignored. A value on the treatment start date may be baseline whatever its time, and is never post-baseline.
- `scheduled_baseline_visit`, slots visit: "Baseline is the last non-missing value at the scheduled visit {visit}."
  Meaning: A value dated after the treatment start date is post-baseline, and so is a value on that date at another visit when both its time and the time of the first dose were collected and its time is not earlier.

House default: `last_on_or_before_first_dose_date`.

The baseline record gives the baseline value of each parameter, so it changes every change
from baseline and the Baseline row of the by-visit tables.

### Where it is stated

- SAP: general definitions, "baseline"; sometimes repeated in single analysis sections.
- Protocol: statistical section; schedule of assessments (which visit is called Baseline,
  and footnotes saying that assessments are done before dosing).
- Nearly always stated in the SAP, but often without saying how the dose day is handled.

### Words to look for

- `last_before_first_dose`: "the last non-missing value before the first dose", "prior to
  the first administration of study treatment", "the last pre-dose value".
- `last_on_or_before_first_dose_date`: "the last value on or before the date of first dose",
  "on or prior to Day 1", "up to and including the first dose date".
- `scheduled_baseline_visit`: "baseline is the value at the Baseline visit", "the Screening
  value", "the Day 1 assessment". The slot `visit` is the visit name as the schedule of
  assessments writes it.

### Traps

- Under `last_before_first_dose` a value on the first dose date counts as before the dose,
  unless both its time and the time of the first dose were collected and its time is not
  earlier. A dose-day value without a collected time can therefore be baseline.
- Under `last_on_or_before_first_dose_date` times are ignored: a value taken after dosing on
  the first dose date can become baseline.
- "The Day 1 value, or the screening value if it is missing" does not fit
  `scheduled_baseline_visit`, which uses one visit only. Report the passage with the answer.
- Whether records of unscheduled visits may be baseline is `bds.unscheduled.use`. An average
  of several pre-dose values matches no alternative; report the passage.
- Silent documents: use the house default and cite the house standard.

## `bds.window.table`: How are records assigned to analysis visits?

Alternatives:

- `protocol_windows`, slots windows: "Post-baseline records are assigned to analysis visits by these study day windows: {windows}."
  Meaning: Both limits belong to the window, the target day lies in it, and the windows are listed in ascending order without overlap. A record on a study day outside every window has no analysis visit.
- `midpoint_windows`, slots visits: "Post-baseline records are assigned to the analysis visit with the nearest target day, the earlier visit on a tie: {visits}."
  Meaning: The first window starts on study day 2 and the last one has no upper limit.
- `nominal_visit` (the house default): "Post-baseline records keep their collected visit as the analysis visit."
  Meaning: The target day of the visit is its planned study day (VISITDY). A record of an unscheduled visit has no analysis visit.

House default: `nominal_visit`.

The answer decides under which analysis visit a post-baseline record is summarized, and
whether a record taken off schedule moves to another visit or drops out.

### Where it is stated

- SAP: section on analysis visits or visit windows, usually a table with visit, target day
  and day range; sometimes an appendix.
- Protocol: schedule of assessments, with allowed visit windows such as "+/- 3 days".
- When the SAP has no window table, analyses are usually by the collected (nominal) visit.

### Words to look for

- `protocol_windows`: "assessments are assigned to analysis visits by the windows below",
  with a table that gives a lower and an upper study day per visit. The slot `windows`
  copies each row: visit, target day, first day and last day.
- `midpoint_windows`: "assigned to the visit with the closest target day", "windows run from
  midpoint to midpoint between scheduled visits". The slot `visits` lists each visit with its
  target day.
- `nominal_visit`: "summarized by nominal visit", "by scheduled visit as collected", "no
  windowing will be applied".

### Traps

- The protocol's allowed deviation ("Week 4 +/- 3 days") is a scheduling tolerance for sites.
  It is an analysis window only when a document says that records are assigned to visits by
  it; then target day 29 +/- 3 gives the days 26 to 32.
- Under `protocol_windows` both limits belong to the window, and a record in a gap between
  windows gets no analysis visit. Copy the limits as written; do not close gaps.
- Under `midpoint_windows` the first window starts on study day 2, the last has no upper
  limit, and a tie goes to the earlier visit. Under `nominal_visit` a record of an
  unscheduled visit has no analysis visit.
- Target days follow the study day convention (`date.studyday.origin`): with the first dose
  on day 1, Week 2 is day 15. Use the days the SAP gives; do not compute them from weeks.
- Silent documents: use the house default and cite the house standard.

## `bds.window.tiebreak`: Which record is analyzed when several fall in one analysis visit?

Alternatives:

- `closest_then_earlier`: "Of several records in one analysis visit, the one closest to the target day is analyzed, and the earlier one on a tie."
- `closest_then_later`: "Of several records in one analysis visit, the one closest to the target day is analyzed, and the later one on a tie."
- `last_record` (the house default): "Of several records in one analysis visit, the last one is analyzed."

House default: `last_record`.

The answer picks the one record per subject, parameter and analysis visit that enters the
by-visit summaries when repeats or windowing put several records in one visit.

### Where it is stated

- SAP: section on analysis visits or visit windows, right after the window table; sometimes
  under handling of multiple or repeated measurements.
- Protocol: almost never.
- Often unstated when analyses are by nominal visit.

### Words to look for

- `closest_then_earlier`: "the value closest to the target day is used; if two are equally
  close, the earlier one".
- `closest_then_later`: "the value closest to the scheduled day; in case of a tie, the later
  one" or "the most recent one".
- `last_record`: "the last value within the window", "the latest assessment in the visit
  window is used".

### Traps

- Read the tie rule apart from the main rule. "Closest to the target day" with no tie rule
  leaves the tie unstated: take the tie rule of the house standard, and say that the
  tie rule comes from it.
- Only non-missing values compete. Earlier and later are by date and time, and the sequence
  number breaks a remaining tie.
- Averages of repeated measurements, or the worst value in the window, match no alternative;
  report the passage.
- Whether records of unscheduled visits take part at all is `bds.unscheduled.use`.
- Silent documents: use the house default and cite the house standard.

## `bds.unscheduled.use`: Do records of unscheduled visits compete for baseline and for analysis visits?

Alternatives:

- `compete` (the house default): "Records of unscheduled visits compete for baseline and for analysis visits."
- `excluded`: "Records of unscheduled visits are not used for baseline or for analysis visits."

House default: `compete`.

The answer decides whether a measurement taken at an unscheduled visit can become the
baseline or the analyzed record of a visit, or is kept out of both.

### Where it is stated

- SAP: section on analysis visits or visit windows; general definition of baseline; handling
  of repeated or unscheduled assessments.
- Protocol: rarely; it may say when unscheduled visits can occur.
- Often split over two places: one sentence for baseline, another for by-visit summaries.

### Words to look for

- `compete`: "all assessments, including unscheduled ones, are considered", "scheduled and
  unscheduled values are used for baseline and for visit windows".
- `excluded`: "unscheduled assessments are not used as baseline or in by-visit summaries",
  "only scheduled visits are analyzed", "unscheduled values appear in listings only".

### Traps

- One answer covers baseline and analysis visits together. Many SAPs allow unscheduled
  values for baseline but leave them out of by-visit tables; that mixed rule matches no
  alternative. Report both sentences.
- Unscheduled here means a visit without a planned study day, or one whose name contains
  UNSCHED (fixed rule `unscheduled_visit`); when the SDTM has no VISITDY at all, the name
  alone decides. Do not assume that an early termination or
  end-of-treatment visit is unscheduled in that sense. A SAP that defines unscheduled
  otherwise contradicts the fixed rule: cite it.
- When records keep their collected visit (`bds.window.table`), a record of an unscheduled
  visit gets no analysis visit whatever is chosen here; this entry then still decides
  whether it can be baseline.
- Use of unscheduled values in listings is outside this entry.
- Silent documents: use the house default and cite the house standard.

## `bds.eot.record`: Is there an end-of-treatment record?

Alternatives:

- `last_on_treatment_value` (the house default): "An end-of-treatment record repeats the last non-missing post-baseline value on or before the treatment end date."
  Meaning: The record has the analysis visit End of Treatment, AVISITN 9999 and the derivation type LOV, and carries the unit of the value it repeats. A subject without a treatment end date takes the last post-baseline value.
- `last_analysis_visit`, slots after: "An end-of-treatment record repeats the value of the last analysis visit after analysis visit {after}."
  Meaning: The record repeats the latest non-missing post-baseline value of the last analysis visit whose number (AVISITN) is greater than `after`, whatever its date: the treatment end date is not read. A parameter without such a visit has no end-of-treatment record. The record has the analysis visit End of Treatment, AVISITN 9999 and the derivation type LOV, and carries the unit of the value it repeats.
- `none`: "There is no end-of-treatment record."

House default: `last_on_treatment_value`.

The answer decides whether each subject and parameter gets one extra record, with the
analysis visit End of Treatment, that the by-visit tables can show as a row.

### Where it is stated

- SAP: section on analysis visits or on handling of missing data; table shells that list an
  "End of Treatment" or "Last on-treatment value" row.
- Protocol: rarely; the schedule may have an end-of-treatment visit, which is another thing.
- Often visible only from the visit list of the shells.

### Words to look for

- `last_on_treatment_value`: "the end-of-treatment value is the last post-baseline value on
  or before the date of last dose", "last on-treatment observation", "last observed value on
  treatment" shown as its own time point.
- `last_analysis_visit`: "the end-of-treatment value is the value of the last visit after
  Week N", "last post-baseline visit", an End of Treatment row taken from the last scheduled
  visit whatever the date of last dose; `after` is the number of the analysis visit it must
  come after (Week 2 is 2 when the analysis visits are numbered by week).
- `none`: no derived end-of-treatment time point; "only scheduled visits are summarized".

### Traps

- A collected end-of-treatment visit in the schedule of assessments is not this derived
  record. The derived record repeats an existing value under the analysis visit End of
  Treatment.
- "Endpoint" or "last observation carried forward" rows that take the last post-baseline
  value whatever the treatment end date are another rule; report the passage.
- The value must be post-baseline and on or before the treatment end date
  (`trt.end.source`). A subject without a treatment end date takes the last post-baseline
  value.
- `last_analysis_visit` does not read the treatment end date; `last_on_treatment_value` does.
  A visit after the last dose separates them: report which one the document means.
- An End of Treatment row in `tfl.vs.scope` needs an end-of-treatment record
  (`last_on_treatment_value` or `last_analysis_visit`); check the two answers against each
  other.
- Silent documents: use the house default and cite the house standard.
