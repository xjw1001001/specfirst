"""Issue #64: an AE column the SDTM lacks costs the rows that read it, not the table.

Given the columns of the SDTM (the scorer's path, issue #25), a variable that
SDTMIG v3.4 does not require (Expected, Permissible) and the data lack is left
out of ADaM with what derives from it. Before fix-2 a table with one row that
read such a column was not produced at all, while the build reported ok. Now
the analyses that read it and their rows are taken out, and the table carries
a footnote that names the variable (ADR-014, amendment of fix-2). The table
goes as a whole only when every row reads it. `specfirst compile` takes the
columns of an SDTM folder (`--sdtm-columns`, BACKLOG i25.sdtm-columns).

The kit is a generated kit of the slice (kit 4 of a seed of its own, train),
written once for the module without the R engine. Its records carry no review, so
over catalog@4 `specfirst compile` takes them with `--allow-proposed` (ADR-030,
decision 1). Its adverse event summary is built with every row the catalog knows, so
that each carried variable has rows that read it; one AE column is removed at a time.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from specfirst import cli
from specfirst.compile import compiler, unconfirmed
from specfirst.gen import display, scopes
from specfirst.gen import kits as genkits
from specfirst.gen import sdtm as sdtmig
from specfirst.machine import runner
from specfirst.score import kit as scorekit
from specfirst.score.candidate import Data

SEED = "unit-ae-gaps"
NUMBER = 4
OUTPUT = "Out_AESUM"
UNIT = scopes.SLICE_OUTPUT  # tfl-ae-summary
ROWS = ["ANY", "RELATED", "SERIOUS", "SERIOUS_RELATED", "DISCONTINUATION", "DOSE_MODIFIED",
        "FATAL", "FATAL_RELATED"]
# The rows that read each carried variable of AE that SDTMIG v3.4 does not require, by the
# notes of tfl.ae.summary.rows: serious is AESER, related is ae.related.values on AEREL,
# discontinuation and dose modification are AEACN, fatal is AESDTH.
READS = {"AESER": ("SERIOUS", "SERIOUS_RELATED"),
         "AEREL": ("RELATED", "SERIOUS_RELATED", "FATAL_RELATED"),
         "AEACN": ("DISCONTINUATION", "DOSE_MODIFIED"),
         "AESDTH": ("FATAL", "FATAL_RELATED")}
CORE = {"Exp": "Expected", "Perm": "Permissible"}


@pytest.fixture(scope="module")
def kit(root, tmp_path_factory):
    out = tmp_path_factory.mktemp("ae-gaps") / f"kit-{NUMBER:03d}"
    genkits.generate(root, genkits.kit_seed(SEED, NUMBER), out, genkits.split_of(NUMBER),
                     with_r=False, number=NUMBER)
    return scorekit.load(out)


@pytest.fixture(scope="module")
def machine(root, kit):
    return scorekit.machine_of(root, kit)


def with_rows(records: list[dict], rows: list[str]) -> list[dict]:
    return [{**r, "value": {"rule": "stated_rows", "rows": list(rows)}}
            if r["id"] == "tfl.ae.summary.rows" else r for r in records]


@pytest.fixture(scope="module")
def records(kit):
    return with_rows(kit.records, ROWS)


@pytest.fixture(scope="module")
def arms(machine, kit, records):
    return scorekit.case(kit, machine.catalog).arms(records)


@pytest.fixture(scope="module")
def full(machine, kit, records, arms):
    made = machine.build(records, kit.data["visible"], arms)
    assert made.ok and OUTPUT in made.grids, made.failure or made.not_produced
    assert {code for code in ROWS} == {analysis.removeprefix("An_AESUM_") for analysis, _ in
                                       display.listed_rows(made.layouts[UNIT])}
    return made


def without(kit, variable: str) -> Data:
    visible = kit.data["visible"]
    return Data(f"{visible.name}/no-{variable}",
                sdtm={**visible.sdtm, "ae": visible.sdtm["ae"].drop([variable])})


def footnote(labels: list[str], variable: str) -> str:
    core = CORE[sdtmig.DOMAINS["AE"].variable(variable).core]
    return (f"Not shown: {'; '.join(labels)}, because the SDTM AE has no {variable} "
            f"({core} in SDTMIG v3.4).")


@pytest.mark.parametrize("variable", sorted(READS))
def test_a_missing_column_takes_out_the_rows_that_read_it(machine, kit, records, arms, full,
                                                         variable):
    """Before: "Out_AESUM is not produced: its analysis An_AESUM_<row> reads ADAE.<var>,
    which is left out", no grid, and the build ok."""
    assert sdtmig.DOMAINS["AE"].variable(variable).core in CORE
    made = machine.build(records, without(kit, variable), arms)
    assert made.ok, made.failure
    assert OUTPUT not in made.not_produced, made.not_produced
    assert OUTPUT in made.grids
    gone = {f"An_AESUM_{code}" for code in READS[variable]}
    listed = display.listed_rows(full.layouts[UNIT])
    assert display.listed_rows(made.layouts[UNIT]) == [row for row in listed
                                                       if row[0] not in gone]
    labels = [label for analysis, label in listed if analysis in gone]
    assert len(labels) == len(gone)
    # The other rows show the cells of the full data, the header included.
    kept = {key: text for key, text in display.texts(full.grids[OUTPUT]).items()
            if key[0] not in labels}
    assert display.texts(made.grids[OUTPUT]) == kept
    # Over catalog@4 the stamp of the unconfirmed decisions stays the last footnote.
    assert unconfirmed.without_stamp(made.grids[OUTPUT]["footnotes"]) == [
        *unconfirmed.without_stamp(full.grids[OUTPUT]["footnotes"]), footnote(labels, variable)]
    assert unconfirmed.is_stamp(made.grids[OUTPUT]["footnotes"][-1]) == unconfirmed.is_stamp(
        full.grids[OUTPUT]["footnotes"][-1])
    assert variable not in made.adam["ADAE"].column_names
    assert any(f"AE has no {variable}" in line for line in made.warnings), made.warnings
    assert not any(analysis.startswith(tuple(gone)) for analysis in
                   (a["id"] for a in made.ars["analyses"]))


@pytest.mark.parametrize("variable", ["AESEV", "AEOUT"])
def test_a_missing_column_that_no_row_reads_changes_nothing_shown(machine, kit, records, arms,
                                                                 full, variable):
    made = machine.build(records, without(kit, variable), arms)
    assert made.ok, made.failure
    assert made.grids[OUTPUT] == full.grids[OUTPUT]
    assert variable not in made.adam["ADAE"].column_names


def test_a_missing_column_that_every_row_reads_takes_the_table(machine, kit, arms):
    """The header count stays, but no row is left: the table is not produced, and the
    reason names the variable."""
    rows = with_rows(kit.records, ["SERIOUS", "SERIOUS_RELATED"])
    made = machine.build(rows, without(kit, "AESER"), arms)
    assert made.ok, made.failure
    assert made.grids == {}
    assert "AE has no AESER" in made.not_produced[OUTPUT]


def _sdtm_without(kit, folder, variable):
    folder.mkdir(parents=True)
    for path in sorted((kit.folder / "inputs" / "data" / "sdtm").glob("*.parquet")):
        table = pq.read_table(path)
        if path.stem == "ae":
            table = table.drop([variable])
        pq.write_table(table, folder / path.name)


def _adam_run(root, out):
    """Run the ADaM specs `specfirst compile` wrote in `out`, on the SDTM in out/sdtm. The
    specs name the house's parent specs in the checkout, and the runner reads only files
    under the folder it is given, so it is given the folder that holds both."""
    datasets = json.loads((out / "compile.json").read_text(encoding="ascii"))["datasets"]
    project = {"yamaa": compiler.YAMAA_VERSION, "type": "project",
               "adam": {"specs": [f"{name.lower()}.yaml" for name in datasets]}}
    (out / "adam" / "project.yaml").write_text(compiler.canonical_yaml(project),
                                               encoding="ascii", newline="\n")
    base = Path(os.path.commonpath([out.resolve(), root.resolve()]))
    where = out.resolve().relative_to(base)
    return {plan.name: plan.table for plan in runner.run_project(
        base, (where / "adam" / "project.yaml").as_posix(), (where / "sdtm").as_posix())}


def _decisions(kit, tmp_path) -> Path:
    """The kit's decisions with every row of the adverse event summary (`ROWS`)."""
    decisions = tmp_path / "decisions.jsonl"
    decisions.write_text("".join(json.dumps(record) + "\n"
                                 for record in with_rows(kit.records, ROWS)), encoding="ascii")
    return decisions


def test_specfirst_compile_takes_the_columns_of_an_sdtm_folder(root, kit, tmp_path):
    """`specfirst compile --sdtm-columns DIR` (BACKLOG i25.sdtm-columns). Before: no such
    option, and the ADaM run of the compile fails on the column the data lack."""
    decisions = _decisions(kit, tmp_path)
    plain, given = tmp_path / "plain", tmp_path / "given"
    _sdtm_without(kit, plain / "sdtm", "AESER")
    _sdtm_without(kit, given / "sdtm", "AESER")
    assert cli.main(["compile", "--decisions", str(decisions), "--defaults", unconfirmed.FLAG,
                     "--out", str(plain)]) == 0
    with pytest.raises(runner.RunnerError, match="AESER"):
        _adam_run(root, plain)  # without the columns the compile reads every variable
    assert cli.main(["compile", "--decisions", str(decisions), "--defaults", unconfirmed.FLAG,
                     "--out", str(given), "--sdtm-columns", str(given / "sdtm")]) == 0
    manifest = json.loads((given / "compile.json").read_text(encoding="ascii"))
    assert any("ADAE.AESER is left out" in line and "AE has no AESER" in line
               for line in manifest["warnings"]), manifest.get("warnings")
    adam = _adam_run(root, given)
    assert "AESER" not in adam["ADAE"].column_names and "AESEV" in adam["ADAE"].column_names
    # The files of the tables: the rows that read AESER are gone, the footnote names it.
    ars = json.loads((given / "ars" / "reporting-event.json").read_text(encoding="ascii"))
    analyses = {analysis["id"] for analysis in ars["analyses"]}
    assert "An_AESUM_ANY" in analyses
    assert not {a for a in analyses if a.startswith("An_AESUM_SERIOUS")}
    output = next(o for o in ars["outputs"] if o["id"] == OUTPUT)
    texts = [sub["subSection"]["text"] for display_ in output["displays"]
             for section in display_["display"]["displaySections"]
             if section["sectionType"] == "Footnote"
             for sub in section["orderedSubSections"]]
    assert len(texts) == 1 and "the SDTM AE has no AESER (Expected in SDTMIG v3.4)" in texts[0]
    assert texts[0].startswith("Not shown: ")


def test_the_columns_of_an_sdtm_no_row_needs_take_out_no_row(kit, tmp_path):
    """The kit's SDTM lacks variables SDTMIG v3.4 does not require (VS.VSTPT among them)
    and no AE column: given its columns, `specfirst compile` takes out no analysis and no
    row and adds no footnote, so the scorer's builds of such kits keep every row."""
    decisions = _decisions(kit, tmp_path)
    sdtm = kit.folder / "inputs" / "data" / "sdtm"
    assert "VSTPT" not in pq.read_schema(sdtm / "vs.parquet").names
    assert set(READS) <= set(pq.read_schema(sdtm / "ae.parquet").names)
    plain, given = tmp_path / "plain", tmp_path / "given"
    assert cli.main(["compile", "--decisions", str(decisions), "--defaults", unconfirmed.FLAG,
                     "--out", str(plain)]) == 0
    assert cli.main(["compile", "--decisions", str(decisions), "--defaults", unconfirmed.FLAG,
                     "--out", str(given), "--sdtm-columns", str(sdtm)]) == 0
    manifest = json.loads((given / "compile.json").read_text(encoding="ascii"))
    assert manifest.get("warnings", []) == []

    def ars(out):
        return json.loads((out / "ars" / "reporting-event.json").read_text(encoding="ascii"))

    first, second = ars(plain), ars(given)
    assert [a["id"] for a in second["analyses"]] == [a["id"] for a in first["analyses"]]
    assert {f"An_AESUM_{code}" for code in ROWS} <= {a["id"] for a in second["analyses"]}
    assert [o["displays"] for o in second["outputs"]] == [o["displays"] for o in first["outputs"]]
    layouts = sorted(path.name for path in (plain / "layout").glob("*.json"))
    assert layouts and layouts == sorted(path.name for path in (given / "layout").glob("*.json"))
    for name in layouts:
        assert (plain / "layout" / name).read_bytes() == (given / "layout" / name).read_bytes()


# ---- the rows taken out, on a family made by hand (no kit) -----------------------------


def _family(analyses: list[dict], rows: list[dict]) -> tuple[dict, dict, dict]:
    """The ARS elements of one family, the ARS document around it and its layout."""
    lists = {"analysisSets": [], "dataSubsets": [], "analysisGroupings": []}
    elements = {**lists, "analyses": analyses, "outputs": [
        {"id": "Out_X", "displays": [{"display": {"id": "Out_X_D", "displaySections": []}}]}]}
    return elements, {name: [] for name in lists}, {"rows": rows, "footnotes": ["Given."]}


def _footnotes(elements: dict) -> list[str]:
    return [sub["subSection"]["text"] for item in elements["outputs"][0]["displays"]
            for section in item["display"]["displaySections"]
            if section["sectionType"] == "Footnote" for sub in section["orderedSubSections"]]


HEADER = {"kind": "header", "label": "", "cell": "{N}", "parts": {"N": {"analysis": "An_N"}}}


def test_an_analysis_that_refers_to_one_the_sdtm_cannot_give_goes_with_its_row():
    """The percent of the serious row refers to the count that reads AESER: both go, and
    the row that shows the percent (a row of layout draft 0, by its label). Before: the
    output was not produced."""
    analyses = [{"id": "An_N", "name": "N", "dataset": "ADSL", "variable": "USUBJID"},
                {"id": "An_ANY", "name": "Any", "dataset": "ADAE", "variable": "USUBJID"},
                {"id": "An_SER", "name": "Serious count", "dataset": "ADAE",
                 "variable": "AESER"},
                {"id": "An_SER_PCT", "name": "Serious percent",
                 "referencedAnalysisOperations": [{"analysisId": "An_SER"},
                                                  {"analysisId": "An_N"}]}]
    anything = {"label": "Any adverse event", "analysis": "An_ANY"}
    serious = {"label": "Serious adverse event", "analysis": "An_SER_PCT"}
    elements, doc, layout = _family(analyses, [HEADER, anything, serious])
    result = compiler.Compiled()
    gone = {"adam:ADAE.AESER": compiler._Gone(absent={"AE.AESER"})}
    assert compiler._without_what_is_gone("tfl-x", "Out_X", elements, layout, doc, gone,
                                          result) is False
    assert [a["id"] for a in elements["analyses"]] == ["An_N", "An_ANY"]
    assert layout["rows"] == [HEADER, anything]
    said = ("Not shown: Serious adverse event, because the SDTM AE has no AESER "
            "(Expected in SDTMIG v3.4).")
    assert layout["footnotes"] == ["Given.", said]
    assert _footnotes(elements) == [said]
    assert {"ars:An_SER", "ars:An_SER_PCT"} <= set(result.left_out)
    assert result.warnings == [f"Out_X: 2 analyses are left out, the rows Serious adverse "
                               f"event: {compiler.absent_reason('AE.AESER')}"]


def test_a_block_is_named_by_its_section_and_a_variable_sdtmig_lacks_by_no_core():
    """A block of statistics goes when its p-value reads what the SDTM cannot give; the
    footnote names the block by its section, as the table shows it. For a variable that
    SDTMIG v3.4, as specfirst.gen.sdtm lists it, does not have (QS is a domain the
    generator does not write), the footnote gives no core designation."""
    analyses = [{"id": "An_N", "name": "N", "dataset": "ADSL", "variable": "USUBJID"},
                {"id": "An_AGE_Summ", "name": "Summary of Age (years)", "dataset": "ADSL",
                 "variable": "AGE"},
                {"id": "An_AGE_Comp", "name": "Comparison of Age (years)", "dataset": "ADSL",
                 "variable": "QSXX"},
                {"id": "An_WT_Summ", "name": "Summary of Weight (kg)", "dataset": "ADSL",
                 "variable": "WEIGHTBL"}]

    def block(code: str, section: str, extra: dict) -> dict:
        return {"kind": "statistics", "analysis": f"An_{code}_Summ", "section": section,
                "rows": [{"label": "n", "cell": "{n}", "parts": {"n": {"operation": "n"}},
                          **extra}]}

    age = block("AGE", "Age (years)", {"extra": {"pvalue": {"cell": "{p}", "parts": {
        "p": {"analysis": "An_AGE_Comp", "operation": "p"}}}}})
    weight = block("WT", "Weight (kg)", {})
    elements, doc, layout = _family(analyses, [HEADER, age, weight])
    result = compiler.Compiled()
    gone = {"adam:ADSL.QSXX": compiler._Gone(absent={"QS.QSSEQ"})}
    assert compiler._without_what_is_gone("tfl-x", "Out_X", elements, layout, doc, gone,
                                          result) is False
    assert layout["rows"] == [HEADER, weight]
    assert _footnotes(elements) == ["Not shown: Age (years), because the SDTM QS has no QSSEQ."]


def test_the_columns_of_a_folder_without_sdtm_files_are_refused(tmp_path):
    (tmp_path / "ae.csv").write_text("STUDYID\n", encoding="ascii")
    with pytest.raises(compiler.CompileError, match="no SDTM file"):
        compiler.sdtm_columns(tmp_path)
    with pytest.raises(compiler.CompileError, match="no SDTM file"):
        compiler.sdtm_columns(tmp_path / "absent")
