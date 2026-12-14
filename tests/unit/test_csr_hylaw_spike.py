"""evidence/csr_hylaw_spike.py reads CSR Table 14-6.06 from its page, never from typed values.

Rule 4 of PLAN.md section 2.1: the spike once held the 51 printed values of the
table typed in (review of base-0, finding 11). It now parses page 138 of the
pinned CSR.pdf from the fetch cache, and the parse is fail-closed: it refuses
a page whose layout is not the one it expects or whose numbers it does not use
exactly once.

No CSR text or value is a fixture here (rule 4): the page below is made up in
the layout of the CSR's page, with made-up labels and numbers. The one test on
the CSR's own page reads it from the fetch cache and checks counts only.
"""

from __future__ import annotations

import ast
import importlib.util
import os
import shutil
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal

import polars as pl
import pytest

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
        [(0, "Study: MADE-UP"), (92, "Page 1 of 1")],
        [(0, "Population: Made up")],
        [(48, "Table 14-6.06")],
        [(33, "Shifts of Made-up Values")],
        [],
        [(at, f"{label} (N={n})") for at, (label, n) in zip(ARM_AT, arms, strict=False)],
        [(at, RULE) for at in RULE_AT[:len(arms)]],
        [(106, "p-")],
        [(28, "Shift"), (34, "Normal at"), (47, "High at"), (57, "Normal at"), (70, "High at"),
         (80, "Normal at"), (94, "High at"), (104, "value")],
        [(29, "[1]"), (35, "Baseline"), (46, "Baseline"), (58, "Baseline"), (69, "Baseline"),
         (81, "Baseline"), (93, "Baseline"), (105, "[2]")],
        [], [],
    ]
    for number, (label, wrapped, counts, p) in enumerate(blocks):
        if number:
            lines.append([])
        lines += body_rows(label, wrapped, counts, p)
    lines += [[], [], [], [], [(0, "NOTES: Made up.")], [(0, "[1] A made-up footnote.")],
              [(0, "Source: made-up.sas")], []]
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
    row.remove(next(item for item in row if item[0] == CELL_AT[3]))
    refused(spike, render(lines), "row 'Normal'", "arm 2", "high at baseline", "no cell")


def test_an_extra_number_in_the_p_value_column_is_refused(spike):
    lines = page_lines()
    body_line(lines, "High", block=1).append((P_AT, "0.250"))
    refused(spike, render(lines), "row 'High'", "p-value")


def test_an_extra_number_between_two_arms_is_refused(spike):
    lines = page_lines()
    row = body_line(lines, "Normal")
    row.insert(next(n for n, item in enumerate(row) if item[0] > 54), (55, "7"))
    refused(spike, render(lines), "row 'Normal'", "'7'", "no column")


def test_an_extra_number_in_a_label_is_refused(spike):
    lines = page_lines()
    row = body_line(lines, "High")
    row[0] = (ROW_AT, "High 5")
    refused(spike, render(lines), "'High 5'")


def test_a_shifted_column_is_refused(spike):
    """Block 2: arm 1's column of subjects high at baseline moved right, between two arms."""
    lines = page_lines()
    for label in ("Analyte A 2 x ULN", "Normal", "High"):
        row = body_line(lines, label, block=1)
        at, text = next(item for item in row if item[0] == CELL_AT[1])
        row[row.index((at, text))] = (at + 9, text)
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
    lines[8] = [(28, "Shift"), (34, "High at"), (45, "Normal at"), (57, "Normal at"),
                (70, "High at"), (80, "Normal at"), (94, "High at"), (104, "value")]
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
    refused(spike, render(page_lines(blocks=tuple(blocks))), "arm 1", "29", "25", "3")


def test_two_arms_are_refused(spike):
    lines = page_lines()
    lines[5] = lines[5][:2]
    refused(spike, render(lines), "2 groups", "expected 3")


def test_a_third_block_is_refused(spike):
    blocks = (*BLOCKS, ("Analyte C 2 x ULN", None, BLOCKS[0][2], "0.100"))
    refused(spike, render(page_lines(blocks=blocks)), "3 blocks", "expected 2")


def test_a_page_without_its_notes_is_refused(spike):
    text = PAGE.replace("NOTES: Made up.", "Made up.")
    refused(spike, text, "NOTES:")


def test_another_table_is_refused(spike):
    refused(spike, PAGE.replace("Table 14-6.06", "Table 14-6.05"), "Table 14-6.06")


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
MADE_UP_ARMS = [(10.0, "Second", 31), (0.0, "First", 30), (20.0, "Third", 29)]


def test_blocks_take_the_parameter_whose_label_they_print(spike):
    data = adam(MADE_UP_PARAMS, MADE_UP_ARMS)
    assert spike.parameters_of(data, spike.read_page(PAGE)) == ["PA", "PB"]


def test_a_block_label_no_parameter_has_is_refused(spike):
    data = adam({"PA": "Analyte A 2 x ULN", "PB": "Something else"}, MADE_UP_ARMS)
    with pytest.raises(spike.PageError, match="no parameter"):
        spike.parameters_of(data, spike.read_page(PAGE))


def test_arms_follow_the_order_of_trtan_and_hold_the_page_n(spike):
    data = adam(MADE_UP_PARAMS, MADE_UP_ARMS)
    assert spike.arms_of(data, spike.read_page(PAGE)) == ["First", "Second", "Third"]


def test_an_arm_whose_subjects_are_not_the_page_n_is_refused(spike):
    data = adam(MADE_UP_PARAMS, [(0.0, "First", 30), (10.0, "Second", 30), (20.0, "Third", 29)])
    with pytest.raises(spike.PageError, match="N=31"):
        spike.arms_of(data, spike.read_page(PAGE))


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

# Numbers the spike may write: its rules (1.5 x ULN, visits up to 24, a percent,
# 3 decimals), the page it reads, and small structural ones.
ALLOWED_NUMBERS = {-1, 0, 1, 2, 3, 24, 100, 138, 1.5}


def typed_values(source: str) -> list[str]:
    """Literals in code (docstrings left out) that look like typed-in table values: a
    string of digits (a percent or a p-value as printed), a tuple or list of three
    numbers or more, or a number outside ALLOWED_NUMBERS."""
    tree = ast.parse(source)
    docstrings = {id(node.body[0].value) for node in ast.walk(tree)
                  if isinstance(node, ast.Module | ast.FunctionDef | ast.ClassDef)
                  and node.body and isinstance(node.body[0], ast.Expr)
                  and isinstance(node.body[0].value, ast.Constant)}
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and id(node) not in docstrings:
            value = node.value
            if isinstance(value, str) and value.strip().rstrip("%").replace(".", "", 1).isdigit():
                found.append(f"line {node.lineno}: the string {value!r}")
            elif isinstance(value, int | float) and not isinstance(value, bool) \
                    and value not in ALLOWED_NUMBERS:
                found.append(f"line {node.lineno}: the number {value!r}")
        elif isinstance(node, ast.Tuple | ast.List):
            numbers = [e for e in node.elts if isinstance(e, ast.Constant)
                       and isinstance(e.value, int | float) and not isinstance(e.value, bool)]
            if len(numbers) >= 3:
                found.append(f"line {node.lineno}: {len(numbers)} numbers in one literal")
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
])
def test_the_check_finds_a_typed_value(planted):
    assert typed_values(planted)


def test_the_spike_holds_no_typed_value(root):
    source = (root / "evidence" / "csr_hylaw_spike.py").read_text(encoding="ascii")
    assert typed_values(source) == []


def test_the_spike_holds_no_typed_value_once_one_is_planted(root):
    source = (root / "evidence" / "csr_hylaw_spike.py").read_text(encoding="ascii")
    assert typed_values(source + TYPED)


# ---- the CSR's own page, from the fetch cache: counts only ------------------------------


def test_the_csrs_page_gives_the_51_cells(spike, root):
    cache = paths.cache_dir(root)
    if not (cache / "p6" / ".git").exists() or shutil.which("pdftotext") is None:
        pytest.skip("needs p6 in the fetch cache and pdftotext (poppler)")
    from specfirst.machine import csrparse

    pdf = spike.csr_pdf(cache, sources.load_manifest(sources.manifest_path(root)))
    page = spike.read_page(csrparse.page_text(pdf, spike.PAGE))
    assert len(page["arms"]) == 3
    assert len(page["blocks"]) == 2
    assert spike.printed_cells(page) == 51
    adam_dir = cache / "p7" / "cdiscpilot01" / "data" / "adam"
    if (adam_dir / "adlbhy.parquet").is_file():
        data = pl.read_parquet(adam_dir / "adlbhy.parquet").filter(pl.col("SAFFL") == "Y")
        assert spike.parameters_of(data, page) == ["TRANSHY", "HYLAW"]
        assert len(spike.arms_of(data, page)) == 3
