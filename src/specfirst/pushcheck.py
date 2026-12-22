"""`specfirst pushcheck`: what a push sends holds no host path, secret or data file.

PLAN.md section 2.1, rule 6: a pushed file holds no credential, no token
and no local user path (issue #49, docs/decisions/ADR-034.md). The scan
reads only what a push adds:

- the commits are those the remote does not have yet. A commit that is on
  a remote-tracking ref of the remote is never scanned again, so a branch
  rebased on `main`, or one that merged `main`, is not held to what `main`
  already published;
- of a commit, the lines it adds and the files it adds or changes. Of a
  merge, the lines that are in none of its parents.

It looks for:

- host paths: a home folder with a user's name (`/home/<name>`,
  `/Users/<name>`, a Windows `Users` folder with a name in any spelling of
  the drive), and UNC paths;
- token shapes: private key blocks, and the prefixes of common API keys and
  access tokens;
- e-mail addresses other than a noreply address;
- the name of the local account where it stands as a word, in a line or in the name of
  a file (`account_name`: read when the scan runs, written nowhere);
- study data and study documents, by `specfirst.kit.tracked_data_problems`;
- log files outside docs/reports/.

scripts/pushcheck-allow.txt holds the safe placeholders, and the name of an account
that is an ordinary word (its owner adds it). A finding names the commit, the file and
the line; the name, the address or the secret itself is not printed, since reports quote
this output. In what the command prints `<user>` stands for the account's name, a usage
error of its arguments and a name behind an escape (`\\n`) aside.

    specfirst pushcheck hook REMOTE [URL]   the pre-push hook: ref lines on standard input
    specfirst pushcheck commits REV...      the commits `git rev-list REV...` gives
    specfirst pushcheck tree [REV]          every file of a commit, as if all were new
    specfirst pushcheck files FILE...       files of the working tree, before a commit
    specfirst pushcheck folder DIR         the files of a folder (an exported kit)
    specfirst pushcheck ci                  the event of a GitHub Actions run

Exit 0: nothing found. Exit 1: findings. Exit 2: the scan could not run.
Not covered: commit messages and the names in them, the name of a pushed ref, a secret
without one of the known shapes, anything encoded or compressed; the account's name in
another case, or joined to a word by `-`, `_` or a `.` before it, and in CI any account's
but the runner's.
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from specfirst.paths import git_env, repo_root
from specfirst.resources import is_wsl

ALLOW_FILE = "scripts/pushcheck-allow.txt"
REPORTS = "docs/reports/"
LOG_SUFFIXES = (".log",)


class PushcheckError(RuntimeError):
    """The scan could not run. A push is stopped: nothing was shown to be clean."""


# -- the allow-list ----------------------------------------------------------------

ALLOW_KINDS = ("user", "host", "email")


@dataclass(frozen=True)
class Allow:
    user: frozenset[str] = frozenset()   # names in a home folder that name no person
    host: frozenset[str] = frozenset()   # hosts of a UNC path that name no machine
    email: frozenset[str] = frozenset()  # addresses that reach no person


def parse_allow(text: str, where: str = ALLOW_FILE) -> Allow:
    """One entry per line, `<kind> <value>`; `#` starts a comment line."""
    found: dict[str, set[str]] = {kind: set() for kind in ALLOW_KINDS}
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        kind, _, value = line.strip().partition(" ")
        if kind not in found or not value.strip():
            raise PushcheckError(f"{where}:{number}: not `<kind> <value>` with a kind of "
                                 f"{', '.join(ALLOW_KINDS)}")
        found[kind].add(value.strip())
    return Allow(frozenset(found["user"]), frozenset(found["host"]),
                 frozenset(value.lower() for value in found["email"]))


def load_allow(root: Path) -> Allow:
    path = root / ALLOW_FILE
    if not path.is_file():
        return Allow()
    return parse_allow(path.read_text(encoding="ascii"), ALLOW_FILE)


# -- what a line may not hold ------------------------------------------------------

# A name in a home folder. The characters of a placeholder are part of it, so
# that `<home>` is found and then allowed by the list, not passed over.
_NAME = r"[A-Za-z0-9._<>{}$%-]+"
_SEP = r"(?:\\{1,4}|/)"  # a path separator as Windows, JSON and source code spell it

# A home folder with a name: the `Users` folder of a Windows drive, written
# with backslashes, doubled backslashes or `/`, in any case, as Windows ignores
# it; the same folder seen from WSL (under `/mnt/<drive>`) or from Git Bash
# (under `/<drive>`), in any case too; `/home` of Linux, also behind a share
# of WSL written with backslashes; `/Users` of macOS. A bare `/users/` is not
# a folder of a machine often enough (web paths) to be held to it.
HOST_PATH = re.compile(
    rf"(?:[A-Za-z]:{_SEP}(?i:users){_SEP}|(?:/mnt)?/[A-Za-z]/(?i:users)/"
    rf"|(?:(?:/mnt)?/[A-Za-z])?{_SEP}home{_SEP}|/Users/)({_NAME})")

# A share of a host: two backslashes, the host, one backslash, the share; or
# the same with every backslash doubled, as JSON and source code write it (no
# example here: this file is scanned too). Two backslashes, a word and two
# more are not a host: that is how they write one backslash on each side of a
# folder. Not after a backslash, a word or a placeholder either.
_HOST = r"([A-Za-z0-9][A-Za-z0-9._$-]*)"
_SHARE = r"(?=[A-Za-z0-9$_{<])"
UNC_PATH = re.compile(
    rf"(?<![\\\w.:/<>-])(?:\\\\\\\\{_HOST}\\\\{_SHARE}|\\\\{_HOST}\\{_SHARE})")

EMAIL = re.compile(
    r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+)@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,24})"
    r"(?![A-Za-z0-9-])")
_NOREPLY = re.compile(r"^(?:no-?reply|donotreply)$|(?:^|[.+-])no-?reply$", re.I)

# Shapes that the services publish for their own secret scanning. The name is
# printed, the match never.
TOKENS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private key block", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----")),
    ("AWS access key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI API key", re.compile(r"\bsk-(?:proj-[A-Za-z0-9_-]{20,}|[A-Za-z0-9]{32,})")),
    ("Slack token", re.compile(r"\bxox[abeoprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
    ("GitLab token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}")),
    ("Hugging Face token", re.compile(r"\bhf_[A-Za-z0-9]{30,}")),
    ("npm token", re.compile(r"\bnpm_[A-Za-z0-9]{36}")),
    ("PyPI token", re.compile(r"\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{20,}")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{16,}")),
    ("JSON web token", re.compile(
        r"\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("bearer token", re.compile(
        r"(?i)\bauthorization\s*[:=]\s*[\"']?bearer\s+[A-Za-z0-9._~+/-]{20,}")),
)

# A cheap test first: most lines hold none of these.
_TRIGGER = re.compile(
    r"(?i:users)|home[/\\]|@|\\\\|-----BEGIN|AKIA|ASIA|gh[pousr]_|github_pat_|sk-|xox|AIza|glpat-|hf_"
    r"|npm_|pypi-|_live_|eyJ|[Bb]earer|BEARER")


@dataclass(frozen=True)
class Finding:
    commit: str  # empty for a tree or a folder
    path: str
    line: int    # 0: the file as a whole
    kind: str
    text: str

    def render(self) -> str:
        where = f"{self.path}:{self.line}" if self.line else self.path
        commit = f"{self.commit[:12]} " if self.commit else ""
        return f"{commit}{where}: {self.kind}: {self.text}"


def _in_web_address(line: str, start: int) -> bool:
    """Whether the match is the path of an http address, not a path of a machine."""
    return re.search(r"https?://[^\s\"'<>]*$", line[:start]) is not None


def _letters(count: int) -> str:
    return f"{count} character{'s' if count != 1 else ''}"


def scan_line(line: str, allow: Allow) -> list[tuple[str, str]]:
    """What a line holds that may not be pushed, as (kind, words that do not repeat it): of a
    name, a host or an address not its length either, since it can be the local account's."""
    if _TRIGGER.search(line) is None:
        return []
    found: list[tuple[str, str]] = []
    for match in HOST_PATH.finditer(line):
        name = match.group(1).rstrip(".")
        if name in allow.user or _in_web_address(line, match.start()):
            continue
        start = line[match.start():match.start(1)]
        # The name comes first: the output of the scan is quoted in reports, and
        # a folder followed by a placeholder of our own would be found again.
        found.append(("host path", f"a name under {start}"))
    for match in UNC_PATH.finditer(line):
        host = match.group(1) or match.group(2)
        if host not in allow.host:
            found.append(("UNC path", "a share on <a host>"))
    for match in EMAIL.finditer(line):
        local, domain = match.group(1), match.group(2).lower()
        address = f"{local}@{domain}".lower()
        if (_NOREPLY.search(local) or domain.endswith("noreply.github.com")
                or address in allow.email or domain.split(".")[0].isdigit()):
            continue
        found.append(("e-mail address", "<a name>@<a domain>"))
    for name, pattern in TOKENS:
        for match in pattern.finditer(line):
            found.append(("token", f"{name}, {_letters(len(match.group(0)))}"))
    return found


ACCOUNT = "<user>"  # what stands for the name of an account in what is printed or kept


@functools.lru_cache(maxsize=1)
def account_name() -> str | None:
    """The name of the local account, which no pushed file holds as a word: under WSL the
    last part of the Windows home (the account there is another, mostly root), elsewhere the
    user's own. None for root and for a user ID without a name: neither names a person."""
    if is_wsl():
        from specfirst.harness.runs import windows_home

        home = windows_home()
        if home is None or not home.name:
            raise PushcheckError("the Windows home cannot be found from WSL (cmd.exe, "
                                 "%USERPROFILE%), so the name of the account is not known")
        return home.name
    import pwd

    try:
        name = pwd.getpwuid(os.getuid()).pw_name
    except KeyError:
        return None
    return None if name in ("", "root") else name


def account_word(name: str) -> re.Pattern[str]:
    """The name where it stands as a word (the rule of the keep of a run too)."""
    return re.compile(rf"(?<![A-Za-z0-9_.-]){re.escape(name)}(?![A-Za-z0-9_-])")


def _account(allow: Allow) -> re.Pattern[str] | None:
    name = account_name()
    return None if name is None or name in allow.user else account_word(name)


def _printer(name: str | None) -> Callable[[str], None]:
    """`print` for the command: the account's name is written ACCOUNT where it stands as a
    word, in the names of revisions, refs, remotes and paths of the summary and the errors."""
    return print if name is None else lambda line: print(account_word(name).sub(ACCOUNT, line))


def _with_account(findings: list[Finding], commit: str, names: Iterable[str],
                  account: re.Pattern[str] | None) -> list[Finding]:
    """The findings of the files `names`, and one for each name that holds the account's;
    in every path the account's name is written ACCOUNT."""
    if account is None:
        return findings
    named = [Finding(commit, name, 0, "account name", "the name of the local account, in the "
                     "name of the file") for name in names if account.search(name)]
    return [replace(finding, path=account.sub(ACCOUNT, finding.path),
                    text=account.sub(ACCOUNT, finding.text))
            for finding in (*findings, *named)]


def is_binary(data: bytes) -> bool:
    """git's own rule: a NUL byte near the start."""
    return b"\0" in data[:8000]


def scan_text(commit: str, path: str, lines: Iterable[tuple[int, str]], allow: Allow,
              account: re.Pattern[str] | None = None) -> list[Finding]:
    found = []
    for number, line in lines:
        found += [Finding(commit, path, number, kind, text)
                  for kind, text in scan_line(line, allow)]
        if account is not None and account.search(line):
            found.append(Finding(commit, path, number, "account name",
                                 "the name of the local account, as a word"))
    return found


def is_log(path: str) -> bool:
    return path.lower().endswith(LOG_SUFFIXES)


def name_findings(commit: str, paths: Iterable[str], logs_allowed_in: str | None = REPORTS
                  ) -> list[Finding]:
    """Log files outside docs/reports/ (anywhere, when no folder may hold one)."""
    return [Finding(commit, path, 0, "log file",
                    "a log outside docs/reports/" if logs_allowed_in else "a log")
            for path in paths
            if is_log(path) and not (logs_allowed_in and path.startswith(logs_allowed_in))]


# -- git ---------------------------------------------------------------------------


class Git:
    """git in a checkout, also one that the other operating system's git made."""

    def __init__(self, root: Path):
        self.root = root
        self.env = {**os.environ, **git_env(root)}
        self._batch: subprocess.Popen[bytes] | None = None

    def run(self, *args: str, check: bool = True) -> bytes:
        done = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=self.root,
                              env=self.env, capture_output=True)
        if check and done.returncode != 0:
            message = done.stderr.decode("utf-8", "replace").strip()
            raise PushcheckError(f"git {' '.join(args[:3])} failed: {message}")
        return done.stdout if done.returncode == 0 else b""

    def text(self, *args: str) -> str:
        return self.run(*args).decode("utf-8", "surrogateescape")

    def has_commit(self, name: str) -> bool:
        done = subprocess.run(["git", "cat-file", "-e", f"{name}^{{commit}}"], cwd=self.root,
                              env=self.env, capture_output=True)
        return done.returncode == 0

    def blob(self, name: str) -> bytes | None:
        """The bytes of an object, by `<commit>:<path>` or by ID; None when it is no blob."""
        if self._batch is None:
            self._batch = subprocess.Popen(["git", "cat-file", "--batch"], cwd=self.root,
                                           env=self.env, stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE)
        batch = self._batch
        assert batch.stdin is not None and batch.stdout is not None
        if "\n" in name:
            raise PushcheckError(f"a file name with a line break: {name!r}")
        batch.stdin.write(name.encode("utf-8", "surrogateescape") + b"\n")
        batch.stdin.flush()
        header = batch.stdout.readline().decode("utf-8", "replace").split()
        if len(header) < 3 or not header[-1].isdigit():
            return None  # "<name> missing"
        data = batch.stdout.read(int(header[-1]))
        batch.stdout.read(1)
        return data if header[-2] == "blob" else None

    def close(self) -> None:
        if self._batch is not None:
            assert self._batch.stdin is not None
            self._batch.stdin.close()
            self._batch.wait()
            self._batch = None


_ZERO = re.compile(r"^0+$")
_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
_COMBINED_HUNK = re.compile(r"^@@@+ (?:-\d+(?:,\d+)? )+\+(\d+)(?:,\d+)? @@@+")
_PATCH = ("-p", "-U0", "--no-color", "--no-ext-diff", "--no-textconv")


def _unquote(name: str) -> str:
    """A path as a diff header gives it: in double quotes when it holds special characters."""
    if not (name.startswith('"') and name.endswith('"')):
        return name
    raw = name[1:-1].encode("utf-8", "surrogateescape").decode("unicode_escape")
    return raw.encode("latin-1", "replace").decode("utf-8", "surrogateescape")


def added_lines(git: Git, commit: str, parents: int) -> tuple[list[str], dict[str, list]]:
    """The files a commit adds or changes, and per file the lines it adds as (number, text).

    A merge adds the lines that are in none of its parents: those of its own
    changes, not those that came with either side.
    """
    if parents > 1:
        names = [name for name in git.text(
            "diff-tree", "-c", "-r", "--no-commit-id", "--name-only", "-z", commit).split("\0")
            if name]
        patch = git.run("diff-tree", "--cc", "-r", "--no-commit-id", *_PATCH, commit)
        return names, _combined(patch.decode("utf-8", "replace"), parents)
    raw = git.text("diff-tree", "-r", "--root", "--no-renames", "--no-commit-id",
                   "--name-status", "-z", commit).split("\0")
    entries = [(status, name) for status, name in zip(raw[0::2], raw[1::2], strict=False)
               if status]
    patch = git.run("diff-tree", "-r", "--root", "--no-renames", "--no-commit-id", *_PATCH,
                    commit).decode("utf-8", "replace")
    sections = _sections(patch, "diff --git ")
    if len(sections) != len(entries):
        raise PushcheckError(f"commit {commit[:12]}: {len(entries)} changed files but "
                             f"{len(sections)} sections in its patch")
    names, lines = [], {}
    for (status, name), section in zip(entries, sections, strict=True):
        if status.startswith("D"):
            continue
        names.append(name)
        lines[name] = _plus_lines(section)
    return names, lines


def _sections(patch: str, start: str) -> list[list[str]]:
    sections: list[list[str]] = []
    for line in patch.split("\n"):
        if line.startswith(start):
            sections.append([])
        elif sections:
            sections[-1].append(line)
    return sections


def _plus_lines(section: list[str]) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    number = 0
    inside = False
    for line in section:
        match = _HUNK.match(line)
        if match:
            number, inside = int(match.group(1)), True
        elif inside and line.startswith("+"):
            found.append((number, line[1:]))
            number += 1
    return found


def _combined(patch: str, parents: int) -> dict[str, list]:
    lines: dict[str, list] = {}
    current: list[tuple[int, str]] | None = None
    number = 0
    inside = False
    for line in patch.split("\n"):
        if line.startswith(("diff --cc ", "diff --combined ")):
            current = lines.setdefault(_unquote(line.split(" ", 2)[2]), [])
            inside = False
            continue
        if current is None:
            continue
        match = _COMBINED_HUNK.match(line)
        if match:
            number, inside = int(match.group(1)), True
        elif inside and len(line) >= parents:
            marks = line[:parents]
            if "-" in marks:
                continue  # a line of a parent that the merge does not hold
            if marks == "+" * parents:
                current.append((number, line[parents:]))
            number += 1
    return lines


def rev_list(git: Git, *args: str) -> list[tuple[str, int]]:
    """Commits as (ID, number of parents), oldest first."""
    found = []
    for line in git.text("rev-list", "--parents", "--reverse", *args).splitlines():
        ids = line.split()
        if ids:
            found.append((ids[0], len(ids) - 1))
    return found


def pushed_commits(git: Git, remote: str, local: str, remote_sha: str) -> list[tuple[str, int]]:
    """What a push of `local` sends to a ref of `remote` that stands at `remote_sha`.

    `git rev-list <local> --not <remote sha> --remotes=<remote>`; for a new
    branch there is no remote commit to leave out. A remote commit that this
    repository has not fetched cannot be named and is left out of the
    command: the remote-tracking refs still bound the scan. A remote with no
    remote-tracking ref (a push to an address) is bounded by all of them.
    """
    if _ZERO.match(local):
        return []  # the push deletes the ref
    known = [] if _ZERO.match(remote_sha) or not git.has_commit(remote_sha) else [remote_sha]
    bound = f"--remotes={remote}"
    if not git.run("for-each-ref", "--count=1", "--format=%(refname)",
                   f"refs/remotes/{remote}/", check=False).strip():
        # A push to an address, or to a remote never fetched, has no ref of its
        # own: what any remote-tracking ref holds is published already.
        bound = "--remotes"
    return rev_list(git, local, "--not", *known, bound)


# -- the scans ---------------------------------------------------------------------


@dataclass
class Result:
    findings: list[Finding]
    commits: int = 0
    files: int = 0
    lines: int = 0
    notes: list[str] | None = None


def _data_findings(commit: str, folder: Path, names: list[str]) -> list[Finding]:
    """`specfirst.kit.tracked_data_problems` on the files of a commit, written to a folder."""
    try:
        from specfirst import kit
    except ImportError as error:
        raise PushcheckError(f"the data check needs the environment of the checkout "
                             f"({error}); run make install") from None
    found = []
    for problem in kit.tracked_data_problems(folder, names):
        path, _, words = problem.partition(": ")
        found.append(Finding(commit, path, 0, "data file", words))
    return found


def _write(folder: Path, name: str, data: bytes) -> None:
    target = folder / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def _manifests(git: Git, commit: str) -> list[str]:
    """What the data check reads besides the files themselves: the pins of the commit."""
    listed = git.text("ls-tree", "-r", "--name-only", "-z", commit, "--", "kits",
                      "third_party/sources.yaml").split("\0")
    return [name for name in listed
            if name == "third_party/sources.yaml"
            or (name.startswith("kits/") and name.count("/") == 2 and name.endswith("/kit.yaml"))]


def scan_commits(root: Path, commits: Sequence[tuple[str, int]], allow: Allow | None = None
                 ) -> Result:
    """The lines and files that the commits add, each commit on its own."""
    allow = load_allow(root) if allow is None else allow
    account = _account(allow)
    git = Git(root)
    result = Result([], notes=[])
    assert result.notes is not None
    try:
        for commit, parents in commits:
            names, lines = added_lines(git, commit, parents)
            result.commits += 1
            result.files += len(names)
            found = name_findings(commit, names)
            for name in names:
                added = lines.get(name, [])
                result.lines += len(added)
                found += scan_text(commit, name, added, allow, account)
            if ALLOW_FILE in names:
                result.notes.append(f"note: {commit[:12]} changes {ALLOW_FILE}: read what "
                                    "it allows")
            if names:
                with tempfile.TemporaryDirectory(prefix="specfirst-pushcheck-") as scratch:
                    folder = Path(scratch)
                    for name in sorted(set(names) | set(_manifests(git, commit))):
                        data = git.blob(f"{commit}:{name}")
                        if data is not None:  # not a submodule or a folder
                            _write(folder, name, data)
                    found += _data_findings(commit, folder, names)
            result.findings += _with_account(found, commit, names, account)
    finally:
        git.close()
    return result


def _numbered(data: bytes) -> Iterator[tuple[int, str]]:
    return enumerate(data.decode("utf-8", "replace").split("\n"), start=1)


def scan_tree(root: Path, rev: str = "HEAD", allow: Allow | None = None) -> Result:
    """Every file of a commit, each line as if the commit had added it."""
    allow = load_allow(root) if allow is None else allow
    account = _account(allow)
    git = Git(root)
    result = Result([], commits=1, notes=[])
    try:
        commit = git.text("rev-parse", "--verify", f"{rev}^{{commit}}").strip()
        names = [name for name in git.text("ls-tree", "-r", "--name-only", "-z",
                                           commit).split("\0") if name]
        with tempfile.TemporaryDirectory(prefix="specfirst-pushcheck-") as scratch:
            folder = Path(scratch)
            files = []
            for name in names:
                data = git.blob(f"{commit}:{name}")
                if data is None:
                    continue
                files.append(name)
                _write(folder, name, data)
                if not is_binary(data):
                    result.findings += scan_text("", name, _numbered(data), allow, account)
                    result.lines += data.count(b"\n")
            result.files = len(files)
            result.findings += name_findings("", files)
            result.findings += _data_findings("", folder, files)
            result.findings = _with_account(result.findings, "", files, account)
    finally:
        git.close()
    return result


def scan_folder(folder: Path, allow: Allow | None = None) -> Result:
    """The files of a folder that is about to leave the machine, such as an exported kit.

    Host paths, tokens and e-mail addresses in every text file, and no log
    at all. Data files are what a kit is made of: they are not findings here.
    """
    allow = Allow() if allow is None else allow
    account = _account(allow)
    result = Result([], notes=[])
    names = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*")
                   if path.is_file())
    for name in names:
        data = (folder / name).read_bytes()
        if not is_binary(data):
            result.findings += scan_text("", name, _numbered(data), allow, account)
            result.lines += data.count(b"\n")
    result.files = len(names)
    result.findings += name_findings("", names, logs_allowed_in=None)
    result.findings = _with_account(result.findings, "", names, account)
    return result


def scan_files(root: Path, paths: Sequence[Path], allow: Allow | None = None) -> Result:
    """Files of the working tree, each line as if a commit added it: before the commit.

    A finding in a commit stays in that commit; this is the scan to run on
    what is about to be committed. The data check is left to the scans of
    commits, which have the pins of the commit to read.
    """
    allow = load_allow(root) if allow is None else allow
    account = _account(allow)
    result = Result([], notes=[])
    names = []
    for path in paths:
        if not path.is_file():
            raise PushcheckError(f"no file {path}")
        try:
            name = path.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            name = path.as_posix()
        names.append(name)
        data = path.read_bytes()
        if not is_binary(data):
            result.findings += scan_text("", name, _numbered(data), allow, account)
            result.lines += data.count(b"\n")
    result.files = len(names)
    result.findings += name_findings("", names)
    result.findings = _with_account(result.findings, "", names, account)
    return result


# -- the callers -------------------------------------------------------------------


def hook_refs(text: str) -> list[tuple[str, str, str, str]]:
    """The lines git gives a pre-push hook: local ref, local ID, remote ref, remote ID."""
    refs = []
    for line in text.splitlines():
        fields = line.split()
        if len(fields) == 4:
            refs.append((fields[0], fields[1], fields[2], fields[3]))
        elif fields:
            raise PushcheckError(f"not a line of a pre-push hook: {line!r}")
    return refs


def hook_commits(root: Path, remote: str, text: str) -> list[tuple[str, int]]:
    git = Git(root)
    found: dict[str, int] = {}
    for _local_ref, local, _remote_ref, remote_sha in hook_refs(text):
        for commit, parents in pushed_commits(git, remote, local, remote_sha):
            found.setdefault(commit, parents)
    return list(found.items())


def ci_commits(root: Path, event_name: str, event: dict) -> list[tuple[str, int]] | None:
    """The commits of a GitHub Actions event; None when the event names none.

    A pull request: its head, not its base. A push: the new tip, not the old
    one and, off the default branch, not the default branch. The other
    remote-tracking refs are not used here: at the time the job runs they may
    already hold the commits of this very push.
    """
    git = Git(root)
    if event_name in ("pull_request", "pull_request_target"):
        request = event["pull_request"]
        return rev_list(git, request["head"]["sha"], "--not", request["base"]["sha"])
    if event_name != "push":
        return None
    after, before = event.get("after", ""), event.get("before", "")
    if not after or _ZERO.match(after):
        return []
    left_out = [before] if before and not _ZERO.match(before) and git.has_commit(before) else []
    default = (event.get("repository") or {}).get("default_branch", "main")
    if event.get("ref") != f"refs/heads/{default}":
        tracking = f"refs/remotes/origin/{default}"
        if git.has_commit(tracking):
            left_out.append(tracking)
    return rev_list(git, after, "--not", *left_out) if left_out else rev_list(git, after)


def report(result: Result, what: str, out: Callable[[str], None] = print) -> int:
    for finding in sorted(result.findings, key=lambda f: (f.commit, f.path, f.line, f.kind)):
        out(finding.render())
    for note in result.notes or []:
        out(note)
    out(f"pushcheck: {what}: {result.commits} commit{'s' if result.commits != 1 else ''}, "
        f"{result.files} files, {result.lines} lines scanned; "
        f"{len(result.findings)} finding{'s' if len(result.findings) != 1 else ''}")
    if result.findings:
        out(f"pushcheck: FAIL. A placeholder that names no one goes in {ALLOW_FILE}; "
            "anything else is taken out of the commit before it is pushed.")
        return 1
    return 0


# -- the checks of the gate ops-1 --------------------------------------------------

HOOK = "scripts/hooks/pre-push"


def tree_check(root: Path, out: Callable[[str], None] = print) -> bool:
    """The whole tree of the commit under test passes the scan: no finding to explain away."""
    return report(scan_tree(root, "HEAD"), "the tree of HEAD", out) == 0


def hook_check(root: Path, out: Callable[[str], None] = print) -> bool:
    """The hook is a file git will run, and what turns it on and what repeats it are there."""
    problems = []
    listed = Git(root).text("ls-files", "-s", "--", HOOK).split()
    mode = listed[0] if listed else "not tracked"
    out(f"{HOOK}: mode {mode} in the index")
    if mode != "100755":
        problems.append(f"{HOOK} is not executable in the index: git on Linux would not run it "
                        "(git update-index --chmod=+x)")
    parsed = subprocess.run(["bash", "-n", str(root / HOOK)], capture_output=True, text=True)
    if parsed.returncode != 0:
        problems.append(f"bash -n {HOOK}: {parsed.stderr.strip()}")
    try:
        allow = load_allow(root)
        out(f"{ALLOW_FILE}: {len(allow.user)} names, {len(allow.host)} hosts, "
            f"{len(allow.email)} addresses")
        if not {"<home>", "<task>"} <= allow.user:
            problems.append(f"{ALLOW_FILE} lacks the placeholders <home> and <task>")
    except (OSError, PushcheckError) as error:
        problems.append(str(error))
    for name, needed in (("Makefile", "git config core.hooksPath scripts/hooks"),
                         (".github/workflows/ci.yml", "specfirst.pushcheck ci")):
        if needed not in (root / name).read_text(encoding="ascii"):
            problems.append(f"{name} does not hold `{needed}`")
    for problem in problems:
        out(f"hook: {problem}")
    out(f"hook: {len(problems)} problems")
    return not problems


def main(argv: Sequence[str] | None = None, root: Path | None = None) -> int:
    parser = argparse.ArgumentParser(prog="specfirst pushcheck",
                                     description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    p_hook = commands.add_parser("hook", help="the pre-push hook; ref lines on standard input")
    p_hook.add_argument("remote")
    p_hook.add_argument("url", nargs="?")
    p_commits = commands.add_parser("commits", help="the commits of `git rev-list REV...`")
    p_commits.add_argument("revs", nargs="+", metavar="REV")
    p_tree = commands.add_parser("tree", help="every file of a commit, as if all were new")
    p_tree.add_argument("rev", nargs="?", default="HEAD")
    p_folder = commands.add_parser("folder", help="the files of a folder (an exported kit)")
    p_folder.add_argument("folder", type=Path)
    p_files = commands.add_parser("files", help="files of the working tree, before a commit")
    p_files.add_argument("paths", nargs="+", type=Path, metavar="FILE")
    commands.add_parser("ci", help="the commits of the GitHub Actions event")
    args = parser.parse_args(argv)
    out: Callable[[str], None] = print
    try:
        root = repo_root() if root is None else root
        account = account_name()
        out = _printer(account)  # before the allow-list: an error of reading it names a path
        if account in load_allow(root).user:
            out = print
        if args.command == "hook":
            if not args.remote.strip():
                # `--remotes=` with no name would leave out the commits of every remote.
                raise PushcheckError("the hook was called without the name of the remote")
            commits = hook_commits(root, args.remote, sys.stdin.read())
            return report(scan_commits(root, commits), f"push to {args.remote}", out)
        if args.command == "commits":
            commits = rev_list(Git(root), *args.revs)
            return report(scan_commits(root, commits), " ".join(args.revs), out)
        if args.command == "tree":
            return report(scan_tree(root, args.rev), f"the tree of {args.rev}", out)
        if args.command == "folder":
            if not args.folder.is_dir():
                raise PushcheckError(f"no folder {args.folder}")
            return report(scan_folder(args.folder, load_allow(root)), "the folder", out)
        if args.command == "files":
            return report(scan_files(root, args.paths), "the named files", out)
        name = os.environ.get("GITHUB_EVENT_NAME", "")
        path = os.environ.get("GITHUB_EVENT_PATH", "")
        if not name or not path:
            raise PushcheckError("ci: GITHUB_EVENT_NAME and GITHUB_EVENT_PATH are not set")
        with open(path, encoding="utf-8") as handle:
            commits = ci_commits(root, name, json.load(handle))
        if commits is None:
            out(f"pushcheck: the event '{name}' names no commits; nothing scanned")
            return 0
        return report(scan_commits(root, commits), f"the event '{name}'", out)
    except (PushcheckError, OSError) as error:
        out(f"pushcheck: cannot scan: {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
