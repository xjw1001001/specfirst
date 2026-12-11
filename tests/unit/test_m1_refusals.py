"""What reads one output of a kit refuses a kit of the scope m1 (base, 2026-12-11).

`specfirst rebuild` and `specfirst edit`: a kit of m1 has four outputs on one treatment
grouping, each layout with its own column order; the rebuild builds every grid from one
event (standard/BACKLOG.yaml i45.per-output-events), so it refuses such a kit with a line
that says why. `specfirst.gen.layoutcheck` (the check "layout v0" of the gate catalog-3)
compares the AE summary of slice kits built on version 2 and refuses a kit of m1 in its
folder. Each test plants the refusal away too (rule R5): without it the folder goes on to
a reader that fails with a line of its own that names no scope, so the refusal is what
the tests see.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from specfirst.compile import backlog
from specfirst.edit import loop, rebuild
from specfirst.gen import gate2, layoutcheck, scopes
from specfirst.gen import kits as genkits
from specfirst.score.kit import KitError

REFUSED = "a kit of the scope m1, not rebuilt"


def _kit(folder: Path, scope: str | None) -> Path:
    """A folder with only the manifest of a generated kit: the refusal reads nothing else."""
    folder.mkdir(parents=True)
    lines = [f"kit: {genkits.FORMAT}", "id: sx", f"slice: {genkits.SLICE}"]
    if scope is not None:
        lines = [f"kit: {genkits.FORMAT}", "id: sx", f"scope: {scope}"]
    (folder / genkits.MANIFEST).write_text("\n".join(lines) + "\n", encoding="ascii",
                                           newline="\n")
    return folder


def _without_refusal(monkeypatch):
    monkeypatch.setattr(rebuild, "m1_refusal", lambda folder: None)


def test_the_refusal_names_the_scope_and_the_record_of_the_fix(tmp_path, root, monkeypatch):
    kit = _kit(tmp_path / "m1kit", scopes.M1)
    with pytest.raises(rebuild.RebuildError) as found:
        rebuild.study(root, str(kit))
    assert REFUSED in str(found.value)
    assert rebuild.M1_BACKLOG in str(found.value)
    assert rebuild.m1_refusal(_kit(tmp_path / "slicekit", None)) is None
    # Planted: no refusal; the folder goes on to the scorer's reader, which says otherwise.
    _without_refusal(monkeypatch)
    with pytest.raises(KitError) as planted:
        rebuild.study(root, str(kit))
    assert REFUSED not in str(planted.value)


def test_rebuild_refuses_a_kit_of_m1_with_a_clear_line(tmp_path, root, monkeypatch):
    kit = _kit(tmp_path / "m1kit", scopes.M1)
    said: list[str] = []
    assert rebuild.main(root, str(kit), None, None, None, False, False, None, said.append) == 1
    assert len(said) == 1 and said[0].startswith("rebuild: FAIL (m1kit: " + REFUSED)
    _without_refusal(monkeypatch)
    said.clear()
    assert rebuild.main(root, str(kit), None, None, None, False, False, None, said.append) == 1
    assert said and not any(REFUSED in line for line in said)


def test_edit_refuses_a_kit_of_m1_with_a_clear_line(tmp_path, root, monkeypatch):
    kit = _kit(tmp_path / "m1kit", scopes.M1)
    said: list[str] = []
    assert loop.main(root, str(kit), folder=tmp_path / "edit", do_list=True,
                     out=said.append) == 1
    assert len(said) == 1 and said[0].startswith("edit: FAIL (m1kit: " + REFUSED)
    _without_refusal(monkeypatch)
    said.clear()
    assert loop.main(root, str(kit), folder=tmp_path / "edit", do_list=True,
                     out=said.append) == 1
    assert said and not any(REFUSED in line for line in said)


def test_the_record_of_the_fix_is_open_in_the_backlog(root):
    records = {record["id"]: record for record in backlog.load(root)}
    record = records[rebuild.M1_BACKLOG]
    assert (record["layer"], record["status"], record["issue"]) == ("code", "open", 45)
    assert "specfirst.edit.rebuild" in record["target"]
    assert "ordered_for" in record["reason"]


def test_the_layout_check_refuses_a_kit_of_m1_in_its_folder(tmp_path, root, monkeypatch):
    folder = tmp_path / "kits"
    _kit(gate2.kit_folder(folder, 1), scopes.M1)
    said: list[str] = []
    assert layoutcheck.check(root, said.append, folder, range(1, 2)) is False
    assert said == [layoutcheck.m1_refusal(gate2.kit_folder(folder, 1), 1)]
    assert said[0].startswith("kit 1: a kit of the scope m1, not checked")
    assert layoutcheck.m1_refusal(_kit(tmp_path / "slicekit", None), 1) is None
    # Planted: no refusal; the check reads the kit as one of the slice and fails otherwise.
    monkeypatch.setattr(layoutcheck, "m1_refusal", lambda kit_dir, number: None)
    said.clear()
    with pytest.raises(OSError):
        layoutcheck.check(root, said.append, folder, range(1, 2))
    assert not any("scope m1" in line for line in said)
