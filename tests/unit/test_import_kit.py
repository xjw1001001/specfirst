"""`specfirst kit import` from the folder to the kit, and what the kit may be used for
(ADR-052, decisions 1, 5 and 6). Every refusal is planted, and no message of any of them
may hold a value of the data or a sentence of a document (`made.SECRET`)."""

from __future__ import annotations

import inspect
import json
import shutil
import socket
import subprocess
import sys
from types import SimpleNamespace

import import_files as made
import pyarrow.parquet as pq
import pytest
import yaml
from test_xpt import write_xpt

from specfirst import cli, importing
from specfirst.gen import kits as genkits
from specfirst.harness import api, runs
from specfirst.harness import task as tasks
from specfirst.importing import build, tables
from specfirst.importing import folder as importer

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


def test_files_that_are_no_sdtm_are_left_out_by_name(source, do):
    """None of them stops the import, and each has its true reason (review, F13)."""
    (source / "package.json").write_text('{"name": "x"}', encoding="ascii")
    (source / "adsl.xpt").write_bytes(b"HEADER RECORD*******LIBV8   HEADER RECORD!!!!!!!")
    write_xpt(source / "adae.xpt", "ADAE", made.small_study()["ae"])
    (source / "plan.txt").write_text("The plan.\n", encoding="ascii")
    code, said, out = do(source, docs={"sap": "plan.txt"})
    assert code == 0, said
    left = {item["file"]: item["reason"]
            for item in genkits.read_manifest(out)["imported"]["not_taken"]}
    assert set(left) == {"package.json", "adsl.xpt", "adae.xpt", "sap.txt"}
    assert "ADaM" in left["adsl.xpt"] and left["adsl.xpt"] == left["adae.xpt"]
    assert "name alone" in left["adsl.xpt"] and "rename" in left["adsl.xpt"]
    assert "Dataset-JSON" in left["package.json"] and "plan.txt" in left["sap.txt"]


def test_what_was_left_out_and_garbled_is_said(source, do):
    pages = [f"ACME {SECRET} plan\n\nBody {n * n}.\n" for n in range(1, 7)]
    (source / "sap.txt").write_text("\f".join(pages), encoding="ascii")
    study = made.small_study()
    garbled = (chr(0xB5) + "g").encode("utf-8").decode("latin-1")
    made.column(study, "ex", "EXDOSU")[:] = [garbled] * 6
    write_xpt(source / "ex.xpt", "EX", study["ex"])
    code, said, out = do(source)
    assert code == 0
    assert "5 repeated ones left out" in said and "ex.xpt: 1 texts look like UTF-8" in said
    readme = (out / "README.md").read_text(encoding="ascii")
    assert f"- pages 2 to 6: ACME {SECRET} plan" in readme and "EX 1" in readme


def test_a_folder_that_cannot_be_read_is_refused(source, do, monkeypatch):
    def walk(top, onerror=None, **_):
        if onerror:
            onerror(PermissionError(13, "denied", str(source / "more")))
        yield str(source), [], sorted(p.name for p in source.iterdir())
    monkeypatch.setattr(importer.os, "walk", walk)
    code, said, out = do(source)
    assert code == 1 and "more: not read" in said and nothing_left(out)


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


def plant_dm_without_rows(source):
    write_xpt(source / "dm.xpt", "DM", [
        (name, kind, form, []) for name, kind, form, _ in made.small_study()["dm"]])
    return ["dm.xpt", "no rows"]


def plant_a_code_as_a_number(source):
    study = made.small_study()
    write_xpt(source / "ta.xpt", "TA", [
        c if c[0] != "ARMCD" else ("ARMCD", "num", "", [0.0, 1.0, 2.0]) for c in study["ta"]])
    return ["ta.xpt", "ARMCD"]


def plant_records_under_the_name_of_a_domain(source):
    (source / "ae.xpt").unlink()
    (source / "ae.json").write_text('[{"DOMAIN": "AE"}]', encoding="ascii")
    return ["ae.json", "Dataset-JSON"]


def plant_two_problems(source):
    plant_cut(source)
    made.write_dataset_json(source / "ae.json", "AE", made.small_study()["ae"])
    return ["ex.xpt", "ae.json"]


@pytest.mark.parametrize("plant", (
    plant_two_files, plant_cut, plant_no_dm, plant_half_anchored, plant_two_saps, plant_docx,
    plant_dm_without_rows, plant_a_code_as_a_number, plant_records_under_the_name_of_a_domain,
    plant_two_problems),
    ids=lambda f: f.__name__.removeprefix("plant_"))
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


def test_a_file_changed_after_the_import_stops_every_command(kit, root, tmp_path, capsys):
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
    to_task = ["--allow-imported", "--tasks", str(tmp_path / "t")]
    for argv in (["compile", "--decisions", str(decisions), "--out", str(tmp_path / "c"),
                  "--sdtm-columns", str(copy / "inputs/data/sdtm")],
                 ["build", str(copy), "--decisions", str(decisions), "--into",
                  str(tmp_path / "b")],
                 ["run", "task", str(copy), *to_task],
                 ["run", "arm", str(copy), "--arm", "S", *to_task, "--runs", str(tmp_path / "r")],
                 ["run", "api", str(copy), *to_task, "--runs", str(tmp_path / "r")]):
        capsys.readouterr()
        assert cli.main(argv) != 0, argv
        assert "inputs/docs/sap.md: changed" in capsys.readouterr().out, argv
    assert not [name for name in "bctr" if (tmp_path / name).exists()]


# ---- the guard and the reader's task ----------------------------------------------------------


def test_no_task_without_the_flag(kit, root, tmp_path):
    with pytest.raises(tasks.TaskError, match="--allow-imported"):
        tasks.build(root, kit, tmp_path / "tasks")
    assert not (tmp_path / "tasks").exists() or not list((tmp_path / "tasks").iterdir())


@pytest.mark.parametrize("changed", (False, True), ids=("whole", "changed"))
def test_the_api_reader_asks_the_guard_before_all_else(kit, root, tmp_path, changed):
    """The API reader looks at the kit's files before it builds the task (read-3d). The guard
    speaks first all the same, in its own words, also on a kit that changed since the import;
    nothing is sent, and no folder is written. So does the preview of a round, which costs
    nothing and builds the task."""
    copy = tmp_path / "kits" / "kit-a"
    shutil.copytree(kit, copy)
    if changed:
        (copy / "inputs/docs/sap.md").write_text("# Another\n", encoding="ascii")
    sent = api.Planted([])
    given = (root, copy, tmp_path / "tasks")
    cache = api.Cache(tmp_path / "cache")
    with pytest.raises(api.ApiError, match="kit-a is an imported kit.*--allow-imported"):
        api.run(*given, tmp_path / "runs", cache, "live", transport=sent)
    with pytest.raises(tasks.TaskError, match="kit-a is an imported kit.*--allow-imported"):
        api.preview(*given, cache)
    assert sent.bodies == []
    assert [path.name for path in tmp_path.iterdir()] == ["kits"]  # nothing written


def test_a_preview_of_an_imported_kit_with_the_flag(kit, root, tmp_path):
    look = api.preview(root, kit, tmp_path / "tasks", api.Cache(tmp_path / "cache"),
                       allow_imported=True)
    assert look and list((tmp_path / "tasks").glob("*/inputs/docs/sap.md"))


def test_the_flag_is_given_by_its_name_only():
    """`build` takes the hold of a run before it: a flag given by place would land there."""
    for function in (tasks.build, runs._made):
        parameter = inspect.signature(function).parameters["allow_imported"]
        assert parameter.kind is inspect.Parameter.KEYWORD_ONLY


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


@pytest.mark.parametrize("mark", ("imported", "tier", "split", "generator", "files"))
def test_any_mark_alone_makes_a_kit_an_imported_one(kit, root, tmp_path, mark):
    """A kit.yaml edited by hand, with every other mark taken out (review, F7 and F14)."""
    copy = tmp_path / "kit-a"
    shutil.copytree(kit, copy)
    held = genkits.read_manifest(copy)
    plain = {"tier": "A", "split": "train", "generator": "gen-3a.1",
             "files": {k: v for k, v in held["files"].items() if k != "design/draft.yaml"}}
    assert importing.is_imported(held) and not importing.is_imported(
        {**{k: v for k, v in held.items() if k != "imported"}, **plain})
    edited = {k: v for k, v in held.items() if k != "imported" or mark == "imported"}
    edited.update({k: v for k, v in plain.items() if k != mark})
    (copy / "kit.yaml").write_text(json.dumps(edited), encoding="ascii")
    with pytest.raises(tasks.TaskError, match="--allow-imported"):
        tasks.build(root, copy, tmp_path / "tasks")


@pytest.mark.parametrize("more", (["--stage", "T"], ["--inputs", "person"]),
                         ids=("stage", "person"))
def test_a_task_that_an_imported_kit_cannot_give(kit, tmp_path, more, capsys):
    assert cli.main(["run", "task", str(kit), "--allow-imported", "--tasks",
                     str(tmp_path / "tasks"), *more]) == 2
    assert "specfirst run: " in capsys.readouterr().out


@pytest.mark.parametrize("split", ("imported", "train"))
def test_the_screen_shows_no_text_that_a_reader_quotes(kit, tmp_path, split, capsys):
    """A reader that puts a sentence of the plan into a wrong field: the problems of its
    files quote it. The screen names the line and the kind (review, F2), whichever mark of
    the kit was edited away (review pass 2, F18)."""
    copy = tmp_path / "kits/kit-a"
    shutil.copytree(kit, copy)
    held = (copy / "kit.yaml").read_text(encoding="ascii")
    assert held.count("split: imported") == 1
    (copy / "kit.yaml").write_text(held.replace("split: imported", f"split: {split}"),
                                   encoding="ascii")
    kit = copy
    words = made.SAP[0]
    plan = tmp_path / "plan.json"
    record = {"id": "pop.safety.rule", "unit": "study", "value": words, "status": words,
              "citations": [{"doc": "sap", "anchor": words, "quote": words}]}
    plan.write_text(json.dumps({
        "records": [record, {**record, "id": words}, {**record, words: words}],
        "unmapped": [{"doc": words, "anchor": words}],
        "asks": [{"decision": words, "unit": "study", "question": words}]}), encoding="ascii")
    code = cli.main(["run", "arm", str(kit), "--arm", "R", "--stub", str(plan),
                     "--allow-imported", "--tasks", str(tmp_path / "tasks"), "--runs",
                     str(tmp_path / "runs")])
    said = capsys.readouterr().out
    assert code == 1 and "decisions.jsonl:1: " in said and "has no anchor" in said
    assert SECRET not in said and words[:20] not in said
    [record_file] = (tmp_path / "runs").glob("*/run.json")
    assert words in record_file.read_text(encoding="utf-8")


def stub_run(kit, tmp_path, note: str) -> int:
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"records": [], "unmapped": [
        {"doc": "sap", "anchor": "1/p1", "note": note}]}), encoding="ascii")
    return cli.main(["run", "arm", str(kit), "--arm", "R", "--stub", str(plan),
                     "--allow-imported", "--tasks", str(tmp_path / "tasks"), "--runs",
                     str(tmp_path / "runs")])


def test_a_reader_may_write_what_the_readme_repeats_of_the_documents(root, tmp_path, capsys):
    """The README names the entries of the contents without a heading, and what was left out:
    text of the documents, which the reader has, is no canary (review pass 2, F18)."""
    title = f"Handling of missing values {SECRET}"
    pages = [f"1. {title} ........ 2\n\nRunning header of ACME {SECRET}\n",
             f"Missing values\n\nRunning header of ACME {SECRET}\n",
             f"More.\n\nRunning header of ACME {SECRET}\n"]
    (tmp_path / "kits").mkdir()
    source = made.write_study(tmp_path / "study", sap="\f".join(pages))
    assert importer.run(root, source, tmp_path / "kits/kit-b", {}) == 0
    assert f"  - 1 {title}\n" in (tmp_path / "kits/kit-b/README.md").read_text(encoding="ascii")
    capsys.readouterr()
    for number, note in enumerate((f"- 1 {title}",
                                   f"- pages 2 to 3: Running header of ACME {SECRET}")):
        (tmp_path / str(number)).mkdir()
        code = stub_run(tmp_path / "kits/kit-b", tmp_path / str(number), note)
        said = capsys.readouterr().out
        assert "; clean" in said and "output files: valid" in said and code == 0, said
        assert SECRET not in said


@pytest.mark.parametrize("split", ("imported", "train"))
def test_a_canary_of_an_imported_kit_is_named_and_not_shown(root, tmp_path, split, capsys):
    """What only the kit holds and the reader wrote: the place and the file, no text."""
    study = made.small_study()
    name = f"High dose of the study {SECRET}"
    for domain, column in (("dm", "ARM"), ("ta", "ARM")):
        values = made.column(study, domain, column)
        values[:] = [name if value == made.ARMS[2][1] else value for value in values]
    (tmp_path / "kits").mkdir()
    source = made.write_study(tmp_path / "study", study)
    assert importer.run(root, source, tmp_path / "kits/kit-b", {}) == 0
    path = tmp_path / "kits/kit-b/kit.yaml"
    path.write_text(path.read_text(encoding="ascii").replace(
        "split: imported", f"split: {split}"), encoding="ascii")
    capsys.readouterr()
    code = stub_run(tmp_path / "kits/kit-b", tmp_path, f"name: {name}")
    said = capsys.readouterr().out
    assert code == 1 and "from kit:design/draft.yaml" in said and SECRET not in said, said
    [record] = (tmp_path / "runs").glob("*/run.json")
    assert SECRET in record.read_text(encoding="utf-8")


def test_a_hit_is_shown_by_its_place_and_its_file(kit):
    """Whatever the line of a hit looks like, and in the record of an older run too, which
    says the split alone (review pass 3, F38)."""
    record = {"kit": {"split": "imported"}}
    line = f"holds '{SECRET}' (from kit:design/draft.yaml:23)"
    assert importing.shown_hits(record, [
        f"transcript:4: {line}", f"workspace:out/unmapped.jsonl: {line}",
        f"workspace:out/{SECRET}.md: {line}", f"another form of a hit {SECRET}"]) == [
        "transcript:4: holds a text from kit:design/draft.yaml:23 (run.json has it)",
        "workspace:out/unmapped.jsonl: holds a text from kit:design/draft.yaml:23 (run.json has "
        "it)",
        "a file of the reader: holds a text from kit:design/draft.yaml:23 (run.json has it)",
        "a hit (its text: run.json)"]
    said = importing.repeated(kit)
    assert said.startswith("\n## Documents\n") and "paragraphs" in said
    assert "The draft design" not in said and "Open points" not in said


def test_the_readme_says_why_a_document_has_no_heading(source, do):
    code, _, out = do(source)
    assert "no table of contents" in (out / "README.md").read_text(encoding="ascii")
    (source / "sap.txt").rename(source / "sap.md")
    (source / "sap.md").write_text("# The plan\n\nBy arm.\n", encoding="ascii")
    code, _, out = do(source, name="kit-b")
    readme = (out / "README.md").read_text(encoding="ascii")
    assert code == 0 and "no page breaks" not in readme and "no table of contents" not in readme


def test_the_lines_of_an_api_run_show_no_text_either():
    from specfirst.harness import api

    rec = {"run": "A-1", "kit": {"split": "train", "imported": True}, "task": {"id": "t"},
           "provenance": {"kind": "fresh"}, "api": {"mode": "live", "answer_mode": "schema",
                                                  "request_sha256": []},
           "calls": {"live": 1, "stored": 0, "retries": 0}, "cost": {"usd": 0.0},
           "usd_recorded": 0.0, "failure": None, "over_budget": [], "outputs": {},
           "answers": {"records": 1, "decisions": 1, "notes": 0, "problems": 1},
           "problems": [f"decisions.jsonl:1: citation 1: the document 'sap' has no anchor "
                        f"'{SECRET}'", f"{SECRET} is no option"]}
    for failure in (None, {"kind": "http", "status": 400, "attempts": 1, "error": SECRET}):
        run = SimpleNamespace(record={**rec, "failure": failure}, folder="runs/A-1", passed=False)
        said = "\n".join(api.lines(run))
        assert SECRET not in said and ("http" in said if failure else "decisions.jsonl:1" in said)


def test_the_task_has_the_documents_and_no_data(kit, root, tmp_path):
    made_task = tasks.build(root, kit, tmp_path / "tasks", allow_imported=True)
    held = {p.relative_to(made_task.folder).as_posix()
            for p in made_task.folder.rglob("*") if p.is_file()}
    assert "inputs/docs/sap.md" in held and "inputs/house/STANDARD.md" in held
    assert not [p for p in held if p.startswith("inputs/data") or "design" in p.split("/")[0]]
    words = (made_task.folder / tasks.TASK_FILE).read_text(encoding="ascii")
    assert "inputs/data" not in words and "protocol.md" not in words
    assert "The protocol is not given" in " ".join(words.split())
    assert "left out after its first place" in " ".join(words.split())  # pass 2, F31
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


def test_no_round_is_run_or_recorded_on_an_imported_kit(kit, root, tmp_path):
    """Below the command line, which refuses the folder of kits before."""
    from specfirst.harness import api, ledger
    from specfirst.score import rounds

    with pytest.raises(ledger.LedgerError, match="imported kit"):
        ledger.run_round(root, [kit], tmp_path / "t", tmp_path / "r",
                         api.Cache(tmp_path / "c"), "r1")
    runs.run(root, kit, "S", tmp_path / "tasks", tmp_path / "runs", allow_imported=True)
    with pytest.raises(rounds.RoundError, match="imported kit"):
        rounds.make(root, "tfl-ae-summary", 1, [tmp_path / "runs"])


# ---- the build ---------------------------------------------------------------------------------


def test_a_build_that_cannot_start(kit, tmp_path, capsys):
    """`--into` is a folder of the study as `--out` is: never in a git work tree."""
    decisions = tmp_path / "d.jsonl"
    decisions.write_text("", encoding="ascii")
    (tmp_path / "checkout/.git").mkdir(parents=True)
    (tmp_path / "old").mkdir()
    for into, said in ((tmp_path / "checkout/b", "git work tree"), (kit / "b", "inside the kit"),
                       (tmp_path / "old", "exists"), (tmp_path / "no/b", "no folder")):
        assert cli.main(["build", str(kit), "--decisions", str(decisions), "--into",
                         str(into)]) == 2
        assert said in capsys.readouterr().out
        assert not into.exists() or into.name == "old"


@pytest.mark.parametrize("line", ('{"id": ["a"], "unit": "study"}', '{"id": "a", "unit": {}}',
                                  '["a"]', '{"id": "a"}', "no json"))
def test_a_file_that_holds_no_decision_records(kit, tmp_path, line, capsys):
    decisions = tmp_path / "d.jsonl"
    decisions.write_text(line + "\n", encoding="ascii")
    assert cli.main(["build", str(kit), "--decisions", str(decisions), "--into",
                     str(tmp_path / "b")]) == 1
    assert "no file of decision records" in capsys.readouterr().out


def test_a_treatment_that_two_arms_got_names_neither():
    import pyarrow as pa

    subjects, codes = ["1", "2", "3"], ["PBO", "LOW", "HIGH"]
    sdtm = {"dm": pa.table({"USUBJID": subjects, "ARMCD": codes, "ARM": codes,
                            "ACTARMCD": codes, "ACTARM": codes}),
            "ex": pa.table({"USUBJID": subjects, "EXTRT": ["P", "DRUG", "DRUG"]})}
    drafted = {"items": [{"id": build.ARMS, "value": [
        {"code": code, "name": code, "dose": 1.0, "unit": "mg"} for code in codes]}]}
    assert [arm["names"] for arm in build.arms_of(sdtm, drafted, [])] == [
        ["P", "PBO"], ["LOW"], ["HIGH"]]


def test_a_build_names_the_open_points_of_the_arms():
    def said(*kinds):
        return build.design_warning({"items": [{"id": build.ARMS, "value": [], "open": [
            {"kind": kind, "text": SECRET} for kind in kinds]}]})
    assert said("order") is None  # every draft has it; `order_warning` says when it matters
    assert "dose_levels, same_dose" in said("dose_levels", "order", "same_dose")
    assert SECRET not in said("dose_levels")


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
