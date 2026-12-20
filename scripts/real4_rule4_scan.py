"""Rule 4 for real-4, the scan of gold's texts against the CSR (the base session's ruling on
the final review's C2-6, 2026-12-20). Evidence, not a checker: it is run once for the package
and its output stands in docs/reports/real-4.md.

Every string of the pilot kit's decision records and of the layouts of its outputs with a
reference is held against the CSR's text of the same output (its parsed grid: titles, column
labels, the population line, footnotes, row labels); a record that binds no such output is
held against all of them. Each run of 4 words or more that both share is sought in the
documents the kit pins, with the quoted proof's folding (accepted.typeset_folded), case and
the marks between words set aside. The output names counts, files, record IDs, field paths,
parts and run lengths, never a word of any text (rule 4).

Run from the checkout under WSL after `specfirst build cdiscpilot01` and `specfirst check
cdiscpilot01`: python scripts/real4_rule4_scan.py
"""

from __future__ import annotations

import html
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq
import yaml

from specfirst.machine import accepted, csrparse

KIT = Path("kits/cdiscpilot01")
BUILT = Path("build/kits/cdiscpilot01")
PARSED = Path("build/csr/cdiscpilot01")
WORD = re.compile(r"[a-z0-9]+")
LEAST = 4  # the shortest run that counts
LONG = 8  # runs this long or longer are listed with where they stand
NUMBER = "the table's number"
PARTS = {"titles": "title", "headers": "column label", "columns": "column label",
         "spanners": "column label", "stub": "column label", "population": "population",
         "footnotes": "footnote"}
ORDER = ("title", "column label", "population", "footnote", "row label")


def words(text: str) -> list[str]:
    """The words of a text after the quoted proof's folding, case and marks set aside."""
    return WORD.findall(accepted.typeset_folded(text).casefold())


def joined(found: list[str] | tuple[str, ...]) -> str:
    return " " + " ".join(found) + " "


def strings(value, path: str = ""):
    """(path, string) for every string in a nested value."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, list):
        for at, item in enumerate(value):
            yield from strings(item, f"{path}[{at}]")


def maximal_runs(ours: list[str], theirs: list[str]) -> list[tuple[int, int]]:
    """(start in ours, length) of every maximal common run of LEAST words or more; a run
    inside a longer one of the same string counts once."""
    found = set()
    for i in range(len(ours)):
        for j in range(len(theirs)):
            if ours[i] != theirs[j] or (i and j and ours[i - 1] == theirs[j - 1]):
                continue
            k = 0
            while i + k < len(ours) and j + k < len(theirs) and ours[i + k] == theirs[j + k]:
                k += 1
            if k >= LEAST:
                found.add((i, k))
    return sorted(run for run in found if not any(
        other != run and other[0] <= run[0] and run[0] + run[1] <= other[0] + other[1]
        for other in found))


def unmarked(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def main() -> None:
    kit = yaml.safe_load((KIT / "kit.yaml").read_text(encoding="utf-8"))
    tables = {ref["output"]: ref["source"]["table"] for ref in kit["references"]}
    # the CSR's texts of each output, by part
    csr_parts = {}
    for output, table in sorted(tables.items()):
        grid = json.loads((PARSED / f"{table}.json").read_text(encoding="utf-8"))
        parts = defaultdict(list)
        for key, part in PARTS.items():
            for _, text in strings(grid.get(key)):
                parts[part].append(words(text))
        for line in grid.get("lines") or []:
            if isinstance(line.get("label"), str):
                parts["row label"].append(words(line["label"]))
        csr_parts[output] = parts
    # the documents the kit pins, one folded run of words each
    documents = {}
    for document in kit["documents"]:
        path = BUILT / document["file"]
        if path.suffix.lower() == ".pdf":
            text = csrparse.page_text(path, None)
        else:
            text = unmarked(path.read_bytes().decode("cp1252", errors="replace"))
        documents[document["id"]] = joined(words(text))
    print("documents:", ", ".join(f"{doc} {len(text.split())} words"
                                  for doc, text in documents.items()))
    # the texts of gold: every string of a decision record and of a layout of an output
    gold = []  # (file, record or output, field, outputs, words)
    for path in sorted((KIT / "gold" / "decisions").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            bound = {item[4:] for item in record.get("binds") or [] if item[4:] in tables}
            for field, text in strings({k: v for k, v in record.items() if k != "id"}):
                gold.append((path.name, record["id"], field, sorted(bound or tables),
                             words(text)))
    for path in sorted((KIT / "gold" / "layout").glob("*.yaml")):
        if path.stem in tables:
            for field, text in strings(yaml.safe_load(path.read_text(encoding="utf-8"))):
                gold.append((path.name, path.stem, field, [path.stem], words(text)))
    print("gold strings:", len(gold), "of", len({item[0] for item in gold}), "files;",
          sum(len(item[4]) >= LEAST for item in gold), f"with {LEAST} words or more")
    # what the build prints: every string of its grids, and the text of its pages
    built = []
    for path in sorted((BUILT / "gold" / "grid").glob("*.json")):
        built += [joined(words(text)) for _, text in strings(json.loads(path.read_text(
            encoding="utf-8")))]
    for path in sorted((BUILT / "gold" / "out").glob("*.html")):
        built.append(joined(words(unmarked(path.read_text(encoding="utf-8")))))
    # the kit's data: the distinct text values of its SDTM datasets
    values = set()
    for path in sorted((BUILT / "inputs" / "data" / "sdtm").glob("*.parquet")):
        data = pq.read_table(path)
        for name in data.column_names:
            column = data.column(name)
            if str(column.type) in ("string", "large_string"):
                values |= {value for value in column.to_pylist() if isinstance(value, str)}
    data_texts = [joined(words(value)) for value in values]
    print("built texts:", len(built), "; data values:", len(data_texts))

    def longest_part(run: tuple[str, ...]) -> str:
        """Whether the run stands in a value of the data, else the longest part of it that
        stands in a document of the kit or a value of the data, and where."""
        if any(joined(run) in text for text in data_texts):
            return "run in the data"
        for size in range(len(run) - 1, 0, -1):
            for at in range(len(run) - size + 1):
                part = joined(run[at:at + size])
                where = [doc for doc, text in documents.items() if part in text] + (
                    ["data"] if any(part in text for text in data_texts) else [])
                if where:
                    return (f"run not in the data; its longest part in a document or the "
                            f"data {size} words (words {at + 1}-{at + size}, in "
                            f"{', '.join(where[:2])})")
        return "run not in the data; no word of it in a document or the data"

    counts = Counter()
    csr_only = set()
    long_runs = set()
    for source, owner, field, outputs, found in gold:
        if len(found) < LEAST:
            continue
        seen = set()
        for output in outputs:
            number = ("table",) + tuple(re.split(r"[-.]", tables[output]))
            for part, texts in csr_parts[output].items():
                for theirs in texts:
                    for start, length in maximal_runs(found, theirs):
                        run = tuple(found[start:start + length])
                        if (run, part) in seen:
                            continue
                        seen.add((run, part))
                        in_doc = [doc for doc, text in documents.items() if joined(run) in text]
                        counts[part, "runs"] += 1
                        counts[part, "in a document" if in_doc else "CSR only"] += 1
                        if length >= LONG:
                            long_runs.add((source, owner, field, part, length,
                                           ", ".join(in_doc) or "no document"))
                        if in_doc:
                            continue
                        if run == number:
                            counts[part, NUMBER] += 1
                            continue
                        printed = any(joined(found) in text for text in built)
                        csr_only.add((source, owner, field, part, length,
                                      "field printed" if printed else "field not printed",
                                      longest_part(run)))
    print(f"runs of {LEAST} words or more shared with the CSR's text of the same output, "
          "by part:")
    for part in ORDER:
        print(f"  {part}: runs {counts[part, 'runs']}, also in a kit document "
              f"{counts[part, 'in a document']}, CSR only {counts[part, 'CSR only']} (of them "
              f"the table's number alone, a name of the part: {counts[part, NUMBER]})")
    print(f"CSR-only runs besides the table's number: {len(csr_only)}")
    for item in sorted(csr_only):
        print(f"  {item[0]}; {item[1]}; {item[2]}; {item[3]}; {item[4]} words; {item[5]}; "
              f"{item[6]}")
    print(f"runs of {LONG} words or more: {len(long_runs)}")
    for item in sorted(long_runs):
        print(f"  {item[0]}; {item[1]}; {item[2]}; {item[3]}; {item[4]} words; in {item[5]}")


if __name__ == "__main__":
    main()
