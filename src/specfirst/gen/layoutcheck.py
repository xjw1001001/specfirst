"""The layout templates of version 3 against the grids of layout draft 0 (ADR-024, decision 4).

The house layout templates of `open-default@3` are written in layout spec v0
(`specfirst.machine.layout`, ADR-003 and its amendment of std-2c), so that
`specfirst.machine.grid` builds the grids of a generated kit from them. The
check: on every kit of the gate gen-2a's seed, the grid of the AE summary
(the one output a generated kit builds) that the v0 template gives equals the
grid the kit holds, built by `specfirst.gen.display` from the draft 0
template of `open-default@2`, cell by cell: text and ARD rows, row labels and
sections, columns, titles and footnotes; and the mock shells too.

How. The kit's decision records (catalog@2) are moved to catalog@3 with
`specfirst.compile.migration` and compiled with the pair (catalog@3,
open-default@3); the base vector of the pair stands for a decision the kit
does not have. The v0 layout of the AE summary is built with the kit's own
reporting event (its groupings resolved by specfirst.gen.gold) and its ARD:
the IDs of analyses, operations and groups are those of both versions.

The check fails on planted defects (rule R5): a cell of a kit's grid with
another text, and the v0 layout with brackets about its percentages, are
each reported.
"""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from specfirst.compile import checks, compiler, migration, unconfirmed
from specfirst.compile import house as houses
from specfirst.gen import gate2, kits, scopes
from specfirst.machine import ars, grid, layout, results
from specfirst.machine.canonical import read_jsonl

Out = Callable[[str], None]
PAIR = ("catalog@3", "open-default@3")
# The pair the kits are built on: version 2, as at gen-2a, though the default pair is
# version 3 from std-2c2 (a build of its own process takes it as its default).
KIT_PAIR = ("catalog@2", "open-default@2")
UNIT = "tfl-ae-summary"
OUTPUT = "Out_AESUM"
REFERENCE = "../house"


def records_v3(kit_dir: Path, catalog, house) -> tuple[list[dict], list[str]]:
    """The kit's decisions in catalog@3, and what migration did not carry."""
    said, kept = [], {}
    for record in kits.read_decisions(kit_dir):
        moved, what = migration.migrate(record, catalog)
        if moved is None:
            said.append(f"{record['id']}@{record['unit']}: {what}")
            continue
        kept[(moved["id"], moved["unit"])] = moved
    vector = [kept.pop((record["id"], record["unit"]), record)
              for record in checks.base_vector(catalog, house)]
    return vector, said + [f"{key[0]}@{key[1]}: not a question of catalog@3"
                           for key in sorted(kept)]


def compare(theirs: dict, ours: dict) -> list[str]:
    """The differences of two grids: their parts, rows and cells. The stamp of unconfirmed
    decisions, the last footnote of a kit's gold grid over catalog@4 (BACKLOG
    i35.generator-stamp), is left out: a grid rebuilt here has none."""
    def part(made: dict, key: str) -> object:
        return unconfirmed.without_stamp(made.get(key)) if key == "footnotes" else made.get(key)

    found = [f"{key}: {theirs.get(key)!r} | {ours.get(key)!r}"
             for key in ("schema", "output_id", "titles", "footnotes", "columns")
             if part(theirs, key) != part(ours, key)]
    their_rows, our_rows = theirs.get("rows") or [], ours.get("rows") or []
    if len(their_rows) != len(our_rows):
        found.append(f"rows: {len(their_rows)} | {len(our_rows)}")
    for one, other in zip(their_rows, our_rows, strict=False):
        found += [f"{one.get('id')}.{key}: {one.get(key)!r} | {other.get(key)!r}"
                  for key in ("id", "label", "section", "indent") if one.get(key) != other.get(key)]
        if len(one.get("cells") or []) != len(other.get("cells") or []):
            found.append(f"{one.get('id')}: {len(one.get('cells') or [])} cells | "
                         f"{len(other.get('cells') or [])}")
        for cell, mine in zip(one.get("cells") or [], other.get("cells") or [], strict=False):
            if cell != mine:
                found.append(f"{cell.get('id')}: {cell.get('text')!r} {cell.get('ard')} | "
                             f"{mine.get('text')!r} {mine.get('ard')}")
    return found


class Kit:
    """One kit: its v0 layout of the AE summary, its event, ARD and grids."""

    def __init__(self, root: Path, kit_dir: Path, catalog, house):
        vector, self.said = records_v3(kit_dir, catalog, house)
        compiled = compiler.compile_decisions(catalog, house, vector, REFERENCE,
                                              allow_proposed=True)
        if UNIT not in compiled.layouts:
            raise layout.LayoutError(f"{kit_dir.name}: the compile has no layout of {UNIT}")
        self.data = compiled.layouts[UNIT]
        self.event = ars.index(json.loads(
            (kit_dir / "gold/ars/reporting-event.json").read_text(encoding="utf-8")))
        self.rows = results.by_id(read_jsonl(kit_dir / "gold/ard/reporting-event.jsonl"))
        self.grid = json.loads((kit_dir / f"gold/grid/{OUTPUT}.json").read_text(encoding="utf-8"))
        self.shell = json.loads(
            (kit_dir / f"gold/grid/{OUTPUT}.shell.json").read_text(encoding="utf-8"))

    def differences(self, data: dict | None = None, theirs: dict | None = None) -> list[str]:
        parsed = layout.parse(data or self.data, UNIT)
        found = [f"layout: {problem}" for problem in layout.problems(parsed, self.event)]
        if found:
            return found
        return (compare(theirs or self.grid, grid.build(self.event, parsed, self.rows))
                + [f"shell {line}" for line in
                   compare(self.shell, grid.shell(self.event, parsed))])

    def keys(self) -> str:
        """Which keys of the v0 layout the kit exercises (the review of std-2c1, F8): the
        total column, the cell of a count of zero (the cells it shows), the rounding rule
        and the decimals of the percentages."""
        data = self.data
        block = next((row for row in data["rows"] if row.get("kind") == "analyses"), {})
        pattern = str(((block.get("parts") or {}).get("pct") or {}).get("pattern") or "")
        decimals = len(pattern.strip("()").partition(".")[2])
        made = grid.build(self.event, layout.parse(data, UNIT), self.rows)
        zero = sum(1 for row in made["rows"] if row.get("section") != layout.HEADER_SECTION
                   for cell in row["cells"] if len(cell["ard"]) == 1)
        return (f"total column {'yes' if data['columns'].get('total') else 'no'}; "
                + (f"zero cell {zero} shown" if block.get("zero") else "no zero cell")
                + f"; rounding {data.get('rounding')}; percent decimals {decimals}")


def write_kits(root: Path, folder: Path, numbers: list[int]) -> list[str]:
    """The first build of the gate gen-2a's kits, each by a process of its own, on the
    pair of version 2 (`KIT_PAIR`)."""
    def run(number: int) -> str:
        try:
            kits.generate_apart(root, kits.kit_seed(gate2.SEED, number),
                                gate2.kit_folder(folder, number), kits.split_of(number),
                                number=number, hash_seed="1", zone=None, pair=KIT_PAIR)
        except kits.KitError as error:
            return f"kit {number}: {error}"
        return ""

    with ThreadPoolExecutor(max_workers=gate2.MAX_WORKERS) as pool:
        return [problem for problem in pool.map(run, numbers) if problem]


def m1_refusal(kit_dir: Path, number: int) -> str | None:
    """Why a kit in the folder of the check is not checked, or None (base, 2026-12-11).

    The check reads one output, the AE summary, of kits of the slice built on version 2
    (`KIT_PAIR`). A kit of the scope m1 is built on version 3 with four outputs; checked
    here it would pass or fail on one output of four, so it is refused. The gate gen-2c
    checks the grids of the kits of m1.
    """
    if (kits.read_manifest(kit_dir) or {}).get("scope") != scopes.M1:
        return None
    return (f"kit {number}: a kit of the scope {scopes.M1}, not checked: this check compares "
            f"the {UNIT} of kits of the slice built on {' and '.join(KIT_PAIR)} with its "
            f"layout v0; the gate gen-2c checks the grids of the kits of m1")


def check(root: Path, out: Out, folder: Path | None = None,
          numbers: range = range(1, gate2.COUNT + 1)) -> bool:
    """Decision 4 of ADR-024 on the kits of the gate gen-2a, and its planted defects; a kit
    of the scope m1 in `folder` is refused (`m1_refusal`)."""
    scratch = folder is None
    folder = folder or Path(tempfile.mkdtemp(prefix="specfirst-std2c-layout-"))
    try:
        missing = [n for n in numbers if not (gate2.kit_folder(folder, n) / "kit.yaml").is_file()]
        failed = write_kits(root, folder, missing) if missing else []
        for problem in failed:
            out(problem)
        refused = [line for number in numbers
                   if (line := m1_refusal(gate2.kit_folder(folder, number), number))]
        if refused:
            for line in refused:
                out(line)
            return False
        catalog, house = houses.load_pair(root, *PAIR)
        cells = differing = 0
        first: Kit | None = None
        for number in numbers:
            kit = Kit(root, gate2.kit_folder(folder, number), catalog, house)
            first = first or kit
            found = kit.differences()
            count = sum(len(row["cells"]) for row in kit.grid["rows"])
            cells += count
            differing += len(found)
            out(f"kit {number}: {len(kit.grid['rows'])} rows, {count} cells, "
                f"{len(kit.grid['columns'])} columns; {len(found)} differences of the grid "
                f"and the shell; migration: {'; '.join(kit.said) or 'every record kept'}")
            out(f"    keys: {kit.keys()}")
            for line in found[:20]:
                out("    " + line)
        out(f"layout v0 against draft 0: {cells} cells of {len(numbers)} kits, "
            f"{differing} differences")
        planted = _planted(first, out) if first is not None else False
        return not failed and differing == 0 and planted
    finally:
        if scratch:
            shutil.rmtree(folder, ignore_errors=True)


def _planted(kit: Kit, out: Out) -> bool:
    """R5: another text in a cell of the kit's grid; brackets about the percentages."""
    theirs = copy.deepcopy(kit.grid)
    theirs["rows"][-1]["cells"][0]["text"] += "*"
    text = bool(kit.differences(theirs=theirs))
    data = copy.deepcopy(kit.data)
    for block in data["rows"]:
        part = (block.get("parts") or {}).get("pct")
        if part:
            part["pattern"] = "[" + part["pattern"][1:-1] + "]"
    pattern = bool(kit.differences(data))
    for name, seen in (("a cell of the kit's grid with another text", text),
                       ("brackets about the percentages of the layout", pattern)):
        out(f"planted: {name}: {'reported' if seen else 'NOT reported'}")
    return text and pattern
