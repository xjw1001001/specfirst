"""Bind a study's ADaM to a local AE analysis view.

Every predicate reads its original dataset. Aliases apply simultaneously to
the selected events. The resulting flags describe this view only. Neither
input is modified. Diagnostics name columns, never participant values.
"""

import math
from datetime import date, datetime, time

import pandas as pd

_SUBJECT = ("STUDYID", "USUBJID")
_EVENT = (*_SUBJECT, "AESEQ")
_REQUIRED = {"population", "window", "treatment", "arms"}
_OPTIONAL = {"match_treatment", "aliases", "worst"}
_COMPARE = {"eq", "ne", "lt", "le", "gt", "ge"}


class ViewError(ValueError):
    """Invalid or incomplete AE view bindings."""


def _name(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ViewError("Expected a nonempty column name or label")
    return value


def _literal(value: object) -> None:
    if isinstance(value, str) and value.strip():
        return
    if isinstance(value, int | float) and not isinstance(value, bool) and math.isfinite(value):
        return
    raise ViewError("Expected text or a finite number. Test missing values explicitly")


def _choices(values: object) -> None:
    if not isinstance(values, list) or not values:
        raise ViewError("Expected a nonempty list of values")
    for item in values:
        _literal(item)
    if len(values) != len(set(values)):
        raise ViewError("Duplicate values")
    if any(isinstance(item, str) != isinstance(values[0], str) for item in values):
        raise ViewError("Use either numbers or text in a list of values")


def required(expr: dict) -> set[str]:
    """Validate a predicate and collect all dependencies, including the right operand."""
    if not isinstance(expr, dict):
        raise ViewError("Expected a predicate")
    if set(expr) in ({"all"}, {"any"}):
        parts = next(iter(expr.values()))
        if not isinstance(parts, list) or not parts:
            raise ViewError("Expected a nonempty list of predicates")
        return set().union(*(required(part) for part in parts))

    column = _name(expr.get("column"))
    op = expr.get("op")
    if not isinstance(op, str):
        raise ViewError("Expected a predicate operator")
    args = set(expr) - {"column", "op"}
    if op in ("missing", "present") and not args:
        return {column}
    if op == "in" and args == {"value"}:
        _choices(expr["value"])
        return {column}
    if op in _COMPARE and args == {"other"}:
        return {column, _name(expr["other"])}
    if op in _COMPARE and args == {"days_since", "value"}:
        if not isinstance(expr["value"], int) or isinstance(expr["value"], bool):
            raise ViewError("Expected an integer number of days")
        return {column, _name(expr["days_since"])}
    if op in _COMPARE and args == {"value"}:
        _literal(expr["value"])
        return {column}
    raise ViewError(f"Unsupported predicate or invalid operands on {column}")


def _missing(series: pd.Series) -> pd.Series:
    blank = series.astype(object).map(lambda x: isinstance(x, str) and not x.strip())
    return series.isna() | blank.astype(bool)


def _ordinals(series: pd.Series) -> pd.Series:
    """Validate each nonmissing date, even if the opposite operand is missing."""
    error = f"Expected a complete calendar date in {series.name}"

    def ordinal(value):
        if isinstance(value, str):
            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                raise ViewError(error) from None
            if parsed.isoformat() != value:
                raise ViewError(error)
            return parsed.toordinal()
        if isinstance(value, datetime) and (
            value.tzinfo is not None or value.time() != time.min or getattr(value, "nanosecond", 0)
        ):
            raise ViewError(error)
        if not isinstance(value, date):
            raise ViewError(error)
        return value.toordinal()

    pairs = zip(series, _missing(series), strict=True)
    days = [None if missing else ordinal(value) for value, missing in pairs]
    return pd.Series(days, index=series.index, dtype="Int64")


def _compatible(left: pd.Series, right: pd.Series | list) -> None:
    """Compare like types. Pandas considers integer 1 unequal to text '1' without error."""

    def kind(values):
        if isinstance(values, pd.Series) and isinstance(values.dtype, pd.CategoricalDtype):
            values = values.astype(object)
        name = pd.api.types.infer_dtype(values, skipna=True)
        if name in {"integer", "floating", "mixed-integer-float", "decimal"}:
            return "number"
        return name

    if len(left) and len(right):
        lhs, rhs = kind(left), kind(right)
        if lhs != rhs or lhs.startswith("mixed"):
            raise ViewError(f"Incompatible comparison on {left.name}")


def _evaluate(frame: pd.DataFrame, expr: dict) -> pd.Series:
    for key in ("all", "any"):
        if key in expr:
            parts = iter(expr[key])
            result = _evaluate(frame, next(parts))
            for part in parts:
                rhs = _evaluate(frame, part)
                result = result & rhs if key == "all" else result | rhs
            return result

    col, op = expr["column"], expr["op"]
    left = frame[col]
    if "days_since" in expr:
        # Signed calendar difference. Lower and upper bounds are independent.
        left = _ordinals(left) - _ordinals(frame[expr["days_since"]])
    missing = _missing(left)
    if op == "missing":
        return missing
    if op == "present":
        return ~missing
    if op == "in":
        _compatible(left[~missing], expr["value"])
        return ~missing & left.isin(expr["value"])

    # Compare only complete pairs. In particular, missing NE a value is false.
    keep = ~missing
    if "other" in expr:
        right = frame[expr["other"]]
        present = ~_missing(right)
        _compatible(left[keep], right[present])
        keep &= present
        operand = right[keep]
    else:
        operand = expr["value"]
        _compatible(left[keep], [operand])
    result = pd.Series(False, index=frame.index)
    try:
        result.loc[keep] = getattr(left[keep], op)(operand).to_numpy(dtype=bool)
    except (TypeError, ValueError):
        raise ViewError(f"Incompatible comparison on {col}") from None
    return result


def mask(frame: pd.DataFrame, expr: dict) -> pd.Series:
    """Evaluate a validated predicate over a single dataset, preserving its index."""
    absent = required(expr) - set(frame)
    if absent:
        raise ViewError("Missing columns: " + ", ".join(sorted(absent)))
    return _evaluate(frame, expr)


def _arms(items: list) -> dict:
    if not isinstance(items, list) or not items:
        raise ViewError("Expected at least one arm")
    result = {}
    for item in items:
        if not isinstance(item, dict) or set(item) != {"value", "label"}:
            raise ViewError("Each arm requires value and label")
        value, label = item["value"], _name(item["label"])
        _literal(value)
        if value in result or label in result.values():
            raise ViewError("Duplicate treatment value or label")
        result[value] = label
    return result


def _key_issues(frame: pd.DataFrame, dataset: str, keys: tuple[str, ...]) -> list[str]:
    """Count defects in the unfiltered source without disclosing any key values."""
    if not frame.columns.is_unique:
        raise ViewError(f"Duplicate input column in {dataset}")
    issues = []
    absent = [f"{dataset}.{k}" for k in keys if k not in frame]
    if absent:
        issues.append("Missing key columns: " + ", ".join(absent))
    missing = {k: _missing(frame[k]) for k in keys if k in frame}
    blanks = [f"{dataset}.{k}={mask.sum()}" for k, mask in missing.items() if mask.any()]
    if blanks:
        issues.append("Blank key cells: " + ", ".join(blanks))
    if not absent:
        complete = frame[list(keys)]
        if blanks:
            complete = complete.loc[~pd.DataFrame(missing).any(axis=1)]
        repeated = complete.duplicated(keep=False)
        if repeated.any():
            columns = ", ".join(f"{dataset}.{k}" for k in keys)
            groups = len(complete.loc[repeated].drop_duplicates())
            issues.append(f"{columns}: duplicate keys (rows={repeated.sum()}, groups={groups})")
    return issues


def _check_links(sl: pd.DataFrame, events: pd.DataFrame, dataset: str) -> None:
    studies = sl.STUDYID.nunique()
    unmatched = ~events.STUDYID.isin(sl.STUDYID)
    if studies != 1 or unmatched.any():
        raise ViewError(
            f"Expected a single common study (ADSL studies={studies}, "
            f"unmatched {dataset} rows={unmatched.sum()})"
        )
    orphan = ~events.USUBJID.isin(sl.USUBJID)
    if orphan.any():
        subjects = events.loc[orphan, "USUBJID"].nunique()
        raise ViewError(
            f"{dataset} subject absent from unfiltered ADSL "
            f"(rows={orphan.sum()}, subjects={subjects})"
        )


def _preflight(
    sl: pd.DataFrame, ae: pd.DataFrame, spec: dict, partial: bool
) -> tuple[dict, dict[str, str]]:
    if not isinstance(spec, dict) or not _REQUIRED <= set(spec) <= _REQUIRED | _OPTIONAL:
        raise ViewError("Expected population, window, treatment, arms and only known options")
    arms = _arms(spec["arms"])
    subjects = required(spec["population"]) | {_name(spec["treatment"])}
    events = required(spec["window"])
    if "match_treatment" in spec:
        events.add(_name(spec["match_treatment"]))
    aliases = spec.get("aliases", {})
    if not isinstance(aliases, dict):
        raise ViewError("Expected a mapping of aliases to source columns")
    optional = {}
    for target, source in aliases.items():
        if _name(target) in (*_EVENT, "TRTEMFL"):
            raise ViewError("Cannot alias a record key or the analysis window flag")
        optional[target] = _name(source)
    if "worst" in spec:
        worst = spec["worst"]
        if not isinstance(worst, dict) or set(worst) != {"column", "levels", "flag"}:
            raise ViewError("Worst grade requires column, levels and flag")
        column = _name(worst["column"])
        _choices(worst["levels"])
        flag = _name(worst["flag"])
        if flag in set(ae) | set(aliases) | {"TRTEMFL", column}:
            raise ViewError("Worst flag would overwrite an existing column")
        optional[flag] = aliases.get(column, column)

    unavailable = {k: v for k, v in optional.items() if v not in ae}
    if not partial:
        events.update(unavailable.values())
    issues = _key_issues(sl, "ADSL", _SUBJECT) + _key_issues(ae, "ADAE", _EVENT)
    missing = [f"ADSL.{c}" for c in sorted(subjects.difference(sl, _SUBJECT))]
    missing += [f"ADAE.{c}" for c in sorted(events.difference(ae, _EVENT))]
    if missing:
        issues.append("Missing source columns: " + ", ".join(missing))
    if issues:
        raise ViewError("; ".join(issues))
    _check_links(sl, ae, "ADAE")
    if "match_treatment" in spec:
        event_arm, subject_arm = ae[spec["match_treatment"]], sl[spec["treatment"]]
        _compatible(event_arm[~_missing(event_arm)], subject_arm[~_missing(subject_arm)])
    return arms, unavailable


def prepare(
    adsl: pd.DataFrame, adae: pd.DataFrame, spec: dict
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Select denominators and eligible events, then bind fields for this analysis only."""
    pop, events, _ = _prepare(adsl, adae, spec, partial=False)
    return pop, events


def prepare_partial(
    adsl: pd.DataFrame, adae: pd.DataFrame, spec: dict
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str]]:
    """Allow absent aliases or grade sources and report each unavailable output field."""
    return _prepare(adsl, adae, spec, partial=True)


def _prepare(
    adsl: pd.DataFrame, adae: pd.DataFrame, spec: dict, *, partial: bool
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str]]:
    arms, unavailable = _preflight(adsl, adae, spec, partial)
    pop = adsl.loc[_evaluate(adsl, spec["population"])].reset_index(drop=True)
    treatment = pop.set_index("USUBJID")[spec["treatment"]]
    labels = treatment.map(arms)
    if labels.isna().any():
        raise ViewError("Missing or unmapped treatment in the selected population")

    keep = _evaluate(adae, spec["window"]) & adae.USUBJID.isin(treatment.index)
    if "match_treatment" in spec:
        keep &= adae[spec["match_treatment"]].eq(adae.USUBJID.map(treatment)).fillna(False)
    selected = adae.loc[keep].reset_index(drop=True)
    events = selected.drop(columns=list(unavailable), errors="ignore")
    for target, source in spec.get("aliases", {}).items():
        if target not in unavailable:
            events[target] = selected[source]

    if "worst" in spec and spec["worst"]["flag"] not in unavailable:
        worst = spec["worst"]
        rank = events[worst["column"]].map({v: i for i, v in enumerate(worst["levels"])})
        if rank.isna().any():
            raise ViewError("Missing or unmapped severity in the selected window")
        # Mapping an unordered categorical can preserve its unordered dtype.
        rank = rank.astype("int64")
        highest = rank.groupby(events.USUBJID).transform("max")
        events[worst["flag"]] = rank.eq(highest).map({True: "Y", False: "N"})

    pop["TRT01A"] = labels.to_numpy()
    pop["SAFFL"] = "Y"
    events["TRTEMFL"] = "Y"
    return pop, events, unavailable
