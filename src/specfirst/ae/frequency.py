"""Opt-in two-way AE frequencies on the same unfiltered key contract as AE views."""

from __future__ import annotations

import re
from copy import deepcopy
from dataclasses import dataclass

import pandas as pd

from specfirst.machine import methods

from .frequency_grid import append_block, presentation
from .view import (
    _EVENT,
    _SUBJECT,
    ViewError,
    _arms,
    _check_links,
    _key_issues,
    _missing,
    _name,
    mask,
)


@dataclass
class Frequency:
    """A single ordered output, block populations and scoped numerical dependencies."""

    spec: dict
    grid: dict
    ard: dict[str, dict]
    audit: dict[str, dict]


def _identifier(value):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", _name(value)):
        raise ViewError("Expected a frequency output or block ID")
    return value


def _fields(names):
    if not isinstance(names, list) or not names:
        raise ViewError("Expected a nonempty field list")
    if len({_name(v) for v in names}) != len(names) or set(names).intersection(_SUBJECT):
        raise ViewError("Expected distinct fields in addition to study and subject")
    return names


def _bind(adsl, datasets, spec):
    name = _identifier(spec.get("source", "ADAE"))
    if name.upper() == "ADAE":
        if "record_key" in spec or name != "ADAE":
            raise ViewError("ADAE always requires its original AESEQ key")
        keys = _EVENT
    else:
        if name.upper() == "ADSL":
            raise ViewError("Expected an event source")
        keys = (*_SUBJECT, *_fields(spec.get("record_key")))
    events = datasets.get(name) if isinstance(datasets, dict) else None
    if not isinstance(events, pd.DataFrame) or not isinstance(adsl, pd.DataFrame):
        raise ViewError(f"Expected ADSL and {name} data frames")
    issues = _key_issues(adsl, "ADSL", _SUBJECT) + _key_issues(events, name, keys)
    if issues:
        raise ViewError("; ".join(issues))
    _check_links(adsl, events, name)
    sl = adsl.reset_index(drop=True)
    pop = sl.loc[mask(sl, spec["population"])]
    col = _name(spec["treatment"])
    arms = _arms(spec["arms"])
    if pop.empty or col not in pop or not pop[col].isin(arms).all():
        raise ViewError("Empty population or missing or unmapped treatment")
    events = events.reset_index(drop=True)
    linked = events.loc[events.USUBJID.isin(pop.USUBJID)]
    return pop, linked, arms, name, keys


def _first(frame, order):
    for field in _fields(order):
        if field not in frame or _missing(frame[field]).any():
            raise ViewError("Missing first-event order field or value")
        # Multi-column sort can silently order numbers before text. Category
        # codes are meaningful only when the caller explicitly ordered them.
        series = frame[field]
        if isinstance(series.dtype, pd.CategoricalDtype):
            if not series.dtype.ordered:
                raise ViewError("First-event categories require explicit order")
        elif pd.api.types.infer_dtype(series).startswith("mixed"):
            raise ViewError("Incomparable first-event order values")
    try:
        ordered = frame.sort_values(order)
    except (ValueError, TypeError) as exc:
        raise ViewError("Incomparable first-event order values") from exc
    first = ~ordered.USUBJID.duplicated()
    repeated = ordered.duplicated(["USUBJID", *order], keep=False)
    if (first & repeated).any():
        raise ViewError("Unresolved tie for the first record; declare further order fields")
    return ordered.loc[first]


def _categories(selected, levels):
    if any(not isinstance(s, dict) or set(s) != {"label", "where"} for s in levels):
        raise ViewError("Expected a label and a predicate per category")
    labels = [_name(s["label"]) for s in levels]
    masks = [mask(selected, s["where"]) for s in levels]
    if not (sum(m.astype(int) for m in masks) == 1).all():
        raise ViewError("Each eligible record must match exactly one category")
    return labels, [selected.loc[m, "USUBJID"] for m in masks]


def _cross(pop, linked, groups, block):
    """Classify before counting. Never add a fictitious record for a non-event."""
    options = {"id", "mode", "levels", "where", "order_by", "after", "tests",
               "heading", "axis", "stats_heading", "stamp", "title"}
    mode = block.get("mode")
    levels = block.get("levels")
    if (mode not in ("presence", "first", "events") or set(block) - options
            or not isinstance(levels, list) or len(levels) < 2
            or block.get("tests", "none") not in ("none", "chisq", "exact")):
        raise ViewError("Unknown frequency block option or invalid levels")
    if mode != "first" and {"order_by", "after"}.intersection(block):
        raise ViewError("Only first-event selection has order_by and after")
    chosen = linked.loc[mask(linked, block["where"])] if "where" in block else linked
    eligible = len(chosen)
    if mode == "presence":
        if len(levels) != 2:
            raise ViewError("Expected labels for absent and present")
        labels = [_name(s) for s in levels]
        present = pop.USUBJID.isin(chosen.USUBJID)
        classes = [pop.USUBJID[~present], pop.USUBJID[present]]
    else:
        if mode == "first":
            chosen = _first(chosen, block.get("order_by"))
            if "after" in block:
                chosen = chosen.loc[mask(chosen, block["after"])]
        labels, classes = _categories(chosen, levels)

    count = methods.count_records if mode == "events" else methods.count_subjects
    matrix = [[count(ids[ids.isin(group)]) for ids in classes] for group in groups]
    audit = {"mode": mode, "unit": "records" if mode == "events" else "subjects",
             "population": len(pop), "linked_records": len(linked), "eligible_records": eligible,
             "analyzed": sum(map(sum, matrix))}
    if audit["analyzed"] != (len(pop) if mode == "presence" else len(chosen)):
        raise ViewError("Contingency margins do not reconcile with the analysis set")
    return labels, matrix, audit


def run_frequency(adsl: pd.DataFrame, datasets: dict[str, pd.DataFrame],
                  spec: dict) -> Frequency:
    """One block per population/endpoint rule, each with its own two-way denominator."""
    required = {"id", "population", "arms", "treatment", "blocks"}
    allowed = required | {"source", "record_key", "labels", "format", "stub", "procedure"}
    if (not isinstance(spec, dict) or not required <= set(spec) <= allowed
            or not isinstance(spec["blocks"], list) or not spec["blocks"]):
        raise ViewError("Invalid frequency specification")
    pop, linked, arms, name, keys = _bind(adsl, datasets, spec)
    settings = presentation(spec)
    result = Frequency(deepcopy(spec), {"id": _identifier(spec["id"]), "blocks": []}, {}, {})
    groups = [pop.loc[pop[spec["treatment"]] == arm, "USUBJID"] for arm in arms]
    for block in spec["blocks"]:
        if not isinstance(block, dict):
            raise ViewError("Expected a frequency block")
        key = _identifier(block.get("id"))
        if key in result.audit:
            raise ViewError("Duplicate frequency block ID")
        labels, matrix, info = _cross(pop, linked, groups, block)
        result.audit[key] = {**info, "source": name, "key": list(keys)}
        append_block(result, block, list(arms.values()), labels, matrix, settings)
    return result
