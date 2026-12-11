# Is there a display threshold for preferred terms? (`tfl.ae.socpt.threshold`)

The answer decides whether rare preferred terms are left out of the adverse event table by
system organ class and preferred term, and in which subjects the percentage is taken.

## Where it is stated

- SAP: adverse event section, where the tables are described ("common adverse events").
- SAP table shells: the title of the table ("... in at least 5% of subjects in either
  group").
- Protocol: never. The main table usually has no threshold.

## Words to look for

- `none`: "all treatment-emergent adverse events are summarized by system organ class and
  preferred term", no cut-off in the title.
- `min_percent_any_arm`: the sentence names the arms one by one: "preferred terms reported
  by at least 5% of subjects in at least one treatment group", "in 5% or more of subjects
  in either arm", "in one or more arms". The slot `percent` is the stated percentage.
- `min_percent_overall`: the sentence names all subjects as one group: "by at least 5% of
  all subjects, the treatment groups combined", "at least 5% overall", "in the total
  column".

## Known ambiguous wording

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

## Traps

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
