"""std-3 (ADR-028): the parts of the edit loop that need no build: the reading of "equal"
(sound, surplus, strict), the log, the custom flag, the page from hand-made files, and the
commands the edit-decision skill names."""

from __future__ import annotations

import json
import re
import shlex
import shutil
from pathlib import Path

from specfirst import cli, gates, schemas
from specfirst.edit import loop, page, rebuild
from specfirst.paths import repo_root

A, B, C, D = (f"cell:Out_X/r{n}/c1" for n in (1, 2, 3, 4))
E = "cell:Out_Y/r1/c1"


def diff(predicted: list[str], changed: list[str], full: list[str] | None = None) -> dict:
    """A diff as `rebuild.diff` writes it, by hand: the cells predicted and changed."""
    cells = [{"cell": name, "output": rebuild.cell_output(name), "row": "row", "column": "col",
              "before": "1", "after": "2", "ard": [], "analyses": ["An_1"], "columns": {},
              "affected": ["An_1"]} for name in changed]
    made = {"edit": "edit-1", "data": "hand/data", "decisions": [], "failure": None,
            "predicted": {"cells": sorted(predicted), "datasets": ["ADAE"], "kept": ["ADSL"],
                          "rerun": {"datasets": [1, 2], "analyses": [1, 3], "outputs": [1, 2]}},
            "changed": {"columns": {}, "results": [], "cells": cells, "outputs": {},
                        "pending": {}, "warnings": {"before": [], "after": []}},
            "not_predicted": {"columns": [], "results": [],
                              "cells": sorted(set(changed) - set(predicted)), "outputs": []},
            "surplus": rebuild.surplus(set(predicted), set(changed), set(), set(), set(), set()),
            "referee": "rebuild" if full is None else "full"}
    if full is not None:
        made["full"] = full
    return made


# ---- the reading of "equal" ----------------------------------------------------------------


def test_surplus_counts_by_output_and_a_miss_is_no_surplus():
    found = rebuild.surplus({A, B, C, E}, {A, D}, {"adam:X.A", "adam:X.B"}, {"adam:X.A"},
                            {"r1", "r2"}, {"r1"})
    assert found["cells"] == {"predicted": 4, "changed": 2, "caught": 1, "surplus": 3,
                              "share": 0.75}
    assert found["by_output"]["Out_X"] == {"predicted": 3, "changed": 2, "caught": 1,
                                           "surplus": 2, "share": 0.6667}
    assert found["by_output"]["Out_Y"]["surplus"] == 1
    assert found["columns"]["surplus"] == 1 and found["results"]["surplus"] == 1
    assert rebuild.surplus(set(), set(), set(), set(), set(), set())["cells"]["share"] is None


def test_cell_output_reads_a_quoted_output():
    assert rebuild.cell_output("cell:Out%2014-1/r3/c2") == "Out 14-1"


def test_sound_is_observed_within_predicted_and_equal_is_the_strict_reading():
    wide = diff([A, B, C], [A], full=[])
    assert rebuild.sound(wide) and not rebuild.equal(wide)
    assert rebuild.problems(wide) == []
    assert rebuild.problems(wide, strict=True) == [
        "predicted and unchanged: 2 of 3 cells of Out_X"]
    exact = diff([A, B], [A, B], full=[])
    assert rebuild.sound(exact) and rebuild.equal(exact)
    assert rebuild.problems(exact, strict=True) == []
    miss = diff([A], [A, B], full=[])
    assert not rebuild.sound(miss) and not rebuild.equal(miss)
    assert rebuild.problems(miss) == [f"not predicted: cells {B}"]


def test_the_lines_of_a_diff_name_the_referee_and_the_surplus_by_output():
    said = rebuild.surplus_lines(diff([A, B, C, E], [A], full=[]))
    assert said[0] == "  run again: datasets 1 of 2, analyses 1 of 3, outputs 1 of 2"
    assert said[1].startswith("  sound: yes, observed by the full build: 1 of 1 changed cells")
    assert "surplus: 3 of 4 predicted cells unchanged (75.0%)" in said[2]
    assert said[2].endswith("equal (the strict reading): no")
    assert said[3:] == ["    Out_X: predicted 3, changed 1, surplus 2 (66.7%)",
                        "    Out_Y: predicted 1, changed 0, surplus 1 (100.0%)"]
    alone = rebuild.surplus_lines(diff([A], [A]))
    assert "observed by the rebuild itself (no --full" in alone[1]
    assert "sound: NO" in rebuild.surplus_lines(diff([], [A], full=[]))[1]


def test_the_rerun_counts_what_was_made_again():
    prediction = rebuild.Prediction(datasets=["ADAE"], kept=["ADSL", "ADVS"], analyses=["a", "b"],
                                    outputs=["Out_X", "Out_gone"], regridded=["Out_X"],
                                    totals={"analyses": 9, "outputs": 3})
    assert prediction.as_dict()["rerun"] == {"datasets": [1, 3], "analyses": [2, 9],
                                             "outputs": [1, 3]}


# ---- the log ---------------------------------------------------------------------------------

VECTOR = [{"id": "ae.teae.end", "unit": "mod-ae-emergence", "value": {"rule": "no_end"}},
          {"id": "tfl.columns.total", "unit": "tfl-ae-summary", "value": {"rule": "none"}}]
ORDER = [("ae.teae.end", "mod-ae-emergence"), ("tfl.columns.total", "tfl-ae-summary")]


def entry(number: int, previous: str, **more) -> dict:
    return {"n": number, "time": f"2026-12-07T00:00:{number:02d}Z", "study": "hand",
            "reason": f"reason {number}", "previous": previous, **more}


def log(folder: Path) -> list[dict]:
    """Two lines by hand: a catalog edit with its diff, a custom edit with its proposal."""
    (folder / loop.CHANGES).mkdir(parents=True)
    (folder / loop.PROPOSALS).mkdir()
    made = diff([A, B, C, E], [A], full=[])
    rebuild.write(made, folder / loop.CHANGES / "0001.json")
    (folder / loop.PROPOSALS / "0002-x.yaml").write_text("proposal: {id: p0002.x}\n",
                                                         encoding="ascii", newline="\n")
    import hashlib

    one = entry(1, loop.vector_sha(VECTOR), kind="catalog", id="ae.teae.end",
                unit="mod-ae-emergence", old={"rule": "no_end"},
                new={"rule": "last_dose_plus_days", "days": 30}, old_statement="old",
                new_statement="new", diff="changes/0001.json",
                diff_sha256=hashlib.sha256(
                    (folder / "changes/0001.json").read_bytes()).hexdigest(),
                referee="full", sound=True, cells={"predicted": 4, "changed": 1, "surplus": 3})
    two = entry(2, loop._sha(loop._line(one)), kind="custom", id="custom:x",
                unit="mod-ae-emergence", value={"rule": "x"}, statement="X holds.",
                why="entry ae.teae.end has no alternative 'x'", proposal="proposals/0002-x.yaml",
                proposal_sha256=hashlib.sha256(
                    (folder / "proposals/0002-x.yaml").read_bytes()).hexdigest())
    for line in (one, two):
        loop._append(folder, line)
    return [one, two]


def test_a_log_written_by_appending_holds_and_gives_the_vector(tmp_path):
    entries = log(tmp_path)
    assert loop.read_log(tmp_path) == entries
    assert loop.log_problems(tmp_path, VECTOR) == []
    now = loop.current(VECTOR, entries, ORDER)
    assert now[0]["value"] == {"rule": "last_dose_plus_days", "days": 30}
    assert now[1] == VECTOR[1]  # the custom edit changes no decision of the vector


def test_the_decisions_view_seals_the_whole_log(tmp_path):
    """No line follows the last one, so only the seal shows a change of it. The next edit
    takes a folder whose view is of the log without its last line (an edit logged, its
    views not written); the folder check does not."""
    entries = log(tmp_path)
    assert loop.seal_problems(tmp_path, entries) == ["decisions.view.json: not written"]
    assert loop.seal_problems(tmp_path, entries, finished=False) == []
    view = tmp_path / loop.DECISIONS_VIEW
    view.write_text(json.dumps({"log_sha256": loop.log_sha(entries)}), encoding="ascii")
    assert loop.seal_problems(tmp_path, entries) == []
    changed = [entries[0], {**entries[1], "reason": "another reason"}]
    assert loop.log_problems(tmp_path, VECTOR) == []
    for finished in (True, False):
        assert loop.seal_problems(tmp_path, changed, finished) == [loop.SEAL]
        assert loop.seal_problems(tmp_path, entries[:1], finished) == [loop.SEAL]
    view.write_text(json.dumps({"log_sha256": loop.log_sha(entries[:1])}), encoding="ascii")
    assert loop.seal_problems(tmp_path, entries) == [loop.SEAL]
    assert loop.seal_problems(tmp_path, entries, finished=False) == []
    assert loop.seal_problems(tmp_path, [], finished=False) == [loop.SEAL]


def test_no_log_is_a_problem(tmp_path):
    assert loop.log_problems(tmp_path, VECTOR) == ["decisions.log.jsonl: not written"]


def test_a_changed_removed_or_foreign_line_shows(tmp_path):
    entries = log(tmp_path)

    def planted(lines: list[dict], vector=VECTOR) -> list[str]:
        (tmp_path / loop.LOG).write_text("".join(loop._line(e) + "\n" for e in lines),
                                         encoding="ascii", newline="\n")
        return loop.log_problems(tmp_path, vector)

    changed = planted([{**entries[0], "reason": "another"}, entries[1]])
    assert changed == ["decisions.log.jsonl line 2: does not follow the line before it (a line "
                       "was changed, removed or put in, or the vector is another)"]
    removed = planted([entries[1]])
    assert any("line 1: numbered 2" in p for p in removed)
    assert any("line 1: does not follow" in p for p in removed)
    other = planted(entries, [{**VECTOR[0], "value": {"rule": "last_dose_plus_days", "days": 7}},
                              VECTOR[1]])
    assert any("line 1: does not follow" in p for p in other)
    assert any("line 1: the old value of ae.teae.end" in p for p in other)
    assert any("line 1: no reason" in p for p in planted([{**entries[0], "reason": " "}]))
    assert any("kind 'other'" in p for p in planted([{**entries[0], "kind": "other"}]))
    # A line with the same fields, written otherwise than `_line` writes it.
    (tmp_path / loop.LOG).write_text(json.dumps(entries[0], sort_keys=True,
                                                separators=(",", ":")) + "\n",
                                     encoding="ascii", newline="\n")
    assert loop.log_problems(tmp_path, VECTOR) == [
        "decisions.log.jsonl line 1: not in the canonical form"]
    (tmp_path / loop.LOG).write_text("{not json\n", encoding="ascii")
    assert loop.log_problems(tmp_path, VECTOR)[0].startswith("decisions.log.jsonl line 1: not JSON")


def test_a_diff_or_a_proposal_that_is_not_the_file_of_its_line_shows(tmp_path):
    log(tmp_path)
    (tmp_path / "changes/0001.json").write_text("{}\n", encoding="ascii")
    (tmp_path / "proposals/0002-x.yaml").unlink()
    assert loop.log_problems(tmp_path, VECTOR) == [
        "decisions.log.jsonl line 1: changes/0001.json is not the file the line names "
        "(another SHA-256)",
        "decisions.log.jsonl line 2: proposals/0002-x.yaml is not there"]


def test_a_line_that_names_the_files_of_another_edit_or_a_folder_without_its_page_shows(
        tmp_path):
    """Two branches of the folder check that had no plant (review F14): a catalog line that
    names the diff or the grids of another number, and a folder without its page."""
    assert loop._bound(tmp_path, {"n": 2, "view": "changes/0001.view.json"}) == [
        "edit 2: names the view changes/0001.view.json, not changes/0002.view.json"]
    assert loop._bound(tmp_path, {"n": 2, "diff": "changes/0001.json"}) == [
        "edit 2: names the diff changes/0001.json, not changes/0002.json"]
    assert loop._bound(tmp_path, {"n": 2, "diff": "changes/0002.json",
                                  "view": "changes/0002.view.json"}) == []
    assert page.problems(tmp_path) == [f"{loop.PAGE}: not written"]


def test_a_line_whose_number_is_not_an_integer_is_named_not_raised(tmp_path):
    """The files of an edit are found by its number. A line without an integer `n` (none, a
    text, a boolean, which Python counts equal to 1) is named by `log_problems`, and the
    folder check stops there; it raised before (review F17)."""
    entries = log(tmp_path)
    root = repo_root()
    study = rebuild.study(root, "sep01")

    def planted(lines: list[dict]) -> list[str]:
        (tmp_path / loop.LOG).write_text("".join(loop._line(e) + "\n" for e in lines),
                                         encoding="ascii", newline="\n")
        return loop.folder_problems(root, "sep01", tmp_path, study)

    none = planted([{k: v for k, v in entries[0].items() if k != "n"}, entries[1]])
    assert "decisions.log.jsonl line 1: numbered None" in none
    text = planted([entries[0], {**entries[1], "n": "2"}])
    assert "decisions.log.jsonl line 2: numbered '2'" in text
    boolean = planted([{**entries[0], "n": True}, entries[1]])
    assert "decisions.log.jsonl line 1: numbered True" in boolean


def test_the_id_of_a_custom_edit():
    key = ("ae.teae.end", "mod-ae-emergence")
    assert loop.custom_id(key, {"rule": "end_of_study"}) == "custom:ae-teae-end-end_of_study"
    assert loop.custom_id(key, "not a value") == "custom:ae-teae-end"
    assert loop.custom_id(("custom:my-rule", "mod-ae-emergence"), {"rule": "x"}) == (
        "custom:my-rule")
    assert loop.custom_id(("Custom Thing!", "mod-x"), None) == "custom:custom-thing"


def test_the_record_of_a_custom_edit_keeps_only_a_value_that_has_the_form_of_one():
    made = loop.custom_record(3, "custom:x", "mod-ae-emergence", {"rule": "x", "days": 2},
                              "X holds.", "why", "decision-record.v1")
    assert made == {"id": "custom:x", "unit": "mod-ae-emergence",
                    "value": {"rule": "x", "days": 2}, "status": "asked", "source": "none",
                    "scoring": "excluded", "statement": "X holds.",
                    "citations": [{"doc": "answers", "anchor": "edit-3", "quote": "why"}]}
    assert loop.custom_record(3, "custom:x", "mod-x", {"rule": "Not A Rule"}, "s", "r",
                              "decision-record.v1")["value"] is None
    assert loop.custom_record(3, "custom:x", "mod-x", "words", "s", "r",
                              "decision-record")["class"] == "study_input"


SCHEMA = "decision-record.v2"


def test_the_records_of_the_loop_fit_the_record_schema():
    """The custom record went out without `scoring` once (lesson 100): the records both kinds
    of edit write, as `loop` writes them, are held to the schema here. `rebuild.study`
    compiles SEP01's vector and builds nothing."""
    root = repo_root()
    study = rebuild.study(root, "sep01")
    # The default pair's schema: version 2 from catalog-4d (part 4d2), 1 before it.
    assert study.machine.catalog.record_schema == SCHEMA
    custom = loop.custom_record(3, "custom:x", "mod-ae-emergence", {"rule": "x"}, "X holds.",
                                "why", SCHEMA)
    words = loop.custom_record(4, "custom:y", "mod-ae-emergence", "words", "Y holds.", "why",
                               SCHEMA)
    edited = loop.edited_record(study, 1, ("tfl.columns.total", "tfl-ae-summary"),
                                {"rule": "all_arms"}, "why")
    assert edited["status"] == "stated" and edited["scoring"] == "scored"
    for record in (custom, words, edited):
        assert schemas.problems(SCHEMA, record, root=root) == []
    for record in (custom, edited):
        assert schemas.problems(SCHEMA, {k: v for k, v in record.items() if k != "scoring"},
                                root=root) == ["<root>: 'scoring' is a required property"]


# ---- the page --------------------------------------------------------------------------------


def grid(*rows: tuple[str, list[tuple[str, str]]]) -> dict:
    return {"titles": ["Table X"], "columns": [{"id": "c1", "label": "Arm"}],
            "rows": [{"label": label, "cells": [{"id": name, "column": "c1", "text": text}
                                                for name, text in cells]}
                     for label, cells in rows], "footnotes": []}


def folder_with_a_page(tmp_path: Path) -> Path:
    entries = log(tmp_path)
    before = grid(("one", [(A, "1")]), ("two", [(B, "5")]), ("three", [(C, "6")]),
                  ("four", [(D, "7")]))
    after = grid(("one", [(A, "2")]), ("two", [(B, "5")]), ("three", [(C, "6")]),
                 ("four", [(D, "7")]))
    other = grid(("y", [(E, "9")]))
    loop._write_json(tmp_path / loop.CHANGES / "0001.view.json", {
        "outputs": {"Out_X": {"before": before, "after": after, "same": False},
                    "Out_Y": {"before": None, "after": other, "same": True}},
        "not_produced": {}})
    view = {"study": "hand", "data": "hand/data", "catalog": "catalog@3",
            "house": "open-default@3", "edits": 2,
            "log_sha256": loop.log_sha(entries),
            "outputs": {"Out_X": 4, "Out_Y": 1}, "not_produced": {},
            "decisions": [
                {"id": "tfl.columns.total", "unit": "tfl-ae-summary", "value": {"rule": "none"},
                 "statement": "There is no total column.", "origin": "house default",
                 "status": "default", "source": "house_default", "default": True,
                 "citations": [{"doc": "house", "anchor": "tfl.columns.total",
                                "quote": "There is no total column."}],
                 "values_tried": 2, "cells": 4,
                 "reach": {"Out_X": {"cells": 4, "of": 4, "rows": "all"}}},
                {"id": "ae.teae.end", "unit": "mod-ae-emergence",
                 "value": {"rule": "last_dose_plus_days", "days": 30}, "statement": "new",
                 "origin": "edit 1", "status": "stated", "source": "study_input",
                 "default": False,
                 "citations": [{"doc": "answers", "anchor": "edit-1", "quote": "reason 1"}],
                 "values_tried": 1, "cells": 3,
                 "reach": {"Out_X": {"cells": 3, "of": 4,
                                     "rows": [["one", "all"], ["two", "all"],
                                              ["three", ["Arm"]]]}}}],
            "custom": [{"n": 2, "id": "custom:x", "unit": "mod-ae-emergence",
                        "value": {"rule": "x"}, "statement": "X holds.", "reason": "reason 2",
                        "why": "no alternative 'x'", "proposal": "proposals/0002-x.yaml"}]}
    loop._write_json(tmp_path / loop.DECISIONS_VIEW, view)
    return tmp_path


def test_the_page_draws_every_cell_with_its_kind(tmp_path):
    folder = folder_with_a_page(tmp_path)
    assert page.write(folder) == []
    text = (folder / loop.PAGE).read_text(encoding="ascii")
    assert page.drawn(text) == {1: {A: "changed", B: "predicted", C: "predicted",
                                    D: "not-reached", E: "predicted"}}
    # The edited decision stands before the house default; the custom edit is flagged.
    assert text.index('data-key="ae.teae.end/mod-ae-emergence"') < text.index(
        'data-key="tfl.columns.total/tfl-ae-summary"')
    assert 'data-key="custom:x/mod-ae-emergence"' in text
    assert '<span class="before">1</span> <span class="after">2</span>' in text
    assert page.render(folder) == text  # from the files alone: the same bytes


def test_the_page_draws_a_missed_cell_and_holds_its_kinds_against_the_diff(tmp_path):
    folder = folder_with_a_page(tmp_path)
    made = diff([B, C, E], [A, D], full=[])
    rebuild.write(made, folder / loop.CHANGES / "0001.json")
    text = page.render(folder)
    kinds = page.drawn(text)[1]
    assert kinds[A] == "missed" and kinds[D] == "missed" and kinds[B] == "predicted"
    assert page.problems(folder, text) == []
    wrong = text.replace('<td class="missed" id="e1a-cell_Out_X_r1_c1"',
                         '<td class="changed" id="e1a-cell_Out_X_r1_c1"')
    assert wrong != text
    assert page.problems(folder, wrong) == [
        f"edit 1: the cell {A} is drawn changed, and is missed"]


def test_the_page_holds_what_each_cell_prints(tmp_path):
    """Every kind right and a text wrong: a predicted cell printing another number, a
    changed cell with its before and after swapped, a cell of the table before printing
    the text after. `page.problems` names the first cell that does not print its grid."""
    folder = folder_with_a_page(tmp_path)
    text = page.render(folder)
    assert page.problems(folder, text) == []
    five = f'data-key="{B}">5</td>'
    swapped = '<span class="before">2</span> <span class="after">1</span>'
    for old, new, message in (
            (five, f'data-key="{B}">6</td>', f"the cell {B} prints '6', and its grids say '5'"),
            ('<span class="before">1</span> <span class="after">2</span>', swapped,
             f"the cell {A} prints '{swapped}'")):
        assert text.count(old) == 1, old
        found = page.problems(folder, text.replace(old, new))
        assert len(found) == 1 and found[0].startswith(f"edit 1: {message}"), found


def test_a_changed_cell_names_the_row_that_stood_at_its_place_before(tmp_path):
    """A cell ID is a place. After an edit that changes the rows of a table (the age
    groups: the row 65-80 gone, the row <65 at its place), the text before a cell is
    another row's: the lines and the page say whose, so that nobody reads "<65: 42 -> 14"
    where the group below 65 has 14 subjects before and after."""
    item = {"output": "Out_DM", "cell": A, "row": "<65", "column": "Placebo",
            "row_before": "65-80", "column_before": "Placebo", "before": "42 ( 48.8)",
            "after": "14 ( 16.3)"}
    assert rebuild.cell_line(item) == (
        "Out_DM [<65 | Placebo] (before: [65-80 | Placebo]): '42 ( 48.8)' -> '14 ( 16.3)'")
    same = {k: v for k, v in item.items() if not k.endswith("_before")}
    assert rebuild.cell_line(same) == "Out_DM [<65 | Placebo]: '42 ( 48.8)' -> '14 ( 16.3)'"
    folder = folder_with_a_page(tmp_path)
    made = diff([A, B, C, E], [A], full=[])
    made["changed"]["cells"][0] |= {"row": "one", "row_before": "zero", "column": "Arm",
                                    "column_before": "Arm"}
    assert page.moved_labels(made) == {A: "zero"}
    assert rebuild.place_counts(made) == {"moved": 1, "gone": 0, "new": 0}
    gone = {**made["changed"]["cells"][0], "cell": B, "after": None}
    new = {**made["changed"]["cells"][0], "cell": C, "before": None}
    assert rebuild.places_text(rebuild.place_counts({"changed": {"cells": [
        made["changed"]["cells"][0], gone, new]}})) == (
        " (1 at a place another row or column held before; 1 at a place the table no longer "
        "has; 1 at a new place)")
    assert rebuild.places_text(rebuild.place_counts(diff([A], [A]))) == ""
    rebuild.write(made, folder / loop.CHANGES / "0001.json")
    text = page.render(folder)
    assert ('<span class="before">1</span> <span class="was">(before: zero)</span> '
            '<span class="after">2</span>') in text
    assert page.PLACES in text and text.count(page.PLACES) == 1
    assert ("<code>Out_X</code>: 1 changed (1 at a place another row or column held before); "
            "2 predicted, unchanged; 1 not reached") in text
    assert '<td>one <span class="was">(before: zero)</span></td><td>Arm</td>' in text
    assert page.problems(folder, text) == []


def test_the_page_of_a_reason_outside_ascii_is_ascii(tmp_path):
    folder = folder_with_a_page(tmp_path)
    entries = loop.read_log(folder)
    entries[1]["reason"] = "the window " + chr(0x7A97) + " & <b>"
    (folder / loop.LOG).write_text("".join(loop._line(e) + "\n" for e in entries),
                                   encoding="ascii", newline="\n")
    assert page.write(folder) == []
    text = (folder / loop.PAGE).read_text(encoding="ascii")
    assert "the window &#31383; &amp; &lt;b&gt;" in text


# ---- the skill and the gate ------------------------------------------------------------------


def test_the_edit_decision_skill_names_commands_the_cli_takes():
    text = (repo_root() / ".claude/skills/edit-decision/SKILL.md").read_text(encoding="ascii")
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert front and "name: edit-decision" in front.group(1) and "description: " in front.group(1)
    commands = [line.strip() for line in text.splitlines()
                if line.strip().startswith("specfirst edit ")]
    assert len(commands) >= 5
    parser = cli.build_parser()
    for command in commands:
        args = parser.parse_args(shlex.split(command)[1:])
        assert args.command == "edit" and args.study == "<study>"
        if args.set:
            json.loads(args.set[2])
            assert args.show or args.reason
    assert any("--statement" in command for command in commands)
    # Over catalog@4 every edit sets a value nobody confirmed (ADR-030, decision 1).
    assert all(parser.parse_args(shlex.split(command)[1:]).allow_proposed
               for command in commands if " --set " in command)


def test_the_demo_script_makes_the_three_edits_of_the_plan_and_a_custom_one():
    text = (repo_root() / gates.EDIT_DEMO).read_text(encoding="ascii")
    joined = text.replace("\\\n", " ")
    commands = [line.strip() for line in joined.splitlines()
                if line.strip().startswith("specfirst edit ")]
    parser = cli.build_parser()
    parsed = [parser.parse_args(shlex.split(command.replace('"$folder"', "F"))[1:])
              for command in commands]
    assert [(a.set[0], a.set[1]) for a in parsed[:3]] == list(gates.EDIT_THREE)
    assert all(a.study == "cdiscpilot01" and a.full and a.reason and a.time for a in parsed[:3])
    # The pilot's records are proposed over catalog@4 (ADR-030, decision 7).
    assert all(a.allow_proposed for a in parsed)
    assert len(parsed) == 4 and parsed[3].statement and not parsed[3].full
    # Section 7.6, step 2: the custom edit comes with its fragment, written by hand.
    assert parsed[3].fragment.name == "edit_demo.fragment.yaml"
    fragment = repo_root() / "scripts" / parsed[3].fragment.name
    assert loop.fragment_text(fragment).count("_TEEND") == 1


def test_a_fragment_is_an_ascii_yaml_mapping(tmp_path):
    for text, says in (("- a list\n", "is no YAML mapping"), ("", "is no YAML mapping"),
                       ("a: [1\n", "cannot be read as ASCII YAML"),
                       ("a: " + chr(0xE9) + "\n", "cannot be read as ASCII YAML")):
        path = tmp_path / "f.yaml"
        path.write_text(text, encoding="utf-8")
        try:
            loop.fragment_text(path)
        except loop.EditError as error:
            assert says in str(error) and "nothing is logged" in str(error)
        else:
            raise AssertionError(text)
    path.write_text("adam: {ADAE: {columns: []}}\n", encoding="ascii")
    assert loop.fragment_text(path) == "adam: {ADAE: {columns: []}}\n"


def test_a_sample_of_random_edits_that_holds_little_fails(monkeypatch):
    """Issue #45, item 4 (the review of std-3, F4). An edit whose vector does not build
    passes `problems` when its full build fails alike: a sample where fewer than half
    build, or where none changes a printed cell, fails; and `rebuild.main` fails on it."""
    from types import SimpleNamespace

    built, unbuilt, quiet = diff([A], [A], full=[]), {**diff([], [], full=[]), "failure": "x"}, (
        diff([A], [], full=[]))
    said: list[str] = []
    assert rebuild.random_problems([built, unbuilt], 2, said.append) == []
    assert said == ["random edits: 2; 1 build, 1 of them sound; 1 change a printed cell; "
                    "1 do not build"]
    assert rebuild.random_problems([built, unbuilt, unbuilt], 3, said.append) == [
        "random edits: 1 of 3 build, fewer than half"]
    assert rebuild.random_problems([quiet, quiet], 2, said.append) == [
        "random edits: none changes a printed cell"]

    def run_edit(made, old, name, changes, full, seconds):
        seconds["rebuild"] = 0.0
        return dict(unbuilt)

    version3 = SimpleNamespace(catalog=SimpleNamespace(record_schema="decision-record.v1"))
    monkeypatch.setattr(rebuild, "study", lambda root, name: SimpleNamespace(
        name="x", machine=version3, records=[], data=SimpleNamespace(name="x/data"), edits=()))
    monkeypatch.setattr(rebuild, "old_build", lambda made: None)
    monkeypatch.setattr(rebuild, "sample_edits", lambda made, count, seed: [
        (f"random-{n}", {}) for n in range(1, count + 1)])
    monkeypatch.setattr(rebuild, "run_edit", run_edit)
    monkeypatch.setattr(rebuild, "lines", lambda made: [])
    said.clear()
    assert rebuild.main(Path("."), "x", None, None, None, False, True, None, out=said.append,
                        random_edits=4) == 1
    assert said[-3:] == ["  problem: random edits: 0 of 4 build, fewer than half",
                         "  problem: random edits: none changes a printed cell",
                         "rebuild: FAIL"]


def test_std3_gate_has_the_checks_of_the_plan():
    names = [check.name for check in gates.GATES["std-3"]]
    assert names == ["environment", "pins", "lint", "unit tests", "three edits",
                     "P1 of the loop", "random edits", "planted defects", "cache untouched",
                     "ASCII"]


def _demo_folder(folder: Path, plant: str = "") -> None:
    """A demo folder by hand, as far as the gate's checks read it: three catalog lines with
    their diffs, then the custom line. A plant changes one thing."""
    (folder / loop.CHANGES).mkdir(parents=True)
    keys = list(gates.EDIT_THREE)
    if plant == "order":
        keys = [keys[1], keys[0], keys[2]]
    lines = []
    for number, (entry_id, unit) in enumerate(keys, start=1):
        made = diff([A, B], [A], full=[])
        if plant == f"miss-{number}":
            made = diff([B], [A], full=[])
        if plant == f"no-full-{number}":
            made = diff([A, B], [A])
        if plant == f"unlike-{number}":
            made = diff([A, B], [A], full=["grids: 1 differ, for example Out_X"])
        rebuild.write(made, folder / loop.CHANGES / f"{number:04d}.json")
        lines.append(entry(number, "0" * 64, kind="catalog", id=entry_id, unit=unit,
                           diff=f"changes/{number:04d}.json"))
    customs = {"no-custom": 0, "two-custom": 2}.get(plant, 1)
    for number in range(4, 4 + customs):
        lines.append(entry(number, "0" * 64, kind="custom", id="custom:x",
                           unit="mod-ae-emergence", why="no alternative fits",
                           proposal=f"proposals/{number:04d}-x.yaml",
                           **({} if plant == "no-fragment" else
                              {"fragment": f"proposals/{number:04d}-x.fragment.yaml"})))
    for line in lines:
        loop._append(folder, line)


def test_the_checks_of_the_std3_gate_fail(tmp_path, monkeypatch):
    """std-3 (ADR-028, rule R5). The check "three edits" fails when the demo script fails,
    the folder has a problem, the first three lines are not the scripted edits, an edit was
    not held to a full build or is not that build, a change was missed, or the log does not
    end with the one custom edit. P1 fails on a file that differs or is missing, and when
    the first folder is not there. The random edits fail when one study fails."""
    said: list[str] = []
    ctx = gates.Context(tmp_path, "std-3", said.append)
    found: list[str] = []
    monkeypatch.setattr(loop, "folder_problems", lambda root, name, folder: list(found))

    def runner(plant: str = "", code: int = 0, change: str = ""):
        def run(ctx, number):
            folder = ctx.log_dir / f"demo-{number}"
            shutil.rmtree(folder, ignore_errors=True)
            _demo_folder(folder, plant)
            if change == "differ":
                (folder / loop.CHANGES / "0002.json").write_text("{}\n", encoding="ascii")
            if change == "missing":
                (folder / loop.CHANGES / "0002.json").unlink()
            return code, folder
        return run

    try:
        ends = "problem: the log does not end with the one custom edit of the demo"
        for plant, code, problems, says in (
                ("", 0, [], None), ("", 1, [], "scripts/edit_demo.sh: exit 1"),
                ("", 0, ["the page has a <script>"], "problem: the page has a <script>"),
                ("order", 0, [], "problem: the first three lines of the log are not the three "
                                 "scripted edits"),
                ("no-full-2", 0, [], "problem: edit 2: not held to a full build that it equals"),
                ("unlike-3", 0, [], "problem: edit 3: not held to a full build that it equals"
                                    "|problem: edit 3: the rebuild and the full build: grids: "
                                    "1 differ, for example Out_X"),
                ("miss-1", 0, [], f"problem: edit 1: not predicted: cells {A}"),
                ("no-custom", 0, [], ends), ("two-custom", 0, [], ends),
                ("no-fragment", 0, [], "problem: the custom edit of the demo does not keep its "
                                       "fragment")):
            monkeypatch.setattr(gates, "_edit_demo_run", runner(plant, code))
            found[:] = problems
            said.clear()
            assert gates._edit_demo(ctx) is (says is None), (plant, code, problems)
            # Each plant fails for its own reason, and for no other.
            failed = [line for line in said if line.startswith("problem:") or "exit" in line]
            assert failed == ([] if says is None else says.split("|")), (plant, failed)
        for change, code, first, expected in (("", 0, True, True), ("differ", 0, True, False),
                                              ("missing", 0, True, False), ("", 1, True, False),
                                              ("", 0, False, False)):
            shutil.rmtree(ctx.log_dir / "demo-1", ignore_errors=True)
            if first:
                _demo_folder(ctx.log_dir / "demo-1")
            monkeypatch.setattr(gates, "_edit_demo_run", runner("", code, change))
            assert gates._edit_demo_again(ctx) is expected, (change, code, first)
        for codes, expected in (((0, 0), True), ((0, 1), False)):
            given, allowed = iter(codes), []
            monkeypatch.setattr(rebuild, "main", lambda *args, given=given, allowed=allowed,
                                **more: allowed.append(more.get("allow_proposed"))
                                or next(given))
            assert gates._edit_random(ctx) is expected
            assert allowed == [True] * len(gates.EDIT_RANDOM)  # ADR-030, decision 7
    finally:
        ctx.close()
    assert any("DIFFERENT" in line for line in said)
