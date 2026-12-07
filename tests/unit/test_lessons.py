"""The numbers of docs/lessons.md (issue #58, ADR-035).

The planted defects: a number twice, a number left out, a split that is no
split, a cell with a bare |, and the case of the issue: two branches that
each add lesson 93.
"""

from __future__ import annotations

import pytest

from specfirst import lessons

HEAD = ("# Lessons\n\n"
        "| # | Found in | What went wrong, or would have | The check that catches it | Split |\n"
        "| --- | --- | --- | --- | --- |\n")


def table(*rows: str) -> str:
    return HEAD + "".join(f"{row}\n" for row in rows)


def row(number: int, found_in: str = "base-0", split: str | None = None) -> str:
    cells = [str(number), found_in, f"what went wrong in {number}", f"the check of {number}"]
    if split is not None:
        cells.append(split)
    return "| " + " | ".join(cells) + " |"


def test_the_lessons_of_the_checkout_are_unique_and_consecutive(root):
    text = (root / lessons.FILE).read_text(encoding="ascii")
    assert lessons.problems(text) == []
    found, _ = lessons.parse(text)
    assert len(found) >= 92
    assert [lesson.number for lesson in found] == list(range(1, len(found) + 1))


def test_a_number_twice_fails():
    text = table(row(1), row(2), row(2, "gen-1a"), row(3))
    found = lessons.problems(text)
    assert found == ["line 7: lesson 2 is on line 6 already; renumber the later one"]


def test_the_real_file_with_a_planted_duplicate_fails(root):
    """The acceptance point of the issue, on the file itself: its last row once more."""
    text = (root / lessons.FILE).read_text(encoding="ascii")
    last = lessons.parse(text)[0][-1]
    found = lessons.problems(text + last.text + "\n")
    assert len(found) == 1 and f"lesson {last.number} is on line {last.line} already" in found[0]


def test_a_number_left_out_fails():
    found = lessons.problems(table(row(1), row(2), row(4)))
    assert found == ["line 7: lesson 4 follows lesson 2; the next number is 3"]


def test_the_first_lesson_is_number_one():
    found = lessons.problems(table(row(2), row(3)))
    assert found == ["line 5: lesson 2 follows lesson 0; the next number is 1"]


def test_a_split_is_one_of_the_splits_or_empty():
    good = table(row(1), row(2, "gen-2b", "dev"), row(3, "real-3", "real"), row(4, "std-1", ""))
    assert lessons.problems(good) == []
    assert [lesson.split for lesson in lessons.parse(good)[0]] == ["", "dev", "real", ""]
    found = lessons.problems(table(row(1, "gen-2b", "kit 7")))
    assert found == ["line 5: lesson 1 has the split 'kit 7'; it is one of train, dev, test, "
                     "sealed, real, or empty"]


def test_a_bare_bar_in_a_cell_is_seen_and_an_escaped_one_is_not():
    bare = table("| 1 | base-0 | the line `a | b | c` | a check |")
    assert "this one has 6" in lessons.problems(bare)[0]
    escaped = table("| 1 | base-0 | the line `a \\| b` | a check |")
    assert lessons.problems(escaped) == []


def test_a_row_without_a_number_or_a_place_fails():
    assert "must be the lesson's number" in lessons.problems(table("| x | a | b | c |"))[0]
    assert "does not say where" in lessons.problems(table("| 1 |  | b | c |"))[0]


def test_a_file_without_a_table_fails():
    assert lessons.problems("# Lessons\n\nNone yet.\n") == ["no table found"]


# ---- against main -------------------------------------------------------------------------

BASE = table(*(row(n) for n in range(1, 93)))
ON_MAIN = BASE + row(93, "gen-2b") + "\n"


def test_two_branches_that_each_add_lesson_93():
    """The invented example of issue #58."""
    read = BASE + row(93, "read-2a") + "\n"
    assert lessons.problems(read) == []  # alone, the branch is in order
    assert lessons.against(read, BASE, ON_MAIN) == [
        "lesson 93 is on main already (found in gen-2b); renumber to 94"]
    # What the merge would hold without the check: two rows numbered 93.
    assert "lesson 93 is on line" in lessons.problems(ON_MAIN + row(93, "read-2a") + "\n")[0]


def test_a_branch_that_merged_main_and_renumbered_passes():
    merged = ON_MAIN + row(94, "read-2a") + "\n"
    assert lessons.problems(merged) == []
    assert lessons.against(merged, ON_MAIN, ON_MAIN) == []


def test_every_new_lesson_of_the_branch_gets_its_number():
    branch = BASE + row(93, "read-2a") + "\n" + row(94, "read-2a") + "\n"
    two_on_main = ON_MAIN + row(94, "std-3") + "\n"
    assert lessons.against(branch, BASE, two_on_main) == [
        "lesson 93 is on main already (found in gen-2b); renumber to 95",
        "lesson 94 is on main already (found in std-3); renumber to 96"]
    assert lessons.against(branch, BASE, ON_MAIN) == [
        "lesson 93 is on main already (found in gen-2b); renumber to 94",
        "lesson 94 then follows as 95"]


def test_a_branch_without_new_lessons_and_an_old_row_edited_on_main_pass():
    edited = ON_MAIN.replace("what went wrong in 50", "what went wrong in 50, amended")
    assert lessons.against(BASE, BASE, edited) == []
    assert lessons.against(BASE + row(93, "read-2a") + "\n", BASE, edited) != []
    behind = BASE  # main moved, the branch added nothing
    assert lessons.against(behind, BASE, ON_MAIN) == []


def test_a_row_of_main_renumbered_by_the_branch_fails():
    """Review of repo-1, N1: after merging main, the branch keeps its own 93 and moves
    main's 93 to 94. No number is new to the merge base but 94, which main lacks; the
    number 93 would name two rows."""
    merged = BASE + row(93, "read-2a") + "\n" + row(94, "gen-2b") + "\n"
    assert lessons.problems(merged) == []
    assert lessons.against(merged, ON_MAIN, ON_MAIN) == [
        "lesson 93 was found in gen-2b at the merge base; here that number is a row found "
        "in read-2a: keep the numbers of the rows the branch did not add"]


def test_the_same_row_on_both_sides_is_no_clash():
    """A cherry-pick of main's lesson 93 onto the branch is that lesson, not a second 93."""
    assert lessons.against(ON_MAIN, BASE, ON_MAIN) == []


def test_a_row_without_its_closing_bar_is_reported():
    text = BASE + row(93, "read-2a").rstrip("|").rstrip() + "\n"
    assert lessons.problems(text) == [
        "line 97: a row begins and ends with |; this one does not end with it"]


@pytest.fixture
def checkout(repo, git):
    """A repository whose main holds 92 lessons; returns (path, write)."""
    def write(text: str, message: str) -> None:
        path = repo / lessons.FILE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("ascii"))
        git(repo, "add", lessons.FILE)
        git(repo, "commit", "--quiet", "-m", message)

    write(BASE, "92 lessons")
    return repo, write


def test_the_command_on_branches_of_a_repository(checkout, git):
    repo, write = checkout
    git(repo, "checkout", "--quiet", "-b", "track/read")
    write(BASE + row(93, "read-2a") + "\n", "read: lesson 93")
    git(repo, "checkout", "--quiet", "main")
    write(ON_MAIN, "gen: lesson 93")
    git(repo, "checkout", "--quiet", "track/read")

    said: list[str] = []
    assert lessons.run(repo, "main", out=said.append) == 1
    assert said == ["lessons: lesson 93 is on main already (found in gen-2b); renumber to 94"]

    said.clear()
    assert lessons.run(repo, "main", warn_only=True, out=said.append) == 0
    assert said[0] == ("::warning file=docs/lessons.md::lesson 93 is on main already "
                       "(found in gen-2b); renumber to 94")

    # The session merges main, keeps both rows and renumbers its own.
    git(repo, "merge", "--quiet", "--no-commit", "-X", "ours", "main")
    write(ON_MAIN + row(94, "read-2a") + "\n", "merge main; lesson 93 becomes 94")
    said.clear()
    assert lessons.run(repo, "main", out=said.append) == 0
    assert said == ["lessons: 94 rows, numbered 1 to 94, and none of the new ones is on main"]

    # Merged into main, the check on main itself has nothing to compare and passes.
    git(repo, "checkout", "--quiet", "main")
    git(repo, "merge", "--quiet", "--ff-only", "track/read")
    assert lessons.run(repo, "main", out=said.append) == 0


def test_the_head_of_a_pull_request_is_compared_not_its_merge(checkout, git):
    """The checkout of a pull request is its merge with main: there every number of the
    branch is on main, and nothing is left to compare. `--head` names the branch."""
    repo, write = checkout
    git(repo, "checkout", "--quiet", "-b", "track/read")
    write(BASE + row(93, "read-2a") + "\n", "read: lesson 93")
    git(repo, "checkout", "--quiet", "main")
    write(ON_MAIN, "gen: lesson 93")

    said: list[str] = []
    assert lessons.run(repo, "main", out=said.append) == 0  # HEAD is main: nothing new
    said.clear()
    assert lessons.run(repo, "main", out=said.append, head="track/read") == 1
    assert said == ["lessons: lesson 93 is on main already (found in gen-2b); renumber to 94"]
    said.clear()
    assert lessons.run(repo, "main", out=said.append, head="no-such-branch") == 2
    assert "no-such-branch cannot be read" in said[0]


def test_the_command_without_the_other_ref_says_so(checkout):
    repo, _ = checkout
    said: list[str] = []
    assert lessons.run(repo, "origin/main", out=said.append) == 2
    assert "cannot be read" in said[0]


def test_the_command_fails_on_a_duplicate_without_any_ref(checkout):
    repo, write = checkout
    write(BASE + row(92, "std-3") + "\n", "a second lesson 92")
    said: list[str] = []
    assert lessons.run(repo, out=said.append) == 1
    assert said == ["lessons: line 97: lesson 92 is on line 96 already; renumber the later one"]
