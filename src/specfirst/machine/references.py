"""A frozen record of each reference, its re-pins and its sign-offs (issue #39; ADR-032).

A CSR table is the reference of a grid. Its parsed grid is made again on every
check and is never committed (rule 4 of PLAN.md section 2.1), so before this
module the reference could move with the parser and no line of the manifest
showed it. Three things hold it now, as hashes and verdicts only:

The record (decision 6). `kit.yaml` has a block `references`, one record per
output with a reference: the source (the pinned file with its SHA-256, the
page and the table), the parser that read it (the module, the SHA-256 of its
file and poppler's version) and the SHA-256 of the canonical JSON of the
parsed grid. `problems` holds a parse made now against the record: another
grid fails ("re-pin and sign off"), and so does another parser, poppler or
source behind the same grid ("re-pin; the sign-offs stand").

The re-pin. `lock` (`specfirst kit lock <kit> --references --reason TEXT`)
parses each page from the fetch cache, rewrites the block, and appends one line
per changed record to the kit's change log (`build.reference_log`): the output,
the hashes before and after, and the reason given. The log carries no clock
(R4).

The sign-offs (decision 7). `build.signoffs` names an append-only file, one
JSON object per line: the reference (its output), the grid's hash, a role and
what was compared with what. A role, never a person (`ROLES`).
`signoff_problems` holds the shape, that every version of the file in git
history is still in the file line for line and in order (so a merge of two
branches that both appended holds, and an edit or a removal of an earlier line
does not), and that every record has a sign-off of its present hash: a re-pin
that changes a grid needs a new one.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from specfirst import kit as kits
from specfirst.machine import csrparse
from specfirst.machine.canonical import json_text, sha256_file
from specfirst.paths import git_env

PARSER = "specfirst.machine.csrparse"
# Who may sign a parsed grid off: the owner, a clinical subject-matter expert (the
# name of the decision-review role of ADR-029; here a sign-off role only), or the
# fresh-context reviewer of rule R7. A role, never a person.
ROLES = ("owner", "clinical-sme", "reviewer")
SIGNOFF_KEYS = {"reference", "grid", "role", "compared"}
# A cell of the class method_not_in_registry is signed off too, and only by a person's
# role: what the page's counts cannot rule out, a person states (ADR-032, decision 8;
# review of issue #39, pass 2, F1). The CSR's text by its hash, never its words.
PERSON_ROLES = ("owner", "clinical-sme")
CELL_SIGNOFF_KEYS = {"cell", "class", "csr_sha256", "role", "stated"}
_SHA256 = re.compile(r"[0-9a-f]{64}")
LOG_KEYS = {"output", "was", "now", "reason"}
BLOCK = "\nreferences:\n"
FILES = "\nfiles:\n"
_HEADER = (
    "# The reference records (issue #39, ADR-032): what each reference output says, as\n"
    "# hashes only: the source pin, the parser that read it and the parsed grid.\n"
    "# `specfirst check` fails when a parse made now has another hash; this block is\n"
    "# written by `specfirst kit lock <kit> --references --reason TEXT`, never by hand.\n")

Out = Callable[[str], None]


class ReferencesError(ValueError):
    """The reference records cannot be made or read."""


def record(display: kits.Display, pinned: str, table: dict) -> kits.ReferenceRecord:
    """The record of a parse made now: `pinned` is the SHA-256 the kit pins the source by,
    `table` the grid parsed from its page."""
    reference = display.reference
    return kits.ReferenceRecord(
        display.output, reference.file, pinned, reference.page, reference.table, PARSER,
        csrparse.parser_sha256(), csrparse.poppler_version(), csrparse.grid_sha256(table),
        reference.last)


def _pages(item: kits.ReferenceRecord) -> str:
    return str(item.page) if item.last is None else f"{item.page}-{item.last}"


def read(origin: Path, reference: kits.CsrTable) -> dict:
    """The grid of a reference, parsed from its source now: its page (format 1), or its
    pages or its reading, `reading: {}` included, by the wide reader (format 2; ADR-044)."""
    return csrparse.read_reference(origin, reference.table, reference.page, reference.last,
                                   reference.reading_dict())


def _short(digest: str) -> str:
    return digest[:12] or "none"


def problems(kit: kits.Kit, display: kits.Display, table: dict) -> list[str]:
    """Why a parse made now is not what the kit's record of the output says."""
    pinned = next((entry.sha256 for entry in kit.files if entry.path == display.reference.file),
                  "")
    now = record(display, pinned, table)
    kept = next((item for item in kit.references if item.output == display.output), None)
    again = f"`specfirst kit lock {kit.id} --references --reason ...`"
    if kept is None:
        return [f"{display.output} has no reference record in kit.yaml; write it with {again}"]
    if kept.grid != now.grid:
        moved = [f"{name} {_short(old)} -> {_short(new)}" for name, old, new in (
            ("parser", kept.parser_sha256, now.parser_sha256),
            ("poppler", kept.poppler, now.poppler), ("source", kept.sha256, now.sha256))
            if old != new]
        return [f"reference grid of {display.output} changed (grid {_short(kept.grid)} -> "
                f"{_short(now.grid)}; " + ("; ".join(moved) or "nothing the record names "
                                           "moved: the parser's file, poppler's version and "
                                           "the source are the record's")
                + f"); re-pin with {again} and sign off"]
    stale = [f"{name} {_short(old)} -> {_short(new)}" for name, old, new in (
        ("parser", kept.parser_sha256, now.parser_sha256), ("poppler", kept.poppler, now.poppler),
        ("source", kept.sha256, now.sha256),
        ("page" if kept.last is None and now.last is None else "pages", _pages(kept),
         _pages(now)),
        ("table", kept.table, now.table), ("file", kept.file, now.file),
        ("module", kept.parser, now.parser)) if old != new]
    if stale:
        return [f"the reference record of {display.output} is not the parse made now ("
                + "; ".join(stale) + f"); the grid is unchanged: re-pin with {again}; the "
                "sign-offs stand"]
    return []


# ---- the re-pin -------------------------------------------------------------------------


def block(records: list[kits.ReferenceRecord]) -> str:
    """The block `references` of kit.yaml: one record per output, sorted, as flow mappings."""
    lines = ["references:"]
    for item in sorted(records, key=lambda item: item.output):
        made = item.as_dict()
        lines += [f"  - output: {item.output}",
                  f"    source: {json_text(made['source'])}",
                  f"    parser: {json_text(made['parser'])}",
                  f"    grid: {item.grid}"]
    return "\n".join(lines) + "\n"


def lock(root: Path, kit_id: str, reason: str) -> list[str]:
    """Rewrite the block `references` of kit.yaml from a parse of the fetch cache made now.

    Appends one line per changed record to the kit's change log, then writes
    kit.yaml (review of issue #39, F4): the new text is parsed before either is
    written, and a write that stops between the two leaves a log whose last line
    kit.yaml does not hold, which the check names and a lock run again mends;
    never a record that no line of the log gives. A record of an output that has
    no reference any more is dropped, with a line of the log (`now` null). Returns
    what changed, one line per output. `reason` says why the pin moves.
    """
    import yaml

    from specfirst.paths import cache_dir

    if not reason or not reason.strip():
        raise ReferencesError("a re-pin needs its reason (--reason TEXT)")
    if not reason.isascii() or "\n" in reason:
        raise ReferencesError("the reason is one line of ASCII")
    path = kits.manifest_path(root, kit_id)
    kit, stale = _for_lock(path, kit_id)
    if not kit.reference_log:
        raise ReferencesError(f"{path.name} names no change log (build.reference_log)")
    by_path = {entry.path: entry for entry in kit.files}
    kept = {item.output: item for item in kit.references}
    cache = cache_dir(root)
    made, changed, logged = [], [], []
    for spec in kit.results:
        for display in spec.displays:
            if display.reference is None:
                continue
            entry = by_path[display.reference.file]
            origin = cache / entry.source / entry.origin
            if not origin.is_file() or sha256_file(origin) != entry.sha256:
                raise ReferencesError(
                    f"{entry.path}: {entry.source}:{entry.origin} in the fetch cache is not "
                    f"the file kit.yaml pins; run `specfirst fetch`, or `specfirst kit lock "
                    f"{kit_id}` after a pin changed on purpose")
            try:
                table = read(origin, display.reference)
            except csrparse.CsrError as error:
                raise ReferencesError(f"{display.output}: {error}") from error
            now = record(display, entry.sha256, table)
            made.append(now)
            before = kept.get(display.output)
            if before != now:
                changed.append(
                    f"{display.output}: grid {_short(before.grid if before else '')} -> "
                    f"{_short(now.grid)}" + ("" if before is None or before.grid != now.grid
                                             else " (the grid is unchanged)"))
                logged.append({"output": display.output,
                               "was": before.as_dict() if before else None,
                               "now": now.as_dict(), "reason": " ".join(reason.split())})
    for entry in stale:
        changed.append(f"{entry.get('output')}: the record is dropped; the output has no "
                       "reference")
        logged.append({"output": entry.get("output"), "was": entry, "now": None,
                       "reason": " ".join(reason.split())})
    text = path.read_text(encoding="ascii")
    if FILES not in text:
        raise ReferencesError(f"{path}: no 'files:' key")
    cut = text.index(BLOCK) + 1 if BLOCK in text else text.index(FILES) + 1
    head = text[:cut] if BLOCK in text else text[:cut] + _HEADER
    files = text[text.index(FILES) + 1:]
    new = head + block(made) + "\n" + files
    if new == text:
        return changed
    kits.parse_kit(yaml.safe_load(new))
    if logged:
        log = kits.manifest_path(root, kit_id).parent / kit.reference_log
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a", encoding="ascii", newline="\n") as handle:
            for line in logged:
                handle.write(json_text(line) + "\n")
    path.write_text(new, encoding="ascii", newline="\n")
    return changed


def _for_lock(path: Path, kit_id: str) -> tuple[kits.Kit, list[dict]]:
    """The kit a re-pin starts from, and the records of outputs that have no reference
    any more (review of issue #39, F4): `load_kit` refuses such a record, and the
    re-pin is what drops it."""
    import yaml

    if not path.is_file():
        raise ReferencesError(f"no kit '{kit_id}': {path} does not exist")
    data = yaml.safe_load(path.read_text(encoding="ascii"))
    listed = data.get("references") if isinstance(data, dict) else None
    stale: list[dict] = []
    if isinstance(listed, list):
        bare = kits.parse_kit({key: value for key, value in data.items()
                               if key != "references"})
        outputs = {display.output for spec in bare.results for display in spec.displays
                   if display.reference is not None}
        stale = [entry for entry in listed
                 if isinstance(entry, dict) and entry.get("output") not in outputs]
        data = {**data, "references": [entry for entry in listed if entry not in stale]}
    kit = kits.parse_kit(data)
    if kit.id != kit_id:
        raise ReferencesError(f"{path}: the manifest names kit '{kit.id}'")
    return kit, stale


# ---- append-only files ------------------------------------------------------------------


def _lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.strip()]


def is_subsequence(earlier: list[str], later: list[str]) -> bool:
    """Whether every line of `earlier` stands in `later`, in the same order."""
    rest = iter(later)
    return all(line in rest for line in earlier)


# The variables that point git at a repository other than the one of its folder. A
# shell that exported them (`eval "$(python -m specfirst.paths)"`) would make the
# history below the history of another checkout.
GIT_PLACE = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
             "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE")


def git_environment(root: Path) -> dict[str, str]:
    """The environment for git on the checkout `root`, and on no other repository. Replace
    refs are not followed, and no grafts file is read (.git/info/grafts or
    GIT_GRAFT_FILE): either would show another history in one clone (review of issue #39,
    pass 2, F13; pass 3, F15)."""
    return {**{key: value for key, value in os.environ.items() if key not in GIT_PLACE},
            **git_env(root), "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": os.devnull}


def history(root: Path, relative: str) -> list[tuple[str, list[str]]] | None:
    """Every version of a file in the history of HEAD: (commit, its lines), the oldest
    first. None when git cannot say (no repository, a shallow clone, which has lost
    the earlier versions, or a version git lists and cannot show); [] for a file never
    committed."""
    versions = _versions(root, relative)
    return None if versions is None else [(commit, _lines(text)) for commit, text in versions]


def _versions(root: Path, relative: str) -> list[tuple[str, str]] | None:
    """`history`, each version as its text ("" in a commit that deleted it)."""
    env = git_environment(root)
    shallow = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-shallow-repository"],
                             capture_output=True, text=True, env=env)
    if shallow.returncode != 0 or shallow.stdout.strip() != "false":
        return None
    listed = subprocess.run(
        ["git", "-C", str(root), "rev-list", "--full-history", "--reverse", "HEAD", "--",
         relative], capture_output=True, text=True, env=env)
    if listed.returncode != 0:
        return None
    found = []
    for commit in listed.stdout.split():
        shown = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{relative}"],
                               capture_output=True, env=env)
        if shown.returncode == 0:
            found.append((commit, shown.stdout.decode("utf-8", errors="replace")))
            continue
        # A commit that deleted it has no such path; a path that git lists and cannot
        # show (a partial clone without its remote) is a history git cannot give
        # (review of issue #39, pass 2, F12).
        tree = subprocess.run(["git", "-C", str(root), "ls-tree", "--name-only", commit,
                               "--", relative], capture_output=True, text=True, env=env)
        if tree.returncode != 0 or tree.stdout.strip():
            return None
        found.append((commit, ""))
    return found


# The keys of kit.yaml's `build` that name an append-only file. A file under another
# name has a history of its own: a path that moved would start the history again
# (review of issue #39, F2), so it never moves.
FIXED = {"signoffs": "the sign-offs", "reference_log": "the change log"}


def moved_problems(root: Path, kit: kits.Kit, key: str) -> list[str]:
    """Why an append-only file of a kit is not where every committed kit.yaml names it."""
    import yaml

    now = getattr(kit, key)
    relative = kits.manifest_path(root, kit.id).relative_to(root).as_posix()
    versions = _versions(root, relative)
    if versions is None:
        return [f"{relative}: git cannot give its history (no repository, a shallow clone or "
                f"a version it cannot show), which holds that {FIXED[key]} never moved"]
    for commit, text in versions:
        try:
            data = yaml.safe_load(text) if text else None
        except yaml.YAMLError:
            continue
        build = data.get("build") if isinstance(data, dict) else None
        named = build.get(key) if isinstance(build, dict) else None
        if named is not None and named != now:
            return [f"kit.yaml of commit {commit[:10]} names {named} as {FIXED[key]} "
                    f"(build.{key}), kit.yaml now {now}: an append-only file never moves, "
                    "which would start its history again"]
    return []


def append_only_problems(root: Path, relative: str, lines: list[str]) -> list[str]:
    """Why a file is not append-only against its git history; nothing when it is."""
    versions = history(root, relative)
    if versions is None:
        return [f"{relative}: git cannot give its history (no repository, a shallow clone "
                "or a version it cannot show), which holds that earlier lines never change"]
    found = []
    for commit, earlier in versions:
        if not is_subsequence(earlier, lines):
            lost = [line for line in earlier if line not in lines]
            found.append(f"{relative}: a line of commit {commit[:10]} is "
                         + (f"changed or removed ({lost[0][:60]}...)" if lost else "moved")
                         + "; the file is append-only")
            break
    return found


def read_jsonl(path: Path, keys: set[str] | tuple[set[str], ...],
               what: str) -> tuple[list[dict], list[str]]:
    """The lines of an append-only file as objects with exactly `keys` (or exactly one of
    several sets of keys), and what is wrong."""
    shapes = (keys,) if isinstance(keys, set) else keys
    found, wrong = [], []
    if not path.is_file():
        return [], [f"{path.name}: the kit names it and it is not there"]
    try:
        text = path.read_text(encoding="ascii")
    except UnicodeDecodeError:
        return [], [f"{path.name}: not ASCII"]
    for number, line in enumerate(_lines(text), start=1):
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            wrong.append(f"{path.name}, line {number}: not JSON")
            continue
        if not isinstance(item, dict) or set(item) not in shapes:
            wrong.append(f"{path.name}, line {number}: {what} has exactly "
                         + " or exactly ".join(", ".join(sorted(shape)) for shape in shapes))
            continue
        found.append(item)
    return found, wrong


def signoff_problems(root: Path, kit: kits.Kit) -> tuple[list[str], dict[str, int], int]:
    """The sign-offs of a kit: (what is wrong, the sign-offs of present hashes by role, how
    many records have one). The file is read from the kit folder of the checkout."""
    with_reference = [display.output for spec in kit.results for display in spec.displays
                      if display.reference is not None]
    if not kit.signoffs:
        return ([f"kit.yaml names no sign-offs (build.signoffs) for its {len(with_reference)} "
                 "references"] if with_reference else []), {}, 0
    folder = kits.manifest_path(root, kit.id).parent
    relative = (folder / kit.signoffs).relative_to(root).as_posix()
    lines, wrong = read_jsonl(folder / kit.signoffs, (SIGNOFF_KEYS, CELL_SIGNOFF_KEYS),
                              "a sign-off")
    present = {item.output: item.grid for item in kit.references}
    by_role: Counter = Counter()
    signed = set()
    for number, line in enumerate(lines, start=1):
        where = f"{Path(kit.signoffs).name}, sign-off {number}"
        if set(line) == CELL_SIGNOFF_KEYS:
            wrong += _cell_signoff_problems(line, where, with_reference)
            continue
        if line["role"] not in ROLES:
            wrong.append(f"{where}: the role is one of {', '.join(ROLES)}, never a person")
        if line["reference"] not in with_reference:
            wrong.append(f"{where}: '{line['reference']}' is no output with a reference")
        if not all(isinstance(line[key], str) and line[key].strip() for key in SIGNOFF_KEYS):
            wrong.append(f"{where}: every field is a text")
        elif present.get(line["reference"]) == line["grid"] and line["role"] in ROLES:
            by_role[line["role"]] += 1
            signed.add(line["reference"])
    if (folder / kit.signoffs).is_file():
        wrong += append_only_problems(root, relative, _lines(
            (folder / kit.signoffs).read_text(encoding="ascii", errors="replace")))
    wrong += moved_problems(root, kit, "signoffs")
    for output in with_reference:
        if output in present and output not in signed:
            wrong.append(f"{output}: no sign-off of its present grid {_short(present[output])}; "
                         "a re-pin needs a new sign-off: a line in "
                         f"{Path(kit.signoffs).name} with the reference, the grid, a role and "
                         "what was compared")
    return wrong, dict(sorted(by_role.items())), len(signed)


def _cell_signoff_problems(line: dict, where: str, with_reference: list[str]) -> list[str]:
    """Why a sign-off of a cell is not one: a person's role, the class it is for, a cell
    of an output with a reference, the CSR's text by its hash, what was read."""
    from specfirst.machine import csr

    wrong = []
    if not all(isinstance(line[key], str) and line[key].strip() for key in CELL_SIGNOFF_KEYS):
        return [f"{where}: every field is a text"]
    if line["role"] not in PERSON_ROLES:
        wrong.append(f"{where}: a cell is signed off by {' or '.join(PERSON_ROLES)}: "
                     + ("the reviewer states no method" if line["role"] == "reviewer"
                        else "a role, never a person"))
    if line["class"] != csr.OTHER_METHOD:
        wrong.append(f"{where}: a cell is signed off for the class {csr.OTHER_METHOD} only")
    if not any(line["cell"].startswith(f"cell:{output}/") for output in with_reference):
        wrong.append(f"{where}: '{line['cell']}' is no cell of an output with a reference")
    if not _SHA256.fullmatch(line["csr_sha256"]):
        wrong.append(f"{where}: csr_sha256 is the SHA-256 of the CSR's text of the cell")
    return wrong


def cell_signoffs(root: Path, kit: kits.Kit) -> set[tuple[str, str]]:
    """The cells signed off by a person's role: (cell, the CSR's text by its hash). A line
    that is wrong in any way signs nothing (`signoff_problems` says why)."""
    if not kit.signoffs:
        return set()
    folder = kits.manifest_path(root, kit.id).parent
    lines, _ = read_jsonl(folder / kit.signoffs, (SIGNOFF_KEYS, CELL_SIGNOFF_KEYS),
                          "a sign-off")
    with_reference = [display.output for spec in kit.results for display in spec.displays
                      if display.reference is not None]
    return {(line["cell"], line["csr_sha256"]) for line in lines
            if set(line) == CELL_SIGNOFF_KEYS
            and not _cell_signoff_problems(line, "", with_reference)}


def log_problems(root: Path, kit: kits.Kit) -> list[str]:
    """The kit's change log of re-pins: its shape, append-only, and that the last line of
    each output is the record kit.yaml holds."""
    if not kit.reference_log:
        return ["kit.yaml names no change log (build.reference_log) for its reference records"
                ] if kit.references else []
    folder = kits.manifest_path(root, kit.id).parent
    relative = (folder / kit.reference_log).relative_to(root).as_posix()
    lines, wrong = read_jsonl(folder / kit.reference_log, LOG_KEYS, "a line of the log")
    last = {line["output"]: line["now"] for line in lines}
    for item in kit.references:
        if last.get(item.output) != item.as_dict():
            wrong.append(f"{item.output}: the last line of {Path(kit.reference_log).name} for "
                         "it is not the record of kit.yaml; a record is written by `specfirst "
                         "kit lock --references`, which logs it")
    for number, line in enumerate(lines, start=1):
        if not isinstance(line["reason"], str) or not line["reason"].strip():
            wrong.append(f"{Path(kit.reference_log).name}, line {number}: no reason")
    if (folder / kit.reference_log).is_file():
        wrong += append_only_problems(root, relative, _lines(
            (folder / kit.reference_log).read_text(encoding="ascii", errors="replace")))
    wrong += moved_problems(root, kit, "reference_log")
    return wrong


def checks(root: Path, kit_id: str, out: Out = print) -> bool:
    """The sign-offs and the change log of a kit's reference records. (The records
    themselves are held where the pages are parsed: the check of the grids.)"""
    try:
        kit = kits.load_kit(root, kit_id)
    except kits.KitError as error:
        out(f"references: {error}")
        return False
    with_reference = [display.output for spec in kit.results for display in spec.displays
                      if display.reference is not None]
    if not with_reference:
        out("references: the kit has no output with a reference")
        return True
    wrong, by_role, signed = signoff_problems(root, kit)
    wrong += log_problems(root, kit)
    missing = sorted(set(with_reference) - {item.output for item in kit.references})
    wrong += [f"{output} has no reference record in kit.yaml" for output in missing]
    for problem in wrong:
        out(f"references: {problem}")
    roles = ", ".join(f"{role} {number}" for role, number in by_role.items()) or "none"
    persons = sum(number for role, number in by_role.items() if role != "reviewer")
    # The cells signed off are counted apart (review of issue #39, pass 3, F17).
    cells = len(cell_signoffs(root, kit))
    out(f"references: {len(kit.references)} records for {len(with_reference)} outputs with a "
        f"reference; {signed} of them signed off at their present grid (grid sign-offs by "
        f"role: {roles}; by a person's role: {persons}); {cells} cells signed off by a "
        f"person's role; {'pass' if not wrong else 'FAIL'}")
    return not wrong
