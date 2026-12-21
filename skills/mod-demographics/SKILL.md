---
name: mod-demographics
description: Reading notes v0 for the unit mod-demographics (Demographics and baseline characteristics). For each of its 4 catalog questions, where a protocol or a statistical analysis plan states the decision, the words to look for and the traps. Rendered from the decision catalog specfirst-m1 4 and the house standard open-default@4.
---

# Demographics and baseline characteristics (mod-demographics): reading notes v0

Rendered from the decision catalog `specfirst-m1` version 4 and the house standard `open-default@4` by `specfirst run skills --write`; do not edit by hand. Read `core-reader` first: it says how to record a decision. Here, for every question of the unit: its alternatives with the statement each gives, the house default, and where documents state it.

Questions of this unit: `demo.age.groups`, `demo.race.pooling`, `demo.baseline.record`, `demo.bmi.rule`.

## `demo.age.groups`: Which age groups are used?

Alternatives:

- `lt65_65to80_gt80`: "Age groups are below 65, 65 to 80 (80 included), and above 80 years."
  Meaning: The groups are labelled <65, 65-80 and >80. An age of exactly 80 is in 65-80.
- `lt65_ge65` (the house default): "Age groups are below 65 years, and 65 years and above."
  Meaning: The groups are labelled <65 and >=65.
- `stated_cuts`, slots cuts: "Age groups start at the ages {cuts} years, with one more group below the first of them."
  Meaning: For the cuts 18 and 65 the groups are labelled <18, 18-<65 and >=65. An age equal to a cut is in the group that starts there.

House default: `lt65_ge65`.

The answer fixes the age group of each subject, hence the rows of the age group block of the
demographics table and any analysis by age group.

### Where it is stated

- SAP: section on demographics and baseline characteristics; section on subgroups.
- SAP table shells: the row labels under "Age group".
- Protocol: rarely, unless age is a stratification factor or a planned subgroup.

### Words to look for

- `lt65_65to80_gt80`: three groups "<65, 65-80, >80", "below 65, 65 to 80, above 80 years".
- `lt65_ge65`: two groups "<65 and >=65", "under 65 versus 65 and older", "elderly (65 years
  and above) versus younger subjects".
- `stated_cuts`: any other grouping, for example "<18, 18 to <65, >=65" or "<40, >=40". The
  slot `cuts` lists, in ascending order, the ages at which a group starts (18 and 65 in the
  first example, 40 in the second).

### Traps

- Read the limits exactly. In `lt65_65to80_gt80` an age of exactly 80 is in 65-80. Under
  `stated_cuts` an age equal to a cut is in the group that starts there.
- "65 to <80, >=80" or "65-79, >=80" is not the three-group alternative; it is `stated_cuts`
  with 65 and 80.
- There is always one more group below the first cut. In a study of adults, groups written
  "18-64, 65-74, >=75" are the cuts 65 and 75; do not add the lowest eligible age as a cut.
- Age groups used to stratify the randomization need not be the groups of the table.
- Silent documents: use the house default and cite the house standard.

## `demo.race.pooling`: Are race categories regrouped?

Alternatives:

- `not_pooled` (the house default): "Race categories are shown as collected and are not pooled."
- `fixed_groups`, slots other, map: "Race is grouped by a stated map, and a value the map does not name is grouped as {other}: {map}."
  Meaning: Each collected value of RACE that the map names goes to its group; any other collected value goes to the group named first in the sentence. A subject without a race has no group. The groups are written to RACEGR1.

House default: `not_pooled`.

The answer decides whether the race rows of the demographics table show every collected
category or regroup them by a stated map (RACEGR1).

### Where it is stated

- SAP: section on demographics and baseline characteristics; footnotes of the table shell.
- Protocol: almost never.
- Usually unstated; a regrouping is the exception.

### Words to look for

- `not_pooled`: "race will be summarized as collected", "all race categories are presented",
  a shell that lists every category of the case report form.
- `fixed_groups`: "race will be grouped as White and Non-white", "categories: White, Black,
  Other", a shell with fewer race rows than the case report form has values. The slot `map`
  lists each named value with its group, and `other` is the group of every other value.

### Traps

- Pooling below a count ("categories with fewer than 5 subjects will be combined") matches no
  alternative of this version (catalog@1 had one without a public source, removed in
  catalog@2). Report the passage.
- A regrouping that gives no group for the values it does not name leaves `other` open:
  report that it is missing instead of choosing one.
- The map names the collected values of RACE as SDTM writes them (WHITE, BLACK OR AFRICAN
  AMERICAN), not the labels of a table.
- Pooling by a percentage matches no alternative. Report the passage.
- Silent documents: use the house default and cite the house standard.

## `demo.baseline.record`: Which record gives baseline weight and height?

Alternatives:

- `last_on_or_before_first_dose` (the house default): "Baseline weight and height are the last non-missing values on or before the treatment start date."
  Meaning: The last value is the latest by the collected date and time; of the values of one day, a value without a collected time comes before those with a time, and the highest VSSEQ breaks a remaining tie. A value on the treatment start date counts whatever its time, as for the baseline of ADVS under bds.baseline.rule/last_on_or_before_first_dose_date, so that the two baselines agree. A subject without a treatment start date has no baseline weight and height.
- `at_visit`, slots visit: "Baseline weight and height are the non-missing values at the visit {visit}."
  Meaning: Of several values at the visit the highest VSSEQ is taken.

House default: `last_on_or_before_first_dose`.

The answer picks the weight and height values shown in the demographics table and used for
the body mass index at baseline.

### Where it is stated

- SAP: section on demographics and baseline characteristics; general definition of baseline.
- Protocol: schedule of assessments, the visits at which weight and height are measured
  (height is often measured at screening only).
- Often covered only by the general baseline definition of the SAP.

### Words to look for

- `last_on_or_before_first_dose`: "the last available value on or before the first dose
  date", "the last value prior to or on the day of first study treatment".
- `at_visit`: "the screening value is used", "height and weight as measured at the Screening
  visit", "the Day 1 measurement". The slot `visit` is the visit name as the schedule of
  assessments writes it.

### Traps

- "On or before" compares dates: a value on the first dose date counts. This entry has no
  alternative that uses the time of the dose and none that leaves out the first dose date;
  if the text requires either for weight and height, say so in the answer.
- One rule serves both weight and height. "Screening height and Day 1 weight" names two
  visits and matches no alternative; report the passage.
- A general baseline definition in the SAP covers weight and height unless the demographics
  section names a visit. The baseline of by-visit parameters is `bds.baseline.rule`.
- The visit name is compared exactly with the collected visit name; copy it as written.
- Silent documents: use the house default and cite the house standard.

## `demo.bmi.rule`: How is baseline body mass index obtained?

Alternatives:

- `derived` (the house default): "Baseline body mass index is derived from baseline weight and height, at full precision."
  Meaning: Weight in kg divided by the square of height in m, with height collected in cm and divided by 100; weight in kg and height in cm are assumed. The value is kept at full precision: a table rounds it once, at display (PLAN.md section 7.2).
- `as_collected`: "Baseline body mass index is the collected body mass index, selected by the rule for baseline weight and height."
  Meaning: The collected value is the vital sign with VSTESTCD equal to BMI.
- `derived_rounded`, slots decimals: "Baseline body mass index is derived from baseline weight and height and stored rounded half away from zero; its number of decimals is {decimals}."
  Meaning: Derived as for the alternative derived, then rounded once, when it is stored in ADSL, to that number of decimals; a value exactly halfway is rounded away from zero. Where the value is stored at full precision, the alternative is derived.

House default: `derived`.

The answer decides whether the body mass index in the demographics table is computed from
baseline weight and height or taken from the value recorded at the site.

### Where it is stated

- SAP: section on demographics and baseline characteristics, often as a formula; sometimes a
  list of derived variables.
- Protocol: schedule of assessments or vital signs section, if body mass index is collected.
- Often unstated when the index is simply listed among the characteristics.

### Words to look for

- `derived`: "BMI will be calculated as weight (kg) divided by height (m) squared", "derived
  from baseline weight and height", any formula.
- `as_collected`: "BMI as recorded on the case report form", "as reported by the site", "the
  collected value is used and not recalculated".
- `derived_rounded`: the formula with a precision of the stored value, "BMIBL rounded to one
  decimal", a Define-XML item with `SignificantDigits="1"`. The slot `decimals` is that
  number.

### Traps

- A protocol that has sites calculate the index for an inclusion criterion does not say that
  the table uses that value. Only a statement about the analysis counts.
- `derived` uses the baseline weight and height of `demo.baseline.record` and keeps the value
  at full precision (catalog@1 rounded it to one decimal in ADSL); a stored precision is
  `derived_rounded`. The decimals a table shows are `tfl.decimals.rule`, not this entry.
- `derived_rounded` rounds a tie away from zero. A document that states another tie rule
  (to even) matches no alternative; report the passage.
- Weight in kg and height in cm are assumed; other units are not converted.
- `as_collected` selects the collected value by the same rule as baseline weight and height
  (`demo.baseline.record`); it is not the screening value by default.
- A formula written with height in cm and a factor of 10000 is the same rule as `derived`.
- Silent documents: use the house default and cite the house standard.
