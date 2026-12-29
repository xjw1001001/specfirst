"""Classify events by a many-to-many term dictionary and ordered eligibility rules."""

import pandas as pd

from .view import ViewError, _name, mask, required


def _text(frame, column):
    """Read text without turning missing values into literal dictionary keys."""
    if column not in frame:
        raise ViewError(f"Missing column: {column}")
    values = frame[column]
    if not all(isinstance(value, str) for value in values.dropna()):
        raise ViewError(f"Expected text in {column}")
    return [value if isinstance(value, str) else "" for value in values]


def _rules(frame, lookup, rules):
    """Select the first rule per dictionary row, validating even shadowed rules."""
    if not isinstance(rules, list):
        raise ViewError("Expected a list of dictionary rules")
    chosen = [None] * len(lookup)
    eligible = []
    fields = {"column", "contains", "where"}
    for i, rule in enumerate(rules):
        if not isinstance(rule, dict) or not fields <= set(rule) <= fields | {"uppercase"}:
            raise ViewError("Each dictionary rule requires column, contains and where")
        comments = _text(lookup, _name(rule["column"]))
        needle = _name(rule["contains"])
        events = frame
        if "uppercase" in rule:
            names = rule["uppercase"]
            if not isinstance(names, list) or not names:
                raise ViewError("Expected event columns to uppercase")
            columns = {_name(name) for name in names}
            if len(columns) != len(names) or not columns <= required(rule["where"]):
                raise ViewError("Expected distinct uppercase columns used by the predicate")
            events = frame.copy(deep=False)
            for name in names:
                events[name] = [value.upper() for value in _text(frame, name)]
        eligible.append(mask(events, rule["where"]).to_numpy(dtype=bool))
        for j, comment in enumerate(comments):
            if chosen[j] is None and needle in comment:
                chosen[j] = i
    return chosen, eligible


def map_categories(
    frame: pd.DataFrame, lookup: pd.DataFrame, cfg: dict
) -> tuple[dict[str, set[int]], dict[str, int]]:
    """Return category sets of event positions and aggregate counts only.

    The caller supplies the filtered, reset event frame and the full named
    dictionary. Only term keys can be normalized. Unmatched events lack a
    dictionary key, excluded events fail every applicable category, and
    matched events pass at least one. Membership counts are per distinct
    event/category pair. A category without eligible events has an empty set.
    """
    fields = {"dataset", "column", "key", "category"}
    if not isinstance(cfg, dict) or not fields <= set(cfg) <= fields | {"normalize", "rules"}:
        raise ViewError("Expected dictionary dataset, column, key and category")
    _name(cfg["dataset"])
    if not frame.columns.is_unique or not lookup.columns.is_unique:
        raise ViewError("Duplicate input column")
    if lookup.empty:
        raise ViewError("Empty term dictionary")
    mode = cfg.get("normalize", "exact")
    if not isinstance(mode, str) or mode not in ("exact", "strip_upper"):
        raise ViewError("Expected exact or strip_upper normalization")

    def normalize(value):
        return value.strip().upper() if mode == "strip_upper" else value

    terms = _text(frame, _name(cfg["column"]))
    keys = _text(lookup, _name(cfg["key"]))
    categories = _text(lookup, _name(cfg["category"]))
    chosen, eligible = _rules(frame, lookup, cfg.get("rules", []))
    by_term = {}
    for key, label, rule in zip(keys, categories, chosen, strict=True):
        if not key.strip() or not label.strip():
            raise ViewError("Blank dictionary key or category")
        pairs = by_term.setdefault(normalize(key), {})
        if pairs.setdefault(label, rule) != rule:
            raise ViewError("Conflicting rules for a dictionary key and category")

    memberships = {label: set() for label in sorted(set(categories))}
    matched = unmatched = excluded_pairs = 0
    for i, term in enumerate(terms):
        matches = by_term.get(normalize(term))
        if not matches:
            unmatched += 1
            continue
        included = False
        for label, rule in matches.items():
            if rule is None or eligible[rule][i]:
                memberships[label].add(i)
                included = True
            else:
                excluded_pairs += 1
        matched += included

    audit = {
        "terms": len(by_term), "categories": len(memberships),
        "matched": matched, "unmatched": unmatched, "excluded": len(frame) - matched - unmatched,
        "memberships": sum(map(len, memberships.values())), "excluded_memberships": excluded_pairs,
    }
    return memberships, audit
