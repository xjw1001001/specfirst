"""What every command of specfirst does with an imported kit (ADR-052, decision 1).

The commands and their arguments are read from the parsers themselves. Each argument that
takes a free value is given an imported kit, and must refuse it with the message, before a
process, a connection or a file; the few that take one are named in `importing.TAKES` and
tested one by one. A command or an argument added later is tried without a change here.
"""

from __future__ import annotations

import argparse
import json
import shutil
import socket
import subprocess

import import_files as made
import pytest

from specfirst import cli, importing
from specfirst.importing import build
from specfirst.importing import folder as importer


class Parser(BaseException):
    """Carries the parser that a command builds inside its main."""


def _own_parser(command: str) -> argparse.ArgumentParser:
    real = argparse.ArgumentParser.parse_args

    def caught(self, args=None, namespace=None):
        if self.prog == "specfirst":
            return real(self, args, namespace)
        found = Parser()
        found.parser = self
        raise found
    argparse.ArgumentParser.parse_args = caught
    try:
        cli.main([command])
    except Parser as found:
        return found.parser
    finally:
        argparse.ArgumentParser.parse_args = real
    raise AssertionError(f"{command}: no parser of its own")


def commands(parser=None, path=()):
    """(words, parser, choices of its first word) of every command."""
    parser = parser or cli.build_parser()
    below = next((a for a in parser._actions
                  if isinstance(a, argparse._SubParsersAction)), None)
    if below is not None:
        for name, inner in below.choices.items():
            yield from commands(inner, (*path, name))
    elif len(path) == 1 and any(a.nargs == argparse.REMAINDER for a in parser._actions):
        yield from commands(_own_parser(path[0]), path)
    else:
        word = next((a for a in parser._actions if not a.option_strings and a.choices), None)
        for choice in word.choices if word else (None,):
            yield (*path, choice) if choice else path, parser


def words_for(parser, path, target, value) -> list[str]:
    """A command line the parser accepts, with `value` for one of its arguments."""
    given, options, seen = [], [], False
    for action in parser._actions:
        if not action.option_strings and action.choices and not seen:
            seen = True  # the first word with choices stands in `path`
            continue
        if action is not target and not (action.required and action.nargs != 0):
            continue
        one = value if action is target else (
            str(next(iter(action.choices))) if action.choices
            else "1" if action.type in (int, float) else "x")
        count = action.nargs if isinstance(action.nargs, int) else 1
        if action.option_strings:
            options += [action.option_strings[0], *[one] * count]
        else:
            given += [one] * count
    return [*path, *given, *options]


def takes_a_value(action) -> bool:
    return action.nargs != 0 and not action.choices and action.type not in (int, float)


@pytest.fixture(scope="module")
def kit(root, tmp_path_factory):
    base = tmp_path_factory.mktemp("commands")
    assert importer.run(root, made.write_study(base / "study"), base / "kits" / "kit-a",
                        {}) == 2  # no folder to write into
    (base / "kits").mkdir()
    assert importer.run(root, base / "study", base / "kits" / "kit-a", {}) == 0
    return base / "kits" / "kit-a"


@pytest.fixture
def sealed(monkeypatch, tmp_path):
    """Nothing may start or connect; the checkout and the current folder are an empty one, so
    a command that does not refuse the kit has nothing of the repository to write into."""
    def refuse(*_, **__):
        raise AssertionError("a command that must refuse the kit went on")
    monkeypatch.setattr(subprocess, "Popen", refuse)
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(cli, "repo_root", lambda: tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path


COMMANDS = {" ".join(path): parser for path, parser in commands()}


def test_the_walk_finds_the_commands():
    """The walk itself: commands of every depth, those of ADR-052's table among them."""
    assert len(COMMANDS) >= 85
    for name in ("run task", "run arm", "run api", "run round", "run probe", "run pilot",
                 "run check", "run bind", "run score", "run repeats", "score kit", "score kits",
                 "round record", "rebuild", "edit", "view", "build", "compile", "kit import",
                 "kit lock", "gen verify", "gen seen add", "exam round", "pushcheck folder",
                 "recompute", "reproduce", "check"):
        assert name in COMMANDS, name


@pytest.mark.parametrize("name", sorted(COMMANDS))
def test_every_argument_refuses_an_imported_kit_or_is_named(kit, sealed, name, capsys):
    parser, path = COMMANDS[name], name.split()
    for action in parser._actions:
        if not takes_a_value(action) or action.dest in importing.TAKES.get(name, ()):
            continue
        given = [str(kit)]
        if action.dest == "kits" or name == "score kits":
            given.append(str(kit.parent))
        for value in given:
            argv = words_for(parser, path, action, value)
            assert cli.main(argv) == 2, argv
            assert "kit-a is an imported kit" in capsys.readouterr().out, argv
    assert importing.changed(kit) == [] and not list(sealed.iterdir())


def test_a_command_started_inside_the_kit(kit, tmp_path, monkeypatch, capsys):
    """What nobody wrote is no use of the kit: `compile --adam` is `.` by default, a path
    written into the specs (review pass 2, F23). A kit given as `.` is named."""
    monkeypatch.chdir(kit)
    for name, parser in COMMANDS.items():
        values = {a.dest: a.default for a in parser._actions if a.dest != "help"}
        assert importing.refused_values(name, values) is None, name
    decisions = tmp_path / "d.jsonl"
    decisions.write_text("", encoding="ascii")
    cli.main(["compile", "--decisions", str(decisions), "--defaults", "--allow-proposed",
              "--sdtm-columns", "inputs/data/sdtm", "--out", str(tmp_path / "out")])
    assert "the SDTM VS has no USUBJID" in capsys.readouterr().out
    for argv in (["run", "task", ".", "--tasks", str(tmp_path / "t")], ["score", "kit", "."],
                 ["build", "."], ["rebuild", ".", "--edit", "all"]):
        assert cli.main(argv) == 2, argv
        assert "kit-a is an imported kit" in capsys.readouterr().out, argv


def test_a_kit_yaml_with_a_character_that_is_not_ascii(kit, root, tmp_path, capsys):
    """Edited by hand: it is still an imported kit, and no longer the one that was written
    (review pass 2, F30)."""
    copy = tmp_path / "kit-a"
    shutil.copytree(kit, copy)
    with open(copy / "kit.yaml", "ab") as handle:
        handle.write(b"# caf\xe9\n")
    to_task = ["--tasks", str(tmp_path / "t")]
    for argv, said in ((["score", "kit", str(copy)], "it has no gold"),
                       (["run", "task", str(copy), *to_task], "add --allow-imported"),
                       (["run", "task", str(copy), "--allow-imported", *to_task], "kit.yaml"),
                       (["run", "arm", str(copy), "--arm", "S", "--allow-imported", *to_task,
                         "--runs", str(tmp_path / "r")], "kit.yaml")):
        assert cli.main(argv) != 0, argv
        out = capsys.readouterr().out
        assert "kit-a is" in out and said in out, (argv, out)
    decisions = tmp_path / "d.jsonl"
    decisions.write_text("", encoding="ascii")
    assert build.run(root, copy, decisions, tmp_path / "b", True) == 1
    assert "kit-a is not the kit that was imported: kit.yaml" in capsys.readouterr().out
    assert not (tmp_path / "b").exists()
    assert not (tmp_path / "t").exists() and not (tmp_path / "r").exists()


def test_an_option_written_with_an_equals_sign(kit, sealed, capsys):
    for argv in (["score", "defects", f"--kit={kit}"], ["rebuild", "sep01", f"--out={kit}"],
                 ["exam", "round", "1", f"--kits={kit.parent}", "--work=w"],
                 ["run", "repeats", "--runs=r", f"--kits={kit.parent}"]):
        assert cli.main(argv) == 2, argv
        assert "kit-a is an imported kit" in capsys.readouterr().out, argv


def test_a_word_that_is_no_path_is_no_kit(sealed):
    assert importing.refused_values("edit", {"reason": "why " * 2000, "set": ["a", "\0", "{}"]}) \
        is None


# ---- the commands that take one ----------------------------------------------------------------


def test_the_commands_that_take_an_imported_kit():
    """`run task`, `run arm`, `build` and `kit import --out`: tests/unit/test_import_kit.py
    and the gate import-1. The other two are below."""
    assert importing.TAKES == {"run task": {"kit"}, "run arm": {"kit"}, "run api": {"kit"},
                               "build": {"kit"}, "kit import": {"out"},
                               "compile": {"adam", "sdtm"}}


def test_run_api_makes_the_task_with_the_flag(kit, tmp_path, monkeypatch, capsys):
    def refuse(*_, **__):
        raise AssertionError("a replay connects to nothing")
    monkeypatch.setattr(socket.socket, "connect", refuse)
    code = cli.main(["run", "api", str(kit), "--allow-imported", "--cache", str(tmp_path / "c"),
                     "--tasks", str(tmp_path / "t"), "--runs", str(tmp_path / "r")])
    assert code != 0  # the cache has no answer, and no call is made without --live
    assert "is an imported kit" not in capsys.readouterr().out
    [record] = (tmp_path / "r").glob("*/run.json")
    assert json.loads(record.read_text(encoding="utf-8"))["kit"]["imported"] is True
    [task] = [p for p in (tmp_path / "t").iterdir() if p.is_dir()]
    assert (task / "inputs/docs/sap.md").is_file() and not (task / "inputs/data").exists()


def test_compile_reads_the_columns_of_an_imported_kit(kit, tmp_path, capsys):
    """It goes on to the columns: the small study has no VS, and the message names that. A
    compile that succeeds is in the gate (tests/importing/test_import_table.py)."""
    decisions = tmp_path / "d.jsonl"
    decisions.write_text("", encoding="ascii")
    argv = ["compile", "--decisions", str(decisions), "--defaults", "--allow-proposed",
            "--sdtm-columns", str(kit / "inputs/data/sdtm"), "--out", str(tmp_path / "out")]
    code, said = cli.main(argv), capsys.readouterr().out
    assert "is an imported kit" not in said and made.SECRET not in said
    assert code == 1 and "the SDTM VS has no USUBJID" in said
