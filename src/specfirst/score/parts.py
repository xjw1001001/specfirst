"""The parts of an output, each scored apart (issue #50, docs/decisions/ADR-033.md).

A reader of a table reads more than its numbers: a title, the headers of the
columns, the labels of the rows, the cells, the footnotes. A wording error and
a number error are two kinds of error, and a score that counts both in cells
says of a table with one reworded label that six numbers are wrong.

The parts are named after the display sections of CDISC ARS v1 (`DisplaySection`,
`sectionType`: Title, Header, Rowlabel Header, Footnote, Abbreviation, Legend,
Footer) and the body of a display. A grid (standard/schemas/grid.schema.json,
version 0) holds five of them, and these are scored:

    titles          `titles`: the texts of the section Title, in their order
    column_headers  `columns`: the label of each column and its spanner
    row_labels      `rows`: the label of each row, with its section and its indent
    cells           the text of each cell
    footnotes       `footnotes`: the texts of the sections Abbreviation and Footnote,
                    in that order (the grid keeps them in one list)

`NOT_HELD` names the sections a grid of version 0 has no place for: a header or
a footer of the page, the header of the row labels, a legend. They are compared
by nothing here, and the report says so; a field for them is a change of the
schema (an ADR).

A verdict per part:

    identical   every item of gold is shown with the same text, in the same
                order, and the candidate shows no item more
    accepted    as identical, but for differences that an entry of the closed
                catalogue of accepted text differences allows (issue #43). The
                catalogue plugs in as `Accept`; without one nothing is accepted
    differs     anything else

The output takes the strictest verdict of its parts (`strictest`).

Texts in a list (titles, footnotes) are paired by position. The columns and the
rows are paired by specfirst.score.build, the rows in two passes; this module
holds the counts it gives.

The stamp of a build. From catalog version 4 a build ends its footnotes with a
line that says how it was built, "Unconfirmed decisions (N): ..."
(the catalog track writes it; nothing scored before that version has it). It is
not a footnote of the table: `without_stamp` leaves it out on both sides.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from specfirst.compile import unconfirmed

PARTS = ("titles", "column_headers", "row_labels", "cells", "footnotes")
WORDS = {"titles": "titles", "column_headers": "column headers", "row_labels": "row labels",
         "cells": "cells", "footnotes": "footnotes"}
# The display sections of ARS v1 that a grid of version 0 does not hold.
NOT_HELD = ("Header", "Footer", "Rowlabel Header", "Legend")
IDENTICAL, ACCEPTED, DIFFERS = "identical", "accepted", "differs"
VERDICTS = (IDENTICAL, ACCEPTED, DIFFERS)  # from the mildest to the strictest

# How the stamp of a build begins, as the last footnote of a grid (the module text).
BUILD_STAMP = "Unconfirmed decisions ("


def without_stamp(footnotes: Iterable[str]) -> list[str]:
    """The footnotes of a grid without the stamp of its build, when it ends with one
    (`specfirst.compile.unconfirmed.is_stamp`). A stamp that is not the last footnote is
    kept here and left out by `unconfirmed.without_stamp`: one rule for both waits for
    BACKLOG `i35.one-stamp-rule` (ADR-030, decision 1)."""
    texts = [str(text) for text in footnotes]
    return texts[:-1] if texts and unconfirmed.is_stamp(texts[-1]) else texts


# (part, the text of gold, the text of the candidate) -> the entry of the closed catalogue
# of accepted text differences that allows this difference (issue #43), or None.
Accept = Callable[[str, str, str], "str | None"]


@dataclass
class Part:
    """One part of one output: its items of gold, and what the candidate shows of them."""

    name: str  # one of PARTS
    gold: int = 0  # the items of gold
    identical: int = 0  # shown with the same text
    accepted: dict[str, int] = field(default_factory=dict)  # entry -> items it accepts
    differs: int = 0  # shown with another text, or not shown
    extra: int = 0  # items of the candidate that gold does not have
    in_order: bool = True  # the items both have stand in the order of gold
    notes: list[str] = field(default_factory=list)  # one line per item that is not identical

    @property
    def accepted_items(self) -> int:
        return sum(self.accepted.values())

    @property
    def verdict(self) -> str:
        if self.differs or self.extra or not self.in_order:
            return DIFFERS
        return ACCEPTED if self.accepted_items else IDENTICAL

    def judge(self, gold: str, candidate: str | None, accept: Accept | None, what: str) -> str:
        """Count one item of gold against what the candidate shows for it (None: nothing).
        Returns its verdict."""
        self.gold += 1
        if candidate == gold:
            self.identical += 1
            return IDENTICAL
        entry = accept(self.name, gold, candidate) if accept and candidate is not None else None
        if entry is not None:
            self.accepted[entry] = self.accepted.get(entry, 0) + 1
            self.notes.append(f"{what}: {gold!r} is shown as {candidate!r}, accepted by {entry}")
            return ACCEPTED
        self.differs += 1
        self.notes.append(f"{what}: {gold!r} is not shown" if candidate is None
                          else f"{what}: {gold!r} is shown as {candidate!r}")
        return DIFFERS

    def unlike(self, note: str) -> None:
        """Count one item of gold that is shown with its text and differs in what it holds
        besides (the indent of a label, the spanner of a header): no entry accepts that."""
        self.gold += 1
        self.differs += 1
        self.notes.append(note)

    def more(self, candidate: str, what: str) -> None:
        """Count one item of the candidate that gold does not have."""
        self.extra += 1
        self.notes.append(f"{what}: {candidate!r} is shown, and gold does not have it")

    def out_of_order(self, what: str) -> None:
        self.in_order = False
        self.notes.append(f"{what} stand in another order than in gold")

    def line(self) -> str:
        """`row labels: differs (6 of 7 identical, 1 differs)`."""
        said = [f"{self.identical} of {self.gold} identical"]
        if self.accepted_items:
            said.append(f"{self.accepted_items} accepted (" + ", ".join(
                f"{entry} {count}" for entry, count in sorted(self.accepted.items())) + ")")
        if self.differs:
            said.append(f"{self.differs} differ" + ("s" if self.differs == 1 else ""))
        if self.extra:
            said.append(f"{self.extra} more than gold has")
        if not self.in_order:
            said.append("in another order")
        return f"{WORDS[self.name]}: {self.verdict} ({', '.join(said)})"


def texts(name: str, gold: Iterable[str], candidate: Iterable[str],
          accept: Accept | None = None) -> Part:
    """A part that is a list of texts (titles, footnotes): the n-th text of gold against
    the n-th of the candidate."""
    ours, theirs = [str(text) for text in gold], [str(text) for text in candidate]
    part = Part(name)
    word = WORDS[name][:-1]
    for number, text in enumerate(ours, start=1):
        part.judge(text, theirs[number - 1] if number <= len(theirs) else None, accept,
                   f"{word} {number}")
    for number, text in enumerate(theirs[len(ours):], start=len(ours) + 1):
        part.more(text, f"{word} {number}")
    return part


def strictest(verdicts: Iterable[str]) -> str:
    """The strictest of some verdicts; `identical` for none."""
    return max(verdicts, key=VERDICTS.index, default=IDENTICAL)


def differing(parts: dict[str, Part]) -> list[str]:
    """The parts that give an output its verdict: those with the strictest verdict, when
    that is not `identical`."""
    worst = strictest(part.verdict for part in parts.values())
    return [] if worst == IDENTICAL else [name for name in PARTS
                                          if name in parts and parts[name].verdict == worst]


def total(parts: Iterable[dict[str, Part]]) -> dict[str, Part]:
    """The counts of several outputs, part by part."""
    summed = {name: Part(name) for name in PARTS}
    for one in parts:
        for name, part in one.items():
            into = summed[name]
            into.gold += part.gold
            into.identical += part.identical
            into.differs += part.differs
            into.extra += part.extra
            into.in_order = into.in_order and part.in_order
            into.accepted = dict(Counter(into.accepted) + Counter(part.accepted))
    return summed
