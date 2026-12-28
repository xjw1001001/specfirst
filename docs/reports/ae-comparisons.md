# PT comparison and selection checks

Targeted run with Ubuntu 24.04, Python 3.12.3, env/requirements.lock and
the candidate src on PYTHONPATH. All records in these tests are invented.
See the [adapter contract](../ae-study.md) and the
[independent review](ae-comparisons.review.md).

## Negative controls

The initial Windows run with Python 3.13.3 and the new test failed
against the previous study entry point. The remaining runs used Ubuntu.

```text
$ python -m pytest -q tests/test_ae_presentation.py -x --tb=short
...
E   specfirst.ae.view.ViewError: Unknown AE study option
...
1 failed in 1.21s
```

Remove the finite-sample correction in memory in a fresh process.
The source on disk stays unchanged.

```text
$ python - <<'PY'
from pathlib import Path
import specfirst.ae.ratio as rr
import pytest
s = Path(rr.__file__).read_text()
old = "sqrt(2 * total / (total - 1))"
assert s.count(old) == 1
exec(s.replace(old, "sqrt(2)"), vars(rr))
result = pytest.main(["-q", "tests/test_ae_ratio.py", "--tb=no", "--no-summary"])
assert result == 1
PY
FFFFFFFFFF......................                                         [100%]
10 failed, 22 passed in 0.06s
```

## Candidate

```text
$ python -m ruff check .
All checks passed!
$ python -m pytest -q -m "not evidence" tests/test_ae_*.py tests/unit/test_{compile,score_build,ard,ars,grid}.py --tb=short
........................................................................ [ 21%]
........................................................................ [ 43%]
........................................................................ [ 65%]
........................................................................ [ 87%]
.........................................                                [100%]
329 passed in 11.62s
```

The contrast vectors include asymmetric populations, zero counts and
boundary risks. Integration checks cover the two house versions, trace
links, filtering at a rounded boundary, count gating, unfiltered parents,
rank ties and mixed event and subject rows. This record covers targeted
tests only. It makes no claim about a work package gate or generalization.
