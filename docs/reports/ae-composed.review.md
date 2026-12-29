# Independent correctness review of composed AE tables and key checks

I reviewed the working tree against 24b80715 under PLAN.md R7, including
study.py, view.py, panel.py, the new table.py and fixed.py and the three
new test files. I am an independent automated reviewer. I did not write
the implementation or its test suite. I found no remaining blocking
correctness issue in the reviewed changes.

## Findings and retest

I reproduced the following issues with invented records. I repeated
the checks after the fixes on both supported house versions.

- Two sibling terms "A" and "A big" with a two-character limit became
  identical after right padding. The table now rejects the collision.
  The same term under different parents remains valid.
- Reusing a source output ID assigned existing cell IDs to different
  rows. The table now rejects either source ID.
- Fixed text dropped an explicit draft caption. It now prints the
  caption after the footer and rejects embedded control characters.
- A separate confidence interval could be present in the grid and
  absent from the text. The fixed layout now rejects that combination.

## Independent checks

I used invented records only. For each house I ran the same checks
without a total, with all arms and with each populated arm as control.

- I selected eligible subjects and in-window records independently.
  I counted distinct subjects for overall, filtered, SOC and PT rows
  and counted records for the event row. I checked the header counts,
  decimal half-up percentages and zero-denominator display against
  each cell and its slice in the fixed text.
- I checked repeated records, an empty arm, a subject outside the
  population and an event outside the window. I verified the ordering
  before label shortening, parent links, both denominator references,
  source cell links, raw counts, line numbers, padding, indentation,
  caption count, footnotes, footer and LF termination. Reversing both
  input frames left the entire table unchanged.
- I removed a required summary field and a required hierarchy field
  separately. Each omission prevented production of the combined table.
- I removed a study key column and injected null and whitespace keys.
  With repeated indexes, four incomplete rows and five complete rows
  in two duplicate groups were counted separately. The event input
  remained unchanged. I checked the panel path with a differently named
  source and sequence. Both paths rejected an orphan and a different
  study outside the selected population.

## Evidence

I used the checkout's src directory on PYTHONPATH with bytecode writing
disabled and POLARS_MAX_THREADS=4. Both git checks produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_categories.py tests/test_ae_day_diff.py tests/test_ae_dictionary.py tests/test_ae_display.py tests/test_ae_exposure.py tests/test_ae_fixed.py tests/test_ae_formatting.py tests/test_ae_grouped_numbers.py tests/test_ae_groups.py tests/test_ae_incidence_order.py tests/test_ae_keys.py tests/test_ae_panel_order.py tests/test_ae_panels.py tests/test_ae_presentation.py tests/test_ae_ranked.py tests/test_ae_ratio.py tests/test_ae_study.py tests/test_ae_table.py tests/test_ae_view.py
........................................................................ [ 15%]
........................................................................ [ 30%]
........................................................................ [ 45%]
........................................................................ [ 61%]
........................................................................ [ 76%]
........................................................................ [ 91%]
......................................                                   [100%]
470 passed in 35.04s
```

This review covers composition and single-page text with widths in
code points. The logical table retains the source notices separately
from the printed table footnotes. Upstream derivations, external output
agreement, generalization, physical pagination and a clean-clone gate
remain outside this review.
