# Review of read-3d (rule R7)

Reviewed: track/read, the range `f5ccd41f..95c93276`, four commits:
`2aee001c` (the leak scan), `915c720a` (task folders, the API reader),
`b24cdd97` (rounds, the exam's guards, pushcheck, the documents),
`95c93276` (the report, the state file). A fresh-context session,
2026-12-21. Measured against the 16 records, the brief ("the smallest change
that fails closed and does not flag what the task itself gives the reader"),
the base session's five terms, base rule 1 (words) and base rule 2 (blocking
for the canary scan). For the rest a defect that lets a wrong thing pass,
breaks a caller, or a document that says what the code does not do, blocks.

Not opened: D:\trial_work\reference and anything above the checkout; any
run, task, seed or ledger outside the checkout. No model was called. Nothing
in the worktree was changed but this file. Kits are not named by ID; the
Windows account is written `<user>`.

## What I read

- CLAUDE.md; the form of docs/reports/read-3c.review.md.
- `git diff f5ccd41f..95c93276` whole: code, tests, the six amendments
  (ADR-010, 034, 037, 038, 039, 041), CHANGELOG.md, CONTRIBUTING.md,
  standard/BACKLOG.yaml, docs/state/read.md, docs/reports/read-3d.md.
- Around the change: harness/task.py (`Hold`, `_staged`, `_place`, `build`),
  adapter.run, runs.py (`run`, `_made`, `probe`, `keep`, `held`,
  `protected_roots`, `kit_problems`), api.run and api.preview,
  ledger.run_round, apicommand.py and command.py (the `run` branches),
  score/rounds.py (`failure_of`, `make`), exam/job.py (`record_round`),
  exam/sealgate.py (`_sealed_round`, `DRIVER`, `refusals_check`),
  exam/workflow.py, pushcheck.py (whole), scripts/hooks/pre-push,
  scripts/pushcheck-allow.txt, gen/person.py.

## What I ran (R8)

All in WSL in the worktree's environment, scratch in /tmp/review3d, but the
hook, run in Git Bash. "Old" is `f5ccd41f`, exported to a scratch folder.

- Unit tests of the reviewed tree:

      tests/unit/test_pushcheck.py test_exam_workflow.py test_gate2b.py   141 passed
      tests/unit/test_canary_forms.py test_exam_job.py                    174 passed
      tests/unit/test_harness.py, six of the new tests by name            6 passed
      tests/unit/test_api.py, the two new tests by name                   2 passed
      ruff check src/specfirst tests/unit      All checks passed!
      python -m specfirst.asciicheck           2229 files checked, 0 with non-ASCII bytes

- The new tests on old code: test_canary_forms.py 18 failed, test_gate2b.py
  2 failed, test_exam_workflow.py 1 failed and 3 errors (the functions are
  not there). test_pushcheck.py errors as a whole there, since its fixture
  replaces `account_name`; so I ran it on the new code with `_account`
  giving None instead: 4 failed, 71 passed, the four of the account.
- The killed run's test on two scratch copies of `95c93276`: with
  `pass_fds=()` in adapter.run "Failed: DID NOT RAISE RunError"; unaltered,
  1 passed. It holds the term it was written for.
- pushcheck on the range and the tree:

      specfirst pushcheck commits f5ccd41f..95c93276   4 commits, 38 files, 1706 lines scanned; 0 findings
      specfirst pushcheck tree HEAD                    2229 files, 661595 lines scanned; 0 findings

- The hook as Git for Windows starts it (`bash scripts/hooks/pre-push origin
  <address>` with the ref line on standard input; no push): exit 0, 4 commits
  scanned, 0 findings, 8.7 s; the account name is not in the output.
- pushcheck on made-up repositories that hold this machine's name in lines,
  file and folder names, renames, a merge, a deletion and a binary file: the
  findings never print it; exit codes 0, 1 and 2 as documented. What prints
  it is R3D-1.
- The canary scan, old and new side by side:

      385,000 random lines (seed 7): 0 raw-only pieces of the old lost, 133,807 lines with more
      a line of 60,009 characters of a\" : old 5.79 s, new 0.01 s
      5 MB of text with backslashes: old 0.79 s, new 2.02 s; plain 1.06 s, 1.24 s
      every text of a task read back by an honest reader, one kit written new:
        stage C, notes, docs:       87 texts, 32505 canaries in both, hits old 0, new 0
        stage T, catalog, person:   73 texts, 35290 canaries in both, hits old 0, new 0
      gate3a._canary_scan alone: result True, every plant found

- The locks, on /tmp and on a Windows drive: a child process not handed the
  descriptor does not have it, one handed it does; no staging folder stays
  after a refusal; the task is free after the hold.
- A planted live round (stub transport, no request to any service): R3D-4
  and R3D-6.
- `rounds.failure_of` on copies of the kept run without `key_problems`: as
  it is None; a key twice or a key not asked `keys`; without
  decisions.jsonl or task.json a RoundError that names no folder.
- The list of gates: a call graph of my own (not the author's script) gives
  65 changed units in 14 modules and the same 14 of 47 gates, through the
  same checks as the report's table. None is missing.
- `specfirst unit current` on the kept run: five parts current, `machine`
  not current, on old and new code alike.

Not run: any gate, the strict suite, `make test`, the clean clone. The
three new tests of tests/unit/test_rounds.py were started twice by name and
did not end within five minutes on the loaded machine: no result, and they
are read only. The new tests of test_harness.py, test_api.py and
test_rounds.py were not run on the old code. The comparison of honest texts
on a second kit was left out: writing the kit went past five minutes.
exam-2's new plant and its driver have been run by nobody yet; they are read
only.

## Checked and found right

- The scan drops no piece the old one compared raw, and no leak I tried is
  found by the old and missed by the new. No line of up to 240,000
  characters I tried costs more than 0.41 s.
- The hold: taken under the tasks folder's lock without waiting, released
  after the record is written, closed on every failure path; the descriptor
  goes to the reader alone. `fcntl` and `pwd` are imported inside functions,
  so the modules import off Linux. `.held-*` is a file and no task ID, and
  the deny list names folders only. Nothing a kept run records changes.
- A kit that is not its kit.yaml is refused with 0 requests sent; the old
  code sent 1 and then ended in a FileNotFoundError.
- `rounds.make` refuses a test-only kit in a sealed round, by reading;
  `allow_test_only` is keyword only and false by default at each step.
- The package as it stands gives the AST guard no problem (195 modules).
- standard/BACKLOG.yaml changes in the 16 records only; nothing changes in
  src/specfirst/machine, compile, gen, or kits/.
- ADR-010, ADR-038 (but for R3D-7) and ADR-039 say what the code does, and
  so does CONTRIBUTING.md. No document says what kind of name this machine's
  account is.

## Findings

### Blocking

**R3D-1. pushcheck prints the account name outside its findings.**
src/specfirst/pushcheck.py:767-790 (`main`), with the errors of :313, :622,
:649 and :775. `_with_account` masks the findings; the summary line and the
errors are printed as they come. Reproduced with this machine's name:

    pushcheck: push to /mnt/c/Users/<user>/bare.git: 0 commits, ... 0 findings
    pushcheck: <user>/topic: 2 commits, ...
    pushcheck: cannot scan: no folder /mnt/c/Users/<user>/none
    pushcheck: cannot scan: no file /mnt/c/Users/<user>/none.md
    pushcheck: cannot scan: git rev-list ... ambiguous argument '<user>/none' ...
    pushcheck: cannot scan: not a line of a pre-push hook: 'refs/heads/<user>/topic x'

(the name itself stood where `<user>` stands here). CHANGELOG.md:189 and
docs/reports/read-3d.md:37 say "never printed", the module's docstring "not
printed, since reports quote this output". Blocking: the documents say what
the code does not do, and a pasted log carries the name into a report.
Closed by masking every line `main` prints, with a test of the summary line
and of an error. The name of a pushed ref is not scanned either and is not
among what ADR-034 lists as not seen; one word there closes it.

**R3D-2. The length of the name is printed when it stands in a home folder,
an address or a UNC path.** src/specfirst/pushcheck.py:200, :204, :211.
Reproduced with a made-up account of five letters:

    a.md:1: host path: a name of 5 characters under /home/
    a.md:1: account name: the name of the local account, as a word
    a.md:3: e-mail address: <5 characters>@<a domain of 16 characters>
    a.md:5: UNC path: a share on <a host of 5 characters>

The words of the older findings are as they were, but beside the new finding
they give the account's length. The base session's term is "not the name or
its length"; ADR-034:561 says "no more of the name", and
docs/reports/read-3d.md:13 "gives a place, not the name's length". Blocking,
as words and as the term. Closed by leaving the count out where the match is
the account's name (or everywhere), with a test on `/home/<name>/x`.

**R3D-3. The AST guard misses shapes that no document names.**
src/specfirst/exam/workflow.py:418-453; docs/decisions/ADR-041.md:958-967;
docs/reports/read-3d.md:167. ADR-041 says the four functions are "never
bound to another name or handed to a function; no call of them passes
`allow_test_only` or `**`", and lists as not seen only `getattr`,
`importlib` and `**` on a module bound to another name. Reproduced, each
planted as a module of the package and giving no problem:

- `**` through a module that imported the job: `sealgate.job.write_kits(1,
  **kw)`, `from specfirst.exam.sealgate import job`, `from
  specfirst.exam.sealgate import *`, `from specfirst.exam import *`;
- `**` where another import in the same module takes the job's name again;
- a guarded function bound to another name through such a module, then
  `w.__kwdefaults__["allow_test_only"] = True`;
- `vars(job)["write_kits"](1, **kw)`;
- a text run with `python -c` or `exec`, other than `DRIVER`;
- inside a guarded function, the keyword's name taken by a lambda's
  parameter, an import (`import json as allow_test_only`) or a nested `def`.

None stands in the package today. The keyword written out in a call is found
in every shape I tried but the last two. Blocking: the ADR states the rule
flatly, its list of misses is short, and a wrong call would pass. Closed by the
shapes in ADR-041's "Not seen", the docstring and the report. Following a
name through a module of the package that imported it would close the first
and the third in code; the brief asks for no more than the words.

**R3D-4. "No folder written" does not hold in a live round.**
docs/decisions/ADR-037.md:502-506, against src/specfirst/harness/ledger.py:238
and api.py:809. In a live round `api.preview` builds the task to bound its
cost before `api.run` holds the kit to its kit.yaml (api.py:852).
Reproduced with a kit that lacks a file of gold, live mode, stub transport:
ApiError, 0 requests sent, no run folder, and a `task-...` folder in the
tasks folder. docs/state/read.md:1132 ("before it builds the task") has the
same gap. Harmless in effect, and nothing is sent; blocking only as a
document that says what the code does not do. Closed by the check in
`preview` too, or by the words "no run folder written".

### Not blocking

**R3D-5. `run task` on a held task ends in a traceback.**
src/specfirst/harness/command.py:182. Reproduced: `specfirst run arm` prints
"refused: another run holds ..." and exits 2; `specfirst run task` exits 1
with 17 lines of traceback whose last is the TaskHeld. The refusal itself is
right. Closed by catching `TaskHeld` there as the branch above it catches
`TaskError`.

**R3D-6. A live round stopped by a refused kit or a held task writes no
ledger.** src/specfirst/harness/ledger.py:238-271, where the ledger is
written after the loop. Reproduced: a round of a good kit, then a broken
one, sends one request, writes one run record and no ledger file. The broken
kit left none before read-3d either; the held task is a new cause. The
answer stays in the cache and the run record holds its cost. ADR-037 says "A
round stops there" and not that the round then has no ledger. By reading,
the command also prints "refused: refused: ..." (apicommand.py:154 before a
text that starts so). Closed by a sentence, or by catching `ApiError` in the
loop as the cap's refusal is.

**R3D-7. A text the task gives only in escaped form hits when an honest
reader reads it back.** src/specfirst/harness/canary.py (`other_readings`);
ADR-038:647. The reader's text is read with its escapes undone, the allow
list is not. Reproduced on a made-up pair: the task holds `'The subject''s
first dose ...'` in YAML, gold the same sentence plain; the reader prints
the task's file; old 0 hits, new 1. The same with `\x20`. By the letter of
base rule 2 a correct answer that hits blocks. I do not count it as blocking
because I found no task that gives such a text: the files of catalog@4 and
open-default@4 with escapes hold SQL and citations, the person's inputs
have a closed form, and 160 honest texts of a kit give no hit. ADR-038 says
the allow list is not read so, but neither it nor `i40.canary-forms` names
the false alarm that follows. Closed by that shape as a seventh in the
record. In the other direction, gold that itself holds an escape and is
leaked in plain form is missed by old and new; the list of misses does not
name it.

**R3D-8. The new plant of exam-2 holds the class of the error only.**
src/specfirst/exam/sealgate.py:678-685. It passes on "exam: FAILED
(RoundError)" with no record kept, so any other RoundError of the record
step would pass as this refusal. The unit test in tests/unit/test_rounds.py
holds the message. By reading. Closed by one line that says so, or by
asking `rounds.make` for the words in process.

## Verdict

Not signed. Blocking: R3D-1, R3D-2, R3D-3, R3D-4. The code of the locks, the
canary scan, the round's guards and the API reader's check does what its
records ask, and no blocking finding lies in the canary scan. What blocks is
pushcheck's output (R3D-1, R3D-2) and the words of ADR-041 and ADR-037
(R3D-3, R3D-4). R3D-5 to R3D-8 can follow.

## Pass 2

Reviewed: `95c93276..837892cd`, one commit, by the same reviewer,
2026-12-21, under the same rules. Not opened and not changed: as in pass 1.

### What I read (pass 2)

The whole diff (19 files). Around it: pushcheck.py (`parse_allow`,
`load_allow`, `account_name`, `Git`, `report`, `main`, the checks of ops-1),
scripts/hooks/pre-push, paths.git_env, resources.host_drive, cli.main, the
start of the reader in adapter.run, apicommand.py, the `run task` branch and
its callers, reproduce.backlog_problems, every other reader of the changed
texts (`git grep` for the old wording of the findings, `ApiError`,
`refused: `, `.exe`).

### What I ran (pass 2)

- Unit tests of `837892cd`:

      test_pushcheck.py test_exam_workflow.py test_harness_own_tools.py
        test_canary_forms.py test_gate2b.py                     305 passed
      test_harness.py, two by name (the held task)              2 passed
      test_api.py, the two changed tests by name                2 passed
      ruff check src/specfirst tests/unit      All checks passed!
      python -m specfirst.asciicheck           2230 files checked, 0 with non-ASCII bytes

- The new tests over the source of `95c93276`: test_pushcheck.py 21 failed,
  as the report says, and the test of test_harness_own_tools.py failed.
- A scratch copy with `stdin=subprocess.DEVNULL` taken out: two tests of
  test_pushcheck.py fail (the hook with a planted path, the hook run again in
  WSL) and the one of test_harness_own_tools.py, as the report tells it.
- The hook as Git for Windows starts it, with the ref line of this commit (no
  push): exit 0, the name not in the output, and the commit is counted:

      pushcheck: push to origin: 1 commit, 19 files, 429 lines scanned; 0 findings

- `pushcheck commits 95c93276..837892cd`: 1 commit, 19 files, 429 lines, 0
  findings, exit 0. `pushcheck tree HEAD`: 2230 files, 0 findings, exit 0.
- The cases of R3D-1 again with this machine's name (a remote, a folder, a
  file, two revisions, a ref line): `<user>` in each, the name in none.
- Every way `main` can end, with a made-up account: R3D-9.
- The AST guard on 18 more shapes: R3D-10. The package: no problem, 195
  modules.
- Standard input left to a caller after each start of a Windows program:

      no Windows program              'one\ntwo\n'
      pushcheck.account_name()        'one\ntwo\n'
      resources.host_drive()          ''

- `specfirst unit current` on the kept run: as in pass 1.

Not run: any gate, the strict suite, the three new tests of test_rounds.py,
exam-2's plant and driver.

### The findings of pass 1

| Finding | State |
| --- | --- |
| R3D-1 | closed for every case it names; what is left of "every line" is R3D-9 |
| R3D-2 | closed: no finding gives a length but that of a token, and a test holds it |
| R3D-3 | closed: ADR-041, the docstring and the report name the shapes; R3D-10 adds to them |
| R3D-4 | closed: ADR-037 and docs/state/read.md say what a live round's preview writes |
| R3D-5 | closed: `run task` prints the refusal and exits 2; no caller read the traceback |
| R3D-6 | closed: "refused: " once; ADR-037 and the report say that no ledger is written |
| R3D-7 | closed: shape (7) of i40.canary-forms and ADR-038; one word of it is R3D-11 |
| R3D-8 | closed: the comment says what the plant holds and what the unit test holds |

### Checked and found right (pass 2)

- Nothing the hook starts before `sys.stdin.read()` takes the ref lines any
  more: in the script `uname`, `git rev-parse`, `dirname`, env.sh and
  `python -c` do not read them, in `main` cmd.exe is the one program started
  before the read, and git is started after it. The reader of a run has had
  DEVNULL all along.
- Exit codes: 0, 1 and 2 as documented. An OSError was a traceback with exit
  1 and is now exit 2; the hook, ci.yml and pages.yml stop on any code but 0,
  and ops-1's own checks call `hook_check` and `tree_check`, not `main`. An
  event file that is no JSON and an allow list with a non-ASCII byte still end
  in a traceback with exit 1, as before; no other path I tried does, and none
  ends in silence.
- No check, gate or test reads the old wording of a finding or the "refused: "
  that ApiError lost.
- standard/BACKLOG.yaml changes in i40.canary-forms alone.

### Findings (pass 2)

**R3D-9. "Every line the command prints" is not every line. Blocking.**
docs/decisions/ADR-034.md:561-563 ("in every line the command prints (a file
name, a revision, a remote, an error) `<user>` stands in its place"), the
docstring at src/specfirst/pushcheck.py:30, docs/reports/read-3d.md:52;
against pushcheck.py:768-801. Reproduced with a made-up account `alice`:

    pushcheck: cannot scan: [Errno 13] Permission denied: '.../alice/repo/scripts/pushcheck-allow.txt'
    specfirst pushcheck: error: unrecognized arguments: alice/topic
    pushcheck: cannot scan: a file name with a line break: '...:x\nalice'

The first: `_printer` reads the allow list before it knows the name, so an
error of that read is printed by the plain `print`; this commit made it a
line of the command (it was a traceback). The path is the checkout's own, so
it holds the name wherever the checkout lies in a home folder. The second is
argparse's usage error on standard error, for one argument too many or an
unknown command. The third: `{name!r}` writes a line break or a tab as
`\n` or `\t`, whose letter then stands before the name, so it is no word; a
ref line with a tab does the same. All three exit 2 and need a mistake or a
broken file first, so the harm is small. It blocks for the reason R3D-4 did:
the documents say what the code does not do. Closed by reading the name
before the allow list (or masking the error with the name alone), and by
words that leave out usage errors and a name behind an escape; or by words
alone.

**R3D-10. More shapes of the kinds ADR-041 now names. Not blocking.**
src/specfirst/exam/workflow.py:428-433, ADR-041:966-971. Not seen either:
`job.__dict__["write_kits"](1, **kw)`, `sys.modules[...].write_kits(1,
**kw)`, `(job or None).write_kits(1, **kw)`, and in a guarded function the
keyword's name taken by `except ... as`, a `match` capture or a class. A
loop's target, `:=` and `with ... as` are found. The kinds are named, the
lists in brackets are short. Closed by "such as" before each list.

**R3D-11. "No task of a kit gives such a text" is more than was tried. Not
blocking.** standard/BACKLOG.yaml:669, shape (7). I looked at the texts of
one kit's tasks (input sets `docs` and `person`) and read the catalog, the
house and gen/person.py; no other kit, and no task with an `extra:` set.
Closed by "none was found in the tasks of the kit tried".

**R3D-12. `resources.host_drive` has the fault the hook had. Not blocking,
not part of read-3d.** src/specfirst/resources.py:242 starts reg.exe without
`stdin`, and a caller's piped input is gone after it (reproduced above). It
is not on the path of pushcheck. A command that takes a slot, such as
`python -m specfirst.resources hold JOB -- CMD`, may lose what is piped to
CMD; I read that and did not run it. A follow-up: `stdin=subprocess.DEVNULL`.

### Verdict (pass 2)

Not signed. Blocking: R3D-9, one sentence in three places, or two lines of
`main` and a clause. All eight findings of pass 1 are closed, and I found
nothing the fixes broke: the hook reads its ref lines again, and the exit
codes its callers read hold.

### Addendum to pass 2

Reviewed: the tip, `91d1ee1b` (parent `837892cd`), 2026-12-21, only for
whether it closes R3D-9 and whether its words for R3D-10 and R3D-11 are
right. I read its whole diff but for this file, in which it adds pass 2 as I
wrote it.

What I ran:

    test_pushcheck.py test_exam_workflow.py test_harness_own_tools.py   160 passed
    test_pushcheck.py over the source of 837892cd                       1 failed, 75 passed
      (the test of the printed lines, with the new plant)
    pushcheck commits 837892cd..HEAD    1 commit, 8 files, 181 lines scanned; 0 findings
    pushcheck tree HEAD                 2230 files, 662109 lines scanned; 0 findings
    ruff check: All checks passed!      ASCII check: 2230 files checked, 0 with non-ASCII bytes
    the hook as Git for Windows starts it, no push: 1 commit, 0 findings, exit 0

The ways `main` can end again, with a made-up account: a revision, a folder, a
file, a remote, a ref line and an allow list that cannot be read print
`<user>`, with the exit codes of pass 2. A usage error and a name behind an
escape print the name, as the words now say. A name on the allow list is
printed plain, as ADR-034 has it.

- **R3D-9: closed.** `main` reads the name before the allow list, and the
  plant fails on the code before. ADR-034, the docstring and the report name
  the two exceptions.
- **R3D-10: closed.** ADR-041 and the docstring name the kind (a function
  reached by other means than a dotted name) and say "such as"; every shape I
  found falls under the words.
- **R3D-11: closed.** The record says "none in the tasks of the one kit
  tried", which is what was tried.
- **R3D-12** stands in the report as a follow-up, with its line.

One note, no finding: the two tracebacks named in pass 2 (an event file that
is no JSON, an allow list with a non-ASCII byte) are Python's text and are not
masked; by reading, they name the checkout's own paths.

Verdict: **Signed.** Nothing blocks. What pass 1 and pass 2 list as not run
(the gates, the strict suite, the three new tests of test_rounds.py, exam-2's
plant and driver) rests with the gates that follow.
