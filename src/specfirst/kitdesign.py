"""The stated design of a kit (docs/decisions/ADR-030.md, decision 5; issue #42, items 1, 3
and 5): the record `design` of kit.yaml, and the check of a kit's data against it.

    design:
      model: parallel          # parallel | crossover | single_group | sequential_cohorts
      features: {...}          # every design feature of the kit's catalog (read-1b, ADR-033)
      cites:                   # where the documents state the design
        - {doc: sap, anchor: "3", quote: "..."}
      arms:                    # the planned arms, in the protocol's order
        - {code: Pbo, name: Placebo, dose: 0, unit: mg}
      periods: []              # reserved: the planned periods of a crossover

Every key is optional (a reproduction kit states none); a kit that states its arms states
its model and where the documents state the design. A design feature is what the design
section states, cited there, never derived from the records (catalog@4, `design_rule`).
`features` is read by `specfirst.kit` as before; this module reads the other keys.

`check` holds the data to the record and warns: it lists, for a person, the subjects of
what the records show and the design does not state (a subject exposed to the treatments
of two arms, a treatment after the planned period, several dose levels within one arm),
and the arms and doses of the data that are not the record's, and a planned arm without
subjects. It changes nothing: the feature stays what the design states. (A build over
catalog@4 takes the planned arms as its columns, an arm nobody entered with a count of 0:
catalog@4's tfl.columns.arms, `gen.gold.planned_columns`; a build over an earlier version
takes the arms found in the data. A planned arm with subjects in ADSL and none in an
analysis set is a warning of the build, `machine.build.planned_arm_warnings`.) A
generated kit carries no record before part catalog-4d2.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

MODELS = ("parallel", "crossover", "single_group", "sequential_cohorts")
KEYS = ("model", "features", "cites", "arms", "periods")
CITE_KEYS = ("doc", "anchor", "quote")
ARM_KEYS = ("code", "name", "dose", "unit")
# The planned arm codes of a subject who is in no arm (SDTMIG): no treatment column.
NO_ARM = ("SCRNFAIL", "NOTASSGN")
SHOWN = 10  # the subjects a finding names before "and n more"


@dataclass(frozen=True)
class Arm:
    """A planned arm: its code (ARMCD), the protocol's name, its dose and unit."""

    code: str
    name: str
    dose: float
    unit: str


@dataclass(frozen=True)
class Design:
    """The record `design` of a kit, but its features (`specfirst.kit.Kit.features`)."""

    model: str | None = None
    cites: tuple[dict, ...] = ()
    arms: tuple[Arm, ...] = ()
    periods: tuple = ()


@dataclass(frozen=True)
class Finding:
    """What the data show and the record does not state, with the subjects it concerns."""

    kind: str
    text: str
    subjects: tuple[str, ...] = field(default_factory=tuple)


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool) and value >= 0


def parse(record: dict, documents: set[str],
          features: dict[str, bool] | None) -> tuple[Design, list[str]]:
    """The design record of a kit.yaml, but its features, and why it is not one.
    `documents` are the IDs of the kit's documents; `features` those the record states."""
    problems = [f"design: '{key}' is no key of the design record ({', '.join(KEYS)})"
                for key in record if key not in KEYS]
    model = record.get("model")
    if model is not None and model not in MODELS:
        problems.append(f"design.model: '{model}' is not one of {', '.join(MODELS)}")
        model = None
    cites: list[dict] = []
    listed = record.get("cites")
    if listed is not None and (not isinstance(listed, list) or not listed):
        problems.append("design.cites: a list of the places where the documents state the "
                        "design, each {doc, anchor, quote}")
    for i, cite in enumerate(listed if isinstance(listed, list) else []):
        if not isinstance(cite, dict) or set(cite) != set(CITE_KEYS) or not all(
                _text(cite[key]) for key in CITE_KEYS):
            problems.append(f"design.cites[{i}]: needs doc, anchor and quote, each a text, "
                            "and nothing else")
        elif cite["doc"] not in documents:
            problems.append(f"design.cites[{i}]: the kit has no document '{cite['doc']}'")
        else:
            cites.append({key: cite[key] for key in CITE_KEYS})
    arms: list[Arm] = []
    planned = record.get("arms")
    if planned is not None and (not isinstance(planned, list) or not planned):
        problems.append("design.arms: a list of the planned arms, in the protocol's order, "
                        "each {code, name, dose, unit}")
    for i, arm in enumerate(planned if isinstance(planned, list) else []):
        if not isinstance(arm, dict) or set(arm) != set(ARM_KEYS) or not all(
                _text(arm[key]) for key in ("code", "name", "unit")) \
                or not _number(arm["dose"]):
            problems.append(f"design.arms[{i}]: needs code, name, dose and unit: three texts "
                            "and a dose of 0 or more, and nothing else")
        else:
            arms.append(Arm(arm["code"], arm["name"], float(arm["dose"]), arm["unit"]))
    for key in ("code", "name"):
        values = [getattr(arm, key) for arm in arms]
        problems += [f"design.arms: the {key} '{value}' twice"
                     for value in sorted({v for v in values if values.count(v) > 1})]
    periods = record.get("periods")
    if periods is not None and periods != []:
        problems.append("design.periods: reserved for the planned periods of a crossover "
                        "(ADR-030); empty until a kit states them")
    if planned is not None and (model is None or listed is None):
        problems.append("design: a kit that states its arms states its model and where the "
                        "documents state the design (cites)")
    stated = features or {}
    if model is not None and "design.crossover" in stated and \
            stated["design.crossover"] != (model == "crossover"):
        problems.append(f"design: the model {model} and the feature design.crossover "
                        f"{str(stated['design.crossover']).lower()} disagree")
    # Ascending dose cohorts are not one parallel group or a single group: one way only, so
    # sequential cohorts of one dose (by age) and an ascending-dose crossover stay design
    # records (review F9 of catalog-4d1; per recommendation, pending SME review).
    if model in ("parallel", "single_group") and \
            stated.get("design.ascending_dose_cohorts") is True:
        problems.append(f"design: the model {model} and the feature "
                        "design.ascending_dose_cohorts true disagree")
    if arms and "design.multiple_arms" in stated and \
            stated["design.multiple_arms"] != (len(arms) > 1):
        problems.append(f"design: {len(arms)} planned arm{'s' if len(arms) != 1 else ''} "
                        "and the feature design.multiple_arms "
                        f"{str(stated['design.multiple_arms']).lower()} disagree")
    if model == "single_group" and len(arms) > 1:
        problems.append(f"design: the model single_group plans one arm, and the record "
                        f"states {len(arms)}")
    return Design(model, tuple(cites), tuple(arms), ()), problems


# ---- the check of the data -----------------------------------------------------------------


def _rows(table, *columns: str) -> list[tuple]:
    present = [name for name in columns if name in table.column_names]
    if len(present) < len(columns):
        return []
    return list(zip(*(table.column(name).to_pylist() for name in columns), strict=True))


def _day(value: object) -> str:
    return str(value)[:10] if value else ""


def _later(one: str, other: str) -> bool:
    """One ISO 8601 date after another at the precision both have: an end known to the
    month holds every day of that month, so only a later month is after it."""
    shared = min(len(one), len(other))
    return shared > 0 and one[:shared] > other[:shared]


def _sorted(subjects) -> tuple[str, ...]:
    return tuple(sorted({str(subject) for subject in subjects}))


def check(design: Design, sdtm: dict, features: dict[str, bool] | None = None) -> list[Finding]:
    """What the SDTM of a kit (domain -> table: DM, EX, and SE with TA where the study has
    them) shows that its stated design does not: each a `Finding` for a person. Nothing is
    changed. The checks of a treatment of two arms and of a treatment after the planned
    period are not run for a design that states the feature design.crossover."""
    dm, ex = sdtm.get("dm"), sdtm.get("ex")
    if dm is None or ex is None:
        return []
    arm_of = {subject: code for subject, code in _rows(dm, "USUBJID", "ARMCD")
              if code and str(code).upper() not in NO_ARM}
    records = [(subject, treatment, dose) for subject, treatment, dose
               in _rows(ex, "USUBJID", "EXTRT", "EXDOSE") if subject in arm_of]
    exposed: dict[str, set[str]] = defaultdict(set)
    for subject, _, _ in records:
        exposed[arm_of[subject]].add(subject)
    found: list[Finding] = []
    planned = {arm.code: arm for arm in design.arms}
    if planned:
        outside = [subject for subject, code in arm_of.items() if code not in planned]
        if outside:
            codes = ", ".join(sorted({arm_of[subject] for subject in outside}))
            found.append(Finding("arm_not_planned", f"arm {codes} of the data is no planned "
                                 "arm of the design", _sorted(outside)))
        for arm in design.arms:
            if not any(code == arm.code for code in arm_of.values()):
                found.append(Finding("planned_arm_empty", f"planned arm {arm.code} has no "
                                     "subject in DM"))
            doses = [float(dose) for subject, _, dose in records
                     if arm_of[subject] == arm.code and dose is not None]
            if doses and max(doses) != arm.dose:
                found.append(Finding("dose", f"arm {arm.code}: the design states {arm.dose:g} "
                                     f"{arm.unit}, the highest dose of its exposure records "
                                     f"is {max(doses):g}", _sorted(exposed[arm.code])))
        units = [(subject, unit) for subject, unit in _rows(ex, "USUBJID", "EXDOSU")
                 if subject in arm_of and arm_of[subject] in planned and unit
                 and unit != planned[arm_of[subject]].unit]
        if units:
            found.append(Finding("unit", "exposure records in another unit than their arm's",
                                 _sorted(subject for subject, _ in units)))
    crossover = bool((features or {}).get("design.crossover"))
    if not crossover:
        found += _two_arms(arm_of, records, exposed) + _after_period(sdtm, arm_of)
    levels: dict[str, set[float]] = defaultdict(set)
    for subject, _, dose in records:
        if dose is not None:
            levels[subject].add(float(dose))
    for code in sorted(exposed):
        several = [subject for subject in exposed[code] if len(levels[subject]) > 1]
        if several:
            doses = sorted({dose for subject in several for dose in levels[subject]})
            found.append(Finding("dose_levels", f"arm {code}: several dose levels within one "
                                 f"subject's exposure ({', '.join(f'{d:g}' for d in doses)})",
                                 _sorted(several)))
    return found


def _two_arms(arm_of: dict, records: list[tuple], exposed: dict) -> list[Finding]:
    """A subject exposed to a treatment of another arm that is not one of their own arm's:
    an arm's treatments are those that most of its exposed subjects take."""
    took: dict[str, set[str]] = defaultdict(set)
    for subject, treatment, _ in records:
        took[subject].add(treatment)
    own = {code: {treatment for treatment in {t for s in subjects for t in took[s]}
                  if 2 * sum(treatment in took[s] for s in subjects) > len(subjects)}
           for code, subjects in exposed.items()}
    crossed = [subject for subject, treatments in took.items()
               if any(treatment not in own[arm_of[subject]] and any(
                   treatment in own[other] for other in own if other != arm_of[subject])
                   for treatment in treatments)]
    return [Finding("two_arms", "subjects exposed to the treatments of two arms",
                    _sorted(crossed))] if crossed else []


def _after_period(sdtm: dict, arm_of: dict) -> list[Finding]:
    """An exposure record that starts after the subject's last element of an epoch of
    treatment ends: the elements from SE, their epoch from TA by arm and element."""
    se, ta = sdtm.get("se"), sdtm.get("ta")
    if se is None or ta is None:
        return []
    treatment = {(code, element) for code, element, epoch in _rows(ta, "ARMCD", "ETCD", "EPOCH")
                 if str(epoch or "").upper() == "TREATMENT"}
    ends: dict[str, list[str]] = defaultdict(list)
    for subject, element, end in _rows(se, "USUBJID", "ETCD", "SEENDTC"):
        if (arm_of.get(subject), element) in treatment and _day(end):
            ends[subject].append(_day(end))
    late = [subject for subject, start in _rows(sdtm["ex"], "USUBJID", "EXSTDTC")
            if subject in ends and all(_later(_day(start), end) for end in ends[subject])]
    return [Finding("after_period", "exposure that starts after the planned period of "
                    "treatment ends (SE, TA)", _sorted(late))] if late else []


def lines(findings: list[Finding]) -> list[str]:
    """The findings as a person reads them, each with its subjects."""
    said = []
    for finding in findings:
        text = f"design check (warns, changes nothing): {finding.text}"
        if finding.subjects:
            shown = ", ".join(finding.subjects[:SHOWN])
            more = len(finding.subjects) - SHOWN
            text += (f": {len(finding.subjects)} subjects: {shown}"
                     + (f" and {more} more" if more > 0 else ""))
        said.append(text)
    return said


# ---- a kit's record, held to its documents and its data -------------------------------------


def run(root, kit_id: str, out=print) -> bool:
    """The gate check of a kit's stated design: the record is read (`specfirst.kit`
    refuses one that is not a design record), it states its planned arms, each citation's
    quote stands in its document as a script reads it (`machine.decisions.Quotes`: a PDF
    by poppler's pdftotext), and the findings of `check` on the kit's SDTM are printed.
    The findings warn and never fail the check. The kit is assembled from the fetch cache
    at its pinned hashes (`kit.assemble`), which the cache does not change."""
    import pyarrow.parquet as pq

    from specfirst import kit as kits
    from specfirst.machine import decisions

    kit = kits.load_kit(root, kit_id)
    design = kit.design
    if design is None or not design.arms:
        out(f"design {kit_id}: kit.yaml states no planned arms (design.arms)")
        return False
    folder = kits.assembled_dir(root, kit_id)
    problems = kits.assemble(root, kit, folder)
    for problem in problems:
        out(f"design {kit_id}: assemble: {problem}")
    if problems:
        return False
    quotes = decisions.Quotes({doc.id: folder / doc.file for doc in kit.documents})
    missing = [cite for cite in design.cites if not quotes.found(cite["doc"], cite["quote"])]
    for cite in missing:
        out(f"design {kit_id}: the quote of {cite['doc']}#{cite['anchor']} is not in the "
            f"document: {cite['quote']!r}")
    sdtm = {path.stem: pq.read_table(path)
            for path in sorted((folder / kit.sdtm).glob("*.parquet"))}
    findings = check(design, sdtm, kit.features)
    for line in lines(findings):
        out(f"design {kit_id}: {line}")
    out(f"design {kit_id}: model {design.model}, {len(design.arms)} planned arms "
        f"({', '.join(arm.code for arm in design.arms)}), "
        f"{len(design.cites) - len(missing)} of {len(design.cites)} citations found in "
        f"their documents; {len(findings)} findings of the data (they warn)")
    return not missing
