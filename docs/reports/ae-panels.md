# AE panel checks

The adapter runs on the two supported table houses. See the
[examples](../ae-study.md#ordered-panels-with-nested-totals) and
[automated review](ae-panels.review.md). All test inputs are invented.

## Negative controls

The first run of the new integration tests on Windows with Python
3.13.3 preceded the new entry point. The missing import stopped
collection.

```text
$ python -m pytest tests/test_ae_panels.py -q --tb=short
...
E   ImportError: cannot import name 'run_panel' from 'specfirst.ae' ...
...
1 error in 1.64s
```

The reviewer identified two additional cases. Before fixing them the
expanded test file produced the following output.

```text
$ python -m pytest tests/test_ae_panels.py -q --tb=no
..FF...........F......                                                   [100%]
=========================== short test summary info ===========================
FAILED tests/test_ae_panels.py::test_scope_controls_membership_of_rows_only
FAILED tests/test_ae_panels.py::test_unrestricted_window_keeps_neutral_title_unless_overridden
FAILED tests/test_ae_panels.py::test_reject_bad_event_identity_before_selection
3 failed, 19 passed in 3.66s
```

Change the exact tie rule in memory only, in a fresh process on Ubuntu.

```text
$ python - <<'PY'
from pathlib import Path
import specfirst.ae.formatting as fmt
import pytest
s = Path(fmt.__file__).read_text()
old = "2 * remainder >= total"
assert s.count(old) == 1
exec(s.replace(old, "2 * remainder > total"), vars(fmt))
result = pytest.main(["-q", "tests/test_ae_formatting.py", "--tb=no", "--no-summary"])
assert result == 1
PY
F......................                                                  [100%]
1 failed, 22 passed in 0.08s
```

## Candidate

Ubuntu 24.04, Python 3.12.3, env/requirements.lock and the candidate
src on PYTHONPATH. The targeted suite checks overlap, nesting, empty
groups, source-specific predicates, repeated records, hierarchical
scope, rounding and links to unmodified builds.

```text
$ python -m ruff check .
All checks passed!
$ python -m pytest -q -m "not evidence" tests/test_ae_*.py tests/unit/test_{compile,score_build,ard,ars,grid}.py --tb=short
........................................................................ [ 18%]
........................................................................ [ 36%]
........................................................................ [ 54%]
........................................................................ [ 72%]
........................................................................ [ 90%]
........................................                                 [100%]
400 passed in 11.07s
```

This evidence is limited to the named checks. It does not establish
a clean-clone gate, statistical validation or performance on unseen data.
