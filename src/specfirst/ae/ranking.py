"""Order intact AE hierarchy blocks using subject counts from visible columns."""

from specfirst.machine.grid import a_to_z

from .display import _arm, _count
from .view import ViewError


def validate_rank(opts):
    by = opts["rank_by"]
    if (not isinstance(by, dict) or not by or set(by) - {"soc", "pt"}
            or any(not isinstance(v, str) or not v.strip() for v in by.values())
            or opts.get("tie_break", "casefold") not in ("casefold", "raw")):
        raise ViewError("Expected rank_by with visible column labels for soc or pt")
    if ("soc" in by and "soc_order" in opts
            or "pt" in by and ("pt_by" in opts or opts.get("pooled_pt"))):
        raise ViewError("Choose one ordering rule per level")


def rank_hierarchy(grid, ard, opts, *, start):
    """Rank after selection, before contrasts. Never sum children or overlapping groups."""
    validate_rank(opts)
    columns = grid["columns"]
    index = {c["label"]: i for i, c in enumerate(columns)}
    by = opts["rank_by"]
    if len(index) != len(columns) or not set(by.values()) <= index.keys():
        raise ViewError("Expected unambiguous visible subject columns for frequency ordering")
    rows = grid["rows"]
    alpha = str if opts.get("tie_break") == "raw" else a_to_z

    def key(row, level):
        pos = index[by[level]]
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
        row["rank_source"] = {"column": cell["column"], "n": n, "ard": [num["id"]]}
        return -n, alpha(row["label"])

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
