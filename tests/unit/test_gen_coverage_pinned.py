"""A decision read by every output and never separable in a table, pinned (catalog-4d2;
base, 2026-12-20).

catalog@4's pop.adsl.subjects decides which subjects ADSL holds, so every output reads
it; its rules hold the same dosed subjects, and its row of REACHES says "never" for the
slice and for m1 (SME-131, Recommended, pending SME review). The coverage of gen-2a and
gen-2b (`gate2.coverage`) and that of gen-2c (`gate2c.coverage`) took it for a hole. The
pin `probes.READ_NEVER_SEPARATED` names it alone: it is no hole while no kit separates it,
and the coverage says so in a line. Planted (rule R5): a kit that separates it is a hole;
another decision whose row says "never" and that a kit reads is a hole.
"""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.gen import gate2, gate2c, kits, probes
from specfirst.machine.canonical import write_json

SUBJECTS = "pop.adsl.subjects"
PINNED = "read, never separated, pinned: pop.adsl.subjects (SME-131)"


@pytest.fixture
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


def _item(catalog, entry_id, unit, read, separated):
    rules = gate2.written_rules(catalog.entries[entry_id])
    return {"id": entry_id, "unit": unit, "read": read, "outputs": [], "applicable": False,
            "identifiable": "separated" if separated else "unseparated", "reason": "",
            "gold": rules[0],
            "pairs": [{"first": rules[0], "second": other, "gold": True,
                       "separated": separated, "claimed": False, "refused": [],
                       "outputs": {}} for other in rules[1:]]}


def _write(folder, which, matrices):
    for number, items in enumerate(matrices, 1):
        write_json(which.kit_folder(folder, number) / kits.IDENTIFIABILITY,
                   {"data": "twin", "outputs": [], "summary": {}, "decisions": items})


@pytest.fixture
def slice_entries(monkeypatch, catalog):
    """gate2.coverage reads the decisions of each kit's design; here every kit makes the
    two decisions of the test."""
    monkeypatch.setattr(gate2.designs, "load", lambda path: None)
    monkeypatch.setattr(gate2.decisions, "entries", lambda catalog_, design: [
        catalog.entries[SUBJECTS], catalog.entries["date.studyday.origin"]])


def test_the_pin_names_pop_adsl_subjects_alone_and_its_rows_say_never():
    assert probes.READ_NEVER_SEPARATED == {SUBJECTS: "SME-131"}
    assert probes.REACHES[SUBJECTS]["when"] == {"never": True}


def test_gen_2a_the_pinned_decision_read_and_separated_nowhere_is_no_hole(
        catalog, tmp_path, slice_entries):
    _write(tmp_path, gate2, [[_item(catalog, SUBJECTS, "mod-populations", True, False)]] * 2)
    lines, holes = gate2.coverage(catalog, tmp_path, 2)
    assert holes == []
    assert PINNED in lines


def test_gen_2a_the_pinned_decision_separated_in_a_kit_is_a_hole(
        catalog, tmp_path, slice_entries):
    _write(tmp_path, gate2, [[_item(catalog, SUBJECTS, "mod-populations", True, False)],
                             [_item(catalog, SUBJECTS, "mod-populations", True, True)]])
    _, holes = gate2.coverage(catalog, tmp_path, 2)
    assert holes and holes[0].startswith(f"{SUBJECTS}: the log says the output never")


def test_gen_2a_another_decision_read_whose_row_says_never_is_a_hole(
        catalog, tmp_path, slice_entries):
    assert probes.REACHES["date.studyday.origin"]["when"] == {"never": True}
    _write(tmp_path, gate2, [[_item(catalog, "date.studyday.origin", "mod-ae-emergence",
                                    True, False)]] * 2)
    lines, holes = gate2.coverage(catalog, tmp_path, 2)
    assert holes == ["date.studyday.origin: the log says the output never reads it, and a "
                     "kit reads or separates it"]
    assert "read, never separated, pinned: none" in lines


def test_gen_2c_the_pinned_decision_read_and_separated_nowhere_is_no_hole(catalog, tmp_path):
    _write(tmp_path, gate2c, [[_item(catalog, SUBJECTS, "mod-populations", True, False)]] * 2)
    lines, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes == []
    assert PINNED in lines


def test_gen_2c_the_pinned_decision_separated_in_a_kit_is_a_hole(catalog, tmp_path):
    _write(tmp_path, gate2c, [[_item(catalog, SUBJECTS, "mod-populations", True, False)],
                              [_item(catalog, SUBJECTS, "mod-populations", True, True)]])
    _, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes == [f"{SUBJECTS}@mod-populations: pinned as never separated in a table "
                     "(SME-131), and kits [2] separate it"]


def test_gen_2c_another_decision_read_whose_row_says_never_is_a_hole(catalog, tmp_path):
    _write(tmp_path, gate2c, [[_item(catalog, "date.studyday.origin", "mod-ae-emergence",
                                     True, False)]] * 2)
    lines, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes[0] == "date.studyday.origin@mod-ae-emergence: read in kits [1, 2], " \
        "separated in no kit"
    assert "read, never separated, pinned: none" in lines
