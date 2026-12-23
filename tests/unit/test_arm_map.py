"""The comparison with a CSR reads the kit's arm map (BACKLOG i43.arm-map; catalog-4d).

The entry arm_code_vs_name of the accepted text differences (accepted@1, ADR-032) reads
an arm map of code and name. Until catalog-4d no caller gave it one, so the entry
accepted nothing in a kit check; the planned arms of the kit's stated design (ADR-030,
decision 5) give it now. The tests failed on main `eb99e42` (R5).
"""

from __future__ import annotations

from types import SimpleNamespace

from specfirst import kit as kits
from specfirst import kitdesign
from specfirst.machine import accepted, build, csr


def test_the_arm_map_of_a_kit_is_its_planned_arms_by_code_and_name(root):
    pilot = kits.load_kit(root, "cdiscpilot01")
    assert build.arm_map(pilot) == (accepted.Arm("Pbo", "Placebo"),
                                    accepted.Arm("Xan_Lo", "Xanomeline Low Dose"),
                                    accepted.Arm("Xan_Hi", "Xanomeline High Dose"))


def test_a_kit_without_planned_arms_has_no_arm_map():
    assert build.arm_map(SimpleNamespace(design=None)) == ()
    assert build.arm_map(SimpleNamespace(design=kitdesign.Design())) == ()


def test_the_comparison_with_a_csr_is_given_the_arm_map(monkeypatch):
    given = {}

    def compare(grid, reference, catalogue=None, population=None, arms=(), **_):
        given["arms"] = arms
        return csr.Comparison(grid["output_id"], reference["table"])

    monkeypatch.setattr(build.grid, "plan", lambda *_: SimpleNamespace(rows=[]))
    monkeypatch.setattr(csr, "compare", compare)
    monkeypatch.setattr(csr, "judge", lambda *_: None)
    monkeypatch.setattr(csr, "judge_texts", lambda *_, **__: None)  # real-4: keywords too
    arms = (accepted.Arm("Pbo", "Placebo"),)
    event = SimpleNamespace(sets={}, analyses={}, methods={})
    build.csr_against({"output_id": "Out"}, {"table": "T", "population": None}, event,
                      None, {}, [], set(), arms=arms)
    assert given["arms"] == arms


def test_a_code_in_a_column_label_is_accepted_with_the_arm_map():
    """What the map changes: the CSR's arm by its code against the grid's arm by name."""
    arms = (accepted.Arm("Pbo", "Placebo"),)
    shown = {"output_id": "Out", "titles": [], "footnotes": [], "rows": [],
             "columns": [{"label": "Placebo (N=86)"}]}
    printed = {"table": "T", "titles": [], "footnotes": [], "lines": [],
               "columns": [{"label": "Pbo (N=86)", "count": None}]}
    without = csr.compare(shown, printed).texts[0].verdict
    with_map = csr.compare(shown, printed, arms=arms).texts[0].verdict
    assert without.status == "differs"
    assert with_map.status == "accepted" and "arm_code_vs_name" in with_map.entries


def test_the_kit_check_passes_the_comparison_its_arm_map(tmp_path, monkeypatch):
    """csr_comparison, the kit check's comparison of a grid with its CSR table, gives
    csr_against the kit's arm map (review F3 of catalog-4d1: wiring held by a test)."""
    given = {}
    # real-4 reads the reference through references.read (format 2, ADR-044)
    monkeypatch.setattr(build.references, "read", lambda path, reference: {"t": reference})
    monkeypatch.setattr(build, "write_json", lambda path, data: None)
    monkeypatch.setattr(build, "csr_reference_dir", lambda root, kit_id: tmp_path)
    monkeypatch.setattr(build.references, "cell_signoffs", lambda root, kit: {})
    monkeypatch.setattr(build.references, "problems", lambda kit, display, table: [])

    def against(made, table, event, layout, rows, entries, decisions, texts, catalogue,
                signoffs, order, pages, kit_cells, arms, **_):
        given["arms"] = arms
        return SimpleNamespace(problems=[])

    monkeypatch.setattr(build, "csr_against", against)
    arms = (kitdesign.Arm("Pbo", "Placebo", 0.0, "mg"), kitdesign.Arm("Hi", "High", 9.0, "mg"))
    kit = SimpleNamespace(id="K", decisions=[], documents=[],
                          design=kitdesign.Design(arms=arms))
    display = SimpleNamespace(reference=SimpleNamespace(file="csr.pdf", page=1, table="T1"))
    build.csr_comparison(tmp_path, kit, tmp_path, display, None, None, {}, None, [])
    assert given["arms"] == (accepted.Arm("Pbo", "Placebo"), accepted.Arm("Hi", "High"))
