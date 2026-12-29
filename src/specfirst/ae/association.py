"""Unstratified association tests on an ordered treatment-by-outcome table."""

from fractions import Fraction
from itertools import accumulate
from math import comb, fsum, log, log1p, prod, sqrt
from sys import float_info

from scipy.special import chdtrc

from specfirst.machine import methods

from .view import ViewError


def _margins(counts):
    if (not isinstance(counts, list) or len(counts) < 2
            or any(not isinstance(row, list) or len(row) < 2 for row in counts)
            or any(len(row) != len(counts[0]) for row in counts)):
        raise ViewError("Expected a rectangular table with at least two rows and columns")
    if any(type(x) is not int or x < 0 for row in counts for x in row):
        raise ViewError("Expected nonnegative integer counts")
    rows = [sum(row) for row in counts]
    cols = [sum(col) for col in zip(*counts, strict=True)]
    if not all(rows + cols):
        raise ViewError("Association tests require positive row and column totals")
    if sum(rows) > 2**53 - 1:
        raise ViewError("Table total exceeds the safe integer range")
    return rows, cols, sum(rows)


def _deviance(x, expected):
    """One term of G^2. The subtracted deviations sum to zero."""
    if not x:
        return 2 * expected
    diff = x - expected
    u = diff / expected
    if abs(u) < 0.001:
        # Expand 2*((1+u)*log(1+u)-u) to avoid cancellation near the null.
        # The omitted terms are less than 1e-13 of the leading term.
        return diff * u * (1 - u / 3 + u**2 / 6 - u**3 / 10)
    return 2 * (x * (log1p(u) if u > -0.5 else log(x / expected)) - diff)


def _trend(counts, rows, cols, n):
    """(N - 1) times the squared correlation of equally spaced scores."""
    def moments(totals):
        first = sum(i * count for i, count in enumerate(totals))
        second = sum(i * i * count for i, count in enumerate(totals))
        return first, n * second - first**2

    x, xx = moments(rows)
    y, yy = moments(cols)
    xy = sum(i * j * count for i, row in enumerate(counts) for j, count in enumerate(row))
    return (n - 1) * (n * xy - x * y)**2 / (xx * yy)


def _check_budget(size, capacities):
    """Count feasible first rows before the registry starts its exact sum."""
    # ways[t] counts allocations of t observations across the columns seen.
    # For the next column, sum a sliding window of capacity + 1 such counts.
    ways = [1] + [0] * size
    for capacity in capacities:
        prefix = list(accumulate(ways))
        ways = [value - (prefix[i - capacity - 1] if i > capacity else 0)
                for i, value in enumerate(prefix)]
    if ways[size] > methods.FISHER_MAX_TABLES:
        raise ViewError("Fisher exact sum exceeds the registry table limit")


def _weights(capacity):
    """Binomial weights for drawing 0 through capacity members of one column."""
    values = [1]
    for j in range(1, capacity + 1):
        values.append(values[-1] * (capacity - j + 1) // j)
    return values


def _fisher(counts, rows, cols, n):
    """Use the registry's probability ordering, tie allowance and exact sum."""
    if len(rows) != 2:
        if len(cols) != 2:
            raise ViewError("Fisher requires a 2 x K or K x 2 table")
        counts = list(zip(*counts, strict=True))
        rows, cols = cols, rows
    if n > 10_000 or len(cols) > 64:
        raise ViewError("Fisher requires total <= 10000 and K <= 64")
    _check_budget(min(rows), cols)

    denom = comb(n, rows[0])
    observed = prod(comb(c, v) for c, v in zip(cols, counts[0], strict=True))
    probability = observed / denom
    if probability < float_info.min:
        raise ViewError("Fisher table probability below the normal floating-point range")
    # Integer hypergeometric weights keep decimal halfway cases intact and
    # avoid losing small tails via subtraction. Use the registry's tie rule.
    weights = [_weights(c) for c in cols]
    remaining = list(accumulate(reversed(cols)))[::-1]
    threshold = int(observed * (1 + Fraction(str(methods.FISHER_RELATIVE_EXCESS))))

    def visit(j, draw, weight):
        if j == len(cols) - 1:
            mass = weight * weights[j][draw]
            return mass if mass <= threshold else 0
        lo, hi = max(0, draw - remaining[j + 1]), min(draw, cols[j])
        return sum(visit(j + 1, draw - i, weight * weights[j][i]) for i in range(lo, hi + 1))

    both = visit(0, rows[0], 1)
    if len(cols) != 2:
        return {"table_probability": probability, "exact_p": both / denom}
    x = counts[0][0]
    left = right = 0
    for i in range(max(0, rows[0] - cols[1]), min(rows[0], cols[0]) + 1):
        weight = weights[0][i] * weights[1][rows[0] - i]
        if i <= x:
            left += weight
        if i >= x:
            right += weight
    return {
        "cell11_n": x,
        "left_p": left / denom,
        "right_p": right / denom,
        "table_probability": probability,
        "two_sided_p": both / denom,
    }


def _test(df, value, p=None):
    return {"df": df, "value": value, "p": float(chdtrc(df, value)) if p is None else p}


def association(counts: list[list[int]], *, fisher: bool = False) -> dict:
    """Return chi-square tests and coefficients in the supplied level order.

    Rows are treatments and columns are outcomes. All margins must be
    positive. Fisher adds conditional probabilities for tables with two
    rows or two columns, within the exact enumeration limits.
    """
    if type(fisher) is not bool:
        raise ViewError("Expected a boolean Fisher option")
    rows, cols, n = _margins(counts)
    df = (len(rows) - 1) * (len(cols) - 1)
    cells = [(x, rows[i] * cols[j] / n)
             for i, row in enumerate(counts) for j, x in enumerate(row)]
    pearson = fsum((x - e)**2 / e for x, e in cells)
    likelihood = fsum(_deviance(x, e) for x, e in cells)
    phi = sqrt(pearson / n)
    if df == 1 and counts[0][0] * counts[1][1] < counts[0][1] * counts[1][0]:
        phi = -phi
    result = {
        "pearson": _test(df, pearson, methods.chisq_p(counts)),
        "likelihood_ratio": _test(df, likelihood),
        "mantel_haenszel": _test(1, _trend(counts, rows, cols, n)),
        "phi": phi,
        "contingency_coefficient": sqrt(pearson / (pearson + n)),
        "cramer_v": phi / sqrt(min(len(rows), len(cols)) - 1),
    }
    if df == 1:
        corrected = fsum(max(0, abs(x - e) - 0.5)**2 / e for x, e in cells)
        result["continuity_adjusted"] = _test(1, corrected)
    if fisher:
        result["fisher"] = _fisher(counts, rows, cols, n)
    return result
