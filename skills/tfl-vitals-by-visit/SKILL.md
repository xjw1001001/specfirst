---
name: tfl-vitals-by-visit
description: Reading notes v0 for the unit tfl-vitals-by-visit (Table of vital signs by visit). For each of its 8 catalog questions, where a protocol or a statistical analysis plan states the decision, the words to look for and the traps. Rendered from the decision catalog specfirst-m1 4 and the house standard open-default@4.
---

# Table of vital signs by visit (tfl-vitals-by-visit): reading notes v0

Rendered from the decision catalog `specfirst-m1` version 4 and the house standard `open-default@4` by `specfirst run skills --write`; do not edit by hand. Read `core-reader` first: it says how to record a decision. Here, for every question of the unit: its alternatives with the statement each gives, the house default, and where documents state it.

Questions of this unit: `tfl.output.include`, `tfl.population`, `tfl.columns.arms`, `tfl.columns.total`, `tfl.rounding.rule`, `tfl.decimals.rule`, `tfl.vs.scope`, `tfl.vs.layout`.

## `tfl.output.include`: Is the output part of the planned outputs of the study?

Alternatives:

- `included` (the house default): "The planned outputs include {output}."
- `not_included`: "The planned outputs do not include {output}."
  Meaning: No other decision of the table family applies then.

House default: `included`.

The answer is given once per table family: the demographics table, the adverse event summary
table, the adverse event table by system organ class and preferred term, and the vital signs
table by visit. An output that is not included is not produced, and no other decision of its
family applies.

### Where it is stated

- SAP: list of planned tables, listings and figures, or the contents page of the shells.
- SAP: the sections on demographics, adverse events and vital signs, which say what is
  summarized.
- Protocol: statistical section, in general words only.

### Words to look for

- `included`: the output has a title in the list of planned tables, or the text says that
  the item "will be summarized by treatment group" (for vital signs, by visit).
- `not_included`: the text says the item is listed only ("vital signs will be provided in
  listings"), or a complete list of planned tables has no such table.

### Traps

- Match by content, not by title. An "overview of adverse events" is the adverse event
  summary table; "incidence of adverse events by primary system organ class and preferred
  term" is the table by system organ class and preferred term.
- Absence from a list counts only when the list is clearly complete. A SAP with no list of
  outputs is silent; it does not say that the output is left out.
- A listing or a figure of the same data is not the table.
- Answer each table family on its own; one can be included and another not.
- Silent documents: use the house default and cite the house standard.

## `tfl.population`: Which analysis set does the output use?

Alternatives:

- `safety` (the house default): "The analysis set of {output} is the safety set."
- `randomized`: "The analysis set of {output} is the randomized set."
- `efficacy`: "The analysis set of {output} is the efficacy-evaluable set."

House default: `safety`.

The analysis set fixes which subjects the table counts and the number in each column header.
The answer is given once per table family.

### Where it is stated

- SAP: the section of each analysis ("demographics will be summarized for the ... set"), the
  section on analysis sets, and the title or subtitle line of each table shell.
- Protocol: statistical section, in general words.
- Usually stated for safety tables; for demographics it varies between studies.

### Words to look for

- `safety`: "safety population", "safety analysis set", "all treated subjects".
- `randomized`: "intent-to-treat population", "full analysis set", "all randomized subjects",
  "randomized set".
- `efficacy`: "efficacy-evaluable set", "evaluable population", when it is the set that
  `pop.efficacy.rule` defines.
- A protocol written to ICH M11 says "participant" for subject and "study intervention" for
  study treatment; read them as the same words.

### Traps

- Map the name through the SAP's own definitions, not by the name alone: a "full analysis
  set" is all randomized subjects in one study and a narrower set in another.
- Demographics are often shown on several sets. Take the set of the main demographics table;
  if the text names several and no main one, report the passage.
- If a shell subtitle and the SAP text disagree, cite both passages in the answer.
- "All enrolled" or "all screened" subjects match no alternative; report the passage.
- For the demographics table, the pilot CSR (Table 14-2.01) and ICH E3 section 11.2 use the
  randomized set; the FDA guide's Table 2, the ARS example's demographics analyses
  (AnalysisSet_02_SAF) and cardinal's Table 2 use the safety set. A house may take either;
  its house standard says which.
- Silent documents: the house default depends on the table family; take the default of the
  output's family and cite the house standard.

## `tfl.columns.arms`: In which order are the treatment columns?

Alternatives:

- `ascending_dose_placebo_first` (the house default): "The treatment columns of {output} are in ascending order of dose, with placebo first."
  Meaning: The columns are the planned arms of the design the protocol states, not the arms found in the data: placebo first, then the active arms by their planned dose level, the lowest first. A planned arm that no subject entered is still a column, with a count of 0.
- `protocol_order`: "The treatment columns of {output} are in the order in which the protocol lists the arms."
  Meaning: The columns are the planned arms of the design the protocol states, not the arms found in the data, in the order in which its design section lists them. A planned arm that no subject entered is still a column, with a count of 0.

House default: `ascending_dose_placebo_first`.

The answer fixes the left-to-right order of the treatment columns of the table. It is given
once per table family; the counts do not change.

### Where it is stated

- SAP: general conventions for tables ("treatment groups are displayed in the order ..."),
  and the column headers of the table shells.
- Protocol: the order in which the study design section lists the arms.
- Often shown only by the shells.

### Words to look for

- `ascending_dose_placebo_first`: "placebo, then active doses from lowest to highest",
  "placebo first, followed by increasing dose", shells headed Placebo, Low Dose, High Dose.
- `protocol_order`: "in the order of the treatment arms in the protocol", "as listed in the
  study design", shells that follow the protocol's list of arms where it is not dose order.

### Traps

- "Active treatment first, then placebo" is `protocol_order` only if the protocol lists the
  arms that way. Otherwise it matches no alternative; report the passage.
- When the protocol lists placebo first and the doses ascending, both alternatives give the
  same order. Pick the one the text states.
- An active comparator has no place in a dose order. If the study has one and the text does
  not say where its column goes, report that.
- The columns are the planned arms of the design the protocol states, headed by its names
  of the treatments. They are not read from the data: an arm that no subject entered is
  still a column with a count of 0, and a subject who was titrated or switched treatment
  does not make a new column. This definition is per recommendation, pending SME review
  (SME-72); no public source is named yet for a column of an arm that no subject entered.
- The total column is `tfl.columns.total`, not this entry.
- Silent documents: use the house default and cite the house standard.

## `tfl.columns.total`: Is there a total column?

Alternatives:

- `all_arms`: "A total column of {output} pools all treatment arms."
- `none` (the house default): "There is no total column in {output}."
- `active_arms`, slots control: "A total column of {output} pools the treatment arms other than {control}."
  Meaning: The control is named by its treatment label as the treatment columns show it.

House default: `none`.

The answer decides whether the table has a last column that pools arms, and which arms it
pools. It is given once per table family.

### Where it is stated

- SAP: general conventions for tables, the section of each analysis, and the column headers
  of the table shells ("Total", "Overall", "All Active").
- Protocol: almost never.
- Often shown only by the shells, and often different for demographics and safety tables.

### Words to look for

- `all_arms`: "a total column over all treatment groups", "overall", shell column "Total".
- `none`: "by treatment group" with no total in the shell, "no total column is shown".
- `active_arms`: "all active doses combined", "pooled active", shell column "Total Active".
  The slot `control` is the label of the arm left out, as its column shows it (usually
  Placebo).

### Traps

- "Total" in a shell next to dose columns can mean all arms or all active arms; read the
  header and its footnote before choosing.
- One answer per table family: a total column in the demographics shell says nothing about
  the adverse event tables.
- A table with both a pooled active column and an overall column, or with a pooled column
  that leaves out more than one arm, matches no alternative; report the passage.
- A total column is the last column. If a shell puts it elsewhere, mention that with the
  answer.
- Silent documents: use the house default and cite the house standard.

## `tfl.rounding.rule`: How are displayed numbers rounded?

Alternatives:

- `half_away_from_zero` (the house default): "Displayed numbers in {output} are rounded half away from zero."
- `half_even`: "Displayed numbers in {output} are rounded half to even."

House default: `half_away_from_zero`.

The rule changes a displayed mean, percentage or other statistic only when its exact value
lies halfway between two values that can be displayed. It is given once per table family.

### Where it is stated

- SAP: general conventions for tables or for numerical precision.
- Protocol: never.
- Almost always unstated; "rounded to one decimal" says how far, not how.

### Words to look for

- `half_away_from_zero`: "conventional rounding", "a final 5 is rounded up", "rounded away
  from zero".
- `half_even`: "round half to even", "banker's rounding", "a final 5 is rounded to the
  nearest even digit".

### Traps

- For positive numbers "round half up" and half away from zero agree; for negative numbers
  such as changes from baseline they differ. Treat plain "half up" as `half_away_from_zero`
  and say so in the answer.
- A number is rounded once, from full precision to the displayed decimals. A text that
  rounds a value and then computes from the rounded value describes something else; report
  the passage.
- Truncation ("values are cut to one decimal") matches no alternative.
- The number of decimals is not decided here (`tfl.decimals.rule`, `tfl.percent.format`).
- Silent documents: use the house default and cite the house standard.

## `tfl.decimals.rule`: How many decimals does each statistic have?

Alternatives:

- `relative_to_data` (the house default): "In {output}, the mean and the median have one more decimal than the data, the standard deviation has two more, and the minimum and the maximum have as many as the data."
  Meaning: The decimals of the data are the largest number of decimals among the values summarized in the row. Quartiles are shown as the median is.
- `stated_decimals`, slots mean, sd, median, range: "In {output}, the mean has {mean} decimals, the standard deviation {sd}, the median {median}, and the minimum and the maximum {range}."
  Meaning: Quartiles are shown as the median is.

House default: `relative_to_data`.

The answer fixes the decimals of the mean, standard deviation, median, quartiles, minimum
and maximum in continuous rows. It is given once per table family.

### Where it is stated

- SAP: general conventions for tables ("descriptive statistics are presented with ...").
- SAP table shells: the cell patterns, such as xx.x for a mean and xx.xx for a standard
  deviation.
- Protocol: never.

### Words to look for

- `relative_to_data`: "mean and median to one more decimal place than the collected data,
  standard deviation to two more, minimum and maximum to the same number as the data".
- `stated_decimals`: fixed numbers, such as "means are shown to 1 decimal and standard
  deviations to 2". The slots `mean`, `sd`, `median` and `range` are the decimals stated for
  the mean, the standard deviation, the median, and the minimum and maximum.

### Traps

- A relative rule with other offsets (for example the standard deviation to one more decimal
  than the data, not two) matches neither alternative; report the passage.
- Under `relative_to_data` the decimals of the data are the largest number of decimals among
  the values summarized in the row, not the decimals the form allows.
- Shell patterns such as xx.x are sketches. Use them for `stated_decimals` only when the SAP
  says that the shells fix the precision, and only if all four slots can be filled.
- One number serves minimum and maximum; quartiles are shown as the median is.
- Silent documents: use the house default and cite the house standard.

## `tfl.vs.scope`: Which parameters and analysis visits does the vital signs table show?

Alternatives:

- `stated_lists`, slots parameters, visits: "The vital signs table by visit shows the parameters {parameters} at the analysis visits {visits}."
  Meaning: Parameters are named by their code (PARAMCD) and visits by their analysis visit (AVISIT), each in the order of the list. Baseline and End of Treatment are analysis visits.

House default: none. A document states it, or it is asked.

The two lists fix the parameters and the analysis visits of the vital signs table by visit,
each in the order given. Anything left out of a list is not shown.

### Where it is stated

- SAP: vital signs section ("the following vital signs will be summarized by visit").
- SAP table shells: parameter headings and visit rows of the vital signs table.
- Protocol: schedule of assessments (when vital signs are measured) and the vital signs
  section (which measurements are taken).

### Words to look for

- `stated_lists`: a sentence or shell that names the measurements and the time points. The
  slot `parameters` holds the parameter codes in order (systolic blood pressure SYSBP,
  diastolic blood pressure DIABP, pulse rate PULSE, weight WEIGHT). The slot `visits` holds
  the analysis visit names in order, such as Baseline, Week 2, End of Treatment.

### Traps

- The schedule of assessments says when vital signs are collected, not which visits the
  table shows. Use it only if the SAP says "at each scheduled visit", and then list the
  visits that the schedule names.
- Baseline and End of Treatment are analysis visits and must be listed to appear. An End of
  Treatment row needs the end-of-treatment record to exist (`bds.eot.record`).
- Visit names must equal the analysis visit names: those of the window table when
  `bds.window.table` has one, otherwise the collected visit names.
- "All vital signs" or "each visit" with no names leaves the slots open; report that.
- Silent documents: when the house standard states no default for this entry, do not guess
  the lists; a person must be asked.

## `tfl.vs.layout`: How are the observed value and the change from baseline arranged?

Alternatives:

- `side_by_side` (the house default): "The vital signs table by visit shows the observed value and the change from baseline side by side."
- `stacked`: "The vital signs table by visit shows the observed value and the change from baseline in separate blocks."

House default: `side_by_side`.

The answer fixes the arrangement of the vital signs table by visit: observed values and
changes from baseline next to each other, or in separate blocks. The numbers are the same.

### Where it is stated

- SAP table shells: the layout of the vital signs table is the main source.
- SAP: vital signs section ("observed values and changes from baseline will be presented").
- Protocol: never. The text alone rarely settles it.

### Words to look for

- `side_by_side`: a shell with "Observed" and "Change from baseline" column groups next to
  each other and one row per visit; "presented alongside".
- `stacked`: a shell with a block of observed values followed by a block of changes from
  baseline; "presented separately", "in a separate section of the table".

### Traps

- "Observed values and changes from baseline will be summarized" names the content, not the
  arrangement. Without a shell or a clear word, the entry is silent.
- Two separate tables, one of observed values and one of changes, are not the same thing as
  `stacked`, which is one table with two blocks. Report the passage with the answer.
- Change from baseline is shown for post-baseline visits only in both alternatives; an empty
  change cell at Baseline is not a sign of either layout.
- Silent documents: use the house default and cite the house standard.
