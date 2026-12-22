"""The reader's own tools by the absolute path of its task folder, the CLI's scratch
folder, and the rule in TASK.md (read-3c; the amendment of read-3c to ADR-010).

read-3b's first live round showed three things: the reader called `bin/ask` and
`bin/check` by the absolute path of its task folder (9 calls in 6 runs, each denied);
the CLI's own scratch folder was denied only because SPECFIRST_DENY named it; and
TASK.md did not say which commands run (issue #70).

Plant A: a run allows its two tools by the absolute path of its own task folder, and
nothing wider; a command line with a wider rule fails the check. Plant B: a Windows
run denies the file tools on the CLI's scratch folder, `claude` under %TEMP%; settings
without that deny fail the check. Plant C: TASK.md and the core skill hold the line.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.harness import adapter, record, runs
from specfirst.harness import task as tasks
from specfirst.paths import repo_root

LINE = ("Run bin/ask and bin/check with Bash, by these relative paths from this folder; "
        "the run's permission rules allow no other command. Read files with Read, Glob and "
        "Grep.")
TASK = Path("/mnt/c/Users/x/AppData/Local/specfirst/tasks/task-abc")
WINDOWS_FORMS = ("C:/Users/x/AppData/Local/specfirst/tasks/task-abc",
                 "C:\\Users\\x\\AppData\\Local\\specfirst\\tasks\\task-abc")
WINDOWS = adapter.Reader(("node.exe", "cli.js"))
LINUX = adapter.Reader(("claude",))
BUDGET = record.BUDGETS["R"]


def allowed(argv: list[str]) -> set[str]:
    return set(argv[argv.index("--allowedTools") + 1].split(","))


def with_allowed(argv: list[str], rules: set[str] | list[str]) -> list[str]:
    at = argv.index("--allowedTools") + 1
    return [*argv[:at], ",".join(sorted(rules)), *argv[at + 1:]]


def own(forms: tuple[str, ...]) -> set[str]:
    rules = set()
    for form in forms:
        sep = "\\" if "\\" in form else "/"
        for tool in ("ask", "check"):
            rules |= {f"Bash({form}{sep}bin{sep}{tool} *)", f"Bash({form}{sep}bin{sep}{tool}:*)"}
    return rules


def path_of(rule: str) -> str:
    """The path a Bash rule allows, without its ` *)` or `:*)`."""
    inner = rule[len("Bash("):-1]
    return inner[:-2] if inner.endswith((" *", ":*")) else inner


# ---- plant A: the own tools by absolute path, and nothing wider ---------------------------


def test_a_windows_run_allows_its_own_tools_by_the_absolute_path_of_its_task_folder(tmp_path):
    argv = adapter.command(WINDOWS, tmp_path / "settings.json", BUDGET, TASK)
    rules = allowed(argv)
    assert rules == set(adapter.ALLOWED_TOOLS) | own(WINDOWS_FORMS)
    assert adapter.flag_problems(argv, BUDGET, adapter.cli_folder(TASK, True)) == []


def test_a_linux_run_allows_them_by_the_posix_path_of_its_task_folder(tmp_path):
    task = tmp_path / "tasks" / "task-abc"
    argv = adapter.command(LINUX, tmp_path / "settings.json", BUDGET, task)
    assert allowed(argv) == set(adapter.ALLOWED_TOOLS) | own((task.resolve().as_posix(),))
    assert adapter.flag_problems(argv, BUDGET, adapter.cli_folder(task, False)) == []


def test_no_other_folder_and_no_wildcard_is_allowed(tmp_path):
    argv = adapter.command(WINDOWS, tmp_path / "settings.json", BUDGET, TASK)
    extra = allowed(argv) - set(adapter.ALLOWED_TOOLS)
    paths = {path_of(rule) for rule in extra}
    assert all("task-abc" in path for path in paths)
    assert not any("*" in path or "?" in path for path in paths)
    assert not any(path.rstrip("/\\").endswith(("tasks/bin/ask", "tasks\\bin\\ask"))
                   for path in paths)
    assert not (own(("C:/Users/x/AppData/Local/specfirst/tasks/task-def",)) & allowed(argv))


@pytest.mark.parametrize("planted", [
    {"Bash(C:/Users/*/bin/ask *)"},
    {"Bash(C:/Users/x/AppData/Local/specfirst/tasks/*/bin/ask *)"},
    own(("C:/Users/x/AppData/Local/specfirst/tasks/task-def",)),
    {"Bash(C:/Users/x/AppData/Local/specfirst/tasks/bin/ask *)"},
    {"Bash"},
], ids=["a wildcard in the user folder", "a wildcard for the task", "another task folder",
        "the tasks folder", "Bash for every command"])
def test_a_command_line_with_a_wider_rule_fails_the_check(tmp_path, planted):
    argv = adapter.command(WINDOWS, tmp_path / "settings.json", BUDGET, TASK)
    folder = adapter.cli_folder(TASK, True)
    assert adapter.flag_problems(with_allowed(argv, allowed(argv) | planted), BUDGET, folder)


def test_the_rules_of_another_task_folder_in_place_of_its_own_fail_the_check(tmp_path):
    argv = adapter.command(WINDOWS, tmp_path / "settings.json", BUDGET, TASK)
    other = allowed(argv) - own(WINDOWS_FORMS) | own(
        ("C:/Users/x/AppData/Local/specfirst/tasks/task-def",))
    assert adapter.flag_problems(with_allowed(argv, other), BUDGET,
                                 adapter.cli_folder(TASK, True))
    # A check that does not know the task folder accepts no rule of a path.
    assert adapter.flag_problems(argv, BUDGET)


def test_the_check_of_a_command_line_and_its_settings_knows_the_task_folder(tmp_path):
    protected = [tmp_path / "kits", tmp_path / "runs"]
    for windows, reader, task in ((True, WINDOWS, TASK),
                                  (False, LINUX, tmp_path / "tasks" / "task-abc")):
        value = adapter.settings(protected, windows, task / tasks.BIN)
        argv = adapter.command(reader, tmp_path / "settings.json", BUDGET, task)
        assert adapter.command_problems(argv, value, protected, windows, task / tasks.BIN,
                                        BUDGET) == []
        wider = with_allowed(argv, allowed(argv) | {"Bash(C:/Users/*/bin/ask *)"})
        assert adapter.command_problems(wider, value, protected, windows, task / tasks.BIN,
                                        BUDGET)


def test_a_run_before_read_3c_holds_no_rule_of_a_path_and_is_still_held(tmp_path):
    """A command line with today's rules alone is narrower, not wider: the check of a
    run made before read-3c still passes it."""
    argv = adapter.command(WINDOWS, tmp_path / "settings.json", BUDGET)
    assert allowed(argv) == set(adapter.ALLOWED_TOOLS)
    assert adapter.flag_problems(argv, BUDGET, adapter.cli_folder(TASK, True)) == []


def test_a_folder_that_a_rule_cannot_hold_is_refused():
    for folder in ("C:\\a,b\\task", "C:\\a(b)\\task", "C:\\a*\\task", ""):
        with pytest.raises(ValueError):
            adapter.own_rules(folder, True)


# ---- plant B: the CLI's scratch folder ---------------------------------------------------


def test_a_windows_run_denies_the_file_tools_on_the_clis_scratch_folder(root, tmp_path):
    home = Path("/mnt/c/Users/x")
    temp = home / "AppData" / "Local" / "Temp"
    required = runs.required_roots(root, True, home, temp)
    assert temp / "claude" in required
    value = adapter.settings(required, True)
    assert adapter.command_problems(adapter.command(WINDOWS, tmp_path / "s.json", BUDGET),
                                    value, required, True) == []
    scratch_forms = adapter.rule_paths(temp / "claude", True)
    fewer = {"permissions": {"deny": [rule for rule in value["permissions"]["deny"]
                                      if not any(form in rule for form in scratch_forms)]}}
    found = adapter.command_problems(adapter.command(WINDOWS, tmp_path / "s.json", BUDGET),
                                     fewer, required, True)
    assert any(str(temp / "claude") in problem for problem in found)


def test_no_windows_reader_runs_when_its_temp_folder_cannot_be_found(root):
    with pytest.raises(runs.RunError):
        runs.required_roots(root, True, Path("/mnt/c/Users/x"), None)
    assert all(path.name != "claude" for path in runs.required_roots(root, False, None, None))


def test_the_temp_folder_is_found_the_way_the_home_is(monkeypatch):
    answers = {"%USERPROFILE%": "C:\\Users\\x\r\n",
               "%TEMP%": "C:\\Users\\x\\AppData\\Local\\Temp\r\n"}

    def fake(argv, **kwargs):
        # Without it cmd.exe takes the caller's: the ref lines of the pre-push hook (read-3d).
        assert kwargs["stdin"] is subprocess.DEVNULL
        return subprocess.CompletedProcess(argv, 0, answers[argv[-1].split()[-1]], "")

    monkeypatch.setattr(runs.subprocess, "run", fake)
    assert runs.windows_home() == Path("/mnt/c/Users/x")
    assert runs.windows_temp() == Path("/mnt/c/Users/x/AppData/Local/Temp")
    monkeypatch.setattr(runs.subprocess, "run", lambda argv, **kwargs:
                        subprocess.CompletedProcess(argv, 0, "%TEMP%\r\n", ""))
    assert runs.windows_temp() is None


# ---- plant C: the rule in TASK.md and the core skill --------------------------------------


def test_task_md_says_which_commands_run():
    catalog = catalogs.load(catalogs.default_dir(repo_root()))
    units = ("tfl-ae-summary",)
    keys = tasks.keys_of(catalog, units)
    for stage in ("C", "T"):
        assert LINE in " ".join(tasks.render(catalog, units, keys, stage, []).split())
    assert LINE in " ".join(tasks.render_real(catalog, units, keys, ("sap",), []).split())


def test_the_core_skill_says_which_commands_run():
    text = (repo_root() / "skills" / tasks.CORE / "SKILL.md").read_text(encoding="utf-8")
    assert LINE in " ".join(text.split())


# ---- the Windows account in a kept run (review of read-3c, R3C-1) ----------------------


def _transcript(folder, line):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "transcript.jsonl").write_text(json.dumps(line) + "\n", encoding="ascii")


def test_the_keep_writes_the_windows_account_as_a_word(tmp_path):
    _transcript(tmp_path, {"tokens": 40213, "text": "drwxr-xr-x 1 40213 197609 0 .\n"
                           "task-40213 x40213 40213-a whoami: 40213."})
    kept = runs._kept_forms(tmp_path, ["transcript.jsonl"], [], ["40213"])
    line = json.loads(kept["transcript.jsonl"])
    assert line["tokens"] == 40213  # a number is no text of the account
    assert line["text"] == ("drwxr-xr-x 1 <user> 197609 0 .\n"
                            "task-40213 x40213 40213-a whoami: <user>.")


def test_a_short_account_name_that_stands_as_a_word_is_not_kept(tmp_path):
    _transcript(tmp_path, {"text": "drwxr-xr-x 1 ab 197609 0 ."})
    with pytest.raises(runs.RunError, match="shorter than"):
        runs._kept_forms(tmp_path, ["transcript.jsonl"], [], ["ab"])
    _transcript(tmp_path, {"text": "a tab and a cab"})
    assert runs._kept_forms(tmp_path, ["transcript.jsonl"], [], ["ab"])


def test_the_kept_check_names_a_file_that_holds_the_account(tmp_path):
    _transcript(tmp_path / "kept", {"text": "drwxr-xr-x 1 alice 197609 0 ."})
    assert runs.account_problems(tmp_path / "kept", ["alice"]) == [
        "transcript.jsonl names the Windows account (the keep writes it <user>)"]
    assert runs.account_problems(tmp_path / "kept", ["malice"]) == []
    _transcript(tmp_path / "numbers", {"duration_ms": 40213, "text": "40213x"})
    assert runs.account_problems(tmp_path / "numbers", ["40213"]) == []


def test_no_kept_run_names_the_windows_account_of_this_machine():
    """Outside WSL no account is known, and this holds nothing."""
    for path in sorted(runs.STORE.iterdir()):
        if path.is_dir():
            assert runs.account_problems(path) == [], path.name
