"""The ADaM columns of the house standard that no table of M1 reads (P3, ADR-048 decision 6).

P3 of a kit of the scope m1 asks that every column of its ADaM is used: on the way of
a cell of an output (the graph: a cell shows a result, a result computes an analysis,
an analysis reads a column, a column derives from columns), set by a decision of the
kit (its binds in coverage.json), or named here, with its source. The house specs of
open-default@3 carry no tag for such a column; this list goes to base for a record in
standard/BACKLOG.yaml for open-default@4, through the std track. Nothing under
standard/ changes here.

The sources, by kind:

- `catalog`: a note of catalog@3 (`deferred` in standard/catalog@3/catalog.yaml) names
  the column as a conformance variable of the house's parent spec. Checked by script:
  a unit test reads the note.
- `pharmaverseadam`: the column stands in the dataset of the same name of
  pharmaverseadam (third_party/SOURCES.md, tag v1.4.0), a public ADaM built by
  admiral, so a reviewer meets it in a public ADaM of the kind. Checked once by script
  with R on the fetch cache; the command and its output are in the report of gen-2c.
- `adamig`: a variable class of ADaMIG v1.3 or the OCCDS v1.1 document (a population
  flag or a treatment variable copied from ADSL, a unit of an analysis value), not in
  the pharmaverseadam dataset of that name. Judged, not checked by script, pending SME
  review (ADR-048 decision 10).

Domain choice by recommendation, pending SME review: the judged columns are SME-93,
taken with SME-85 (ADR-046 decision 1, track rounds), the rule of the layers of an ADaM
column for scoring. A column of this list must be one that rule puts in the layer
`conformance` (no analysis reads it, no decision reaches it, nothing used is made from
it) wherever P3 needs its name: `against_layers` checks that on a built kit, and the
report of gen-2c gives its count.
"""

from __future__ import annotations

CATALOG = "catalog"
PUBLIC_ADAM = "pharmaverseadam"
ADAMIG = "adamig"
# The version of pharmaverseadam pinned in third_party/SOURCES.md (a unit test holds it).
PUBLIC_ADAM_TAG = "v1.4.0"

# (dataset, column) -> (kind of source, the place in it)
COLUMNS: dict[tuple[str, str], tuple[str, str]] = {
    ("ADAE", "AOCCFL"): (CATALOG, "deferred: ae.occurrence.flags"),
    ("ADAE", "AOCCPFL"): (CATALOG, "deferred: ae.occurrence.flags"),
    ("ADAE", "AOCCSFL"): (CATALOG, "deferred: ae.occurrence.flags"),
    ("ADSL", "DCSREAS"): (CATALOG, "deferred: disp.reason.source"),
    ("ADAE", "AEBODSYS"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AEOUT"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AESEQ"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AESEV"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AETERM"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "SAFFL"): (PUBLIC_ADAM, "adae"),
    ("ADSL", "ACTARM"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "AGEU"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "ARM"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "ARMCD"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "EOSDT"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "EOSSTT"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "ETHNIC"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "RANDDT"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "RFSTDTC"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "SITEID"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "SUBJID"): (PUBLIC_ADAM, "adsl"),
    ("ADVS", "ASEQ"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "AVISITN"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "DTYPE"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "PARAM"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "SAFFL"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "TRTA"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "TRTP"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "VISITNUM"): (PUBLIC_ADAM, "advs"),
    ("ADAE", "ITTFL"): (ADAMIG, "a population flag of ADSL copied to an occurrence dataset"),
    ("ADAE", "TRTA"): (ADAMIG, "OCCDS: the actual treatment of the record"),
    ("ADAE", "TRTP"): (ADAMIG, "OCCDS: the planned treatment of the record"),
    ("ADSL", "RANDFL"): (ADAMIG, "a subject-level population flag of ADSL"),
    ("ADVS", "AVALU"): (ADAMIG, "BDS: the unit of AVAL"),
    ("ADVS", "ITTFL"): (ADAMIG, "a population flag of ADSL copied to a BDS dataset"),
}

# The judged columns ask the SME one question, whether the column is there for
# conformance alone: one point, a row per column with its judgement (base, 2026-12-10;
# ADR-048 decision 10). A column whose reasoning differs from the others' would get a
# point of its own.
SME = "SME-93"


def listing() -> list[str]:
    """The list as it goes to base, one line per column with its source: the catalog's
    note, the pharmaverseadam dataset at its pinned tag, or the judged class of ADaMIG
    with the number of its point for the SME."""
    found = []
    for (dataset, column), (kind, place) in sorted(COLUMNS.items()):
        if kind == PUBLIC_ADAM:
            source = f"pharmaverseadam {PUBLIC_ADAM_TAG}, dataset {place}"
        elif kind == ADAMIG:
            source = f"ADaMIG v1.3 / OCCDS v1.1, judged: {place} ({SME})"
        else:
            source = f"catalog@3, {place}"
        found.append(f"{dataset}.{column}: {source}")
    return found


def used_by_layers(columns: dict[str, list[str]], edges: list[dict], bound: set[str],
                   through: dict[str, list[str]] | None = None) -> set[str]:
    """The ADaM columns in the layers `printed` or `used` of ADR-046 decision 1 (SME-85):
    read by an analysis, behind a printed cell or not; a column whose values can change
    with a decision (a decision sets it, one of its working columns or a column it derives
    from); and every column one of those derives from.

    A stand-in: once read-1e of the track rounds is on main, `against_layers` calls
    `specfirst.score.layers.mark` and this goes (base, 2026-12-10). Until then it follows
    that decision and its code on track rounds, and a unit test holds it to the cases
    rounds pins (tests/unit/test_layers.py there). `through`: ADaM column -> the working
    columns its rule passes through (`specfirst.score.candidate.passes_through`)."""
    through = through or {}
    following: dict[str, set[str]] = {}
    reading: dict[str, set[str]] = {}
    for edge in edges:
        if edge["type"] == "derives_from":
            following.setdefault(edge["from"], set()).add(edge["to"])
        elif edge["type"] in ("shows", "computes", "reads"):
            reading.setdefault(edge["from"], set()).add(edge["to"])

    def closure(start: set[str]) -> set[str]:
        seen, stack = set(start), list(start)
        while stack:
            for nxt in following.get(stack.pop(), ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        return seen

    read: set[str] = set()
    stack = sorted({edge["from"] for edge in edges
                    if edge["from"].startswith(("cell:", "ars:"))})
    while stack:
        node = stack.pop()
        if node not in read:
            read.add(node)
            stack += reading.get(node, ())
    decided_elements = {element for element in bound if element.startswith("adam:")}

    def decided(column: str) -> bool:
        dataset = column.rsplit(".", 1)[0]
        own = {column} | {f"{dataset}.{name}" for name in through.get(column, [])}
        return bool(own & decided_elements)

    every = {f"adam:{dataset}.{column}" for dataset, names in columns.items()
             for column in names}
    changeable = {column for column in every
                  if any(decided(other) for other in closure({column}))}
    return closure({node for node in read if node.startswith("adam:")} | changeable) & every


def against_layers(columns: dict[str, list[str]], edges: list[dict], bound: set[str],
                   named: dict[tuple[str, str], tuple[str, str]] | None = None,
                   through: dict[str, list[str]] | None = None) -> list[str]:
    """The columns of a kit that P3 lets pass by their name in this list alone while the
    rule of SME-85 counts them as used: such a column is not there for conformance alone,
    and its name here would contradict that rule."""
    named = COLUMNS if named is None else named
    needed = set(orphans(columns, edges, bound, {}))
    used = used_by_layers(columns, edges, bound, through)
    return sorted(column for column in needed & used
                  if tuple(column.removeprefix("adam:").split(".", 1)) in named)


def orphans(columns: dict[str, list[str]], edges: list[dict], bound: set[str],
            named: dict[tuple[str, str], tuple[str, str]] | None = None) -> list[str]:
    """The ADaM columns of a kit that are not used: on the way of no cell, set by no
    decision and named by no conformance rule.

    `columns`: dataset -> its column names (the built ADaM); `edges`: the edges of the
    kit's graph; `bound`: the elements the decisions of the kit set (coverage.json).
    """
    named = COLUMNS if named is None else named
    following: dict[str, set[str]] = {}
    for edge in edges:
        if edge["type"] in ("shows", "computes", "reads", "derives_from"):
            following.setdefault(edge["from"], set()).add(edge["to"])
    seen: set[str] = set()
    stack = sorted({edge["from"] for edge in edges if edge["from"].startswith("cell:")})
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack += following.get(node, ())
    return [f"adam:{dataset}.{column}" for dataset in sorted(columns)
            for column in sorted(columns[dataset])
            if f"adam:{dataset}.{column}" not in seen | bound
            and (dataset, column) not in named]
