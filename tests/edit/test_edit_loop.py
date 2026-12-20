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
- L12-folder: the other branches of the folder check, each on its own copy (the review of
  std-3, F2, F6, F10): a line not in the canonical form; a sound line with problems; a
  line with no diff, or naming another edit's diff, or whose diff changes another
  decision; a custom line with another ID or no proposal; the custom record not asked;
  an edited decision without its record; the grids gone; a changed cell in no grid; a
  Decisions view that is not the vector or the custom edits of the log; a cell printing
  another text.

Over catalog@4 the records of SEP01 count as proposed (ADR-030, decision 7): every edit
passes --allow-proposed, and the first, without it, is refused, naming exactly the records
of SEP01 whose review is not confirmed (catalog-4d2; base, 2026-12-20).

These tests carry the marker `evidence` and are run by the gate std-3.
"""

from __future__ import annotations

import json
import re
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


REFUSED = re.compile(r"([\w.:-]+) \(([\w-]+)\): unconfirmed, ")


def unconfirmed_of(records: list[dict]) -> set[tuple[str, str]]:
    """The records a build of record version 2 refuses without --allow-proposed, by the
    rule of ADR-030 decision 1: a value whose review is missing or proposed."""
    return {(r["id"], r["unit"]) for r in records if r.get("value") is not None
            and (r.get("review") or {}).get("state", "proposed") == "proposed"}


def _edit(folder: Path, sets: list[str], number: int, **more) -> tuple[int, list[str]]:
    said: list[str] = []
    more.setdefault("allow_proposed", True)
    code = loop.main(repo_root(), "sep01", folder, sets, more.pop("reason", f"reason {number}"),
                     full=more.pop("full", True), time=f"2026-12-07T00:00:{number:02d}Z",
                     out=said.append, **more)
    for line in said:
        print(line)
    return code, said


def _write(folder: Path) -> None:
    code, said = _edit(folder, WINDOW, 1, allow_proposed=False)
    expected = unconfirmed_of(rebuild.study(repo_root(), "sep01").records)
    assert code == 1 and said[-1].startswith("edit: FAIL (") and expected
    assert set(REFUSED.findall(said[-1])) == expected
    assert not (folder / loop.LOG).exists()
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


def l12_folder(request, tmp_path) -> None:
    """The branches of the folder check that L1 to L11 leave alone, each planted on its own
    copy of the folder, each with its message."""
    made, study = request.getfixturevalue("made"), request.getfixturevalue("study")

    def planted(name: str, change) -> list[str]:
        folder = tmp_path / name
        shutil.copytree(made, folder)
        print(f"  plant {name}")
        change(folder)
        return _problems(folder, study)

    def lines(change):
        def plant(folder: Path) -> None:
            entries = _lines(folder)
            change(entries)
            _rewrite(folder, entries)
        return plant

    def records(change):
        def plant(folder: Path) -> None:
            path = folder / loop.RECORDS
            kept = [json.loads(line) for line in path.read_text(encoding="ascii").splitlines()]
            path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in change(kept)),
                            encoding="ascii", newline="\n")
        return plant

    def edit_json(name: str, change):
        def plant(folder: Path) -> None:
            path = folder / name
            value = json.loads(path.read_text(encoding="ascii"))
            change(value)
            path.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n",
                            encoding="ascii", newline="\n")
        return plant

    def gone_row(view: dict) -> None:
        for grid in (view["outputs"]["Out_AESUM"]["before"],
                     view["outputs"]["Out_AESUM"]["after"]):
            grid["rows"] = [row for row in grid["rows"] if not any(
                cell["id"] == "cell:Out_AESUM/r2/c1" for cell in row["cells"])]

    cases = [
        ("canonical", lambda folder: (folder / loop.LOG).write_text(
            "".join(json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n"
                    for e in _lines(folder)), encoding="ascii", newline="\n"),
         "decisions.log.jsonl line 1: not in the canonical form"),
        ("sound-with-problems", lines(lambda e: e[0].update(
            problems=["the rebuild and the full build: planted"])),
         "edit 1: the rebuild and the full build: planted"),
        ("no-diff", lines(lambda e: [e[1].pop(k) for k in ("diff", "diff_sha256")]),
         "edit 2: no diff"),
        ("another-diff", lines(lambda e: e[1].update(diff=e[0]["diff"],
                                                       diff_sha256=e[0]["diff_sha256"])),
         "edit 2: names the diff changes/0001.json, not changes/0002.json"),
        ("diff-of-another-edit", lambda folder: shutil.copyfile(
            folder / "changes/0001.json", folder / "changes/0002.json"),
         "edit 2: its diff does not change tfl.columns.total (tfl-ae-summary) from the line's "
         "old value to its new one"),
        ("custom-id", lines(lambda e: e[2].update(id="ae.teae.end.custom")),
         "edit 3: a custom edit with the ID 'ae.teae.end.custom'"),
        ("no-proposal-field", lines(lambda e: [e[2].pop(k) for k in (
            "proposal", "proposal_sha256")]), "edit 3: a custom edit that files no proposal"),
        ("custom-stated", records(lambda kept: [
            {**r, "status": "stated"} if r["id"].startswith("custom:") else r for r in kept]),
         "edit 3: the custom record custom:ae-teae-end-end_of_study is not in "
         "decisions.jsonl as asked"),
        ("no-record", records(lambda kept: [r for r in kept if r["id"] != "tfl.columns.total"]),
         "decisions.jsonl: no record of tfl.columns.total (tfl-ae-summary) with the value of "
         "edit 2"),
        ("no-grids", lambda folder: (folder / "changes/0002.view.json").unlink(),
         "edit 2: its diff or its grids are not in the folder"),
        ("cell-in-no-grid", edit_json("changes/0001.view.json", gone_row),
         "edit 1: 1 changed cells of the diff are in no grid of the page"),
        ("view-vector", edit_json(loop.DECISIONS_VIEW, lambda view: view["decisions"].pop(0)),
         "decisions.view.json: not the vector of the log: 1 decisions differ"),
        ("view-custom", edit_json(loop.DECISIONS_VIEW, lambda view: view["custom"].clear()),
         "decisions.view.json: not the custom edits of the log"),
        ("printed", lambda folder: (folder / loop.PAGE).write_text(
            (folder / loop.PAGE).read_text(encoding="ascii").replace(
                'data-key="cell:Out_AESUM/r2/c1"><span class="before">', 'data-key="cell:'
                'Out_AESUM/r2/c1"><span class="before">9', 1), encoding="ascii", newline="\n"),
         "edit 1: the cell cell:Out_AESUM/r2/c1 prints"),
    ]
    for name, change, message in cases:
        found = planted(name, change)
        assert any(problem.startswith(message) for problem in found), (name, found)


CASES = {"L1-loop": l1_loop, "L2-line": l2_line, "L3-last": l3_last, "L4-removed": l4_removed,
         "L5-diff": l5_diff, "L6-old": l6_old, "L7-unflagged": l7_unflagged,
         "L8-no-statement": l8_no_statement, "L9-page": l9_page, "L10-missed": l10_missed,
         "L11-again": l11_again, "L12-folder": l12_folder}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_edit_loop(case, request, tmp_path):
    print(f"\n--- {case}")
    function = CASES[case]
    if "tmp_path" in function.__code__.co_varnames[:function.__code__.co_argcount]:
        function(request, tmp_path)
    else:
        function(request)
