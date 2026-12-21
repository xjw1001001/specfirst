"""Files a test of `specfirst kit import` reads: a PDF, transport files, a small study.

Everything is invented here. The PDF is written by hand (two of the standard fonts, no
library), so that poppler reads text that the test knows.
"""

from __future__ import annotations

import json
from pathlib import Path

from test_xpt import write_xpt

TOP, LINE, GAP = 780, 12, 30
# What the standard font Symbol holds at these codes.
SYMBOL = {chr(0x2265): 0xB3, chr(0x2260): 0xB9, chr(0x3B1): 0x61, chr(0x221E): 0xA5}


def _shown(text: str) -> bytes:
    """The text operators of one line: WinAnsi in the font F1, a sign of SYMBOL in F2."""
    out = b""
    for part in _parts(text):
        font, codes = (b"/F2", bytes([SYMBOL[part]])) if part in SYMBOL else (
            b"/F1", part.encode("cp1252"))
        body = b"".join(b"\\" + bytes([c]) if c in b"()\\" else bytes([c]) for c in codes)
        out += font + b" 10 Tf (" + body + b") Tj "
    return out


def _parts(text: str) -> list[str]:
    found, run = [], ""
    for ch in text:
        if ch in SYMBOL:
            found += [run, ch] if run else [ch]
            run = ""
        else:
            run += ch
    return found + ([run] if run else [])


def write_pdf(path: Path, pages: list[list[str]]) -> Path:
    """Pages of paragraphs, each with its lines apart by a line break."""
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
               b"/Encoding /WinAnsiEncoding >>",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Symbol >>"]
    kids = []
    for page in pages:
        y, stream = TOP, b""
        for paragraph in page:
            for line in paragraph.split("\n"):
                stream += b"BT 1 0 0 1 60 %d Tm " % y + _shown(line) + b"ET\n"
                y -= LINE
            y -= GAP - LINE
        objects.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        objects.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources "
                       b"<< /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents %d 0 R >>"
                       % len(objects))
        kids.append(len(objects))
    objects[1] = b"<< /Type /Pages /Count %d /Kids [%s] >>" % (
        len(kids), b" ".join(b"%d 0 R" % kid for kid in kids))
    data, places = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, start=1):
        places.append(len(data))
        data += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    start = len(data)
    data += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    data += b"".join(b"%010d 00000 n \n" % place for place in places)
    data += b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1, start)
    path.write_bytes(data)
    return path


SECRET = "SECRET"  # part of every value of the small study that no message may show

# The small study: three arms, two subjects each, one screen failure.
ARMS = (("PBO", f"Placebo {SECRET}", 0.0), ("LOW", f"Low {SECRET}", 5.0),
        ("HIGH", f"High {SECRET}", 10.0))


def small_study() -> dict[str, list[tuple]]:
    """Domain -> columns (name, kind, format, values), as `write_xpt` takes them."""
    people = [(f"{SECRET}-{code}-{n}", code, name, dose) for code, name, dose in ARMS
              for n in (1, 2)]
    screened = (f"{SECRET}-SF-1", "SCRNFAIL", "Screen Failure", None)
    everyone = [*people, screened]
    study = f"{SECRET}-01"

    def head(domain: str, count: int) -> list[tuple]:
        return [("STUDYID", "char", "", [study] * count),
                ("DOMAIN", "char", "", [domain] * count)]

    return {
        "dm": [*head("DM", 7), ("USUBJID", "char", "", [p[0] for p in everyone]),
               ("ARMCD", "char", "", [p[1] for p in everyone]),
               ("ARM", "char", "", [p[2] for p in everyone]),
               ("ACTARMCD", "char", "", [p[1] for p in everyone]),
               ("ACTARM", "char", "", [p[2] for p in everyone])],
        "ex": [*head("EX", 6), ("USUBJID", "char", "", [p[0] for p in people]),
               ("EXSEQ", "num", "", [1.0] * 6),
               ("EXTRT", "char", "", [f"DRUG {SECRET}" if p[3] else f"PLACEBO {SECRET}"
                                      for p in people]),
               ("EXDOSE", "num", "", [p[3] for p in people]),
               ("EXDOSU", "char", "", ["mg"] * 6),
               ("EXDOSFRQ", "char", "", ["QD"] * 6),
               ("EXSTDTC", "char", "", ["2024-01-0" + str(n + 1) for n in range(6)])],
        "ta": [*head("TA", 3), ("ARMCD", "char", "", [a[0] for a in ARMS]),
               ("ARM", "char", "", [a[1] for a in ARMS]),
               ("TAETORD", "num", "", [1.0] * 3), ("ETCD", "char", "", ["TRT"] * 3),
               ("EPOCH", "char", "", ["TREATMENT"] * 3)],
        "ts": [*head("TS", 5), ("TSSEQ", "num", "", [1.0, 1.0, 2.0, 1.0, 1.0]),
               ("TSPARMCD", "char", "", ["RANDOM", "DOSE", "DOSE", "DOSU", "INTMODEL"]),
               ("TSVAL", "char", "", ["Y", "5", "10", "mg", "PARALLEL"])],
        "ae": [*head("AE", 1), ("USUBJID", "char", "", [people[0][0]]),
               ("AESEQ", "num", "", [1.0]), ("AETERM", "char", "", [f"HEADACHE {SECRET}"])],
    }


def column(study: dict, domain: str, name: str) -> list:
    """The values of a column of the study, to change in place."""
    return next(c[3] for c in study[domain] if c[0] == name)


def write_dataset_json(path: Path, name: str, columns: list[tuple]) -> None:
    kinds = {"char": "string", "num": "float"}
    rows = [[c[3][r] for c in columns] for r in range(len(columns[0][3]))]
    path.write_text(json.dumps({
        "datasetJSONCreationDateTime": "2024-01-01T00:00:00", "datasetJSONVersion": "1.1.0",
        "itemGroupOID": f"IG.{name}", "records": len(rows), "name": name, "label": name,
        "columns": [{"itemOID": f"IT.{c[0]}", "name": c[0], "label": c[0],
                     "dataType": kinds[c[1]]} for c in columns], "rows": rows},
        ensure_ascii=False), encoding="utf-8")


SAP = [f"The safety set holds every subject dosed. {SECRET}",
       "Adverse events are counted once per subject."]


def write_study(folder: Path, study: dict | None = None, sap: str | None = None) -> Path:
    """The folder a person has: the SDTM as transport files, and a plan as text."""
    folder.mkdir(parents=True, exist_ok=True)
    for domain, columns in (study or small_study()).items():
        write_xpt(folder / f"{domain}.xpt", domain.upper(), columns)
    (folder / "sap.txt").write_text(sap if sap is not None else "\n\n".join(SAP) + "\n",
                                    encoding="utf-8")
    return folder
