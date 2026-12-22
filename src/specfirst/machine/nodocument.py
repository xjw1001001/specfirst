"""Whether a document of a kit states a text: the search of the proof `in_no_document`
(ADR-053, decision 5).

Every document kit.yaml lists under `documents` is read whole: a PDF by poppler's pdftotext
in its three orders (-layout, the plain one, -raw), since a table or two columns stand
otherwise in each; an XML by its texts and the values of its attributes. A document that
cannot be read, or gives no words, fails the proof: it was not searched.

A word is a run of letters or digits, without case, after the folding of the catalogue of
accepted differences (`accepted.typeset_folded`). A document states a text when
WORDS_IN_A_ROW words in a row of the text stand in it, or the whole text where it has fewer.
A word broken at the end of a line is read both ways, in two parts and as one.

What it does not find: a document that says the same in other words. A person reads that.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path
from xml.etree import ElementTree

from specfirst import kit as kits
from specfirst.machine import accepted
from specfirst.machine.csrparse import CsrError

WORDS_IN_A_ROW = 5
ORDERS = ("-layout", "", "-raw")  # the orders pdftotext gives the text of a page in
_WORD = re.compile(r"[^\W_]+")
_BROKEN = re.compile(r"(?<=[^\W\d_])-[ \t]*\r?\n\s*(?=[^\W\d_])")


def words(text: str) -> list[str]:
    return _WORD.findall(accepted.typeset_folded(text).casefold())


def stating(text: str, documents: dict[str, list[str]]) -> tuple[list[str], list[str]]:
    """The documents that state a text, by ID, and why the search is not whole ([] when it
    is). `documents`: ID -> the readings of the document."""
    wanted = words(text)
    if not wanted:
        return [], ["the text has no words"]
    if not documents:
        return [], ["the kit has no document to search"]
    size = min(WORDS_IN_A_ROW, len(wanted))
    runs = [f" {' '.join(wanted[at:at + size])} " for at in range(len(wanted) - size + 1)]
    found, reasons = [], []
    for name, readings in sorted(documents.items()):
        read = [words(form) for reading in readings
                for form in (reading, _BROKEN.sub("", reading))]
        if not readings or not all(read):
            reasons.append(f"{name} gives no words")
            continue
        spaced = [f" {' '.join(form)} " for form in read]
        if any(run in form for form in spaced for run in runs):
            found.append(name)
    return found, reasons


def pdf_text(path: Path, order: str) -> str:
    """The text of a whole PDF by poppler's pdftotext, in one of ORDERS."""
    if shutil.which("pdftotext") is None:
        raise CsrError("pdftotext is not installed; it comes with poppler")
    done = subprocess.run(["pdftotext", *([order] if order else []), str(path), "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          check=False)
    if done.returncode != 0:
        raise CsrError(f"pdftotext exited {done.returncode}: {done.stderr.strip()}")
    return done.stdout


def _xml_text(path: Path) -> str:
    said = []
    for element in ElementTree.parse(path).iter():
        said += [*element.attrib.values(), element.text or "", element.tail or ""]
    return "\n".join(said)


def _xml_running(path: Path) -> str:
    """The texts of an XML in document order, as a reader sees them: a sentence with a
    marked word in it is one run."""
    return " ".join(ElementTree.parse(path).getroot().itertext())


def whole_documents(kit: kits.Kit, folder: Path) -> Callable[[], dict[str, list[str]]]:
    """A reader of every document of a kit, from the files of the build, which hold the
    kit's pins; read once, and only when a proof asks. It raises a CsrError for a document
    it cannot read."""
    read: dict[str, list[str]] = {}

    def documents() -> dict[str, list[str]]:
        if not read:
            found = {}
            for document in kit.documents:
                path = folder / document.file
                kind = path.suffix.lower()
                try:
                    if kind == ".pdf":
                        found[document.id] = [pdf_text(path, order) for order in ORDERS]
                    elif kind == ".xml":
                        found[document.id] = [_xml_text(path), _xml_running(path)]
                    else:
                        raise CsrError("it is neither a PDF nor an XML")
                except (CsrError, OSError, ElementTree.ParseError) as error:
                    raise CsrError(f"the document {document.id} cannot be read: "
                                   f"{error}") from error
            read.update(found)
        return read

    return documents
