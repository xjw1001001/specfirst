"""evidence/csr_hylaw_spike.py reads CSR Table 14-6.06 from its page, never from typed values.

Rule 4 of PLAN.md section 2.1: the spike once held the 51 printed values of the
table typed in (review of base-0, finding 11). It now parses page 138 of the
pinned CSR.pdf from the fetch cache, and the parse is fail-closed: it refuses
a page whose layout is not the one it expects or whose numbers it does not use
exactly once.

No CSR text or value is a fixture here (rule 4). The page below is made up:
its labels, headings, notes and numbers. It takes from the CSR's page only its
geometry (where each text starts on its line) and the words the parse needs:
the table's number, the form `<label> (N=<n>)`, the rows n, Normal and High
(Normal and High also head the sub-columns) and the line NOTES:. The one test
on the CSR's own page reads it from the fetch cache and checks counts only.
"""

from __future__ import annotations

import ast
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tokenize
from decimal import ROUND_HALF_UP, Decimal

import polars as pl
import pytest
from evidence_cases import E26_EXPECTED

from specfirst import paths, sources


@pytest.fixture(scope="module")
def spike(root):
    path = root / "evidence" / "csr_hylaw_spike.py"
    spec = importlib.util.spec_from_file_location("csr_hylaw_spike", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---- a made-up page in the layout of the CSR's page --------------------------------

# Where each text starts on its line: the CSR page's geometry (positions only).
ARM_AT = (38, 59, 82)
RULE_AT = (35, 57, 80)
RULE = "_" * 19
CELL_AT = (35, 46, 57, 69, 80, 93)  # arm 1 normal, arm 1 high, arm 2 normal, ...
P_AT = 104
LABEL_AT, ROW_AT = 3, 28

ARMS = (("Arm One", 30), ("Arm Two", 31), ("Arm Three", 29))
# Per block, per arm: (n, normal, high) at normal baseline, then at high baseline.
BLOCKS = (
    ("Analyte A 2 x ULN", None,
     (((28, 25, 3), (2, 1, 1)), ((30, 30, 0), (1, 0, 1)), ((27, 24, 3), (2, 2, 0))), "0.512"),
    ("Analyte B 2 x ULN and Analyte A 2 x ULN", "Analyte B 2 x ULN and",
     (((30, 29, 1), (0, 0, 0)), ((31, 31, 0), (0, 0, 0)), ((29, 28, 1), (0, 0, 0))), "0.744"),
)
ARM_LINE, RULE_LINE, P_LINE, HEAD_1, HEAD_2 = 5, 6, 7, 8, 9


def place(*texts: tuple[int, str]) -> str:
    line = ""
    for at, text in texts:
        assert len(line) <= at, (line, at, text)
        line = line.ljust(at) + text
    return line


def percent(count: int, n: int) -> str:
    return str((Decimal(100 * count) / Decimal(n)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def cell(count: int, n: int) -> str:
    """A count with its percent, or a bare 0, as the CSR prints them."""
    return "0" if count == 0 else f"{count}({percent(count, n):>3}%)"


def body_rows(label: str, wrapped: str | None, arms: tuple, p: str) -> list[list[tuple[int, str]]]:
    first = label[len(wrapped) + 1:] if wrapped else label
    n_row = [(LABEL_AT, first), (ROW_AT, "n")]
    normal, high = [(ROW_AT, "Normal")], [(ROW_AT, "High")]
    columns = [arms[arm][baseline] for arm in range(3) for baseline in range(2)]
    for at, (n, low_count, high_count) in zip(CELL_AT, columns, strict=True):
        n_row.append((at, str(n)))
        normal.append((at, cell(low_count, n)))
        high.append((at, cell(high_count, n)))
    n_row.append((P_AT, p))
    return ([[(LABEL_AT, wrapped)]] if wrapped else []) + [n_row, normal, high]


def page_lines(blocks=BLOCKS, arms=ARMS) -> list[list[tuple[int, str]]]:
    lines = [
        [(0, "Study: MADE-UP"), (92, "Sheet 1")],
        [(0, "Set: made up")],
        [(48, "Table 14-6.06")],
        [(33, "Made-up Status Changes")],
        [],
        [(at, f"{label} (N={n})") for at, (label, n) in zip(ARM_AT, arms, strict=False)],
        [(at, RULE) for at in RULE_AT[:len(arms)]],
        [(106, "P")],
        [(28, "Move"), (34, "Normal on"), (47, "High on"), (57, "Normal on"), (70, "High on"),
         (80, "Normal on"), (94, "High on"), (104, "val")],
        [(29, "(a)"), (35, "status"), (46, "status"), (58, "status"), (69, "status"),
         (81, "status"), (93, "status"), (105, "(b)")],
        [], [],
    ]
    for number, (label, wrapped, counts, p) in enumerate(blocks):
        if number:
            lines.append([])
        lines += body_rows(label, wrapped, counts, p)
    lines += [[], [], [], [], [(0, "NOTES: Made up.")], [(0, "(a) A made-up note.")],
              [(0, "From: made-up")], []]
    return lines


def render(lines) -> str:
    return "\n".join(place(*line) for line in lines)


PAGE = render(page_lines())


def body_line(lines, label_or_row: str, block: int = 0) -> list[tuple[int, str]]:
    """The line of a block whose label or row label is `label_or_row`."""
    seen = -1
    for line in lines:
        if any(text == "n" for _, text in line):
            seen += 1
        if seen == block and any(text == label_or_row for _, text in line):
            return line
    raise AssertionError(label_or_row)


def item_at(line, at: int) -> int:
    return next(number for number, item in enumerate(line) if item[0] == at)


# ---- the parse ------------------------------------------------------------------------


def test_the_parse_reads_every_value_of_the_made_up_page(spike):
    page = spike.read_page(PAGE)
    assert page["arms"] == list(ARMS)
    assert [block["label"] for block in page["blocks"]] == [b[0] for b in BLOCKS]
    for block, (_, _, counts, p) in zip(page["blocks"], BLOCKS, strict=True):
        assert block["counts"] == list(counts)
        assert block["p"] == p
        assert block["pct"] == [tuple(tuple(None if c == 0 else percent(c, n) for c in (low, high))
                                      for n, low, high in arm) for arm in counts]


def test_the_count_of_printed_cells_is_counts_percents_and_p_values(spike):
    page = spike.read_page(PAGE)
    printed = sum(c > 0 for _, _, counts, _ in BLOCKS for arm in counts
                  for _, low, high in arm for c in (low, high))
    assert spike.printed_cells(page) == 2 * 18 + printed + 2


def refused(spike, text: str, *said: str) -> str:
    with pytest.raises(spike.PageError) as caught:
        spike.read_page(text)
    message = str(caught.value)
    for part in said:
        assert part in message, message
    return message


def test_a_missing_number_is_refused(spike):
    lines = page_lines()
    row = body_line(lines, "Normal")
    del row[item_at(row, CELL_AT[3])]
    refused(spike, render(lines), "row 'Normal'", "arm 2", "high at baseline", "no cell")


def test_an_extra_number_in_the_p_value_column_is_refused(spike):
    lines = page_lines()
    body_line(lines, "High", block=1).append((P_AT, "0.250"))
    refused(spike, render(lines), "block 2", "row 'High'", "p-value")


def test_an_extra_number_between_two_arms_is_refused(spike):
    lines = page_lines()
    row = body_line(lines, "Normal")
    row.insert(next(n for n, item in enumerate(row) if item[0] > 54), (55, "7"))
    refused(spike, render(lines), "row 'Normal'", "'#'", "no column")


def test_an_extra_number_in_a_label_is_refused(spike):
    lines = page_lines()
    row = body_line(lines, "High")
    row[0] = (ROW_AT, "High 5")
    refused(spike, render(lines), "'High #'")


def test_a_shifted_column_is_refused(spike):
    """Block 2: arm 1's column of subjects high at baseline moved right, between two arms."""
    lines = page_lines()
    for label in ("Analyte A 2 x ULN", "Normal", "High"):
        row = body_line(lines, label, block=1)
        number = item_at(row, CELL_AT[1])
        row[number] = (CELL_AT[1] + 9, row[number][1])
    refused(spike, render(lines), "block 2", "row 'n'", "no column")


def test_cells_packed_off_their_columns_are_refused(spike):
    """pdftotext may join a row's cells by one blank and move them off their columns."""
    lines = page_lines()
    row = body_line(lines, "Normal")
    at, packed = CELL_AT[0], []
    for _, text in row[1:]:
        packed.append((at, text))
        at += len(text) + 1
    row[1:] = packed
    refused(spike, render(lines), "row 'Normal'", "two columns")


def test_swapped_sub_column_headers_are_refused(spike):
    lines = page_lines()
    lines[HEAD_1][1:3] = [(34, "High on"), (45, "Normal on")]
    refused(spike, render(lines), "arm 1", "'Normal'", "'High'")


def test_rows_out_of_order_are_refused(spike):
    lines = page_lines()
    normal, high = body_line(lines, "Normal"), body_line(lines, "High")
    a, b = lines.index(normal), lines.index(high)
    lines[a], lines[b] = high, normal
    refused(spike, render(lines), "expected the row 'Normal'", "found 'High'")


def test_a_count_that_is_not_the_sum_of_its_rows_is_refused(spike):
    blocks = list(BLOCKS)
    label, wrapped, counts, p = blocks[0]
    blocks[0] = (label, wrapped, (((29, 25, 3), (2, 1, 1)), *counts[1:]), p)
    refused(spike, render(page_lines(blocks=tuple(blocks))), "arm 1", "normal at baseline",
            "not the sum")


def test_two_arms_are_refused(spike):
    lines = page_lines()
    lines[ARM_LINE] = lines[ARM_LINE][:2]
    refused(spike, render(lines), "2 groups", "expected 3")


def test_a_third_block_is_refused(spike):
    blocks = (*BLOCKS, ("Analyte C 2 x ULN", None, BLOCKS[0][2], "0.100"))
    refused(spike, render(page_lines(blocks=blocks)), "3 blocks", "expected 2")


def test_a_page_without_its_notes_is_refused(spike):
    refused(spike, PAGE.replace("NOTES: Made up.", "Made up."), "NOTES:")


def test_another_table_is_refused(spike):
    refused(spike, PAGE.replace("Table 14-6.06", "Table 14-6.05"), "Table 14-6.06")


# Each further refusal of the parse, planted once (rule R5): (edit of the page's
# lines, words the refusal must say).


def _no_arm_line(lines):
    lines[ARM_LINE] = [(at, text.replace("(N=", "[N=")) for at, text in lines[ARM_LINE]]


def _text_beside_the_arms(lines):
    lines[ARM_LINE].insert(0, (0, "x"))


def _two_rules(lines):
    lines[RULE_LINE] = lines[RULE_LINE][:2]


def _an_arm_off_its_rule(lines):
    lines[RULE_LINE][2] = (102, RULE)


def _a_header_word_under_no_arm(lines):
    lines[HEAD_2].insert(3, (55, "x"))


def _one_sub_column_header(lines):
    lines[HEAD_1][1:3] = [(34, "Normal on High on")]


def _no_p_value_header(lines):
    lines[P_LINE] = [(28, "x")]
    lines[HEAD_1].pop()
    lines[HEAD_2].pop()


def _an_arm_without_headers(lines):
    lines[HEAD_1][3:5] = []
    lines[HEAD_2][3:5] = []


def _overlapping_columns(lines):
    lines[P_LINE] = [(100, "val"), (106, "P")]
    lines[HEAD_1].pop()


def _text_that_is_no_cell(lines):
    row = body_line(lines, "Normal")
    row.insert(item_at(row, CELL_AT[3]), (66, "x"))


def _two_cells_in_one_column(lines):
    row = body_line(lines, "Analyte A 2 x ULN")
    row.insert(item_at(row, P_AT), (97, "5"))


def _a_line_without_cells_in_a_block(lines):
    lines.insert(lines.index(body_line(lines, "High")), [(LABEL_AT, "Extra")])


def _a_block_without_its_row_n(lines):
    row = body_line(lines, "Analyte A 2 x ULN")
    row[1] = (ROW_AT, "m")


def _a_block_without_a_label(lines):
    del body_line(lines, "Analyte A 2 x ULN")[0]


def _no_p_value_on_row_n(lines):
    row = body_line(lines, "Analyte A 2 x ULN")
    del row[item_at(row, P_AT)]


def _a_count_for_the_p_value(lines):
    row = body_line(lines, "Analyte A 2 x ULN")
    row[item_at(row, P_AT)] = (P_AT, "5")


def _a_percent_on_row_n(lines):
    row = body_line(lines, "Analyte A 2 x ULN")
    row[item_at(row, CELL_AT[0])] = (CELL_AT[0], "28( 93%)")


def _a_decimal_count(lines):
    row = body_line(lines, "Normal")
    row[item_at(row, CELL_AT[1])] = (CELL_AT[1], "1.5")


def _a_body_that_ends_inside_a_block(lines):
    lines.remove(body_line(lines, "High", block=1))


def _a_label_line_after_the_last_block(lines):
    lines.insert(lines.index(body_line(lines, "High", block=1)) + 1, [(LABEL_AT, "Trailing")])


@pytest.mark.parametrize(("edit", "said"), [
    (_no_arm_line, ["no line with the arms"]),
    (_text_beside_the_arms, ["3 groups", "nothing else"]),
    (_two_rules, ["2 rules"]),
    (_an_arm_off_its_rule, ["arm 3 does not stand over its rule"]),
    (_a_header_word_under_no_arm, ["'*'", "character 55", "under no arm"]),
    (_one_sub_column_header, ["arm 1 has 1 sub-column headers"]),
    (_no_p_value_header, ["no header of the p-value column"]),
    (_an_arm_without_headers, ["arm 2 has no sub-column headers"]),
    (_overlapping_columns, ["two columns of the header overlap"]),
    (_text_that_is_no_cell, ["text that is no cell", "'*'"]),
    (_two_cells_in_one_column, ["two cells in the column of arm 3, high at baseline"]),
    (_a_line_without_cells_in_a_block, ["row 'High'", "a line without cells"]),
    (_a_block_without_its_row_n, ["expected the row 'n'", "'* * # * * *'"]),
    (_a_block_without_a_label, ["block 1", "no parameter label"]),
    (_no_p_value_on_row_n, ["block 1", "no p-value"]),
    (_a_count_for_the_p_value, ["block 1", "no p-value"]),
    (_a_percent_on_row_n, ["row 'n'", "arm 1, normal at baseline", "not a count"]),
    (_a_decimal_count, ["row 'Normal'", "arm 1, high at baseline", "not a count"]),
    (_a_body_that_ends_inside_a_block, ["ends inside a block"]),
    (_a_label_line_after_the_last_block, ["ends inside a block"]),
], ids=lambda value: value.__name__.strip("_") if callable(value) else None)
def test_each_refusal_has_its_plant(spike, edit, said):
    lines = page_lines()
    assert spike.read_page(render(lines))
    edit(lines)
    refused(spike, render(lines), *said)


def test_a_refusal_quotes_no_page_text(spike):
    """Words of the page other than the layout's own, and its numbers, never reach a
    refusal: it may reach a gate log, which is committed (rule 4)."""
    lines = page_lines()
    lines[ARM_LINE].insert(0, (0, "Secret 17"))
    message = refused(spike, render(lines), "nothing else")
    assert "Secret" not in message and "17" not in message and "Arm" not in message
    assert "(*=##)" in message


# ---- completeness: the numbers of the body counted again ------------------------------


def _lose_a_percent(page):
    block = page["blocks"][0]
    first = block["pct"][0]
    block["pct"][0] = ((None, first[0][1]), first[1])


def _change_a_count(page):
    block = page["blocks"][1]
    (n, low, high), other = block["counts"][2]
    block["counts"][2] = ((n, low + 1, high), other)


def _change_a_p_value(page):
    page["blocks"][1]["p"] = "0.999"


def _add_a_number_to_a_label(page):
    page["blocks"][0]["label"] += " 7"


@pytest.mark.parametrize("change", [_lose_a_percent, _change_a_count, _change_a_p_value,
                                    _add_a_number_to_a_label],
                         ids=lambda change: change.__name__.strip("_"))
def test_completeness_finds_a_number_lost_added_or_read_wrong(spike, change):
    page = spike.read_page(PAGE)
    assert spike.completeness(PAGE, page) == []
    change(page)
    problems = spike.completeness(PAGE, page)
    assert problems
    assert not any(str(number) in " ".join(problems) for number in ("0.999", "25", "26"))


def test_completeness_counts_the_numbers_of_the_labels_too(spike):
    page = spike.read_page(PAGE)
    page["blocks"][1]["label"] = page["blocks"][1]["label"].replace("2", "")
    assert spike.completeness(PAGE, page)


# ---- the page's labels against the ADaM -------------------------------------------------


def adam(params: dict[str, str], arms: list[tuple[float, str, int]]) -> pl.DataFrame:
    rows = []
    subject = 0
    for trtan, trta, n in arms:
        for _ in range(n):
            subject += 1
            for paramcd, param in params.items():
                rows.append({"USUBJID": f"S{subject:03d}", "TRTAN": trtan, "TRTA": trta,
                             "PARAMCD": paramcd, "PARAM": param})
    return pl.DataFrame(rows)


MADE_UP_PARAMS = {"PB": "Analyte B 2 x ULN and Analyte A 2 x ULN", "PA": "Analyte A 2 x ULN"}
MADE_UP_ARMS = [(10.0, "Arm Two Group", 31), (0.0, "Arm One Group", 30),
                (20.0, "Arm Three Group", 29)]


def test_blocks_take_the_parameter_whose_label_they_print(spike):
    data = adam(MADE_UP_PARAMS, MADE_UP_ARMS)
    assert spike.parameters_of(data, spike.read_page(PAGE)) == ["PA", "PB"]


def test_a_block_label_no_parameter_has_is_refused(spike):
    data = adam({"PA": "Analyte A 2 x ULN", "PB": "Something else"}, MADE_UP_ARMS)
    with pytest.raises(spike.PageError, match="block 2.*0 parameters"):
        spike.parameters_of(data, spike.read_page(PAGE))


def test_arms_follow_trtan_and_hold_the_page_label_and_n(spike):
    data = adam(MADE_UP_PARAMS, MADE_UP_ARMS)
    assert spike.arms_of(data, spike.read_page(PAGE)) == [
        "Arm One Group", "Arm Two Group", "Arm Three Group"]


def test_arms_whose_labels_are_swapped_are_refused_when_their_n_are_equal(spike):
    page = spike.read_page(render(page_lines(arms=(("Arm One", 30), ("Arm Three", 29),
                                                   ("Arm Two", 29)))))
    data = adam(MADE_UP_PARAMS, [(0.0, "Arm One Group", 30), (10.0, "Arm Two Group", 29),
                                 (20.0, "Arm Three Group", 29)])
    with pytest.raises(spike.PageError, match="column 2 .*does not name"):
        spike.arms_of(data, page)


def test_an_arm_whose_subjects_are_not_the_page_n_is_refused(spike):
    data = adam(MADE_UP_PARAMS, [(0.0, "Arm One Group", 30), (10.0, "Arm Two Group", 30),
                                 (20.0, "Arm Three Group", 29)])
    with pytest.raises(spike.PageError, match="column 2 .*page's N"):
        spike.arms_of(data, spike.read_page(PAGE))


def test_data_with_another_number_of_arms_are_refused(spike):
    data = adam(MADE_UP_PARAMS, MADE_UP_ARMS[:2])
    with pytest.raises(spike.PageError, match="2 arms"):
        spike.arms_of(data, spike.read_page(PAGE))


@pytest.mark.parametrize(("label", "trta", "names"), [
    ("Arm One", "Arm One Group", True),
    ("Ar. Two", "Arm Two Group", True),
    ("Ar. Two", "Arm Three Group", False),
    ("Arm One Group More", "Arm One Group", False),
    (". Two", "Arm Two", False),
])
def test_a_page_label_names_an_arm_by_the_starts_of_its_words(spike, label, trta, names):
    assert spike._names(label, trta) is names


# ---- the PDF: from the cache, held to its pin ---------------------------------------


def manifest(sha: str) -> sources.Manifest:
    return sources.Manifest(sources=(), files=(sources.PinnedFile("p6", "documents/CSR.pdf", sha),))


def test_the_pdf_is_read_only_when_its_hash_is_the_pinned_one(spike, tmp_path):
    import hashlib

    pdf = tmp_path / "p6" / "documents" / "CSR.pdf"
    pdf.parent.mkdir(parents=True)
    pdf.write_bytes(b"made up")
    good = hashlib.sha256(b"made up").hexdigest()
    assert spike.csr_pdf(tmp_path, manifest(good)) == pdf
    with pytest.raises(spike.PageError, match="SHA-256"):
        spike.csr_pdf(tmp_path, manifest("0" * 64))
    with pytest.raises(spike.PageError, match="pins no file"):
        spike.csr_pdf(tmp_path, sources.Manifest(sources=(), files=()))
    with pytest.raises(spike.PageError, match="specfirst fetch"):
        spike.csr_pdf(tmp_path / "empty", manifest(good))


def test_the_script_refuses_without_the_pdf_and_says_why(root, tmp_path):
    env = {**os.environ, "SPECFIRST_CACHE": str(tmp_path / "no-cache")}
    done = subprocess.run([sys.executable, str(root / "evidence" / "csr_hylaw_spike.py"),
                           str(tmp_path)], capture_output=True, text=True, env=env)
    assert done.returncode == 1, done
    assert "specfirst fetch" in done.stderr
    assert done.stdout == ""


# ---- no printed value typed in ----------------------------------------------------------

# Numbers the spike's code, strings and comments may hold: its rules (1.5 x ULN,
# visits up to 24, a percent, 3 decimals), the page it reads, and small
# structural ones. Two texts are taken out before numbers are read: the table's
# number and the name of the hash.
ALLOWED_NUMBERS = {-1, 0, 1, 2, 3, 24, 100, 138, 1.5}
ALLOWED_TEXTS = ("14-6.06", "SHA-256")
# Its docstrings may hold besides: the expected output (the counts and p-values of
# E26_EXPECTED, already in the repository) and their references (rule 4, Pilots 6
# and 7, SAP section 11.5, the date 2026-12-14, 252 subjects).
DOCSTRING_NUMBERS = ALLOWED_NUMBERS | {4, 6, 7, 11.5, 12, 14, 252, 2026} | {
    float(value) for case in E26_EXPECTED for value in case[2:]}
_NUMBER_TOKEN = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?!\w|\.\d)")


def _numbers(text: str) -> list[float]:
    for allowed in ALLOWED_TEXTS:
        text = text.replace(allowed, " ")
    return [float(token) for token in _NUMBER_TOKEN.findall(text)]


def typed_values(source: str) -> list[str]:
    """What in a source looks like a typed-in table value: in code, a string of digits,
    a tuple or list of three numbers or more, a number outside ALLOWED_NUMBERS; in any
    string, f-string text, bytes or comment, a number outside ALLOWED_NUMBERS; in a
    docstring, a number outside DOCSTRING_NUMBERS."""
    tree = ast.parse(source)
    docstrings = {id(node.body[0].value) for node in ast.walk(tree)
                  if isinstance(node, ast.Module | ast.FunctionDef | ast.ClassDef)
                  and node.body and isinstance(node.body[0], ast.Expr)
                  and isinstance(node.body[0].value, ast.Constant)}
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            value = node.value
            if isinstance(value, bytes):
                value = value.decode("latin-1")
            if isinstance(value, str):
                allowed = DOCSTRING_NUMBERS if id(node) in docstrings else ALLOWED_NUMBERS
                if id(node) not in docstrings and value.strip().rstrip("%").replace(
                        ".", "", 1).isdigit():
                    found.append(f"line {node.lineno}: the string {value!r}")
                strays = [number for number in _numbers(value) if number not in allowed]
                if strays:
                    found.append(f"line {node.lineno}: {len(strays)} numbers in a text")
            elif isinstance(value, int | float) and not isinstance(value, bool) \
                    and value not in ALLOWED_NUMBERS:
                found.append(f"line {node.lineno}: the number {value!r}")
        elif isinstance(node, ast.Tuple | ast.List):
            numbers = [e for e in node.elts if isinstance(e, ast.Constant)
                       and isinstance(e.value, int | float) and not isinstance(e.value, bool)]
            if len(numbers) >= 3:
                found.append(f"line {node.lineno}: {len(numbers)} numbers in one literal")
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            strays = [number for number in _numbers(token.string)
                      if number not in ALLOWED_NUMBERS]
            if strays:
                found.append(f"line {token.start[0]}: {len(strays)} numbers in a comment")
    return found


TYPED = '''
CSR = {"PA": {"counts": [((11, 10, 1), (2, 0, 2))], "pct": [(("91", "9"), (None, "100"))],
              "p": "0.123"}}
'''


@pytest.mark.parametrize("planted", [
    TYPED,
    'P_VALUE = "0.456"\n',
    "EXPECTED = 0.456\n",
    "N = [(57,)]\n",
    "COUNTS = (4, 0, 0)\n",
    'ROW = "11 10 1 2 0 2"\n',
    'ROWS = """\n11 10 1\n2 0 2\n"""\n',
    "x = 1  # printed: 11 of 12\n",
    'print(f"p {p}  (CSR prints 0.123 and 0.456)")\n',
    'CELL = "11( 91%)"\n',
    'PS = "0.123 0.456"\n',
    "B = b'0.5'\n",
    '"""A module.\n\nThe page prints 0.777 here.\n"""\n',
    'def f():\n    """Returns 0.777."""\n',
    'S = "ends with 0.5."\n',
])
def test_the_check_finds_a_typed_value(planted):
    assert typed_values(planted)


def test_the_spike_holds_no_typed_value(root):
    source = (root / "evidence" / "csr_hylaw_spike.py").read_text(encoding="ascii")
    assert typed_values(source) == []


def test_the_spike_holds_no_typed_value_once_one_is_planted(root):
    source = (root / "evidence" / "csr_hylaw_spike.py").read_text(encoding="ascii")
    assert typed_values(source + TYPED)
    assert typed_values(source.replace("(CSR prints {printed[0]} and {printed[1]})",
                                       "(CSR prints 0.123 and 0.456)"))


# ---- the CSR's own page, from the fetch cache: counts only ------------------------------


def test_the_csrs_page_gives_the_51_cells(spike, root):
    cache = paths.cache_dir(root)
    if not (cache / "p6" / ".git").exists() or shutil.which("pdftotext") is None:
        pytest.skip("needs p6 in the fetch cache and pdftotext (poppler)")
    from specfirst.machine import csrparse

    pdf = spike.csr_pdf(cache, sources.load_manifest(sources.manifest_path(root)))
    text = csrparse.page_text(pdf, spike.PAGE)
    page = spike.read_page(text)
    assert len(page["arms"]) == 3
    assert len(page["blocks"]) == 2
    assert spike.printed_cells(page) == 51
    assert spike.completeness(text, page) == []
    adam_dir = cache / "p7" / "cdiscpilot01" / "data" / "adam"
    if (adam_dir / "adlbhy.parquet").is_file():
        data = pl.read_parquet(adam_dir / "adlbhy.parquet").filter(pl.col("SAFFL") == "Y")
        assert spike.parameters_of(data, page) == ["TRANSHY", "HYLAW"]
        assert len(spike.arms_of(data, page)) == 3
