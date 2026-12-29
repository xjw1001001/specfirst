"""Check the printed projection on invented, already formatted frequency cells."""

import json
from copy import deepcopy
from xml.etree import ElementTree as ET

import pandas as pd

from specfirst.ae import render_frequency, run_frequency


def _grid():
    block = {
        "id": "one", "title": "Example", "procedure": "Counts",
        "stamp": "02 Jan 2001    7", "heading": "Group by response",
        "stub": "Group", "axis": "Response", "columns": ["Z", "A", "All"],
        "legend": ["Count", "%", "Row %", "Col %"], "stats_heading": "Statistics",
        "stats_columns": ["Method", "Degrees", "Score", "P"],
        "fisher_heading": "Exact test", "rows": [],
    }

    def line(section, metric, label, **values):
        cells = []
        for column, text in values.items():
            key = f"{len(block['rows'])}.{column}"
            cells.append({"column": column, "text": text, "id": key, "ard": [key, "x y"]})
        block["rows"].append(dict(section=section, metric=metric, label=label, cells=cells))

    # Adjacent groups can have identical display labels. Deliberately shuffle cell order.
    for z, a, p, q, r, s in [
        ("01", "03", "12.5", "37.5", "25", "75"),
        ("03", "01", "37.5", "12.5", "75", "25"),
    ]:
        line("cross", "n", "Same", A=a, Z=z, All="04")
        line("cross", "pct", "Same", Z=p, A=q, All="50.0")
        line("cross", "row_pct", "Same", Z=r, A=s)
        line("cross", "col_pct", "Same", Z=r + ".0", A=s + ".0")
    line("cross", "n", "Total", Z="04", A="04", All="08")
    line("cross", "pct", "Total", Z="50.0", A="50.0")
    line("test", "pearson", "Test", Score="2.00", P="<.2", Degrees="1")
    line("assoc", "phi", "Association", Score="-0.500")
    line("fisher", "right_p", "Right", value=".99")
    line("fisher", "table_probability", "Observed", value=".23")
    line("sample", "n", "Size =", value="08")
    return {"id": "report", "blocks": [block]}


def test_stack_in_column_order_and_leave_margins_sparse():
    page = ET.fromstring(render_frequency(_grid()))
    legend, cross, stats, fisher = page.findall(".//table")
    assert list(legend.itertext()) == ["Count", "%", "Row %", "Col %"]
    assert [th.text for th in cross.findall("thead/tr/th")] == [
        "Group by response", "Group", "Response", "Z", "A", "All",
    ]
    rows = cross.findall("tbody/tr")
    assert [r.findtext("th") for r in rows] == ["Same", "Same", "Total"]
    assert [[v.text for v in td] for td in rows[0].findall("td")] == [
        ["01", "12.5", "25", "25.0"], ["03", "37.5", "75", "75.0"], ["04", "50.0"],
    ]
    assert [v.text for v in rows[1].find("td")] == ["03", "37.5", "75", "75.0"]
    assert [[v.text for v in td] for td in rows[2].findall("td")] == [
        ["04", "50.0"], ["04", "50.0"], ["08"],
    ]
    assert [th.text for th in stats.findall("thead/tr/th")] == _grid()["blocks"][0]["stats_columns"]
    tests = stats.findall("tbody/tr")
    assert [[td.findtext("span") for td in tr.findall("td")] for tr in tests] == [
        ["1", "2.00", "<.2"], [None, "-0.500", None],
    ]
    assert fisher.find("thead/tr/th").get("colspan") == "2"
    assert [v.text for v in fisher.findall("tbody/tr/td/span")] == [".99", ".23"]
    assert "".join(page.find(".//p[@class='sample']").itertext()) == "Size = 08"


def test_separate_pages_without_inventing_stamps_or_tests():
    grid = _grid()
    second = deepcopy(grid["blocks"][0])
    second.update(id="two", stamp="")
    second["rows"] = [r for r in second["rows"] if r["section"] == "cross"]
    grid["blocks"].append(second)
    html = render_frequency(grid)
    assert "size: A4 portrait" in html and "break-before: page" in html
    first, last = ET.fromstring(html).findall("body/section")
    assert first.get("data-block") == "one" and last.get("data-block") == "two"
    assert first.findtext(".//p[@class='stamp']") == "02 Jan 2001    7"
    assert last.find(".//*[@class='stamp']") is None
    assert len(last.findall(".//table")) == 2
    assert "Statistics" not in list(last.itertext())


def test_escape_and_roundtrip_every_cell_without_mutating_the_grid():
    grid = _grid()
    block = grid["blocks"][0]
    raw = '"><script>bad & unsafe</script>'
    grid["id"] = block["title"] = block["id"] = raw
    cell = block["rows"][0]["cells"][0]
    cell.update(text=raw, id=raw, ard=[raw, "  "])
    original = deepcopy(grid)
    html = render_frequency(grid)
    assert grid == original and html == render_frequency(original)
    assert "<script" not in html
    page = ET.fromstring(html)
    assert page.find("body").get("data-output") == page.findtext(".//h1") == raw
    spans = page.findall(".//*[@data-cell]")
    cells = [c for row in block["rows"] for c in row["cells"]]
    assert len(spans) == len(cells)
    assert {v.get("data-cell"): (v.text, json.loads(v.get("data-ard"))) for v in spans} == {
        c["id"]: (c["text"], c["ard"]) for c in cells
    }


def test_project_optional_sections_and_an_undefined_percentage():
    sl = pd.DataFrame(dict(STUDYID="X", USUBJID=list("abcd"), ARM=list("LLRR"), OK=1))
    ae = pd.DataFrame(dict(STUDYID="X", USUBJID=list("acd"), AESEQ=1, FLAG=1))
    base = {"mode": "presence", "levels": ["No", "Yes"]}
    spec = {
        "id": "out", "treatment": "ARM", "arms": [{"value": v, "label": v} for v in "LR"],
        "population": {"column": "OK", "op": "eq", "value": 1},
        "blocks": [
            {**base, "id": "compare", "tests": "chisq"},
            {**base, "id": "empty", "where": {"column": "FLAG", "op": "eq", "value": 0}},
        ],
    }
    report = run_frequency(sl, {"ADAE": ae}, spec)
    page = ET.fromstring(render_frequency(report.grid))
    assert not page.findall(".//h1") and not page.findall(".//h2")
    compare, empty = page.findall("body/section")
    assert [t.get("class") for t in compare.findall(".//table")] == ["legend", "cross", "stats"]
    assert len(empty.findall(".//table[@class='cross']/thead/tr")) == 2
    blank = empty.find(".//span[@data-column='Yes'][@data-metric='col_pct']")
    assert blank.text is None and json.loads(blank.get("data-ard"))[0] in report.ard
    assert empty.findtext("p[@class='sample']/span") == "4"
