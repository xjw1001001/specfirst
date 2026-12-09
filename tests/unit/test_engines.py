"""The engine manifest (issue #56, ADR-036).

The planted defects: a file with another SHA-256 in the fetch folder, a
release asset with other bytes, a manifest that lost or rewrote an entry, a
wheel pin that the lock does not hold, and a kit that names a superseded
entry.
"""

from __future__ import annotations

import copy
import json
import shutil

import pytest
import yaml

from specfirst import engines
from specfirst.cli import main as cli

REGISTRY = "standard/methods/registry.json"
WHEEL = "yamaa-9.9.9-py3-none-any.whl"
WHEEL_BYTES = b"not a wheel, but bytes with a hash\n"


def sha(data: bytes) -> str:
    return engines.sha256_bytes(data)


@pytest.fixture
def checkout(tmp_path):
    """A folder with the engine files of a checkout, all made up; the wheel is a local file
    that the test's own reader serves for its https URL."""
    root = tmp_path / "checkout"
    for path, _ in engines.FILES:
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(f"content of {path}\n".encode("ascii"))
    (root / "env" / "r-version.txt").write_bytes(b"# R\n4.6.2-1.2404.0\n")
    (root / "env" / "r-repo.txt").write_bytes(b"https://example.org/cran/2026-11-10\n")
    (root / "env" / "core-source.txt").write_bytes(
        b"repository cdisc-org/cdisc-rules-engine\ntag v1.0.0\ncommit " + b"f" * 40 + b"\n")
    (root / engines.REQUIREMENTS).write_bytes(
        ("attrs==1.0 \\\n    --hash=sha256:" + "a" * 64 + "\n"
         "yamaa==9.9.9 \\\n    --hash=sha256:" + "b" * 64 + " \\\n"
         "    --hash=sha256:" + sha(WHEEL_BYTES) + "\n").encode("ascii"))
    (root / engines.UPSTREAM).write_bytes(
        f"# made up\nyamaa {WHEEL} {sha(WHEEL_BYTES)} MIT asset "
        f"https://files.example.org/packages/{WHEEL}\n".encode("ascii"))
    (root / "PLAN.md").write_bytes(b"plan\n")
    (root / "third_party").mkdir()
    (root / "third_party" / "sources.yaml").write_bytes(b"sources: []\n")
    return root


def reader(checkout_root, served=WHEEL_BYTES):
    def read(location: str) -> bytes:
        if location.startswith("https://files.example.org/"):
            return served
        return engines._read(location)
    return read


def written(root) -> dict:
    data = engines.updated(engines.empty(), engines.current(root))
    (root / engines.MANIFEST).write_bytes(engines.text_of(data).encode("ascii"))
    return data


def run_fetch(data, dest, **kwargs):
    lines: list[str] = []
    ok = engines.fetch(data, dest, out=lines.append, **kwargs)
    return ok, lines


# ---- the manifest -------------------------------------------------------------------------


def test_the_manifest_of_the_checkout_is_the_file(root):
    """env/engines.json was written from the files it names. No test ties it to the locks
    of a later commit: `specfirst engines manifest --check` does, in the gate repo-1 and in
    the release workflow, so that another change of a lock does not fail here."""
    data = engines.load(root)
    assert engines.manifest_problems(data) == []
    names = [entry["name"] for entry in data["entries"]]
    assert names == sorted(names)
    assert {path for path, _ in engines.FILES} <= set(names) and "yamaa" in names
    assert (root / engines.MANIFEST).read_text(encoding="ascii") == engines.text_of(data)
    for path, _ in engines.FILES:
        assert (root / path).is_file(), path


def test_every_entry_has_name_version_sha256_source_license(checkout):
    data = written(checkout)
    assert engines.manifest_problems(data) == []
    by_name = {entry["name"]: entry for entry in data["entries"]}
    assert len(by_name) == len(engines.FILES) + 1
    assert by_name["env/r-version.txt"]["version"] == "4.6.2-1.2404.0"
    assert by_name["env/r-repo.txt"]["version"] == "2026-11-10"
    assert by_name["env/core-source.txt"]["version"] == "v1.0.0 " + "f" * 40
    lock = by_name[engines.REQUIREMENTS]
    assert lock == {"name": engines.REQUIREMENTS, "kind": "file",
                    "version": lock["sha256"][:12],
                    "sha256": engines.sha256_file(checkout / engines.REQUIREMENTS),
                    "source": engines.REQUIREMENTS, "license": "MIT",
                    "asset": "requirements.lock"}
    assert by_name["yamaa"] == {
        "name": "yamaa", "kind": "wheel", "version": "9.9.9", "sha256": sha(WHEEL_BYTES),
        "source": f"https://files.example.org/packages/{WHEEL}", "license": "MIT",
        "asset": WHEEL}
    assert engines.stale(checkout) == []


def test_a_wheel_that_the_lock_does_not_hold_is_refused(checkout):
    upstream = checkout / engines.UPSTREAM
    good = upstream.read_text(encoding="ascii")
    upstream.write_text(good.replace(sha(WHEEL_BYTES), "c" * 64), encoding="ascii")
    with pytest.raises(engines.EngineError, match="is none of the 2 that"):
        engines.current(checkout)
    upstream.write_text(good.replace("9.9.9", "9.9.8"), encoding="ascii")
    with pytest.raises(engines.EngineError, match="is not a file of yamaa==9.9.9"):
        engines.current(checkout)
    upstream.write_text(good.replace("yamaa yamaa", "other yamaa"), encoding="ascii")
    with pytest.raises(engines.EngineError, match="other is not in"):
        engines.current(checkout)
    upstream.write_text(good.replace("https://", "http://"), encoding="ascii")
    with pytest.raises(engines.EngineError, match="an https URL"):
        engines.current(checkout)


def test_a_changed_engine_file_makes_the_manifest_stale_and_is_superseded(checkout):
    first = written(checkout)
    old = next(entry for entry in first["entries"] if entry["name"] == REGISTRY)
    (checkout / REGISTRY).write_bytes(b"a registry with one more method\n")
    (problem,) = engines.stale(checkout)
    assert problem.startswith(f"{REGISTRY}: env/engines.json has another version, sha256")

    assert cli_in(checkout, "engines", "manifest", "--check") == 1
    assert cli_in(checkout, "engines", "manifest", "--write") == 0
    assert cli_in(checkout, "engines", "manifest", "--check") == 0
    second = engines.load(checkout)
    new = next(entry for entry in second["entries"] if entry["name"] == REGISTRY)
    assert second["superseded"] == [{**old, "by": new["sha256"]}]
    assert engines.history_problems(first, second) == []

    # Changed back, the first content is current again, and both records stay.
    (checkout / REGISTRY).write_bytes(f"content of {REGISTRY}\n".encode("ascii"))
    assert cli_in(checkout, "engines", "manifest", "--write") == 0
    third = engines.load(checkout)
    assert next(e for e in third["entries"] if e["name"] == REGISTRY) == old
    assert [(e["sha256"], e["by"]) for e in third["superseded"]] == sorted([
        (old["sha256"], new["sha256"]), (new["sha256"], old["sha256"])])
    assert engines.history_problems(second, third) == []
    assert engines.manifest_problems(third) == []


def cli_in(root, *argv) -> int:
    import os

    before = os.environ.get("SPECFIRST_ROOT")
    os.environ["SPECFIRST_ROOT"] = str(root)
    try:
        return cli(list(argv))
    finally:
        if before is None:
            del os.environ["SPECFIRST_ROOT"]
        else:
            os.environ["SPECFIRST_ROOT"] = before


def test_a_manifest_that_lost_or_rewrote_an_entry_is_no_continuation(checkout):
    first = written(checkout)
    (checkout / REGISTRY).write_bytes(b"changed\n")
    second = engines.updated(first, engines.current(checkout))

    old = next(e for e in first["entries"] if e["name"] == REGISTRY)["sha256"][:12]
    lost = copy.deepcopy(second)
    lost["superseded"].clear()
    assert engines.history_problems(first, lost) == [
        f"{REGISTRY} at {old}: removed from the manifest"]
    assert engines.history_problems(second, lost) == [
        f"{REGISTRY} at {old}: removed from the superseded entries"]

    rewritten = copy.deepcopy(second)
    rewritten["entries"][0]["source"] = "https://example.org/another/place"
    (problem,) = engines.history_problems(first, rewritten)
    assert problem.endswith(": rewritten")

    by = copy.deepcopy(second)
    by["superseded"][0]["by"] = "d" * 64
    assert engines.history_problems(second, by)[0].endswith(": rewritten")


def test_a_manifest_of_another_shape_is_refused(checkout):
    data = written(checkout)
    for change, message in (
            (lambda d: d.update(format=2), "expected a mapping with format 1"),
            (lambda d: d["entries"][0].update(sha256="short"), "'sha256' must be"),
            (lambda d: d["entries"][0].pop("license"), "the keys must be"),
            (lambda d: d["entries"].append(dict(d["entries"][0])), "is listed twice"),
            (lambda d: d["entries"][0].update(asset="a/b"), "'asset' is a file name or null"),
            (lambda d: d["entries"][0].update(asset=".."), "'asset' is a file name or null"),
            (lambda d: d["entries"][0].update(source="../outside.txt"), "'source' is an https"),
            (lambda d: d["entries"][0].update(source="/etc/hostname"), "'source' is an https"),
            (lambda d: d["entries"][0].update(source="file:///etc/hostname"),
             "'source' is an https"),
            (lambda d: d["superseded"].append({**d["entries"][0], "by": "x"}), "'by' is the"),
            (lambda d: d.update(repository="https://example.org"), "'repository' must be")):
        bad = copy.deepcopy(data)
        change(bad)
        assert any(message in problem for problem in engines.manifest_problems(bad)), message
    (checkout / engines.MANIFEST).write_text("{}", encoding="ascii")
    with pytest.raises(engines.EngineError, match="expected a mapping with format 1"):
        engines.load(checkout)


# ---- fetch --------------------------------------------------------------------------------


def test_fetch_puts_every_file_under_its_sha256_and_verify_fetches_nothing(checkout, tmp_path):
    data = written(checkout)
    dest = tmp_path / "engines"
    ok, lines = run_fetch(data, dest, verify_only=True)
    assert not ok and lines[-1] == "engines: FAILED"
    assert all("missing" in line for line in lines[1:-1]) and not dest.exists()

    ok, lines = run_fetch(data, dest, root=checkout, read=reader(checkout))
    assert ok, lines
    assert lines[-1] == f"engines: {len(data['entries'])} files, every SHA-256 as the " \
                        "manifest has it"
    for entry in data["entries"]:
        file = dest / entry["sha256"] / (entry["asset"] or "")
        assert engines.sha256_file(file) == entry["sha256"]
    assert (dest / sha(WHEEL_BYTES) / WHEEL).read_bytes() == WHEEL_BYTES

    def no_reader(location):
        raise AssertionError(f"read {location}")

    ok, lines = run_fetch(data, dest, verify_only=True, read=no_reader)
    assert ok and all("present" in line for line in lines[1:-1])
    ok, lines = run_fetch(data, dest, root=checkout, read=no_reader)  # write once
    assert ok and all("present" in line for line in lines[1:-1])


def test_verify_fails_on_a_planted_wrong_hash(checkout, tmp_path):
    """The acceptance point of the issue, both ways: the file in the folder is another,
    and the manifest names another SHA-256 for the file that is there."""
    data = written(checkout)
    dest = tmp_path / "engines"
    assert run_fetch(data, dest, root=checkout, read=reader(checkout))[0]

    entry = next(e for e in data["entries"] if e["name"] == REGISTRY)
    file = dest / engines.place(entry)
    good = file.read_bytes()
    planted = b"another registry\n"
    file.write_bytes(planted)
    ok, lines = run_fetch(data, dest, verify_only=True)
    assert not ok and lines[-1] == "engines: FAILED"
    (failed,) = [line for line in lines if line.startswith("FAIL")]
    assert REGISTRY in failed and f"sha256 is {sha(planted)}" in failed
    assert f"the manifest has {entry['sha256']}" in failed
    # A fetch does not replace it either: write once.
    ok, lines = run_fetch(data, dest, root=checkout, read=reader(checkout))
    assert not ok and file.read_bytes() == planted
    file.write_bytes(good)
    assert run_fetch(data, dest, verify_only=True)[0]

    wrong = copy.deepcopy(data)
    next(e for e in wrong["entries"] if e["name"] == "yamaa")["sha256"] = "e" * 64
    ok, lines = run_fetch(wrong, dest, verify_only=True)
    assert not ok and sum(line.startswith("FAIL") for line in lines) == 1


def test_fetched_bytes_with_another_hash_are_not_kept(checkout, tmp_path):
    data = written(checkout)
    dest = tmp_path / "engines"
    tampered = b"tampered\n"
    ok, lines = run_fetch(data, dest, root=checkout, read=reader(checkout, tampered))
    assert not ok
    (failed,) = [line for line in lines if line.startswith("FAIL")]
    assert f"has sha256 {sha(tampered)}" in failed and "not kept" in failed
    assert not (dest / sha(WHEEL_BYTES)).exists()
    assert not list(dest.rglob("*.part"))

    # A file of the repository that changed after the manifest was written.
    (checkout / REGISTRY).write_bytes(b"changed after the manifest\n")
    ok, lines = run_fetch(data, tmp_path / "other", root=checkout, read=reader(checkout))
    assert not ok and any(REGISTRY in line and "not kept" in line for line in lines)


def test_fetch_from_the_assets_of_a_release(checkout, tmp_path):
    """A folder that holds what a release carries, by asset name: no checkout is needed."""
    data = written(checkout)
    assets = tmp_path / "release"
    assets.mkdir()
    for entry in data["entries"]:
        if entry["kind"] == "file":
            shutil.copyfile(checkout / entry["source"], assets / entry["asset"])
    (assets / WHEEL).write_bytes(WHEEL_BYTES)
    dest = tmp_path / "engines"
    ok, lines = run_fetch(data, dest, base=str(assets))
    assert ok, lines
    assert engines.origin(data["entries"][0], None, "https://example.org/v0.1.0/") == \
        "https://example.org/v0.1.0/" + data["entries"][0]["asset"]

    (assets / "registry.json").write_bytes(b"an asset that was replaced\n")
    ok, lines = run_fetch(data, tmp_path / "second", base=str(assets))
    assert not ok and sum(line.startswith("FAIL") for line in lines) == 1

    # Without a checkout and without assets a file of the repository has no origin.
    ok, lines = run_fetch(data, tmp_path / "third", read=reader(checkout))
    assert not ok and any("name a checkout or the assets of a release" in line for line in lines)
    with pytest.raises(engines.EngineError, match="only https URLs and local files"):
        engines._read("ftp://example.org/file")


def test_the_assets_of_a_release_come_from_the_fetch_folder(checkout, tmp_path, capsys):
    """fetch, then assets: a flat folder by asset name, and a fetch from it alone gives the
    same files. A file that is there with other content is not replaced."""
    data = written(checkout)
    dest, flat = tmp_path / "engines", tmp_path / "assets"
    lines: list[str] = []
    assert not engines.assets(data, dest, flat, lines.append)  # nothing fetched yet
    assert lines[-1] == "engines: FAILED" and not flat.exists()

    ok, _ = run_fetch(data, dest, root=checkout, read=reader(checkout))
    assert ok
    lines.clear()
    assert engines.assets(data, dest, flat, lines.append), lines
    assert sorted(file.name for file in flat.iterdir()) == sorted(
        entry["asset"] for entry in data["entries"])
    assert (flat / WHEEL).read_bytes() == WHEEL_BYTES
    again, _ = run_fetch(data, tmp_path / "second", base=str(flat))
    assert again
    assert engines.assets(data, dest, flat, lines.append)  # a second time: all present

    (flat / "registry.json").write_bytes(b"other content\n")
    lines.clear()
    assert not engines.assets(data, dest, flat, lines.append)
    assert sum(line.startswith("FAIL") for line in lines) == 1
    assert (flat / "registry.json").read_bytes() == b"other content\n"
    assert "not replaced" in "\n".join(lines)

    capsys.readouterr()
    assert cli_in(checkout, "engines", "assets", str(tmp_path / "third"),
                  "--to", str(dest)) == 0
    assert "the assets of" in capsys.readouterr().out


def test_the_fetch_command(checkout, tmp_path, capsys):
    written(checkout)
    dest = tmp_path / "engines"
    assert cli_in(checkout, "engines", "fetch", "--to", str(dest), "--verify") == 1
    assert "engines: FAILED" in capsys.readouterr().out


def test_fetch_from_assets_and_pin_rebuilt_through_the_command(checkout, tmp_path, capsys):
    """Review of repo-1, N7: `--from`, `--all` and `pin --rebuilt` as a user types them."""
    first = written(checkout)
    assets = tmp_path / "release"
    assets.mkdir()
    for entry in first["entries"]:
        if entry["kind"] == "file":
            shutil.copyfile(checkout / entry["source"], assets / entry["asset"])
    (assets / WHEEL).write_bytes(WHEEL_BYTES)
    dest = tmp_path / "engines"
    capsys.readouterr()
    assert cli_in(checkout, "engines", "fetch", "--to", str(dest), "--from", str(assets)) == 0
    assert "every SHA-256 as the manifest has it" in capsys.readouterr().out

    kit = kit_dir(tmp_path)
    assert cli_in(checkout, "engines", "pin", str(kit)) == 0
    # The registry changes: the manifest moves its entry to superseded, and `--all` asks
    # for the superseded file, which the assets of the release still hold.
    (checkout / REGISTRY).write_bytes(b"a registry with a changed rounding rule\n")
    capsys.readouterr()
    assert cli_in(checkout, "engines", "manifest", "--write") == 0
    assert "1 moved to superseded" in capsys.readouterr().out
    assert cli_in(checkout, "engines", "pin", str(kit)) == 1
    assert "is superseded" in capsys.readouterr().out
    assert cli_in(checkout, "engines", "pin", str(kit), "--rebuilt") == 0
    capsys.readouterr()
    assert cli_in(checkout, "engines", "fetch", "--to", str(dest), "--verify", "--all") == 1
    said = capsys.readouterr().out.splitlines()
    (failed,) = [line for line in said if line.startswith("FAIL ")]
    assert failed.startswith(f"FAIL {REGISTRY}") and said[-1] == "engines: FAILED"
    # `--all` is what lists the superseded registry, fetched from the release above.
    old = next(entry for entry in first["entries"] if entry["name"] == REGISTRY)
    (kept,) = [line for line in said if line.endswith(f"sha256 {old['sha256']}")]
    assert kept.startswith(f"ok   {REGISTRY}") and " present " in kept
    capsys.readouterr()
    assert cli_in(checkout, "engines", "fetch", "--to", str(dest), "--verify") == 1
    assert f"sha256 {old['sha256']}" not in capsys.readouterr().out


# ---- pin ----------------------------------------------------------------------------------

HAND = """\
# A kit manifest written by hand, with comments.
kit: 0
id: toy
tier: C

pins:
  engines:
    yamaa: "9.9.9"
  sources:
    # a comment inside the block
    toy: 0123456789abcdef0123456789abcdef01234567

build:
  project: gold/spec/project.yaml

files:
  - path: a.txt
    sha256: abc
"""


def kit_dir(tmp_path, text=HAND):
    path = tmp_path / "kit"
    path.mkdir(exist_ok=True)
    (path / "kit.yaml").write_bytes(text.encode("ascii"))
    return path


def run_pin(kit, data, **kwargs):
    lines: list[str] = []
    return engines.pin(kit, data, out=lines.append, **kwargs), lines


def test_pin_writes_the_current_entries_and_nothing_else(checkout, tmp_path):
    data = written(checkout)
    kit = kit_dir(tmp_path)
    code, lines = run_pin(kit, data)
    assert code == 0 and "10 entries written to pins.engine_set" in lines[-1]
    text = (kit / "kit.yaml").read_text(encoding="ascii")
    after = yaml.safe_load(text)
    assert after["pins"]["engine_set"] == {e["name"]: e["sha256"] for e in data["entries"]}
    before = yaml.safe_load(HAND)
    del after["pins"]["engine_set"]
    assert after == before
    # Every line of the hand-written file is still there, in its order, comments too.
    kept = [line for line in text.split("\n") if "engine_set" not in line
            and not line.startswith('    "')]
    assert kept == HAND.split("\n")
    assert text.index("engine_set:") < text.index("\nbuild:")

    code, lines = run_pin(kit, data)
    assert code == 0 and "holds the 10 current entries already" in lines[-1]
    assert (kit / "kit.yaml").read_text(encoding="ascii") == text


def test_pin_refuses_a_superseded_entry_and_names_it(checkout, tmp_path):
    """The acceptance point of the issue."""
    first = written(checkout)
    kit = kit_dir(tmp_path)
    assert run_pin(kit, first)[0] == 0
    pinned = (kit / "kit.yaml").read_text(encoding="ascii")

    old = next(e for e in first["entries"] if e["name"] == REGISTRY)
    (checkout / REGISTRY).write_bytes(b"a registry with a changed rounding rule\n")
    second = engines.updated(first, engines.current(checkout))
    new = next(e for e in second["entries"] if e["name"] == REGISTRY)

    code, lines = run_pin(kit, second)
    assert code == 1
    assert lines == [
        f"refused: {REGISTRY} at {old['sha256'][:12]} is superseded; the current entry is "
        f"{new['sha256'][:12]} (pins.engine_set)",
        "engines pin: nothing written; 1 refused. Build the kit again with the current "
        "engines, then pin it with --rebuilt"]
    assert (kit / "kit.yaml").read_text(encoding="ascii") == pinned

    code, lines = run_pin(kit, second, rebuilt=True)
    assert code == 0 and lines[0].startswith(f"replaced: {REGISTRY} at {old['sha256'][:12]}")
    after = yaml.safe_load((kit / "kit.yaml").read_text(encoding="ascii"))
    assert after["pins"]["engine_set"][REGISTRY] == new["sha256"]
    assert run_pin(kit, second)[0] == 0


def test_pin_refuses_what_the_kits_own_build_recorded(checkout, tmp_path):
    """A generated kit records the SHA-256 of the registry it was built with, and every
    kit the version of yamaa: `--rebuilt` does not talk those away."""
    first = written(checkout)
    old = next(e for e in first["entries"] if e["name"] == REGISTRY)
    generated = HAND.replace('    yamaa: "9.9.9"\n', '    yamaa: "9.9.9"\n    R: "4.6.2"\n'
                             ).replace("  sources:", f"  registry_sha256: {old['sha256']}\n"
                                       "  sources:")
    kit = kit_dir(tmp_path, generated)
    assert run_pin(kit, first)[0] == 0  # built with the current registry

    (checkout / REGISTRY).write_bytes(b"another registry\n")
    second = engines.updated(first, engines.current(checkout))
    for rebuilt in (False, True):
        code, lines = run_pin(kit, second, rebuilt=rebuilt)
        assert code == 1, lines
        assert lines[0].startswith(f"refused: {REGISTRY} at {old['sha256'][:12]} is superseded")
        assert lines[0].endswith("(the kit's own record of its build)")

    never = kit_dir(tmp_path, generated.replace(old["sha256"], "f" * 64))
    code, lines = run_pin(never, first)
    assert code == 1 and f"{REGISTRY} at ffffffffffff is no entry of env/engines.json" in lines[0]
    # Digits only and no quotes: YAML reads a number, and the pin does not pass it over.
    number = kit_dir(tmp_path, generated.replace(old["sha256"], "9" * 64))
    code, lines = run_pin(number, first)
    assert code == 1 and "pins.registry_sha256 is not a text" in lines[0]

    other_engine = kit_dir(tmp_path, HAND.replace("9.9.9", "9.9.8"))
    code, lines = run_pin(other_engine, first)
    assert code == 1 and "yamaa at 9.9.8 is no entry of env/engines.json" in lines[0]


def test_pin_leaves_a_manifest_it_cannot_write_into(checkout, tmp_path):
    data = written(checkout)
    flow = kit_dir(tmp_path, "kit: 0\npins: {engines: {yamaa: '9.9.9'}}\n")
    code, lines = run_pin(flow, data)
    assert code == 1 and "no block `pins:`" in lines[-1]
    assert (flow / "kit.yaml").read_text(encoding="ascii").startswith("kit: 0\npins: {")
    empty = tmp_path / "empty"
    empty.mkdir()
    assert run_pin(empty, data)[0] == 1


def test_pin_refuses_what_it_cannot_edit_safely(checkout, tmp_path):
    """Review of repo-1, N5: a set written in another form is not doubled, and a file that
    is no YAML, or has CRLF line ends, is left as it is."""
    data = written(checkout)
    commented = HAND.replace("  sources:", "  engine_set:  # by hand\n    x: y\n  sources:")
    kit = kit_dir(tmp_path, commented)
    code, lines = run_pin(kit, data, rebuilt=True)
    assert code == 1 and "written in a form this command does not edit" in lines[-1]
    assert (kit / "kit.yaml").read_text(encoding="ascii") == commented
    for bad in ("pins: [\n", HAND.replace("\n", "\r\n")):
        kit = kit_dir(tmp_path, bad)
        code, lines = run_pin(kit, data)
        assert code == 1 and lines[0].startswith("engines pin: "), lines
        assert (kit / "kit.yaml").read_bytes() == bad.encode("ascii")


def test_pin_on_a_manifest_as_the_generator_writes_it(checkout, tmp_path):
    """yaml.safe_dump in block style, `pins` in the middle, `files` last."""
    data = written(checkout)
    registry = next(e for e in data["entries"] if e["name"] == REGISTRY)["sha256"]
    manifest = {"kit": 1, "id": "sf000000", "tier": "A",
                "pins": {"engines": {"yamaa": "9.9.9", "pyarrow": "25.0.1", "R": "4.6.2"},
                         "registry_sha256": registry},
                "study": {"id": "SF000000", "arms": 3},
                "files": [{"path": "a", "sha256": "0" * 64}]}
    text = yaml.safe_dump(manifest, sort_keys=False, default_flow_style=False, width=10_000,
                          allow_unicode=False)
    kit = kit_dir(tmp_path, text)
    assert run_pin(kit, data)[0] == 0
    after = yaml.safe_load((kit / "kit.yaml").read_text(encoding="ascii"))
    assert list(after) == list(manifest) and list(after["pins"]) == [
        "engines", "registry_sha256", "engine_set"]
    assert json.dumps(after["study"]) == json.dumps(manifest["study"])
