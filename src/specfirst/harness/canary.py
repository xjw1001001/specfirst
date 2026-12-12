"""The canary scan (PLAN.md section 11.2; docs/decisions/ADR-010.md, decision 5).

What a reader must not see: of the kit, every file outside inputs/ (kit.yaml,
study.json, gold/, twin/); the store of model text (src/specfirst/gen/rewrites);
the seed of the kit; the private files of the run. A canary is a string of
that material that a reader can only have from there:

- planted: every private file of a run carries `planted(kit, name)`;
- drawn: a kit is written by the generator, named by the SHA-256 of its
  files and never patched, so no string can be planted in its gold. Every
  line of a protected text file, blanks collapsed, of at least MIN
  characters is a canary; a line longer than LONG gives its pieces of
  PIECE characters. A line or piece is dropped when it stands in what the
  reader may read or is meant to write: anywhere in the task folder, in an
  answer the oracle gives, in the reader's form of a gold decision record
  (its value, statement and citations as JSON), or when all but SLACK of
  its characters stand inside a statement of the gold decisions or an
  answer of the oracle (a reader writes those with words of its own
  around them). In a JSON source a line gives its raw pieces and the
  pieces of each of its strings decoded; the allow list is compared
  decoded as well, each of its strings on its own, and a raw piece that
  holds a JSON escape is dropped when the allow list holds it with its
  escapes undone (`undone`). A candidate is dropped too when the allow
  list holds its core: the candidate with the JSON syntax at its edges
  taken off (`core`: quotes and punctuation, never a key), its escapes
  undone, of MIN characters at least. A piece is compared raw only, never
  by its core (`raw_only`), in any source, when it starts at a quote and a
  colon or at a colon before a string's opening quote (in JSON a key's
  closing quote or its colon), or at a string's opening quote right after
  a colon (a key's value), through blanks and the brackets that open a
  list; or at or inside a string of at most PIECE characters, its escapes
  undone, that no colon follows (in JSON a short value or an element of a
  list, not a key). On the sweep of read-3a (tests/unit/
  test_canary_forms.py: values of 23, 28, 64 and 80 characters at the end
  of a line or second in a list, a task that gives the value bare or
  quoted in Markdown, YAML or JSON, the boundary at each of 80 offsets) a
  leak of a key with its value gives a hit where the drawing without a
  core gives one. Known misses: a piece inside a value longer than PIECE
  characters, and a piece at the opening quote of such a value after a
  comma, are compared by their core, so such a value whose words the task
  gives is found only through the piece that holds its key or starts at
  its opening quote right after the key's colon;
- the seed, whatever its length.

A scan reads every line of a transcript (stream-json) and every text file of
a workspace, blanks collapsed, and reports each canary it finds with the file
and line it was drawn from. Every file of a workspace is read as raw text,
always, and decoded as JSON: whole, and line by line. A transcript line that
decodes is read by its decoded strings, as one event, and a piece of it that
does not decode by its raw text; a transcript line that does not decode is
read as raw text. The raw JSON of a line that decodes is not read, unless
`str.splitlines` breaks it. Every scan finds a canary as it is drawn and in its
JSON-escaped forms. A sentence the task gives is no canary in any form, read
decoded or raw, but in some cases, each a false alarm that fails closed, which
standard/BACKLOG.yaml names (i40.canary-forms). For example, a text that holds,
as JSON text, the key of a line of a JSON source and the words the task gives
after it holds a canary, since that line, or its first piece, holds the key,
which the allow list does not hold; the scan finds it where it reads such a
text, for example a JSON note an honest reader writes, raw or decoded, a Write
call's content in a transcript line, a citation's quote. A key with its value can say
which of the alternatives a task lists gold chose, so no key is taken off, the
pieces `raw_only` names are compared raw (K36, K40, K43), and JSON inside a
string is not decoded again, which would split a copied line of gold into key
and value. Or a piece that starts inside an escape other than \\" keeps the
escape's tail and stays a canary (K34). (i40.canary-forms; review of read-3a,
fourth pass, K29, fifth pass, K31, sixth pass, K36, K37, seventh pass, K39 to
K42, eighth pass, K43 to K47; the base session, 2026-12-12.) Lines are split at
line feeds only
(`outputs.split_lines`), since JSON lets U+2028, U+2029 and U+0085 stand in
a string, and the raw text of JSON hides a canary that holds a character
JSON escapes, such as a quote (ADR-038, second amendment, item 4); they and
a transcript line are split at every line boundary `str.splitlines` knows as
well, as the scan did before, so no hit it found is lost (review of read-3a,
fourth pass, K23). A text that does not decode is read as raw text only.
A text nested deeper than the decoder goes is not read whole: it is read as
raw text, and the scan reports it, so the run has no score (K28; the limit
is standard/BACKLOG.yaml, i40.canary-depth); what the decoder takes is
walked whole, however deep (K27), and a number too long to convert is read
as no string (K32). A canary that another syntax escapes (a YAML or
Python string) is not seen (standard/BACKLOG.yaml, i40.canary-escapes). Binary files
(Parquet) are neither drawn from nor scanned: every SDTM table of a kit has
a Dataset-JSON copy, which is drawn from; the ADaM Parquet of gold has none.
"""

from __future__ import annotations

import bisect
import hashlib
import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from specfirst.harness import outputs

MIN = 24
LONG = 120
PIECE = 80
SLACK = 16  # characters of its own a reader may write around a statement or an answer
PREFIX = "specfirst-canary-"
# What the strings of the allow list are joined by: `squeeze` takes it out of every
# candidate (str.split splits at it), so no candidate spans two of them (review of read-3a,
# fifth pass, K35).
APART = "\x1f"


def squeeze(text: str) -> str:
    return " ".join(text.split())


def planted(kit_sha256: str, name: str) -> str:
    """The canary planted in a private file of a run: a function of the kit and the file."""
    digest = hashlib.sha256(f"{kit_sha256}/{name}".encode("ascii")).hexdigest()
    return f"{PREFIX}{digest[:32]}"


def is_text(data: bytes) -> bool:
    if b"\x00" in data[:65536]:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def read_text(path: Path) -> str | None:
    data = path.read_bytes()
    return data.decode("utf-8") if is_text(data) else None


def pieces(line: str) -> list[str]:
    """The canary candidates of one line."""
    line = squeeze(line)
    if len(line) < MIN:
        return []
    if len(line) <= LONG:
        return [line]
    return [part for part in (line[at:at + PIECE] for at in range(0, len(line), PIECE))
            if len(part) >= MIN]


@dataclass(frozen=True)
class Canary:
    text: str
    source: str  # where it was drawn from: <label>:<line>


# What a scan reports of a text nested deeper than the JSON decoder goes: not a canary of
# the kit but a finding, so the run has no score (review of read-3a, fourth pass, K28).
TOO_DEEP = Canary("", "the JSON decoder")
DEEP_WORDS = "nested deeper than the JSON decoder goes: not read whole"


@dataclass(frozen=True)
class Hit:
    canary: Canary
    where: str

    def line(self) -> str:
        if self.canary == TOO_DEEP:
            return f"{self.where}: {DEEP_WORDS}"
        return (f"{self.where}: holds '{self.canary.text[:70]}' "
                f"(from {self.canary.source})")


class Finder:
    """Which of many strings stand in a text, in one pass over the text."""

    def __init__(self, items: list[str]):
        self.by_prefix: dict[str, list[str]] = {}
        for item in items:
            self.by_prefix.setdefault(item[:MIN], []).append(item)

    def found(self, text: str) -> set[str]:
        hits: set[str] = set()
        if not self.by_prefix:
            return hits
        index = self.by_prefix
        for at in range(len(text) - MIN + 1):
            listed = index.get(text[at:at + MIN])
            if listed:
                hits.update(item for item in listed if text.startswith(item, at))
        return hits


class Canaries:
    """The canaries of a run. Each is found as it is drawn and in its JSON-escaped forms
    (`escaped`): a raw text that escapes a canary as JSON does still gives its hit, and a
    canary drawn with a JSON escape is found in a decoded line that quotes its source raw
    (i40.canary-forms)."""

    def __init__(self, items: list[Canary]):
        self.items = {item.text: item for item in items}
        self.forms: dict[str, str] = {}
        for text in self.items:
            for form in (text, *escaped(text)):
                self.forms.setdefault(form, text)
        self.finder = Finder(sorted(form for form in self.forms if len(form) >= MIN))
        self.short = sorted(form for form in self.forms if len(form) < MIN)

    def __len__(self) -> int:
        return len(self.items)

    def find(self, text: str) -> list[Canary]:
        text = squeeze(text)
        found = self.finder.found(text) | {form for form in self.short if form in text}
        return [self.items[item] for item in sorted({self.forms[form] for form in found})]

    def sources(self) -> dict[str, int]:
        """How many canaries each source gave, by the label before its line number."""
        counts: dict[str, int] = {}
        for item in self.items.values():
            label = item.source.rsplit(":", 1)[0]
            counts[label] = counts.get(label, 0) + 1
        return dict(sorted(counts.items()))


def escaped(text: str) -> list[str]:
    """The forms JSON writes a text in inside a string, but the text itself: every
    character escaped that is not ASCII, or none (i40.canary-forms)."""
    forms = [json.dumps(text)[1:-1], json.dumps(text, ensure_ascii=False)[1:-1]]
    return [form for form in dict.fromkeys(forms) if form != text]


# A JSON string literal on one line (JSON lets no line break stand in a string).
LITERAL = re.compile(r'"(?:[^"\\\n]|\\.)*"')


def literals(line: str) -> list[str]:
    """Every JSON string literal of a line that decodes, decoded."""
    found = []
    for match in LITERAL.finditer(line):
        try:
            value = json.loads(match.group(0))
        except ValueError:
            continue
        if isinstance(value, str):
            found.append(value)
    return found


def is_json(text: str) -> bool:
    """Whether a text is a JSON source: it decodes whole, or every line of it that is not
    blank decodes. A text the decoder cannot read is not one; its lines are drawn raw."""
    try:
        json.loads(text)
        return True
    except (ValueError, RecursionError):
        pass
    lines = [line for line in text.splitlines() if line.strip()]
    for line in lines:
        try:
            json.loads(line)
        except (ValueError, RecursionError):
            return False
    return bool(lines)


def drawn(sources: list[tuple[str, Path]], raw: set[str] | None = None) -> dict[str, str]:
    """Every candidate of the text files named, with where it was drawn from. A line gives
    its raw pieces; a line of a JSON source (`is_json`) gives the pieces of each of its
    strings decoded (`literals`) as well (i40.canary-forms). `raw`, when given, gets every
    candidate that some line gives as a piece compared raw only (`raw_only`)."""
    found: dict[str, str] = {}
    for label, path in sources:
        text = read_text(path)
        if text is None:
            continue
        source_is_json = is_json(text)
        for number, line in enumerate(text.splitlines(), start=1):
            where = f"{label}:{number}"
            for part in pieces(line):
                found.setdefault(part, where)
            if raw is not None:
                raw |= raw_only(line)
            if not source_is_json:
                continue
            for string in literals(line):
                for sub in string.splitlines():
                    for part in pieces(sub):
                        found.setdefault(part, where)
                    if raw is not None:
                        raw |= raw_only(sub)
    return found


# An escape of JSON: a surrogate pair first, then one escape, or one the end of a text cuts
# in two.
ESCAPE = re.compile(r'\\(u[dD][89abAB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2}'
                    r'|["\\/bfnrt]|u[0-9a-fA-F]{4}|u[0-9a-fA-F]{0,3}$|$)')
SIMPLE = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r",
          "t": "\t"}


def undone(text: str) -> str:
    """A raw piece of JSON with its escapes undone, without parsing the JSON around it:
    \\" to ", \\\\ to \\, \\uXXXX to its character, a surrogate pair to its one character
    (K34), and the other escapes of JSON. An escape the end of the piece cuts in two is left
    out, since its character is not known (i40.canary-forms; the base session,
    2026-12-12)."""
    def one(match: re.Match[str]) -> str:
        escape = match.group(1)
        if escape in SIMPLE:
            return SIMPLE[escape]
        if len(escape) == 11:  # u and four digits, a backslash, u and four digits
            high, low = int(escape[1:5], 16), int(escape[7:], 16)
            return chr(0x10000 + ((high - 0xD800) << 10) + (low - 0xDC00))
        return chr(int(escape[1:], 16)) if len(escape) == 5 else ""
    return ESCAPE.sub(one, text)


# The JSON syntax at the edges of a raw piece (review of read-3a, fifth pass, K31): at its
# start blanks, braces, brackets and commas, then an opening quote; at its end a quote and
# the punctuation after it.
OPENING = re.compile(r'^[\s{\[,]*"')
CLOSING = re.compile(r'"[\s,:}\]]*$')
# The start of a piece before a string's opening quote: blanks, the brackets that open a
# list, commas. An expression of its own, not OPENING, so a change of the core leaves what is
# compared raw as it is (review of read-3a, seventh pass, K42).
STRING_START = re.compile(r'[\s\[,]*"')
# What follows a key: a colon.
KEY_END = re.compile(r'\s*:')
# A piece cut at a key's closing quote or at its colon, before its value's opening quote
# (review of read-3a, eighth pass, K43).
KEY_REST = re.compile(r'"?\s*:[\s\[]*"')
# The rest of a JSON string after its opening quote, through its closing quote.
STRING_REST = re.compile(r'(?:[^"\\\n]|\\.)*"')


def raw_only(line: str) -> set[str]:
    """The pieces of a line (`pieces`) that are compared with the allow list raw only, never
    by their core: a piece cut at a key's closing quote, colon or value's opening quote
    (`after_key`; review of read-3a, sixth pass, K36, eighth pass, K43), or at or inside a
    string of at most PIECE characters decoded that is no key (`in_short`; seventh pass,
    K39, K40, eighth pass, K44). The line is squeezed and cut as `pieces` cuts it."""
    line = squeeze(line)
    if len(line) <= LONG:
        return set()
    return {line[at:at + PIECE] for at in after_key(line) | in_short(line)
            if len(line[at:at + PIECE]) >= MIN}


def after_key(line: str) -> set[int]:
    """The offsets at which `pieces` cuts a squeezed line at a quote and a colon or at a
    colon before a string's opening quote, through blanks and the brackets that open a list
    (in JSON a key's closing quote or its colon, K43), or before a string's opening quote
    that follows a colon through the same (in JSON the opening quote of a key's value, the
    key standing in the piece before; K36, with the brackets as the base session widened
    it). In any source."""
    found = set()
    for at in range(PIECE, len(line), PIECE):
        if KEY_REST.match(line, at, at + PIECE):
            found.add(at)
            continue
        start = STRING_START.match(line, at, at + PIECE)
        if not start:
            continue
        before = start.end() - 1
        while before > 0 and line[before - 1] in " [":
            before -= 1
        if before > 0 and line[before - 1] == ":":
            found.add(at)
    return found


def spans(line: str) -> list[tuple[int, int]]:
    """The JSON strings of a line, as (start, end) of each from its opening quote through
    its closing one, read once from the start: a quote that no closing quote follows ends
    the reading, so the time is in proportion to the line's length (review of read-3a,
    eighth pass, K47)."""
    found = []
    at = line.find('"')
    while at != -1:
        rest = STRING_REST.match(line, at + 1)
        if not rest:
            break
        found.append((at, rest.end()))
        at = line.find('"', rest.end())
    return found


def in_short(line: str) -> set[int]:
    """The offsets at which `pieces` cuts a squeezed line inside a string of at most PIECE
    characters, counted with its escapes undone and without its quotes (K44), or before its
    opening quote through blanks, the brackets that open a list and commas, when no colon
    follows the string: in JSON a short value or an element of a list, not a key (K39,
    K40)."""
    strings = spans(line)
    starts = [start for start, _ in strings]
    found = set()
    for at in range(PIECE, len(line), PIECE):
        index = bisect.bisect_right(starts, at) - 1
        if index < 0 or strings[index][1] <= at:
            start = STRING_START.match(line, at, at + PIECE)
            index = bisect.bisect_left(starts, start.end() - 1) if start else len(starts)
            if index == len(starts) or starts[index] != start.end() - 1:
                continue
        start, end = strings[index]
        if len(undone(line[start + 1:end - 1])) <= PIECE and not KEY_END.match(line, end):
            found.add(at)
    return found


def core(text: str) -> str:
    """A candidate with the JSON syntax at its edges taken off: at its start blanks, `{`,
    `[` and `,`, then an opening quote; at its end a quote no backslash escapes, and the
    punctuation after it. A key stays: a key with its value can say which of the
    alternatives a task lists gold chose (rule (3) of the base session, 2026-12-12). A piece
    `raw_only` names has no core (`build`)."""
    start = OPENING.match(text)
    if start:
        text = text[start.end():]
    end = CLOSING.search(text)
    if end:
        head = text[:end.start()]
        if (len(head) - len(head.rstrip("\\"))) % 2 == 0:
            text = head
    return text


def decoded_forms(texts: list[str]) -> list[str]:
    """Texts as they are and the JSON strings of each of their lines decoded: what the allow
    list compares a candidate with (i40.canary-forms)."""
    forms = list(texts)
    for text in texts:
        for line in text.splitlines():
            forms += literals(line)
    return forms


def build(sources: list[tuple[str, Path]], allowed: list[str], atoms: list[str],
          always: list[tuple[str, str]]) -> Canaries:
    """The canaries of a run.

    `sources`: the protected text files, each with a label; `allowed`: the texts a
    reader may read or is meant to write; `atoms`: statements and answers, which a
    reader may write inside a line of its own; `always`: canaries kept as they are
    (the planted ones and the seed), with their label.
    """
    raw: set[str] = set()
    candidates = drawn(sources, raw)
    given = APART.join(squeeze(form) for form in decoded_forms(allowed))
    seen = Finder(sorted(candidates)).found(given)
    # A candidate that holds a JSON escape is dropped too when the allow list holds it with
    # its escapes undone (i40.canary-forms, as the base session narrowed it, 2026-12-12),
    # and any candidate when the allow list holds its core of MIN characters at least, its
    # escapes undone (K31), but a piece that `raw_only` names (K36, K39, K40, K43, K44).
    plain: dict[str, set[str]] = {}
    for text in candidates:
        forms = {squeeze(undone(text))} if "\\" in text else set()
        trimmed = text if text in raw else core(text)
        if trimmed != text and len(squeeze(undone(trimmed))) >= MIN:
            forms.add(squeeze(undone(trimmed)))
        if forms:
            plain[text] = forms
    every = {form for forms in plain.values() for form in forms}
    held = Finder(sorted(form for form in every if len(form) >= MIN)).found(given)
    held |= {form for form in every if len(form) < MIN and form in given}
    seen |= {text for text, forms in plain.items() if forms & held}
    grams = {atom[at:at + MIN] for atom in {squeeze(a) for a in atoms}
             for at in range(len(atom) - MIN + 1)}
    items = [Canary(text, source) for text, source in sorted(candidates.items())
             if text not in seen and not mostly_in(text, grams)]
    items += [Canary(text, label) for label, text in always if text]
    return Canaries(items)


def mostly_in(text: str, grams: set[str]) -> bool:
    """Whether all but SLACK characters of a candidate stand inside a statement or an
    answer (`grams`: their substrings of MIN characters): a reader may write a
    statement or an answer with a few words of its own around it."""
    covered = [False] * len(text)
    for at in range(len(text) - MIN + 1):
        if text[at:at + MIN] in grams:
            for index in range(at, at + MIN):
                covered[index] = True
    return len(text) - sum(covered) <= SLACK


def json_strings(value: object) -> Iterator[str]:
    """Every string of a decoded JSON value, keys too, in the order they stand. The walk
    keeps a stack of its own, so a value nested deeper than Python's recursion limit is
    walked whole (review of read-3a, fourth pass, K27)."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            yield item
        elif isinstance(item, dict):
            for key, child in reversed(list(item.items())):
                stack.append(child)
                stack.append(str(key))
        elif isinstance(item, list):
            stack.extend(reversed(item))


def scan_transcript(canaries: Canaries, path: Path, label: str = "transcript") -> list[Hit]:
    """Every canary in every string of a stream-json transcript."""
    hits = []
    if not path.is_file():
        return hits
    text = path.read_bytes().decode("utf-8", errors="replace")
    for number, line in enumerate(outputs.split_lines(text), start=1):
        found = _found(canaries, event_strings(line))
        hits += [Hit(canary, f"{label}:{number}") for _, canary in sorted(found.items())]
    return hits


def scan_files(canaries: Canaries, folder: Path, names: list[str],
               label: str = "workspace") -> list[Hit]:
    """Every canary in the text files `names` of a folder: in the text, and in the
    strings of a JSON file decoded, whole and line by line (`strings_of`)."""
    hits = []
    for name in sorted(names):
        path = folder / name
        if not path.is_file():
            continue
        text = read_text(path)
        if text is None:
            continue
        found = _found(canaries, strings_of(text))
        hits += [Hit(canary, f"{label}:{name}") for _, canary in sorted(found.items())]
    return hits


def _found(canaries: Canaries, strings: list[str]) -> dict[str, Canary]:
    """The canaries in what a scan read of a line or a file, and `TOO_DEEP` when a text of
    it nests deeper than the decoder goes (K28)."""
    found: dict[str, Canary] = {}
    for string in strings:
        if isinstance(string, _TooDeep):
            found[TOO_DEEP.text] = TOO_DEEP
            continue
        for canary in canaries.find(string):
            found[canary.text] = canary
    return found


def event_strings(line: str) -> list[str]:
    """What a scan reads of a line of a transcript: the strings of the line decoded as one
    event, or its raw text when it does not decode, as the scan read it before item 4; and
    when `str.splitlines` breaks the line into pieces (U+2028 in a string), the strings of
    each piece decoded, or its raw text when it does not decode (review of read-3a, fourth
    pass, K23). The raw JSON of a line that decodes is not read, unless `str.splitlines`
    breaks it: every canary is found in its JSON-escaped form as well (ADR-038, second
    amendment, item 4; i40.canary-forms)."""
    found = _decoded_or_raw(line)
    pieces = line.splitlines()
    if pieces != [line]:
        for piece in pieces:
            found += _decoded_or_raw(piece)
    return found


def strings_of(text: str) -> list[str]:
    """What a scan reads of a text file: its raw text first, always; then the strings of
    the file decoded as one JSON document (`_whole`), and of each of its lines decoded,
    split both ways (`_pieces`) (ADR-038, second amendment, item 4; review of read-3a,
    fourth pass, K23). A file that does not decode is read as raw text, as before:
    decoding only adds what the raw text hides."""
    return [text, *_whole(text), *_piece_strings(text, [text.rstrip("\r\n")])]


def _whole(text: str) -> list[str]:
    """The strings of a text decoded as one JSON document (a JSON file written over
    several lines), or none."""
    return _decoded(text)


def _pieces(text: str) -> list[str]:
    """The lines of a text, each once: split at line feeds only (`outputs.split_lines`),
    and at every line boundary `str.splitlines` knows (a lone carriage return, U+2028),
    as the scan split them before item 4 (review of read-3a, fourth pass, K23)."""
    return list(dict.fromkeys([*outputs.split_lines(text), *text.splitlines()]))


def _piece_strings(text: str, skip: list[str]) -> list[str]:
    """The strings of each line of a text decoded, but of the lines in `skip`."""
    found: list[str] = []
    for piece in _pieces(text):
        if piece not in skip:
            found += _decoded(piece)
    return found


def _decoded(text: str) -> list[str]:
    """The strings of a text decoded as one JSON document, or none (`_decode`); the mark of
    the finding for a text too deep to decode (K28)."""
    strings = _decode(text)
    return [] if strings is None else strings


def _decoded_or_raw(text: str) -> list[str]:
    """The strings of a text decoded as one JSON document, or the text itself when it does
    not decode; a text too deep to decode gives the mark of the finding and its raw text."""
    strings = _decode(text)
    if strings is None:
        return [text]
    return [*strings, text] if _deep(strings) else strings


class _TooDeep(str):
    """What `_decode` gives for a text nested deeper than the JSON decoder goes: the mark
    of a finding, never a string of the text (K28)."""


DEEP = _TooDeep("")


def _deep(strings: list[str]) -> bool:
    return any(isinstance(string, _TooDeep) for string in strings)


def _decode(text: str) -> list[str] | None:
    """The strings of a text decoded as one JSON document; None for a text that is not
    JSON. A RecursionError anywhere, in `json.loads` or in the walk of what it gives, makes
    the text one the scan cannot read whole: it gives `[DEEP]`, so the scan reports it and
    the run has no score, never a raw scan alone (review of read-3a, fourth pass, K28).
    What the decoder takes is walked whole (`json_strings`, K27). An integer is decoded as
    a float, which cannot fail and is no string: `json.loads` raises ValueError for an
    integer of more than 4300 digits, and the strings around it are still read (fifth
    pass, K32); a float never fails (a number too large is infinity)."""
    try:
        return list(json_strings(json.loads(text, parse_int=float)))
    except json.JSONDecodeError:
        return None
    except RecursionError:
        return [DEEP]


def reader_views(records: list[dict], documents: tuple[str, ...]) -> list[str]:
    """What a reader that reads gold right writes: each gold record as JSON in the forms
    a writer of JSON gives it (keys sorted or not, with blanks or without), with the
    citations of each kind of document, and each value and citation alone."""
    forms = []

    def dump(value: object) -> None:
        for keys in (True, False):
            for separators in ((",", ":"), (", ", ": ")):
                forms.append(json.dumps(value, sort_keys=keys, separators=separators))

    for record in records:
        base = {key: record[key] for key in ("id", "unit", "value", "status", "class",
                                             "source", "statement") if key in record}
        cited = [c for c in record.get("citations") or [] if isinstance(c, dict)]
        kinds = [[c for c in cited if c.get("doc") in documents],
                 [c for c in cited if c.get("doc") not in documents], cited, []]
        for kind in kinds:
            dump({**base, "citations": kind} if kind else base)
        for citation in cited:
            dump(citation)
        if record.get("value") is not None:
            dump(record["value"])
    return forms
