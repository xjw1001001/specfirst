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

(Filled in when the gates of the final commit are in: `make test` and the
gate exam-2, each on a clean clone, after the merge of `main` that brings
exam's amendment P3-N2.)

## What was built

ADR-049 marks the stand-in of the held-out phrasing family, `h0-test`,
test-only, "so that no exam can count it". Until gen-3c,
`decisions.HELD_OUT["phrasing"]` is `h0-test`, so every sealed kit is
written in it. The job now holds that twice.

| Where | What |
| --- | --- |
| `specfirst.exam.job.test_only_family` | the test-only family the kits of a seed of a split would be written in: `HELD_OUT["phrasing"]` for a sealed seed when it is in `natural_families.TEST_ONLY`, else none |
| `job.refusals` | a refusal before any kit is written, "exam: refused: the sealed kits would be written in the test-only family h0-test", unless `allow_test_only` |
| `job.write_kits` | the keyword-only `allow_test_only` (default False), passed to `refusals`; after each kit is written its manifest is read, and a kit of any split whose `documents.test_only` names a family is refused, "exam: refused: kit N of the set is of the test-only family h0-test", the kits written removed (the folder too, when the job made it) |
| `job.LINE_FORMS` | the two lines, so the log check passes them |
| `specfirst.exam.workflow.test_only_problems` | the guard of the bypass: the keyword or an option of its name in src/specfirst/exam/command.py, a call of `write_kits` there that spreads keywords (`**`), a script that names it, and a call in the gate's driver that spreads keywords or passes the keyword anything but a constant |
| `specfirst.exam.sealgate` | the check "refusals": a row that plants the sealed seed `sealed-1` and expects the first line, no kit written (`TEST_ONLY_REFUSED`), and the keyword on its other rows, so each shows its own refusal; the check "the job": its driver (`DRIVER`, each step in a process of its own) calls `write_kits(..., allow_test_only=True)` with the constant, which no environment variable, file or argument sets (the base session's condition) |
| docs/exam.md | the refusal in "What the job refuses", and the one refusal after a kit is written |

The command line `exam kits` is unchanged: it has no option for the
keyword, and the call in command.py passes none. The workflow is
unchanged: `exam workflow` holds its scripts character for character to
`workflow.RUN_SCRIPTS`, and none names the keyword.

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

## The lines of write_kits

gen-rest changes `write_kits` too (its scope items, from track exam's
same list), and track exam changes its docstring (review P12-N4 of
exam-2). gen-rest's items wait for ADR-048 on `main`; it agreed that
neither edits `write_kits` before the lines are agreed, and fits its
lines around these, sent to it first: the keyword-only argument at the
end of the signature, one sentence at the end of the docstring, the
keyword in the call of `refusals`, and the block after each kit is
written (the call of `genkits.generate` itself unchanged). Track exam's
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
  `exam workflow` holds and whose command line has no option for it; the
  guard's test holds both, and the gate's driver.
- The second refusal reads the kit's kit.yaml as written, not the
  dictionary `genkits.generate` returns (track exam suggested the
  dictionary): the file is what a round reads.
- When gen-3c writes the real held-out family, the first refusal no
  longer fires; the row of the check "refusals" that plants it
  (`sealgate.TEST_ONLY_REFUSED`) goes then.
