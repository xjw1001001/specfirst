"""The checks of the gate gen-3b (PLAN.md section 13.5, gen-3; docs/decisions/ADR-049.md).

gen-3b finishes gen-3 for every M1 table family. The model rewrote each statement
template of the catalog in two phrasing families (m1, m2), a test-only stand-in (h0-test)
holds the place of the family held out for sealed kits, and a kit renders the accepted
rewrite of each of its statements with its own values (`specfirst.gen.natural_families`).
The gate holds PLAN.md's words on what the families make:

    The parser recovers 100% of decisions from every standard-form doc.
    Every natural doc passes the slot check and the read-back. A planted
    bad rewrite (a changed number) is rejected. Each kit records which
    probes are visible.

    store       every template of the catalog has an accepted rewrite in each
                family; each passes the slot check again, is neither the standard
                form nor the other open family's text, and has, on both its
                renderings, a recorded read-back of exactly its text (by hash) that
                agrees with gold (alternative, every slot value, exact), from a
                call that caught its planted items
    loop        a rewrite with a changed number is refused by the loop of every
                family a model writes and never sent to the verifier; no model
                writes the stand-in
    documents   the documents of vectors over all nine M1 units, every
                alternative of every entry stated in an open kit and in a sealed
                one, in every tier: the parser recovers 100%, every natural
                paragraph passes both checks, each from a family of its split
    likeness    m2 moves further from the standard form than m1, below a bound
    held out    no reading note of any catalog version quotes the held-out family;
                the reader is denied it; its file is a canary source whose prose no
                reader may write; a kit written in it is marked test-only

The ten kits of the gate seed (the checks of gen-3a, `specfirst.gen.gate3`) run in the
same gate: visible probes, tiers, anchors and summaries on real data. No model is called
(rule R4); every check first fails on planted defects (rule R5), planted in copies of the
documents or in a copy of the store held in memory.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import re
import shutil
import statistics
import tempfile
from collections.abc import Callable
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import GENERATOR, documents, gold, kits, natural, pgfix, study
from specfirst.gen import design as designs
from specfirst.gen import natural_families as families
from specfirst.gen.rng import Stream

Out = Callable[[str], None]
SEED = "gen-3b"  # the designs of the document vectors
COUNT = 10
SEALED_TIER = "full"  # a sealed set states every decision: all of the held-out family


def _context(root: Path) -> tuple[catalogs.Catalog, houses.House]:
    return catalogs.load(catalogs.default_dir(root)), houses.load(houses.default_dir(root))


def _own_number(text: str) -> re.Match | None:
    """A number of a rewrite's own text (not a placeholder)."""
    return re.search(r"(?<![\w.{])\d+(?![\w.}])", text)


# ---- store -----------------------------------------------------------------------------------


def store_problems(catalog: catalogs.Catalog, store: natural.Store) -> dict[str, list[str]]:
    """Why a family does not cover the catalog: by family, one line per template."""
    found: dict[str, list[str]] = {}
    for family in families.FAMILIES:
        mine = store.families.get(family, {})
        lines = found.setdefault(family, [])
        for template in families.templates(catalog):
            record = mine.get(template.key)
            name = f"{template.entry}/{template.alternative} ({template.key})"
            if record is None:
                lines.append(f"{name}: no rewrite")
                continue
            lines += [f"{name}: {problem}" for problem in families.readback_problems(
                catalog, store, template, record)]
    return found


def filler_problems(catalog: catalogs.Catalog, store: natural.Store) -> list[str]:
    """Why the filler of the store is not usable: each accepted paragraph must have been
    read again, against the questions of every entry of the catalog, by a call that caught
    its planted items, as stating nothing."""
    everything = sorted(catalog.entries)
    found = []
    accepted = store.accepted_filler()
    if len(accepted) < documents.FILLER_SECTIONS * 2:
        found.append(f"{len(accepted)} accepted filler paragraphs, fewer than the documents "
                     f"of a kit hold ({documents.FILLER_SECTIONS * 2})")
    for record in accepted:
        if not any(item.get("entries") == everything and families.calibrated(item)
                   and not store.voided(str(item.get("by")))
                   for item in record.get("again") or []):
            found.append(f"filler {record['key']}: not read again against every entry by a "
                         "call that caught its planted items")
    return found


def _accepted_with(store: natural.Store, family: str,
                   test: Callable[[dict, dict], bool]) -> dict:
    for key in sorted(store.families[family]):
        record = store.families[family][key]
        if record.get("accepted") and test(record, record["attempts"][record["accepted"] - 1]):
            return record
    raise AssertionError(f"no accepted rewrite of {family} has what the planted defect needs")


def _plant_store(catalog: catalogs.Catalog, out: Out, what: str, store: natural.Store,
                 family: str, expected: str) -> bool:
    found = [line for line in store_problems(catalog, store)[family] if expected in line]
    out(f"planted defect in a copy of the store: {what}: the check "
        f"{'reports' if found else 'MISSES'} it" + (f": {found[0][:200]}" if found else ""))
    return bool(found)


def store(root: Path, out: Out) -> bool:
    """Every template has an accepted rewrite in each family, held again against gold."""
    catalog, _ = _context(root)
    stored = natural.Store.load()
    family = "m1"

    def changed(change: Callable[[dict, dict], None],
                test: Callable[[dict, dict], bool] = lambda r, a: True) -> natural.Store:
        planted = copy.deepcopy(stored)
        record = _accepted_with(planted, family, test)
        change(record, record["attempts"][record["accepted"] - 1])
        return planted

    def dropped(record: dict, attempt: dict) -> None:
        record["accepted"] = None

    def number(record: dict, attempt: dict) -> None:
        found = _own_number(attempt["text"])
        attempt["text"] = (attempt["text"][:found.start()] + str(int(found.group(0)) + 5)
                           + attempt["text"][found.end():])

    def picked(record: dict, attempt: dict) -> None:
        for item in [attempt["readback"], *(attempt.get("again") or [])]:
            item["pick"] = "another"

    def value(record: dict, attempt: dict) -> None:
        name = next(name for name in record["probe"] if name != "rule")
        for item in [attempt["readback"], *(attempt.get("again") or [])]:
            item["values"] = {**(item.get("values") or {}), name: ["999999"]}

    def wider(record: dict, attempt: dict) -> None:
        for item in [attempt["readback"], *(attempt.get("again") or [])]:
            item["exact"] = False

    def slots_of(record: dict, attempt: dict) -> bool:
        return any(name != "rule" for name in record["probe"])

    def probe(record: dict, attempt: dict) -> None:
        name = next(name for name in record["probe"] if name != "rule")
        record["probe"] = {**record["probe"], name: "other"}

    def uncalibrated(record: dict, attempt: dict) -> None:
        for item in [attempt["readback"], *(attempt.get("again") or [])]:
            item["decoys"] = {"planted": 0, "missed": 0}

    def edited(record: dict, attempt: dict) -> None:
        attempt["text"] = attempt["text"].rstrip(".") + ", as planned."

    def edge_of(record: dict, attempt: dict) -> bool:
        return bool(record.get("edge"))

    def edge_dropped(record: dict, attempt: dict) -> None:
        kept = [item for item in [attempt["readback"], *(attempt.get("again") or [])]
                if item and item.get("rendering") != "edge"]
        attempt["readback"], attempt["again"] = (kept[0] if kept else None), kept[1:]

    seen = _plant_store(catalog, out, "an accepted rewrite of m1 taken back",
                        changed(dropped), family, "no accepted rewrite")
    seen &= _plant_store(catalog, out, "a number of an accepted rewrite changed",
                         changed(number, lambda r, a: bool(_own_number(a["text"]))),
                         family, "slot check of the template")
    seen &= _plant_store(catalog, out, "the recorded read-back picks another alternative",
                         changed(picked), family, "no agreeing read-back")
    seen &= _plant_store(catalog, out, "the recorded read-back gives another slot value",
                         changed(value, slots_of), family, "no agreeing read-back")
    seen &= _plant_store(catalog, out, "the recorded read-back finds the rule not exact",
                         changed(wider), family, "no agreeing read-back")
    seen &= _plant_store(catalog, out, "the record's probe value is not the template's",
                         changed(probe, slots_of), family, "probe value")
    seen &= _plant_store(catalog, out, "the read-back came from a call without planted items",
                         changed(uncalibrated), family, "caught its planted items")
    seen &= _plant_store(catalog, out, "the accepted text edited after its read-back",
                         changed(edited), family, "for the hash of its text")
    seen &= _plant_store(catalog, out, "the read-back of the edge rendering taken away",
                         changed(edge_dropped, edge_of), family, "edge rendering")
    twin = copy.deepcopy(stored)
    record = _accepted_with(twin, "m2", lambda r, a: bool(families.accepted(
        twin, "m1", families.Template(r["entry"], r["alternative"], r["statement"], r["unit"]))))
    template = families.Template(record["entry"], record["alternative"], record["statement"],
                                 record["unit"])
    record["attempts"][record["accepted"] - 1]["text"] = families.accepted(
        twin, "m1", template)["text"]
    seen &= _plant_store(catalog, out, "an accepted text of m2 that is the m1 text", twin,
                         "m2", "is the m1 text")
    unmarked = copy.deepcopy(stored)
    for record in unmarked.families.get(families.HELD_OUT, {}).values():
        record.pop("test_only", None)
    if families.HELD_OUT in families.TEST_ONLY:
        seen &= _plant_store(catalog, out, "the stand-in's records not marked test-only",
                             unmarked, families.HELD_OUT, "not marked test-only")
    unread = copy.deepcopy(stored)
    for record in unread.filler.values():
        record["again"] = [item for item in record.get("again") or []
                           if not families.calibrated(item)]
    found = filler_problems(catalog, unread)
    out("planted defect in a copy of the store: no filler paragraph read again by a "
        f"calibrated call: the check {'reports' if found else 'MISSES'} it"
        + (f": {found[0][:200]}" if found else ""))
    seen &= bool(found)
    voided = copy.deepcopy(stored)
    record = _accepted_with(voided, family, lambda _, attempt: bool(
        families.bound(voided, attempt)))
    by = families.bound(voided, record["attempts"][record["accepted"] - 1])[0]["by"]
    mark = {"by": "plant", "reason": "a planted defect"}
    behind = next((call for call in voided.calls if call["call"] == by), None)
    if behind is None:
        voided.calls.append({"call": by, "voided": mark})
    else:
        behind["voided"] = mark
    found = families.voided_problems(voided)
    out("planted defect in a copy of the store: the call behind an accepted rewrite's "
        f"read-back voided: the check {'reports' if found else 'MISSES'} it"
        + (f": {found[0][:200]}" if found else ""))
    seen &= bool(found) and _plant_store(
        catalog, out, "the same: the rewrite loses its read-back", voided, family,
        "no read-back of the accepted rewrite for the hash of its text")
    # The call that wrote an accepted rewrite voided by hand (`void_call` refuses it): its
    # text would stay in force (review of gen-3b, G10).
    written = copy.deepcopy(stored)
    record = _accepted_with(written, family, lambda _, attempt: attempt["by"] != "template")
    by = record["attempts"][record["accepted"] - 1]["by"]
    behind = next((call for call in written.calls if call["call"] == by), None)
    if behind is None:
        written.calls.append({"call": by, "voided": mark})
    else:
        behind["voided"] = mark
    found = [line for line in families.voided_problems(written)
             if f"a text written by the voided call {by}" in line]
    out("planted defect in a copy of the store: the call that wrote an accepted rewrite "
        f"voided: the check {'reports' if found else 'MISSES'} it"
        + (f": {found[0][:200]}" if found else ""))
    seen &= bool(found)
    # The kept files of the calls (review of gen-3b, G9), planted in a copy of calls/.
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen3b-calls-"))
    try:
        shutil.copytree(stored.folder / "calls", scratch / "calls")
        first, last = stored.calls[0]["call"], stored.calls[-1]["call"]
        answer = scratch / "calls" / f"{last}.answer.json"
        answer.write_bytes(answer.read_bytes() + b" ")
        (scratch / "calls" / f"{first}.message.txt").unlink()
        found = families.call_file_problems(dataclasses.replace(stored, folder=scratch))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    for what, expected in (
            (f"the answer file of the call {last} one byte longer",
             f"call {last}: answer.json is not the bytes of its hash"),
            (f"the final message of the call {first} taken away",
             f"call {first}: no message.txt")):
        hit = [line for line in found if expected in line]
        out(f"planted defect in a copy of calls/: {what}: the check "
            f"{'reports' if hit else 'MISSES'} it" + (f": {hit[0]}" if hit else ""))
        seen &= bool(hit)
    if not seen:
        return False
    ok = True
    wanted = families.templates(catalog)
    for family, lines in store_problems(catalog, stored).items():
        mine = stored.families.get(family, {})
        accepted = [r for r in mine.values() if r.get("accepted")]
        by_phrasing = sum(1 for r in accepted
                          if r["attempts"][r["accepted"] - 1]["by"] == "template")
        attempts = sum(len(r["attempts"]) for r in mine.values())
        stand_in = family in families.TEST_ONLY
        out(f"{family}{' (test-only stand-in)' if stand_in else ''}: {len(accepted)} of "
            f"{len(wanted)} templates accepted, {by_phrasing} of them a phrasing of the "
            f"catalog{'' if stand_in else ' after three failed rewrites'}; {attempts} "
            f"attempts; {len(lines)} problems")
        for line in lines[:8]:
            out(f"  {line}")
        ok = ok and not lines
    filler = filler_problems(catalog, stored)
    out(f"filler: {len(stored.accepted_filler())} paragraphs read back as stating nothing; "
        f"{len(filler)} problems")
    for line in filler[:8]:
        out(f"  {line}")
    calls = [call for call in stored.calls if call.get("templates")
             and call.get("role") == "read-back" and not call.get("voided")]
    voided_calls = [call["call"] for call in stored.calls if call.get("voided")]
    out(f"{len(stored.calls)} model calls in the store; {len(calls)} read-backs of templates "
        f"that count, {sum((c.get('decoys') or {}).get('planted', 0) for c in calls)} planted "
        f"items in them, {sum((c.get('decoys') or {}).get('missed', 0) for c in calls)} missed "
        f"(a call that missed one recorded nothing); {len(voided_calls)} voided")
    problems = families.voided_problems(stored)
    out(f"voided calls: {len(problems)} texts or read-backs left by them in the store")
    for line in problems[:8]:
        out(f"  {line}")
    kept = families.call_file_problems(stored)
    out(f"calls/: the request, answer and final message of each of the {len(stored.calls)} "
        f"calls, held to the SHA-256 it records; {len(kept)} problems")
    for line in kept[:8]:
        out(f"  {line}")
    return ok and not filler and not problems and not kept


# ---- loop ------------------------------------------------------------------------------------


def loop(root: Path, out: Out) -> bool:
    """A rewrite with a changed number is refused by the loop of every family a model
    writes; the loop asks no model for the stand-in."""
    from specfirst.gen import gate3

    ok = True
    for family in families.WRITTEN:
        ok = gate3._bad_template(root, out, family) and ok
    catalog, _ = _context(root)
    for family in families.TEST_ONLY:
        try:
            families.rewrite_request(catalog, natural.Store.load(),
                                     family, families.templates(catalog))
            refused = False
        except families.FamilyError:
            refused = True
        out(f"a request of a model for the stand-in {family}: "
            f"{'refused' if refused else 'WRITTEN'}")
        ok = ok and refused
    return ok


# ---- documents -------------------------------------------------------------------------------


def vector(catalog: catalogs.Catalog, number: int) -> list[dict]:
    """Vector `number` of the gate: every entry in every unit it has; alternative and slot
    example rotate with the number, so that the vectors state every alternative."""
    listed = []
    for entry in catalog.entries.values():
        alternative = entry.alternatives[(number - 1) % len(entry.alternatives)]
        value = {"rule": alternative.id, **{
            slot.name: slot.examples[(number - 1) % len(slot.examples)]
            for slot in alternative.slots}}
        listed += [{"id": entry.id, "unit": unit, "value": value} for unit in entry.units]
    return listed


def sets() -> list[tuple[int, str, str]]:
    """(number, split, tier) of every set of documents: each vector as a kit of the split
    its number gives, in the tier of the plan and in the tier full (so that every
    alternative is stated in an open family too), and as a sealed kit."""
    found = []
    for number in range(1, COUNT + 1):
        split, tier = kits.split_of(number), documents.TIER_PLAN[number - 1]
        found.append((number, split, tier))
        if tier != "full":
            found.append((number, split, "full"))
        found.append((number, "sealed", SEALED_TIER))
    return found


def write_set(root: Path, folder: Path, number: int, split: str, tier: str,
              store: natural.Store) -> tuple[dict, list[dict], dict]:
    """The documents of one set, with the house standard: (manifest, records, design)."""
    catalog, house = _context(root)
    design = pgfix.sample(f"{SEED}-{number}", study.catalog_label(catalog))
    folder.mkdir(parents=True, exist_ok=True)
    gold.copy_house(house, folder)
    units = tuple(catalog.units)
    records, written = documents.write(catalog, house, design, vector(catalog, number), tier,
                                       units, Stream(SEED, "documents", number, split), folder,
                                       store, split=split)
    manifest = {"id": f"{SEED}-{number}-{split}", "study": {"id": designs.study_id(design)},
                "archetype": design["archetype"],
                "split": split, "generator": GENERATOR, "units": list(units),
                "documents": written}
    (folder / documents.SUMMARY).write_text(documents.summary(manifest, design, records, [], []),
                                            encoding="ascii", newline="\n")
    return manifest, records, design


def set_problems(root: Path, folder: Path, manifest: dict, records: list[dict], design: dict,
                 store: natural.Store) -> tuple[dict, dict]:
    catalog, house = _context(root)
    return documents.problems(catalog, house, folder, manifest, records, design, [], store,
                              with_probes=False)


class Sets:
    """The sets of documents of one run of the gate, written once; removed at the end."""

    def __init__(self) -> None:
        self.folder: Path | None = None
        self.written: dict[tuple[int, str, str], tuple[dict, list[dict], dict]] = {}

    def write(self, root: Path, store: natural.Store) -> None:
        self.remove()
        self.folder = Path(tempfile.mkdtemp(prefix="specfirst-gen3b-"))
        for key in sets():
            self.written[key] = write_set(root, self.path(*key), *key, store)

    def path(self, number: int, split: str, tier: str) -> Path:
        return self.folder / f"set-{number:02d}-{split}-{tier}"

    def remove(self) -> None:
        if self.folder is not None:
            shutil.rmtree(self.folder, ignore_errors=True)
        self.folder = None
        self.written = {}


SETS = Sets()


def _plant_set(root: Path, out: Out, what: str, number: int, split: str,
               change: Callable[[Path, dict], dict | None], check: str, expected: str,
               store: natural.Store) -> bool:
    """Plant a defect in a copy of a set of the tier full and ask that `check` reports it.
    `change` may return another manifest."""
    key = (number, split, "full")
    manifest, records, design = SETS.written[key]
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen3b-plant-"))
    try:
        target = scratch / "set"
        shutil.copytree(SETS.path(*key), target)
        manifest = change(target, copy.deepcopy(manifest)) or manifest
        found, _ = set_problems(root, target, manifest, records, design, store)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    seen = [problem for problem in found[check] if expected in problem]
    out(f"planted defect in set {number} ({split}): {what}: the check "
        f"{'reports' if seen else 'MISSES'} it" + (f": {seen[0][:200]}" if seen else
                                                   f"; it reports {found[check][:3]}"))
    return bool(seen)


def _decision_item(folder: Path, test: Callable[[dict], bool]) -> tuple[str, dict]:
    """A decision paragraph of a set that passes `test` (shown the item with its `doc`)."""
    placed = documents.read_record(folder)["documents"]
    for doc in ("protocol", "sap"):
        for item in placed[doc]["paragraphs"]:
            if item["kind"] == "decision" and test({**item, "doc": doc}):
                return doc, item
    raise AssertionError("no paragraph of the set has what the planted defect needs")


def _replace(folder: Path, doc: str, anchor: str, change: Callable[[str], str]) -> None:
    path = folder / documents.NATURAL[doc]
    lines = path.read_text(encoding="ascii").split("\n")
    mark = f"[{anchor}] "
    index = next(i for i, line in enumerate(lines) if line.startswith(mark))
    lines[index] = mark + change(lines[index][len(mark):])
    path.write_text("\n".join(lines), encoding="ascii", newline="\n")


def documents_all_units(root: Path, out: Out) -> bool:
    """The documents of every M1 unit, by split and tier; both checks on every paragraph."""
    catalog, _ = _context(root)
    stored = natural.Store.load()
    SETS.write(root, stored)
    try:
        return _documents(root, out, catalog, stored)
    finally:
        SETS.remove()


def _documents(root: Path, out: Out, catalog: catalogs.Catalog, stored: natural.Store) -> bool:
    number, split = 1, kits.split_of(1)
    texts = documents.read_texts(SETS.path(number, split, "full"))

    def number_changed(target: Path, manifest: dict) -> None:
        doc, item = _decision_item(target, lambda i: bool(re.search(
            r"\b\d+\b", documents.paragraphs(texts[i["doc"]]).get(i["anchor"], ""))))
        _replace(target, doc, item["anchor"], lambda body: re.sub(
            r"\b(\d+)\b", lambda m: str(int(m.group(1)) + 5), body, count=1))

    def one_filler(target: Path, manifest: dict) -> None:
        record = documents.read_record(target)
        placed = record["documents"]["sap"]["paragraphs"]
        gone = next(item for item in placed if item["kind"] == "filler")
        path = target / documents.NATURAL["sap"]
        path.write_text("\n".join(line for line in path.read_text(encoding="ascii").split("\n")
                                  if not line.startswith(f"[{gone['anchor']}] ")),
                        encoding="ascii", newline="\n")
        record["documents"]["sap"]["paragraphs"] = [i for i in placed if i is not gone]
        (target / documents.RECORD).write_text(
            json.dumps(record, indent=1, sort_keys=True, ensure_ascii=True) + "\n",
            encoding="ascii", newline="\n")

    def open_split(target: Path, manifest: dict) -> dict:
        return {**manifest, "split": "train"}

    def without_statement(target: Path, manifest: dict) -> None:
        path = target / documents.STANDARD["sap"]
        lines = path.read_text(encoding="ascii").split("\n")
        index = next(i for i, line in enumerate(lines) if re.match(r"\[[0-9.]+/s\d+\] ", line))
        path.write_text("\n".join(lines[:index] + lines[index + 1:]), encoding="ascii",
                        newline="\n")

    width = documents.max_width(SETS.written[(number, split, "full")][1])

    def wide_summary(target: Path, manifest: dict) -> None:
        path = target / documents.SUMMARY
        path.write_text(path.read_text(encoding="ascii") + "x" * (width + 1) + "\n",
                        encoding="ascii", newline="\n")

    seen = _plant_set(root, out, "a number of a decision paragraph changed", number, split,
                      number_changed, "slots", "is not in the statement", stored)
    seen &= _plant_set(root, out, "the same paragraph, held against the read-back", number,
                       split, number_changed, "readback", "not the accepted rewrite rendered",
                       stored)
    seen &= _plant_set(root, out, "a natural SAP with one filler section (D15)", number, split,
                       one_filler, "layout", "1 filler paragraphs", stored)
    seen &= _plant_set(root, out, "a sealed set of documents named a train kit", number,
                       "sealed", open_split, "families",
                       f"{families.HELD_OUT} is not a family of a train kit", stored)
    seen &= _plant_set(root, out, "a train set named a sealed kit", number, split,
                       lambda t, m: {**m, "split": "sealed"}, "families",
                       "is not a family of a sealed kit", stored)
    seen &= _plant_set(root, out, "the standard-form SAP without one statement", number, split,
                       without_statement, "parser", "not recovered", stored)
    seen &= _plant_set(root, out, "a summary line one character wider than the page (D15)",
                       number, split, wide_summary, "summary", "too long", stored)
    seen &= _plant_set(root, out, "a set in the stand-in whose kit.yaml does not mark it "
                       "test-only", number, "sealed", lambda t, m: {**m, "documents": {
                           k: v for k, v in m["documents"].items() if k != "test_only"}},
                       "families", "kit.yaml marks the kit test-only None", stored)
    seen &= _plant_set(root, out, "a set in the open families marked test-only", number, split,
                       lambda t, m: {**m, "documents": {**m["documents"],
                                                        "test_only": list(families.TEST_ONLY)}},
                       "families", "its paragraphs ask None", stored)
    if not seen:
        return False
    ok = True
    stated: dict[str, set[tuple[str, str]]] = {"open": set(), "sealed": set()}
    used: dict[str, set[str]] = {"open": set(), "sealed": set()}
    units_seen: set[str] = set()
    for number, split, tier in sets():
        manifest, records, design = SETS.written[(number, split, tier)]
        found, counted = set_problems(root, SETS.path(number, split, tier), manifest, records,
                                      design, stored)
        side = "sealed" if split == "sealed" else "open"
        for record in records:
            if record["status"] == "stated":
                stated[side].add((record["id"], record["value"]["rule"]))
                units_seen.add(record["unit"])
        used[side] |= {name for name, count in counted["families"].items() if count}
        problems =[f"{check}: {line}" for check, lines in found.items() if check != "probes"
                    for line in lines]
        out(f"set {number} ({split}, {tier}): {counted['recovered']} of "
            f"{counted['decisions']} decisions recovered; {counted['paragraphs']} decision "
            f"paragraphs ({', '.join(f'{k} {v}' for k, v in sorted(counted['families'].items()))}"
            f"), {counted['filler']} filler; {len(problems)} problems")
        for line in problems[:8]:
            out(f"  {line}")
        ok = ok and not problems and counted["recovered"] == counted["decisions"]
    every = {(entry.id, alternative.id) for entry in catalog.entries.values()
             for alternative in entry.alternatives}
    for side in ("open", "sealed"):
        out(f"{side} sets: {len(stated[side])} of {len(every)} alternatives stated; families "
            f"used: {', '.join(sorted(used[side]))}")
    out(f"units stated: {len(units_seen)} of {len(catalog.units)}")
    # The coverage of the sets, planted (review of gen-3b, G8).
    one_alternative = sorted(stated["open"])[0]
    one_unit = sorted(units_seen)[0]
    for what, args, expected in (
            ("an alternative never stated in an open set",
             ({**stated, "open": stated["open"] - {one_alternative}}, used, units_seen),
             "never stated"),
            ("open sets that use no m2", (stated, {**used, "open": used["open"] - {"m2"}},
                                          units_seen), "open sets use"),
            ("sealed sets that use an open family too",
             (stated, {**used, "sealed": used["sealed"] | {"m1"}}, units_seen),
             "sealed sets use"),
            ("a unit never stated", (stated, used, units_seen - {one_unit}),
             "units never stated")):
        found = [line for line in coverage_problems(catalog, *args) if expected in line]
        out(f"planted defect in the coverage of the sets: {what}: the check "
            f"{'reports' if found else 'MISSES'} it" + (f": {found[0][:160]}" if found else ""))
        ok = ok and bool(found)
    problems = coverage_problems(catalog, stated, used, units_seen)
    for line in problems:
        out(f"  {line}")
    return ok and not problems


def coverage_problems(catalog: catalogs.Catalog, stated: dict[str, set[tuple[str, str]]],
                      used: dict[str, set[str]], units_seen: set[str]) -> list[str]:
    """What the sets of the gate do not cover: every alternative stated in an open and in a
    sealed set, the open families in open sets and the held-out one alone in sealed sets,
    every unit of the catalog stated."""
    every = {(entry.id, alternative.id) for entry in catalog.entries.values()
             for alternative in entry.alternatives}
    found = [f"{side} sets: never stated: {sorted(every - stated[side])[:6]}"
             for side in ("open", "sealed") if every - stated[side]]
    if used["open"] != set(families.OPEN):
        found.append(f"open sets use {sorted(used['open'])}, not {sorted(families.OPEN)}")
    if used["sealed"] != {families.HELD_OUT}:
        found.append(f"sealed sets use {sorted(used['sealed'])}, not {families.HELD_OUT} alone")
    if units_seen != set(catalog.units):
        found.append(f"units never stated: {sorted(set(catalog.units) - units_seen)}")
    return found


# ---- likeness --------------------------------------------------------------------------------


def medians(catalog: catalogs.Catalog, store: natural.Store) -> dict[str, float | None]:
    """The median likeness to the standard form of each family's accepted rewrites,
    computed again from their texts."""
    found: dict[str, float | None] = {}
    for family in families.FAMILIES:
        values = []
        for template in families.templates(catalog):
            attempt = families.accepted(store, family, template)
            if attempt is not None:
                values.append(families.likeness(catalog, template, attempt["text"]))
        found[family] = round(statistics.median(values), 4) if values else None
    return found


def likeness_problems(found: dict[str, float | None]) -> list[str]:
    problems = []
    if any(value is None for value in found.values()):
        return [f"a family has no accepted rewrite: {found}"]
    for family in ("m2",):
        if found[family] >= found["m1"]:
            problems.append(f"{family}: median likeness {found[family]}, not below m1's "
                            f"{found['m1']}")
        if found[family] > families.MAX_LIKENESS_MEDIAN:
            problems.append(f"{family}: median likeness {found[family]}, above "
                            f"{families.MAX_LIKENESS_MEDIAN}")
    return problems


def likeness(root: Path, out: Out) -> bool:
    """m2 moves further from the standard form than m1, below the bound. The stand-in is
    held to no bound: it is the catalog's phrasing behind a lead-in."""
    catalog, _ = _context(root)
    stored = natural.Store.load()
    planted = copy.deepcopy(stored)
    for template in families.templates(catalog):
        record = planted.families.get("m2", {}).get(template.key)
        if record and record.get("accepted"):
            record["attempts"][record["accepted"] - 1]["text"] = template.statement
    problems = likeness_problems(medians(catalog, planted))
    out("planted defect in a copy of the store: every rewrite of m2 is the template itself: "
        f"the check {'reports' if problems else 'MISSES'} it" +
        (f": {problems[0]}" if problems else ""))
    if not problems:
        return False
    found = medians(catalog, stored)
    out("median likeness to the standard form (difflib ratio of the renderings with probe "
        f"values): {', '.join(f'{k} {v}' for k, v in found.items())}; bound for m2 "
        f"{families.MAX_LIKENESS_MEDIAN}")
    problems = likeness_problems(found)
    for line in problems:
        out(f"  {line}")
    return not problems


# ---- held out --------------------------------------------------------------------------------


def denied(path: Path, roots: list[Path]) -> bool:
    """Whether a run's settings deny the reader a file: it lies under a denied folder."""
    path = path.resolve()
    return any(path == root or root in path.parents for root in roots)


def canary_hits(store: Path, family: str, text: str) -> int:
    """The canaries a reader's text holds when a family's file is the only source of a run
    and the store's prose is what a reader may write (`runs.store_prose`)."""
    from specfirst.harness import canary, runs

    path = store / "families" / f"{family}.jsonl"
    found = canary.build([(f"store:families/{path.name}", path)], [], runs.store_prose(store),
                         [])
    return len(found.find(text))


def reader_held(root: Path, out: Out, stored: natural.Store) -> bool:
    """The reader is denied the held-out family, and its prose is a canary in every run;
    the prose of an open family is not."""
    from specfirst.harness import runs

    path = stored.folder / "families" / f"{families.HELD_OUT}.jsonl"
    roots = [Path(one).resolve() for one in runs.required_roots(root, False, None)]
    fewer = [one for one in roots if one != natural.store_dir().resolve()
             and one not in natural.store_dir().resolve().parents]
    out(f"planted defect: settings that deny {len(fewer)} folders but not the store: the "
        f"check {'MISSES' if denied(path, fewer) else 'reports'} it")
    if denied(path, fewer):
        return False
    shut = denied(path, roots)
    out(f"the reader is {'denied' if shut else 'NOT denied'} "
        f"{path.relative_to(stored.folder).as_posix()} ({len(roots)} folders denied in "
        "every run)")

    def quoted(family: str) -> str:
        return "\n".join(record["attempts"][record["accepted"] - 1]["text"]
                         for record in stored.families.get(family, {}).values()
                         if record.get("accepted"))

    held = canary_hits(stored.folder, families.HELD_OUT, quoted(families.HELD_OUT))
    out(f"planted defect: a reader's text that quotes every paragraph of "
        f"{families.HELD_OUT}: {held} canaries found")
    free = canary_hits(stored.folder, "m1", quoted("m1"))
    out(f"a reader's text that quotes every paragraph of m1: {free} canaries found (its "
        "prose a reader may write)")
    return shut and held > 0 and free == 0


def held_out(root: Path, out: Out) -> bool:
    """No reading note of any catalog version quotes the held-out family; the reader is
    denied it and its prose is a canary."""
    catalog, _ = _context(root)
    stored = natural.Store.load()
    if not reader_held(root, out, stored):
        return False
    held = families.held_out_runs(catalog, stored)
    notes = sorted((root / "standard").glob("catalog@*/knowledge/*.md"))
    if not held:
        out("the held-out family has no run of words of its own")
        return False
    run = " ".join(sorted(held)[0])
    planted = families.note_problems(f"A note. {run}.", held)
    out(f"planted defect: a reading note that quotes '{run}': the check "
        f"{'reports' if planted else 'MISSES'} it")
    if not planted:
        return False
    found = []
    for path in notes:
        found += [f"{path.parent.parent.name}/{path.name}: {hit}"
                  for hit in families.note_problems(path.read_text(encoding="ascii"), held)]
    out(f"{len(notes)} reading notes of {len({p.parent.parent.name for p in notes})} catalog "
        f"versions against {len(held)} runs of six words of {families.HELD_OUT}; "
        f"{len(found)} quoted")
    for line in found[:8]:
        out(f"  {line}")
    return not found
