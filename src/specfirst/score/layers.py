"""ADaM in three layers (PLAN.md section 9.3; issue #52; docs/decisions/ADR-046.md).

"Score ADaM in three layers: variables that reach a printed number,
variables used but not printed, and conformance-only variables. The last
layer is checked for compliance and credited to no one."

The layer of an output column `adam:<DATASET>.<COLUMN>` of a gold build is
the first of these that holds (ADR-046, decision 1):

    printed      an analysis behind a printed gold cell (the numerator's or
                 the denominator's) reads it, in any role (`ars.reads`), or a
                 column such an analysis reads derives from it: the columns
                 attribution walks at L4 (`specfirst.score.attribute`)
    used         an analysis of the reporting event reads it; or its values
                 can change with a decision: a decision of the gold vector
                 sets it, one of its working columns, or a column it derives
                 from; or a column so used derives from it
    conformance  every other column: no analysis reads it, no decision
                 reaches it, nothing used is made from it

"Derives from" is the closure of the `derives_from` edges inside ADaM. The
layers are marked on one gold build, of the visible data or of the twin.

The share of equal values per layer (decision 2): a value is one record of
one column of gold. Records are matched as `adam_differences` matches them,
by the record keys both tables have; a dataset or a column the candidate
lacks, or tables that do not hold the same records, give every value of
those columns as wrong. A column that waits for a decision without a value
in the candidate's build (ADR-014), or whose whole dataset waits, is in no
layer's count; its values are counted apart (`waiting`). The results are
the gold ARD rows the candidate has with the same value, of the gold rows
whose analysis does not wait; the candidate's extra rows apart.

The conformance layer is credited to no one (decision 3): its compliance
check by CORE is `core: None` until a pinned CORE has rules for ADaMIG (the
pinned v1.0.0 has none).
"""

from __future__ import annotations

from specfirst.machine import ars
from specfirst.score.build import RECORD_KEYS, ard_differences, same_number
from specfirst.score.candidate import SUBJECT_KEY, Build, Key

LAYERS = ("printed", "used", "conformance")


def columns_of(adam: dict) -> list[str]:
    """The output columns of a build's ADaM tables, `adam:<DATASET>.<COLUMN>`, sorted."""
    return sorted(f"adam:{name}.{column}" for name, table in adam.items()
                  for column in table.column_names)


def _derives(edges: list[dict]) -> dict[str, set[str]]:
    """ADaM column -> the ADaM columns its rule reads (`derives_from` inside ADaM)."""
    following: dict[str, set[str]] = {}
    for edge in edges:
        if (edge.get("type") == "derives_from" and str(edge.get("from")).startswith("adam:")
                and str(edge.get("to")).startswith("adam:")):
            following.setdefault(edge["from"], set()).add(edge["to"])
    return following


def _closure(start: set[str], following: dict[str, set[str]]) -> set[str]:
    """The columns of `start` and every column they derive from."""
    seen, stack = set(start), list(start)
    while stack:
        for nxt in following.get(stack.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def _read(event: ars.Event | None, analyses: set[str]) -> set[str]:
    """The ADaM columns the named analyses read, in any role."""
    if event is None:
        return set()
    return {f"adam:{dataset}.{variable}" for analysis_id in sorted(analyses)
            if analysis_id in event.analyses
            for _, dataset, variable in ars.reads(event, analysis_id, SUBJECT_KEY)}


def mark(gold: Build, binds: dict[Key, list[str]]) -> dict[str, str]:
    """The layer of every output column of a gold build's ADaM, by column, sorted.

    `binds` is what each decision of the gold vector sets (the compile's
    `binds`: ADaM columns, working columns included, ARS elements).
    """
    columns = columns_of(gold.adam)
    event = ars.index(gold.ars) if gold.ars else None
    following = _derives(gold.edges)
    shown = {analysis for path in gold.paths.values() for analysis in path.analyses}
    printed = _closure(_read(event, shown), following)
    bound = {element for elements in binds.values() for element in elements
             if element.startswith("adam:")}

    def decided(column: str) -> bool:
        dataset = column.rsplit(".", 1)[0]
        own = {column} | {f"{dataset}.{name}" for name in gold.through.get(column, [])}
        return bool(own & bound)

    changeable = {column for column in columns
                  if any(decided(other) for other in _closure({column}, following))}
    used = _closure(_read(event, set(event.analyses) if event else set()) | changeable,
                    following)
    return {column: ("printed" if column in printed else
                     "used" if column in used else "conformance") for column in columns}


def on_path(gold: Build, binds: dict[Key, list[str]], layout_binds: dict[Key, list[str]],
            outputs: set[str] | None = None) -> set[Key]:
    """The decisions that an element on the path of a gold cell reaches (ADR-046,
    decision 5), over the cells of the outputs named (None: every output of the build).

    The elements on the path of a cell: the output itself (`ars:<output>`); each analysis
    behind the cell with what it names (its analysis set, data subset, method and
    groupings: `attribute.analysis_parts`); the ADaM columns those analyses read, in any
    role, with every column they derive from and the working columns of each; and each
    part of the layout of the output's unit. A decision reaches one when the compile
    of the gold vector lists it in what the decision binds (`binds`, `layout_binds`).
    """
    from specfirst.gen import display
    from specfirst.score.attribute import analysis_parts

    event = ars.index(gold.ars) if gold.ars else None
    shown = [name for name in sorted(gold.grids) if outputs is None or name in outputs]
    analyses: set[str] = set()
    for name in shown:
        for row in gold.grids[name].get("rows") or []:
            for cell in row.get("cells") or []:
                path = gold.paths.get(cell.get("id"))
                if path is not None:
                    analyses.update(path.analyses)
    elements = {f"ars:{name}" for name in shown}
    for analysis in sorted(analyses):
        elements |= set(analysis_parts(event, analysis))
    for column in _closure(_read(event, analyses), _derives(gold.edges)):
        dataset = column.rsplit(".", 1)[0]
        elements.add(column)
        elements |= {f"{dataset}.{name}" for name in gold.through.get(column, [])}
    layouts = {f"layout:{unit}" for unit, layout in gold.layouts.items()
               if display.output_id(layout) in shown}
    found = {key for key, bound in binds.items() if elements.intersection(bound)}
    found |= {key for key, bound in layout_binds.items()
              if any(part.split("/", 1)[0] in layouts for part in bound)}
    return found


def _records(table, keys: list[str]) -> dict[tuple, dict] | None:
    """The records of an Arrow table by key; None when the key is not one."""
    rows = table.to_pylist()
    found = {tuple(row[key] for key in keys): row for row in rows}
    return found if len(found) == len(rows) else None


def values(gold: dict, candidate: dict) -> dict[str, tuple[int, int]]:
    """Per gold column, `adam:<DATASET>.<COLUMN>`: the values the candidate has with
    the same value, and the values of gold (its records)."""
    found: dict[str, tuple[int, int]] = {}
    for name, table in sorted(gold.items()):
        every = table.num_rows
        other = candidate.get(name)
        names = table.column_names
        ours = theirs = None
        if other is not None:
            keys = [key for key in RECORD_KEYS if key in names and key in other.column_names]
            ours, theirs = _records(table, keys), _records(other, keys)
        if ours is None or theirs is None or set(ours) != set(theirs):
            found.update({f"adam:{name}.{column}": (0, every) for column in names})
            continue
        for column in names:
            if column not in other.column_names:
                found[f"adam:{name}.{column}"] = (0, every)
                continue
            right = sum(1 for key, row in ours.items()
                        if same_number(row[column], theirs[key][column]))
            found[f"adam:{name}.{column}"] = (right, every)
    return found


def text(shares: dict[str, dict]) -> str:
    """The shares of `score` per dataset in one line: ADaM's values by layer, then the
    results (ADR-046, decisions 2 and 3: the conformance layer is credited to no one)."""
    said = []
    for name, found in shares.items():
        adam, ard = found["adam"], found["ard"]
        said.append(
            f"{name}: ADaM printed {adam['printed']['right']} of {adam['printed']['of']}, used "
            f"{adam['used']['right']} of {adam['used']['of']}, conformance "
            f"{adam['conformance']['right']} of {adam['conformance']['of']} (credited to no "
            "one; no CORE rules for ADaMIG)"
            + (f", waiting {adam['waiting']}" if adam["waiting"] else "")
            + f"; results {ard['right']} of {ard['of']}"
            + (f", {ard['extra']} more" if ard["extra"] else ""))
    return "; ".join(said)


def _analysis_of(row_id: str) -> str:
    """The analysis of an ARD row ID, `ard:<analysis>/...`."""
    return row_id[len("ard:"):].split("/")[0] if row_id.startswith("ard:") else row_id


def score(gold: Build, candidate: Build, binds: dict[Key, list[str]]) -> dict:
    """The shares of one candidate build on one dataset: `adam` (per layer `{right,
    of}`, `waiting`, `core`) and `ard` (`{right, of, extra}`)."""
    marked = mark(gold, binds)
    counted = values(gold.adam, candidate.adam if candidate.ok else {})
    # A column waits, or its whole dataset does (`adam:<DATASET>`, the compiler's pending
    # mode; N1 of read-1e's review).
    waits = {key for key in candidate.pending if key.startswith("adam:")}
    adam: dict = {layer: {"right": 0, "of": 0} for layer in LAYERS}
    waiting = 0
    for column, layer in marked.items():
        right, of = counted.get(column, (0, 0))
        if column in waits or column.rsplit(".", 1)[0] in waits:
            waiting += of
            continue
        adam[layer]["right"] += right
        adam[layer]["of"] += of
    adam["waiting"] = waiting
    adam["core"] = None
    held = {key[len("ars:"):] for key in candidate.pending if key.startswith("ars:")}
    gold_ard = {key: row for key, row in gold.ard.items() if _analysis_of(key) not in held}
    differences = ard_differences(gold_ard, candidate.ard if candidate.ok else {})
    extra = sum(1 for key, kind in differences.items()
                if kind == "extra" and _analysis_of(key) not in held)
    wrong = sum(1 for kind in differences.values() if kind != "extra")
    return {"adam": adam, "ard": {"right": len(gold_ard) - wrong, "of": len(gold_ard),
                                  "extra": extra}}
