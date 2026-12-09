"""The data of a Kaplan-Meier curve, compared per group and time as multisets (issue #32).

estimate.km_product_limit, statement 4: the data of a curve, as a listing or the
plot data of a figure, have one row per group, time and mark (event or censored),
each with its count, S(t) and n(t). The order of the rows of one time is not a
semantic option: at a time with both an event and a censored record a
reference may list either row first (our own two engines do, on purpose: the
Python engine lists the event row first, the R engine the censored row). Two
data sets are the same when, per group and time, their rows are
the same multiset: the same marks with the same counts, S(t) within a relative
1e-9 (rule R11) and the same n(t). A row compared by its place would fail on a
reference that is right (ADR-045).
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

TOLERANCE = 1e-9
MARKS = ("event", "censored")


def _key(row: Mapping) -> tuple[str, float]:
    return str(row.get("group", "")), float(row["time"])


def _missing(value: float | None) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


def _close(a: float | None, b: float | None, tolerance: float) -> bool:
    if _missing(a) or _missing(b):
        return _missing(a) and _missing(b)
    return abs(a - b) <= tolerance * max(abs(a), abs(b))


def _text(row: Mapping) -> str:
    return f"{row['mark']} {row['count']} S={row['s']!r} n={row['n']}"


def problems(ours: Iterable[Mapping], theirs: Iterable[Mapping],
             tolerance: float = TOLERANCE) -> list[str]:
    """What differs between two curve data sets, each an iterable of rows with the keys
    time, mark, count, s, n and, for more than one group, group. Empty when they are
    the same multiset per group and time."""
    by_key: dict[tuple[str, float], tuple[list, list]] = {}
    for side, rows in enumerate((ours, theirs)):
        for row in rows:
            if row["mark"] not in MARKS:
                raise ValueError(f"a curve row has the mark {row['mark']!r}, not one of {MARKS}")
            by_key.setdefault(_key(row), ([], []))[side].append(row)
    found = []
    for (group, time), (mine, other) in sorted(by_key.items()):
        where = f"group {group!r}, time {time:g}" if group else f"time {time:g}"
        mine = sorted(mine, key=lambda r: (MARKS.index(r["mark"]), r["count"]))
        other = sorted(other, key=lambda r: (MARKS.index(r["mark"]), r["count"]))
        same = len(mine) == len(other) and all(
            a["mark"] == b["mark"] and a["count"] == b["count"] and a["n"] == b["n"]
            and _close(a["s"], b["s"], tolerance) for a, b in zip(mine, other, strict=True))
        if not same:
            found.append(f"{where}: rows [{'; '.join(map(_text, mine))}], the reference "
                         f"[{'; '.join(map(_text, other))}]")
    return found


def rows(table: Iterable, group: str = "") -> list[dict]:
    """Rows of the form (time, mark, count, s, n), as specfirst.machine.methods.km_curve
    gives them, as mappings of one group."""
    return [{"group": group, "time": time, "mark": mark, "count": count, "s": s, "n": n}
            for time, mark, count, s, n in table]
