"""The held-out phrasing family (ADR-049, decision 4) in kits of the scope m1: `_attempt_m1`
hands the split to `documents.write`, and `_check_m1` holds the kit to the family as
`check` holds a slice kit, through one function, `kits.phrasing_problems`."""
from pathlib import Path

import pytest

from specfirst.gen import decisions, documents, kits

HELD = decisions.HELD_OUT["phrasing"]


def test_an_open_kit_with_a_paragraph_of_the_held_out_family_is_refused():
    assert kits.phrasing_problems("train", {"families": {"m1": 40, "m2": 23}}) == []
    assert kits.phrasing_problems("dev", {"families": {"m1": 40, HELD: 1}}) == [
        f"a dev kit has 1 paragraphs of the phrasing family {HELD}, which an exam holds out"]
    # A kit whose documents name no family (written before gen-3b) has nothing to hold.
    assert kits.phrasing_problems("test", {}) == []


def test_a_sealed_kit_holds_the_held_out_family_alone():
    assert kits.phrasing_problems("sealed", {"families": {HELD: 63}}) == []
    assert kits.phrasing_problems("sealed", {"families": {HELD: 62, "m1": 1}}) == [
        f"a sealed kit has paragraphs of ['{HELD}', 'm1'], not of the held-out phrasing "
        f"family {HELD} alone"]
    assert kits.phrasing_problems("sealed", {"families": {}}) == [
        f"a sealed kit has paragraphs of [], not of the held-out phrasing family {HELD} alone"]


class _Stop(Exception):
    pass


def test_the_m1_check_holds_the_kit_to_the_held_out_family(monkeypatch: pytest.MonkeyPatch,
                                                           tmp_path: Path):
    """`_check_m1` passes the split of the manifest and what `documents.problems` counted;
    the check stops there (a planted stop), before anything reads the kit's tables."""
    counted = {"families": {"m1": 40, HELD: 2}, "recovered": 0, "decisions": 0}
    seen: list[tuple[str, dict]] = []

    def phrasing(split: str, given: dict) -> list[str]:
        seen.append((split, given))
        raise _Stop

    monkeypatch.setattr(kits.designs, "load", lambda path: {})
    monkeypatch.setattr(kits, "read_decisions", lambda kit_dir: [])
    monkeypatch.setattr(kits.gold, "arms_of", lambda design, values: [])
    monkeypatch.setattr(kits.study, "read_probes", lambda kit_dir: [])
    monkeypatch.setattr(kits, "held_out", lambda design, values: False)
    monkeypatch.setattr(documents, "problems", lambda *args: ({}, counted))
    monkeypatch.setattr(kits, "phrasing_problems", phrasing)
    manifest = {"id": "sx", "split": "dev", "scope": "m1", "outputs": [], "files": {}}
    with pytest.raises(_Stop):
        kits._check_m1(Path("."), tmp_path, manifest, None, None, lambda line: None,
                       mutation=False, engines=False)
    assert seen == [("dev", counted)]


def test_the_m1_attempt_hands_the_split_to_the_documents(monkeypatch: pytest.MonkeyPatch,
                                                         tmp_path: Path):
    given: list[str | None] = []

    def write(*args, split=None, **options):
        given.append(split)
        raise _Stop

    monkeypatch.setattr(kits.scopes, "units_of", lambda catalog, scope: ())
    monkeypatch.setattr(kits.scopes, "records_of", lambda vector, catalog: [])
    monkeypatch.setattr(documents, "write", write)
    with pytest.raises(_Stop):
        kits._attempt_m1(Path("."), None, None, tmp_path, {}, {}, [], False, "full", None,
                         "test")
    assert given == ["test"]
