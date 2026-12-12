"""The manifest of pinned sources agrees with PLAN.md appendix A and SOURCES.md."""

from __future__ import annotations

import re

import pytest

from specfirst.sources import ManifestError, load_manifest, manifest_path, parse_manifest

ROW = re.compile(
    r"^\| [^|]+ \| ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+) \| ([0-9a-f]{40})\b", re.MULTILINE
)
# A row of a source of zips (ADR-047, decision 7): its folder for the repository, and its
# zips with their sizes and ETags for the commit.
ZIP_ROW = re.compile(r"^\| [^|]+ \| (https://\S+/) \| ([^|]+) \|", re.MULTILINE)
ZIP = re.compile(r"([A-Za-z0-9._~-]+\.zip) \(([0-9]+) bytes, ETag ([0-9a-f]{32}(?:-[0-9]+)?)\)")


@pytest.fixture(scope="module")
def manifest(root):
    return load_manifest(manifest_path(root))


def appendix_a(root) -> str:
    plan = (root / "PLAN.md").read_text(encoding="ascii")
    return plan.split("## Appendix A. Pinned sources", 1)[1].split("## Appendix B", 1)[0]


def test_manifest_is_appendix_a(root, manifest):
    planned = set(ROW.findall(appendix_a(root)))
    assert len(planned) == 16
    assert {(s.repository, s.commit) for s in manifest.sources if not s.zips} == planned
    zipped = [(folder, ZIP.findall(cell)) for folder, cell in ZIP_ROW.findall(appendix_a(root))]
    assert len(zipped) == 1 and len(zipped[0][1]) == 2
    assert {(folder + name, int(size), etag) for folder, zips in zipped
            for name, size, etag in zips} == {
        (z.url, z.size, z.etag) for s in manifest.sources for z in s.zips}


def test_pinned_ars_example_is_the_one_in_the_plan(root, manifest):
    text = appendix_a(root)
    (pin,) = [f for f in manifest.files if f.source == "ars"]
    assert pin.path in text.replace("`", "")
    assert pin.sha256 in text


def test_sources_md_records_every_source(root, manifest):
    text = (root / "third_party" / "SOURCES.md").read_text(encoding="ascii")
    for src in manifest.sources:
        assert src.web_url in text, src.name
        assert src.commit in text, src.name
        for item in src.zips:  # a source of zips: each zip with its size and ETag
            assert f"{item.file} ({item.size} bytes, ETag {item.etag})" in text, item.file
    for pin in manifest.files:
        assert pin.sha256 in text, pin.path


ADAPTED = re.compile(
    r"^\| `([^`|]+)` \| (https://github\.com/\S+) .*?\| ([0-9a-f]{40}) \| "
    r".*?`(third_party/licenses/[^`]+)`",
    re.MULTILINE,
)


def test_adapted_code_names_its_source_and_carries_its_license(root, manifest):
    """Rule 1 of PLAN.md section 2.1, and the notice an MIT license asks to keep."""
    text = (root / "third_party" / "SOURCES.md").read_text(encoding="ascii")
    rows = ADAPTED.findall(text)
    # This test checks the rows that are there. tests/pilot (A5-adapted) looks for
    # adapted code that nobody recorded.
    assert [row[0] for row in rows] == [
        "src/specfirst/machine/lineage.py", "src/specfirst/machine/runner.py"]
    for file, url, commit, license_file in rows:
        assert any(url == src.web_url and commit == src.commit for src in manifest.sources)
        notice = (root / license_file).read_text(encoding="ascii")
        assert "Copyright (c)" in notice and "Permission is hereby granted" in notice
        code = (root / file).read_text(encoding="ascii")
        assert commit in code and license_file in code and "Copyright (c)" in code


def entry(**changes):
    base = {
        "name": "demo",
        "title": "Demo",
        "repository": "example/demo",
        "commit": "a" * 40,
        "license": "MIT",
        "used_for": "tests",
        "ci_fetchable": True,
    }
    return {**base, **changes}


def without(key):
    return {name: value for name, value in entry().items() if name != key}


def test_default_url_is_github():
    (src,) = parse_manifest({"sources": [entry()]}).sources
    assert src.url == "https://github.com/example/demo.git"
    assert src.web_url == "https://github.com/example/demo"


@pytest.mark.parametrize(
    "sources, files",
    [
        ([entry(commit="abc123")], []),  # a short commit is not a pin
        ([entry(commit="A" * 40)], []),
        ([entry(), entry()], []),  # the same name twice
        ([entry(name="Bad Name")], []),
        ([entry(repository="not-a-repository")], []),
        ([entry(license="")], []),
        ([without("ci_fetchable")], []),  # every source says whether CI may fetch it
        ([entry(ci_fetchable="no")], []),  # a text is not a truth value
        ([entry(ci_fetchable=None)], []),
        ([entry()], [{"source": "other", "path": "a.txt", "sha256": "b" * 64}]),
        ([entry()], [{"source": "demo", "path": "../a.txt", "sha256": "b" * 64}]),
        ([entry()], [{"source": "demo", "path": "/etc/passwd", "sha256": "b" * 64}]),
        ([entry()], [{"source": "demo", "path": "a.txt", "sha256": "b" * 10}]),
    ],
)
def test_bad_manifests_are_rejected(sources, files):
    with pytest.raises(ManifestError):
        parse_manifest({"sources": sources, "files": files})


def test_manifest_must_be_a_mapping():
    with pytest.raises(ManifestError):
        parse_manifest([])


def test_every_pinned_source_says_whether_ci_may_fetch_it(root, manifest):
    """Issue #55: the flag is written out for each source. The 16 repositories of appendix
    A need no terms accepted, no login and no registration; the one source of zips, a
    release whose terms for reuse are unclear, has false (ADR-043, decision 4)."""
    with open(manifest_path(root), encoding="ascii") as handle:
        text = handle.read()
    assert text.count("\n    ci_fetchable: ") == len(manifest.sources)
    assert all(src.ci_fetchable for src in manifest.sources if not src.zips)
    assert [src.name for src in manifest.sources if not src.ci_fetchable] == ["phmpt-p201"]
    (src,) = parse_manifest({"sources": [entry(ci_fetchable=False)]}).sources
    assert src.ci_fetchable is False
