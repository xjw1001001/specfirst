# AE frequency blocks and association tests

See the [example](../ae-study.md#two-way-event-frequencies) and the
[independent automated review](ae-contingency.review.md). All fixtures
in this change are invented.

## Negative controls

Excerpts on Windows, Python 3.13.3. The first command predates the
entry point. The next two exercise ordering and exact rounding defects
found in review. The last failure is from a second run after addressing
the square case.

```text
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_frequency.py --tb=short
ImportError: cannot import name 'run_frequency' from 'specfirst.ae'
1 error in 3.03s
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_frequency.py --tb=short -k hidden_order
Failed: DID NOT RAISE <class 'specfirst.ae.view.ViewError'>
1 failed, 15 deselected in 3.22s
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_association.py -k boundaries --tb=short
assert 0.3437499999999999 == (11 / 32)
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_association.py -k boundaries --tb=short
assert 0.5312499999999993 == (17 / 32)
```

## Planted error

An in-memory mutation counted subjects with an event on both sides
of the binary partition. The following reproduces the check using
shell heredoc syntax.

```text
$ python -B - <<'PY'
import specfirst.ae.frequency as f
from pathlib import Path
import pytest
s=Path(f.__file__).read_text()
old="pop.USUBJID[~present]"
assert s.count(old)==1
exec(s.replace(old,"pop.USUBJID[present]"),vars(f))
assert pytest.main(["-p","no:cacheprovider","-q","--tb=no","--no-summary","tests/test_ae_frequency.py"])==pytest.ExitCode.TESTS_FAILED
PY
F.FFFF.........F                                                         [100%]
6 failed, 10 passed in 0.23s
```

## Candidate

Ubuntu 24.04, Python 3.12.3, src on PYTHONPATH, SPECFIRST_STRICT=1.
The suite includes independent R calculations, both houses of existing
AE tests and nearby compiler and grid checks.

```text
$ python -m ruff check .
All checks passed!
$ python -m pytest -p no:cacheprovider -q -m "not evidence" tests/test_ae_*.py tests/unit/test_{compile,score_build,ard,ars,grid}.py --tb=short
........................................................................ [  9%]
........................................................................ [ 19%]
........................................................................ [ 29%]
........................................................................ [ 39%]
........................................................................ [ 49%]
........................................................................ [ 59%]
........................................................................ [ 68%]
........................................................................ [ 78%]
........................................................................ [ 88%]
........................................................................ [ 98%]
...........                                                              [100%]
731 passed in 24.41s
```

All eight Python examples in the guide ran in order on Windows. The
checks cover the adapter and numerical dependencies. They do not
certify upstream keys, clinical assumptions, physical page geometry,
performance on unseen studies or the full clean-clone gate.
