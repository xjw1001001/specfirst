---
name: tfl-ae-soc-pt
description: Reading notes v0 for the unit tfl-ae-soc-pt (Table of adverse events by system organ class and preferred term). For each of its 9 catalog questions, where a protocol or a statistical analysis plan states the decision, the words to look for and the traps. Rendered from the decision catalog specfirst-m1 4 and the house standard open-default@4.
---

# Table of adverse events by system organ class and preferred term (tfl-ae-soc-pt): reading notes v0

Rendered from the decision catalog `specfirst-m1` version 4 and the house standard `open-default@4` by `specfirst run skills --write`; do not edit by hand. Read `core-reader` first: it says how to record a decision. Here, for every question of the unit: its alternatives with the statement each gives, the house default, and where documents state it.

Questions of this unit: `tfl.output.include`, `tfl.population`, `tfl.columns.arms`, `tfl.columns.total`, `tfl.percent.format`, `tfl.rounding.rule`, `tfl.ae.socpt.sort`, `tfl.ae.socpt.threshold`, `tfl.ae.socpt.counts`.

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

## `tfl.ae.socpt.sort`: How are system organ classes and preferred terms sorted?

Alternatives:

- `alphabetical` (the house default): "System organ classes and preferred terms are sorted alphabetically."
- `descending_frequency_total`: "System organ classes and preferred terms are sorted by descending frequency over all arms, and alphabetically on a tie."
- `soc_alpha_pt_descending_in_column`, slots column: "System organ classes are sorted alphabetically, and preferred terms within them by descending frequency in the column {column}, and alphabetically on a tie."
  Meaning: The column is a treatment arm by its label, or Total for all arms together.

House default: `alphabetical`.

The answer fixes the order of the rows of the adverse event table by system organ class and
preferred term. The counts do not change.

### Where it is stated

- SAP: adverse event section or general conventions for tables.
- SAP table shells: a note under the adverse event table ("sorted by ...").
- Protocol: never. Often stated, but the column that drives the order is often left out.

### Words to look for

- `alphabetical`: "system organ classes and preferred terms in alphabetical order".
- `descending_frequency_total`: "by decreasing frequency in the total column", "by descending
  overall incidence", "most frequent first over all treatment groups", for organ classes and
  terms alike.
- `soc_alpha_pt_descending_in_column`: "organ classes alphabetically, preferred terms by
  decreasing frequency in the high dose group", "within each body system, terms by descending
  incidence in the total column". The slot `column` is the arm's label, or Total.

### Traps

- "By decreasing frequency" with no column named does not say which column drives the order;
  report that the column is not stated.
- Sorting by the risk difference (the FDA guide, section 2.2) matches no alternative of this
  version; report the passage.
- Frequency is the number of subjects, not of events; a tie is broken alphabetically.
  Preferred terms are sorted within their system organ class in every alternative.
- Alphabetical order compares the upper-cased text, then the text itself.
- A fixed, internationally agreed order of organ classes is not alphabetical order.
- Silent documents: use the house default and cite the house standard.

## `tfl.ae.socpt.threshold`: Is there a display threshold for preferred terms?

Alternatives:

- `none` (the house default): "Every preferred term with at least one event is shown."
- `min_percent_any_arm`, slots percent: "A preferred term is shown only when at least {percent} percent of the subjects of an arm have it."
  Meaning: The percentage is taken at full precision in each treatment column. A system organ class is shown when one of its terms is shown; its own row still counts every subject with an event in the class.
- `min_percent_overall`, slots percent: "A preferred term is shown only when at least {percent} percent of the subjects of all arms together have it."
  Meaning: The percentage is the subjects with the term in all treatment columns together over the subjects of those columns, at full precision. A total column does not enter: it may leave out an arm. A system organ class is shown when one of its terms is shown; its own row still counts every subject with an event in the class.

House default: `none`.

The answer decides whether rare preferred terms are left out of the adverse event table by
system organ class and preferred term, and in which subjects the percentage is taken.

### Where it is stated

- SAP: adverse event section, where the tables are described ("common adverse events").
- SAP table shells: the title of the table ("... in at least 5% of subjects in either
  group").
- Protocol: never. The main table usually has no threshold.

### Words to look for

- `none`: "all treatment-emergent adverse events are summarized by system organ class and
  preferred term", no cut-off in the title.
- `min_percent_any_arm`: the sentence names the arms one by one: "preferred terms reported
  by at least 5% of subjects in at least one treatment group", "in 5% or more of subjects
  in either arm", "in one or more arms". The slot `percent` is the stated percentage.
- `min_percent_overall`: the sentence names all subjects as one group: "by at least 5% of
  all subjects, the treatment groups combined", "at least 5% overall", "in the total
  column".

### Known ambiguous wording

- `threshold_without_arm`: a threshold that names no arm ("adverse events occurring at a
  frequency of at least 5%", "common adverse events (>= 5%)"), or one that says "in any
  treatment group" and nothing more, in a display that compares arms. Public sources read
  these words in three ways: in any arm (`min_percent_any_arm`), in all arms together
  (`min_percent_overall`), and per comparison of an arm with the control, in either of the
  two arms compared. Do not pick one. Record the decision with the status `asked`, quote
  the sentence, and ask one question that lists the three readings.
- It is settled without a question only when something else in the documents says which
  subjects are meant: a table shell or a title that names the arms ("in either treatment
  group", "in all subjects combined"), a worked example with counts, or a second sentence
  that states the rule in the words of one alternative. Cite that place too.
- The reading "per comparison" has no alternative in this version: the table of this family
  has one set of rows for all arms. When the study's answer is that reading, record it as
  the answer says and report it; it is not `min_percent_any_arm` by another name once a
  display has one part per comparison.

### Traps

- "At least 5%" includes 5. "More than 5%" does not, and matches no alternative as written;
  report the passage if the limit is exclusive.
- The percentage is taken at full precision: a term at 4.96% is below 5 even though it
  displays as 5.0.
- In all arms together, a term that 6% of one arm and 3% of the two others have (13 of 300,
  4.3%) is below 5; in any arm it is shown. The two rules differ whenever a term is frequent
  in one arm only.
- Many SAPs plan a full table and a separate table of common events. This entry is about the
  main table of the family; a threshold that belongs only to an extra table does not apply.
- A system organ class is shown when one of its terms is shown, and its own row still counts
  every subject with an event in the class.
- Silent documents: use the house default and cite the house standard. A sentence in the
  ambiguous wording above is not silence: the default does not apply to it.

## `tfl.ae.socpt.counts`: Does the table count subjects, events or both?

Alternatives:

- `subjects` (the house default): "The adverse event table by system organ class and preferred term counts subjects."
- `subjects_and_events`: "The adverse event table by system organ class and preferred term counts subjects and events."
  Meaning: The number of events follows the subjects and their percentage in each cell.

House default: `subjects`.

The answer decides whether each cell of the adverse event table by system organ class and
preferred term shows only subjects with their percentage, or also the number of events.

### Where it is stated

- SAP: adverse event section ("number and percentage of subjects", "number of events").
- SAP table shells: the cell pattern and column sub-headers, such as "n (%)" or "n (%) E".
- Protocol: statistical section, in general words.

### Words to look for

- `subjects`: "number and percentage of subjects with at least one event", "a subject is
  counted once per preferred term", cell pattern "n (%)".
- `subjects_and_events`: "number of subjects, percentage and number of events", cell pattern
  "n (%) E", "the number of occurrences is also shown".

### Traps

- "Incidence of adverse events" still means subjects. Only an explicit number of events or
  occurrences in the same table selects `subjects_and_events`.
- A subject with several events of one term counts once as a subject and once per event in
  the number of events. The percentage is of subjects.
- A separate table of event counts or of exposure-adjusted rates is another output. A table
  of events only matches no alternative; report the passage.
- Under `subjects_and_events` the number of events follows the subjects and their percentage
  in each cell.
- Silent documents: use the house default and cite the house standard.
