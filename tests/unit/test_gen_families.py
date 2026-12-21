"""Phrasing families written by a model (specfirst.gen.natural_families; gen-3b, ADR-049).

Each check is first held against planted defects (rule R5): a rewrite that drops or doubles
a placeholder, changes a number or adds a word in capitals, or is the standard form or the
other open family's text; a read-back that picks another alternative, reads two exchanged
slots, finds the rule not stated exactly, disagrees on the edge rendering, or read another
text than the one accepted; a verifier that misses a planted item; a sealed kit with an open
family and a train kit with the held-out stand-in; a reading note that quotes the stand-in.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from specfirst.compile import catalog as catalogs
from specfirst.compile import house as houses
from specfirst.compile.standard_form import StandardForm
from specfirst.gen import design as designs
from specfirst.gen import documents, natural, pgfix, study
from specfirst.gen import natural_families as families
from specfirst.gen.rng import Stream


@pytest.fixture(scope="module")
def catalog(root):
    return catalogs.load(catalogs.default_dir(root))


@pytest.fixture(scope="module")
def house(root):
    return houses.load(houses.default_dir(root))


@pytest.fixture(scope="module")
def design(catalog):
    for number in range(200):
        found = pgfix.sample(f"families-{number}", study.catalog_label(catalog))
        if designs.features(found)["design.has_efficacy_set"] and len(designs.arms(found)) >= 3:
            return found
    raise AssertionError("no design with three arms and an efficacy-evaluable set")


DECIMALS = "tfl.decimals.rule"
# Phrasings of the frozen catalog@3 that the slot check refuses although they mean the
# same: "65 to 80 years inclusive" writes 80 twice where the statement has it three times;
# "ages in years ...: {cuts}" puts the unit word before the numbers; "decimal places".
KNOWN_FAILING_PHRASINGS = {
    ("demo.age.groups", "lt65_65to80_gt80", "formal"),
    ("demo.age.groups", "lt65_65to80_gt80", "brief"),
    ("demo.age.groups", "lt65_ge65", "brief"),
    ("demo.age.groups", "stated_cuts", "plain"),
    ("demo.age.groups", "stated_cuts", "formal"),
    ("demo.age.groups", "stated_cuts", "brief"),
    ("tfl.decimals.rule", "stated_decimals", "formal"),
    ("tfl.decimals.rule", "stated_decimals", "brief"),
}
# catalog@4 (the default pair from catalog-4d) adds two that do not name DM (BACKLOG
# i36.plain-phrasing-dm).
KNOWN_FAILING_PHRASINGS_V4 = {("pop.adsl.subjects", "all_dm", "plain"),
                              ("pop.adsl.subjects", "exclude_screen_failures", "plain")}
GOOD_DECIMALS = ("For {output}, means are given to {mean} decimals, standard deviations to {sd}, "
                 "medians to {median}, and minima and maxima to {range}.")


def _template(catalog, entry_id, rule):
    return families.template_of(catalog, entry_id, rule)


def test_every_template_of_the_catalog_has_a_probe_value_and_a_key(catalog):
    found = families.templates(catalog)
    assert len(found) == sum(len(entry.alternatives) for entry in catalog.entries.values())
    assert len({one.key for one in found}) == len(found)
    form = StandardForm(catalog)
    failing = set()
    for template in found:
        value = families.probe_value(catalog, template)
        form.render(template.entry, template.unit, value)  # a value of the alternative
        # The catalog's own phrasings are usable rewrites of their template, but those
        # whose unit word stands before its number, or that write a number fewer times.
        phrasings = catalog.read_yaml(catalog.entries[template.entry].phrasings)["alternatives"]
        for name, text in phrasings[template.alternative].items():
            if families.rewrite_problems(catalog, template, text):
                failing.add((template.entry, template.alternative, name))
    assert failing == KNOWN_FAILING_PHRASINGS | (
        KNOWN_FAILING_PHRASINGS_V4 if int(catalog.version) >= 4 else set())
    # Two slots of one template get distinct numbers, so that an exchange shows.
    probe = families.probe_value(catalog, _template(catalog, DECIMALS, "stated_decimals"))
    numbers = [probe[name] for name in ("mean", "sd", "median", "range")]
    assert len(set(numbers)) == 4
    # The edge rendering: numbers 1 and 0 by turns, a list of one item, the longest output.
    edges = {one.key: families.edge_of(catalog, one) for one in found}
    for template in found:
        edge = edges[template.key]
        if edge is not None:
            form.render(template.entry, edge["unit"], edge["value"])
    # Every template with a slot has one; one without a slot, where its output may stand
    # in a unit of a longer phrase.
    plain = [one.key for one in found if edges[one.key] is None and catalog.entries[
        one.entry].alternative(one.alternative).slots]
    assert plain == []
    edge = families.edge_of(catalog, _template(catalog, DECIMALS, "stated_decimals"))
    assert {edge["value"][name] for name in ("mean", "sd", "median", "range")} <= {0, 1}
    window = families.edge_of(catalog, _template(catalog, "ae.teae.end", "last_dose_plus_days"))
    assert window["value"]["days"] == 1
    assert families.templates(catalog, ("tfl-ae-summary",)) and all(
        "tfl-ae-summary" in catalog.entries[one.entry].units
        for one in families.templates(catalog, ("tfl-ae-summary",)))


def test_the_slot_check_of_a_rewrite_fails_on_planted_defects(catalog):
    template = _template(catalog, DECIMALS, "stated_decimals")
    assert families.rewrite_problems(catalog, template, GOOD_DECIMALS) == []
    dropped = GOOD_DECIMALS.replace(", and minima and maxima to {range}", "")
    assert families.rewrite_problems(catalog, template, dropped) == [
        "placeholders: {range} stands 0 times, not once"]
    doubled = GOOD_DECIMALS.replace("medians to {median}", "medians to {median} or {median}")
    assert families.rewrite_problems(catalog, template, doubled)[0].startswith(
        "placeholders: {median} stands 2 times")
    assert families.rewrite_problems(catalog, template, GOOD_DECIMALS.replace(
        "For {output}", "For the table"))[0] == "placeholders: {output} stands 0 times, not 1"
    assert families.rewrite_problems(catalog, template, GOOD_DECIMALS.replace(
        "{range}", "{ranges}"))[0].startswith("placeholders: the statement uses the undeclared")
    window = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    good = "Emergence closes {days} days after the treatment end date, that day included."
    assert families.rewrite_problems(catalog, window, good) == []
    assert families.rewrite_problems(catalog, window, good.replace("days after", "weeks after")) \
        == ["'days' is not in the paragraph"]
    assert families.rewrite_problems(catalog, window, good.replace("that day", "day 1")) == [
        "the number 1 is not in the statement"]
    assert families.rewrite_problems(catalog, window, good + " SAS applies.") == [
        "'SAS' is not in the statement"]
    assert families.rewrite_problems(catalog, window, good + "\nMore.") == [
        "the paragraph is not one line"]
    origin = _template(catalog, "date.studyday.origin", "dm_rfstdtc")
    assert families.rewrite_problems(catalog, origin, "Study day 1 is the date in DM.RFSTDTC.") \
        == []
    assert families.rewrite_problems(catalog, origin, "Study day 1 is the date in DM.RFXSTDTC.") \
        == ["'RFXSTDTC' is not in the statement", "'DM.RFSTDTC' is not in the paragraph"]


def test_a_rewrite_is_rendered_with_the_value_of_a_kit(catalog):
    template = _template(catalog, "tfl.columns.total", "active_arms")
    text = "{output} carries a total column that pools every arm except {control}."
    assert families.rewrite_problems(catalog, template, text) == []
    rendered = families.render(catalog, "tfl.columns.total", "tfl-vitals-by-visit",
                               {"rule": "active_arms", "control": "Placebo"}, text)
    assert rendered == ("The vital signs table by visit carries a total column that pools every "
                        "arm except \"Placebo\".")
    assert natural.slot_problems(rendered, natural.token_groups(
        catalog, "tfl.columns.total", "tfl-vitals-by-visit",
        {"rule": "active_arms", "control": "Placebo"})) == []


def _loop_store(tmp_path: Path) -> natural.Store:
    return natural.Store.load(tmp_path / "store")


def _real(catalog, store: natural.Store, request: dict) -> list[dict]:
    """The items of a read-back request that are not planted."""
    planted = families.decoys(catalog, store)
    return [item for item in request["items"] if item["item"] not in planted]


def _one(catalog, store: natural.Store, request: dict) -> dict:
    found = _real(catalog, store, request)
    assert len(found) == 1, found
    return found[0]


def _right(catalog, record: dict, name: str) -> tuple[str, dict, bool]:
    """What a verifier that reads right answers for a rendering of a record."""
    _, value = families.rendering(record, name)
    alternative = catalog.entries[record["entry"]].alternative(record["alternative"])
    return record["alternative"], {slot.name: natural._scalars(slot, value[slot.name])
                                   for slot in alternative.slots}, True


def _answer(catalog, store: natural.Store, request: dict, judge=None,
            catch: bool = True) -> dict:
    """The verifier, played by the test: `judge(record, rendering)` gives (pick, values,
    exact), or None for the right answer. It answers the planted items right; without
    `catch` it reads a paragraph with a condition added as exact."""
    planted = families.decoys(catalog, store)
    waiting = {item: (record, name)
               for record, _, _, name, item in families._waiting_items(store)}
    items = []
    for item in request["items"]:
        decoy = planted.get(item["item"])
        if decoy is not None:
            items.append({"item": item["item"], "pick": decoy["alternative"], "values": {},
                          "exact": decoy["kind"] == "other" or not catch})
            continue
        record, name = waiting[item["item"]]
        pick, values, exact = (judge and judge(record, name)) or _right(catalog, record, name)
        items.append({"item": item["item"], "pick": pick, "values": values, "exact": exact})
    decoy_item, _, question = families.filler_decoy(catalog)
    filler = [{"item": item["item"], "states": [question] if item["item"] == decoy_item else []}
              for item in request.get("filler") or []]
    return {"items": items, "filler": filler}


def test_the_loop_reads_back_the_alternative_the_values_and_exactness(catalog, tmp_path):
    store = _loop_store(tmp_path)
    template = _template(catalog, DECIMALS, "stated_decimals")
    wanted = [template]
    request = families.rewrite_request(catalog, store, "m2", wanted)
    assert [item["key"] for item in request["items"]] == [template.key]
    assert request["items"][0]["template"] == template.statement
    assert any("Move well away" in rule for rule in request["rules"])
    # Attempt 1: the words "standard deviations" and "medians" exchanged, the placeholders
    # left in their order. The slot check cannot see it (its numbers stand in the order of
    # the statement); the read-back of the values does.
    swapped = GOOD_DECIMALS.replace("standard deviations", "@").replace(
        "medians", "standard deviations").replace("@", "medians")
    lines = families.propose(catalog, store, "m2", wanted, {"items": [
        {"key": template.key, "text": swapped}]}, "write-1")
    assert "slots ok" in lines[0]
    request = families.readback_request(catalog, store)
    real = _real(catalog, store, request)
    # Two renderings of the attempt (probe and edge), and two planted items with them (a
    # condition added; another alternative's statement).
    assert len(real) == 2 and len(request["items"]) == 4
    # The verifier sees the paragraph, the question and the alternatives: no template, no
    # statement, no family, and an ID that says nothing; a planted item looks the same.
    assert all(set(one) == {"item", "paragraph", "question", "alternatives"}
               for one in request["items"])
    shown = json.dumps(request)
    assert template.statement not in shown and "m2" not in shown and template.key not in shown
    assert all("{" not in one["paragraph"] for one in real)
    record = store.families["m2"][template.key]
    probe = record["probe"]
    as_read = {"mean": [str(probe["mean"])], "sd": [str(probe["median"])],
               "median": [str(probe["sd"])], "range": [str(probe["range"])]}
    lines = families.readback(catalog, store, _answer(catalog, store, request, lambda r, name: (
        "stated_decimals", as_read, True) if name == "probe" else None), "read-1")
    assert lines[0] == "call read-1: 2 planted items, none missed"
    assert "MISMATCH" in lines[1] and "sd: read back as" in lines[1] and "agrees" in lines[2]
    assert families.state(store, record, record["attempts"][0]) == "failed"
    # Attempt 2 is right, but the verifier finds a qualifier added in the edge rendering.
    families.propose(catalog, store, "m2", wanted, {"items": [
        {"key": template.key, "text": GOOD_DECIMALS}]}, "write-2")
    request = families.readback_request(catalog, store)
    lines = families.readback(catalog, store, _answer(catalog, store, request, lambda r, name: (
        *_right(catalog, r, name)[:2], False) if name == "edge" else None), "read-2")
    assert "MISMATCH (not exact)" in lines[2]
    # Attempt 3: another alternative is picked. Three failures: the phrasing follows.
    families.propose(catalog, store, "m2", wanted, {"items": [
        {"key": template.key, "text": GOOD_DECIMALS.replace("For {output}", "In {output}")}]},
        "write-3")
    request = families.readback_request(catalog, store)
    lines = families.readback(catalog, store, _answer(catalog, store, request, lambda r, name: (
        "relative_to_data", {}, True)), "read-3")
    assert families.failed(store, record) == 3 and record["attempts"][3]["by"] == "template"
    # The family's phrasing (formal) fails the slot check for this template: plain follows.
    assert families.FALLBACK["m2"] == "formal" and record["attempts"][3]["phrasing"] == "plain"
    assert record["attempts"][3]["slots"] == []
    assert families.rewrite_request(catalog, store, "m2", wanted)["items"] == []
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request), "read-4")
    assert record["accepted"] == 4
    assert families.readback_problems(catalog, store, template, record) == []
    assert families.accepted(store, "m2", template)["by"] == "template"
    # Saved and loaded again as it was.
    store.save()
    again = natural.Store.load(store.folder)
    assert again.families == store.families
    assert (store.folder / "families" / "m2.jsonl").is_file()


def test_a_planted_bad_rewrite_is_rejected_in_a_kit(catalog, tmp_path):
    """The gate's plant: a changed number in the paragraph of a kit."""
    store = _loop_store(tmp_path)
    template = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    text = "Emergence closes {days} days after the treatment end date, that day included."
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": text}]}, "w")
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request), "r")
    value = {"rule": "last_dose_plus_days", "days": 14}
    record = {"id": "ae.teae.end", "unit": "mod-ae-emergence", "value": value}
    paragraph = families.render(catalog, "ae.teae.end", "mod-ae-emergence", value, text)
    assert families.paragraph_problems(catalog, store, record, paragraph, "m1", "train") == []
    bad = paragraph.replace("14", "15")
    found = families.paragraph_problems(catalog, store, record, bad, "m1", "train")
    assert "slot check: the number 15 is not in the statement" in found
    assert "read-back: the paragraph is not the accepted rewrite rendered with the decision's " \
        "value" in found
    # The held-out rule of the splits.
    assert families.paragraph_problems(catalog, store, record, paragraph, "m1", "sealed")[0] \
        .startswith("family: m1 is not a family of a sealed kit")
    held = families.HELD_OUT
    found = families.paragraph_problems(catalog, store, record, paragraph, held, "dev")
    assert found[0].startswith(f"family: {held} is not a family of a dev kit")
    assert found[-1] == f"read-back: the family {held} has no accepted rewrite of the template"


def test_an_abstention_on_a_rewrite_is_a_failed_read_back(catalog, tmp_path):
    store = _loop_store(tmp_path)
    template = _template(catalog, "tfl.columns.total", "none")
    text = "No total column appears in {output}."
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": text}]}, "w")
    store.add_call({"call": "r", "role": "read-back", "abstention": natural.NONE})
    request = families.readback_request(catalog, store)
    assert natural.NONE in request["answer"]["items"][0]["pick"]
    families.readback(catalog, store, _answer(catalog, store, request, lambda r, name: (
        natural.NONE, {}, True)), "r")
    record = store.families["m1"][template.key]
    assert record["attempts"][0]["readback"]["abstained"] and families.failed(store, record) == 1
    # Under an old marker that is also an alternative ID, the pick is ambiguous: no count.
    store.add_call({"call": "old", "role": "read-back", "abstention": "none"})
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": "{output} has no total column."}]}, "w2")
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request, lambda r, name: (
        "none", {}, True)), "old")
    assert record["attempts"][1]["readback"]["ambiguous"]
    assert store.readbacks(record["attempts"][1]) == [] and not record["accepted"]


def _lead(lead: str, text: str) -> str:
    first = text.split(" ", 1)[0]
    if first[:1].isupper() and first[1:2].islower():
        text = text[:1].lower() + text[1:]
    return lead + text


def _keep_call(store: natural.Store, call: str, request: dict, answer: dict) -> None:
    """A call recorded as the loop records it: its request, answer and final message kept
    in calls/ by the SHA-256 the store holds."""
    import hashlib

    texts = {"request.json": json.dumps(request, sort_keys=True) + "\n",
             "answer.json": json.dumps(answer, sort_keys=True) + "\n",
             "message.txt": f"{call}: done\n"}
    folder = store.folder / "calls"
    folder.mkdir(parents=True, exist_ok=True)
    for kind, text in texts.items():
        (folder / f"{call}.{kind}").write_text(text, encoding="ascii", newline="\n")
    store.add_call({"call": call, **{
        key: hashlib.sha256(texts[kind].encode("ascii")).hexdigest()
        for key, kind in families.CALL_FILES.items()}})


def _full_store(catalog, tmp_path: Path, wanted: list) -> natural.Store:
    """A store in which every family covers the catalog: m1 and m2 the statement behind a
    lead-in of their own, the stand-in as the loop writes it; all read back right, by
    calls that caught their planted items, and the repository's filler read again against
    every entry."""
    store = _loop_store(tmp_path)
    for record in natural.Store.load(natural.STORE).filler.values():
        store.filler[record["key"]] = record
    for family, lead in (("m1", "As planned, "), ("m2", "Under this plan, ")):
        request = families.rewrite_request(catalog, store, family, wanted)
        answer = {"items": [{"key": template.key, "text": _lead(lead, template.statement)}
                            for template in wanted]}
        lines = families.propose(catalog, store, family, wanted, answer, f"write-{family}")
        assert all("slots ok" in line for line in lines), lines
        _keep_call(store, f"write-{family}", request, answer)
    families.stand_in(catalog, store, wanted)
    request = families.readback_request(catalog, store, filler=True)
    answer = _answer(catalog, store, request)
    families.readback(catalog, store, answer, "read")
    _keep_call(store, "read", request, answer)
    for family in families.FAMILIES:
        assert all(record["accepted"] for record in store.families[family].values()), family
    return store


@pytest.mark.parametrize("split", ["train", "sealed"])
def test_a_kit_draws_its_families_by_split(catalog, house, design, tmp_path, split):
    units = tuple(catalog.units)
    wanted = families.templates(catalog)
    store = _full_store(catalog, tmp_path, wanted)
    listed = []
    for entry in catalog.entries.values():
        alternative = entry.alternatives[-1]
        value = {"rule": alternative.id, **{slot.name: slot.examples[0]
                                            for slot in alternative.slots}}
        listed += [{"id": entry.id, "unit": unit, "value": value} for unit in entry.units]
    kit = tmp_path / "kit"
    records, written = documents.write(catalog, house, design, listed, "full", units,
                                       Stream("families", split), kit, store, split=split)
    assert written["paragraphs"]["missing"] == 0
    used = {family for family, count in written["families"].items() if count}
    assert used == ({families.HELD_OUT} if split == "sealed" else {"m1", "m2"})
    assert written.get("test_only") == ([families.HELD_OUT] if split == "sealed" else None)
    placed = documents.read_record(kit)["documents"]
    texts = documents.read_texts(kit)
    by_key = {(r["id"], r["unit"]): r for r in records}
    for doc in ("protocol", "sap"):
        anchored = documents.paragraphs(texts[doc])
        for item in placed[doc]["paragraphs"]:
            if item["kind"] != "decision":
                continue
            record = by_key[(item["entry"], item["unit"])]
            assert families.paragraph_problems(catalog, store, record, anchored[item["anchor"]],
                                               item["family"], split) == []
            # The plant: the other side of the split.
            other = "train" if split == "sealed" else "sealed"
            assert families.paragraph_problems(catalog, store, record, anchored[item["anchor"]],
                                               item["family"], other)[0].startswith("family:")


def test_a_reading_note_may_not_quote_the_held_out_family(catalog, root, tmp_path):
    """The stand-in is the catalog's phrasing behind a lead-in: its runs of words that cross
    the lead-in are its own, and a note may not quote them; the phrasing itself is public."""
    store = _loop_store(tmp_path)
    template = _template(catalog, "ae.teae.end", "no_end")
    families.stand_in(catalog, store, [template])
    record = store.families[families.HELD_OUT][template.key]
    assert record["test_only"] is True and record["attempts"][0]["by"] == "template"
    text = record["attempts"][0]["text"]
    assert text.startswith(families.STAND_IN_LEAD)
    with pytest.raises(families.FamilyError):
        families.propose(catalog, store, families.HELD_OUT, [template], {"items": [
            {"key": template.key, "text": text}]}, "w")
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request), "r")
    assert record["accepted"] == 1
    held = families.held_out_runs(catalog, store)
    assert held and all(run[:2] in (("as", "set"), ("set", "out"), ("out", "here"),
                                    ("here", text.split()[4].lower().strip(",.")))
                        or "here" in run for run in held)
    note = f"Some plans say: {text}"
    assert families.note_problems(note, held)
    public = text[len(families.STAND_IN_LEAD):]
    assert families.note_problems(f"Some plans say: {public}", held) == []


def test_no_reading_note_quotes_the_held_out_family(catalog, root):
    """ADR-049, decision 4: the reading notes of every catalog version are free of the
    held-out family of the repository's store (CI holds it on every commit)."""
    held = families.held_out_runs(catalog, natural.Store.load(natural.STORE))
    found = []
    for path in sorted((root / "standard").glob("catalog@*/knowledge/*.md")):
        found += [f"{path.name}: {run}" for run in families.note_problems(
            path.read_text(encoding="ascii"), held)]
    assert found == []


def test_the_command_runs_the_loop_on_templates(root, tmp_path, monkeypatch, capsys):
    """`specfirst gen natural` with --family and --templates: request, proposal, read-back
    and status, each call kept with its request, answer and message."""
    from specfirst.gen import command

    catalog = catalogs.load(catalogs.default_dir(root))
    monkeypatch.setenv("SPECFIRST_REWRITES", str(tmp_path / "store"))
    request = tmp_path / "request.json"
    assert command.main(root, ["natural", "requests", "--family", "m1", "--part", "0/4",
                               "--out", str(request)]) == 0
    part = json.loads(request.read_text(encoding="ascii"))
    every = {one.key for one in families.templates(catalog)}
    assert part["family"] == "m1" and 0 < len(part["items"]) < len(every)
    assert {item["key"] for item in part["items"]} <= every
    assert command.main(root, ["natural", "requests", "--family", "m1", "--part", "4/4",
                               "--out", str(request)]) == 2
    assert command.main(root, ["natural", "requests", "--out", str(request),
                               "--templates"]) == 2  # no family
    template = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    assert command.main(root, ["natural", "requests", "--family", "m1",
                               "--out", str(request)]) == 0
    answer = tmp_path / "answer.json"
    answer.write_text(json.dumps({"items": [{"key": template.key, "text": (
        "Emergence closes {days} days after the treatment end date, that day included.")}]}),
        encoding="ascii")
    message = tmp_path / "message.txt"
    message.write_text("done\n", encoding="ascii")
    capsys.readouterr()
    assert command.main(root, ["natural", "propose", str(answer), "--family", "m1", "--call",
                               "w1", "--request", str(request), "--message", str(message),
                               "--tokens", "10"]) == 0
    assert "slots ok" in capsys.readouterr().out
    asked = tmp_path / "readback.json"
    assert command.main(root, ["natural", "readback-requests", "--templates", "--out",
                               str(asked)]) == 0
    request = json.loads(asked.read_text(encoding="ascii"))
    store = natural.Store.load()
    real = _real(catalog, store, request)
    assert len(real) == 2 and len(request["items"]) == 4
    assert all("{" not in one["paragraph"] for one in real)
    answer.write_text(json.dumps(_answer(catalog, store, request)), encoding="ascii")
    capsys.readouterr()
    assert command.main(root, ["natural", "readback", str(answer), "--templates", "--call",
                               "r1", "--request", str(asked)]) == 0
    out = capsys.readouterr().out
    assert "ACCEPTED" in out and "m1: 1 of" in out and "m2: 0 of" in out
    store = natural.Store.load()
    assert families.accepted(store, "m1", template)["by"] == "w1"
    assert [call["call"] for call in store.calls] == ["w1", "r1"]
    assert store.calls[0]["family"] == "m1" and store.calls[1]["abstention"] == natural.NONE
    assert store.calls[1]["decoys"] == {"planted": 2, "missed": 0}
    kept = sorted(path.name for path in (tmp_path / "store" / "calls").iterdir())
    assert kept == ["r1.answer.json", "r1.request.json", "w1.answer.json", "w1.message.txt",
                    "w1.request.json"]
    # The stand-in: written by the command from the catalog, never asked of a model.
    with pytest.raises(SystemExit):
        command.main(root, ["natural", "requests", "--family", families.HELD_OUT, "--out",
                            str(request)])
    capsys.readouterr()
    assert command.main(root, ["natural", "stand-in", "--templates"]) == 0
    out = capsys.readouterr().out
    assert f"{families.HELD_OUT} (test-only stand-in): 0 of" in out
    store = natural.Store.load()
    assert len(store.families[families.HELD_OUT]) == len(every)
    assert all(record["test_only"] for record in store.families[families.HELD_OUT].values())
    # A used call ID is refused before any file is written (review of gen-3b, G9).
    kept_answer = (tmp_path / "store" / "calls" / "w1.answer.json").read_bytes()
    other = tmp_path / "other.json"
    other.write_text(json.dumps({"items": []}), encoding="ascii")
    capsys.readouterr()
    assert command.main(root, ["natural", "propose", str(other), "--family", "m1", "--call",
                               "w1", "--request", str(asked), "--message",
                               str(message)]) == 1
    assert "the call w1 is in the store already" in capsys.readouterr().out
    assert (tmp_path / "store" / "calls" / "w1.answer.json").read_bytes() == kept_answer
    # A writer's call voided (G1): recorded with its files, its family and the mark.
    assert command.main(root, ["natural", "void", str(other), "--family", "m1", "--call",
                               "w0", "--request", str(asked), "--message", str(message),
                               "--tokens", "5", "--voided-by", "abc1234",
                               "--reason", "a pilot"]) == 0
    store = natural.Store.load()
    voided = next(call for call in store.calls if call["call"] == "w0")
    assert voided["role"] == "rewrite" and voided["family"] == "m1"
    assert voided["voided"] == {"by": "abc1234", "reason": "a pilot"}
    assert [line for line in families.call_file_problems(store) if "w0" in line] == []
    assert any("call r1: no message_sha256" in line   # read back above without --message
               for line in families.call_file_problems(store))
    capsys.readouterr()
    assert command.main(root, ["natural", "status", "--templates"]) == 0
    assert "3 calls (1 voided)" in capsys.readouterr().out


def test_the_checks_of_the_gate_gen_3b_on_a_full_store(catalog, root, tmp_path, monkeypatch):
    """The gate's checks pass on a store in which every family covers the catalog, and each
    of their planted defects is reported (rule R5). The gate reads the repository's store;
    here it is given this one."""
    from specfirst.gen import gate3b

    store = _full_store(catalog, tmp_path, families.templates(catalog))
    store.save()
    monkeypatch.setenv("SPECFIRST_REWRITES", str(store.folder))
    monkeypatch.setattr(natural.Store, "load", classmethod(lambda cls, folder=None: store))
    for name in ("store", "loop", "documents_all_units"):
        lines: list[str] = []
        assert getattr(gate3b, name)(root, lines.append), "\n".join(lines)
        assert not any("MISSES" in line for line in lines), name
        assert any("planted" in line for line in lines), name
    lines = []
    gate3b.likeness(root, lines.append)
    assert "the check reports it" in lines[0]
    # The held-out stand-in: denied to the reader, a canary source, and quoted by no note.
    lines = []
    assert gate3b.held_out(root, lines.append), "\n".join(lines)
    assert "the check reports it" in lines[0]
    assert any("canaries found" in line and not line.endswith(": 0 canaries found")
               for line in lines if "planted" in line)


def test_a_verifier_that_misses_a_planted_item_records_nothing(catalog, tmp_path):
    """Rule R5 for the verifier: every read-back request carries planted items, and a call
    that misses one records no read-back."""
    store = _loop_store(tmp_path)
    template = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    text = "Emergence closes {days} days after the treatment end date, that day included."
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": text}]}, "w")
    request = families.readback_request(catalog, store)
    planted = families.decoys(catalog, store)
    assert sorted(one["kind"] for one in planted.values()) == ["added", "other"]
    added = next(one for one in planted.values() if one["kind"] == "added")
    assert added["paragraph"].endswith(families.DECOY_CONDITIONS[0]) or \
        added["paragraph"].endswith(families.DECOY_CONDITIONS[1])
    record = store.families["m1"][template.key]
    # A lax verifier reads the paragraph with a condition added as exact.
    lines = families.readback(catalog, store, _answer(catalog, store, request,
                                                      catch=False), "lax")
    assert lines[0].startswith("DECOY MISSED") and "a condition added" in lines[0]
    assert record["attempts"][0]["readback"] is None and not record["accepted"]
    # A planted item left out of the answer is missed too.
    answer = _answer(catalog, store, request)
    answer["items"] = [item for item in answer["items"] if item["item"] not in planted]
    assert "not answered" in families.readback(catalog, store, answer, "short")[0]
    # Another alternative's statement read as this alternative.
    answer = _answer(catalog, store, request)
    for item in answer["items"]:
        if planted.get(item["item"], {}).get("kind") == "other":
            item["pick"] = "last_dose_plus_days"
    assert "the statement of" in families.readback(catalog, store, answer, "blind")[0]
    assert record["attempts"][0]["readback"] is None
    # A verifier that catches them: accepted, and its read-back says so.
    lines = families.readback(catalog, store, _answer(catalog, store, request), "strict")
    assert lines[0] == "call strict: 2 planted items, none missed" and "ACCEPTED" in lines[-1]
    assert record["attempts"][0]["readback"]["decoys"] == {"planted": 2, "missed": 0}
    assert families.calibrated(record["attempts"][0]["readback"])


def test_the_filler_is_read_again_with_a_planted_paragraph(catalog, tmp_path):
    store = _loop_store(tmp_path)
    # The repository's filler as gen-3a accepted it, before any second reading.
    for record in natural.Store.load(natural.STORE).filler.values():
        store.filler[record["key"]] = {key: value for key, value in record.items()
                                       if key != "again"}
    request = families.readback_request(catalog, store, filler=True)
    decoy_item, text, question = families.filler_decoy(catalog)
    assert decoy_item in {item["item"] for item in request["filler"]}
    assert len(request["filler"]) == len(store.accepted_filler()) + 1
    assert question in request["filler_questions"]
    # A verifier that finds nothing in any filler paragraph misses the planted one.
    lax = {"items": [], "filler": [{"item": item["item"], "states": []}
                                   for item in request["filler"]]}
    assert families.readback(catalog, store, lax, "lax")[0].startswith("DECOY MISSED")
    assert not any(record.get("again") for record in store.filler.values())
    lines = families.readback(catalog, store, _answer(catalog, store, request), "strict")
    assert lines[0].startswith("call strict: 1 planted items")
    assert all(families.calibrated(record["again"][-1]) for record in store.filler.values())
    assert families.readback_request(catalog, store, filler=True)["filler"] == []


def test_a_read_back_is_bound_to_the_text_and_needs_both_renderings(catalog, tmp_path):
    """Q2 of the owner: the edge rendering is read back too, a read-back counts for the
    text it read (by hash), and an open family's text is neither the standard form nor the
    other family's (Q3)."""
    store = _loop_store(tmp_path)
    template = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    text = "Emergence closes {days} days after the treatment end date, that day included."
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": text}]}, "w1")
    record = store.families["m1"][template.key]
    assert record["edge"]["value"]["days"] == 1
    request = families.readback_request(catalog, store)
    assert any("closes 1 days" in one["paragraph"] for one in _real(catalog, store, request))
    # The probe rendering agrees, the edge one is read with another value: the attempt fails.
    lines = families.readback(catalog, store, _answer(catalog, store, request, lambda r, name: (
        "last_dose_plus_days", {"days": ["2"]}, True) if name == "edge" else None), "r1")
    assert "agrees" in lines[1] and "MISMATCH" in lines[2] and not record["accepted"]
    assert families.failed(store, record) == 1
    # Attempt 2, read right on both renderings: accepted, and it stands.
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": text.replace("Emergence", "The emergent period")}]}, "w2")
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request), "r2")
    assert record["accepted"] == 2
    assert families.readback_problems(catalog, store, template, record) == []
    attempt = record["attempts"][1]
    assert {item["rendering"] for item in [attempt["readback"], *attempt["again"]]} == {
        "probe", "edge"}
    # The plant: the text edited after its read-back.
    text_read = attempt["text"]
    attempt["text"] = text_read.rstrip(".") + ", as planned."
    assert families.readback_problems(catalog, store, template, record) == [
        "no read-back of the accepted rewrite for the hash of its text"]
    attempt["text"] = text_read
    # The plant: the edge read-back taken away.
    kept = attempt["readback"] if attempt["readback"]["rendering"] == "probe" else \
        attempt["again"][0]
    attempt["readback"], attempt["again"] = kept, []
    assert families.readback_problems(catalog, store, template, record) == [
        "no agreeing read-back of the accepted rewrite, edge rendering"]
    # Sameness: m2 may not take the m1 text, nor the statement.
    lines = families.propose(catalog, store, "m2", [template], {"items": [
        {"key": template.key, "text": attempt["text"]}]}, "w3")
    assert "SAME: the text is the m1 text of the template" in lines[0]
    lines = families.propose(catalog, store, "m2", [template], {"items": [
        {"key": template.key, "text": template.statement}]}, "w4")
    assert "SAME: the text is the standard form of the template" in lines[0]
    assert families.failed(store, store.families["m2"][template.key]) == 2


def test_the_leak_check_of_the_skills_reads_the_family_templates(catalog, tmp_path):
    """The read track's leak check (`harness.knowledge`) reads the families too: a skill
    may not quote six words of a template's literal parts (base's answer (b))."""
    from specfirst.harness import knowledge

    store = _loop_store(tmp_path)
    template = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    text = ("Emergence of an event closes {days} days after the date of the last dose of "
            "the treatment, that day counted in.")
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key, "text": text}]}, "w")
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request), "r")
    store.save()
    runs = knowledge.store_paragraphs(store.folder)
    assert "Emergence of an event closes" not in runs  # five words: no run
    assert "days after the date of the" in runs
    assert all("{" not in run for run in runs)
    note = "A plan may say that the window ends days after the date of the last dose."
    assert knowledge.leaks(note, [], runs) == [
        "quotes the paragraph 'days after the date of the...'",
        "quotes the paragraph 'after the date of the last...'",
        "quotes the paragraph 'the date of the last dose...'"]
    # Across a placeholder there is no run: its value stands between the words.
    assert knowledge.leaks("an event closes 14 days after", [], runs) == []


def test_a_read_back_asks_for_the_output_its_paragraph_names(catalog, tmp_path):
    """The edge rendering of a decision per table family names another output than its
    template; its question, and that of its planted item, ask for that output. The first
    read-back of the repository's store asked for the template's output, and a careful
    verifier read all 92 such items, planted ones included, as stating no alternative."""
    store = _loop_store(tmp_path)
    families.stand_in(catalog, store, families.templates(catalog))
    request = families.readback_request(catalog, store)
    unit_of = {item: record["unit"]
               for record, _, _, _, item in families._waiting_items(store)}
    unit_of.update({item: unit_of[decoy["of"]]
                    for item, decoy in families.decoys(catalog, store).items()})
    phrases = sorted({unit.phrase for unit in catalog.units.values() if unit.phrase},
                     key=len, reverse=True)
    elsewhere = 0
    for item in request["items"]:
        asked = next((phrase for phrase in phrases
                      if item["question"].endswith(f"(for {phrase})")), None)
        if asked is None:
            continue
        assert asked in item["paragraph"], item
        elsewhere += asked != catalog.units[unit_of[item["item"]]].phrase
    assert elsewhere > 0


def test_a_voided_call_is_kept_and_counts_for_nothing(catalog, tmp_path):
    """ADR-009 decision 1 keeps every call: one that answered a defective request is
    recorded with its request, answer and tokens, marked voided, and no read-back of it
    counts (the base session, on defect fa0a047)."""
    store = _loop_store(tmp_path)
    template = _template(catalog, "ae.teae.end", "last_dose_plus_days")
    families.propose(catalog, store, "m1", [template], {"items": [
        {"key": template.key,
         "text": "Emergence closes {days} days after the treatment end date, that day "
                 "included."}]}, "w1")
    request = families.readback_request(catalog, store)
    families.readback(catalog, store, _answer(catalog, store, request), "r1")
    store.add_call({"call": "r1", "request_sha256": "a", "answer_sha256": "b"})
    record = store.families["m1"][template.key]
    assert record["accepted"] == 1
    assert families.readback_problems(catalog, store, template, record) == []
    mark = {"by": "fa0a047", "reason": "the question named another output"}
    # A call not in the store is recorded with the mark, and nothing else.
    line = families.void_call(store, {"call": "r0", "request_sha256": "c",
                                      "answer_sha256": "d"}, mark)
    assert "recorded, voided by fa0a047" in line and store.voided("r0")
    assert families.voided_problems(store) == []
    # A call in the store is marked only with the request and answer it holds.
    with pytest.raises(families.FamilyError, match="another answer_sha256"):
        families.void_call(store, {"call": "r1", "request_sha256": "a",
                                   "answer_sha256": "x"}, mark)
    assert not store.voided("r1")
    # A call that left read-backs or texts in the store is refused: they would stay in force
    # (review of gen-3b, G10).
    with pytest.raises(families.FamilyError, match="left 2 texts or read-backs"):
        families.void_call(store, {"call": "r1", "request_sha256": "a",
                                   "answer_sha256": "b"}, mark)
    store.add_call({"call": "w1", "request_sha256": "e", "answer_sha256": "f"})
    with pytest.raises(families.FamilyError, match="a text written by the voided call w1"):
        families.void_call(store, {"call": "w1", "request_sha256": "e",
                                   "answer_sha256": "f"}, mark)
    assert not store.voided("r1") and not store.voided("w1")
    # The plants, marked by hand: the call behind the accepted rewrite's read-backs voided,
    # then the call that wrote it.
    next(call for call in store.calls if call["call"] == "r1")["voided"] = mark
    assert families.voided_problems(store)[0].endswith("a read-back of the voided call r1")
    assert families.readback_problems(catalog, store, template, record) == [
        "no read-back of the accepted rewrite for the hash of its text"]
    with pytest.raises(families.FamilyError, match="voided already"):
        families.void_call(store, {"call": "r1", "request_sha256": "a",
                                   "answer_sha256": "b"}, mark)
    next(call for call in store.calls if call["call"] == "w1")["voided"] = mark
    assert f"m1 {template.key} attempt 1: a text written by the voided call w1" in \
        families.voided_problems(store)


def test_the_leak_check_compares_words_and_its_catalog_runs_stand_in_their_files(root):
    """A quote of a run is a quote whatever its case and punctuation; a run the catalog's
    own files said first is named, with a file that holds it, never a reading note."""
    from specfirst.harness import knowledge

    runs = ["days after the date of the"]
    assert knowledge.leaks("Ends 3 DAYS AFTER THE DATE, of the last dose.", [], runs) == [
        "quotes the paragraph 'days after the date of the...'"]
    assert knowledge.leaks("days after the dated of the", [], runs) == []
    for label, named in knowledge.CATALOG_RUNS.items():
        for run, path in named.items():
            assert run == knowledge.words(run) and len(run.split()) == knowledge.RUN_WORDS
            assert path.startswith(f"standard/{label}/") and "/knowledge/" not in path
            text = (root / path).read_text(encoding="ascii")
            assert f" {run} " in f" {knowledge.words(text)} "


def test_a_family_record_ends_with_its_key_so_no_canary_is_a_readers_line():
    """The canary scan cuts a long line of the store into pieces of 80 characters; the last
    piece of a family record holds its key, a hash, so it is never the end of a line a
    reader writes (a question ends with `"unit": "<unit>"}`)."""
    import json

    from specfirst.harness import canary

    def tail(line: str) -> str:
        squeezed = canary.squeeze(line)
        return squeezed[(len(squeezed) - 1) // canary.PIECE * canary.PIECE:]

    def holds_key(line: str, key: str) -> bool:
        last = tail(line)
        return len(last) < canary.MIN or len(canary.squeeze(line)) <= canary.LONG or key in last

    folder = natural.store_dir() / natural.FAMILIES_FOLDER
    old_form = 0
    for path in sorted(folder.glob("*.jsonl")):
        for line in path.read_text(encoding="ascii").splitlines():
            record = json.loads(line)
            assert line.endswith(f'"key": "{record["key"]}"}}') and holds_key(line, record["key"])
            # The plant: the same record with its keys sorted, as the store wrote it before.
            if not holds_key(json.dumps(record, sort_keys=True), record["key"]):
                old_form += 1
    assert old_form > 0


def test_a_note_that_quotes_a_run_of_a_phrasing_not_named_is_a_leak(root, tmp_path,
                                                                   monkeypatch):
    """Only the runs `CATALOG_RUNS` names for the catalog's version are its words beyond its
    statements and meanings (ADR-049, decision 10 as amended; review of gen-3b, G5). The
    check itself, planted three ways: a reading note that quotes a run of a family's
    template that a phrasing of the catalog holds and the list does not name; a note that
    quotes a long paragraph of the store with its capitals changed and a line break, which
    the comparison of squeezed text misses and the comparison by words finds; and the
    catalog's runs named for another version, so that the skills' quotes of them are
    leaks. The first two on a copy of the catalog and the skills, as the read gate plants."""
    import shutil

    from specfirst.compile import versions
    from specfirst.harness import knowledge
    from specfirst.harness import task as tasks

    catalog, _ = houses.load_pair(root)
    named = knowledge.CATALOG_RUNS[catalog.label]
    paragraphs = knowledge.store_paragraphs(natural.store_dir())
    stated = "|".join(f" {knowledge.words(line)} "
                      for line in knowledge.catalog_text(catalog).splitlines())
    phrased = " ".join(f" {knowledge.words(path.read_text(encoding='ascii'))} " for path in
                       sorted((root / "standard" / catalog.label / "phrasings").glob("*.yaml")))
    run = next(run for run in sorted({knowledge.words(p) for p in paragraphs})
               if len(run.split()) == knowledge.RUN_WORDS and f" {run} " in phrased
               and f" {run} " not in stated and run not in named)
    long = next(p for p in sorted(paragraphs)
                if len(knowledge._squeeze(p)) >= knowledge.MIN_PARAGRAPH
                and len(p.split()) > knowledge.RUN_WORDS
                and f" {knowledge.words(p)} " not in stated)
    moved = knowledge._squeeze(long).swapcase().replace(" ", "\n", 1)
    assert knowledge._squeeze(long) not in knowledge._squeeze(moved)
    assert knowledge.words(moved) == knowledge.words(long)
    copy_root = tmp_path / "root"
    shutil.copytree(catalogs.default_dir(root), catalogs.default_dir(copy_root))
    shutil.copytree(houses.default_dir(root), houses.default_dir(copy_root))
    shutil.copy(root / versions.VERSIONS, copy_root / versions.VERSIONS)
    shutil.copytree(root / tasks.SKILLS, copy_root / tasks.SKILLS)
    assert knowledge.problems(copy_root, [], paragraphs) == []
    for unit, note in ((knowledge.UNITS[0], f"A plan may say {run}."),
                       (knowledge.UNITS[1], f"A plan may say:\n{moved}")):
        path = tasks.skill_path(copy_root, unit)
        path.write_text(path.read_text(encoding="ascii") + f"\n{note}\n", encoding="ascii")
    found = knowledge.problems(copy_root, [], paragraphs)
    assert f"{knowledge.UNITS[0]}: quotes the paragraph '{run}...'" in found, found
    quoted = f"{knowledge.UNITS[1]}: quotes the paragraph '{knowledge._squeeze(long)[:60]}...'"
    assert quoted in found, found
    # The catalog's runs named for another version: each is a leak again.
    monkeypatch.setattr(knowledge, "CATALOG_RUNS", {"catalog@99": named})
    found = knowledge.problems(root, [], paragraphs)
    assert all(any(f": quotes the paragraph '{run}...'" in line for line in found)
               for run in named), found
