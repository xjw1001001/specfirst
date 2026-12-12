"""Where each item of the reading notes was learned (issue #37; docs/decisions/ADR-041.md).

    standard/provenance/catalog@<n>.yaml   one file per version of the catalog, outside
                                           every version folder and every task folder

A reading note (`standard/catalog@<n>/knowledge/<entry>.md`) is a title, a
paragraph and bullets under three headings. Each paragraph and each bullet is
an item, named by its entry and its anchor: the first 12 hexadecimal digits of
the SHA-256 of its text, blanks collapsed and the bullet's dash left out. An
item whose text changes is a new item; the old one is removed.

The file of a version gives every item its evidence, a list of one or more of:

    {source: ID, where: TEXT}      a source of the version's sources.yaml at a place;
                                   public, but a source that holds a study's own
                                   documents (STUDY_SOURCES) or its displays and
                                   results (STUDY_EXAMPLES) is that study
    {entry: ID}                    the item's own catalog entry: its question, its
                                   alternatives and the sources it cites; public when
                                   one of those sources is. For an item the previous
                                   version lacks, and for a removal, it counts only when
                                   the entry's file changed since that version (the item
                                   follows the entry's change)
    {kit: SPLIT, seed: gate, number: N}
                                   kit N of the gate seed, whose seed is public; its
                                   split is the one the split plan gives N
    {kit: SPLIT, sha256: HEX}      a generated kit, by the `seed_sha256` of its
                                   kit.yaml; the reference to the kit (its number and
                                   ID) stays beside its seed file, outside the repository
    {study: ID}                    a study of tier B or C (STUDIES)

Evidence is held out when it is a dev, test or sealed kit or a study of tier
B or C (PLAN.md sections 6.1 and 6.7): it may show a reader's failure, never
make a rule. The rules (`problems`), each against the previous version of the
catalog (the one with the next lower number in standard/versions.yaml):

1. Every item has one record, every record one item, and every record names
   evidence of a known kind.
2. No rule from a held-out kit: an item that the previous version lacks
   needs evidence that is not held out (a public source or a train kit). The
   fix is to plant the pattern in a train kit first and cite that kit.
3. An item that the previous version has keeps all the evidence it had there.
4. Pruning is one way: an item of the previous version that this version
   lacks needs a record under `removed` whose evidence is not held out,
   unless all the evidence it had was held out. A held-out kit may show that
   an item is wrong; it cannot remove an item that a train kit or a public
   source made.

The versions whose provenance was reconstructed from the history
(RECONSTRUCTED: catalog@1 to @3, frozen before the rules existed) cannot
change: an item of them that breaks rule 2 is listed as one to prune
(`to_prune`), not failed. Every other version, frozen or draft, fails on it.

The rules hold a record to the kinds of evidence it declares. Where a person
or the improver really learned an item no check can know: a record that
misstates it is caught only by the review of the provenance diff.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from specfirst.compile import versions

FORMAT = 1
FOLDER = "standard/provenance"
KNOWLEDGE = "knowledge"
ANCHOR = re.compile(r"^[0-9a-f]{12}$")
HEX = re.compile(r"^[0-9a-f]{64}$")
TEXT = 60  # the characters of an item that its record repeats, for the person who edits
SPLITS = ("train", "dev", "test", "sealed")
HELD_OUT_SPLITS = ("dev", "test", "sealed")
# The studies of tiers B and C (PLAN.md section 6.1), and the sources of the catalog
# that hold a study's own documents: its SAP, CSR, specifications and reviews. The four
# studies of the FOIA releases on phmpt.org are of tier C (ADR-043); BNT162-01 is also
# reserved for its reading exam: nobody reads it before then.
STUDIES = {"cdiscpilot01": "C", "kn189": "B", "kn564": "B",
           "mrna-1273-p201": "C", "mrna-1273-p301": "C", "bnt162-01": "C", "c4591001": "C"}
STUDY_SOURCES = {"p6": "cdiscpilot01", "p7": "cdiscpilot01"}
# A public source whose example holds a study's displays and results: CDISC's ARS example
# "Common Safety Displays" is the pilot's (ADR-041, decision 3). Cited as a source it is
# that study; an entry that cites it stays public, as the ARS model is CDISC's standard.
STUDY_EXAMPLES = {"ars": "cdiscpilot01"}
PUBLIC, TRAIN, HELD_OUT = "public", "train", "held out"
UNCHANGED = "an unchanged entry"  # {entry} of a new or removed item whose entry did not change
# The versions whose provenance was written from the history (ADR-041, decision 5): an
# item of them on held-out evidence alone is listed to prune, not failed.
RECONSTRUCTED = ("catalog@1", "catalog@2", "catalog@3")


class ProvenanceError(ValueError):
    """A provenance file that cannot be read."""


@dataclass(frozen=True)
class Item:
    entry: str
    anchor: str
    text: str  # blanks collapsed
    line: int

    @property
    def key(self) -> tuple[str, str]:
        return self.entry, self.anchor


@dataclass
class Version:
    """A version of the catalog with its items and its provenance file."""

    label: str
    status: str
    items: dict[tuple[str, str], Item]
    records: dict[tuple[str, str], dict]
    removed: dict[tuple[str, str], dict]
    problems: list[str] = field(default_factory=list)


def squeeze(text: str) -> str:
    return " ".join(text.split())


def anchor_of(text: str) -> str:
    return hashlib.sha256(squeeze(text).encode("utf-8")).hexdigest()[:12]


def items_of(text: str, entry: str) -> list[Item]:
    """The items of a note: its paragraphs and its bullets, without the headings.

    A line that starts with `- ` starts a bullet; a blank line or a heading ends
    an item; any other line continues the open item or starts a paragraph.
    """
    found: list[Item] = []
    lines: list[str] = []
    start = 0

    def close() -> None:
        if lines:
            body = squeeze(" ".join(lines))
            found.append(Item(entry, anchor_of(body), body, start))
        lines.clear()

    for number, line in enumerate(text.replace("\r\n", "\n").split("\n"), start=1):
        if not line.strip() or line.startswith("#"):
            close()
            continue
        if line.startswith("- "):
            close()
            line = line[2:]
        if not lines:
            start = number
        lines.append(line.strip())
    close()
    return found


def note_items(folder: Path) -> tuple[dict[tuple[str, str], Item], list[str]]:
    """The items of every note of a catalog version's folder, by (entry, anchor)."""
    found: dict[tuple[str, str], Item] = {}
    problems = []
    notes = folder / KNOWLEDGE
    for path in sorted(notes.glob("*.md")) if notes.is_dir() else []:
        for item in items_of(path.read_text(encoding="ascii"), path.stem):
            if item.key in found:
                problems.append(f"{folder.name}: {item.entry}: two items with the same text "
                                f"(lines {found[item.key].line} and {item.line}), anchor "
                                f"{item.anchor}")
                continue
            found[item.key] = item
    return found, problems


def path_of(root: Path, label: str) -> Path:
    return root / FOLDER / f"{label}.yaml"


def _records(raw: object, label: str, part: str, problems: list[str]
             ) -> dict[tuple[str, str], dict]:
    found: dict[tuple[str, str], dict] = {}
    if raw is None:
        return found
    if not isinstance(raw, dict):
        problems.append(f"{label}: `{part}` is not a mapping of entries")
        return found
    for entry, anchors in raw.items():
        if not isinstance(anchors, dict):
            problems.append(f"{label}: {part} {entry}: not a mapping of anchors")
            continue
        for anchor, record in anchors.items():
            if not isinstance(anchor, str) or not ANCHOR.match(anchor):
                problems.append(f"{label}: {part} {entry}: the anchor {anchor!r} is not 12 "
                                "hexadecimal digits in quotes")
                continue
            if not isinstance(record, dict):
                problems.append(f"{label}: {part} {entry} {anchor}: not a mapping")
                continue
            found[(str(entry), anchor)] = record
    return found


def load(root: Path, label: str, status: str) -> Version:
    """A version: its items from the notes, its records from its provenance file."""
    items, problems = note_items(versions.folder(root, label))
    path = path_of(root, label)
    if not path.is_file():
        problems.append(f"{label}: no provenance file {FOLDER}/{label}.yaml")
        return Version(label, status, items, {}, {}, problems)
    raw = yaml.safe_load(path.read_text(encoding="ascii")) or {}
    if not isinstance(raw, dict):
        raise ProvenanceError(f"{path}: not a mapping")
    if raw.get("format") != FORMAT:
        problems.append(f"{label}: the provenance file has format {raw.get('format')!r}, "
                        f"not {FORMAT}")
    if raw.get("catalog") != label:
        problems.append(f"{label}: the provenance file names the catalog "
                        f"{raw.get('catalog')!r}")
    unknown = sorted(set(raw) - {"format", "catalog", "items", "removed"})
    if unknown:
        problems.append(f"{label}: the provenance file has the unknown keys "
                        + ", ".join(map(str, unknown)))
    records = _records(raw.get("items"), label, "items", problems)
    removed = _records(raw.get("removed"), label, "removed", problems)
    return Version(label, status, items, records, removed, problems)


def _entry_sources(folder: Path, entry: str) -> list[str] | None:
    path = folder / "entries" / f"{entry}.yaml"
    if not path.is_file():
        return None
    raw = yaml.safe_load(path.read_text(encoding="ascii")) or {}
    return [str(source.get("ref")) for source in raw.get("sources") or []
            if isinstance(source, dict)]


def _sources(folder: Path) -> set[str]:
    path = folder / "sources.yaml"
    if not path.is_file():
        return set()
    return set((yaml.safe_load(path.read_text(encoding="ascii")) or {}).get("sources") or {})


@dataclass(frozen=True)
class Context:
    """What evidence is judged against: the version's sources and entries, the split
    plan of the gate seed, and the held-out kits of the seen list."""

    folder: Path
    sources: frozenset[str]
    gate_splits: dict[int, str]
    seen_splits: dict[str, str]  # seed_sha256 of a kit -> its split, from kits/seen.yaml
    entries: dict[str, list[str] | None] = field(default_factory=dict, compare=False)
    texts: dict[str, bytes | None] = field(default_factory=dict, compare=False)

    def entry_sources(self, entry: str) -> list[str] | None:
        """The sources an entry of the version cites, read once."""
        if entry not in self.entries:
            self.entries[entry] = _entry_sources(self.folder, entry)
        return self.entries[entry]

    def entry_bytes(self, entry: str) -> bytes | None:
        """The bytes of an entry's file in the version, read once (None: no such entry)."""
        if entry not in self.texts:
            path = self.folder / "entries" / f"{entry}.yaml"
            self.texts[entry] = path.read_bytes() if path.is_file() else None
        return self.texts[entry]

    @classmethod
    def of(cls, root: Path, label: str) -> Context:
        from specfirst.gen import gate2, kits, splits

        folder = versions.folder(root, label)
        return cls(folder, frozenset(_sources(folder)),
                   {number: kits.split_of(number) for number in range(1, gate2.COUNT + 1)},
                   splits.seen_splits(root))


def classify(evidence: object, context: Context, entry: str | None = None,
             since: Context | None = None) -> tuple[str | None, str | None]:
    """The kind of a piece of evidence (public, train or held out), or why it is none.

    `entry` is the entry of the item the evidence is for: `{entry}` must name it. With
    `since` (the previous version, for a new or a removed item) `{entry}` is UNCHANGED,
    no evidence, when the entry's file has the same bytes there.
    """
    if not isinstance(evidence, dict) or len([k for k in ("source", "entry", "kit", "study")
                                              if k in evidence]) != 1:
        return None, f"evidence {evidence!r} names not exactly one of source, entry, kit, study"
    if "source" in evidence:
        ref = str(evidence["source"])
        if set(evidence) != {"source", "where"} or not str(evidence["where"]).strip():
            return None, f"the source {ref} needs `where` and nothing else"
        if ref not in context.sources:
            return None, f"the source {ref} is not in the catalog's sources.yaml"
        return (HELD_OUT if ref in STUDY_SOURCES or ref in STUDY_EXAMPLES else PUBLIC), None
    if "entry" in evidence:
        if set(evidence) != {"entry"}:
            return None, f"the evidence {evidence!r} has more than `entry`"
        refs = context.entry_sources(str(evidence["entry"]))
        if refs is None:
            return None, f"the entry {evidence['entry']} is not in the catalog"
        if entry is not None and str(evidence["entry"]) != entry:
            return None, (f"{{entry: {evidence['entry']}}} is not the item's own entry "
                          f"({entry})")
        if since is not None and (since.entry_bytes(str(evidence["entry"]))
                                  == context.entry_bytes(str(evidence["entry"]))):
            return UNCHANGED, None
        if any(ref not in STUDY_SOURCES for ref in refs):
            return PUBLIC, None
        return HELD_OUT, None
    if "study" in evidence:
        if set(evidence) != {"study"} or evidence["study"] not in STUDIES:
            return None, (f"the study {evidence.get('study')!r} is not one of "
                          + ", ".join(sorted(STUDIES)))
        return HELD_OUT, None
    split = evidence["kit"]
    if split not in SPLITS:
        return None, f"the kit's split {split!r} is not one of {', '.join(SPLITS)}"
    if "seed" in evidence:
        number = evidence.get("number")
        if set(evidence) != {"kit", "seed", "number"} or evidence["seed"] != "gate":
            return None, ("a kit by its seed is a kit of the gate seed: "
                          "{kit: SPLIT, seed: gate, number: N}")
        if not isinstance(number, int) or number not in context.gate_splits:
            return None, f"the gate seed has no kit {number!r}"
        if context.gate_splits[number] != split:
            return None, (f"kit {number} of the gate seed is {context.gate_splits[number]}, "
                          f"not {split}")
        return (TRAIN if split == "train" else HELD_OUT), None
    if set(evidence) != {"kit", "sha256"} or not HEX.match(str(evidence["sha256"])):
        return None, ("a kit of a seed outside the repository is named by its split and "
                      "the seed_sha256 of its kit.yaml only: {kit: SPLIT, sha256: HEX}")
    listed = context.seen_splits.get(str(evidence["sha256"]))
    if listed is not None and listed != split:
        return None, f"the seen list has the kit {evidence['sha256'][:12]} as {listed}"
    return (TRAIN if split == "train" else HELD_OUT), None


def _kinds(record: dict, context: Context, where: str, problems: list[str],
           entry: str | None = None, since: Context | None = None) -> set[str]:
    evidence = record.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        problems.append(f"{where}: no evidence")
        return set()
    kinds = set()
    for piece in evidence:
        kind, why = classify(piece, context, entry, since)
        if why:
            problems.append(f"{where}: {why}")
        elif kind:
            kinds.add(kind)
    return kinds


def _evidence_keys(record: dict | None) -> set[str]:
    return {yaml.safe_dump(piece, sort_keys=True) for piece in (record or {}).get("evidence")
            or [] if isinstance(piece, dict)}


@dataclass
class Findings:
    problems: list[str] = field(default_factory=list)
    to_prune: list[str] = field(default_factory=list)
    counts: dict[str, dict[str, int]] = field(default_factory=dict)


def check(root: Path, labels: list[str] | None = None,
          reconstructed: tuple[str, ...] = RECONSTRUCTED) -> Findings:
    """The rules of the module docstring on every version of the catalog (or `labels`);
    rule 2 lists the items of the `reconstructed` versions to prune."""
    listed = {label: version for label, version in versions.load(root).items()
              if version.kind == "catalog"}
    order = sorted(listed, key=lambda label: listed[label].number)
    found = Findings()
    previous: Version | None = None
    previous_context: Context | None = None
    for label in order:
        version = load(root, label, listed[label].status)
        context = Context.of(root, label)
        if labels is None or label in labels:
            _check_version(version, previous, context, previous_context, found,
                           label in reconstructed)
        previous, previous_context = version, context
    return found


def _check_version(version: Version, previous: Version | None, context: Context,
                   previous_context: Context | None, found: Findings,
                   reconstructed: bool) -> None:
    label = version.label
    problems = list(version.problems)
    counts = {"items": len(version.items), "new": 0, PUBLIC: 0, TRAIN: 0, HELD_OUT: 0,
              "removed": 0}
    for key in sorted(set(version.records) - set(version.items)):
        problems.append(f"{label}: {key[0]} {key[1]}: a record of no item")
    before = previous.items if previous else {}
    for key in sorted(version.items):
        item = version.items[key]
        where = f"{label}: {key[0]} {key[1]} (line {item.line})"
        record = version.records.get(key)
        if record is None:
            problems.append(f"{where}: no record of evidence: \"{item.text[:TEXT]}\"")
            continue
        unknown = sorted(set(record) - {"text", "evidence"})
        if unknown:
            problems.append(f"{where}: unknown keys " + ", ".join(map(str, unknown)))
        if record.get("text") != item.text[:TEXT]:
            problems.append(f"{where}: its `text` is not the first {TEXT} characters of the "
                            "item")
        new = key not in before
        kinds = _kinds(record, context, where, problems, key[0],
                       previous_context if new and previous is not None else None)
        for kind in kinds & {PUBLIC, TRAIN, HELD_OUT}:
            counts[kind] += 1
        if new:
            counts["new"] += 1
            if kinds and not kinds & {PUBLIC, TRAIN}:
                if kinds <= {HELD_OUT}:
                    said = (f"{where}: a new item whose only evidence is held out (a dev, "
                            "test or sealed kit, or a study of tier B or C); plant the "
                            f"pattern in a train kit and cite it: \"{item.text[:TEXT]}\"")
                    (found.to_prune if reconstructed else problems).append(said)
                else:
                    problems.append(
                        f"{where}: a new item whose evidence is held out or its entry, which "
                        f"did not change since {previous.label if previous else '-'}; cite "
                        f"the source or the train kit it was learned from: "
                        f"\"{item.text[:TEXT]}\"")
        elif previous is not None:
            lost = _evidence_keys(previous.records.get(key)) - _evidence_keys(record)
            if lost:
                problems.append(f"{where}: carried from {previous.label}, it lost evidence: "
                                + "; ".join(sorted(text.strip().replace("\n", ", ")
                                                   for text in lost)))
    if previous is not None:
        for key in sorted(set(previous.items) - set(version.items)):
            counts["removed"] += 1
            where = f"{label}: {key[0]} {key[1]}, removed since {previous.label}"
            had = set()
            if previous_context is not None and key in previous.records:
                had = _kinds(previous.records[key], previous_context, where, [])
            record = version.removed.get(key)
            if had and had <= {HELD_OUT}:
                if record is not None:
                    _kinds(record, context, where, problems, key[0], previous_context)
                continue
            if record is None:
                problems.append(f"{where}: an item with train or public evidence is removed "
                                "without a record under `removed` (pruning is one way)")
                continue
            kinds = _kinds(record, context, where, problems, key[0], previous_context)
            if kinds and not kinds & {PUBLIC, TRAIN}:
                problems.append(f"{where}: an item with train or public evidence is removed "
                                "on held-out evidence alone, or on its entry, which did not "
                                "change (pruning is one way)")
        for key in sorted(set(version.removed) - (set(previous.items) - set(version.items))):
            problems.append(f"{label}: {key[0]} {key[1]}: under `removed`, but "
                            f"{previous.label} has no such item or {label} still has it")
    elif version.removed:
        problems.append(f"{label}: the first version has nothing to remove")
    found.problems += problems
    found.counts[label] = counts


class _NoAliases(yaml.SafeDumper):
    """A dumper that writes a piece of evidence that two records share twice, never as
    an anchor and an alias: each record reads on its own."""

    def ignore_aliases(self, data: object) -> bool:
        return True


def write(root: Path, label: str, records: dict[tuple[str, str], dict],
          removed: dict[tuple[str, str], dict] | None = None) -> Path:
    """Write the provenance file of a version from its records (sorted, ASCII)."""
    def nest(flat: dict[tuple[str, str], dict]) -> dict:
        out: dict[str, dict] = {}
        for (entry, anchor), record in sorted(flat.items()):
            out.setdefault(entry, {})[anchor] = record
        return out

    body = {"format": FORMAT, "catalog": label, "items": nest(records),
            "removed": nest(removed or {})}
    text = ("# Where each item of the reading notes of " + label + " was learned (issue #37;\n"
            "# docs/decisions/ADR-041.md). `specfirst run provenance` holds this file to the\n"
            "# notes: every paragraph and bullet by its entry and anchor, with its evidence.\n"
            + yaml.dump(body, Dumper=_NoAliases, sort_keys=False, default_flow_style=False,
                        width=100))
    path = path_of(root, label)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii", newline="\n")
    return path


def stubs(root: Path, label: str) -> list[str]:
    """A record to fill in for each item of a version that has none, as YAML lines to put
    under `items` of its provenance file."""
    version = load(root, label, "")
    missing = sorted(set(version.items) - set(version.records))
    said = [f"# {len(missing)} items of {label} without a record: give each its evidence "
            "(a public source, the catalog entry, or a train kit; see "
            "specfirst.harness.provenance)"]
    for entry in sorted({key[0] for key in missing}):
        said.append(f"  {entry}:")
        for key in [key for key in missing if key[0] == entry]:
            text = yaml.safe_dump(version.items[key].text[:TEXT], width=1000).strip()
            text = text[:-4] if text.endswith("\n...") else text
            said += [f"    '{key[1]}':", f"      text: {text}", "      evidence:",
                     "      - {kit: train, seed: gate, number: N}"]
    return said


def lines(found: Findings) -> list[str]:
    said = []
    for label, counts in found.counts.items():
        said.append(f"{label}: {counts['items']} items, {counts['new']} new, "
                    f"{counts['removed']} removed; items with evidence that is public "
                    f"{counts[PUBLIC]}, train {counts[TRAIN]}, held out {counts[HELD_OUT]}")
    if found.to_prune:
        said.append(f"to prune (items of {RECONSTRUCTED[0]} to {RECONSTRUCTED[-1]}, whose "
                    f"provenance was reconstructed, with held-out evidence alone): "
                    f"{len(found.to_prune)}")
        said += [f"  {line}" for line in found.to_prune]
    said += [f"problem: {problem}" for problem in found.problems]
    said.append("provenance: " + ("ok" if not found.problems else
                                  f"{len(found.problems)} problems"))
    return said
