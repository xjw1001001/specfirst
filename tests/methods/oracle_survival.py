"""A second computation of the vectors of the time-to-event methods (issue #32, ADR-045).

The engines compute in floating point: the Python engine with numpy and scipy, the R
engine in base R for estimate.km_product_limit and test.logrank and with
survival::coxph for model.cox_ph. This module shares none of that:

- estimate.km_product_limit: the estimate and Greenwood's sum in exact fractions; the
  pointwise limits in decimal arithmetic with 60 digits (exp and ln of Python's decimal
  module, the normal quantile by bisection on the series of erf, oracle_models); the
  median by the points of statement 7, compared with 1/2 exactly.
- test.logrank: observed minus expected and their covariance in fractions, the quadratic
  form exactly (oracle._quadratic_form), the tail by the finite series (oracle.chisq_sf).
- model.cox_ph: the log partial likelihood, its gradient and its second derivatives
  written out from statement 3 for each value of ties (the discrete likelihood by
  enumerating every subset of the risk set), maximized by Newton's method in 60-digit
  decimals until a step is below 1e-40; the covariance by Gauss-Jordan elimination.

Nothing here is used by an engine.
"""

from __future__ import annotations

import itertools
from decimal import Decimal, localcontext
from fractions import Fraction

import oracle
import oracle_models

PRECISION = 60
TOLERANCE = Decimal(2) ** -26  # R survival's sqrt(.Machine$double.eps), statement 7
HALF = Decimal(1) / 2


class NotFinite(Exception):
    """The log partial likelihood of a vector has no finite maximum."""


def _number(value) -> Fraction:
    return Fraction(str(value))


def _float(value: Decimal | Fraction | None) -> float | None:
    if value is None:
        return None
    if isinstance(value, Fraction):
        return value.numerator / value.denominator
    return float(value)


def _records(time, censor) -> list[tuple[Fraction, bool]]:
    """(time, is an event) of every record with a time and a censor value (statement 1)."""
    found = []
    for t, c in zip(time, censor, strict=True):
        if t is None or c is None:
            continue
        if _number(t) < 0:
            raise ValueError("a negative time")
        found.append((_number(t), _number(c) == 0))
    return found


# ---- estimate.km_product_limit ---------------------------------------------------------


def km_table(time, censor) -> list[dict]:
    """One row per distinct time: n, d, c, S (exact) and V (exact, None where S is 0)."""
    records = _records(time, censor)
    rows, s, v = [], Fraction(1), Fraction(0)
    for t in sorted({u for u, _ in records}):
        n = sum(1 for u, _ in records if u >= t)
        d = sum(1 for u, event in records if u == t and event)
        c = sum(1 for u, event in records if u == t and not event)
        if d:
            s = s * Fraction(n - d, n)
            v = None if (v is None or n == d) else v + Fraction(d, n * (n - d))
        rows.append({"time": t, "n": n, "d": d, "c": c, "s": s, "v": v})
    return rows


def curve_rows(time, censor) -> list[tuple]:
    """The data of the curve (statement 4): (time, mark, count, S, n), event row first."""
    found = []
    for row in km_table(time, censor):
        if row["d"]:
            found.append((float(row["time"]), "event", row["d"], _float(row["s"]), row["n"]))
        if row["c"]:
            found.append((float(row["time"]), "censored", row["c"], _float(row["s"]),
                          row["n"]))
    return found


def _limits(s: Fraction, v: Fraction | None, transform: str,
            z: Decimal) -> tuple[Decimal | None, Decimal | None]:
    """The pointwise limits of statement 6, in decimals."""
    if v is None or s == 0:
        return None, None
    sd = oracle_models._decimal(s)
    root = oracle_models._decimal(v).sqrt()
    if transform == "linear":
        low, high = sd - z * sd * root, sd + z * sd * root
    elif transform == "log":
        low, high = sd * (-z * root).exp(), sd * (z * root).exp()
    elif transform == "log_log":
        if s == 1:
            return None, None
        log_s = sd.ln()
        g = (-log_s).ln()
        h = z * root / abs(log_s)
        low, high = (-(g + h).exp()).exp(), (-(g - h).exp()).exp()
    else:
        raise ValueError(f"unknown ci_transform {transform}")
    clip = (lambda x: min(max(x, Decimal(0)), Decimal(1)))  # noqa: E731
    return clip(low), clip(high)


def median_of(points: list[tuple[Fraction, Decimal | None]], last_time: Fraction) -> float | None:
    """Statement 7: points (t, C(t)) at every time of the records, in increasing order."""
    with localcontext() as context:
        context.prec = PRECISION
        values = [(Fraction(0), Decimal(1)), *points]
        if not any(c is not None and c <= HALF for _, c in values):
            return None
        kept, seen = [], []
        for t, c in values:
            if any(c == other for other in seen) or (c is None and None in seen):
                continue
            seen.append(c)
            kept.append((t, c))
        present = [(t, c) for t, c in kept if c is not None]
        low = [(c, t) for t, c in present if c <= HALF + TOLERANCE]
        below = [(c, t) for t, c in present if c <= HALF - TOLERANCE]
        a = max(low)[1] if low else None
        b = max(below)[1] if below else None
        last = kept[-1][1]
        if a is not None and last is not None and abs(last - HALF) < TOLERANCE:
            return _float((a + last_time) / 2)
        if a is None or b is None:
            return None
        return _float((a + b) / 2)


def km_summary(time, censor, ci_transform: str = "log_log",
               confidence_level: int = 95) -> dict:
    """What estimate.km_product_limit gives for one cell."""
    table = km_table(time, censor)
    result = {"n_events": sum(row["d"] for row in table),
              "n_censored": sum(row["c"] for row in table),
              "median": None, "median_lower_cl": None, "median_upper_cl": None}
    if not table:
        return result
    with localcontext() as context:
        context.prec = PRECISION
        z = oracle_models.quantile(confidence_level, None)
        last = table[-1]["time"]
        estimate, lower, upper = [], [], []
        for row in table:
            low, high = _limits(row["s"], row["v"], ci_transform, z)
            estimate.append((row["time"], oracle_models._decimal(row["s"])))
            lower.append((row["time"], low))
            upper.append((row["time"], high))
        result["median"] = median_of(estimate, last)
        result["median_lower_cl"] = median_of(lower, last)
        result["median_upper_cl"] = median_of(upper, last)
    return result


# ---- test.logrank ----------------------------------------------------------------------


def logrank_p(time, censor, group, groups, strata=None) -> float | None:
    """test.logrank in fractions. `group`: a group ID per record (None for none);
    `strata`: a stratum key per record (None for missing), or None for one stratum."""
    keys = strata if strata is not None else [0] * len(time)
    records = [(_number(t), _number(c) == 0, groups.index(g), k)
               for t, c, g, k in zip(time, censor, group, keys, strict=True)
               if t is not None and c is not None and g is not None and k is not None]
    present = sorted({g for _, _, g, _ in records})
    if len(present) < 2 or not any(event for _, event, _, _ in records):
        return None
    r = len(present)
    position = {g: i for i, g in enumerate(present)}
    u = [Fraction(0)] * r
    v = [[Fraction(0)] * r for _ in range(r)]
    for stratum in sorted({k for _, _, _, k in records}, key=str):
        here = [(t, e, position[g]) for t, e, g, k in records if k == stratum]
        for t in sorted({t for t, e, _ in here if e}):
            at_risk = [g for s, _, g in here if s >= t]
            died = [g for s, e, g in here if s == t and e]
            n, d = len(at_risk), len(died)
            n_g = [at_risk.count(i) for i in range(r)]
            d_g = [died.count(i) for i in range(r)]
            w = Fraction(d * (n - d), n - 1) if n > 1 else Fraction(0)
            for i in range(r):
                u[i] += d_g[i] - Fraction(d * n_g[i], n)
                for j in range(r):
                    v[i][j] += w * Fraction(n_g[i], n) * (int(i == j) - Fraction(n_g[j], n))
    statistic, df = oracle._quadratic_form(v, u)
    if df == 0:
        return None
    return oracle.chisq_sf(_float(statistic), df)


# ---- model.cox_ph ----------------------------------------------------------------------


def _solve(matrix: list[list[Decimal]], vector: list[Decimal]) -> list[Decimal]:
    size = len(vector)
    work = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda i: abs(work[i][column]))
        if work[pivot][column] == 0:
            raise oracle_models.NotFullRank("the information is singular")
        work[column], work[pivot] = work[pivot], work[column]
        for i in range(size):
            if i != column and work[i][column] != 0:
                factor = work[i][column] / work[column][column]
                work[i] = [x - factor * y for x, y in zip(work[i], work[column], strict=True)]
    return [work[i][size] / work[i][i] for i in range(size)]


def _inverse(matrix: list[list[Decimal]]) -> list[list[Decimal]]:
    size = len(matrix)
    columns = [_solve(matrix, [Decimal(int(i == j)) for i in range(size)])
               for j in range(size)]
    return [[columns[j][i] for j in range(size)] for i in range(size)]


def _design(case: dict) -> dict | None:
    """The model records and their design (statements 1 and 2), or None when every result
    is missing by statement 8 before any fit."""
    given, options = case["input"], case.get("options") or {}
    groups, reference = list(given["groups"]), options["reference"]
    factors = list(options.get("factors") or [])
    covariates = list(options.get("covariates") or [])
    strata = list(options.get("strata") or [])

    def column(kind: str, name: str) -> list:
        return given[kind][name]

    rows = []
    for i, (t, c, g) in enumerate(zip(given["time"], given["censor"], given["group"],
                                      strict=True)):
        values = ([column("factors", f)[i] for f in factors]
                  + [column("covariates", f)[i] for f in covariates]
                  + [column("strata", f)[i] for f in strata])
        if t is None or c is None or g is None or g not in groups:
            continue
        if any(value is None or value == "" for value in values):
            continue
        rows.append({"time": _number(t), "event": _number(c) == 0, "group": g,
                     "factors": [str(column("factors", f)[i]) for f in factors],
                     "covariates": [_number(column("covariates", f)[i]) for f in covariates],
                     "stratum": tuple(str(column("strata", f)[i]) for f in strata)})
    present = [g for g in groups if any(row["group"] == g for row in rows)]
    if reference not in present or len(present) < 2 or not any(r["event"] for r in rows):
        return None
    others = [g for g in present if g != reference]
    if any(not any(r["event"] for r in rows if r["group"] == g) for g in present):
        return None  # monotone likelihood: a group without an event (statement 8)
    levels = []
    for k in range(len(factors)):
        found = sorted({row["factors"][k] for row in rows})
        levels.append(found[1:] if len(found) > 1 else [])
    for row in rows:
        x = [Fraction(int(row["group"] == g)) for g in others]
        for k, kept in enumerate(levels):
            x += [Fraction(int(row["factors"][k] == level)) for level in kept]
        x += row["covariates"]
        row["x"] = [oracle_models._decimal(value) for value in x]
    return {"rows": rows, "others": others, "p": len(rows[0]["x"])}


def _likelihood(model: dict, beta: list[Decimal], ties: str):
    """The log partial likelihood, its gradient and the observed information (statement 3)."""
    p = model["p"]
    total = Decimal(0)
    gradient = [Decimal(0)] * p
    information = [[Decimal(0)] * p for _ in range(p)]
    for stratum in sorted({row["stratum"] for row in model["rows"]}):
        rows = [row for row in model["rows"] if row["stratum"] == stratum]
        for row in rows:
            row["eta"] = sum((b * x for b, x in zip(beta, row["x"], strict=True)), Decimal(0))
            row["w"] = row["eta"].exp()
        for t in sorted({row["time"] for row in rows if row["event"]}):
            risk = [row for row in rows if row["time"] >= t]
            died = [row for row in risk if row["time"] == t and row["event"]]
            d = len(died)
            total += sum((row["eta"] for row in died), Decimal(0))
            for j in range(p):
                gradient[j] += sum((row["x"][j] for row in died), Decimal(0))
            if ties == "discrete":
                parts = []
                for subset in itertools.combinations(risk, d):
                    x = [sum((row["x"][j] for row in subset), Decimal(0)) for j in range(p)]
                    w = sum((row["eta"] for row in subset), Decimal(0)).exp()
                    parts.append((w, x))
                terms = [(parts, 1)]
            else:
                terms = []
                for k in range(d if ties == "efron" else 1):
                    f = Decimal(k) / Decimal(d) if ties == "efron" else Decimal(0)
                    dead = {id(row) for row in died}  # by identity: two records may be equal
                    weights = [(row["w"] * (1 - f if id(row) in dead else 1), row["x"])
                               for row in risk]
                    terms.append((weights, 1 if ties == "efron" else d))
            for weights, times in terms:
                s0 = sum((w for w, _ in weights), Decimal(0))
                s1 = [sum((w * x[j] for w, x in weights), Decimal(0)) for j in range(p)]
                s2 = [[sum((w * x[i] * x[j] for w, x in weights), Decimal(0))
                       for j in range(p)] for i in range(p)]
                total -= times * s0.ln()
                for i in range(p):
                    gradient[i] -= times * s1[i] / s0
                    for j in range(p):
                        information[i][j] += times * (s2[i][j] / s0 - s1[i] * s1[j] / (s0 * s0))
    return total, gradient, information


def cox_fit(case: dict) -> dict:
    """What model.cox_ph gives: one mapping per operation, from group to value."""
    options = case.get("options") or {}
    groups, reference = list(case["input"]["groups"]), options["reference"]
    operations = ("estimate", "se", "hazard_ratio", "lower_cl", "upper_cl", "p_value")
    result = {name: {g: None for g in groups if g != reference} for name in operations}
    with localcontext() as context:
        context.prec = PRECISION
        model = _design(case)
        if model is None:
            return result
        ties = options.get("ties", "breslow")
        beta = [Decimal(0)] * model["p"]
        value, gradient, information = _likelihood(model, beta, ties)
        for _ in range(200):
            step = _solve(information, gradient)
            scale = Decimal(1)
            while True:
                trial = [b + scale * s for b, s in zip(beta, step, strict=True)]
                new_value, new_gradient, new_information = _likelihood(model, trial, ties)
                if new_value >= value - Decimal(10) ** -50 or scale < Decimal(10) ** -6:
                    break
                scale /= 2
            beta, value, gradient, information = trial, new_value, new_gradient, new_information
            if max(abs(scale * s) for s in step) < Decimal(10) ** -40:
                break
        else:
            raise NotFinite("Newton's method did not converge")
        if max(abs(b) for b in beta) > 30:
            raise NotFinite("a coefficient runs away: no finite maximum")
        covariance = _inverse(information)
        z = oracle_models.quantile(int(options.get("confidence_level", 95)), None)
        for k, g in enumerate(model["others"]):
            estimate = beta[k]
            se = covariance[k][k].sqrt()
            result["estimate"][g] = float(estimate)
            result["se"][g] = float(se)
            result["hazard_ratio"][g] = float(estimate.exp())
            result["lower_cl"][g] = float((estimate - z * se).exp())
            result["upper_cl"][g] = float((estimate + z * se).exp())
            result["p_value"][g] = oracle_models.two_sided_p(estimate / se, None)
    return result


def expected(method: str, case: dict) -> dict:
    given, options = case["input"], case.get("options") or {}
    if method == "estimate.km_product_limit":
        return km_summary(given["time"], given["censor"], **options)
    if method == "test.logrank":
        names = list(options.get("strata") or [])
        strata = None
        if names:
            strata = [None if any(given["strata"][n][i] in (None, "") for n in names)
                      else tuple(str(given["strata"][n][i]) for n in names)
                      for i in range(len(given["time"]))]
        return {"p_value": logrank_p(given["time"], given["censor"], given["group"],
                                     list(given["groups"]), strata)}
    if method == "model.cox_ph":
        return cox_fit(case)
    raise oracle.NotCovered(method)
