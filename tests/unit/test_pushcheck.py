"""`specfirst pushcheck` (issue #49): what a push sends, and only that, is scanned.

Every planted path, address and token is put together when the test runs:
this file is pushed too, and holds none of them as written text.
"""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from specfirst import pushcheck
from specfirst.pushcheck import Allow, Finding, PushcheckError, scan_line

ZERO = "0" * 40
NONE = Allow()


def home(name: str = "alice", top: str = "home") -> str:
    return "/" + top + "/" + name


def windows(name: str = "alice", sep: str = "\\", drive: str = "C") -> str:
    return drive + ":" + sep + "Users" + sep + name


def address(local: str = "jane.doe", domain: str = "example.org") -> str:
    return local + "@" + domain


def unc(host: str, share: str, slash: str = "\\") -> str:
    return slash * 2 + host + slash + share


PLANTED = home() + "/specfirst/build"


def kinds(line: str, allow: Allow = NONE) -> list[str]:
    return [kind for kind, _ in scan_line(line, allow)]


# -- lines -------------------------------------------------------------------------


@pytest.mark.parametrize("line", [
    "cd " + home() + "/specfirst/build",
    "prefix=" + home("alice", "Users") + "/Library",
    'cwd: "' + windows() + '\\\\specfirst"',
    "at " + windows(sep="\\\\") + "\\\\AppData",
    windows(sep="/", drive="d") + "/x",
    "/mnt/c/Users".replace("Users", "Users/alice") + "/AppData",
    "/c/Users".replace("Users", "Users/alice") + "/.ssh",
    "file://" + home() + "/notes.txt",
    "//wsl$/Ubuntu-24.04" + home() + "/x",
    "ends with a full stop: " + home() + ".",
    # Windows and its drives under WSL and Git Bash ignore case (review F1 of ops-1).
    "c:" + "\\" + "users" + "\\" + "alice",
    "C:" + "\\" + "USERS" + "\\" + "alice" + "\\" + "x",
    "c:/" + "uSeRs/" + "alice",
    "/mnt/c/" + "users/" + "alice" + "/x",
    "/c/" + "USERS/" + "alice",
])
def test_a_home_folder_with_a_name_is_a_host_path(line):
    found = scan_line(line, NONE)
    assert [kind for kind, _ in found] == ["host path"], line
    assert "alice" not in found[0][1] and found[0][1].startswith("a name under ")


@pytest.mark.parametrize("line", [
    "/root/.local/share/specfirst/cache",
    "D:" + "\\" + "trial_work" + "\\" + "specfirst",
    "the " + "C:" + "\\" + "Users" + "\\" + " folder and /mnt/c/Users" + "/ and " + "/home" + "/",
    "see https://example.org" + home("page") + "/index.html",
    "/usr/share/homepage and src/home.py",
])
def test_paths_that_name_no_user_are_not_findings(line):
    assert scan_line(line, NONE) == []


def test_a_linux_home_folder_behind_a_wsl_share_is_found(root):
    """Review F6 of ops-1: the share's host is allowed, the name in its home folder is not."""
    allow = pushcheck.load_allow(root)
    for slash in ("\\", "\\\\"):
        line = (unc("wsl.localhost", "Ubuntu-24.04", slash) + slash + "home" + slash + "alice"
                + slash + "x")
        found = scan_line(line, allow)
        assert [kind for kind, _ in found] == ["host path"], line
        assert found[0][1].startswith("a name under ")
        assert scan_line(line.replace("alice", "<home>"), allow) == []


def test_placeholders_pass_by_the_allow_list_only(root):
    allow = pushcheck.load_allow(root)
    lines = [home("<home>") + "/.claude", home("<name>", "Users") + "/", "/mnt/c/Users" + "/x/task",
             windows("x", sep="\\\\") + "\\\\task", home("runner") + "/work",
             "at " + home("<task>") + "/outputs"]
    for line in lines:
        assert kinds(line) == ["host path"], line  # found
        assert scan_line(line, allow) == [], line  # and allowed
    assert kinds(home("<alice>"), allow) == ["host path"]  # not every bracket is a placeholder
    assert {"<home>", "<task>"} <= allow.user


@pytest.mark.parametrize("line", [
    "open " + unc("fileserver", "projects") + "\\plan",
    '"path": "' + unc("nas01", "share$", "\\\\") + '"',
])
def test_a_unc_path_is_found_plain_and_with_doubled_backslashes(line):
    assert scan_line(line, NONE) == [("UNC path", "a share on <a host>")]


def test_what_only_looks_like_a_unc_path_is_not_one(root):
    allow = pushcheck.load_allow(root)
    two = "\\" * 2
    for line in ['"file_path": "<task>' + two + "out" + two + 'decisions.jsonl"',
                 "an escape: '\"" + two + "x2e" + two + "x2e\"'",
                 two + "?" + "\\" + "D:" + "\\" + "wsl",
                 "a" + two + "b" + "\\" + "c"]:
        assert scan_line(line, NONE) == [], line
    wsl = unc("wsl.localhost", "{distro}", "\\\\")
    assert kinds(wsl) == ["UNC path"] and scan_line(wsl, allow) == []
    assert scan_line(unc("wsl$", "Ubuntu-24.04") + "\\root", allow) == []


def test_an_address_is_a_finding_unless_it_is_a_noreply_address(root):
    # Neither the name nor the domain is printed (review F7 of ops-1: the domain can
    # name an employer, and reports quote this output).
    assert scan_line("Reported by " + address() + ".", NONE) == [
        ("e-mail address", "<a name>@<a domain>")]
    assert kinds("<" + address("a.b+c", "mail.example.co.uk") + ">") == ["e-mail address"]
    for line in ["Co-Authored-By: X <" + address("noreply", "anthropic.com") + ">",
                 address("no-reply", "example.org"),
                 address("1234+someone", "users.noreply.github.com"),
                 address("bot+noreply", "example.org"),
                 "standard/catalog" + "@" + "3.yaml and open-default" + "@" + "3",
                 "pip install pkg" + "@" + "1.2.3",
                 "@pytest.mark.parametrize", "x = a @ b.T"]:
        assert scan_line(line, NONE) == [], line
    tests_identity = address("test", "example.invalid")
    assert kinds(tests_identity) == ["e-mail address"]
    assert scan_line(tests_identity, pushcheck.load_allow(root)) == []


TOKENS = {
    "private key block": "-----BEGIN " + "OPENSSH PRIVATE KEY-----",
    "AWS access key ID": "AKIA" + "ABCDEFGHIJKLMNOP",
    "GitHub token": "ghp_" + "a1B2" * 9,
    "GitHub fine-grained token": "github_pat_" + "11ABCDEFG0_" + "x" * 30,
    "Anthropic API key": "sk-ant-" + "api03-" + "Zz9_" * 10,
    "OpenAI API key": "sk-" + "proj-" + "Ab3" * 12,
    "Slack token": "xoxb-" + "123456789012-abcdefghij",
    "Google API key": "AIza" + "Sy" + "B" * 33,
    "GitLab token": "glpat-" + "abcdEFGH1234ijklMNOP",
    "Hugging Face token": "hf_" + "abcdefghij" * 3 + "ABCD",
    "npm token": "npm_" + "a1" * 18,
    "PyPI token": "pypi-" + "AgEIcHlwaS5vcmc" + "A" * 30,
    "Stripe live key": "sk_" + "live_" + "4eC39HqLyjWDarjt",
    "JSON web token": ("eyJ" + "hbGciOiJIUzI1NiJ9" + "." + "eyJ" + "zdWIiOiIxIn0" + "."
                       + "abcDEF123_-x"),
    "bearer token": "Authorization: " + "Bearer " + "abcdefghijklmnopqrstuvwxyz0123",
}


@pytest.mark.parametrize("name", sorted(TOKENS))
def test_each_token_shape_is_found_and_never_printed(name):
    secret = TOKENS[name]
    found = scan_line("export KEY=" + secret, NONE)
    assert [kind for kind, _ in found] == ["token"], name
    assert found[0][1].startswith(name + ", ")
    assert secret not in found[0][1] and secret[-8:] not in found[0][1]


def test_what_the_scan_prints_passes_the_scan():
    """A report quotes the output of the scan, and the report is pushed too."""
    lines = ["cd " + home(), "at " + windows(), "at " + windows(sep="/"),
             "/mnt/c/" + "Users/" + "alice", "on " + unc("fileserver", "share"),
             "to " + address(), *("key " + secret for secret in TOKENS.values())]
    printed = 0
    for line in lines:
        found = scan_line(line, NONE)
        assert found, line
        for kind, text in found:
            assert scan_line(f"0123456789ab notes.md:1: {kind}: {text}", NONE) == [], text
            printed += 1
    assert printed >= len(lines)


def test_text_that_holds_no_secret_is_no_token():
    for line in ["--hash=sha256:" + "0123456789abcdef" * 4,
                 "the task-id sk-12 and the word risk-based",
                 "a bearer of bad news",
                 "commit 3ab42dc9f0e1d2c3b4a5968778695a4b3c2d1e0f"]:
        assert scan_line(line, NONE) == [], line


def test_the_allow_list_is_read_strictly():
    allow = pushcheck.parse_allow("# a comment\n\nuser <home>\nhost wsl$\nemail "
                                  + address("A", "B.example") + "\n")
    assert allow == Allow(frozenset({"<home>"}), frozenset({"wsl$"}),
                          frozenset({address("a", "b.example")}))
    for bad in ("path /tmp", "user", "user   "):
        with pytest.raises(PushcheckError, match="scripts/pushcheck-allow.txt:1: not"):
            pushcheck.parse_allow(bad + "\n")


# -- commits -----------------------------------------------------------------------


@pytest.fixture
def remote(repo, git, tmp_path) -> Path:
    """`repo` with a remote `origin` that has its branch main."""
    bare = tmp_path / "origin.git"
    git(tmp_path, "init", "--quiet", "--bare", "-b", "main", str(bare))
    git(repo, "remote", "add", "origin", str(bare))
    git(repo, "push", "--quiet", "origin", "main")
    return bare


def commit(git, repo: Path, files: dict[str, str | bytes], message: str = "change") -> str:
    for name, content in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        git(repo, "add", "--", name)
    git(repo, "commit", "--quiet", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def push_scan(repo: Path, git, branch: str, remote_sha: str | None = None) -> pushcheck.Result:
    """What the hook scans for `git push origin <branch>`."""
    local = git(repo, "rev-parse", branch)
    if remote_sha is None:
        done = subprocess.run(["git", "rev-parse", "--verify", "--quiet",
                               f"refs/remotes/origin/{branch}"], cwd=repo, capture_output=True,
                              text=True)
        remote_sha = done.stdout.strip() or ZERO
    line = f"refs/heads/{branch} {local} refs/heads/{branch} {remote_sha}\n"
    return pushcheck.scan_commits(repo, pushcheck.hook_commits(repo, "origin", line), NONE)


def test_a_planted_host_path_in_a_new_commit_is_found(repo, git, remote):
    """The issue's example: one new commit, one flagged line, the push stops."""
    clean = push_scan(repo, git, "main")
    assert (clean.commits, clean.findings) == (0, [])  # nothing new: nothing scanned
    new = commit(git, repo, {"notes/run.md": "first line\nbuilt in " + PLANTED + "\n"})
    result = push_scan(repo, git, "main")
    assert result.commits == 1 and result.files == 1 and result.lines == 2
    assert result.findings == [Finding(new, "notes/run.md", 2, "host path",
                                       "a name under /" + "home/")]
    assert result.findings[0].render() == (
        f"{new[:12]} notes/run.md:2: host path: a name under /" + "home/")


def test_the_same_path_already_on_the_remote_does_not_fail_after_a_rebase(repo, git, remote):
    git(repo, "checkout", "--quiet", "-b", "track/x")
    commit(git, repo, {"work.md": "our own work\n"}, "track work")
    # main moves on and publishes the path (a push without the hook).
    git(repo, "checkout", "--quiet", "main")
    commit(git, repo, {"docs/report.md": "last week: " + PLANTED + "\n"}, "public already")
    git(repo, "push", "--quiet", "origin", "main")
    # Rebased on main, the branch holds main's commit below its own.
    git(repo, "checkout", "--quiet", "track/x")
    git(repo, "rebase", "--quiet", "main")
    assert PLANTED in (repo / "docs" / "report.md").read_text()
    result = push_scan(repo, git, "track/x")
    assert (result.commits, result.findings) == (1, [])
    # A scan of main..HEAD's files as they stand would be the same one commit here; what
    # must not happen is a scan of main's own commits, and the next commit shows the scan works.
    new = commit(git, repo, {"note.md": "run in " + home("bob") + "/x\n"})
    result = push_scan(repo, git, "track/x")
    assert result.commits == 2
    assert [(f.commit, f.path, f.line) for f in result.findings] == [(new, "note.md", 1)]


def test_a_merge_of_main_is_not_held_to_what_main_published(repo, git, remote):
    git(repo, "checkout", "--quiet", "-b", "track/x")
    commit(git, repo, {"work.md": "our own work\n"}, "track work")
    git(repo, "push", "--quiet", "origin", "track/x")
    git(repo, "checkout", "--quiet", "main")
    commit(git, repo, {"docs/report.md": "last week: " + PLANTED + "\n"}, "public already")
    git(repo, "push", "--quiet", "origin", "main")
    git(repo, "checkout", "--quiet", "track/x")
    git(repo, "merge", "--quiet", "--no-ff", "-m", "Merge main", "main")
    result = push_scan(repo, git, "track/x")
    assert (result.commits, result.findings) == (1, [])  # the merge commit alone, clean


def test_a_line_that_a_merge_adds_itself_is_found(repo, git, remote):
    commit(git, repo, {"shared.md": "a\nb\nc\n"}, "base")
    git(repo, "push", "--quiet", "origin", "main")
    git(repo, "checkout", "--quiet", "-b", "track/x")
    commit(git, repo, {"shared.md": "a\nours\nc\n"}, "ours")
    git(repo, "push", "--quiet", "origin", "track/x")
    git(repo, "checkout", "--quiet", "main")
    commit(git, repo, {"shared.md": "a\ntheirs\nc\n"}, "theirs")
    git(repo, "push", "--quiet", "origin", "main")
    git(repo, "checkout", "--quiet", "track/x")
    done = subprocess.run(["git", "merge", "--no-ff", "-m", "Merge main", "main"], cwd=repo,
                          capture_output=True)
    assert done.returncode != 0  # a conflict
    (repo / "shared.md").write_text("a\nours and theirs, see " + PLANTED + "\nc\n")
    git(repo, "add", "shared.md")
    git(repo, "commit", "--quiet", "--no-edit")
    merge = git(repo, "rev-parse", "HEAD")
    result = push_scan(repo, git, "track/x")
    assert result.commits == 1
    assert [(f.commit, f.path, f.line, f.kind) for f in result.findings] == [
        (merge, "shared.md", 2, "host path")]


def test_a_new_branch_with_no_remote_tip_scans_only_its_own_commits(repo, git, remote):
    for number in range(3):  # main's history, pushed: 4 commits with the first
        commit(git, repo, {f"main{number}.md": "public: " + PLANTED + "\n"}, f"main {number}")
    git(repo, "push", "--quiet", "origin", "main")
    git(repo, "checkout", "--quiet", "-b", "track/new")
    commit(git, repo, {"a.md": "one\n"}, "one")
    new = commit(git, repo, {"b.md": "two " + home("carol") + "\n"}, "two")
    result = push_scan(repo, git, "track/new", remote_sha=ZERO)
    assert result.commits == 2
    assert [(f.commit, f.path) for f in result.findings] == [(new, "b.md")]


def test_a_push_to_an_address_is_bounded_by_every_remote_tracking_ref(repo, git, remote):
    """Review F8 of ops-1: `git push <url>` names no remote, so no ref of its own bounds it."""
    commit(git, repo, {"main.md": "public: " + PLANTED + "\n"}, "main")
    git(repo, "push", "--quiet", "origin", "main")
    git(repo, "checkout", "--quiet", "-b", "track/new")
    new = commit(git, repo, {"a.md": "clean\n"}, "clean")
    line = f"refs/heads/track/new {new} refs/heads/track/new {ZERO}\n"
    assert [found for found, _ in pushcheck.hook_commits(repo, str(remote), line)] == [new]
    # A remote that has refs of its own is still bounded by them only.
    assert [found for found, _ in pushcheck.hook_commits(repo, "origin", line)] == [new]


def test_a_first_push_scans_the_first_commit_too(repo, git, tmp_path):
    commit(git, repo, {"a.md": home() + "\n"})
    result = push_scan(repo, git, "main", remote_sha=ZERO)  # no remote at all
    assert result.commits == 2 and [f.path for f in result.findings] == ["a.md"]


def test_a_deleted_ref_and_a_remote_commit_not_fetched(repo, git, remote):
    new = commit(git, repo, {"a.md": home() + "\n"})
    assert pushcheck.hook_commits(repo, "origin",
                                  f"(delete) {ZERO} refs/heads/gone {new}\n") == []
    unknown = "1234567890" * 4  # the remote moved on; this repository has not fetched it
    line = f"refs/heads/main {new} refs/heads/main {unknown}\n"
    assert pushcheck.hook_commits(repo, "origin", line) == [(new, 1)]
    with pytest.raises(PushcheckError, match="not a line of a pre-push hook"):
        pushcheck.hook_refs("refs/heads/main only-two\n")


def test_a_file_that_a_later_commit_removes_was_still_pushed(repo, git, remote):
    first = commit(git, repo, {"secret.env": "KEY=" + TOKENS["GitHub token"] + "\n"}, "oops")
    git(repo, "rm", "--quiet", "secret.env")
    git(repo, "commit", "--quiet", "-m", "remove it")
    result = push_scan(repo, git, "main")
    assert result.commits == 2
    assert [(f.commit, f.kind) for f in result.findings] == [(first, "token")]
    assert TOKENS["GitHub token"] not in result.findings[0].render()


def test_only_added_lines_are_scanned(repo, git, remote):
    commit(git, repo, {"old.md": "kept: " + PLANTED + "\nsecond\n"}, "public already")
    git(repo, "push", "--quiet", "origin", "main")
    commit(git, repo, {"old.md": "kept: " + PLANTED + "\nsecond, edited\nthird\n"})
    result = push_scan(repo, git, "main")
    assert (result.commits, result.files, result.lines, result.findings) == (1, 1, 2, [])


def test_logs_and_data_files_are_findings_by_their_names(repo, git, remote):
    new = commit(git, repo, {
        "docs/reports/demo.gate.log": "GATE demo: PASS\n",
        "build-notes/run.log": "x\n",
        "data/adsl.parquet": b"PAR1\x00\x00",
        "docs/define.xml": '<?xml version="1.0"?>\n<ODM FileOID="x"></ODM>\n',
        "name with space.md": "fine\n",
    })
    result = push_scan(repo, git, "main")
    assert sorted((f.path, f.kind, f.text) for f in result.findings) == [
        ("build-notes/run.log", "log file", "a log outside docs/reports/"),
        ("data/adsl.parquet", "data file", "study data or a study document in git"),
        ("docs/define.xml", "data file", "a Define-XML or other ODM file in git"),
    ]
    assert all(f.commit == new and f.line == 0 for f in result.findings)
    assert result.files == 5


def test_a_change_of_the_allow_list_is_named(repo, git, remote):
    new = commit(git, repo, {pushcheck.ALLOW_FILE: "user alice\n", "a.md": home() + "\n"})
    line = f"refs/heads/main {new} refs/heads/main {git(repo, 'rev-parse', 'origin/main')}\n"
    result = pushcheck.scan_commits(repo, pushcheck.hook_commits(repo, "origin", line))
    assert result.findings == []  # the list of the checkout allows the name
    assert result.notes == [f"note: {new[:12]} changes scripts/pushcheck-allow.txt: read what "
                            "it allows"]


def test_the_whole_tree_can_be_scanned(repo, git):
    commit(git, repo, {"a.md": "x\n" + home() + "\n", "b.log": "y\n", "bin.dat": b"\x00" + b"x"})
    result = pushcheck.scan_tree(repo, "HEAD", NONE)
    assert sorted((f.commit, f.path, f.line, f.kind) for f in result.findings) == [
        ("", "a.md", 2, "host path"), ("", "b.log", 0, "log file")]
    assert result.files == 4


def test_files_of_the_working_tree_are_scanned_before_a_commit(repo, capsys):
    """A finding in a commit stays in it: the scan can run on what is not yet committed."""
    clean, note, log = repo / "clean.md", repo / "notes" / "run.md", repo / "out" / "run.log"
    clean.write_text("nothing here\n", encoding="ascii")
    for path in (note, log):
        path.parent.mkdir()
    note.write_text("line one\nbuilt in " + PLANTED + "\n", encoding="ascii")
    log.write_text("a log\n", encoding="ascii")
    result = pushcheck.scan_files(repo, [clean, note, log], NONE)
    assert sorted((f.path, f.line, f.kind) for f in result.findings) == [
        ("notes/run.md", 2, "host path"), ("out/run.log", 0, "log file")]
    assert (result.files, result.lines) == (3, 4)
    assert pushcheck.main(["files", str(clean)], root=repo) == 0
    assert pushcheck.main(["files", str(clean), str(note)], root=repo) == 1
    assert "notes/run.md:2: host path: " in capsys.readouterr().out
    assert pushcheck.main(["files", str(repo / "none.md")], root=repo) == 2


# -- the name of the account (i70.account-name-word; ADR-034, fourth amendment) ------


@pytest.fixture(autouse=True)
def no_account(monkeypatch):
    """Every other test is held to the shapes alone, whoever runs it."""
    monkeypatch.setattr(pushcheck, "account_name", lambda: None)


@pytest.fixture
def alice(monkeypatch):
    monkeypatch.setattr(pushcheck, "account_name", lambda: "alice")


def test_the_account_name_is_found_as_a_word_and_never_printed(repo, git, remote, alice):
    """The name of the local account where it stands as a word, in a line with none of the
    shapes above. The finding says where, not the name nor how long it is: findings are
    pasted into reports."""
    held = ["asked alice about it", "alice", "(alice), alice's", "~/alice/notes", "by alice.",
            '"owner": "alice"', "alice:x:1000"]
    free = ["malice", "alices", "alice-2", "alice_b", "x-alice", "x_alice", "mr.alice", "Alice"]
    new = commit(git, repo, {"docs/a.md": "\n".join([*held, *free]) + "\n"})
    result = push_scan(repo, git, "main")
    assert [(f.commit, f.path, f.line, f.kind) for f in result.findings] == [
        (new, "docs/a.md", number, "account name") for number in range(1, len(held) + 1)]
    said = "\n".join(finding.render() for finding in result.findings)
    assert "alice" not in said and " 5 " not in said and "characters" not in said
    assert len({finding.text for finding in result.findings}) == 1


def test_a_file_named_after_the_account_is_found_and_its_name_masked(repo, git, remote, alice):
    """In the name of a file too, whatever the file holds; no finding of that file prints it."""
    commit(git, repo, {"notes/alice.md": "in " + home("bob") + "\n", "alice/x.dat": b"\x00y",
                       "notes/malice.md": "x\n", "alice.log": "x\n"})
    result = push_scan(repo, git, "main")
    assert sorted((f.path, f.line, f.kind) for f in result.findings) == [
        ("<user>.log", 0, "account name"), ("<user>.log", 0, "log file"),
        ("<user>/x.dat", 0, "account name"),
        ("notes/<user>.md", 0, "account name"), ("notes/<user>.md", 1, "host path")]
    assert "alice" not in "".join(finding.render() for finding in result.findings)


def test_no_line_the_scan_prints_holds_the_account_name(repo, git, alice, monkeypatch, capsys):
    """The summary and the errors name revisions, refs, remotes and paths (review of read-3d,
    R3D-1), and a finding of another kind beside the account's gives no length (R3D-2)."""
    commit(git, repo, {"a.md": "at " + home() + "/x\nmail " + address("alice") + "\n"
                       + unc("alice", "share") + "\n"})
    git(repo, "branch", "alice/topic")

    def said(code: int, *argv: str, stdin: str = "") -> str:
        monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
        assert pushcheck.main(list(argv), root=repo) == code, argv
        out = capsys.readouterr().out
        assert "alice" not in out and "<user>" in out, argv
        return out

    out = said(1, "tree", "alice/topic")
    assert "the tree of <user>/topic: 1 commit" in out
    assert "a.md:1: host path: a name under " in out and " 5 " not in out
    assert "characters" not in out
    for shape in ("e-mail address: <a name>@<a domain>", "UNC path: a share on <a host>"):
        assert shape in out
    said(1, "commits", "alice/topic")
    said(1, "hook", "/mnt/x/alice/bare.git", stdin=f"r {git(repo, 'rev-parse', 'HEAD')} r {ZERO}\n")
    said(2, "hook", "origin", stdin="refs/heads/alice/topic x\n")
    said(2, "commits", "alice/none")
    said(2, "tree", "alice/none")
    said(2, "folder", home() + "/none")
    said(2, "files", home() + "/none.md")

    def denied(*args, **more):
        raise PermissionError(13, "Permission denied", home() + "/a.md")
    # The second is read before the scan starts (R3D-9).
    for name in ("scan_tree", "load_allow"):
        with monkeypatch.context() as patch:
            patch.setattr(pushcheck, name, denied)
            assert "cannot scan: [Errno 13]" in said(2, "tree"), name


def test_every_scan_looks_for_the_account(repo, git, tmp_path, alice, capsys):
    commit(git, repo, {"a.md": "by alice\n"})
    folder = tmp_path / "out"
    folder.mkdir()
    (folder / "b.md").write_text("by alice\n", encoding="ascii")
    for result in (pushcheck.scan_tree(repo, "HEAD", NONE), pushcheck.scan_folder(folder),
                   pushcheck.scan_files(repo, [repo / "a.md"], NONE)):
        assert [finding.kind for finding in result.findings] == ["account name"]
    assert pushcheck.main(["tree"], root=repo) == 1
    assert "alice" not in capsys.readouterr().out
    # An account whose name is an ordinary word: its owner adds it to the allow-list.
    allow = Allow(frozenset({"alice"}))
    assert pushcheck.scan_tree(repo, "HEAD", allow).findings == []


def test_the_account_is_read_from_the_machine(monkeypatch, repo, capsys):
    """Under WSL the account is that of Windows, the last part of its home, and not root's;
    without that home nothing was shown to be clean (exit 2). Elsewhere it is the user's own,
    and root names no one."""
    import pwd
    from types import SimpleNamespace

    from specfirst.harness import runs

    monkeypatch.undo()
    read = pushcheck.account_name.__wrapped__
    monkeypatch.setattr(pushcheck, "is_wsl", lambda: True)
    monkeypatch.setattr(runs, "windows_home", lambda: Path("/mnt/c/Users") / "alice")
    assert read() == "alice"
    monkeypatch.setattr(runs, "windows_home", lambda: None)
    with pytest.raises(PushcheckError, match="the Windows home cannot be found"):
        read()
    monkeypatch.setattr(pushcheck, "account_name", read)
    assert pushcheck.main(["tree"], root=repo) == 2
    assert "pushcheck: cannot scan: the Windows home" in capsys.readouterr().out
    monkeypatch.setattr(pushcheck, "is_wsl", lambda: False)
    for name, wanted in (("alice", "alice"), ("root", None)):
        monkeypatch.setattr(pwd, "getpwuid", lambda uid, name=name: SimpleNamespace(pw_name=name))
        assert read() == wanted
    monkeypatch.setattr(pwd, "getpwuid", lambda uid: {}[uid])  # a user ID with no name
    assert read() is None


def test_a_folder_about_to_leave_the_machine(tmp_path):
    """An exported kit (PLAN.md section 8): no host path, no log; data is what it is made of."""
    (tmp_path / "data").mkdir()
    (tmp_path / "kit.yaml").write_text("id: demo\n")
    (tmp_path / "data" / "adsl.parquet").write_bytes(b"PAR1\x00")
    assert pushcheck.scan_folder(tmp_path).findings == []
    (tmp_path / "README.md").write_text("made in " + windows() + "\n")
    (tmp_path / "data" / "build.log").write_text("x\n")
    assert sorted((f.path, f.line, f.kind) for f in pushcheck.scan_folder(tmp_path).findings) == [
        ("README.md", 1, "host path"), ("data/build.log", 0, "log file")]


# -- the command, the hook and CI --------------------------------------------------


def test_the_command_exits_1_on_a_finding_and_2_when_it_cannot_scan(repo, git, remote,
                                                                    monkeypatch, capsys):
    new = commit(git, repo, {"a.md": home() + "\n"})
    old = git(repo, "rev-parse", "origin/main")
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"refs/heads/main {new} refs/heads/main {old}\n"))
    assert pushcheck.main(["hook", "origin", "an-address"], root=repo) == 1
    out = capsys.readouterr().out
    assert f"{new[:12]} a.md:1: host path: " in out and "alice" not in out
    assert "pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 1 finding" in out
    assert "pushcheck: FAIL." in out
    assert pushcheck.main(["commits", "origin/main..HEAD"], root=repo) == 1
    assert pushcheck.main(["commits", "origin/main"], root=repo) == 0
    assert pushcheck.main(["tree"], root=repo) == 1
    assert pushcheck.main(["tree", "origin/main"], root=repo) == 0
    monkeypatch.setattr(sys, "stdin", io.StringIO("not a hook line\n"))
    assert pushcheck.main(["hook", "origin"], root=repo) == 2
    assert pushcheck.main(["tree", "no-such-rev"], root=repo) == 2
    assert "pushcheck: cannot scan: " in capsys.readouterr().out
    # No name of a remote: `--remotes=` would leave out the commits of every remote.
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"refs/heads/main {new} refs/heads/main {old}"))
    assert pushcheck.main(["hook", ""], root=repo) == 2
    assert capsys.readouterr().out == ("pushcheck: cannot scan: the hook was called without the "
                                       "name of the remote\n")


@pytest.fixture
def hooked(repo, git, remote, root):
    """A checkout with the hook of this repository and a stand-in scripts/env.sh.

    The three files are not committed: the stand-in names folders of the
    machine the test runs on, and the hook reads them from the working tree.
    """
    (repo / "scripts" / "hooks").mkdir(parents=True)
    shutil.copy(root / "scripts" / "hooks" / "pre-push", repo / "scripts" / "hooks" / "pre-push")
    os.chmod(repo / "scripts" / "hooks" / "pre-push", 0o755)
    (repo / "scripts" / "env.sh").write_text(
        f'export PATH="{Path(sys.executable).parent}:$PATH"\n'
        f'export PYTHONPATH="{root / "src"}" PYTHONDONTWRITEBYTECODE=1\n'
        f'export SPECFIRST_ROOT="{repo}"\n', encoding="utf-8")
    (repo / "scripts" / "pushcheck-allow.txt").write_text("user <home>\n", encoding="ascii")
    commit(git, repo, {"ok.md": "a clean commit\n"}, "clean")

    def push(*more: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-c", "core.hooksPath=scripts/hooks", "push", *more,
                               "origin", "main"], cwd=repo, capture_output=True, text=True)

    return push


@pytest.mark.skipif(sys.platform != "linux", reason="the hook's own environment is Linux's")
def test_the_hook_stops_a_push_with_a_planted_path_and_lets_a_clean_one_through(
        repo, git, remote, hooked):
    done = hooked()
    assert done.returncode == 0, done.stdout + done.stderr  # a clean commit goes out
    assert ("pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 0 findings"
            in done.stdout + done.stderr)
    pushed = git(repo, "rev-parse", "origin/main")
    assert git(remote, "rev-parse", "main") == pushed

    new = commit(git, repo, {"notes/run.md": "built in " + PLANTED + "\n"})
    done = hooked()
    assert done.returncode != 0
    said = done.stdout + done.stderr
    assert f"{new[:12]} notes/run.md:1: host path: " in said and "pushcheck: FAIL." in said
    assert git(remote, "rev-parse", "main") == pushed  # nothing was sent

    done = hooked("--no-verify")  # the hook skipped: the push goes out
    assert done.returncode == 0 and git(remote, "rev-parse", "main") == new


@pytest.mark.skipif(sys.platform != "linux", reason="the hook's own environment is Linux's")
def test_the_hook_run_again_in_wsl_takes_the_remote_from_the_environment(
        repo, git, remote, hooked, tmp_path):
    """Windows git runs the hook a second time in WSL, without arguments (see the hook)."""
    new, old = git(repo, "rev-parse", "HEAD"), git(repo, "rev-parse", "origin/main")
    env = {name: value for name, value in os.environ.items() if name != "SPECFIRST_PUSH_REMOTE"}

    def again(**more: str) -> subprocess.CompletedProcess:
        # Started from another folder: the hook finds its checkout from its own place.
        return subprocess.run(["bash", str(repo / "scripts" / "hooks" / "pre-push")],
                              cwd=tmp_path, env={**env, **more}, capture_output=True, text=True,
                              input=f"refs/heads/main {new} refs/heads/main {old}\n")

    done = again(SPECFIRST_PUSH_REMOTE="origin")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 0 fi" in done.stdout
    done = again()  # the name was lost on the way: nothing is scanned, the push is stopped
    assert done.returncode == 2
    assert "cannot scan: the hook was called without the name of the remote" in done.stdout


def test_the_command_handed_to_wsl_holds_nothing_a_shell_reads_twice(root):
    """wsl.exe gives its command line to a shell: a `$@` in it arrives empty (ops-1)."""
    text = (root / pushcheck.HOOK).read_text(encoding="ascii")
    windows_part = text.split("MINGW*", 1)[1].split(";;", 1)[0]
    command = windows_part.split("exec wsl.exe", 1)[1]
    assert command.split(" -- ", 1)[1].split() == [chr(92), "bash", "scripts/hooks/pre-push"]
    assert 'export WSLENV="SPECFIRST_PUSH_REMOTE' in windows_part


def test_ci_fails_on_the_planted_path_when_the_hook_was_skipped(repo, git, remote, tmp_path,
                                                                monkeypatch, capsys):
    before = git(repo, "rev-parse", "origin/main")
    after = commit(git, repo, {"notes/run.md": "built in " + PLANTED + "\n"})
    git(repo, "push", "--quiet", "origin", "main")  # no hook is set here: it goes out
    event = tmp_path / "event.json"
    event.write_text(json.dumps({"ref": "refs/heads/main", "before": before, "after": after,
                                 "repository": {"default_branch": "main"}}))
    monkeypatch.setenv("GITHUB_EVENT_NAME", "push")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(event))
    assert pushcheck.main(["ci"], root=repo) == 1
    out = capsys.readouterr().out
    assert f"{after[:12]} notes/run.md:1: host path: " in out
    assert "pushcheck: the event 'push': 1 commit, 1 files, 1 lines scanned; 1 finding" in out
    monkeypatch.delenv("GITHUB_EVENT_PATH")
    assert pushcheck.main(["ci"], root=repo) == 2


def test_the_commits_of_a_ci_event(repo, git, remote):
    base = git(repo, "rev-parse", "main")
    main1 = commit(git, repo, {"m.md": "main moves\n"}, "main 1")
    git(repo, "push", "--quiet", "origin", "main")
    git(repo, "checkout", "--quiet", "-b", "track/x", base)
    t1 = commit(git, repo, {"t1.md": "one\n"}, "t1")
    git(repo, "merge", "--quiet", "--no-ff", "-m", "Merge main", "main")
    merge = git(repo, "rev-parse", "HEAD")
    t2 = commit(git, repo, {"t2.md": "two\n"}, "t2")
    repository = {"default_branch": "main"}

    def ids(name: str, event: dict) -> list[str] | None:
        found = pushcheck.ci_commits(repo, name, event)
        return None if found is None else [commit_id for commit_id, _ in found]

    # A new branch: its own commits and its merge, not main's.
    push = {"ref": "refs/heads/track/x", "before": ZERO, "after": t2, "repository": repository}
    assert ids("push", push) == [t1, merge, t2]
    # A later push of the branch: what came after the old tip.
    assert ids("push", {**push, "before": t1}) == [merge, t2]
    # A forced push whose old tip is not in the clone: the default branch still bounds it.
    assert ids("push", {**push, "before": "1234567890" * 4}) == [t1, merge, t2]
    # A push to main that merges the branch: the branch's commits are new to main.
    assert ids("push", {"ref": "refs/heads/main", "before": main1, "after": t2,
                        "repository": repository}) == [t1, merge, t2]
    assert ids("push", {**push, "after": ZERO}) == []  # the branch was deleted
    request = {"pull_request": {"base": {"sha": main1}, "head": {"sha": t2}}}
    assert ids("pull_request", request) == [t1, merge, t2]
    assert ids("workflow_dispatch", {}) is None


# -- the checks of the gate ops-1 --------------------------------------------------


def test_the_tree_check_fails_on_a_planted_path_in_the_tree(repo, git):
    said: list[str] = []
    assert pushcheck.tree_check(repo, said.append) is True
    assert said == ["pushcheck: the tree of HEAD: 1 commit, 1 files, 1 lines scanned; 0 findings"]
    commit(git, repo, {"notes.md": "see " + PLANTED + "\n"})
    said.clear()
    assert pushcheck.tree_check(repo, said.append) is False
    assert said[0].startswith("notes.md:1: host path: ") and "alice" not in "".join(said)


@pytest.fixture
def with_hook(repo, git, root) -> Path:
    """`repo` with the hook, the allow-list, a Makefile and a workflow that name the check."""
    for name in (pushcheck.HOOK, pushcheck.ALLOW_FILE):
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(root / name, repo / name)
    (repo / "Makefile").write_text(
        "hooks:\n\tgit config core.hooksPath scripts/hooks\n", encoding="ascii")
    (repo / ".github" / "workflows").mkdir(parents=True)
    (repo / ".github" / "workflows" / "ci.yml").write_text(
        "      - run: .venv/bin/python -m specfirst.pushcheck ci\n", encoding="ascii")
    git(repo, "add", "-A")
    git(repo, "update-index", "--chmod=+x", pushcheck.HOOK)
    git(repo, "commit", "--quiet", "-m", "the hook")
    return repo


def hook_problems(repo: Path) -> list[str]:
    said: list[str] = []
    ok = pushcheck.hook_check(repo, said.append)
    problems = [line for line in said if line.startswith("hook: ") and "problems" not in line]
    assert ok is (not problems)
    return problems


def test_the_hook_check_passes_on_the_hook_as_it_is_installed(with_hook):
    said: list[str] = []
    assert pushcheck.hook_check(with_hook, said.append) is True
    assert said[0] == "scripts/hooks/pre-push: mode 100755 in the index"
    assert said[-1] == "hook: 0 problems"


def test_the_hook_check_fails_on_a_hook_git_would_not_run(with_hook, git):
    git(with_hook, "update-index", "--chmod=-x", pushcheck.HOOK)
    assert hook_problems(with_hook) == [
        "hook: scripts/hooks/pre-push is not executable in the index: git on Linux would not "
        "run it (git update-index --chmod=+x)"]


def test_the_hook_check_fails_on_a_hook_that_does_not_parse(with_hook):
    (with_hook / pushcheck.HOOK).write_text("#!/bin/bash\nif true; then\n", encoding="ascii")
    problems = hook_problems(with_hook)
    assert len(problems) == 1 and problems[0].startswith("hook: bash -n scripts/hooks/pre-push: ")


def test_the_hook_check_fails_when_nothing_turns_the_hook_on_or_repeats_it(with_hook):
    (with_hook / "Makefile").write_text("install:\n\tbash env/install.sh\n", encoding="ascii")
    (with_hook / ".github" / "workflows" / "ci.yml").write_text("jobs: {}\n", encoding="ascii")
    assert hook_problems(with_hook) == [
        "hook: Makefile does not hold `git config core.hooksPath scripts/hooks`",
        "hook: .github/workflows/ci.yml does not hold `specfirst.pushcheck ci`"]


def test_the_hook_check_fails_on_an_allow_list_that_cannot_be_read(with_hook):
    allow = with_hook / pushcheck.ALLOW_FILE
    allow.write_text("user <name>\n", encoding="ascii")
    assert hook_problems(with_hook) == [
        "hook: scripts/pushcheck-allow.txt lacks the placeholders <home> and <task>"]
    allow.write_text("anyone alice\n", encoding="ascii")
    assert len(hook_problems(with_hook)) == 1
