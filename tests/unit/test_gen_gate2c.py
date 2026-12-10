"""The coverage of the gate gen-2c over the matrices of its kits (ADR-048 decision 9), on
matrices made by hand: a decision that some kit reads and no kit separates is a hole, so
is a pair separated in no kit (planted, rule R5); a decision no kit reads is listed."""

from __future__ import annotations

from specfirst.compile import catalog as catalogs
from specfirst.gates import GATES
from specfirst.gen import gate2c, kits
from specfirst.machine.canonical import write_json


def _item(entry_id, unit, read, separated, first="subjects", second="subjects_and_events"):
    return {"id": entry_id, "unit": unit, "read": read, "outputs": [],
            "applicable": read, "identifiable": "separated" if separated else "unseparated",
            "reason": "", "gold": first,
            "pairs": [{"first": first, "second": second, "gold": True, "separated": separated,
                       "claimed": read, "refused": [], "outputs": {}}]}


def _write(folder, matrices):
    for number, items in enumerate(matrices, 1):
        write_json(gate2c.kit_folder(folder, number) / kits.IDENTIFIABILITY,
                   {"data": "twin", "outputs": [], "summary": {}, "decisions": items})


def test_a_decision_read_and_separated_somewhere_has_no_hole(root, tmp_path):
    catalog = catalogs.load(catalogs.default_dir(root))
    _write(tmp_path, [[_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, False)],
                      [_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, True)]])
    lines, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes == []
    assert any(line.startswith("tfl.ae.socpt.counts@tfl-ae-soc-pt") and "2" in line
               for line in lines)


def test_a_decision_read_and_separated_nowhere_is_a_hole(root, tmp_path):
    catalog = catalogs.load(catalogs.default_dir(root))
    _write(tmp_path, [[_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", True, False)],
                      [_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", False, False)]])
    _, holes = gate2c.coverage(catalog, tmp_path, 2)
    assert holes[0].startswith("tfl.ae.socpt.counts@tfl-ae-soc-pt: read in kits [1]")
    assert any("separated in no kit" in hole for hole in holes[1:])


def test_a_decision_no_kit_reads_is_listed_and_no_hole(root, tmp_path):
    catalog = catalogs.load(catalogs.default_dir(root))
    _write(tmp_path, [[_item("tfl.ae.socpt.counts", "tfl-ae-soc-pt", False, False)]])
    lines, holes = gate2c.coverage(catalog, tmp_path, 1)
    assert holes == []
    assert "tfl.ae.socpt.counts@tfl-ae-soc-pt" in lines[-1]


def test_the_gate_has_the_checks_of_gen_2a_on_kits_of_m1():
    names = [check.name for check in GATES["gen-2c"]]
    assert names[0] == "environment"
    assert names.index("kits") < names.index("separation") < names.index("engines") \
        < names.index("splits")
    assert gate2c.SEED == "gen-2c" and gate2c.COUNT == 10
    assert set(gate2c.NEW_FAMILIES) == {"tfl-demographics", "tfl-ae-soc-pt",
                                        "tfl-vitals-by-visit"}
