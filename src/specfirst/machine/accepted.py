"""Accepted text differences: a verdict for a text of an output against the delivered one.

Issue #43, ADR-032 (decisions 1 and 2). A build names things its own way: an
arm by its code where the delivered table has its name, "10mg" where it has
"10 mg", a footnote in other words. The catalogue of accepted text
differences (`standard/accepted@<n>/accepted.yaml`, a version of the
standard) is the closed list of the kinds of such a difference that are
accepted; the rule of each entry is a function of this module, named by the
entry's ID (`RULES`). `load` refuses a catalogue and a code that do not list
the same entries, so no entry can be named that the catalogue does not hold.

`verdict(catalogue, kind, delivered, built, arms)` gives one of

    identical   the texts are equal without their blanks (how labels, titles
                and cells have been compared since real-5a);
    accepted    they are equal under the entries the verdict names: one entry,
                or the fewest in the catalogue's order when one is not enough;
    differs     anything else, with the reason.

Before any entry is tried the facts of the two texts are read (`facts`), and a
fact that differs is never accepted (the header rule of the issue, and its
like for footnotes and population lines):

    column      the arms named (by the arm map: code and name), the doses (a
                number with a unit of the catalogue) and the count with its
                letter ("N=86", "N: 86" and "n=86" are two facts);
    footnote    the analysis sets with the qualifiers the footnote holds,
                the methods, the arms (the dose levels of the vocabulary, and
                the arms of the map), the doses, the counts with their letter,
                the numbers, the marks (`marks_of`) and how many negations
                stand outside the wordings of the vocabularies; the
                footnote's own marker ("[1]", "[a]", "(a)", "a)", "*",
                "Note:") must be the same and is no number;
    population  the analysis sets, the methods, the numbers, the marks and
                the negations; an analysis set is named by its name alone.

A number is read where it touches letters ("Week24" holds 24), with a point
before its first digit (".05" is 0.05), with commas between groups of three
digits after a first group that does not begin with 0 ("1,000" is 1000;
"0,050" is 0, a comma and 050), and as written when it has two points or more
("14.3.01"). The sign and the relation written before it are part of it,
across any blank ("<= -4", "p<0.05", a minus sign or a dash of a PDF, "+/-"
the plus-minus sign), unless the dash joins it to a letter, a digit or a
bracket before ("1-5" is a range). The numbers of a footnote are compared in
the order each first stands ("2:1" is not "1:2"). In a footnote the name of
an analysis set is read wherever it stands ("Analysis population: Safety"),
and so is every qualifier of the list ("subjects evaluable for safety" is not
the safety population); a word joined to an abbreviation by a hyphen
("m-ITT") or written onto it in lower case ("mITT"), or the name of another
set after an abbreviation ("ITT completers"), names another set. A word
written in the possessive is read without its "'s" ("Dunnett's" is Dunnett),
"n't" and "cannot" as "not", a letter without its diacritics. A wording that
stands inside a longer one is not read again ("not adjusted for multiplicity"
holds no "adjusted for multiplicity"); two that only overlap are both read
("Clopper-Pearson chi-square"). Dose levels joined by "and" or "or" before
the word they share are each read ("the high and low doses").

What the readers do not take is compared as it stands (`marks_of`, review of
issue #43, pass 3; pass 4, F23): the numbers, every mark that may carry a value
and the words of the catalogue's `relation_words` and `number_words` outside
the wordings of the vocabularies, in one sequence, in their order; a word of a
relation after "or" is read with it ("4 points or more", a bound after its
number, is not "4 points more than at baseline"; pass 5, F27). A form of a
sign, a bound or a relation the readers miss ("0.05 > p", "1e-3", "less than",
"4 or more" against "more than 4") thus makes the texts differ: the comparison
fails toward `differs` (lesson 214). So does a range written with a dash
against one written in words.

What the rules do not see (the limit of the catalogue; ADR-032, decision 1):
a word that no vocabulary and no list names. The terms of a model, a method or
an analysis set the vocabularies do not list, a qualifier they do not list, a
relation, a sign or a number in a word the lists lack ("than", "percent") and a
word misspelt are not read, so two footnotes that differ only by such words are
accepted. A word of a relation after "and" is read apart from it, so "4 points
and more", a bound, is "4 points more than at baseline" (review of issue #43,
pass 6, F33). A number said again is read once, where it first stands, so a
bound, a sign, a mark or a word of the lists around it where it stands again is
not read (BACKLOG i43.read-once). A comma before three digits after a first group of one to three
digits, the first not 0, joins groups of three, so "1,500" written with a
decimal comma is 1500. A count is read with "=", ":" or a blank between its
letter and its digits: "N86" and "N (86)" are no count. Facts are read, not the
roles they stand in: two sets, methods or arms named in exchanged roles, and a
negation or a qualifier that moves, are the same facts. Brackets are
punctuation, not the ends of an interval; a marker `_MARKER` does not read is
no marker; "MITT" in capitals names no set. A footnote without any fact is
never accepted as reworded: a script cannot decide it. A qualifier names no
set: it must be the same, but it is no such fact (pass 6, F32).
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from itertools import combinations
from pathlib import Path

DEFAULT = "accepted@1"
FILE = "accepted.yaml"
KINDS = ("title", "column", "population", "footnote")
IDENTICAL, ACCEPTED, DIFFERS = "identical", "accepted", "differs"
STATUSES = (IDENTICAL, ACCEPTED, DIFFERS)
# The reasons of a `differs`: a fact that is never accepted, or the text itself.
REASONS = ("arm", "dose", "n", "analysis_set", "method", "number", "mark", "negation",
           "marker", "text")
_LABEL = re.compile(r"^accepted@([1-9][0-9]*)$")
# Punctuation that carries no value in a title. The dashes and quotes a PDF may hold
# are written by code point (R10; lesson 25).
_SOFT = frozenset(".,;:!?'\"()[]{}-_/\\" + "".join(
    chr(point) for point in (0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2018, 0x2019,
                             0x201C, 0x201D)))
# A number of a title, as written: with the marks between its digits, and a point before
# its first digit (".05" is not "05"; review of issue #43, F2).
_TITLE_NUMBER = re.compile(r"(?<![0-9])\.?\d+(?:[.,:/-]\d+)*")
# A number of a footnote or a population line (module docstring): groups of three digits
# joined by commas after a first group that does not begin with 0 ("0,050" holds a decimal
# comma; review of issue #43, pass 5, F29), a dotted identifier (two points or more), a
# decimal (also without a digit before its point), an integer. A letter before or after it
# does not hide it.
_NUMBER = re.compile(r"(?<![0-9.])(?:(?P<grouped>[1-9]\d{0,2}(?:,\d{3})+(?:\.\d+)?)(?![0-9])"
                     r"|(?P<dotted>\d+(?:\.\d+){2,})|(?P<value>\d*\.\d+|\d+))")
# A count with its letter: "N=86", "n: 86", "(N 86)", "N 86" (review of issue #43, pass 3,
# F21; pass 4).
_COUNT = re.compile(r"\(?\s*(?<![A-Za-z0-9])([Nn])(?:\s*[=:]\s*|\s+(?=\d))(\d+)\s*\)?")
# The label a footnote's qualifiers of a set take among its sets (`facts`).
_QUALIFIED = "qualified: "
# A footnote's own marker: a bracketed label ("[1]", "[a]"), asterisks or daggers, "Note:"
# (review of issue #43, pass 2, F16).
# "(a)", "a)" and "Notes:" in any case too (pass 3, F20, F22).
_MARKER = re.compile(r"^\s*(\[[A-Za-z0-9]{1,3}\]|\([A-Za-z0-9]{1,3}\)|[A-Za-z0-9]{1,2}\)|[*"
                     + chr(0x2020) + chr(0x2021) + r"]+|(?i:notes?)\s*:)\s*")
# The marks a number's sign may be written with: a hyphen, the dashes of a PDF, the minus
# sign (review of issue #43, pass 2, F12).
_MINUS = frozenset("-" + "".join(chr(point) for point in (0x2010, 0x2011, 0x2012, 0x2013,
                                                          0x2014, 0x2212)))
_RELATION_MARKS = frozenset("<>=" + chr(0x2264) + chr(0x2265))
_RELATIONS = {"<": "<", ">": ">", "<=": "<=", "=<": "<=", chr(0x2264): "<=", ">=": ">=",
              "=>": ">=", chr(0x2265): ">=", "=": "", "==": ""}
# The plus-minus and the minus-plus signs; "+/-", "+-", "-/+" and "-+" are read as them
# (review of issue #43, pass 3, F18).
_PLUS_MINUS = {chr(0xB1): "+-", chr(0x2213): "-+"}
# Characters that take no room: read as blanks (str.isspace takes the others).
_INVISIBLE = frozenset(chr(point) for point in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF))
# The marks that may stand between a number and the relation or sign before it.
_SIGN_MARKS = frozenset("+/") | _MINUS | _RELATION_MARKS | frozenset(_PLUS_MINUS)
# What a footnote or a population line holds besides the facts the readers take, compared
# as it stands (`marks_of`; review of issue #43, pass 3): punctuation that carries no
# value is not part of it.
_NEUTRAL = frozenset(".,;:()[]{}'\"" + "".join(chr(point) for point in (0x2018, 0x2019,
                                                                         0x201C, 0x201D)))
# The marks written in more than one way, each read as one (`marks_of`): the plus-minus and
# the minus-plus signs, "<=", ">=", "!=", "==".
_MARK_FORMS = ((r"\+\s*/?\s*-", chr(0xB1)), (r"-\s*/?\s*\+", chr(0x2213)),
               (r"<\s*=|=\s*<", chr(0x2264)), (r">\s*=|=\s*>", chr(0x2265)),
               (r"!\s*=", chr(0x2260)), (r"=\s*=", "="))
# The words of a text as `_words` reads them.
_WORD = re.compile(r"[a-z0-9+%]+")


class AcceptedError(ValueError):
    """The catalogue cannot be read, or a text is asked about that it has no kind for."""


@dataclass(frozen=True)
class Arm:
    """One arm of a study, as its design names it: the code and the name."""

    code: str
    name: str


@dataclass(frozen=True)
class Verdict:
    status: str  # identical | accepted | differs
    entries: tuple[str, ...] = ()  # accepted: the entries it needed, in the catalogue's order
    reason: str = ""  # differs: one of REASONS
    # differs: every fact that differs, the reason first (a proof of a class reads it)
    facts: tuple[str, ...] = field(default=(), compare=False)


@dataclass(frozen=True)
class Entry:
    id: str
    kinds: tuple[str, ...]
    statement: str
    sources: tuple[str, ...]


@dataclass(frozen=True)
class Catalogue:
    label: str
    entries: tuple[Entry, ...]
    units: tuple[str, ...]  # as the catalogue writes them, the longest first
    set_words: tuple[tuple[str, ...], ...]  # each the words of one set word
    qualifiers: tuple[str, ...]
    # (term, the names as words, the abbreviations as written)
    sets: tuple[tuple[str, tuple[tuple[str, ...], ...], tuple[str, ...]], ...]
    methods: tuple[tuple[str, tuple[tuple[str, ...], ...]], ...]  # (term, wordings as words)
    levels: tuple[tuple[str, tuple[tuple[str, ...], ...]], ...] = ()  # the dose levels
    negations: tuple[str, ...] = ()  # the words that turn a statement round
    # the words of a relation or a sign, and the words of a number (`marks_of`; review of
    # issue #43, pass 4, F25)
    relation_words: tuple[str, ...] = ()
    number_words: tuple[str, ...] = ()

    def entry_ids(self, kind: str) -> list[str]:
        return [entry.id for entry in self.entries if kind in entry.kinds]


# ---- reading a text ---------------------------------------------------------------------


def squeeze(text: str) -> str:
    """A text without blanks."""
    return "".join(text.split())


def _folded(text: str) -> str:
    """A text with its letters' diacritics taken off and its compatibility forms folded
    ("Scheffe" with an acute accent is Scheffe, a no-break space a blank, a superscript
    digit a digit; review of issue #43, pass 3, F20). The stroke that negates a relation is
    kept as a "!" before it: U+2260 is "!=", U+226E "!<" (pass 4, F24)."""
    found: list[str] = []
    for char in unicodedata.normalize("NFKD", text):
        if char == chr(0x338) and found:
            found.insert(len(found) - 1, "!")
        elif not unicodedata.combining(char):
            found.append(char)
    return "".join(found)


def typeset_folded(text: str) -> str:
    """A text without what a PDF's typesetting adds, as the catalogue reads it: its
    compatibility forms and diacritics folded (`_folded`: a ligature is its letters), the
    typographic quotes the plain ones, the dashes and the minus sign a hyphen (`_MINUS`).
    What a quoted proof finds a footnote on a page by (real-4, S5)."""
    plain = _folded(text).translate({0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"'})
    return "".join("-" if char in _MINUS else char for char in plain)


def _plain(text: str) -> str:
    """The text the words are read from: no case, no diacritics, a possessive without its
    "'s" ("Dunnett's" is dunnett; review of issue #43, pass 2, F14), "n't" and "cannot" as
    "not" (pass 3, F20), another apostrophe dropped."""
    plain = _folded(text).casefold().replace(chr(0x2019), "'")
    plain = re.sub(r"(?<=[a-z])n't(?![a-z0-9])", " not", plain)
    plain = re.sub(r"(?<![a-z0-9])cannot(?![a-z0-9])", "can not", plain)
    return re.sub(r"(?<=[a-z0-9])'s(?![a-z0-9])", "", plain).replace("'", "")


def _words(text: str) -> list[str]:
    """The words of a text for the vocabularies (`_plain`), every other mark a blank
    ("Pearson's Chi-Square" is pearson chi square)."""
    return _WORD.findall(_plain(text))


def _number(text: str) -> str:
    value = Decimal(text).normalize()
    return format(value, "f") if value != 0 else "0"


def _blanks_before(text: str, at: int) -> int:
    """Where the blanks before `at` start: any blank, a no-break or a thin space too, and
    the characters that take no room (review of issue #43, pass 3, F18)."""
    while at > 0 and (text[at - 1].isspace() or text[at - 1] in _INVISIBLE):
        at -= 1
    return at


def _written_before(text: str, at: int) -> tuple[str, int]:
    """The relation and the sign written before the number at `at`, as one mark ("<=-",
    "<", "-", "+-" or ""), and where they start.

    The marks before the number are read back over any blank between them (`_SIGN_MARKS`;
    review of issue #43, pass 2, F12; pass 3, F18). A dash, a minus sign or a hyphen right
    before the digits is no sign when a letter, a digit or a closing bracket stands right
    before it ("1-5" is a range, "x-2" a name). The plus-minus sign, "+/-" and "+-" are
    "+-"; the minus-plus sign, "-/+" and "-+" are "-+"; a plus alone is no sign. Marks that
    are none of these ("/-", "<>") are kept as written: such a number equals only a number
    written with the same marks.
    """
    start = _blanks_before(text, at)
    if start == at and start > 1 and text[start - 1] in _MINUS and (
            text[start - 2].isalnum() or text[start - 2] in ")]}"):
        return "", at
    marks = []
    while start > 0 and text[start - 1] in _SIGN_MARKS:
        marks.append(text[start - 1])
        start = _blanks_before(text, start - 1)
    if not marks:
        return "", at
    written = "".join("-" if char in _MINUS else _PLUS_MINUS.get(char, char)
                      for char in reversed(marks))
    written = written.replace("+/-", "+-").replace("-/+", "-+")
    sign = next((ending for ending in ("+-", "-+", "-", "+") if written.endswith(ending)), "")
    relation = written[:len(written) - len(sign)]
    if relation and relation not in _RELATIONS:
        return written, start  # unread marks, kept as written
    return _RELATIONS.get(relation, "") + ("" if sign == "+" else sign), start


def numbers_of(text: str) -> tuple[str, ...]:
    """The numbers of a text (`_NUMBER`) in the order each first stands, each as its
    value with the relation and the sign written before it (`_written_before`): "0.50"
    and ".5" are "0.5", "1,000" is "1000", "p < .05" is "<0.05"; a dotted identifier
    ("14.3.01") as written. A number said again is read once."""
    found: dict[str, None] = {}
    for match in _NUMBER.finditer(text):
        if match.group("dotted"):
            found.setdefault(match.group("dotted"))
            continue
        written = (match.group("grouped") or match.group("value")).replace(",", "")
        mark, _ = _written_before(text, match.start())
        if Decimal(written) == 0:
            mark = mark.replace("+-", "").replace("-+", "").replace("-", "")
        found.setdefault(mark + _number(written))
    return tuple(found)


def _phrases(words: list[str], wordings: Iterable[tuple[str, tuple[str, ...]]]
             ) -> list[tuple[int, int, str]]:
    """Where the wordings stand in the words: (start, end, term). A wording that stands
    inside a longer one found there is not read ("not adjusted for multiplicity" holds
    no "adjusted for multiplicity"); two that only overlap are both read
    ("Clopper-Pearson chi-square"; review of issue #43, pass 2, F16)."""
    spots = set()
    for term, wording in wordings:
        size = len(wording)
        for start in range(len(words) - size + 1):
            if tuple(words[start:start + size]) == wording:
                spots.add((start, start + size, term))
    return sorted(spot for spot in spots
                  if not any(other[0] <= spot[0] and spot[1] <= other[1]
                             and other[1] - other[0] > spot[1] - spot[0]
                             for other in spots))


def methods_of(catalogue: Catalogue, text: str) -> frozenset[str]:
    """The methods of the vocabulary a text names."""
    wordings = [(term, wording) for term, group in catalogue.methods for wording in group]
    return frozenset(term for _, _, term in _phrases(_words(text), wordings))


def levels_of(catalogue: Catalogue, text: str) -> frozenset[str]:
    """The dose levels of the vocabulary a text names ("high dose", "placebo"). Levels
    joined by "and" or "or" before the word their wordings share are each read ("the
    high and low doses"; review of issue #43, pass 2, F16)."""
    wordings = [(term, wording) for term, group in catalogue.levels for wording in group]
    words = _words(text)
    found = {term for _, _, term in _phrases(words, wordings)}
    heads: dict[str, dict[str, str]] = {}  # the shared last word: its first words' terms
    for term, wording in wordings:
        if len(wording) == 2:
            heads.setdefault(wording[1], {})[wording[0]] = term
    for at, word in enumerate(words):
        shared = word if word in heads else (
            word[:-1] if word.endswith("s") and word[:-1] in heads else None)
        if shared is None:
            continue
        back = at - 1
        while back >= 0 and (words[back] in heads[shared] or words[back] in ("and", "or")):
            if words[back] in heads[shared]:
                found.add(heads[shared][words[back]])
            back -= 1
    return frozenset(found)


def _taken(catalogue: Catalogue, words: list[str]) -> set[int]:
    """Where the words of the wordings of the vocabularies stand (methods, set names, dose
    levels)."""
    wordings = [(term, wording) for term, group in catalogue.methods for wording in group]
    wordings += [(term, name) for term, group, _ in catalogue.sets for name in group]
    wordings += [(term, wording) for term, group in catalogue.levels for wording in group]
    return {at for start, end, _ in _phrases(words, wordings) for at in range(start, end)}


def negations_of(catalogue: Catalogue, text: str) -> int:
    """How many negations a text holds outside the wordings of the vocabularies ("not
    adjusted for multiplicity" is a method, and its "not" is not counted again)."""
    words = _words(text)
    taken = _taken(catalogue, words)
    return sum(1 for at, word in enumerate(words)
               if at not in taken and word in catalogue.negations)


def qualifiers_of(catalogue: Catalogue, text: str) -> tuple[str, ...]:
    """The qualifiers of the list a text holds, wherever they stand, sorted (review of
    issue #43, pass 3, F19: "subjects evaluable for safety" is no safety population)."""
    return tuple(sorted(word for word in _words(text) if word in catalogue.qualifiers))


def marks_of(catalogue: Catalogue, text: str) -> tuple[str, ...]:
    """What a footnote or a population line holds besides the facts the readers take,
    compared as it stands: its numbers, its marks and its words of a relation, a sign or a
    number, in one sequence, in the order they stand (review of issue #43, pass 3; pass 4,
    F23: "4 or more" is not "more than 4", a percent or a "minus" moved to another number
    is another text).

    A number is its value (`numbers_of`), once, where it first stands; the digits after a
    comma between digits stand as written ("0,05" is not "0,5", "0,050" is not "50"),
    unless the comma joins groups of three after a first group that does not begin with 0
    ("1,000" is 1000). A mark is any character
    but a letter, a digit, a blank and the punctuation of `_NEUTRAL`: a hyphen between two
    letters is part of a word, so is a plus written onto a word with no digit after it (the
    instrument "CIBIC+"), and a comma between two digits is a mark; the dashes are one
    hyphen, "+/-" and "+-" the plus-minus sign, "<=" and "=<" one relation, "!=" one, "=="
    is "=" (`_MARK_FORMS`). A word is one of the catalogue's `relation_words` or
    `number_words` outside the wordings of the vocabularies ("least squares" is a method);
    a word of `relation_words` after "or" is read with it ("or more", "or less": a bound
    after its number; pass 5, F27), and "less" with no "than" after it and no "or" before
    it is the word "minus" (a difference: the CSR's "minus" and our "less" of the change
    from baseline). So a sign, a relation or a bound in a form the readers do not read
    ("1e-3", "0.05 > p", "less than or equal to") still differs from a text without it,
    wherever it stands: the verdict fails toward `differs` (lesson 214).
    """
    base = _plain(text)
    plain = "".join("-" if char in _MINUS else char for char in base)
    for pattern, mark in _MARK_FORMS:  # the length kept: a place in `plain` is one in `base`
        plain = re.sub(pattern, lambda match, mark=mark: mark.ljust(len(match.group())), plain)
    found: list[tuple[int, str]] = []
    numbers: set[str] = set()
    inside: set[int] = set()
    for match in _NUMBER.finditer(plain):
        inside.update(range(*match.span()))
        written = match.group("dotted") or match.group("grouped") or match.group("value")
        at = match.start()
        if match.group("dotted") or (at > 1 and plain[at - 1] == "," and plain[at - 2].isdigit()):
            number = written
        else:
            number = _number(written.replace(",", ""))
        if number not in numbers:
            numbers.add(number)
            found.append((at, number))
    for at, char in enumerate(plain):
        if at in inside or char.isalnum() or char.isspace() or char in _INVISIBLE:
            continue
        between = 0 < at < len(plain) - 1
        if char == "-" and between and plain[at - 1].isalpha() and plain[at + 1].isalpha():
            continue  # a hyphen inside a word
        if char == "+" and at and plain[at - 1].isalpha() and not plain[
                at + 1:].lstrip()[:1].isdigit():
            continue  # a plus written onto a word, a name ("CIBIC+")
        if char == "," and between and plain[at - 1].isdigit() and plain[at + 1].isdigit():
            found.append((at, char))  # a decimal comma, or digits joined: not a list
        elif char not in _NEUTRAL:
            found.append((at, char))
    spots = list(_WORD.finditer(base))
    words = [spot.group() for spot in spots]
    taken = _taken(catalogue, words)
    for at, spot in enumerate(spots):
        word = spot.group()
        if at in taken or (word not in catalogue.relation_words
                           and word not in catalogue.number_words):
            continue
        if words[at - 1:at] == ["or"] and word in catalogue.relation_words:
            word = "or " + word  # a bound after its number, "4 or more" (pass 5, F27)
        elif word == "less" and words[at + 1:at + 2] != ["than"]:
            word = "minus"  # a difference, not a bound
        found.append((spot.start(), word))
    return tuple(token for _, token in sorted(found, key=lambda item: item[0]))


def _without_set_words(catalogue: Catalogue, words: list[str]) -> list[str]:
    """The words, every set word ("population", "analysis set") taken out."""
    left, at = [], 0
    ordered = sorted(catalogue.set_words, key=lambda word: -len(word))
    while at < len(words):
        size = next((len(word) for word in ordered if tuple(words[at:at + len(word)]) == word),
                    0)
        if size:
            at += size
        else:
            left.append(words[at])
            at += 1
    return left


def sets_of(catalogue: Catalogue, text: str, alone: bool = False) -> frozenset[str]:
    """The analysis sets a text names.

    An abbreviation counts anywhere, as written or in lower case; a word joined
    to it by a hyphen ("m-ITT"), one or two lower-case letters written onto it
    ("mITT"), or the name of another set after it ("ITT completers") makes another
    set, which equals no term (review of issue #43, F3; pass 2, F13; pass 3, F20).
    `alone` (a population line): a qualifier of the list before or after an
    abbreviation makes another set too, and what is left of the line, its
    abbreviations and its set words taken away, is one name or nothing (a name is
    read before the set words around it); any other word makes another set, which
    equals no term. Otherwise (a footnote) a name counts wherever it stands, with
    or without a set word ("Analysis population: Safety", "the safety and
    per-protocol populations"), and the qualifiers of the list are read wherever
    they stand, apart (`qualifiers_of`, held by `facts`; pass 3, F19).
    """
    names = [(term, name) for term, group, _ in catalogue.sets for name in group]
    found = set()
    rest = text
    places = []
    for term, _, abbreviations in catalogue.sets:
        for abbreviation in abbreviations:
            written = rf"(?<![A-Za-z0-9])(?P<glued>[a-z]{{1,2}})?{re.escape(abbreviation)}"
            places += [(match.start(), match.end(), term, match.group("glued") or "")
                       for match in re.finditer(written + r"(?![A-Za-z0-9])", text)]
            if abbreviation.lower() != abbreviation:
                places += [(match.start(), match.end(), term, "") for match in re.finditer(
                    rf"(?<![A-Za-z0-9]){re.escape(abbreviation.lower())}(?![A-Za-z0-9])",
                    text)]
    for start, end, term, glued in sorted(places, reverse=True):
        before, after = _words(text[:start]), _words(text[end:])
        label = term
        joined = start > 1 and text[start - 1] in _MINUS and text[start - 2].isalnum()
        if glued:
            label = f"{glued} {label}"
        elif before and (joined or (alone and before[-1] in catalogue.qualifiers)):
            label = f"{before[-1]} {label}"
        following = [other for other, name in sorted(names, key=lambda item: -len(item[1]))
                     if tuple(after[:len(name)]) == name]
        if following and following[0] != term:
            label = f"{label} {following[0]}"
        elif alone and after and after[0] in catalogue.qualifiers:
            label = f"{label} {after[0]}"
        found.add(label)
        rest = rest[:start] + " " + rest[end:]
    words = _words(rest)
    if alone:
        # A name first, then the set words around it: "analysis set" is a set word and
        # "full analysis" a name, so "Full Analysis Set" is the name and the set word "set".
        spots = _phrases(words, names)
        if len(spots) == 1:
            start, end, term = spots[0]
            if not (_without_set_words(catalogue, words[:start])
                    or _without_set_words(catalogue, words[end:])):
                return frozenset(found | {term})
        left = _without_set_words(catalogue, words)
        if left:
            named = {term for term, name in names if name == tuple(left)}
            found |= named or {" ".join(left)}  # another set, which equals no term
        return frozenset(found)
    found |= {term for _, _, term in _phrases(words, names)}
    return frozenset(found)


def _dose_pattern(catalogue: Catalogue) -> re.Pattern:
    units = "|".join(re.escape(unit) for unit in catalogue.units)
    # a dose with a point before its first digit too (".5 mg"; review of issue #43, F9)
    return re.compile(rf"(?<![A-Za-z0-9.])(\d*\.\d+|\d+)\s*({units})(?![A-Za-z0-9/])",
                      re.IGNORECASE)


def _unit(catalogue: Catalogue, written: str) -> str:
    return next(unit for unit in catalogue.units if unit.casefold() == written.casefold())


def doses_of(catalogue: Catalogue, text: str) -> frozenset[str]:
    """The doses of a column label, each "<number> <unit>"."""
    return frozenset(f"{_number(number)} {_unit(catalogue, unit)}"
                     for number, unit in _dose_pattern(catalogue).findall(text))


def without_neutral(text: str) -> str:
    """A text without its blanks and the punctuation that carries no value (`_NEUTRAL`, as
    `marks_of` leaves it out), its letters as they stand: what the cell proof as_printed
    compares besides `marks_of` (ADR-032, amendment of 2026-12-13 by real-4)."""
    return "".join(char for char in text
                   if not char.isspace() and char not in _INVISIBLE and char not in _NEUTRAL)


def counts_of(text: str) -> frozenset[str]:
    """The counts a column label states, each with its letter: "N=86" (the number of
    subjects of the column) is not "n=86" (review of issue #43, F5)."""
    return frozenset(f"{letter}={int(number)}" for letter, number in _COUNT.findall(text))


def _code_pattern(code: str) -> re.Pattern:
    return re.compile(rf"(?<![A-Za-z0-9_]){re.escape(code)}(?![A-Za-z0-9_])")


def with_names(text: str, arms: Sequence[Arm]) -> str:
    """A column label with every arm code replaced by its arm's name (a longer code first)."""
    for arm in sorted(arms, key=lambda arm: (-len(arm.code), arm.code)):
        if arm.code and arm.code != arm.name:
            text = _code_pattern(arm.code).sub(lambda _, name=arm.name: name, text)
    return text


def _dosed(catalogue: Catalogue, text: str) -> str:
    """A text with every dose written "<number> <unit>"."""
    return _dose_pattern(catalogue).sub(
        lambda match: f"{_number(match.group(1))} {_unit(catalogue, match.group(2))}", text)


def arms_of(catalogue: Catalogue, text: str, arms: Sequence[Arm]) -> frozenset[str]:
    """The arms a column label names, by code or by name: their names. A name that holds
    a dose is found however the dose is written ("Drug X 10mg")."""
    named = _dosed(catalogue, with_names(text, arms))
    names = [(arm.name, tuple(_words(_dosed(catalogue, arm.name)))) for arm in arms if arm.name]
    return frozenset(term for _, _, term in _phrases(_words(named), names))


def footnote_body(text: str) -> str:
    """A footnote without its marker ("[1]", "a)", "Note:"), which `facts` reads apart."""
    marker = _MARKER.match(text)
    return text[marker.end():] if marker else text


def facts(catalogue: Catalogue, kind: str, text: str, arms: Sequence[Arm] = ()) -> dict:
    """What a text states that may never differ (module docstring)."""
    if kind == "column":
        named = with_names(text, arms)
        return {"arm": arms_of(catalogue, text, arms), "dose": doses_of(catalogue, named),
                "n": counts_of(named)}
    if kind in ("footnote", "population"):
        marker = _MARKER.match(text) if kind == "footnote" else None
        body = text[marker.end():] if marker else text
        label = marker.group(1) if marker else ""
        found = {"marker": "Note:" if label.endswith(":") else label,  # "NOTE:", "Notes:"
                 "analysis_set": sets_of(catalogue, body, alone=kind == "population"),
                 "method": methods_of(catalogue, body), "number": numbers_of(body),
                 "mark": marks_of(catalogue, body),
                 "negation": negations_of(catalogue, body)}
        if kind == "footnote":
            # A qualifier anywhere is a fact of the footnote's sets (pass 3, F19).
            qualifiers = qualifiers_of(catalogue, body)
            if qualifiers:
                found["analysis_set"] |= {_QUALIFIED + " ".join(qualifiers)}
            # An arm by its code is its arm's name (review of issue #43, pass 2, F16).
            named = with_names(body, arms)
            found["arm"] = levels_of(catalogue, named) | arms_of(catalogue, body, arms)
            found["dose"] = doses_of(catalogue, named)
            found["n"] = counts_of(named)
        return found
    if kind == "title":
        return {"number": _title_numbers(text)}
    raise AcceptedError(f"'{kind}' is no kind of part ({', '.join(KINDS)})")


# ---- the rules of the entries -----------------------------------------------------------
#
# A rule turns a text into the form under which two texts that the entry accepts are
# equal without their blanks. Rules are applied in the catalogue's order.

Rule = Callable[[Catalogue, str, Sequence[Arm]], str]


def _arm_code_vs_name(catalogue: Catalogue, text: str, arms: Sequence[Arm]) -> str:
    return with_names(text, arms)


def _same_dose_and_n(catalogue: Catalogue, text: str, arms: Sequence[Arm]) -> str:
    return _COUNT.sub(lambda match: f" ({match.group(1)}={int(match.group(2))}) ",
                      _dosed(catalogue, text))


def _case_and_punctuation(catalogue: Catalogue, text: str, arms: Sequence[Arm]) -> str:
    def plain(part: str) -> str:
        return "".join(c for c in part.casefold() if c not in _SOFT and not c.isspace())

    made, at = [], 0
    for match in _TITLE_NUMBER.finditer(text):
        # The relation and the sign before a number are part of it (`_written_before`).
        mark, start = _written_before(text, match.start())
        start = max(start, at)
        made += [plain(text[at:start]), "<" + mark + match.group() + ">"]
        at = match.end()
    return "".join([*made, plain(text[at:])])


def _title_numbers(text: str) -> tuple[str, ...]:
    """The numbers of a title as written, each with the relation and the sign before it."""
    return tuple(_written_before(text, match.start())[0] + match.group()
                 for match in _TITLE_NUMBER.finditer(text))


def _fact_form(found: dict) -> str:
    # the numbers in their order (`numbers_of`), every other fact a set
    return "|".join(f"{key}={','.join(found[key] if key == 'number' else sorted(found[key]))}"
                    for key in ("analysis_set", "method", "arm", "dose", "n", "number")
                    if key in found) + f"|negation={found['negation']}"


def _same_analysis_set(catalogue: Catalogue, text: str, arms: Sequence[Arm]) -> str:
    found = facts(catalogue, "population", text)
    terms = {term for term, _, _ in catalogue.sets}
    if (len(found["analysis_set"]) == 1 and found["analysis_set"] <= terms
            and not found["number"] and not found["method"]):
        return _fact_form(found)
    # names no set of the vocabulary ("screened", "modified safety"), or more than a set:
    # equal to nothing but itself
    return text


def _footnote_reworded(catalogue: Catalogue, text: str, arms: Sequence[Arm]) -> str:
    found = facts(catalogue, "footnote", text, arms)
    # A qualifier names no set: it must be the same, but it is no fact the rule can hold
    # (review of issue #43, pass 6, F32).
    sets = {term for term in found["analysis_set"] if not term.startswith(_QUALIFIED)}
    if sets or any(found[key] for key in ("method", "arm", "dose", "number")):
        return found["marker"] + "|" + _fact_form(found)
    return text  # no fact a script can hold: never accepted as reworded


RULES: dict[str, Rule] = {
    "arm_code_vs_name": _arm_code_vs_name,
    "same_dose_and_n": _same_dose_and_n,
    "case_and_punctuation": _case_and_punctuation,
    "same_analysis_set": _same_analysis_set,
    "footnote_reworded": _footnote_reworded,
}
# The facts of a kind, in the order a difference is reported.
_NEVER = {"column": ("arm", "dose", "n"),
          "footnote": ("marker", "analysis_set", "method", "arm", "dose", "n", "number",
                       "mark", "negation"),
          "population": ("analysis_set", "method", "number", "mark", "negation"),
          "title": ("number",)}


def verdict(catalogue: Catalogue, kind: str, delivered: str, built: str,
            arms: Sequence[Arm] = ()) -> Verdict:
    """The verdict for a built text against the delivered one (module docstring)."""
    if kind not in KINDS:
        raise AcceptedError(f"'{kind}' is no kind of part ({', '.join(KINDS)})")
    if squeeze(delivered) == squeeze(built):
        return Verdict(IDENTICAL)
    theirs, ours = facts(catalogue, kind, delivered, arms), facts(catalogue, kind, built, arms)
    differing = tuple(fact for fact in _NEVER[kind] if theirs[fact] != ours[fact])
    if differing:
        return Verdict(DIFFERS, reason=differing[0], facts=differing)
    applicable = catalogue.entry_ids(kind)
    for size in range(1, len(applicable) + 1):
        for chosen in combinations(applicable, size):
            one, other = delivered, built
            for entry in chosen:
                one = RULES[entry](catalogue, one, arms)
                other = RULES[entry](catalogue, other, arms)
            if squeeze(one) == squeeze(other):
                return Verdict(ACCEPTED, entries=chosen)
    return Verdict(DIFFERS, reason="text")


def counts(verdicts: Iterable[Verdict]) -> dict[str, int]:
    """How many accepted verdicts name each entry, by entry."""
    found: Counter = Counter()
    for item in verdicts:
        if item.status == ACCEPTED:
            found.update(item.entries)
    return dict(sorted(found.items()))


# ---- loading ----------------------------------------------------------------------------


def folder(root: Path | None, label: str) -> Path:
    from specfirst.paths import repo_root

    if not _LABEL.match(label):
        raise AcceptedError(f"'{label}' is not a label of the catalogue (accepted@<n>)")
    return (root or repo_root()) / "standard" / label


def _texts(value: object, where: str, problems: list[str], empty: bool = False) -> tuple:
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip()
                                              for item in value) or not (value or empty):
        problems.append(f"{where}: expected a list of texts")
        return ()
    return tuple(item.strip() for item in value)


def parse(data: object, label: str) -> Catalogue:
    """A catalogue from the content of its file. Every problem is reported at once."""
    if not isinstance(data, dict):
        raise AcceptedError(f"{label}: expected a mapping")
    problems: list[str] = []
    unknown = sorted(set(data) - {"accepted", "kinds", "entries", "units", "analysis_sets",
                                  "methods", "dose_levels", "negations", "relation_words",
                                  "number_words"})
    if unknown:
        problems.append(f"unknown key {', '.join(unknown)}")
    if f"accepted@{data.get('accepted')}" != label:
        problems.append(f"the file says version {data.get('accepted')}, not {label}")
    if tuple(data.get("kinds") or ()) != KINDS:
        problems.append(f"'kinds' must be {', '.join(KINDS)}")
    entries = []
    for number, item in enumerate(data.get("entries") or []):
        where = f"entries[{number}]"
        if not isinstance(item, dict) or set(item) != {"id", "kinds", "statement", "sources"}:
            problems.append(f"{where}: an entry has exactly id, kinds, statement and sources")
            continue
        kinds = _texts(item["kinds"], f"{where}.kinds", problems)
        if set(kinds) - set(KINDS):
            problems.append(f"{where}: a kind is one of {', '.join(KINDS)}")
        if not isinstance(item["statement"], str) or not item["statement"].strip():
            problems.append(f"{where}: no statement")
        entries.append(Entry(str(item["id"]), kinds, " ".join(str(item["statement"]).split()),
                             _texts(item["sources"], f"{where}.sources", problems)))
    ids = [entry.id for entry in entries]
    if len(set(ids)) != len(ids):
        problems.append("an entry is listed twice")
    if set(ids) != set(RULES):
        missing, extra = sorted(set(RULES) - set(ids)), sorted(set(ids) - set(RULES))
        problems += [f"the code has a rule for {name}, which the catalogue does not list"
                     for name in missing]
        problems += [f"the entry {name} has no rule in specfirst.machine.accepted"
                     for name in extra]
    units = _texts(data.get("units"), "units", problems)
    sets = data.get("analysis_sets") if isinstance(data.get("analysis_sets"), dict) else {}
    if set(sets) != {"set_words", "qualifiers", "terms"} or not isinstance(sets.get("terms"),
                                                                           dict):
        problems.append("'analysis_sets' has exactly set_words, qualifiers and terms")
        sets = {"terms": {}}
    set_words = tuple(tuple(_words(word)) for word in _texts(
        sets.get("set_words"), "analysis_sets.set_words", problems))
    qualifiers = tuple(word.casefold() for word in _texts(
        sets.get("qualifiers"), "analysis_sets.qualifiers", problems, empty=True))
    terms = []
    for term, body in sets["terms"].items():
        where = f"analysis_sets.terms.{term}"
        if not isinstance(body, dict) or set(body) != {"names", "abbreviations", "source"}:
            problems.append(f"{where}: a term has exactly names, abbreviations and source")
            continue
        names = tuple(tuple(_words(name)) for name in _texts(body["names"], where, problems))
        terms.append((str(term), names, _texts(body["abbreviations"], where, problems,
                                               empty=True)))
    def worded(key: str) -> list[tuple[str, tuple[tuple[str, ...], ...]]]:
        found = []
        listed = data.get(key) if isinstance(data.get(key), dict) else {}
        if not listed:
            problems.append(f"'{key}' maps a term to its wordings and its source")
        for term, body in listed.items():
            where = f"{key}.{term}"
            if not isinstance(body, dict) or set(body) != {"wordings", "source"}:
                problems.append(f"{where}: a term has exactly wordings and source")
                continue
            found.append((str(term), tuple(dict.fromkeys(tuple(_words(wording)) for wording in
                                                         _texts(body["wordings"], where,
                                                                problems)))))
        return found

    methods, levels = worded("methods"), worded("dose_levels")
    negations = tuple(word.casefold() for word in _texts(data.get("negations"), "negations",
                                                         problems))
    said = {}
    for key in ("relation_words", "number_words"):
        said[key] = tuple(word.casefold() for word in _texts(data.get(key), key, problems))
        if any(_words(word) != [word] for word in said[key]):
            problems.append(f"'{key}' lists single words")
    for what, groups in (("analysis set", [(term, names) for term, names, _ in terms]),
                         ("method", methods), ("dose level", levels)):
        seen: dict[tuple[str, ...], str] = {}
        for term, wordings in groups:
            for wording in wordings:
                if seen.setdefault(wording, term) != term:
                    problems.append(f"the wording '{' '.join(wording)}' names the {what} "
                                    f"{seen[wording]} and {term}")
    if problems:
        raise AcceptedError(f"{label}: " + "; ".join(problems))
    return Catalogue(label, tuple(entries),
                     tuple(sorted(units, key=lambda unit: (-len(unit), unit))), set_words,
                     qualifiers, tuple(terms), tuple(methods), tuple(levels), negations,
                     said["relation_words"], said["number_words"])


def load(root: Path | None = None, label: str = DEFAULT) -> Catalogue:
    """The catalogue of a version, read from `standard/<label>/accepted.yaml`."""
    import yaml

    path = folder(root, label) / FILE
    try:
        with open(path, encoding="ascii") as handle:
            data = yaml.safe_load(handle)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise AcceptedError(f"{label}: {error}") from error
    return parse(data, label)
