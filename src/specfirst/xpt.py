"""SAS transport files (XPT, version 5) as Arrow tables (phmpt-1, ADR-047).

The FDA releases on phmpt.org hold their SDTM and ADaM as XPT. pandas, in the
lock, reads them (`pandas.read_sas`, format `xport`): no new dependency. A
transport file has two types, a number (a double in IBM's format) and a text of
fixed length; what a number means is its format. The Arrow types follow the
pilot's data as Pilot 7 converts it (its parquet files of CDISCPILOT01 in the
cache), so that the house's specs read both alike:

    text                       large_string; trailing blanks dropped, a blank
                               text is '' (never missing)
    number, a date format      date32: SAS counts days from 1960-01-01
    number, a datetime format  timestamp[us] without a zone: seconds from
                               1960-01-01T00:00:00
    number, a time format      time64[us]: seconds from midnight
    any other number           float64; every SAS missing value (. and .A to
                               .Z, ._) is missing

A date, datetime or time that is not a whole number of its unit is refused by
name: it would be a value the format does not show. So is a time before midnight
or of 24 hours and more, which would read as another time. The rows are counted
here (`rows_in`): pandas 3.1.1 loses a last row of 80 bytes or less that ends in
blank texts, and refuses a file without rows. It reads IBM's
zero (eight zero bytes; with the sign bit, minus zero) as 2**-260, the smallest
power its conversion makes; that value, which no measurement has, is read as 0
(`ZERO_READ_AS`). The text is decoded as
Latin-1, which maps every byte: a release does not say its encoding, and both
sides of a comparison are read the same way. The label of a column is kept as
the field's metadata `label`, its format as `format`.
"""

from __future__ import annotations

import datetime as dt
import math
from pathlib import Path

# The formats whose numbers are dates, datetimes and times (SAS names without width).
DATE_FORMATS = frozenset({"DATE", "YYMMDD", "MMDDYY", "DDMMYY", "E8601DA", "IS8601DA",
                          "B8601DA", "YYMMDDN", "YYMMDDD", "YYMMDDS", "WORDDATE",
                          "WEEKDATE", "MONYY", "DAY", "JULIAN"})
DATETIME_FORMATS = frozenset({"DATETIME", "E8601DT", "IS8601DT", "B8601DT", "DATEAMPM"})
TIME_FORMATS = frozenset({"TIME", "TOD", "E8601TM", "IS8601TM", "B8601TM", "HHMM", "MMSS"})
ENCODING = "latin-1"
RECORD = 80  # bytes of a record of a transport file
DAY = 24 * 60 * 60  # seconds
# What pandas makes of IBM's zero: 2**-260 (see the module's text).
ZERO_READ_AS = 2.0 ** -260
_EPOCH = dt.date(1960, 1, 1)
_EPOCH_DAYS = (_EPOCH - dt.date(1970, 1, 1)).days  # -3653


class XptError(RuntimeError):
    """A transport file could not be read as this module reads it."""


class NotShown(XptError):
    """A date, datetime or time that its format does not show. The message holds the value;
    `column` alone may go where no value may (specfirst.importing, ADR-052)."""

    def __init__(self, column: str, unit: str, value: float, why: str):
        super().__init__(f"{column}: {unit} {value!r} is {why}")
        self.column = column


def kind_of(format_name: str) -> str:
    """'date', 'datetime', 'time' or 'number' for a numeric column of this format."""
    name = format_name.strip().upper().rstrip("0123456789.")
    if name in DATE_FORMATS:
        return "date"
    if name in DATETIME_FORMATS:
        return "datetime"
    if name in TIME_FORMATS:
        return "time"
    return "number"


def _whole(value: float, unit: str, column: str) -> int:
    if value != math.floor(value):
        raise NotShown(column, unit, value, "not a whole number")
    return int(value)


def _of_a_day(value: float, column: str) -> int:
    if not 0 <= value < DAY:
        raise NotShown(column, "second", value, "no time of a day")
    return _whole(value, "second", column)


def _text(value: object) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    if isinstance(value, bytes):
        value = value.decode(ENCODING)
    return str(value).rstrip(" ")


def array_of(values: list, is_text: bool, format_name: str, name: str):
    """The values of one column as this module types them: a text, or a number whose format
    says what it means (`name` is for a refusal)."""
    import pyarrow as pa

    if is_text:
        return pa.array([_text(v) for v in values], type=pa.large_string())
    numbers = [None if v is None or (isinstance(v, float) and math.isnan(v)) else
               0.0 if abs(float(v)) == ZERO_READ_AS else float(v) for v in values]
    kind = kind_of(format_name)
    if kind == "date":
        return pa.array([None if v is None else _EPOCH_DAYS + _whole(v, "day", name)
                         for v in numbers], type=pa.int32()).cast(pa.date32())
    if kind == "datetime":
        epoch = dt.datetime(1960, 1, 1)
        return pa.array([None if v is None else
                         epoch + dt.timedelta(seconds=_whole(v, "second", name))
                         for v in numbers], type=pa.timestamp("us"))
    if kind == "time":
        return pa.array([None if v is None else _of_a_day(v, name) * 1_000_000
                         for v in numbers], type=pa.int64()).cast(pa.time64("us"))
    return pa.array(numbers, type=pa.float64())


def rows_in(path: Path, start: int, length: int) -> int:
    """How many rows of `length` bytes a transport file holds from the byte `start` on. The
    format states no number: the rows follow one another, and blanks fill the last record.
    A blank row that lies whole in what can be fill is fill; no other row is dropped."""
    size = Path(path).stat().st_size - start
    rows = size // length if length else 0
    with open(path, "rb") as handle:
        while rows and size - (rows - 1) * length < RECORD:
            handle.seek(start + (rows - 1) * length)
            if handle.read(length).strip(b" "):
                break
            rows -= 1
    return rows


def read_one(path: Path):
    """One transport file as an Arrow table, its columns in the file's order."""
    import pandas as pd
    import pyarrow as pa

    try:
        reader = pd.read_sas(str(path), format="xport", iterator=True, encoding=ENCODING)
        fields = list(reader.fields)
        reader.nobs = rows_in(path, reader.record_start, reader.record_length)
        frame = reader.read() if reader.nobs else None
        reader.close()
    except (ValueError, TypeError, OSError, UnicodeError) as error:
        raise XptError(f"{Path(path).name}: not read as a transport file ({error})") from error
    if frame is None:  # a file with no observation
        frame = pd.DataFrame({_name(f): [] for f in fields})
    arrays, schema = [], []
    for field in fields:
        name = _name(field)
        values = frame[name].tolist() if name in frame.columns else []
        label = _decode(field.get("label", b""))
        fmt = _decode(field.get("nform", b""))
        array = array_of(values, field["ntype"] == "char", fmt, name)
        arrays.append(array)
        schema.append(pa.field(name, array.type,
                               metadata={"label": label, "format": fmt}))
    return pa.Table.from_arrays(arrays, schema=pa.schema(schema))


def _decode(value: object) -> str:
    if isinstance(value, bytes):
        return value.decode(ENCODING).strip()
    return str(value or "").strip()


def _name(field: dict) -> str:
    return _decode(field["name"])
