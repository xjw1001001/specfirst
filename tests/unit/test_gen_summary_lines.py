"""The lines of a kit's summary page (ADR-009 decision 9; ADR-049 decision 9 and its
amendment of 2026-12-12, D1 of the second review of gen-2c): a kit of several table
families may hold 100 lines of 110 characters, a slice kit 60 of 100."""
from specfirst.gen import documents

SLICE = [{"id": "tfl.rounding.rule", "unit": "tfl-ae-summary"}]
# Two table families besides tfl.output.include: a kit of the scope m1.
FAMILIES = [{"id": "tfl.rounding.rule", "unit": "tfl-ae-summary"},
            {"id": "demo.age.groups", "unit": "tfl-demographics"},
            {"id": "tfl.output.include", "unit": "tfl-vitals-by-visit"}]


def _page(records: list[dict], lines: int) -> str:
    """A page of `lines` lines that names every record."""
    rows = [f"| {record['id']} | x | stated | sap 7.1/p1 | yes |" for record in records]
    head = ["# Kit", ""]
    filler = ["-"] * (lines - len(head) - len(rows))
    return "\n".join(head + rows + filler) + "\n"


def test_a_summary_of_several_families_holds_100_lines_and_not_101():
    assert documents.summary_problems(_page(FAMILIES, 100), FAMILIES) == []
    assert documents.summary_problems(_page(FAMILIES, 101), FAMILIES) == [
        "the summary has 101 lines, more than 100"]


def test_a_slice_summary_keeps_60_lines():
    assert documents.summary_problems(_page(SLICE, 60), SLICE) == []
    assert documents.summary_problems(_page(SLICE, 61), SLICE) == [
        "the summary has 61 lines, more than 60"]
    # One table family and the inclusion of another output: still a slice page.
    one = [SLICE[0], {"id": "tfl.output.include", "unit": "tfl-vitals-by-visit"}]
    assert documents.summary_problems(_page(one, 61), one) == [
        "the summary has 61 lines, more than 60"]


def test_the_widths_are_unchanged():
    assert (documents.max_width(SLICE), documents.max_width(FAMILIES)) == (100, 110)
