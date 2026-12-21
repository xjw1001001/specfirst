"""The decisions of a generated study (PLAN.md section 6.4, stage S1), for the slice.

The generator plays the study's statistician: it makes the decisions of the
study within one house standard. A decision either takes the house default
or states another alternative of its catalog entry.

    variants      what a study of a design can decide for an entry: every
                  alternative, each with the slot values that fit the design
                  (the length of the emergence window is the house's default
                  window, or the follow-up length of the design; the vital
                  sign of a population rule is one the study measures)
    sample        the decision vector of one kit
    vector        the vector as (id, unit, value) for every decision of a kit; the
                  documents of a kit make the records (specfirst.gen.documents)

The scope is a list of units (the slice of ADR-005: three modules and the
adverse event summary). What the vector holds beyond the units:

- `tfl.output.include` of every other table family, as "not included": a
  kit of the slice plans one output;
- the decisions of the modules that only build variables of ADSL
  (mod-demographics), at the house default: the dataset cannot be compiled
  without them.

The decisions of mod-bds-visits are left out: no output of the slice reads
ADVS, and a kit of the slice does not build it (`specfirst.gen.gold`).

The vector is drawn first, from the design alone (stage S1); the data and
their probes are then made for it (stage S3, `specfirst.gen.probes`; gen-2b,
docs/decisions/ADR-023.md). Whether every decision that the output reads is
told apart on the twin is decided by building (stage S7,
`specfirst.gen.verify`); a kit in which one is not is not written, and no
other vector is drawn for it.

The sampler refuses no combination of alternatives for the sake of the
probes: the three that gen-2a refused (emergence by the time of the first
dose with a partial start completed to a day; the treatment record as the
end-of-study record; the study participation record where the table reads
the end-of-study date) have recipes that follow them (ADR-023, decision 6;
the owner's choice of 2026-11-23).

Splits (section 6.7): an exam holds out factors, not only seeds. `HELD_OUT`
names a design variation and a combination of alternatives that no train,
dev or test kit has; a sealed kit may have them.
"""

from __future__ import annotations

from itertools import product

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import design as designs
from specfirst.gen import probes
from specfirst.gen.rng import Stream

OUTPUT_UNIT = "tfl-ae-summary"
SLICE_UNITS = probes.SLICE_UNITS
# Modules whose decisions a kit of the slice takes at the house default: they build
# variables of a dataset the slice needs and reach none of its outputs.
DEFAULT_UNITS = ("mod-demographics",)
SPLITS = ("train", "dev", "test", "sealed")

# The chance that a decision of a kit is another alternative than the house default.
STATED_SHARE = 0.45
# What an exam holds out (PLAN.md section 6.7): no train, dev or test kit has these. The
# combination is of two stated alternatives: under open-default@2 a table has no total
# column by default, so the total over all arms stands where "none" stood under
# open-default@1.
# The phrasing family of the natural form that only a sealed kit is written in (ADR-049):
# until the exam's recipient exists, the public stand-in `h0-test`, marked test-only; the
# real held-out family is written in gen-3c, encrypted to that recipient.
HELD_OUT = {
    "design": "an allocation ratio other than 1 to 1",
    "combination": {"tfl.columns.total": "all_arms", "tfl.columns.arms": "protocol_order"},
    "phrasing": "h0-test",
}


# The scenarios of a set of kits: decisions that kit n of a set is given, so that over a
# set every decision of the slice is read by the output of some kit, with a probe behind
# it (`probes.REACHES`). The other decisions of a kit are drawn. A scenario may need a
# design: an efficacy-evaluable set, or three arms (the planned placebo arm of a design
# with two arms holds a subject who was dosed with the other treatment).
SCENARIOS: tuple[dict, ...] = (
    {"values": {}},
    {"values": {"tfl.population": "randomized"}, "arms": 3},
    {"values": {"ae.teae.end": "last_dose_plus_days"}},
    {"values": {"tfl.population": "efficacy"}, "feature": "design.has_efficacy_set"},
    {"values": {"ae.teae.end": "no_end"}},
    {"values": {"pop.safety.grouping": "planned"}, "arms": 3},
    {"values": {"ae.teae.end": "last_dose_plus_days",
                "trt.end.source": "ds_date_when_ex_missing"}},
    {"values": {"tfl.population": "randomized", "ae.teae.end": "no_end"}},
    {"values": {"tfl.population": "efficacy", "ae.teae.end": "last_dose_plus_days"},
     "feature": "design.has_efficacy_set"},
    {"values": {"tfl.population": "safety", "pop.safety.grouping": "actual",
                "trt.actual.source": "dm_actarm"}},
)


def scenario_fits(scenario: dict, design: dict) -> bool:
    """Whether a design can carry a scenario."""
    if len(designs.arms(design)) < scenario.get("arms", 0):
        return False
    return not scenario.get("feature") or designs.features(design)[scenario["feature"]]


class DecisionError(ValueError):
    """The decisions of a study cannot be sampled or written."""


Values = dict[str, dict]


def held_out_design(design: dict) -> bool:
    ratio = design["studyDesign"]["randomization"]["allocationRatio"]
    return len(set(ratio)) > 1


def held_out_combination(values: Values) -> bool:
    return all((values.get(entry_id) or {}).get("rule") == rule
               for entry_id, rule in HELD_OUT["combination"].items())


def placebo_label(design: dict, values: Values) -> str:
    """How the treatment columns name the placebo arm under a decision vector.

    The control of a total column over the active arms "is named by its
    treatment label as the treatment columns show it" (tfl.columns.total).
    """
    placebo = designs.arm(design, designs.dose_order(design)[0])
    by_actual = values["tfl.population"]["rule"] == "safety" and \
        values["pop.safety.grouping"]["rule"] == "actual"
    actual = values["trt.actual.source"]["rule"]
    if by_actual and actual == "first_ex_treatment":
        return "PLACEBO"
    if by_actual and actual == "dm_actarm":
        return placebo["description"]
    return placebo["label"] if values["trt.planned.source"]["rule"] == "dm_armcd_map" \
        else placebo["description"]


def related_values(design: dict, cut: int | None = None) -> list[str]:
    """The causality values that count as related: the scale from position `cut` on."""
    scale = list(design["collection"]["adverseEvents"]["causality"])
    cut = (len(scale) + 1) // 2 if cut is None else cut
    return scale[cut:]


def variants(entry: catalogs.Entry, design: dict, parameters: dict) -> list[dict]:
    """The values a study of this design can decide for an entry, in catalog order.

    One value per alternative: the slots have the value that fits the design
    and that the probes of the entry are built around. `slot_values` lists
    the other values a slot can take.
    """
    found = []
    for rule in probes.alternatives_of(entry, design):
        value: dict = {"rule": rule}
        for name, options in slot_values(entry.id, rule, design, parameters).items():
            value[name] = options[0]
        found.append(value)
    return found


def slot_values(entry_id: str, rule: str, design: dict, parameters: dict) -> dict[str, list]:
    """For an alternative with slots: slot -> the values a study of this design can state.

    The first value is the one the probes separate the alternative with.
    """
    key = (entry_id, rule)
    if key == ("trt.planned.source", "dm_armcd_map"):
        return {"map": [[{"code": arm["name"], "label": arm["label"]}
                         for arm in designs.arms(design)]]}
    if key == ("pop.randomized.rule", "randomized_with_postbaseline"):
        return {"test": list(parameters["tests"])}
    if key == ("pop.efficacy.rule", "baseline_and_postbaseline"):
        return {"test": list(parameters["tests"])}
    if key == ("pop.efficacy.rule", "attended_visit"):
        return {"visit": list(parameters["visits"])}
    if key == ("disp.status.record", "disposition_event_by_subcategory"):
        return {"subcategory": [parameters["treatment_subcategory"],
                                parameters["study_subcategory"]]}
    if key == ("ae.teae.end", "last_dose_plus_days"):
        # The probes are built around the first (the house's default window, 30 days under
        # open-default@2); a study may state the follow-up length of its design instead.
        days = [parameters["window_days"], parameters.get("follow_up_days")]
        return {"days": [day for n, day in enumerate(days) if day and day not in days[:n]]}
    if key == ("ae.related.values", "stated_list"):
        scale = list(design["collection"]["adverseEvents"]["causality"])
        middle = (len(scale) + 1) // 2
        cuts = [middle, *[cut for cut in range(1, len(scale)) if cut != middle]]
        return {"values": [scale[cut:] for cut in cuts]}
    if key == ("tfl.columns.total", "active_arms"):
        placebo = designs.arm(design, designs.dose_order(design)[0])
        return {"control": [placebo["description"]]}
    if key == ("tfl.ae.summary.rows", "stated_rows"):
        return {"rows": [["ANY", "SERIOUS", "FATAL"], ["ANY", "RELATED", "FATAL"],
                         ["FATAL", "SERIOUS", "RELATED", "ANY"], ["ANY", "FATAL"],
                         ["ANY", "SERIOUS", "SERIOUS_RELATED", "DOSE_MODIFIED", "FATAL"],
                         ["ANY", "RELATED", "FATAL", "FATAL_RELATED"]]}
    if entry_id == "tfl.percent.format":
        # Any number of decimals separates the two alternatives at a count of zero.
        return {"decimals": [1, 0, 2]}
    return _m1_slot_values(key, design)


# ---- the scope m1: every table family of the catalog (ADR-048) ----------------------------

# The rows a demographics table can state (tfl.demog.rows has no default). Each list shows
# the rows that the decisions of mod-demographics set, so that the table reads them.
DEMOG_ROWS = (
    ["AGE", "AGEGR1", "SEX", "RACEGR1", "ETHNIC", "HEIGHTBL", "WEIGHTBL", "BMIBL"],
    ["AGE", "AGEGR1", "SEX", "RACEGR1", "WEIGHTBL", "HEIGHTBL", "BMIBL"],
    ["SEX", "AGE", "AGEGR1", "RACEGR1", "ETHNIC", "BMIBL", "WEIGHTBL"],
)
# The cuts a study may state for demo.age.groups/stated_cuts; the probes plant ages at and
# around the cuts of the kit (ages of a PG-FIX design run from 18 to 80).
AGE_CUTS = ([40, 65], [50], [45, 65, 75])
RACE_MAPS = ([{"race": "WHITE", "group": "White"}],
             [{"race": "WHITE", "group": "White"},
              {"race": "BLACK OR AFRICAN AMERICAN", "group": "Black"}])
RACE_OTHER = ("Other", "Non-white")
# A threshold of tfl.ae.socpt.threshold is a percentage that a column of a size that is a
# multiple of 8 or 16 reaches exactly, in binary floating point as the engines compute it.
SOCPT_PERCENT = (12.5, 6.25)
STATED_DECIMALS = {"mean": [1, 2], "sd": [2, 3], "median": [1, 2], "range": [0, 1]}
BASELINE_VISIT = "Baseline"
EOT_VISIT = "End of Treatment"


def post_baseline_encounters(design: dict) -> list[dict]:
    """The planned visits after day 1, in their order: the analysis visits of a study."""
    return [e for e in designs.encounters(design) if e["plannedDay"] > 1]


def repeated_tests(design: dict) -> list[str]:
    """The vital sign tests measured at more than one visit, in the order of the design."""
    return [t["testCode"] for t in designs.vital_signs(design) if len(t["encounterIds"]) > 1]


def _m1_slot_values(key: tuple[str, str], design: dict) -> dict[str, list]:
    encounters = designs.encounters(design)
    later = post_baseline_encounters(design)
    if key == ("demo.age.groups", "stated_cuts"):
        return {"cuts": [list(cuts) for cuts in AGE_CUTS]}
    if key == ("demo.race.pooling", "fixed_groups"):
        return {"other": list(RACE_OTHER), "map": [list(found) for found in RACE_MAPS]}
    if key == ("demo.baseline.record", "at_visit"):
        return {"visit": [encounters[0]["label"]]}
    if key == ("demo.bmi.rule", "derived_rounded"):
        return {"decimals": [1, 2]}
    if key == ("bds.baseline.rule", "scheduled_baseline_visit"):
        day1 = next(e for e in encounters if e["plannedDay"] == 1)
        return {"visit": [day1["label"], encounters[0]["label"]]}
    if key == ("bds.window.table", "protocol_windows"):
        return {"windows": [[{"visit": e["label"], "target": e["plannedDay"],
                              "low": e["plannedDay"] - e["windowLower"],
                              "high": e["plannedDay"] + e["windowUpper"]} for e in later]]}
    if key == ("bds.window.table", "midpoint_windows"):
        return {"visits": [[{"visit": e["label"], "target": e["plannedDay"]} for e in later]]}
    if key == ("bds.eot.record", "last_analysis_visit"):
        # The number of the first analysis visit after day 1 under nominal visits; a kit
        # with windows gets the target day of that visit instead (`fit_slots`).
        return {"after": [int(later[0]["visitNumber"])]}
    if key[0] == "tfl.decimals.rule" and key[1] == "stated_decimals":
        return {name: list(options) for name, options in STATED_DECIMALS.items()}
    if key == ("tfl.demog.rows", "stated_list"):
        return {"rows": [list(rows) for rows in DEMOG_ROWS]}
    if key == ("tfl.ae.socpt.sort", "soc_alpha_pt_descending_in_column"):
        # The highest dose as the columns name it; `fit_slots` writes the label of the
        # kit's grouping.
        return {"column": [designs.dose_order(design)[-1], "Total"]}
    if key in (("tfl.ae.socpt.threshold", "min_percent_any_arm"),
               ("tfl.ae.socpt.threshold", "min_percent_overall")):   # the second: catalog@4
        return {"percent": list(SOCPT_PERCENT)}
    if key == ("tfl.vs.scope", "stated_lists"):
        tests = repeated_tests(design)
        lists = [tests, [code for code in ("SYSBP", "DIABP") if code in tests],
                 [code for code in ("WEIGHT", "SYSBP", "PULSE") if code in tests]]
        treatment = [e["label"] for e in later if e["epochId"] == "TREATMENT"]
        # A study with one treatment visit has it as its first and its last: once.
        visits = [[BASELINE_VISIT, *[e["label"] for e in later], EOT_VISIT],
                  list(dict.fromkeys([BASELINE_VISIT, treatment[0], treatment[-1], EOT_VISIT])),
                  [BASELINE_VISIT, *treatment]]
        return {"parameters": [found for n, found in enumerate(lists)
                               if found and found not in lists[:n]],
                "visits": [found for n, found in enumerate(visits) if found not in visits[:n]]}
    return {}


def column_label(design: dict, values: Values, arm_name: str) -> str:
    """How the treatment columns of a table name an arm under a view of a vector: as
    `placebo_label` names the placebo arm. By the treatment of the first exposure record
    the active arms share the name of the drug."""
    arm = designs.arm(design, arm_name)
    by_actual = values["tfl.population"]["rule"] == "safety" and \
        values.get("pop.safety.grouping", {}).get("rule") == "actual"
    actual = values["trt.actual.source"]["rule"]
    if by_actual and actual == "first_ex_treatment":
        from specfirst.gen import sdtm

        return sdtm.treatment_name(design, arm["studyInterventionId"])
    if by_actual and actual == "dm_actarm":
        return arm["description"]
    mapped = {pair["code"]: pair["label"]
              for pair in (values["trt.planned.source"].get("map") or [])}
    if values["trt.planned.source"]["rule"] == "dm_armcd_map" and arm_name in mapped:
        return mapped[arm_name]
    return arm["description"]


def fit_slots(design: dict, vector: dict[tuple[str, str], dict]) -> None:
    """Slot values that follow other decisions of the vector, written in place: the control
    of a total column over the active arms and the column of a sort by frequency (as the
    table's columns name the arm), and the analysis visit after which an end-of-treatment
    record is taken (a target day under windows)."""
    from specfirst.gen import scopes

    for (entry_id, unit), value in vector.items():
        if not scopes.is_family(unit):
            continue
        seen = scopes.view(vector, unit)
        if entry_id == "tfl.columns.total" and value["rule"] == "active_arms":
            value["control"] = placebo_label(design, seen) if unit == OUTPUT_UNIT else \
                column_label(design, seen, designs.dose_order(design)[0])
        # The column of the sort is the highest dose's, or the total where the table has
        # a total column: a table without one has no column "Total" to sort by.
        if entry_id == "tfl.ae.socpt.sort" and value["rule"] == \
                "soc_alpha_pt_descending_in_column" and (
                    value["column"] != "Total"
                    or (seen.get("tfl.columns.total") or {}).get("rule") == "none"):
            value["column"] = column_label(design, seen, designs.dose_order(design)[-1])
    eot = vector.get(("bds.eot.record", "mod-bds-visits"))
    window = vector.get(("bds.window.table", "mod-bds-visits"))
    if eot and eot["rule"] == "last_analysis_visit" and window and \
            window["rule"] != "nominal_visit":
        eot["after"] = int(post_baseline_encounters(design)[0]["plannedDay"])


# The scenarios of a set of kits of the scope m1: kit n of a set is given the decisions of
# the slice's scenario n for the adverse event summary and the modules, and decisions of
# the other families, so that over a set every decision of every family is read by an
# output of some kit, with a probe behind it. (entry, unit) -> alternative.
_M1_EXTRA: tuple[dict, ...] = (
    {("tfl.demog.stats", "tfl-demographics"): "with_quartiles",
     ("tfl.tests.include", "tfl-demographics"): "anova_chisq"},
    {("tfl.ae.socpt.sort", "tfl-ae-soc-pt"): "descending_frequency_total",
     ("bds.window.table", "mod-bds-visits"): "protocol_windows",
     ("tfl.tests.include", "tfl-demographics"): "anova_fisher"},
    {("tfl.ae.socpt.threshold", "tfl-ae-soc-pt"): "min_percent_any_arm",
     ("bds.timepoint.handling", "mod-bds-visits"): "per_timepoint"},
    {("tfl.population", "tfl-demographics"): "efficacy",
     ("tfl.population", "tfl-vitals-by-visit"): "efficacy",
     ("bds.baseline.rule", "mod-bds-visits"): "last_before_first_dose"},
    {("tfl.population", "tfl-demographics"): "safety",
     ("bds.window.table", "mod-bds-visits"): "midpoint_windows",
     ("tfl.demog.stats", "tfl-demographics"): "with_quartiles",
     ("tfl.quantile.definition", "tfl-demographics"): "r7"},
    {("tfl.ae.socpt.counts", "tfl-ae-soc-pt"): "subjects_and_events",
     ("bds.eot.record", "mod-bds-visits"): "last_analysis_visit",
     ("tfl.population", "tfl-ae-soc-pt"): "safety"},
    {("tfl.output.include", "tfl-vitals-by-visit"): "not_included",
     ("tfl.population", "tfl-ae-soc-pt"): "randomized"},
    {("tfl.tests.include", "tfl-demographics"): "anova_chisq",
     ("tfl.pvalue.format", "tfl-demographics"): "four_decimals",
     ("bds.unscheduled.use", "mod-bds-visits"): "excluded"},
    {("tfl.population", "tfl-ae-soc-pt"): "efficacy",
     ("bds.baseline.rule", "mod-bds-visits"): "scheduled_baseline_visit",
     ("bds.window.tiebreak", "mod-bds-visits"): "closest_then_earlier"},
    {("tfl.ae.socpt.sort", "tfl-ae-soc-pt"): "soc_alpha_pt_descending_in_column",
     ("bds.eot.record", "mod-bds-visits"): "none",
     ("bds.window.tiebreak", "mod-bds-visits"): "closest_then_later"},
)


def m1_scenario(number: int) -> dict:
    """Scenario `number` (0 to 9) of a set of kits of the scope m1: `values` (entry, unit)
    -> alternative, and what the design needs, as the slice's scenario says it."""
    base = SCENARIOS[number]
    values: dict[tuple[str, str], str] = {}
    for entry_id, rule in base["values"].items():
        unit = OUTPUT_UNIT if entry_id.startswith("tfl.") else _module_of(entry_id)
        values[(entry_id, unit)] = rule
    values.update(_M1_EXTRA[number])
    found = {key: base[key] for key in ("arms", "feature") if key in base}
    if any(unit != OUTPUT_UNIT and rule == "efficacy" and entry_id == "tfl.population"
           for (entry_id, unit), rule in values.items()):
        found["feature"] = "design.has_efficacy_set"
    return {"values": values, **found}


_MODULE_OF = {"trt": "mod-treatment", "date": "mod-treatment", "pop": "mod-populations",
              "disp": "mod-populations", "demo": "mod-demographics", "ae": "mod-ae-emergence",
              "bds": "mod-bds-visits"}


def _module_of(entry_id: str) -> str:
    return _MODULE_OF[entry_id.split(".")[0]]


def sample_vector(catalog: catalogs.Catalog, house: houses.House, design: dict,
                  parameters: dict, rng: Stream, split: str = "train",
                  stated_share: float = STATED_SHARE,
                  given: dict[tuple[str, str], str] | None = None,
                  units: tuple[str, ...] | None = None) -> dict[tuple[str, str], dict]:
    """The decision vector of a kit of the scope m1: (entry, unit) -> value for every
    decision of `units` (every unit of the catalog) that applies to the design.

    As `sample`: each decision is the house default, or with the chance
    `stated_share` another alternative (an alternative first, then its slot
    values); a decision without a default is always stated; `given` fixes the
    decisions of a scenario; `tfl.output.include` stays at the default unless
    given. A vector that an exam holds out in some table is drawn again.
    """
    from specfirst.gen import scopes

    given = dict(given or {})
    if split not in SPLITS:
        raise DecisionError(f"a split is one of {', '.join(SPLITS)}, not '{split}'")
    units = tuple(catalog.units) if units is None else units
    features = designs.features(design)
    wanted = scopes.keys(catalog, design, units)
    for key in given:
        if key not in wanted:
            raise DecisionError(f"{key[0]} ({key[1]}): not a decision of this design")
    for attempt in range(200):
        draw = rng.child("vector-m1", attempt)
        vector: dict[tuple[str, str], dict] = {}
        for entry_id, unit in wanted:
            entry = catalog.entry(entry_id)
            options = variants(entry, design, parameters)
            default = houses.default_value(catalog, house, entry_id, unit, features)
            others = [value for value in stated(entry_id, options, design, parameters)
                      if default is None or value != default]
            stream = draw.child(entry_id, unit)
            if (entry_id, unit) in given:
                found = [option for option in options
                         if option["rule"] == given[(entry_id, unit)]]
                if not found:
                    raise DecisionError(f"{entry_id} ({unit}): a study of this design cannot "
                                        f"decide '{given[(entry_id, unit)]}'")
                value = dict(found[0])
            elif entry_id == "tfl.output.include":
                value = default
            elif default is None or (others and stream.chance(stated_share)):
                rule = stream.choice(list(dict.fromkeys(value["rule"] for value in others)))
                value = dict(stream.child(rule).choice(
                    [value for value in others if value["rule"] == rule]))
            else:
                value = default
            vector[(entry_id, unit)] = value
        fit_slots(design, vector)
        if split != "sealed" and any(
                held_out_combination(scopes.view(vector, family))
                for family in scopes.families(units)):
            continue
        return vector
    raise DecisionError("no decision vector that an exam does not hold out after 200 draws")


def stated(entry_id: str, options: list[dict], design: dict, parameters: dict) -> list[dict]:
    """Every value a study can state for an entry: each alternative of `options` with every
    combination of the values its slots can take (`slot_values`)."""
    found = []
    for option in options:
        slots = slot_values(entry_id, option["rule"], design, parameters)
        names = sorted(slots)
        for combination in product(*(slots[name] for name in names)):
            found.append({**option, **dict(zip(names, combination, strict=True))})
    return found


def entries(catalog: catalogs.Catalog, design: dict,
            units: tuple[str, ...] = SLICE_UNITS) -> list[catalogs.Entry]:
    """The entries of the units that a study of this design decides."""
    return probes.slice_entries(catalog, design, units)


def defaults(catalog: catalogs.Catalog, house: houses.House, design: dict) -> Values:
    """The house default of every entry of the slice that has one, for this design."""
    found = {}
    for entry in entries(catalog, design):
        unit = OUTPUT_UNIT if entry.per_family else entry.units[0]
        value = houses.default_value(catalog, house, entry.id, unit, designs.features(design))
        if value is not None:
            found[entry.id] = value
    return found


def sample(catalog: catalogs.Catalog, house: houses.House, design: dict, parameters: dict,
           rng: Stream, split: str = "train", stated_share: float = STATED_SHARE,
           given: dict[str, str] | None = None) -> Values:
    """The decision vector of one kit: entry -> value, for the entries of the slice.

    Every decision is the house default, or with the chance `stated_share`
    another alternative; `given` (entry -> alternative) fixes the decisions
    of a scenario. A vector that an exam holds out is drawn again, from the
    same stream.
    """
    given = given or {}
    if split not in SPLITS:
        raise DecisionError(f"a split is one of {', '.join(SPLITS)}, not '{split}'")
    base = defaults(catalog, house, design)
    for attempt in range(200):
        draw = rng.child("vector", attempt)
        values: Values = {}
        for entry in entries(catalog, design):
            options = variants(entry, design, parameters)
            default = base.get(entry.id)
            # Every other alternative, and the default's alternative with other slot
            # values (open-default@2 has defaults with slots: a window of 30 days, one
            # decimal). An alternative is drawn first, then its slot values.
            others = [value for value in stated(entry.id, options, design, parameters)
                      if default is None or value != default]
            stream = draw.child(entry.id)
            if entry.id == "tfl.output.include":
                value = default
            elif entry.id in given:
                found = [option for option in options if option["rule"] == given[entry.id]]
                if not found:
                    raise DecisionError(f"{entry.id}: a study of this design cannot decide "
                                        f"'{given[entry.id]}'")
                value = dict(found[0])
            elif default is None or (others and stream.chance(stated_share)):
                rule = stream.choice(list(dict.fromkeys(value["rule"] for value in others)))
                value = dict(stream.child(rule).choice(
                    [value for value in others if value["rule"] == rule]))
            else:
                value = default
            values[entry.id] = value
        total = values.get("tfl.columns.total")
        if total and total["rule"] == "active_arms":
            total["control"] = placebo_label(design, values)
        if split != "sealed" and held_out_combination(values):
            continue
        return values
    raise DecisionError("no decision vector that an exam does not hold out after 200 draws")


def vector(catalog: catalogs.Catalog, house: houses.House, design: dict,
           values: Values) -> list[dict]:
    """A vector of the slice as (id, unit, value) for every decision the kit makes.

    The decisions of the slice as sampled; the decisions of `DEFAULT_UNITS`
    at the house default; and the other outputs of the house, not included.
    """
    found = []
    features = designs.features(design)
    from specfirst.compile import predicate

    for entry_id, unit in catalog.keys():
        entry = catalog.entry(entry_id)
        if not predicate.evaluate(predicate.parse(entry.applies_when), features):
            continue
        kind = catalog.units[unit].kind
        if entry_id in values and (unit == OUTPUT_UNIT or (kind == "module"
                                                           and unit in SLICE_UNITS)):
            found.append({"id": entry_id, "unit": unit, "value": values[entry_id]})
        elif unit in DEFAULT_UNITS:
            value = houses.default_value(catalog, house, entry_id, unit, features)
            if value is None:
                raise DecisionError(f"{entry_id}: the slice needs a house default for it")
            found.append({"id": entry_id, "unit": unit, "value": value})
        elif entry_id == "tfl.output.include" and kind == "table_family":
            found.append({"id": entry_id, "unit": unit, "value": {"rule": "not_included"}})
    return found


def as_values(records: list[dict]) -> Values:
    """Decision records as entry -> value, a table family entry by the output of the slice."""
    values = {}
    for record in records:
        entry_unit_is_family = record["unit"].startswith("tfl-")
        if record.get("value") is None or (entry_unit_is_family and record["unit"] != OUTPUT_UNIT):
            continue
        values[record["id"]] = record["value"]
    return values
