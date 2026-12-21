"""Version 4 (catalog@4, open-default@4) on the tiny study with seven more subjects: which
subjects ADSL holds (pop.adsl.subjects, ADR-029, decision 5; issue #36).

The gate check "yamaa run" shows that every alternative runs on the tiny study, where the
four rules hold nearly the same subjects. These cases show that each rule holds the subjects
its statement names, and they compare the subjects, never their count: two of the rules hold
eight subjects here, and not the same eight.

    S1  randomized, dosed, a disposition event
    S2  dosed, a disposition event; no record RANDOMIZED
    S3  no disposition record and no dose (an adverse event only)
    S4  dosed without a randomization, a disposition event
    S5  a screen failure: DM.ARMNRS and a disposition event say so; never dosed
    S6  nothing yet: no arm, no disposition record, no dose
    S7  randomized, never dosed, a disposition event (left the study)
    S8  failed screening once (a disposition event), then randomized; not dosed yet
    S9  a screen failure by the disposition event alone (DM gives no reason)
    S10 randomized, nothing else yet: no disposition event and no dose
    S11 a screen failure by the disposition event alone, as S9

S5 is the probe screen_failure_never_dosed and S6 the probe
subject_without_disposition_or_dose of the catalog: together they separate every pair of the
four rules. S11 makes exclude_screen_failures and disposition_or_dosed hold as many subjects.
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from specfirst.compile import checks, tiny
from specfirst.compile import house as house_module
from specfirst.compile.compiler import compile_decisions, relative_reference

PAIR = ("catalog@4", "open-default@4")
ENTRY = "pop.adsl.subjects"
EVENT, MILESTONE = "DISPOSITION EVENT", "PROTOCOL MILESTONE"
EVERYONE = {f"S{number}" for number in range(1, 12)}
HELD = {
    "all_dm": EVERYONE,
    "exclude_screen_failures": EVERYONE - {"S5", "S9", "S11"},
    "disposition_or_dosed": EVERYONE - {"S3", "S6", "S10"},
    "randomized_or_dosed": EVERYONE - {"S3", "S5", "S6", "S9", "S11"},
}
# The arm codes that are no planned arm, each in the three spellings the house reads.
SCREEN_FAILURE_CODES = ("SCRNFAIL", "Scrnfail", "scrnfail")
NO_ARM_CODES = SCREEN_FAILURE_CODES + ("NOTASSGN", "Notassgn", "notassgn")


def more_subjects() -> dict[str, pa.Table]:
    """The tiny study with S5 to S11."""
    tables = tiny.tables()
    dm = tables["dm"].to_pylist()

    def subject(number: int, **changes) -> dict:
        return {**dm[0], "USUBJID": f"S{number}", "SUBJID": str(number), "RFSTDTC": None,
                "RFXSTDTC": None, **changes}

    no_arm = {"ARM": None, "ARMCD": None, "ACTARM": None}
    dm += [subject(5, **no_arm, ARMNRS="SCREEN FAILURE"), subject(6, **no_arm), subject(7),
           subject(8), subject(9, **no_arm),
           subject(10, ARM="Placebo", ARMCD="PBO", ACTARM=None), subject(11, **no_arm)]
    ds = tables["ds"].to_pylist()

    def record(usubjid: str, seq: int, category: str, term: str, date: str) -> dict:
        return {**ds[0], "USUBJID": usubjid, "DSSEQ": seq, "DSCAT": category,
                "DSSCAT": "STUDY PARTICIPATION" if category == EVENT else None,
                "DSDECOD": term, "DSSTDTC": date}

    ds += [record("S5", 1, EVENT, "SCREEN FAILURE", "2024-03-02"),
           record("S7", 1, MILESTONE, "RANDOMIZED", "2024-03-09"),
           record("S7", 2, EVENT, "WITHDRAWAL BY SUBJECT", "2024-03-10"),
           record("S8", 1, EVENT, "SCREEN FAILURE", "2024-02-01"),
           record("S8", 2, MILESTONE, "RANDOMIZED", "2024-03-11"),
           record("S9", 1, EVENT, "SCREEN FAILURE", "2024-03-03"),
           record("S10", 1, MILESTONE, "RANDOMIZED", "2024-03-12"),
           record("S11", 1, EVENT, "SCREEN FAILURE", "2024-03-04")]
    vs = tables["vs"].to_pylist()
    vs += [{**vs[0], "USUBJID": "S5", "VSSEQ": 1}, {**vs[0], "USUBJID": "S6", "VSSEQ": 1}]
    return {**tables,
            "dm": pa.Table.from_pylist(dm, schema=tables["dm"].schema),
            "ds": pa.Table.from_pylist(ds, schema=tables["ds"].schema),
            "vs": pa.Table.from_pylist(vs, schema=tables["vs"].schema)}


def before_armnrs(code: str = "Scrnfail"):
    """The same study in an SDTM without ARMNRS: S5 has the planned arm code `code` (the
    CDISC pilot writes Scrnfail) and no disposition record. A change of the tables, named
    for the build's cache."""
    def change(tables: dict) -> dict:
        dm = [{**row, **({"ARMCD": code, "ARM": "Screen Failure"}
                         if row["USUBJID"] == "S5" else {})}
              for row in tables["dm"].to_pylist()]
        ds = [row for row in tables["ds"].to_pylist() if row["USUBJID"] != "S5"]
        return {**tables,
                "dm": pa.Table.from_pylist(dm, schema=tables["dm"].schema).drop_columns(
                    ["ARMNRS"]),
                "ds": pa.Table.from_pylist(ds, schema=tables["ds"].schema)}

    change.__name__ = f"before_armnrs_{code}"
    return change


def without_randomization(code: str = "Scrnfail"):
    """The study without ARMNRS and without any record RANDOMIZED, as the CDISC pilot is: the
    fixed rule randomized_subject then reads the planned arm code, `code` for S5."""
    def change(tables: dict) -> dict:
        tables = before_armnrs(code)(tables)
        ds = [row for row in tables["ds"].to_pylist() if row["DSDECOD"] != "RANDOMIZED"]
        return {**tables, "ds": pa.Table.from_pylist(ds, schema=tables["ds"].schema)}

    change.__name__ = f"without_randomization_{code}"
    return change


def screen_failure_of_another_category(tables: dict) -> dict:
    """A plant: the SCREEN FAILURE record of S9 in the category OTHER EVENT, which is no
    disposition event."""
    ds = [{**row, **({"DSCAT": "OTHER EVENT", "DSSCAT": None} if row["USUBJID"] == "S9"
                     else {})} for row in tables["ds"].to_pylist()]
    return {**tables, "ds": pa.Table.from_pylist(ds, schema=tables["ds"].schema)}


@pytest.fixture(scope="module")
def standard(root):
    catalog, house = house_module.load_pair(root, *PAIR)
    return catalog, house, checks.base_vector(catalog, house)


@pytest.fixture(scope="module")
def build(standard, tmp_path_factory):
    """Compile the base vector with one rule of pop.adsl.subjects, run it on the study and
    return the compiled specs and the rows of each dataset, or the problems of the first run
    that fails."""
    catalog, house, base = standard
    built: dict[tuple, dict] = {}

    def run(rule: str, change=None, known: bool = False) -> dict:
        key = (rule, getattr(change, "__name__", None), known)
        if key in built:
            return built[key]
        folder = tmp_path_factory.mktemp("tiny4")
        tables = more_subjects()
        if change is not None:
            tables = change(tables)
        (folder / "sdtm").mkdir()
        for domain, table in tables.items():
            pq.write_table(table, folder / "sdtm" / f"{domain}.parquet")
        records = [{**r, "value": {"rule": rule}} if r["id"] == ENTRY else r for r in base]
        sdtm = ({stem: table.column_names for stem, table in tables.items()} if known
                else None)
        compiled = compile_decisions(
            catalog, house, records, relative_reference(house.directory, folder / "spec" / "adam"),
            sdtm_dir="../../sdtm", adam_dir="../../adam", sdtm=sdtm, allow_proposed=True)
        compiled.write(folder / "spec")
        (folder / "adam").mkdir()
        rows: dict = {"compiled": compiled}
        for dataset in compiled.datasets:
            problems = checks.yamaa_run(folder / "spec" / "adam" / f"{dataset.lower()}.yaml")
            if problems:
                rows = {"compiled": compiled, "problems": problems, "dataset": dataset}
                break
            rows[dataset] = pq.read_table(
                folder / "adam" / f"{dataset.lower()}.parquet").to_pylist()
        built[key] = rows
        return rows

    return run


def subjects(rows: list[dict]) -> set[str]:
    return {row["USUBJID"] for row in rows}


def test_the_default_of_the_house_is_every_subject_of_dm(standard):
    _, _, base = standard
    assert next(r for r in base if r["id"] == ENTRY)["value"] == {"rule": "all_dm"}


@pytest.mark.parametrize("rule", sorted(HELD))
def test_adsl_holds_the_subjects_its_rule_names(build, rule):
    found = build(rule)
    assert "problems" not in found, found.get("problems")
    adsl = found["ADSL"]
    assert subjects(adsl) == HELD[rule]
    assert len(adsl) == len(HELD[rule])  # one record per subject


def test_two_rules_hold_the_same_number_of_other_subjects():
    """Why the probes are read as subjects: a count cannot tell these two rules apart."""
    one, other = HELD["exclude_screen_failures"], HELD["disposition_or_dosed"]
    assert len(one) == len(other) == 8 and one != other
    assert [len(HELD[rule]) for rule in HELD] == [11, 8, 8, 6]
    # The two probe subjects separate every pair of the four rules between them.
    for first in HELD:
        for second in HELD:
            if first < second:
                assert ("S5" in HELD[first]) != ("S5" in HELD[second]) or \
                       ("S6" in HELD[first]) != ("S6" in HELD[second]), (first, second)


def test_s10_is_the_third_probe_of_catalog_5_and_separates_its_pairs(root):
    """catalog@5's probe randomized_without_disposition_or_dose (ADR-051, decision 3b) is
    S10: randomized, no disposition event and no dose. The pairs its recipe claims are the
    pairs of rules of which one holds S10 and the other does not (the fragments of
    pop.adsl.subjects are those of catalog@4: tests/unit/test_catalog5.py)."""
    catalog = house_module.load_pair(root, "catalog@5", "open-default@5")[0]
    claimed = catalog.probes["randomized_without_disposition_or_dose"]["separates"][ENTRY]
    rules = list(HELD)
    assert {tuple(pair) for pair in claimed} == {
        (first, second) for n, first in enumerate(rules) for second in rules[n + 1:]
        if ("S10" in HELD[first]) != ("S10" in HELD[second])}


def test_subjects_every_rule_holds_and_what_the_rule_leaves_alone(build):
    """A subject dosed without a randomization (S4) and a randomized subject who is never
    dosed and has left the study (S7) are records under every rule. The rule sets no flag:
    the randomized and the safety flags of a subject are the same under every rule that
    holds the subject."""
    flags: dict[str, set] = {}
    for rule in HELD:
        for row in build(rule)["ADSL"]:
            flags.setdefault(row["USUBJID"], set()).add((row["RANDFL"], row["SAFFL"]))
    assert all({"S4", "S7"} <= held for held in HELD.values())
    assert all(len(found) == 1 for found in flags.values()), flags
    assert flags["S4"] == {("N", "Y")} and flags["S7"] == {("Y", "N")}
    assert flags["S5"] == {("N", "N")}  # a record of ADSL with every flag N


def test_a_subject_who_failed_screening_once_and_was_randomized_is_no_screen_failure(build):
    assert "S8" in subjects(build("exclude_screen_failures")["ADSL"])
    assert "S9" not in subjects(build("exclude_screen_failures")["ADSL"])


def test_a_screen_failure_is_a_disposition_event(build):
    """The record SCREEN FAILURE that makes a screen failure is a disposition event (DSCAT
    DISPOSITION EVENT). Planted: the record of S9 in another category; S9 is then no screen
    failure, and has no disposition event of the study either."""
    found = build("exclude_screen_failures", screen_failure_of_another_category)
    assert "problems" not in found, found.get("problems")
    assert subjects(found["ADSL"]) == HELD["exclude_screen_failures"] | {"S9"}
    found = build("disposition_or_dosed", screen_failure_of_another_category)
    assert subjects(found["ADSL"]) == HELD["disposition_or_dosed"] - {"S9"}


@pytest.mark.parametrize("rule", sorted(HELD))
def test_the_later_datasets_hold_only_subjects_of_adsl(build, rule):
    """ADAE and ADVS hold no record of a subject that ADSL does not hold: S3 has an adverse
    event, S5 and S6 have a vital signs record."""
    found = build(rule)
    assert "problems" not in found, found.get("problems")
    held = HELD[rule]
    assert subjects(found["ADAE"]) == {"S1", "S2", "S3"} & held
    assert subjects(found["ADVS"]) == {"S1", "S2", "S5", "S6"} & held


@pytest.mark.parametrize("code", SCREEN_FAILURE_CODES)
def test_without_armnrs_a_screen_failure_is_known_by_its_arm_code(build, standard, code):
    """An SDTM before ARMNRS: the layer of the house reads the arm code, written SCRNFAIL,
    Scrnfail or scrnfail. The compile must know the columns of the SDTM to include the layer."""
    _, house, _ = standard
    found = build("exclude_screen_failures", before_armnrs(code), known=True)
    assert "problems" not in found, found.get("problems")
    assert subjects(found["ADSL"]) == HELD["exclude_screen_failures"]
    entry = found["compiled"].files["adam/adsl.yaml"]
    assert "adsl-without-armnrs.yaml" in entry
    assert house.adam["ADSL"]["without"] == {"DM.ARMNRS": "adam/adsl-without-armnrs.yaml"}
    # With ARMNRS in DM the layer is not included, and the arm code decides nothing.
    with_reason = build("exclude_screen_failures", None, known=True)
    assert "adsl-without-armnrs.yaml" not in with_reason["compiled"].files["adam/adsl.yaml"]
    assert subjects(with_reason["ADSL"]) == HELD["exclude_screen_failures"]


def test_the_arm_code_not_assigned_is_no_screen_failure(build):
    """Without ARMNRS, NOTASSGN says the subject has no arm, not that it failed screening."""
    found = build("exclude_screen_failures", before_armnrs("NOTASSGN"), known=True)
    assert subjects(found["ADSL"]) == HELD["exclude_screen_failures"] | {"S5"}


@pytest.mark.parametrize("code", NO_ARM_CODES)
def test_an_arm_code_that_is_no_arm_is_no_randomization(build, code):
    """pop.randomized.rule, randomized_subject: in a study without a record RANDOMIZED, an
    arm code SCRNFAIL or NOTASSGN in any of its three spellings is no randomization (#36; the
    CDISC pilot writes Scrnfail, and version 3 counts its 52 screen failures as randomized).
    Each spelling is planted, so a spelling left out of the rule fails."""
    found = build("all_dm", without_randomization(code), known=True)
    assert "problems" not in found, found.get("problems")
    randfl = {row["USUBJID"]: row["RANDFL"] for row in found["ADSL"]}
    assert randfl["S5"] == "N"
    assert (randfl["S6"], randfl["S10"]) == ("N", "Y")


def test_adsl_waits_for_the_decision(standard):
    """Without a value of pop.adsl.subjects no subject is a record of ADSL: in the pending
    mode the whole dataset waits, and with it what reads it."""
    catalog, house, base = standard
    records = [r for r in base if r["id"] != ENTRY]
    compiled = compile_decisions(catalog, house, records, "../house", pending=True,
                                 allow_proposed=True)
    assert "adam:ADSL" in compiled.pending[(ENTRY, "mod-populations")]
    assert "ADSL" not in compiled.datasets
    # With the decision nothing waits.
    assert compile_decisions(catalog, house, base, "../house", pending=True,
                             allow_proposed=True).pending == {}
