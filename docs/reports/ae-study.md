# AE study bindings on supplied ADaM

Targeted check on Ubuntu 24.04 with env/requirements.lock and the editable
package. All study records in the tests and example are invented. Run from
the checkout root. See [the adapter contract](../ae-study.md) and the
[independent review](ae-study.review.md).

```text
$ python -m pytest -q tests/test_ae_study.py tests/test_ae_view.py tests/test_ae_display.py
....................................................................     [100%]
68 passed in 2.23s
$ python -m ruff check .
All checks passed!
```

The integration tests bind two house versions, inspect both canonical and
presentation outputs, and check which rows actually run. Negative cases
cover missing inputs, orphan events, ill-typed predicates and invalid
denominators. Display checks include zero events, all subjects, zero
population, pooled order, ties and broken ARD links.

This is a targeted test record. No new house version, work package gate,
study kit, or claim of validation on an unseen study is included.
