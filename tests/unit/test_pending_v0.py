"""The pending mode of the compiler on layout spec v0 (ADR-014; ADR-024, decision 4).

A decision without a value leaves out what it binds. Under layout spec v0 a block that
lists analyses keeps those it can still show (`compiler._rows_without`), and a family
waits as a whole when it would keep no body row or lose a header count. Review of
std-2c1, F5: first on toy rows and on one family made by hand, then on the house
templates of version 3 (catalog@3, open-default@3), each decision left out of the base
vector of the pair.
"""

from __future__ import annotations

import pytest

from specfirst.compile import checks, compiler
from specfirst.compile import house as houses

HEADER = {"kind": "header", "label": "", "cell": "{N}",
          "parts": {"N": {"analysis": "A_N", "operation": "M_N_n", "pattern": "(N=XX)"}}}
KEY = ("x.rule", "mod-x")


def body(*analyses: str) -> dict:
    return {"kind": "analyses", "cell": "{n}",
            "parts": {"n": {"operation": "M_CAT_n", "pattern": "XX"}},
            "analyses": [{"id": name, "label": name} for name in analyses]}


def test_rows_without_keeps_what_a_block_can_still_show():
    stats = {"kind": "statistics", "analysis": "A_AGE", "rows": []}
    rows = [HEADER, body("A_ANY", "A_REL", "A_SER"), stats]
    assert compiler._rows_without(rows, {"A_REL"}) == [HEADER, body("A_ANY", "A_SER"), stats]
    # A block whose every analysis is dropped goes; so does a row that names one elsewhere.
    assert compiler._rows_without(rows, {"A_ANY", "A_REL", "A_SER"}) == [HEADER, stats]
    named = {**body("A_ANY"), "zero": {"part": "n", "cell": "{n}", "analysis": "A_REL"}}
    assert compiler._rows_without([named], {"A_REL"}) == []
    assert compiler._rows_without(rows, {"A_N"}) == [body("A_ANY", "A_REL", "A_SER"), stats]
    assert compiler._rows_without(rows, {"A_AGE"}) == [HEADER, body("A_ANY", "A_REL", "A_SER")]


def family(header_reads: str) -> tuple[dict, dict, dict]:
    """One family made by hand: the header reads ADSL.`header_reads`, the body counts
    ADAE.AEDECOD (any event) and ADAE.AESER (serious events)."""
    elements = {"analyses": [
        {"id": "A_N", "dataset": "ADSL", "variable": header_reads, "methodId": "M_N"},
        {"id": "A_ANY", "dataset": "ADAE", "variable": "AEDECOD", "methodId": "M_CAT"},
        {"id": "A_SER", "dataset": "ADAE", "variable": "AESER", "methodId": "M_CAT"}]}
    for name in ("analysisSets", "dataSubsets", "analysisGroupings"):
        elements[name] = []
    layout = {"layout": 0, "output": "Out_T", "rows": [HEADER, body("A_ANY", "A_SER")]}
    return elements, layout, {name: [] for name in elements}


def gone_for(*columns: str) -> dict:
    return {column: compiler._Gone(keys={KEY}) for column in columns}


def test_a_family_that_would_lose_its_header_count_waits():
    """The body keeps its rows, but the count under the column headers would go: the
    family waits whole (output pending); it is not built without its header."""
    elements, layout, doc = family("SAFFL")
    result = compiler.Compiled()
    assert compiler._without_what_is_gone("tfl-t", "Out_T", elements, layout, doc,
                                          gone_for("adam:ADSL.SAFFL"), result)
    assert result.pending == {KEY: ["adam:ADSL.SAFFL", "output:Out_T"]}
    assert layout["rows"] == [HEADER, body("A_ANY", "A_SER")]   # untouched: it waits


def test_a_family_that_keeps_its_header_loses_one_analysis():
    """AESER is left out: the block keeps its other analysis and the family is built."""
    elements, layout, doc = family("USUBJID")
    result = compiler.Compiled()
    assert not compiler._without_what_is_gone("tfl-t", "Out_T", elements, layout, doc,
                                              gone_for("adam:ADAE.AESER"), result)
    assert result.pending == {KEY: ["adam:ADAE.AESER", "ars:A_SER"]}
    assert layout["rows"] == [HEADER, body("A_ANY")]
    assert [analysis["id"] for analysis in elements["analyses"]] == ["A_N", "A_ANY"]


def test_a_family_without_a_body_row_left_waits():
    elements, layout, doc = family("USUBJID")
    result = compiler.Compiled()
    assert compiler._without_what_is_gone("tfl-t", "Out_T", elements, layout, doc,
                                          gone_for("adam:ADAE.AESER", "adam:ADAE.AEDECOD"),
                                          result)
    assert result.pending == {KEY: ["adam:ADAE.AEDECOD", "adam:ADAE.AESER", "output:Out_T"]}


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@3", "open-default@3")


def compiled_without(pair, key: tuple[str, str]) -> compiler.Compiled:
    catalog, house = pair
    base = checks.base_vector(catalog, house)
    records = [record for record in base if (record["id"], record["unit"]) != key]
    assert len(records) == len(base) - 1
    return compiler.compile_decisions(catalog, house, records, "../house", pending=True)


def shown(found: compiler.Compiled) -> dict[str, list]:
    """Per output, its rows: the kind and the analyses a block lists (a by_groups block
    lists its statistics, without an ID) or names."""
    return {compiler.layout_output(layout): [
        (compiler._kind(row), [item.get("id") for item in row["analyses"]]
         if isinstance(row.get("analyses"), list) else row.get("analysis"))
        for row in layout.get("rows") or []] for layout in found.layouts.values()}


def test_a_decision_that_keeps_part_of_an_analyses_block(pair):
    """ae.related.values has no house default: the AE summary keeps the rows that do not
    read the related values and is built; the other families do not change."""
    key = ("ae.related.values", "mod-ae-emergence")
    found = compiled_without(pair, key)
    assert found.pending == {key: ["adam:ADAE.RELGR1", "ars:An_AESUM_RELATED",
                                   "ars:An_AESUM_SERIOUS_RELATED"]}
    rows = shown(found)
    assert rows["Out_AESUM"] == [("header", None), ("analyses", [
        "An_AESUM_ANY", "An_AESUM_SERIOUS", "An_AESUM_FATAL", "An_AESUM_DISCONTINUATION"])]
    assert sorted(rows) == ["Out_AESOCPT", "Out_AESUM", "Out_DM", "Out_VS"]


def test_a_decision_that_makes_the_ae_families_wait(pair):
    """ae.teae.no_start decides the emergence flag every AE table reads: both AE families
    wait as wholes; demographics and vital signs are built."""
    key = ("ae.teae.no_start", "mod-ae-emergence")
    found = compiled_without(pair, key)
    assert found.pending == {key: ["adam:ADAE.AOCCFL", "adam:ADAE.AOCCPFL", "adam:ADAE.AOCCSFL",
                                   "adam:ADAE.TRTEMFL", "output:Out_AESOCPT",
                                   "output:Out_AESUM"]}
    assert sorted(shown(found)) == ["Out_DM", "Out_VS"]
