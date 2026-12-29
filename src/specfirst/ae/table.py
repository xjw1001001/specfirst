"""Compose presentation copies of AE blocks from a single study build."""

import re
from copy import deepcopy

from .display import _arm, _count
from .fixed import render, validate_fixed
from .presentation import bind_caption, validate_caption
from .view import ViewError


def validate_table(spec):
    opts = spec["table"]
    if not isinstance(opts, dict) or set(opts) - {"id", "captions", "label_limits", "fixed"}:
        raise ViewError("Unknown AE table option")
    key = opts.get("id")
    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", key):
        raise ViewError("Expected a table ID with letters, digits, dot, dash or underscore")
    validate_caption(opts.get("captions", {}))
    limits = opts.get("label_limits", {})
    if (not isinstance(limits, dict) or set(limits) - {"soc", "pt"}
            or any(type(n) is not int or n <= 0 for n in limits.values())
            or (limits and "soc_pt" not in spec)):
        raise ViewError("Expected positive label limits for requested SOC/PT levels")
    hierarchy = spec.get("soc_pt", {})
    if "event_row" in hierarchy or "risk_ratio" in hierarchy:
        raise ViewError("Table blocks require distinct rows and subject columns only")
    if "soc_pt" in spec and hierarchy.get("show_any", True) and any(
        r.get("native") == "ANY" or (
            r.get("measure", "subjects") == "subjects" and not {"where", "native"}.intersection(r)
        ) for r in spec.get("summary", [])
    ):
        raise ViewError("Duplicate overall count: set show_any to false")
    if "fixed" in opts:
        if "confidence" in hierarchy:
            raise ViewError("Fixed text cannot represent separate interval cells")
        validate_fixed(opts["fixed"], spec)


def _header(grids, ard, arms):
    """Totals have family-specific ARD group IDs but use the same study total rule."""
    first = next(iter(grids.values()))
    columns = first["columns"]
    if any(g["columns"] != columns for g in grids.values()):
        raise ViewError("Table columns differ between AE blocks")
    cells = []
    for pos, column in enumerate(columns):
        headers = [g["rows"][0]["cells"][pos] for g in grids.values()]
        den = [_count(h, ard) for h in headers]
        if (any(h["column"] != column["id"] or h["text"] != headers[0]["text"] for h in headers)
                or any(d["raw_value"] != den[0]["raw_value"] for d in den)
                or (pos < arms and any(_arm(d) != _arm(den[0]) for d in den))):
            raise ViewError("Table denominators differ between AE blocks")
        cells.append({"column": column["id"], "text": headers[0]["text"],
                      "source_ids": [h["id"] for h in headers], "ard": [d["id"] for d in den]})
    return {"role": "header", "label": "", "cells": cells}


def _blocks(grids, spec):
    """Select complete blocks in display order. Rank before shortening labels."""
    if "summary" in grids:
        requests = iter(spec["summary"])
        for source in grids["summary"]["rows"][1:]:
            row = deepcopy(source)
            if row["id"] in ("person_years", "event_rate"):
                row["role"] = row["id"]
            else:
                row["role"] = "summary"
                row["request"] = next(requests)["id"]
            yield "summary", row
    if "soc_pt" not in grids:
        return
    limits = spec["table"].get("label_limits", {})
    overall = spec["soc_pt"].get("show_any", True)
    seen = set()
    parent = None
    for i, source in enumerate(grids["soc_pt"]["rows"][1:]):
        row = deepcopy(source)
        role = "any" if overall and i == 0 else "pt" if row.get("indent") else "soc"
        row["role"] = role
        label = row["label"]
        row["source_label"] = label
        row["label"] = label[:limits.get(role)]
        if not row["label"].strip():
            raise ViewError("Label limit produced an empty display label")
        identity = (role, parent if role == "pt" else None, row["label"].strip())
        if identity in seen:
            raise ViewError("SOC/PT label collision within the same level and parent")
        seen.add(identity)
        if role == "soc":
            parent = label
        yield "soc_pt", row


def compose(grids, ard, spec, population):
    """Build one traceable table only after all requested analyses have succeeded."""
    opts = spec["table"]
    key = opts["id"]
    if any(g["output_id"] == key for g in grids.values()):
        raise ViewError("Table ID must be distinct from the source output IDs")
    head = _header(grids, ard, len(spec["view"]["arms"]))
    rows = [head]
    table = {
        "schema": "specfirst/ae-table@1", "output_id": key, "rows": rows,
        "sources": {k: g["output_id"] for k, g in grids.items()},
        "notices": {k: deepcopy(g.get("notices", g.get("footnotes", [])))
                    for k, g in grids.items()},
        "columns": deepcopy(next(iter(grids.values()))["columns"]),
        **deepcopy(opts.get("captions", {})),
    }
    bind_caption(table, population)
    if "derived" in grids.get("summary", {}):
        table["derived"] = deepcopy(grids["summary"]["derived"])
    parent = None
    for family, row in _blocks(grids, spec):
        row.update(family=family, source_id=row["id"], id=f"r{len(rows)}")
        if row["role"] == "soc":
            parent = row["id"]
        elif row["role"] == "pt":
            if parent is None:
                raise ViewError("PT row without a parent SOC")
            row["parent"] = parent
        rows.append(row)
    head["id"] = "r0"
    for row in rows:
        if row is not head:
            row.setdefault("source_label", row["label"])
        for column, cell in zip(table["columns"], row["cells"], strict=True):
            if cell["column"] != column["id"]:
                raise ViewError("Misaligned table cell")
            if row is not head:
                cell["source_id"] = cell["id"]
            cell["id"] = f"cell:{key}/{row['id']}/{column['id']}"
    if "fixed" in opts:
        table["text"] = render(table, opts["fixed"])
    return table
