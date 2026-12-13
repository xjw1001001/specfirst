"""SAS transport files read as Arrow tables (specfirst.xpt, phmpt-1, ADR-047).

The files are written here by a small writer of the format (SAS's record layout of
version 5), so that no released file is needed; each rule of the module is held on a
planted case.
"""

from __future__ import annotations

import datetime as dt
import struct

import pyarrow as pa
import pytest

from specfirst import xpt


def ibm(value: float | None) -> bytes:
    """A double in IBM's base-16 format of 8 bytes; None is SAS's missing value '.'."""
    if value is None:
        return b"." + bytes(7)
    if value == 0:  # SAS writes zero as eight zero bytes, minus zero with the sign bit
        return bytes([0x80 if str(value).startswith("-") else 0]) + bytes(7)
    sign = 0x80 if value < 0 else 0
    value = abs(value)
    exponent = 0
    while value >= 1:
        value /= 16
        exponent += 1
    while value < 1 / 16:
        value *= 16
        exponent -= 1
    mantissa = int(round(value * 2 ** 56))
    if mantissa >= 2 ** 56:
        mantissa //= 16
        exponent += 1
    return bytes([sign | (exponent + 64)]) + mantissa.to_bytes(7, "big")


def record(text: str) -> bytes:
    data = text.encode("latin-1")
    assert len(data) <= 80
    return data.ljust(80)


def write_xpt(path, name: str, columns: list[tuple[str, str, str, list]]) -> None:
    """columns: (name, 'num' or 'char', format, values)."""
    stamp = "01JAN26:00:00:00"
    head = [
        record("HEADER RECORD*******LIBRARY HEADER RECORD!!!!!!!" + "0" * 30 + "  "),
        record("SAS     SAS     SASLIB  9.4     X64_10PR" + " " * 24 + stamp),
        record(stamp),
        record("HEADER RECORD*******MEMBER  HEADER RECORD!!!!!!!000000000000000001600000000140  "),
        record("HEADER RECORD*******DSCRPTR HEADER RECORD!!!!!!!" + "0" * 30 + "  "),
        record("SAS     " + name.ljust(8) + "SASDATA 9.4     X64_10PR" + " " * 24 + stamp),
        record(stamp + " " * 16 + "A TEST DATASET".ljust(40) + " " * 8),
        record(f"HEADER RECORD*******NAMESTR HEADER RECORD!!!!!!!000000{len(columns):04d}"
               + "0" * 20 + "  "),
    ]
    lengths = [8 if kind == "num" else max(1, max(len(v or "") for v in values))
               for _, kind, _, values in columns]
    names = b""
    position = 0
    for i, ((col, kind, fmt, _), length) in enumerate(zip(columns, lengths, strict=True)):
        names += struct.pack(">hhhh8s40s8shhh2s8shhl52s", 1 if kind == "num" else 2, 0, length,
                             i + 1, col.encode().ljust(8), f"label of {col}".encode().ljust(40),
                             fmt.encode().ljust(8), 0, 0, 0, b"  ", b" " * 8, 0, 0, position,
                             b" " * 52)
        position += length
    names = names.ljust(-(-len(names) // 80) * 80, b" ")
    obs = record("HEADER RECORD*******OBS     HEADER RECORD!!!!!!!" + "0" * 30 + "  ")
    rows = b""
    for r in range(len(columns[0][3])):
        for (_, kind, _, values), length in zip(columns, lengths, strict=True):
            value = values[r]
            rows += ibm(value) if kind == "num" else (value or "").encode("latin-1").ljust(length)
    rows = rows.ljust(-(-len(rows) // 80) * 80, b" ") if rows else rows
    path.write_bytes(b"".join(head) + names + obs + rows)


DAY = (dt.date(2021, 1, 1) - dt.date(1960, 1, 1)).days  # SAS counts days from 1960


@pytest.fixture
def adsl(tmp_path):
    path = tmp_path / "adsl.xpt"
    write_xpt(path, "ADSL", [
        ("USUBJID", "char", "", ["P201-001", "P201-002", "P201-003"]),
        ("AGE", "num", "", [34.0, None, 61.5]),
        ("CHG", "num", "", [0.0, -0.0, -2.25]),
        ("SAFFL", "char", "", ["Y", "", "N"]),
        ("TRTSDT", "num", "DATE", [float(DAY), None, 0.0]),
        ("TRTSDTM", "num", "DATETIME", [DAY * 86400.0 + 3600, None, 59.0]),
        ("ASTTM", "num", "TIME", [3661.0, None, 0.0]),
        ("RACE", "char", "", ["WHITE", "BLACK " + chr(0xB5), " LEADING"]),
    ])
    return path


def test_types_follow_the_formats(adsl):
    table = xpt.read_one(adsl)
    assert table.column_names == ["USUBJID", "AGE", "CHG", "SAFFL", "TRTSDT", "TRTSDTM",
                                  "ASTTM", "RACE"]
    types = {f.name: f.type for f in table.schema}
    assert types["USUBJID"] == pa.large_string() and types["AGE"] == pa.float64()
    assert types["TRTSDT"] == pa.date32() and types["TRTSDTM"] == pa.timestamp("us")
    assert types["ASTTM"] == pa.time64("us")
    rows = table.to_pylist()
    assert [r["AGE"] for r in rows] == [34.0, None, 61.5]  # missing is missing, not NaN
    assert [r["CHG"] for r in rows] == [0.0, 0.0, -2.25]  # IBM's zero is 0 (ZERO_READ_AS)
    assert [r["SAFFL"] for r in rows] == ["Y", "", "N"]  # a blank text is '', never missing
    assert [r["TRTSDT"] for r in rows] == [dt.date(2021, 1, 1), None, dt.date(1960, 1, 1)]
    assert rows[0]["TRTSDTM"] == dt.datetime(2021, 1, 1, 1, 0)
    assert rows[2]["TRTSDTM"] == dt.datetime(1960, 1, 1, 0, 0, 59)
    assert rows[0]["ASTTM"] == dt.time(1, 1, 1) and rows[1]["ASTTM"] is None
    assert [r["RACE"] for r in rows] == ["WHITE", "BLACK " + chr(0xB5), " LEADING"]


def test_pandas_reads_ibm_zero_as_two_to_the_minus_260(adsl):
    """The fact ZERO_READ_AS rests on: without it, every zero of a release would differ."""
    import pandas as pd

    raw = pd.read_sas(str(adsl), format="xport", encoding=xpt.ENCODING)
    assert [abs(v) for v in raw["CHG"].tolist()[:2]] == [xpt.ZERO_READ_AS] * 2
    assert raw["TRTSDT"].tolist()[2] == xpt.ZERO_READ_AS


def test_labels_and_formats_are_kept(adsl):
    field = xpt.read_one(adsl).schema.field("TRTSDT")
    assert field.metadata[b"label"] == b"label of TRTSDT"
    assert field.metadata[b"format"] == b"DATE"


@pytest.mark.parametrize("fmt, kind", [
    ("DATE", "date"), ("DATE9.", "date"), ("E8601DA", "date"), ("yymmdd10", "date"),
    ("DATETIME", "datetime"), ("E8601DT", "datetime"), ("TIME", "time"), ("E8601TM", "time"),
    ("", "number"), ("BEST", "number"), ("8.", "number"), ("DATEX", "number"),
])
def test_the_kind_of_a_number_is_its_format(fmt, kind):
    assert xpt.kind_of(fmt) == kind


def test_a_date_that_is_not_a_whole_day_is_refused(tmp_path):
    path = tmp_path / "bad.xpt"
    write_xpt(path, "BAD", [("ADT", "num", "DATE", [DAY + 0.5])])
    with pytest.raises(xpt.XptError, match=f"ADT: day {DAY + 0.5} is not a whole number"):
        xpt.read_one(path)


def test_a_file_that_is_not_a_transport_file_is_refused(tmp_path):
    path = tmp_path / "not.xpt"
    path.write_bytes(b"PK\x03\x04" + bytes(200))
    with pytest.raises(xpt.XptError, match="not read as a transport file"):
        xpt.read_one(path)


def test_the_writer_writes_what_sas_writes():
    """The writer's numbers: IBM's format of a few known values."""
    assert ibm(1.0) == bytes([0x41, 0x10]) + bytes(6)
    assert ibm(-1.0) == bytes([0xC1, 0x10]) + bytes(6)
    assert ibm(0.5) == bytes([0x40, 0x80]) + bytes(6)
    assert ibm(0.0) == bytes(8) and ibm(-0.0) == bytes([0x80]) + bytes(7)
    assert ibm(None)[:1] == b"."
