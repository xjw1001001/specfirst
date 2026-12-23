"""When the alternatives of a decision can differ in each output of a kit of the scope m1.

`specfirst.gen.probes.REACHES` says it for the adverse event summary, the one
output of the slice. A kit of the scope m1 has four outputs, and an entry
may be read by several of them: a decision of `mod-populations` by every
table, one of `mod-bds-visits` by the vital signs table only. `REACHES_M1`
holds a table per family: family -> entry -> condition, in the form of
`probes.REACHES` (`probes.holds`), evaluated on the view of that family
(`scopes.view`) (docs/decisions/ADR-048.md, decision 3).

A pair of alternatives of a decision is claimed for an output when the
output reads what the decision sets (`gold.reach_by_output`) and the
condition of the output holds; it is claimed in the kit when some output
claims it. Only kind (a) of ADR-023 stands here: where a condition does not
hold, another decision of the kit makes the alternatives give the same
output on any data of the design that follow SDTMIG v3.4 and keep the
premise its row names (the note of a row names what it rests on). An entry
that a family's table does not name and that the output reads is claimed:
data could separate it, and the probes of the kit are planted so that they
do.

The premises of the rows (a decision cannot differ on data that follow X)
are per recommendation, pending SME review: SME-98, taken with SME-34 (the
premise of the row of `pop.safety.rule` in `probes.REACHES`), which is of
the same form (base, 2026-12-10).

A kit takes the tables of the catalog its design names (`tables`): those of
catalog@4 as they are, and from catalog@5 the row by pair of
pop.adsl.subjects (`probes.rows`) in each family whose table has the
randomized set (ADR-051, decision 3b).
"""

from __future__ import annotations

from specfirst.compile import catalog as catalogs
from specfirst.gen import probes

ALWAYS = {"always": True}

# The row of pop.safety.rule in m1: its condition as in the slice, its note names the
# set of a part of the safety set too (the efficacy-evaluable set of demographics and
# vital signs). The slice keeps its own note byte for byte (`probes.REACHES`; base,
# 2026-12-11: a kit of the slice keeps its files).
_SAFETY_RULE = {
    **probes.REACHES["pop.safety.rule"],
    "note": "the two rules differ in the subjects dosed without being randomized; such a "
            "subject has no planned arm (in a randomized design the arm is assigned at "
            "randomization: DM.ARMCD empty, ARMNRS NOT ASSIGNED, SDTMIG v3.4 DM; per "
            "recommendation, pending SME review), so it stands in a column only by actual "
            "treatment, and only a table on the safety set or on a part of it (the "
            "efficacy-evaluable set) reads the rule"}
# catalog@4's pop.adsl.subjects in m1: never, on the same exact case as the slice's row
# (SME-131; the base session, 2026-12-16): every set of a table of m1 holds dosed subjects
# but the randomized set, which a randomized subject never dosed and without a disposition
# event would tell apart, and no probe of catalog@4 plants one.
_ADSL_SUBJECTS = {
    "when": {"never": True},
    "note": "never on the studies of m1: the rules differ on the randomized set only for a "
            "randomized subject never dosed and without a disposition event, which no probe "
            "of catalog@4 plants (SME-131; Recommended, pending SME review)"}
_M1_ROWS = {**probes.REACHES, "pop.safety.rule": _SAFETY_RULE,
            "pop.adsl.subjects": _ADSL_SUBJECTS}

# The adverse event summary: the slice's table, with the row of pop.safety.rule of m1.
_AE_SUMMARY = dict(_M1_ROWS)

# Adverse events by organ class and term: the same sets, groupings, dates and emergence
# as the summary, and the same columns (tfl.columns.arms: by the treatment of the first
# exposure record the active arms share one column in this table too, as in demographics
# and vital signs); no row of related events. The other rows of tfl.* in the summary's
# table hold always or name its rows (tfl.ae.summary.rows).
_AE_SOC_PT = {
    **{entry_id: reach for entry_id, reach in _M1_ROWS.items()
       if not entry_id.startswith("tfl.") or entry_id == "tfl.columns.arms"},
    "ae.related.values": {
        "when": {"never": True},
        "note": "the table of adverse events by organ class and term has no row of related "
                "events; it does not read the causality"},
}

# Demographics and vital signs: the sets and groupings as in the summary.
_SETS_AND_GROUPS = {entry_id: _M1_ROWS[entry_id] for entry_id in (
    "trt.planned.source", "trt.actual.source", "pop.randomized.rule", "pop.safety.rule",
    "pop.safety.grouping", "pop.efficacy.rule", "pop.adsl.subjects", "tfl.columns.arms")}

# The vital signs table shows the analysis visit End of Treatment (tfl.vs.scope).
_SHOWS_END_OF_TREATMENT = {"decision": "tfl.vs.scope", "is": ["stated_lists"],
                           "slot": "visits", "has": "End of Treatment"}
# The end-of-treatment record is the last value on treatment (bds.eot.record).
_LAST_ON_TREATMENT = {"decision": "bds.eot.record", "is": ["last_on_treatment_value"]}

REACHES_M1: dict[str, dict[str, dict]] = {
    "tfl-demographics": {
        **_SETS_AND_GROUPS,
        "tfl.quantile.definition": {
            "when": {"decision": "tfl.demog.stats", "is": ["with_quartiles"]},
            "note": "the median of a group is the same by both definitions; only a table "
                    "that shows the quartiles reads the definition"},
        "tfl.pvalue.format": {
            "when": {"none_of": [{"decision": "tfl.tests.include", "is": ["none"]}]},
            "note": "a table without tests shows no p-value"},
    },
    "tfl-ae-summary": _AE_SUMMARY,
    "tfl-ae-soc-pt": _AE_SOC_PT,
    "tfl-vitals-by-visit": {
        **_SETS_AND_GROUPS,
        "bds.eot.record": {
            "when": _SHOWS_END_OF_TREATMENT,
            "note": "the end-of-treatment record stands in the visit End of Treatment "
                    "only; a table that does not show that visit does not read the rule"},
        "bds.unscheduled.use": {
            "when": {"none_of": [{"all_of": [
                {"decision": "bds.baseline.rule", "is": ["scheduled_baseline_visit"]},
                {"decision": "bds.window.table", "is": ["nominal_visit"]},
                {"any_of": [
                    {"decision": "bds.eot.record", "is": ["last_analysis_visit", "none"]},
                    {"none_of": [_SHOWS_END_OF_TREATMENT]}]}]}]},
            "note": "a record of an unscheduled visit is no baseline under a scheduled "
                    "baseline visit, has no analysis visit under nominal visits, and is "
                    "repeated at End of Treatment only by the last value on treatment, "
                    "in a table that shows that visit"},
        # The rows of the amendment of gen-2c (the third writing of the m1 kits): what
        # the table reads of the treatment end and of the study day, ADVS of
        # open-default@3.
        "trt.end.source": {
            "when": {"all_of": [_SHOWS_END_OF_TREATMENT, _LAST_ON_TREATMENT]},
            "note": "the treatment end date is read only by the end-of-treatment record "
                    "last_on_treatment_value (ADVS _EOTCAND: on or before TRTEDT), which "
                    "stands in the visit End of Treatment only"},
        "disp.status.record": {
            "when": {"all_of": [_SHOWS_END_OF_TREATMENT, _LAST_ON_TREATMENT, {
                "decision": "trt.end.source", "is": ["ds_date_when_ex_missing"]}]},
            "note": "the end-of-study date reaches the table only as the treatment end "
                    "date of a subject without an exposure end date "
                    "(ds_date_when_ex_missing), read by the last value on treatment in "
                    "the visit End of Treatment"},
        "date.studyday.origin": {
            "when": {"none_of": [{"all_of": [
                {"decision": "bds.window.table", "is": ["nominal_visit"]},
                {"decision": "bds.window.tiebreak", "is": ["last_record"]}]}]},
            "note": "the study day (ADY) places a record in a window and gives its "
                    "distance from the target day (_AWDIFF); under nominal visits a "
                    "record takes its visit, and last_record keeps the latest by date"},
    },
}


def tables(version: int) -> dict[str, dict[str, dict]]:
    """`REACHES_M1` for a kit of catalog `version`: `REACHES_M1` itself up to catalog@4, and
    from a later version, in each family whose table has the randomized set (a row of
    pop.randomized.rule), each row of `probes.overlay` in place of its entry's."""
    changed = probes.overlay(version)
    if not changed:
        return REACHES_M1
    found = {}
    for family, table in REACHES_M1.items():
        if "pop.randomized.rule" in table:
            table = {entry_id: changed.get(entry_id, row) for entry_id, row in table.items()}
        found[family] = table
    return found


def condition(family: str, entry_id: str, version: int) -> dict:
    """The row under which an output of the family can show a difference between the
    alternatives of an entry, when the output reads the decision, for a kit of catalog
    `version`."""
    return tables(version).get(family, {}).get(entry_id, {"when": ALWAYS})


def claimed(family: str, entry_id: str, values: dict[str, dict], parameters: dict,
            version: int) -> bool:
    """Whether the output of `family` can show a difference between some alternatives of
    the entry under the view `values` of the vector, given that it reads the decision, for
    a kit of catalog `version`: the condition of the row or of one of its pairs holds."""
    row = condition(family, entry_id, version)
    return any(probes.holds(when, values, parameters)
               for when in (row["when"], *(item["when"] for item in row.get("pairs", ()))))


def problems(catalog: catalogs.Catalog) -> list[str]:
    """Why a row of the tables of the catalog's version (`tables`) does not fit it: an entry
    it is a row of, or a decision a condition names, that is no entry; an alternative or a
    slot that the decision has not, a pair of the row among them; a family that is no unit;
    a row without a note."""
    found = []
    for family, table in tables(int(catalog.version)).items():
        if family not in catalog.units:
            found.append(f"{family}: no unit of the catalog")
        found += row_problems(catalog, family, table)
    return found


def row_problems(catalog: catalogs.Catalog, family: str, table: dict[str, dict]) -> list[str]:
    """Why a row of one family's table does not fit the catalog (`problems`)."""
    found = []

    def condition(where: str, when: dict) -> None:
        for key in ("all_of", "any_of", "none_of"):
            for item in when.get(key, ()):
                condition(where, item)
        if "decision" not in when:
            return
        entry = catalog.entries.get(when["decision"])
        if entry is None:
            found.append(f"{where}: no entry {when['decision']}")
            return
        names = {alternative.id for alternative in entry.alternatives}
        found.extend(f"{where}: {entry.id} has no alternative {name}"
                     for name in when["is"] if name not in names)
        if "slot" in when and not any(
                when["slot"] in {slot.name for slot in alternative.slots}
                for alternative in entry.alternatives if alternative.id in when["is"]):
            found.append(f"{where}: {entry.id} has no slot {when['slot']} in {when['is']}")

    for entry_id, row in table.items():
        where = f"{family}, {entry_id}"
        entry = catalog.entries.get(entry_id)
        if entry is None:
            found.append(f"{where}: no entry of the catalog")
        if not row["when"].get("always") and not row.get("note"):
            found.append(f"{where}: a row that limits a claim names no premise (note)")
        condition(where, row["when"])
        for item in row.get("pairs", ()):
            if entry is not None:
                names = {alternative.id for alternative in entry.alternatives}
                found.extend(f"{where}: {entry_id} has no alternative {name}"
                             for name in item["between"] if name not in names)
            condition(where, item["when"])
    return found
