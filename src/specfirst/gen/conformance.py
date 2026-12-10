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

Domain choice by recommendation, pending SME review.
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

# The judged columns are domain points: each has its number for the SME (base,
# 2026-12-09; ADR-048 decision 10).
SME = {
    ("ADAE", "ITTFL"): "SME-93",
    ("ADAE", "TRTA"): "SME-94",
    ("ADAE", "TRTP"): "SME-95",
    ("ADSL", "RANDFL"): "SME-96",
    ("ADVS", "AVALU"): "SME-97",
    ("ADVS", "ITTFL"): "SME-98",
}


def listing() -> list[str]:
    """The list as it goes to base, one line per column with its source: the catalog's
    note, the pharmaverseadam dataset at its pinned tag, or the judged class of ADaMIG
    with its SME number."""
    found = []
    for (dataset, column), (kind, place) in sorted(COLUMNS.items()):
        if kind == PUBLIC_ADAM:
            source = f"pharmaverseadam {PUBLIC_ADAM_TAG}, dataset {place}"
        elif kind == ADAMIG:
            source = f"ADaMIG v1.3 / OCCDS v1.1, judged: {place} ({SME[(dataset, column)]})"
        else:
            source = f"catalog@3, {place}"
        found.append(f"{dataset}.{column}: {source}")
    return found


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
