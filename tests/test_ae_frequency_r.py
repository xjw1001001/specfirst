"""Cross-check AE counts, percentages and association results with base R."""

import os
import shutil
import subprocess

import pytest
from test_ae_frequency import inputs

from specfirst.ae import run_frequency
from specfirst.ae.association import association


def _reference(root, table, *args):
    # This script needs only base R, not the pinned packages of the ARS engine.
    if shutil.which("Rscript") is None:
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail("Rscript is not installed")
        pytest.skip("Rscript is not installed")
    command = ["Rscript", "--vanilla", "r/ae_frequency.R", *args]
    done = subprocess.run(command, cwd=root, input=table, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    expected = {}
    for line in done.stdout.splitlines():
        name, number = line.split("\t")
        expected[name] = float(number)
    return expected


def test_counts_and_percentages_against_r(root):
    sl, ae, spec = inputs()
    # Keep subjects with no events and the out-of-population subject.
    records = sl.merge(ae, on=["STUDYID", "USUBJID"], how="left")
    expected = _reference(root, records.to_csv(index=False, lineterminator="\n"), "--fixture")
    report = run_frequency(sl, {"ADAE": ae}, spec)
    found = {}
    for block in report.grid["blocks"]:
        for metric in ("n", "pct", "row_pct", "col_pct"):
            cells = [cell for row in block["rows"] if row["metric"] == metric
                     for cell in row["cells"]]
            for index, cell in enumerate(cells, start=1):
                key = f"{block['id']}.{metric}{index}"
                found[key] = report.ard[cell["ard"][0]]["raw_value"]
    assert found == pytest.approx(expected, rel=1e-12, abs=0)


@pytest.mark.parametrize("counts, fisher", [
    ([[2, 10], [6, 3]], True),
    ([[6, 3], [2, 10]], True),  # swap tails and reverse the sign of phi and V
    ([[0, 7], [9, 0]], True),
    ([[2, 3], [1, 2]], True),  # each deviation is 1/8, so the correction stops at zero
    ([[2, 2], [3, 3]], False),
    ([[3, 0, 1], [1, 2, 6]], True),
    ([[3, 1], [0, 2], [1, 6]], True),
    ([[1, 1, 3], [1, 4, 2], [2, 3, 1]], False),
])
def test_association_against_r(root, counts, fisher):
    table = "".join(" ".join(map(str, row)) + "\n" for row in counts)
    expected = _reference(root, table, "--fisher") if fisher else _reference(root, table)
    found = {}
    for name, value in association(counts, fisher=fisher).items():
        if isinstance(value, dict):
            found.update({f"{name}.{key}": v for key, v in value.items()})
        else:
            found[name] = value
    assert found == pytest.approx(expected, rel=1e-12, abs=0)
