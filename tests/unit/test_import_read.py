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


def test_a_last_row_that_ends_in_blank_texts_is_read(tmp_path):
    """pandas takes every blank word of the last record for fill, also those of a last row
    of 80 bytes or less, and loses the row (review of import-1, F1)."""
    path = tmp_path / "tv.xpt"
    for rows in (*range(1, 21), 40):
        write_xpt(path, "TV", [
            ("STUDYID", "char", "", [SECRET] * rows), ("DOMAIN", "char", "", ["TV"] * rows),
            ("VISITNUM", "num", "", [float(n + 1) for n in range(rows)]),
            ("ARMCD", "char", "", ["", "ABCDEFGH"][:rows] + [""] * (rows - 2)),
            ("TVSTRL", "char", "", ["S" * 16] * rows),
            ("TVENRL", "char", "", ["E" * 16][:rows] + [""] * (rows - 1))])
        read = tables.read(path).data
        assert read.column("VISITNUM").to_pylist() == [n + 1 for n in range(rows)], rows


def test_a_blank_row_that_no_fill_can_be_is_read(tmp_path):
    """Blanks fill a record, so at most 79 of them: a blank row of 80 bytes is a row."""
    path = tmp_path / "xx.xpt"
    write_xpt(path, "XX", [("A", "char", "", ["y" * 80, ""])])
    assert tables.read(path).data.num_rows == 2


def test_a_transport_file_without_rows_reads_as_none(tmp_path):
    path = tmp_path / "ce.xpt"
    write_xpt(path, "CE", [("DOMAIN", "char", "", []), ("CESEQ", "num", "", [])])
    read = tables.read(path).data
    assert read.num_rows == 0 and read.column_names == ["DOMAIN", "CESEQ"]


def test_a_transport_file_in_utf_8_is_said_to_be_one(tmp_path):
    """Version 5 names no encoding, and Latin-1 is what is read (ADR-052, decision 2)."""
    path = tmp_path / "lb.xpt"
    units = ["5 " + chr(0xB5) + "g", "caf" + chr(0xE9), "plain", "1 " + chr(0xB1) + " 2"]

    def written(encoding):
        write_xpt(path, "LB", [("LBORRESU", "char", "", [
            unit.encode(encoding).decode("latin-1") for unit in units])])
        return tables.read(path)
    assert (written("utf-8").utf8, written("latin-1").utf8) == (3, 0)


def test_the_characters_of_another_encoding_are_counted(tmp_path):
    path = tmp_path / "ae.xpt"
    write_xpt(path, "AE", [("AETERM", "char", "", [
        "patient" + chr(0x92) + "s", "patient" + chr(0x92) + "s", "a" + chr(0x93), "plain"])])
    assert tables.read(path).unprinted == 2  # in distinct texts


@pytest.mark.parametrize("seconds", (86400.0, 90000.0, -60.0))
def test_a_time_beyond_its_day_names_the_variable(tmp_path, seconds):
    """It would read as another time: 90000 seconds as 01:00."""
    path = tmp_path / "pc.xpt"
    write_xpt(path, "PC", [("PCTM", "num", "TIME", [3600.0, seconds])])
    assert "PCTM" in refused(path)


def test_the_rows_of_a_sas7bdat_file_are_held_to_its_header(tmp_path, monkeypatch):
    """No library in the lock writes the format: the reader of pandas is a stand-in."""
    import pandas as pd
    from pandas.io.sas import sas7bdat

    class Reader:
        row_count, columns = 5, []

        def __init__(self, *_, **__):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def read(self):
            return pd.DataFrame({"A": [1.0] * 4})
    monkeypatch.setattr(sas7bdat, "SAS7BDATReader", Reader)
    path = tmp_path / "ex.sas7bdat"
    path.write_bytes(b"x")
    assert "states 5 rows and 4 were read" in refused(path)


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


def one_value(tmp_path, kind, value, target=None):
    path = tmp_path / "xx.json"
    path.write_text(json.dumps({
        "datasetJSONVersion": "1.1.0", "records": 1, "rows": [[value]], "columns": [
            {"name": "XVAR", "dataType": kind,
             **({"targetDataType": target} if target else {})}]}).replace('"1e999"', "1e999"),
        encoding="utf-8")
    return path


@pytest.mark.parametrize(("kind", "value"), [
    ("float", "1e999"), ("decimal", "NaN"), ("decimal", "inf"), ("decimal", "1_000"),
    ("integer", 9007199254740993), ("float", 10 ** 400)])
def test_a_number_that_would_change_is_refused(tmp_path, kind, value):
    assert "XVAR" in refused(one_value(tmp_path, kind, value))


@pytest.mark.parametrize(("kind", "value"), [
    ("time", "01:02:03+02:00"), ("datetime", "2024-02-29T01:02:03Z"),
    ("datetime", "2024-02-29T01:02:03.1234567")])
def test_a_time_that_would_change_is_refused(tmp_path, kind, value):
    assert "XVAR" in refused(one_value(tmp_path, kind, value, "integer"))


@pytest.mark.parametrize(("kind", "value", "read"), [
    ("integer", 3.5, 3.5), ("integer", -9007199254740992, -9007199254740992.0),
    ("decimal", "-1.50", -1.5), ("decimal", "1E-3", 0.001), ("decimal", ".5", 0.5)])
def test_a_number_that_is_read_as_it_is(tmp_path, kind, value, read):
    assert tables.read(one_value(tmp_path, kind, value)).data.column(0).to_pylist() == [read]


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


def test_what_is_left_out_is_named_with_its_pages():
    found = text.of_pages(pages_with_furniture())
    assert found.left_out == [(f"ACME {SECRET} plan", [2, 3, 4, 5, 6]),
                              ("Visit 3", [2, 3, 4, 5, 6]),
                              ("Page <page> of 6", [2, 3, 4, 5, 6])]


@pytest.mark.parametrize("words", ("Table {n}", "Visit {n}", "Visit {n} of 6", "Week {n}",
                                   "{n} subjects of 6", "Listing 16.2.{n}"))
def test_a_number_that_rises_with_the_pages_is_no_page_number_by_itself(words):
    """One table or one visit a page: its number counts the pages too (review, F3)."""
    pages = [f"{words.format(n=n + 2)}\n\nCell {n * n}\n" for n in range(1, 7)]
    found = text.of_pages(pages)
    assert found.repeated == 0 and found.left_out == []
    assert all(f"] {words.format(n=n + 2)}\n" in found.text for n in range(1, 7))


@pytest.mark.parametrize("words", ("{n}", "- {n} -", "Page {n}", "page {n} of 9",
                                   "ACME plan, final   Page {n} of 9", "{n} of 9", "{n}/9",
                                   "ACME (C) 2024 Document p. {n}"))
def test_the_forms_of_a_page_number(words):
    pages = [f"Cell {n * n}\n\n{words.format(n=n + 2)}\n" for n in range(1, 7)]
    assert text.of_pages(pages).repeated == 5


def test_a_value_that_equals_the_number_of_its_page_stays():
    """The cells of a table are paragraphs of their own: one of them can hold the number of
    the page (review pass 2, F19). The page number is the one at the foot, as elsewhere."""
    pages = ["".join(f"Words {n * 10 + k} of the body.\n\n" for k in range(n % 3 + 4))
             + f"{n}\n" for n in range(1, 9)]
    pages[2] = "1\n\n2\n\n3\n\n4\n\nVisits.\n\n3\n"
    pages[4] = "Dose levels (mg)\n\n5\n\n10\n\n20\n\n5\n"
    pages[6] = "Count\n\n7\n\nThis page has no number.\n"
    found = text.of_pages(pages)
    for kept in ("[5/p2] 5\n", "[5/p3] 10\n", "[3/p3] 3\n", "[7/p2] 7\n"):
        assert kept in found.text, kept
    assert found.left_out == [("<page>", [2, 3, 4, 5, 6, 8])] and found.repeated == 6


def test_a_place_on_few_pages_is_no_place_of_the_page_number():
    """Three pages of twenty have so little text that the number at their foot stands third
    from the top too: a value there on another page is no page number."""
    pages = ["".join(f"Words {n * 10 + k} of the body.\n\n"
                     for k in range(2 if n in (4, 8, 12) else 6)) + f"{n}\n"
             for n in range(1, 21)]
    pages[13] = "Dose levels\n\nmg\n\n14\n\n20\n\n40\n\nEnd of the page.\n"
    assert "[14/p3] 14\n" in text.of_pages(pages).text


def test_a_constant_header_goes_once_a_page():
    pages = [f"ACME plan\n\nBody {n * n}.\n\nFoot\n" for n in range(1, 7)]
    pages[3] = "ACME plan\n\nWritten for the\n\nACME plan\n\nBody.\n\nFoot\n"
    found = text.of_pages(pages)
    assert "[4/p3] ACME plan\n" in found.text
    assert found.left_out == [("ACME plan", [2, 3, 4, 5, 6]), ("Foot", [2, 3, 4, 5, 6])]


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


def test_a_synopsis_that_lists_the_sections_does_not_take_their_headings():
    """The page of the entry tells the section from every other place with its number and
    title (review, F5)."""
    contents = ("1. Objectives ........ 3\n2. Endpoints ........ 3\n"
                "3. Analysis ........ 4\n")
    synopsis = "Synopsis\n\n1. Objectives\n\n2. Endpoints\n\n3. Analysis\n"
    pages = [contents, synopsis, "1. Objectives\n\nTo show.\n\n2. Endpoints\n\nDeath.\n",
             "3. Analysis\n\nBy arm.\n"]
    for front in ([], ["Title page\n"], ["Title page\n", "Signatures\n"]):
        found = text.of_pages([*front, *pages])
        lines = found.text.split("\n")
        placed = {line[3:]: int(lines[place + 2][1:].split("/")[0])
                  for place, line in enumerate(lines) if line.startswith("## ")}
        shift = len(front)
        assert placed == {"1 Objectives": 3 + shift, "2 Endpoints": 3 + shift,
                          "3 Analysis": 4 + shift}, front
        assert found.not_found == []


def test_a_title_far_from_the_page_of_its_entry_gets_no_heading():
    """The section itself is worded otherwise, and the synopsis alone has the title."""
    contents = "1. Objectives ........ 6\n2. Endpoints ........ 7\n3. Analysis ........ 8\n"
    found = text.of_pages([contents, "1. Objectives\n\nSynopsis.\n", "A.\n", "B.\n", "C.\n",
                           "1. Aims\n", "2. Endpoints\n", "3. Analysis\n"])
    assert [line for line in found.text.split("\n") if line.startswith("## ")] == [
        "## 2 Endpoints", "## 3 Analysis"]
    assert found.not_found == ["1 Objectives"]


def headings_of(found) -> list[str]:
    return [line[3:] for line in found.text.split("\n") if line.startswith("## ")]


def test_a_title_on_the_page_before_that_of_its_entry_gets_no_heading():
    """The synopsis stands right before the section, which is worded otherwise (review pass
    2, F20)."""
    found = text.of_pages([
        "1. Objectives ........ 3\n2. Endpoints ........ 3\n3. Analysis ........ 4\n",
        "Synopsis\n\n1. Objectives\n\nTo show.\n",
        "1. Objectives and purpose\n\nTo show.\n\n2. Endpoints\n\nDeath.\n",
        "3. Analysis\n\nBy arm.\n"])
    assert headings_of(found) == ["2 Endpoints", "3 Analysis"]
    assert found.not_found == ["1 Objectives"]


def test_pages_that_the_contents_do_not_settle_give_no_heading():
    """A title page, the contents, a synopsis on page 3 and the sections on page 4: the
    printed page 3 can be either."""
    found = text.of_pages([
        "Title\n", "1. Objectives ........ 3\n2. Endpoints ........ 3\n",
        "1. Objectives\n\n2. Endpoints\n", "1. Objectives\n\nTo show.\n\n2. Endpoints\n"])
    assert headings_of(found) == [] and found.not_found == ["1 Objectives", "2 Endpoints"]


def test_the_headings_follow_the_order_of_the_contents():
    found = text.of_pages([
        "1. Objectives ........ 2\n2. Endpoints ........ 2\n",
        "See also\n\n2. Endpoints\n\n1. Objectives\n\nTo show.\n\n2. Endpoints\n\nDeath.\n"])
    lines = found.text.split("\n")
    assert headings_of(found) == ["1 Objectives", "2 Endpoints"]
    assert lines[lines.index("## 2 Endpoints") + 2] == "[2/p5] 2. Endpoints"


def test_a_text_without_pages_has_the_headings_that_stand_once():
    """A text file has no page breaks, so the pages of its contents say nothing (review pass
    2, F21)."""
    contents = "1. Objectives ........ 3\n2. Endpoints ........ 7\n3. Analysis ........ 12\n"
    body = "1. Objectives\n\nTo show.\n\n2. Endpoints\n\nDeath.\n\n3. Analysis\n\nBy arm.\n"
    found = text.of_pages([f"{contents}\n{body}"])
    assert headings_of(found) == ["1 Objectives", "2 Endpoints", "3 Analysis"]
    assert found.not_found == []
    found = text.of_pages([f"{contents}\nSynopsis\n\n1. Objectives\n\n{body}"])
    assert headings_of(found) == ["2 Endpoints", "3 Analysis"]
    assert found.not_found == ["1 Objectives"]


def test_no_numbered_entry_of_the_contents_goes_unsaid():
    """A title over five lines, one that fills its line, a page in roman numbers, and the
    numbers of a second part (review pass 2, F22)."""
    long = "Analysis of the\nprimary endpoint\nof the first part\nin the full\nanalysis set"
    contents = (f"1. {long} ........ 3\n2. A title that fills its line\n................ 3\n"
                "3. Preface ........ iv\n4. Summary ........ IV\n5. Scope ........ 12-3\n"
                "6. Tables ........ A-1\n")
    part = "1. Another part ........ 3\n"
    found = text.of_pages([contents, part, f"1. {long}\n\nBy arm.\n\n"
                           "2. A title that fills its line\n\nText.\n"])
    assert headings_of(found) == [f"1 {' '.join(long.split())}", "2 A title that fills its line"]
    assert sorted(found.not_found) == ["1 Another part", "3 Preface", "4 Summary", "5 Scope",
                                       "6 Tables"]
    assert found.entries == 7


def test_an_entry_with_its_own_number_goes_before_a_number_that_stood_alone():
    """The number of the page above an entry without one reads as its number."""
    found = text.of_pages(["12\n\nAppendix ........ 2\n\n12. Listings ........ 2\n",
                           "12. Listings\n\nBy subject.\n"])
    assert headings_of(found) == ["12 Listings"] and found.not_found == ["12 Appendix"]


def test_a_title_twice_on_the_page_of_its_entry_gets_no_heading():
    found = text.of_pages(["1. Objectives ........ 2\n",
                           "1. Objectives\n\n2. Go home\n\n1. Objectives\n\nTo show.\n"])
    assert found.headings == 0 and found.not_found == ["1 Objectives"]


def test_an_entry_of_the_contents_on_two_lines():
    contents = "1. Analysis of the primary\nendpoint ........ 2\n2. Lost\nand gone ........ 2\n"
    found = text.of_pages([contents, "1. Analysis of the primary\nendpoint\n\nBy arm.\n"])
    assert "## 1 Analysis of the primary endpoint\n" in found.text
    assert found.not_found == ["2 Lost and gone"]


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


def test_markdown_with_the_text_right_under_its_heading(tmp_path):
    path = tmp_path / "sap.md"
    path.write_text("# Safety\nOne.\n\n## Dose\nTwo\nlines.\n# Next\n\nThree.\n", encoding="ascii")
    found = text.read(path)
    assert found.text == ("# Safety\n\n[1/p1] One.\n\n## Dose\n\n[1/p2] Two\nlines.\n\n"
                          "# Next\n\n[1/p3] Three.\n")
    assert (found.headings, found.paragraphs) == (3, 3)
    path.write_text("## 4.1 Safety\n[4.1/p1] One.\n\n[4.1/p2] Two.\n", encoding="ascii")
    assert text.read(path).text == path.read_text(encoding="ascii")
    path.write_text("## 4.1 Safety\nLost.\n\n[4.1/p2] Two.\n", encoding="ascii")
    with pytest.raises(tables.Refused, match="line 2: a paragraph without an anchor"):
        text.read(path)


def test_a_number_sign_in_plain_text_is_no_heading(tmp_path):
    path = tmp_path / "sap.txt"
    path.write_text("# subjects dosed is counted once.\n\nNext.\n", encoding="ascii")
    assert text.read(path).text.startswith("[1/p1] # subjects dosed is counted once.\n")


def test_the_greek_letter_mu_before_a_unit():
    mu = chr(0x3BC)
    assert text.to_ascii(f"5 {mu}g, 2 {mu}mol/L, {mu}L; {mu} = 0 and {mu}max")[0] == (
        "5 ug, 2 umol/L, uL; mu = 0 and mumax")


def test_a_word_file_is_refused_with_what_to_do(tmp_path):
    path = tmp_path / "sap.docx"
    path.write_bytes(b"PK")
    with pytest.raises(tables.Refused, match="save it as PDF"):
        text.read(path)
