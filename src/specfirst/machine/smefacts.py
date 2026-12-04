"""The facts of the pilot's data that the SME points of issue #31 ask for (std-2a, ADR-025).

docs/state/sme-review.md leaves "Numbers" open where the documents do not say whether an
option gives other values on the pilot. The owner's answer of 2026-12-04 to question 2 keeps
the gold as built and asks for evidence per record. Where an option is an alternative of the
catalog, the check by result swaps it in (`specfirst check cdiscpilot01 --by-result
--others`). Where it is not, the facts are counted here, from the kit's SDTM and the
reference build of its ADaM (Pilot 7's specifications), so that the report can show the
command and its output (rule R8):

    python -m specfirst.machine.smefacts

- SME-01: the treatment start date by the Define-XML (SV.SVSTDTC at VISITNUM 3) against the
  build's (the earliest exposure start), and the AE flags the difference would move.
- SME-02: the partial AE start dates, by form.
- SME-03: the AEs that start before the first dose, the only ones the SAP's worsening and
  recurrence could add.
- SME-04: baseline height and weight by the SAP's visits against the build's rule.
- SME-18: the partial exposure dates.
- SME-19: the causality of the treatment-emergent AEs of the safety population.
"""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path

import pyarrow.parquet as pq

from specfirst import kit as kits
from specfirst.paths import repo_root

KIT = "cdiscpilot01"
_FULL = re.compile(r"^\d{4}-\d{2}-\d{2}")


def _day(text: str | None) -> date | None:
    return date.fromisoformat(text[:10]) if text and _FULL.match(text) else None


def _form(text: str | None) -> str:
    if not text:
        return "missing"
    if _FULL.match(text):
        return "complete"
    if re.match(r"^\d{4}-\d{2}$", text):
        return "year and month"
    if re.match(r"^\d{4}$", text):
        return "year"
    return "other"


def facts(sdtm: dict[str, list[dict]], adam: dict[str, list[dict]]) -> list[str]:
    """The lines of the facts, from the SDTM and the reference ADaM, as rows."""
    lines: list[str] = []
    adsl = {row["USUBJID"]: row for row in adam["ADSL"]}

    # SME-01
    sv3: dict[str, date | None] = {}
    for row in sorted(sdtm["sv"], key=lambda r: (r["USUBJID"], r["VISITNUM"] or 0)):
        if row["VISITNUM"] == 3 and row["USUBJID"] not in sv3:
            sv3[row["USUBJID"]] = _day(row["SVSTDTC"])
    dosed = [s for s, row in adsl.items() if row["TRTSDT"] is not None]
    differ = sorted(s for s in dosed if sv3.get(s) != adsl[s]["TRTSDT"])
    earlier = sum(1 for s in differ if sv3.get(s) and sv3[s] < adsl[s]["TRTSDT"])
    lines.append(f"SME-01: {len(dosed)} subjects of ADSL have TRTSDT (the earliest exposure "
                 f"start); SV.SVSTDTC at VISITNUM 3 differs for {len(differ)} "
                 f"({earlier} earlier, {sum(1 for s in differ if s not in sv3 or sv3[s] is None)}"
                 f" without it, the rest later): {', '.join(differ[:6])}")
    moved = []
    for row in adam["ADAE"]:
        start, subject = row["ASTDT"], row["USUBJID"]
        if subject not in adsl or start is None:
            continue
        by_a = row["TRTEMFL"] == "Y"
        other = sv3.get(subject)
        by_b = other is not None and start >= other
        if by_a != by_b:
            moved.append(subject)
    lines.append(f"SME-01: with the date of visit 3 as TRTSDT, the flag of treatment "
                 f"emergence (start on or after it) moves for {len(moved)} AE records of "
                 f"{len(set(moved))} subjects")

    # SME-02
    forms = Counter(_form(row["AESTDTC"]) for row in sdtm["ae"])
    lines.append("SME-02: AE.AESTDTC by form: "
                 + ", ".join(f"{count} {name}" for name, count in sorted(forms.items())))
    imputed = [row for row in adam["ADAE"] if row["ASTDTF"] not in (None, "")]
    lines.append(f"SME-02: ADAE records with an imputed start (ASTDTF): {len(imputed)}, of "
                 f"which treatment-emergent: {sum(1 for r in imputed if r['TRTEMFL'] == 'Y')}")

    # SME-03
    before = [row for row in adam["ADAE"] if row["ASTDT"] is not None
              and row["TRTSDT"] is not None and row["ASTDT"] < row["TRTSDT"]]
    lines.append(f"SME-03: AE records that start before the first dose (ASTDT < TRTSDT): "
                 f"{len(before)} of {len(set(r['USUBJID'] for r in before))} subjects; "
                 "only these could the SAP's worsening or recurrence make treatment-emergent")

    # SME-04
    vs = sorted(sdtm["vs"], key=lambda r: (r["USUBJID"], r["VISITNUM"] or 0, r["VSSEQ"]))

    def first(test: str, keep) -> dict[str, float | None]:
        found: dict[str, float | None] = {}
        for row in vs:
            if row["VSTESTCD"] == test and keep(row) and row["USUBJID"] not in found:
                found[row["USUBJID"]] = row["VSSTRESN"]
        return found

    height_a = first("HEIGHT", lambda r: True)
    height_b = first("HEIGHT", lambda r: r["VISITNUM"] == 1)
    weight_a = first("WEIGHT", lambda r: r["VSBLFL"] == "Y")
    weight_b = first("WEIGHT", lambda r: r["VISITNUM"] == 3)
    for name, a, b in (("height", height_a, height_b), ("weight", weight_a, weight_b)):
        changed = sorted(s for s in adsl if a.get(s) != b.get(s))
        lines.append(f"SME-04: baseline {name} by the SAP's visit against the build's rule: "
                     f"{len(changed)} of {len(adsl)} subjects differ"
                     + (f": {', '.join(changed[:6])}" if changed else ""))

    # SME-18
    for column in ("EXSTDTC", "EXENDTC"):
        forms = Counter(_form(row[column]) for row in sdtm["ex"])
        lines.append(f"SME-18: EX.{column} by form: "
                     + ", ".join(f"{count} {name}" for name, count in sorted(forms.items())))

    # SME-19
    teae = [row for row in adam["ADAE"] if row["TRTEMFL"] == "Y" and row["SAFFL"] == "Y"]
    by_value: dict[str, set[str]] = {}
    for row in teae:
        by_value.setdefault(row["AEREL"] or "(missing)", set()).add(row["USUBJID"])
    records = Counter(row["AEREL"] or "(missing)" for row in teae)
    lines.append("SME-19: treatment-emergent AEs of the safety population by AE.AEREL: "
                 + ", ".join(f"{value} {records[value]} records of {len(by_value[value])} "
                             "subjects" for value in sorted(by_value)))
    return lines


def main(argv: list[str] | None = None) -> int:
    from specfirst.machine import runner

    root = repo_root()
    kit = kits.load_kit(root, KIT)
    work = Path(tempfile.mkdtemp(prefix="specfirst-smefacts-"))
    try:
        problems = kits.assemble(root, kit, work)
        if problems:
            print("smefacts: the kit cannot be assembled: " + "; ".join(problems[:3]))
            return 1
        plans = runner.run_project(work, kit.project, kit.sdtm)
        adam = {plan.name: plan.table.to_pylist() for plan in plans}
        sdtm = {name: pq.read_table(work / kit.sdtm / f"{name}.parquet").to_pylist()
                for name in ("sv", "ae", "vs", "ex")}
        for line in facts(sdtm, adam):
            print(line)
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
