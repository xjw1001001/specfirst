"""The scripted edit on the CSR tables (PLAN.md section 13.4, std-3; ADR-028, the amendment
of catalog4): the end of the treatment-emergent window on the pilot's own build.

The edit loop builds compiled vectors only (ADR-026, decision 1). This script takes the build
that is held to the CSR, Pilot 7's specifications and the kit's own, and splices the fragment
of `ae.teae.end` into it as a child spec, as the check by result does (ADR-025). The value the
kit records, which must change no cell of ADaM, is the build before the edit; another number
of days is the build after it, with the datasets that read no changed one given. On both the
analyses of csr-real-4b are run and its grids built. What the graph says the edit reaches
(`machine.build.kit_cells`, from the columns whose definition changed) is held against the
cells that changed, over both builds: a cell ID is a position, so when a row goes every cell
below it changes, and the results that changed are counted apart. It prints counts (rule 4).

It ends with 1 when a changed cell or column was not predicted, when the recorded value
changes ADaM, when no window changes a cell of these tables (the run then shows nothing), when
the planted defect, a prediction without TRTEMFL, is not found, and, with --build, when the
grids before the edit are not those of that finished build of the kit.

Under WSL, three and a half minutes; it writes to a temporary folder only:
    python scripts/csr_edit.py [--days 30 7] [--build build/kits/cdiscpilot01]
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from specfirst import kit as kits
from specfirst.compile import house as houses
from specfirst.edit import rebuild
from specfirst.machine import ard, build, byresult, decisions, graph, runner
from specfirst.machine import separation as sep
from specfirst.machine.canonical import write_parquet
from specfirst.paths import repo_root

KIT, RESULTS = "cdiscpilot01", "csr-real-4b"
KEY, RULE = ("ae.teae.end", "mod-ae-emergence"), "last_dose_plus_days"
FLAG = "adam:ADAE.TRTEMFL"


@dataclass
class Side:
    """The build before or after the edit: its grids, its graph, its output columns."""
    displays: list[graph.Display]
    trace: graph.Graph
    columns: dict[str, set[str]]

    @property
    def grids(self) -> dict[str, dict]:
        return {display.grid["output_id"]: display.grid for display in self.displays}


def side(root: Path, kit: kits.Kit, folder: Path, plans: list) -> Side:
    """The grids of the result set on these datasets, by the steps of `specfirst build`."""
    spec = next(result for result in kit.results if result.id == RESULTS)
    for plan in plans:
        write_parquet(folder / build.ADAM / f"{plan.name.lower()}.parquet", plan.table)
    inputs = build.result_inputs(root, folder, spec)
    rows = ard.run(inputs.event, inputs.registry, inputs.binding, inputs.tables, spec.subject_key)
    displays: list[graph.Display] = []
    build.build_displays(root, folder, spec, inputs.event, rows, displays, lambda _line: None)
    return Side(displays, graph.build_graph(kit, folder, plans),
                {plan.name: set(plan.columns) for plan in plans})


def changed_columns(old: graph.Graph, new: graph.Graph) -> set[str]:
    """The ADaM columns whose definition, with all it passes through, is not the same."""
    one, two = ({node["id"]: node["hash"] for node in trace.nodes
                 if node["id"].startswith("adam:")} for trace in (old, new))
    return {name for name in one.keys() | two.keys() if one.get(name) != two.get(name)}


def predict(old: Side, new: Side, elements: set[str], without: str = ""
            ) -> tuple[set[str], set[str]]:
    """The columns and the printed cells the graph of either build reaches from `elements`;
    `without`: the planted defect, a graph that lacks this column. A cell that shows no
    result has no path of its own: it comes and goes with its row."""
    columns = {name: old.columns.get(name, set()) | new.columns.get(name, set())
               for name in old.columns.keys() | new.columns.keys()}
    edges = [edge for edge in [*old.trace.edges, *new.trace.edges]
             if edge["type"] == "derives_from" and without not in (edge["from"], edge["to"])]
    elements = elements - {without}
    cells = (build.kit_cells(old.displays, columns, edges, elements)
             | build.kit_cells(new.displays, columns, edges, elements))
    for grid in [*old.grids.values(), *new.grids.values()]:
        for row in grid["rows"]:
            if any(cell["id"] in cells for cell in row["cells"]):
                cells |= {cell["id"] for cell in row["cells"] if not cell["ard"]}
    return set(rebuild.reach_columns(elements, columns, edges, [])), cells


def judge(old: dict[str, dict], new: dict[str, dict], predicted: set[str]) -> list[dict]:
    """Per output: the cells predicted, those that changed, the results that changed."""
    changes = rebuild.cell_changes(old, new)[0]
    found = []
    for output in sorted(old):
        rows = [grid[output]["rows"] for grid in (old, new)]
        reach = {cell["id"] for row in [*rows[0], *rows[1]] for cell in row["cells"]} & predicted
        moved = {item["cell"] for item in changes if item["output"] == output}
        one, two = ({tuple(cell["ard"]): cell["text"] for row in side for cell in row["cells"]
                     if cell["ard"]} for side in rows)
        found.append({"output": output, "rows": [len(rows[0]), len(rows[1])],
                      "predicted": len(reach), "changed": len(moved),
                      "results": sum(one.get(k) != two.get(k) for k in one.keys() | two.keys()),
                      "surplus": len(reach - moved), "missed": len(moved - reach)})
    return found


def window(root: Path, kit: kits.Kit, ref: byresult.Reference, days: int | None) -> dict:
    """The child specs with the window's end at `days` days, or as the kit records it (None)."""
    catalog, house = houses.load_pair(root, *kit.standard)
    sockets = byresult.with_house(byresult.load_sockets(root, kit), house, ref.sdtm_columns)
    vector = [record for name in kit.decisions
              for record in decisions.load(root / "kits" / kit.id / name)]
    mine = {(r["id"], r["unit"]): r for r in byresult.module_records(vector)}
    made = [byresult.decision_of(catalog, record) for record in mine.values()]
    checked = [d for d in made if d.adam and d.key[0] not in sockets.aside()]
    group = next(g for g in byresult.groups(checked, sockets) if KEY in [d.key for d in g])
    edited = byresult.decision_of(catalog, mine[KEY],
                                  None if days is None else {"rule": RULE, "days": days})
    return byresult.child_specs([edited if d.key == KEY else d for d in group], sockets, ref,
                                house)


def after(ref: byresult.Reference, first: list, own: list, children: dict) -> tuple[list, dict]:
    """The plans with these child specs, and the cells of ADaM they change, by dataset."""
    outcome = byresult.spliced(children, ref)
    if outcome.level == byresult.FAILS:
        raise SystemExit(f"csr edit: the edited specifications do not build: {outcome.failure}")
    stale = set(children)
    for plan in [*first, *own]:
        if any(source.layer == "adam" and source.dataset in stale for source in plan.inputs):
            stale.add(plan.name)
    if stale & {plan.name for plan in own}:
        raise SystemExit("csr edit: the kit's own project reads a changed dataset: not built here")
    given = {plan.name: plan.table for plan in first if plan.name not in stale}
    project = str(Path(ref.project).parent / byresult.PROJECT)
    return [*runner.run_project(ref.folder, project, ref.sdtm, given=given), *own], outcome.changed


def run(root: Path, windows: list[int], built: Path | None, work: Path, out=print) -> list[str]:
    """The edit at every number of days; the problems found."""
    kit = kits.load_kit(root, KIT)
    ref = byresult.reference(root, kit, work / "kit")
    first = [ref.plans[name] for name in ref.order]
    own = build.run_own_project(kit, ref.folder, first)
    plans, changed = after(ref, first, own, window(root, kit, ref, None))
    old = side(root, kit, ref.folder, plans)
    problems = ["the recorded value changes a cell of ADaM"] if changed else []
    if built is not None:
        same = [sep.printed(grid) == sep.printed(json.loads(
            (built / build.GRID / f"{output}.json").read_text("utf-8")))
            for output, grid in old.grids.items()]
        out(f"before the edit: {sum(same)} of {len(same)} grids are those of the finished build")
        problems += [] if all(same) else ["a grid before the edit is not the finished build's"]
    total = 0
    for days in windows:
        plans, changed = after(ref, first, own, window(root, kit, ref, days))
        new = side(root, kit, ref.folder, plans)
        elements = changed_columns(old.trace, new.trace)
        reached, cells = predict(old, new, elements)
        counts = {f"{dataset}.{name}": count for dataset, names in sorted(changed.items())
                  for name, count in sorted(names.items())}
        out(f"{KEY[0]}, {days} days: defined anew {', '.join(sorted(elements))}; {len(reached)} "
            "columns reached; cells of ADaM changed: "
            + (", ".join(f"{name} {count}" for name, count in counts.items()) or "none"))
        found = judge(old.grids, new.grids, cells)
        for item in found:
            out("  {output}: rows {rows[0]} and {rows[1]}, results changed {results}; cells: "
                "predicted {predicted}, changed {changed}, predicted and unchanged {surplus}, "
                "changed and NOT predicted {missed}".format(**item))
        lost = [name for name in counts if f"adam:{name}" not in reached]
        missed = sum(item["missed"] for item in found)
        if lost or missed:
            problems.append(f"{days} days: not predicted: {missed} cells; columns: {lost}")
        moved = sum(item["changed"] for item in found)
        total += moved
        if moved:
            _, cells = predict(old, new, elements, without=FLAG)
            planted = sum(item["missed"] for item in judge(old.grids, new.grids, cells))
            out(f"  planted, the graph without {FLAG}: {planted} changed and NOT predicted")
            problems += [] if planted else [f"{days} days: the planted defect is not found"]
    return problems + ([] if total else ["no window changes a cell: the run shows nothing"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--days", type=int, nargs="+", default=[30, 7])
    parser.add_argument("--build", type=Path)
    given = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="specfirst-csr-edit-") as work:
        problems = run(repo_root(), given.days, given.build, Path(work))
    print(*[f"problem: {problem}" for problem in problems], f"csr edit: {len(problems)} problems",
          sep="\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
