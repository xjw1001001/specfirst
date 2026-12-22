"""The Python implementations of the method registry (PLAN.md section 7.3).

One function per registry entry. Each follows the numbered semantics of its
entry in standard/methods/ and is tested on the vectors in tests/methods/,
which the R implementations in r/specfirstr/ must reproduce as well (rule
R11). A missing result is None.

The Fisher exact test sums over every table with the observed margins, for
any number of rows and columns. scipy.stats.fisher_exact is exact for 2 x 2
tables only and samples for larger ones (E27), so it is not used.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Sequence
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, localcontext

QUANTILE_DEFINITIONS = ("sas5", "r7")
# test.fisher.exact, statement 5: the relative excess that still counts as "not larger".
FISHER_RELATIVE_EXCESS = 1e-7
# test.fisher.exact, statement 6: more tables than this are refused, not approximated.
FISHER_MAX_TABLES = 10_000_000


class MethodError(ValueError):
    """A method was given input it does not accept."""


def _missing(value: object) -> bool:
    return value is None or value == "" or (isinstance(value, float) and math.isnan(value))


# ---- count.subjects, count.records, percent.subjects ----------------------------


def count_subjects(values: Iterable[object]) -> int:
    """count.subjects: the number of distinct values that are not missing."""
    return len({value for value in values if not _missing(value)})


def count_records(values: Iterable[object]) -> int:
    """count.records: the number of values that are not missing, one per record."""
    return sum(1 for value in values if not _missing(value))


def percent(numerator: float | None, denominator: float | None) -> float | None:
    """percent.subjects: 100 * numerator / denominator; missing when it does not exist."""
    if numerator is None or denominator is None or denominator == 0:
        return None
    return 100.0 * numerator / denominator


# ---- summary.continuous ---------------------------------------------------------


def quantile(ordered: Sequence[float], quarters: int, definition: str) -> float | None:
    """The quantile at p = quarters / 4 of values sorted upwards.

    The position is computed in whole numbers, so that no rounding decides
    between two values (summary.continuous, statements 7 and 8).
    """
    n = len(ordered)
    if n == 0:
        return None
    if quarters not in (1, 2, 3):
        raise MethodError(f"quantile at {quarters}/4: only 1/4, 1/2 and 3/4 are defined")
    if definition == "sas5":
        j, rest = divmod(n * quarters, 4)  # n * p = j + rest / 4
        if rest:
            return float(ordered[j])  # x[j + 1], counted from 1
        return (ordered[j - 1] + ordered[j]) / 2.0
    if definition == "r7":
        j, rest = divmod((n - 1) * quarters, 4)  # (n - 1) * p = j + rest / 4
        if not rest:
            return float(ordered[j])
        return ordered[j] + (rest / 4.0) * (ordered[j + 1] - ordered[j])
    raise MethodError(f"unknown quantile definition '{definition}'")


def summary_continuous(values: Iterable[float | None], quantile_definition: str = "sas5",
                       sd_denominator: str = "n_minus_1") -> dict[str, float | int | None]:
    """summary.continuous: n, mean, sd, median, q1, q3, min and max of the non-missing values."""
    if sd_denominator != "n_minus_1":
        raise MethodError(f"unknown sd denominator '{sd_denominator}'")
    ordered = sorted(float(value) for value in values if not _missing(value))
    n = len(ordered)
    result: dict[str, float | int | None] = {
        "n": n, "mean": None, "sd": None, "median": None, "q1": None, "q3": None,
        "min": None, "max": None,
    }
    if n == 0:
        if quantile_definition not in QUANTILE_DEFINITIONS:
            raise MethodError(f"unknown quantile definition '{quantile_definition}'")
        return result
    mean = math.fsum(ordered) / n
    result["mean"] = mean
    if n > 1:
        if ordered[0] == ordered[-1]:
            # Statement 10: equal values have no spread, whatever the rounding of the mean.
            result["sd"] = 0.0
        else:
            result["sd"] = math.sqrt(
                math.fsum((value - mean) ** 2 for value in ordered) / (n - 1))
    result["median"] = quantile(ordered, 2, quantile_definition)
    result["q1"] = quantile(ordered, 1, quantile_definition)
    result["q3"] = quantile(ordered, 3, quantile_definition)
    result["min"], result["max"] = ordered[0], ordered[-1]
    return result


# ---- tables ---------------------------------------------------------------------


def _reduced(table: Sequence[Sequence[int]]) -> list[list[int]]:
    """The table as whole numbers, without the rows and columns whose total is 0."""
    rows = [list(row) for row in table]
    width = len(rows[0]) if rows else 0
    for row in rows:
        if len(row) != width:
            raise MethodError("the rows of a table must have the same length")
        for count in row:
            if isinstance(count, bool) or count != int(count) or count < 0:
                raise MethodError(f"a table holds counts, not {count!r}")
    rows = [[int(count) for count in row] for row in rows]
    keep = [j for j in range(width) if any(row[j] for row in rows)]
    return [[row[j] for j in keep] for row in rows if any(row)]


def chisq_p(table: Sequence[Sequence[int]]) -> float | None:
    """test.chisq: the p-value of Pearson's chi-square test, without continuity correction."""
    from scipy.special import chdtrc

    rows = _reduced(table)
    if len(rows) < 2 or len(rows[0]) < 2:
        return None
    row_totals = [sum(row) for row in rows]
    column_totals = [sum(column) for column in zip(*rows, strict=True)]
    total = sum(row_totals)
    statistic = math.fsum(
        (count - row_total * column_total / total) ** 2 / (row_total * column_total / total)
        for row, row_total in zip(rows, row_totals, strict=True)
        for count, column_total in zip(row, column_totals, strict=True)
    )
    return float(chdtrc((len(rows) - 1) * (len(rows[0]) - 1), statistic))


def anova_oneway_p(groups: Iterable[Iterable[float | None]]) -> float | None:
    """test.anova.oneway: the p-value of the F test of equal means, with equal variances."""
    from scipy.special import fdtrc

    samples = [[float(value) for value in group if not _missing(value)] for group in groups]
    samples = [sample for sample in samples if sample]
    k, n = len(samples), sum(len(sample) for sample in samples)
    if k < 2 or n - k < 1:
        return None
    if all(min(sample) == max(sample) for sample in samples):  # statement 5: SSW is 0
        return 0.0 if len({sample[0] for sample in samples}) > 1 else None
    grand = math.fsum(value for sample in samples for value in sample) / n
    means = [math.fsum(sample) / len(sample) for sample in samples]
    between = math.fsum(len(sample) * (mean - grand) ** 2
                        for sample, mean in zip(samples, means, strict=True))
    within = math.fsum((value - mean) ** 2
                       for sample, mean in zip(samples, means, strict=True) for value in sample)
    statistic = (between / (k - 1)) / (within / (n - k))
    return float(fdtrc(k - 1, n - k, statistic))


def fisher_exact_p(table: Sequence[Sequence[int]]) -> float | None:
    """test.fisher.exact: the two-sided p-value, by summing over every table.

    The tables with the observed margins are walked row by row. A row is
    filled cell by cell; its last cell and the whole last row are what is
    left. The largest row and the largest column are put last, so that the
    cells that are walked are bounded by the smaller totals.
    """
    rows = _reduced(table)
    if len(rows) < 2 or len(rows[0]) < 2:
        return None
    rows.sort(key=sum)
    order = sorted(range(len(rows[0])), key=lambda j: sum(row[j] for row in rows))
    rows = [[row[j] for j in order] for row in rows]
    row_totals = [sum(row) for row in rows]
    column_totals = [sum(column) for column in zip(*rows, strict=True)]
    total = sum(row_totals)
    log_factorial = [0.0] * (total + 1)
    for value in range(2, total + 1):
        log_factorial[value] = log_factorial[value - 1] + math.log(value)
    constant = (sum(log_factorial[value] for value in row_totals + column_totals)
                - log_factorial[total])
    observed = constant - sum(log_factorial[count] for row in rows for count in row)
    limit = observed + math.log1p(FISHER_RELATIVE_EXCESS)
    last_row, last_column = len(rows) - 1, len(column_totals) - 1
    terms: list[float] = []
    tables = 0

    def fill(i: int, j: int, left_in_row: int, left: list[int], cells: float) -> None:
        """Walk the cells from row i, column j. `cells` is the sum of log(count!) so far."""
        nonlocal tables
        if i == last_row:  # the last row is what the columns have left
            tables += 1
            if tables > FISHER_MAX_TABLES:
                raise MethodError(
                    f"test.fisher.exact: more than {FISHER_MAX_TABLES} tables to sum; "
                    "the method does not approximate")
            log_probability = constant - cells - sum(log_factorial[count] for count in left)
            if log_probability <= limit:
                terms.append(math.exp(log_probability))
            return
        if j == last_column:  # the last cell of a row is what the row has left
            if left_in_row <= left[j]:
                left[j] -= left_in_row
                fill(i + 1, 0, row_totals[i + 1], left, cells + log_factorial[left_in_row])
                left[j] += left_in_row
            return
        # What the later columns can still take bounds this cell from below.
        lowest = max(0, left_in_row - sum(left[j + 1:]))
        for count in range(lowest, min(left_in_row, left[j]) + 1):
            left[j] -= count
            fill(i, j + 1, left_in_row - count, left, cells + log_factorial[count])
            left[j] += count

    fill(0, 0, row_totals[0], list(column_totals), 0.0)
    return min(1.0, math.fsum(terms))


# ---- test.cmh --------------------------------------------------------------------

CMH_STATISTICS = ("general_association", "row_mean_scores")
CMH_SCORES = ("table", "rank")


def cmh_p(strata: Sequence[Sequence[Sequence[int]]], values: Sequence[float] | None = None,
          statistic: str = "general_association", scores: str = "table") -> float | None:
    """test.cmh: the p-value of the Cochran-Mantel-Haenszel test over strata.

    `strata` holds one table per stratum, all with the same rows (the compared
    groups) and columns (the values of the analysis variable, in increasing
    order); `values` are those values, needed for table scores.
    """
    import numpy as np
    from scipy.special import chdtrc

    if statistic not in CMH_STATISTICS or scores not in CMH_SCORES:
        raise MethodError(f"test.cmh: unknown statistic {statistic!r} or scores {scores!r}")
    tables = [[list(row) for row in table] for table in strata]
    if not tables:
        return None
    shape = (len(tables[0]), len(tables[0][0]) if tables[0] else 0)
    for table in tables:
        if len(table) != shape[0] or any(len(row) != shape[1] for row in table):
            raise MethodError("test.cmh: the tables of the strata must have the same shape")
        for row in table:
            for count in row:
                if isinstance(count, bool) or count != int(count) or count < 0:
                    raise MethodError(f"test.cmh: a table holds counts, not {count!r}")
    if statistic == "row_mean_scores" and scores == "table":
        if values is None or len(values) != shape[1]:
            raise MethodError("test.cmh: table scores need one value per column")
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v)
               for v in values):
            raise MethodError("test.cmh: table scores need values that are numbers")
    # Statement 2: rows and columns empty over all strata are left out.
    counts = np.array(tables, dtype=float)
    rows = [i for i in range(shape[0]) if counts[:, i, :].sum() > 0]
    columns = [j for j in range(shape[1]) if counts[:, :, j].sum() > 0]
    if len(rows) < 2 or len(columns) < 2:
        return None
    counts = counts[:, rows, :][:, :, columns]
    r, c = len(rows), len(columns)
    picked = np.hstack([np.eye(r - 1), np.zeros((r - 1, 1))])
    g_sum, w_sum, used = None, None, 0
    for table in counts:
        n = table.sum()
        if n < 2:
            continue
        used += 1
        p, q = table.sum(axis=1) / n, table.sum(axis=0) / n
        mean = n * np.kron(p, q)
        cov = n * n / (n - 1) * np.kron(np.diag(p) - np.outer(p, p), np.diag(q) - np.outer(q, q))
        if statistic == "general_association":
            b = np.kron(picked, np.hstack([np.eye(c - 1), np.zeros((c - 1, 1))]))
        else:
            if scores == "table":
                a = np.array([float(values[j]) for j in columns])
            else:  # statement 6: midranks among the stratum's subjects
                totals = table.sum(axis=0)
                a = np.cumsum(totals) - totals + (totals + 1) / 2
            b = np.kron(picked, a[None, :])
        g = b @ (table.reshape(-1) - mean)
        w = b @ cov @ b.T
        g_sum = g if g_sum is None else g_sum + g
        w_sum = w if w_sum is None else w_sum + w
    if not used:
        return None
    # Statement 4: rank and Moore-Penrose inverse with one tolerance.
    singular = np.linalg.svd(w_sum, compute_uv=False)
    tolerance = singular.max() * max(w_sum.shape) * 2.0 ** -52 if singular.size else 0.0
    df = int((singular > tolerance).sum())
    if df == 0:
        return None
    inverse = np.linalg.pinv(w_sum, rcond=max(w_sum.shape) * 2.0 ** -52, hermitian=True)
    q_value = float(g_sum @ inverse @ g_sum)
    return float(chdtrc(df, q_value))


# ---- estimate.km_product_limit, test.logrank (issue #32, ADR-045) ----------------

KM_TRANSFORMS = ("log_log", "log", "linear")
# estimate.km_product_limit, statement 7: R survival's tolerance, sqrt(.Machine$double.eps).
HALF_TOLERANCE = 2.0 ** -26


def time_records(time: Sequence[object], censor: Sequence[object],
                 where: str = "time-to-event") -> list[tuple[float, bool]]:
    """(time, is an event) of every record with a time and a censor value
    (estimate.km_product_limit, statement 1; rule I20)."""
    if len(time) != len(censor):
        raise MethodError(f"{where}: {len(time)} times and {len(censor)} censor values")
    found = []
    for t, c in zip(time, censor, strict=True):
        if _missing(t) or _missing(c):
            continue
        if isinstance(t, str | bool) or isinstance(c, str | bool):
            raise MethodError(f"{where}: a time and a censor value are numbers, not "
                              f"{t!r} and {c!r}")
        t, c = float(t), float(c)
        if not math.isfinite(t) or not math.isfinite(c):
            raise MethodError(f"{where}: a time or censor value is not finite")
        if t < 0:
            raise MethodError(f"{where}: a negative time, {t!r}")
        found.append((t, c == 0))
    return found


def km_table(time: Sequence[object], censor: Sequence[object]) -> list[dict]:
    """estimate.km_product_limit, statements 2, 3 and 5: one row per distinct time with
    n(t), d(t), c(t), S(t) and V(t) (NaN where S(t) is 0)."""
    records = time_records(time, censor, "estimate.km_product_limit")
    events: dict[float, int] = {}
    censored: dict[float, int] = {}
    for t, event in records:
        into = events if event else censored
        into[t] = into.get(t, 0) + 1
    rows, n, s, v = [], len(records), 1.0, 0.0
    for t in sorted(set(events) | set(censored)):
        d, c = events.get(t, 0), censored.get(t, 0)
        if d:
            s = s * ((n - d) / n)
            v = math.nan if (math.isnan(v) or n == d) else v + d / (n * (n - d))
        rows.append({"time": t, "n": n, "d": d, "c": c, "s": s, "v": v})
        n -= d + c
    return rows


def km_curve(time: Sequence[object], censor: Sequence[object]) -> list[tuple]:
    """The data of the curve (statement 4): (time, mark, count, S(t), n(t)), one row per
    time and mark, the event row of a time before its censored row."""
    found = []
    for row in km_table(time, censor):
        if row["d"]:
            found.append((row["time"], "event", row["d"], row["s"], row["n"]))
        if row["c"]:
            found.append((row["time"], "censored", row["c"], row["s"], row["n"]))
    return found


def km_limits(s: float, v: float, transform: str, z: float) -> tuple[float, float]:
    """The pointwise limits of S(t) (statement 6); NaN where they are missing."""
    if math.isnan(v) or s == 0:
        return math.nan, math.nan
    root = math.sqrt(v)
    if transform == "linear":
        low, high = s - z * s * root, s + z * s * root
    elif transform == "log":
        low, high = s * math.exp(-z * root), s * math.exp(z * root)
    elif transform == "log_log":
        if s == 1:
            return math.nan, math.nan
        log_s = math.log(s)
        g, h = math.log(-log_s), z * root / abs(log_s)
        low, high = math.exp(-math.exp(g + h)), math.exp(-math.exp(g - h))
    else:
        raise MethodError(f"estimate.km_product_limit: unknown ci_transform {transform!r}")
    return min(max(low, 0.0), 1.0), min(max(high, 0.0), 1.0)


def km_median(times: Sequence[float], curve: Sequence[float]) -> float | None:
    """Statement 7: where the step curve C comes down to 1/2. `curve` holds C at every
    time of the records, in increasing order of `times`, NaN where it is missing."""
    if not times:
        return None
    points = [(0.0, 1.0), *zip(times, curve, strict=True)]
    if all(math.isnan(c) or c > 0.5 for _, c in points):
        return None
    # Only the first point of each value of C stays; the missing values are one value.
    kept: list[tuple[float, float]] = []
    values: set[float] = set()
    missing_kept = False
    for at, c in points:
        if math.isnan(c):
            if not missing_kept:
                missing_kept = True
                kept.append((at, c))
        elif c not in values:
            values.add(c)
            kept.append((at, c))

    def time_of_largest(level: float) -> float | None:
        """The time of the kept point with the largest value of C at most `level`."""
        under = [(c, at) for at, c in kept if not math.isnan(c) and c <= level]
        return max(under)[1] if under else None

    a = time_of_largest(0.5 + HALF_TOLERANCE)
    b = time_of_largest(0.5 - HALF_TOLERANCE)
    end = kept[-1][1]
    if a is not None and not math.isnan(end) and abs(end - 0.5) < HALF_TOLERANCE:
        return (a + times[-1]) / 2  # C ends at 1/2: the midpoint of that last part
    if a is None or b is None:
        return None
    return (a + b) / 2


def km_summary(time: Sequence[object], censor: Sequence[object], ci_transform: str = "log_log",
               confidence_level: int = 95) -> dict[str, float | int | None]:
    """estimate.km_product_limit: the counts, the median and the limits of the median."""
    from scipy.special import ndtri

    if ci_transform not in KM_TRANSFORMS:
        raise MethodError(f"estimate.km_product_limit: unknown ci_transform {ci_transform!r}")
    table = km_table(time, censor)
    result: dict[str, float | int | None] = {
        "n_events": sum(row["d"] for row in table),
        "n_censored": sum(row["c"] for row in table),
        "median": None, "median_lower_cl": None, "median_upper_cl": None}
    if not table:
        return result
    z = float(ndtri((1 + confidence_level / 100) / 2))
    times = [row["time"] for row in table]
    limits = [km_limits(row["s"], row["v"], ci_transform, z) for row in table]
    result["median"] = km_median(times, [row["s"] for row in table])
    result["median_lower_cl"] = km_median(times, [low for low, _ in limits])
    result["median_upper_cl"] = km_median(times, [high for _, high in limits])
    return result


def logrank_p(time: Sequence[object], censor: Sequence[object], group: Sequence[int | None],
              groups: int, strata: Sequence[object] | None = None) -> float | None:
    """test.logrank: `group` holds the index of a record's group (None for none) among
    `groups` groups; `strata` a stratum key per record (None where a stratum column is
    missing), or None for one stratum."""
    import numpy as np
    from scipy.special import chdtrc

    keys = list(strata) if strata is not None else [()] * len(time)
    if not len(time) == len(censor) == len(group) == len(keys):
        raise MethodError("test.logrank: the records' columns differ in length")
    rows = []
    for t, c, g, k in zip(time, censor, group, keys, strict=True):
        if g is None or k is None:
            continue
        found = time_records([t], [c], "test.logrank")
        if found:
            rows.append((*found[0], int(g), k))
    present = sorted({g for _, _, g, _ in rows})
    if len(present) < 2 or not any(event for _, event, _, _ in rows):
        return None
    position = {g: i for i, g in enumerate(present)}
    r = len(present)
    u = np.zeros(r)
    v = np.zeros((r, r))
    for stratum in sorted({k for _, _, _, k in rows}, key=repr):
        here = [(t, e, position[g]) for t, e, g, k in rows if k == stratum]
        times = np.array([t for t, _, _ in here])
        events = np.array([e for _, e, _ in here], dtype=bool)
        member = np.array([g for _, _, g in here])
        for t in sorted({t for t, e, _ in here if e}):
            at_risk = times >= t
            died = (times == t) & events
            n, d = int(at_risk.sum()), int(died.sum())
            n_g = np.array([(at_risk & (member == i)).sum() for i in range(r)], dtype=float)
            d_g = np.array([(died & (member == i)).sum() for i in range(r)], dtype=float)
            u += d_g - d * n_g / n
            if n > 1:
                w = d * (n - d) / (n - 1)
                share = n_g / n
                v += w * (np.diag(share) - np.outer(share, share))
    singular = np.linalg.svd(v, compute_uv=False)
    tolerance = singular.max() * max(v.shape) * 2.0 ** -52 if singular.size else 0.0
    df = int((singular > tolerance).sum())
    if df == 0:
        return None
    inverse = np.linalg.pinv(v, rcond=max(v.shape) * 2.0 ** -52, hermitian=True)
    return float(chdtrc(df, float(u @ inverse @ u)))


# ---- display.round.half_away_from_zero, display.round.half_even ------------------

ROUNDING_RULES = {"half_away_from_zero": ROUND_HALF_UP, "half_even": ROUND_HALF_EVEN}


def _rounded(value: float | int | None, decimals: int, rule: str) -> str | None:
    """A number as text with `decimals` decimals, by a rounding rule of the registry."""
    if rule not in ROUNDING_RULES:
        raise MethodError(f"unknown rounding rule '{rule}'; the registry has "
                          f"{', '.join(sorted(ROUNDING_RULES))}")
    if isinstance(decimals, bool) or not isinstance(decimals, int) or not 0 <= decimals <= 15:
        raise MethodError(f"decimals must be a whole number from 0 to 15, not {decimals!r}")
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise MethodError(f"a number is expected, not {value!r}")
    if isinstance(value, float) and not math.isfinite(value):
        raise MethodError(f"{value!r} cannot be rounded")
    # repr gives the shortest decimal that reads back as the same double.
    exact = Decimal(repr(value)) if isinstance(value, float) else Decimal(value)
    with localcontext() as context:
        context.prec = 400  # a double has at most 309 digits before the point
        rounded = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUNDING_RULES[rule])
    if rounded == 0:
        rounded = abs(rounded)  # a zero has no sign
    return format(rounded, "f")


def round_half_away(value: float | int | None, decimals: int) -> str | None:
    """display.round.half_away_from_zero: the number as text with `decimals` decimals."""
    return _rounded(value, decimals, "half_away_from_zero")


def round_half_even(value: float | int | None, decimals: int) -> str | None:
    """display.round.half_even: the number as text with `decimals` decimals."""
    return _rounded(value, decimals, "half_even")


# ---- display.pattern ------------------------------------------------------------

_MASK = re.compile(r"X+(?:[.]X+)?")


def pattern_mask(pattern: object) -> tuple[str, str, str]:
    """A result pattern taken apart: the text before its mask, the mask, the text after."""
    found = list(_MASK.finditer(pattern)) if isinstance(pattern, str) else []
    if len(found) != 1:
        raise MethodError(f"a pattern holds exactly one mask of the letter X, such as XX.X; "
                          f"{pattern!r} holds {len(found)}")
    return pattern[:found[0].start()], found[0].group(), pattern[found[0].end():]


ZERO_SIGNS = ("dropped", "kept")


def pattern_text(value: float | int | None, pattern: str, mock: bool = False,
                 rounding: str = "half_away_from_zero", zero_sign: str = "dropped") -> str | None:
    """display.pattern: a number as the text a result pattern asks for.

    With `mock` the mask itself is shown, in lower case, in place of the
    number: the text of a mock shell. `rounding` is the option of
    display.pattern; zero_sign "kept" gives display.pattern.signed (real-5b), an
    entry of its own, not an option of display.pattern.
    """
    before, mask, after = pattern_mask(pattern)
    if rounding not in ROUNDING_RULES:
        raise MethodError(f"unknown rounding rule '{rounding}'")
    if zero_sign not in ZERO_SIGNS:
        raise MethodError(f"unknown zero_sign '{zero_sign}'")
    if mock:
        return before + mask.lower() + after
    if value is None:
        return None
    rounded = _rounded(value, len(mask.partition(".")[2]), rounding)
    sign = "-" if rounded.startswith("-") else ""
    if zero_sign == "kept" and value < 0 and not sign:  # display.pattern.signed, statement 1
        sign = "-"
    digits = rounded.removeprefix("-")
    if "." in mask:
        digits = digits.rjust(len(mask))
    return before + sign + digits + after


# ---- display.pvalue, display.truncate (real-4, ADR-044, decision 7) ---------------

TRAILING_ZEROS = ("kept", "dropped")
ROUNDING_STEPS = ("once", "twice")
_BOUND = re.compile(r"\d*\.?\d+")


def bound_of(text: str) -> float:
    """The number a text `above` of display.pvalue names (statement 3): ">0.99" names 0.99."""
    found = _BOUND.findall(text) if isinstance(text, str) else []
    if len(found) != 1:
        raise MethodError(f"the text {text!r} names {len(found)} numbers; display.pvalue "
                          "needs one")
    return float(found[0])


def pvalue_text(value: float | int | None, pattern: str, mock: bool = False,
                rounding: str = "half_away_from_zero", below: str | None = None,
                above: str | None = None, flag: tuple[float, str] | None = None,
                trailing_zeros: str = "kept", rounding_steps: str = "once") -> str | None:
    """display.pvalue: a p-value as the text a part of a layout asks for.

    `below`, `above` and `flag` (a number and a text) are keys of the part;
    `trailing_zeros` and `rounding_steps` are the entry's options, `rounding`
    that of display.pattern. With every key absent it is display.pattern.
    """
    if trailing_zeros not in TRAILING_ZEROS:
        raise MethodError(f"unknown trailing_zeros '{trailing_zeros}'")
    if rounding_steps not in ROUNDING_STEPS:
        raise MethodError(f"unknown rounding_steps '{rounding_steps}'")
    before, mask, after = pattern_mask(pattern)
    if mock or value is None:  # statement 1
        return pattern_text(value, pattern, mock=mock, rounding=rounding)
    decimals = len(mask.partition(".")[2])
    if below is not None and value < 10.0 ** -decimals:  # statement 2
        text = below
    elif above is not None and value > bound_of(above):  # statement 3
        text = above
    else:
        shown = value
        if rounding_steps == "twice" and decimals < 4 and value >= 10.0 ** -decimals:
            shown = float(_rounded(value, 4, rounding))  # statements 4 and 7
        text = pattern_text(shown, pattern, rounding=rounding)
        number = text[len(before):len(text) - len(after)]
        if trailing_zeros == "dropped" and "." in number and float(number) != 0:  # statement 5
            text = before + number.rstrip("0").rstrip(".") + after
    if flag is not None and value < flag[0]:  # statement 6
        text += flag[1]
    return text


def truncate_text(label: str, characters: int) -> str:
    """display.truncate: a label cut after `characters` characters, blanks at its end
    dropped; a label no longer than that as it is."""
    if isinstance(characters, bool) or not isinstance(characters, int) or characters < 1:
        raise MethodError(f"a number of characters is a whole number from 1, not {characters!r}")
    if len(label) <= characters:  # statement 1
        return label
    return label[:characters].rstrip(" ")  # statement 2
