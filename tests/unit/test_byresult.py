"""The check by result (std-2a, ADR-025, specfirst.machine.byresult): the rules that keep a
sockets file from making the check hold for any value. Each fails on a planted defect first
(rule R5). The check itself runs on the pilot in the gate std-2a; these tests use a reference
made by hand, with no build.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from specfirst.machine import byresult
from specfirst.machine.byresult import Decision


@dataclass
class Plan:
    name: str
    entry: str
    specification: dict
    table: object = None

    @property
    def columns(self) -> list[str]:
        return list(self.specification["output"]["columns"])


class House:
    """A house whose parent spec of ADSL holds a fixed rule and its working column."""

    adam = {"ADSL": {"parent": "adam/adsl.yaml"}}

    def read(self, relative: str) -> dict:
        assert relative == "adam/adsl.yaml"
        return {"columns": [{"name": "RANDFL", "derivation": "_RAND"},
                            {"name": "_RAND", "derivation": "DS_RAND.DSSEQ"},
                            {"name": "_P7", "derivation": "'x'"}],
                "intermediates": [{"id": "DS_RAND", "dataset": "DS"}]}


def reference() -> byresult.Reference:
    spec = {"output": {"columns": ["USUBJID", "TRTSDT", "TRTEDT", "ASTDTF", "SAFFL"]},
            "columns": [{"name": n} for n in ("USUBJID", "TRTSDT", "TRTEDT", "ASTDTF",
                                               "SAFFL", "_P7")],
            "intermediates": [{"id": "LAST_EX"}]}
    return byresult.Reference(folder=None, project="p.yaml", sdtm="sdtm",
                              plans={"ADSL": Plan("ADSL", "spec/adsl.yaml", spec)},
                              order=["ADSL"])


def start() -> Decision:
    return Decision(("trt.start.source", "mod-treatment"), {"rule": "a"}, {"ADSL": {
        "columns": [{"name": "_TRTSDTC", "derivation": {"aggregate": {"expr": "MIN(EX.X)"}}}]}})


def imputation() -> Decision:
    return Decision(("trt.date.imputation", "mod-treatment"), {"rule": "b"}, {"ADSL": {
        "columns": [{"name": "TRTSDT", "type": "date", "derivation": {"impute": {
            "source": "_TRTSDTC"}}},
            {"name": "TRTEDT", "type": "date", "derivation": {"impute": {"source": "_TRTEDTC"}}}]}})


def flag() -> Decision:
    return Decision(("ae.start.imputation", "mod-ae-emergence"), {"rule": "c"}, {"ADSL": {
        "columns": [{"name": "ASTDTF", "type": "str", "derivation": "'D'"}]}})


def pooling(derivation: str = "RACE", name: str = "_RACEGR") -> Decision:
    """A record the reference takes outside ADaM (in its ARS file)."""
    return Decision(("demo.race.pooling", "mod-demographics"), {"rule": "d"}, {"ADSL": {
        "columns": [{"name": name, "derivation": derivation}]}})


OUTSIDE = {"demo.race.pooling": {"ars": ["AnlsGrouping_Race"], "why": "the ARS file"}}


SOCKETS = {
    "sockets": 0,
    "datasets": {"ADSL": {
        "give": {"_TRTEDTC": {"type": "str", "derivation": "LAST_EX.EXENDTC",
                              "record": "custom:trt-end", "why": "Pilot 7's own rule."}},
        "take": {"ASTDTF": {"missing": "''", "why": "an empty text, not null"}}}},
}
# The kit's custom records with their binds (review of std-2a, pass 2, G5).
CUSTOM = {"custom:trt-end": frozenset({"adam:ADSL.TRTEDT"}),
          "custom:bmi": frozenset({"adam:ADSL.BMIBL"}),
          "custom:ae": frozenset({"adam:ADAE.TRTEMFL"})}


def sockets_of(data: dict) -> byresult.Sockets:
    sockets, problems = byresult.parse_sockets(data, "sockets.yaml")
    assert problems == []
    return sockets


def test_a_vector_and_its_sockets_that_hold_have_no_problem():
    found = byresult.problems([start(), imputation(), flag()], sockets_of(SOCKETS), reference(),
                              House(), CUSTOM)
    assert found == []


@pytest.mark.parametrize(("change", "message"), [
    (lambda d: d.update(sockets=1), "expected `sockets: 0`"),
    (lambda d: d.update(more={}), "unknown key more"),
    (lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].pop("why"), "gives its reason"),
    (lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].update(derivation="X"),
     "a derivation stands alone"),
    (lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={"why": "nothing"}),
     "a socket takes `from` a column"),
    (lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].pop("record"), "needs record"),
    (lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].update(record="trt.end.source"),
     "stands for a custom record"),
    (lambda d: d["datasets"]["ADSL"]["give"].update(TRTEDTC={
        "derivation": "X", "record": "custom:trt-end", "why": "w"}), "a working column"),
    # A derivation is a rule of the reference: it names its custom record (review F1).
    (lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={"derivation": "X", "why": "w"}),
     "names the custom record it stands for (`record`)"),
    (lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={
        "derivation": "X", "record": "trt.end.source", "why": "w"}),
     "names the custom record it stands for"),
    (lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].update(record="custom:trt-end"),
     "`record` names the rule of a derivation"),
    # The one missing text that is a difference of form (review F11).
    (lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].update(missing="'N'"),
     "`missing` is the empty text"),
    (lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={"type": "", "why": "w"}),
     "`type` names a type"),
    # A record outside ADaM names the elements of the ARS file that take it (review F3).
    (lambda d: d.update(outside={"demo.race.pooling": "the ARS file"}),
     "outside.demo.race.pooling names the elements of the ARS file"),
    (lambda d: d.update(outside={"demo.race.pooling": {"ars": [], "why": "w"}}),
     "names the elements of the ARS file"),
    (lambda d: d.update(outside={"demo.race.pooling": {"ars": ["G"]}}),
     "names the elements of the ARS file"),
    # Review pass 2, G8: a list in place of a mapping is a problem, not an error.
    (lambda d: d.update(outside=["demo.race.pooling"]),
     "`outside` maps an entry ID to the elements of the ARS file"),
    (lambda d: d.update(datasets=["ADSL"]), "`datasets` maps a dataset to its sockets"),
])
def test_a_sockets_file_out_of_form_is_refused(change, message):
    import copy

    data = copy.deepcopy(SOCKETS)
    change(data)
    _, problems = byresult.parse_sockets(data, "sockets.yaml")
    assert any(message in problem for problem in problems), problems


@pytest.mark.parametrize(("decisions", "change", "message"), [
    # A record whose fragment writes into ADaM and that nothing of the reference takes: its
    # columns would be added and read by nothing, and the check would hold for any value.
    ([start()], None, "no variable of the reference takes it"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"].update(AGEGR1={"from": "_X", "why": "w"}),
     "socket ADSL.AGEGR1: not a variable of the reference"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={"from": "_NOTHING", "why": "w"}),
     "reads nothing a fragment of the vector writes"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"].update(bring={"columns": ["SAFFL"]}),
     "bring ADSL.SAFFL: not a column of the house parent"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"].update(bring={"intermediates": ["DS_NONE"]}),
     "not an intermediate of the house parent"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].update(record="custom:other"),
     "custom:other is not a custom record of the kit"),
    # A given column that no fragment reads, or that a fragment writes.
    ([start(), flag()], None, "give ADSL._TRTEDTC: no fragment of the vector or of an "),
    ([start(), imputation(), flag(), Decision(("trt.end.source", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "_TRTEDTC", "derivation": "X"}]}})], None,
     "give ADSL._TRTEDTC: a fragment of the vector writes it"),
    ([start(), imputation(), flag()], lambda d: d.update(outside=OUTSIDE),
     "outside demo.race.pooling: not a record of the vector"),
    ([start(), imputation(), flag(), Decision(("x.y", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "_P7", "derivation": "X"}, {"name": "SAFFL"}]}})], None,
     "the reference already has ['_P7']"),
    # Review F11: two fragments that write one name; a socket whose custom record the kit
    # lacks or whose type is not the reference's; brought names that serve nothing, that a
    # fragment writes, or that the reference has.
    ([start(), imputation(), flag(), Decision(("x.y", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "_TRTSDTC", "derivation": "X"}]}})], None,
     "x.y (mod-treatment): another fragment of the vector writes ADSL ['_TRTSDTC'] too"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={
         "derivation": "_TRTSDTC", "record": "custom:other", "why": "w"}),
     "socket ADSL.SAFFL: custom:other is not a custom record of the kit"),
    # Review pass 2, G5: a socket's rule stands for a record that binds its variable, and
    # a given column for one that binds a variable of its dataset.
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"].update(SAFFL={
         "derivation": "_TRTSDTC", "record": "custom:bmi", "why": "w"}),
     "socket ADSL.SAFFL: custom:bmi does not bind adam:ADSL.SAFFL, the variable its rule "
     "gives"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["give"]["_TRTEDTC"].update(record="custom:ae"),
     "give ADSL._TRTEDTC: custom:ae binds no variable of ADSL"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"]["take"]["ASTDTF"].update(type="float"),
     "socket ADSL.ASTDTF: `type` float is not the reference's (None)"),
    ([start(), imputation(), flag()],
     lambda d: d["datasets"]["ADSL"].update(bring={"columns": ["RANDFL"]}),
     "bring ADSL.RANDFL: nothing reads it"),
    ([start(), imputation(), flag(), Decision(("x.y", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "_RAND", "derivation": "X"}, {"name": "SAFFL",
                                                                   "derivation": "_RAND"}]}})],
     lambda d: d["datasets"]["ADSL"].update(bring={"columns": ["_RAND"]}),
     "bring ADSL._RAND: a fragment of the vector writes it"),
    ([start(), imputation(), flag(), Decision(("x.y", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "SAFFL", "derivation": "_P7"}]}})],
     lambda d: d["datasets"]["ADSL"].update(bring={"columns": ["_P7"]}),
     "bring ADSL._P7: the reference has it already"),
    # Review F3: a record taken outside ADaM is never built; it may not write a variable of
    # the reference, nor feed or read a checked fragment or a socket.
    ([start(), imputation(), flag(), pooling(name="SAFFL")], lambda d: d.update(outside=OUTSIDE),
     "outside demo.race.pooling: its fragment writes ADSL ['SAFFL'], variables of the "
     "reference"),
    ([start(), imputation(), flag(), pooling(), Decision(("x.y", "mod-treatment"), {}, {
        "ADSL": {"columns": [{"name": "SAFFL", "derivation": "_RACEGR"}]}})],
     lambda d: d.update(outside=OUTSIDE),
     "outside demo.race.pooling: a checked fragment or a socket reads ADSL ['_RACEGR']"),
    ([start(), imputation(), flag(), pooling()],
     lambda d: (d.update(outside=OUTSIDE), d["datasets"]["ADSL"]["take"].update(SAFFL={
         "derivation": "_RACEGR", "record": "custom:trt-end", "why": "w"})),
     "outside demo.race.pooling: a checked fragment or a socket reads ADSL ['_RACEGR']"),
    ([start(), imputation(), flag(), pooling(derivation="_TRTSDTC")],
     lambda d: d.update(outside=OUTSIDE),
     "outside demo.race.pooling: it reads ADSL ['_TRTSDTC'], which a checked fragment "
     "writes"),
])
def test_a_vector_or_sockets_that_would_make_the_check_meaningless_is_refused(
        decisions, change, message):
    import copy

    data = copy.deepcopy(SOCKETS)
    if change:
        change(data)
    found = byresult.problems(decisions, sockets_of(data), reference(), House(), CUSTOM)
    assert any(message in problem for problem in found), found


def test_a_record_taken_outside_adam_needs_no_variable_of_the_reference():
    import copy

    data = copy.deepcopy(SOCKETS)
    data["outside"] = OUTSIDE
    assert byresult.problems([start(), imputation(), flag(), pooling()], sockets_of(data),
                             reference(), House(), CUSTOM) == []
    # Without `outside` its fragment is a record of ADaM that nothing takes.
    assert any("demo.race.pooling (mod-demographics): its fragment writes into ADaM" in p
               for p in byresult.problems([start(), imputation(), flag(), pooling()],
                                          sockets_of(SOCKETS), reference(), House(), CUSTOM))


def test_a_given_column_may_serve_the_fragment_of_an_other_value_only():
    sockets = sockets_of(SOCKETS)
    assert any("no fragment of the vector or of an other value reads it" in problem
               for problem in byresult.problems([flag()], sockets, reference(), House(),
                                                CUSTOM))
    assert byresult.problems([flag()], sockets, reference(), House(), CUSTOM,
                             others=[imputation()]) == []


def test_a_record_is_taken_through_the_fragment_that_reads_it():
    sockets = sockets_of(SOCKETS)
    ref = reference()
    decisions = [start(), imputation(), flag()]
    assert byresult.taken(decisions[0], sockets, ref) == []
    reached = byresult.reached(decisions, sockets, ref)
    assert reached[("trt.start.source", "mod-treatment")] == ["ADSL.TRTEDT", "ADSL.TRTSDT"]
    assert reached[("ae.start.imputation", "mod-ae-emergence")] == ["ADSL.ASTDTF"]


def test_records_that_share_a_working_column_or_a_socket_are_built_together():
    sockets = sockets_of(SOCKETS)
    found = byresult.groups([start(), flag(), imputation()], sockets)
    assert [[d.key[0] for d in group] for group in found] == [
        ["trt.start.source", "trt.date.imputation"], ["ae.start.imputation"]]
    joined = dict(SOCKETS, datasets={"ADSL": dict(SOCKETS["datasets"]["ADSL"], take={
        "SAFFL": {"derivation": "CASE WHEN ASTDTF = 'D' AND _TRTSDTC IS NULL THEN 'Y' END",
                  "record": "custom:trt-end", "why": "w"}})})
    found = byresult.groups([start(), flag(), imputation()], sockets_of(joined))
    assert len(found) == 1


def test_the_child_spec_holds_the_fragment_the_sockets_and_the_given_columns():
    data = {"sockets": 0, "datasets": {"ADSL": {
        "bring": {"columns": ["RANDFL", "_RAND"], "intermediates": ["DS_RAND"]},
        "give": SOCKETS["datasets"]["ADSL"]["give"],
        "take": {"ASTDTF": {"missing": "''", "why": "w"},
                 "TRTSDT": {"type": "float", "why": "w"}}}}}
    sockets = sockets_of(data)
    children = byresult.child_specs([start(), imputation(), flag()], sockets, reference(),
                                    House())
    child = children["ADSL"]
    assert child["parent"] == "adsl.yaml" and child["intermediates"] == [
        {"id": "DS_RAND", "dataset": "DS"}]
    columns = {column["name"]: column for column in child["columns"]}
    names = [column["name"] for column in child["columns"]]
    # Brought, then given, then the fragments' columns, then the sockets.
    assert names == ["RANDFL", "_RAND", "_TRTEDTC", "_TRTSDTC", "TRTSDT", "TRTEDT",
                     "_SF_ASTDTF", "ASTDTF"]
    assert columns["_TRTEDTC"] == {"name": "_TRTEDTC", "derivation": "LAST_EX.EXENDTC",
                                   "type": "str"}
    # A socket of a type keeps the fragment's derivation; a missing text reads the
    # fragment's column under another name.
    assert columns["TRTSDT"]["type"] == "float" and "impute" in columns["TRTSDT"]["derivation"]
    assert columns["ASTDTF"]["derivation"] == {"case": [
        {"when": "_SF_ASTDTF IS NULL", "then": "''"}, {"otherwise": "_SF_ASTDTF"}]}
    # A group that reads no given column gets none.
    alone = byresult.child_specs([flag()], sockets, reference(), House())["ADSL"]
    assert "_TRTEDTC" not in [column["name"] for column in alone["columns"]]


def test_the_counts_name_what_stays_custom_and_what_no_record_reaches():
    sockets = sockets_of(SOCKETS)
    ref = reference()
    ref.plans["ADVS"] = Plan("ADVS", "spec/advs.yaml", {"output": {"columns": ["ABLFL"]},
                                                        "columns": []})
    ref.order.append("ADVS")
    records = [{"id": "trt.start.source", "unit": "mod-treatment", "status": "stated"},
               {"id": "trt.date.imputation", "unit": "mod-treatment", "status": "asked"},
               {"id": "custom:trt-end", "unit": "mod-treatment", "status": "conflict",
                "binds": ["adam:ADSL.TRTEDT"]},
               {"id": "tfl.population", "unit": "tfl-demographics", "status": "stated"}]
    decisions = [start(), imputation()]
    covered = {d.key: True for d in decisions}
    entries, counts = byresult.classify(records, decisions, sockets, ref, covered)
    assert counts == {"records": 4, "adam_covered": 2, "custom": 1, "table": 1,
                      "datasets_without_record": ["ADVS"]}
    assert entries[2]["gives"] == ["ADSL._TRTEDTC"]
    lines = byresult.lines(byresult.Report("k", ("catalog@2", "open-default@2"), decisions,
                                           counts=counts))
    assert "  adam_covered       2" in lines and lines[-1].endswith("ADVS")


def related(values: list[str]) -> Decision:
    return Decision(("ae.related.values", "mod-ae-emergence"),
                    {"rule": "stated_list", "values": values}, {"ADAE": {"columns": [
                        {"name": "RELGR1", "derivation": "CASE WHEN AEREL IN ('POSSIBLE', "
                         "'PROBABLE') THEN 'Y' END"}]}})


ARS = [{
    "dataSubsets": [
        {"id": "Dss_Related", "condition": {"variable": "AEREL", "comparator": "IN",
                                            "value": ["POSSIBLE", "PROBABLE"]}},
        {"id": "Dss_RelSer", "compoundExpression": {"logicalOperator": "AND", "whereClauses": [
            {"condition": {"variable": "AESER", "comparator": "EQ", "value": ["Y"]}},
            {"condition": {"variable": "AEREL", "comparator": "IN",
                           "value": ["POSSIBLE", "PROBABLE"]}}]}}],
    "analysisGroupings": [
        {"id": "AnlsGrouping_Race", "groupingVariable": "RACE", "groups": [
            {"id": "G1", "condition": {"variable": "RACE", "comparator": "EQ",
                                       "value": ["WHITE"]}}]}],
}]


@pytest.mark.parametrize(("ars", "values", "message"), [
    (["Dss_Related", "Dss_RelSer"], ["POSSIBLE", "PROBABLE"], None),
    (["Dss_Nothing"], ["POSSIBLE", "PROBABLE"],
     "outside ae.related.values: Dss_Nothing is no data subset or analysis grouping"),
    (["AnlsGrouping_Race"], ["POSSIBLE", "PROBABLE"],
     "outside ae.related.values: AnlsGrouping_Race reads none of the variables its fragment "
     "reads (RACE)"),
    (["Dss_RelSer"], ["PROBABLE"],
     "outside ae.related.values: Dss_RelSer selects ['POSSIBLE', 'PROBABLE'] on AEREL, the "
     "record ['PROBABLE']"),
])
def test_a_record_outside_adam_is_held_against_the_ars_file(ars, values, message):
    """Review F3: the elements a record names exist, read a variable its fragment reads, and
    select the values of its list."""
    sockets = sockets_of({"sockets": 0, "outside": {"ae.related.values": {"ars": ars,
                                                                          "why": "w"}}})
    decision = related(values)
    records = [{"id": "ae.related.values", "value": decision.value}]
    found = byresult.outside_problems(sockets, [decision], records, ARS)
    if message is None:
        assert found == []
    else:
        assert any(message in problem for problem in found), found


def test_a_record_reaches_through_a_dataset_only():
    """Review F12: a fragment that reads in ADAE what another writes gives that other its
    reach in ADAE, not in ADVS."""
    ref = byresult.Reference(folder=None, project="p.yaml", sdtm="sdtm", plans={
        "ADAE": Plan("ADAE", "spec/adae.yaml", {"output": {"columns": ["TRTEMFL"]},
                                                "columns": []}),
        "ADVS": Plan("ADVS", "spec/advs.yaml", {"output": {"columns": ["ANL01FL"]},
                                                "columns": []})}, order=["ADAE", "ADVS"])
    writer = Decision(("a.writer", "mod-x"), {}, {
        "ADAE": {"columns": [{"name": "_W", "derivation": "X"}]},
        "ADVS": {"columns": [{"name": "_V", "derivation": "X"}]}})
    reader = Decision(("a.reader", "mod-x"), {}, {
        "ADAE": {"columns": [{"name": "TRTEMFL", "derivation": "_W"}]},
        "ADVS": {"columns": [{"name": "ANL01FL", "derivation": "'Y'"}]}})
    reached = byresult.reached([writer, reader], sockets_of({"sockets": 0}), ref)
    assert reached[("a.writer", "mod-x")] == ["ADAE.TRTEMFL"]
    assert reached[("a.reader", "mod-x")] == ["ADAE.TRTEMFL", "ADVS.ANL01FL"]


def test_a_child_spec_that_cannot_be_placed_fails_the_build(tmp_path):
    """Review F4: a project that names its specification in another folder takes no child
    spec beside it; the build says so and does not run without it."""
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec" / "project.yaml").write_text(
        "adam:\n  specs: [sub/adsl.yaml]\n", encoding="utf-8")
    spec = {"output": {"columns": ["SAFFL"]}, "columns": []}
    ref = byresult.Reference(folder=tmp_path, project="spec/project.yaml", sdtm="sdtm",
                             plans={"ADSL": Plan("ADSL", "spec/sub/adsl.yaml", spec)},
                             order=["ADSL"])
    outcome = byresult.spliced({"ADSL": {"yamaa": "1.0", "type": "spec",
                                         "parent": "adsl.yaml", "columns": []}}, ref)
    assert outcome.level == byresult.FAILS
    assert outcome.failure.startswith("no child spec can be placed for ADSL")
    assert not (tmp_path / "spec" / byresult.PROJECT).exists()


def nulled(children: dict[str, dict]) -> set[str]:
    """The columns a probe writes as missing values."""
    return {column["name"] for child in children.values() for column in child["columns"]
            if column.get("derivation") == byresult.NULL}


def fake_build(inert: set[str] = frozenset(), joint: str = byresult.SAME):
    """A build that changes cells when a probe nulls a column outside `inert`, and gives
    `joint` for the build of all groups at once."""
    def build(children: dict[str, dict]) -> byresult.Outcome:
        gone = nulled(children)
        names = {column["name"] for child in children.values() for column in child["columns"]}
        if gone - inert:
            return byresult.Outcome(byresult.CHANGED, {"ADSL": {"TRTSDT": 3}})
        if not gone and {"_TRTSDTC", "_SF_ASTDTF"} <= names:
            return byresult.Outcome(joint, {"ADSL": {"ASTDTF": 1}} if joint == byresult.CHANGED
                                    else {})
        return byresult.Outcome(byresult.SAME)
    return build


@pytest.mark.parametrize(("inert", "joint", "covered", "passed"), [
    (frozenset(), byresult.SAME, [True, True, True], True),
    # A fragment whose columns reach no compared cell holds for any value (review F2).
    ({"_SF_ASTDTF"}, byresult.SAME, [True, True, False], False),
    # The joint build changes a cell: nothing is covered.
    (frozenset(), byresult.CHANGED, [False, False, False], False),
])
def test_a_record_is_covered_when_its_build_holds_and_its_probe_reaches_a_cell(
        inert, joint, covered, passed):
    sockets = sockets_of(SOCKETS)
    checked = [start(), imputation(), flag()]
    report = byresult.Report("k", ("catalog@2", "open-default@2"), checked)
    said: list[str] = []
    found = byresult.judge(report, checked, sockets, reference(), House(),
                           fake_build(inert, joint), said.append)
    assert [found[d.key] for d in checked] == covered
    assert report.passed is passed
    assert [list(group["probes"]) for group in report.groups] == [
        ["trt.start.source", "trt.date.imputation"], ["ae.start.imputation"]]
    if inert:
        assert ("by result: probe ae.start.imputation (its columns missing): no cell changes: "
                "inert, not held") in said
        report.counts = {"records": 3}
        assert "  probes             3: 2 changed, 1 same, 0 fails" in byresult.lines(report)
    assert said[-1].startswith("by result: all 3 decisions at once: ")


def test_the_counts_name_the_sockets_of_a_custom_record_and_where_a_record_is_outside():
    import copy

    data = copy.deepcopy(SOCKETS)
    data["outside"] = OUTSIDE
    data["datasets"]["ADSL"]["take"]["SAFFL"] = {"derivation": "_TRTSDTC",
                                                 "record": "custom:trt-end", "why": "w"}
    sockets = sockets_of(data)
    records = [{"id": "trt.start.source", "unit": "mod-treatment", "status": "stated"},
               {"id": "demo.race.pooling", "unit": "mod-demographics", "status": "stated"},
               {"id": "custom:trt-end", "unit": "mod-treatment", "status": "conflict"}]
    decisions = [start(), pooling()]
    entries, counts = byresult.classify(records, decisions, sockets, reference(),
                                        {start().key: True})
    assert entries[0]["variables"] == ["ADSL.SAFFL"]
    assert entries[1] == {"id": "demo.race.pooling", "unit": "mod-demographics",
                          "status": "stated", "kind": "outside", "where": ["AnlsGrouping_Race"]}
    assert entries[2]["gives"] == ["ADSL._TRTEDTC"] and entries[2]["takes"] == ["ADSL.SAFFL"]
    assert (counts["adam_covered"], counts["outside"], counts["custom"]) == (1, 1, 1)


# ---- std-2c2 (ADR-025 amended): the house's own rule, a flag's N, a record held by an
# other value -------------------------------------------------------------------------------


class HouseFlag(House):
    """A house whose parent spec of ADSL also derives a flag from a fragment's working
    column: Y or no value."""

    def read(self, relative: str) -> dict:
        parent = super().read(relative)
        parent["columns"].append({"name": "SAFFL", "type": "str", "derivation": {"case": [
            {"when": "_TRTSDTC IS NULL", "then": None}, {"otherwise": "'Y'"}]}})
        return parent


def house_flag(change=lambda socket: None) -> dict:
    """The sockets with a take of SAFFL by the house's rule, N for no value; `change`
    changes that socket."""
    import copy

    data = copy.deepcopy(SOCKETS)
    socket = {"house": True, "missing": "'N'", "why": "the house's rule; N for no value"}
    change(socket)
    data["datasets"]["ADSL"]["take"]["SAFFL"] = socket
    return data


HOUSE_FLAG = house_flag()


@pytest.mark.parametrize(("change", "message"), [
    (lambda s: s.update(house="yes"), "`house: true` takes the house's own derivation"),
    (lambda s: s.update(**{"from": "_X"}), "`house: true` takes the house's own derivation"),
    (lambda s: s.update(derivation="_TRTSDTC", record="custom:trt-end"),
     "`house: true` takes the house's own derivation"),
    # N is a text of a missing value that is form for a flag only.
    (lambda s: s.update(missing="'NO'"), "`missing` is the empty text (''), N ('N') for a flag"),
])
def test_a_socket_of_the_house_rule_out_of_form_is_refused(change, message):
    assert byresult.parse_sockets(HOUSE_FLAG, "s.yaml")[1] == []
    found = byresult.parse_sockets(house_flag(change), "s.yaml")[1]
    assert any(message in problem for problem in found), found
    flag_n = {"sockets": 0, "datasets": {"ADSL": {"take": {
        "ASTDTF": {"missing": "'N'", "why": "w"}}}}}
    assert any("`missing` is the empty text" in problem
               for problem in byresult.parse_sockets(flag_n, "s.yaml")[1])


def test_a_socket_of_the_house_rule_reads_what_the_rule_reads():
    sockets = sockets_of(HOUSE_FLAG)
    assert byresult.problems([start(), imputation(), flag()], sockets, reference(), HouseFlag(),
                             CUSTOM) == []
    # Without the fragment the house's rule reads, the socket reads nothing written.
    found = byresult.problems([flag()], sockets, reference(), HouseFlag(), CUSTOM)
    assert "socket ADSL.SAFFL: reads nothing a fragment of the vector writes" in found
    # A house that does not derive the variable.
    found = byresult.problems([start(), imputation(), flag()], sockets, reference(), House(),
                              CUSTOM)
    assert "socket ADSL.SAFFL: the house parent does not derive it" in found


def test_the_child_spec_takes_the_house_rule_with_the_flags_n():
    sockets = sockets_of(HOUSE_FLAG)
    child = byresult.child_specs([start()], sockets, reference(), HouseFlag())["ADSL"]
    columns = {column["name"]: column for column in child["columns"]}
    assert [column["name"] for column in child["columns"]] == ["_TRTSDTC", "_SF_SAFFL",
                                                                "SAFFL"]
    # The working column is new to the child spec: it has the house's type (std-2c2: yamaa
    # refuses a new column without one).
    assert columns["_SF_SAFFL"] == {"name": "_SF_SAFFL", "type": "str", "derivation": {
        "case": [{"when": "_TRTSDTC IS NULL", "then": None}, {"otherwise": "'Y'"}]}}
    assert columns["SAFFL"]["derivation"] == {"case": [
        {"when": "_SF_SAFFL IS NULL", "then": "'N'"}, {"otherwise": "_SF_SAFFL"}]}
    # A group whose fragments the rule does not read does not take it.
    alone = byresult.child_specs([flag()], sockets, reference(), HouseFlag())["ADSL"]
    assert "SAFFL" not in [column["name"] for column in alone["columns"]]


@pytest.mark.parametrize(("other", "joint", "held"), [
    (byresult.CHANGED, byresult.SAME, True),
    # An other value that changes nothing holds nothing.
    (byresult.SAME, byresult.SAME, False),
    # The joint build changes a cell: nothing is held.
    (byresult.CHANGED, byresult.CHANGED, False),
])
def test_a_probe_that_changes_nothing_is_held_by_an_other_value_that_changes_a_cell(
        other, joint, held):
    sockets = sockets_of(SOCKETS)
    checked = [start(), imputation(), flag()]
    report = byresult.Report("k", ("catalog@3", "open-default@3"), checked)
    covered = byresult.judge(report, checked, sockets, reference(), House(),
                             fake_build({"_SF_ASTDTF"}, joint), lambda line: None)
    key = ("ae.start.imputation", "mod-ae-emergence")
    assert not covered[key] and not report.passed
    report.others = [{"id": key[0], "unit": key[1], "value": {"rule": "x"}, "level": other,
                      "cells": 2 if other == byresult.CHANGED else 0, "changed": {}}]
    said: list[str] = []
    covered = byresult.held_by_others(report, covered, said.append)
    assert covered[key] is held and report.passed is held
    assert report.held_by_others == ([list(key)] if held else [])
    report.counts = {"records": 3}
    shown = "  held by an other value 1: ae.start.imputation" in byresult.lines(report)
    assert shown is held and bool(said) is held
