"""The gate read-2b holds kit 4 to the generator of the checkout (gen-3b, approved by the
base session for the owner on 2026-12-12). Its check "person inputs" asked for a
generator whose name starts with `read-2b` and so failed on every kit after the bump to
`gen-1b.1` (ADR-048 decision 8, ADR-049), with every person input in place."""

from __future__ import annotations

import pytest

from specfirst.gen import kits as genkits
from specfirst.gen import person as genperson
from specfirst.harness import gate, gate2b

# A problem that each planted defect of the check looks for, so that every plant counts.
FOUND = ["person inputs: is a derived value; not a list of names; not exactly; not the "
         "fixed list; not a person input; gold plans; is not an output ID"]


def _check(monkeypatch, folder, generator: str) -> tuple[bool, list[str]]:
    """The check on a kit whose kit.yaml names `generator`, the kit's own check clean and
    every planted defect found: only the generator decides."""
    monkeypatch.setattr(gate, "_kit", lambda root: folder)
    monkeypatch.setattr(genkits, "read_manifest",
                        lambda path: {"id": "k", "generator": generator})
    monkeypatch.setattr(genperson, "FILES", {})
    monkeypatch.setattr(genkits, "check", lambda root, path, mutation=False: [])
    monkeypatch.setattr(gate2b, "_person_problems", lambda *args, **kwargs: list(FOUND))
    lines: list[str] = []
    return gate2b.person_inputs(folder, lines.append), lines


def test_a_kit_of_the_generator_of_the_checkout_passes_the_check_of_person_inputs(
        monkeypatch, tmp_path):
    passed, lines = _check(monkeypatch, tmp_path, genkits.GENERATOR)
    assert lines[0] == f"kit k, generator {genkits.GENERATOR}:"
    assert not [line for line in lines if "the checkout writes" in line]
    assert passed, lines


@pytest.mark.parametrize("older", ["read-2b.1", "std-2c2.1"])
def test_a_kit_of_an_older_generator_fails_the_check_of_person_inputs(monkeypatch, tmp_path,
                                                                      older):
    assert older != genkits.GENERATOR
    passed, lines = _check(monkeypatch, tmp_path, older)
    assert not passed, lines
    # i40.person-inputs-cause (read-3d): the check says why it failed.
    assert (f"  kit k is of generator {older}, the checkout writes {genkits.GENERATOR}"
            in lines), lines
