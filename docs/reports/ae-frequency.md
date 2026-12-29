# AE frequency and presentation checks

The [worked example](../ae-study.md#frequency-ordering-by-a-visible-column)
uses the optional AE adapter on invented records. The [independent
automated review](ae-frequency.review.md) covers both supported houses.

## Negative controls

On Windows, Python 3.13.3, the new study test failed before implementation
on the parent checkout. The panel tests independently rejected the new
hierarchy options. Excerpts follow.

```text
$ python -m pytest -q tests/test_ae_ranked.py -x --tb=short
...
E   specfirst.ae.view.ViewError: Unknown AE study option
...
1 failed in 1.61s
$ python -m pytest -p no:cacheprovider -q --tb=short tests/test_ae_panel_order.py
...
6 failed, 12 passed
```

The review found a late diagnostic for a second denominator row and a
missing check for an invalid rank column when the hierarchy was blocked.

```text
$ python -m pytest -q tests/test_ae_ranked.py --tb=short
...
FAILED tests/test_ae_ranked.py::test_duplicate_population_is_rejected_even_when_separated
FAILED tests/test_ae_ranked.py::test_blocked_coding_does_not_mask_a_misspelled_rank_label
2 failed, 28 passed in 3.45s
```

Both invalid requests now raise ViewError before planning.

```text
$ python -m pytest -q tests/test_ae_ranked.py --tb=short
..............................                                           [100%]
30 passed in 3.10s
```

Reverse the frequency order in memory in a fresh process, including
bindings already imported by the adapters. Six tests detect the change.

```text
$ python -B - <<'PY'
from pathlib import Path
import specfirst.ae.ranking as ranks
import pytest
s = Path(ranks.__file__).read_text()
old = 'return -n, alpha(row["label"])'
assert s.count(old) == 1
original = ranks.rank_hierarchy
exec(s.replace(old, old.replace('-n', 'n')), vars(ranks))
original.__code__ = ranks.rank_hierarchy.__code__
code = pytest.main(["-q", "tests/test_ae_ranked.py", "--tb=no", "--no-summary"])
assert code == pytest.ExitCode.TESTS_FAILED
PY
FFFF.F......................F.                                           [100%]
6 failed, 24 passed in 0.69s
```

## Candidate

Ubuntu 24.04, Python 3.12.3, locked environment, candidate src on
PYTHONPATH. Tests include ties at both levels, retained parents,
overlapping population columns, hidden and empty rows, optional
captions, alias mapping, counts without events and source references.

```text
$ python -m ruff check .
All checks passed!
$ python -m pytest -q -m "not evidence" tests/test_ae_*.py tests/unit/test_{compile,score_build,ard,ars,grid}.py --tb=short
........................................................................ [ 16%]
........................................................................ [ 32%]
........................................................................ [ 48%]
........................................................................ [ 64%]
........................................................................ [ 80%]
........................................................................ [ 96%]
................                                                         [100%]
448 passed in 10.72s
```

The checks cover logical output, compatibility and the specified
negative controls. They make no claim about external data, physical
pagination, performance on unseen inputs or the full clean-clone gate.
