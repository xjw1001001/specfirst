"""`specfirst build KIT --decisions FILE --into DIR` for an imported kit (ADR-052, decision 1):
its SDTM and a file of decision records become specs, ADaM, results and the table.

    DIR/
      build.json      the inputs by hash, what nobody confirmed, what waits for a decision,
                      the warnings; of a build that stopped, the reason, and nothing else
      spec/           the compiled specs, ARS file and layouts. They name `house/` and
                      `sdtm/`, which are inputs/house and inputs/data/sdtm of the kit
      adam/, ard/, grid/, pages/

The build is the scorer's (`score.candidate.Machine`), with the arms of the draft design in
place of those of a generated study. Nobody confirmed that design, so `--allow-proposed` is
needed; an arm without a name or a dose stops the build with it too. The screen holds IDs of
decisions, names of files and counts; a reason that may hold a value stands in build.json.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import yaml

from specfirst import importing
from specfirst.compile import unconfirmed, versions
from specfirst.gen import kits as genkits
from specfirst.harness import task as tasks
from specfirst.importing import draft, folder
from specfirst.machine import render, results
from specfirst.machine.canonical import (
    read_jsonl,
    sha256_file,
    write_json,
    write_jsonl,
    write_parquet,
)
from specfirst.score.candidate import Build, Data, Machine

RECORD = "build.json"
FORMAT = 1
ARMS = "design.arms"
NEEDED = ("name", "dose")  # of every arm: the head and the order of its column


def wrong_use(kit_dir: Path, decisions: Path | None, into: Path | None) -> str | None:
    """Why the command cannot start (exit 2), before a slot of the heavy lock is taken."""
    if decisions is None or into is None:
        return (f"{importing.name_of(kit_dir)} is an imported kit: give --decisions FILE, the "
                "records to build, and --into DIR, a new folder outside every checkout")
    if not decisions.is_file():
        return f"no file {decisions}"
    return folder.out_problem("--into", into, kit_dir, "the kit")


def run(root: Path, kit_dir: Path, decisions: Path, into: Path, allow_proposed: bool,
        say=print) -> int:
    """The command, once `wrong_use` has nothing to say: 0 for a build, 1 for a refusal."""
    kit_dir = kit_dir.resolve()  # `.` has no name
    manifest = genkits.read_manifest(kit_dir)
    changed = importing.refused_change(kit_dir)
    if changed:
        say(f"cannot build: {changed}")
        return 1
    try:
        records = read_jsonl(decisions)
        given = [(record["id"], record["unit"]) for record in records]
        if not all(isinstance(name, str) for key in given for name in key):
            raise TypeError
    except (ValueError, KeyError, TypeError):
        say(f"cannot build: {decisions.name} is no file of decision records, one JSON object a "
            "line with `id` and `unit`")
        return 1
    if len(set(given)) < len(given):
        say(f"cannot build: {decisions.name} has {len(given) - len(set(given))} decisions twice")
        return 1
    labels = dict(versions.kit_labels(manifest))
    machine = Machine(root, tuple(manifest["datasets"]), (labels["catalog"], labels["house"]))
    drafted = yaml.safe_load((kit_dir / draft.FILE).read_text(encoding="ascii"))
    warned = _warnings(records, drafted)
    problems = [*unconfirmed.refused(machine.catalog, records, allow_proposed),
                *_design_problems(drafted, allow_proposed)]
    if problems:
        for problem in problems:
            say(f"cannot build: {problem}")
        return 1
    try:
        built = _build(machine, kit_dir, manifest, records, drafted)
        with folder.staged(into) as made:
            _write(root, made, built, _record(kit_dir, decisions, labels, built, drafted))
    except Exception as error:  # noqa: BLE001 - its text may hold a value: the kind alone
        say(f"cannot build: stopped by {type(error).__name__} at {folder.where(error)}; nothing "
            "was written")
        return 1
    if not built.ok:
        say(f"the build stopped ({built.failure.partition(':')[0]}); its reason stands in "
            f"{into / RECORD}, which may hold values of the study")
        return 1
    for output in sorted(built.grids):
        say(f"{output}: {into / 'pages' / f'{output}.html'}")
    for output in sorted(built.not_produced):
        say(f"{output}: not produced; the reason stands in {RECORD}")
    for warning in warned:
        say(f"warning: {warning}")
    say(f"build {kit_dir.name}: {len(built.adam)} ADaM datasets, {len(built.ard)} results, "
        f"{len(built.grids)} tables in {into}; {len(built.unconfirmed)} decisions unconfirmed, "
        f"{len(_waiting(built))} without a value, {len(built.warnings) + len(warned)} warnings "
        f"({RECORD}). The arms are those of the draft design, which nobody confirmed")
    return 0 if built.grids and not built.not_produced else 1


def _design_problems(drafted: dict, allow_proposed: bool) -> list[str]:
    """Why the arms of the draft cannot head the columns, without a value of them."""
    arms = _item(drafted)["value"] or []
    if not arms:
        return [f"{ARMS} has no value: the SDTM names no arm ({draft.FILE})"]
    open_ = {name: sum(arm[name] is None for arm in arms) for name in NEEDED}
    found = [f"{ARMS} is open: {count} of {len(arms)} arms have no {name} ({draft.FILE} says "
             "why)" for name, count in open_.items() if count]
    if not found and not allow_proposed:
        found = [f"{ARMS}: proposed from the SDTM and confirmed by nobody; "
                 f"{unconfirmed.FLAG} builds with it ({draft.FILE})"]
    return found


def _item(drafted: dict) -> dict:
    return next(item for item in drafted["items"] if item["id"] == ARMS)


def arms_of(sdtm: dict, drafted: dict, records: list[dict]) -> list[dict]:
    """The arms as the machine takes them (`gen.gold.arms_of`): code, dose, label, and every
    text that can name the arm in a treatment column. A treatment of EX that two arms got
    names neither."""
    arms = _item(drafted)["value"]
    names: dict[str, set[str]] = {arm["code"]: {arm["name"]} for arm in arms}
    planned = {}
    for subject, code, name, actual, actual_name in draft.rows(
            sdtm.get("dm"), "USUBJID", "ARMCD", "ARM", "ACTARMCD", "ACTARM"):
        for one, text in ((code, name), (actual, actual_name)):
            if one in names and text:
                names[one].add(text)
        if actual in (None, "", code):
            planned[subject] = code
    given: dict[str, set[str]] = defaultdict(set)
    for subject, treatment in draft.rows(sdtm.get("ex"), "USUBJID", "EXTRT"):
        if planned.get(subject) in names and treatment:
            given[treatment].add(planned[subject])
    for treatment, codes in given.items():
        if len(codes) == 1:
            names[next(iter(codes))].add(treatment)
    for record in records:
        value = record.get("value")
        if record["id"] == "trt.planned.source" and isinstance(value, dict):
            for pair in value.get("map") or []:
                if pair["code"] in names:
                    names[pair["code"]].add(pair["label"])
    return [{"code": arm["code"], "dose": arm["dose"], "names": sorted(names[arm["code"]]),
             "label": arm["name"]} for arm in arms]


def _build(machine: Machine, kit_dir: Path, manifest: dict, records: list[dict],
           drafted: dict) -> Build:
    import pyarrow.parquet as pq

    sdtm = {path.stem: pq.read_table(path)
            for path in sorted((kit_dir / tasks.SDTM).glob("*.parquet"))}
    return machine.build(records, Data(manifest["id"], sdtm=sdtm),
                         arms_of(sdtm, drafted, records))


def order_warning(records: list[dict]) -> str | None:
    """A decision that heads the columns in the order of the protocol, which the SDTM does
    not state: the arms of the draft stand in ascending dose."""
    asked = sorted({f"{record['id']} ({record['unit']})" for record in records
                    if isinstance(record.get("value"), dict)
                    and record["value"].get("rule") == "protocol_order"})
    if not asked:
        return None
    return (f"{', '.join(asked)} asks for the order of the protocol. The SDTM does not state "
            "it: the columns stand in ascending dose. Hold them against the protocol")


def design_warning(drafted: dict) -> str | None:
    """The open points of the arms that a build goes on with, by kind: each has a dose and a
    name, and a person has still to look. The open order alone is what `order_warning` says."""
    kinds = dict.fromkeys(point["kind"] for point in _item(drafted)["open"])
    kinds.pop("order", None)
    if not kinds:
        return None
    return (f"{ARMS} has open points ({', '.join(kinds)}): hold the doses and the order of the "
            f"columns against the protocol ({draft.FILE})")


def _warnings(records: list[dict], drafted: dict) -> list[str]:
    return [*filter(None, [order_warning(records), design_warning(drafted)])]


def _waiting(built: Build) -> list[str]:
    return sorted({f"{name} ({unit})" for keys in built.pending.values() for name, unit in keys})


def _record(kit_dir: Path, decisions: Path, labels: dict, built: Build, drafted: dict) -> dict:
    record = {
        "build": FORMAT, "kit": kit_dir.name,
        "kit_sha256": sha256_file(kit_dir / genkits.MANIFEST),
        "decisions": {"file": decisions.name, "sha256": sha256_file(decisions),
                      "count": len(built.records)},
        "catalog": labels["catalog"], "house": labels["house"],
        "design": {"item": ARMS, "state": _item(drafted)["state"], "file": draft.FILE,
                   "open": _item(drafted)["open"], "findings": len(drafted["findings"])},
        "unconfirmed": built.unconfirmed, "without_a_value": _waiting(built),
        "warnings": [*_warnings(built.records, drafted), *built.warnings],
        "not_produced": built.not_produced}
    return {**record, "failure": built.failure} if not built.ok else record


def _write(root: Path, made: Path, built: Build, record: dict) -> None:
    if built.ok:
        for relative, text in built.files.items():
            folder.put(made / "spec" / relative, text)
        for name, table in built.adam.items():
            write_parquet(made / "adam" / f"{name.lower()}.parquet", table)
        rows = list(built.ard.values())
        if rows:
            problems = results.ard_problems(rows, root)
            if problems:
                raise results.ResultsError(f"{len(problems)} problems")
            write_jsonl(made / "ard" / "reporting-event.jsonl", rows)
        for output, grid in built.grids.items():
            write_json(made / "grid" / f"{output}.json", grid)
            page = made / "pages" / f"{output}.html"
            page.parent.mkdir(exist_ok=True)
            page.write_bytes(render.html(grid).encode("utf-8"))
    record["files"] = genkits.all_files(made)
    write_json(made / RECORD, json.loads(json.dumps(record)))
