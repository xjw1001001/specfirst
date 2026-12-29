# Independent correctness review of AE contingency tables

I reviewed the working tree against 4c024bac under PLAN.md R7. The
scope covers the AE exports, frequency selection, grid and HTML,
association calculations, R reference script and four test modules.
I am an independent automated reviewer. I did not write the changes
under review or their tests. This review carries no human signature
or DCO certification.

## Findings and rechecks

- A multi-field sort silently chose numeric 2 before text "1" for the
  same subject. An unordered categorical column also let category codes
  change the first event. I reproduced both cases and verified that the
  revised code rejects both. An explicitly ordered categorical column
  followed its declared order.
- Floating-point error at decimal midpoints affected Fisher displays.
  For rows (0, 1) and (21, 10), the two-sided probability 11/32 first
  printed as 0.3437. For (0, 1) and (1, 30), the observed probability
  31/32 printed as 0.9687. A separate 2 x 3 case with (0, 1, 0) and
  (15, 10, 6) gave 0.5312 for 17/32. I observed failing regression
  assertions for both shapes before the corrections.
  I rechecked the integer-weight implementation and observed 0.3438,
  0.9688 and 0.5313 at four decimal places, respectively.

I found no remaining correctness blocker in the reviewed changes.

## Independent checks

I used invented inputs only. All 36 pairs of row permutations of two
three-row frames with repeated index labels produced identical serialized
results and HTML. A duplicate key for a subject outside the population
still failed validation. I checked the event-free complement, a filtered
record count, row and column denominators, the overall denominator and
blanks for undefined percentages. In a four-block example, 128 distinct
HTML cells referenced 124 numerical records. I checked that all references
resolved and every percentage used the two counts from its own block.

For positive margins I enumerated 544 binary tables with counts 0 to 4
and 496 two-by-three tables with counts 0 to 2. I checked Pearson against
rational expected counts, likelihood ratios by summing over positive
cells, the trend statistic by expanding score pairs and Fisher against
integer weights. I also checked both inclusive binary tails and the
transposes of the two-by-three tables.

## Evidence

The checkout's src directory was on PYTHONPATH and SPECFIRST_STRICT
was set to 1. The two git checks produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_association.py tests/test_ae_frequency.py tests/test_ae_frequency_html.py tests/test_ae_frequency_r.py
............................................................             [100%]
60 passed in 5.07s
```

This independent enumeration checks both the observed probability
and the probability-ordering sum with the registry's tie allowance.

```text
$ python -B - <<'PY'
from itertools import product
from math import comb, prod
from specfirst.ae.association import association

for width, bound in [(2, 4), (3, 2)]:
    cases = 0
    for cells in product(range(bound + 1), repeat=2 * width):
        x, y = list(cells[:width]), list(cells[width:])
        cols = [a + b for a, b in zip(x, y)]
        if min(sum(x), sum(y), *cols) == 0:
            continue
        def weight(z):
            return prod(comb(c, v) for c, v in zip(cols, z))
        ways = [weight(z) for z in product(*(range(c + 1) for c in cols))
                if sum(z) == sum(x)]
        obs = weight(x)
        mass = sum(w for w in ways if 10000000 * w <= 10000001 * obs)
        f = association([x, y], fisher=True)["fisher"]
        assert f["table_probability"] == obs / sum(ways)
        p = f["two_sided_p" if width == 2 else "exact_p"]
        assert abs(p - mass / sum(ways)) < 1e-12
        cases += 1
    print(width, cases)
PY
2 544
3 496
```

The R checks use small invented fixtures. The review covers numerical
lineage through the grid. Source-record provenance is outside scope. It does not
establish independence of recurrent observations, upstream derivation
correctness, agreement with external reports, generalization to unseen
data, physical pagination or passage of a clean-clone gate.
