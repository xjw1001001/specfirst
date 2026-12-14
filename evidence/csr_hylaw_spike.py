"""Spike: CSR Table 14-6.06 (Shifts of Hy's Law Values During Treatment).

Usage: python csr_hylaw_spike.py <adam_dir>

Rebuilds the 51 printed cells of the table (counts, percents and two CMH
p-values) from the public ADLBHY and ADLBC datasets and compares them with
the values printed in the CSR (page 138 of CSR.pdf in R Consortium Pilot 6).
The printed values are read from that page on every run: the PDF is taken
from the fetch cache (`specfirst fetch`) and held to its SHA-256 in
third_party/sources.yaml, poppler's pdftotext turns the page into text
(specfirst.machine.csrparse.page_text), and `read_page` parses it. The parse
is fail-closed: it refuses the page unless the layout is the one it expects
and every number of the body is used exactly once (rule 4: no CSR value is
typed into this file; owner's decision of 2026-12-14).

Three variants are built. They differ in two decisions:

  shift rule     footnote:   a subject changes status when any visit during
                             treatment differs from baseline (CSR footnote 1)
                 worst_case: a subject is High when any visit during
                             treatment is high. This is the SAP's rule
                             (section 11.5: "the most extreme value").
  baseline rule  reference:  the baseline of the reference ADaM: the
                             scheduled screening visit only. The SAP says
                             baseline is the value collected at Visit 1.
                 last_predose: the last value before the first dose date,
                             unscheduled visits included. It gives the same
                             status as the reference for the 252 subjects
                             who have a screening value, and a baseline to
                             the 2 subjects who have none.

Expected output (reference ADaM of Pilot 7; SciPy 1.18.1):
  footnote   + reference     38 of 51   p 0.405 and 0.386
  worst_case + reference     45 of 51   p 0.405 and 0.386
  worst_case + last_predose  51 of 51   p 0.392 and 0.381
"""
import re
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import chi2

from specfirst import paths, sources
from specfirst.fetch import sha256_of
from specfirst.machine import csrparse

# Where the table is: the pinned file of the fetch cache, its page and its number.
SOURCE, DOCUMENT = "p6", "documents/CSR.pdf"
PAGE, TABLE = 138, "14-6.06"

# The layout the parse expects. Each block of the body is one parameter: its
# label (the ADaM's PARAM), then the rows n, Normal and High (the status during
# treatment). Each arm has two sub-columns, the subjects normal and the subjects
# high at baseline; their headers hold the words Normal and High. A column of
# p-values stands right of the arms, with a value on the row n only.
ROWS = ("n", "Normal", "High")
ARMS, BLOCKS = 3, 2
END = "NOTES:"  # the line that ends the body
NEAR = 2  # how far a word of the column header may stand outside its arm's rule

_ARM = re.compile(r"(\S+(?: \S+)*) \(N=\s*(\d+)\)")
_RULE = re.compile(r"_{3,}")
_WORD = re.compile(r"\S+")
_CELL = re.compile(r"(\d+)\(\s*(\d+)%\)|\d+\.\d+|\d+")  # a count and its percent, a p, a count
_NUMBER = re.compile(r"\d+(?:\.\d+)?")
_LETTERS = re.compile(r"[A-Za-z]+")
_DIGIT = re.compile(r"\d")


class PageError(ValueError):
    """The page is not the table the spike expects, or the PDF is not the pinned one."""


def csr_pdf(cache, manifest):
    """The pinned CSR.pdf of the fetch cache, after its SHA-256 is held to its pin."""
    pin = next((f for f in manifest.files if f.source == SOURCE and f.path == DOCUMENT), None)
    if pin is None:
        raise PageError(f"third_party/sources.yaml pins no file {SOURCE}/{DOCUMENT}")
    pdf = Path(cache) / SOURCE / DOCUMENT
    if not pdf.is_file():
        raise PageError(f"{SOURCE}/{DOCUMENT} is not in the fetch cache {cache}: run "
                        "`specfirst fetch` (and `. scripts/env.sh`)")
    found = sha256_of(pdf)
    if found != pin.sha256:
        raise PageError(f"{SOURCE}/{DOCUMENT}: SHA-256 {found}, but third_party/sources.yaml "
                        f"pins {pin.sha256}")
    return pdf


def _shape(text):
    """Text of the page as its shape: the layout's own words (n, Normal, High, NOTES:)
    kept, other letters '*', digits '#'. A refusal names what it found this way and
    never quotes the page (rule 4): under the gate base-0 it reaches a gate log, and a
    gate log is committed."""
    return " ".join(word if word in (*ROWS, END) else _DIGIT.sub("#", _LETTERS.sub("*", word))
                    for word in text.split())


def _words(line):
    return [(m.start(), m.end(), m.group()) for m in _WORD.finditer(line)]


def _phrases(words):
    """Words one blank apart, joined: [(start, end, [words])]."""
    out = []
    for start, end, word in words:
        if out and start - out[-1][1] <= 1:
            out[-1] = (out[-1][0], end, out[-1][2] + [word])
        else:
            out.append((start, end, [word]))
    return out


def _arm_of(rules, centre):
    """The arm whose rule stands over a header word's centre, or 'stub', 'p' or None."""
    if centre < rules[0][0] - NEAR:
        return "stub"
    if centre > rules[-1][1] + NEAR:
        return "p"
    distance = [max(start - centre, centre - end, 0) for start, end in rules]
    near = [n for n, d in enumerate(distance) if d <= NEAR]
    if len(near) != 1:
        return None
    return near[0]


def _status(baseline):
    return ("normal", "high")[baseline] + " at baseline"


def _body(lines):
    """The lines of the body: from the first empty line under the line of rules to the
    line NOTES:, read without the parse (for `completeness`)."""
    rule = next((n for n, line in enumerate(lines) if _RULE.search(line)), len(lines))
    start = next((n for n in range(rule, len(lines)) if not lines[n].strip()), len(lines))
    end = next((n for n in range(start, len(lines)) if lines[n].strip().startswith(END)),
               len(lines))
    return lines[start:end]


def completeness(text, page):
    """Why the parsed page does not hold every number of the page's body; nothing when
    it does.

    The numbers of the body are counted again from the text alone, labels included,
    and held as a multiset to the numbers of the parsed page: its counts, the
    percents printed beside them, its p-values and the numbers in its block labels.
    A number the parse lost, added, read twice or read wrong fails it. The messages
    give counts only (rule 4)."""
    on_page = Counter(number for line in _body(text.splitlines())
                      for number in _NUMBER.findall(line))
    parsed = Counter()
    for block in page["blocks"]:
        parsed.update(_NUMBER.findall(block["label"]))
        parsed.update(str(value) for arm in block["counts"] for side in arm for value in side)
        parsed.update(value for arm in block["pct"] for side in arm for value in side
                      if value is not None)
        parsed.update([block["p"]])
    problems = []
    if on_page - parsed:
        problems.append(f"{sum((on_page - parsed).values())} numbers of the body are not in "
                        "the parsed page")
    if parsed - on_page:
        problems.append(f"{sum((parsed - on_page).values())} numbers of the parsed page are "
                        "not in the body")
    return problems


def read_page(text):
    """The printed values of Table 14-6.06 on its page of text, or PageError.

    Returns {"arms": [(label, N)], "blocks": [{"label", "counts", "pct", "p"}]},
    the blocks in page order; per arm, counts holds (n, Normal, High) for the
    subjects normal and for those high at baseline, pct the percents printed
    next to Normal and High (None for a bare count), p the p-value as printed.

    Every number right of the labels is a cell in exactly one column, and every
    column is filled as the layout says; `completeness` then counts the numbers
    of the body again, labels included. A number on a line of label text joins
    the block's label: `parameters_of` refuses a label no PARAM has.
    """
    lines = text.splitlines()
    heading = f"Table {TABLE}"
    at = [n for n, line in enumerate(lines) if line.strip() == heading]
    if len(at) != 1:
        raise PageError(f"the page has {len(at)} lines '{heading}', expected 1")
    arm_at = next((n for n in range(at[0] + 1, len(lines)) if "(N=" in lines[n]), None)
    if arm_at is None:
        raise PageError(f"{heading}: no line with the arms and their N, '<label> (N=<n>)'")
    groups = list(_ARM.finditer(lines[arm_at]))
    if len(groups) != ARMS or _ARM.sub("", lines[arm_at]).strip():
        raise PageError(f"{heading}: the line of the arms has {len(groups)} groups "
                        f"'<label> (N=<n>)', expected {ARMS}, and nothing else: "
                        f"{_shape(lines[arm_at])!r}")
    arms = [(g.group(1), int(g.group(2))) for g in groups]
    rule_line = lines[arm_at + 1] if arm_at + 1 < len(lines) else ""
    rules = [(m.start(), m.end() - 1) for m in _RULE.finditer(rule_line)]
    if len(rules) != ARMS or _RULE.sub("", rule_line).strip():
        raise PageError(f"{heading}: the line under the arms has {len(rules)} rules, "
                        f"expected {ARMS}, and nothing else")
    for number, (g, (start, end)) in enumerate(zip(groups, rules, strict=True), 1):
        if g.end() <= start or g.start() > end:
            raise PageError(f"{heading}: arm {number} does not stand over its rule")

    # The column header: the lines under the rules, up to the first empty one.
    first = arm_at + 2
    stop = next((n for n in range(first, len(lines)) if not lines[n].strip()), len(lines))
    sides = [[[], []] for _ in range(ARMS)]  # per arm, the phrases of its two sub-columns
    p_words = []
    for line in lines[first:stop]:
        by_arm = [[] for _ in range(ARMS)]
        for start, end, word in _words(line):
            arm = _arm_of(rules, (start + end - 1) / 2)
            if arm is None:
                raise PageError(f"{heading}: a word of the column header, {_shape(word)!r} "
                                f"at character {start}, stands under no arm")
            if arm == "p":
                p_words.append((start, end))
            elif arm != "stub":
                by_arm[arm].append((start, end, word))
        for arm, words in enumerate(by_arm):
            if not words:
                continue
            phrases = _phrases(words)
            if len(phrases) != 2:
                raise PageError(f"{heading}: arm {arm + 1} has {len(phrases)} sub-column "
                                f"headers on a line, expected 2")
            for side, phrase in enumerate(phrases):
                sides[arm][side].append(phrase)
    if not p_words:
        raise PageError(f"{heading}: no header of the p-value column right of the arms")
    columns = []  # (start, end, arm, baseline); arm None for the p-value
    for arm, (left, right) in enumerate(sides):
        if not left:
            raise PageError(f"{heading}: arm {arm + 1} has no sub-column headers")
        said = [{w for p in side for w in p[2]} for side in (left, right)]
        if not (ROWS[1] in said[0] and ROWS[2] not in said[0]
                and ROWS[2] in said[1] and ROWS[1] not in said[1]):
            raise PageError(f"{heading}: arm {arm + 1}: the header of its left sub-column "
                            f"must hold the word {ROWS[1]!r} and that of its right one "
                            f"{ROWS[2]!r}; they read {_shape(' '.join(sorted(said[0])))!r} "
                            f"and {_shape(' '.join(sorted(said[1])))!r}")
        for baseline, side in enumerate((left, right)):
            columns.append((min(p[0] for p in side), max(p[1] for p in side), arm, baseline))
    columns.append((min(s for s, _ in p_words), max(e for _, e in p_words), None, None))
    for (_, end, *_), (start, _, *_) in zip(columns, columns[1:], strict=False):
        if end > start:
            raise PageError(f"{heading}: two columns of the header overlap")

    def name(column):
        _, _, arm, baseline = column
        return "the p-value" if arm is None else f"arm {arm + 1}, {_status(baseline)}"

    # The body: the lines after the header, up to the notes. A label is the text left
    # of the first column; a word that runs into it is text that is no cell.
    end_at = next((n for n in range(stop, len(lines)) if lines[n].strip().startswith(END)),
                  None)
    if end_at is None:
        raise PageError(f"{heading}: the page has no line that starts with {END!r}")
    blocks, pending, block = [], [], None
    for n in range(stop, end_at):
        line = lines[n]
        if not line.strip():
            continue
        label_words = [w for w in _words(line) if w[1] <= columns[0][0]]
        label = " ".join(w[2] for w in label_words)
        rest_at = label_words[-1][1] if label_words else 0
        rest = line[rest_at:]
        if _CELL.sub("", rest).strip():
            raise PageError(f"{heading}, line {n + 1}: text that is no cell: "
                            f"{_shape(_CELL.sub(' ', rest))!r}")
        row = ROWS[len(block["rows"])] if block else ROWS[0]
        where = f"{heading}, block {len(blocks) + 1}, row {row!r}"
        cells = {}
        for m in _CELL.finditer(rest):
            start, end = rest_at + m.start(), rest_at + m.end()
            hit = [c for c in columns if start < c[1] and c[0] < end]
            if not hit:
                raise PageError(f"{where}: the text {_shape(m.group())!r} at character "
                                f"{start} is in no column")
            if len(hit) > 1:
                raise PageError(f"{where}: the text {_shape(m.group())!r} at character "
                                f"{start} overlaps two columns, {name(hit[0])} and "
                                f"{name(hit[1])}")
            if hit[0] in cells:
                raise PageError(f"{where}: two cells in the column of {name(hit[0])}, at "
                                f"characters {rest_at + cells[hit[0]].start()} and {start}")
            cells[hit[0]] = m
        if not cells:
            if block:
                raise PageError(f"{where}: a line without cells, {_shape(label)!r}, inside "
                                "the block")
            pending.append(label)
            continue
        if not block:
            if not label_words or label_words[-1][2] != ROWS[0]:
                raise PageError(f"{where}: expected the row {ROWS[0]!r} at the end of a "
                                f"parameter's label, found {_shape(label)!r}")
            title = " ".join([*pending, *(w[2] for w in label_words[:-1])])
            if not title:
                raise PageError(f"{where}: the block has no parameter label")
            block, pending = {"label": title, "rows": []}, []
        elif label != row:
            raise PageError(f"{where}: expected the row {row!r}, found {_shape(label)!r}")
        values = {}
        for column in columns:
            m = cells.get(column)
            if column[2] is None:
                if row == ROWS[0] and (m is None or "." not in m.group()):
                    raise PageError(f"{where}: no p-value in the column of the p-value")
                if row != ROWS[0] and m is not None:
                    raise PageError(f"{where}: a cell {_shape(m.group())!r} in the column of "
                                    f"the p-value, which only the row {ROWS[0]!r} has")
                if m is not None:
                    values[column] = m.group()
                continue
            if m is None:
                raise PageError(f"{where}: no cell in the column of {name(column)}")
            if "." in m.group() or (row == ROWS[0] and m.group(1)):
                raise PageError(f"{where}: the cell {_shape(m.group())!r} in the column of "
                                f"{name(column)} is not a count")
            values[column] = (int(m.group(1) or m.group()), m.group(2))
        block["rows"].append(values)
        if len(block["rows"]) == len(ROWS):
            blocks.append(block)
            block = None
    if block or pending:
        raise PageError(f"{heading}: the body ends inside a block")
    if len(blocks) != BLOCKS:
        raise PageError(f"{heading}: the body has {len(blocks)} blocks of rows "
                        f"{', '.join(map(repr, ROWS))}, expected {BLOCKS}")

    out = []
    for number, b in enumerate(blocks, 1):
        n_row, normal, high = b["rows"]
        counts, pct = [], []
        for arm in range(ARMS):
            arm_counts, arm_pct = [], []
            for baseline in (0, 1):
                column = next(c for c in columns if c[2] == arm and c[3] == baseline)
                n, low, up = n_row[column][0], normal[column], high[column]
                if n != low[0] + up[0]:
                    raise PageError(f"{heading}, block {number}, arm {arm + 1}, "
                                    f"{_status(baseline)}: n is not the sum of the rows "
                                    f"{ROWS[1]} and {ROWS[2]}")
                arm_counts.append((n, low[0], up[0]))
                arm_pct.append((low[1], up[1]))
            counts.append(tuple(arm_counts))
            pct.append(tuple(arm_pct))
        out.append({"label": b["label"], "counts": counts, "pct": pct,
                    "p": n_row[columns[-1]]})
    page = {"arms": arms, "blocks": out}
    problems = completeness(text, page)
    if problems:
        raise PageError(f"{heading}: the parsed page is not the whole body: "
                        + "; ".join(problems))
    return page


def printed_cells(page):
    """How many printed values the spike compares: counts, percents and p-values."""
    return sum(len(ROWS) * 2 * len(b["counts"]) + 1 for b in page["blocks"]) + sum(
        v is not None for b in page["blocks"] for arm in b["pct"] for side in arm for v in side)


def parameters_of(data, page):
    """The PARAMCD of each block: the parameter whose PARAM is the block's label."""
    labels = {}
    for code, label in data.select("PARAMCD", "PARAM").unique().iter_rows():
        labels.setdefault(" ".join(label.split()), set()).add(code)
    codes = []
    for number, block in enumerate(page["blocks"], 1):
        found = labels.get(" ".join(block["label"].split()), set())
        if len(found) != 1:
            raise PageError(f"block {number}: its label, {_shape(block['label'])!r}, names "
                            f"{len(found)} parameters of the data, expected 1")
        codes.append(found.pop())
    return codes


def _names(label, trta):
    """Whether a page's arm label names an arm of the data: each of its words, a final
    '.' left out, starts the word of TRTA at its place."""
    words, theirs = label.lower().split(), trta.lower().split()
    return len(words) <= len(theirs) and all(
        word.rstrip(".") and their.startswith(word.rstrip("."))
        for word, their in zip(words, theirs, strict=False))


def arms_of(data, page):
    """The TRTA of each column of arms: the arms of the data in the order of TRTAN, each
    held to the column's label (`_names`) and to its N."""
    found = (data.group_by("TRTAN", "TRTA").agg(pl.col("USUBJID").n_unique().alias("N"))
             .sort("TRTAN"))
    if found.height != len(page["arms"]):
        raise PageError(f"the data have {found.height} arms (TRTAN, TRTA), the page "
                        f"{len(page['arms'])}")
    names = []
    for number, (row, (label, n)) in enumerate(
            zip(found.iter_rows(named=True), page["arms"], strict=True), 1):
        if not _names(label, row["TRTA"]):
            raise PageError(f"column {number} of the page: its label, {_shape(label)!r}, does "
                            "not name the arm the data put there by the order of TRTAN")
        if row["N"] != n:
            raise PageError(f"column {number} of the page: the arm the data put there by the "
                            "order of TRTAN does not have the page's N subjects")
        names.append(row["TRTA"])
    return names


def read_csr():
    """The printed values, parsed from the page of the pinned PDF in the fetch cache."""
    root = paths.repo_root(Path(__file__).resolve().parent)
    manifest = sources.load_manifest(sources.manifest_path(root))
    pdf = csr_pdf(paths.cache_dir(root), manifest)
    return read_page(csrparse.page_text(pdf, PAGE))


def half_up(x, places):
    q = Decimal(1).scaleb(-places)
    return str(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def cmh_general(tables):
    """Generalized CMH statistic for general association over strata.

    tables: list of (rows x columns) count arrays, one per stratum.
    A stratum with fewer than 2 subjects adds nothing. Returns (Q, df, p).
    """
    r, c = tables[0].shape
    keep = [i * c + j for i in range(r - 1) for j in range(c - 1)]
    d = np.zeros(len(keep))
    v = np.zeros((len(keep), len(keep)))
    for t in tables:
        t = np.asarray(t, dtype=float)
        n = t.sum()
        if n < 2:
            continue
        pr = t.sum(axis=1) / n
        pc = t.sum(axis=0) / n
        exp = n * np.outer(pr, pc)
        cov = n * n / (n - 1) * np.kron(np.diag(pr) - np.outer(pr, pr), np.diag(pc) - np.outer(pc, pc))
        d += (t - exp).reshape(-1)[keep]
        v += cov[np.ix_(keep, keep)]
    df = int(np.linalg.matrix_rank(v))
    q = float(d @ np.linalg.pinv(v) @ d)
    return q, df, float(chi2.sf(q, df))


def predose_baseline(adam_dir, subjects):
    """Baseline status from the last pre-dose chemistry record, unscheduled included."""
    c = pl.read_parquet(Path(adam_dir) / "adlbc.parquet")
    c = c.filter(pl.col("USUBJID").is_in(subjects) & pl.col("PARAMCD").is_in(["ALT", "AST", "BILI"])
                 & (pl.col("ADY") < 1))
    last = c.sort("ADT").group_by("USUBJID", "PARAMCD").agg(pl.col("R2A1HI").last())
    out = {}
    for s in subjects:
        r = {row["PARAMCD"]: row["R2A1HI"] for row in last.filter(pl.col("USUBJID") == s).iter_rows(named=True)}
        if not {"ALT", "AST", "BILI"} <= set(r):
            continue
        trans = r["ALT"] > 1.5 or r["AST"] > 1.5
        out[s] = {"TRANSHY": float(trans), "HYLAW": float(trans and r["BILI"] > 1.5)}
    return out


def build(adam_dir, page, shift_rule, baseline_rule):
    d = pl.read_parquet(Path(adam_dir) / "adlbhy.parquet").filter(pl.col("SAFFL") == "Y")
    arms = arms_of(d, page)
    ok = total = 0
    pvals = []
    for paramcd, ref in zip(parameters_of(d, page), page["blocks"], strict=True):
        x = d.filter((pl.col("PARAMCD") == paramcd) & (pl.col("AVISITN") > 0) & (pl.col("AVISITN") <= 24))
        if baseline_rule == "last_predose":
            # replace the baseline status of every subject by the rule's result
            subjects = sorted(set(x["USUBJID"].to_list()))
            fill = {s: v[paramcd] for s, v in predose_baseline(adam_dir, subjects).items()}
            x = x.with_columns(
                pl.col("USUBJID").replace_strict(fill, default=None, return_dtype=pl.Float64).alias("BASE"))
        x = x.filter(pl.col("BASE").is_not_null())
        # BASE and AVAL are 0 (normal) or 1 (high). SHIFT1 is not used: it is
        # empty for records that are high at baseline and high at the visit.
        subj = x.group_by("USUBJID", "TRTA", "BASE").agg(
            (pl.col("AVAL") == 1).any().alias("ANY_HIGH"),
            (pl.col("AVAL") != pl.col("BASE")).any().alias("ANY_CHANGE"))
        if shift_rule == "worst_case":
            subj = subj.with_columns(pl.col("ANY_HIGH").alias("HIGH"))
        else:
            subj = subj.with_columns(
                pl.when(pl.col("ANY_CHANGE")).then(pl.col("BASE") == 0).otherwise(pl.col("BASE") == 1).alias("HIGH"))
        strata = []
        for bl in (0, 1):
            tab = np.zeros((len(arms), 2))
            for i, arm in enumerate(arms):
                s = subj.filter((pl.col("TRTA") == arm) & (pl.col("BASE") == bl))
                tab[i, 1] = s.filter(pl.col("HIGH")).height
                tab[i, 0] = s.height - tab[i, 1]
            strata.append(tab)
        for i in range(len(arms)):
            for k, tab in enumerate(strata):
                n = int(tab[i].sum())
                for g, e in zip((n, int(tab[i, 0]), int(tab[i, 1])), ref["counts"][i][k]):
                    total += 1
                    ok += g == e
                for j in (0, 1):
                    e = ref["pct"][i][k][j]
                    if e is None:
                        continue
                    total += 1
                    ok += n > 0 and half_up(100 * tab[i, j] / n, 0) == e
        p = half_up(cmh_general(strata)[2], 3)
        pvals.append(p)
        total += 1
        ok += p == ref["p"]
    return ok, total, pvals


def main(adam_dir):
    try:
        page = read_csr()
        printed = [block["p"] for block in page["blocks"]]
        for shift_rule, baseline_rule in (("footnote", "reference"), ("worst_case", "reference"),
                                          ("worst_case", "last_predose")):
            ok, total, pvals = build(adam_dir, page, shift_rule, baseline_rule)
            print(f"shift={shift_rule:10s} baseline={baseline_rule:12s} equal {ok} of {total}  "
                  f"p-values {pvals[0]} and {pvals[1]}  (CSR prints {printed[0]} and {printed[1]})")
    except (PageError, csrparse.CsrError) as error:
        raise SystemExit(f"csr_hylaw_spike: {error}") from None


if __name__ == "__main__":
    main(sys.argv[1])
