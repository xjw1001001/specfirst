"""The readers of `specfirst kit import` (ADR-052, decisions 2 and 3): data and text.

Each refusal is a planted defect, and none of them may show a value of the file.
"""

from __future__ import annotations

import datetime as dt
import json
import shutil

import import_files as made
import pytest
from test_xpt import write_xpt

from specfirst.importing import tables, text

SECRET = made.SECRET
needs_poppler = pytest.mark.skipif(shutil.which("pdftotext") is None,
                                   reason="needs poppler's pdftotext (env/system.lock)")


def refused(path) -> str:
    with pytest.raises(tables.Refused) as caught:
        tables.read(path)
    assert SECRET not in str(caught.value) and "4711" not in str(caught.value)
    return str(caught.value)


# ---- transport files ---------------------------------------------------------------------


def test_a_transport_file_reads_as_the_pilot_does(tmp_path):
    path = tmp_path / "ex.xpt"
    write_xpt(path, "EX", made.small_study()["ex"])
    table = tables.read(path)
    assert table.reader == "xpt" and table.data.num_rows == 6
    assert table.data.column("EXDOSE").to_pylist() == [0.0, 0.0, 5.0, 5.0, 10.0, 10.0]


@pytest.mark.parametrize("cut", (80, 160, 240, 33, 7))
def test_a_truncated_transport_file_is_refused(tmp_path, cut):
    """pandas reads the first three without a word (ADR-052, context)."""
    path = tmp_path / "ex.xpt"
    write_xpt(path, "EX", [("USUBJID", "char", "", [f"{SECRET}-{i:04d}" for i in range(200)]),
                           ("EXDOSE", "num", "", [float(i % 3) for i in range(200)])])
    path.write_bytes(path.read_bytes()[:-cut])
    assert "cut short" in refused(path)


def test_a_cut_on_the_end_of_a_record_and_of_a_row_cannot_be_seen(tmp_path):
    """The format states no number of rows: the import prints the rows it read, and its
    README says why a person should look at them."""
    path = tmp_path / "xx.xpt"
    write_xpt(path, "XX", [("A", "char", "", ["y" * 40] * 200)])
    path.write_bytes(path.read_bytes()[:-800])
    assert tables.read(path).data.num_rows == 180


def test_a_whole_transport_file_of_any_row_length_is_not_called_cut(tmp_path):
    # pandas takes the blank fill for rows only when a row is shorter than 7 bytes, which no
    # row of SDTM is (STUDYID, DOMAIN).
    for width in (7, 8, 40, 79, 80, 81, 200):
        for rows in (1, 2, 9, 10, 11):
            path = tmp_path / "xx.xpt"
            write_xpt(path, "XX", [("A", "char", "", ["y" * width] * rows)])
            assert tables.read(path).data.num_rows == rows, (width, rows)


def test_two_datasets_in_one_transport_file_are_refused(tmp_path):
    one, two = tmp_path / "ae.xpt", tmp_path / "two.xpt"
    write_xpt(one, "AE", made.small_study()["ae"])
    write_xpt(two, "EX", made.small_study()["ex"])
    one.write_bytes(one.read_bytes() + two.read_bytes()[240:])
    assert "more than one dataset" in refused(one)


def test_a_transport_file_of_version_8_and_no_transport_file(tmp_path):
    path = tmp_path / "ae.xpt"
    path.write_bytes(b"HEADER RECORD*******LIBV8   HEADER RECORD!!!!!!!" + b"0" * 30 + b"  ")
    assert "version 8" in refused(path)
    path.write_bytes(f"{SECRET}".encode() * 40)
    assert "not a SAS transport file" in refused(path)
    path.write_bytes(b"")
    assert "empty" in refused(path)


def test_a_date_that_is_no_whole_day_names_the_variable_not_the_value(tmp_path):
    path = tmp_path / "ae.xpt"
    write_xpt(path, "AE", [("DOMAIN", "char", "", ["AE"]), ("AEDT", "num", "DATE", [4711.5])])
    assert "AEDT" in refused(path)


# ---- Dataset-JSON -------------------------------------------------------------------------


def planted_json(tmp_path, change):
    path = tmp_path / "ex.json"
    made.write_dataset_json(path, "EX", made.small_study()["ex"])
    body = json.loads(path.read_text(encoding="utf-8"))
    change(body)
    path.write_text(json.dumps(body), encoding="utf-8")
    return path


def test_dataset_json_equals_the_transport_file(tmp_path):
    for domain, columns in made.small_study().items():
        write_xpt(tmp_path / "a.xpt", domain.upper(), columns)
        made.write_dataset_json(tmp_path / "a.json", domain.upper(), columns)
        one, two = tables.read(tmp_path / "a.xpt"), tables.read(tmp_path / "a.json")
        assert one.data.replace_schema_metadata(None).equals(two.data), domain


def test_dataset_json_types_missing_values_and_dates(tmp_path):
    path = tmp_path / "xx.json"
    columns = [("T", "string", None), ("I", "integer", None), ("D", "decimal", None),
               ("DAY", "date", "integer"), ("DTM", "datetime", "integer"),
               ("TM", "time", "integer"), ("DTC", "datetime", None)]
    rows = [[" x" + chr(0xE9) + " ", 3, "1.25", "2024-02-29", "2024-02-29T01:02:03",
             "01:02:03", "2024-02"], [None] * 7]
    path.write_text(json.dumps({"datasetJSONVersion": "1.1.0", "name": "XX", "records": 2,
                                "columns": [{"name": n, "dataType": k, **({
                                    "targetDataType": t} if t else {})} for n, k, t in columns],
                                "rows": rows}, ensure_ascii=False), encoding="utf-8")
    data = tables.read(path).data
    assert [data.column(i).to_pylist() for i in range(7)] == [
        [" x" + chr(0xE9), ""], [3.0, None], [1.25, None], [dt.date(2024, 2, 29), None],
        [dt.datetime(2024, 2, 29, 1, 2, 3), None], [dt.time(1, 2, 3), None], ["2024-02", ""]]


@pytest.mark.parametrize(("change", "said"), [
    (lambda b: b.update(records=7), "records"),
    (lambda b: b.pop("records"), "records"),
    (lambda b: b["rows"][2].pop(), "row 3"),
    (lambda b: b["rows"][1].__setitem__(5, SECRET), "EXDOSE"),
    (lambda b: b["rows"][1].__setitem__(4, 4711), "EXTRT"),
    (lambda b: b["rows"][1].__setitem__(5, True), "EXDOSE"),
    (lambda b: b["columns"][0].update(dataType=SECRET), "data type"),
    (lambda b: b["columns"][0].update(name="DOMAIN"), "twice"),
    (lambda b: b["columns"][0].update(name=f"no name {SECRET}"), "name of column 1"),
    (lambda b: b.update(datasetJSONVersion="1.0.0"), "1.1"),
    (lambda b: b.pop("rows"), "not a Dataset-JSON"),
])
def test_a_wrong_dataset_json_file_is_refused(tmp_path, change, said):
    assert said in refused(planted_json(tmp_path, change))


def test_a_cut_dataset_json_file_and_another_json_file(tmp_path):
    path = planted_json(tmp_path, lambda body: None)
    whole = path.read_text(encoding="utf-8")
    path.write_text(whole[:-40], encoding="utf-8")
    assert "not JSON" in refused(path)
    path.write_bytes(b'{"a": "\xff"}')
    assert "UTF-8" in refused(path)


def test_a_file_that_is_no_sas7bdat_file_is_refused(tmp_path):
    path = tmp_path / "dm.sas7bdat"
    path.write_bytes(SECRET.encode() * 3000)
    assert "not read as a sas7bdat file" in refused(path)


# ---- the domain of a file -----------------------------------------------------------------


def domain_of(tmp_path, stem, columns):
    path = tmp_path / f"{stem}.xpt"
    write_xpt(path, stem.upper(), columns)
    return tables.domain_of(stem, tables.read(path).data)


def test_the_domain_is_that_of_the_records_and_of_the_name(tmp_path):
    study = made.small_study()
    assert domain_of(tmp_path, "dm", study["dm"]) == "dm"
    assert domain_of(tmp_path, "DM", study["dm"]) == "dm"
    supp = [("RDOMAIN", "char", "", ["AE", "AE"]), ("QVAL", "char", "", [SECRET, "x"])]
    assert domain_of(tmp_path, "suppae", supp) == "suppae"
    many = [("RDOMAIN", "char", "", ["AE", "DM"]), ("RELID", "char", "", [SECRET, "x"])]
    assert domain_of(tmp_path, "relrec", many) == "relrec"
    # ADaM, or anything else: no SDTM, and no reason to stop.
    assert domain_of(tmp_path, "adsl", [("USUBJID", "char", "", [SECRET])]) is None


@pytest.mark.parametrize(("stem", "columns"), [
    ("ae", [("DOMAIN", "char", "", ["CM"])]),
    ("ae", [("DOMAIN", "char", "", ["AE", "CM"])]),
    ("ae", [("DOMAIN", "char", "", ["../x"])]),
    ("ae", [("DOMAIN", "char", "", [""]), ("AETERM", "char", "", ["x"])]),
    ("suppae", [("RDOMAIN", "char", "", ["DM"])]),
    ("suppae", [("RDOMAIN", "char", "", ["AE", "DM"])]),
])
def test_a_name_and_a_domain_that_disagree_are_refused(tmp_path, stem, columns):
    with pytest.raises(tables.Refused, match="DOMAIN") as caught:
        domain_of(tmp_path, stem, columns)
    assert "../x" not in str(caught.value)


# ---- text ---------------------------------------------------------------------------------


def test_every_character_is_written_or_marked():
    given = (f"5 {chr(0x2265)} 3, a {chr(0x2260)} b, {chr(0x3B1)}=.05, 1{chr(0xB1)}2, "
             f"2{chr(0xD7)}3, {chr(0x201C)}q{chr(0x201D)}, Sj{chr(0xF6)}gren, "
             f"10{chr(0x2075)}, 0{chr(0xB7)}5 {chr(0x4E2D)}{chr(1)}")
    plain, replaced, unknown = text.to_ascii(given)
    assert plain == ("5 >= 3, a != b, alpha=.05, 1+/-2, 2x3, \"q\", Sjogren, "
                     "10^5, 0<U+00B7>5 <U+4E2D><U+0001>")
    assert (replaced, unknown) == (9, 3)
    assert text.to_ascii("plain\ttext\n") == ("plain\ttext\n", 0, 0)


def test_paragraphs_get_the_anchors_of_adr_016():
    found = text.of_pages(["First line\nsecond line\n\nNext.\n", "", "Third page.\n"])
    assert found.text == ("[1/p1] First line\nsecond line\n\n[1/p2] Next.\n\n"
                          "[3/p1] Third page.\n")
    assert (found.pages, found.paragraphs, found.empty_pages) == (3, 3, [2])
    assert text.anchor_problems(found.text) == []


def test_the_anchors_are_those_of_the_pilot_folder():
    """`harness.pilot.anchored` and this module number the paragraphs alike (ADR-016)."""
    from specfirst.harness import pilot

    pages = ["  One.\n  more\n\n\n\tTwo.\n", "\n", "Three.\n\nFour. \n"]
    ours, theirs = text.of_pages(pages).text, pilot.anchored("\f".join(pages))
    assert ours.split() == theirs.split() and ours.count("[") == 4


def test_a_numbered_reference_is_no_anchor(tmp_path):
    path = tmp_path / "sap.txt"
    path.write_text("[1] A reference.\n\nWords.\n", encoding="utf-8")
    assert text.read(path).text == "[1/p1] [1] A reference.\n\n[1/p2] Words.\n"


def test_a_paragraph_without_an_anchor_is_found():
    assert text.anchor_problems("## 1 Title\n\n[1/p1] a\nb\n\nlost\n\n[1/p2] c\n") == [
        "line 6: a paragraph without an anchor"]
    assert text.anchor_problems("[1/p1] a\n\n[1/p1] b\n") == [
        "line 3: the anchor 1/p1 a second time"]


def pages_with_furniture(count=6):
    words = ("one", "two", "three", "four", "five", "six")
    return [f"ACME {SECRET} plan\n\nBody {words[n - 1]} here.\n\nVisit 3\n\nPage {n} of {count}\n"
            for n in range(1, count + 1)]


def test_page_headers_and_footers_stay_once_and_are_counted():
    found = text.of_pages(pages_with_furniture())
    assert found.text.count(f"ACME {SECRET} plan") == 1
    assert found.text.count("Page ") == 1 and "[1/p4] Page 1 of 6" in found.text
    assert found.text.count("Body ") == 6
    # `Visit 3` recurs on every page too: the same words at the same place.
    assert found.repeated == 15
    # The numbers of the paragraphs that stay are those of the page.
    assert "[4/p2] Body four here." in found.text


def test_numbers_that_do_not_count_the_pages_are_no_footer():
    """The last cell of a table ends every page: another number each time."""
    pages = [f"Text {n}{n}\n\nTable\n\n{value}\n" for n, value in
             enumerate((12, 7, 31, 4, 18, 2), start=1)]
    found = text.of_pages(pages)
    assert all(f"\n\n[{n}/p3] {value}\n" in found.text + "\n"
               for n, value in enumerate((12, 7, 31, 4, 18, 2), start=1))


CONTENTS = ("CONTENTS\n\n1. INTRODUCTION ........ 2\n2. POPULATIONS ........ 2\n"
            "2.1 Safety Set ........ 3\n2.2 Lost Section ........ 3\n")


def test_headings_are_those_of_the_table_of_contents():
    found = text.of_pages([CONTENTS, "1.\n\nINTRODUCTION\n\nWords.\n\n2. Populations\n\nMore.\n",
                           "2.1 Safety Set\nEveryone dosed.\n\n1. Wash hands\n\n2. Go home\n"])
    lines = found.text.split("\n")
    assert [line for line in lines if line.startswith("## ")] == [
        "## 1 INTRODUCTION", "## 2 Populations", "## 2.1 Safety Set"]
    assert lines[lines.index("## 2.1 Safety Set") + 2].startswith("[3/p1] 2.1 Safety Set")
    assert (found.headings, found.not_found) == (3, ["2.2 Lost Section"])
    assert text.anchor_problems(found.text) == []


def test_a_heading_inside_a_paragraph_starts_a_paragraph():
    found = text.of_pages(["1. POPULATIONS .... 2\n1.1. Safety Set .... 2\n",
                           "1. Populations\n1.1.Safety\nSet\nEveryone dosed.\n\nNext.\n"])
    assert found.text.split("\n\n", 1)[1] == (
        "## 1 Populations\n\n[2/p1] 1. Populations\n\n## 1.1 Safety Set\n\n"
        "[2/p2] 1.1.Safety\nSet\nEveryone dosed.\n\n[2/p3] Next.\n")
    assert found.not_found == []


def test_a_numbered_list_is_no_heading_without_a_table_of_contents():
    found = text.of_pages(["1. Moderate worsening\n\n2. Marked worsening\n\n3. Death\n"])
    assert found.headings == 0 and "## " not in found.text


def test_given_text_is_anchored_kept_or_refused(tmp_path):
    path = tmp_path / "sap.md"
    path.write_text(chr(0xFEFF) + "# Plan\r\n\r\nOne.\r\n\r\nTwo " + chr(0x2265) + " 1.\r\n",
                    encoding="utf-8", newline="")
    assert text.read(path).text == "# Plan\n\n[1/p1] One.\n\n[1/p2] Two >= 1.\n"
    path.write_text("## 4.1 Title\n\n[4.1/p1] One.\n\n[4.1/p2] Two.\n", encoding="utf-8")
    kept = text.read(path)
    assert kept.text == path.read_text(encoding="utf-8")
    assert (kept.headings, kept.paragraphs) == (1, 2)
    path.write_text(f"[4.1/p1] One.\n\nTwo {SECRET}.\n", encoding="utf-8")
    with pytest.raises(tables.Refused, match="line 3: a paragraph without an anchor"):
        text.read(path)
    path.write_bytes(b"caf\xe9 " + SECRET.encode())
    with pytest.raises(tables.Refused, match="UTF-8"):
        text.read(path)
    path.write_text(" \n\n", encoding="utf-8")
    with pytest.raises(tables.Refused, match="no text"):
        text.read(path)


@needs_poppler
def test_a_pdf_keeps_its_signs(tmp_path):
    path = made.write_pdf(tmp_path / "sap.pdf", [
        [f"Age {chr(0x2265)} 65 and x {chr(0x2260)} 0", f"{chr(0x3B1)} = 0.05"], [],
        ["Dose 5 " + chr(0xB1) + " 1 mg\non two lines"]])
    found = text.read(path)
    assert found.text == ("[1/p1] Age >= 65 and x != 0\n\n[1/p2] alpha = 0.05\n\n"
                          "[3/p1] Dose 5 +/- 1 mg\non two lines\n")
    assert (found.pages, found.empty_pages, found.replaced) == (3, [2], 4)


@needs_poppler
def test_a_pdf_without_text_and_a_damaged_one_are_refused(tmp_path):
    with pytest.raises(tables.Refused, match="no text: a scanned document"):
        text.read(made.write_pdf(tmp_path / "sap.pdf", [[], []]))
    path = tmp_path / "protocol.pdf"
    path.write_bytes(b"%PDF-1.4\n" + SECRET.encode())
    with pytest.raises(tables.Refused, match="not read as a PDF") as caught:
        text.read(path)
    assert SECRET not in str(caught.value)


def test_a_word_file_is_refused_with_what_to_do(tmp_path):
    path = tmp_path / "sap.docx"
    path.write_bytes(b"PK")
    with pytest.raises(tables.Refused, match="save it as PDF"):
        text.read(path)
