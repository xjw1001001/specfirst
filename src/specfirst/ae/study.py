"""Study-configured AE outputs on a single, explicitly defined analysis view."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import pyarrow as pa

from specfirst.compile import compiler
from specfirst.score.candidate import Build, Data, Hooks, Machine

from .presentation import bind_caption, present, validate
from .summary import FAMILY, SOC, extend, reads
from .table import compose, validate_table
from .view import ViewError, mask, prepare_partial, required


@dataclass
class Report:
    """Canonical build, display views, produced rows and explicit omissions."""

    build: Build
    grids: dict[str, dict]
    rows: list[str]
    blocked: dict[str, str]
    spec: dict
    flags: dict[str, str]
    table: dict | None = None


def _validate(spec):
    keys = {"view", "summary", "soc_pt", "total", "percent_floor", "format", "captions",
            "exposure", "table"}
    if not isinstance(spec, dict) or set(spec) - keys:
        raise ViewError("Unknown AE study option")
    if not isinstance(spec.get("view"), dict):
        raise ViewError("Expected an AE view")
    if not spec.get("summary") and "soc_pt" not in spec:
        raise ViewError("No AE output requested")
    options = spec.get("soc_pt", {})
    if not isinstance(options, dict):
        raise ViewError("Unknown SOC/PT option")
    total = spec.get("total", {"rule": "none"})
    if total not in ({"rule": "none"}, {"rule": "all_arms"}):
        if (not isinstance(total, dict) or set(total) != {"rule", "control"}
                or total["rule"] != "active_arms"):
            raise ViewError("Invalid total definition")
    if options.get("pooled_pt") and total["rule"] != "none":
        raise ViewError("Pooled ordering requires disjoint arms without a total column")
    if not isinstance(spec.get("summary", []), list):
        raise ViewError("Expected a list of summary rows")
    ids, codes = {"soc_pt"}, set()
    has_population = False
    for row in spec.get("summary", []):
        keys = {"id", "label", "measure", "native", "where", "section_label"}
        if not isinstance(row, dict) or set(row) - keys:
            raise ViewError("Unknown summary row option")
        for key in ("id", "label"):
            if not isinstance(row.get(key, ""), str) or not row.get(key, row.get("id", "")).strip():
                raise ViewError("Expected nonempty summary row ID and label")
        if row["id"] in ids:
            raise ViewError("Duplicate or reserved row ID")
        ids.add(row["id"])
        measure = row.get("measure", "subjects")
        if measure not in ("subjects", "events", "population"):
            raise ViewError("Expected subjects, events or population")
        if measure == "population":
            if has_population:
                raise ViewError("Expected at most one population row")
            has_population = True
            if "where" in row or "native" in row:
                raise ViewError("A population row cannot have an event predicate")
        elif "native" in row:
            if ("where" in row or row.get("measure") == "events"
                    or not isinstance(row["native"], str) or row["native"] in codes):
                raise ViewError("Expected a unique native subject row without where")
            codes.add(row["native"])
        elif "where" in row:
            required(row["where"])


def _decisions(machine, spec, rows, soc):
    """Only reporting decisions. There is no imputed upstream decision vector."""
    records = [{"id": "pop.safety.grouping", "unit": "mod-populations",
                "value": {"rule": "actual"}}]
    for family in machine.house.ars["families"]:
        include = bool(rows) if family == FAMILY else (family == SOC and soc)
        opts = {"tfl.output.include": {"rule": "included" if include else "not_included"}}
        if include:
            opts.update({
                "tfl.population": {"rule": "safety"},
                "tfl.columns.arms": {"rule": "protocol_order"},
                "tfl.columns.total": spec.get("total", {"rule": "none"}),
                "tfl.rounding.rule": {"rule": "half_away_from_zero"},
                "tfl.percent.format": {"rule": "one_decimal_zero_blank", "decimals": 1},
            })
            if family == FAMILY:
                codes = list(dict.fromkeys(["ANY", *(r["native"] for r in rows if "native" in r)]))
                opts["tfl.ae.summary.rows"] = {"rule": "stated_rows", "rows": codes}
            else:
                opts.update({"tfl.ae.socpt.sort": {"rule": "alphabetical"},
                             "tfl.ae.socpt.counts": {"rule": "subjects"},
                             "tfl.ae.socpt.threshold": {"rule": "none"}})
        records.extend({"id": key, "unit": family, "value": val} for key, val in opts.items())
    return records


def _plan(machine, spec, events, unavailable):
    proposed = spec.get("summary", [])
    soc = "soc_pt" in spec
    plan = machine.compile(_decisions(machine, spec, proposed, soc))
    if isinstance(plan, str):
        raise ViewError(plan)
    blocked, flags, rows, selected = {}, {}, [], {}

    def absent(key, columns):
        missing = sorted({unavailable.get(c, c) for c in columns
                          if c in unavailable or c not in events})
        if missing:
            blocked[key] = "Missing ADAE columns: " + ", ".join(missing)
        return bool(missing)

    if soc and absent("soc_pt", {"AESOC", "AEDECOD"}):
        soc = False
    for i, row in enumerate(proposed, 1):
        key = row["id"]
        if "native" in row and absent(key, reads(plan.ars, row["native"])):
            continue
        if "where" in row:
            if absent(key, required(row["where"])):
                continue
            column = f"SFROW{i}"
            if column in events:
                raise ViewError(f"Generated column would overwrite ADAE.{column}")
            selected[column] = mask(events, row["where"]).map({True: "Y", False: "N"})
            flags[key] = column
        rows.append(row)
    # Predicates read the same input snapshot, never another row's working flag.
    for column, flag in selected.items():
        events[column] = flag
    return rows, soc, blocked, flags


def _arrow(frame, columns):
    return pa.table({col: pa.array(frame[col], type=None if col == "AESEQ" else pa.string(),
                                   from_pandas=True) for col in sorted(columns)})


def run(root: Path, adsl: pd.DataFrame, adae: pd.DataFrame, spec: dict, *,
        version: int = 4) -> Report:
    """Execute one AE view using the existing compiler, ARD engine and grid validators."""
    if version not in (4, 5):
        raise ViewError("Expected house version 4 or 5")
    _validate(spec)
    pop, events, unavailable = prepare_partial(adsl, adae, spec["view"])
    if pop.empty:
        raise ViewError("Empty study population")
    arms = [{"code": f"Arm{i}", "names": [a["label"]]} for i, a in
            enumerate(spec["view"]["arms"], 1)]
    labels = [a["names"][0] for a in arms]
    validate(spec, labels)
    if "table" in spec:
        validate_table(spec)
    total = spec.get("total", {})
    if "control" in total and total["control"] not in [a["names"][0] for a in arms]:
        raise ViewError("Control must match a declared arm label")
    machine = Machine(root, pair=(f"catalog@{version}", f"open-default@{version}"),
                      tables_only=True)
    rows, soc, blocked, flags = _plan(machine, spec, events, unavailable)
    records = _decisions(machine, spec, rows, soc)
    plan = machine.compile(records)
    if isinstance(plan, str):
        raise ViewError(plan)
    columns = {col for dataset, col in compiler.ars_reads(plan.ars or {}) if dataset == "ADAE"}
    tables = {"ADSL": _arrow(pop, {"USUBJID", "TRT01A", "SAFFL"}),
              "ADAE": _arrow(events, columns | {"USUBJID", "AESEQ"} | set(flags.values()))}
    hooks = Hooks("ae", compiled=lambda c: extend(c, machine.house, rows, flags)) if rows else None
    build = machine.build(records, Data("ae", adam=tables), arms, hooks)
    if not build.ok or build.pending or build.not_produced:
        raise ViewError(build.failure or str(build.pending or build.not_produced))
    grids = {}
    if rows:
        grids["summary"] = deepcopy(build.grids[build.layouts[FAMILY]["output"]])
    if soc:
        grids["soc_pt"] = build.grids[build.layouts[SOC]["output"]]
    present(grids, build.ard, spec, rows, labels)
    for grid in grids.values():
        bind_caption(grid, len(pop))
    if "exposure" in spec:
        from .exposure import apply_exposure

        apply_exposure(grids, build.ard, spec, adsl, rows)
    table = compose(grids, build.ard, spec, len(pop)) if "table" in spec and not blocked else None
    return Report(build, grids, [r["id"] for r in rows], blocked, deepcopy(spec), flags, table)
