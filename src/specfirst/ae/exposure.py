"""Display person-years and event rates alongside a canonical summary event count.

Durations are supplied in days on ADSL. The caller chooses the duration column
appropriate to the analysis window. There is no censoring at the first event.
"""

from decimal import Decimal
from fractions import Fraction
from numbers import Real

from .display import _arm, _count
from .formatting import format_number
from .view import ViewError, mask


def _options(spec):
    cfg = spec["exposure"]
    keys = {"column", "events", "days_per_year", "per", "digits", "zero_policy",
            "exposure_label", "rate_label"}
    if not isinstance(cfg, dict) or set(cfg) - keys:
        raise ViewError("Invalid exposure options")
    cfg = {"digits": 1, "days_per_year": 365.25, "per": 100, "zero_policy": "blank",
           "exposure_label": "Person-years", **cfg}
    for key in ("days_per_year", "per"):
        value = cfg[key]
        if type(value) not in (int, float) or not 0 < value < float("inf"):
            raise ViewError(f"Expected positive finite exposure {key}")
    cfg.setdefault("rate_label", f"Events per {cfg['per']} person-years")
    for key in ("column", "events", "exposure_label", "rate_label"):
        value = cfg.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ViewError(f"Expected nonempty exposure {key}")
    if not any(r["id"] == cfg["events"] and r.get("measure") == "events"
               for r in spec.get("summary", [])):
        raise ViewError("Expected a summary event count for exposure")
    digits = cfg["digits"]
    if type(digits) is not int or not 0 <= digits <= 3:
        raise ViewError("Expected integer exposure digits from 0 to 3")
    if cfg["zero_policy"] not in ("blank", "dash"):
        raise ViewError("Expected blank or dash for exposure zero_policy")
    return cfg


def _days(value, column):
    if isinstance(value, (Real, Decimal)) and not isinstance(value, bool):
        try:
            days = Fraction(str(value))
        except ValueError:
            pass
        else:
            if days >= 0:
                return days
    raise ViewError(f"Expected finite nonnegative exposure days in ADSL.{column}")


def _totals(adsl, spec, column):
    """Sum each selected subject's duration once, including those without events."""
    if column not in adsl:
        raise ViewError(f"Missing exposure column: ADSL.{column}")
    view = spec["view"]
    arms = {a["value"]: a["label"] for a in view["arms"]}
    days = dict.fromkeys(arms.values(), Fraction(0))
    sizes = dict.fromkeys(arms.values(), 0)
    pop = adsl.loc[mask(adsl, view["population"])]
    for arm, value in zip(pop[view["treatment"]], pop[column], strict=True):
        label = arms[arm]
        days[label] += _days(value, column)
        sizes[label] += 1
    total = spec.get("total", {})
    if total.get("rule", "none") != "none":
        if "Total" in sizes:
            raise ViewError("Ambiguous exposure total column")
        included = [a for a in sizes if a != total.get("control")]
        days["Total"] = sum((days[a] for a in included), Fraction(0))
        sizes["Total"] = sum(sizes[a] for a in included)
    return sizes, days


def _append(grid, row, code, refs, value, text, **details):
    """Keep exact values in JSON-safe audit records separate from canonical ARD."""
    path = f"{grid['output_id']}/{row['id']}/{code}"
    key = f"derived:{path}"
    grid.setdefault("derived", {})[key] = {
        "id": key, "ard": refs, "raw_value": None if value is None else str(value), **details,
    }
    row["cells"].append({"id": f"cell:{path}", "column": code, "text": text,
                         "ard": refs, "derived": key})
    return key


def apply_exposure(grids, ard, spec, adsl, rows):
    """Insert two display rows only if their requested numerator was produced."""
    if "exposure" not in spec:
        return
    cfg = _options(spec)
    index = next((i for i, r in enumerate(rows, 1) if r["id"] == cfg["events"]), None)
    if index is None:  # Missing event dependencies are reported by the summary planner.
        return

    grid = grids["summary"]
    header, events = grid["rows"][0], grid["rows"][index]
    sizes, days = _totals(adsl, spec, cfg["column"])
    per = Fraction(str(cfg["per"]))
    year = Fraction(str(cfg["days_per_year"]))
    digits, fmt = cfg["digits"], spec.get("format", {})
    missing = "-" if cfg["zero_policy"] == "dash" else ""
    time = {"id": "person_years", "label": cfg["exposure_label"], "cells": []}
    rates = {"id": "event_rate", "label": cfg["rate_label"], "cells": []}
    for column, den, num in zip(grid["columns"], header["cells"], events["cells"], strict=True):
        label, code = column["label"], column["id"]
        population = _count(den, ard)
        count = ard[num["ard"][0]]
        if (code != den["column"] or code != num["column"]
                or sizes[label] != population["raw_value"] or _arm(count) != _arm(population)
                or count["method_id"] != "count.records"):
            raise ViewError("Inconsistent exposure population or event column")
        years = days[label] / year
        key = _append(grid, time, code, [population["id"]], years,
                      format_number(years, digits, fmt), method="person_years",
                      column=cfg["column"], days=str(days[label]),
                      days_per_year=cfg["days_per_year"])
        rate = int(count["raw_value"]) * per / years if years else None
        _append(grid, rates, code, [count["id"], population["id"]], rate,
                format_number(rate, digits, fmt) if years else missing,
                method="event_rate", exposure=key, per=cfg["per"],
                **({} if years else {"suppressed": "zero_exposure"}))

    if "section_label" in events:
        time["section_label"] = events.pop("section_label")
    grid["rows"][index:index + 1] = [time, events, rates]
    grid["schema"] = "specfirst/ae-view@1"
