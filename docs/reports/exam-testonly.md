# exam-testonly: no exam counts a test-only family: report

Branch: `track/gen3` (session gen-docs), from `main` `2327578` (gen-3b
merged). The items 1 and 2 that track exam handed over at the base
session's request (2026-12-12) for the exam code of ADR-049. Choices:
docs/decisions/ADR-041.md, "Amendment of 2026-12-13: no exam counts a
test-only family (track exam's items 1 and 2, after gen-3b)", approved by
the base session 2026-12-13 with three edits (the keyword's name
`allow_test_only`; a unit test that holds the bypass in code; the
heading, after exam's own amendment). Review:
docs/reports/exam-testonly.review.md. Item 3, the check of the real
held-out family's ciphertext, stays with gen-3c (ADR-049, decision 4).

## Verdict

PASS. The gate exam-2 passed on a clean clone of `c911b6f`, the merge of
`main` `27580f6` that brings exam's amendment P3-N2: 12 checks of 12,
about 73 minutes (log: docs/reports/exam-testonly.exam-2.c911b6f.gate.log).
Its check "unit tests" is `make test`'s run, `pytest -m "not evidence"`:
3779 passed, 109 deselected. The check "refusals" plants the sealed seed
`sealed-1` and is refused with the new line alone, no kit written; every
other row shows its own refusal. The check "the job" writes the five dev
kits and the five sealed kits through `write_kits(...,
allow_test_only=True)`, holds their manifests' marks, and keeps the four
sealed round records:

```
$ scripts/clean_clone_gate.sh exam-2
gate exam-2 at commit c911b6fbacb4273191a35d2043bc9ffe10a50131 (clean)
...
3779 passed, 109 deselected in 3292.99s (0:54:52)
...
  planted, a sealed seed while its kits would be written in the test-only stand-in (ADR-041, the amendment of 2026-12-13); no kit written: refused (exam: refused: the sealed kits would be written in the test-only family h0-test)
...
  exam kits: 5 dev kits written, a process of its own: passes
...
  exam kits: 5 sealed kits written, the code that of the freeze gate-freeze-1: passes
...
  exam record: 4 sealed round records, kept: passes
...
PASS  environment          0.8 s
PASS  pins                 1.9 s
PASS  lint                 0.2 s
PASS  unit tests        3295.2 s
PASS  seeds                1.8 s
PASS  not run              0.0 s
PASS  refusals             7.2 s
PASS  the job           1096.3 s
PASS  workflow             0.4 s
PASS  scratch removed      0.4 s
PASS  cache untouched      0.9 s
PASS  ASCII                0.1 s
GATE exam-2: PASS

clean clone gate exam-2: PASS (clone: /tmp/specfirst-clean-P0g0Lc/specfirst)
```

CI on `c911b6f`: `ci` success (run 49173252757), `reader` success (run
49173252784). The merge resolved nothing by hand in src/ or tests/
(`git show --remerge-diff --format= c911b6f -- src tests` prints no line;
section "The merge of main for the queue"). Review: pass 3 SIGNED for
`2e5aadb..c911b6f`; its one finding, T14, is settled by the two pointers
in ADR-041 the base session approved, a change of docs only on top of
`c911b6f`, checked with the light set before the push.

## What was built

ADR-049 marks the stand-in of the held-out phrasing family, `h0-test`,
test-only, "so that no exam can count it". Until gen-3c,
`decisions.HELD_OUT["phrasing"]` is `h0-test`, so every sealed kit is
written in it. The job now holds that twice.

| Where | What |
| --- | --- |
| `specfirst.exam.job.test_only_family` | the test-only family the kits of a seed of a split would be written in: `HELD_OUT["phrasing"]` for a sealed seed when it is in `natural_families.TEST_ONLY`, else none |
| `job.refusals` | a refusal before any kit is written, "exam: refused: the sealed kits would be written in the test-only family h0-test", unless `allow_test_only` |
| `job.write_kits` | the keyword-only `allow_test_only` (default False), passed to `refusals`; after each kit is written its manifest is read, and a kit of any split whose `documents.test_only` names a family is refused, "exam: refused: kit N of the set is of the test-only family h0-test", the kits written removed (the folder too, when the job made it; a removal that fails fails the job, "exam: FAILED (<the OSError's class>)", PermissionError for example) |
| `job.test_only_marks` | the test-only families a written kit's manifest names, the predicate the check after each kit and the gate's kits steps share |
| `job.LINE_FORMS` | the two lines, so the log check passes them |
| `specfirst.exam.workflow.test_only_problems` | the guard of the bypass: the keyword or an option of its name in src/specfirst/exam/command.py, a call of `write_kits` there that spreads keywords (`**`), a script that names it, and a call in the gate's driver that spreads keywords or passes the keyword anything but a constant |
| `specfirst.exam.sealgate` | the check "refusals": a row that plants the sealed seed `sealed-1` and expects the first line, no kit written (`TEST_ONLY_REFUSED`), placed before the row that commits a sealed record, and the keyword on its other rows, so each shows its own refusal; the check "the job": its driver (`DRIVER`, each step in a process of its own) calls `write_kits(..., allow_test_only=True)` with the constant, which no environment variable, file or argument sets (the base session's condition); its kits steps also hold the real kits: no dev kit's manifest names a test-only family, and every sealed kit's names the families `_sealed_marks` gives (`h0-test` until gen-3c, none after) |
| docs/exam.md | the refusal in "What the job refuses", the one refusal after a kit is written, and in the owner's step 5: no freeze for a sealed exam before gen-3c |

The command line `exam kits` is unchanged: it has no option for the
keyword, and the call in command.py passes none. The workflow is
unchanged: `exam workflow` holds its scripts character for character to
`workflow.RUN_SCRIPTS`, and none names the keyword.

The constant is on the gate's side alone. The code the workflow's kits
step and the gate's driver share is `job.write_kits`, whose keyword
defaults to False. `DRIVER` is a string in src/specfirst/exam/sealgate.py
that only the gate runs (`subprocess.run([sys.executable, "-I", "-u",
"-c", DRIVER, step, ...])` in `_step`, sealgate.py line 516; no other
module runs it, and only workflow.py's docstring and the unit test name it).
command.py imports `job`, `seeds` and `workflow`, never `sealgate`. The
scripts of exam.yml, exam.yml itself and command.py hold no `allow` at
all, not even a constant, and `test_only_problems` flags any script or
command source that names the keyword, whatever value it gives:

```
$ python -c '
from specfirst.exam import workflow
print("scripts naming allow:", [i for i, s in enumerate(workflow.RUN_SCRIPTS) if "allow" in s.lower()])
print("exam.yml allow:", "allow" in open(workflow.PATH).read().lower())
print("command.py allow:", "allow" in open(workflow.COMMAND).read().lower())'
scripts naming allow: []
exam.yml allow: False
command.py allow: False
```

## Tests first (R5)

Three tests were written before the code:

- tests/unit/test_exam_job.py,
  `test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only`: a
  sealed seed is refused, no kit written, the log passes; with
  `allow_test_only` its kits are written; a dev seed never meets the
  refusal; with `HELD_OUT["phrasing"]` set to `m1` (a family that is not
  test-only, as the real one will be) the sealed seed is written.
- tests/unit/test_exam_job.py,
  `test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed`:
  the third kit of a dev set gets `documents.test_only: ["h0-test"]` in
  its manifest; the set is refused, the folder the job made is gone, an
  empty folder the job was given stays empty, the log passes; with
  `allow_test_only` the set is written.
- tests/unit/test_exam_workflow.py,
  `test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only`:
  the committed command line, scripts and exam.yml give no problem; each
  of five plants gives one: an option `--allow-test-only` of `exam kits`,
  the keyword in its call of `write_kits`, keywords spread into that call
  (`**extra`), the kits script with `--allow-test-only`, and a script that
  calls `write_kits(allow_test_only=True)`. Then the gate's driver: as
  committed, no problem; each of four plants gives one: the keyword read
  from an environment variable, from the driver's argument, from a file,
  and keywords spread into the call.

First the keyword alone went in (no refusal) and the guard: the two tests
of the refusals failed on their assertions, the kits written:

```
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py -k "test_only or allow_test_only"
>       assert code == 1 and TEST_ONLY in printed and printed[-1] == "exam: FAILED", printed
E       AssertionError: ['exam: seed exam-a (sealed), 5 kits, round 5', 'exam: sealed for the freeze catalog-4-freeze', 'exam: the code is that of the freeze catalog-4-freeze', 'exam: 5 kits written (sealed)', 'exam: ok']
>       assert code == 1 and line in printed and printed[-1] == "exam: FAILED", printed
E       AssertionError: ['exam: seed exam-a (dev), 5 kits, round 1', 'exam: 5 kits written (dev)', 'exam: ok']
FAILED tests/unit/test_exam_job.py::test_a_sealed_seed_is_refused_while_its_kits_would_be_test_only
FAILED tests/unit/test_exam_job.py::test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed
2 failed, 1 passed, 88 deselected in 7.68s
```

The guard's test passed then, as it must: it finds each of its plants
and nothing on the committed files. The plants of the driver came after
the base session's condition (the keyword from no input the workflow
could set). With the driver's part of the check turned off for one run
(`for node in []:` in place of the loop over the driver's calls, the
file restored afterwards), the test fails on the first plant:

```
$ python -m pytest -q tests/unit/test_exam_workflow.py -k allow_test_only
E           AssertionError: os.environ.get("SPECFIRST_ALLOW_TEST_ONLY") == "1"
E           assert []
FAILED tests/unit/test_exam_workflow.py::test_neither_exam_kits_nor_a_script_of_the_job_reaches_allow_test_only
1 failed, 59 deselected in 7.99s
```

With the refusals and the whole check in:

```
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py -k "test_only or allow_test_only"
3 passed, 88 deselected in 6.96s
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py tests/unit/test_exam_freeze.py
101 passed in 466.35s (0:07:46)
$ make lint
All checks passed!
$ python -m specfirst exam workflow
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
```

The test helper `_kits` of test_exam_job.py now passes
`allow_test_only=True` by default: the other tests' sealed seeds are
throwaway seeds, as the gate's, and test other rules; the two tests of
the refusals pass False.

## Review pass 1 and its fixes

The fresh-context review (docs/reports/exam-testonly.review.md) signed
`2327578..659c97c` with nine findings, none blocking. Fixed in the next
commit:

- T1: the gate's row that plants the test-only refusal now comes before
  the row that commits a sealed record, so no second refusal stands
  beside it; the unit test of one seed under two names passes the
  keyword, so its own refusal alone stops the job.
- T4: docs/exam.md, the owner's step 5: until gen-3c the job refuses
  every sealed seed, so no freeze for a sealed exam before then.
- T5: the docstrings of job.py and sealgate.py list the new refusals and
  the driver's constant.
- T6 (b): a removal that fails raises (no `ignore_errors`), so the job
  fails as "exam: FAILED (<the OSError's class>)" in both cases instead
  of printing the refusal over kits left behind.
- T7: `workflow.problems(...) == []` is back in
  `test_the_committed_workflow_keeps_its_rules`.
- T8: the words of this report (the fifth line of `write_kits`, "runs it",
  the command quoted in full, the guard's reach in Limits).
- T9: with the constant, the check after each kit met no real kit. The
  gate's kits steps now hold the predicate on the kits the generator
  wrote: no dev kit's manifest names a test-only family, and every sealed
  kit's names those `sealgate._sealed_marks` gives (`h0-test` until
  gen-3c, none after). The predicate is `job.test_only_marks`, the one the
  job's check uses. A fourth test,
  `test_the_marks_of_a_kit_and_those_a_sealed_kit_has_now`, holds it on
  written manifests (marked, none, no `documents`, a mark that is no
  list) and holds `_sealed_marks` to `["h0-test"]`, and to none with
  `HELD_OUT["phrasing"]` set to `m1`. With `test_only_marks` planted to
  return none, it and the test of the check after each kit fail (the file
  restored afterwards):

```
$ python -m pytest -q tests/unit/test_exam_job.py -k "marks or manifest_says"
>       assert code == 1 and line in printed and printed[-1] == "exam: FAILED", printed
E       assert (0 == 1)
E           assert [] == ['h0-test']
FAILED tests/unit/test_exam_job.py::test_a_kit_whose_manifest_says_test_only_is_refused_and_the_kits_removed
FAILED tests/unit/test_exam_job.py::test_the_marks_of_a_kit_and_those_a_sealed_kit_has_now
2 failed, 30 deselected in 5.56s
```

  The gate's condition on the real kits shows on the clean clone of the
  final commit (the check "the job" of exam-2).

With the fixes in:

```
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py -k "test_only or allow_test_only or marks"
4 passed, 88 deselected in 6.07s
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py tests/unit/test_exam_freeze.py
102 passed in 388.70s (0:06:28)
$ make lint
All checks passed!
$ python -m specfirst exam workflow
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
```

T2, the amendment's reference to ADR-046 decision 10, which is not
written: the base session gave the words (2026-12-13). The amendment now
names the third guard, `rounds.make`'s, as not written yet, the record
`i57.round-test-only` of standard/BACKLOG.yaml, added in this change.
T3 is a later change, the record `i57.test-only-guard-ast` (Limits);
T6 (a), (c) and (d) are in Limits.

## Review pass 2 and its fixes

Pass 2 signed `659c97c..2e5aadb` (T1 to T9 fixed or recorded; T2 and T3
settled) with four findings, none blocking. The reviewer ran the real
`documents.write` for the gate's ten kits: every sealed kit's mark is
exactly `['h0-test']`, every dev kit has none, and a kit.yaml without
`documents` reads as none. So the gate's new condition holds on the kits
the generator writes now; the clean clone of the final commit shows it.
Fixed in the next commit:

- T10: the reason of `i57.round-test-only` said a round from such kits
  recorded outside the job "would count". Today only sealed kits carry
  the mark and only the exam job writes a sealed round (`round record`
  refuses `--freeze`); the reason says so, and that the second guard
  keeps it so if either changes.
- T11: the rule `i57.test-only-guard-ast` proposes excepts `write_kits`'
  own call of `refusals`, which hands the keyword on, and the missed
  alias is not only in command.py.
- T12: when a kit's mark is wrong, the gate's kits steps now name the
  kit and its mark ("kit-001 is marked [...], not ['h0-test']") in place
  of the step's last lines.
- T13: job.py's docstring says the gate's check "refusals" passes the
  keyword too; "exam: FAILED (<the OSError's class>)"; Limits says the
  printer withholds the line that names `True`.

With them:

```
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py -k "test_only or allow_test_only or marks"
4 passed, 88 deselected in 6.36s
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py tests/unit/test_exam_freeze.py
102 passed in 392.27s (0:06:32)
$ make lint
All checks passed!
$ python -m specfirst exam workflow
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
$ python -c 'from pathlib import Path; from specfirst.compile import backlog; print("backlog problems:", backlog.problems(Path(".")))'
backlog problems: []
$ make ascii
ASCII check: 1958 files checked, 0 with non-ASCII bytes
```

T12 changes only what the gate prints when the condition fails; the
condition itself is that of pass 1, and the clean clone shows it passing.

## The merge of main for the queue

`main` `27580f6` (exam's amendment P3-N2 and its docstring change
P12-N4 at slot 7, then read-3a) merged into `track/gen3` as `c911b6f`.
One conflict, ADR-041: exam's amendment of 2026-12-12 now stands before
this change's of 2026-12-13, in date order. `job.write_kits` merged
cleanly: exam's docstring lines and this change's keyword, sentence and
check side by side. The CHANGELOG's exam paragraph names the refusals;
lesson 224 follows main's 223. Main changed env/ in nothing (`git diff
--name-only 2327578 origin/main -- env/` is empty), and none of its code
touches what this change reads (gen/, the kits' manifests, the refusals,
sealgate). The merge resolved nothing by hand in src/ or tests/, and
brings there only this change's five files:

```
$ git show --remerge-diff --format= c911b6f -- src tests | wc -l
0
$ git diff --stat 27580f6 c911b6f -- src tests
 src/specfirst/exam/job.py        | 73 +++++++++++++++++++++++++++++++---
 src/specfirst/exam/sealgate.py   | 51 ++++++++++++++++++++----
 src/specfirst/exam/workflow.py   | 41 +++++++++++++++++++
 tests/unit/test_exam_job.py      | 85 ++++++++++++++++++++++++++++++++++++++--
 tests/unit/test_exam_workflow.py | 42 +++++++++++++++++++-
 5 files changed, 274 insertions(+), 18 deletions(-)
```

The light set and the exam tests on the merge:

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1996 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 224 rows, numbered 1 to 224, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -c 'from pathlib import Path; from specfirst.compile import backlog; print("backlog problems:", backlog.problems(Path(".")))'
backlog problems: []
$ python -m pytest -q tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py
150 passed in 387.76s (0:06:27)
$ python -m pytest -q tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py tests/unit/test_exam_freeze.py
102 passed in 448.50s (0:07:28)
$ python -m specfirst exam workflow
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
```

Review pass 3 signed `2e5aadb..c911b6f`: the merge brought nothing into
src/ or tests/ beyond this change (`git diff aa5c4f0 27580f6 -- src
tests` is empty, and read-3a's clean clone of exam-2 passed on
`aa5c4f0`), the amendments read whole in date order, and T10 to T13 are
settled. Its one new finding, T14 (ADR-041's header and decision 14 name
no pointer to the amendment of 2026-12-13), is ADR text: the base session
approved two pointers for the owner (2026-12-13, with two edits of its
own), added after the gate as a change of docs only: a sentence of the
header, and a last item of decision 14 that says the refusal after a kit
is written removes the kits written.

## The lines of write_kits

gen-rest changes `write_kits` too (its scope items, from track exam's
same list), and track exam changes its docstring (review P12-N4 of
exam-2). The lines are agreed with gen-rest (2026-12-13; its message to
this session, not yet on any branch). This change makes five: the
keyword-only argument at the end of the signature, one sentence at the
end of the docstring, the keyword in the call of `refusals`, `given =
out.exists()` before the loop over the kits, and the block after each
kit is written. gen-rest's scope items change one call only,
`genkits.generate(...)`, which gains `scope=entry.get("scope")` (the
scope read from the seed's entry of kits/seeds/seeds.yaml); they leave
the signature, the docstring, the call of `refusals`, the loop, the line
before it and the new block as they are. The two
meet only where the new block follows `secrets += [...]`, two lines
below that call: no conflict, or a trivial one, in either order. Track exam's
docstring change rewrites the lines from "`state` holds" to "Under
Actions the mask commands"; this change leaves those lines as they are,
so the two merge in either order.

## Limits

- The first refusal is a prediction from `HELD_OUT` and `TEST_ONLY`, not
  a read of a kit: it holds what ADR-049's documents write today
  (`documents.write` draws a sealed kit's paragraphs from `HELD_OUT`
  alone). The second, after each kit, reads the manifest the generator
  wrote, so a change of the generator that the prediction misses is
  still refused, before any round.
- `allow_test_only` is a keyword of a Python function: a script run by
  hand with the key could pass it. The job is the workflow, whose scripts
  `exam workflow` holds and whose command line has no option for it. The
  guard holds the text of command.py and of the scripts, and the value
  the driver gives the keyword; it does not hold every way to call the
  job (review T3): `write_kits` under another name or through
  `functools.partial` in command.py, a helper of job.py that passes the
  keyword itself, or a driver that chooses between two constant calls as
  an input says. A guard over every call of `write_kits` and `refusals`
  in the package, by AST, with the driver's one call, is a later change:
  standard/BACKLOG.yaml, `i57.test-only-guard-ast`.
- The removal (review T6) assumes the job is the only writer of the
  folder of the kits during its run (the workflow runs no other); it
  leaves empty folders above `out` that the generator made; a mark that
  is not a list (`test_only: true`) is refused, and the job's printer
  writes the line that names `True` as "exam: a line withheld by the
  content check" (`job.WITHHELD`), since it is no line of LINE_FORMS.
  Each fails the job; none lets a round read a kit.
- The second refusal reads the kit's kit.yaml as written, not the
  dictionary `genkits.generate` returns (track exam suggested the
  dictionary): the file is what a round reads.
- When gen-3c writes the real held-out family, the first refusal no
  longer fires; the row of the check "refusals" that plants it
  (`sealgate.TEST_ONLY_REFUSED`) goes then.
