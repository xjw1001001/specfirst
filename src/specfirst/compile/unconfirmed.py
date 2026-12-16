"""What a compile of record version 2 refuses, and what it lists as unconfirmed (ADR-030,
decision 1; issue #35, item 3).

A record of version 2 may carry a `review` (ADR-029, decision 2): proposed, confirmed or
rejected, by a role. A record without one counts as proposed. A compile of a catalog of
record version 2 refuses a vector that holds:

    a rejected record     always: nobody compiles what a person of the role refused;
    an unconfirmed one    a record without `review` or proposed (a default record of a
                          provisional house default is proposed by the role it names),
                          unless the caller allows it (`--allow-proposed`).

With the flag the compile lists the unconfirmed decisions, and the provisional house rules
that its datasets reach, in compile.json (`unconfirmed`). A build copies the list into its
manifest and stamps every grid one of them reaches with the last footnote `stamp` writes.
A catalog of an earlier record version has no review: nothing is refused or listed.

Everything here is a function of the records and the house: no clock (rule R4).
"""

from __future__ import annotations

from collections.abc import Iterable

from specfirst.compile import records as record_rules
from specfirst.compile.catalog import Catalog

FLAG = "--allow-proposed"
STAMP = "Unconfirmed decisions"


def reviewed(catalog: Catalog) -> bool:
    """Whether the records of the catalog carry a review (record version 2 on)."""
    return catalog.record_schema in record_rules.REVIEWED


def screen(catalog: Catalog, records: list[dict]) -> tuple[list[dict], list[str]]:
    """The unconfirmed decisions of a vector, in its order, and a problem per rejected
    record. A record without a value compiles nothing and is neither."""
    if not reviewed(catalog):
        return [], []
    unconfirmed: list[dict] = []
    rejected: list[str] = []
    for record in records:
        if record.get("value") is None:
            continue
        name, unit = str(record.get("id")), str(record.get("unit"))
        review = record.get("review") if isinstance(record.get("review"), dict) else {}
        role = review.get("by")
        state = record_rules.review_state(record)
        if state == "rejected":
            rejected.append(f"{name} ({unit}): rejected by the {role}; a rejected record is "
                            "never compiled (ADR-030, decision 1)")
        elif state == "proposed":
            unconfirmed.append({"id": name, "unit": unit, "by": role,
                                **({"point": review["point"]} if review.get("point") else {})})
    return unconfirmed, rejected


def listed(unconfirmed: list[dict]) -> list[dict]:
    """The unconfirmed decisions as compile.json lists them: kind, ID, unit, the role that
    decides each and its point of the review list, where the record names them."""
    found = []
    for item in unconfirmed:
        entry = {"kind": "decision", "id": item["id"], "unit": item["unit"]}
        if item.get("by"):
            entry["by"] = item["by"]
        if item.get("point"):
            entry["point"] = item["point"]
        found.append(entry)
    return found


def rules_reached(house, adam_columns: dict[str, list[str]]) -> list[dict]:
    """The provisional rules of the house whose columns the compile writes, as compile.json
    lists them. Such a rule never stops a compile: no vector holds it (ADR-029, point D)."""
    found = []
    for rule in house.provisional_rules:
        binds = sorted(str(bind) for bind in rule.get("binds") or [])
        reached = [bind for bind in binds if bind.startswith("adam:") and
                   bind[len("adam:"):].partition(".")[2]
                   in adam_columns.get(bind[len("adam:"):].partition(".")[0], [])]
        if not reached:
            continue
        entry = {"kind": "rule", "id": str(rule.get("id")), "by": str(rule.get("decides"))}
        if rule.get("point"):
            entry["point"] = str(rule["point"])
        entry["binds"] = binds
        found.append(entry)
    return found


def refusals(unconfirmed: list[dict]) -> list[str]:
    """One problem per unconfirmed decision, naming the role that decides it."""
    found = []
    for item in unconfirmed:
        who = f"the {item['by']} decides it" if item.get("by") else "it has no review"
        found.append(f"{item['id']} ({item['unit']}): unconfirmed, {who}; {FLAG} compiles "
                     "it (ADR-030, decision 1)")
    return found


def refused(catalog: Catalog, records: list[dict], allow_proposed: bool) -> list[str]:
    """What a command that builds a vector says before it builds (`specfirst rebuild`,
    `specfirst edit`): every rejected record, and every unconfirmed one unless allowed."""
    proposed, rejected = screen(catalog, records)
    return rejected + ([] if allow_proposed else refusals(proposed))


def stamp(names: list[str]) -> str:
    """The last footnote of a grid that unconfirmed decisions or provisional rules reach:
    their IDs, each once, in the order given."""
    unique = list(dict.fromkeys(names))
    return f"{STAMP} ({len(unique)}): {', '.join(unique)}."


def is_stamp(footnote: str) -> bool:
    """Whether a footnote is the stamp, which a comparison of two builds leaves out."""
    return footnote.startswith(f"{STAMP} (")


def without_stamp(footnotes: Iterable[str] | None) -> list[str]:
    """The footnotes of a grid as a comparison reads them: the stamp left out (ADR-030,
    decision 1: gold with a candidate, a kit with its twin, a grid with its layout). The
    stamp is the last footnote; the same words in another place are a footnote of the
    table and stay (BACKLOG i35.one-stamp-rule; the scorer's `parts.without_stamp` is
    this rule)."""
    texts = [str(note) for note in footnotes or []]
    return texts[:-1] if texts and is_stamp(texts[-1]) else texts
