"""P4 over every output of a kit of the scope m1 (`verify.mutate_outputs`, ADR-048 decision 7),
without a build: a stand-in for `gold.Workbench` gives each output a grid that follows one
decision of the vector, so that the matrix logic meets each case. Each defect P4 must report
is planted (rule R5): a pair the claiming output does not separate, an output that does not
read the decision and changes, an output whose condition says it cannot differ and that
differs, and a build that fails for a reason that is not a refusal. A refusal by a
verification of `verify.REFUSALS` separates; a variant the engines refuse under the bound of
test.fisher.exact is not computed and never separates (ADR-048, decision 7 as amended of
gen-2c). The coverage of a matrix (`verify.p4_coverage`)
fails on a P4 over the empty set of decisions, on one that leaves out a decision an output
reads, and on a summary that counts other decisions."""

from __future__ import annotations

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.gen import decisions, gold, kits, scopes, study, verify

DECISION = ("tfl.ae.socpt.counts", "tfl-ae-soc-pt")
OUTPUTS = {"tfl-ae-soc-pt": "Out_AESOCPT", "tfl-demographics": "Out_DM"}


@pytest.fixture(scope="module")
def kit(root):
    catalog = catalogs.load(catalogs.default_dir(root))
    house = houses.load(houses.default_dir(root))
    seed = kits.kit_seed("gen-1b", 1)
    scenario = decisions.m1_scenario(0)
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario, "m1")
    vector = kits.draw_vector(catalog, house, design, seed, "train", scenario["values"])
    return catalog, house, design, scopes.records_of(vector, catalog)


def _grid(text: str) -> dict:
    return {"columns": [{"label": "A"}],
            "rows": [{"label": "Any", "cells": [{"text": text}]}]}


class Bench:
    """A stand-in for gold.Workbench: the grids follow the value of `DECISION`."""

    shows = None   # (value of the decision) -> {output ID: grid} or an exception

    def __init__(self, *args, **options):
        self.runs = 0

    def show(self, records, arms):
        value = next(r["value"] for r in records if (r["id"], r["unit"]) == DECISION)
        made = type(self).shows(value["rule"])
        if isinstance(made, Exception):
            raise made
        return type("Shown", (), {"grids": made})()


def _run(root, kit, monkeypatch, shows, by_output=None, reach_tables=None,
         variant_reads=None):
    catalog, house, design, records = kit
    Bench.shows = staticmethod(shows)
    monkeypatch.setattr(gold, "Workbench", Bench)
    name = gold.decision_id({"id": DECISION[0], "unit": DECISION[1]}, catalog)
    if by_output is None:
        by_output = {name: {"Out_AESOCPT": ["adam:ADAE.AEDECOD"]}}
    log = [{"data": "twin", "parameters": {}}]
    return verify.mutate_outputs(
        root, catalog, house, root, "twin", design, records, by_output, OUTPUTS, log, root,
        reach_tables=reach_tables, only={DECISION},
        variant_reads=variant_reads or (lambda shown, key, output: False))


def _honest(rule):
    return {"Out_AESOCPT": _grid("3 (10.0)" + (" 5" if rule == "subjects_and_events" else "")),
            "Out_DM": _grid("48")}


def test_a_decision_its_output_separates_is_separated(root, kit, monkeypatch):
    matrix, defects, unfit = _run(root, kit, monkeypatch, _honest)
    item = matrix["decisions"][0]
    assert (defects, unfit) == ([], [])
    assert item["identifiable"] == "separated" and item["outputs"] == ["tfl-ae-soc-pt"]
    pair = item["pairs"][0]
    assert pair["claimed"] and pair["separated"] and pair["refused"] == []
    assert pair["outputs"]["tfl-ae-soc-pt"]["cells"] == 1
    assert not pair["outputs"]["tfl-demographics"]["read"]


def test_a_claimed_pair_the_output_does_not_separate_is_unfit(root, kit, monkeypatch):
    _, defects, unfit = _run(root, kit, monkeypatch, lambda rule: _honest("subjects"))
    assert defects == [] and len(unfit) == 1 and "tfl-ae-soc-pt" in unfit[0]


def test_an_output_that_does_not_read_the_decision_and_changes_is_a_defect(
        root, kit, monkeypatch):
    def shows(rule):
        made = _honest(rule)
        made["Out_DM"] = _grid("48" if rule == "subjects" else "47")
        return made

    _, defects, _ = _run(root, kit, monkeypatch, shows)
    assert any("tfl-demographics does not read" in line for line in defects)


def test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision(
        root, kit, monkeypatch):
    """The kit's own value sets nothing the output reads (bds.eot.record none, whose
    template sets nothing), and the other value adds what the output shows (the record of
    End of Treatment): the output reads the decision for that pair, through the build of
    the other value (ADR-048, decision 3: `bds.eot.record` against none), and the pair is
    claimed and separated, not a defect. Kit 10 of gen-2c, its fourth writing."""
    def shows(rule):
        made = _honest(rule)
        made["Out_DM"] = _grid("48" if rule == "subjects" else "47")
        return made

    asked = []

    def reads(shown, key, output):
        asked.append((key, output))
        return output == "Out_DM"

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows, variant_reads=reads)
    assert (defects, unfit) == ([], [])
    assert asked == [(DECISION, "Out_DM")]
    item = matrix["decisions"][0]
    assert item["identifiable"] == "separated" and item["read"]
    assert item["outputs"] == ["tfl-ae-soc-pt"]
    assert item["read_through_variants"] == ["tfl-demographics"]
    demographics = item["pairs"][0]["outputs"]["tfl-demographics"]
    assert demographics["read"] and demographics["claimed"] and demographics["separated"]


def test_a_claimed_pair_read_only_through_the_other_value_that_does_not_separate_is_unfit(
        root, kit, monkeypatch):
    """The kit's own value sets nothing an output reads, the other value's build reads the
    demographics table, and the twin gives that table the same under both: the pair is
    claimed and not separated, so the kit is unfit. A variant's build is asked whether the
    output reads the decision for every pair, separated or not (D2 of the second review of
    gen-2c: bds.eot.record none against a value the twin does not tell from it)."""
    def shows(rule):
        return {"Out_AESOCPT": _grid("3 (10.0)"), "Out_DM": _grid("48")}

    def reads(shown, key, output):
        return output == "Out_DM"

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows, by_output={},
                                  variant_reads=reads)
    assert defects == [] and len(unfit) == 1 and "tfl-demographics" in unfit[0]
    item = matrix["decisions"][0]
    assert item["outputs"] == [] and item["read_through_variants"] == ["tfl-demographics"]
    demographics = item["pairs"][0]["outputs"]["tfl-demographics"]
    assert demographics["read"] and demographics["claimed"] and not demographics["separated"]


def test_a_value_s_build_reads_the_decision_for_every_pair_of_it(root, kit, monkeypatch):
    """Three values; the kit's own sets nothing the demographics table reads, and the
    builds of the other two read it. The twin gives the table of the kit's own under the
    second value and another under the third: each build answers once, for every pair of
    its value, so all three pairs read the decision, and the pair the twin does not
    separate makes the kit unfit (D2 of the second review of gen-2c)."""
    _three(monkeypatch)
    texts = {"subjects": "48", "subjects_and_events": "48", "planted_third": "46"}

    def shows(rule):
        return {"Out_AESOCPT": _grid("3 (10.0)"), "Out_DM": _grid(texts[rule])}

    asked = []

    def reads(shown, key, output):
        asked.append(output)
        return output == "Out_DM"

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows, by_output={},
                                  variant_reads=reads)
    item = matrix["decisions"][0]
    assert [pair["outputs"]["tfl-demographics"]["read"] for pair in item["pairs"]] == \
        [True, True, True]
    assert asked.count("Out_DM") == 2
    assert defects == [] and len(unfit) == 1 and "subjects_and_events" in unfit[0]


def test_an_output_whose_condition_says_it_cannot_differ_and_differs_is_a_defect(
        root, kit, monkeypatch):
    never = {"tfl-ae-soc-pt": {DECISION[0]: {"when": {"never": True}, "note": "planted"}}}
    _, defects, unfit = _run(root, kit, monkeypatch, _honest, reach_tables=never)
    assert unfit == []
    assert any(verify.NOT_CLAIMED_BUT_SEPARATED in line for line in defects)


def test_a_refusal_separates_and_another_failure_is_a_defect(root, kit, monkeypatch):
    refusal = gold.GoldError("ADVS: the verification one-time-point-per-parameter-and-visit "
                             "fails on 3 records")

    def refused(rule):
        return refusal if rule == "subjects_and_events" else _honest(rule)

    matrix, defects, unfit = _run(root, kit, monkeypatch, refused)
    pair = matrix["decisions"][0]["pairs"][0]
    assert (defects, unfit) == ([], [])
    assert pair["refused"] == ["one-time-point-per-parameter-and-visit"] and pair["separated"]
    assert matrix["summary"]["pairs_refused"] == 1
    assert matrix["summary"]["refusals"] == {"one-time-point-per-parameter-and-visit": 1}
    assert matrix["summary"]["separated_by_refusal"] == [f"{DECISION[0]}@{DECISION[1]}"]

    def failed(rule):
        return gold.GoldError("yamaa: a column is missing") if rule == "subjects_and_events" \
            else _honest(rule)

    _, defects, _ = _run(root, kit, monkeypatch, failed)
    assert any("cannot be built" in line for line in defects)


def test_the_refusals_are_verifications_of_the_catalog(root):
    text = (root / "standard" / "catalog@3" / "templates" /
            "bds.timepoint.handling.yaml").read_text(encoding="utf-8")
    for name in verify.REFUSALS:
        assert name in text
    assert verify.refused_by("x one-position-per-parameter-and-visit y") == \
        "one-position-per-parameter-and-visit"
    assert verify.refused_by("a column is missing") is None


def _every(root, kit, monkeypatch, only):
    """mutate_outputs over the decisions of `only` (None: every decision of the kit)."""
    catalog, house, design, records = kit
    Bench.shows = staticmethod(_honest)
    monkeypatch.setattr(gold, "Workbench", Bench)
    name = gold.decision_id({"id": DECISION[0], "unit": DECISION[1]}, catalog)
    log = [{"data": "twin", "parameters": {}}]
    return verify.mutate_outputs(root, catalog, house, root, "twin", design, records,
                                 {name: {"Out_AESOCPT": ["adam:ADAE.AEDECOD"]}}, OUTPUTS, log,
                                 root, only=only,
                                 variant_reads=lambda shown, key, output: False)


def test_p4_fails_when_it_checks_no_decision_or_fewer_than_the_kit_reads(
        root, kit, monkeypatch):
    """Base, 2026-12-11: a P4 over an empty set of decisions passed with zero of everything.
    The coverage of the matrix must fail on it, and on a matrix that leaves out a decision
    an output reads; a matrix of every decision passes."""
    _, _, _, records = kit
    read = {f"{DECISION[0]}@{DECISION[1]}"}
    wanted = [r for r in records if r.get("value") is not None]
    full = {"decisions": [{"id": r["id"], "unit": r["unit"],
                           "read": f"{r['id']}@{r['unit']}" in read} for r in wanted],
            "summary": {"decisions": len(wanted)}}
    assert verify.p4_coverage(full, records, read) == []
    # Planted: the empty set, as the scratch run gave it.
    empty, defects, unfit = _every(root, kit, monkeypatch, set())
    assert (empty["summary"]["decisions"], defects, unfit) == (0, [], [])
    found = verify.p4_coverage(empty, records, read)
    assert len(found) == 1 and found[0].startswith("checked no decision")
    # Planted: one decision checked, not the one an output reads.
    other = ("tfl.ae.socpt.sort", "tfl-ae-soc-pt")
    one, _, _ = _every(root, kit, monkeypatch, {other})
    found = verify.p4_coverage(one, records, read)
    assert any(line.startswith(f"checked 1 of the kit's {len(wanted)} decisions")
               for line in found)
    assert any("an output reads" in line and f"{DECISION[0]}@{DECISION[1]}" in line
               for line in found)
    # Planted: a summary that counts another number of decisions than the matrix holds.
    counted = {**full, "summary": {"decisions": len(wanted) + 1}}
    assert any("the summary counts" in line for line in verify.p4_coverage(
        counted, records, read))


# ---- a variant the engines do not compute (ADR-048, decision 7 as amended of gen-2c) ---

def _fisher_bound():
    from specfirst.machine import methods

    return methods.MethodError(f"test.fisher.exact: more than {methods.FISHER_MAX_TABLES} "
                               "tables to sum; the method does not approximate")


def _three(monkeypatch):
    """The decision with a third value, which no catalog has: the gold value first, the
    other value of the catalog, then the planted one."""
    real = verify.options

    def options(entry, design, parameters, values):
        found = real(entry, design, parameters, values)
        if entry.id != DECISION[0]:
            return found
        return [*found, {"rule": "planted_third"}]

    monkeypatch.setattr(verify, "options", options)


def test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants(
        root, kit, monkeypatch):
    """The check of a written kit takes the gold build's reach from the kept matrix
    (`kits.kept_reach`) and mutates again: it must give the same matrix. Three values, the
    demographics table read only through the builds of the two that are not the kit's
    own, and changed by every pair: the pair of those two is read as the pairs with the
    kit's own are, in the writing and in the check (C1 of the first review of gen-2c,
    kit 10: last_on_treatment_value against last_analysis_visit)."""
    _three(monkeypatch)
    texts = {"subjects": "48", "subjects_and_events": "47", "planted_third": "46"}

    def shows(rule):
        return {**_honest(rule), "Out_DM": _grid(texts[rule])}

    def reads(shown, key, output):
        return output == "Out_DM"

    written, defects, unfit = _run(root, kit, monkeypatch, shows, variant_reads=reads)
    assert (defects, unfit) == ([], [])
    item = written["decisions"][0]
    assert item["outputs"] == ["tfl-ae-soc-pt"]
    assert item["read_through_variants"] == ["tfl-demographics"]
    assert all(pair["outputs"]["tfl-demographics"]["read"] for pair in item["pairs"])
    catalog, house, design, records = kit
    again = verify.mutate_outputs(
        root, catalog, house, root, "twin", design, records,
        kits.kept_reach(written, OUTPUTS, records, catalog), OUTPUTS,
        [{"data": "twin", "parameters": {}}], root, only={DECISION}, variant_reads=reads)
    assert again[0] == written and again[1:] == ([], [])


def test_a_variant_the_engines_refuse_never_separates_and_a_claimed_decision_is_unfit(
        root, kit, monkeypatch):
    """Base, 2026-12-12: a refusal is no difference of outputs. The only other value is
    not computed, the decision is claimed: no computed variant separates it, so the kit
    is not written (ADR-023, decision 5); the refusal is counted apart, not a defect."""
    def shows(rule):
        return _fisher_bound() if rule == "subjects_and_events" else _honest(rule)

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows)
    item, name = matrix["decisions"][0], f"{DECISION[0]}@{DECISION[1]}"
    pair = item["pairs"][0]
    assert defects == []
    assert len(unfit) == 1 and unfit[0].startswith(name) and "computed" in unfit[0]
    assert pair["not_computed"] == ["test.fisher.exact"] and pair["refused"] == []
    assert not pair["separated"] and pair["claimed"]
    assert all(not each["separated"] and each["cells"] == 0
               for each in pair["outputs"].values())
    assert item["identifiable"] == "unseparated"
    summary = matrix["summary"]
    assert summary["pairs_not_computed"] == 1 and summary["pairs_separated"] == 0
    assert summary["not_computed"] == {"test.fisher.exact": 1}
    assert summary["decisions_not_computed"] == [name]
    assert summary["separated"] == [] and summary["separated_by_refusal"] == []


def test_an_unclaimed_decision_with_no_computed_variant_is_unseparated_and_not_unfit(
        root, kit, monkeypatch):
    never = {"tfl-ae-soc-pt": {DECISION[0]: {"when": {"never": True}, "note": "planted"}}}

    def shows(rule):
        return _fisher_bound() if rule == "subjects_and_events" else _honest(rule)

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows, reach_tables=never)
    assert (defects, unfit) == ([], [])
    assert matrix["decisions"][0]["identifiable"] == "unseparated"
    assert matrix["summary"]["pairs_not_computed"] == 1


def test_separation_is_decided_from_the_computed_variants_only(root, kit, monkeypatch):
    """Gold, a computed value that separates and a third the engines refuse: separated,
    with the refused pairs counted apart and none of them separated."""
    _three(monkeypatch)

    def shows(rule):
        return _fisher_bound() if rule == "planted_third" else _honest(rule)

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows)
    item = matrix["decisions"][0]
    assert (defects, unfit) == ([], [])
    assert item["identifiable"] == "separated"
    by_pair = {(pair["first"], pair["second"]): pair for pair in item["pairs"]}
    assert len(by_pair) == 3
    computed = [pair for pair in item["pairs"] if not pair["not_computed"]]
    refused = [pair for pair in item["pairs"] if pair["not_computed"]]
    assert len(computed) == 1 and computed[0]["gold"] and computed[0]["separated"]
    assert len(refused) == 2 and not any(pair["separated"] for pair in refused)
    assert matrix["summary"]["pairs_not_computed"] == 2
    assert matrix["summary"]["not_computed"] == {"test.fisher.exact": 2}


def test_a_computed_variant_that_does_not_separate_is_unfit_once(root, kit, monkeypatch):
    _three(monkeypatch)

    def shows(rule):
        return _fisher_bound() if rule == "planted_third" else _honest("subjects")

    matrix, defects, unfit = _run(root, kit, monkeypatch, shows)
    assert defects == [] and len(unfit) == 1 and "tfl-ae-soc-pt" in unfit[0]
    assert matrix["decisions"][0]["identifiable"] == "unseparated"


def test_a_refusal_of_the_kits_own_vector_is_a_defect(root, kit, monkeypatch):
    """The kit's own vector is drawn again before it is written (ADR-048, decision 5 and
    its amendment of gen-2c); one the engines still refuse in P4 is a defect."""
    gold_rule = verify.options(*_entry_and_context(kit))[0]["rule"]

    def shows(rule):
        return _fisher_bound() if rule == gold_rule else _honest(rule)

    _, defects, _ = _run(root, kit, monkeypatch, shows)
    assert len(defects) == 1 and "the kit's own vector" in defects[0]
    assert "test.fisher.exact" in defects[0]


def test_another_error_of_a_method_is_not_a_variant_not_computed(root, kit, monkeypatch):
    from specfirst.machine import methods

    def shows(rule):
        return methods.MethodError("test.chisq: a table of one row") \
            if rule == "subjects_and_events" else _honest(rule)

    assert verify.not_computed_by(_fisher_bound()) == "test.fisher.exact"
    assert verify.not_computed_by(methods.MethodError("test.chisq: a table of one row")) is None
    with pytest.raises(methods.MethodError):
        _run(root, kit, monkeypatch, shows)


def _entry_and_context(kit):
    """The arguments `mutate_outputs` gives `verify.options` for the decision in `_run`."""
    catalog, _, design, records = kit
    values = scopes.view(scopes.as_vector(records), DECISION[1])
    return catalog.entries[DECISION[0]], design, {}, values
