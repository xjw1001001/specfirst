# Checks for incidence, exposure and dynamic categories

See [examples](../ae-study.md#incidence-exposure-and-category-rows)
and the [independent automated review](ae-extensions.review.md).
All fixtures here are invented. The adapter takes caller-supplied
analysis inputs and explicit dictionary rules.

## Negative controls during development

Windows, Python 3.13.3. These are excerpts from separate runs before
the corresponding feature was implemented or wired into its adapter.

```text
$ python -m pytest -q tests/test_ae_incidence_order.py -x --tb=short -p no:cacheprovider
E   specfirst.ae.view.ViewError: Expected rank_by with visible column labels for soc or pt
1 failed in 2.70s
$ python -m pytest tests/test_ae_exposure.py -q -p no:cacheprovider --maxfail=1
E   specfirst.ae.view.ViewError: Unknown AE study option
1 failed in 2.68s
$ python -m pytest -q -p no:cacheprovider --tb=short tests/test_ae_day_diff.py -k panel -x
E   specfirst.ae.view.ViewError: Unsupported predicate or invalid operands on END
1 failed, 39 deselected in 2.29s
$ python -m pytest -q -p no:cacheprovider tests/test_ae_categories.py --tb=no
FFFF......F........F                                                     [100%]
6 failed, 14 passed in 2.31s
```

Dictionary and number helper tests initially failed to import the
new symbols. After integration the reason test requested a literal
percent sign without enabling it. The fixture now opts in explicitly.

To test sensitivity to a plausible statistical error, replace the
maximum by the minimum in memory only. Nine tests detect it.

```text
$ python -B - <<'PY'
from pathlib import Path
import specfirst.ae.ranking as module
import pytest
s = Path(module.__file__).read_text()
assert s.count('best = max(') == 1
original = module.rank_hierarchy
exec(s.replace('best = max(', 'best = min('), vars(module))
original.__code__ = module.rank_hierarchy.__code__
code = pytest.main(["-q", "-p", "no:cacheprovider", "tests/test_ae_incidence_order.py",
                    "--tb=no", "--no-summary"])
assert code == pytest.ExitCode.TESTS_FAILED
PY
FFFFFF..FFF..................                                            [100%]
9 failed, 20 passed in 1.40s
```

## Candidate

Both supported houses are exercised. Tests cover unequal denominators,
exact and rounded ties, empty arms, active totals, repeated episodes,
zero exposure, grouping and rounding, leap days, malformed dates,
overlapping classifications, missing or duplicate reason records,
dictionary ambiguity, suppressed categories and ARD references.
All six Python blocks in the adapter guide ran in order on Windows.

Ubuntu 24.04, Python 3.12.3, locked environment, candidate src on
PYTHONPATH. The following is the targeted suite.

```text
$ python -m ruff check .
All checks passed!
$ python -m pytest -q -m "not evidence" tests/test_ae_*.py tests/unit/test_{compile,score_build,ard,ars,grid}.py --tb=short
........................................................................ [ 11%]
........................................................................ [ 23%]
........................................................................ [ 35%]
........................................................................ [ 47%]
........................................................................ [ 58%]
........................................................................ [ 70%]
........................................................................ [ 82%]
........................................................................ [ 94%]
...................................                                      [100%]
611 passed in 20.63s
```

This evidence covers the adapters and logical grids. It does not
certify upstream derivations, dictionary completeness, physical
rendering, generalization or the full clean-clone gate.
