"""A document of a study's folder as anchored ASCII text (ADR-052, decision 3).

A paragraph is a run of lines that are not empty. Its anchor `[<page>/p<n>] ` names the
page, counted from 1, and its number on that page, as in the pilot folder (ADR-016). It is
numbered before anything is left out, so that a person finds it in the PDF. A heading of the
document (below) starts a paragraph of its own.

    characters   a table of our own writes each sign in ASCII; any other character becomes
                 `<U+XXXX>`. Nothing is dropped (`pdftotext -enc ASCII7` drops signs)
    page headers a paragraph at the top or the bottom of most pages stays where it stands
    and footers  first; each one left out is named with its pages. Only a number written as
                 a page number (`PAGE`) may differ: `Table 4` and `Visit 4` count the pages
                 too where there is one a page
    headings     `## <number> <title>` before a paragraph, only for a number and a title of
                 the document's own table of contents, on the page it gives: a false
                 heading would put a citation in the wrong section
    tables       as pdftotext gives them: short paragraphs in reading order

A text file whose paragraphs all have an anchor is taken as it is.
"""

from __future__ import annotations

import re
import subprocess
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from specfirst.importing.tables import Refused

SUFFIXES = (".pdf", ".md", ".txt")
WORD = (".docx", ".doc", ".docm", ".rtf", ".odt")
EDGE = 4  # the paragraphs at each end of a page that may be a header or a footer
LEAST = 3  # pages a header stands on, at least
ANCHOR = re.compile(r"\[([^\[\]\s/]+/p\d+)\](?= |$)")
HEADING = re.compile(r"#{1,6} \S")
NUMBERED = re.compile(r"(\d{1,2}(?:\.\d{1,2}){0,5})(?:\.|\.?\s+|$)(\S.*)?$")
ENTRY = re.compile(r"(.*?)\s*(?:\.\s?){4,}\s*(\d+)$")  # a line of a table of contents
TITLE_LINES = 3
NEAR = 1  # pages a heading may stand off the page that the contents give it
# The forms of a page number: a paragraph of its own (`7`, `- 7 -`, `7 of 51`), or after `page`.
PAGE = re.compile(r"^\W*(\d+)(?:\s*(?:of|/)\s*\d+)?\W*$|\b(?:page|pg\.?|p\.)\s*(\d+)\b", re.I)
# The Greek letter mu before a unit is the sign for micro.
MICRO = re.compile(chr(0x3BC) + r"(?=(?:g|l|L|m|M|s|mol|IU|kat)\b)")

_GREEK = ("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron "
          "pi rho sigma sigma tau upsilon phi chi psi omega").split()
_SUPER = {0x2070: "0", 0xB9: "1", 0xB2: "2", 0xB3: "3", 0x207A: "+", 0x207B: "-",
          **{0x2070 + n: str(n) for n in range(4, 10)}}
_SUB = {0x208A: "+", 0x208B: "-", **{0x2080 + n: str(n) for n in range(10)}}
_SIGNS = {
    # blanks, quotes, dashes, bullets
    **dict.fromkeys((0xA0, 0x202F, 0x205F, 0x3000, *range(0x2000, 0x200B)), " "),
    **dict.fromkeys((0x2018, 0x2019, 0x201A, 0x201B, 0x2032), "'"),
    **dict.fromkeys((0x201C, 0x201D, 0x201E, 0x201F, 0x2033, 0xAB, 0xBB), '"'),
    **dict.fromkeys((0xAD, 0x2010, 0x2011, 0x2012, 0x2013, 0x2212), "-"),
    **dict.fromkeys((0x2014, 0x2015), "--"),
    **dict.fromkeys((0x2022, 0x2023, 0x25AA, 0x25AB, 0x25CF, 0x25CB, 0x25E6, 0x25A0, 0x25A1,
                     0xF0B7, 0xF0A7), "*"),
    # what a rule of an analysis turns on
    0x2265: ">=", 0x2264: "<=", 0x2A7E: ">=", 0x2A7D: "<=", 0x2260: "!=", 0xB1: "+/-",
    0x2248: "~=", 0xD7: "x", 0xF7: "/", 0x221E: "infinity", 0x221A: "sqrt", 0x2211: "sum",
    0x2208: " in ", 0x2229: " and ", 0x222A: " or ", 0xAC: "not ", 0x2192: "->", 0x2190: "<-",
    0x21D2: "=>", 0xB0: " deg", 0x2103: " deg C", 0x2030: " per mille", 0xB5: "u",
    # letters and marks
    0x2026: "...", 0xDF: "ss", 0xE6: "ae", 0xC6: "AE", 0xF8: "o", 0xD8: "O", 0xFB00: "ff",
    0xFB01: "fi", 0xFB02: "fl", 0xFB03: "ffi", 0xFB04: "ffl", 0xA9: "(C)", 0xAE: "(R)",
    0x2122: "(TM)", 0xA7: "section ",
    **{0x3B1 + n: name for n, name in enumerate(_GREEK)},
    **{0x391 + n: name.capitalize() for n, name in enumerate(_GREEK) if n != 17},
}


@dataclass
class Document:
    """A document as a reader gets it, and what was done to it."""

    text: str
    pages: int = 1
    paragraphs: int = 0
    headings: int = 0
    not_found: list[str] = field(default_factory=list)  # entries of the contents, no heading
    repeated: int = 0  # paragraphs left out: a page header or footer after its first place
    left_out: list[tuple[str, list[int]]] = field(default_factory=list)  # each, its pages
    replaced: int = 0  # characters written in ASCII
    unknown: int = 0  # characters written <U+XXXX>
    empty_pages: list[int] = field(default_factory=list)


@dataclass
class _Block:
    page: int
    lines: list[str]
    number: int = 0  # 0: a heading of a text file, which has no anchor
    title: str = ""  # the heading of the document that it opens
    left_out: str = ""  # a page header or footer after its first place: how it is named

    @property
    def text(self) -> str:
        return " ".join(" ".join(self.lines).split())


def to_ascii(given: str) -> tuple[str, int, int]:
    """The text in ASCII, and how many characters were replaced and marked."""
    if given.isascii() and not re.search(r"[\x00-\x08\x0b\x0e-\x1f\x7f]", given):
        return given, 0, 0
    given = MICRO.sub(chr(0xB5), given)
    out, replaced, unknown, run = [], 0, 0, ""
    for ch in given:
        code = ord(ch)
        kind = "^" if code in _SUPER else "_" if code in _SUB else ""
        if kind:
            out.append(("" if run == kind else kind) + (_SUPER if kind == "^" else _SUB)[code])
            replaced, run = replaced + 1, kind
            continue
        run = ""
        if " " <= ch <= "~" or ch in "\n\t\f":
            out.append(ch)
            continue
        written = _SIGNS.get(code) or _letter(ch)
        if written:
            replaced += 1
        else:
            unknown += 1
            written = f"<U+{code:04X}>"
        out.append(written)
    return "".join(out), replaced, unknown


def _letter(ch: str) -> str | None:
    """The base letter of an accented Latin letter."""
    first, *marks = unicodedata.normalize("NFD", ch)
    return first if marks and first.isascii() and first.isalpha() else None


# ---- reading -------------------------------------------------------------------------------


def read(path: Path) -> Document:
    """A document as anchored text. Raises `Refused`."""
    suffix = path.suffix.lower()
    if suffix in WORD:
        raise Refused("a word processor's file: its section numbers and its tracked changes "
                      "are not in its text; save it as PDF")
    if suffix not in SUFFIXES:
        raise Refused(f"a document is one of {', '.join(SUFFIXES)}")
    if suffix == ".pdf":
        return _pdf(path)
    try:
        given = path.read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Refused("not UTF-8 text") from None
    return _given(given.replace("\r\n", "\n").replace("\r", "\n"), suffix == ".md")


def _pdf(path: Path) -> Document:
    try:
        done = subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix",
                               str(path.resolve()), "-"], capture_output=True, timeout=600)
    except FileNotFoundError:
        raise Refused("needs pdftotext of poppler (`specfirst doctor`)") from None
    except subprocess.TimeoutExpired:
        raise Refused("not read as a PDF within 10 minutes") from None
    if done.returncode != 0:
        raise Refused("not read as a PDF: damaged, or protected")
    pages = done.stdout.decode("utf-8", "replace").split("\f")
    found = of_pages(pages[:-1] if len(pages) > 1 and not pages[-1].strip() else pages)
    if not found.paragraphs:
        raise Refused("no text: a scanned document?")
    return found


def _given(given: str, markdown: bool) -> Document:
    plain, replaced, unknown = to_ascii(given)
    runs = _runs(plain, "first")
    titles = sum(bool(HEADING.match(first)) for _, first, _ in runs)
    if not any(ANCHOR.match(first) for _, first, _ in runs):
        found = of_pages(given.split("\f"), headings=markdown)
        if not found.paragraphs:
            raise Refused("no text")
        return found
    problems = anchor_problems(plain)
    if problems:
        raise Refused(problems[0])
    return Document(plain, paragraphs=len(runs) - titles, replaced=replaced, unknown=unknown,
                    headings=titles)


def _runs(given: str, cut: str = "") -> list[tuple[int, str, int]]:
    """Every run of lines that are not empty: the number and the text of its first line, and
    how many lines it has. `cut`: the lines `# Title` that are a run of their own, "first"
    for those a run begins with, "any" for all (Markdown)."""
    found, start = [], 0
    lines = [*given.replace("\f", "\n").split("\n"), ""]
    for number, line in enumerate(lines, start=1):
        titled = bool(HEADING.match(line)) and (cut == "any" or cut == "first" and not start)
        if start and (titled or not line.strip()):
            found.append((start, lines[start - 1], number - start))
            start = 0
        if titled:
            found.append((number, line, 1))
        elif line.strip():
            start = start or number
    return found


def anchor_problems(given: str) -> list[str]:
    """The paragraphs of a document that a citation cannot name, by line."""
    found, seen = [], set()
    for number, first, _ in _runs(given, "first"):
        if HEADING.match(first):
            continue
        anchor = ANCHOR.match(first)
        if anchor is None:
            found.append(f"line {number}: a paragraph without an anchor")
        elif anchor[1] in seen:
            found.append(f"line {number}: the anchor {anchor[1]} a second time")
        else:
            seen.add(anchor[1])
    return found


# ---- pages to text -------------------------------------------------------------------------


def of_pages(pages: list[str], headings: bool = False) -> Document:
    """The pages of a document as one anchored text. `headings`: a line `# Title` is a heading
    and no paragraph (Markdown)."""
    found = Document("", pages=len(pages))
    blocks: list[_Block] = []
    for page, given in enumerate(pages, start=1):
        plain, replaced, unknown = to_ascii(given)
        found.replaced += replaced
        found.unknown += unknown
        lines = plain.split("\n")
        for start, first, count in _runs(plain, "any" if headings else ""):
            titled = headings and bool(HEADING.match(first))
            blocks.append(_Block(page, [line.rstrip() for line in
                                        lines[start - 1:start - 1 + count]], int(not titled)))
    _leave_out_furniture(blocks)
    blocks, found.not_found = _with_titles(blocks)
    counted: Counter[int] = Counter()
    left: dict[str, list[int]] = {}
    out = []
    for block in blocks:
        if block.number:
            counted[block.page] += 1
            block.number = counted[block.page]
        if block.left_out:
            found.repeated += 1
            left.setdefault(block.left_out, []).append(block.page)
            continue
        if block.title:
            out.append(f"## {block.title}")
        body = "\n".join([block.lines[0].lstrip(), *block.lines[1:]])
        out.append(f"[{block.page}/p{block.number}] {body}" if block.number else body)
        found.headings += bool(block.title) + (not block.number)
        found.paragraphs += bool(block.number)
    found.left_out = list(left.items())
    found.empty_pages = [page for page in range(1, len(pages) + 1) if not counted[page]]
    found.text = "\n\n".join(out) + "\n" if out else ""
    return found


def _signs(block: _Block) -> set[str]:
    """What a page header is recognised by: its text, and its text with its page number as the
    page's own (`Page 7 of 51` on page 7 and `Page 8 of 51` on page 8)."""
    def counted(found: re.Match) -> str:
        place = 1 if found[1] else 2
        start, end = (at - found.start() for at in found.span(place))
        return f"{found[0][:start]}<page{int(found[place]) - block.page:+d}>{found[0][end:]}"
    return {block.text, PAGE.sub(counted, block.text)}


def _leave_out_furniture(blocks: list[_Block]) -> None:
    """Mark the page headers and footers after their first place."""
    pages: dict[int, list[_Block]] = {}
    for block in blocks:
        if block.number:
            pages.setdefault(block.page, []).append(block)
    edges = {id(block): _signs(block) for held in pages.values()
             for block in {id(b): b for b in held[:EDGE] + held[-EDGE:]}.values()}
    counted: Counter[str] = Counter()
    for held in pages.values():
        counted.update(set().union(*(edges.get(id(block), set()) for block in held)))
    often = {sign for sign, count in counted.items() if count >= max(LEAST, len(pages) / 2)}
    seen: set[str] = set()
    for block in blocks:
        signs = edges.get(id(block), set()) & often
        named = sorted(signs & seen, key=lambda sign: sign != block.text)
        block.left_out = re.sub(r"<page[+-]\d+>", "<page>", named[0]) if named else ""
        seen |= signs


def _same(one: str, two: str) -> bool:
    """One title, whatever its case, its blanks and its signs (a line break may take the
    hyphen of a word)."""
    return re.sub(r"[^a-z0-9]", "", one.lower()) == re.sub(r"[^a-z0-9]", "", two.lower())


def _contents(blocks: list[_Block]) -> dict[str, tuple[str, int]]:
    """Number -> title and page of the document's table of contents: its lines with a leader
    of dots. A number may stand on a line of its own before them, and a title may begin on
    the lines before; a line with a number and a title of its own goes first."""
    found: dict[str, tuple[str, int]] = {}
    own: set[str] = set()
    waiting: tuple[str, list[str]] | None = None  # a number, and the start of its title
    for block in blocks:
        if waiting and waiting[1]:
            waiting = None  # a title goes on within its paragraph only
        for line in map(str.strip, block.lines):
            entry = ENTRY.match(line)
            numbered = NUMBERED.match(entry[1] if entry else line)
            if entry is None:
                if numbered:
                    waiting = (numbered[1], [numbered[2]] if numbered[2] else [])
                elif waiting and waiting[1]:
                    waiting[1].append(line)
                continue
            page = int(entry[2])
            if numbered and numbered[2]:
                if numbered[1] not in own:
                    found.pop(numbered[1], None)
                    found[numbered[1]] = (numbered[2], page)
                    own.add(numbered[1])
            elif waiting and entry[1] and len(waiting[1]) < TITLE_LINES:
                found.setdefault(waiting[0], (" ".join([*waiting[1], entry[1]]), page))
            waiting = None
    return found


def _with_titles(blocks: list[_Block]) -> tuple[list[_Block], list[str]]:
    """The blocks, cut where a heading of the table of contents stands, each heading on the
    block it opens; and the entries of the contents that have none. The headings follow the
    order of the contents, each on the page of its entry: a synopsis or a list can hold the
    same number and title. Two such places as near as each other give no heading."""
    kept = [block for block in blocks if not block.left_out]
    contents = _contents(kept)
    at: dict[str, list[tuple[int, int, str]]] = {}  # number -> (block, line, title)
    for place, block in enumerate(kept):
        for start, line in enumerate(block.lines):
            numbered = NUMBERED.match(line.strip())
            if not numbered or numbered[1] not in contents:
                continue
            after = block.lines[start + 1:]
            lines = [numbered[2], *after] if numbered[2] else after
            if not lines and place + 1 < len(kept):
                lines = kept[place + 1].lines
            for count in range(1, min(TITLE_LINES, len(lines)) + 1):
                title = " ".join(" ".join(lines[:count]).split())
                if _same(title, contents[numbered[1]][0]):
                    at.setdefault(numbered[1], []).append((place, start, title))
                    break
    # What the pages of the file are ahead of the printed ones (a title page, a signature
    # page): the difference that most entries have in common.
    ahead = Counter(shift for number, spots in at.items()
                    for shift in {kept[spot[0]].page - contents[number][1] for spot in spots})
    usual = min(ahead, key=lambda shift: (-ahead[shift], abs(shift), shift), default=0)
    opened: dict[int, list[tuple[int, str]]] = {}  # id of a block -> (line, heading)
    missing, last = [], (-1, 0)
    for number, (title, page) in contents.items():
        spots = [(abs(kept[spot[0]].page - page - usual), spot) for spot in at.get(number, [])
                 if spot[:2] > last]
        nearest = min((off for off, _ in spots), default=NEAR + 1)
        best = [spot for off, spot in spots if off == nearest]
        if nearest > NEAR or len(best) > 1:
            missing.append(f"{number} {title}")
            continue
        [found] = best
        last = found[:2]
        opened.setdefault(id(kept[found[0]]), []).append((found[1], f"{number} {found[2]}"))
    out = []
    for block in blocks:
        cuts = opened.get(id(block), [])
        if not cuts or cuts[0][0] > 0:
            out.append(_Block(block.page, block.lines[:cuts[0][0]] if cuts else block.lines,
                              block.number, "", block.left_out))
        for number, (start, title) in enumerate(cuts, start=1):
            end = cuts[number][0] if number < len(cuts) else None
            out.append(_Block(block.page, block.lines[start:end], block.number, title))
    return out, missing
