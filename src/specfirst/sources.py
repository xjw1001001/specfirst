"""The manifest of pinned public sources (third_party/sources.yaml).

PLAN.md appendix A is the list. Rule R3: engines are pinned by version,
inputs by commit and SHA-256.

A source is a git repository at a commit, or a list of zips on a web server
whose members are fetched one by one (ADR-047): each zip pinned by its URL,
size and ETag, each member by the SHA-256 that a kit's manifest gives it.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
# A zip's address: https, a host, and a path that ends in the zip's file name.
_ZIP_URL = re.compile(r"^https://[A-Za-z0-9.-]+(?::[0-9]+)?/(?:[A-Za-z0-9._~-]+/)*"
                      r"[A-Za-z0-9._~-]+\.zip$")
# An ETag as S3 gives it, without its quotes: a digest, perhaps with the number of parts.
_ETAG = re.compile(r"^[0-9a-f]{32}(?:-[0-9]+)?$")


class ManifestError(ValueError):
    """The manifest is not usable."""


@dataclass(frozen=True)
class Zip:
    """A zip whose members are fetched by range (ADR-047): the object is held to its size
    and ETag before any byte of it is read."""

    url: str
    size: int
    etag: str  # without the quotes HTTP puts around it

    @property
    def file(self) -> str:
        return self.url.rsplit("/", 1)[1]

    @property
    def stem(self) -> str:
        """The folder of its members in the cache, and the first part of a kit's `from`."""
        return self.file[: -len(".zip")]


def zips_pin(zips: tuple[Zip, ...]) -> str:
    """The pin of a source of zips, which a kit names like a commit: the SHA-256 of one
    line per zip, `url size etag`, sorted. A changed zip changes it."""
    lines = sorted(f"{z.url} {z.size} {z.etag}" for z in zips)
    return hashlib.sha256(("\n".join(lines) + "\n").encode("ascii")).hexdigest()


@dataclass(frozen=True)
class Source:
    name: str  # folder name in the cache
    title: str
    repository: str  # GitHub owner/name; empty for a source of zips
    commit: str  # the pinned commit; for a source of zips, `zips_pin` of its zips
    license: str
    used_for: str
    url: str  # what git clones from
    # False for a source behind terms, a login or a registration: `specfirst fetch --ci`
    # skips it and says so (issue #55, docs/decisions/ADR-035.md). The manifest must say
    # which; the default is for a Source built in code.
    ci_fetchable: bool = True
    # A source of zips (ADR-047): its members are fetched by range, not cloned.
    zips: tuple[Zip, ...] = ()

    @property
    def web_url(self) -> str:
        if self.zips:
            return self.zips[0].url.rsplit("/", 1)[0] + "/"
        return f"https://github.com/{self.repository}"

    def zip_of(self, stem: str) -> Zip | None:
        for item in self.zips:
            if item.stem == stem:
                return item
        return None


@dataclass(frozen=True)
class PinnedFile:
    source: str
    path: str  # relative to the source's root, with forward slashes
    sha256: str
    note: str = ""


@dataclass(frozen=True)
class Manifest:
    sources: tuple[Source, ...]
    files: tuple[PinnedFile, ...]

    def source(self, name: str) -> Source:
        for src in self.sources:
            if src.name == name:
                return src
        raise KeyError(name)


def _text(entry: dict, key: str, where: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ManifestError(f"{where}: '{key}' is missing or empty")
    return value.strip()


def parse_manifest(data: object) -> Manifest:
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        raise ManifestError("manifest: expected a mapping with a 'sources' list")
    sources: list[Source] = []
    for i, entry in enumerate(data["sources"]):
        where = f"sources[{i}]"
        if not isinstance(entry, dict):
            raise ManifestError(f"{where}: expected a mapping")
        name = _text(entry, "name", where)
        where = f"source '{name}'"
        if not _NAME.match(name):
            raise ManifestError(f"{where}: the name must match {_NAME.pattern}")
        if any(s.name == name for s in sources):
            raise ManifestError(f"{where}: listed twice")
        ci_fetchable = entry.get("ci_fetchable")
        if not isinstance(ci_fetchable, bool):
            raise ManifestError(f"{where}: 'ci_fetchable' must be true or false: false for a "
                                "source behind terms, a login or a registration, or one "
                                "whose terms for reuse are unclear")
        if "zips" in entry:
            if {"repository", "commit", "url"} & set(entry):
                raise ManifestError(f"{where}: a source is a git repository or a list of "
                                    "zips, not both")
            zips = _zips(entry["zips"], where)
            repository, commit, url = "", zips_pin(zips), ""
        else:
            zips = ()
            repository = _text(entry, "repository", where)
            if not _REPOSITORY.match(repository):
                raise ManifestError(f"{where}: 'repository' must be owner/name")
            commit = _text(entry, "commit", where)
            if not _COMMIT.match(commit):
                raise ManifestError(f"{where}: 'commit' must be 40 lower-case hex digits")
            url = entry.get("url") or f"https://github.com/{repository}.git"
        sources.append(
            Source(
                name=name,
                title=_text(entry, "title", where),
                repository=repository,
                commit=commit,
                license=_text(entry, "license", where),
                used_for=_text(entry, "used_for", where),
                url=str(url),
                ci_fetchable=ci_fetchable,
                zips=zips,
            )
        )
    files: list[PinnedFile] = []
    for i, entry in enumerate(data.get("files") or []):
        where = f"files[{i}]"
        if not isinstance(entry, dict):
            raise ManifestError(f"{where}: expected a mapping")
        source = _text(entry, "source", where)
        if not any(s.name == source for s in sources):
            raise ManifestError(f"{where}: unknown source '{source}'")
        if any(s.name == source and s.zips for s in sources):
            raise ManifestError(f"{where}: the members of a source of zips are pinned by the "
                                "kits that name them, not here")
        path = _text(entry, "path", where)
        if path.startswith("/") or "\\" in path or ".." in path.split("/"):
            raise ManifestError(f"{where}: 'path' must be relative, with forward slashes")
        sha256 = _text(entry, "sha256", where)
        if not _SHA256.match(sha256):
            raise ManifestError(f"{where}: 'sha256' must be 64 lower-case hex digits")
        files.append(PinnedFile(source, path, sha256, str(entry.get("note") or "")))
    return Manifest(tuple(sources), tuple(files))


def _zips(value: object, where: str) -> tuple[Zip, ...]:
    if not isinstance(value, list) or not value:
        raise ManifestError(f"{where}: 'zips' must be a list of zips")
    found: list[Zip] = []
    for i, item in enumerate(value):
        here = f"{where}, zips[{i}]"
        if not isinstance(item, dict) or set(item) != {"url", "size", "etag"}:
            raise ManifestError(f"{here}: a zip is exactly its 'url', 'size' and 'etag'")
        url, size, etag = item["url"], item["size"], item["etag"]
        if not isinstance(url, str) or not _ZIP_URL.match(url):
            raise ManifestError(f"{here}: 'url' must be an https address of a .zip file")
        if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
            raise ManifestError(f"{here}: 'size' must be its length in bytes")
        if not isinstance(etag, str) or not _ETAG.match(etag):
            raise ManifestError(f"{here}: 'etag' must be the ETag without its quotes")
        zipped = Zip(url, size, etag)
        if any(z.stem == zipped.stem for z in found):
            raise ManifestError(f"{here}: a second zip named {zipped.file}")
        found.append(zipped)
    return tuple(found)


def manifest_path(root: Path) -> Path:
    return root / "third_party" / "sources.yaml"


def load_manifest(path: Path) -> Manifest:
    with open(path, encoding="ascii") as handle:
        return parse_manifest(yaml.safe_load(handle))
