"""`specfirst fetch`: clone the pinned sources into the cache and verify them.

Each source is fetched at exactly its pinned commit (a shallow fetch of that
one commit) and then checked: HEAD is the pinned commit, the working tree is
clean (no changed, added or ignored file), and every pinned file has its
SHA-256. With verify_only nothing is downloaded.

A source of zips (ADR-047) is fetched by member: only the members the kits
name, each read by HTTP range requests from its zip after the zip's size and
ETag were found as pinned, its CRC-32 checked as it is read, then its SHA-256
held to the kit's. With verify_only nothing is requested: every named member
is in the cache with its pinned SHA-256, and no other file is.
"""

from __future__ import annotations

import hashlib
import io
import os
import subprocess
import time
import urllib.error
import urllib.request
import zipfile
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from specfirst.paths import cache_dir
from specfirst.sources import Manifest, PinnedFile, Source, Zip, load_manifest, manifest_path

# Settings that keep the clone byte-identical on every platform.
_GIT = ["git", "-c", "core.autocrlf=false", "-c", "advice.detachedHead=false"]
# What a run in CI prints for a source it may not fetch there.
SKIP = ("skip {name:15s} not fetched in CI: ci_fetchable is false (terms, a login, a "
        "registration or unclear terms for reuse)  ({repository})")
# What a request of a source of zips says of itself: the program, no person.
USER_AGENT = "specfirst-fetch (range reader; ADR-047)"
# The read size of a zip's directory and members: a member is read from its local header
# in blocks of this size, so a small member costs one request.
RANGE_BLOCK = 1 << 18
# The compression methods a member may have: stored and Deflate. No Deflate64 reader is
# installed (ADR-043, decision 2; ADR-047, decision 3).
METHODS = {zipfile.ZIP_STORED: "stored", zipfile.ZIP_DEFLATED: "Deflate"}


class GitError(RuntimeError):
    """A git command failed."""


@dataclass(frozen=True)
class Result:
    name: str
    ok: bool
    action: str  # present | fetched | updated | missing | error
    detail: str


def _git(args: list[str], cwd: Path) -> str:
    done = subprocess.run([*_GIT, *args], cwd=cwd, capture_output=True, text=True)
    if done.returncode != 0:
        message = (done.stderr or done.stdout).strip().splitlines()
        raise GitError(f"git {' '.join(args)}: {message[-1] if message else 'failed'}")
    return done.stdout


def head_commit(dest: Path) -> str | None:
    try:
        return _git(["rev-parse", "--verify", "HEAD"], dest).strip()
    except GitError:
        return None


def changed_paths(dest: Path) -> list[str]:
    """Modified, deleted, untracked or ignored paths. An empty list means a clean tree.

    Ignored files count: a source may ignore the very files a run leaves
    behind (Pilot 7 ignores its `*-yamaa.parquet` outputs), and a fresh
    fetch has none.
    """
    out = _git(["status", "--porcelain", "--untracked-files=all", "--ignored"], dest)
    return [line[3:] for line in out.splitlines() if line.strip()]


def _download(src: Source, dest: Path, attempts: int = 3) -> None:
    last: GitError | None = None
    for attempt in range(attempts):
        try:
            _git(["fetch", "--quiet", "--depth", "1", "origin", src.commit], dest)
            _git(["checkout", "--quiet", "--detach", "--force", src.commit], dest)
            return
        except GitError as error:
            last = error
            time.sleep(2 * attempt)
    assert last is not None
    raise last


def fetch_source(src: Source, cache: Path, verify_only: bool = False) -> Result:
    dest = cache / src.name
    action = "present"
    try:
        if not (dest / ".git").exists():
            if verify_only:
                return Result(src.name, False, "missing", "not in the cache; run `specfirst fetch`")
            if dest.exists() and any(dest.iterdir()):
                return Result(src.name, False, "error", f"{dest} exists and is not a git clone")
            dest.mkdir(parents=True, exist_ok=True)
            _git(["init", "--quiet"], dest)
            _git(["remote", "add", "origin", src.url], dest)
            action = "fetched"
        head = head_commit(dest)
        if head != src.commit:
            if verify_only:
                return Result(src.name, False, "error", f"HEAD is {head}, pinned is {src.commit}")
            _download(src, dest)
            action = "fetched" if action == "fetched" else "updated"
            head = head_commit(dest)
        if head != src.commit:
            return Result(src.name, False, "error", f"HEAD is {head}, pinned is {src.commit}")
        changed = changed_paths(dest)
        if changed:
            detail = f"working tree is not clean: {len(changed)} path(s), first: {changed[0]}"
            return Result(src.name, False, "error", detail)
    except GitError as error:
        return Result(src.name, False, "error", str(error))
    return Result(src.name, True, action, src.commit)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_file(pin: PinnedFile, cache: Path) -> Result:
    label = f"{pin.source}:{pin.path}"
    path = cache / pin.source / Path(*pin.path.split("/"))
    if not path.is_file():
        return Result(label, False, "missing", "file not found")
    actual = sha256_of(path)
    if actual != pin.sha256:
        return Result(label, False, "error", f"sha256 is {actual}, pinned is {pin.sha256}")
    return Result(label, True, "present", pin.sha256)


def fetch_all(
    manifest: Manifest,
    cache: Path,
    only: Iterable[str] | None = None,
    verify_only: bool = False,
    out: Callable[[str], None] = print,
    ci: bool = False,
    members: Mapping[str, Mapping[str, str]] | None = None,
    http: Http | None = None,
) -> bool:
    """Fetch and verify. Returns True when every source and file is as pinned.

    `members` gives, for each source of zips, the members the kits name (`kit_members`).

    With `ci`, a source with `ci_fetchable: false` (one behind terms, a login
    or a registration) and its pinned files are skipped and named: they are
    neither fetched nor verified, and they do not fail the run (issue #55).
    """
    wanted = set(only) if only else None
    if wanted:
        unknown = sorted(wanted - {s.name for s in manifest.sources})
        if unknown:
            out(f"unknown source(s): {', '.join(unknown)}")
            return False
    out(f"cache: {cache}")
    ok = True
    skipped = [src.name for src in manifest.sources if ci and not src.ci_fetchable]
    for src in manifest.sources:
        if wanted and src.name not in wanted:
            continue
        if src.name in skipped:
            out(SKIP.format(name=src.name, repository=src.repository or src.web_url))
            continue
        if src.zips:
            named = (members or {}).get(src.name, {})
            result = fetch_zip_source(src, cache, named, verify_only, http)
            where = src.web_url
        else:
            result = fetch_source(src, cache, verify_only)
            where = src.repository
        ok = ok and result.ok
        mark = "ok  " if result.ok else "FAIL"
        out(f"{mark} {src.name:15s} {result.action:8s} {result.detail}  ({where})")
    for pin in manifest.files:
        if wanted and pin.source not in wanted:
            continue
        if pin.source in skipped:
            out(f"skip {pin.source}:{pin.path}  its source is skipped")
            continue
        result = verify_file(pin, cache)
        ok = ok and result.ok
        mark = "ok  " if result.ok else "FAIL"
        out(f"{mark} {result.name}  sha256 {result.detail}")
    named = [name for name in skipped if not wanted or name in wanted]
    if not ok:
        out("fetch: FAILED")
    elif named:
        out(f"fetch: every pin verified but those of {len(named)} skipped source(s): "
            f"{', '.join(named)}")
    else:
        out("fetch: every pin verified")
    return ok


class ZipFetchError(RuntimeError):
    """A zip or one of its members is not as pinned, or could not be read."""


class Http(Protocol):
    """What the fetch of a source of zips asks of the web: a zip's headers and a range
    of its bytes, the range only while the object still has the pinned ETag."""

    def head(self, url: str) -> tuple[int, Mapping[str, str]]: ...

    def get_range(self, url: str, start: int, end: int, etag: str) -> bytes: ...


class UrlHttp:
    """`Http` on the standard library. A range is asked with If-Match, so a server that
    has another object under the URL answers 412 and no byte of it is taken."""

    def __init__(self, attempts: int = 3, timeout: float = 120.0) -> None:
        self.attempts, self.timeout = attempts, timeout

    def head(self, url: str) -> tuple[int, Mapping[str, str]]:
        request = urllib.request.Request(url, method="HEAD",
                                         headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.status, dict(response.headers.items())
        except urllib.error.HTTPError as error:
            return error.code, dict(error.headers.items())
        except (urllib.error.URLError, OSError) as error:
            raise ZipFetchError(f"{url}: no answer ({error})") from error

    def get_range(self, url: str, start: int, end: int, etag: str) -> bytes:
        request = urllib.request.Request(url, headers={
            "User-Agent": USER_AGENT, "Range": f"bytes={start}-{end}",
            "If-Match": f'"{etag}"'})
        last: Exception | None = None
        for attempt in range(self.attempts):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    if response.status != 206:
                        raise ZipFetchError(f"{url}: a range was answered {response.status}, "
                                            "not 206")
                    expected = f"bytes {start}-{end}/"
                    if not str(response.headers.get("Content-Range", "")).startswith(expected):
                        raise ZipFetchError(f"{url}: the server sent another range than "
                                            f"{start}-{end}")
                    data = response.read()
                if len(data) != end - start + 1:
                    raise ZipFetchError(f"{url}: {len(data)} bytes for a range of "
                                        f"{end - start + 1}")
                return data
            except urllib.error.HTTPError as error:
                if error.code == 412:
                    raise ZipFetchError(f"{url}: the object changed while it was read (412: "
                                        "its ETag is no longer the pinned one)") from error
                last = error
            except (urllib.error.URLError, OSError) as error:
                last = error
            time.sleep(2 * attempt)
        raise ZipFetchError(f"{url}: bytes {start}-{end} not read ({last})")


class RangeFile(io.RawIOBase):
    """A zip on the web as a file that reads by range, for `zipfile`."""

    def __init__(self, http: Http, item: Zip) -> None:
        self.http, self.item, self.pos = http, item, 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.pos, io.SEEK_END: self.item.size}[whence]
        self.pos = max(0, base + offset)
        return self.pos

    def readinto(self, buffer) -> int:  # type: ignore[override]
        count = min(len(buffer), self.item.size - self.pos)
        if count <= 0:
            return 0
        data = self.http.get_range(self.item.url, self.pos, self.pos + count - 1,
                                   self.item.etag)
        buffer[:count] = data
        self.pos += count
        return count


# What a changed object asks for: every track's clean-clone gate fetches the source, so the
# failure says who pins it again and how (ADR-047, the base session's note of 2026-12-09).
REPIN = ("pinned again by track phmpt (sources.yaml, the kit's pins.sources, then "
         "`specfirst kit lock`); tell base (ADR-047)")


def object_problem(source: str, item: Zip, status: int,
                   headers: Mapping[str, str]) -> str | None:
    """Why the zip on the web is not the pinned object, from its headers; None if it is."""
    fields = {key.lower(): value for key, value in headers.items()}
    where = f"source {source}, zip {item.file}"
    if status != 200:
        return f"{where}: answered {status}, not 200"
    length, etag = fields.get("content-length"), str(fields.get("etag", "")).strip('"')
    if str(length) != str(item.size):
        return f"{where}: the object changed: {length} bytes, pinned {item.size}; {REPIN}"
    if etag != item.etag:
        return f"{where}: the object changed: ETag {etag or 'none'}, pinned {item.etag}; {REPIN}"
    return None


def _cached_files(dest: Path) -> set[str]:
    if not dest.is_dir():
        return set()
    return {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}


def _read_member(archive: zipfile.ZipFile, name: str, target: Path) -> None:
    try:
        info = archive.getinfo(name)
    except KeyError as error:
        raise ZipFetchError(f"{name}: not a member of the zip") from error
    if info.compress_type not in METHODS:
        raise ZipFetchError(f"{name}: compression method {info.compress_type}, not stored or "
                            "Deflate; no reader of it is installed")
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    try:
        # zipfile checks the CRC-32 of the directory when the member is read to its end.
        with archive.open(info) as member, open(part, "wb") as handle:
            for block in iter(lambda: member.read(1 << 20), b""):
                handle.write(block)
        os.replace(part, target)
    finally:
        part.unlink(missing_ok=True)


def fetch_zip_source(src: Source, cache: Path, named: Mapping[str, str],
                     verify_only: bool = False, http: Http | None = None) -> Result:
    """Fetch and verify the members of a source of zips that the kits name.

    `named` maps a member's place in the source (`<zip stem>/<member name>`, a kit's
    `from`) to the SHA-256 the kit pins. A first fetch writes the member after its CRC-32
    is checked and fails on its hash; `specfirst kit lock` pins it.
    """
    dest = cache / src.name
    for origin in sorted(named):
        stem = origin.split("/", 1)[0]
        if "/" not in origin or src.zip_of(stem) is None:
            return Result(src.name, False, "error", f"{origin}: names no zip of the source")
    stray = sorted(_cached_files(dest) - set(named))
    if stray:
        return Result(src.name, False, "error",
                      f"{len(stray)} file(s) that no kit names, first: {stray[0]}")
    todo = [o for o in sorted(named)
            if not ((dest / o).is_file() and sha256_of(dest / o) == named[o])]
    if not todo:
        return Result(src.name, True, "present", f"{len(named)} member(s) as pinned")
    if verify_only:
        first = todo[0]
        state = "SHA-256 is not the pinned one" if (dest / first).is_file() else "missing"
        action = "error" if (dest / first).is_file() else "missing"
        return Result(src.name, False, action,
                      f"{len(todo)} of {len(named)} member(s) not as pinned, first: {first} "
                      f"({state}); run `specfirst fetch`")
    http = http or UrlHttp()
    by_zip: dict[str, list[str]] = {}
    for origin in todo:
        by_zip.setdefault(origin.split("/", 1)[0], []).append(origin)
    try:
        for stem, origins in sorted(by_zip.items()):
            item = src.zip_of(stem)
            assert item is not None
            status, headers = http.head(item.url)
            problem = object_problem(src.name, item, status, headers)
            if problem:
                return Result(src.name, False, "error", problem)
            raw = io.BufferedReader(RangeFile(http, item), buffer_size=RANGE_BLOCK)
            with zipfile.ZipFile(raw) as archive:
                for origin in origins:
                    _read_member(archive, origin.split("/", 1)[1], dest / origin)
    except (ZipFetchError, zipfile.BadZipFile, OSError) as error:
        return Result(src.name, False, "error", str(error))
    wrong = [o for o in todo if sha256_of(dest / o) != named[o]]
    if wrong:
        return Result(src.name, False, "error",
                      f"{len(wrong)} member(s) fetched whose SHA-256 is not the kit's pin, "
                      f"first: {wrong[0]}; a first fetch is pinned by `specfirst kit lock "
                      "<kit>`")
    return Result(src.name, True, "fetched", f"{len(todo)} of {len(named)} member(s)")


def kit_members(root: Path, manifest: Manifest) -> tuple[dict[str, dict[str, str]], list[str]]:
    """The members of each source of zips that the kits name: source -> `from` -> SHA-256,
    and the problems found (a kit.yaml that is not YAML, a member named badly, two pins of
    one member). Only the `files` of each kit.yaml are read, so that a kit's other
    problems stay those of its own checks."""
    import re

    import yaml

    zipped = {src.name for src in manifest.sources if src.zips}
    members: dict[str, dict[str, str]] = {name: {} for name in zipped}
    problems: list[str] = []
    if not zipped:
        return members, problems
    sha256 = re.compile(r"^[0-9a-f]{64}$")
    for path in sorted((root / "kits").glob("*/kit.yaml")):
        kit = path.parent.name
        try:
            with open(path, encoding="ascii") as handle:
                data = yaml.safe_load(handle)
        except (OSError, ValueError, yaml.YAMLError) as error:
            problems.append(f"{kit}: kit.yaml cannot be read ({error})")
            continue
        files = data.get("files") if isinstance(data, dict) else None
        for entry in files if isinstance(files, list) else []:
            if not isinstance(entry, dict) or entry.get("source") not in zipped:
                continue
            origin, pin = entry.get("from"), entry.get("sha256")
            if (not isinstance(origin, str) or origin.startswith("/") or "\\" in origin
                    or any(part in ("", ".", "..") for part in origin.split("/"))
                    or not isinstance(pin, str) or not sha256.match(pin)):
                problems.append(f"{kit}: a member of {entry.get('source')} needs a relative "
                                "'from' and a 'sha256' of 64 hex digits")
                continue
            held = members[entry["source"]].setdefault(origin, pin)
            if held != pin:
                problems.append(f"{entry['source']}:{origin}: two kits pin it with two hashes")
    return members, problems


def in_ci(environ: Mapping[str, str] | None = None) -> bool:
    """Whether the run is one of a CI service: GitHub Actions and others set CI=true."""
    value = (os.environ if environ is None else environ).get("CI", "")
    return value.strip().lower() in ("true", "1")


def run(
    root: Path,
    only: Iterable[str] | None = None,
    verify_only: bool = False,
    out: Callable[[str], None] = print,
    ci: bool | None = None,
) -> int:
    """`specfirst fetch`. `ci` None: as the environment says (`in_ci`)."""
    manifest = load_manifest(manifest_path(root))
    ci = in_ci() if ci is None else ci
    members, problems = kit_members(root, manifest)
    for problem in problems:
        out(f"FAIL kits: {problem}")
    done = fetch_all(manifest, cache_dir(root), only, verify_only, out, ci, members)
    return 0 if done and not problems else 1
