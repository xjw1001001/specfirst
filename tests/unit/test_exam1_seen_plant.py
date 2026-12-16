"""exam-1's check "seen list" plants a bad row in a copy of the seen list (issue #37,
ADR-041). From main's c6bd75b (2026-12-14, four dev kits marked seen) to fix-2 the plant
replaced the text "seen: []", which a list with rows no longer holds: it changed nothing,
and the check failed on the committed list. The plant now adds its row to any list, and a
plant that changes nothing fails the check by name.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from specfirst.compile import versions
from specfirst.exam import gate1
from specfirst.gen import splits

PLANT = "  planted, a row with a kit ID, a train split and no date: "


def _checkout(root: Path, tmp_path: Path, listed: str) -> Path:
    """What the check reads of a checkout: the versions, each catalog and the seen list,
    the committed one (with rows) or an empty one."""
    copy = tmp_path / "checkout"
    (copy / "standard").mkdir(parents=True)
    shutil.copy(root / versions.VERSIONS, copy / versions.VERSIONS)
    for label, version in sorted(versions.load(root).items()):
        if version.kind == "catalog":
            target = versions.folder(copy, label)
            target.mkdir(parents=True)
            shutil.copy(versions.folder(root, label) / "catalog.yaml", target)
    if listed == "rows":
        splits.path_of(copy).parent.mkdir()
        shutil.copy(splits.path_of(root), splits.path_of(copy))
    else:
        splits.write(copy, [])
    return copy


def _run(checkout: Path) -> tuple[bool, list[str]]:
    lines: list[str] = []
    try:
        passed = gate1.seen_list(checkout, lines.append)
    finally:
        gate1.cleanup()
    return passed, lines


@pytest.mark.parametrize("listed", ["rows", "empty"])
def test_the_plant_adds_its_row_whether_the_list_is_empty_or_not(root, tmp_path, listed):
    checkout = _checkout(root, tmp_path, listed)
    before = splits.path_of(checkout).read_text(encoding="ascii")
    assert bool(splits.load(checkout)) == (listed == "rows")
    assert ("seen: []" in before) == (listed == "empty")
    passed, lines = _run(checkout)
    planted = [line for line in lines if line.startswith(PLANT)]
    assert len(planted) == 1 and planted[0].startswith(PLANT + "refused ("), lines
    assert "the kit is not 64 hexadecimal digits" in planted[0]
    assert passed, lines
    assert splits.path_of(checkout).read_text(encoding="ascii") == before  # only a copy


def test_a_plant_that_changes_nothing_fails_the_check_by_name(root, tmp_path, monkeypatch):
    checkout = _checkout(root, tmp_path, "rows")
    monkeypatch.setattr(gate1, "plant_seen_row",
                        lambda folder, row: splits.path_of(folder).read_text(encoding="ascii"))
    passed, lines = _run(checkout)
    assert not passed
    assert PLANT + f"NOT PLANTED: {splits.SEEN} did not change" in lines
