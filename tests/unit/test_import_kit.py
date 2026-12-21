"""`specfirst kit import` from the folder to the kit, and what the kit may be used for
(ADR-052, decisions 1, 5 and 6). Every refusal is planted, and no message of any of them
may hold a value of the data or a sentence of a document (`made.SECRET`)."""

from __future__ import annotations

import json
import shutil
import socket
import subprocess
import sys

import import_files as made
import pyarrow.parquet as pq
import pytest
import yaml
from test_xpt import write_xpt

from specfirst import cli, importing
from specfirst.gen import kits as genkits
from specfirst.harness import runs
from specfirst.harness import task as tasks
from specfirst.importing import folder as importer
from specfirst.importing import tables

SECRET = made.SECRET


@pytest.fixture
def source(tmp_path):
    return made.write_study(tmp_path / "study")


@pytest.fixture
def do(root, tmp_path, capsys):
    """Import `source` into tmp_path/out/<name>: exit code and the lines on the screen."""
    def run(source, name="kit-a", docs=None):
        out = tmp_path / "out" / name
        out.parent.mkdir(exist_ok=True)
        code = importer.run(root, source, out, docs or {})
        said = capsys.readouterr()
        assert SECRET not in said.out + said.err
        return code, said.out, out
    return run


@pytest.fixture(scope="module")
def kit(root, tmp_path_factory):
    base = tmp_path_factory.mktemp("import")
    source = made.write_study(base / "study")
    assert importer.run(root, source, base / "kit-a", {}) == 0
    return base / "kit-a"


def nothing_left(out) -> bool:
    return not out.exists() and not list(out.parent.iterdir())


# ---- the kit -------------------------------------------------------------------------------


def test_the_kit_holds_what_was_taken_and_says_what_was_not(source, do):
    (source / "define.xml").write_text("<x/>", encoding="ascii")
    write_xpt(source / "adsl.xpt", "ADSL", [("USUBJID", "char", "", [SECRET])])
    code, said, out = do(source)
    assert code == 0, said
    manifest = genkits.read_manifest(out)
    assert (manifest["kit"], manifest["id"], manifest["tier"], manifest["split"]) == (
        1, "kit-a", "E", "imported")
    assert "design" not in manifest   # nobody confirmed one
    taken = {s["file"]: s for s in manifest["imported"]["sources"]}
    assert set(taken) == {"ae.xpt", "dm.xpt", "ex.xpt", "sap.txt", "ta.xpt", "ts.xpt"}
    assert taken["dm.xpt"] == {
        "file": "dm.xpt", "sha256": genkits.sha256_file(source / "dm.xpt"), "reader": "xpt",
        "target": "inputs/data/sdtm/dm.parquet", "rows": 7, "columns": 7}
    assert {n["file"] for n in manifest["imported"]["not_taken"]} == {"define.xml", "adsl.xpt"}
    assert manifest["files"] == genkits.all_files(out)
    assert set(manifest["files"]) >= {"README.md", "design/draft.yaml", "gold/decisions.jsonl",
                                      "gold/oracle.yaml", "inputs/docs/sap.md",
                                      "inputs/house/STANDARD.md"}
    table = pq.read_table(out / "inputs/data/sdtm/dm.parquet")
    assert table.column("ARM").to_pylist()[0] == made.ARMS[0][1]
    assert (out / "inputs/docs/sap.md").read_text(encoding="ascii").startswith("[1/p1] The ")
    draft = yaml.safe_load((out / "design/draft.yaml").read_text(encoding="ascii"))
    assert draft["state"] == "proposed" and draft["items"]
    assert "dm.xpt" in said and "7 rows" in said and "define.xml" in said


def test_the_same_folder_gives_the_same_bytes(source, do):
    _, _, one = do(source)
    kept = one.rename(one.parent / "first")
    _, _, two = do(source)
    assert genkits.kit_hashes(kept) == genkits.kit_hashes(two)


def test_no_connection_is_opened(source, do, monkeypatch):
    def refuse(*_, **__):
        raise AssertionError("a connection")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    assert do(source)[0] == 0


def test_a_named_document_and_folders_below(root, tmp_path, do):
    source = made.write_study(tmp_path / "study")
    (source / "docs").mkdir()
    (source / "sap.txt").rename(source / "docs" / "plan v2.txt")
    code, said, _ = do(source)
    assert code == 1 and "no document" in said
    code, said, out = do(source, docs={"sap": "docs/plan v2.txt"})
    assert code == 0, said
    assert (out / "inputs/docs/sap.md").is_file()


# ---- plants: what is refused, all of it named, nothing left ---------------------------------


def plant_two_files(source):
    made.write_dataset_json(source / "ex.json", "EX", made.small_study()["ex"])
    return ["ex.json", "ex.xpt", "one domain"]


def plant_cut(source):
    path = source / "ex.xpt"
    path.write_bytes(path.read_bytes()[:-80])
    return ["ex.xpt", "cut short"]


def plant_no_dm(source):
    (source / "dm.xpt").unlink()
    return ["DM"]


def plant_half_anchored(source):
    (source / "sap.txt").write_text(f"[1/p1] One.\n\nTwo {SECRET}\n", encoding="ascii")
    return ["sap.txt", "line 3", "without an anchor"]


def plant_two_saps(source):
    shutil.copyfile(source / "sap.txt", source / "sap.md")
    return ["sap.md", "sap.txt", "one document"]


def plant_docx(source):
    (source / "sap.txt").rename(source / "sap.docx")
    return ["sap.docx", "save it as PDF"]


def plant_two_problems(source):
    plant_cut(source)
    made.write_dataset_json(source / "ae.json", "AE", made.small_study()["ae"])
    return ["ex.xpt", "ae.json"]


@pytest.mark.parametrize("plant", (
    plant_two_files, plant_cut, plant_no_dm, plant_half_anchored, plant_two_saps, plant_docx,
    plant_two_problems), ids=lambda f: f.__name__.removeprefix("plant_"))
def test_a_refused_folder_leaves_nothing(source, do, plant):
    words = plant(source)
    code, said, out = do(source)
    assert code == 1 and nothing_left(out)
    assert all(word in said for word in words), said


def test_a_failure_half_way_leaves_nothing(source, do, monkeypatch):
    def fail(*_, **__):
        raise RuntimeError(f"disk full at {SECRET}")
    monkeypatch.setattr(importer.kitgold, "copy_house", fail)
    code, said, out = do(source)
    assert code == 1 and nothing_left(out)
    assert "RuntimeError" in said


def test_an_out_that_is_refused(root, source, tmp_path, do, capsys):
    checkout = tmp_path / "checkout"
    (checkout / ".git").mkdir(parents=True)
    link = tmp_path / "link"
    link.symlink_to(checkout)
    for out, said in ((checkout / "kit", "git work tree"), (link / "kit", "git work tree"),
                      (root / "build" / "kit", "git work tree"),
                      (source / "kit", "inside the study"), (tmp_path / "no" / "kit", "no folder"),
                      (tmp_path / "out dir!", "name")):
        assert importer.run(root, source, out, {}) == 2
        assert said in capsys.readouterr().out
        assert not out.exists()
    done = tmp_path / "done"
    done.mkdir()
    (done / "mine.txt").write_text("mine", encoding="ascii")
    assert importer.run(root, source, done, {}) == 2
    assert "exists" in capsys.readouterr().out and (done / "mine.txt").is_file()
    assert importer.run(root, tmp_path / "nowhere", tmp_path / "kit", {}) == 2


# ---- a kit that changed -----------------------------------------------------------------------


def test_a_file_changed_after_the_import_stops_every_command(kit, root, tmp_path):
    copy = tmp_path / "kit-a"
    shutil.copytree(kit, copy)
    assert importing.changed(copy) == []
    path = copy / "inputs/docs/sap.md"
    path.write_text(path.read_text(encoding="ascii") + "[9/p9] added\n", encoding="ascii")
    (copy / "inputs/data/sdtm/xx.parquet").write_bytes(b"")
    assert importing.changed(copy) == ["inputs/data/sdtm/xx.parquet: not listed",
                                       "inputs/docs/sap.md: changed"]
    with pytest.raises(tasks.TaskError, match="inputs/docs/sap.md"):
        tasks.build(root, copy, tmp_path / "tasks", allow_imported=True)
    decisions = tmp_path / "d.jsonl"
    decisions.write_text("", encoding="ascii")
    for argv in (["compile", "--decisions", str(decisions), "--out", str(tmp_path / "c"),
                  "--sdtm-columns", str(copy / "inputs/data/sdtm")],
                 ["build", str(copy), "--decisions", str(decisions), "--into",
                  str(tmp_path / "b")]):
        assert cli.main(argv) != 0, argv
        assert not (tmp_path / argv[-1]).exists() or argv[0] == "compile"


# ---- the guard and the reader's task ----------------------------------------------------------


def test_no_task_without_the_flag(kit, root, tmp_path):
    with pytest.raises(tasks.TaskError, match="--allow-imported"):
        tasks.build(root, kit, tmp_path / "tasks")
    assert not (tmp_path / "tasks").exists() or not list((tmp_path / "tasks").iterdir())


@pytest.mark.parametrize("argv", (
    ["run", "task", "KIT"], ["run", "arm", "KIT", "--arm", "S"],
    ["run", "arm", "KIT", "--arm", "R", "--stub", "PLAN"], ["run", "api", "KIT"]),
    ids=lambda a: "-".join(a[1:]).lower())
def test_each_reader_command_stops_without_the_flag(kit, tmp_path, argv, capsys):
    plan = tmp_path / "plan.json"
    plan.write_text("[]", encoding="ascii")
    given = [str(kit) if a == "KIT" else str(plan) if a == "PLAN" else a for a in argv]
    given += ["--tasks", str(tmp_path / "tasks")]
    given += [] if argv[1] == "task" else ["--runs", str(tmp_path / "runs")]
    assert cli.main(given) == 2
    assert "add --allow-imported" in capsys.readouterr().out
    assert not list(tmp_path.glob("runs/*"))


def test_the_task_has_the_documents_and_no_data(kit, root, tmp_path):
    made_task = tasks.build(root, kit, tmp_path / "tasks", allow_imported=True)
    held = {p.relative_to(made_task.folder).as_posix()
            for p in made_task.folder.rglob("*") if p.is_file()}
    assert "inputs/docs/sap.md" in held and "inputs/house/STANDARD.md" in held
    assert not [p for p in held if p.startswith("inputs/data") or "design" in p.split("/")[0]]
    words = (made_task.folder / tasks.TASK_FILE).read_text(encoding="ascii")
    assert "inputs/data" not in words and "protocol.md" not in words
    assert "The protocol is not given" in " ".join(words.split())
    assert tasks.problems(made_task.folder, kit, "C") == []


def test_arm_s_runs_on_an_imported_kit(kit, root, tmp_path, capsys):
    assert cli.main(["run", "arm", str(kit), "--arm", "S", "--allow-imported", "--tasks",
                     str(tmp_path / "tasks"), "--runs", str(tmp_path / "runs")]) == 0
    assert SECRET not in capsys.readouterr().out


@pytest.mark.parametrize("argv", (
    ["score", "kit", "KIT"], ["run", "arm", "KIT", "--arm", "C", "--allow-imported"],
    ["run", "arm", "KIT", "--arm", "S", "--allow-imported", "--score"],
    ["run", "arm", "KIT", "--arm", "S", "--allow-imported", "--keep"],
    ["run", "probe", "KIT"], ["run", "round", "r1", "--kits", "PARENT"],
    ["run", "score", "KIT", "--kit", "KIT"],
    ["rebuild", "KIT", "--edit", "all"], ["edit", "KIT", "--list"], ["view", "KIT"]),
    ids=lambda a: "-".join(a).lower().replace("--", ""))
def test_what_needs_gold_refuses_an_imported_kit(kit, tmp_path, argv, capsys):
    given = [str(kit) if a == "KIT" else str(kit.parent) if a == "PARENT" else a for a in argv]
    if argv[0] == "run" and argv[1] != "score":
        given += ["--tasks", str(tmp_path / "tasks"), "--runs", str(tmp_path / "runs")]
    assert cli.main(given) != 0
    said = capsys.readouterr().out
    assert "is an imported kit" in said, said
    assert not list(tmp_path.glob("runs/*"))


def test_keep_refuses_a_run_on_an_imported_kit(kit, root, tmp_path):
    run = runs.run(root, kit, "S", tmp_path / "tasks", tmp_path / "runs", allow_imported=True)
    task_dir = tmp_path / "tasks" / run.record["task"]["id"]
    with pytest.raises(runs.RunError, match="imported kit"):
        runs.keep(run, task_dir, kit, root, tmp_path / "store")


# ---- the command line --------------------------------------------------------------------------


def test_the_command(source, tmp_path):
    out = tmp_path / "cli-kit"
    done = subprocess.run([sys.executable, "-m", "specfirst", "kit", "import", str(source),
                           "--out", str(out)], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stdout + done.stderr
    assert SECRET not in done.stdout + done.stderr
    assert json.dumps(genkits.read_manifest(out)["id"]) == '"cli-kit"'
    for argv in (["kit", "import", str(source)], ["kit", "assemble", "x", "--out", "y"],
                 ["kit", "import", str(source), "--out", str(out), "--doc", "csr=sap.txt"],
                 ["build", "cdiscpilot01", "--decisions", "x"], ["build", str(out)]):
        assert cli.main(argv) == 2, argv


def test_refused_is_an_error_with_a_reason_of_our_own():
    assert issubclass(tables.Refused, Exception)
