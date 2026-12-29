"""Exact spacing, conservative overflow handling and repeatable text exports."""

from pathlib import Path

import pandas as pd
import pytest

from specfirst.ae import ViewError, run

ROOT = Path(__file__).resolve().parents[1]


def sample():
    sl = pd.DataFrame(dict(STUDYID="F", USUBJID=list("ab"), ARM=list("LR"), OK=1))
    ae = pd.DataFrame(dict(STUDYID="F", USUBJID=["a"], AESEQ=[1], KEEP=[1],
                           AESOC=["Class"], AEDECOD=["Long term"]))
    spec = {
        "view": {"population": {"column": "OK", "op": "eq", "value": 1}, "treatment": "ARM",
                 "arms": [{"value": x, "label": x} for x in "LR"],
                 "window": {"column": "KEEP", "op": "eq", "value": 1}},
        "summary": [{"id": "n", "label": "Any", "native": "ANY"}],
        "soc_pt": {"show_any": False}, "format": {"digits": 0},
        "table": {
            "id": "S2", "label_limits": {"pt": 4},
            "captions": {"stub": "Group", "titles": ["Overview"], "subtitle": "By arm",
                         "footnotes": ["Unique people.", "  Source data."]},
            "fixed": {"header": ["Example"], "header_rule": "=", "heading": "Table",
                      "footer": ["Source file", "Revision A"], "widths": [7, 9, 9],
                      "margin": 1, "rule_width": 22, "rule": "-", "statistic": "n",
                      "gap_between_blocks": True, "gap_after_soc": True},
        },
    }
    return sl, ae, spec


@pytest.mark.parametrize("version", [4, 5])
def test_fixed_page(version):
    sl, ae, spec = sample()
    t = run(ROOT, sl, ae, spec, version=version).table
    assert t["text"] == "\n".join([
        "=" * 22, " Example", "=" * 22, "",
        " Table S2", " Overview", " By arm", "",
        "-" * 22,
        " Group      L        R    ",
        "          (N=1)    (N=1)  ",
        " n          n        n    ",
        " " + "-" * 22,
        " Any     1 (100)     0    ",
        " ",
        " Class   1 (100)     0    ",
        "   Long  1 (100)     0    ",
        " ",
        "-" * 22, "",
        " Unique people.", "   Source data.", "",
        " Source file", " Revision A", "",
    ])
    lines = t["text"].splitlines()
    for row in t["rows"]:
        assert row["cells"][0]["text"] in lines[row["line"] - 1]
    assert t["rows"][-1]["source_label"] == "Long term"


def test_full_width_divider_total_and_no_header_or_footer():
    sl, ae, spec = sample()
    spec["total"] = {"rule": "all_arms"}
    del spec["soc_pt"], spec["table"]["label_limits"]
    spec["summary"].append({"id": "event", "label": "Count", "measure": "events"})
    spec["table"]["fixed"] = {"widths": [7, 9, 9, 10], "pad_gaps": True, "gap_before": ["event"]}
    t = run(ROOT, sl, ae, spec).table
    lines = t["text"].splitlines()
    i = t["rows"][-1]["line"] - 1
    assert lines[0] == "Overview" and lines[-1] == "  Source data."
    assert lines[i-1] == " " * 35
    assert lines[i] == "Count      1        0        1     "
    assert lines[i+1] == "-" * 35
    assert "Total" in lines[t["rows"][0]["line"]-2]


@pytest.mark.parametrize("bad", [
    {"widths": None}, {"widths": [9]}, {"widths": [6, 9, False]},
    {"widths": [7, 3, 9]}, {"widths": [3, 9, 9]}, {"gap_before": ["missing"]},
    {"gap_before": "n"}, {"margin": -1}, {"indent": False}, {"rule": ""},
    {"rule_width": 0}, {"header_rule": "**"}, {"gap_after_soc": "yes"},
    {"footer": "Line"}, {"header": ["a\nb"]}, {"footer": ["\t"]},
    {"statistic": "far too long"}, {"unknown": 2},
])
def test_invalid_layout(bad):
    sl, ae, spec = sample()
    spec["table"]["fixed"].update(bad)
    with pytest.raises(ViewError):
        run(ROOT, sl, ae, spec)


def test_refuse_control_characters_and_overflow_before_truncation():
    sl, ae, spec = sample()
    ae["AEDECOD"] = "Allowed\nNew line"
    with pytest.raises(ViewError):
        run(ROOT, sl, ae, spec)
    ae["AEDECOD"] = "Allowed"
    del spec["table"]["label_limits"]
    with pytest.raises(ViewError, match="width"):
        run(ROOT, sl, ae, spec)


def test_truncation_and_padding_cannot_merge_distinct_display_labels():
    sl, ae, spec = sample()
    ae.loc[0, "AEDECOD"] = "Q"
    ae.loc[1] = ["F", "b", 1, 1, "Class", "Q extended"]
    spec["table"]["label_limits"]["pt"] = 2
    with pytest.raises(ViewError, match="collision"):
        run(ROOT, sl, ae, spec)


def test_draft_is_printed_and_checked():
    sl, ae, spec = sample()
    spec["table"]["captions"]["draft"] = "For review"
    text = run(ROOT, sl, ae, spec).table["text"]
    assert text.endswith(" Revision A\n\n For review\n")
    spec["table"]["captions"]["draft"] = "For\nreview"
    with pytest.raises(ViewError):
        run(ROOT, sl, ae, spec)


def test_no_silent_omission_of_intervals():
    sl, ae, spec = sample()
    spec["soc_pt"]["confidence"] = 0.95
    with pytest.raises(ViewError, match="interval"):
        run(ROOT, sl, ae, spec)
    del spec["table"]["fixed"]
    assert run(ROOT, sl, ae, spec).table["rows"][-1]["cells"][0]["interval"]
