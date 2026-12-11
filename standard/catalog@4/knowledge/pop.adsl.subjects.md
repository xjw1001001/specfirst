# Which subjects does ADSL hold? (`pop.adsl.subjects`)

The answer fixes the records of ADSL. Every flag, every later dataset and every count of
"all subjects" starts from them. The alternatives differ for screen failures and for
subjects in DM who never entered the study.

## Where it is stated

- SAP: the section on analysis datasets or on analysis populations ("all enrolled
  subjects", "screen failures are not included in the analysis datasets").
- Data guide or define document of the analysis data, when the kit has one: the description
  of ADSL.
- Protocol: rarely. The definition of "enrolled" in the statistical section can settle it.
- Often not stated at all: many documents define the analysis sets and never say which
  subjects the dataset holds.

## Words to look for

- `all_dm`: "one record per subject in DM", "all subjects in the demographics domain,
  including screen failures", "all screened subjects".
- `exclude_screen_failures`: "screen failures are excluded from ADSL", "all subjects except
  screen failures", "screen failure data are listed only and are not part of the analysis
  datasets".
- `disposition_or_dosed`: "all subjects with a disposition record or exposure to study
  treatment", "all subjects who entered the study".
- `randomized_or_dosed`: "all randomized subjects and all treated subjects", "all subjects
  randomized or dosed".

## Traps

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
