"""The facts of generated studies that the SME points of gen-1b and gen-2c ask for.

ADR-048, decision 10: where the catalog and SDTMIG v3.4 leave a choice to the generator,
the generator takes the recommended option, pending SME review, and the report of the part
gives each count with the command that printed it (rule R8). The points are SME-93 to
SME-99 of docs/state/sme-review.md (the block of track gen). This prints the counts:

    python -m specfirst.gen.smefacts [--gen-1b DIR] [FOLDER...]

A FOLDER is a study (`specfirst gen study`) or a kit of the scope m1 (`specfirst gen kit`):
both hold gold/design.yaml, gold/probes.jsonl and the visible and twin SDTM. `--gen-1b DIR`
counts the ten studies of the gate gen-1b (`gate.M1_SEEDS`), written into DIR as the gate
writes them (`gate.generate_all`) when DIR does not exist; DIR lies outside every checkout,
and writing the studies is heavy (`python -m specfirst.resources hold`). Per folder and
dataset:

- SME-94, the time points and positions of the vital signs (`terms.VS_TIMEPOINTS`): the
  records of blood pressure and pulse by time point and position, the records whose
  position is not the one of their time point, and the records of the other tests by
  position.
- SME-95, unscheduled visits (`plant_vitals._unscheduled`, `probes._visit_missed`): the
  visits of SV without a planned day, their numbers, the names that are not "UNSCHEDULED"
  and the number at one decimal, their records of VS, and the probes that planted their
  subjects.
- SME-96, the body mass index (`pgfix.extend_m1`, `subjects.body_mass_index`): the visits
  of the design that collect it, its records, and how many equal the weight over the
  square of the height of the same subject and visit, at one decimal.
- SME-97, a categorical characteristic without a value (`plant_demog._missing_value`): the
  subjects of DM without a race, with ETHNIC NOT REPORTED, without a sex, and those without
  a race that the probe `missing_characteristic_value` planted.

Then, from the code alone:

- SME-98, the rows of `reaches.REACHES_M1` that limit a claim, each with the premise its
  note names (taken with SME-34).
- SME-99, the readings of the references marked READING, by module.

SME-93, the columns kept for conformance alone, has its own command on a built kit:
`python -m specfirst.gen.conformance KIT [visible|twin]`.
"""

from __future__ import annotations

import inspect
import sys
from collections import Counter
from pathlib import Path

from specfirst.gen import design as designs
from specfirst.gen import present, reaches, study

Tables = dict[str, list[dict]]

# The modules whose readings SME-99 counts: the references of P2 (gen-2a, gen-2c).
REFERENCES = ("reference", "reference_socpt", "reference_demog", "reference_vitals")
MARK = "READING"


def _key(row: dict) -> tuple[str, float]:
    return row["USUBJID"], float(row["VISITNUM"])


def _owners(log: list[dict], which: str) -> dict[str, list[str]]:
    """Subject -> the probes that planted it in the dataset `which`."""
    found: dict[str, list[str]] = {}
    for record in log:
        if record["data"] == which:
            for subject in record.get("subjects") or ():
                found.setdefault(subject, []).append(present.part_name(record))
    return found


def _by_probe(subjects: list[str], owners: dict[str, list[str]]) -> str:
    """The probes that planted these subjects, with how many of them each planted; a subject
    two probes planted counts for both."""
    counts = Counter(probe for subject in subjects for probe in owners.get(subject, ["none"]))
    return ", ".join(f"{probe} {count}" for probe, count in sorted(counts.items())) or "none"


def timepoints(design: dict, tables: Tables) -> dict:
    """SME-94: the records of VS by time point and position."""
    positions = {point["number"]: point["position"] for point in designs.timepoints(design)}
    timed, other, wrong, second = Counter(), Counter(), 0, set()
    for row in tables.get("VS", []):
        number = row.get("VSTPTNUM")
        if number is None:
            other[row.get("VSPOS") or "none"] += 1
            continue
        number = int(number)
        timed[(number, row.get("VSTPT"), row.get("VSPOS"))] += 1
        wrong += row.get("VSPOS") != positions.get(number)
        if number > 1:
            second.add(row["USUBJID"])
    return {"timed": dict(sorted(timed.items())), "other": dict(sorted(other.items())),
            "wrong_position": wrong, "subjects_at_a_later_point": len(second)}


def unscheduled(tables: Tables, log: list[dict], which: str) -> dict:
    """SME-95: the visits without a planned day, their records and who planted them."""
    visits = [row for row in tables.get("SV", []) if row.get("VISITDY") is None]
    keys = {_key(row) for row in visits}
    misnamed = [row["VISIT"] for row in visits
                if row["VISIT"] != f"UNSCHEDULED {float(row['VISITNUM']):.1f}"]
    subjects = sorted({row["USUBJID"] for row in visits})
    return {"visits": len(visits), "subjects": subjects,
            "numbers": sorted({float(row["VISITNUM"]) for row in visits}),
            "misnamed": misnamed,
            "vs_records": sum(1 for row in tables.get("VS", []) if _key(row) in keys),
            "by_probe": _by_probe(subjects, _owners(log, which))}


def body_mass_index(design: dict, tables: Tables) -> dict:
    """SME-96: where the design collects the body mass index, and whether each record is the
    weight over the square of the height of its subject and visit, at one decimal."""
    test = next((t for t in designs.vital_signs(design) if t["testCode"] == "BMI"), None)
    by_visit: dict[tuple, dict[str, float]] = {}
    for row in tables.get("VS", []):
        if row["VSTESTCD"] in ("WEIGHT", "HEIGHT", "BMI") and row.get("VSSTRESN") is not None:
            by_visit.setdefault(_key(row), {})[row["VSTESTCD"]] = float(row["VSSTRESN"])
    records = equal = 0
    values, differ, alone = [], [], []
    for (subject, _), found in sorted(by_visit.items()):
        if "BMI" not in found:
            continue
        records += 1
        values.append(found["BMI"])
        if "WEIGHT" not in found or "HEIGHT" not in found:
            alone.append(subject)
        elif round(found["WEIGHT"] / (found["HEIGHT"] / 100.0) ** 2, 1) == found["BMI"]:
            equal += 1
        else:
            differ.append(subject)
    return {"collected_at": list(test["encounterIds"]) if test else [], "records": records,
            "equal": equal, "differ": differ, "alone": alone,
            "range": [min(values), max(values)] if values else None}


def missing_characteristic(tables: Tables, log: list[dict], which: str) -> dict:
    """SME-97: the subjects of DM without a race, with ETHNIC NOT REPORTED, without a sex."""
    rows = tables.get("DM", [])
    without = {row["USUBJID"] for row in rows if not row.get("RACE")}
    owners = _owners(log, which)
    return {"subjects": len(rows), "without_race": len(without),
            "planted_without_race": sum(1 for subject in without
                                        if "missing_characteristic_value"
                                        in owners.get(subject, [])),
            "ethnic_not_reported": sum(1 for row in rows
                                       if row.get("ETHNIC") == "NOT REPORTED"),
            "without_sex": sum(1 for row in rows if not row.get("SEX"))}


def premises() -> dict[str, dict]:
    """SME-98: entry -> the families whose row limits its claim, and the note of the row."""
    found: dict[str, dict] = {}
    for family, rows in reaches.REACHES_M1.items():
        for entry_id, row in rows.items():
            if row["when"].get("always"):
                continue
            item = found.setdefault(entry_id, {"families": [], "notes": []})
            item["families"].append(family)
            if row.get("note") and row["note"] not in item["notes"]:
                item["notes"].append(row["note"])
    return dict(sorted(found.items()))


def readings(names: tuple[str, ...] = REFERENCES) -> dict[str, int]:
    """SME-99: module -> its readings marked READING in a comment of its code."""
    import importlib

    counts = {}
    for name in names:
        source = inspect.getsource(importlib.import_module(f"specfirst.gen.{name}"))
        counts[name] = sum(1 for line in source.splitlines()
                           if line.lstrip().startswith("#") and MARK in line)
    return counts


def folder_lines(folder: Path) -> list[str]:
    design = designs.load(folder / "gold" / "design.yaml")
    log = study.read_probes(folder)
    lines = []
    for which in study.PLACES:
        tables = study.read_tables(folder, which)
        where = f"{folder.name} {which}"
        points = timepoints(design, tables)
        timed = "; ".join(f"{number} {name} {position}: {count}"
                          for (number, name, position), count in points["timed"].items())
        other = ", ".join(f"{count} {'without a position' if position == 'none' else position}"
                          for position, count in points["other"].items())
        lines.append(f"SME-94 {where}: at a time point: {timed or 'none'}; "
                     f"{points['wrong_position']} in another position than their time point's; "
                     f"{points['subjects_at_a_later_point']} subjects measured at a later time "
                     f"point; the other tests: {other or 'none'}")
        visits = unscheduled(tables, log, which)
        numbers = ", ".join(f"{n:.1f}" for n in visits["numbers"])
        lines.append(f"SME-95 {where}: {visits['visits']} unscheduled visits of "
                     f"{len(visits['subjects'])} subjects (VISITNUM {numbers or 'none'}), "
                     f"{len(visits['misnamed'])} named otherwise than UNSCHEDULED and the "
                     f"number, {visits['vs_records']} VS records; the probes that planted their "
                     f"subjects: {visits['by_probe']}")
        bmi = body_mass_index(design, tables)
        spread = f"{bmi['range'][0]} to {bmi['range'][1]}" if bmi["range"] else "none"
        owners = _owners(log, which)
        visits_of = ", ".join(bmi["collected_at"]) or "no visit"
        lines.append(f"SME-96 {where}: collected at {visits_of}; {bmi['records']} records, "
                     f"{bmi['equal']} equal to the weight over the square of the height at the "
                     f"visit, {len(bmi['differ'])} not (the probes that planted their subjects: "
                     f"{_by_probe(bmi['differ'], owners)}), {len(bmi['alone'])} without a weight "
                     f"or a height at the visit ({_by_probe(bmi['alone'], owners)}); values "
                     f"{spread} kg/m2")
        absent = missing_characteristic(tables, log, which)
        lines.append(f"SME-97 {where}: {absent['subjects']} subjects; without a race "
                     f"{absent['without_race']} ({absent['planted_without_race']} planted by "
                     f"missing_characteristic_value); ETHNIC NOT REPORTED "
                     f"{absent['ethnic_not_reported']}; without a sex {absent['without_sex']}")
    return lines


def code_lines() -> list[str]:
    lines = []
    found = premises()
    lines.append(f"SME-98: {len(found)} entries whose claim a row of REACHES_M1 limits")
    for entry_id, item in found.items():
        lines.append(f"SME-98 {entry_id} ({', '.join(item['families'])}): "
                     + " | ".join(item["notes"]))
    counts = readings()
    lines.append(f"SME-99: {sum(counts.values())} readings marked {MARK}: "
                 + ", ".join(f"{name} {count}" for name, count in counts.items()))
    return lines


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    folders = []
    if args[:1] == ["--gen-1b"]:
        if len(args) < 2:
            print("smefacts: --gen-1b needs a folder")
            return 2
        from specfirst.gen import gate
        from specfirst.paths import repo_root

        studies = Path(args[1])
        if not studies.exists():
            gate.generate_all(repo_root(), studies, gate.M1_SEEDS)
        folders = [studies / seed for seed in gate.M1_SEEDS]
        args = args[2:]
    folders += [Path(arg) for arg in args]
    for folder in folders:
        if not (folder / "gold" / "design.yaml").is_file():
            print(f"smefacts: {folder}: no gold/design.yaml, not a study or a kit")
            return 2
        for line in folder_lines(folder):
            print(line)
    for line in code_lines():
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
