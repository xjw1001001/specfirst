"""The checks of the gates gen-2a and gen-2b (PLAN.md section 13.5, ADR-005, ADR-023).

The gate of gen-2, limited to the one output of the slice:

    10 kits pass P1 to P4. Every applicable decision is separated on the
    twin. The engines agree.

"Applicable" is read as the owner answered finding G1 of the gen-2a review
(2026-11-17; docs/decisions/ADR-007.md and ADR-023.md): a decision that the
output reads is applicable unless another decision of the kit makes its
alternatives give the same output on any data of the design that follow
SDTMIG v3.4 and keep the premise its row names (`probes.REACHES`). The
probes of a kit follow its decisions, so the twin must separate every such
decision; the gate fails on a kit in which
one is not (check "kits"), and that failure is planted
(`planted_unfit_build`; and on a twin, `planted_unfollowed`,
`planted_one_causality`). gen-2b is the part that made it so; the gate
gen-2a runs the same checks.

The ten kits are the kits 1 to 10 of the set of the development seed
`SEED`. Each is written twice, by two processes of their own that differ in
what a build must not depend on (the seed of Python's string hashes, the
time zone, the locale, the working folder); the two must be the same bytes,
the manifest included (P1). A kit is written only when it has P2 to P4 and
its engines agree; the gate decides all of that again from the files of
each kit (`kits.check`), with a new hand calculation and a new mutation.

Each check first fails on planted defects (rule R5); only then does it
count. The kits are written into a scratch folder under the system's
temporary folder and removed after the last check.
"""

from __future__ import annotations

import copy
import json
import shutil
import tempfile
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, documents, gold, kits, present, probes, sdtm, study, verify
from specfirst.gen import design as designs
from specfirst.machine import results
from specfirst.machine.canonical import read_jsonl, write_json, write_jsonl

Out = Callable[[str], None]

# The seed of the gate. It is a development seed and may be read by anyone; the
# seed of a set with dev or test kits is never written into the repository.
SEED = "gen-2a"
COUNT = 10
# The kit the defects are planted in: its scenario is the house standard for the columns
# of the table (the safety set by actual treatment), so the log of probes claims a probe
# for every decision that a planted defect touches.
PLANTED = 10
# The kit whose twin is made again with probes that do not follow its decisions: its
# scenario puts the table on the efficacy-evaluable set with an emergence window, the
# two cases of finding G1 of the gen-2a review.
UNFOLLOWED = 9
# The machine is shared: no more than this many builds at once (docs/lessons.md, lesson 32).
MAX_WORKERS = 4


def scratch_dir() -> Path:
    return Path(tempfile.mkdtemp(prefix="specfirst-gen2a-"))


def kit_folder(folder: Path, number: int, build: str = "first") -> Path:
    return folder / build / f"kit-{number:03d}"


def write_all(root: Path, folder: Path, numbers: range, seed: str = SEED,
              scope: str = "ae-summary-first") -> dict[tuple, str]:
    """Write every kit twice, each build by a process of its own; returns what failed.

    The first build has the hash seed 1 and the time zone and locale of the
    gate; the second has the hash seed 2, another time zone and the C
    locale. Each has a working folder of its own.
    """
    # Every first build ends before a second build starts: two builds of a kit never
    # run at the same moment, so a build that read a clock would not get the same time.
    jobs = [(number, build) for build in ("first", "second") for number in numbers]

    def run(job: tuple[int, str]) -> str:
        number, build = job
        try:
            kits.generate_apart(root, kits.kit_seed(seed, number),
                                kit_folder(folder, number, build), kits.split_of(number),
                                number=number, hash_seed="1" if build == "first" else "2",
                                zone=None if build == "first" else kits.APART_ZONE,
                                scope=scope)
        except kits.KitError as error:
            return str(error)
        return ""

    failed: list[str] = []
    for build in ("first", "second"):
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            failed += list(pool.map(run, [job for job in jobs if job[1] == build]))
    return {job: problem for job, problem in zip(jobs, failed, strict=True) if problem}


# ---- kits: P1 to P4 ----------------------------------------------------------------------


def planted_p1(root: Path, out: Out, folder: Path, seed: str,
               scope: str = "ae-summary-first") -> bool:
    """Two builds that differ must be seen: a clock in the data, a folder in the manifest.

    The planted builds are made like the honest ones, both engines included,
    so that what differs is what was planted.
    """
    number, split = 1, kits.split_of(1)
    honest = kits.kit_hashes(kit_folder(folder, number))
    for planted, what in (("clock", "a build that stamps its data with a time that depends "
                                    "on its process"),
                          ("folder", "a build whose manifest names the folder it was built in")):
        try:
            other = kits.generate_apart(root, kits.kit_seed(seed, number),
                                        folder / "planted" / planted, split, number=number,
                                        planted=planted, hash_seed="3", scope=scope)
        except kits.KitError as error:
            out(f"the planted build could not be made: {error}")
            return False
        differ = kits.hash_differences(honest, other)
        if planted == "folder" and differ != [f"{kits.MANIFEST}: the hashes differ"]:
            out(f"the comparison did not see {what} alone, but {differ[:3]}")
            return False
        if planted == "clock" and not any(line.startswith("inputs/data/sdtm/") for line in differ):
            out(f"the comparison did not see {what}")
            return False
        out(f"planted defect: {what}: {len(differ)} files differ, for example {differ[-1]}")
    return True


def planted_unfit_build(root: Path, out: Out, folder: Path, seed: str,
                        number: int = UNFOLLOWED) -> bool:
    """The generator must refuse to write a kit whose probes do not follow its decisions
    (gen-2b): a build of kit `number` by a process of its own, with the probes planted as
    gen-2a planted them (`kits.unfollowed`), ends without a kit and names the decisions
    that the output reads and the twin does not separate."""
    target = folder / "planted" / "unfollowed"
    try:
        kits.generate_apart(root, kits.kit_seed(seed, number), target, kits.split_of(number),
                            number=number, planted="unfollowed", hash_seed="3")
    except kits.KitError as error:
        text = str(error)
        if "tfl.rounding.rule" in text and "the two builds on the twin are the same" in text \
                and not target.exists():
            out(f"planted defect: kit {number} built with the probes of gen-2a, which do not "
                f"follow its decisions: not written: ...{text[-320:]}")
            return True
        out(f"the planted build failed for another reason: {text[:400]}")
        return False
    out(f"the generator wrote kit {number} with probes that do not follow its decisions")
    return False


def planted_p2(out: Out, kit_dir: Path) -> bool:
    """The comparison with the hand calculation must see a wrong cell and a wrong rule."""
    design = designs.load(kit_dir / "gold" / "design.yaml")
    records = kits.read_decisions(kit_dir)
    values = decisions.as_values(records)
    arms = gold.arms_of(design, values)
    tables = study.read_tables(kit_dir, "twin")
    made = verify.grid_of(kit_dir, "twin")
    version = probes.catalog_number(design)
    if verify.p2(tables, values, arms, made, version):
        out("the grid of the kit does not equal its reference: nothing can be planted")
        return False
    broken = copy.deepcopy(made)
    cell = broken["rows"][1]["cells"][0]
    cell["text"] = cell["text"].replace(cell["text"][0], "9" if cell["text"][0] != "9" else "8", 1)
    found = verify.p2(tables, values, arms, broken, version)
    if len(found) != 1:
        out(f"the comparison did not report one changed cell, but {found[:3]}")
        return False
    out(f"planted defect: one changed cell of the grid: {found[0]}")
    # A machine that follows another rule than the decision states: the grid of the gold
    # decisions against the hand calculation of a vector with one decision changed.
    seen = 0
    for entry_id, other in (("tfl.population", [{"rule": "randomized"}, {"rule": "safety"}]),
                            ("ae.teae.start", [{"rule": "at_or_after_first_dose_time"},
                                               {"rule": "on_or_after_first_dose_date"}]),
                            ("pop.safety.rule", [{"rule": "randomized_and_dosed"},
                                                 {"rule": "at_least_one_dose"}])):
        value = next(v for v in other if v["rule"] != values[entry_id]["rule"])
        found = verify.p2(tables, {**values, entry_id: value}, arms, made, version)
        if found:
            seen += 1
            out(f"planted defect: the hand calculation follows {entry_id} = {value['rule']}, "
                f"the grid {values[entry_id]['rule']}: {len(found)} differences, for example "
                f"{found[0]}")
    if seen < 2:
        out("the comparison did not see a grid built by another rule than the reference")
        return False
    return _shell_defect_seen(kit_dir, out)


def _shell_defect_seen(kit_dir: Path, out: Out) -> bool:
    """A mock shell that shows a number must be reported."""
    copy_of = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-shell-"))
    try:
        target = copy_of / gold.PLACES["twin"][1] / gold.GRID
        shutil.copytree(kit_dir / gold.PLACES["twin"][1] / gold.GRID, target)
        path = next(target.glob("*.shell.json"))
        with open(path, encoding="ascii") as handle:
            shell = json.load(handle)
        shell["rows"][1]["cells"][0]["text"] = "12 ( 37.5)"
        write_json(path, shell)
        found = verify.shell_problems(copy_of, "twin")
    finally:
        shutil.rmtree(copy_of, ignore_errors=True)
    if len(found) != 1:
        out(f"the check did not report a mock shell with a number, but {found[:2]}")
        return False
    out(f"planted defect: a mock shell that shows a number: {found[0][:110]}")
    return True


def planted_p3(root: Path, out: Out, kit_dir: Path, catalog: catalogs.Catalog) -> bool:
    """The trace check must see a cut path, a missing decision and a wrong record."""
    records = kits.read_decisions(kit_dir)
    place = gold.PLACES["twin"][1]
    cases = (
        ("a cell that lost a shows edge", "edges.jsonl",
         lambda lines: _without_first(lines, lambda e: e["type"] == "shows")),
        ("an analysis that lost a reads edge", "edges.jsonl",
         lambda lines: _without_first(lines, lambda e: e["type"] == "reads"
                                      and e["to"].endswith(".TRTEMFL"))),
        ("a column that lost its derivation from SDTM", "edges.jsonl",
         lambda lines: [e for e in lines if not (e["type"] == "derives_from"
                                                 and e["from"] == "adam:ADAE.USUBJID")]),
        ("a decision without a node", "nodes.jsonl",
         lambda lines: _without_first(lines, lambda n: n["id"].startswith("decision:")
                                      and n["id"] != "decision:trt.planned.source")),
    )
    for what, name, change in cases:
        copy_of = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-p3-"))
        try:
            shutil.copytree(kit_dir / place, copy_of / place)
            shutil.copytree(kit_dir / gold.PLACES["twin"][0], copy_of / gold.PLACES["twin"][0])
            path = copy_of / place / gold.GRAPH / name
            lines = read_jsonl(path)
            changed = change(lines)
            if len(changed) == len(lines):
                out(f"nothing to plant for: {what}")
                return False
            write_jsonl(path, changed)
            _, found = verify.p3(root, copy_of, "twin", records, catalog)
        finally:
            shutil.rmtree(copy_of, ignore_errors=True)
        if not found:
            out(f"the trace check did not see {what}")
            return False
        out(f"planted defect: {what}: {len(found)} problems, for example {found[0][:120]}")
    return True


def _without_first(lines: list[dict], test: Callable[[dict], bool]) -> list[dict]:
    for position, line in enumerate(lines):
        if test(line):
            return lines[:position] + lines[position + 1:]
    return lines


def kits_check(root: Path, out: Out, folder: Path, seed: str = SEED,
               count: int = COUNT) -> bool:
    """Ten kits pass P1 to P4: written twice, compared, and decided again from their files."""
    catalog = catalogs.load(catalogs.default_dir(root))
    numbers = range(1, count + 1)
    failed = write_all(root, folder, numbers, seed)
    for (number, build), problem in sorted(failed.items()):
        out(f"kit {number}, {build} build: not written: {problem[:1500]}")
    if failed:
        return False
    planted = kit_folder(folder, min(PLANTED, count))
    if not (planted_p1(root, out, folder, seed) and planted_p2(out, planted)
            and planted_p3(root, out, planted, catalog)):
        return False
    if count >= UNFOLLOWED and not planted_unfit_build(root, out, folder, seed):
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
            f"split {manifest['split']}, scenario {manifest['decisions']['scenario']} "
            f"{manifest['decisions']['given'] or '(all drawn)'}")
        out(f"  probes planted for: {present.planted_for(study.read_probes(kit_dir))}")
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
    out(f"{count} kits of the set '{seed}': P1 to P4 "
        f"{'hold for every kit' if ok else 'FAIL'}")
    return ok


# ---- separation ----------------------------------------------------------------------------


def _matrices(folder: Path, count: int) -> dict[int, dict]:
    found = {}
    for number in range(1, count + 1):
        with open(kit_folder(folder, number) / kits.IDENTIFIABILITY, encoding="ascii") as handle:
            found[number] = json.load(handle)
    return found


def planted_separation(root: Path, out: Out, kit_dir: Path) -> bool:
    """The mutation must see a claim that does not hold, and a twin that lost a probe."""
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    design = designs.load(kit_dir / "gold" / "design.yaml")
    records = kits.read_decisions(kit_dir)
    log = study.read_probes(kit_dir)
    with open(kit_dir / gold.PLACES["twin"][1] / gold.GRAPH / "coverage.json",
              encoding="ascii") as handle:
        reached = json.load(handle)["decisions"]

    def run(source: Path, reach_tables: dict | None = None) -> tuple[dict, list[str], list[str]]:
        scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-planted-"))
        try:
            return verify.mutate(root, catalog, house, source, "twin", design, records, reached,
                                 log, study.read_tables(source, "twin"), scratch, reach_tables)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)

    # A log that claims what the output does not read: the study day of an event.
    claims = {entry_id: reach for line in log if line["data"] == "twin"
              for entry_id, reach in line["reaches"].items()}
    claims["date.studyday.origin"] = {"when": {"always": True}}
    _, defects, unfit = run(kit_dir, claims)
    if not any("date.studyday.origin" in line for line in unfit) or not any(
            "date.studyday.origin" in line for line in defects):
        out("the mutation did not see a claim of the log that does not hold")
        return False
    out("planted defect: a log of probes that claims a difference for date.studyday.origin: "
        f"{next(line for line in unfit if 'date.studyday.origin' in line)[:150]}")

    # A twin whose planted subjects lost their adverse events: no event on the day of the
    # first dose is left, and none with a partial start date in the month of the dose.
    planted = {subject for line in log if line["data"] == "twin" for subject in line["subjects"]}
    copy_of = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-twin-"))
    try:
        place = gold.PLACES["twin"][0]
        shutil.copytree(kit_dir / place, copy_of / place)
        shutil.copytree(kit_dir / gold.HOUSE, copy_of / gold.HOUSE)
        tables = study.read_tables(copy_of, "twin")
        tables["AE"] = [row for row in tables["AE"] if row["USUBJID"] not in planted]
        stamp = datasetjson_stamp(copy_of / place / "dm.json")
        study.write_dataset(copy_of / place, design, tables,
                            study.catalog_label(catalog), stamp)
        matrix, defects, unfit = run(copy_of)
    finally:
        shutil.rmtree(copy_of, ignore_errors=True)
    item = next(item for item in matrix["decisions"] if item["id"] == "ae.teae.start")
    if item["identifiable"] != "unseparated" or not any("ae.teae.start" in line
                                                        for line in unfit):
        out("the mutation did not see a twin whose probes for ae.teae.start lost their events: "
            f"{item['identifiable']}, {unfit[:2]}, {defects[:2]}")
        return False
    out(f"planted defect: the {len(planted)} planted subjects of the twin lost their adverse "
        f"events: ae.teae.start is {item['identifiable']}, and the kit is unfit in "
        f"{len(unfit)} claims, for example: "
        f"{next(line for line in unfit if 'ae.teae.start' in line)[:110]}")
    return True


def planted_unfollowed(root: Path, out: Out, kit_dir: Path, seed: str, number: int) -> bool:
    """A twin whose probes do not follow the decisions of its kit must fail the kit (rule
    R5; finding G1 of the gen-2a review; gen-2b).

    The twin of kit `number` is made again with the probes planted as the generator of
    gen-2a planted them whatever a kit decided (`kits.unfollowed`): the counts at a
    rounding half for the safety set grouped by actual treatment from DM.ACTARM, the
    subject without an exposure end date stopping early. In a kit whose table is on the
    efficacy-evaluable set, with an emergence window, the rounding rule and the source of
    the treatment end date are then read by the output, data could separate them, and the
    twin does not: the mutation must call the kit unfit, and the matrix must list them as
    applicable and unseparated, which fails the check of every kit.
    """
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    design = designs.load(kit_dir / "gold" / "design.yaml")
    records = kits.read_decisions(kit_dir)
    values = decisions.as_values(records)
    with open(kit_dir / gold.PLACES["twin"][1] / gold.GRAPH / "coverage.json",
              encoding="ascii") as handle:
        reached = json.load(handle)["decisions"]
    people, log = study.simulate(design, catalog, kits.kit_seed(seed, number), "twin",
                                 values=kits.unfollowed(values))
    copy_of = Path(tempfile.mkdtemp(prefix="specfirst-gen2b-unfollowed-"))
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen2b-unfollowed-work-"))
    try:
        place = gold.PLACES["twin"][0]
        study.write_dataset(copy_of / place, design, sdtm.build(design, people),
                            study.catalog_label(catalog), study.data_stamp(people))
        matrix, defects, unfit = verify.mutate(root, catalog, house, copy_of, "twin", design,
                                               records, reached, log,
                                               study.read_tables(copy_of, "twin"), scratch)
    finally:
        shutil.rmtree(copy_of, ignore_errors=True)
        shutil.rmtree(scratch, ignore_errors=True)
    expected = {"tfl.rounding.rule", "trt.end.source"}
    bad = set(unseparated_applicable(matrix))
    named = {line.split(":")[0] for line in unfit}
    if not expected <= bad or not expected <= named or defects:
        out(f"the mutation did not call a twin unfit whose probes ignore the decisions of kit "
            f"{number}: applicable and unseparated {sorted(bad)}, unfit {sorted(named)}, "
            f"defects {defects[:2]}")
        return False
    honest = _matrices_of([kit_dir])[0]["summary"]
    if set(honest["applicable_and_unseparated"]) & expected or not expected <= set(
            honest["separated"]):
        out(f"kit {number} does not separate {sorted(expected)} itself: nothing was planted")
        return False
    out(f"planted defect: the twin of kit {number} (table on the "
        f"{values['tfl.population']['rule']} set, window "
        f"{values['ae.teae.end'].get('days', 'none')}) made with the probes of gen-2a, which "
        f"do not follow its decisions: {len(unfit)} pairs that the output reads and data could "
        f"separate are not separated, so the kit is unfit; applicable and unseparated: "
        f"{', '.join(sorted(bad))}. The kit as written separates them.")
    return True


def planted_one_causality(root: Path, out: Out, kit_dir: Path, number: int) -> bool:
    """A twin on which the stated lists of related causality values give one table must fail
    the kit (rule R5; finding H1 of the gen-2b review).

    `ae.related.values` has one alternative and is changed between the values of its slot;
    such a pair is claimed like any other. Every AEREL of the twin of kit `number` is set to
    the last value of the scale, which every stated list holds: the lists then give the same
    table, and the mutation must call the kit unfit for that decision.
    """
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    design = designs.load(kit_dir / "gold" / "design.yaml")
    records = kits.read_decisions(kit_dir)
    log = study.read_probes(kit_dir)
    with open(kit_dir / gold.PLACES["twin"][1] / gold.GRAPH / "coverage.json",
              encoding="ascii") as handle:
        reached = json.load(handle)["decisions"]
    last = list(design["collection"]["adverseEvents"]["causality"])[-1]
    copy_of = Path(tempfile.mkdtemp(prefix="specfirst-gen2b-causality-"))
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen2b-causality-work-"))
    try:
        place = gold.PLACES["twin"][0]
        shutil.copytree(kit_dir / place, copy_of / place)
        shutil.copytree(kit_dir / gold.HOUSE, copy_of / gold.HOUSE)
        tables = study.read_tables(copy_of, "twin")
        tables["AE"] = [{**row, "AEREL": last} for row in tables["AE"]]
        stamp = datasetjson_stamp(copy_of / place / "dm.json")
        study.write_dataset(copy_of / place, design, tables, study.catalog_label(catalog), stamp)
        matrix, defects, unfit = verify.mutate(root, catalog, house, copy_of, "twin", design,
                                               records, reached, log,
                                               study.read_tables(copy_of, "twin"), scratch)
    finally:
        shutil.rmtree(copy_of, ignore_errors=True)
        shutil.rmtree(scratch, ignore_errors=True)
    entry = "ae.related.values"
    if entry not in unseparated_applicable(matrix) or not any(
            line.startswith(f"{entry}:") for line in unfit) or defects:
        out(f"the mutation did not call a twin unfit whose causality values cannot tell the "
            f"stated lists apart (kit {number}): applicable and unseparated "
            f"{unseparated_applicable(matrix)}, unfit {unfit[:2]}, defects {defects[:2]}")
        return False
    out(f"planted defect: every AEREL of the twin of kit {number} set to {last!r}: the stated "
        f"lists give one table, and the kit is unfit: "
        f"{next(line for line in unfit if line.startswith(entry))[:150]}")
    return True


def unseparated_applicable(matrix: dict) -> list[str]:
    """The decisions of a kit that fail the gate: read by the output, not made equal by
    another decision on any data that keep the premise of its row of `probes.REACHES`, and not
    separated on the twin."""
    return list(matrix["summary"]["applicable_and_unseparated"])


def _matrices_of(folders: list[Path]) -> list[dict]:
    found = []
    for folder in folders:
        with open(folder / kits.IDENTIFIABILITY, encoding="ascii") as handle:
            found.append(json.load(handle))
    return found


def datasetjson_stamp(path: Path) -> str:
    with open(path, encoding="ascii") as handle:
        return str(json.load(handle)["datasetJSONCreationDateTime"])


def one_catalog(found: Iterable[dict]) -> int:
    """The catalog the designs of the kits of a gate name (`probes.catalog_number`): the rows
    of REACHES are keyed by it (ADR-051, decision 3b). Kits of two catalogs are refused."""
    numbers = {probes.catalog_number(design) for design in found}
    if len(numbers) != 1:
        raise ValueError(f"the kits name the catalogs {sorted(numbers)}; a gate takes one")
    return numbers.pop()


def catalog_of_kits(folder: Path, numbers: Iterable[int]) -> int:
    """`one_catalog` of the designs of the kits `numbers` of a folder."""
    return one_catalog(designs.load(kit_folder(folder, number) / "gold" / "design.yaml")
                       for number in numbers)


def by_pair(name: str, entry_id: str, rows: list[dict], where: dict[tuple[str, str], list[int]],
            pin: str | dict[frozenset[str], str] | None) -> tuple[list[str], list[str]]:
    """The holes and the pinned pairs of a decision whose row holds by pair (catalog@5,
    pop.adsl.subjects), over the kits that separate each pair (`where`). A pair that every
    row of the decision says never of is pinned where the pin names it, and a hole where a
    kit separates it or no pin names it; another pair is a hole where no kit separates it.
    `rows` are the decision's rows: one of the slice, or one per table of m1 that names it."""
    holes: list[str] = []
    pinned: dict[str, list[str]] = {}
    for (first, second), kits_ in where.items():
        if all(probes.pair_condition(row, first, second) == probes.NEVER for row in rows):
            point = pin if isinstance(pin, str) else (pin or {}).get(frozenset((first, second)))
            if point is None:
                holes.append(f"{name}: {first} and {second}: the log says the output never "
                             "tells them apart, and no pin names the pair")
            elif kits_:
                holes.append(f"{name}: {first} and {second}: pinned as never separated "
                             f"({point}), and kits {kits_} separate them")
            else:
                pinned.setdefault(point, []).append(f"{first}|{second}")
        elif not kits_:
            holes.append(f"{name}: {first} and {second} are separated in no kit")
    return holes, [f"{entry_id} ({point}: {', '.join(pairs)})" for point, pairs in pinned.items()]


def coverage(catalog: catalogs.Catalog, folder: Path, count: int) -> tuple[list[str], list[str]]:
    """Over the kits of the gate: where every pair of alternatives of every decision of
    the slice is separated. Returns the lines of the table and the holes.

    A hole: a decision that no kit separates; a pair of alternatives that no
    kit separates; a decision with several alternatives that is applicable
    and separated in no kit (it would be separated by luck only); a decision
    the log says the output never reads that a kit reads or separates, but a
    decision of `probes.READ_NEVER_SEPARATED` that kits read and no kit
    separates, which a line names (catalog-4d2: pop.adsl.subjects). An
    alternative that reads a domain the generator does not write is in no
    pair (`probes.NOT_WRITTEN`: no generated study can choose it); the last
    line names it. The rows and the pin are those of the catalog the kits
    name (`probes.rows`, `probes.read_never_separated`); a row by pair
    (catalog@5, pop.adsl.subjects) is held to pairs (`by_pair`).
    """
    matrices = _matrices(folder, count)
    lines, holes = [], []
    entries: dict[str, catalogs.Entry] = {}
    loaded = {number: designs.load(kit_folder(folder, number) / "gold" / "design.yaml")
              for number in matrices}
    version = one_catalog(loaded.values())
    rows, pins = probes.rows(version), probes.read_never_separated(version)
    for design in loaded.values():
        entries.update({entry.id: entry for entry in decisions.entries(catalog, design)})
    lines.append(f"{'decision':24s} {'in':>3s} {'read':>4s} {'appl':>4s} {'sep':>4s}  "
                 "pairs of alternatives: kits that separate each")
    left_out: list[str] = []
    pinned: list[str] = []
    for entry_id in [e for e in catalog.entries if e in entries]:
        entry = entries[entry_id]
        items = {number: item for number, matrix in matrices.items()
                 for item in matrix["decisions"] if item["id"] == entry_id}
        row = rows[entry_id]
        never = row["when"] == probes.NEVER and "pairs" not in row
        rules = written_rules(entry)
        left_out += [f"{entry_id}/{alternative.id} (reads {probes.NOT_WRITTEN[key]})"
                     for alternative in entry.alternatives
                     if (key := (entry_id, alternative.id)) in probes.NOT_WRITTEN]
        wanted = list(combinations(rules, 2))
        where: dict[tuple[str, str], list[int]] = {pair: [] for pair in wanted}
        slots: list[int] = []
        for number, item in items.items():
            for pair in item["pairs"]:
                first, second = pair["first"].split("(")[0], pair["second"].split("(")[0]
                key = next((p for p in wanted if set(p) == {first, second}), None)
                if pair["separated"] and key is not None:
                    where[key].append(number)
                elif pair["separated"] and first == second:
                    slots.append(number)
        cells = "; ".join(f"{a}|{b}: {','.join(map(str, kits_)) or 'NONE'}"
                          for (a, b), kits_ in where.items())
        if not wanted:
            cells = ("one alternative; kits that separate values of its slot: "
                     f"{','.join(map(str, sorted(set(slots)))) or 'NONE'}")
        lines.append(
            f"{entry_id:24s} {len(items):3d} "
            f"{sum(1 for i in items.values() if i['read']):4d} "
            f"{sum(1 for i in items.values() if i['applicable']):4d} "
            f"{sum(1 for i in items.values() if i['identifiable'] == 'separated'):4d}  {cells}")
        separated = [n for n, i in items.items() if i["identifiable"] == "separated"]
        point = pins.get(entry_id)
        if never:
            if separated or (any(i["read"] for i in items.values())
                             and not isinstance(point, str)):
                holes.append(f"{entry_id}: the log says the output never reads it, and a kit "
                             "reads or separates it")
            elif any(i["read"] for i in items.values()):
                pinned.append(f"{entry_id} ({point})")
            continue
        if "pairs" in row:
            found, named = by_pair(entry_id, entry_id, [row], where, point)
            holes += found
            pinned += named
            continue
        if not separated:
            holes.append(f"{entry_id}: separated in no kit")
        if not any(i["applicable"] and i["identifiable"] == "separated"
                   for i in items.values()):
            holes.append(f"{entry_id}: in no kit does the log of probes claim a probe for "
                         "it and the twin separate it")
        holes += [f"{entry_id}: {a} and {b} are separated in no kit"
                  for (a, b), kits_ in where.items() if not kits_]
        if not wanted and not slots:
            holes.append(f"{entry_id}: no kit separates two values of its slot")
    lines.append(f"read, never separated, pinned: {', '.join(pinned) or 'none'}")
    lines.append("alternatives in no pair, since they read a domain the generator does not "
                 f"write (probes.NOT_WRITTEN): {', '.join(left_out) or 'none'}")
    return lines, holes


def written_rules(entry: catalogs.Entry) -> list[str]:
    """The alternatives of a decision that a generated study can choose: not one that reads
    a domain the generator does not write (`probes.NOT_WRITTEN`; std-2c2: catalog@3's
    pop.efficacy.rule/post_baseline_records_of_scales reads QS)."""
    return [alternative.id for alternative in entry.alternatives
            if (entry.id, alternative.id) not in probes.NOT_WRITTEN]


def separation_check(root: Path, out: Out, folder: Path, count: int = COUNT) -> bool:
    """Every applicable decision of the slice is separated on the twin, in every kit; and
    over the ten kits the matrix has no hole.

    The generator writes no kit in which an applicable decision is unseparated
    (`kits._generate`), so the loop over the written kits repeats what the check "kits"
    decided: the gate fails on such a kit in that check (planted by `planted_unfit_build`;
    `kits.check` mutates every written kit again). The plants of this check show that the
    mutation names such decisions on a twin (`planted_unfollowed`,
    `planted_one_causality`; finding H7 of the gen-2b review)."""
    catalog = catalogs.load(catalogs.default_dir(root))
    planted = kit_folder(folder, min(PLANTED, count))
    if not (planted_separation(root, out, planted) and planted_matrix(root, out, planted)):
        return False
    if count >= UNFOLLOWED and not planted_unfollowed(
            root, out, kit_folder(folder, UNFOLLOWED), SEED, UNFOLLOWED):
        return False
    matrices = _matrices(folder, count)
    related = [number for number, matrix in matrices.items() for item in matrix["decisions"]
               if item["id"] == "ae.related.values" and item["applicable"]]
    if not related:
        out("no kit in which ae.related.values is applicable: the planted defect of its "
            "stated lists cannot be made")
        return False
    if not planted_one_causality(root, out, kit_folder(folder, related[0]), related[0]):
        return False
    ok = True
    for number, matrix in matrices.items():
        summary = matrix["summary"]
        bad = unseparated_applicable(matrix)
        out(f"kit {number}: {summary['decisions']} decisions, {summary['read']} read by the "
            f"output, {summary['applicable']} applicable (read, and no other decision makes "
            f"the alternatives equal), {len(summary['separated'])} separated; applicable and "
            f"unseparated: {', '.join(bad) or 'none'}")
        out(f"  unseparated, not read: {', '.join(summary['unseparated_not_read']) or 'none'}; "
            f"unseparated, read, equal under the other decisions on any data that keep the "
            f"premise of its row of REACHES: "
            f"{', '.join(summary['unseparated_read']) or 'none'}")
        ok = ok and not bad
    lines, holes = coverage(catalog, folder, count)
    # Planted: a matrix without the kits that separate a pair must show a hole.
    short = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-holes-"))
    try:
        for number, matrix in matrices.items():
            broken = copy.deepcopy(matrix)
            for item in broken["decisions"]:
                if item["id"] == "ae.teae.end":
                    for pair in item["pairs"]:
                        pair["separated"] = False
                    item["identifiable"] = "unseparated"
            path = kit_folder(short, number) / kits.IDENTIFIABILITY
            write_json(path, broken)
            target = kit_folder(short, number) / "gold" / "design.yaml"
            shutil.copyfile(kit_folder(folder, number) / "gold" / "design.yaml", target)
        _, planted = coverage(catalog, short, count)
    finally:
        shutil.rmtree(short, ignore_errors=True)
    if not any(line.startswith("ae.teae.end: separated in no kit") for line in planted):
        out("the coverage did not see a decision that no kit separates")
        return False
    out(f"planted defect: matrices in which no kit separates ae.teae.end: {len(planted)} "
        f"holes, for example: {planted[0]}")
    for line in lines:
        out(line)
    for hole in holes:
        out(f"HOLE {hole}")
    never = sorted(entry_id for entry_id, reach in probes.rows(
        catalog_of_kits(folder, matrices)).items()
                   if reach["when"] == probes.NEVER and "pairs" not in reach)
    out(f"not applicable to this output, and unseparated for the slice (PLAN.md section 4.7): "
        f"{', '.join(never)}")
    out(f"separation: {len(holes)} holes in the matrix of {count} kits; every applicable "
        f"decision is {'separated' if ok else 'NOT separated'} on the twin of its kit")
    return ok and not holes


# ---- engines ---------------------------------------------------------------------------------


def engines_check(root: Path, out: Out, folder: Path, count: int = COUNT) -> bool:
    """The two result engines agree on every result of every kit, visible and twin."""
    ok = True
    total = 0
    first = None
    for number in range(1, count + 1):
        for which, (_, place) in gold.PLACES.items():
            base = kit_folder(folder, number) / place / gold.ARD
            ours = read_jsonl(base / f"{gold.EVENT}.jsonl")
            theirs = read_jsonl(base / f"{gold.EVENT}.r.jsonl")
            if first is None:
                first = (ours, theirs)
            lines, disagreements = results.agreement(results.by_id(ours), results.by_id(theirs))
            problems = [*results.ard_problems(ours, root), *results.ard_problems(theirs, root),
                        *disagreements]
            total += len(ours)
            for problem in problems[:10]:
                out(f"kit {number} {which}: {problem}")
            ok = ok and not problems and len(ours) == len(theirs) > 0
    # Planted: a result of the R engine that differs, and one it lacks.
    ours, theirs = first
    broken = copy.deepcopy(theirs)
    row = next(r for r in broken if isinstance(r["raw_value"], int | float) and r["raw_value"])
    row["raw_value"] = row["raw_value"] + 1
    _, planted = results.agreement(results.by_id(ours), results.by_id(broken))
    _, missing = results.agreement(results.by_id(ours), results.by_id(theirs[1:]))
    if not planted or not missing:
        out("the comparison did not see a result that differs or one that is missing")
        return False
    out(f"planted defect: a result of the R engine that differs: {planted[0][:120]}")
    out(f"planted defect: a result the R engine lacks: {missing[0][:120]}")
    out(f"the Python engine and the R engine agree on {total} results of {2 * count} builds "
        f"({count} kits, visible and twin): {'yes' if ok else 'NO'}")
    return ok


# ---- splits ----------------------------------------------------------------------------------


def splits_check(root: Path, out: Out, folder: Path, seed: str = SEED,
                 count: int = COUNT) -> bool:
    """The splits of section 6.7: every kit has the split of its place in the set; no kit
    holds a seed; no train, dev or test kit has what an exam holds out."""
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    problems = []
    tally: dict[str, int] = {}
    for number in range(1, count + 1):
        kit_dir = kit_folder(folder, number)
        split = kits.read_manifest(kit_dir)["split"]
        tally[split] = tally.get(split, 0) + 1
        problems += split_problems(kit_dir, number, seed)
    if not planted_splits(out, kit_folder(folder, 1), seed):
        return False
    # Planted: a vector that an exam holds out.
    kit_dir = kit_folder(folder, 1)
    design = designs.load(kit_dir / "gold" / "design.yaml")
    values = values_of(kit_dir)
    held = {**values, **{entry_id: {"rule": rule}
                         for entry_id, rule in decisions.HELD_OUT["combination"].items()}}
    if not kits.held_out(design, held) or kits.held_out(design, values):
        out("the check does not tell a held-out combination from the vector of kit 1")
        return False
    out(f"planted defect: the vector of kit 1 with {decisions.HELD_OUT['combination']}: "
        "held out, a train kit must not have it")
    parameters = probes.Parameters.of(design).as_record()
    from specfirst.gen.rng import Stream

    drawn = [decisions.sample(catalog, house, design, parameters, Stream("splits", number),
                              "train", stated_share=0.9) for number in range(200)]
    sealed = [decisions.sample(catalog, house, design, parameters, Stream("splits", number),
                               "sealed", stated_share=0.9) for number in range(200)]
    if any(decisions.held_out_combination(v) for v in drawn) or not any(
            decisions.held_out_combination(v) for v in sealed):
        out("the sampler does not keep the held-out combination for sealed kits")
        return False
    out("200 vectors drawn for a train kit: none has the held-out combination; of 200 for a "
        f"sealed kit: {sum(1 for v in sealed if decisions.held_out_combination(v))} have it")
    for problem in problems:
        out(problem)
    out(f"splits of the {count} kits by their place in the set: "
        + ", ".join(f"{name} {tally.get(name, 0)}" for name in decisions.SPLITS)
        + f"; held out for an exam: {decisions.HELD_OUT['design']}, and the combination "
        f"{decisions.HELD_OUT['combination']}; {len(problems)} problems")
    return not problems


def values_of(kit_dir: Path) -> dict[str, dict]:
    """entry -> value of a kit: its records, or for a kit of the scope m1 the view of the
    adverse event summary (an entry of every family has a value per family there)."""
    from specfirst.gen import scopes

    records = kits.read_decisions(kit_dir)
    if kits.read_manifest(kit_dir).get("scope") == scopes.M1:
        return scopes.view(scopes.as_vector(records), scopes.SLICE_OUTPUT)
    return decisions.as_values(records)


def split_problems(kit_dir: Path, number: int, seed: str) -> list[str]:
    """Why kit `number` of the set of a seed does not have the split of its place, holds
    its seed, or has what an exam holds out."""
    from specfirst.gen.rng import seed_sha256

    problems = []
    manifest = kits.read_manifest(kit_dir)
    if manifest["split"] != kits.split_of(number):
        problems.append(f"kit {number}: split {manifest['split']}, the plan gives "
                        f"{kits.split_of(number)}")
    design = designs.load(kit_dir / "gold" / "design.yaml")
    values = values_of(kit_dir)
    if kits.held_out(design, values):
        problems.append(f"kit {number}: a {manifest['split']} kit with a held-out factor")
    secret = kits.kit_seed(seed, number).encode("ascii")
    for path in sorted(kit_dir.rglob("*")):
        if path.is_file() and secret in path.read_bytes():
            problems.append(f"kit {number}: {path.relative_to(kit_dir).as_posix()} holds the "
                            "seed")
    if manifest["seed_sha256"] != seed_sha256(kits.kit_seed(seed, number)):
        problems.append(f"kit {number}: seed_sha256 is not the hash of its seed")
    return problems


def planted_splits(out: Out, kit_dir: Path, seed: str, number: int = 1) -> bool:
    """A kit that holds its seed, has another split than its place gives, or names
    another seed must be seen. Each defect is planted in a copy of the kit."""
    def with_manifest(change: Callable[[dict], None]) -> Callable[[Path], None]:
        def apply(copy_of: Path) -> None:
            manifest = kits.read_manifest(copy_of)
            change(manifest)
            kits.write_manifest(copy_of, manifest)
        return apply

    def seed_in_document(copy_of: Path) -> None:
        with open(copy_of / documents.NATURAL["sap"], "a", encoding="ascii",
                  newline="\n") as handle:
            handle.write(f"Generated from the seed {kits.kit_seed(seed, number)}.\n")

    other = next(split for split in decisions.SPLITS if split not in (
        kits.split_of(number), "sealed"))
    cases = (
        ("a document of the kit that holds the seed", seed_in_document, "holds the seed"),
        (f"a manifest with the split {other}",
         with_manifest(lambda manifest: manifest.update(split=other)), "the plan gives"),
        ("a manifest with the hash of another seed",
         with_manifest(lambda manifest: manifest.update(seed_sha256="0" * 64)), "seed_sha256"),
    )
    if split_problems(kit_dir, number, seed):
        out(f"kit {number} has a problem of its own: nothing can be planted")
        return False
    for what, plant, expected in cases:
        scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-split-"))
        try:
            copy_of = scratch / "kit"
            shutil.copytree(kit_dir, copy_of)
            plant(copy_of)
            found = split_problems(copy_of, number, seed)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        if len(found) != 1 or expected not in found[0]:
            out(f"the check did not report {what} alone, but {found[:3]}")
            return False
        out(f"planted defect: {what}: {found[0]}")
    return True


def planted_matrix(root: Path, out: Out, kit_dir: Path, engines: bool = True) -> bool:
    """A kit whose files call an unseparated decision separated must be seen: the matrix
    of a kit counts only because a new mutation gives it again (`kits.check`).

    `engines=False` is for a kit that was written without the R engine.
    """
    entry_id = "date.studyday.origin"
    scratch = Path(tempfile.mkdtemp(prefix="specfirst-gen2a-matrix-"))
    try:
        copy_of = scratch / "kit"
        shutil.copytree(kit_dir, copy_of)
        with open(copy_of / kits.IDENTIFIABILITY, encoding="ascii") as handle:
            matrix = json.load(handle)
        item = next(item for item in matrix["decisions"] if item["id"] == entry_id)
        if item["identifiable"] != "unseparated":
            out(f"{entry_id} is not unseparated in the kit: nothing can be planted")
            return False
        item["identifiable"] = "separated"
        summary = matrix["summary"]
        summary["separated"] = sorted([*summary["separated"], entry_id])
        summary["unseparated_not_read"] = [name for name in summary["unseparated_not_read"]
                                           if name != entry_id]
        write_json(copy_of / kits.IDENTIFIABILITY, matrix)
        records = kits.read_decisions(copy_of)
        for record in records:
            if record["id"] == entry_id:
                record["identifiable"] = "separated"
        gold.write_decisions(copy_of, records)
        manifest = kits.read_manifest(copy_of)
        manifest["properties"]["identifiability"] = summary
        manifest["files"] = kits.all_files(copy_of)
        kits.write_manifest(copy_of, manifest)
        quiet = kits.check(root, copy_of, mutation=False, engines=engines)
        found = kits.check(root, copy_of, engines=engines)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    wanted = (f"{kits.IDENTIFIABILITY} is not the matrix", "the identifiability summary",
              f"decision {entry_id}: 'identifiable'")
    if quiet or len(found) != len(wanted) or not all(
            any(text in problem for problem in found) for text in wanted):
        out(f"a new mutation did not report the changed matrix alone: without mutation "
            f"{quiet[:2]}, with mutation {found[:4]}")
        return False
    out(f"planted defect: a kit whose matrix, decision record and manifest call {entry_id} "
        f"separated, with the hashes written again: the check without a mutation reports "
        f"{len(quiet)} problems, a new mutation {len(found)}: {'; '.join(found)[:260]}")
    return True


# ---- one scratch folder for the checks -----------------------------------------------------


class Scratch:
    def __init__(self) -> None:
        self.folder: Path | None = None

    def get(self) -> Path:
        if self.folder is None:
            self.folder = scratch_dir()
        return self.folder

    def remove(self) -> None:
        if self.folder is not None:
            shutil.rmtree(self.folder, ignore_errors=True)
            self.folder = None


SCRATCH = Scratch()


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
    return engines_check(root, out, SCRATCH.get())


def splits(root: Path, out: Out) -> bool:
    try:
        if not _written(SCRATCH.get()):
            out("the kits of the gate were not written")
            return False
        return splits_check(root, out, SCRATCH.get())
    finally:
        SCRATCH.remove()

