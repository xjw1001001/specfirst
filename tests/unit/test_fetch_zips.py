"""A source of zips: members fetched by range, pinned by the kits (ADR-047).

No test here reaches the network: the web is a fake over the bytes of a zip made in
memory. Each check is shown failing on its planted case (R5).
"""

from __future__ import annotations

import hashlib
import io
import struct
import zipfile
from pathlib import Path

import pytest

from specfirst import fetch, kit
from specfirst.sources import ManifestError, parse_manifest, zips_pin

ETAG = "7a19867c785081d4fe530e5e9f444cb6-41"
URL = "https://example.org/files/demo-040125.zip"
TEXT = b"DATA DM;\n  SET RAW.DM;\nRUN;\n" * 200
SMALL = b"a member of a few bytes\n"


def make_zip(members: dict[str, bytes], method: int = zipfile.ZIP_DEFLATED) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=method) as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return buffer.getvalue()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_of(data: bytes, url: str = URL, etag: str = ETAG, ci_fetchable: bool = False):
    entry = {"name": "demo-zips", "title": "Demo zips",
             "zips": [{"url": url, "size": len(data), "etag": etag}],
             "license": "none found", "used_for": "tests", "ci_fetchable": ci_fetchable}
    return parse_manifest({"sources": [entry]})


class FakeHttp:
    """The web, holding one object; a range is answered only while the object has the
    ETag the reader asks for (If-Match)."""

    def __init__(self, data: bytes, etag: str = ETAG, status: int = 200,
                 length: int | None = None) -> None:
        self.data, self.etag, self.status = data, etag, status
        self.length = len(data) if length is None else length
        self.heads: list[str] = []
        self.ranges: list[tuple[int, int]] = []

    def head(self, url):
        self.heads.append(url)
        return self.status, {"Content-Length": str(self.length), "ETag": f'"{self.etag}"'}

    def get_range(self, url, start, end, etag):
        if etag != self.etag:
            raise fetch.ZipFetchError(f"{url}: the object changed while it was read (412)")
        self.ranges.append((start, end))
        return self.data[start:end + 1]


class NoHttp:
    def head(self, url):
        raise AssertionError("a request was made")

    def get_range(self, url, start, end, etag):
        raise AssertionError("a request was made")


@pytest.fixture
def data() -> bytes:
    return make_zip({"FDA-CBER-0001_S_dm.xpt": TEXT, "folder/FDA-CBER-0002 _S_er.xpt": SMALL,
                     "other.txt": b"not named"})


def named_of(**pins: str) -> dict[str, str]:
    return {f"demo-040125/{name}": pin for name, pin in pins.items()}


DM = "demo-040125/FDA-CBER-0001_S_dm.xpt"
ER = "demo-040125/folder/FDA-CBER-0002 _S_er.xpt"


# The manifest ------------------------------------------------------------------------


def test_a_source_of_zips_has_no_commit_and_its_pin_is_its_zips(data):
    (src,) = source_of(data).sources
    assert src.repository == "" and src.zips[0].stem == "demo-040125"
    assert src.commit == zips_pin(src.zips) and len(src.commit) == 64
    assert src.web_url == "https://example.org/files/"
    assert src.zip_of("demo-040125") is src.zips[0] and src.zip_of("other") is None


def test_the_pin_of_zips_is_free_of_order_and_moves_with_any_zip():
    a = parse_manifest({"sources": [{"name": "z", "title": "Z", "license": "x",
                                     "used_for": "y", "ci_fetchable": False, "zips": [
                                         {"url": URL, "size": 10, "etag": ETAG},
                                         {"url": URL.replace("040125", "050125"), "size": 20,
                                          "etag": "0" * 32}]}]}).sources[0]
    assert zips_pin(a.zips) == zips_pin(tuple(reversed(a.zips)))
    for changed in ({"size": 11}, {"etag": "1" * 32}):
        other = dict({"url": URL, "size": 10, "etag": ETAG}, **changed)
        b = parse_manifest({"sources": [{"name": "z", "title": "Z", "license": "x",
                                         "used_for": "y", "ci_fetchable": False,
                                         "zips": [other, {"url": URL.replace("040125", "050125"),
                                                          "size": 20, "etag": "0" * 32}]}]})
        assert b.sources[0].commit != a.commit


def zip_entry(**changes):
    entry = {"name": "z", "title": "Z", "license": "x", "used_for": "y", "ci_fetchable": False,
             "zips": [{"url": URL, "size": 10, "etag": ETAG}]}
    return {**entry, **changes}


@pytest.mark.parametrize("entry", [
    zip_entry(repository="example/demo"),  # a git repository and zips at once
    zip_entry(commit="a" * 40),
    zip_entry(zips=[]),
    zip_entry(zips="https://example.org/a.zip"),
    zip_entry(zips=[{"url": URL.replace("https", "http"), "size": 10, "etag": ETAG}]),
    zip_entry(zips=[{"url": URL[:-4] + ".tar", "size": 10, "etag": ETAG}]),
    zip_entry(zips=[{"url": URL, "size": 0, "etag": ETAG}]),
    zip_entry(zips=[{"url": URL, "size": "10", "etag": ETAG}]),
    zip_entry(zips=[{"url": URL, "size": True, "etag": ETAG}]),
    zip_entry(zips=[{"url": URL, "size": 10, "etag": f'"{ETAG}"'}]),  # quotes kept
    zip_entry(zips=[{"url": URL, "size": 10, "etag": "W/abc"}]),
    zip_entry(zips=[{"url": URL, "size": 10}]),
    zip_entry(zips=[{"url": URL, "size": 10, "etag": ETAG, "note": "x"}]),
    zip_entry(zips=[{"url": URL, "size": 10, "etag": ETAG},
                    {"url": URL.replace("example.org", "example.net"), "size": 10,
                     "etag": ETAG}]),  # two zips of one name: one folder in the cache
    zip_entry(ci_fetchable=None),
])
def test_bad_sources_of_zips_are_rejected(entry):
    with pytest.raises(ManifestError):
        parse_manifest({"sources": [entry]})


def test_a_member_of_zips_is_pinned_by_a_kit_not_by_the_manifest():
    with pytest.raises(ManifestError, match="pinned by the kits"):
        parse_manifest({"sources": [zip_entry()],
                        "files": [{"source": "z", "path": "demo-040125/a.xpt",
                                   "sha256": "b" * 64}]})


# The fetch -----------------------------------------------------------------------------


def test_a_first_fetch_checks_the_crc_writes_the_member_and_asks_for_the_lock(tmp_path, data):
    (src,) = source_of(data).sources
    http = FakeHttp(data)
    result = fetch.fetch_zip_source(src, tmp_path, {DM: "0" * 64, ER: "0" * 64}, http=http)
    assert not result.ok and "specfirst kit lock" in result.detail
    assert (tmp_path / src.name / DM).read_bytes() == TEXT
    assert (tmp_path / src.name / ER).read_bytes() == SMALL
    assert http.heads == [URL]
    assert sum(end - start + 1 for start, end in http.ranges) < len(data) + fetch.RANGE_BLOCK
    # Pinned by the lock: present, and nothing more is requested.
    pins = {DM: sha(TEXT), ER: sha(SMALL)}
    again = fetch.fetch_zip_source(src, tmp_path, pins, http=NoHttp())
    assert again.ok and again.action == "present"
    assert fetch.fetch_zip_source(src, tmp_path, pins, verify_only=True, http=NoHttp()).ok
    assert not list((tmp_path / src.name).rglob("*.part"))


def test_only_the_named_members_are_fetched(tmp_path, data):
    (src,) = source_of(data).sources
    result = fetch.fetch_zip_source(src, tmp_path, {DM: sha(TEXT)}, http=FakeHttp(data))
    assert result.ok and result.action == "fetched"
    assert sorted(p.name for p in (tmp_path / src.name).rglob("*") if p.is_file()) == [
        "FDA-CBER-0001_S_dm.xpt"]


@pytest.mark.parametrize("http, says", [
    (lambda d: FakeHttp(d, etag="0" * 32), "ETag"),
    (lambda d: FakeHttp(d, length=len(d) + 1), "bytes, pinned"),
    (lambda d: FakeHttp(d, status=404), "answered 404"),
])
def test_a_changed_object_fails_and_nothing_of_it_is_read(tmp_path, data, http, says):
    (src,) = source_of(data).sources
    web = http(data)
    result = fetch.fetch_zip_source(src, tmp_path, {DM: sha(TEXT)}, http=web)
    assert not result.ok and says in result.detail
    assert result.detail.startswith("source demo-zips, zip demo-040125.zip: ")
    assert web.ranges == [] and not (tmp_path / src.name / DM).exists()


def test_a_changed_etag_says_who_pins_it_again(tmp_path, data):
    """Every track's clean-clone gate fetches the source: the failure says what to do."""
    (src,) = source_of(data).sources
    result = fetch.fetch_zip_source(src, tmp_path, {DM: sha(TEXT)},
                                    http=FakeHttp(data, etag="0" * 32))
    assert result.detail == (
        f"source demo-zips, zip demo-040125.zip: the object changed: ETag {'0' * 32}, pinned "
        f"{ETAG}; pinned again by track phmpt (sources.yaml, the kit's pins.sources, then "
        "`specfirst kit lock`); tell base (ADR-047)")


def test_an_object_that_changes_while_it_is_read_leaves_nothing(tmp_path, data):
    (src,) = source_of(data).sources

    class Changing(FakeHttp):
        def get_range(self, url, start, end, etag):
            if self.ranges:  # after the first range the object is another
                self.etag = "0" * 32
            return super().get_range(url, start, end, etag)

    web = Changing(data)
    result = fetch.fetch_zip_source(src, tmp_path, {DM: sha(TEXT)}, http=web)
    assert not result.ok and "changed while it was read" in result.detail
    assert not any(p.is_file() for p in (tmp_path / src.name).rglob("*"))


def corrupt_stored(data: bytes, payload: bytes) -> bytes:
    """Flip one byte of a stored member's data: its CRC-32 no longer holds."""
    at = data.index(payload) + len(payload) // 2
    return data[:at] + bytes([data[at] ^ 0xFF]) + data[at + 1:]


def test_a_member_whose_crc_fails_is_not_written(tmp_path):
    data = corrupt_stored(make_zip({"FDA-CBER-0001_S_dm.xpt": TEXT}, zipfile.ZIP_STORED), TEXT)
    (src,) = source_of(data).sources
    result = fetch.fetch_zip_source(src, tmp_path, {DM: sha(TEXT)}, http=FakeHttp(data))
    assert not result.ok and "CRC" in result.detail
    assert not any(p.is_file() for p in (tmp_path / src.name).rglob("*"))


def with_method(data: bytes, method: int) -> bytes:
    """Write another compression method into every entry of the central directory."""
    out = bytearray(data)
    at = out.find(b"PK\x01\x02")
    while at != -1:
        struct.pack_into("<H", out, at + 10, method)
        at = out.find(b"PK\x01\x02", at + 4)
    return bytes(out)


def test_a_member_in_deflate64_stops_with_its_method(tmp_path, data):
    data = with_method(data, 9)
    (src,) = source_of(data).sources
    result = fetch.fetch_zip_source(src, tmp_path, {DM: sha(TEXT)}, http=FakeHttp(data))
    assert not result.ok and "compression method 9" in result.detail


def test_a_member_the_zip_does_not_hold_fails(tmp_path, data):
    (src,) = source_of(data).sources
    named = {"demo-040125/FDA-CBER-0009_S_ae.xpt": "0" * 64}
    result = fetch.fetch_zip_source(src, tmp_path, named, http=FakeHttp(data))
    assert not result.ok and "not a member" in result.detail


@pytest.mark.parametrize("origin", ["FDA-CBER-0001_S_dm.xpt", "other-zip/FDA-CBER-0001_S_dm.xpt"])
def test_a_member_must_name_a_zip_of_its_source(tmp_path, data, origin):
    (src,) = source_of(data).sources
    result = fetch.fetch_zip_source(src, tmp_path, {origin: "0" * 64}, http=NoHttp())
    assert not result.ok and "names no zip" in result.detail


# The verification ----------------------------------------------------------------------


def test_verify_requests_nothing_and_holds_the_bytes(tmp_path, data):
    (src,) = source_of(data).sources
    pins = {DM: sha(TEXT), ER: sha(SMALL)}
    assert fetch.fetch_zip_source(src, tmp_path, pins, http=FakeHttp(data)).ok
    assert fetch.fetch_zip_source(src, tmp_path, pins, verify_only=True, http=NoHttp()).ok
    # A changed member.
    (tmp_path / src.name / ER).write_bytes(SMALL + b"x")
    result = fetch.fetch_zip_source(src, tmp_path, pins, verify_only=True, http=NoHttp())
    assert not result.ok and "SHA-256 is not the pinned one" in result.detail
    # A missing member.
    (tmp_path / src.name / ER).unlink()
    result = fetch.fetch_zip_source(src, tmp_path, pins, verify_only=True, http=NoHttp())
    assert not result.ok and result.action == "missing"
    # Fetched again; then a file no kit names.
    assert fetch.fetch_zip_source(src, tmp_path, pins, http=FakeHttp(data)).ok
    (tmp_path / src.name / "demo-040125" / "left.part").write_bytes(b"x")
    for verify_only in (True, False):
        result = fetch.fetch_zip_source(src, tmp_path, pins, verify_only=verify_only,
                                        http=NoHttp())
        assert not result.ok and "no kit names" in result.detail


def test_fetch_all_names_the_folder_and_skips_the_source_in_ci(tmp_path, data):
    manifest = source_of(data)
    lines: list[str] = []
    assert fetch.fetch_all(manifest, tmp_path, out=lines.append, ci=True,
                           members={"demo-zips": {DM: sha(TEXT)}}, http=NoHttp())
    assert lines[1] == fetch.SKIP.format(name="demo-zips", repository="https://example.org/files/")
    assert "unclear terms for reuse" in lines[1]
    lines.clear()
    assert fetch.fetch_all(manifest, tmp_path, out=lines.append,
                           members={"demo-zips": {DM: sha(TEXT)}}, http=FakeHttp(data))
    assert lines[1].startswith("ok   demo-zips") and lines[1].endswith(
        "(https://example.org/files/)")


# The kits name the members -------------------------------------------------------------


def write_kit(root: Path, kit_id: str, files: list[dict]) -> None:
    folder = root / "kits" / kit_id
    folder.mkdir(parents=True)
    lines = ["kit: 0", f"id: {kit_id}", "files:"]
    for entry in files:
        lines += [f"  - {key}: {value!r}" if i == 0 else f"    {key}: {value!r}"
                  for i, (key, value) in enumerate(entry.items())]
    (folder / "kit.yaml").write_text("\n".join(lines) + "\n", encoding="ascii")


def test_kit_members_gathers_the_pins_of_every_kit(tmp_path, data):
    manifest = source_of(data)
    write_kit(tmp_path, "a", [{"path": "inputs/dm.xpt", "source": "demo-zips", "from": DM,
                               "sha256": "1" * 64},
                              {"path": "inputs/x.R", "source": "admiral", "from": "R/x.R",
                               "sha256": "2" * 64}])
    write_kit(tmp_path, "b", [{"path": "inputs/dm.xpt", "source": "demo-zips", "from": DM,
                               "sha256": "1" * 64}])
    members, problems = fetch.kit_members(tmp_path, manifest)
    assert members == {"demo-zips": {DM: "1" * 64}} and problems == []


@pytest.mark.parametrize("second, says", [
    ({"path": "inputs/dm.xpt", "source": "demo-zips", "from": DM, "sha256": "3" * 64},
     "two hashes"),
    ({"path": "inputs/dm.xpt", "source": "demo-zips", "from": "../dm.xpt", "sha256": "1" * 64},
     "relative"),
    ({"path": "inputs/dm.xpt", "source": "demo-zips", "from": DM, "sha256": "short"},
     "64 hex"),
])
def test_kit_members_refuses_a_bad_or_double_pin(tmp_path, data, second, says):
    manifest = source_of(data)
    write_kit(tmp_path, "a", [{"path": "inputs/dm.xpt", "source": "demo-zips", "from": DM,
                               "sha256": "1" * 64}])
    write_kit(tmp_path, "b", [second])
    _, problems = fetch.kit_members(tmp_path, manifest)
    assert len(problems) == 1 and says in problems[0]


def test_a_kit_pins_a_source_of_zips_by_its_pin(data):
    manifest = source_of(data)
    (src,) = manifest.sources

    class Pins:
        sources = {"demo-zips": src.commit}

    assert kit.pin_problems(Pins, manifest) == []  # type: ignore[arg-type]
    Pins.sources = {"demo-zips": "0" * 64}
    (problem,) = kit.pin_problems(Pins, manifest)  # type: ignore[arg-type]
    assert "kit pins" in problem
    assert kit._COMMIT.match(src.commit) and kit._COMMIT.match("a" * 40)
    assert not kit._COMMIT.match("a" * 50)
