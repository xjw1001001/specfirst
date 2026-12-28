"""Opt-in AE views over validated subject counts. Preserve all source grids."""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from math import isfinite

from specfirst.machine.grid import a_to_z
from specfirst.machine.methods import round_half_away

from .display import _count, decorate
from .ratio import risk_ratio
from .view import ViewError

_BASE = {"confidence", "pooled_pt", "tie_break"}
_EXTRA = {"pt_by", "soc_order", "risk_ratio", "selection", "any_label", "event_row"}


def _label(value):
    if not isinstance(value, str) or not value.strip():
        raise ViewError("Expected a nonempty display label")


def _percent(value):
    if isinstance(value, bool) or not isinstance(value, int | float) or not 0 < value <= 100:
        raise ViewError("Expected a positive percentage at most 100")


def _check_ratio(cfg, arms):
    keys = {"numerator", "reference", "label", "confidence", "min_count", "decimals",
            "zero_policy"}
    if not isinstance(cfg, dict) or set(cfg) - keys:
        raise ViewError("Invalid risk ratio options")
    a, b = cfg.get("numerator"), cfg.get("reference")
    if a not in arms or b not in arms or a == b:
        raise ViewError("Expected two distinct declared arms for the risk ratio")
    level = cfg.get("confidence", 0.95)
    if not isinstance(level, int | float) or not 0 < level < 1:
        raise ViewError("Invalid risk ratio confidence")
    for key in ("min_count", "decimals"):
        value = cfg.get(key, 0)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ViewError(f"Expected a nonnegative integer for {key}")
    if cfg.get("decimals", 2) > 15 or cfg.get("zero_policy", "omit") not in ("omit", "limits"):
        raise ViewError("Invalid risk ratio display options")
    _label(cfg.get("label", "Risk ratio"))


def _check_selection(rule, ratio):
    if not isinstance(rule, dict) or set(rule) - {"min_percent", "precision", "ci_excludes_one"}:
        raise ViewError("Invalid PT selection")
    ci = rule.get("ci_excludes_one", False)
    if not isinstance(ci, bool) or (ci and not ratio):
        raise ViewError("CI selection requires a risk ratio")
    if "min_percent" in rule:
        _percent(rule["min_percent"])
        if rule.get("precision", "raw") not in ("raw", "one_decimal"):
            raise ViewError("Invalid incidence precision")
    elif not ci or "precision" in rule:
        raise ViewError("Missing PT incidence threshold")


def validate(spec, arms):
    """Validate optional display rules even if there are no events."""
    if "percent_floor" in spec:
        _percent(spec["percent_floor"])
    for row in spec.get("summary", []):
        if "section_label" in row:
            _label(row["section_label"])
    opts = spec.get("soc_pt", {})
    if set(opts) - _BASE - _EXTRA:
        raise ViewError("Unknown SOC/PT option")
    if "any_label" in opts:
        _label(opts["any_label"])
    if "event_row" in opts and not any(
        r["id"] == opts["event_row"] and r.get("measure") == "events" and "where" not in r
        for r in spec.get("summary", [])
    ):
        raise ViewError("Expected a summary event count for the whole window")
    if "pt_by" in opts and (opts["pt_by"] not in arms or opts.get("pooled_pt")):
        raise ViewError("Choose a declared PT ordering arm or pooled ranks")
    if "soc_order" in opts:
        order = opts["soc_order"]
        if not isinstance(order, list) or not order:
            raise ViewError("Expected a nonempty SOC order")
        for label in order:
            _label(label)
        if len(set(order)) != len(order):
            raise ViewError("Duplicate SOC in order")
    if "risk_ratio" in opts:
        _check_ratio(opts["risk_ratio"], arms)
    if "selection" in opts:
        _check_selection(opts["selection"], "risk_ratio" in opts)


def _floor(row, header, ard, floor):
    num_floor, den_floor = Decimal(str(floor)).as_integer_ratio()
    for cell, den in zip(row["cells"], header, strict=True):
        num = _count(cell, ard)
        n, total = int(num["raw_value"]), int(den["raw_value"])
        if 0 < 100 * n * den_floor < num_floor * total:
            cell["text"] = f"{n} (<{floor})"
            cell["floor_ard"] = [num["id"], den["id"]]


def _contrast(cfg, counts, header):
    args, refs = [], []
    for label in (cfg["numerator"], cfg["reference"]):
        for record in (counts[label], header[label]):
            args.append(int(record["raw_value"]))
            refs.append(record["id"])
    n1, size1, n0, size0 = args
    result = {"ard": refs, "text": ""}
    if not size1 or not size0:
        result["suppressed"] = "empty_arm"
    elif max(n1, n0) < cfg.get("min_count", 0):
        result["suppressed"] = "below_count"
    elif not (n1 or n0) or (not (n1 and n0) and cfg.get("zero_policy", "omit") == "omit"):
        result["suppressed"] = "zero_count"
    else:
        level = cfg.get("confidence", 0.95)
        values = risk_ratio(*args, confidence=level)
        point, lo, hi = (round_half_away(x, cfg.get("decimals", 2)) if isfinite(x) else "Inf"
                         for x in values)
        result.update(zip(("estimate", "lower", "upper"),
                          (x if isfinite(x) else "Inf" for x in values), strict=True))
        result.update(text=f"{point} ({lo}, {hi})", confidence=level,
                      method="miettinen_nurminen", excludes_one=values[1] > 1 or values[2] < 1)
    return result


def _passes(n, size, rule):
    if not size or "min_percent" not in rule:
        return False
    num, den = Decimal(str(rule["min_percent"])).as_integer_ratio()
    if rule.get("precision") == "one_decimal":
        # Round the integer ratio in tenths of a percentage point, ties up.
        tenths = (2000 * n + size) // (2 * size)
        return tenths * den >= 10 * num
    return 100 * n * den >= size * num


def _decision(soc, row, counts, header, opts):
    rule = opts.get("selection", {})
    arms = [arm for arm in counts if _passes(int(counts[arm]["raw_value"]),
                                            int(header[arm]["raw_value"]), rule)]
    contrast = (_contrast(opts["risk_ratio"], counts, header) if "risk_ratio" in opts else {})
    via_ci = rule.get("ci_excludes_one", False) and contrast.get("excludes_one", False)
    return {"soc": soc, "pt": row["label"], "row": row["id"], "contrast": contrast,
            "ard": {k: [v["id"], header[k]["id"]] for k, v in counts.items()},
            "passing_arms": arms, "via_ci": via_ci, "included": not rule or bool(arms) or via_ci}


def _hierarchy(grid, ard, arms, opts):
    """Apply selection at the PT level only. Retain unfiltered parent counts."""
    rows = grid["rows"]
    columns = {c["label"]: i for i, c in enumerate(grid["columns"])}
    if len(columns) != len(grid["columns"]) or not set(arms) <= columns.keys():
        raise ViewError("Ambiguous arm or total column in the AE view")
    header = {a: _count(rows[0]["cells"][columns[a]], ard) for a in arms}
    order = {s: i for i, s in enumerate(opts.get("soc_order", []))}
    blocks, audit = [], []
    for row in rows[2:]:
        if not row.get("indent"):
            if order and row["label"] not in order:
                raise ViewError(f"Unranked SOC: {row['label']}")
            blocks.append((row, []))
            continue
        parent, terms = blocks[-1]
        counts = {a: _count(row["cells"][columns[a]], ard) for a in arms}
        decision = _decision(parent["label"], row, counts, header, opts)
        audit.append(decision)
        if decision["included"]:
            if "pt_by" in opts:
                rank = -counts[opts["pt_by"]]["raw_value"]
            else:
                rank = -row.get("pooled", {}).get("n", 0)
            label = row["label"]
            alpha = label if opts.get("tie_break") == "raw" else a_to_z(label)
            terms.append(((rank, alpha), row))
    if order:
        blocks.sort(key=lambda block: order[block[0]["label"]])
    kept = rows[:2]
    for parent, terms in blocks:
        if terms or "selection" not in opts:
            kept.append(parent)
            kept.extend(row for _, row in sorted(terms, key=lambda item: item[0]))
    grid.update(rows=kept, decisions=audit)


def _insert_contrast(grid, cfg, index):
    label = cfg.get("label", "Risk ratio")
    if any(c["label"] == label for c in grid["columns"]):
        raise ViewError("Risk ratio label conflicts with a population column")
    grid["columns"].insert(index, {"id": "rr", "label": label,
                                   "role": "risk_ratio", "parameters": deepcopy(cfg)})
    by_row = {d["row"]: d["contrast"] for d in grid["decisions"]}
    for row in grid["rows"]:
        value = by_row.get(row["id"], {"ard": [], "text": ""})
        cell = {"column": "rr", "id": f"cell:{grid['output_id']}/{row['id']}/rr", **value}
        row["cells"].insert(index, cell)


def _sections(requests, produced):
    """Carry a blocked section start to the next visible row in that section."""
    visible = {r["id"] for r in produced}
    headings = {}
    pending = None
    for row in requests:
        pending = row.get("section_label", pending)
        if pending and row["id"] in visible:
            headings[row["id"]] = pending
            pending = None
    return headings


def present(grids, ard, spec, rows, arms):
    """Modify defensive copies only, leaving canonical grids and ARD intact."""
    floor = spec.get("percent_floor")
    event = None
    opts = spec.get("soc_pt", {})
    if "summary" in grids:
        summary = grids["summary"]
        headings = _sections(spec["summary"], rows)
        header = [_count(c, ard) for c in summary["rows"][0]["cells"]] if floor else []
        for request, row in zip(rows, summary["rows"][1:], strict=True):
            if request["id"] in headings:
                row["section_label"] = headings[request["id"]]
                summary["schema"] = "specfirst/ae-view@1"
            if request["id"] == opts.get("event_row"):
                event = deepcopy(row)
                event["id"] = "events"
            if floor and request.get("measure") != "events":
                _floor(row, header, ard, floor)
                summary["schema"] = "specfirst/ae-view@1"
    if "soc_pt" not in grids:
        return
    grid = decorate(grids["soc_pt"], ard, **{k: v for k, v in opts.items() if k in _BASE})
    grids["soc_pt"] = grid
    if not floor and not _EXTRA.intersection(opts):
        return
    grid["schema"] = "specfirst/ae-view@1"
    if floor:
        header = [_count(c, ard) for c in grid["rows"][0]["cells"]]
        for row in grid["rows"][1:]:
            _floor(row, header, ard, floor)
    if {"pt_by", "soc_order", "risk_ratio", "selection"}.intersection(opts):
        _hierarchy(grid, ard, arms, opts)
    if "any_label" in opts:
        grid["rows"][1]["label"] = opts["any_label"]
    if event:
        if grids["summary"]["columns"] != grid["columns"]:
            raise ViewError("Event row and SOC/PT columns differ")
        grid["rows"].insert(2, event)
    if "risk_ratio" in opts:
        _insert_contrast(grid, opts["risk_ratio"], len(arms))
