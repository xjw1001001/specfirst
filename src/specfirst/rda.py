"""R data files (.rda) read through base R (real-6, ADR-042).

The pharmaverse packages ship their datasets as .rda files. The R library of
the project holds no reader of Arrow or Parquet, and no Python package of the
lock reads .rda (CLAUDE.md, Gotchas). Base R reads them: r/rda_export.R loads
one file and writes every data frame in it as JSON with jsonlite, which the
lock already has (ADR-002). This module runs that script and turns the JSON
into Arrow tables. Nothing is lost on the way: a double travels as the
hexadecimal text of its bits, and each column keeps its R type and label.

    character  string             factor   string (the text of its level)
    integer    int64              logical  bool
    double     float64            Date     date32 (whole days only)
    POSIXct    timestamp[us] in the column's time zone, UTC when it names none
               (R prints a POSIXct without a zone in the session's zone; the
               export runs with TZ=UTC)

An R integer has 32 bits and is widened to int64, which holds it exactly:
yamaa refuses an input column of int32 (pharmaversesdtm's DSSEQ is the one
integer column of the kit's SDTM), and the pilot's SDTM has int64 columns.

The label of a column is kept as the field's metadata `label`, the label of a
data frame as the schema's.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path

KINDS = ("character", "factor", "integer", "logical", "double", "Date", "POSIXct")


class RdaError(RuntimeError):
    """An .rda file could not be read."""


def script(root: Path) -> Path:
    return root / "r" / "rda_export.R"


def export(root: Path, rda: Path, out: Path) -> Path:
    """Write the JSON of one .rda file; return its path."""
    if shutil.which("Rscript") is None:
        raise RdaError("Rscript is not installed; an .rda file cannot be read")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    done = subprocess.run(
        ["Rscript", "--vanilla", str(script(root)), str(rda), str(out)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "LC_ALL": "C.UTF-8", "TZ": "UTC"},
    )
    if done.returncode != 0 or not out.is_file():
        output = (done.stdout + done.stderr).strip()
        raise RdaError(f"{rda.name}: the export exited {done.returncode}: {output}")
    return out


def number(text: str | None) -> float | None:
    """A double from its hexadecimal text; None for NA."""
    if text is None:
        return None
    if text == "NaN":
        return math.nan
    if text in ("Inf", "-Inf"):
        return math.inf if text == "Inf" else -math.inf
    return float.fromhex(text)


def _array(column: dict, where: str):
    import pyarrow as pa

    kind, values = column["type"], column["values"]
    if kind not in KINDS:
        raise RdaError(f"{where}: type {kind!r} is not read")
    if kind in ("character", "factor"):
        return pa.array(values, pa.string())
    if kind == "integer":
        return pa.array(values, pa.int64())
    if kind == "logical":
        return pa.array(values, pa.bool_())
    numbers = [number(value) for value in values]
    if kind == "double":
        return pa.array(numbers, pa.float64())
    if kind == "Date":
        days = []
        for value in numbers:
            if value is not None and (math.isnan(value) or value != math.floor(value)):
                raise RdaError(f"{where}: a Date that is not a whole day: {value!r}")
            days.append(None if value is None else int(value))
        return pa.array(days, pa.date32())
    micros = []
    for value in numbers:
        if value is None:
            micros.append(None)
            continue
        if math.isnan(value) or math.isinf(value) or value * 1e6 != math.floor(value * 1e6):
            raise RdaError(f"{where}: a POSIXct that is no whole microsecond: {value!r}")
        micros.append(int(value * 1e6))
    return pa.array(micros, pa.timestamp("us", tz=column.get("tz") or "UTC"))


def tables(text: str) -> dict[str, object]:
    """The data frames of an export, by their R names, as Arrow tables."""
    import pyarrow as pa

    data = json.loads(text)
    found = {}
    for item in data["objects"]:
        fields, arrays = [], []
        for column in item["columns"]:
            where = f"{data['file']}: {item['name']}.{column['name']}"
            array = _array(column, where)
            if len(array) != item["rows"]:
                raise RdaError(f"{where}: {len(array)} values for {item['rows']} rows")
            meta = {"label": column["label"]} if column.get("label") else None
            fields.append(pa.field(column["name"], array.type, metadata=meta))
            arrays.append(array)
        meta = {"label": item["label"]} if item.get("label") else None
        found[item["name"]] = pa.Table.from_arrays(arrays, schema=pa.schema(fields, metadata=meta))
    return found


def read(root: Path, rda: Path, work: Path) -> dict[str, object]:
    """The data frames of one .rda file; the JSON is kept in `work`."""
    path = export(root, rda, work / (rda.stem + ".json"))
    return tables(path.read_text(encoding="utf-8"))


def read_one(root: Path, rda: Path, work: Path):
    """The one data frame of an .rda file."""
    found = read(root, rda, work)
    if len(found) != 1:
        raise RdaError(f"{rda.name}: {len(found)} data frames, expected one")
    return next(iter(found.values()))
