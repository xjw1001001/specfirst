"""import-1 (ADR-052): generated studies through `specfirst kit import` and on to a table.

Kits of three train seeds of this package, each written as a person's folder twice: its
SDTM as transport files and as Dataset-JSON, and its documents without their anchors, as
a person has them.

- G1-tables: the imported tables are those of the kit, from both formats, and the kits
  imported from both differ in nothing but the names, hashes and readers of the sources.
- G2-again: the same folder twice gives the same bytes.
- G3-table: `build KIT --decisions` with the gold decisions of the generator gives the
  results and the table that the generator's gold holds, with no model. The protocol of
  study a lists 20 mg before 10 mg and its decision asks for that order, which no SDTM
  states: every cell is the gold's, its columns stand in ascending dose, and the build warns.
- G4-refused: without --allow-proposed nothing is built; a draft without a dose stops the
  build with it too; no message holds a name of an arm.

- G5-compile: `compile --sdtm-columns` on the imported data compiles them.

These tests carry the marker `evidence` and are run by the gate import-1.
"""

from __future__ import annotations

import json
import re
import shutil

import import_files as made
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import yaml
from test_xpt import write_xpt

from specfirst import cli
from specfirst.gen import kits as genkits
from specfirst.importing import build, draft, folder
from specfirst.machine.canonical import read_jsonl

pytestmark = pytest.mark.evidence

ANCHOR = re.compile(r"^\[[^\]\s]+/p\d+\] ", re.MULTILINE)
SEEDS = ("import-1/train/a", "import-1/train/b", "import-1/train/c")


def columns_of(table) -> list[tuple]:
    kinds = {name: "num" if pa.types.is_floating(kind) or pa.types.is_integer(kind) else "char"
             for name, kind in zip(table.column_names, table.schema.types, strict=True)}
    return [(name, kinds[name], "", [
        (None if v is None else float(v)) if kinds[name] == "num" else (v or "")
        for v in table.column(name).to_pylist()]) for name in table.column_names]


@pytest.fixture(scope="module", params=SEEDS, ids=lambda seed: seed[-1])
def study(request, root, tmp_path_factory):
    """(generated kit, {format: imported kit}, folder of the sources)."""
    base = tmp_path_factory.mktemp("generated")
    genkits.generate(root, request.param, base / "gold", with_r=False)
    sources, kits = base / "sources", {}
    for name, write in (("xpt", write_xpt), ("json", made.write_dataset_json)):
        source = sources / name
        source.mkdir(parents=True)
        for path in sorted((base / "gold/inputs/data/sdtm").glob("*.parquet")):
            write(source / f"{path.stem}.{name}", path.stem.upper(),
                  columns_of(pq.read_table(path)))
        for path in sorted((base / "gold/inputs/docs").glob("*.md")):
            (source / path.name).write_text(ANCHOR.sub("", path.read_text(encoding="ascii")),
                                            encoding="ascii")
        kits[name] = base / name / "kit"
        kits[name].parent.mkdir()
        said: list[str] = []
        assert folder.run(root, source, kits[name], {}, said.append) == 0, said
    return base / "gold", kits, sources


def test_g1_the_tables_are_those_of_the_kit(study):
    gold, kits, _ = study
    names = sorted(path.name for path in (gold / "inputs/data/sdtm").glob("*.parquet"))
    for form, kit in kits.items():
        assert sorted(p.name for p in (kit / "inputs/data/sdtm").iterdir()) == names, form
        for name in names:
            given = columns_of(pq.read_table(gold / "inputs/data/sdtm" / name))
            assert columns_of(pq.read_table(kit / "inputs/data/sdtm" / name)) == given, name
    one, two = (genkits.read_manifest(kits[form]) for form in ("xpt", "json"))
    different = {path for path in one["files"] if one["files"][path] != two["files"][path]}
    assert different <= {"README.md"} and set(one["files"]) == set(two["files"])
    print(f"G1-tables: {len(names)} datasets equal, from both formats")


def test_g2_the_same_folder_twice_gives_the_same_bytes(root, study, tmp_path):
    _, kits, sources = study
    assert folder.run(root, sources / "xpt", tmp_path / "kit", {}, lambda line: None) == 0
    assert genkits.kit_hashes(tmp_path / "kit") == genkits.kit_hashes(kits["xpt"])


def test_g3_the_gold_decisions_give_the_gold_table(study, tmp_path, capsys):
    gold, kits, _ = study
    into = tmp_path / "built"
    assert cli.main(["build", str(kits["xpt"]), "--decisions",
                     str(gold / "gold/decisions.jsonl"), "--into", str(into),
                     "--allow-proposed"]) == 0, capsys.readouterr().out
    said = capsys.readouterr().out
    grids = sorted(path.name for path in (into / "grid").iterdir())
    assert grids and all((into / "pages" / name.replace(".json", ".html")).is_file()
                         for name in grids)
    decided = {r["id"]: r["value"] for r in read_jsonl(gold / "gold/decisions.jsonl")}
    asked = decided["tfl.columns.arms"]["rule"] == "protocol_order"
    assert ("warning: tfl.columns.arms" in said) == asked
    orders = set()
    for name in grids:
        one, two = (json.loads((place / name).read_text(encoding="ascii"))
                    for place in (into / "grid", gold / "gold/grid"))
        assert by_label(one) == by_label(two), name
        orders.add([c["label"] for c in one["columns"]] == [c["label"] for c in two["columns"]])
        assert one == two or orders == {False}, name
    if orders == {False}:
        assert asked
        print(f"G3-table: {', '.join(grids)}: the gold's cells, in ascending dose\n{said}")
        return
    ours = {row["id"]: row for row in read_jsonl(into / "ard/reporting-event.jsonl")}
    theirs = {row["id"]: row for row in read_jsonl(gold / "gold/ard/reporting-event.jsonl")}
    assert ours == theirs
    for path in sorted((into / "adam").iterdir()):
        assert pq.read_table(path).equals(pq.read_table(gold / "gold/data/adam" / path.name))
    record = json.loads((into / build.RECORD).read_text(encoding="ascii"))
    assert record["unconfirmed"] and record["design"]["state"] == "proposed"
    assert record["files"] and "failure" not in record
    print(f"G3-table: {', '.join(grids)}: the gold's; {len(ours)} results\n{said}")


def test_g5_compile_takes_the_columns_of_the_kit(study, tmp_path, capsys):
    gold, kits, _ = study
    into = tmp_path / "compiled"
    code = cli.main(["compile", "--decisions", str(gold / "gold/decisions.jsonl"), "--defaults",
                     "--allow-proposed", "--sdtm-columns", str(kits["xpt"] / "inputs/data/sdtm"),
                     "--out", str(into)])
    assert code == 0, capsys.readouterr().out
    assert (into / "compile.json").is_file()


def by_label(grid: dict) -> dict:
    """The text of every cell by the labels of its row and column, and the other texts."""
    heads = {c["id"]: c["label"] for c in grid["columns"]}
    return {"cells": [{heads[c["column"]]: c["text"] for c in row["cells"]}
                      for row in grid["rows"]],
            "rows": [row["label"] for row in grid["rows"]],
            **{key: value for key, value in grid.items() if key not in ("rows", "columns")}}


def test_g4_what_nobody_confirmed_is_not_built(study, tmp_path, capsys):
    gold, kits, _ = study
    given = ["--decisions", str(gold / "gold/decisions.jsonl"), "--into", str(tmp_path / "b")]
    assert cli.main(["build", str(kits["xpt"]), *given]) == 1
    said = capsys.readouterr().out
    assert "design.arms" in said and "--allow-proposed" in said
    # A draft that has no dose for an arm, its kit whole.
    kit = tmp_path / "kit"
    shutil.copytree(kits["xpt"], kit)
    drafted = yaml.safe_load((kit / draft.FILE).read_text(encoding="ascii"))
    arms = next(i for i in drafted["items"] if i["id"] == "design.arms")["value"]
    arms[0]["dose"] = None
    (kit / draft.FILE).write_text(yaml.safe_dump(drafted), encoding="ascii")
    manifest = genkits.read_manifest(kit)
    genkits.write_manifest(kit, {**manifest, "files": genkits.all_files(kit)})
    assert cli.main(["build", str(kit), *given, "--allow-proposed"]) == 1
    said += capsys.readouterr().out
    assert "have no dose" in said
    assert not [arm["name"] for arm in arms if arm["name"] in said]
    assert not (tmp_path / "b").exists() and not list(tmp_path.glob(".specfirst-import-*"))
