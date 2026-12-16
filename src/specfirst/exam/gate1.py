"""The checks of `specfirst gate exam-1`: where each reading rule was learned, and which
held-out kits are no longer blind (issue #37; docs/decisions/ADR-041.md).

    provenance   the committed notes of every catalog version against their
                 provenance files (specfirst.harness.provenance)
    plants       the rules on a copy of the standard with a draft version after the
                 last one: the invented example of the issue (bullet B from dev kit D2
                 refused, accepted once a train kit shows it; bullet A stays) and one
                 plant per rule: an entry counts for its own items only, and for a new
                 item or a removal only when it changed; a frozen version that is not
                 one of the reconstructed (catalog@1 to @3) fails on a held-out item
    seen list    the committed seen list; dev kit 6 of a throwaway seed marked seen in a
                 scratch copy, its reference beside the seed file; what `add` refuses
                 (the gate seed among it: fewer than 32 characters)
    seen column  dev kit 6 of the gate seed, seen in a scratch list, scored (arm C):
                 the line of the seen unit says 1 of 1, the others 0 of 1; against the
                 committed list, 0 of 1 everywhere

Each check first shows that it fails on what it is for (rule R5). Nothing is
written into the checkout: the copies, the kit and the seed file lie in a
scratch folder outside it, removed by the check `done`.
"""

from __future__ import annotations

import atexit
import hashlib
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path

import yaml

from specfirst.compile import versions
from specfirst.gen import gate2, splits
from specfirst.gen import kits as genkits
from specfirst.gen.rng import seed_sha256
from specfirst.harness import provenance

Out = Callable[[str], None]
ENTRY = "tfl.ae.socpt.threshold"  # the entry of the issue's example (unit tfl-ae-soc-pt)
OTHER_ENTRY = "tfl.ae.socpt.sort"  # an entry of every version that is not the item's
UNIT = "tfl-ae-soc-pt"
# Bullet A of the issue: "'more than 5%' is exclusive", a trap of the note since catalog@1.
BULLET_A = "\"At least 5%\" includes 5."
# Bullet B of the issue, as someone would draft it from dev kit D2.
BULLET_B = ("- \"In either arm\" or \"in any group\" asks the threshold of each arm on its "
            "own: a term is shown when one arm reaches it. It does not mean all arms "
            "pooled.\n")
D2 = 6  # the dev kit of the example: kit 6 of the gate seed
T7 = 4  # the train kit that shows the same phrase (kit 4 of the gate seed is train)
SEEN_UNIT = "tfl-ae-summary"  # the unit the scored kit of the gate (kit 6) has
DATE = "2026-12-08"
# The row the check "seen list" plants: a kit ID, a train split and no date (a year only).
PLANTED_SEEN_ROW = {"kit": "pgx006", "split": "train", "unit": SEEN_UNIT, "by": "person",
                    "read": "all", "date": "2026"}
# Throwaway seeds of 64 hexadecimal digits for `seen add` (no randomness: R4). The
# gate seed itself is public and short, and `add` refuses it.
THROWAWAY = hashlib.sha256(b"specfirst exam-1: a throwaway seed of the gate").hexdigest() + "\n"
OTHER = hashlib.sha256(b"specfirst exam-1: another throwaway seed").hexdigest() + "\n"
_STATE: dict[str, object] = {}


def _scratch() -> Path:
    if "scratch" not in _STATE:
        _STATE["scratch"] = Path(tempfile.mkdtemp(prefix="specfirst-exam1-"))
        atexit.register(cleanup)  # also when the run is interrupted (Ctrl-C), not killed
    return _STATE["scratch"]  # type: ignore[return-value]


def cleanup() -> None:
    folder = _STATE.pop("scratch", None)
    if folder is not None:
        shutil.rmtree(str(folder), ignore_errors=True)
    _STATE.clear()


def done(root: Path, out: Out) -> bool:
    folder = _STATE.get("scratch")
    cleanup()
    out(f"removed {folder}" if folder else "no scratch folder was made")
    return folder is None or not Path(str(folder)).exists()


def _holds(out: Out, name: str, problems: list[str], words: str) -> bool:
    """A plant holds when the check names it: a problem that contains `words`."""
    hit = [problem for problem in problems if words in problem]
    out(f"  planted, {name}: " + (f"refused ({hit[0]})" if hit else
                                  "NOT REFUSED: " + "; ".join(problems[:3])))
    return bool(hit)


def _passes(out: Out, name: str, problems: list[str]) -> bool:
    out(f"  {name}: " + ("passes" if not problems else "FAILS: " + "; ".join(problems[:3])))
    return not problems


# ---- provenance --------------------------------------------------------------------------


def provenance_check(root: Path, out: Out) -> bool:
    found = provenance.check(root)
    for line in provenance.lines(found):
        out(line)
    return not found.problems and set(found.counts) == {
        label for label, version in versions.load(root).items() if version.kind == "catalog"}


def _d2_hash() -> str:
    return seed_sha256(genkits.kit_seed(gate2.SEED, D2))


def _catalogs(root: Path) -> list[str]:
    return sorted((label for label, version in versions.load(root).items()
                   if version.kind == "catalog"), key=versions.catalog_number)


def _base(root: Path) -> Path:
    """What the rules read of the checkout, copied once: per catalog version its notes,
    entries, sources and catalog.yaml; the provenance files; the seen list."""
    base = _scratch() / "base"
    if not base.exists():
        for label in _catalogs(root):
            source, target = versions.folder(root, label), versions.folder(base, label)
            for part in (provenance.KNOWLEDGE, "entries"):
                shutil.copytree(source / part, target / part)
            for name in ("sources.yaml", "catalog.yaml"):
                shutil.copy(source / name, target / name)
        shutil.copytree(root / provenance.FOLDER, base / provenance.FOLDER)
        (base / "kits").mkdir(parents=True)
        shutil.copy(splits.path_of(root), splits.path_of(base))
        (base / "standard" / "versions.yaml").write_text(
            (root / versions.VERSIONS).read_text(encoding="ascii"), encoding="ascii")
    return base


class Copy:
    """A copy of the standard's catalogs and provenance files with a draft version after
    the last one, whose notes and provenance start as those of the last version."""

    def __init__(self, root: Path, name: str, drafts: int = 1) -> None:
        self.root = _scratch() / name
        base = _base(root)
        shutil.copytree(base, self.root)
        catalogs = _catalogs(base)
        root = base
        listed = yaml.safe_load((root / versions.VERSIONS).read_text(encoding="ascii"))
        listed = {"catalogs": dict(listed["catalogs"])}
        last = catalogs[-1]
        self.labels = []
        for step in range(1, drafts + 1):
            label = f"catalog@{versions.catalog_number(last) + step}"
            shutil.copytree(versions.folder(root, last), versions.folder(self.root, label))
            listed["catalogs"][label] = {"status": "draft", "tree": "",
                                         "record": listed["catalogs"][last]["record"]}
            provenance.write(self.root, label, provenance.load(root, last, "").records)
            self.labels.append(label)
        (self.root / versions.VERSIONS).write_text(yaml.safe_dump(listed, sort_keys=False),
                                                   encoding="ascii")

    @property
    def draft(self) -> str:
        return self.labels[0]

    def note(self, label: str) -> Path:
        return versions.folder(self.root, label) / provenance.KNOWLEDGE / f"{ENTRY}.md"

    def add_b(self, label: str) -> tuple[str, str]:
        path = self.note(label)
        path.write_text(path.read_text(encoding="ascii") + BULLET_B, encoding="ascii",
                        newline="\n")
        text = provenance.squeeze(BULLET_B[2:])
        return ENTRY, provenance.anchor_of(text)

    def change_entry(self, label: str) -> None:
        """A change of the example's entry in a version: a comment line at its end."""
        path = versions.folder(self.root, label) / "entries" / f"{ENTRY}.yaml"
        path.write_text(path.read_text(encoding="ascii") + "# changed by the gate exam-1\n",
                        encoding="ascii", newline="\n")

    def a_key(self, label: str) -> tuple[str, str]:
        items, _ = provenance.note_items(versions.folder(self.root, label))
        return next(key for key, item in items.items()
                    if key[0] == ENTRY and item.text.startswith(BULLET_A))

    def remove_a(self, label: str) -> tuple[str, str]:
        key = self.a_key(label)
        path = self.note(label)
        lines = path.read_text(encoding="ascii").split("\n")
        start = next(n for n, line in enumerate(lines) if line.startswith("- " + BULLET_A))
        end = start + 1
        while end < len(lines) and lines[end].startswith("  "):
            end += 1
        path.write_text("\n".join(lines[:start] + lines[end:]), encoding="ascii", newline="\n")
        return key

    def records(self, label: str) -> tuple[dict, dict]:
        version = provenance.load(self.root, label, "draft")
        return dict(version.records), dict(version.removed)

    def write(self, label: str, records: dict, removed: dict | None = None) -> None:
        provenance.write(self.root, label, records, removed)

    def record_b(self, label: str, evidence: list[dict]) -> None:
        records, removed = self.records(label)
        records[(ENTRY, provenance.anchor_of(provenance.squeeze(BULLET_B[2:])))] = {
            "text": provenance.squeeze(BULLET_B[2:])[:provenance.TEXT], "evidence": evidence}
        self.write(label, records, removed)

    def freeze(self, label: str) -> None:
        path = self.root / versions.VERSIONS
        listed = yaml.safe_load(path.read_text(encoding="ascii"))
        listed["catalogs"][label]["status"] = "frozen"
        path.write_text(yaml.safe_dump(listed, sort_keys=False), encoding="ascii")

    def problems(self) -> list[str]:
        return provenance.check(self.root).problems

    def to_prune(self) -> list[str]:
        return provenance.check(self.root).to_prune


def plants(root: Path, out: Out) -> bool:
    d2 = {"kit": "dev", "sha256": _d2_hash()}
    t7 = {"kit": "train", "seed": "gate", "number": T7}
    out(f"the example of issue #37 on a draft after the last catalog version; D2 = kit {D2} "
        f"of the gate seed (dev, by its seed_sha256 {_d2_hash()[:12]}...), T7 = kit {T7} "
        "(train)")
    results = []

    copy = Copy(root, "copy-unchanged")
    results.append(_passes(out, f"the copy with an unchanged draft {copy.draft}",
                           copy.problems()))

    copy = Copy(root, "b-from-d2")
    copy.add_b(copy.draft)
    results.append(_holds(out, "bullet B with no record", copy.problems(),
                          "no record of evidence"))
    copy.record_b(copy.draft, [d2])
    results.append(_holds(out, "bullet B learned from D2 alone", copy.problems(),
                          "a new item whose only evidence is held out"))
    copy.record_b(copy.draft, [{"study": "cdiscpilot01"}])
    results.append(_holds(out, "bullet B learned from the pilot alone", copy.problems(),
                          "a new item whose only evidence is held out"))
    copy.record_b(copy.draft, [{"kit": "train", "seed": "gate", "number": D2}])
    results.append(_holds(out, "bullet B citing D2 as a train kit", copy.problems(),
                          f"kit {D2} of the gate seed is dev, not train"))
    copy.record_b(copy.draft, [d2, {"entry": ENTRY}])
    results.append(_holds(out, "bullet B on D2 and its entry, which did not change",
                          copy.problems(), "did not change since"))
    copy.record_b(copy.draft, [{"entry": OTHER_ENTRY}])
    results.append(_holds(out, "bullet B citing another entry", copy.problems(),
                          "is not the item's own entry"))
    copy.record_b(copy.draft, [d2, t7])
    results.append(_passes(out, "bullet B once train kit T7 shows the phrase (D2 and T7)",
                           copy.problems()))
    copy.change_entry(copy.draft)
    copy.record_b(copy.draft, [{"entry": ENTRY}])
    results.append(_passes(out, "bullet B on its entry once the entry changed",
                           copy.problems()))

    copy = Copy(root, "d2-seen")
    copy.add_b(copy.draft)
    splits.write(copy.root, [{"kit": _d2_hash(), "split": "dev", "unit": UNIT,
                              "by": "person", "read": "transcript", "date": DATE}])
    copy.record_b(copy.draft, [{"kit": "train", "sha256": _d2_hash()}])
    results.append(_holds(out, "D2 marked seen, then cited as a train kit by its hash",
                          copy.problems(), "the seen list has the kit"))

    copy = Copy(root, "a-removed")
    key = copy.remove_a(copy.draft)
    results.append(_holds(out, "bullet A (public evidence) removed without a word",
                          copy.problems(), "removed without a record under `removed`"))
    records, _ = copy.records(copy.draft)
    del records[key]
    copy.write(copy.draft, records)
    results.append(_holds(out, "bullet A removed with its record, without a word",
                          copy.problems(), "removed without a record under `removed`"))
    copy.write(copy.draft, records, {key: {"evidence": [d2]}})
    results.append(_holds(out, "bullet A removed because D2 shows it", copy.problems(),
                          "removed on held-out evidence alone"))
    copy.write(copy.draft, records, {key: {"evidence": [d2, {"entry": ENTRY}]}})
    results.append(_holds(out, "bullet A removed on D2 and its entry, which did not change",
                          copy.problems(), "or on its entry, which did not change"))
    copy.write(copy.draft, records, {key: {"evidence": [t7]}})
    results.append(_passes(out, "bullet A removed on what train kit T7 shows",
                           copy.problems()))

    copy = Copy(root, "held-out-frozen", drafts=2)
    first, second = copy.labels
    copy.add_b(first)
    copy.record_b(first, [d2])
    copy.freeze(first)
    results.append(_holds(out, f"{first} frozen with bullet B on D2 alone (only "
                          f"{provenance.RECONSTRUCTED[0]} to {provenance.RECONSTRUCTED[-1]} "
                          "list such an item to prune)",
                          [p for p in copy.problems() if p.startswith(f"{first}: {ENTRY}")],
                          "a new item whose only evidence is held out"))
    pruned = copy.to_prune()
    out(f"  listed to prune: {len(pruned)}, none of {first}")
    results.append(not any(line.startswith(f"{first}:") for line in pruned))
    results.append(_passes(out, f"{second} drops bullet B (held-out only) without a word",
                           [p for p in copy.problems() if p.startswith(f"{second}:")]))

    copy = Copy(root, "lost-evidence")
    records, removed = copy.records(copy.draft)
    key = copy.a_key(copy.draft)
    records[key] = {**records[key], "evidence": [t7]}
    copy.write(copy.draft, records, removed)
    results.append(_holds(out, "bullet A carried with other evidence", copy.problems(),
                          "lost evidence"))

    copy = Copy(root, "record-deleted")
    records, removed = copy.records(copy.draft)
    del records[copy.a_key(copy.draft)]
    copy.write(copy.draft, records, removed)
    results.append(_holds(out, "a record deleted", copy.problems(), "no record of evidence"))
    return all(results)


# ---- the seen list -----------------------------------------------------------------------


def _seen_root(root: Path) -> Path:
    folder = _scratch() / "seen-root"
    if not folder.exists():
        for label in sorted(versions.load(root)):
            if versions.load(root)[label].kind == "catalog":
                target = versions.folder(folder, label)
                target.mkdir(parents=True)
                shutil.copy(versions.folder(root, label) / "catalog.yaml", target)
        (folder / "kits").mkdir()
        shutil.copy(splits.path_of(root), splits.path_of(folder))
    return folder


def _kit(root: Path, out: Out) -> Path:
    """Kit D2 (kit 6 of the gate seed, dev), written once as the gates write it."""
    if "kit" not in _STATE:
        folder = _scratch() / "kits" / f"kit-{D2:03d}"
        manifest = genkits.generate(root, genkits.kit_seed(gate2.SEED, D2), folder,
                                    genkits.split_of(D2), with_r=False, number=D2)
        out(f"kit {D2} of the gate seed: {manifest['id']}, {manifest['split']}, "
            f"seed_sha256 {manifest['seed_sha256'][:12]}...")
        _STATE["kit"] = folder
    return _STATE["kit"]  # type: ignore[return-value]


def _seed_file(name: str = "throwaway.seed", text: str = THROWAWAY) -> Path:
    path = _scratch() / "seeds" / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="ascii")
    return path


def _dev_kit() -> Path:
    """Kit D2 of the throwaway seed as `seen add` reads a kit: its manifest alone."""
    folder = _scratch() / "kits" / f"throwaway-{D2:03d}"
    if not folder.exists():
        folder.mkdir(parents=True)
        genkits.write_manifest(folder, {
            "id": "pgxthrowaway", "split": genkits.split_of(D2),
            "seed_sha256": seed_sha256(genkits.kit_seed(THROWAWAY, D2))})
    return folder


def plant_seen_row(root: Path, row: dict) -> str:
    """Add `row` to the seen list of `root`, empty or not, and give the text it then holds.
    The rows are loaded and written back (`splits.write`), never edited as text: until
    fix-2 the plant replaced the text "seen: []", which a list with rows does not hold,
    so from main's c6bd75b on it changed nothing (lesson 236)."""
    splits.write(root, [*splits.load(root), row])
    return splits.path_of(root).read_text(encoding="ascii")


def seen_list(root: Path, out: Out) -> bool:
    for line in splits.lines(root):
        out(line)
    results = [not splits.problems(root)]
    scratch = _seen_root(root)
    bad = splits.path_of(scratch)
    good = bad.read_text(encoding="ascii")
    name = "a row with a kit ID, a train split and no date"
    if plant_seen_row(scratch, PLANTED_SEEN_ROW) == good:
        out(f"  planted, {name}: NOT PLANTED: {splits.SEEN} did not change")
        results.append(False)
    else:
        results.append(_holds(out, name, splits.problems(scratch),
                              "not 64 hexadecimal digits"))
    bad.write_text(good, encoding="ascii")
    kit = _dev_kit()
    seed = _seed_file()
    other = _seed_file("other.seed", OTHER)
    short = _seed_file("gate.seed", gate2.SEED)
    for name, call, words in (
            ("a seed file of fewer than 32 characters (the gate seed)", lambda: splits.add(
                scratch, kit, SEEN_UNIT, "person", "transcript", DATE, short),
             "at least 128 bits of randomness"),
            ("the wrong seed file", lambda: splits.add(
                scratch, kit, SEEN_UNIT, "person", "transcript", DATE, other),
             "not the seed of this kit"),
            ("a unit no catalog has", lambda: splits.add(
                scratch, kit, "tfl-nothing", "person", "transcript", DATE, seed),
             "no unit of the catalog")):
        try:
            call()
            results.append(_holds(out, name, [], words))
        except splits.SeenError as error:
            results.append(_holds(out, name, [str(error)], words))
    row = splits.add(scratch, kit, SEEN_UNIT, "person", "transcript", DATE, seed)
    refs = yaml.safe_load(splits.refs_path(seed).read_text(encoding="ascii"))["kits"]
    committed = splits.path_of(scratch).read_text(encoding="ascii")
    manifest = genkits.read_manifest(kit)
    out(f"marked seen: kit {D2} of a throwaway seed for {SEEN_UNIT}: the list holds split "
        f"{row['split']} and {row['kit'][:12]}...; beside the seed file: number "
        f"{refs[row['kit']]['number']}, ID {refs[row['kit']]['id']}")
    plain = manifest["id"] not in committed and THROWAWAY.strip() not in committed
    out("  the list names neither the kit's ID nor its seed: " + ("yes" if plain else "NO"))
    results += [plain, refs[row["kit"]] == {"number": D2, "id": "pgxthrowaway",
                                            "split": "dev"},
                splits.problems(scratch) == []]
    try:
        splits.add(scratch, kit, SEEN_UNIT, "person", "records", DATE, seed)
        results.append(_holds(out, "the same kit and unit again", [], "already seen"))
    except splits.SeenError as error:
        results.append(_holds(out, "the same kit and unit again", [str(error)],
                              "already seen"))
    return all(results)


def seen_column(root: Path, out: Out) -> bool:
    from specfirst.score import kit as scorekits
    from specfirst.score import report, scorer

    kit = scorekits.load(_kit(root, out))
    machine = scorekits.machine_of(root, kit)
    scratch = _seen_root(root)
    if not splits.seen_units(scratch, kit.manifest["seed_sha256"]):
        # The gate seed is public and short: `seen add` refuses it (check "seen list").
        # The row is written as `add` would write it.
        splits.write(scratch, splits.load(scratch) + [{
            "kit": kit.manifest["seed_sha256"], "split": "dev", "unit": SEEN_UNIT,
            "by": "person", "read": "transcript", "date": DATE}])
    results = []
    for name, seen_root, expected in (
            ("the committed seen list", root, {}),
            ("the scratch list, kit 6 seen for " + SEEN_UNIT, scratch, {SEEN_UNIT: "1"})):
        case = scorekits.case(kit, machine.catalog, seen_root=seen_root)
        lines = report.lines(scorer.control(machine, case))
        start = next(n for n, line in enumerate(lines) if "by unit:" in line)
        rows = lines[start:start + 1 + len(kit.units)]
        out(f"score of kit {D2} (arm C) with {name}:")
        for line in rows:
            out("  " + line)
        cells = {line.split()[0]: " ".join(line.split()[-3:]) for line in rows[1:]}
        want = {unit: f"{expected.get(unit, '0')} of 1" for unit in kit.units}
        results.append(cells == want)
        if cells != want:
            out(f"  NOT AS EXPECTED: {cells}")
    return all(results)
