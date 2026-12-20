"""The gates of refcheck hold their own outputs only (real-4; ADR-044, amendment after
refcheck).

`gates.TEXTS` names the five outputs of the gates issue-43 and issue-39. The parts of
real-4 add outputs with a CSR reference to the same kit; those gates go on holding the
texts, the completeness and the records of their five, and the gate real-4 holds the
sixteen tables. Before this, each of the three checks failed on any other output with a
CSR reference.
"""

from __future__ import annotations

from collections import Counter
from types import SimpleNamespace

from specfirst import gates
from specfirst import kit as kits
from specfirst.machine import build, csrparse, references

EXTRA = "Out14-1-01"  # an output of a part of real-4, with a CSR reference


class Ctx(SimpleNamespace):
    def __init__(self, root):
        super().__init__(root=root, lines=[])

    def out(self, line: str) -> None:
        self.lines.append(line)


def counts() -> list[dict]:
    found = []
    for output, (_, identical, accepted_by, classified, _words) in gates.TEXTS.items():
        found.append({"output": output, "reference": "csr", "problems": [], "texts": {
            "identical": identical, "accepted": sum(accepted_by.values()),
            "differs": classified, "classified": classified, "entries": dict(accepted_by)}})
    found.append({"output": EXTRA, "reference": "csr", "problems": ["not built yet"],
                  "texts": {"identical": 0, "accepted": 0, "differs": 3, "classified": 0,
                            "entries": {}}})
    return found


def kit_with_extra() -> SimpleNamespace:
    displays = [SimpleNamespace(output=output, reference=SimpleNamespace(
        file="CSR.pdf", page=49, table="14-3.01", engine="SAS", release="not stated"))
        for output in [*gates.TEXTS, EXTRA]]
    return SimpleNamespace(results=[SimpleNamespace(displays=displays)],
                           references=[SimpleNamespace(output=d.output) for d in displays])


def test_the_texts_of_refcheck_ignore_the_outputs_of_the_parts(monkeypatch, tmp_path):
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(build, "display_checks", lambda *args: (True, counts()))
    ctx = Ctx(tmp_path)
    assert gates._texts(ctx), ctx.lines
    assert not any(EXTRA in line for line in ctx.lines)


def test_the_completeness_of_refcheck_ignores_the_outputs_of_the_parts(monkeypatch, tmp_path):
    words = {output: entry[4] for output, entry in gates.TEXTS.items()}
    read = []
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(kits, "load_kit", lambda root, kit: kit_with_extra())
    monkeypatch.setattr(csrparse, "page_text", lambda pdf, page: "page")
    monkeypatch.setattr(csrparse, "completeness", lambda text, grid: [])

    def parse(text, table):
        read.append(table)
        return {"words": None}
    monkeypatch.setattr(csrparse, "parse", parse)
    # Each output's page has the words its gate asks for: the outputs are read in order.
    order = iter([*gates.TEXTS])
    monkeypatch.setattr(csrparse, "grid_words", lambda grid: Counter({"w": words[next(order)]}))
    texts = iter([" ".join(["w"] * words[output]) for output in gates.TEXTS])
    monkeypatch.setattr(csrparse, "page_text", lambda pdf, page: next(texts))
    ctx = Ctx(tmp_path)
    assert gates._completeness(ctx), ctx.lines
    assert len(read) == len(gates.TEXTS)


def test_the_records_of_refcheck_ignore_the_outputs_of_the_parts(monkeypatch, tmp_path):
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(kits, "load_kit", lambda root, kit: kit_with_extra())
    read = []

    def read_table(pdf, page, table):
        read.append(table)
        return {"grid": True}
    monkeypatch.setattr(csrparse, "read_table", read_table)
    monkeypatch.setattr(csrparse, "grid_sha256", lambda grid: "a" * 64)
    monkeypatch.setattr(csrparse, "parser_sha256", lambda: "b" * 64)
    monkeypatch.setattr(csrparse, "poppler_version", lambda: "24.02.0")
    monkeypatch.setattr(references, "problems", lambda kit, display, table: [])
    monkeypatch.setattr(references, "checks", lambda root, kit, out: True)
    ctx = Ctx(tmp_path)
    assert gates._references(ctx), ctx.lines
    assert len(read) == len(gates.TEXTS)


# The other side (ADR-044, amendment of 2026-12-13, item 5): an output inside TEXTS still
# fails each check on a planted defect, with the outputs of the parts beside it.

def test_an_output_of_refcheck_still_fails_its_texts(monkeypatch, tmp_path):
    first = next(iter(gates.TEXTS))
    planted = counts()
    planted[0] = {**planted[0], "problems": ["a planted problem"]}
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(build, "display_checks", lambda *args: (True, planted))
    ctx = Ctx(tmp_path)
    assert not gates._texts(ctx)
    assert any(line.startswith(f"texts: {first}: the gate asks for") for line in ctx.lines)
    texts = counts()
    texts[0] = {**texts[0], "texts": {**texts[0]["texts"], "identical": 0}}
    monkeypatch.setattr(build, "display_checks", lambda *args: (True, texts))
    assert not gates._texts(Ctx(tmp_path))


def test_an_output_of_refcheck_still_fails_its_completeness(monkeypatch, tmp_path):
    first = next(iter(gates.TEXTS))
    words = {output: entry[4] for output, entry in gates.TEXTS.items()}
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(kits, "load_kit", lambda root, kit: kit_with_extra())
    monkeypatch.setattr(csrparse, "parse", lambda text, table: {})
    order = iter([*gates.TEXTS])
    monkeypatch.setattr(csrparse, "grid_words", lambda grid: Counter({"w": words[next(order)]}))
    texts = iter([" ".join(["w"] * words[output]) for output in gates.TEXTS])
    monkeypatch.setattr(csrparse, "page_text", lambda pdf, page: next(texts))
    dropped = iter([["1 words of the page are in no field"]] + [[]] * (len(gates.TEXTS) - 1))
    monkeypatch.setattr(csrparse, "completeness", lambda text, grid: next(dropped))
    ctx = Ctx(tmp_path)
    assert not gates._completeness(ctx)
    assert any(line.startswith(f"completeness: {first}: 1 words") for line in ctx.lines)


def test_an_output_of_refcheck_still_fails_its_record(monkeypatch, tmp_path):
    first = next(iter(gates.TEXTS))
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(kits, "load_kit", lambda root, kit: kit_with_extra())
    monkeypatch.setattr(csrparse, "read_table", lambda pdf, page, table: {"grid": True})
    monkeypatch.setattr(csrparse, "grid_sha256", lambda grid: "a" * 64)
    monkeypatch.setattr(csrparse, "parser_sha256", lambda: "b" * 64)
    monkeypatch.setattr(csrparse, "poppler_version", lambda: "24.02.0")
    monkeypatch.setattr(references, "problems", lambda kit, display, table: [
        "the record pins another grid"] if display.output == first else [])
    monkeypatch.setattr(references, "checks", lambda root, kit, out: True)
    ctx = Ctx(tmp_path)
    assert not gates._references(ctx)
    assert "references: the record pins another grid" in ctx.lines
    # A record of TEXTS that is missing fails too, though the parts' records are there.
    kit = kit_with_extra()
    kit.references = [record for record in kit.references if record.output != first]
    monkeypatch.setattr(kits, "load_kit", lambda root, name: kit)
    monkeypatch.setattr(references, "problems", lambda kit, display, table: [])
    assert not gates._references(Ctx(tmp_path))


# The gate real-4 (ADR-044): its tables come from kit.yaml, its counts are pinned at
# integration.

def test_the_gate_real4_asks_for_the_16_tables_of_the_four_parts():
    names = [check.name for check in gates.GATES["real-4"]]
    assert "descriptive" in names and names[0] == "environment" and names[-1] == "ASCII"
    by_part: dict[str, list[str]] = {}
    for table, (part, first, last) in gates.REAL4_TABLES.items():
        by_part.setdefault(part, []).append(table)
        assert first <= last
    assert {part: sorted(tables) for part, tables in by_part.items()} == {
        "real-4a": ["14-1.01", "14-1.02", "14-1.03", "14-2.01", "14-4.01"],
        "real-4b": ["14-5.01", "14-5.02", "14-7.04"],
        "real-4c": ["14-3.10", "14-7.01", "14-7.02", "14-7.03"],
        "real-4d": ["14-6.01", "14-6.02", "14-6.03", "14-6.04"]}
    assert sum(last - first + 1 for _, first, last in gates.REAL4_TABLES.values()) == 89


def descriptive_kit(tables, extra=()) -> SimpleNamespace:
    displays = {f"Out{table}": SimpleNamespace(output=f"Out{table}", reference=SimpleNamespace(
        table=table)) for table in tables}
    for output, table in extra:
        displays[output] = SimpleNamespace(output=output, reference=SimpleNamespace(table=table))
    displays["Out14-3-01"] = SimpleNamespace(output="Out14-3-01",
                                             reference=SimpleNamespace(table="14-3.01"))
    return SimpleNamespace(displays=lambda: displays)


def descriptive_count(output, cells=10, printed=8, equal=9, classified=1, problems=()):
    return {"output": output, "reference": "csr", "cells": cells, "printed": printed,
            "equal": equal, "classified": classified, "problems": list(problems),
            "classes": {"rule_choice": classified} if classified else {}}


def run_descriptive(monkeypatch, tmp_path, kit, counts, pinned, signed=True, asked=None):
    """The descriptive check of the gate real-4 on a stand-in build; `signed` is what the
    check of the reference records' sign-offs and change log gives, `asked` collects how it
    is called."""
    monkeypatch.setattr(gates, "_first_build", lambda ctx: tmp_path)
    monkeypatch.setattr(kits, "load_kit", lambda root, name: kit)
    monkeypatch.setattr(build, "display_checks", lambda *args: (True, counts))
    monkeypatch.setattr(gates, "REAL4_COUNTS", pinned)

    def checks(root, kit_id, out):
        (asked if asked is not None else []).append((root, kit_id))
        out("references: 21 records ...; " + ("pass" if signed else "FAIL"))
        return signed

    monkeypatch.setattr(references, "checks", checks)
    ctx = Ctx(tmp_path)
    return gates._descriptive(ctx), ctx.lines


def test_the_descriptive_check_holds_the_pinned_tables_and_fails_on_planted_defects(
        monkeypatch, tmp_path):
    tables = sorted(gates.REAL4_TABLES)
    pinned = {table: (10, 8) for table in tables}
    good = [descriptive_count(f"Out{table}") for table in tables]
    passed, lines = run_descriptive(monkeypatch, tmp_path, descriptive_kit(tables), good, pinned)
    assert passed, lines
    assert lines[-2:] == ["descriptive: 16 tables built against the CSR; classified "
                          "differences: 16 rule_choice", "references: 21 records ...; pass"]
    first = f"Out{tables[0]}"
    for name, kit, counts, pins, said in (
        ("a table without an output", descriptive_kit(tables[1:]), good[1:], pinned,
         f"15 of the 16 tables have an output in kit.yaml; none for {tables[0]}"),
        ("two outputs of a table", descriptive_kit(tables, [("Other", tables[0])]), good,
         pinned, f"more than one for {tables[0]}"),
        ("counts not pinned", descriptive_kit(tables), good, {}, "pinned at integration"),
        ("other counts", descriptive_kit(tables), good, {**pinned, tables[0]: (11, 8)},
         "11 cells, 8 of them printed"),
        ("a problem", descriptive_kit(tables),
         [descriptive_count(first, problems=["x"]), *good[1:]], pinned, first),
        ("a difference without a class", descriptive_kit(tables),
         [descriptive_count(first, classified=0), *good[1:]], pinned, first),
        ("a table not built", descriptive_kit(tables), good[1:], pinned, f"{first} "),
    ):
        passed, lines = run_descriptive(monkeypatch, tmp_path, kit, counts, pins)
        assert not passed, name
        assert any(said in line for line in lines), (name, lines)


def test_the_descriptive_check_holds_the_sign_offs_and_the_change_log(monkeypatch, tmp_path):
    """The final review of real-4, R2: the gate real-4 holds the sign-offs of the reference
    records and their append-only change log (references.checks), as `specfirst check`
    does, so a grid whose hash changed without a sign-off, or a log line rewritten, fails
    the gate too."""
    tables = sorted(gates.REAL4_TABLES)
    pinned = {table: (10, 8) for table in tables}
    good = [descriptive_count(f"Out{table}") for table in tables]
    asked: list = []
    passed, lines = run_descriptive(monkeypatch, tmp_path, descriptive_kit(tables), good, pinned,
                                    asked=asked)
    assert passed and asked == [(tmp_path, gates.PILOT)], (lines, asked)
    assert "references: 21 records ...; pass" in lines
    passed, lines = run_descriptive(monkeypatch, tmp_path, descriptive_kit(tables), good, pinned,
                                    signed=False)
    assert not passed and "references: 21 records ...; FAIL" in lines, lines


# The counts of the 16 tables (real-4a's five, real-4b's three, real-4c's four, real-4d's
# four): each table's cells and those the CSR prints, as `specfirst check cdiscpilot01`
# gives them: real-4a's and real-4b's on the merge of main 5da260d, real-4c's on its merge
# (54eeb22), real-4d's on its merge (ccdf64d).
BUILT_COUNTS = {
    "14-1.01": (24, 24), "14-1.02": (70, 59), "14-1.03": (228, 220),
    "14-2.01": (295, 248), "14-4.01": (78, 78),
    "14-5.01": (1275, 1178), "14-5.02": (25, 22), "14-7.04": (138, 138),
    "14-3.10": (286, 252), "14-7.01": (826, 513),
    "14-7.02": (637, 351), "14-7.03": (154, 96),
    "14-6.01": (3249, 2880), "14-6.02": (310, 302),
    "14-6.03": (310, 303), "14-6.04": (5418, 3615),
}


def test_the_counts_of_the_built_tables_are_pinned_and_no_other():
    assert gates.REAL4_COUNTS == BUILT_COUNTS
    assert sorted(gates.REAL4_COUNTS) == sorted(gates.REAL4_TABLES)
    assert all(printed <= cells for cells, printed in gates.REAL4_COUNTS.values())
