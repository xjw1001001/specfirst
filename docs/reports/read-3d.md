# read-3d: the open records of the reader's checks (report)

Track read, worktree `specfirst-read`, branch `track/read`, session read-3.
Date: 2026-12-21. PLAN.md 13.6, read-3. Choices: the amendments of read-3d
in ADR-010, ADR-034, ADR-037, ADR-038, ADR-039 and ADR-041 (approved
2026-12-21 by the base session, for the owner). Review:
docs/reports/read-3d.review.md (rule R7).

read-3d takes the 16 open records of standard/BACKLOG.yaml on the reader's
checks. The base session approved the plan with four changes on 2026-12-21:
the reader of a run is handed the lock of its task folder; the gate exam-2
keeps its stand-in round through a keyword; `i40.canary-depth` is rejected;
a finding of pushcheck gives a place, not the name's length.

Kits are named by their number, never by their ID. Model use: none; spend:
USD 0. No kept run was made again.

## Result

| Record | State | What the code does now |
| --- | --- | --- |
| i40.canary-escapes | done | each text the scan reads is read a second time with the escapes of YAML and Python undone, and with '' read as '; the allow list is not |
| i40.canary-stray-quote | done | a cut at, inside or one blank, comma or bracket before a text of at most 80 characters between two neighbouring quotes that no colon follows is compared raw only, whether or not the quotes before it pair up |
| i40.canary-short-cost | done | each string of a line is measured once, and one too long to be short is not decoded |
| i40.canary-answer-order | done | both plants write the task's own order (the value third) beside the other three |
| i40.canary-words | done | the words of CHANGELOG.md, ADR-038, canary.py, the record and the test module; the count below |
| i40.canary-planted-store | done | the planted case takes a store paragraph whose value the catalog does not offer, so the reader's own records alone allow it |
| i40.canary-forms | open | cut to the shapes it names: seven false alarms, each failing closed, and the misses |
| i40.canary-depth | rejected | a text too deep to decode is reported and its run has no score: it fails closed already |
| i40.person-inputs-cause | done | the check "person inputs" names the kit's generator and the checkout's when they differ |
| i52.keys-before-amendment | done | a round reads the keys of a CLI run recorded before `key_problems` from its files, and refuses a run it cannot read |
| i57.round-test-only | done | `rounds.make` refuses a sealed round with a kit of a test-only family |
| i57.test-only-guard-ast | done | every module of the package is read by AST for a call that hands on `allow_test_only` |
| i59.task-folder-per-run | done | a run holds its task folder until its reader has ended; a second run of the task there is refused |
| i59.building-left | done | a build removes the staging folders whose lock is free |
| i61.api-kit-before | done | the API reader holds the kit to its kit.yaml before it writes a run or sends anything |
| i70.account-name-word | done | pushcheck refuses the local account name as a word; the name is read when the scan runs, and what the command prints has `<user>` for it (two exceptions, ADR-034) |

Code: `2aee001c` (the leak scan), `915c720a` (task folders, the API reader),
`b24cdd97` (rounds, the exam's guards, pushcheck, the documents).

The message of `144a658` (read-3a) says "main 50" for the plant of light72.
50 is the count of `4a0b4e7`, not of main (K56). A pushed message does not
change, so the correction stands here.

## Words beyond the approved texts

The base session approved the six ADR texts. Writing the code and the review
(R3D-1 to R3D-4, R3D-6 and R3D-7) showed places where they said less, or more,
than the code does:

- ADR-034: what the command prints has `<user>` in place of the name, a usage
  error of its arguments and a name behind an escape aside; no finding gives a length any more, of a home folder's name, a host or an
  address; "or in another case" and "the name of a pushed ref" are among what
  is not seen.
- ADR-037: "no run folder written" for "no folder written", since a live
  round's preview has built the task folder by then; the round then has no
  ledger, and its earlier run records and cached answers stay.
- ADR-038: what follows from an allow list that is not read with other escapes
  undone, and the miss of an escaped text of gold written plain.
- ADR-039: a run that has no score for another reason is counted under that
  reason; its keys are not read.
- ADR-041: the shapes the guard does not see, by name.
- ADR-010: why the reader is handed the lock (the base session's change 1).

## The three canaries

The kept dry run's record counts 41938 canaries, the checkout 41941. The
three are lines 30, 31 and 32 of `store:README.md`
(src/specfirst/gen/rewrites/README.md): prose that says how the message of
`c4d-r-1` was kept (its scratch folder written `<scratchpad>`). Commit `7056bcb` (2026-12-17) added
them after the kept run was made: line 30 grew from 23 characters, under the
scan's least length of 24, and lines 31 and 32 are new. The other 193 of the
194 sources give the same counts, and the kit's kit.yaml is the same byte
for byte. The number is of the store as it stands, not of the scan.

With the change of the stray quote the count is 41941 again, so on the gate's
kit it drops no canary and adds none.

## What was measured before the scan changed

- The second reading (escapes): over the 186 texts of the gate's honest
  transcript (every file of kit 4's task folder and the events canary_check
  adds) and the transcripts of the two kept runs, no hit, as before.
- The planted store case: 16 store paragraphs fit on the gate's kit and 14 on
  the unit test's kit, so the case can stand on one the catalog does not
  offer.
- A lock handed to a Windows program through WSL's relay stays held until
  that program ends, on /tmp and on a Windows drive; when the relay is
  killed, the Windows program ends too.

## Tests first (R5)

Each new test ran on the code before its fix:

| Tests | On | Failed | On the fix |
| --- | --- | --- | --- |
| tests/unit/test_canary_forms.py (142) | `f5ccd41f` | 18 | 142 passed |
| tests/unit/test_gate2b.py, the generator's cause | `f5ccd41f` | 2 | passed |
| tests/unit/test_harness.py, the store case | `f5ccd41f` | 1 | passed |
| tests/unit/test_harness.py, the lock and the staging folders (6) | `2aee001c` | 6 | 6 passed |
| tests/unit/test_api.py, the kit before the request (2) | `2aee001c` | 2 | 2 passed |
| tests/unit/test_rounds.py (3) | `915c720a` | 3 | 3 passed |
| tests/unit/test_pushcheck.py, the account (4) | `915c720a` | 4 | 4 passed |
| tests/unit/test_exam_workflow.py, the AST guard | `915c720a` | 4 plants found nothing | each named |
| tests/unit/test_pushcheck.py, what the command prints (R3D-1, R3D-2) | `95c93276` | 21 | 76 passed |
| tests/unit/test_api.py, test_harness.py, the words of a refusal (R3D-5, R3D-6) | `95c93276` | 3 | 3 passed |

The test of the killed run (base's change 1): a run is killed while a stub
reader sleeps; the second run is refused; it starts once the stub has ended.

## The review

Pass 1 of `95c93276` was not signed: R3D-1 and R3D-2 (lines and lengths that
pushcheck printed), R3D-3 and R3D-4 (two sentences of ADR-041 and ADR-037).
They are closed, and so are R3D-5 (`run task` on a held task prints the
refusal and exits 2), R3D-6 (the refusal printed once; ADR-037 says the round
has no ledger), R3D-7 (the shape named in i40.canary-forms and ADR-038) and
R3D-8 (exam-2's plant says what it holds and which test holds the words).

Pass 2 of `837892cd` found all eight closed and was not signed either, for
one sentence: "every line the command prints" had three exceptions (R3D-9).
The account's name is now read before the allow list, so an error of reading
that list is masked too; the other two, a usage error and a name behind an
escape, stand in the words. R3D-10 (more shapes the AST guard does not see)
and R3D-11 (what was tried for shape 7) are words, corrected. R3D-12 is not
of read-3d: `resources.host_drive` starts reg.exe with the caller's standard
input, so `resources hold JOB -- CMD` may lose what is piped to CMD (a
follow-up, below).

The reviewer signed `91d1ee1b` in an addendum to pass 2, which looked at
R3D-9 to R3D-11 only. The work package has two passes at most; there was no
third.

The first fix of R3D-1 broke the hook: it read the account's name before the
hook read git's ref lines, and under WSL that name comes from cmd.exe, which
took the hook's standard input. The hook scanned 0 commits and let the push
through. Two tests of test_pushcheck.py failed at once; cmd.exe is now
started without standard input, and test_harness_own_tools.py holds that. No
push was made with that state.

## Which gates (the derivation)

A gate is touched when one of its own checks reaches a function that read-3d
changes. The list was made from the code, not from memory:

1. A changed unit is a function, class or constant at the top of a module
   under src/specfirst whose syntax tree, docstrings left out, differs from
   `f5ccd41f`. There were 65 in 14 modules before the review: exam.{job,
   sealgate, workflow}, gates, harness.{adapter, api, canary, gate, gate2b,
   gate3a, runs, task}, pushcheck and score.rounds. The review's fixes made
   it 70 in 15 (harness.command, and more of runs and pushcheck).
2. The call graph: each unit points to every unit its body names, by a name
   of its own module, an import (one inside a function too) or a dotted name.
3. From the function of each check of each of the 47 gates, the units it
   reaches, against those of step 1. `getattr(module, name)` in gates.py is
   followed by the name the check was made with.
4. What a graph of calls does not see was looked up by hand: the test folders
   a check runs with pytest, and the commands a check starts as a process.

| Gate | Its checks that reach a change | Through |
| --- | --- | --- |
| read-2a | task, oracle, output files, canary scan, arm S, arm C, arm R (stub), arm R (kept) | task.build, canary, adapter.run, runs.run |
| read-2b | person inputs, input sets, scrambled gold, trace, run record, kept dry run | gate2b, task.build, canary, runs.run |
| read-2c | request, cache, round, replay, failures, ledger, no key | api.run, api.preview, task.build, canary |
| read-3a | record 2, asks, failures, provenance, repeats, budget, read back, cap, unpriced, plants | api.run, runs.run, canary, rounds |
| gen-3b | held out | the canary scan |
| exam-2 | not run, refusals, the job | job, rounds.make, sealgate, api.run |
| read-1d | content check, round record, rounds frozen | rounds, runs.run, canary |
| read-1e | layers on kits, end-to-end rows, content check, round record, rounds frozen | rounds, runs.run, canary |
| ops-1 | pushed tree; hook and planted defects (step 4) | pushcheck |
| site-1, site-2 | page | pushcheck.scan_folder over the page |
| read-1a, read-1b, read-1c | pilot tests (step 4: tests/score builds the pilot's task) | task.build |

So 14 gates: the nine of the plan and five more, site-1, site-2, read-1a,
read-1b and read-1c. The AST guard of `exam.workflow` runs in the unit tests;
no check of a gate calls it by itself. The reviewer's own call graph gave the
same 14.

Derived again on the merge of `9d300b97` (real-4 and ops-3; 48 gates), against
that commit: the 70 units and the same 14 gates.

What both lists missed: the test A5-adapted of tests/pilot reads the text of
every Python file under src/ and tests/ and compares it with the cached
sources (lesson 231). exam/workflow.py shared three lines of more than 30
characters with yamaa's tools, where two are allowed; the base session found
it after the review was signed. Any program that walks a syntax tree has such
lines, so A5 now counts the type test of a node as an idiom (`IDIOMS` in
tests/pilot/test_pilot.py). Eight gates run tests/pilot: real-1, real-2,
real-3a, real-3, real-5a, real-5b, gen-2a and gen-2b. Nothing else of theirs
reaches a change of read-3d, so A5 was run alone, not these gates.

Checks shared by every gate (environment, pins, lint, unit tests, ASCII) are
held by the strict suite and by each of the 14.

Changed files that are no module: standard/BACKLOG.yaml is read by the
checks backlog, migration, defaults and templates of std-2c1, catalog-2a,
catalog-2b and catalog-4a to catalog-4c, and by the reproduce checks of
real-6 and phmpt-1, which ask only whether an id exists; CHANGELOG.md and
the ADRs by repo-1's check "release". read-3d changes the `status`, `version`
and `reason` of records there, no kind, target or issue. Those checks were
run alone (below), not their gates.

## Gates

Not run yet at this commit: the 14 gates, the checks that read BACKLOG.yaml,
CHANGELOG.md and the ADRs, and the strict suite follow the review.

## Not covered

- i40.canary-forms stays open: its seven false alarms fail closed (the run has
  no score); its misses are named by shape in the record.
- The second reading does not see octal and `\N{...}` escapes, a text split
  over several string literals, or other encodings (base64, percent).
- Two runs of a task in two tasks folders are not compared. The API reader
  holds nothing while it reads its task (ADR-010).
- A staging folder made before read-3d holds no lock file and is left alone.
- pushcheck does not see the account name joined to a word by `-`, `_` or a
  `.` before it, or in another case, nor in the message, author or address
  of a commit or the name of a pushed ref; in CI it knows only CI's own
  account.
- The AST guard does not see the shapes ADR-041 names: a function reached by
  other means than a dotted name, or by a text that is run; `**` or a new
  name through another module that imported the job; the keyword's name taken
  again inside a guarded function. None stands in the package.
- A live round stopped by a refused kit or a held task writes no ledger.
- The lock was tried with stub readers and a small Windows program, not with
  a live reader.
- Follow-up, not done here: `stdin=subprocess.DEVNULL` in
  `resources.host_drive` (src/specfirst/resources.py:242; R3D-12).
- Not part of read-3d: N1 and the small points of read-3c's review
  (docs/state/read.md, "What is left of read-3").
