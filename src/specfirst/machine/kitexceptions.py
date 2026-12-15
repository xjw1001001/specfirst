"""The classified differences of a kit, read from every file of `build.exceptions`.

ADR-044, decision 6. `build.exceptions` may be one file or a list of files, as
`build.decisions` is: the kit's first file (`gold/exceptions.yaml`) and one file
per part of a work package (`gold/exceptions/csr-<part>.yaml`), so that the parts
of real-4 do not write the same file. Every section is read from every file
(`results` and `formats` by specfirst.machine.results, `cells` and `texts` by
specfirst.machine.csr), and an entry stands in one file only: a second entry for
the same thing in any file of the list fails, as it does inside one file.

The thing an entry is for: a result of a result set (`results`, `formats`), a
cell of an output (`cells`), a part of the texts of an output (`texts`), the order
of the rows of an output (`rows`, real-4, S2).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path

from specfirst.machine import csr, results


def _merged(folder: Path, files: Sequence[str], load: Callable[[Path], dict],
            things: Callable[[object], list[str]], error: type[Exception]) -> dict:
    """The sections of each file joined by their key (a result set, an output); a thing
    named in two files is refused with the error of its loader."""
    found: dict = {}
    where: dict[tuple[str, str], str] = {}
    problems = []
    for name in files:
        for key, entries in load(folder / name).items():
            for thing in things(entries):
                first = where.setdefault((str(key), thing), name)
                if first != name:
                    problems.append(f"{name}: {key}: {thing} is also in {first}")
            if isinstance(entries, dict):
                found.setdefault(key, {}).update(entries)
            else:
                found.setdefault(key, []).extend(entries)
    if problems:
        raise error("; ".join(problems))
    return found


def results_entries(folder: Path, files: Sequence[str]) -> dict[str, list[dict]]:
    """The section `results`: result set -> entries, from every file."""
    return _merged(folder, files, results.load_exceptions,
                   lambda entries: [str(entry["result"]) for entry in entries],
                   results.ResultsError)


def formats(folder: Path, files: Sequence[str]) -> dict[str, dict[str, dict]]:
    """The section `formats`: result set -> ARD row -> entry, from every file."""
    return _merged(folder, files, results.load_formats, lambda rows: sorted(rows),
                   results.ResultsError)


def cells(folder: Path, files: Sequence[str]) -> dict[str, list[dict]]:
    """The section `cells`: output -> entries, from every file."""
    return _merged(folder, files, csr.load_exceptions,
                   lambda entries: [str(entry["cell"]) for entry in entries], csr.CsrError)


def rows(folder: Path, files: Sequence[str]) -> dict[str, dict]:
    """The section `rows`: output -> its one entry, from every file."""
    return _merged(folder, files, csr.load_row_exceptions, lambda entry: ["its rows"],
                   csr.CsrError)


def texts(folder: Path, files: Sequence[str]) -> dict[str, list[dict]]:
    """The section `texts`: output -> entries, from every file."""
    return _merged(folder, files, csr.load_text_exceptions,
                   lambda entries: [str(entry["part"]) for entry in entries], csr.CsrError)
