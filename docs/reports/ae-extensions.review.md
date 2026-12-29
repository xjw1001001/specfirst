# Independent correctness review of AE study and panel extensions

I reviewed the working tree against d7aca98 under PLAN.md R7, including
the new category, dictionary and exposure modules and the new tests.
I am an independent automated reviewer. I did not write the adapter
changes or their test suite. I found no blocking correctness issue in
the reviewed changes.

## Independent checks

I used invented records only. I ran the study and panel checks on both
supported house versions.

- I formed subject sets for each SOC and SOC/PT pair and divided their
  sizes by the corresponding eligible populations. I compared the
  resulting order, all winning columns and numerator and denominator
  references with the displayed ranks. Cases included repeated events,
  mixed case, an empty arm, overlapping groups and both kinds of total.
- I summed fractional days once per eligible participant, including
  people without events. I counted qualifying records separately and
  calculated rates from unrounded person-time. I compared grouped
  display strings against decimal half-up rounding, including carries
  into a new group of three digits.
- I rebuilt many-to-many category memberships using sets. I checked
  the visible population union, additional subject restrictions,
  event windows, rule priority, literal matching, suppression, caption
  counts and links back to each source build. Reversing subject, event
  and dictionary order preserved the grid. Conflicting dictionary
  rules, ambiguous title casing and a reserved heading ID failed.
- I checked all six signed day comparisons across leap days and year
  boundaries. Incomplete pairs failed every comparison, including
  inequality. Invalid dates failed even with the other date missing.
  For a separate reason source I used inclusive day 0 and day 30
  bounds. The five qualifying subjects split into groups of two, two
  and one. Missing or multiple qualifying records, a repeated key, a
  blank reason, an orphan and a different study all failed.

## Evidence

I used the checkout's src directory on PYTHONPATH. Both git checks
produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_categories.py tests/test_ae_day_diff.py tests/test_ae_dictionary.py tests/test_ae_display.py tests/test_ae_exposure.py tests/test_ae_formatting.py tests/test_ae_grouped_numbers.py tests/test_ae_groups.py tests/test_ae_incidence_order.py tests/test_ae_panel_order.py tests/test_ae_panels.py tests/test_ae_presentation.py tests/test_ae_ranked.py tests/test_ae_ratio.py tests/test_ae_study.py tests/test_ae_view.py
........................................................................ [ 17%]
........................................................................ [ 35%]
........................................................................ [ 52%]
........................................................................ [ 70%]
........................................................................ [ 87%]
..................................................                       [100%]
410 passed in 27.52s
```

This review covers logical grids and their source references. The
caller supplies the exposure duration and the relevant windows.
Caption count tokens use ungrouped integers. Upstream derivations,
agreement with external outputs, unseen studies, physical rendering
and a clean-clone gate remain outside this review.
