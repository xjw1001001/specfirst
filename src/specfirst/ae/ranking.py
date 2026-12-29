"""Order intact AE hierarchy blocks by counts or incidence in visible columns."""

from fractions import Fraction

from specfirst.machine.grid import a_to_z

from .display import _arm, _count
from .view import ViewError


def _labels(rule):
    if isinstance(rule, str) and rule.strip():
        return [rule]
    if isinstance(rule, dict) and set(rule) == {"max_percent"}:
        labels = rule["max_percent"]
        if (isinstance(labels, list) and len(labels) >= 2
                and all(isinstance(s, str) and s.strip() for s in labels)
                and len(set(labels)) == len(labels)):
            return labels
    raise ViewError("Expected a visible label or max_percent with at least two distinct labels")


def validate_rank(opts, columns):
    by = opts["rank_by"]
    if (not isinstance(by, dict) or not by or set(by) - {"soc", "pt"}
            or opts.get("tie_break", "casefold") not in ("casefold", "raw")):
        raise ViewError("Expected rank_by with visible column labels for soc or pt")
    requested = {label for rule in by.values() for label in _labels(rule)}
    if len(columns) != len(set(columns)) or not requested <= set(columns):
        raise ViewError("Expected unambiguous visible subject columns for frequency ordering")
    if ("soc" in by and "soc_order" in opts
            or "pt" in by and ("pt_by" in opts or opts.get("pooled_pt"))):
        raise ViewError("Choose one ordering rule per level")


def rank_hierarchy(grid, ard, opts, *, start):
    """Rank after selection, before contrasts. Never sum children or overlapping groups."""
    columns = grid["columns"]
    validate_rank(opts, [c["label"] for c in columns])
    index = {c["label"]: i for i, c in enumerate(columns)}
    by = opts["rank_by"]
    rows = grid["rows"]
    alpha = str if opts.get("tie_break") == "raw" else a_to_z

    def counts(row, label):
        pos = index[label]
        cell = row["cells"][pos]
        header = rows[0]["cells"][pos]
        if cell["column"] != columns[pos]["id"] or header["column"] != cell["column"]:
            raise ViewError("Misaligned rank column")
        # Panel cells also cite the denominator. Both use count.subjects.
        refs = [ref for ref in cell["ard"] if ref not in header["ard"]]
        num, den = _count({"ard": refs}, ard), _count(header, ard)
        n = int(num["raw_value"])
        if _arm(num) != _arm(den) or n > den["raw_value"]:
            raise ViewError("Rank count outside its population")
        return {"column": cell["column"], "n": n, "N": int(den["raw_value"]),
                "ard": [num["id"], den["id"]]}

    def key(row, level):
        rule = by[level]
        if isinstance(rule, str):
            c = counts(row, rule)
            row["rank_source"] = {"column": c["column"], "n": c["n"], "ard": c["ard"][:1]}
            return -c["n"], alpha(row["label"])
        labels = rule["max_percent"]
        comparisons = [counts(row, label) for label in labels]
        rates = {c["column"]: Fraction(c["n"], c["N"]) for c in comparisons if c["N"]}
        # All undefined: tie alphabetically without reporting any winning column.
        best = max(rates.values(), default=None)
        row["rank_source"] = {
            "max_percent": list(labels), "comparisons": comparisons,
            "winning_columns": [col for col, rate in rates.items() if rate == best],
            "zero_denominator_columns": [c["column"] for c in comparisons if not c["N"]],
        }
        return -best if best is not None else 0, alpha(row["label"])

    blocks = []
    for row in rows[start:]:
        if not row.get("indent"):
            blocks.append((row, []))
        elif row["indent"] == 1 and blocks:
            blocks[-1][1].append(row)
        else:
            raise ViewError("Expected PT rows under a SOC")
    if "soc" in by:
        blocks.sort(key=lambda block: key(block[0], "soc"))
    ordered = []
    for parent, terms in blocks:
        if "pt" in by:
            terms.sort(key=lambda row: key(row, "pt"))
        ordered.extend([parent, *terms])
    rows[start:] = ordered
