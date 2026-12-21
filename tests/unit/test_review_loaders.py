"""The vectors that reach the screens of `specfirst rebuild` and `specfirst edit`, and the
scorer's gold, keep the records' reviews (ADR-030, decisions 1 and 2; the review of
catalog-4b, G1 and G2): a record keeps its own review, a house default takes the house's,
and a decision an edit sets has none, so an edit of a study of version 4 needs
`--allow-proposed`. Version 3 keeps its bytes: no record gets a review."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from specfirst.compile import house as houses
from specfirst.edit import loop, rebuild
from specfirst.paths import repo_root
from specfirst.score.candidate import Machine
from specfirst.score.scorer import Case

PAIR = ("catalog@4", "open-default@4")
PAIR_3 = ("catalog@3", "open-default@3")  # the default pair until catalog-4d (part 4d2)
CONFIRMED = {"state": "confirmed", "by": "study-statistician"}
REJECTED = {"state": "rejected", "by": "study-statistician"}


def test_an_edit_keeps_the_reviews_of_what_it_does_not_set():
    order = [("a", "u"), ("b", "u")]
    machine = SimpleNamespace(catalog=SimpleNamespace(keys=lambda: list(order)))
    records = [{"id": "a", "unit": "u", "value": {"rule": "x"}, "review": CONFIRMED},
               {"id": "b", "unit": "u", "value": {"rule": "x"}, "review": CONFIRMED}]
    study = rebuild.Study("s", machine, None, records, lambda chosen: None)
    edited = [records[0], {"id": "b", "unit": "u", "value": {"rule": "y"}}]
    assert study.edited({("b", "u"): {"rule": "y"}}) == edited
    assert study.edited({}) == records
    entry = {"kind": "catalog", "id": "b", "unit": "u", "old": {"rule": "x"},
             "new": {"rule": "y"}}
    assert loop.current(records, [entry], order) == edited
    assert loop.current(records, [], order) == records


def test_the_gold_vector_of_a_case_keeps_its_reviews():
    gold = [{"id": "a", "unit": "u", "value": {"rule": "x"}, "review": CONFIRMED,
             "source": "sap"},
            {"id": "b", "unit": "u", "value": {"rule": "x"}},
            {"id": "c", "unit": "u", "value": None, "review": CONFIRMED}]
    case = Case("c", ("u",), gold, lambda chosen: None, {})
    assert case.gold_vector() == [
        {"id": "a", "unit": "u", "value": {"rule": "x"}, "review": CONFIRMED},
        {"id": "b", "unit": "u", "value": {"rule": "x"}}]


def test_a_review_of_a_default_is_the_houses():
    catalog, house = houses.load_pair(repo_root(), *PAIR)
    provisional = houses.provisional(catalog, house)[0]
    record = {key: provisional[key] for key in ("id", "unit", "value")}
    assert houses.review_of_default(catalog, house, record) == {
        "state": "proposed", "by": provisional["decides"],
        **({"point": provisional["point"]} if provisional.get("point") else {})}
    assert houses.review_of_default(catalog, house, {**record, "value": {"rule": "x"}}) is None
    version_3 = houses.load_pair(repo_root(), "catalog@3", "open-default@3")
    assert houses.review_of_default(*version_3, record) is None


@pytest.fixture(scope="module")
def sep01_v4():
    return rebuild.study(repo_root(), "sep01", Machine(repo_root(), pair=PAIR))


def test_the_vector_of_sep01_carries_the_reviews_of_the_house(sep01_v4):
    from specfirst.gen import sep01

    machine = sep01_v4.machine
    # A default by design is provisional case by case (`when`).
    provisional = {(p["id"], p["unit"], loop._line(p["value"])): p
                   for p in houses.provisional(machine.catalog, machine.house)}
    states = []
    for record in sep01_v4.records:
        key = (record["id"], record["unit"])
        review = record.get("review")
        states.append((review or {}).get("state"))
        case = provisional.get((*key, loop._line(record["value"])))
        if key in sep01.STATED:
            assert review is None, key
        elif case is not None:
            assert review == {"state": "proposed", "by": case["decides"],
                              **({"point": case["point"]} if case.get("point") else {})}, key
        elif review is not None:
            assert review == {"state": "confirmed", "by": "house"}, key
    assert "confirmed" in states and None in states
    version_3 = rebuild.study(repo_root(), "sep01", Machine(repo_root(), pair=PAIR_3))
    assert not any("review" in record for record in version_3.records)


def test_a_stated_value_has_no_review_even_where_it_is_the_houses(sep01_v4):
    """A study that states the house's value has stated it: nobody confirmed it there."""
    from specfirst.gen import sep01, separate

    machine = sep01_v4.machine
    plain = separate.house_vector(machine.catalog, machine.house, features=sep01.FEATURES)
    default = next(r for r in plain if r.get("review") == {"state": "confirmed", "by": "house"})
    key = (default["id"], default["unit"])
    stated = separate.house_vector(machine.catalog, machine.house, {key: default["value"]},
                                   features=sep01.FEATURES)
    assert [r for r in stated if (r["id"], r["unit"]) == key] == [
        {k: default[k] for k in ("id", "unit", "value")}]


def test_the_pilots_vector_keeps_the_kit_records_review_and_the_houses(tmp_path):
    """`pilot_vector` over version 4: a record of the kit keeps its own review, a
    house default takes the house's; over version 3 no record has one."""
    root = repo_root()
    source = root / "kits" / rebuild.PILOT / "gold" / "decisions" / "safety.jsonl"
    records = [json.loads(text) for text in source.read_text(encoding="ascii").splitlines()
               if text.strip()]
    first = next(r for r in records if r.get("value") is not None
                 and not r["id"].startswith("custom:"))
    copy = tmp_path / "kits" / rebuild.PILOT / "gold" / "decisions" / "safety.jsonl"
    copy.parent.mkdir(parents=True)
    copy.write_text("".join(loop._line({**r, "review": CONFIRMED} if r is first else r) + "\n"
                            for r in records), encoding="ascii")
    # The features of the design come from the kit's manifest (issue #38).
    manifest = root / "kits" / rebuild.PILOT / "kit.yaml"
    (tmp_path / "kits" / rebuild.PILOT / "kit.yaml").write_bytes(manifest.read_bytes())
    vector = rebuild.pilot_vector(Machine(root, pair=PAIR), tmp_path)
    reviews = {(r["id"], r["unit"]): r.get("review") for r in vector}
    assert reviews[(first["id"], first["unit"])] == CONFIRMED
    # The other records keep theirs: proposed with a point where docs/state/sme-review.md
    # names them, none elsewhere (catalog-4d, part 4d2).
    stated = {(r["id"], r["unit"]): r.get("review") for r in records if r is not first}
    assert all(reviews[key] == review for key, review in stated.items() if key in reviews)
    assert {"state": "confirmed", "by": "house"} in reviews.values()
    # Over version 3 none, though the kit's records carry theirs; the pilot's record of
    # which subjects ADSL holds is an entry of catalog@4 only, so it is left out there.
    old = tmp_path / "v3" / "kits" / rebuild.PILOT
    (old / "gold" / "decisions").mkdir(parents=True)
    (old / "gold" / "decisions" / "safety.jsonl").write_text(
        "".join(loop._line(r) + "\n" for r in records if r["id"] != "pop.adsl.subjects"),
        encoding="ascii")
    (old / "kit.yaml").write_bytes(manifest.read_bytes())
    assert any("review" in r for r in records)
    assert not any("review" in r
                   for r in rebuild.pilot_vector(Machine(root, pair=PAIR_3), tmp_path / "v3"))


def with_states(study: rebuild.Study, rejected: str | None = None) -> rebuild.Study:
    """The study with every record confirmed, and one rejected."""
    records = [{**r, "review": REJECTED if r["id"] == rejected else CONFIRMED}
               for r in study.records]
    return rebuild.Study(study.name, study.machine, study.data, records, study.arms,
                         study.edits)


def test_rebuild_and_edit_screen_the_loaders_vector_and_each_edit(sep01_v4, monkeypatch,
                                                                  tmp_path):
    """Through the real loader of SEP01 over version 4: its stated decisions carry no
    review, so the old vector is refused without the flag; a rejected record is refused
    with it; and an edit of a vector all confirmed sets a decision nobody confirmed."""
    from specfirst.compile import compiler
    from specfirst.gen import sep01

    def stop(made):
        raise rebuild.RebuildError("the screen let it through")

    monkeypatch.setattr(rebuild, "old_build", stop)
    stated = sorted(sep01.STATED)[0]
    edit = next(r for r in sep01_v4.records if (r["id"], r["unit"]) not in sep01.STATED)
    other = compiler.other_values(sep01_v4.machine.catalog, edit["id"], edit["value"])[0]
    sets = [[edit["id"], edit["unit"], loop._line(other)]]

    def rebuilt(study, allow, changes=None) -> list[str]:
        monkeypatch.setattr(rebuild, "study", lambda root, name: study)
        said: list[str] = []
        assert rebuild.main(repo_root(), "sep01", None if changes else ["all"], changes, None,
                            False, False, None, out=said.append, allow_proposed=allow) == 1
        return said

    said = rebuilt(sep01_v4, False)
    assert said[0].startswith("rebuild: FAIL (") and \
        f"{stated[0]} ({stated[1]}): unconfirmed, it has no review" in said[0], said
    assert rebuilt(sep01_v4, True) == ["rebuild: FAIL (the screen let it through)"]
    said = rebuilt(with_states(sep01_v4, rejected=edit["id"]), True)
    assert f"{edit['id']} ({edit['unit']}): rejected by the study-statistician" in said[0]
    confirmed = with_states(sep01_v4)
    said = rebuilt(confirmed, False, sets)
    assert said[0].startswith(f"rebuild: FAIL (edit: {edit['id']} ({edit['unit']}): "
                              "unconfirmed, it has no review"), said
    assert rebuilt(confirmed, True, sets) == ["rebuild: FAIL (the screen let it through)"]

    monkeypatch.setattr(loop, "_study", lambda root, name, folder: (confirmed, confirmed, []))
    for allow, wanted in ((False, "unconfirmed, it has no review"),
                          (True, "the screen let it through")):
        said = []
        assert loop.main(repo_root(), "sep01", tmp_path, sets=sets[0], reason="a test",
                         out=said.append, allow_proposed=allow) == 1
        assert said[-1].startswith("edit: FAIL (") and wanted in said[-1], said


def test_a_rejected_record_of_a_decisions_file_is_refused(tmp_path):
    path = tmp_path / "changes.jsonl"
    record = {"id": "pop.safety.rule", "unit": "mod-populations", "value": {"rule": "dosed"}}
    path.write_text(loop._line(record) + "\n", encoding="ascii")
    assert rebuild.read_changes(path) == {("pop.safety.rule", "mod-populations"):
                                          {"rule": "dosed"}}
    path.write_text(loop._line({**record, "review": REJECTED}) + "\n", encoding="ascii")
    with pytest.raises(rebuild.RebuildError, match="rejected by the study-statistician"):
        rebuild.read_changes(path)
