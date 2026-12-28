"""Opt-in AE display views with per-arm intervals and pooled PT ordering.

The view retains the source grid's cell and row IDs for traceability. Its row
order and added fields are local to this view. Keep the source grid for the
canonical grid schema, where IDs correspond to positions.
"""

from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
from math import isfinite

from scipy.special import betainccinv, betaincinv

from specfirst.machine.grid import a_to_z
from specfirst.machine.methods import round_half_away


@lru_cache(maxsize=4096)
def _limits(n: int, total: int, confidence: float) -> tuple[float, float]:
    """Equal-tailed Clopper-Pearson limits as proportions, for total > 0."""
    tail = (1 - confidence) / 2
    lower = float(betaincinv(n, total - n + 1, tail)) if n else 0.0
    upper = float(betainccinv(n + 1, total - n, tail)) if n < total else 1.0
    return lower, upper


def _interval(n: int, total: int, confidence: float, refs: list[str]) -> dict | None:
    if not total:
        return None
    lower, upper = _limits(n, total, confidence)
    limits = [round_half_away(100 * value, 1) for value in (lower, upper)]
    return {"confidence": confidence, "lower": lower, "upper": upper,
            "text": f"({limits[0]}, {limits[1]})", "ard": refs}


def _count(cell: dict, ard: dict) -> dict:
    ids = cell.get("ard", [])
    if any(ref not in ard or ard[ref].get("id") != ref for ref in ids):
        raise ValueError("Unknown ARD reference in AE cell")
    records = [ard[ref] for ref in ids if ard[ref]["method_id"] == "count.subjects"]
    if len(records) != 1:
        raise ValueError("Expected exactly one subject count per AE cell")
    n = records[0]["raw_value"]
    if (isinstance(n, bool) or not isinstance(n, int | float)
            or not isfinite(n) or n < 0 or n != int(n)):
        raise ValueError("Expected a nonnegative integer subject count")
    return records[0]


def _arm(item: dict) -> tuple:
    return (item.get("group1_groupingId"), item.get("group1_groupId"),
            item.get("group1_groupValue"))


def _order(rows: list[dict], tie_break: str) -> list[dict]:
    """Order the two levels separately. The leading header and any-event row stay put."""
    by_soc = []
    for row in rows[2:]:
        if not row.get("indent"):
            by_soc.append((row, []))
        elif not by_soc or row["indent"] != 1:
            raise ValueError("Expected one level of PT rows underneath a SOC")
        else:
            by_soc[-1][1].append(row)

    def alpha(row):
        return a_to_z(row["label"]) if tie_break == "casefold" else row["label"]

    ordered = rows[:2]
    for soc, terms in sorted(by_soc, key=lambda pair: alpha(pair[0])):
        ordered.append(soc)
        ordered.extend(sorted(terms, key=lambda term: (-term["pooled"]["n"], alpha(term))))
    return ordered


def decorate(grid: dict, ard: dict, *, confidence: float | None = None,
             pooled_pt: bool = False, tie_break: str = "casefold") -> dict:
    """Copy an AE subject-count grid, optionally adding intervals or pooled ranks.

    Each arm's N is the header count. Confidence is a proportion strictly
    between zero and one. An empty population has no interval. Pooled ordering
    requires an any-event row followed by SOC/PT blocks and mutually exclusive
    arm columns. Include all arms, including control, and omit totals. The
    default collation follows the catalog; "raw" compares original strings.
    """
    if confidence is not None and (not isinstance(confidence, int | float)
                                   or not 0 < confidence < 1):
        raise ValueError("Expected a confidence level strictly between 0 and 1")
    if not isinstance(pooled_pt, bool) or tie_break not in ("casefold", "raw"):
        raise ValueError("Invalid AE order options")
    view = deepcopy(grid)
    if confidence is None and not pooled_pt:
        return view

    cols = [c["id"] for c in view.get("columns", [])]
    rows = view.get("rows", [])
    if (not cols or len(set(cols)) != len(cols) or len(rows) < 2
            or rows[0].get("section") != "@header"
            or any([c["column"] for c in row["cells"]] != cols for row in rows)):
        raise ValueError("Expected an AE grid with a population header and aligned cells")
    header = [_count(c, ard) for c in rows[0]["cells"]]
    if len({_arm(item) for item in header}) != len(cols):
        raise ValueError("Repeated population column")
    if pooled_pt and len({item.get("group1_groupingId") for item in header}) != 1:
        raise ValueError("Pooled PT ordering requires disjoint arms without a total")
    soc = None
    for index, row in enumerate(rows[1:]):
        counts = [_count(c, ard) for c in row["cells"]]
        if pooled_pt:
            if index and not row.get("indent"):
                soc = row["label"]
            pt = row["label"] if row.get("indent") else None
            if any((x.get("group2_groupValue"), x.get("group3_groupValue")) != (soc, pt)
                   for x in counts):
                raise ValueError("Expected matching SOC and PT groupings for every arm")
        for cell, num, den in zip(row["cells"], counts, header, strict=True):
            n, total = int(num["raw_value"]), int(den["raw_value"])
            if _arm(num) != _arm(den) or n > total:
                raise ValueError("Subject count outside its arm or population")
            if confidence is not None:
                cell["interval"] = _interval(n, total, confidence, [num["id"], den["id"]])
        if pooled_pt and row.get("indent"):
            row["pooled"] = {"n": sum(int(x["raw_value"]) for x in counts),
                             "ard": [x["id"] for x in counts]}
    if pooled_pt:
        view["rows"] = _order(rows, tie_break)
    view["schema"] = "specfirst/ae-view@0"
    return view
