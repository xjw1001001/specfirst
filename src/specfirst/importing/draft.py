"""The draft design of an imported study (ADR-052, decision 4): `design/draft.yaml`.

A design feature is what the design section of a document states, never what the records
show (catalog@4, `design_rule`). The SDTM therefore gives proposals, each with where it was
found, for a person to hold against the documents:

    basis `trial design`   TA, TS, TV: what the sponsor declared about the design
    basis `records`        DM, EX, AE, SV, VS: only what was found. A record can suggest
                           that something was planned, never that it was not

What the SDTM cannot give has no value and is open; nothing is guessed. When two datasets
disagree, the trial design keeps the value and the item is open. Every item is `proposed`.

The file is part of the kit and holds values of the study. No reader gets it, and no
message of a command shows them (`kinds` gives the open points without a value).

The dose of an arm (SME-146 to SME-148: recommended, pending SME review): of each subject
treated as planned the highest EXDOSE, as recorded per administration, and of those the
most common in the arm. The arms are proposed in ascending dose.
"""

from __future__ import annotations

from collections import Counter, defaultdict

from specfirst import kitdesign

FORMAT = 1
FILE = "design/draft.yaml"
TRIAL, RECORDS, NONE = "trial design", "records", "none"
FOUND_ONLY = "found in the records only: hold it against what a document states"
# TS.TSVAL of INTMODEL (CDISC controlled terminology, codelist C99076) -> the model of a
# kit's design. FACTORIAL and SEQUENTIAL have none: SEQUENTIAL does not say cohorts.
MODELS = {"PARALLEL": "parallel", "CROSS-OVER": "crossover", "CROSSOVER": "crossover",
          "SINGLE GROUP": "single_group"}
YES_NO = {"Y": True, "N": False}


def rows(data, *names: str) -> list[tuple]:
    """The rows of some columns; a column the dataset lacks reads as missing."""
    if data is None:
        return []
    columns = [data.column(name).to_pylist() if name in data.column_names
               else [None] * data.num_rows for name in names]
    return list(zip(*columns, strict=True))


def _said(value: object) -> str:
    return str(value or "").strip()


class _Item:
    def __init__(self, name: str, value: object = None, source: object = "",
                 basis: object = NONE, note: str = ""):
        self.name, self.value, self.source = name, value, source
        self.basis, self.note = basis, note
        self.points: list[dict] = []

    def open(self, kind: str, text: str) -> None:
        self.points.append({"kind": kind, "text": text})

    def record(self) -> dict:
        return {"id": self.name, "value": self.value, "source": self.source or "no dataset",
                "basis": self.basis, "state": "proposed",
                **({"note": self.note} if self.note else {}), "open": self.points}


def of(sdtm: dict, features: list[str]) -> dict:
    """The draft of a study: `sdtm`, domain -> Arrow table; `features`, those of the
    catalog of the kit."""
    parameters: dict[str, list[str]] = defaultdict(list)
    for code, value in rows(sdtm.get("ts"), "TSPARMCD", "TSVAL"):
        if _said(value):
            parameters[_said(code).upper()].append(_said(value))
    arms = _arms(sdtm, parameters)
    model = _model(sdtm, parameters)
    items = [model, arms]
    for name in features:
        items.append(_feature(name, sdtm, parameters, arms, model))
    return {"draft": FORMAT, "state": "proposed", "items": [item.record() for item in items],
            "findings": _findings(sdtm, arms.value)}


def kinds(draft: dict) -> list[tuple[str, tuple[str, ...]]]:
    """Every item with an open point: its ID and the kinds, which hold no value."""
    return [(item["id"], tuple(dict.fromkeys(point["kind"] for point in item["open"])))
            for item in draft["items"] if item["open"]]


# ---- the model and the features ------------------------------------------------------------


def _one(parameters: dict, sdtm: dict, code: str, item: _Item, values: dict) -> None:
    """An item from one trial summary parameter."""
    item.source = f"TS.TSVAL where TSPARMCD = {code}"
    said = sorted(set(parameters.get(code, [])))
    if "ts" not in sdtm:
        item.open("no_ts", "the study has no TS")
    elif not said:
        item.open("ts_silent", f"TS has no {code}")
    elif len(said) > 1 or said[0].upper() not in values:
        item.basis = TRIAL
        item.open("ts_other", f"TS says {', '.join(said)}, which this command does not read")
    else:
        item.basis, item.value = TRIAL, values[said[0].upper()]


def _model(sdtm: dict, parameters: dict) -> _Item:
    item = _Item("design.model")
    _one(parameters, sdtm, "INTMODEL", item, MODELS)
    return item


def _recorded(name: str, sdtm: dict, domain: str, what: str, found: bool) -> _Item:
    """A feature that a record can suggest and none can deny."""
    item = _Item(name, None, what, RECORDS, FOUND_ONLY)
    if domain not in sdtm:
        item.open(f"no_{domain}", f"the study has no {domain.upper()}")
    elif found:
        item.value = True
    else:
        item.open("not_in_records", "no record shows it, which does not say that it was not "
                  "planned")
    return item


def _feature(name: str, sdtm: dict, parameters: dict, arms: _Item, model: _Item) -> _Item:
    short = name.removeprefix("design.")
    if short == "always":
        return _Item(name, True, "true for every study", "definition")
    if short == "randomized":
        item = _Item(name)
        _one(parameters, sdtm, "RANDOM", item, YES_NO)
        return item
    if short == "multiple_arms":
        item = _Item(name, None, "the number of arms in TA", TRIAL)
        if "ta" not in sdtm:
            item.open("no_ta", "the study has no TA")
        elif arms.value:
            item.value = len(arms.value) > 1
        return item
    if short == "crossover":
        item = _Item(name, None, model.source, model.basis)
        if model.value is None:
            item.open("no_model", "the model of the design is open, and the records never "
                      "decide this")
        else:
            item.value = model.value == "crossover"
        return item
    if short == "fixed_visits":
        item = _Item(name, None, "TV.VISITNUM", TRIAL)
        if sdtm.get("tv") is None or not sdtm["tv"].num_rows:
            item.open("no_tv", "the study has no planned visits in TV")
        else:
            item.value = True
        return item
    for feature, domain in (("has_exposure", "ex"), ("collects_adverse_events", "ae"),
                            ("collects_vital_signs", "vs")):
        if short == feature:
            data = sdtm.get(domain)
            return _recorded(name, sdtm, domain, f"{domain.upper()} has records",
                             bool(data is not None and data.num_rows))
    if short == "unscheduled_visits":
        shown = any((isinstance(number, float) and number != int(number))
                    or _said(visit).upper().startswith("UNSCHED")
                    for number, visit in rows(sdtm.get("sv"), "VISITNUM", "VISIT"))
        return _recorded(name, sdtm, "sv", "SV.VISITNUM that is no whole number, or SV.VISIT "
                         "that says so", shown)
    item = _Item(name)
    item.open("documents_only", "only a document states it")
    return item


# ---- the arms ------------------------------------------------------------------------------


def _names(rows: list[tuple]) -> dict[str, list[str]]:
    """Arm code -> the names it is given, in the order they are met."""
    found: dict[str, list[str]] = {}
    for code, name in ((_said(code), _said(name)) for code, name in rows):
        if code and code.upper() not in kitdesign.NO_ARM:
            named = found.setdefault(code, [])
            if name and name not in named:
                named.append(name)
    return found


def _arms(sdtm: dict, parameters: dict) -> _Item:
    planned = _names(rows(sdtm.get("ta"), "ARMCD", "ARM"))
    entered = _names(rows(sdtm.get("dm"), "ARMCD", "ARM"))
    listed, dataset = (planned, "TA") if planned else (entered, "DM")
    item = _Item("design.arms", None, {
        "code": f"{dataset}.ARMCD", "name": f"{dataset}.ARM",
        "dose": "EX.EXDOSE of the subjects with DM.ARMCD = DM.ACTARMCD",
        "unit": "EX.EXDOSU of the same records", "order": "ascending dose"}, {
        "code": TRIAL if planned else RECORDS, "name": TRIAL if planned else RECORDS,
        "dose": RECORDS, "unit": RECORDS, "order": NONE})
    if not planned:
        item.open("no_ta", "the study has no arms in TA: codes and names are those of DM")
    else:
        for code in sorted(set(entered) - set(planned)):
            item.open("arm_not_in_ta", f"DM has the arm {code}, which TA does not plan")
        for code in sorted(set(planned) - set(entered)):
            item.open("arm_without_subjects", f"TA plans the arm {code}, which no subject of "
                      "DM has")
    people = rows(sdtm.get("dm"), "USUBJID", "ARMCD", "ACTARMCD")
    as_planned = {subject: _said(code) for subject, code, actual in people
                  if _said(actual) in ("", _said(code))}
    known = {subject for subject, _, _ in people}
    doses: dict[str, dict[str, float]] = defaultdict(dict)  # arm -> subject -> highest dose
    units: dict[str, set[str]] = defaultdict(set)
    often: dict[str, set[str]] = defaultdict(set)
    strangers = set()
    for subject, dose, unit, frequency in rows(sdtm.get("ex"), "USUBJID", "EXDOSE", "EXDOSU",
                                                "EXDOSFRQ"):
        if subject not in known:
            strangers.add(subject)
        code = as_planned.get(subject)
        if code not in listed:
            continue
        if isinstance(dose, float):
            doses[code][subject] = max(dose, doses[code].get(subject, dose))
        if _said(unit):
            units[code].add(_said(unit))
        if _said(frequency):
            often[code].add(_said(frequency))
    if strangers:
        item.open("subjects_not_in_dm", f"EX has records of {len(strangers)} subjects whom DM "
                  "does not have")
    arms = [_arm(item, code, names, entered.get(code, []) if planned else [],
                 list(doses[code].values()), units[code]) for code, names in listed.items()]
    _against_ts(item, arms, parameters)
    item.open("order", "the SDTM does not state the order of the protocol: the arms stand in "
              "ascending dose")
    arms.sort(key=lambda arm: (arm["dose"] is None, arm["dose"] or 0.0, arm["code"]))
    item.value = arms or None
    if not arms:
        item.open("no_arms", "neither TA nor DM names an arm")
    given = sorted({frequency for code in often for frequency in often[code]})
    item.note = ("the dose is that of one administration (EXDOSE)"
                 + (f"; EXDOSFRQ: {', '.join(given)}" if given else "; EXDOSFRQ is not given"))
    return item


def _arm(item: _Item, code: str, names: list[str], in_dm: list[str], doses: list[float],
         units: set[str]) -> dict:
    name = names[0] if len(names) == 1 else None
    if len(names) > 1:
        item.open("two_names", f"the arm {code} has {len(names)} names: {'; '.join(names)}")
    elif not names:
        item.open("no_name", f"the arm {code} has no name")
    if name and in_dm and in_dm != [name]:
        item.open("name_in_dm", f"the arm {code} is {name} in TA and {'; '.join(in_dm)} in DM")
    unit = next(iter(units)) if len(units) == 1 else None
    if len(units) > 1:
        item.open("several_units", f"the arm {code} has doses in {', '.join(sorted(units))}: "
                  "none is converted")
        return {"code": code, "name": name, "dose": None, "unit": None}
    if doses and not units:
        item.open("no_unit", f"the doses of the arm {code} have no unit")
    ranked = Counter(doses).most_common()
    if not ranked:
        item.open("no_dose", f"EX gives no dose for the arm {code}")
        return {"code": code, "name": name, "dose": None, "unit": unit}
    first = sorted(dose for dose, count in ranked if count == ranked[0][1])
    if len(first) > 1:
        item.open("dose_tie", f"the arm {code} has as many subjects with a highest dose of "
                  + " as of ".join(f"{dose:g}" for dose in first))
    return {"code": code, "name": name, "dose": first[0] if len(first) == 1 else None,
            "unit": unit}


def _against_ts(item: _Item, arms: list[dict], parameters: dict) -> None:
    """What the trial summary says about the doses and the number of the arms."""
    units = sorted({arm["unit"] for arm in arms if arm["unit"]})
    if len(units) > 1:
        item.open("units_between_arms", f"the arms have doses in {', '.join(units)}: ascending "
                  "dose is no order of theirs")
    said = sorted(set(parameters.get("DOSU", [])))
    if said and units and said != units:
        item.open("ts_unit", f"TS says {', '.join(said)} and EX {', '.join(units)}")
    try:
        stated = sorted({float(value) for value in parameters.get("DOSE", [])} - {0.0})
    except ValueError:
        item.open("ts_dose", "TS gives a dose that is no number")
        stated = []
    found = sorted({arm["dose"] for arm in arms if arm["dose"]})
    if stated and stated != found:
        item.open("ts_dose", f"TS gives the doses {', '.join(f'{d:g}' for d in stated)} and EX "
                  f"{', '.join(f'{d:g}' for d in found) or 'none'}")
    number = parameters.get("NARMS", [])
    if number and number != [str(len(arms))]:
        item.open("ts_arms", f"TS plans {', '.join(number)} arms; {len(arms)} are listed")


def _findings(sdtm: dict, arms: list[dict] | None) -> list[dict]:
    """The findings of a kit's design check on the proposed arms (`kitdesign.check`): they
    warn, and name subjects."""
    whole = tuple(kitdesign.Arm(arm["code"], arm["name"], arm["dose"], arm["unit"])
                  for arm in arms or [] if None not in arm.values())
    if not arms or len(whole) < len(arms):
        return []
    return [{"kind": found.kind, "text": found.text, "subjects": list(found.subjects)}
            for found in kitdesign.check(kitdesign.Design(arms=whole), sdtm)]
