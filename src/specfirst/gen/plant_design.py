"""What the records of a parallel study show and its design does not state: two subjects
who switch after the planned treatment, and a titrated arm (ADR-030, decision 7; catalog-4d,
part 4d2).

catalog@4 defines design.crossover strictly: "The protocol assigns each subject a sequence
of two or more treatments in planned periods. A titration within one arm, a rescue
treatment and a switch after the planned treatment period are not periods" (ADR-029,
decision 7). A feature is what the design states, never derived from the records. So a
generated study over catalog@4 holds records that look like periods and are not:

- two randomized subjects of the placebo arm (else of an arm whose treatment is another's)
  who, two days after their last planned dose, take the treatment of the titrated arm for up
  to a week, ending at least a day before the end of their participation, so that a design
  whose follow-up visit comes 7 days after the last dose has them too (one more exposure
  record; their last dose and DM.RFXENDTC move with it, as SDTMIG v3.4 defines RFXENDTC:
  the last exposure to study treatment);
- the titrated arm, the active arm of the highest dose: the first exposure record of each
  of its randomized subjects who took several records holds half the dose.

The consistency check of the stated design (`kitdesign.check`) must list them for a person
(`unlisted` holds that, for the kit writer), and no decision takes them as periods: the
treatment columns stay those of the planned arms, and a switcher's first exposure record is
its own arm's treatment. The plant changes base subjects before the probes are planted, so
every recipe counts with it. A study over catalog@3 or earlier has none: its bytes stay.

Per recommendation, pending SME review (the dose of a titration step and the length of a
switch are the generator's choice).
"""

from __future__ import annotations

import dataclasses

from specfirst.gen import design as designs
from specfirst.gen import sdtm
from specfirst.gen.rng import Stream
from specfirst.gen.subjects import DAY, Context, Dose, Subject

SWITCHERS = 2
SWITCH_AFTER = 2 * DAY    # the switch starts two days after the last planned dose
SWITCH_DAYS = 6           # and lasts up to a week: start + 6 days,
SWITCH_LEAST = 1 * DAY    # at least two days: start + 1 day,
SWITCH_ROOM = 1 * DAY     # and ends a day before the end of the study at the latest
TITRATION_SHARE = 0.5     # the first record of a titrated subject: half the arm's dose
KINDS = ("switch_after_treatment", "titrated_arm")


def applies(design: dict, version: int) -> bool:
    """Whether a study plants them: a parallel study of two arms or more over catalog@4."""
    return (version >= 4 and str(design["studyDesign"]["model"]).upper() == "PARALLEL"
            and len(designs.arms(design)) >= 2)


def _on_plan(subject: Subject, treatment: tuple[str, float], least: int = 2) -> bool:
    """A randomized subject alive at the end, dosed as planned in `least` records or more."""
    return (subject.state == "randomized" and subject.planned_arm is not None
            and subject.actual_arm == subject.planned_arm and subject.death is None
            and subject.last_dose is not None and len(subject.doses) >= least
            and all((dose.treatment, float(dose.dose)) == treatment and dose.end is not None
                    for dose in subject.doses))


def _halves(dose: Dose) -> tuple[Dose, Dose] | None:
    """The one record of a subject dosed in one record, split at its middle day: None when
    it lasts under two days."""
    days = (dose.end - dose.start) // DAY
    if days < 1:
        return None
    middle = dose.start + (days // 2) * DAY
    return (dataclasses.replace(dose, end=middle, end_text=None),
            dataclasses.replace(dose, start=middle + DAY, start_time=None, start_text=None))


def _arms(design: dict) -> tuple[str | None, str | None]:
    """The titrated arm (the active arm of the highest dose, the later one on a tie) and the
    arm whose subjects switch to its treatment (placebo first, else the first arm in the
    protocol's order whose treatment is another's)."""
    arms = designs.arms(design)
    active = [arm for arm in arms if float(arm["dose"]) > 0]
    if not active:
        return None, None
    titrated = max(active, key=lambda arm: (float(arm["dose"]), arms.index(arm)))
    name = sdtm.treatment_name(design, titrated["studyInterventionId"])
    others = [arm for arm in arms
              if sdtm.treatment_name(design, arm["studyInterventionId"]) != name]
    source = next((arm for arm in others if designs.is_placebo(design, arm["name"])),
                  others[0] if others else None)
    return titrated["name"], source["name"] if source else None


def plant(ctx: Context, people: list[Subject], rng: Stream) -> dict[str, list[str]]:
    """Change base subjects in place; returns the keys changed, by kind."""
    design = ctx.design
    titrated, source = _arms(design)
    found: dict[str, list[str]] = {kind: [] for kind in KINDS}
    if titrated is None:
        return found
    target = ctx.treatment_of(titrated)
    if source is not None:
        own = ctx.treatment_of(source)

        def room(least: int) -> list[Subject]:
            return [s for s in people if s.planned_arm == source and _on_plan(s, own, least)
                    and s.end_of_study is not None and s.last_dose + SWITCH_AFTER
                    + SWITCH_LEAST + SWITCH_ROOM <= s.end_of_study]

        # Subjects dosed in two records or more with room for the switch; where there is
        # none (a design that gives every subject one record, two treatment visits),
        # subjects dosed in one (catalog-4d, part 4d2: two kits of gen-2a's seed planted
        # none before). A study where the first rule finds a subject keeps its bytes. The
        # visible data and the twin are planted apart, so they may take different rules.
        eligible = room(2) or room(1)
        for subject in sorted(rng.child("switch").sample(eligible,
                                                         min(SWITCHERS, len(eligible))),
                              key=lambda s: s.key):
            start = subject.last_dose + SWITCH_AFTER
            end = min(start + SWITCH_DAYS * DAY, subject.end_of_study - SWITCH_ROOM)
            subject.doses.append(Dose(treatment=target[0], dose=target[1], start=start,
                                      end=end))
            subject.last_dose = end
            found["switch_after_treatment"].append(subject.key)
    for subject in people:
        if subject.planned_arm == titrated and _on_plan(subject, target):
            first = min(subject.doses, key=lambda dose: dose.start)
            index = subject.doses.index(first)
            subject.doses[index] = dataclasses.replace(first, dose=target[1] * TITRATION_SHARE)
            found["titrated_arm"].append(subject.key)
    if not found["titrated_arm"]:
        # No subject of the arm dosed as planned in two records: its subjects dosed in one
        # record have it split at its middle day, the first half at the titration's share
        # of the dose, the second from the next day.
        for subject in people:
            if (subject.planned_arm == titrated and _on_plan(subject, target, 1)
                    and len(subject.doses) == 1 and _halves(subject.doses[0])):
                first, second = _halves(subject.doses[0])
                subject.doses[:] = [dataclasses.replace(first, dose=target[1] * TITRATION_SHARE),
                                    second]
                found["titrated_arm"].append(subject.key)
    return found


# ---- reading them back ----------------------------------------------------------------------


def planted(design: dict, tables: dict[str, list[dict]]) -> dict[str, list[str]]:
    """The planted subjects, read from the SDTM as rows (domain -> rows): a subject of a
    planned arm whose first exposure record is its own arm's treatment and a later one
    another arm's (a switch); a subject with two doses above zero or more (a titration)."""
    arms = {arm["name"]: sdtm.treatment_name(design, arm["studyInterventionId"])
            for arm in designs.arms(design)}
    arm_of = {row["USUBJID"]: row["ARMCD"] for row in tables.get("DM", [])
              if row.get("ARMCD") in arms}
    records: dict[str, list[dict]] = {}
    for row in tables.get("EX", []):
        if row["USUBJID"] in arm_of:
            records.setdefault(row["USUBJID"], []).append(row)
    found: dict[str, list[str]] = {kind: [] for kind in KINDS}
    for subject, rows in sorted(records.items()):
        rows = sorted(rows, key=lambda row: (str(row.get("EXSTDTC") or ""), row["EXSEQ"]))
        own = arms[arm_of[subject]]
        if rows[0]["EXTRT"] == own and any(row["EXTRT"] != own and row["EXTRT"] in
                                           arms.values() for row in rows[1:]):
            found["switch_after_treatment"].append(subject)
        if len({float(row["EXDOSE"]) for row in rows
                if row.get("EXDOSE") is not None and float(row["EXDOSE"]) > 0}) > 1:
            found["titrated_arm"].append(subject)
    return found


def as_arrow(tables: dict[str, list[dict]]) -> dict:
    """The domains `kitdesign.check` reads (dm, ex, se, ta), as Arrow tables."""
    import pyarrow as pa

    return {name.lower(): pa.Table.from_pylist(tables[name])
            for name in ("DM", "EX", "SE", "TA") if tables.get(name)}


# What each kind of plant must be listed as by the consistency check (`kitdesign.Finding`).
LISTED_AS = {"switch_after_treatment": "two_arms", "titrated_arm": "dose_levels"}
_NONE = {"switch_after_treatment": "no subject switches after the planned treatment",
         "titrated_arm": "no arm is titrated"}


def unlisted(found: dict[str, list[str]], findings: list) -> list[str]:
    """Why the consistency check does not list the plant: a kind with no subject, or a
    planted subject its finding does not name. Empty when it lists them all."""
    by_kind: dict[str, set[str]] = {}
    for finding in findings:
        by_kind.setdefault(finding.kind, set()).update(finding.subjects)
    problems = []
    for kind in KINDS:
        if not found.get(kind):
            problems.append(_NONE[kind])
            continue
        problems += [f"the consistency check does not list {subject}, planted as {kind}"
                     for subject in found[kind] if subject not in by_kind.get(LISTED_AS[kind],
                                                                              set())]
    return problems
