# AE composition, fixed text and key diagnostics

See the [worked example](../ae-study.md#one-table-and-a-fixed-width-page)
and the [independent automated review](ae-composed.review.md).
These adapter checks use only invented records.

## Negative controls

Windows, Python 3.13.3. Excerpts before each feature was implemented
or wired into the study and panel entry points follow.

```text
$ python -B -m pytest -q -p no:cacheprovider tests/test_ae_table.py -x --tb=short
E   specfirst.ae.view.ViewError: Unknown AE study option
1 failed in 2.87s
$ python -B -m pytest -q -p no:cacheprovider tests/test_ae_fixed.py -x --tb=short
E   specfirst.ae.view.ViewError: Unknown AE study option
1 failed in 2.68s
$ python -m pytest -p no:cacheprovider -q tests/test_ae_keys.py --tb=no
12 failed in 2.38s
```

A further category-source test was added for panel keys. Before
the panel change the same command gave six failures.

```text
$ python -m pytest -p no:cacheprovider -q tests/test_ae_keys.py --tb=no
6 failed, 7 passed in 3.18s
$ python -m pytest -p no:cacheprovider -q tests/test_ae_keys.py --tb=no
13 passed in 2.99s
```

The independent review prompted tests of source ID reuse, labels
that become indistinguishable after padding and a dropped draft.

```text
$ python -B -m pytest -q -p no:cacheprovider tests/test_ae_table.py tests/test_ae_fixed.py --tb=no
...................F........................FF                           [100%]
FAILED tests/test_ae_table.py::test_table_id_must_not_collide_with_source_cell_ids
FAILED tests/test_ae_fixed.py::test_truncation_and_padding_cannot_merge_distinct_display_labels
FAILED tests/test_ae_fixed.py::test_draft_is_printed_and_checked - AssertionE...
3 failed, 43 passed in 5.14s
```

After the fixes, including a guard against silently dropping separate
confidence intervals from fixed text, both suites passed.

```text
$ python -B -m pytest -q -p no:cacheprovider tests/test_ae_table.py tests/test_ae_fixed.py --tb=short
...............................................                          [100%]
47 passed in 5.14s
```

Disable label limits in memory in a new process. The tests detect the
change through text, layout and collision checks.

```text
$ python -B - <<'PY'
from pathlib import Path
import specfirst.ae.table as adapter
import pytest
s = Path(adapter.__file__).read_text()
old = 'label[:limits.get(role)]'
assert s.count(old) == 1
exec(s.replace(old, 'label'), vars(adapter))
code = pytest.main(["-p", "no:cacheprovider", "-q", "--tb=no", "--no-summary",
                    "tests/test_ae_fixed.py", "tests/test_ae_table.py"])
assert code == pytest.ExitCode.TESTS_FAILED
PY
FF....................FF.FF.....F..............                          [100%]
7 failed, 40 passed in 3.19s
```

## Candidate

Ubuntu 24.04, locked environment, Python 3.12.3, candidate src on
PYTHONPATH. This suite covers the two supported houses and nearby
compiler, build and grid checks.

```text
$ python -m ruff check .
All checks passed!
$ python -m pytest -q -m "not evidence" tests/test_ae_*.py tests/unit/test_{compile,score_build,ard,ars,grid}.py --tb=short
........................................................................ [ 10%]
........................................................................ [ 21%]
........................................................................ [ 32%]
........................................................................ [ 42%]
........................................................................ [ 53%]
........................................................................ [ 64%]
........................................................................ [ 75%]
........................................................................ [ 85%]
........................................................................ [ 96%]
.......................                                                  [100%]
671 passed in 25.98s
```

All seven guide examples also ran in sequence on Windows. This report
covers single-page text and display composition within a study build.
It does not establish upstream validity, glyph widths, pagination,
performance on unseen studies or passage of the full clean-clone gate.
