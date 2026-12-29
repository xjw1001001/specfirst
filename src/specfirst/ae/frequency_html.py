"""Printable HTML projection of Frequency.grid. All display text comes from the grid."""

import json
from html import escape

_STYLE = """
@page { size: A4 portrait; margin: 6mm; }
body { margin: 0; font: 8.25pt/1.15 Arial, "Liberation Sans", sans-serif;
  background: white; color: black; }
section { text-align: center; }
section + section { break-before: page; }
h1, h2, p { font-size: 1em; margin: 0; }
h1 { font-size: 1.35em; }
.stamp { text-align: right; white-space: pre-wrap; }
.procedure, .sample, h2 { font-size: 1.24em; font-weight: bold; }
.procedure { margin-top: 1.1em; }
.sample { margin-top: 1em; }
.pair { display: flex; align-items: flex-start; justify-content: center;
  gap: 1em; margin-top: 1.2em; break-inside: avoid; }
h2 { margin: 2em 0 1.1em; break-after: avoid; }
table { margin: auto; border-collapse: collapse; break-inside: avoid; }
.pair table { margin: 0; }
td, th { padding: 0.48em; border: 1px solid #909090; vertical-align: top; }
td { text-align: right; font-variant-numeric: tabular-nums; }
th[scope=row], .stats th:first-child { text-align: left; }
.cross th[rowspan] { vertical-align: bottom; }
.cross thead tr:last-child th { text-align: right; min-width: 4em; }
[data-cell] { white-space: pre; }
.cross span { display: block; min-height: 1.15em; }
.legend td { text-align: left; font-weight: bold; }
.fisher { margin-top: 2em; }
.fisher tr + tr[data-metric=table_probability] > * { padding-top: 2.72em; }
@media screen {
  body { background: #eee; }
  section { background: white; box-sizing: border-box; margin: 1em auto;
    width: 210mm; min-height: 297mm; padding: 6mm; }
}
""".strip()


def _value(cell: dict, metric: str) -> str:
    refs = json.dumps(cell["ard"], separators=(",", ":"))
    return (f'<span data-cell="{escape(cell["id"])}" data-ard="{escape(refs)}" '
            f'data-column="{escape(cell["column"])}" data-metric="{escape(metric)}">'
            f'{escape(cell["text"])}</span>')


def _row(rows: list[dict], columns: list[str]) -> str:
    """Stack adjacent metrics by column, leaving absent margin values absent."""
    values = {column: [] for column in columns}
    for row in rows:
        for cell in row["cells"]:
            values[cell["column"]].append(_value(cell, row["metric"]))
    first = rows[0]
    cells = "".join(f'<td>{"".join(stack)}</td>' for stack in values.values())
    return (f'<tr data-metric="{escape(first["metric"])}">'
            f'<th scope="row">{escape(first["label"])}</th>{cells}</tr>')


def _headers(columns: list[str]) -> str:
    return "".join(f'<th scope="col">{escape(label)}</th>' for label in columns)


def _cross(block: dict) -> str:
    # Each n begins a group, even when adjacent groups share a display label.
    groups = []
    for row in block["rows"]:
        if row["section"] == "cross":
            if row["metric"] == "n":
                groups.append([])
            groups[-1].append(row)
    columns = block["columns"]
    legend = "<br />".join(escape(name) for name in block["legend"])
    rows = "".join(_row(group, columns) for group in groups)
    heading = ""
    if block["heading"]:
        heading = f'<tr><th colspan="{len(columns) + 1}">{escape(block["heading"])}</th></tr>'
    return (f'<div class="pair"><table class="legend"><tbody><tr><td>{legend}</td></tr>'
            f'</tbody></table><table class="cross"><thead>{heading}'
            f'<tr><th rowspan="2" scope="col">{escape(block["stub"])}</th>'
            f'<th colspan="{len(columns)}">{escape(block["axis"])}</th></tr>'
            f'<tr>{_headers(columns)}</tr></thead><tbody>{rows}</tbody></table></div>')


def _page(block: dict) -> str:
    parts = [f'<section data-block="{escape(block["id"])}">']
    if block.get("stamp"):
        parts.append(f'<p class="stamp">{escape(block["stamp"])}</p>')
    if block["title"]:
        parts.append(f'<h1>{escape(block["title"])}</h1>')
    if block["procedure"]:
        parts.append(f'<p class="procedure">{escape(block["procedure"])}</p>')
    parts.append(_cross(block))
    stats = [r for r in block["rows"] if r["section"] in {"test", "assoc"}]
    fisher = [r for r in block["rows"] if r["section"] == "fisher"]
    if (stats or fisher) and block["stats_heading"]:
        parts.append(f'<h2>{escape(block["stats_heading"])}</h2>')
    if stats:
        columns = block["stats_columns"]
        parts.append(f'<table class="stats"><thead><tr>{_headers(columns)}</tr></thead><tbody>')
        parts.extend(_row([row], columns[1:]) for row in stats)
        parts.append("</tbody></table>")
    if fisher:
        parts.append('<table class="fisher"><thead><tr><th colspan="2">'
                     f'{escape(block["fisher_heading"])}</th></tr></thead><tbody>')
        parts.extend(_row([row], ["value"]) for row in fisher)
        parts.append("</tbody></table>")
    for row in block["rows"]:
        if row["section"] == "sample":
            cell, = row["cells"]
            parts.append(f'<p class="sample">{escape(row["label"])} '
                         f'{_value(cell, row["metric"])}</p>')
    parts.append("</section>")
    return "\n".join(parts)


def render_frequency(grid: dict) -> str:
    """Render a self-contained document with a print page break between blocks."""
    name = escape(grid["id"])
    pages = "\n".join(_page(block) for block in grid["blocks"])
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8" />\n'
            f'<title>{name}</title>\n<style>\n{_STYLE}\n</style>\n</head>\n'
            f'<body data-output="{name}">\n{pages}\n</body>\n</html>\n')
