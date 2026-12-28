"""Resolve AE panel columns as unions of ADSL membership predicates."""

from graphlib import CycleError, TopologicalSorter

import pandas as pd

from .view import ViewError, _name, mask


def _references(items, definitions):
    if not isinstance(items, list) or not items:
        raise ViewError("Expected a nonempty list of group IDs")
    for key in items:
        if _name(key) not in definitions:
            raise ViewError(f"Unknown group ID: {key}")
    if len(set(items)) != len(items):
        raise ViewError("Duplicate group reference")


def _membership(adsl, definitions):
    graph = TopologicalSorter()
    for key, group in definitions.items():
        if "members" in group:
            _references(group["members"], definitions)
        graph.add(key, *group.get("members", []))

    selected = {}
    try:
        for key in graph.static_order():
            group = definitions[key]
            if "where" in group:
                selected[key] = mask(adsl, group["where"])
            else:
                union = pd.Series(False, index=adsl.index)
                for member in group["members"]:
                    union |= selected[member]
                selected[key] = union
    except CycleError:
        raise ViewError("Cycle in panel group definitions") from None
    return selected


def resolve(adsl: pd.DataFrame, groups: list, columns: list) -> tuple[
    dict[str, str], list[dict[str, pd.Series]]
]:
    """Return ordered labels and first-fit batches of mutually exclusive masks."""
    if not isinstance(groups, list) or not groups:
        raise ViewError("Expected a nonempty list of panel groups")
    definitions = {}
    for group in groups:
        if not isinstance(group, dict) or set(group) not in (
            {"id", "label", "where"}, {"id", "label", "members"}
        ):
            raise ViewError("Each group requires id, label and either where or members")
        key = _name(group["id"])
        _name(group["label"])
        if key in definitions:
            raise ViewError(f"Duplicate group ID: {key}")
        definitions[key] = group

    _references(columns, definitions)
    labels = {key: definitions[key]["label"] for key in columns}
    if len(set(labels.values())) != len(labels):
        raise ViewError("Duplicate panel column label")
    selected = _membership(adsl, definitions)
    batches, occupied = [], []
    for key in columns:
        current = selected[key]
        for i, used in enumerate(occupied):
            if not (used & current).any():
                batches[i][key] = current
                occupied[i] = used | current
                break
        else:
            batches.append({key: current})
            occupied.append(current)
    return labels, batches
