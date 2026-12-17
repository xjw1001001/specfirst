---
name: tfl-demographics
description: Reading notes v0 for the unit tfl-demographics (Table of demographic and baseline characteristics). For each of its 13 catalog questions, where a protocol or a statistical analysis plan states the decision, the words to look for and the traps. Rendered from the decision catalog specfirst-m1 4 and the house standard open-default@4.
---

# Table of demographic and baseline characteristics (tfl-demographics): reading notes v0

Rendered from the decision catalog `specfirst-m1` version 4 and the house standard `open-default@4` by `specfirst run skills --write`; do not edit by hand. Read `core-reader` first: it says how to record a decision. Here, for every question of the unit: its alternatives with the statement each gives, the house default, and where documents state it.

Questions of this unit: `tfl.output.include`, `tfl.population`, `tfl.columns.arms`, `tfl.columns.total`, `tfl.denominator`, `tfl.percent.format`, `tfl.quantile.definition`, `tfl.rounding.rule`, `tfl.decimals.rule`, `tfl.pvalue.format`, `tfl.demog.rows`, `tfl.demog.stats`, `tfl.tests.include`.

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

- `safety`: "The analysis set of {output} is the safety set."
- `randomized` (the house default): "The analysis set of {output} is the randomized set."
- `efficacy`: "The analysis set of {output} is the efficacy-evaluable set."

House default: `randomized`.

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

- `all_arms` (the house default): "A total column of {output} pools all treatment arms."
- `none`: "There is no total column in {output}."
- `active_arms`, slots control: "A total column of {output} pools the treatment arms other than {control}."
  Meaning: The control is named by its treatment label as the treatment columns show it.

House default: `all_arms`.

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

## `tfl.denominator`: What is the denominator of a percentage?

Alternatives:

- `analysis_set_per_column` (the house default): "Percentages in the demographics table are based on the number of subjects of the analysis set in the column."
- `subjects_with_data`: "Percentages in the demographics table are based on the number of subjects with a non-missing value in the column."

House default: `analysis_set_per_column`.

The answer changes every percentage of a categorical row of the demographics table in which
some subjects have no value.

### Where it is stated

- SAP: general conventions for tables ("percentages are based on ..."); footnotes of the
  demographics shell.
- Protocol: almost never.
- Frequently stated once for all tables, sometimes not at all.

### Words to look for

- `analysis_set_per_column`: "percentages are based on the number of subjects of the analysis
  set in each treatment group", "the denominator is the N of the column header".
- `subjects_with_data`: "percentages are based on the number of subjects with non-missing
  data", "subjects with a missing value are left out of the denominator".

### Traps

- Capital N against small n: by common usage N is the column total and n the number with
  data, but check the footnote that defines them before relying on it.
- A "Missing" row in the shell does not decide it. Use a stated rule; if there is none, the
  entry is silent.
- A convention written for adverse event tables (percent of subjects of the safety set) says
  nothing here; this entry is for the demographics table only.
- Silent documents: use the house default and cite the house standard.

## `tfl.percent.format`: How are percentages displayed?

Alternatives:

- `one_decimal_zero_blank`, slots decimals: "The number of decimals of percentages in {output} is {decimals}, and a count of zero is shown without a percentage."
  Meaning: With 0 decimals a percentage is a whole number. A count above zero always has its percentage.
- `one_decimal_always` (the house default), slots decimals: "The number of decimals of percentages in {output} is {decimals}, and a count of zero is shown with its percentage."
  Meaning: With 0 decimals a percentage is a whole number. A count of zero shows a percentage of zero with the same decimals.

House default: `one_decimal_always`, decimals 1.

The answer decides how many decimals a percentage has, and what a cell with a count of
zero shows: the count alone, or the count with its percentage. It is given once per table
family.

### Where it is stated

- SAP: general conventions for tables and the notes to the table shells.
- Protocol: never.
- Often unstated, or visible only in the layout of a shell.

### Words to look for

- The decimals: "percentages are shown to one decimal place", "rounded to the nearest whole
  percent" (0 decimals), "xx.x" or "xx" in the shells.
- `one_decimal_zero_blank`: "no percentage is shown for a count of zero", shell cells
  written "0" where others are "xx (xx.x)".
- `one_decimal_always`: zero cells written "0 (0.0)", or "a percentage is always
  displayed".

### Traps

- The IDs of the alternatives say "one decimal" for historical reasons (catalog@1); from
  catalog@2 the decimals are the slot `decimals`, 0 to 2.
- "One decimal place" alone does not say what happens at zero. Use the house default for
  the zero, take the decimals from the document, and say that only the decimals were
  stated.
- One document may use whole numbers in one table and one decimal in another (the pilot:
  Table 14-2.01 and Table 14-5.01): the decision is per table family.
- Special displays such as "(<1%)" for a small percentage that rounds to 0, or "100" without
  a decimal, are not covered; report them.
- A shell is a layout sketch: "xx (xx.x)" in every cell does not prove that a zero count gets
  a percentage.
- Silent documents: use the house default and cite the house standard.

## `tfl.quantile.definition`: Which quantile definition gives the median and the quartiles?

Alternatives:

- `sas5` (the house default): "Quantiles in the demographics table follow SAS definition 5 (R type 2), the empirical distribution function with averaging."
- `r7`: "Quantiles in the demographics table follow R type 7, linear interpolation of the order statistics."

House default: `sas5`.

The definition changes the first and third quartile of small groups. From catalog@2 it is
given for the demographics table only, the one table that can show quartiles.

### Where it is stated

- SAP: general conventions, the section on statistical software, or a note on descriptive
  statistics.
- Protocol: never.
- Almost always unstated; at most the software and its version are named.

### Words to look for

- `sas5`: "SAS default percentile definition", "definition 5", "empirical distribution
  function with averaging", "R type 2".
- `r7`: "R default quantile type", "type 7", "linear interpolation of the order statistics".

### Traps

- Naming the software is not naming the definition. "Analyses are done in SAS" or "in R"
  leaves this entry silent unless the text says that the default percentiles are used.
- Other definitions (SAS definitions 1 to 4, R types other than 2 and 7) match no
  alternative; report the passage.
- The median is the same under both alternatives; they differ in the quartiles. A text that
  defines only the median does not settle this entry, and a definition for the vital signs
  table changes nothing (it shows no quartile).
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

## `tfl.pvalue.format`: How are p-values displayed?

Alternatives:

- `three_decimals` (the house default): "P-values in the demographics table have three decimals, and a value below 0.001 is shown as <0.001."
- `four_decimals`: "P-values in the demographics table have four decimals, and a value below 0.0001 is shown as <0.0001."

House default: `three_decimals`.

The answer fixes the decimals of the p-value column of the demographics table and the text
shown for a very small p-value. It matters only when treatments are compared there.

### Where it is stated

- SAP: general conventions for tables ("p-values are presented to ... decimal places").
- SAP table shells: the pattern of the p-value column, such as 0.xxx.
- Protocol: never.

### Words to look for

- `three_decimals`: "p-values are reported to three decimal places", "values below 0.001 are
  shown as <0.001", shell pattern 0.xxx.
- `four_decimals`: "p-values are reported to four decimal places", "values below 0.0001 are
  shown as <0.0001", shell pattern 0.xxxx.

### Traps

- Decimals and lower limit go together in each alternative. Four decimals with "<0.001", or
  a rule to print a very small value as 0.000, match neither; report the passage. Decimals
  stated with no word on small values select the alternative with those decimals.
- Conventions for large p-values (">0.999") and for marks of significance are not covered.
- When treatments are not compared (`tfl.tests.include`) there is no p-value column and
  this answer changes nothing; still record what the documents state.
- A convention stated for all p-values of the study covers the demographics table; one
  stated for a single analysis does not.
- Silent documents: use the house default and cite the house standard.

## `tfl.demog.rows`: Which characteristics does the demographics table show, in which order?

Alternatives:

- `stated_list`, slots rows: "The rows of the demographics table are, in this order, {rows}."
  Meaning: Each row is named by its variable of the subject-level dataset: AGE, AGEGR1, SEX, RACEGR1, ETHNIC, HEIGHTBL, WEIGHTBL or BMIBL.

House default: none. A document states it, or it is asked.

The list fixes the rows of the demographics table and their order. A characteristic left
out of the list is not shown.

### Where it is stated

- SAP: section on demographics and baseline characteristics, usually a sentence or a bullet
  list of the characteristics summarized.
- SAP table shells: the row labels of the demographics table, top to bottom.
- Protocol: statistical section, in general words ("age, sex, race and other
  characteristics").

### Words to look for

- `stated_list`: "the following will be summarized: age, sex, race, ...". The slot `rows`
  names each characteristic by its variable, in the stated order: age in years is AGE, age
  group AGEGR1, sex SEX, race RACEGR1, ethnicity ETHNIC, baseline height HEIGHTBL, baseline
  weight WEIGHTBL, baseline body mass index BMIBL.

### Traps

- Age and age group are two rows. "Age (years)" with descriptive statistics is AGE; "age
  category" or "<65, >=65" is AGEGR1. Include each only if the text has it.
- Race is the row RACEGR1 whether or not small categories are pooled (`demo.race.pooling`).
- Only the eight characteristics above can be rows. Others (country, disease history,
  baseline scores) cannot be expressed; report them with the answer, do not drop them
  silently.
- Take the order from the shell if there is one, otherwise from the order of the sentence.
- Silent documents, or only "demographics will be summarized": do not guess a list.
  This entry has no house default; a person must be asked.

## `tfl.demog.stats`: Which statistics do the continuous rows show?

Alternatives:

- `n_mean_sd_median_min_max` (the house default): "Continuous rows of the demographics table show n, mean, standard deviation, median, minimum and maximum."
- `with_quartiles`: "Continuous rows of the demographics table show n, mean, standard deviation, median, first and third quartile, minimum and maximum."

House default: `n_mean_sd_median_min_max`.

The answer decides whether continuous rows of the demographics table (age, height, weight,
body mass index) show the first and third quartile next to the other statistics.

### Where it is stated

- SAP: general conventions ("continuous variables are summarized by ...").
- SAP table shells: the statistic labels under a continuous row of the demographics table.
- Protocol: statistical section, sometimes in the same words. Usually stated somewhere.

### Words to look for

- `n_mean_sd_median_min_max`: "n, mean, standard deviation, median, minimum and maximum",
  "number of observations, mean, SD, median and range".
- `with_quartiles`: the same list with "first and third quartiles", "Q1 and Q3", "25th and
  75th percentiles" or "interquartile range".

### Traps

- "Range" means minimum and maximum. "Interquartile range" selects `with_quartiles`, which
  shows the two quartiles, not their difference.
- Other sets (with standard error, coefficient of variation, geometric mean or the number
  missing) match no alternative; report the passage.
- A general convention applies to the demographics table unless its shell shows otherwise;
  if text and shell disagree, cite both passages.
- This entry is for the demographics table only; it does not decide the vital signs table.
- Silent documents: use the house default and cite the house standard.

## `tfl.tests.include`: Are treatments compared in the demographics table?

Alternatives:

- `none` (the house default): "The demographics table shows no comparison between treatments."
- `anova_chisq`: "The demographics table compares treatments by analysis of variance for continuous rows and by the chi-square test for categorical rows."
- `anova_fisher`: "The demographics table compares treatments by analysis of variance for continuous rows and by Fisher's exact test for categorical rows."

House default: `none`.

The answer decides whether the demographics table has a p-value column after the treatment
columns, and which tests fill it.

### Where it is stated

- SAP: section on demographics and baseline characteristics; footnotes of the table shell.
- Protocol: statistical section, baseline comparability, if mentioned at all.
- Many SAPs say outright that no formal comparison of baseline data is made.

### Words to look for

- `none`: "no statistical testing of baseline characteristics", "summarized descriptively
  only", a shell without a p-value column.
- `anova_chisq`: "continuous variables are compared by analysis of variance, categorical
  variables by the chi-square test".
- `anova_fisher`: "analysis of variance for continuous variables and Fisher's exact test for
  categorical variables".

### Traps

- The analysis of variance is one-way, with treatment as the only factor. A model with site
  or strata, a t-test or a rank-based test matches no alternative; report the passage.
- "Chi-square test, or Fisher's exact test when expected counts are small" is a conditional
  rule that neither alternative expresses; report the passage.
- A stratified test for categorical data is not the chi-square test meant here.
- Tests named for efficacy endpoints do not say that demographics are tested.
- Silent documents: use the house default and cite the house standard.
