# Are the records of one parameter in one visit analyzed by time point? (`bds.timepoint.handling`)

Some studies measure a vital sign several times in one visit: blood pressure lying down
after 5 minutes, then standing after 1 and after 3 minutes. The answer decides whether
those are kept apart, each time point with its own baseline and visits, or whether the
study has one time point per visit.

## Where it is stated

- SAP: section on vital signs or on analysis visits; a by-time-point summary ("supine and
  standing blood pressure are summarized separately").
- Table shells: a column or a row group by position or time point.
- Protocol: the schedule of assessments says how often and in which position a vital sign
  is measured at a visit.
- Define-XML or a dataset specification: ATPT and ATPTN in ADVS.

## Words to look for

- `per_timepoint`: "by time point", "for each position", "supine and standing values are
  summarized separately", ATPT or ATPTN in the analysis data set.
- `one_per_visit`: one measurement per visit, no time point or position in the shells or
  the data; with several records in one visit the SAP names which one is analyzed
  (`bds.window.tiebreak`).

## Traps

- Several records of one time point in one visit are not several time points: a repeated
  measurement goes to `bds.window.tiebreak` under either alternative.
- Under `one_per_visit` data with two time points or two positions of a parameter in one
  visit are refused, not reduced to one record. If the data hold them, the documents
  almost always say how they are analyzed: look again before you keep the default.
- A position that comes with the time point ("after lying down for 5 minutes") is part of
  the time point; two positions at one time point are refused under either alternative.
- Silent documents: use the house default and cite the house standard.
