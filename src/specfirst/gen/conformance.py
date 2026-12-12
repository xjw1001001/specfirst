"""The ADaM columns of the house standard that are there for conformance alone (P3,
ADR-048 decision 6 as amended on 2026-12-10).

P3 of a kit of the scope m1 asks that no column of its ADaM is unused: every column is
in the layer `printed` or `used` of ADR-046 decision 1 (SME-85: an analysis reads it, a
decision reaches it, or something used is made from it; `used_by_layers`), or it is in
the layer `conformance` and named here with its source. PLAN.md 9.3 names the variables
used but not printed as a layer of their own, so one rule, SME-85's, serves generation
and scoring. The house specs of open-default@3 carry no tag for a conformance column;
this list goes to base for a record in standard/BACKLOG.yaml for open-default@4 (the tag
conformance_only), through the std track. Nothing under standard/ changes here.

The sources, by kind:

- `catalog`: a note of catalog@3 (`deferred` in standard/catalog@3/catalog.yaml) names
  the column as a conformance variable of the house's parent spec. Checked by script:
  a unit test reads the note. (No column of the list has this kind now: the four it
  named are in the layer `used`.)
- `pharmaverseadam`: the column stands in the dataset of the same name of
  pharmaverseadam (third_party/SOURCES.md, tag v1.4.0), a public ADaM built by
  admiral, so a reviewer meets it in a public ADaM of the kind. Checked once by script
  with R on the fetch cache; the commands and their output are in the report of gen-2c
  (the columns of ADVS: its third writing of the m1 kits).
- `adamig`: a variable class of ADaMIG v1.3 or the OCCDS v1.1 document, for a column of
  the layer `conformance` without a source of the two kinds above. Judged, not checked
  by script, pending SME review. One column has this kind: ADVS.AVALU, the unit of an
  analysis value (the class decision 6 names), which pharmaverseadam's advs does not
  carry; eight other BDS datasets of pharmaverseadam v1.4.0 do (adbcva_ophtha among
  them; checked with R, the report of gen-2c), the house writes it (issue #17).

Per recommendation, pending SME review: SME-93, taken with SME-85, asks whether the
columns named here are there for conformance alone; one of them (ADVS.AVALU) is judged.

`python -m specfirst.gen.conformance KIT [visible|twin]` prints the layers of a built
kit: the command of the amendment of ADR-048.
"""

from __future__ import annotations

CATALOG = "catalog"
PUBLIC_ADAM = "pharmaverseadam"
ADAMIG = "adamig"
# The version of pharmaverseadam pinned in third_party/SOURCES.md (a unit test holds it).
PUBLIC_ADAM_TAG = "v1.4.0"

# (dataset, column) -> (kind of source, the place in it)
COLUMNS: dict[tuple[str, str], tuple[str, str]] = {
    ("ADAE", "AEACN"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AEBODSYS"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AEOUT"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AESER"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AESEV"): (PUBLIC_ADAM, "adae"),
    ("ADAE", "AETERM"): (PUBLIC_ADAM, "adae"),
    ("ADSL", "ACTARM"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "AGEU"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "ARM"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "ETHNIC"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "RANDDT"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "RFSTDTC"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "SITEID"): (PUBLIC_ADAM, "adsl"),
    ("ADSL", "SUBJID"): (PUBLIC_ADAM, "adsl"),
    # The columns of ADVS that a kit without an end-of-treatment record leaves in the layer
    # conformance (kit 10 of the seed gen-2c, its third writing).
    ("ADVS", "ASEQ"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "AVALU"): (ADAMIG, "the unit of an analysis value"),
    ("ADVS", "DTYPE"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "PARAM"): (PUBLIC_ADAM, "advs"),
    ("ADVS", "VISITNUM"): (PUBLIC_ADAM, "advs"),
}

# The point for the SME of the whole list, taken with SME-85 (base, 2026-12-10; ADR-048
# decision 10 and the amendment of decision 6). A judged column (kind `adamig`) would get
# a row under it.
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

    A stand-in: once read-1e of the track rounds is on main, P3 calls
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


def _known(column: str, named: dict[tuple[str, str], tuple[str, str]]) -> bool:
    return tuple(column.removeprefix("adam:").split(".", 1)) in named


def orphans(columns: dict[str, list[str]], edges: list[dict], bound: set[str],
            named: dict[tuple[str, str], tuple[str, str]] | None = None,
            through: dict[str, list[str]] | None = None) -> list[str]:
    """The ADaM columns of a kit that are unused: in the layer `conformance` of SME-85 and
    not named in the list with a source.

    `columns`: dataset -> its column names (the built ADaM); `edges`: the edges of the
    kit's graph; `bound`: the elements the decisions of the kit set (coverage.json);
    `through`: column -> its working columns (`through_of`).
    """
    named = COLUMNS if named is None else named
    used = used_by_layers(columns, edges, bound, through)
    return [f"adam:{dataset}.{column}" for dataset in sorted(columns)
            for column in sorted(columns[dataset])
            if f"adam:{dataset}.{column}" not in used and (dataset, column) not in named]


def listed_but_used(columns: dict[str, list[str]], edges: list[dict], bound: set[str],
                    named: dict[tuple[str, str], tuple[str, str]] | None = None,
                    through: dict[str, list[str]] | None = None) -> list[str]:
    """The columns of a kit that the list names while SME-85 puts them in the layer
    `printed` or `used`: no failure (the column is used), but a name the kit does not
    need; the report of gen-2c counts them over the kits."""
    named = COLUMNS if named is None else named
    used = used_by_layers(columns, edges, bound, through)
    return sorted(column for column in used if _known(column, named))


def first_rule(edges: list[dict], bound: set[str]) -> set[str]:
    """What decision 6 as first written counted as used: on the way of a cell, or set by
    a decision. Kept for the report of the amendment only (`report`)."""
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
    return seen | bound


def through_of(kit_dir, sdtm_dir: str, sdtm: dict[str, set[str]]) -> dict[str, list[str]]:
    """ADaM column -> the working columns its rule passes through, from the kit's specs
    resolved without data (`specfirst.score.candidate.passes_through`)."""
    from types import SimpleNamespace

    from specfirst.gen import gold
    from specfirst.machine import runner
    from specfirst.score.candidate import passes_through

    plans = runner.resolve_project(kit_dir, gold.PROJECT, sdtm_dir)
    return passes_through(plans, {name.lower(): SimpleNamespace(column_names=sorted(names))
                                  for name, names in sdtm.items()})


def read_kit(kit_dir, which: str = "twin"):
    """The ADaM columns, graph edges, decided elements and working columns of one dataset
    (visible or twin) of a built kit."""
    import json

    import pyarrow.parquet as pq

    from specfirst.gen import gold
    from specfirst.machine.canonical import read_jsonl

    sdtm_dir, place = gold.PLACES[which]
    folder = kit_dir / place
    columns = {path.stem.upper(): pq.read_schema(path).names
               for path in sorted((folder / gold.ADAM).glob("*.parquet"))}
    sdtm = {path.stem.upper(): set(pq.read_schema(path).names)
            for path in sorted((kit_dir / sdtm_dir).glob("*.parquet"))}
    edges = read_jsonl(folder / gold.GRAPH / "edges.jsonl")
    with open(folder / gold.GRAPH / "coverage.json", encoding="ascii") as handle:
        reached = json.load(handle).get("decisions") or {}
    bound = {element for entry in reached.values() for element in entry.get("binds", [])}
    return columns, edges, bound, through_of(kit_dir, sdtm_dir, sdtm)


def report(columns: dict[str, list[str]], edges: list[dict], bound: set[str],
           through: dict[str, list[str]]) -> list[str]:
    """The layers of a kit's ADaM, against decision 6 as first written and as amended."""
    every = sorted(f"adam:{dataset}.{column}" for dataset, names in columns.items()
                   for column in names)
    used = used_by_layers(columns, edges, bound, through)
    before = [column for column in every if column not in first_rule(edges, bound)]
    layer = [column for column in every if column not in used]
    unused = orphans(columns, edges, bound, through=through)
    return [
        f"ADaM columns: {len(every)}",
        f"decision 6 as first written (on the way of a cell or set by a decision): "
        f"{len(every) - len(before)}; names it needed: {len(before)}",
        f"of those {len(before)}: printed or used under SME-85: "
        f"{sum(1 for column in before if column in used)}; in its layer conformance: "
        f"{sum(1 for column in before if column not in used)}",
        f"printed or used under SME-85: {len(used)}; layer conformance: {len(layer)}: "
        + ", ".join(column.removeprefix("adam:") for column in layer),
        f"named by conformance.COLUMNS ({len(COLUMNS)}): "
        f"{sum(1 for column in layer if _known(column, COLUMNS))} of the layer; "
        f"unused (P3 as amended): {len(unused)}"
        + (": " + ", ".join(unused) if unused else ""),
        f"named but used here: {len(listed_but_used(columns, edges, bound, through=through))}",
    ]


def main(argv: list[str] | None = None) -> int:
    import sys
    from pathlib import Path

    args = sys.argv[1:] if argv is None else argv
    if not args or len(args) > 2 or (len(args) == 2 and args[1] not in ("visible", "twin")):
        print("usage: python -m specfirst.gen.conformance KIT [visible|twin]")
        return 2
    which = args[1] if len(args) == 2 else "twin"
    print(f"kit {args[0]} ({which})")
    for line in report(*read_kit(Path(args[0]), which)):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
