"""The page of the edit loop: the Decisions view and the Changes view (std-3, ADR-028).

PLAN.md section 7.5: "Decisions: the study's standard form: non-default decisions first,
each with class, quote and the cells it affects. Changes: after an edit: which decision
changed, and every changed cell before and after." The page is one HTML file written from
the files of an edit folder (`specfirst.edit.loop`): the log, the diffs and the views. It
reads no build and no clock, has no script and loads nothing, so the same files give the
same bytes (rule R4); `specfirst.viewer.check.page_problems` holds that, as it holds the
review page of ADR-022, and a citation is drawn judged, awaiting approval.

The Changes view draws every printed cell of every output after an edit as one of three
kinds (issue #45, item 3), and a fourth that fails:

    changed       the cell prints another text: before and after
    predicted     reached by the decision along the graph, the same text on these data:
                  unchanged is a property of these data, not of the rule (the idea of
                  `unseparated` in ADR-019)
    not reached   the graph says the decision cannot change it
    missed        changed and not predicted: a defect of the graph or of the rebuild

`drawn` reads the kinds back from the page, cell by cell; `problems` holds them against
the diff, and what each cell prints against the grids (the planted defects of
tests/edit/test_edit_loop.py and tests/unit/test_edit.py).
"""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from specfirst.viewer import check as page_check

KINDS = ("changed", "predicted", "not-reached", "missed")
WORDS = {"changed": "changed", "predicted": "predicted, unchanged",
         "not-reached": "not reached", "missed": "missed"}
STYLE = """
body { font-family: Georgia, serif; margin: 1.5em; color: #111; }
h1 { font-size: 1.4em; } h2 { font-size: 1.2em; margin-top: 2em; } h3 { font-size: 1em; }
code, pre { font-family: "Courier New", monospace; font-size: 0.85em; }
table.grid { border-collapse: collapse; margin: 0.5em 0; }
table.grid th, table.grid td { padding: 0.1em 0.8em; vertical-align: top;
  border: 1px solid #ddd; }
table.grid td { text-align: center; white-space: pre; font-family: "Courier New", monospace; }
table.grid th.stub { text-align: left; font-weight: normal; }
table.sheet { border-collapse: collapse; font-size: 0.85em; }
table.sheet th, table.sheet td { border: 1px solid #bbb; padding: 0.2em 0.4em;
  vertical-align: top; }
.kind { font-size: 0.8em; padding: 0 0.3em; border-radius: 0.2em; white-space: nowrap; }
td.changed, .kind.changed { background: #fde0a0; border: 2px solid #b60; }
td.predicted, .kind.predicted { background: #dde8fb; border: 1px dashed #36a; }
td.not-reached, .kind.not-reached { background: #fff; color: #555; }
td.missed, .kind.missed { background: #f8c0c0; border: 2px solid #a00; }
.before { text-decoration: line-through; color: #733; }
.was { font-size: 0.8em; color: #733; }
.after { font-weight: bold; }
.judged { background: #fde8c8; border: 1px dashed #c60; }
.edited { background: #fee; border: 1px solid #a88; }
.house-default { background: #eef; border: 1px solid #88a; }
.custom { background: #f4e0f8; border: 1px solid #838; }
.unseparated { background: #f8d0d0; border: 1px solid #a00; }
"""
LEGEND = (
    ("changed", "changed: the cell prints another text after the edit (before struck "
                "through, after in bold)"),
    ("predicted", "predicted, unchanged: the decision reaches the cell along the graph, "
                  "and on these data it prints the same text. Unchanged is a property of "
                  "these data, not of the rule"),
    ("not-reached", "not reached: the graph says the decision cannot change the cell"),
    ("missed", "changed and not predicted: a defect of the graph or of the rebuild; it "
               "fails the edit"),
)


def _e(value: object) -> str:
    return escape("" if value is None else str(value), quote=True)


def _anchor(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", text)


def _kind(name: str, text: str) -> str:
    return f'<span class="kind {name}">{_e(text)}</span>'


def _value(value: object) -> str:
    return _e(json.dumps(value, sort_keys=True))


# ---- the Decisions view -----------------------------------------------------------------


def _group(item: dict) -> int:
    """Non-default decisions first: edited by a person, then stated by a document or in
    conflict, then without a record, then the house defaults."""
    if str(item.get("origin") or "").startswith("edit "):
        return 0
    if item.get("default"):
        return 3
    return 1 if item.get("status") else 2


def _reach(item: dict, totals: dict) -> str:
    if not item.get("values_tried"):
        return "no other value of the catalog compiles here: not tried"
    reach = item.get("reach") or {}
    if not reach:
        return ("no printed cell: no other value tried changes an element that a printed "
                "cell reads")
    parts = []
    for output, found in reach.items():
        head = f"<code>{_e(output)}</code>: {found['cells']} of {found['of']} cells"
        if found["rows"] == "all":
            parts.append(head + " (every cell)")
            continue
        rows = "".join(
            f"<li>{_e(label)}: " + ("every column" if columns == "all"
                                    else ", ".join(_e(c) for c in columns)) + "</li>"
            for label, columns in found["rows"])
        parts.append(f"<details><summary>{head}</summary><ul>{rows}</ul></details>")
    return "".join(f"<div>{part}</div>" for part in parts)


def _citations(item: dict) -> str:
    cited = item.get("citations") or []
    if not cited:
        return "none"
    return "<ul>" + "".join(
        f'<li class="citation">{_kind("judged", "judged: awaiting approval")} '
        f"<code>{_e(c.get('doc'))}</code> {_e(c.get('anchor'))}: "
        f"&quot;{_e(c.get('quote'))}&quot;</li>" for c in cited) + "</ul>"


def _where(item: dict) -> str:
    origin = str(item.get("origin") or "")
    if origin.startswith("edit "):
        number = origin.split()[1]
        mark = (f'<a href="#edit-{_e(number)}">{_kind("edited", "edited: " + origin)}</a>')
    elif item.get("default"):
        mark = _kind("house-default", "house default")
    else:
        mark = _e(origin)
    words = [mark]
    for field in ("status", "source", "scoring"):
        if item.get(field):
            words.append(f"{field} <code>{_e(item[field])}</code>")
    if item.get("separation"):
        klass = "unseparated" if item["separation"] == "unseparated" else "house-default"
        words.append(_kind(klass, "P4 at the kit's record: " + str(item["separation"])))
    return "<br>".join(words)


def decisions_section(view: dict) -> list[str]:
    said = ['<section id="decisions">', "<h2>Decisions</h2>",
            f"<p>The vector of <code>{_e(view['study'])}</code> on <code>{_e(view['data'])}"
            f"</code> after {view['edits']} edits, over <code>{_e(view['catalog'])}</code> "
            f"and <code>{_e(view['house'])}</code>, in standard form: decisions edited by a "
            "person first, then those a document states, then those without a record, then "
            "the house defaults. The cells of a decision are those another value of its "
            "catalog entry reaches along the graph: static, the compile and the trace, not "
            "the data. Whether such a cell changes is what an edit shows.</p>"]
    outputs = ", ".join(f"<code>{_e(name)}</code> ({count} cells)"
                        for name, count in view["outputs"].items()) or "none"
    said.append(f"<p>Printed outputs: {outputs}.</p>")
    for name, why in (view.get("not_produced") or {}).items():
        said.append(f"<p>Not produced: <code>{_e(name)}</code>: {_e(why)}</p>")
    if view["custom"]:
        said += ["<h3>Custom edits: flagged, not built</h3>", '<table class="sheet"><thead><tr>'
                 "<th>Decision</th><th>Statement</th><th>Why custom</th><th>Proposal</th>"
                 "</tr></thead><tbody>"]
        for item in view["custom"]:
            said.append(
                f'<tr class="decision" id="d-{_anchor(item["id"] + "/" + item["unit"])}" '
                f'data-key="{_e(item["id"] + "/" + item["unit"])}">'
                f'<td>{_kind("custom", "custom")} <code>{_e(item["id"])}</code><br>'
                f'<code>{_e(item["unit"])}</code><br><a href="#edit-{item["n"]}">edit '
                f'{item["n"]}</a></td>'
                f"<td>{_e(item['statement'])}<br><code>{_value(item.get('value'))}</code></td>"
                f"<td>{_e(item['why'])}</td><td><code>{_e(item['proposal'])}</code></td></tr>")
        said.append("</tbody></table>")
    said += ["<h3>The vector</h3>", '<table class="sheet"><thead><tr><th>Decision</th>'
             "<th>Statement</th><th>Where the value comes from</th><th>Quote</th>"
             "<th>Cells it reaches</th></tr></thead><tbody>"]
    for item in sorted(view["decisions"], key=_group):
        key = f"{item['id']}/{item['unit']}"
        said.append(
            f'<tr class="decision" id="d-{_anchor(key)}" data-key="{_e(key)}">'
            f"<td><code>{_e(item['id'])}</code><br><code>{_e(item['unit'])}</code></td>"
            f"<td>{_e(item['statement'])}<br><code>{_value(item['value'])}</code></td>"
            f"<td>{_where(item)}</td><td>{_citations(item)}</td>"
            f"<td>{_reach(item, view['outputs'])}</td></tr>")
    said += ["</tbody></table>", "</section>"]
    return said


# ---- the Changes view -------------------------------------------------------------------


def cell_kinds(diff: dict, view: dict) -> dict[str, str]:
    """The kind of every printed cell of an edit, old or new: missed, changed, predicted
    or not-reached."""
    changed = {item["cell"] for item in (diff.get("changed") or {}).get("cells") or []}
    missed = set((diff.get("not_predicted") or {}).get("cells") or [])
    predicted = set((diff.get("predicted") or {}).get("cells") or [])
    found = {}
    for grids in view["outputs"].values():
        for grid in (grids.get("before"), grids.get("after")):
            for row in (grid or {}).get("rows") or []:
                for cell in row["cells"]:
                    name = cell["id"]
                    found[name] = ("missed" if name in missed else "changed" if name in changed
                                   else "predicted" if name in predicted else "not-reached")
    return found


def moved_labels(diff: dict) -> dict[str, str]:
    """The changed cells at whose place another row or column stood before the edit: cell
    ID -> the labels before that differ. A cell ID is a place (`rebuild.cell_changes`), so
    after an edit that changes the rows of a table the text before a cell is another
    row's, and the page must say whose."""
    found = {}
    for item in (diff.get("changed") or {}).get("cells") or []:
        was = [str(item[f"{part}_before"]) for part in ("row", "column")
               if f"{part}_before" in item and item[f"{part}_before"] != item[part]]
        if was:
            found[item["cell"]] = " | ".join(was)
    return found


def _grid(number: int, output: str, grid: dict, other: dict | None, kinds: dict[str, str],
          after: bool, moved: dict[str, str] | None = None) -> list[str]:
    """One grid as a table, every cell with its kind. `other` is the grid of the other
    side: a changed cell shows its text there struck through (drawn on the grid after),
    with the labels that stood at its place before where they differ (`moved`)."""
    texts = {cell["id"]: cell.get("text") for row in (other or {}).get("rows") or []
             for cell in row["cells"]}
    said = ['<table class="grid"><thead><tr><th></th>'
            + "".join(f"<th>{_e(column['label'])}</th>" for column in grid["columns"])
            + "</tr></thead><tbody>"]
    side = "a" if after else "b"
    for row in grid["rows"]:
        cells = []
        by_column = {cell["column"]: cell for cell in row["cells"]}
        for column in grid["columns"]:
            cell = by_column.get(column["id"])
            if cell is None:
                cells.append("<td></td>")
                continue
            kind = kinds[cell["id"]]
            text = _e(cell.get("text"))
            if kind in ("changed", "missed") and after:
                old = texts.get(cell["id"])
                was = (moved or {}).get(cell["id"])
                body = (f'<span class="before">{_e(old)}</span> ' if old is not None else
                        '<span class="before">(no cell)</span> ') + (
                    f'<span class="was">(before: {_e(was)})</span> ' if was else "") + (
                    f'<span class="after">{text}</span>')
            else:
                body = text
            cells.append(f'<td class="{kind}" id="e{number}{side}-{_anchor(cell["id"])}" '
                         f'data-key="{_e(cell["id"])}">{body}</td>')
        said.append(f'<tr><th class="stub">{_e(row["label"])}</th>' + "".join(cells) + "</tr>")
    said.append("</tbody></table>")
    return said


def _parts(before: dict | None, after: dict | None) -> list[str]:
    """The titles, column labels, row labels and footnotes that differ, in words. The stamp
    of unconfirmed decisions is no footnote of the table (ADR-030, decision 1)."""
    from specfirst.compile import unconfirmed

    said = []
    for part, name in (("titles", "titles"), ("footnotes", "footnotes")):
        a, b = (before or {}).get(part) or [], (after or {}).get(part) or []
        if part == "footnotes":
            a, b = unconfirmed.without_stamp(a), unconfirmed.without_stamp(b)
        if a != b and before is not None and after is not None:
            said.append(f"<p>The {name} differ: before {_e(json.dumps(a))}, after "
                        f"{_e(json.dumps(b))}.</p>")
    return said


PLACES = ("<p>The rows or columns of this table differ after the edit. A cell is a place "
          "(the number of its row and of its column), so the text before a changed cell is "
          "that of the row or column that stood at its place: the cell names it "
          "(before: its label).</p>")


def _output(number: int, output: str, grids: dict, kinds: dict[str, str],
            parts: list[str], moved: dict[str, str] | None = None,
            places: str = "") -> list[str]:
    before, after = grids.get("before"), grids.get("after")
    ids = {cell["id"] for grid in (before, after) for row in (grid or {}).get("rows") or []
           for cell in row["cells"]}
    tally = {kind: sum(1 for name in ids if kinds[name] == kind) for kind in KINDS}
    head = (f"<code>{_e(output)}</code>: " + "; ".join(
        f"{tally[kind]} {WORDS[kind]}" + (_e(places) if kind == "changed" else "")
        for kind in KINDS if tally[kind] or kind != "missed"))
    if parts:
        head += "; other parts that differ: " + ", ".join(parts)
    said = []
    reached = any(tally[kind] for kind in ("changed", "predicted", "missed")) or parts
    if after is None:
        table = ["<p>The output is not built after the edit: every cell goes.</p>",
                 *_grid(number, output, before, None, kinds, after=False)]
    else:
        table = _grid(number, output, after, before if before is not None else (
            after if grids.get("same") else None), kinds, after=True, moved=moved)
        if any(name in (moved or {}) for name in ids):
            table = [PLACES, *table]
        if before is not None:
            new_ids = {cell["id"] for row in after["rows"] for cell in row["cells"]}
            gone = [cell for row in before["rows"] for cell in row["cells"]
                    if cell["id"] not in new_ids]
            if gone or [r["label"] for r in before["rows"]] != [r["label"] for r in after[
                    "rows"]] or [c["label"] for c in before["columns"]] != [
                        c["label"] for c in after["columns"]]:
                table += ["<details><summary>The table before the edit (its rows or columns "
                          "differ; a cell is named by its place)</summary>",
                          *_grid(number, output, before, None, kinds, after=False),
                          "</details>"]
        table += _parts(before, after)
    if reached:
        said += [f"<h3>{head}</h3>", *table]
    else:
        said += [f"<details><summary>{head}</summary>", *table, "</details>"]
    return said


def _was(item: dict, part: str) -> str:
    before = item.get(f"{part}_before")
    return "" if before is None or before == item[part] else (
        f' <span class="was">(before: {_e(before)})</span>')


def _trace(number: int, diff: dict) -> list[str]:
    cells = (diff.get("changed") or {}).get("cells") or []
    if not cells:
        return []
    said = [f"<details><summary>Every changed cell with its trace ({len(cells)})</summary>",
            '<table class="sheet"><thead><tr><th>Output</th><th>Row</th><th>Column</th>'
            "<th>Before</th><th>After</th><th>Analyses</th><th>From the changed element"
            "</th></tr></thead><tbody>"]
    for item in cells:
        paths = "<br>".join(" &lt;- ".join(f"<code>{_e(step)}</code>" for step in path)
                            for path in (item.get("columns") or {}).values())
        said.append(
            f"<tr><td><code>{_e(item['output'])}</code></td>"
            f"<td>{_e(item['row'])}{_was(item, 'row')}</td>"
            f"<td>{_e(item['column'])}{_was(item, 'column')}</td><td>{_e(item['before'])}</td>"
            f"<td>{_e(item['after'])}</td>"
            f"<td>{', '.join(f'<code>{_e(a)}</code>' for a in item.get('analyses') or [])}"
            f"</td><td>{paths or 'the analysis or the layout itself'}</td></tr>")
    said += ["</tbody></table>", "</details>"]
    return said


def change_section(entry: dict, diff: dict | None, view: dict | None) -> list[str]:
    number = entry["n"]
    said = [f'<section class="edit" id="edit-{number}">',
            f"<h2>Edit {number}: <code>{_e(entry['id'])}</code> "
            f"(<code>{_e(entry['unit'])}</code>)</h2>",
            f"<p>Reason: {_e(entry['reason'])}</p>",
            f"<p>Logged {_e(entry.get('time'))}"
            + (f" by {_e(entry['by'])}" if entry.get("by") else "") + ".</p>"]
    if entry["kind"] == "custom":
        said += [f"<p>{_kind('custom', 'custom')} No catalog alternative fits: "
                 f"{_e(entry['why'])}</p>",
                 f"<p>Statement: {_e(entry['statement'])}</p>",
                 f"<p>Value asked for: <code>{_value(entry.get('value'))}</code></p>",
                 f"<p>Flagged and not built: the chain builds catalog decisions only. "
                 f"Proposal filed: <code>{_e(entry['proposal'])}</code>"
                 + (f"; fragment kept: <code>{_e(entry['fragment'])}</code>"
                    if entry.get("fragment") else "") + ". No cell changes.</p>", "</section>"]
        return said
    said += [f"<p>Old: {_e(entry['old_statement'])}<br>New: {_e(entry['new_statement'])}</p>"]
    if diff is None or view is None:
        said += ["<p>The diff of this edit is not in the folder.</p>", "</section>"]
        return said
    predicted, surplus = diff["predicted"], diff["surplus"]
    referee = ("the full build of the edited vector, which the rebuild equals byte for byte"
               if diff.get("referee") == "full" and not diff.get("full") else
               "the full build of the edited vector, which the rebuild does NOT equal"
               if diff.get("referee") == "full" else
               "the rebuild itself (no full build was made: a miss in what the rebuild kept "
               "from the old build would not be seen)")
    from specfirst.edit import rebuild

    cells = surplus["cells"]
    said.append(
        f"<p>Every observed change predicted: <b>{'yes' if entry.get('sound') else 'NO'}</b>"
        f", observed by {referee}. Cells: {cells['changed']} changed"
        f"{_e(rebuild.places_text(rebuild.place_counts(diff)))}, {cells['predicted']} "
        f"predicted, {cells['surplus']} predicted and unchanged. Results: "
        f"{surplus['results']['changed']} changed of {surplus['results']['predicted']} "
        f"predicted. ADaM columns: {surplus['columns']['changed']} changed of "
        f"{surplus['columns']['predicted']} reached.</p>")
    rerun = predicted.get("rerun") or {}
    said.append("<p>Run again: " + ", ".join(
        f"{kind} {done} of {whole}" for kind, (done, whole) in rerun.items())
        + f" (ADaM {', '.join(predicted['datasets']) or 'none'}).</p>")
    for problem in entry.get("problems") or []:
        said.append(f"<p>{_kind('missed', 'problem')} {_e(problem)}</p>")
    columns = (diff.get("changed") or {}).get("columns") or {}
    if columns:
        said.append("<p>ADaM cells changed: " + ", ".join(
            f"<code>{_e(name[len('adam:'):])}</code> {found['cells']}"
            for name, found in columns.items()) + ".</p>")
    kinds = cell_kinds(diff, view)
    moved = moved_labels(diff)
    parts = (diff.get("changed") or {}).get("outputs") or {}
    changed = (diff.get("changed") or {}).get("cells") or []
    for output, grids in view["outputs"].items():
        places = rebuild.places_text(rebuild.place_counts({"changed": {"cells": [
            item for item in changed if item["output"] == output]}}))
        said += _output(number, output, grids, kinds, parts.get(output) or [], moved, places)
    for output, why in (view.get("not_produced") or {}).items():
        said.append(f"<p>Not produced after the edit: <code>{_e(output)}</code>: {_e(why)}</p>")
    said += _trace(number, diff)
    said.append("</section>")
    return said


# ---- the page ---------------------------------------------------------------------------


def _load(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="ascii")) if path.is_file() else None


def _files(folder: Path, entry: dict) -> tuple[dict | None, dict | None]:
    """The diff and the grids of a logged edit: the files its line names (the folder
    check holds that they are the files of its number)."""
    from specfirst.edit import loop

    stem = f"{loop.CHANGES}/{entry['n']:04d}"
    return (_load(folder / str(entry.get("diff") or f"{stem}.json")),
            _load(folder / str(entry.get("view") or f"{stem}.view.json")))


def render(folder: Path) -> str:
    """The page of an edit folder, from its files alone."""
    from specfirst.edit import loop

    view = _load(folder / loop.DECISIONS_VIEW)
    if view is None:
        raise FileNotFoundError(f"{folder / loop.DECISIONS_VIEW}: run `specfirst edit` first")
    entries = loop.read_log(folder)
    title = f"Edit loop: {view['study']}"
    said = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
            f"<title>{_e(title)}</title>", f"<style>{STYLE}</style></head><body>",
            f"<h1>{_e(title)}</h1>",
            '<p><a href="#decisions">Decisions</a> | <a href="#changes">Changes</a> '
            f"({len(entries)} edits)</p>",
            "<ul>" + "".join(f"<li>{_kind(kind, kind.replace('-', ' '))} {_e(text)}</li>"
                             for kind, text in LEGEND) + "</ul>"]
    said += decisions_section(view)
    said += ['<section id="changes">', "<h2>Changes</h2>"]
    if not entries:
        said.append("<p>No edit is logged.</p>")
    said.append("<ul>" + "".join(
        f'<li><a href="#edit-{entry["n"]}">Edit {entry["n"]}</a>: <code>{_e(entry["id"])}'
        f"</code> ({_e(entry['kind'])}): {_e(entry['reason'])}</li>" for entry in entries)
        + "</ul>")
    said.append("</section>")
    for entry in reversed(entries):
        said += change_section(entry, *_files(folder, entry))
    said += ["</body></html>"]
    return "\n".join(said) + "\n"


_CELL = re.compile(r'<td class="([a-z-]+)" id="e(\d+)([ab])-[^"]*" data-key="([^"]*)">')
_TD = re.compile(r'<td class="([a-z-]+)" id="e(\d+)([ab])-[^"]*" data-key="([^"]*)">(.*?)</td>')
_SPAN = re.compile(r'<span class="(before|was|after)">(.*?)</span>')


def drawn(text: str) -> dict[int, dict[str, str]]:
    """What a page draws: edit number -> cell ID -> kind. A cell drawn on the table after
    and on the table before counts by the table after."""
    from html import unescape

    found: dict[int, dict[str, str]] = {}
    for kind, number, side, key in _CELL.findall(text):
        cells = found.setdefault(int(number), {})
        name = unescape(key)
        if side == "a" or name not in cells:
            cells[name] = kind
    return found


def problems(folder: Path, text: str | None = None) -> list[str]:
    """Why the page of a folder is not the page of its files: the checks of the review
    page (no script, nothing loaded, every link to an anchor of the page, a citation drawn
    judged), every logged edit with its section, every decision of the vector with its
    row, and every printed cell of every catalog edit drawn with the kind its diff gives
    it: changed, predicted, not reached, or missed."""
    from specfirst.edit import loop

    if text is None:
        path = folder / loop.PAGE
        if not path.is_file():
            return [f"{loop.PAGE}: not written"]
        text = path.read_text(encoding="ascii")
    found = page_check.page_problems(text)
    view = _load(folder / loop.DECISIONS_VIEW) or {"decisions": [], "custom": []}
    rows = set(re.findall(r'<tr class="decision" id="[^"]*" data-key="([^"]*)">', text))
    for item in [*view["decisions"], *view["custom"]]:
        key = escape(f"{item['id']}/{item['unit']}", quote=True)
        if key not in rows:
            found.append(f"the decision {item['id']} ({item['unit']}) has no row")
    cells = drawn(text)
    for entry in loop.read_log(folder):
        number = entry["n"]
        if f'<section class="edit" id="edit-{number}">' not in text:
            found.append(f"edit {number} has no section")
        if entry["kind"] != "catalog":
            continue
        diff, view_ = _files(folder, entry)
        if diff is None or view_ is None:
            found.append(f"edit {number}: its diff or its grids are not in the folder")
            continue
        wanted = cell_kinds(diff, view_)
        got = cells.get(number, {})
        for name in sorted(set(wanted) | set(got)):
            if wanted.get(name) != got.get(name):
                found.append(f"edit {number}: the cell {name} is drawn "
                             f"{got.get(name) or 'nowhere'}, and is "
                             f"{wanted.get(name) or 'in no grid'}")
                break
        changed = {item["cell"] for item in (diff.get("changed") or {}).get("cells") or []}
        if changed - set(wanted):
            found.append(f"edit {number}: {len(changed - set(wanted))} changed cells of the "
                         "diff are in no grid of the page")
        found += printed_problems(text, number, diff, view_)
    return found


def printed_problems(text: str, number: int, diff: dict, view: dict) -> list[str]:
    """What the cells of an edit print, against its grids: a cell of the table after
    prints its text after; a changed (or missed) cell prints its text before struck
    through, the labels that stood at its place before where they differ, and its text
    after; a cell of the table before prints its text before. The first cell that does
    not is named."""
    before, after = {}, {}
    for grids in view["outputs"].values():
        was = grids.get("before") if grids.get("before") is not None else (
            grids.get("after") if grids.get("same") else None)
        for found, grid in ((before, was), (after, grids.get("after"))):
            for row in (grid or {}).get("rows") or []:
                for cell in row["cells"]:
                    found[cell["id"]] = cell.get("text")
    from html import unescape

    moved = moved_labels(diff)
    for kind, drawn_number, side, key, body in _TD.findall(text):
        if int(drawn_number) != number:
            continue
        name = unescape(key)
        if side == "b":
            want = _e(before.get(name))
        elif kind in ("changed", "missed"):
            want = (f'<span class="before">{_e(before[name])}</span> '
                    if before.get(name) is not None
                    else '<span class="before">(no cell)</span> ') + (
                f'<span class="was">(before: {_e(moved[name])})</span> '
                if name in moved else "") + f'<span class="after">{_e(after.get(name))}</span>'
        else:
            want = _e(after.get(name))
        known = name in (before if side == "b" else after)
        if body != want or not known:
            return [f"edit {number}: the cell {name} prints {unescape(body)!r}, and its grids "
                    f"say {unescape(want) if known else 'it is not there'!r}"]
    return []


def write(folder: Path) -> list[str]:
    """Write index.html of an edit folder; what is wrong with it."""
    from specfirst.edit import loop

    text = render(folder)
    (folder / loop.PAGE).write_text(text, encoding="ascii", errors="xmlcharrefreplace",
                                    newline="\n")
    return problems(folder)
