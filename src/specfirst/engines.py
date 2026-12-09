"""The engine manifest (issue #56, docs/decisions/ADR-036.md).

An engine is what turns specs into numbers: yamaa, the Python packages, R
and its packages, CDISC CORE, the method registry. Rule R3 pins them in
env/ and in standard/methods/registry.json. `env/engines.json` names each of
those files by SHA-256, so that a kit can say which set it was built with
and anyone can fetch that set and check it:

    specfirst engines manifest [--write|--check]
        print the manifest of the checkout; write env/engines.json; or fail
        when the file is not the manifest of the checkout
    specfirst engines fetch [--to DIR] [--from BASE] [--verify] [--all]
        put every file of the manifest into DIR/<sha256>/<name> and check
        its SHA-256; with --verify nothing is fetched
    specfirst engines pin KIT [--rebuilt]
        write the current entries into `pins.engine_set` of a kit's kit.yaml;
        an entry the kit holds that the manifest lists as superseded is
        refused and named

The manifest is written once per entry. An entry whose file changed moves to
`superseded`, with the SHA-256 of the entry that replaced it; nothing is
ever removed or rewritten (`history_problems`). A file of this repository
has no version of its own unless it states one: its SHA-256 is its version.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import urllib.request
from collections.abc import Callable
from pathlib import Path

import yaml

MANIFEST = "env/engines.json"
UPSTREAM = "env/engine-files.txt"
REQUIREMENTS = "env/requirements.lock"
FORMAT = 1
REPOSITORY = "https://github.com/xjw1001001/specfirst"
LICENSE = "MIT"  # of the files of this repository
# The files of this repository that fix an engine, and what each pins.
FILES = (
    (REQUIREMENTS, "the Python packages: exact versions and hashes"),
    ("env/r-version.txt", "the R version"),
    ("env/r-repo.txt", "the dated CRAN snapshot of the R packages"),
    ("env/r-packages.lock", "the R packages of the project library: exact versions"),
    ("env/system.lock", "the system packages; R and its recommended packages are pins"),
    ("env/core-source.txt", "CDISC CORE: repository, tag and commit of its source"),
    ("env/core-requirements.lock", "the Python packages of CORE: exact versions and hashes"),
    ("env/core-sdist.txt", "the packages of CORE's lock that are built from source"),
    ("standard/methods/registry.json", "the method registry: semantics and options"),
)
KIT_FILE = "kit.yaml"
SET = "engine_set"  # the key under `pins` of a kit.yaml that `pin` writes
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
# A file name inside a fetch folder or on a release: no separator, no leading dot.
_FILE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.+~-]*$")
_PIN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9_.-]*)==([^\s\\;]+)")
_HASH = re.compile(r"--hash=sha256:([0-9a-f]{64})")
_ENTRY_KEYS = ("name", "kind", "version", "sha256", "source", "license", "asset")
Out = Callable[[str], None]


class EngineError(ValueError):
    """The manifest cannot be built, read or used."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


# ---- the manifest of a checkout -----------------------------------------------------------


def lock_hashes(text: str) -> dict[str, tuple[str, frozenset[str]]]:
    """Package to (version, the SHA-256 of its files), from a pip lock with hashes."""
    found: dict[str, tuple[str, set[str]]] = {}
    name = None
    for line in text.splitlines():
        match = _PIN.match(line.strip())
        if match:
            name = match.group(1)
            found[name] = (match.group(2), set())
        if name is not None:
            found[name][1].update(_HASH.findall(line))
    return {key: (version, frozenset(hashes)) for key, (version, hashes) in found.items()}


def _stated_version(path: str, text: str) -> str | None:
    """The version a pin file states for the one thing it pins, or None."""
    lines = [line.split("#", 1)[0].strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    if path == "env/r-version.txt" and len(lines) == 1:
        return lines[0]
    if path == "env/r-repo.txt" and len(lines) == 1:
        return lines[0].rstrip("/").rsplit("/", 1)[-1]
    if path == "env/core-source.txt":
        words = dict(line.split(None, 1) for line in lines if " " in line)
        if "tag" in words and "commit" in words:
            return f"{words['tag']} {words['commit']}"
    return None


def upstream_files(root: Path) -> list[dict]:
    """The lines of env/engine-files.txt: package, file, sha256, license, asset, url."""
    found = []
    path = root / UPSTREAM
    for number, line in enumerate(path.read_text(encoding="ascii").splitlines(), start=1):
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        if len(words) != 6 or words[4] not in ("asset", "link"):
            raise EngineError(f"{UPSTREAM} line {number}: expected package, file, SHA-256, "
                              "license, asset or link, URL")
        package, file, sha256, license_, asset, url = words
        if not _SHA256.match(sha256) or not url.startswith("https://") \
                or not url.endswith("/" + file):
            raise EngineError(f"{UPSTREAM} line {number}: a SHA-256 of 64 hex digits and an "
                              "https URL that ends with the file name")
        found.append({"package": package, "file": file, "sha256": sha256, "license": license_,
                      "asset": asset == "asset", "url": url})
    return found


def current(root: Path) -> list[dict]:
    """The entries of the manifest as the files of the checkout give them, sorted by name."""
    entries = []
    for path, _ in FILES:
        file = root / path
        if not file.is_file():
            raise EngineError(f"{path}: not in the checkout")
        sha256 = sha256_file(file)
        stated = _stated_version(path, file.read_text(encoding="ascii", errors="replace"))
        entries.append({"name": path, "kind": "file", "version": stated or sha256[:12],
                        "sha256": sha256, "source": path, "license": LICENSE,
                        "asset": path.rsplit("/", 1)[-1]})
    locked = lock_hashes((root / REQUIREMENTS).read_text(encoding="ascii"))
    for line in upstream_files(root):
        package = line["package"]
        if package not in locked:
            raise EngineError(f"{UPSTREAM}: {package} is not in {REQUIREMENTS}")
        version, hashes = locked[package]
        if line["sha256"] not in hashes:
            raise EngineError(f"{UPSTREAM}: the SHA-256 of {line['file']} is none of the "
                              f"{len(hashes)} that {REQUIREMENTS} holds for {package}=={version}")
        if f"-{version}-" not in line["file"] and f"-{version}." not in line["file"]:
            raise EngineError(f"{UPSTREAM}: {line['file']} is not a file of "
                              f"{package}=={version}")
        entries.append({"name": package, "kind": "wheel", "version": version,
                        "sha256": line["sha256"], "source": line["url"],
                        "license": line["license"],
                        "asset": line["file"] if line["asset"] else None})
    names = [entry["name"] for entry in entries]
    assets = [entry["asset"] for entry in entries if entry["asset"]]
    if len(set(names)) != len(names) or len(set(assets)) != len(assets):
        raise EngineError("two entries share a name or an asset name")
    return sorted(entries, key=lambda entry: entry["name"])


def manifest_problems(data: object) -> list[str]:
    """Why `data` is no engine manifest of this format."""
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        return [f"expected a mapping with format {FORMAT}"]
    problems = []
    if data.get("repository") != REPOSITORY:
        problems.append(f"'repository' must be {REPOSITORY}")
    for part in ("entries", "superseded"):
        seen: set[str] = set()  # one content may be current again and superseded once
        if not isinstance(data.get(part), list):
            problems.append(f"'{part}' must be a list")
            continue
        for number, entry in enumerate(data[part], start=1):
            where = f"{part}[{number}]"
            keys = _ENTRY_KEYS + (("by",) if part == "superseded" else ())
            if not isinstance(entry, dict) or tuple(sorted(entry)) != tuple(sorted(keys)):
                problems.append(f"{where}: the keys must be {', '.join(keys)}")
                continue
            if not all(isinstance(entry[key], str) and entry[key]
                       for key in ("name", "kind", "version", "source", "license")):
                problems.append(f"{where}: name, kind, version, source and license are texts")
            if not isinstance(entry["sha256"], str) or not _SHA256.match(entry["sha256"]):
                problems.append(f"{where}: 'sha256' must be 64 lower-case hex digits")
                continue
            if entry["asset"] is not None and not (
                    isinstance(entry["asset"], str) and _FILE_NAME.match(entry["asset"])):
                problems.append(f"{where}: 'asset' is a file name or null")
            source = entry["source"] if isinstance(entry["source"], str) else ""
            parts = source.removeprefix("https://").split("/")
            if ("://" in source.removeprefix("https://") or source.startswith("/")
                    or not all(_FILE_NAME.match(part) for part in parts)):
                problems.append(f"{where}: 'source' is an https URL or a path of the "
                                "repository, each part a plain name")
            key = f"{entry['name']} {entry['sha256']}"
            if key in seen:
                problems.append(f"{where}: {entry['name']} at {entry['sha256'][:12]} is "
                                "listed twice")
            seen.add(key)
            if part == "entries" and any(
                    other is not entry and isinstance(other, dict)
                    and other.get("name") == entry["name"] for other in data["entries"]):
                problems.append(f"{where}: {entry['name']} has two current entries")
            if part == "superseded" and not (
                    entry["by"] is None or isinstance(entry["by"], str)
                    and _SHA256.match(entry["by"]) and entry["by"] != entry["sha256"]):
                problems.append(f"{where}: 'by' is the SHA-256 of the entry that replaced "
                                "it, or null for an entry that was withdrawn")
    return problems


def empty() -> dict:
    return {"format": FORMAT, "repository": REPOSITORY, "entries": [], "superseded": []}


def load(root: Path) -> dict:
    path = root / MANIFEST
    if not path.is_file():
        raise EngineError(f"{MANIFEST} is missing: specfirst engines manifest --write")
    data = json.loads(path.read_text(encoding="ascii"))
    problems = manifest_problems(data)
    if problems:
        raise EngineError(f"{MANIFEST}: " + "; ".join(problems))
    return data


def updated(old: dict, entries: list[dict]) -> dict:
    """`old` brought to `entries`: an entry that is no longer current moves to
    `superseded`; nothing is removed, and an entry that was superseded stays so."""
    now = {entry["name"]: entry for entry in entries}
    superseded = [dict(entry) for entry in old["superseded"]]
    known = {(entry["name"], entry["sha256"]) for entry in superseded}
    for entry in old["entries"]:
        new = now.get(entry["name"])
        if new is not None and new["sha256"] == entry["sha256"]:
            continue
        if (entry["name"], entry["sha256"]) not in known:
            superseded.append({**entry, "by": new["sha256"] if new else None})
    # A file changed back to an earlier content is current again; the record that it was
    # once replaced stays, and so does the record of what stood in between.
    superseded.sort(key=lambda entry: (entry["name"], entry["sha256"]))
    return {"format": FORMAT, "repository": REPOSITORY,
            "entries": sorted(entries, key=lambda entry: entry["name"]),
            "superseded": superseded}


def text_of(data: dict) -> str:
    """The manifest as it is written: one entry per line, so that a diff shows one."""
    def rows(part: str) -> str:
        lines = [json.dumps(entry, sort_keys=True, ensure_ascii=True) for entry in data[part]]
        return "[\n    " + ",\n    ".join(lines) + "\n  ]" if lines else "[]"

    return ("{\n"
            f'  "format": {data["format"]},\n'
            f'  "repository": {json.dumps(data["repository"])},\n'
            f'  "entries": {rows("entries")},\n'
            f'  "superseded": {rows("superseded")}\n'
            "}\n")


def stale(root: Path) -> list[str]:
    """Why env/engines.json is not the manifest of the checkout."""
    try:
        data = load(root)
        now = current(root)
    except (EngineError, OSError, json.JSONDecodeError) as error:
        return [str(error)]
    problems = []
    held = {entry["name"]: entry for entry in data["entries"]}
    for entry in now:
        have = held.pop(entry["name"], None)
        if have is None:
            problems.append(f"{entry['name']}: not in {MANIFEST}")
        elif have != entry:
            changed = [key for key in _ENTRY_KEYS if have[key] != entry[key]]
            problems.append(f"{entry['name']}: {MANIFEST} has another {', '.join(changed)} "
                            f"(sha256 {have['sha256'][:12]}, the checkout "
                            f"{entry['sha256'][:12]})")
    problems += [f"{name}: in {MANIFEST} and no longer an engine file" for name in sorted(held)]
    if (root / MANIFEST).read_text(encoding="ascii") != text_of(data):
        problems.append(f"{MANIFEST} is not written as `engines manifest --write` writes it")
    return problems


def history_problems(old: dict, new: dict) -> list[str]:
    """Why `new` is no continuation of `old`: an entry was removed or rewritten (item 5 of
    the issue: write once; a fix is a new entry)."""
    problems = []
    now = {(entry["name"], entry["sha256"]): entry for entry in new["entries"]}
    past = {(entry["name"], entry["sha256"]): entry for entry in new["superseded"]}
    for entry in old["superseded"]:
        key = (entry["name"], entry["sha256"])
        where = f"{entry['name']} at {entry['sha256'][:12]}"
        if key not in past:
            problems.append(f"{where}: removed from the superseded entries")
        elif past[key] != entry:
            problems.append(f"{where}: rewritten")
    for entry in old["entries"]:
        key = (entry["name"], entry["sha256"])
        where = f"{entry['name']} at {entry['sha256'][:12]}"
        kept = now.get(key) or past.get(key)
        if kept is None:
            problems.append(f"{where}: removed from the manifest")
        elif any(kept[field] != entry[field] for field in _ENTRY_KEYS):
            problems.append(f"{where}: rewritten")
    return problems


# ---- fetch --------------------------------------------------------------------------------


def _read(location: str) -> bytes:
    """The bytes at an https URL or in a local file."""
    if location.startswith("https://"):
        request = urllib.request.Request(location, headers={"User-Agent": "specfirst-engines"})
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.read()
    if "://" in location:
        raise EngineError(f"{location}: only https URLs and local files are read")
    return Path(location).read_bytes()


def _join(base: str, name: str) -> str:
    return base.rstrip("/") + "/" + name if "://" in base else str(Path(base) / name)


def place(entry: dict) -> str:
    """Where a file of the manifest lies in a fetch folder: by its SHA-256, then its name."""
    name = entry["asset"] or entry["source"].rsplit("/", 1)[-1]
    return f"{entry['sha256']}/{name}"


def origin(entry: dict, root: Path | None, base: str | None) -> str:
    """Where `fetch` takes an entry from: the release assets at `base` when it is one of
    them, else its pinned upstream URL, else its path in the checkout `root`."""
    if base and entry["asset"]:
        return _join(base, entry["asset"])
    if entry["source"].startswith("https://"):
        return entry["source"]
    if root is None:
        raise EngineError(f"{entry['name']}: a file of the repository; name a checkout or "
                          "the assets of a release (--from)")
    return str(root / entry["source"])


def fetch(data: dict, dest: Path, root: Path | None = None, base: str | None = None,
          verify_only: bool = False, superseded: bool = False, out: Out = print,
          read: Callable[[str], bytes] = _read) -> bool:
    """Fetch the files of the manifest into `dest` and check every SHA-256.

    Write once: a file that is there with its SHA-256 is left alone; one that
    is there with another is a failure and is not replaced; fetched bytes with
    another SHA-256 are not kept. With `verify_only` nothing is fetched.
    """
    entries = data["entries"] + (data["superseded"] if superseded else [])
    ok = True
    out(f"engines: {dest}")
    for entry in entries:
        target = dest / place(entry)
        label = f"{entry['name']:32s} {entry['version']}"
        if target.is_file():
            actual = sha256_file(target)
            if actual == entry["sha256"]:
                out(f"ok   {label}  present  sha256 {actual}")
            else:
                ok = False
                out(f"FAIL {label}  sha256 is {actual}, the manifest has {entry['sha256']}; "
                    f"not replaced: remove {target}")
            continue
        if verify_only:
            ok = False
            out(f"FAIL {label}  missing; run `specfirst engines fetch`")
            continue
        try:
            source = origin(entry, root, base)
            content = read(source)
        except (EngineError, OSError) as error:
            ok = False
            out(f"FAIL {label}  cannot be fetched: {error}")
            continue
        actual = sha256_bytes(content)
        if actual != entry["sha256"]:
            ok = False
            out(f"FAIL {label}  {source} has sha256 {actual}, the manifest has "
                f"{entry['sha256']}; not kept")
            continue
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            part = target.with_name(target.name + ".part")
            part.write_bytes(content)
            os.replace(part, target)
        except OSError as error:
            ok = False
            out(f"FAIL {label}  cannot be written to {target}: {error}")
            continue
        out(f"ok   {label}  fetched  sha256 {actual}")
    out(f"engines: {len(entries)} files, every SHA-256 as the manifest has it" if ok
        else "engines: FAILED")
    return ok


def assets(data: dict, dest: Path, to: Path, out: Out = print) -> bool:
    """Copy the fetched files of the current entries from the fetch folder `dest` into
    the flat folder `to`, each under its asset name: what a release uploads next to
    engines.json. Every SHA-256 is checked again; a name that is there is not replaced."""
    ok = True
    out(f"engines: {to}")
    for entry in data["entries"]:
        if not entry["asset"]:
            continue
        source, target = dest / place(entry), to / entry["asset"]
        label = f"{entry['asset']:52s}"
        if not source.is_file() or sha256_file(source) != entry["sha256"]:
            ok = False
            out(f"FAIL {label}  not in {dest} with sha256 {entry['sha256']}; run "
                "`specfirst engines fetch`")
        elif target.exists():
            same = target.is_file() and sha256_file(target) == entry["sha256"]
            ok &= same
            out(f"ok   {label}  present  sha256 {entry['sha256']}" if same
                else f"FAIL {label}  {target} is there with other content; not replaced")
        else:
            to.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            out(f"ok   {label}  copied   sha256 {entry['sha256']}")
    out(f"engines: the assets of {len([e for e in data['entries'] if e['asset']])} entries"
        if ok else "engines: FAILED")
    return ok


# ---- pin a kit ----------------------------------------------------------------------------


def _block(lines: list[str], start: int, indent: int) -> int:
    """The line after the block that the key on line `start` opens: the first later line
    that is neither blank, nor a comment, nor indented deeper than `indent`."""
    end = start + 1
    last = end
    while end < len(lines):
        line = lines[end]
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            if len(line) - len(line.lstrip(" ")) <= indent:
                break
            last = end + 1
        end += 1
    return last


def with_set(text: str, wanted: dict[str, str]) -> str:
    """kit.yaml with `pins.engine_set` set to `wanted`; every other byte is kept."""
    lines = text.split("\n")
    try:
        pins = next(i for i, line in enumerate(lines) if line.rstrip() == "pins:")
    except StopIteration:
        raise EngineError("kit.yaml has no block `pins:` to write into") from None
    end = _block(lines, pins, 0)
    block = [f"  {SET}:"] + [f"    {json.dumps(name)}: {json.dumps(sha256)}"
                             for name, sha256 in sorted(wanted.items())]
    for i in range(pins + 1, end):
        if lines[i].rstrip() == f"  {SET}:":
            lines[i:_block(lines, i, 2)] = block
            break
    else:
        if SET in ((yaml.safe_load(text) or {}).get("pins") or {}):
            raise EngineError(f"kit.yaml: pins.{SET} is written in a form this command does "
                              f"not edit (a comment on its line, or a flow mapping): write "
                              f"it as a block, `  {SET}:` alone on its line")
        lines[end:end] = block
    new = "\n".join(lines)
    before, after = yaml.safe_load(text), yaml.safe_load(new)
    if not isinstance(after, dict) or (after.get("pins") or {}).get(SET) != wanted:
        raise EngineError("kit.yaml: the engine set could not be written into `pins`")
    after["pins"] = {key: value for key, value in after["pins"].items() if key != SET}
    before["pins"] = {key: value for key, value in (before.get("pins") or {}).items()
                      if key != SET}
    if before != after:
        raise EngineError("kit.yaml: writing the engine set would change another key")
    return new


REGISTRY = "standard/methods/registry.json"


def _pins(kit: dict) -> dict:
    return kit["pins"] if isinstance(kit.get("pins"), dict) else {}


def refusals(kit: dict, data: dict) -> tuple[list[str], list[str]]:
    """Why the current entries are not written into a kit: what the kit names is no
    current entry. Each line names the entry and says whether it is superseded.

    Two lists. The first holds what the kit's own build recorded: the SHA-256 of
    the registry in a generated kit, and the version of an engine under
    `pins.engines` that the manifest has an entry for. Only a new build changes
    those. The second holds the entries of an engine set written earlier, which
    `--rebuilt` replaces.
    """
    now = {entry["name"]: entry for entry in data["entries"]}
    past = data["superseded"]

    def judge(name: str, field: str, value: str) -> str | None:
        current_entry = now.get(name)
        if current_entry is not None and current_entry[field] == value:
            return None
        short = value[:12] if field == "sha256" else value
        if any(entry["name"] == name and entry[field] == value for entry in past):
            return (f"{name} at {short} is superseded" + (
                f"; the current entry is {current_entry[field][:12]}" if current_entry
                else " and withdrawn"))
        return f"{name} at {short} is no entry of {MANIFEST}"

    pins = _pins(kit)
    built: list[str] = []
    registry = pins.get("registry_sha256")
    if registry is not None:
        # An unquoted SHA-256 of decimal digits only is a number to YAML.
        built.append(judge(REGISTRY, "sha256", registry) if isinstance(registry, str)
                     else f"{REGISTRY}: pins.registry_sha256 is not a text; write the "
                          "SHA-256 in quotes")
    engines = pins.get("engines") if isinstance(pins.get("engines"), dict) else {}
    named = set(now) | {entry["name"] for entry in past}
    for name, version in sorted(engines.items()):
        if name in named:
            built.append(judge(name, "version", str(version)))
    earlier = pins.get(SET) if isinstance(pins.get(SET), dict) else {}
    pinned = [judge(str(name), "sha256", str(sha256)) for name, sha256 in sorted(earlier.items())]
    return [line for line in built if line], [line for line in pinned if line]


def pin(kit_dir: Path, data: dict, rebuilt: bool = False, out: Out = print) -> int:
    """`specfirst engines pin`: 0 written or unchanged, 1 refused."""
    path = kit_dir / KIT_FILE
    if not path.is_file():
        out(f"engines pin: no {KIT_FILE} in {kit_dir}")
        return 1
    text = path.read_bytes().decode("ascii")
    try:
        kit = yaml.safe_load(text)
    except yaml.YAMLError as error:
        out(f"engines pin: {path} is no YAML: {error}")
        return 1
    if not isinstance(kit, dict) or "\r" in text:
        out(f"engines pin: {path} is no kit manifest with LF line ends")
        return 1
    built, pinned = refusals(kit, data)
    refused = built + ([] if rebuilt else pinned)
    if refused:
        for line in built:
            out(f"refused: {line} (the kit's own record of its build)")
        for line in [] if rebuilt else pinned:
            out(f"refused: {line} (pins.{SET})")
        out(f"engines pin: nothing written; {len(refused)} refused. Build the kit again "
            "with the current engines" + ("" if built else ", then pin it with --rebuilt"))
        return 1
    for line in pinned:
        out(f"replaced: {line}")
    wanted = {entry["name"]: entry["sha256"] for entry in data["entries"]}
    if (kit.get("pins") or {}).get(SET) == wanted:
        out(f"engines pin: {path} holds the {len(wanted)} current entries already")
        return 0
    try:
        new = with_set(text, wanted)
    except EngineError as error:
        out(f"engines pin: {error}")
        return 1
    path.write_bytes(new.encode("ascii"))
    out(f"engines pin: {len(wanted)} entries written to pins.{SET} of {path}")
    return 0


# ---- the command --------------------------------------------------------------------------


def add_parser(commands: argparse._SubParsersAction) -> None:
    parser = commands.add_parser(
        "engines", help="the engine manifest: write or check it, fetch its files, pin a kit")
    actions = parser.add_subparsers(dest="action", required=True)
    p_manifest = actions.add_parser("manifest", help="the manifest of the checkout")
    how = p_manifest.add_mutually_exclusive_group()
    how.add_argument("--write", action="store_true", help=f"write {MANIFEST}")
    how.add_argument("--check", action="store_true",
                     help=f"fail when {MANIFEST} is not the manifest of the checkout")
    p_fetch = actions.add_parser("fetch", help="fetch the files of the manifest by SHA-256")
    p_fetch.add_argument("--to", type=Path, metavar="DIR",
                         help="where the files go (default: build/engines)")
    p_fetch.add_argument("--from", dest="base", metavar="BASE",
                         help="a folder or an https URL that holds the assets of a release; "
                              "without it a file of the repository comes from the checkout")
    p_fetch.add_argument("--verify", action="store_true",
                         help="fetch nothing; check what is there")
    p_fetch.add_argument("--all", action="store_true", help="the superseded entries too")
    p_assets = actions.add_parser(
        "assets", help="copy the fetched files into a flat folder under their asset names")
    p_assets.add_argument("out", type=Path, metavar="DIR", help="the folder to fill")
    p_assets.add_argument("--to", type=Path, metavar="DIR",
                          help="the fetch folder they come from (default: build/engines)")
    p_pin = actions.add_parser("pin", help="write the current entries into a kit's kit.yaml")
    p_pin.add_argument("kit", type=Path, help="the folder of a kit")
    p_pin.add_argument("--rebuilt", action="store_true",
                       help="the kit was built again with the current engines: replace "
                            "the entries it held")


def command(root: Path, args: argparse.Namespace, out: Out = print) -> int:
    try:
        if args.action == "manifest":
            if args.check:
                problems = stale(root)
                for line in problems:
                    out(f"engines: {line}")
                out("engines: FAILED; run `specfirst engines manifest --write`" if problems
                    else f"engines: {MANIFEST} is the manifest of the checkout")
                return 1 if problems else 0
            path = root / MANIFEST
            old = load(root) if path.is_file() else empty()
            new = updated(old, current(root))
            if args.write:
                path.write_bytes(text_of(new).encode("ascii"))
                moved = len(new["superseded"]) - len(old["superseded"])
                out(f"engines: {len(new['entries'])} entries written to {MANIFEST}; "
                    f"{moved} moved to superseded")
            else:
                out(text_of(new).rstrip("\n"))
            return 0
        data = load(root)
        if args.action == "fetch":
            dest = args.to or root / "build" / "engines"
            return 0 if fetch(data, dest, root, args.base, args.verify, args.all, out) else 1
        if args.action == "assets":
            return 0 if assets(data, args.to or root / "build" / "engines", args.out, out) else 1
        return pin(args.kit, data, args.rebuilt, out)
    except EngineError as error:
        out(f"engines: {error}")
        return 1
