"""Compose panels from validated, disjoint AE views on a common population."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .categories import append_categories, expand_categories
from .display import _arm, _count
from .formatting import format_cell, format_header, validate_format
from .groups import resolve
from .presentation import bind_caption, validate_caption
from .ranking import rank_hierarchy, validate_rank
from .study import Report, run
from .view import _SUBJECT, ViewError, _check_links, _key_issues, _name, mask


@dataclass
class Panel:
    """An ordered display grid, its scoped ARD index and untouched source builds."""

    spec: dict
    grid: dict
    ard: dict[str, dict]
    reports: dict[str, Report]


def _requests(spec, labels):
    if ("summary" in spec) == ("soc_pt" in spec):
        raise ViewError("Choose one panel family")
    if "soc_pt" in spec:
        opts = spec["soc_pt"]
        allowed = {"levels_from", "show_any", "any_label", "rank_by", "tie_break"}
        if (not isinstance(opts, dict) or set(opts) - allowed
                or not isinstance(opts.get("show_any", True), bool)
                or ("levels_from" in opts and _name(opts["levels_from"]) not in labels)):
            raise ViewError("Invalid hierarchy options or scope")
        if "tie_break" in opts and "rank_by" not in opts:
            raise ViewError("Panel tie_break requires rank_by")
        if "rank_by" in opts:
            validate_rank(opts, list(labels.values()))
        if "any_label" in opts:
            _name(opts["any_label"])
            if not opts.get("show_any", True):
                raise ViewError("Cannot label a hidden overall row")
        return {"ADAE": []}
    if not isinstance(spec["summary"], list) or not spec["summary"]:
        raise ViewError("Expected panel summary rows")
    allowed = {"id", "label", "source", "measure", "where", "subject_where", "section_label"}
    by_source, seen = {}, {"@header"}
    for row in spec["summary"]:
        if not isinstance(row, dict) or set(row) - allowed:
            raise ViewError("Invalid panel row")
        key = _name(row.get("id"))
        if key in seen or row.get("measure", "subjects") not in ("subjects", "subjects_events"):
            raise ViewError("Duplicate or reserved row ID or unknown measure")
        seen.add(key)
        for field in ("label", "section_label"):
            if field in row:
                _name(row[field])
        by_source.setdefault(_name(row.get("source", "ADAE")), []).append(row)
    return by_source


def _sequence(sl, datasets, name, cfg):
    """Check unfiltered source keys before remapping the sequence to AESEQ."""
    if not isinstance(cfg, dict) or set(cfg) - {"sequence", "window", "aliases"}:
        raise ViewError(f"Unknown source option for {name}")
    seq = _name(cfg.get("sequence", "AESEQ" if name == "ADAE" else None))
    frame = datasets.get(name)
    if not isinstance(frame, pd.DataFrame) or seq in _SUBJECT:
        raise ViewError(f"Missing source or invalid sequence for {name}")
    issues = _key_issues(frame, name, (*_SUBJECT, seq))
    if issues:
        raise ViewError("; ".join(issues))
    _check_links(sl, frame, name)
    return seq


def _test(column):
    return {"column": column, "op": "eq", "value": "Y"}


def _bind(sl, datasets, name, cfg, requests, filters, seq):
    """Evaluate predicates on source fields before creating any working flags."""
    if requests and "aliases" in cfg:
        raise ViewError("Panel aliases apply only to the ADAE hierarchy")
    frame = datasets[name].reset_index(drop=True)
    fields = () if requests else ("AESOC", "AEDECOD")
    aliases = cfg.get("aliases", {})
    if not isinstance(aliases, dict) or set(aliases) - set(fields):
        raise ViewError("Expected aliases for AESOC or AEDECOD")
    bindings = {field: _name(aliases.get(field, field)) for field in fields}
    missing = sorted(set(bindings.values()) - set(frame))
    if missing:
        raise ViewError(f"Missing columns in {name}: " + ", ".join(missing))
    events = frame[list(_SUBJECT)].copy()
    for field, source in bindings.items():
        events[field] = frame[source]
    events["AESEQ"] = frame[seq]
    events["SFWIN"] = "Y"
    if "window" in cfg:
        events["SFWIN"] = mask(frame, cfg["window"]).map({True: "Y", False: "N"})
    if not requests:
        return events, {"soc_pt": {}}

    rows = []
    for i, request in enumerate(requests):
        flag = f"SFSEL{i}"
        keep = filters.get(request["id"], pd.Series(True, index=frame.index))
        if "where" in request:
            keep &= mask(frame, request["where"])
        if "subject_where" in request:
            selected = sl.loc[mask(sl, request["subject_where"]), "USUBJID"]
            keep &= frame.USUBJID.isin(selected)
        events[flag] = keep.map({True: "Y", False: "N"})
        row = {"id": f"n{i}", "where": _test(flag),
               "label": request.get("label", request["id"])}
        rows.append(row)
        if request.get("measure") == "subjects_events":
            rows.append({**row, "id": f"e{i}", "measure": "events"})
    return events, {"summary": rows}


def _project(panel, build_id, column, pos, rows, paired):
    report = panel.reports[build_id]
    ard = report.build.ard
    header = rows[0]["cells"][pos]
    den = _count(header, ard)
    total = int(den["raw_value"])
    fmt = panel.spec.get("format", {})

    def scoped(ref):
        key = f"{build_id}/{ref}"
        panel.ard[key] = {**ard[ref], "id": key, "source_id": ref, "build_id": build_id}
        return key

    yield {"column": column, "text": format_header(total, fmt), "ard": [scoped(den["id"])]}
    body = iter(rows[1:])
    for include_events in paired:
        cell = next(body)["cells"][pos]
        count = _count(cell, ard)
        if _arm(count) != _arm(den):
            raise ViewError("Unaligned population and subject count")
        refs = [*cell["ard"], den["id"]]
        n, events = int(count["raw_value"]), None
        if include_events:
            event = next(body)["cells"][pos]
            ref, = event["ard"]
            record = ard[ref]
            if record["method_id"] != "count.records" or _arm(record) != _arm(den):
                raise ViewError("Unaligned subject and event counts")
            refs.append(ref)
            events = record["raw_value"]
        yield {"column": column, "text": format_cell(n, total, fmt, events),
               "ard": [scoped(ref) for ref in refs], "n": n, "N": total,
               **({"events": events} if include_events else {})}
    if next(body, None) is not None:
        raise ViewError("Unexpected panel source rows")



def _collect(panel, root, sl, events, source, plan, batches, requests, version):
    """Keep a residual arm so every batch sees exactly the same hierarchy."""
    family, = plan
    template, projected = None, {}
    for batch in batches:
        pop = sl[["STUDYID", "USUBJID", "SFPOP"]].copy()
        pop["SFARM"] = 0
        arms = []
        for index, selected in enumerate(batch.values(), 1):
            pop.loc[selected, "SFARM"] = index
            arms.append({"value": index, "label": f"Group{index}"})
        arms.append({"value": 0, "label": "Residual"})
        view = {"population": _test("SFPOP"), "window": _test("SFWIN"),
                "treatment": "SFARM", "arms": arms}
        report = run(root, pop, events, {"view": view, **plan}, version=version)
        if report.blocked:
            raise ViewError(f"Incomplete panel source {source}: {report.blocked}")
        build_id = f"b{len(panel.reports)}"
        panel.reports[build_id] = report
        panel.grid["sources"][build_id] = {
            "dataset": source, "columns": list(batch), "rows": [r["id"] for r in requests]}
        grid = report.grids[family]
        if [a["label"] for a in arms] != [c["label"] for c in grid["columns"]]:
            raise ViewError("Inconsistent panel arm order")
        rows = grid["rows"]
        layout = [{k: v for k, v in row.items() if k != "cells"} for row in rows]
        if template is not None and template != layout:
            raise ViewError("Inconsistent panel source levels")
        template = layout
        paired = ([r.get("measure") == "subjects_events" for r in requests]
                  if requests else [False] * (len(rows) - 1))
        for pos, column in enumerate(batch):
            projected[column] = list(_project(panel, build_id, column, pos, rows, paired))
    cells = [[projected[c][i] for c in panel.spec["columns"]]
             for i in range(len(next(iter(projected.values()))))]
    return template, cells


def _hierarchy(panel, template, cells):
    opts = panel.spec["soc_pt"]
    scope = opts.get("levels_from")
    grid = panel.grid
    grid["excluded"] = []
    for i, (row, values) in enumerate(zip(template, cells, strict=True)):
        if i == 0 or (i == 1 and not opts.get("show_any", True)):
            continue
        if i == 1:
            row = {**row, "label": opts.get("any_label", "Any event")}
        include = i == 1 or any(c["n"] and (scope is None or c["column"] == scope)
                                for c in values)
        grid["rows" if include else "excluded"].append({**row, "cells": values})
    if "rank_by" in opts:
        rank_hierarchy(grid, panel.ard, opts, start=2 if opts.get("show_any", True) else 1)


def run_panel(root: Path, adsl: pd.DataFrame, datasets: dict[str, pd.DataFrame],
              spec: dict, *, version: int = 4) -> Panel:
    """Run one multi-group summary or SOC/PT table. See docs/ae-study.md."""
    options = {"population", "groups", "columns", "format", "sources", "summary", "soc_pt",
               "categories", "captions"}
    if not isinstance(spec, dict) or set(spec) - options:
        raise ViewError("Unknown panel option")
    validate_format(spec.get("format", {}))
    sl = adsl.reset_index(drop=True)
    issues = _key_issues(sl, "ADSL", _SUBJECT)
    if issues:
        raise ViewError("; ".join(issues))
    labels, batches = resolve(sl, spec.get("groups"), spec.get("columns"))
    eligible = mask(sl, spec.get("population"))
    visible = pd.Series(False, index=sl.index)
    for batch in batches:
        for members in batch.values():
            visible |= members
    visible &= eligible
    validate_caption(spec.get("captions", {}))
    filters, working = {}, spec
    sources = spec.get("sources", {})
    if not isinstance(sources, dict):
        raise ViewError("Expected panel source definitions")
    sequences = {}
    if "categories" in spec:
        if "summary" in spec:
            _requests(spec, labels)
        if any(r["id"] == "@heading" for r in spec.get("summary", [])):
            raise ViewError("Reserved category heading ID")
        if isinstance(spec["categories"], dict):
            name = _name(spec["categories"].get("source", "ADAE"))
            sequences[name] = _sequence(sl, datasets, name, sources.get(name, {}))
        extra, filters, audit = expand_categories(sl, datasets, spec, visible)
        working = {**spec, "summary": spec.get("summary", []) + extra}
    by_source = _requests(working, labels)
    if set(sources) - set(by_source):
        raise ViewError("Expected definitions for requested sources only")
    pop = sl[["STUDYID", "USUBJID"]].copy()
    pop["SFPOP"] = eligible.map({True: "Y", False: "N"})
    grid = {"schema": "specfirst/ae-panel@1", "sources": {}, "rows": [],
            "columns": [{"id": k, "label": v} for k, v in labels.items()]}
    panel = Panel(deepcopy(spec), grid, {}, {})
    body = {}
    for name, requests in by_source.items():
        cfg = sources.get(name, {})
        seq = sequences.get(name) or _sequence(sl, datasets, name, cfg)
        events, plan = _bind(sl, datasets, name, cfg, requests, filters, seq)
        try:
            template, cells = _collect(panel, root, pop, events, name, plan, batches,
                                       requests, version)
        except ViewError as exc:
            raise ViewError(f"{name}.{cfg.get('sequence', 'AESEQ')} source: {exc}") from exc
        if not grid["rows"]:
            grid["rows"].append({"id": "@header", "section": "@header", "label": "",
                                 "cells": cells[0]})
        else:
            for old, new in zip(grid["rows"][0]["cells"], cells[0], strict=True):
                if old["text"] != new["text"]:
                    raise ViewError("Inconsistent source denominators")
                old["ard"].extend(new["ard"])
        if requests:
            for row, values in zip(requests, cells[1:], strict=True):
                body[row["id"]] = {"id": row["id"], "label": row.get("label", row["id"]),
                                   "source": name, "cells": values}
                if "section_label" in row:
                    body[row["id"]]["section_label"] = row["section_label"]
        else:
            _hierarchy(panel, template, cells)
    grid["rows"].extend(body[r["id"]] for r in spec.get("summary", []))
    if "categories" in spec:
        append_categories(grid, body, spec["categories"], audit)
    grid.update(deepcopy(spec.get("captions", {})))
    bind_caption(grid, int(visible.sum()))
    for i, row in enumerate([*grid["rows"], *grid.get("excluded", [])]):
        for j, cell in enumerate(row["cells"]):
            cell["id"] = f"cell:panel/r{i}/c{j}"
    return panel
