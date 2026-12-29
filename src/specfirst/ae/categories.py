"""Build subject-count requests from observed levels, without expanding event rows."""

import pandas as pd

from specfirst.machine.grid import a_to_z

from .dictionary import map_categories
from .view import ViewError, _name, mask


def _memberships(frame, datasets, options):
    if ("dictionary" in options) == ("column" in options):
        raise ViewError("Choose a category column or dictionary")
    if "dictionary" in options:
        cfg = options["dictionary"]
        if not isinstance(cfg, dict):
            raise ViewError("Invalid dictionary")
        lookup = datasets.get(_name(cfg.get("dataset")))
        if not isinstance(lookup, pd.DataFrame):
            raise ViewError("Missing category dictionary")
        return map_categories(frame, lookup, cfg)
    column = _name(options["column"])
    if column not in frame:
        raise ViewError("Missing category column")
    groups = {}
    for i, value in enumerate(frame[column]):
        groups.setdefault(_name(value), set()).add(i)
    return groups, {"matched": len(frame), "categories": len(groups)}


def expand_categories(sl, datasets, spec, visible):
    """Return additional requests, source position masks and an aggregate audit."""
    opts = spec["categories"]
    allowed = {"column", "dictionary", "source", "subject_where", "require_one", "heading",
               "any_label", "order", "label_case"}
    if (not isinstance(opts, dict) or set(opts) - allowed or "soc_pt" in spec
            or not isinstance(opts.get("require_one", False), bool)
            or opts.get("order", "alphabetical") not in ("alphabetical", "frequency")
            or opts.get("label_case", "raw") not in ("raw", "title")):
        raise ViewError("Invalid panel categories")
    for key in ("any_label", "heading"):
        if key in opts:
            _name(opts[key])
    source = _name(opts.get("source", "ADAE"))
    frame = datasets.get(source)
    sources = spec.get("sources", {})
    if (not isinstance(frame, pd.DataFrame) or not frame.columns.is_unique or "USUBJID" not in frame
            or not isinstance(sources, dict) or not isinstance(sources.get(source, {}), dict)):
        raise ViewError("Invalid category source")
    cfg = sources.get(source, {})
    frame = frame.reset_index(drop=True)
    if "subject_where" in opts:
        visible = visible & mask(sl, opts["subject_where"])
    subjects = sl.loc[visible, "USUBJID"]
    keep = frame.USUBJID.isin(subjects)
    if "window" in cfg:
        keep &= mask(frame, cfg["window"])
    selected = frame.loc[keep]
    if opts.get("require_one") and (len(selected) != len(subjects)
                                    or selected.USUBJID.duplicated().any()):
        raise ViewError("Expected one category source record per eligible subject")
    groups, audit = _memberships(selected.reset_index(drop=True), datasets, opts)
    union = set().union(*groups.values())
    if opts.get("require_one") and sum(map(len, groups.values())) != len(union):
        raise ViewError("Expected a unique category per eligible subject")
    if opts.get("require_one") and len(union) != len(subjects):
        raise ViewError("Incomplete category coverage")

    def positions(indices):
        return pd.Series(frame.index.isin(selected.index.take(sorted(indices))), index=frame.index)

    audit["suppressed"] = sorted(label for label, ids in groups.items() if not ids)
    counts = {k: int(selected.USUBJID.iloc[sorted(ids)].nunique())
              for k, ids in groups.items() if ids}
    frequency = opts.get("order") == "frequency"
    ordered = sorted(counts, key=lambda k: (-counts[k] if frequency else 0, a_to_z(k), k))
    requests = [{"id": "@matched", "source": source, "label": opts.get("any_label", "Matched")}]
    filters = {"@matched": positions(union)}
    levels, labels = {}, set()
    for i, raw in enumerate(ordered):
        label = raw.title() if opts.get("label_case") == "title" else raw
        if label in labels:
            raise ViewError("Ambiguous category display label")
        labels.add(label)
        key = f"@level{i}"
        requests.append({"id": key, "source": source, "label": label})
        filters[key] = positions(groups[raw])
        levels[key] = {"category": raw, "n": counts[raw]}
    audit.update(source=source, levels=levels)
    return requests, filters, audit


def append_categories(grid, body, opts, audit):
    grid["category_audit"] = audit
    if "any_label" in opts:
        grid["rows"].append(body["@matched"])
    if "heading" in opts and audit["levels"]:
        cells = [{"column": c["id"], "text": "", "ard": []} for c in grid["columns"]]
        grid["rows"].append({"id": "@heading", "label": opts["heading"], "cells": cells})
    for key, level in audit["levels"].items():
        row = body[key]
        row["indent"] = 1
        if opts.get("order") == "frequency":
            row["rank_source"] = {"scope": "visible_union", "n": level["n"]}
        grid["rows"].append(row)
