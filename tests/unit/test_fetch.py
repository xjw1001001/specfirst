"""`specfirst fetch` on a local repository that plays the remote source.

The planted defects: a pin that moved, a commit that does not exist, a
changed or added file in the cache, a file with another SHA-256.
"""

from __future__ import annotations

import hashlib

import pytest

from specfirst import fetch
from specfirst.sources import parse_manifest


@pytest.fixture
def origin(tmp_path, git):
    """A source with two commits; returns (path, first commit, second commit)."""
    path = tmp_path / "origin"
    path.mkdir()
    git(path, "init", "--quiet", "-b", "main")
    git(path, "config", "uploadpack.allowAnySHA1InWant", "true")
    # Like Pilot 7, the source ignores the outputs a run leaves in its data folder.
    (path / ".gitignore").write_bytes(b"*-yamaa.parquet\n")
    git(path, "add", ".gitignore")
    commits = []
    for text in (b"first\n", b"second\n"):
        (path / "data.txt").write_bytes(text)
        git(path, "add", "data.txt")
        git(path, "commit", "--quiet", "-m", text.decode().strip())
        commits.append(git(path, "rev-parse", "HEAD"))
    return path, commits[0], commits[1]


def manifest(origin_path, commit, files=(), ci_fetchable=True):
    return parse_manifest(
        {
            "sources": [
                {
                    "name": "demo",
                    "title": "Demo",
                    "repository": "example/demo",
                    "commit": commit,
                    "license": "MIT",
                    "used_for": "tests",
                    "url": str(origin_path),
                    "ci_fetchable": ci_fetchable,
                }
            ],
            "files": list(files),
        }
    )


def run(man, cache, **kwargs):
    lines: list[str] = []
    ok = fetch.fetch_all(man, cache, out=lines.append, **kwargs)
    return ok, "\n".join(lines)


def test_fetches_exactly_the_pinned_commit(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    ok, text = run(manifest(path, first), cache)
    assert ok, text
    assert "fetched" in text
    assert fetch.head_commit(cache / "demo") == first
    assert (cache / "demo" / "data.txt").read_bytes() == b"first\n"


def test_second_run_downloads_nothing(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    assert run(manifest(path, first), cache)[0]
    ok, text = run(manifest(path, first), cache, verify_only=True)
    assert ok and "present" in text


def test_verify_fails_on_an_empty_cache(tmp_path, origin):
    path, first, _ = origin
    ok, text = run(manifest(path, first), tmp_path / "cache", verify_only=True)
    assert not ok and "missing" in text and "FAILED" in text


def test_moved_pin_is_drift_until_fetched_again(tmp_path, origin):
    path, first, second = origin
    cache = tmp_path / "cache"
    assert run(manifest(path, first), cache)[0]
    ok, text = run(manifest(path, second), cache, verify_only=True)
    assert not ok and f"pinned is {second}" in text
    ok, text = run(manifest(path, second), cache)
    assert ok and "updated" in text
    assert (cache / "demo" / "data.txt").read_bytes() == b"second\n"


def test_unknown_commit_fails(tmp_path, origin):
    path, _, _ = origin
    ok, text = run(manifest(path, "0" * 40), tmp_path / "cache")
    assert not ok and "FAIL" in text


def test_changed_file_in_the_cache_fails(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    assert run(manifest(path, first), cache)[0]
    (cache / "demo" / "data.txt").write_bytes(b"edited\n")
    ok, text = run(manifest(path, first), cache, verify_only=True)
    assert not ok and "not clean" in text


def test_added_file_in_the_cache_fails(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    assert run(manifest(path, first), cache)[0]
    (cache / "demo" / "notes.txt").write_bytes(b"added by hand")
    ok, text = run(manifest(path, first), cache, verify_only=True)
    assert not ok and "notes.txt" in text


def test_output_that_the_source_itself_ignores_fails(tmp_path, origin, git):
    """The real case: Pilot 7 ignores the `*-yamaa.parquet` files a run writes."""
    path, first, _ = origin
    cache = tmp_path / "cache"
    assert run(manifest(path, first), cache)[0]
    leftover = cache / "demo" / "adsl-yamaa.parquet"
    leftover.write_bytes(b"left behind by a run")
    assert git(cache / "demo", "status", "--porcelain") == ""  # plain status does not see it
    ok, text = run(manifest(path, first), cache, verify_only=True)
    assert not ok and "adsl-yamaa.parquet" in text
    leftover.unlink()
    assert run(manifest(path, first), cache, verify_only=True)[0]


def test_pinned_file_hash(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    good = hashlib.sha256(b"first\n").hexdigest()
    pin = {"source": "demo", "path": "data.txt", "sha256": good}
    ok, text = run(manifest(path, first, [pin]), cache)
    assert ok and good in text

    wrong = dict(pin, sha256=hashlib.sha256(b"other").hexdigest())
    ok, text = run(manifest(path, first, [wrong]), cache, verify_only=True)
    assert not ok and "pinned is" in text

    absent = dict(pin, path="no-such-file.txt")
    ok, text = run(manifest(path, first, [absent]), cache, verify_only=True)
    assert not ok and "file not found" in text


def test_unknown_source_name_fails(tmp_path, origin):
    path, first, _ = origin
    ok, text = run(manifest(path, first), tmp_path / "cache", only=["nope"])
    assert not ok and "unknown source" in text


def test_folder_that_is_not_a_clone_is_left_alone(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    (cache / "demo").mkdir(parents=True)
    (cache / "demo" / "keep.txt").write_bytes(b"mine")
    ok, text = run(manifest(path, first), cache)
    assert not ok and "not a git clone" in text
    assert (cache / "demo" / "keep.txt").read_bytes() == b"mine"


# ---- a source that CI may not fetch (issue #55, ADR-035) ---------------------------------


def skips(text: str) -> list[str]:
    """The lines that say a source or a file was skipped (a folder name may hold the word)."""
    return [line for line in text.splitlines() if line.startswith("skip ")]


def test_ci_skips_a_source_behind_terms_and_says_so(tmp_path, origin):
    path, first, _ = origin
    cache = tmp_path / "cache"
    good = hashlib.sha256(b"first\n").hexdigest()
    pin = {"source": "demo", "path": "data.txt", "sha256": good}
    behind_terms = manifest(path, first, [pin], ci_fetchable=False)

    ok, text = run(behind_terms, cache, ci=True)
    assert ok, text
    assert not (cache / "demo").exists()  # nothing was fetched
    lines = text.splitlines()
    assert lines[1] == fetch.SKIP.format(name="demo", repository="example/demo")
    assert ("ci_fetchable is false (terms, a login, a registration or unclear terms for "
            "reuse)") in lines[1]
    assert lines[2] == "skip demo:data.txt  its source is skipped"
    assert lines[3] == "fetch: every pin verified but those of 1 skipped source(s): demo"

    # Outside CI the same source is fetched and verified like any other.
    ok, text = run(behind_terms, cache)
    assert ok and "fetched" in text and not skips(text)
    assert text.splitlines()[-1] == "fetch: every pin verified"


def test_a_skip_hides_no_failure(tmp_path, origin):
    """The planted defects: a fetchable source is never skipped, in CI or not; and a source
    that CI skips still fails on the owner's machine when its cache is wrong."""
    path, first, _ = origin
    fetchable = manifest(path, "0" * 40)
    ok, text = run(fetchable, tmp_path / "a", ci=True)
    assert not ok and not skips(text) and text.splitlines()[-1] == "fetch: FAILED"

    behind_terms = manifest(path, "0" * 40, ci_fetchable=False)
    ok, text = run(behind_terms, tmp_path / "b")
    assert not ok and not skips(text)
    ok, text = run(behind_terms, tmp_path / "c", verify_only=True)
    assert not ok and "missing" in text
    ok, text = run(behind_terms, tmp_path / "d", verify_only=True, ci=True)
    assert ok and len(skips(text)) == 1


def test_the_environment_of_a_ci_service_is_recognised(tmp_path, origin, monkeypatch,
                                                       capsys):
    assert fetch.in_ci({"CI": "true"}) and fetch.in_ci({"CI": "1"}) and fetch.in_ci({"CI": "True"})
    assert not fetch.in_ci({}) and not fetch.in_ci({"CI": ""}) and not fetch.in_ci({"CI": "false"})

    # `specfirst fetch` in CI: a checkout whose manifest has one source behind terms.
    path, first, _ = origin
    checkout = tmp_path / "checkout"
    (checkout / "third_party").mkdir(parents=True)
    (checkout / "third_party" / "sources.yaml").write_text(
        "sources:\n  - name: demo\n    title: Demo\n    repository: example/demo\n"
        f"    commit: {first}\n    license: terms of use\n    used_for: tests\n"
        f"    url: {path.as_posix()}\n    ci_fetchable: false\n", encoding="ascii")
    monkeypatch.setenv("SPECFIRST_CACHE", str(tmp_path / "cache"))
    lines: list[str] = []
    monkeypatch.setenv("CI", "true")
    assert fetch.run(checkout, out=lines.append) == 0
    assert any(line.startswith("skip demo") for line in lines)
    assert not (tmp_path / "cache" / "demo").exists()
    lines.clear()
    monkeypatch.delenv("CI")
    assert fetch.run(checkout, out=lines.append) == 0
    assert any("fetched" in line for line in lines)
    lines.clear()
    assert fetch.run(checkout, out=lines.append, ci=True) == 0  # `specfirst fetch --ci`
    assert any(line.startswith("skip demo") for line in lines)

    # The same through the command line; a gate verifies the pin whatever CI says.
    from specfirst import gates
    from specfirst.cli import main as cli

    (checkout / "PLAN.md").write_text("plan\n", encoding="ascii")
    monkeypatch.setenv("SPECFIRST_ROOT", str(checkout))
    capsys.readouterr()
    assert cli(["fetch", "--ci", "--verify"]) == 0
    assert any(line.startswith("skip demo") for line in capsys.readouterr().out.splitlines())
    monkeypatch.setenv("CI", "true")
    said: list[str] = []
    context = type("Ctx", (), {"root": checkout, "out": said.append})()
    assert gates._pins(context) is True and not skips("\n".join(said))
