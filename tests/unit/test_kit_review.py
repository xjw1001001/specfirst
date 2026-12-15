"""`specfirst build` of a kit of record version 2 (ADR-030, decision 1): the refusal, the
manifest's list and the stamp, on the made-up output of tests/toy_displays.py.

No real kit is on catalog@4 before part catalog-4d moves the slice to it (ADR-030,
decision 7); these tests hand the build a kit object of their own.
"""

from __future__ import annotations

import copy
import json
from types import SimpleNamespace

import pytest
import toy_displays as displays
import toy_results as toy

from specfirst.compile import unconfirmed
from specfirst.edit import rebuild
from specfirst.machine import ars, build, graph, grid, layout, runner

PROPOSED = {"state": "proposed", "by": "study-statistician", "point": "SME-74"}
CONFIRMED = {"state": "confirmed", "by": "study-statistician"}


@pytest.fixture(scope="module")
def shown(root):
    event = ars.index(displays.event_data())
    rows = toy.run(root, displays.event_data())
    made = grid.build(event, layout.parse(displays.layout_data()), rows)
    return event, rows, made


def display_of(shown) -> graph.Display:
    event, rows, made = shown
    return graph.Display(grid=copy.deepcopy(made), grid_file=f"{build.GRID}/{displays.OUTPUT}.json",
                         event=event, ars_file="gold/ars/event.json",
                         ard_file="gold/ard/event.jsonl", rows=list(rows.values()),
                         subject_key="USUBJID")


COLUMNS = {"ADSL": set(toy.ADSL), "ADAE": set(toy.ADAE)}


def row_cells(made: dict, number: int) -> set[str]:
    return {cell["id"] for cell in made["rows"][number]["cells"]}


def every_cell(made: dict) -> set[str]:
    return {cell["id"] for row in made["rows"] for cell in row["cells"]}


def test_the_reach_in_a_kit_goes_from_a_column_to_the_cells_of_what_reads_it(shown):
    made = shown[2]
    show = [display_of(shown)]
    # The subset TEAE reads ADAE.TRTEMFL: only the row of A_TEAE.
    assert build.kit_cells(show, COLUMNS, [], {"adam:ADAE.TRTEMFL"}) == row_cells(made, 2)
    # The analysis set SAF reads ADSL.SAFFL, and every analysis of the output is in it.
    assert build.kit_cells(show, COLUMNS, [], {"adam:ADSL.SAFFL"}) == every_cell(made)
    # Along a derives_from edge: a column that TRTEMFL derives from reaches what it does.
    edges = [{"type": "derives_from", "from": "adam:ADAE.TRTEMFL", "to": "adam:ADAE.ASTDT"}]
    assert build.kit_cells(show, COLUMNS | {"ADAE": {*toy.ADAE, "ASTDT"}}, edges,
                           {"adam:ADAE.ASTDT"}) == row_cells(made, 2)
    assert build.kit_cells(show, COLUMNS | {"ADAE": {*toy.ADAE, "ASTDT"}}, [],
                           {"adam:ADAE.ASTDT"}) == set()
    # The output named, a grouping named, or the whole event: every cell.
    for element in (f"ars:{displays.OUTPUT}", "ars:ARM", rebuild.EVENT):
        assert build.kit_cells(show, COLUMNS, [], {element}) == every_cell(made), element
    # A column no analysis reads reaches nothing.
    assert build.kit_cells(show, COLUMNS, [], {"adam:ADAE.AESOC"}) == set()


def reviewed(root, *records):
    from specfirst.compile import house as houses

    catalog, house = houses.load_pair(root, "catalog@4", "open-default@4")
    return catalog, house, list(records)


def record(name, unit, review, binds=None):
    found = {"id": name, "unit": unit, "value": {"rule": "x"}, "review": review}
    if binds is not None:
        found["binds"] = binds
    return found


def plans(**columns):
    return [SimpleNamespace(name=name, table=SimpleNamespace(column_names=sorted(names)))
            for name, names in columns.items()]


def test_the_stamp_goes_on_the_grid_a_proposed_record_reaches(root, shown, tmp_path):
    show = [display_of(shown)]
    given = reviewed(root, record("pop.safety.rule", "mod-populations", PROPOSED,
                                  ["adam:ADAE.TRTEMFL"]),
                     record("ae.teae.end", "mod-ae-emergence", CONFIRMED, ["adam:ADSL.SAFFL"]))
    listed = build.review_stamp(given, plans(ADSL=toy.ADSL, ADAE=[*toy.ADAE, "SAFFL", "ITTFL"]),
                                SimpleNamespace(edges=[]), show, tmp_path)
    assert listed == [
        {"kind": "decision", "id": "pop.safety.rule", "unit": "mod-populations",
         "by": "study-statistician", "point": "SME-74"},
        {"kind": "rule", "id": "adae.population-flags", "by": "study-statistician",
         "point": "SME-74", "binds": ["adam:ADAE.ITTFL", "adam:ADAE.SAFFL"]}]
    stamp = unconfirmed.stamp(["pop.safety.rule"])
    written = json.loads((tmp_path / build.GRID / f"{displays.OUTPUT}.json").read_text("ascii"))
    assert written["footnotes"][-1] == stamp
    assert written["footnotes"][:-1] == shown[2]["footnotes"]
    assert stamp in (tmp_path / build.PAGES / f"{displays.OUTPUT}.html").read_text("utf-8")


def test_a_kit_whose_records_are_confirmed_and_writes_no_ruled_column_lists_nothing(
        root, shown, tmp_path):
    show = [display_of(shown)]
    given = reviewed(root, record("ae.teae.end", "mod-ae-emergence", CONFIRMED,
                                  ["adam:ADSL.SAFFL"]))
    assert build.review_stamp(given, plans(ADSL=toy.ADSL, ADAE=toy.ADAE),
                              SimpleNamespace(edges=[]), show, tmp_path) == []
    assert show[0].grid == shown[2] and not (tmp_path / build.GRID).exists()


def test_a_record_without_binds_reaches_every_grid(root, shown, tmp_path):
    show = [display_of(shown)]
    given = reviewed(root, record("pop.safety.rule", "mod-populations", PROPOSED))
    build.review_stamp(given, plans(ADSL=toy.ADSL), SimpleNamespace(edges=[]), show, tmp_path)
    assert show[0].grid["footnotes"][-1] == unconfirmed.stamp(["pop.safety.rule"])


@pytest.fixture
def kit_at(root, tmp_path, monkeypatch):
    """`build.build` on a kit object of its own, stopped where the yamaa run starts."""
    def factory(standard, *records):
        folder = tmp_path / "kit"
        (folder / "gold" / "decisions").mkdir(parents=True)
        (folder / "gold" / "decisions" / "d.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in records), "ascii")
        kit = SimpleNamespace(id="toy", standard=standard, decisions=("gold/decisions/d.jsonl",),
                              project="project.yaml", sdtm="sdtm",
                              engines={runner.ENGINE: "pinned"})
        monkeypatch.setattr(build, "_assembled", lambda *args: (kit, folder))
        monkeypatch.setattr(runner, "engine_version", lambda: "pinned")

        def stop(*args):
            raise runner.RunnerError("the screen let it through")

        monkeypatch.setattr(runner, "run_project", stop)

        def run(**options):
            lines: list[str] = []
            return build.build(root, "toy", out=lines.append, **options), "\n".join(lines)

        return run

    return factory


def test_specfirst_build_refuses_a_kit_nobody_confirmed(kit_at):
    run = kit_at(("catalog@4", "open-default@4"),
                 record("pop.safety.rule", "mod-populations", PROPOSED))
    code, text = run()
    assert code == 1
    assert text.startswith("build toy: FAIL (pop.safety.rule (mod-populations): unconfirmed, "
                           "the study-statistician decides it; --allow-proposed"), text
    assert run(allow_proposed=True) == (1, "build toy: FAIL (the screen let it through)")


def test_a_rejected_record_stops_the_build_even_with_the_flag(kit_at):
    run = kit_at(("catalog@4", "open-default@4"),
                 record("pop.safety.rule", "mod-populations",
                        {"state": "rejected", "by": "study-statistician"}))
    code, text = run(allow_proposed=True)
    assert code == 1 and "rejected by the study-statistician" in text


def test_a_kit_of_version_3_builds_as_before(kit_at):
    run = kit_at(("catalog@3", "open-default@3"),
                 {"id": "pop.safety.rule", "unit": "mod-populations", "value": {"rule": "x"}})
    assert run() == (1, "build toy: FAIL (the screen let it through)")
