"""The checks of the gate gen-2c (PLAN.md section 13.5, docs/decisions/ADR-048.md decision 9).

The gate of gen-2 for every table family of M1: 10 kits of the seed `gen-2c`, scope m1,
each written twice by two processes, pass P1 to P4 (`kits.check`: P2 of every output that
has a hand calculation, P3 with no unused ADaM column, P4 over every output on the twin);
every applicable decision is separated on the twin of its kit; over the ten kits every
pair of alternatives of every M1 decision that a kit can read is separated somewhere; the
two result engines agree; the splits of section 6.7 hold.

Planted defects (rule R5), each in a copy or a build of its own:

- P1: a build with a clock in its data, a manifest that names its folder (gen-2a's);
- P2: per output with a hand calculation, one changed cell, two rows swapped, and the grid
  of the gold against the hand calculation of a vector with one decision of its family
  changed;
- P3: the cut paths of gen-2a, and an ADaM column that nothing uses;
- P4: per table family beyond the slice, a build whose twin lacks the probes of that family
  is not written; a matrix that calls an unseparated decision separated; a matrix of no
  decision, and one without a decision an output reads (base, 2026-12-11);
- the coverage over the ten kits: matrices in which no kit separates a decision.

The bound and the planted defects of the exact Fisher test are unit tests
(tests/unit/test_gen_exact.py), which the check "unit tests" runs.
"""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
from collections.abc import Callable
from itertools import combinations
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.gen import decisions, gate2, gold, kits, probes, reaches, scopes, study, verify
from specfirst.gen import design as designs
from specfirst.machine.canonical import write_json

Out = Callable[[str], None]

SEED = "gen-2c"
COUNT = 10
# The kit the defects of P2, P3 and the matrix are planted in.
PLANTED = 1
# The families beyond the slice whose probes a planted build leaves out.
NEW_FAMILIES = ("tfl-demographics", "tfl-ae-soc-pt", "tfl-vitals-by-visit")


def kit_folder(folder: Path, number: int, build: str = "first") -> Path:
    return gate2.kit_folder(folder, number, build)


def _outputs(kit_dir: Path) -> dict[str, str]:
    return {item["unit"]: item["id"] for item in kits.read_manifest(kit_dir)["outputs"]}


# ---- P2 --------------------------------------------------------------------------------


def planted_p2(root: Path, out: Out, kit_dir: Path) -> bool:
    """Per output with a hand calculation: a changed cell, two rows swapped, and the grid
    of the gold against the hand calculation of another value of a decision of its family."""
    catalog = catalogs.load(catalogs.default_dir(root))
    design = designs.load(kit_dir / "gold" / "design.yaml")
    records = kits.read_decisions(kit_dir)
    vector = scopes.as_vector(records)
    arms = gold.arms_of(design, scopes.view(vector, scopes.SLICE_OUTPUT))
    tables = study.read_tables(kit_dir, "twin")
    parameters = next(line["parameters"] for line in study.read_probes(kit_dir)
                      if line["data"] == "twin")
    seen = 0
    for family, output in sorted(_outputs(kit_dir).items()):
        view = scopes.view(vector, family)
        made = kits._grid(kit_dir, "twin", output)
        honest = verify.p2_output(family, tables, view, arms, made, design)
        if honest is None:
            out(f"{family}: no hand calculation; nothing planted")
            continue
        if honest:
            out(f"{family}: the grid does not equal its reference: nothing can be planted")
            return False
        broken = copy.deepcopy(made)
        row = next(r for r in broken["rows"][1:] if any(
            any(ch.isdigit() for ch in cell["text"]) for cell in r["cells"]))
        cell = next(c for c in row["cells"] if any(ch.isdigit() for ch in c["text"]))
        digit = next(ch for ch in cell["text"] if ch.isdigit())
        cell["text"] = cell["text"].replace(digit, "9" if digit != "9" else "8", 1)
        found = verify.p2_output(family, tables, view, arms, broken, design)
        if len(found) != 1:
            out(f"{family}: the comparison did not report one changed cell, but {found[:3]}")
            return False
        swapped = copy.deepcopy(made)
        rows = swapped["rows"]
        first = next(i for i in range(1, len(rows) - 1) if rows[i] != rows[i + 1])
        rows[first], rows[first + 1] = rows[first + 1], rows[first]
        if not verify.p2_output(family, tables, view, arms, swapped, design):
            out(f"{family}: the comparison did not see two rows swapped")
            return False
        other = _another_rule(catalog, design, parameters, records, vector, family, tables,
                              arms, made)
        if other is None:
            out(f"{family}: no other value of a decision of the family changes the hand "
                "calculation of this kit")
            return False
        out(f"planted defects of {family}: one changed cell ({found[0][:100]}); two rows "
            f"swapped; the hand calculation under {other}")
        seen += 1
    if not seen:
        out("no output of the kit has a hand calculation")
        return False
    return True


def _another_rule(catalog: catalogs.Catalog, design: dict, parameters: dict,
                  records: list[dict], vector: scopes.Vector, family: str,
                  tables: dict, arms: list[dict], made: dict) -> str | None:
    """The first decision of the family (in the order of the records) with a value under
    which the hand calculation differs from the grid of the gold."""
    for record in records:
        if record["unit"] != family or record.get("value") is None:
            continue
        entry = catalog.entries[record["id"]]
        view = scopes.view(vector, family)
        for value in verify.options(entry, design, parameters, view)[1:]:
            changed = {key: dict(item) for key, item in vector.items()}
            changed[(record["id"], family)] = dict(value)
            decisions.fit_slots(design, changed)
            try:
                found = verify.p2_output(family, tables, scopes.view(changed, family), arms,
                                         made, design)
            except Exception:   # noqa: BLE001 - a value the reference cannot take is skipped
                continue
            if found:
                return f"{record['id']} = {value['rule']} ({len(found)} differences)"
    return None


# ---- P3 --------------------------------------------------------------------------------


def planted_p3(root: Path, out: Out, kit_dir: Path, catalog: catalogs.Catalog) -> bool:
    """The cut paths of gen-2a, and an ADaM column that nothing uses."""
    if not gate2.planted_p3(root, out, kit_dir, catalog):
        return False
    import pyarrow as pa
    import pyarrow.parquet as pq

    records = kits.read_decisions(kit_dir)
    place = gold.PLACES["twin"][1]
    copy_of = Path(tempfile.mkdtemp(prefix="specfirst-gen2c-p3-"))
    try:
        # The twin's build and SDTM, and the specs: P3 of a whole kit resolves the kit's
        # project to find what each rule passes through (conformance.through_of).
        for part in (place, gold.PLACES["twin"][0], gold.SPEC):
            shutil.copytree(kit_dir / part, copy_of / part)
        path = copy_of / place / gold.ADAM / "adsl.parquet"
        table = pq.read_table(path)
        table = table.append_column("XORPHAN", pa.array(["X"] * table.num_rows))
        pq.write_table(table, path)
        _, found = verify.p3(root, copy_of, "twin", records, catalog, whole=True)
    finally:
        shutil.rmtree(copy_of, ignore_errors=True)
    orphan = [problem for problem in found if "adam:ADSL.XORPHAN" in problem]
    if not orphan:
        out(f"the trace check did not see an ADaM column that nothing uses: {found[:2]}")
        return False
    out(f"planted defect: an ADaM column that nothing uses: {orphan[0][:140]}")
    return True


# ---- P4: a twin without the probes of a family ------------------------------------------


def planted_without(root: Path, out: Out, folder: Path, seed: str, number: int) -> bool:
    """Per table family beyond the slice: a build of kit `number` whose twin lacks the
    probes of that family is not written, and the refusal names a decision of the family."""
    for family in NEW_FAMILIES:
        target = folder / "planted" / f"without-{family}"
        try:
            kits.generate_apart(root, kits.kit_seed(seed, number), target,
                                kits.split_of(number), number=number,
                                planted=f"without:{family}", hash_seed="3", scope=scopes.M1)
        except kits.KitError as error:
            text = str(error)
            if f"@{family}" in text or family in text:
                if target.exists():
                    out(f"the refused build of {family} left a folder")
                    return False
                out(f"planted defect: kit {number} without the probes of {family}: not "
                    f"written: ...{text[-300:]}")
                continue
            out(f"the build without the probes of {family} failed for another reason: "
                f"{text[:400]}")
            return False
        out(f"the generator wrote kit {number} without the probes of {family}")
        return False
    return True


def planted_matrix(root: Path, out: Out, kit_dir: Path) -> bool:
    """A kit whose files call an unseparated decision separated must be seen (gen-2a's plant,
    on the first unseparated decision of the kit's matrix)."""
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen2c-matrix-"))
    try:
        copy_of = scratch / "kit"
        shutil.copytree(kit_dir, copy_of)
        with open(copy_of / kits.IDENTIFIABILITY, encoding="ascii") as handle:
            matrix = json.load(handle)
        item = next((item for item in matrix["decisions"]
                     if item["identifiable"] == "unseparated"), None)
        if item is None:
            out("no decision of the kit is unseparated: nothing can be planted")
            return False
        name = f"{item['id']}@{item['unit']}"
        item["identifiable"] = "separated"
        summary = matrix["summary"]
        summary["separated"] = sorted([*summary["separated"], name])
        for key in ("unseparated_not_read", "unseparated_read"):
            summary[key] = [other for other in summary[key] if other != name]
        write_json(copy_of / kits.IDENTIFIABILITY, matrix)
        records = kits.read_decisions(copy_of)
        for record in records:
            if (record["id"], record["unit"]) == (item["id"], item["unit"]):
                record["identifiable"] = "separated"
        gold.write_decisions(copy_of, records)
        manifest = kits.read_manifest(copy_of)
        manifest["properties"]["identifiability"] = summary
        manifest["files"] = kits.all_files(copy_of)
        kits.write_manifest(copy_of, manifest)
        found = kits.check(root, copy_of)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    wanted = (f"{kits.IDENTIFIABILITY} is not the matrix", "the identifiability summary",
              f"decision {name}: 'identifiable'")
    if not all(any(text in problem for problem in found) for text in wanted):
        out(f"a new mutation did not report the changed matrix: {found[:4]}")
        return False
    out(f"planted defect: a kit whose files call {name} separated: {len(found)} problems, "
        f"{'; '.join(found)[:240]}")
    return True


def planted_coverage(out: Out, kit_dir: Path) -> bool:
    """P4 fails when it checks no decision of a kit, or fewer than the decisions the kit's
    outputs read (base, 2026-12-11; `verify.p4_coverage`): the kit's own matrix passes, the
    same matrix with no decision and with one read decision taken out does not."""
    with open(kit_dir / kits.IDENTIFIABILITY, encoding="ascii") as handle:
        matrix = json.load(handle)
    records = kits.read_decisions(kit_dir)
    read = {verify._name(item) for item in matrix["decisions"] if item["read"]}
    own = verify.p4_coverage(matrix, records, read)
    if own or not read:
        out(f"the matrix of kit {PLANTED} does not cover the kit, or no output reads a "
            f"decision: {own}")
        return False
    taken = next(item for item in matrix["decisions"] if item["read"])
    kept = [item for item in matrix["decisions"] if item is not taken]
    planted = {
        "no decision": ({**matrix, "decisions": [],
                         "summary": {**matrix["summary"], "decisions": 0}},
                        "checked no decision"),
        f"without {verify._name(taken)}": ({**matrix, "decisions": kept,
                                            "summary": {**matrix["summary"],
                                                        "decisions": len(kept)}},
                                           verify._name(taken)),
    }
    for name, (changed, wanted) in planted.items():
        found = verify.p4_coverage(changed, records, read)
        if not any(wanted in problem for problem in found):
            out(f"a matrix of P4 {name} was not seen: {found}")
            return False
        out(f"planted defect: a matrix of P4 {name}: {'; '.join(found)[:300]}")
    return True


# ---- the checks ---------------------------------------------------------------------------


def kits_check(root: Path, out: Out, folder: Path, seed: str = SEED,
               count: int = COUNT) -> bool:
    """Ten kits of the scope m1 pass P1 to P4: written twice, compared, decided again."""
    catalog = catalogs.load(catalogs.default_dir(root))
    numbers = range(1, count + 1)
    failed = gate2.write_all(root, folder, numbers, seed, scope=scopes.M1)
    for (number, build), problem in sorted(failed.items()):
        out(f"kit {number}, {build} build: not written: {problem[:1500]}")
    if failed:
        return False
    planted = kit_folder(folder, PLANTED)
    if not (gate2.planted_p1(root, out, folder, seed, scope=scopes.M1)
            and planted_p2(root, out, planted) and planted_p3(root, out, planted, catalog)
            and planted_without(root, out, folder, seed, PLANTED)
            and planted_coverage(out, planted)):
        return False
    ok = True
    ids = []
    for number in numbers:
        kit_dir = kit_folder(folder, number)
        manifest = kits.read_manifest(kit_dir)
        ids.append(manifest["id"])
        differ = kits.hash_differences(kits.kit_hashes(kit_dir),
                                       kits.kit_hashes(kit_folder(folder, number, "second")))
        out(f"kit {number}: study {manifest['study']['id']}, {manifest['study']['arms']} arms, "
            f"split {manifest['split']}, scenario {manifest['decisions']['scenario']}, "
            f"outputs {', '.join(item['id'] for item in manifest['outputs'])}")
        out(f"  P1: {len(manifest['files']) + 1} files of two builds by two processes, the "
            f"manifest included: {len(differ)} differ")
        problems = [f"P1: {problem}" for problem in differ]
        problems += kits.check(root, kit_dir, out)
        for problem in problems[:20]:
            out(f"  PROBLEM kit {number}: {problem[:400]}")
        ok = ok and not problems
    if len(set(ids)) != len(ids):
        out(f"two kits have the same ID: {sorted(ids)}")
        ok = False
    out(f"{count} kits of the set '{seed}', scope m1: P1 to P4 "
        f"{'hold for every kit' if ok else 'FAIL'}")
    return ok


def coverage(catalog: catalogs.Catalog, folder: Path, count: int) -> tuple[list[str], list[str]]:
    """Over the kits: where every pair of alternatives of every M1 decision is separated.

    A hole: a decision that some kit's output reads and no kit separates; a pair of
    alternatives that no kit separates although some kit reads the decision. A decision
    that no kit reads is listed, with the families whose conditions say it never differs.
    A decision of `probes.READ_NEVER_SEPARATED` whose rows say "never" in every family is
    no hole while no kit separates it, and a line names it; a kit that separates it is a
    hole (catalog-4d2: pop.adsl.subjects). The tables and the pin are those of the
    catalog the kits name (`reaches.tables`, `probes.read_never_separated`); a decision
    whose rows hold by pair (catalog@5, pop.adsl.subjects) is held to pairs
    (`gate2.by_pair`).
    """
    matrices = gate2._matrices(folder, count)
    version = gate2.catalog_of_kits(folder, matrices)
    tables, pins = reaches.tables(version), probes.read_never_separated(version)
    lines, holes, unread, pinned = [], [], [], []
    names: dict[str, list[tuple[int, dict]]] = {}
    for number, matrix in matrices.items():
        for item in matrix["decisions"]:
            names.setdefault(f"{item['id']}@{item['unit']}", []).append((number, item))
    for name, items in sorted(names.items()):
        entry = catalog.entries[name.split("@")[0]]
        rules = gate2.written_rules(entry)
        wanted = list(combinations(rules, 2))
        where: dict[tuple[str, str], list[int]] = {pair: [] for pair in wanted}
        slots = []
        for number, item in items:
            for pair in item["pairs"]:
                first, second = pair["first"].split("(")[0], pair["second"].split("(")[0]
                key = next((p for p in wanted if set(p) == {first, second}), None)
                if pair["separated"] and key is not None:
                    where[key].append(number)
                elif pair["separated"] and first == second:
                    slots.append(number)
        read = [number for number, item in items if item["read"]]
        separated = [number for number, item in items if item["identifiable"] == "separated"]
        lines.append(f"{name:44s} in {len(items):2d} read {len(read):2d} "
                     f"sep {len(separated):2d}  " + "; ".join(
                         f"{a}|{b}: {','.join(map(str, k)) or 'NONE'}"
                         for (a, b), k in where.items()))
        rows = [table[entry.id] for table in tables.values() if entry.id in table]
        if not read:
            never = sorted(family for family, table in tables.items()
                           if (table.get(entry.id) or {}).get("when") == probes.NEVER
                           and "pairs" not in table[entry.id])
            unread.append(f"{name} (never in: {', '.join(never) or '-'})")
            continue
        if any("pairs" in row for row in rows):
            found, named = gate2.by_pair(name, entry.id, rows, where, pins.get(entry.id))
            holes += found
            pinned += named
            continue
        if isinstance(pins.get(entry.id), str) and all(
                row.get("when") == probes.NEVER for row in rows):
            point = pins[entry.id]
            if separated:
                holes.append(f"{name}: pinned as never separated in a table ({point}), and "
                             f"kits {separated} separate it")
            else:
                pinned.append(f"{entry.id} ({point})")
            continue
        if not separated:
            holes.append(f"{name}: read in kits {read}, separated in no kit")
        holes += [f"{name}: {a} and {b} are separated in no kit"
                  for (a, b), k in where.items() if not k]
        if not wanted and not slots:
            holes.append(f"{name}: no kit separates two values of its slot")
    lines.append(f"read, never separated, pinned: {', '.join(pinned) or 'none'}")
    lines.append(f"read by no output in any kit: {'; '.join(unread) or 'none'}")
    return lines, holes


def _by_refusal(summary: dict) -> str:
    """The decisions separated only by a refusal of a verification, and the pairs refused
    by each verification (base, 2026-12-09: counted apart)."""
    named = ", ".join(f"{name} {count}" for name, count in summary.get("refusals", {}).items())
    return (f"{len(summary.get('separated_by_refusal', []))} of them only by a refusal"
            + (f": {named}" if named else ""))


def separation_check(root: Path, out: Out, folder: Path, count: int = COUNT) -> bool:
    """Every applicable decision is separated on the twin of its kit, and over the ten kits
    the matrix has no hole."""
    catalog = catalogs.load(catalogs.default_dir(root))
    if not planted_matrix(root, out, kit_folder(folder, PLANTED)):
        return False
    matrices = gate2._matrices(folder, count)
    ok = True
    for number, matrix in matrices.items():
        summary = matrix["summary"]
        bad = gate2.unseparated_applicable(matrix)
        out(f"kit {number}: {summary['decisions']} decisions over {len(matrix['outputs'])} "
            f"outputs, {summary['read']} read, {summary['applicable']} applicable, "
            f"{len(summary['separated'])} separated ({_by_refusal(summary)}), "
            f"{summary['pairs_refused']} pairs refused, "
            f"{summary.get('pairs_not_computed', 0)} not computed "
            f"({', '.join(summary.get('decisions_not_computed', [])) or 'no decision'}); "
            f"applicable and unseparated: {', '.join(bad) or 'none'}")
        ok = ok and not bad
    lines, holes = coverage(catalog, folder, count)
    short = Path(tempfile.mkdtemp(prefix="specfirst-gen2c-holes-"))
    try:
        target = next(name for line in lines if (name := line.split(" ")[0]).startswith(
            "tfl.ae.socpt.sort@"))
        for number, matrix in matrices.items():
            broken = copy.deepcopy(matrix)
            for item in broken["decisions"]:
                if f"{item['id']}@{item['unit']}" == target:
                    for pair in item["pairs"]:
                        pair["separated"] = False
                    item["identifiable"] = "unseparated"
            write_json(kit_folder(short, number) / kits.IDENTIFIABILITY, broken)
            shutil.copyfile(kit_folder(folder, number) / "gold" / "design.yaml",
                            kit_folder(short, number) / "gold" / "design.yaml")
        _, planted = coverage(catalog, short, count)
    finally:
        shutil.rmtree(short, ignore_errors=True)
    if not any(line.startswith(f"{target}: read in kits") for line in planted):
        out(f"the coverage did not see a decision that no kit separates ({target})")
        return False
    out(f"planted defect: matrices in which no kit separates {target}: {planted[0]}")
    for line in lines:
        out(line)
    for hole in holes:
        out(f"HOLE {hole}")
    out(f"separation: {len(holes)} holes in the matrix of {count} kits; every applicable "
        f"decision is {'separated' if ok else 'NOT separated'} on the twin of its kit")
    return ok and not holes


# ---- the entry points of the gate -----------------------------------------------------------


SCRATCH = gate2.Scratch()


def _written(folder: Path) -> bool:
    return (kit_folder(folder, COUNT) / kits.MANIFEST).is_file()


def kits_pass(root: Path, out: Out) -> bool:
    return kits_check(root, out, SCRATCH.get())


def separation(root: Path, out: Out) -> bool:
    if not _written(SCRATCH.get()):
        out("the kits of the gate were not written")
        return False
    return separation_check(root, out, SCRATCH.get())


def engines(root: Path, out: Out) -> bool:
    if not _written(SCRATCH.get()):
        out("the kits of the gate were not written")
        return False
    return gate2.engines_check(root, out, SCRATCH.get())


def splits(root: Path, out: Out) -> bool:
    try:
        if not _written(SCRATCH.get()):
            out("the kits of the gate were not written")
            return False
        return gate2.splits_check(root, out, SCRATCH.get(), SEED)
    finally:
        SCRATCH.remove()
