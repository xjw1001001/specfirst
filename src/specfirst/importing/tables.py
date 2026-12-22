"""The SDTM of a study's folder as Arrow tables (ADR-052, decision 2).

One convention for the three formats, that of `specfirst.xpt` and so of the pilot kit:
text with '' for a missing one, numbers as float64, and a number whose format is that of a
date, a datetime or a time as such. The formats:

    .xpt        `specfirst.xpt` (pandas). pandas reads a file that was cut without a
                word when the cut falls on the end of an 80-byte record, so the length is
                checked here against the length of a row.
    .sas7bdat   pandas, in the encoding the file declares. The header states the rows.
    .json       Dataset-JSON 1.1 (CDISC). `gen.datasetjson.read_rows` reads the
                generator's own files only (ASCII, the types dropped).

A refusal is a `Refused` in words of our own. The text of an exception of pandas, pyarrow
or `specfirst.xpt` is never passed on: some hold a value.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import re
import warnings
from dataclasses import dataclass
from pathlib import Path

from specfirst import xpt

RECORD = xpt.RECORD
MEMBER = b"HEADER RECORD*******MEMBER  HEADER RECORD!!!!!!!"
VERSION_8 = b"HEADER RECORD*******LIBV8"
LIBRARY = b"HEADER RECORD*******LIBRARY HEADER RECORD!!!!!!!"
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,31}\Z")
DOMAIN = re.compile(r"[a-z][a-z0-9]{1,7}\Z")
# The names of SDTM datasets (SDTMIG v3.4) that a file of another kind may not have.
NAMED = re.compile(r"(?:[a-z][a-z0-9]|supp[a-z][a-z0-9]|rel(?:rec|sub|spec))\Z")
JSON_VERSION = "1.1"
TEXTS = ("string", "URI")
NUMBERS = ("integer", "float", "double", "decimal")
# A time as ISO 8601 writes it, with no zone and no more than microseconds: what is stored.
_CLOCK = r"[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,6})?)?"
_DAY = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
TIMES = {"date": re.compile(_DAY + r"\Z"), "datetime": re.compile(f"{_DAY}T{_CLOCK}\\Z"),
         "time": re.compile(_CLOCK + r"\Z")}
DECIMAL = re.compile(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?\Z")


class Refused(Exception):
    """Why a file is not taken, without any value it holds."""


class NoDataset(Exception):
    """A file that is no dataset at all: it is left out, and stops nothing."""


@dataclass(frozen=True)
class Table:
    data: object  # pyarrow.Table
    reader: str
    unprinted: int = 0  # characters 0x80 to 0x9f: a text in cp1252 read as Latin-1
    utf8: int = 0  # texts that are UTF-8 and were read as Latin-1: their signs are garbled


def read(path: Path) -> Table:
    """One dataset. Raises `Refused`, whatever the reader below it raised, or `NoDataset`."""
    if path.stat().st_size == 0:
        raise Refused("empty file")
    reader, name = READERS[path.suffix.lower()]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # their text may quote the file
            data = reader(path)
    except (Refused, NoDataset):
        raise
    except xpt.NotShown as error:
        raise Refused(f"{_safe(error.column)}: a date, a datetime or a time that is no whole "
                      "number of its unit, or a time beyond its day") from None
    except Exception as error:  # noqa: BLE001 - its text is not passed on
        raise Refused(f"not read as a {name} file ({type(error).__name__})") from None
    names = data.column_names
    for number, column in enumerate(names, start=1):
        if not NAME.match(column):
            raise Refused(f"the name of column {number} is no variable name")
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        raise Refused(f"the variable {twice[0]} twice")
    return Table(data, name, *(_encodings(data) if name == "xpt" else ()))


def _safe(name: str) -> str:
    return name if NAME.match(name) else "a variable"


def _encodings(data) -> tuple[int, int]:
    """What the distinct texts of a transport file say about its encoding, which the format
    does not name: the characters no Latin-1 text has, and the texts that are UTF-8."""
    import pyarrow as pa

    texts = {value for column in data.columns if pa.types.is_large_string(column.type)
             for value in column.unique().to_pylist() if not value.isascii()}
    return (sum(0x80 <= ord(ch) <= 0x9F for value in texts for ch in value),
            sum(map(_is_utf8, texts)))


def _is_utf8(value: str) -> bool:
    try:
        value.encode(xpt.ENCODING).decode("utf-8")
    except UnicodeError:
        return False
    return True


# ---- transport files -----------------------------------------------------------------------


def _xpt(path: Path):
    import pandas as pd

    raw = path.read_bytes()
    if raw.startswith(VERSION_8):
        raise Refused("a transport file of version 8: save it as version 5 or as Dataset-JSON")
    if not raw.startswith(LIBRARY):
        raise Refused("not a SAS transport file")
    if sum(raw[at:at + len(MEMBER)] == MEMBER for at in range(0, len(raw), RECORD)) > 1:
        raise Refused("more than one dataset in one transport file: save each in its own")
    if len(raw) % RECORD:
        raise Refused(f"cut short: its length is no whole number of {RECORD}-byte records")
    table = xpt.read_one(path)
    reader = pd.read_sas(str(path), format="xport", iterator=True, encoding=xpt.ENCODING)
    start, length = reader.record_start, reader.record_length
    reader.close()
    # What follows the last whole row is the blank fill of its record, or the piece of a
    # row that the cut left.
    rest = raw[start + (len(raw) - start) // length * length:] if length else b""
    if rest.strip(b" "):
        raise Refused("cut short: it ends inside a row")
    return table


# ---- sas7bdat ------------------------------------------------------------------------------


def _sas7bdat(path: Path):
    import pyarrow as pa
    from pandas.io.sas.sas7bdat import SAS7BDATReader

    with SAS7BDATReader(path, convert_dates=False, encoding="infer") as reader:
        frame = reader.read()
        stated, fields = reader.row_count, list(reader.columns)
    if len(frame) != stated:
        raise Refused(f"its header states {stated} rows and {len(frame)} were read")
    arrays = [xpt.array_of(frame.iloc[:, place].tolist(), _word(field.ctype) == "s",
                           _word(field.format), _word(field.name))
              for place, field in enumerate(fields)]
    return pa.Table.from_arrays(arrays, names=[_word(field.name) for field in fields])


def _word(value: object) -> str:
    return (value.decode("latin-1") if isinstance(value, bytes) else str(value or "")).strip()


# ---- Dataset-JSON --------------------------------------------------------------------------


def _json(path: Path):
    import pyarrow as pa

    try:
        body = json.loads(path.read_bytes().decode("utf-8-sig"), parse_constant=_no_number)
    except UnicodeDecodeError:
        raise Refused("not UTF-8 text") from None
    except (ValueError, RecursionError):
        raise Refused("not JSON, or cut short") from None
    if not isinstance(body, dict) or not {"datasetJSONVersion", "columns", "rows"} & set(body):
        if NAMED.match(path.stem.lower()):
            raise Refused("the name of an SDTM dataset, and no Dataset-JSON file")
        raise NoDataset("a JSON file that is no Dataset-JSON")
    if not isinstance(body.get("rows"), list) \
            or not isinstance(body.get("columns"), list) or not body["columns"]:
        raise Refused("not a Dataset-JSON file: no columns and rows")
    if not str(body.get("datasetJSONVersion", "")).startswith(JSON_VERSION):
        raise Refused(f"not Dataset-JSON of version {JSON_VERSION}")
    rows, columns = body["rows"], body["columns"]
    if body.get("records") != len(rows):
        raise Refused(f"its `records` is not the number of its rows ({len(rows)})")
    for number, row in enumerate(rows, start=1):
        if not isinstance(row, list) or len(row) != len(columns):
            raise Refused(f"row {number} has not one value for each of the "
                          f"{len(columns)} columns")
    arrays, names = [], []
    for place, column in enumerate(columns):
        name = column.get("name") if isinstance(column, dict) else None
        if not isinstance(name, str) or not NAME.match(name):
            raise Refused(f"the name of column {place + 1} is no variable name")
        if name in names:
            raise Refused(f"the variable {name} twice")
        names.append(name)
        arrays.append(_json_array([row[place] for row in rows], column, name))
    return pa.Table.from_arrays(arrays, names=names)


def _json_array(values: list, column: dict, name: str):
    import pyarrow as pa

    kind = column.get("dataType")
    if kind in NUMBERS:
        try:
            return pa.array([_number(value, kind) for value in values], type=pa.float64())
        except (TypeError, ValueError, OverflowError):
            raise Refused(f"{name}: a value that is no {kind}, or that a double does not "
                          "hold") from None
    if kind not in (*TEXTS, *TIMES):
        raise Refused(f"{name}: its data type is not one this command reads")
    if any(value is not None and not isinstance(value, str) for value in values):
        raise Refused(f"{name}: a value that is no text")
    if kind in TIMES and column.get("targetDataType") == "integer":
        read_as, made = {"date": (dt.date, pa.date32()), "time": (dt.time, pa.time64("us")),
                         "datetime": (dt.datetime, pa.timestamp("us"))}[kind]
        try:
            if not all(TIMES[kind].match(value) for value in values if value):
                raise ValueError
            return pa.array([read_as.fromisoformat(value) if value else None
                             for value in values], type=made)
        except (ValueError, pa.ArrowException):
            raise Refused(f"{name}: a value that is no {kind}, or one with a zone or with less "
                          "than microseconds") from None
    return pa.array([(value or "").rstrip(" ") for value in values], type=pa.large_string())


def _no_number(_: str) -> None:
    raise ValueError  # NaN and Infinity, which are no JSON


def _number(value: object, kind: str) -> float | None:
    if value is None or (kind == "decimal" and value == ""):
        return None
    if isinstance(value, bool) or not isinstance(
            value, (int, float, str) if kind == "decimal" else (int, float)):
        raise TypeError
    if isinstance(value, str) and not DECIMAL.match(value):
        raise ValueError
    number = float(value)
    # A fraction in a column of integers is kept as it is: the public LZZT files have some.
    if not math.isfinite(number) or isinstance(value, int) and int(number) != value:
        raise ValueError
    return number


READERS = {".xpt": (_xpt, "xpt"), ".sas7bdat": (_sas7bdat, "sas7bdat"),
           ".json": (_json, "Dataset-JSON")}


# ---- the domain ----------------------------------------------------------------------------


def is_adam(stem: str) -> bool:
    """ADaM names a dataset AD and more; the domain of SDTM is two letters."""
    return len(stem) > 2 and stem.lower().startswith("ad")


def domain_of(stem: str, data) -> str | None:
    """The domain of a dataset, by its file name and by its records, which must agree; None
    for a dataset that names no domain (ADaM, a listing): it is not SDTM."""
    stem = stem.lower()
    if "DOMAIN" in data.column_names:
        named = {str(value).strip().lower() for value in data.column("DOMAIN").to_pylist()}
        expected = {stem} if named else named
    elif "RDOMAIN" in data.column_names:
        if stem == "relrec":
            return stem
        named = {"supp" + str(value).strip().lower()
                 for value in data.column("RDOMAIN").to_pylist()}
        expected = {stem} if named else named
    else:
        return None
    if named != expected or not DOMAIN.match(stem):
        raise Refused("its file name and the DOMAIN (or RDOMAIN) of its records are not one "
                      "domain")
    return stem
