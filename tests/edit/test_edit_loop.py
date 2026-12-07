"""std-3 (PLAN.md sections 7.6 and 13.4, ADR-028): the edit loop on SEP01, and the defects
its checks must see (rule R5).

One folder is written by `specfirst edit` (`loop.main`): the window one day shorter, the
Total column, and an edit no alternative fits. Each plant works on a copy of that folder.

- L1-loop: the control. Three log lines; the folder has no problem; the two catalog edits
  are sound, held to their full builds; the custom edit is flagged, has its record, its
  proposal and its fragment and changes no vector; the page draws every cell with the kind its diff
  gives it, and the kinds add up to the counts of the diff.
- L2-line: the reason of the first log line changed: the second line no longer follows it.
- L3-last: the reason of the last log line changed: no line follows it, and the seal of
  the Decisions view shows it; the next edit refuses the folder and appends nothing.
- L4-removed: the second line removed: the third is numbered 3 at place 2.
- L5-diff: a diff changed after it was logged: not the file the line names; the same for
  the grids of its Changes view.
- L6-old: a line whose old value is not the vector's at that point.
- L7-unflagged: the custom edit logged as a catalog edit: no alternative fits, and it is
  not flagged; and the custom edit with its proposal gone and its fragment changed.
- L8-no-statement: a custom edit without its statement logs nothing, nor one whose
  fragment is no YAML mapping; an edit without its reason logs nothing; an edit to the
  value the vector has logs nothing.
- L9-page: a changed cell drawn as predicted; a predicted cell drawn as not reached; a
  script on the page; the section of an edit gone; the row of a decision gone.
- L10-missed: an edit rebuilt with no cell predicted (a defect of the prediction): the
  edit fails, the log says not sound, and the page draws the cell as missed.
- L11-again: the page written again from the files is the same bytes; the same three
  edits in another folder give the same log, diffs, views and page.

These tests carry the marker `evidence` and are run by the gate std-3.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from specfirst.edit import loop, page, rebuild
from specfirst.paths import repo_root

pytestmark = pytest.mark.evidence

WINDOW = ["ae.teae.end", "mod-ae-emergence", json.dumps({"rule": "last_dose_plus_days",
                                                         "days": 34})]
TOTAL = ["tfl.columns.total", "tfl-ae-summary", json.dumps({"rule": "all_arms"})]
CUSTOM = ["ae.teae.end", "mod-ae-emergence", json.dumps({"rule": "end_of_study"})]
STATEMENT = "Treatment emergence ends at the end of the study."
FRAGMENT = repo_root() / "scripts" / "edit_demo.fragment.yaml"


def _edit(folder: Path, sets: list[str], number: int, **more) -> tuple[int, list[str]]:
    said: list[str] = []
    code = loop.main(repo_root(), "sep01", folder, sets, more.pop("reason", f"reason {number}"),
                     full=more.pop("full", True), time=f"2026-12-07T00:00:{number:02d}Z",
                     out=said.append, **more)
    for line in said:
        print(line)
    return code, said


def _write(folder: Path) -> None:
    assert _edit(folder, WINDOW, 1)[0] == 0
    assert _edit(folder, TOTAL, 2)[0] == 0
    assert _edit(folder, CUSTOM, 3, statement=STATEMENT, fragment=FRAGMENT)[0] == 0


@pytest.fixture(scope="module")
def study() -> rebuild.Study:
    return rebuild.study(repo_root(), "sep01")


@pytest.fixture(scope="module")
def made(tmp_path_factory) -> Path:
    folder = tmp_path_factory.mktemp("edit-loop") / "sep01"
    _write(folder)
    return folder


@pytest.fixture
def copy(made, tmp_path) -> Path:
    folder = tmp_path / "sep01"
    shutil.copytree(made, folder)
    return folder


def _problems(folder: Path, study: rebuild.Study) -> list[str]:
    found = loop.folder_problems(repo_root(), "sep01", folder, study)
    for line in found:
        print(f"  problem: {line}")
    return found


def _lines(folder: Path) -> list[dict]:
    return loop.read_log(folder)


def _rewrite(folder: Path, entries: list[dict]) -> None:
    (folder / loop.LOG).write_text("".join(loop._line(e) + "\n" for e in entries),
                                   encoding="ascii", newline="\n")


def l1_loop(request) -> None:
    folder, study = request.getfixturevalue("made"), request.getfixturevalue("study")
    entries = _lines(folder)
    assert [e["kind"] for e in entries] == ["catalog", "catalog", "custom"]
    assert _problems(folder, study) == []
    for entry in entries[:2]:
        diff = json.loads((folder / entry["diff"]).read_text(encoding="ascii"))
        assert entry["sound"] and entry["referee"] == "full" and diff["full"] == []
        assert entry["cells"]["changed"] == len(diff["changed"]["cells"]) > 0
    custom = entries[2]
    assert custom["id"] == "custom:ae-teae-end-end_of_study" and custom["entry"] == "ae.teae.end"
    filed = (folder / custom["proposal"]).read_text(encoding="ascii")
    assert "kind: add an alternative" in filed and "target: ae.teae.end" in filed
    assert (folder / custom["fragment"]).read_bytes() == FRAGMENT.read_bytes()
    assert f"fragment: {custom['fragment']}" in filed
    records = [json.loads(line) for line in (folder / loop.RECORDS).read_text(
        encoding="ascii").splitlines()]
    assert [(r["id"], r["status"]) for r in records] == [
        ("ae.teae.end", "stated"), ("tfl.columns.total", "stated"),
        ("custom:ae-teae-end-end_of_study", "asked")]
    # The custom edit changes no vector: the window is still the first edit's.
    now = loop.current(study.records, entries, list(study.machine.catalog.keys()))
    assert next(r["value"] for r in now if r["id"] == "ae.teae.end") == json.loads(WINDOW[2])
    drawn = page.drawn((folder / loop.PAGE).read_text(encoding="ascii"))
    for entry in entries[:2]:
        kinds = list(drawn[entry["n"]].values())
        assert kinds.count("changed") == entry["cells"]["changed"]
        assert kinds.count("predicted") == entry["cells"]["surplus"]
        assert kinds.count("missed") == 0
    assert list(drawn[1].values()).count("not-reached") == 3
    assert 3 not in drawn


def l2_line(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    entries = _lines(folder)
    entries[0]["reason"] = "another reason"
    _rewrite(folder, entries)
    assert any("line 2: does not follow the line before it" in p for p in _problems(folder, study))


def l3_last(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    entries = _lines(folder)
    entries[-1]["reason"] = "another reason"
    _rewrite(folder, entries)
    found = _problems(folder, study)
    assert loop.log_problems(folder, study.records) == []
    assert any("not the log the Decisions view was written from" in p for p in found)
    # The next edit would write the views again and so hide the change: it is refused.
    before = (folder / loop.LOG).read_bytes()
    code, said = _edit(folder, ["ae.teae.end", "mod-ae-emergence",
                                json.dumps({"rule": "last_dose_plus_days", "days": 33})], 4)
    assert code == 1 and "not the log the Decisions view was written from" in said[-1]
    assert (folder / loop.LOG).read_bytes() == before


def l4_removed(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    entries = _lines(folder)
    _rewrite(folder, [entries[0], entries[2]])
    found = _problems(folder, study)
    assert any("line 2: numbered 3" in p for p in found)
    assert any("line 2: does not follow" in p for p in found)


def l5_diff(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    path = folder / _lines(folder)[0]["diff"]
    path.write_text(path.read_text(encoding="ascii").replace('"edit-1"', '"edit-9"'),
                    encoding="ascii", newline="\n")
    assert any("changes/0001.json is not the file the line names" in p
               for p in _problems(folder, study))
    path = folder / _lines(folder)[1]["view"]
    path.write_text(path.read_text(encoding="ascii").replace("5 ( 55.6)", "6 ( 66.7)"),
                    encoding="ascii", newline="\n")
    assert any("changes/0002.view.json is not the file the line names" in p
               for p in _problems(folder, study))


def l6_old(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    entries = _lines(folder)
    entries[1]["old"] = {"rule": "active_arms"}
    _rewrite(folder, entries)
    assert any("line 2: the old value of tfl.columns.total" in p
               for p in _problems(folder, study))


def l7_unflagged(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    entries = _lines(folder)
    kept = dict(entries[2])
    entries[2] = {**entries[2], "kind": "catalog", "id": "ae.teae.end",
                  "old": json.loads(WINDOW[2]), "new": json.loads(CUSTOM[2]), "sound": True,
                  "diff": entries[0]["diff"], "diff_sha256": entries[0]["diff_sha256"]}
    _rewrite(folder, entries)
    found = _problems(folder, study)
    assert any(p.startswith("edit 3: no catalog alternative fits") and
               "not flagged as custom" in p for p in found)
    entries[2] = kept
    _rewrite(folder, entries)
    (folder / kept["proposal"]).unlink()
    with open(folder / kept["fragment"], "a", encoding="ascii", newline="\n") as handle:
        handle.write("# changed after it was logged\n")
    found = _problems(folder, study)
    assert any("0003-ae-teae-end-end_of_study.yaml is not there" in p for p in found)
    assert any("0003-ae-teae-end-end_of_study.fragment.yaml is not the file the line names"
               in p for p in found)


def l8_no_statement(request) -> None:
    folder = request.getfixturevalue("copy")
    before = (folder / loop.LOG).read_text(encoding="ascii")
    code, said = _edit(folder, CUSTOM, 4)
    assert code == 1 and "a custom edit needs its statement" in said[-1]
    bad = folder.parent / "bad.yaml"
    bad.write_text("- a list, no fragment\n", encoding="ascii")
    code, said = _edit(folder, CUSTOM, 4, statement=STATEMENT, fragment=bad)
    assert code == 1 and "the fragment bad.yaml is no YAML mapping" in said[-1]
    code, said = _edit(folder, ["demo.age.groups", "mod-demographics",
                                json.dumps({"rule": "lt65_65to80_gt80"})], 4, reason=" ")
    assert code == 1 and "needs its reason" in said[-1]
    code, said = _edit(folder, WINDOW, 4)
    assert code == 1 and "has that value already" in said[-1]
    assert (folder / loop.LOG).read_text(encoding="ascii") == before
    assert not list((folder / loop.PROPOSALS).glob("0004*"))


def l9_page(request) -> None:
    folder, study = request.getfixturevalue("copy"), request.getfixturevalue("study")
    path = folder / loop.PAGE
    text = path.read_text(encoding="ascii")

    def planted(changed: str) -> list[str]:
        assert changed != text
        path.write_text(changed, encoding="ascii", newline="\n")
        return _problems(folder, study)

    one = '<td class="changed" id="e1a-'
    assert text.count(one) == 1
    assert any(p.startswith("edit 1: the cell ") and "is drawn predicted, and is changed" in p
               for p in planted(text.replace(one, '<td class="predicted" id="e1a-')))
    first = text.index('<td class="predicted" id="e1a-')
    hidden = text[:first] + text[first:].replace('<td class="predicted" id="e1a-',
                                                 '<td class="not-reached" id="e1a-', 1)
    assert any("is drawn not-reached, and is predicted" in p for p in planted(hidden))
    assert "the page has a <script>" in planted(text.replace("</body>", "<script></script></body>"))
    gone = text.replace('<section class="edit" id="edit-3">', '<section class="edit">')
    assert any(p == "edit 3 has no section" for p in planted(gone))
    row = '<tr class="decision" id="d-ae.teae.end_mod-ae-emergence" data-key='
    assert row in text
    assert "the decision ae.teae.end (mod-ae-emergence) has no row" in planted(
        text.replace(row, '<tr id="d-ae.teae.end_mod-ae-emergence" data-key='))


def l10_missed(request, tmp_path) -> None:
    study = request.getfixturevalue("study")
    folder = tmp_path / "missed"
    code, said = _edit(folder, WINDOW, 1,
                       plants=rebuild.Plants("L10-missed", cells=lambda cells: set()))
    assert code == 1 and said[-1] == "edit: FAIL"
    entry = _lines(folder)[0]
    assert entry["sound"] is False and entry["problems"] == [
        "not predicted: cells cell:Out_AESUM/r2/c1"]
    kinds = page.drawn((folder / loop.PAGE).read_text(encoding="ascii"))[1]
    assert kinds["cell:Out_AESUM/r2/c1"] == "missed" and "predicted" not in kinds.values()
    found = _problems(folder, study)
    assert found == ["edit 1: a change was not predicted: not predicted: cells "
                     "cell:Out_AESUM/r2/c1"]


def l11_again(request, tmp_path) -> None:
    made = request.getfixturevalue("made")
    text = (made / loop.PAGE).read_bytes()
    assert page.write(made) == [] and (made / loop.PAGE).read_bytes() == text
    again = tmp_path / "again"
    _write(again)
    files = sorted(path.relative_to(made).as_posix() for path in made.rglob("*") if path.is_file())
    assert files == sorted(path.relative_to(again).as_posix() for path in again.rglob("*")
                           if path.is_file())
    assert len(files) == 10
    for name in files:
        assert (made / name).read_bytes() == (again / name).read_bytes(), name


CASES = {"L1-loop": l1_loop, "L2-line": l2_line, "L3-last": l3_last, "L4-removed": l4_removed,
         "L5-diff": l5_diff, "L6-old": l6_old, "L7-unflagged": l7_unflagged,
         "L8-no-statement": l8_no_statement, "L9-page": l9_page, "L10-missed": l10_missed,
         "L11-again": l11_again}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_edit_loop(case, request, tmp_path):
    print(f"\n--- {case}")
    function = CASES[case]
    if "tmp_path" in function.__code__.co_varnames[:function.__code__.co_argcount]:
        function(request, tmp_path)
    else:
        function(request)
