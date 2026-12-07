"""The checks of the gate repo-1 (issues #58, #55 and #56; ADR-035 and ADR-036).

Each check runs on the files of the checkout and then plants the defect it
is there for, on a copy: a check that cannot fail proves nothing (rule R5).
"""

from __future__ import annotations

import copy
import tempfile
from collections.abc import Callable
from pathlib import Path

from specfirst import asciicheck, community, engines, fetch, kit, lessons, release
from specfirst.sources import load_manifest, manifest_path, parse_manifest

Out = Callable[[str], None]


def _planted(out: Out, what: str, seen: bool) -> bool:
    out(f"planted: {what}: {'seen' if seen else 'NOT SEEN'}")
    return seen


def lessons_check(root: Path, out: Out) -> bool:
    """docs/lessons.md: unique, consecutive numbers; a second row of the last number fails."""
    ok = lessons.run(root, out=out) == 0
    text = (root / lessons.FILE).read_text(encoding="ascii")
    rows, _ = lessons.parse(text)
    if not rows:
        return False
    last = rows[-1]
    twice = lessons.problems(text + last.text + "\n")
    ok &= _planted(out, f"lesson {last.number} a second time", len(twice) == 1)
    gap = lessons.problems(text + last.text.replace(
        f"| {last.number} |", f"| {last.number + 2} |", 1) + "\n")
    ok &= _planted(out, f"lesson {last.number + 2} after lesson {last.number}", len(gap) == 1)
    base = "\n".join(line for line in text.splitlines() if line != last.text) + "\n"
    other = last.text.replace(f"| {last.found_in} |", "| planted |", 1)
    main = text.replace(last.text, other, 1)
    clash = lessons.against(text, base, main)
    ok &= _planted(out, f"a branch and main that each add another lesson {last.number}",
                   len(clash) == 1 and f"renumber to {last.number + 1}" in clash[0])
    moved = lessons.against(main, text, text)
    ok &= _planted(out, f"a branch that gives lesson {last.number} of main another row",
                   len(moved) == 1 and "keep the numbers" in moved[0])
    return ok


def community_check(root: Path, out: Out) -> bool:
    """The issue forms and CODEOWNERS; a form without a required field and a CODEOWNERS
    file without a path of CLAUDE.md fail."""
    ok = True
    for name, required in sorted(community.REQUIRED.items()):
        data = community.load_form(root / community.FORMS / name)
        problems = community.form_problems(data, required)
        for line in problems:
            out(f"{name}: {line}")
        out(f"{name}: {len(required)} required fields; an issue carries "
            f"{len(community.headings(data))} headings")
        ok &= not problems
        loose = copy.deepcopy(data)
        field = next(item for item in loose["body"] if item.get("id") == required[-1])
        field.pop("validations", None)
        ok &= _planted(out, f"{name} with '{required[-1]}' not required",
                       len(community.form_problems(loose, required)) == 1)
    paths = community.adr_paths((root / "CLAUDE.md").read_text(encoding="ascii"))
    owners = (root / community.CODEOWNERS).read_text(encoding="ascii")
    problems = community.owner_problems(owners, paths)
    for line in problems:
        out(f"CODEOWNERS: {line}")
    out(f"CODEOWNERS: {', '.join(paths)} owned by {community.OWNER}")
    ok &= not problems
    for path in paths:
        without = "\n".join(line for line in owners.splitlines()
                            if not line.startswith("/" + path.split("/")[0]))
        ok &= _planted(out, f"CODEOWNERS without {path}",
                       any(line.startswith(path) for line in
                           community.owner_problems(without, paths)))
    return ok


def sources_check(root: Path, out: Out) -> bool:
    """Every pinned source says whether CI may fetch it; a source that may not be is
    skipped in CI, by name, and is still held to its pin elsewhere."""
    manifest = load_manifest(manifest_path(root))
    closed = [src.name for src in manifest.sources if not src.ci_fetchable]
    out(f"sources: {len(manifest.sources)} pinned, {len(closed)} with ci_fetchable: false"
        + (f" ({', '.join(closed)})" if closed else ""))
    planted = parse_manifest({"sources": [{
        "name": "behind-terms", "title": "A source behind terms",
        "repository": "example/behind-terms", "commit": "0" * 40,
        "license": "terms of use, accepted at download", "used_for": "the planted case",
        "ci_fetchable": False}]})
    with tempfile.TemporaryDirectory(prefix="specfirst-repo1-") as scratch:
        lines: list[str] = []
        in_ci = fetch.fetch_all(planted, Path(scratch) / "ci", out=lines.append, ci=True)
        for line in lines[1:]:
            out(line)
        skipped = in_ci and lines[1] == fetch.SKIP.format(
            name="behind-terms", repository="example/behind-terms")
        ok = _planted(out, "a source with ci_fetchable: false, in CI: skipped and named",
                      skipped and not (Path(scratch) / "ci" / "behind-terms").exists())
        lines.clear()
        elsewhere = fetch.fetch_all(planted, Path(scratch) / "own", verify_only=True,
                                    out=lines.append, ci=False)
        ok &= _planted(out, "the same source outside CI, not in the cache: fails",
                       not elsewhere and lines[-1] == "fetch: FAILED")
    return ok


def tracked_check(root: Path, out: Out) -> bool:
    """No study data and no study document among the maintained files (rule 4), whatever
    kit a file belongs to; a folder under kits/ that is new is held to the same rule."""
    names = asciicheck.maintained_files(root)
    problems = kit.tracked_data_problems(root, names)
    for line in problems:
        out(f"study data in git: {line}")
    kits = sorted({name.split("/")[1] for name in names
                   if name.startswith("kits/") and name.count("/") >= 2})
    out(f"study data in git: {len(names)} maintained files checked, {len(problems)} "
        f"problems; kit folders: {', '.join(kits)}")
    planted = kit.tracked_data_problems(
        root, ["kits/planted-new-kit/inputs/data/sdtm/dm.parquet", "docs/planted/adsl.xpt"])
    for line in planted:
        out(f"  {line}")
    seen = (len(planted) == 3 and planted[0].startswith("kits/planted-new-kit: no usable")
            and "kit folder holds" in planted[1] and planted[2].endswith("in git"))
    return _planted(out, "a data file in a new kit folder and one outside every kit",
                    seen) and not problems


def manifest_check(root: Path, out: Out) -> bool:
    """env/engines.json is the manifest of the checkout; on a copy of its files, a lock
    changed without writing the manifest again makes it stale."""
    problems = engines.stale(root)
    for line in problems:
        out(f"engines: {line}")
    if problems:
        return False
    data = engines.load(root)
    out(f"engines: {len(data['entries'])} entries, {len(data['superseded'])} superseded; "
        f"{engines.MANIFEST} is the manifest of the checkout")
    with tempfile.TemporaryDirectory(prefix="specfirst-repo1-") as scratch:
        copy_root = Path(scratch)
        for path in [path for path, _ in engines.FILES] + [engines.UPSTREAM, engines.MANIFEST]:
            (copy_root / path).parent.mkdir(parents=True, exist_ok=True)
            (copy_root / path).write_bytes((root / path).read_bytes())
        changed = copy_root / "env" / "r-packages.lock"
        changed.write_bytes(changed.read_bytes() + b"# planted\n")
        stale = engines.stale(copy_root)
        return _planted(out, "a lock changed and the manifest not written again",
                        len(stale) >= 1 and any("env/r-packages.lock" in line for line in stale))


def engines_check(root: Path, out: Out) -> bool:
    """`specfirst engines fetch`, then `--verify`; a file with another SHA-256 fails the
    verification, and a kit that holds a superseded entry is refused by `engines pin`."""
    data = engines.load(root)
    with tempfile.TemporaryDirectory(prefix="specfirst-repo1-") as scratch:
        dest = Path(scratch) / "engines"
        ok = engines.fetch(data, dest, root, out=out)
        ok &= engines.fetch(data, dest, verify_only=True, out=out)
        if not ok:
            return False
        entry = next(e for e in data["entries"] if e["name"] == engines.REGISTRY)
        file = dest / engines.place(entry)
        good = file.read_bytes()
        file.write_bytes(good + b"\n")
        lines: list[str] = []
        failed = not engines.fetch(data, dest, verify_only=True, out=lines.append)
        named = [line for line in lines if line.startswith("FAIL")]
        for line in named:
            out(line)
        ok &= _planted(out, f"another SHA-256 for {entry['name']} in the fetch folder",
                       failed and len(named) == 1 and entry["name"] in named[0])
        file.write_bytes(good)

        older = copy.deepcopy(data)
        was = dict(entry, sha256="0" * 64, version="0" * 12)
        older["superseded"].append({**was, "by": entry["sha256"]})
        kit = Path(scratch) / "kit"
        kit.mkdir()
        (kit / engines.KIT_FILE).write_bytes(
            ("kit: 1\nid: planted\npins:\n  engines:\n    R: \"4.6.2\"\n"
             f"  {engines.SET}:\n    \"{entry['name']}\": \"{'0' * 64}\"\nfiles: []\n"
             ).encode("ascii"))
        before = (kit / engines.KIT_FILE).read_bytes()
        lines.clear()
        refused = engines.pin(kit, older, out=lines.append) == 1
        for line in lines:
            out(line)
        ok &= _planted(out, "a kit that holds a superseded entry: refused and named",
                       refused and lines[0].startswith(f"refused: {entry['name']} at "
                                                       "000000000000 is superseded")
                       and (kit / engines.KIT_FILE).read_bytes() == before)
    return ok


def release_check(root: Path, out: Out) -> bool:
    """`python -m specfirst.release check`: one version, the changelog and its decision
    records against git, the engine manifest against the last release.

    Planted on the section this commit answers for (Unreleased, or the release this
    commit is): a record git never added, and the changelog without the last record
    the section lists. A section that lists none, after a release, gets the first only.
    """
    ok = release.run(root, "check", out=out) == 0
    text = (root / release.CHANGELOG).read_text(encoding="ascii")
    tag = release.own_release(root, text)
    name = tag.removeprefix("v") if tag else release.UNRELEASED
    at = release.heading_line(text, name)
    if at is None:
        out(f"release: {release.CHANGELOG} has no section [{name}]")
        return False
    lines = text.splitlines(keepends=True)
    extra = ("".join(lines[:at + 1]) + "\n### Decision records\n\n- ADR-999: planted\n"
             + "".join(lines[at + 1:]))
    listed = release.listed_adrs({n: p for n, _, p in release.sections(text)}[name])
    try:
        found = release.adr_problems(root, extra, tag)
        ok &= _planted(out, f"[{name}] with a record git never added",
                       len(found) == 1 and "lists ADR-999, which git did not add" in found[0])
        if not listed:
            out(f"planted: [{name}] without a record: not made, it lists none (git added "
                "no record since the last release)")
            return ok
        line = next(row for row in lines[at:] if row.startswith(f"- {listed[-1]}"))
        missing = release.adr_problems(root, text.replace(line, "", 1), tag)
    except release.GitError as error:
        out(f"release: {error}")
        return False
    ok &= _planted(out, f"[{name}] without {listed[-1]}",
                   len(missing) == 1 and listed[-1] in missing[0]
                   and "does not list" in missing[0])
    return ok
