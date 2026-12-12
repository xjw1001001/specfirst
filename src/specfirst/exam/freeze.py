"""The code of a freeze (review N9 of exam-2; docs/decisions/ADR-041.md, the amendment of
2026-12-11): a sealed exam runs main as it is, but only while main's code is that of the
commit its freeze tag names, so that no state of main gives a sealed round whose code
differs from the frozen one. When the held paths are equal, running main is running the
tag (the amendment, item 4, says why the job does not check out the tag instead).

    held(path)                      fail closed: every path of the repository is held but
                                    the unheld ones: docs/ and kits/ (the round records,
                                    the seeds and the seen list, written after the tag:
                                    the job reads them as state), tests/, scripts/,
                                    .github/ but its workflows/exam.yml, and the texts of
                                    the top folder (UNHELD_TOP_FILES). A folder or a file
                                    added to the repository is held: the job runs
                                    `python -m` in the top folder, which imports a module
                                    there first (review P11-F1 of exam-2)
    hashes_of(repo, tag, names)     at the commit of `refs/tags/<tag>` of the git
                                    repository `repo`, its held paths exported into a
                                    temporary folder (`git archive`): the SHA-256 of each,
                                    and the hashes of ADR-031 (specfirst.harness.units) of
                                    each unit named, of the core reader and of the
                                    machine; None when the repository holds no such tag
    kits_problems(root, repo, tag)  `exam kits`, before any kit is written: every held
                                    path of the checkout `root` (its tracked files and
                                    those git does not ignore), every unit of its catalog
                                    (the default pair, as the kits are written), the core
                                    reader and the machine are the tag's
    record_problems(root, ...)      `exam record`, before a record is kept: the held paths
                                    again, and the hashes each round record names in its
                                    `conditions` (those of the checkout, to which
                                    `rounds.make` holds every run it scores)

A file is compared by its SHA-256 with every CRLF read as LF; a file on one side only
differs. Untracked files that a system or a tool leaves (the names ADR-031 leaves out, an
install's `*.egg-info`) do not count. The unit hashes are a second guard, and what a
record names. Each problem is a line of the job (`job.LINE_FORMS`) that names a part
(NAMED, or OTHER for a part that list does not name), a unit, the core reader or the
machine, never a path below a part or a hash. A branch is no freeze: only a tag names
one. The freeze tag is the owner's: they tag the commit of main that freezes the reader
and push the tag (docs/exam.md, step 5); the job's checkout fetches the whole history,
tags included.
"""

from __future__ import annotations

import hashlib
import io
import os
import subprocess
import tarfile
import tempfile
from collections.abc import Iterable
from pathlib import Path

from specfirst.harness import units
from specfirst.paths import git_env

UNHELD_FOLDERS = ("docs/", "kits/", "tests/", "scripts/")
HELD_IN_GITHUB = (".github/workflows/exam.yml",)
# Texts of the top folder that no step imports, installs or runs.
UNHELD_TOP_FILES = ("CHANGELOG.md", "CITATION.cff", "CLAUDE.md", "CODE_OF_CONDUCT.md",
                    "CONTRIBUTING.md", "LICENSE", "Makefile", "PLAN.md", "README.md",
                    "SECURITY.md")
# The parts a line names: the held folders and files of the repository at the amendment.
NAMED = ("src/", "skills/", "standard/", "env/", "r/", "third_party/", "evidence/",
         "viewer/", ".claude/", "pyproject.toml", ".gitignore", ".gitattributes",
         ".github/workflows/exam.yml")
OTHER = "another part of the code"
WORDS = {units.CORE: "the core reader", units.MACHINE: "the machine"}


class FreezeError(RuntimeError):
    """git failed on the repository of the freeze or on the checkout."""


def held(path: str) -> bool:
    """Whether a path of the repository (POSIX, from its top) is held to the freeze."""
    if "/" not in path:
        return path not in UNHELD_TOP_FILES
    top = path.split("/", 1)[0] + "/"
    if top == ".github/":
        return path in HELD_IN_GITHUB
    return top not in UNHELD_FOLDERS


def part_of(path: str) -> str:
    """The part a line names for a held path: one of NAMED, or OTHER."""
    part = path if "/" not in path or path in HELD_IN_GITHUB else path.split("/", 1)[0] + "/"
    return part if part in NAMED else OTHER


def _git(repo: Path, *args: str) -> bytes:
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("GIT_")}  # never another repository (lesson 98)
    env.update(git_env(repo))
    env["LC_ALL"] = "C"
    done = subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True,
                          check=False)
    if done.returncode != 0:
        raise FreezeError(f"git {args[0]} failed")
    return done.stdout


def _listed(data: bytes) -> list[str]:
    return [name for name in data.decode("utf-8").split("\0") if name]


def _left_by_a_tool(path: str) -> bool:
    parts = path.split("/")
    return (any(part in units.SKIPPED_FOLDERS or part.endswith(".egg-info") for part in parts)
            or parts[-1] in units.SKIPPED_NAMES or parts[-1].endswith(units.SKIPPED_SUFFIXES))


def held_paths(root: Path) -> list[str]:
    """The held paths of the checkout `root`: its tracked files, and the files git does not
    ignore that no system or tool left."""
    tracked = _listed(_git(root, "ls-files", "-z", "--cached"))
    others = _listed(_git(root, "ls-files", "-z", "--others", "--exclude-standard"))
    return sorted({path for path in tracked if held(path)}
                  | {path for path in others if held(path) and not _left_by_a_tool(path)})


def _sha256(path: Path) -> str | None:
    if path.is_symlink() or not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def files_of(root: Path, paths: Iterable[str]) -> dict[str, str | None]:
    """The SHA-256 of each path of `root`; None for a path it lacks."""
    return {path: _sha256(root / path) for path in paths}


def commit_of(repo: Path, tag: str) -> str | None:
    """The commit of the tag `tag` of `repo`, or None: a branch or a commit of that name,
    and a branch named `refs/tags/<tag>`, is no freeze (the ref is matched exactly, review
    P11-N1)."""
    try:
        named = _git(repo, "show-ref", "--verify", "--hash", f"refs/tags/{tag}")
        found = _git(repo, "rev-parse", "--verify", "--quiet",
                     named.decode("ascii").strip() + "^{commit}")
    except FreezeError:
        return None
    return found.decode("ascii").strip() or None


def _unit_hashes(root: Path, names: Iterable[str]) -> dict:
    """The hashes of ADR-031 of a tree: the units named that its catalog has, the core
    reader and the machine (none of them when its standard cannot be read)."""
    found: dict = {"units": {}, units.CORE: None, units.MACHINE: None}
    try:
        catalog, house = units.pair(root)
        found["units"] = {name: units.unit_hash(root, name, catalog, house)
                          for name in sorted(set(names)) if name in catalog.units}
        found[units.CORE] = units.shared_hash(root, units.CORE)
        found[units.MACHINE] = units.shared_hash(root, units.MACHINE)
    except (units.UnitError, OSError, ValueError, KeyError):
        pass
    return found


def hashes_here(root: Path, names: Iterable[str]) -> dict:
    """The hashes of the checkout: its held files, then those of ADR-031."""
    return {"files": files_of(root, held_paths(root)), **_unit_hashes(root, names)}


def hashes_of(repo: Path, tag: str, names: Iterable[str]) -> dict | None:
    """The hashes at the commit of the tag, or None when `repo` holds no such tag."""
    commit = commit_of(repo, tag)
    if commit is None:
        return None
    paths = [path for path in _listed(_git(repo, "ls-tree", "-r", "-z", "--name-only",
                                           commit)) if held(path)]
    with tempfile.TemporaryDirectory(prefix="specfirst-freeze-") as folder:
        tree = Path(folder)
        if paths:
            data = _git(repo, "archive", "--format=tar", commit, "--", *paths)
            with tarfile.open(fileobj=io.BytesIO(data)) as archive:
                archive.extractall(tree, filter="data")
        return {"files": files_of(tree, paths), **_unit_hashes(tree, names)}


def differences(here: dict, there: dict | None, tag: str) -> list[str]:
    """The lines that refuse: the tag is missing, or a hash `here` holds is not the tag's
    (parts first, in the order of NAMED with OTHER last, then units, the core reader, the
    machine). A file on one side only, or a hash `here` lacks, is a difference too."""
    if there is None:
        return [f"exam: refused: the freeze {tag} is no tag of the repository"]
    found = []
    if "files" in here:
        mine, theirs = here["files"], there.get("files") or {}
        parts = {part_of(path) for path in set(mine) | set(theirs)
                 if mine.get(path) is None or mine.get(path) != theirs.get(path)}
        found += [f"exam: refused: {part} differs from the freeze {tag}"
                  for part in (*NAMED, OTHER) if part in parts]
    found += [f"exam: refused: the unit {name} differs from the freeze {tag}"
              for name, value in sorted((here.get("units") or {}).items())
              if not value or (there.get("units") or {}).get(name) != value]
    found += [f"exam: refused: {WORDS[name]} differs from the freeze {tag}"
              for name in (units.CORE, units.MACHINE)
              if name in here and (not here[name] or there.get(name) != here[name])]
    return found


def kits_problems(root: Path, repo: Path, tag: str) -> list[str]:
    """The checkout's held paths, every unit of its catalog, the core reader and the
    machine, against the commit of the tag."""
    if commit_of(repo, tag) is None:
        return differences({}, None, tag)
    catalog, _ = units.pair(root)
    names = sorted(catalog.units)
    return differences(hashes_here(root, names), hashes_of(repo, tag, names), tag)


def record_problems(root: Path, records: Iterable[dict], repo: Path, tag: str) -> list[str]:
    """The checkout's held paths and the hashes the round records of a sealed round name,
    against the commit of the tag; each line once."""
    records = list(records)
    there = hashes_of(repo, tag, [str(record.get("unit")) for record in records])
    found = differences({"files": files_of(root, held_paths(root))}, there, tag)
    for record in records:
        named = record.get("conditions") or {}
        here = {"units": {str(record.get("unit")): named.get("unit")},
                units.CORE: named.get(units.CORE), units.MACHINE: named.get(units.MACHINE)}
        found += [line for line in differences(here, there, tag) if line not in found]
    return found
