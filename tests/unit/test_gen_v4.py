"""The generator on version 4 (catalog@4, open-default@4; catalog-4d, part 4d2).

What version 4 adds to the slice: the entry pop.adsl.subjects, which subjects ADSL
holds (four rules; ADR-029, decision 5), with its two probes, a screen failure who is
never dosed and a subject without a disposition event, a randomization or a dose; and
the fixed rule randomized_subject of pop.randomized.rule reads the arm codes SCRNFAIL
and NOTASSGN in three spellings. Each new probe is planted, found again in the SDTM,
missed when undone (rule R5), and read by the reference as the catalog says.
"""

from __future__ import annotations

import copy

import pytest

from specfirst.compile import house as houses
from specfirst.gen import (
    decisions,
    gold,
    pgfix,
    present,
    probes,
    reference,
    reference_socpt,
    sdtm,
    study,
)
from specfirst.gen import design as designs
from specfirst.gen.rng import Stream

# The seed of test_gen_v3: its design has an efficacy set, so every entry of the slice applies.
SEED = "gen-v3-a"
RULES = ("all_dm", "exclude_screen_failures", "disposition_or_dosed", "randomized_or_dosed")
FAILED = "screen_failure_never_dosed"
WAITING = "subject_without_disposition_or_dose"


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@4", "open-default@4")


@pytest.fixture(scope="module")
def design(pair):
    return pgfix.sample(SEED, study.catalog_label(pair[0]))


@pytest.fixture(scope="module")
def made(pair, design):
    catalog, house = pair
    parameters = probes.Parameters.of(design)
    values = decisions.sample(catalog, house, design, parameters.as_record(),
                              Stream(SEED, "decisions", designs.study_id(design), 0))
    people, log = study.simulate(design, catalog, SEED, "twin", values=values)
    return values, log, sdtm.build(design, people)


def logged(log: list[dict], probe: str) -> dict:
    return next(record for record in log if record["probe"] == probe)


def person(tables: dict, values: dict, subject: str, version: int = 4) -> reference.Person:
    return next(p for p in reference.people(tables, values, version) if p.usubjid == subject)


def held(tables: dict, values: dict, subject: str) -> dict[str, bool]:
    return {rule: person(tables, {**values, "pop.adsl.subjects": {"rule": rule}},
                         subject).in_adsl for rule in RULES}


def test_reaches_has_a_row_for_every_entry_of_the_slice_of_version_4(pair, design):
    assert set(probes.REACHES) == {e.id for e in probes.slice_entries(pair[0], design)}
    assert {FAILED, WAITING} <= set(probes.needed(pair[0], design))


def test_no_output_of_the_slice_tells_the_rules_of_adsl_apart(pair, design):
    # The safety set and the sets within it hold dosed subjects, whom every rule holds; the
    # four rules differ in ADSL (ADR-029, decision 5: separated at dataset level).
    assert probes.REACHES["pop.adsl.subjects"]["when"] == {"never": True}
    # The row claims no more than holds: the one case it leaves out (the base session).
    assert probes.REACHES["pop.adsl.subjects"]["note"].startswith(
        "never on the slice's studies: the rules differ on the randomized set only for a "
        "randomized subject never dosed and without a disposition event")
    assert probes.alternatives_of(pair[0].entry("pop.adsl.subjects"), design) == list(RULES)


def test_no_output_of_m1_tells_the_rules_of_adsl_apart():
    """Every table of a kit of the scope m1 reads pop.adsl.subjects (a decision of
    mod-populations); an entry a family's table does not name is claimed there, so a kit of
    m1 over catalog@4 was not written (its twin cannot separate the rules). The row says
    never, on the same exact case as the slice's (SME-131)."""
    from specfirst.gen import reaches

    for family, table in reaches.REACHES_M1.items():
        row = table["pop.adsl.subjects"]
        assert row["when"] == {"never": True}, family
        assert row["note"].startswith(
            "never on the studies of m1: the rules differ on the randomized set only for a "
            "randomized subject never dosed and without a disposition event"), family


def test_the_twin_carries_the_new_probes_and_covers_every_pair(pair, design, made):
    _, log, tables = made
    pairs, checked, problems = present.coverage(pair[0], design, log, tables)
    assert problems == [] and checked == len(probes.needed(pair[0], design))
    for probe in (FAILED, WAITING):
        record = logged(log, probe)
        assert len(record["subjects"]) == 1
        assert present.find(record, tables, design) == []


def test_the_reference_holds_the_probes_as_the_catalog_says(made):
    values, log, tables = made
    failed = logged(log, FAILED)["subjects"][0]
    waiting = logged(log, WAITING)["subjects"][0]
    assert held(tables, values, failed) == {
        "all_dm": True, "exclude_screen_failures": False, "disposition_or_dosed": True,
        "randomized_or_dosed": False}
    assert held(tables, values, waiting) == {
        "all_dm": True, "exclude_screen_failures": True, "disposition_or_dosed": False,
        "randomized_or_dosed": False}


def test_every_rule_holds_a_dosed_subject_and_a_randomized_one_who_left(made):
    values, log, tables = made
    dosed = logged(log, "dosed_but_not_randomized")["subjects"][0]
    never = logged(log, "randomized_never_dosed")["subjects"][0]
    assert set(held(tables, values, dosed).values()) == {True}
    assert set(held(tables, values, never).values()) == {True}


def test_a_subject_adsl_does_not_hold_is_in_no_analysis_set(made):
    values, log, tables = made
    never = logged(log, "randomized_never_dosed")["subjects"][0]
    tables = copy.deepcopy(tables)
    # Before the disposition event: a randomization is a protocol milestone.
    tables["DS"] = [r for r in tables["DS"]
                    if not (r["USUBJID"] == never and r["DSCAT"] == "DISPOSITION EVENT")]
    values = {**values, "pop.randomized.rule": {"rule": "all_randomized"}}
    kept = person(tables, {**values, "pop.adsl.subjects": {"rule": "all_dm"}}, never)
    left = person(tables, {**values, "pop.adsl.subjects": {"rule": "disposition_or_dosed"}},
                  never)
    assert (kept.in_adsl, kept.randomized, kept.in_randomized) == (True, True, True)
    assert (left.in_adsl, left.randomized, left.in_randomized) == (False, True, False)


def test_a_screen_failure_without_armnrs_is_read_by_its_arm_code(made):
    values, log, tables = made
    failed = logged(log, FAILED)["subjects"][0]
    tables = copy.deepcopy(tables)
    for row in tables["DM"]:
        row.pop("ARMNRS")
        if row["USUBJID"] == failed:
            row["ARMCD"] = "Scrnfail"
    tables["DS"] = [r for r in tables["DS"]
                    if not (r["USUBJID"] == failed and r["DSDECOD"] == "SCREEN FAILURE")]
    assert held(tables, values, failed)["exclude_screen_failures"] is False
    for row in tables["DM"]:
        if row["USUBJID"] == failed:
            row["ARMCD"] = None
    assert held(tables, values, failed)["exclude_screen_failures"] is True


def test_randomized_subject_reads_three_spellings_from_version_4(made):
    values, log, tables = made
    failed = logged(log, FAILED)["subjects"][0]
    tables = copy.deepcopy(tables)
    # Without a randomization record in the study the planned arm code decides.
    tables["DS"] = [r for r in tables["DS"] if r["DSDECOD"] != "RANDOMIZED"]
    for code in ("Scrnfail", "scrnfail", "Notassgn", "notassgn"):
        for row in tables["DM"]:
            if row["USUBJID"] == failed:
                row["ARMCD"] = code
        assert person(tables, values, failed, version=4).randomized is False, code
        assert person(tables, values, failed, version=3).randomized is True, code


def test_a_vector_of_version_3_holds_every_subject_of_dm(made):
    values, log, tables = made
    old = {key: value for key, value in values.items() if key != "pop.adsl.subjects"}
    assert all(p.in_adsl for p in reference.people(tables, old, 3))


def _dosed(tables, record):
    subject = record["subjects"][0]
    tables["EX"].append({**tables["EX"][0], "USUBJID": subject, "EXSEQ": 1})


def _event(tables, record):
    subject = record["subjects"][0]
    first = next(r for r in tables["DS"] if r["USUBJID"] == subject)
    tables["DS"].append({**first, "DSSEQ": 9, "DSCAT": "DISPOSITION EVENT",
                         "DSDECOD": "WITHDRAWAL BY SUBJECT"})


def _not_failed(tables, record):
    for row in tables["DM"]:
        if row["USUBJID"] == record["subjects"][0]:
            row["ARMNRS"] = "NOT ASSIGNED"


UNDO = {FAILED: [_dosed, _not_failed], WAITING: [_dosed, _event]}


@pytest.mark.parametrize("probe,undo", [(probe, undo) for probe, undos in sorted(UNDO.items())
                                        for undo in undos],
                         ids=lambda item: item if isinstance(item, str) else item.__name__)
def test_a_new_probe_undone_in_the_data_is_missed(design, made, probe, undo):
    _, log, tables = made
    record = logged(log, probe)
    tables = copy.deepcopy(tables)
    undo(tables, record)
    assert present.find(record, tables, design) != []


# catalog@4's example of the threshold (probes.yaml, term_at_display_threshold): 6, 4 and 3
# subjects of three arms of 100 at a threshold of 5.
EXAMPLE = [(6, 100), (4, 100), (3, 100)]


def test_the_threshold_over_all_arms_together_hides_a_term_one_arm_shows():
    def rule(name):
        return reference_socpt.threshold({"tfl.ae.socpt.threshold": {"rule": name,
                                                                     "percent": 5}})
    assert reference_socpt.shown(rule("min_percent_any_arm"), EXAMPLE) is True
    assert reference_socpt.shown(rule("min_percent_overall"), EXAMPLE) is False   # 13 of 300
    assert reference_socpt.shown(None, EXAMPLE) is True
    assert reference_socpt.shown(rule("min_percent_overall"), [(10, 100), (5, 100)]) is True
    # At full precision: 15 of 300 is exactly 5 percent, shown; 14 of 281 is not.
    assert reference_socpt.shown(rule("min_percent_overall"), [(9, 100), (6, 200)]) is True
    assert reference_socpt.shown(rule("min_percent_overall"), [(14, 281)]) is False
    assert reference_socpt.shown(rule("min_percent_overall"), [(0, 0)]) is False



# catalog@4's tfl.columns.arms: the columns are the planned arms; a planned arm that no
# subject entered is still a column, with N = 0 (review F6 of catalog-4d1). The reference
# reads it as the build does (gen.gold.planned_values).


def emptied(made, design):
    """The twin without an exposure record of the subjects planned for the highest dose,
    on the safety set by planned treatment: the arm has subjects in ADSL and none in the
    set. Returns the tables, the vector, the arms and the arm's names."""
    values, _, tables = made
    vector = {**values, "tfl.population": {"rule": "safety"},
              "pop.safety.rule": {"rule": "at_least_one_dose"},
              "pop.safety.grouping": {"rule": "planned"},
              "pop.adsl.subjects": {"rule": "all_dm"},
              "trt.planned.source": {"rule": "dm_arm"},
              "tfl.columns.total": {"rule": "all_arms"}}
    arms = reference.arms_from(gold.arms_of(design, vector))
    arm = next(a for a in arms if a.code == designs.dose_order(design)[-1])
    tables = copy.deepcopy(tables)
    left = {row["USUBJID"] for row in tables["DM"] if row["ARM"] in arm.names}
    assert left
    tables["EX"] = [row for row in tables["EX"] if row["USUBJID"] not in left]
    return tables, vector, arms, arm


def sized(found) -> dict[str, int]:
    _, groups, sizes = found
    return dict(zip([name for name, _ in groups], sizes, strict=True))


def test_the_columns_are_the_planned_arms_from_version_4(made, design):
    tables, vector, arms, arm = emptied(made, design)
    old = sized(reference.columns(tables, vector, arms, version=3))
    new = sized(reference.columns(tables, vector, arms, version=4))
    assert not set(old) & set(arm.names)
    # The arm's subjects name it in ADSL: their value heads a column of 0.
    assert [name for name in new if name in arm.names] == [arm.label]
    assert new[arm.label] == 0 and set(new) == set(old) | {arm.label}
    assert all(new[name] == old[name] for name in old)
    # In the protocol's order, the total last.
    assert list(new)[:-1] == reference.column_order(list(new)[:-1], arms,
                                                    vector["tfl.columns.arms"]["rule"])
    assert list(new)[-1] == reference.TOTAL_LABEL


def test_an_arm_nobody_entered_is_headed_by_the_protocols_name(made, design):
    tables, vector, arms, arm = emptied(made, design)
    for row in tables["DM"]:   # nobody entered the arm: no subject is planned for it
        if row["ARM"] in arm.names:
            row["ARM"] = row["ARMCD"] = ""
    new = sized(reference.columns(tables, vector, arms, version=4))
    assert new[arm.label] == 0
    with pytest.raises(reference.CannotCalculate):   # the list of members: no arms
        reference.columns({**tables, "EX": []}, vector, [], version=4)


def test_an_empty_set_gives_every_arm_a_column_of_zero_from_version_4(made, design):
    _, vector, arms, _ = emptied(made, design)
    tables = {**made[2], "EX": []}
    with pytest.raises(reference.CannotCalculate):
        reference.columns(tables, vector, arms, version=3)
    new = sized(reference.columns(tables, vector, arms, version=4))
    assert len(new) == len(arms) + 1 and set(new.values()) == {0}
    found = reference.table(tables, vector, arms, version=4)
    # A count of zero over no subject: "0", or "0 " where the percent is always shown (the
    # house's cell shows the missing percent as ""; BACKLOG i42.empty-column-cell).
    zero = reference.cell_text(0, 0, vector)
    assert zero in ("0", "0 ")
    assert found is None or all(set(cells) == {zero} for _, cells in found.rows)



# Review F11 of catalog-4d1: plant_vitals.treatment_ends reads the records with a dose by the
# rule of the study's catalog (reference.dosed), not catalog@3's rule record by record.


def test_the_treatment_end_reads_the_rule_of_the_catalog():
    from specfirst.gen import plant_vitals

    rows = [{"USUBJID": "S-1", "EXSEQ": n, "EXTRT": "VEHICLE", "EXDOSE": 0.0,
             "EXSTDTC": f"2024-01-0{2 * n - 1}", "EXENDTC": f"2024-01-0{2 * n}"}
            for n in (1, 2)]
    tables = {"DM": [{"USUBJID": "S-1", "RFXSTDTC": "2024-01-01", "RFXENDTC": "2024-01-04"}],
              "EX": rows, "DS": []}
    ends = {version: plant_vitals.treatment_ends(present.Data(tables, version), "S-1", {},
                                                 None)
            for version in (3, 4)}
    # A zero-dose control under another name: no dose by catalog@3's rule, a dose by catalog@4's.
    assert ends[3]["last_ex_end_date"] is None and ends[3]["last_ex_start_date"] is None
    assert str(ends[4]["last_ex_end_date"]) == "2024-01-04"
    assert str(ends[4]["last_ex_start_date"]) == "2024-01-03"
