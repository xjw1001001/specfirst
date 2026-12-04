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
- SME-04: baseline height and weight by the SAP's visits against the build's ADSL.
- SME-18: the partial exposure dates.
- SME-19: the causality of the treatment-emergent AEs of the safety population.
- The records std-2a added (ADR-025), by ID: the treatment end date against the Define-XML's
  rule; the events without a start date; the efficacy population against its statement;
  BMIBL against its rounding; the baseline, the analysis visits and the end-of-treatment
  records of ADVS.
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

    # By the SAP's visits (height at visit 1, weight at visit 3) against the build's own
    # ADSL.HEIGHTBL and WEIGHTBL.
    height_b = first("HEIGHT", lambda r: r["VISITNUM"] == 1)
    weight_b = first("WEIGHT", lambda r: r["VISITNUM"] == 3)
    for name, column, b in (("height", "HEIGHTBL", height_b), ("weight", "WEIGHTBL", weight_b)):
        changed = sorted(s for s in adsl if not _same(adsl[s][column], _round1(b.get(s))))
        lines.append(f"SME-04: baseline {name} by the SAP's visit, rounded to one decimal as "
                     f"ADSL stores it, against ADSL.{column}: {len(changed)} of {len(adsl)} "
                     "subjects differ" + (f": {', '.join(changed[:6])}" if changed else ""))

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
    lines += _new_records(sdtm, adam, adsl)
    return lines


def _same(a: float | None, b: float | None) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= 1e-10


def _round1(value: float | None) -> float | None:
    """One decimal, half away from zero (Pilot 7's `round_half_away_from_zero`)."""
    if value is None:
        return None
    shifted = abs(value) * 10 + 0.5 + 1e-9
    return (1 if value >= 0 else -1) * float(int(shifted)) / 10


def _new_records(sdtm: dict[str, list[dict]], adam: dict[str, list[dict]],
                 adsl: dict[str, dict]) -> list[str]:
    """The facts of the records std-2a added (ADR-025, decisions 6 and 7), by record ID."""
    lines: list[str] = []

    # custom:trt-end-last-record: the Define-XML's rule against the build, and the catalog's
    # fallback (the latest end date of any record) against Pilot 7's (the last record's).
    by_subject: dict[str, list[dict]] = {}
    for row in sorted(sdtm["ex"], key=lambda r: (r["USUBJID"], r["EXSEQ"])):
        by_subject.setdefault(row["USUBJID"], []).append(row)
    disposition: dict[str, dict] = {}
    for row in sorted(sdtm["ds"], key=lambda r: (r["USUBJID"], r["DSSTDTC"] or "")):
        if row["DSCAT"] == "DISPOSITION EVENT" and row["USUBJID"] not in disposition:
            disposition[row["USUBJID"]] = row
    open_last = sorted(s for s, rows in by_subject.items() if not _day(rows[-1]["EXENDTC"]))
    differ = []
    for subject, rows in by_subject.items():
        end = _day(rows[-1]["EXENDTC"])
        event = disposition.get(subject)
        if end is None and event and (event["VISITNUM"] or 0) > 3 \
                and event["DSDECOD"] != "COMPLETED":
            end = _day(event["DSSTDTC"])
        if subject in adsl and end != adsl[subject]["TRTEDT"]:
            differ.append(subject)
    earlier = sum(1 for s in open_last if any(_day(r["EXENDTC"]) for r in by_subject[s][:-1]))
    visits = sorted({disposition[s]["VISITNUM"] for s in open_last if s in disposition})
    decodes = sorted({disposition[s]["DSDECOD"] for s in open_last if s in disposition})
    lines.append(f"trt-end-last-record: the last exposure record has no end date for "
                 f"{len(open_last)} subjects; their first disposition event is at VISITNUM "
                 f"{', '.join(str(v) for v in visits)} ({', '.join(decodes)}); {earlier} of "
                 "them have an earlier record with an end date")
    lines.append(f"trt-end-last-record: TRTEDT by the Define-XML's rule (the last record's "
                 f"end date; else, for a subject who discontinued after visit 3, the date of "
                 f"discontinuation) against ADSL.TRTEDT: {len(differ)} of {len(adsl)} "
                 "subjects differ")

    # custom:teae-no-start-date
    without = [row for row in adam["ADAE"] if row["ASTDT"] is None]
    dosed = [row for row in without if row["TRTSDT"] is not None]
    started = {(row["USUBJID"], row["AESEQ"]): row["AESTDTC"] for row in sdtm["ae"]}
    years = Counter()
    for row in dosed:
        text = started.get((row["USUBJID"], row["AESEQ"])) or ""
        year = int(text[:4]) if text[:4].isdigit() else None
        years["no year" if year is None else "before" if year < row["TRTSDT"].year
              else "the same" if year == row["TRTSDT"].year else "after"] += 1
    flags = Counter(row["TRTEMFL"] for row in without)
    lines.append(f"teae-no-start-date: ADAE records without ASTDT: {len(without)}, "
                 f"{len(dosed)} with TRTSDT; TRTEMFL "
                 + ", ".join(f"{value} {count}" for value, count in sorted(flags.items()))
                 + "; the start year against the treatment start year: "
                 + ", ".join(f"{name} {count}" for name, count in sorted(years.items())))

    # custom:pop-efficacy-scales
    scales = {"ALZHEIMER'S DISEASE ASSESSMENT SCALE": set(),
              "CLINICIAN'S INTERVIEW-BASED IMPRESSION OF CHANGE (CIBIC+)": set()}
    for row in sdtm["qs"]:
        if row["QSCAT"] in scales and (row["VISITNUM"] or 0) > 3:
            scales[row["QSCAT"]].add(row["USUBJID"])
    both = set.intersection(*scales.values())
    stated = {s for s, row in adsl.items() if row["SAFFL"] == "Y" and s in both}
    built = {s for s, row in adsl.items() if row["EFFFL"] == "Y"}
    lines.append(f"pop-efficacy-scales: EFFFL Y {len(built)}; by the statement (safety "
                 f"population, ADAS-Cog and CIBIC+ after visit 3) {len(stated)}; "
                 f"{len(built ^ stated)} subjects differ; SAFFL Y "
                 f"{sum(1 for row in adsl.values() if row['SAFFL'] == 'Y')} of {len(adsl)}")

    # custom:demog-bmi-rounded
    away = even = ties = 0
    for row in adsl.values():
        if row["WEIGHTBL"] is None or not row["HEIGHTBL"]:
            continue
        raw = row["WEIGHTBL"] / (row["HEIGHTBL"] / 100) ** 2
        up = _round1(raw)
        if abs(raw * 10 - int(raw * 10) - 0.5) < 1e-9:
            ties += 1
        away += _same(row["BMIBL"], up)
        even += _same(row["BMIBL"], round(raw, 1))
    with_both = sum(1 for r in adsl.values() if r["WEIGHTBL"] is not None and r["HEIGHTBL"])
    lines.append(f"demog-bmi-rounded: BMIBL equals WEIGHTBL / (HEIGHTBL / 100)^2 rounded to one "
                 f"decimal, half away from zero, for {away} of {with_both} subjects (half to "
                 f"even: {even}); values on a half: {ties}")

    # custom:advs-baseline-visit, custom:advs-nominal-visits, custom:advs-eot-last-visit
    advs = adam["ADVS"]
    key = ("USUBJID", "VSTESTCD", "VSTPT")
    flagged = {tuple(r[k] for k in key) for r in sdtm["vs"] if r["VSBLFL"] == "Y"}
    at_visit = {tuple(r[k] for k in key) for r in sdtm["vs"] if r["VISIT"] == "BASELINE"}
    ablfl = [r for r in advs if r["ABLFL"] == "Y"]
    lines.append(f"advs-baseline-visit: VS records with VSBLFL Y {len(flagged)}, at the visit "
                 f"BASELINE {len(at_visit)}, the same keys (USUBJID, VSTESTCD, VSTPT): "
                 f"{'yes' if flagged == at_visit else 'no'}; ADVS ABLFL Y {len(ablfl)}, at "
                 f"BASELINE {sum(1 for r in ablfl if r['VISIT'] == 'BASELINE')}")
    mapped: dict[tuple, int] = Counter(
        (r["VISITNUM"], r["VISIT"], r["AVISIT"] or "", r["AVISITN"]) for r in advs
        if r["AVISITN"] != 99)
    lines.append("advs-nominal-visits: collected VISIT (VISITNUM) -> AVISIT (AVISITN): "
                 + "; ".join(f"{visit} ({number:g}) -> {name or '(none)'} "
                             f"({'' if avisitn is None else f'{avisitn:g}'}) {count}"
                             for (number, visit, name, avisitn), count in sorted(
                                 mapped.items(), key=lambda item: item[0][0] or 0)))
    eot = [r for r in advs if r["AVISITN"] == 99]
    lines.append(f"advs-eot-last-visit: End of Treatment records {len(eot)}; by the visit they "
                 "repeat: " + ", ".join(f"{visit} {count}" for visit, count in sorted(
                     Counter(r["VISIT"] for r in eot).items())))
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
                for name in ("sv", "ae", "vs", "ex", "ds", "qs")}
        for line in facts(sdtm, adam):
            print(line)
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
