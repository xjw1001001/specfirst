"""Risk ratios of two independent binomial proportions.

Miettinen and Nurminen (1985), doi:10.1002/sim.4780040211.
The variance includes the total sample correction N/(N-1).
"""

from math import hypot, inf, sqrt
from numbers import Integral, Real

from scipy.optimize import brentq
from scipy.special import erfinv


def _score(r, n1, N1, n0, N0):
    """Signed score for 0 <= r <= 1, before the sample correction."""
    if r == 0:
        return inf if n1 else 0.0
    if r == 1:
        # The fit is the pooled risk. Keep failures as an integer count
        # even when the fitted proportion would round to one.
        total, events = N1 + N0, n1 + n0
        return (n1 * N0 - n0 * N1) * sqrt(total / (N1 * N0 * events * (total - events)))

    # Under p1 = r*p0, the likelihood equation for t = p0 reduces to
    # r*(N1+N0)*t^2 - (a+b)*t + (n1+n0) = 0. Rationalize the smaller
    # root and expand the discriminant as a sum of nonnegative terms.
    a = r * (N1 + n0)
    b = N0 + n1
    disc = hypot(a - b, 2 * sqrt(r * (N1 - n1) * (N0 - n0)))
    t = min(1.0, 2 * (n1 + n0) / (a + b + disc))
    variance = r * t * ((1 - r * t) / N1 + r * (1 - t) / N0)
    return (n1 / N1 - r * (n0 / N0)) / sqrt(variance)


def risk_ratio(
    n1: int, N1: int, n0: int, N0: int, confidence: float = 0.95
) -> tuple[float, float, float]:
    """Return (risk 1 / risk 0, lower, upper) with two-sided MN score limits.

    Each pair (n, N) counts subjects with events and subjects at risk.
    A single zero count gives an estimate and outer limit of zero or
    infinity. Two zero counts, empty arms and invalid inputs raise ValueError.
    """
    counts = n1, N1, n0, N0
    if any(isinstance(x, bool) or not isinstance(x, Integral) for x in counts):
        raise ValueError("event counts and arm sizes must be integers")
    n1, N1, n0, N0 = map(int, counts)
    if not (0 <= n1 <= N1 and 0 <= n0 <= N0 and N1 > 0 and N0 > 0):
        raise ValueError("require positive arm sizes and 0 <= events <= arm size")
    if not n1 and not n0:
        raise ValueError("risk ratio undefined when neither arm has events")
    if not isinstance(confidence, Real) or not 0 < confidence < 1:
        raise ValueError("confidence must be between 0 and 1, exclusive")

    total = N1 + N0
    critical = sqrt(2 * total / (total - 1)) * float(erfinv(float(confidence)))
    if n1 == N1 and n0 == N0:
        # At r = 1 the variance vanishes. Invert the two boundary fits directly.
        return 1.0, N1 / (N1 + critical**2), 1 + critical**2 / N0

    def limit(target):
        # Reversing the arms negates the score and reciprocates the ratio.
        # Keep each search in [0, 1] even for very unequal observed risks.
        reverse = _score(1, n1, N1, n0, N0) > target
        arms = (n0, N0, n1, N1) if reverse else (n1, N1, n0, N0)
        signed = -target if reverse else target
        root = brentq(lambda r: _score(r, *arms) - signed, 0, 1, xtol=5e-324)
        return 1 / root if reverse else root

    point = n1 * N0 / (N1 * n0) if n0 else inf
    return point, limit(critical) if n1 else 0.0, limit(-critical) if n0 else inf
