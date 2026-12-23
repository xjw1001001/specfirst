"""standard/versions.yaml is parsed once, and the repository's YAML by PyYAML's C reader
(BACKLOG i54.versions-read-once, ADR-034).

`versions.load` parsed the file again on every call, and `record_schema` calls it for each
decision record. What it has parsed it keeps by the bytes of the file, never by the path or
the time of the file: a test plants changes in a versions.yaml of its own, often in the same
second and of the same length, and must see its own file and nobody else's.

The C reader (libyaml) gives the same data as the Python one. It reads the files that every
compile reads again and again: versions.yaml, the method registry, the catalog and the
houses. It does not read text from outside the repository (a model's answer, a person's
fragment): on a text nested very deep it ends the process, where the Python reader raises.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest
import yaml

from specfirst.compile import catalog as catalogs
from specfirst.compile import versions
from specfirst.machine import registry

# The modules that may read by the C reader, each with what it reads.
C_READERS = {"src/specfirst/repoyaml.py", "src/specfirst/compile/versions.py",
             "src/specfirst/compile/catalog.py", "src/specfirst/machine/registry.py"}


@pytest.fixture
def parsed(monkeypatch) -> list[str]:
    """The name of the reader of every YAML text parsed while the test runs."""
    seen: list[str] = []
    load = yaml.load

    def counted(stream, Loader):  # noqa: N803 - PyYAML's own name
        seen.append(Loader.__name__)
        return load(stream, Loader)

    monkeypatch.setattr(yaml, "load", counted)
    return seen


def _root(folder: Path, status: str = "draft", note: str = "") -> Path:
    """A root whose versions.yaml lists one catalog and its house."""
    path = folder / versions.VERSIONS
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# {note or folder.as_posix()}\ncatalogs:\n  catalog@7:\n"
                    f"    {{status: {status}, record: decision-record.v2}}\n"
                    "houses:\n  open-default@7: {status: draft, catalog: catalog@7}\n",
                    encoding="ascii", newline="\n")
    return folder


def test_versions_yaml_is_parsed_once(tmp_path, parsed):
    root = _root(tmp_path)
    first = versions.load(root)
    for _ in range(5):
        assert versions.load(root) == first
        assert versions.record_schema(root, "catalog@7") == "decision-record.v2"
        assert versions.record_schema(root, "open-default@7") == "decision-record.v2"
    assert len(parsed) == 1


def test_a_change_of_the_same_length_and_time_is_seen(tmp_path):
    """Planted for a cache by path, size and time: the file has all three unchanged."""
    path = _root(tmp_path, "draft") / versions.VERSIONS
    before = path.stat()
    assert versions.load(tmp_path)["catalog@7"].status == "draft"
    body = path.read_bytes().replace(b"status: draft, record", b"status: other, record")
    path.write_bytes(body)
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
    after = path.stat()
    assert (after.st_size, after.st_mtime_ns) == (before.st_size, before.st_mtime_ns)
    assert versions.load(tmp_path)["catalog@7"].status == "other"
    # And back again: the first bytes give the first answer.
    path.write_bytes(body.replace(b"status: other, record", b"status: draft, record"))
    assert versions.load(tmp_path)["catalog@7"].status == "draft"


def test_a_root_never_sees_the_file_of_another(tmp_path, root):
    one, two = _root(tmp_path / "one", "draft"), _root(tmp_path / "two", "frozen")
    for _ in range(2):
        assert versions.load(one)["catalog@7"].status == "draft"
        assert versions.load(two)["catalog@7"].status == "frozen"
        assert "catalog@7" not in versions.load(root) and "catalog@1" in versions.load(root)
    # Two roots with the same bytes read the same versions.
    same = _root(tmp_path / "three", "draft", note=one.as_posix())
    assert versions.load(same) == versions.load(one)


def test_a_caller_that_changes_its_copy_changes_no_other(tmp_path):
    root = _root(tmp_path)
    mine = versions.load(root)
    del mine["catalog@7"]
    mine["planted@1"] = None
    assert set(versions.load(root)) == {"catalog@7", "open-default@7"}


@pytest.mark.parametrize(("body", "error"), [
    (b"catalogs: [1, 2\n", yaml.YAMLError), (b"catalogs: \xc3\xa9\n", UnicodeDecodeError)])
def test_a_planted_file_that_cannot_be_read_is_an_error_each_time(tmp_path, body, error):
    path = _root(tmp_path) / versions.VERSIONS
    good = path.read_bytes()
    path.write_bytes(body)
    for _ in range(2):
        with pytest.raises(error):
            versions.load(tmp_path)
    path.write_bytes(good)
    assert "catalog@7" in versions.load(tmp_path)
    path.unlink()
    with pytest.raises(FileNotFoundError):
        versions.load(tmp_path)


def test_the_files_read_again_and_again_are_read_by_the_c_reader(tmp_path, root, parsed):
    if not yaml.__with_libyaml__:
        pytest.skip("PyYAML was built without libyaml")
    versions.load(_root(tmp_path))
    registry.load(root)
    path = tmp_path / "entry.yaml"
    path.write_text("id: planted\n", encoding="ascii")
    assert catalogs.read_yaml(path) == {"id": "planted"}
    assert len(parsed) > 3 and set(parsed) == {"CSafeLoader"}


def test_both_readers_give_the_same_data_for_the_standard(root):
    if not yaml.__with_libyaml__:
        pytest.skip("PyYAML was built without libyaml")
    base = root / "standard"
    files = [base / "versions.yaml", base / "BACKLOG.yaml",
             *sorted((base / "methods").glob("*.yaml"))]
    for label in (versions.DEFAULT_CATALOG, versions.DEFAULT_HOUSE):
        files += sorted(versions.folder(root, label).rglob("*.yaml"))
    assert len(files) > 100
    for path in files:
        text = path.read_text(encoding="ascii")
        assert repr(yaml.load(text, Loader=yaml.CSafeLoader)) == repr(yaml.safe_load(text)), path


def test_no_other_module_reads_by_the_c_reader(root):
    """The C reader ends the process on a text nested very deep, so a module that reads text
    from outside the repository keeps `yaml.safe_load`; a new user is added here by hand."""
    found = {path.relative_to(root).as_posix() for path in sorted((root / "src").rglob("*.py"))
             if re.search(r"\brepoyaml\b|\bCSafeLoader\b|\bCLoader\b",
                          path.read_text(encoding="ascii"))}
    assert found == C_READERS
