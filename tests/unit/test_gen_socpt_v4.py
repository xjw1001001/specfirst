"""The probes of the table by organ class and term on version 4 (catalog-4d, part 4d2).

catalog@4 adds the threshold min_percent_overall to tfl.ae.socpt.threshold (ADR-029,
decision 6): a term is shown when the subjects with it in all treatment columns together
are at least the percentage of the subjects of those columns. The probe
term_at_display_threshold gains a third term, at or above the threshold in one arm and
below it in all arms together, which separates the two rules with a threshold. A study of
the scope m1 may now state the new rule; every probe of the table is planted under it,
found again, and missed when broken (rule R5).
"""

from __future__ import annotations

import copy
from fractions import Fraction

import pytest

from specfirst.compile import house as houses
from specfirst.gen import decisions, kits, plant_socpt, present, reference_socpt, sdtm, study

THRESHOLD = ("tfl.ae.socpt.threshold", "tfl-ae-soc-pt")
# Kit numbers of the set gen-1b (decisions.m1_scenario): 3 states min_percent_any_arm; here
# 3 and 1 state min_percent_overall, and 3 also keeps its own rule under version 4.
OVERALL = (3, 1)


@pytest.fixture(scope="module")
def pair(root):
    return houses.load_pair(root, "catalog@4", "open-default@4")


def _study(pair, number: int, rule: str | None):
    catalog, house = pair
    seed = kits.kit_seed("gen-1b", number)
    scenario = decisions.m1_scenario(number - 1)
    given = dict(scenario["values"])
    if rule is not None:
        given[THRESHOLD] = rule
    design, _ = kits.sample_design(seed, study.catalog_label(catalog), "train", scenario, "m1")
    vector = kits.draw_vector(catalog, house, design, seed, "train", given)
    people, log = study.simulate(design, catalog, seed, "twin", vector=vector)
    return design, vector, log, sdtm.build(design, people)


@pytest.fixture(scope="module")
def studies(pair):
    found = {(number, "min_percent_overall"): _study(pair, number, "min_percent_overall")
             for number in OVERALL}
    found[(3, "min_percent_any_arm")] = _study(pair, 3, None)
    return found


def _name(record):
    family = record["detail"].get("family")
    return f"{record['probe']}@{family}" if family else record["probe"]


def test_a_study_may_state_the_overall_threshold_at_the_percentages_of_the_set(pair):
    catalog, _ = pair
    seed = kits.kit_seed("gen-1b", 3)
    found, _ = kits.sample_design(seed, study.catalog_label(catalog), "train",
                                  decisions.m1_scenario(2), "m1")
    for rule in ("min_percent_any_arm", "min_percent_overall"):
        assert decisions.slot_values(THRESHOLD[0], rule, found, {}) == \
            {"percent": list(decisions.SOCPT_PERCENT)}


def test_the_kits_state_the_rule_they_were_given(studies):
    for (number, rule), (_design, vector, _log, _tables) in studies.items():
        value = vector[THRESHOLD]
        assert value["rule"] == rule and value["percent"] in decisions.SOCPT_PERCENT, number
        assert plant_socpt.threshold_of({THRESHOLD[0]: value}) == value["percent"]


def test_every_probe_of_the_table_is_planted_and_found_under_the_overall_threshold(studies):
    for key, (design, _, log, tables) in studies.items():
        records = [r for r in log if _name(r) in plant_socpt.RECIPES]
        assert sorted(_name(r) for r in records) == sorted(plant_socpt.RECIPES), key
        for record in records:
            assert present.find(record, tables, design) == [], (key, _name(record))


def _columns(counts, term):
    return [(counts.n(members, term), len(members)) for members in counts.columns.values()
            if members]


def test_the_threshold_probe_separates_the_three_rules(studies):
    """The term at the threshold in the column of the highest dose is below it over all arms
    together (catalog@4's third term): shown under min_percent_any_arm and not under
    min_percent_overall; the term below it is shown under neither."""
    for key, (design, _, log, tables) in studies.items():
        detail = next(r for r in log if r["probe"] == "term_at_display_threshold")["detail"]
        counts = plant_socpt.counts_of(tables, detail["decisions"], design)
        percent = Fraction(str(detail["percent"]))
        at = _columns(counts, tuple(detail["at"]))
        below = _columns(counts, tuple(detail["below"]))
        shown = {rule: (reference_socpt.shown((rule, percent), at),
                        reference_socpt.shown((rule, percent), below))
                 for rule in ("min_percent_any_arm", "min_percent_overall")}
        assert shown == {"min_percent_any_arm": (True, False),
                         "min_percent_overall": (False, False)}, key
        assert Fraction(sum(n for n, _ in at), sum(size for _, size in at)) < percent / 100


def _shown_overall(counts, term, percent) -> bool:
    size = sum(len(members) for members in counts.columns.values())
    return Fraction(100 * counts.summed(term), size) >= Fraction(str(percent))


def test_the_terms_the_other_probes_show_are_shown_over_all_arms_together(studies):
    """Under min_percent_overall a term the recipes mean to show reaches the threshold over
    the treatment columns together, not only in the column of the highest dose."""
    shown = {
        "term_frequency_order_not_alphabetical": lambda d: [(d["organ_class"], name)
                                                            for name in d["terms"]],
        "terms_with_equal_frequency": lambda d: [(d["organ_class"], name)
                                                 for name in d["terms"]],
        "soc_frequency_order_not_alphabetical": lambda d: list(zip(
            d["organ_classes"], d["shown_terms"], strict=True)),
        "statistic_at_rounding_half@tfl-ae-soc-pt": lambda d: [tuple(d["term"])],
        "category_with_zero_count@tfl-ae-soc-pt": lambda d: [tuple(d["term"])],
        "term_order_differs_between_columns": lambda d: [
            (d["organ_class"], d["more_over_columns"]), (d["organ_class"], d["more_in_column"])]
        if d.get("separable") else [],
    }
    for (number, rule), (design, _, log, tables) in studies.items():
        if rule != "min_percent_overall":
            continue
        for record in log:
            if _name(record) not in shown:
                continue
            detail = record["detail"]
            counts = plant_socpt.counts_of(tables, detail["decisions"], design)
            for term in shown[_name(record)](detail):
                assert _shown_overall(counts, term, detail["percent"]), \
                    (number, _name(record), term)


def _drop_events(tables, term, members, keep: int):
    """The rows of a term kept for the first `keep` of `members` who have it (in the order
    of USUBJID), and for no other subject."""
    changed = copy.deepcopy(tables)
    have = {row["USUBJID"] for row in changed["AE"] if row["AEDECOD"] == term}
    kept = set(sorted(have & set(members))[:keep])
    changed["AE"] = [row for row in changed["AE"]
                     if row["AEDECOD"] != term or row["USUBJID"] in kept]
    return changed


def test_a_term_shown_in_one_column_only_is_missed_under_the_overall_threshold(studies):
    """Planted defect: the events of the shown term of the zero-count probe cut back to what
    reaches the threshold in the column of the highest dose but not over all arms together;
    the check sees that it is not shown."""
    cut = 0
    for (number, rule), (design, _, log, tables) in studies.items():
        if rule != "min_percent_overall":
            continue
        record = next(r for r in log if _name(r) == "category_with_zero_count@tfl-ae-soc-pt")
        detail = record["detail"]
        counts = plant_socpt.counts_of(tables, detail["decisions"], design)
        term = tuple(detail["term"])
        size = len(counts.columns[detail["column"]])
        in_column = plant_socpt.needed(detail["percent"], size)
        overall = plant_socpt.needed(
            detail["percent"], sum(len(m) for m in counts.columns.values()))
        assert counts.summed(term) >= overall, number
        if in_column >= overall:
            continue   # the column's own threshold reaches the overall one: nothing to cut
        broken = _drop_events(tables, term[1], counts.columns[detail["column"]], in_column)
        after = plant_socpt.counts_of(broken, detail["decisions"], design)
        assert after.n(after.columns[detail["column"]], term) == in_column
        assert present.find(record, broken, design), number
        cut += 1
    assert cut

