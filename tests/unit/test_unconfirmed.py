"""What a compile of record version 2 refuses and lists (ADR-030, decision 1; #35, item 3)."""

from __future__ import annotations

import pytest

from specfirst.compile import house as houses
from specfirst.compile import unconfirmed
from specfirst.paths import repo_root


@pytest.fixture(scope="module")
def versions():
    root = repo_root()
    return {n: houses.load_pair(root, f"catalog@{n}", f"open-default@{n}")[0] for n in (3, 4)}


def record(name="trt.start.source", unit="mod-treatment", review=None, value=True):
    found = {"id": name, "unit": unit,
             "value": {"rule": "first_ex_with_dose"} if value else None}
    if review is not None:
        found["review"] = review
    return found


def test_a_record_without_review_or_proposed_is_unconfirmed(versions):
    catalog = versions[4]
    vector = [record(),
              record("pop.adsl.subjects", "mod-populations",
                     {"state": "proposed", "by": "study-statistician"}),
              record("ae.teae.end", "mod-ae-emergence",
                     {"state": "confirmed", "by": "study-statistician"})]
    found, rejected = unconfirmed.screen(catalog, vector)
    assert rejected == []
    assert found == [{"id": "trt.start.source", "unit": "mod-treatment", "by": None},
                     {"id": "pop.adsl.subjects", "unit": "mod-populations",
                      "by": "study-statistician"}]
    problems = unconfirmed.refusals(found)
    assert problems[0].startswith("trt.start.source (mod-treatment): unconfirmed, it has no "
                                  "review; --allow-proposed")
    assert "the study-statistician decides it" in problems[1]


def test_a_rejected_record_is_always_refused(versions):
    vector = [record(review={"state": "rejected", "by": "safety-physician"})]
    found, rejected = unconfirmed.screen(versions[4], vector)
    assert found == []
    assert rejected == ["trt.start.source (mod-treatment): rejected by the safety-physician; "
                        "a rejected record is never compiled (ADR-030, decision 1)"]


def test_a_record_without_a_value_is_neither(versions):
    vector = [record(value=False, review={"state": "rejected", "by": "study-team"}),
              record("pop.adsl.subjects", "mod-populations", value=False)]
    assert unconfirmed.screen(versions[4], vector) == ([], [])


def test_version_3_has_no_review_and_nothing_is_refused(versions):
    vector = [record(review={"state": "rejected", "by": "study-team"}), record()]
    assert not unconfirmed.reviewed(versions[3])
    assert unconfirmed.screen(versions[3], vector) == ([], [])


def test_the_stamp_names_each_decision_once():
    text = unconfirmed.stamp(["pop.safety.rule", "tfl.ae.summary.rows", "pop.safety.rule"])
    assert text == "Unconfirmed decisions (2): pop.safety.rule, tfl.ae.summary.rows."
    assert unconfirmed.is_stamp(text)
    assert not unconfirmed.is_stamp("Unconfirmed decisions are listed in the manifest.")


# -- the compile (ADR-030, decision 1) ----------------------------------------------------


@pytest.fixture(scope="module")
def pairs():
    root = repo_root()
    return {n: houses.load_pair(root, f"catalog@{n}", f"open-default@{n}") for n in (3, 4)}


def reviewed_vector(pair, **reviews):
    """The base vector of the gate's checks, each record confirmed by the study's
    statistician, except those named, which take the review given."""
    from specfirst.compile import checks

    confirmed = {"state": "confirmed", "by": "study-statistician"}
    return [{**r, "review": reviews.get(r["id"].replace(".", "_"), confirmed)}
            for r in checks.base_vector(*pair)]


RULE = {"kind": "rule", "id": "adae.population-flags", "by": "study-statistician",
        "point": "SME-74", "binds": ["adam:ADAE.ITTFL", "adam:ADAE.SAFFL"]}


def test_the_compile_refuses_what_nobody_confirmed(pairs):
    from specfirst.compile import checks
    from specfirst.compile.compiler import CompileError, compile_decisions

    vector = checks.base_vector(*pairs[4])
    with pytest.raises(CompileError) as caught:
        compile_decisions(*pairs[4], vector, "../house")
    assert len(caught.value.problems) == sum(1 for r in vector if r.get("value") is not None)
    assert "pop.safety.rule (mod-populations): unconfirmed, it has no review; " \
           "--allow-proposed compiles it (ADR-030, decision 1)" in caught.value.problems


def test_a_confirmed_vector_compiles_and_lists_the_provisional_rule_it_reaches(pairs):
    from specfirst.compile.compiler import compile_decisions

    compiled = compile_decisions(*pairs[4], reviewed_vector(pairs[4]), "../house")
    assert compiled.unconfirmed == [RULE]
    assert compiled.manifest()["unconfirmed"] == [RULE]


def test_the_flag_compiles_an_unconfirmed_vector_and_lists_it(pairs):
    from specfirst.compile.compiler import CompileError, compile_decisions

    proposed = {"state": "proposed", "by": "study-statistician", "point": "SME-64"}
    vector = reviewed_vector(pairs[4], pop_safety_rule=proposed)
    with pytest.raises(CompileError) as caught:
        compile_decisions(*pairs[4], vector, "../house")
    assert caught.value.problems == [
        "pop.safety.rule (mod-populations): unconfirmed, the study-statistician decides it; "
        "--allow-proposed compiles it (ADR-030, decision 1)"]
    compiled = compile_decisions(*pairs[4], vector, "../house", allow_proposed=True)
    assert compiled.unconfirmed == [
        {"kind": "decision", "id": "pop.safety.rule", "unit": "mod-populations",
         "by": "study-statistician", "point": "SME-64"}, RULE]


def test_a_rejected_record_stops_the_compile_even_with_the_flag(pairs):
    from specfirst.compile.compiler import CompileError, compile_decisions

    rejected = {"state": "rejected", "by": "safety-physician"}
    vector = reviewed_vector(pairs[4], ae_teae_end=rejected)
    with pytest.raises(CompileError) as caught:
        compile_decisions(*pairs[4], vector, "../house", allow_proposed=True)
    assert caught.value.problems == [
        "ae.teae.end (mod-ae-emergence): rejected by the safety-physician; a rejected record "
        "is never compiled (ADR-030, decision 1)"]


def test_version_3_compiles_as_before(pairs):
    from specfirst.compile import checks
    from specfirst.compile.compiler import compile_decisions

    compiled = compile_decisions(*pairs[3], checks.base_vector(*pairs[3]), "../house")
    assert compiled.unconfirmed == []
    assert "unconfirmed" not in compiled.manifest()


# -- what a provisional rule binds (house.yaml) -------------------------------------------


def test_each_provisional_rule_binds_columns_of_the_parent_specs(pairs):
    import copy
    import dataclasses

    from specfirst.compile import checks

    catalog, house = pairs[4]
    assert checks.provisional_rule_problems(catalog, house) == []
    where = "house: house.yaml: the provisional rule 'adae.population-flags'"
    for binds, wanted in [
        (None, f"{where}: `binds` lists the ADaM columns it governs, adam:<DATASET>.<COLUMN>"),
        ([], f"{where}: `binds` lists the ADaM columns it governs, adam:<DATASET>.<COLUMN>"),
        (["ADAE.SAFFL"], f"{where}: `binds` lists the ADaM columns it governs, "
                         "adam:<DATASET>.<COLUMN>"),
        (["adam:ADAE.NOSUCH"], f"{where}: adam:ADAE.NOSUCH is no column of the parent specs"),
        (["adam:ADXX.SAFFL"], f"{where}: adam:ADXX.SAFFL is no column of the parent specs"),
    ]:
        rules = copy.deepcopy(house.raw["provisional_rules"])
        if binds is None:
            del rules[0]["binds"]
        else:
            rules[0]["binds"] = binds
        planted = dataclasses.replace(house, raw={**house.raw, "provisional_rules": rules})
        assert checks.provisional_rule_problems(catalog, planted) == [wanted], binds


def test_specfirst_compile_refuses_and_the_flag_lists(pairs, tmp_path, capsys):
    import json

    from specfirst import cli

    proposed = {"state": "proposed", "by": "study-statistician", "point": "SME-64"}
    vector = reviewed_vector(pairs[4], pop_safety_rule=proposed)
    decisions = tmp_path / "decisions.jsonl"
    decisions.write_text("".join(json.dumps(r) + "\n" for r in vector), encoding="ascii")
    args = ["compile", "--decisions", str(decisions), "--catalog", "catalog@4",
            "--house", "open-default@4"]
    assert cli.main([*args, "--out", str(tmp_path / "refused")]) == 1
    said = capsys.readouterr().out
    assert "cannot compile: pop.safety.rule (mod-populations): unconfirmed, the " \
           "study-statistician decides it; --allow-proposed compiles it" in said
    assert not (tmp_path / "refused" / "compile.json").exists()
    assert cli.main([*args, "--out", str(tmp_path / "out"), "--allow-proposed"]) == 0
    assert "unconfirmed (2): pop.safety.rule, adae.population-flags" in capsys.readouterr().out
    manifest = json.loads((tmp_path / "out" / "compile.json").read_text(encoding="ascii"))
    assert [item["id"] for item in manifest["unconfirmed"]] == ["pop.safety.rule",
                                                                 "adae.population-flags"]


def test_rebuild_and_edit_refuse_a_vector_nobody_confirmed(pairs, monkeypatch, tmp_path):
    """`specfirst rebuild` and `specfirst edit` compile through the scorer, which allows
    what nobody confirmed; they screen the study's vector first (ADR-030, decision 1)."""
    from types import SimpleNamespace

    from specfirst.edit import loop, rebuild

    proposed = {"state": "proposed", "by": "study-statistician"}
    fake = rebuild.Study("fake", SimpleNamespace(catalog=pairs[4][0]), None,
                         reviewed_vector(pairs[4], pop_safety_rule=proposed), lambda chosen: None)
    monkeypatch.setattr(rebuild, "study", lambda root, name: fake)
    monkeypatch.setattr(loop, "_study", lambda root, name, folder: (fake, fake, []))

    def stop(made):
        raise rebuild.RebuildError("the screen let it through")

    monkeypatch.setattr(rebuild, "old_build", stop)
    refusal = ("pop.safety.rule (mod-populations): unconfirmed, the study-statistician "
               "decides it; --allow-proposed compiles it (ADR-030, decision 1)")
    sets = [["pop.safety.rule", "mod-populations", '{"rule": "dosed"}']]
    for allow, wanted in ((False, refusal), (True, "the screen let it through")):
        said: list[str] = []
        assert rebuild.main(repo_root(), "fake", None, sets, None, False, False, None,
                            out=said.append, allow_proposed=allow) == 1
        assert said == [f"rebuild: FAIL ({wanted})"]
        said.clear()
        assert loop.main(repo_root(), "fake", tmp_path, out=said.append,
                         allow_proposed=allow) == 1
        assert said == [f"edit: FAIL ({wanted})"]


def test_the_edit_page_leaves_the_stamp_out_of_the_footnotes_it_compares():
    """Review G7: an edit that changes only which unconfirmed decisions reach a grid
    changes no footnote of the table."""
    from specfirst.edit import page

    before = {"titles": ["T"], "footnotes": ["Note."]}
    after = {**before, "footnotes": ["Note.", unconfirmed.stamp(["pop.safety.rule"])]}
    assert page._parts(before, after) == []
    other = {**after, "footnotes": ["Other.", unconfirmed.stamp(["pop.safety.rule"])]}
    assert len(page._parts(before, other)) == 1 and "Other." in page._parts(before, other)[0]


def test_a_comparison_of_two_builds_leaves_the_stamp_out():
    from specfirst.machine import separation as sep

    stamped = {"titles": ["T"], "columns": [], "rows": [],
               "footnotes": ["Note.", unconfirmed.stamp(["pop.safety.rule"])]}
    assert unconfirmed.without_stamp(stamped["footnotes"]) == ["Note."]
    assert sep.printed(stamped) == sep.printed({**stamped, "footnotes": ["Note."]})


@pytest.mark.parametrize("footnotes, kept", [
    (["Note.", "STAMP"], ["Note."]),
    (["STAMP"], []),
    ([], []),
    (None, []),
    # A stamp that is not the last footnote is a footnote of the table (ADR-030, decision 1:
    # the stamp is the last footnote): both rules keep it (BACKLOG i35.one-stamp-rule).
    (["STAMP", "Note."], ["STAMP", "Note."]),
    (["Note.", "STAMP", "Other."], ["Note.", "STAMP", "Other."]),
])
def test_one_rule_of_the_stamp_for_the_build_and_the_scorer(footnotes, kept):
    from specfirst.score import parts as partsmod

    text = unconfirmed.stamp(["pop.safety.rule"])
    given = None if footnotes is None else [text if n == "STAMP" else n for n in footnotes]
    wanted = [text if n == "STAMP" else n for n in kept]
    assert unconfirmed.without_stamp(given) == wanted
    assert partsmod.without_stamp(given or []) == wanted
    assert not hasattr(partsmod, "BUILD_STAMP")  # one place holds the stamp's words
