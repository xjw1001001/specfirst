"""Ordered cross-tabs, marginal counts, conditional rates and numerical lineage."""

from decimal import ROUND_HALF_UP, Decimal

from specfirst.machine import methods

from .association import association
from .view import ViewError, _name

_RATES = ("n", "pct", "row_pct", "col_pct")
_TESTS = ("pearson", "likelihood_ratio", "continuity_adjusted", "mantel_haenszel")
_ASSOC = ("phi", "contingency_coefficient", "cramer_v")
_LABELS = {
    "total": "Total", "n": "Frequency", "pct": "Percent", "row_pct": "Row %",
    "col_pct": "Column %", "statistic": "Statistic", "df": "DF", "value": "Value", "p": "Pr",
    "pearson": "Chi-square", "likelihood_ratio": "Likelihood ratio chi-square",
    "continuity_adjusted": "Continuity adjusted chi-square",
    "mantel_haenszel": "Mantel-Haenszel chi-square",
    "phi": "Phi", "contingency_coefficient": "Contingency coefficient",
    "cramer_v": "Cramer's V", "fisher": "Fisher's exact test", "cell11_n": "Cell (1,1) count",
    "left_p": "Left-sided p", "right_p": "Right-sided p", "table_probability": "Table probability",
    "two_sided_p": "Two-sided p", "exact_p": "Exact p", "sample_size": "Sample size =",
}


def _label(s):
    if not _name(s).isprintable() or s.strip() != s:
        raise ViewError("Expected a printable label without outer whitespace")
    return s


def _distinct(labels):
    if len({" ".join(_label(s).split()) for s in labels}) != len(labels):
        raise ViewError("Ambiguous frequency labels")
    return labels


def presentation(spec):
    labels, fmt = spec.get("labels", {}), spec.get("format", {})
    if not isinstance(labels, dict) or set(labels) - set(_LABELS):
        raise ViewError("Unknown frequency label")
    if (not isinstance(fmt, dict) or set(fmt) - {"pct_digits", "test_digits"}
            or any(type(v) is not int or not (0 <= v <= 8) for v in fmt.values())
            or fmt.get("test_digits") == 0):
        raise ViewError("Expected 0 to 8 percent digits and 1 to 8 test digits")
    names = {**_LABELS, **{k: _label(v) for k, v in labels.items()}}
    return names, fmt.get("pct_digits", 2), fmt.get("test_digits", 4)


def _format(value, digits, probability=False):
    if value is None:
        return ""
    x = Decimal(str(value))
    step = Decimal(1).scaleb(-digits)
    if probability and x < step:
        return "<" + format(step, "f")[1:]
    return format(x.quantize(step, rounding=ROUND_HALF_UP), "f")


def _totals(matrix):
    augmented = [row + [sum(row)] for row in matrix]
    return [*augmented, [sum(c) for c in zip(*augmented, strict=True)]]


def append_block(report, block, arms, levels, matrix, settings):
    labels, pct_digits, test_digits = settings
    key, spec = block["id"], report.spec
    names = _distinct([*arms, labels["total"]])
    columns = _distinct([*levels, labels["total"]])
    stat_cols = _distinct([labels[k] for k in ("statistic", "df", "value", "p")])
    tests = block.get("tests", "none")
    rows = []
    prefix = f"{report.grid['id']}/{key}"
    unit = report.audit[key]["unit"]
    page = {"id": key, "rows": rows, "columns": columns,
            "stub": _label(spec.get("stub", spec["treatment"])),
            "axis": _label(block.get("axis", key)),
            "legend": _distinct([labels[k] for k in _RATES]),
            "stats_columns": stat_cols, "fisher_heading": labels["fisher"] if tests == "exact"
            else ""}
    for field in ("title", "stamp", "heading", "stats_heading", "procedure"):
        source = spec if field == "procedure" else block
        page[field] = _label(source[field]) if field in source else ""

    def record(local, method, value, inputs=(), **metadata):
        aid = f"ard:{prefix}/{local}"
        report.ard[aid] = {"id": aid, "method_id": method, "raw_value": value,
                           "inputs": list(inputs), "block": key, **metadata}
        return aid

    def add(section, metric, label, entries):
        cells = [{"column": col, "id": f"cell:{prefix}/r{len(rows)}/c{j}",
                  "text": text, "ard": [aid]} for j, (col, text, aid) in enumerate(entries)]
        rows.append({"section": section, "metric": metric, "label": label, "cells": cells})

    sizes = _totals(matrix)
    counts = []
    for i, row in enumerate(sizes):
        ids = []
        for j, n in enumerate(row):
            inputs = []
            if i == len(arms):
                inputs = [line[j] for line in counts]
            elif j == len(levels):
                inputs = ids
            ids.append(record(f"n/{i}/{j}", f"count.{unit}", n, inputs,
                              arm=names[i], level=columns[j]))
        counts.append(ids)
    for i, name in enumerate(names):
        for metric in _RATES if i < len(arms) else _RATES[:2]:
            entries = []
            last = len(levels) if metric in ("row_pct", "col_pct") else len(columns)
            for j, column in enumerate(columns[:last]):
                aid, n = counts[i][j], sizes[i][j]
                if metric == "n":
                    text = str(n)
                else:
                    x = i if metric == "row_pct" else -1
                    y = j if metric == "col_pct" else -1
                    den = sizes[x][y]
                    aid = record(f"{metric}/{i}/{j}", f"percent.{unit}", methods.percent(n, den),
                                 [aid, counts[x][y]], metric=metric)
                    text = _format(Decimal(100 * n) / den if den else None, pct_digits)
                entries.append((column, text, aid))
            add("cross", metric, name, entries)

    if tests != "none":
        stats = association(matrix, fisher=tests == "exact")
        base = [a for line in counts[:-1] for a in line[:-1]]
        for metric in _TESTS:
            if metric not in stats:
                continue
            entries = []
            for col, part in zip(stat_cols[1:], ("df", "value", "p"), strict=True):
                raw = stats[metric][part]
                method = "test.chisq" if metric == "pearson" else f"frequency.{metric}"
                aid = record(f"{metric}/{part}", method, raw, base, operation=part)
                text = str(raw) if part == "df" else _format(raw, test_digits, part == "p")
                entries.append((col, text, aid))
            add("test", metric, labels[metric], entries)
        for metric in _ASSOC:
            raw = stats[metric]
            aid = record(metric, f"frequency.{metric}", raw, base)
            add("assoc", metric, labels[metric], [(stat_cols[2], _format(raw, test_digits), aid)])
        for metric, raw in stats.get("fisher", {}).items():
            text = str(raw) if metric == "cell11_n" else _format(raw, test_digits, True)
            aid = record(metric, "test.fisher.exact", raw, base, operation=metric)
            add("fisher", metric, labels[metric], [("value", text, aid)])
    add("sample", "sample_size", labels["sample_size"],
        [("value", str(sizes[-1][-1]), counts[-1][-1])])
    report.grid["blocks"].append(page)
