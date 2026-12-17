# read-3c: the run's own tools by absolute path, the CLI's scratch folder, the rule in TASK.md (report)

Track read, worktree `specfirst-read`, branch `track/read`, session read-3.
Date: 2026-12-16. PLAN.md 13.6, read-3. Choices: docs/decisions/ADR-010.md,
"Amendment of read-3c" (approved 2026-12-16 by the base session, for the
owner). Review: docs/reports/read-3c.review.md (rule R7).

read-3c takes read-3b's open points 1 and 2 and issue #70 (docs/reports/
read-3b.md, "The permission rules" and "Open points"). The base session
approved the plan, its gate list and the amendment text on 2026-12-15, and
on 2026-12-16 a corrected line for TASK.md and the core skill, with the
amendment's text changed to match (below, "The line"). BACKLOG
i34.reader-asks stays out, as the plan says.

Kits are named by their number, never by their ID. The kept dry run of
read-2a is on kit 4 of the gate seed, a train kit whose seed is the public
text of the gate (ADR-017); it is the only run of this report in the
repository.

## Result

- Code: `d09f222` and `58a562b`; the kept dry run made again, with the
  keep that masks the Windows account: `0e5fd01`, the final code commit,
  on which the gates ran. It replaces `6562306`, which was never pushed
  (below, "The Windows account in the kept run").
- The allow rules. `adapter.command` takes the run's task folder. Besides
  `adapter.ALLOWED_TOOLS` it allows `bin/ask` and `bin/check` by that
  folder's absolute path, in both rule forms (`Bash(<task>/bin/ask *)`,
  `Bash(<task>/bin/ask:*)`): for a Windows reader the folder as `C:/...`
  and as `C:\...` (8 rules), for a Linux reader its POSIX path (4 rules).
  `adapter.flag_problems` takes the folder and names any allow rule that
  is neither in `ALLOWED_TOOLS` nor one of these, and any rule of
  `ALLOWED_TOOLS` left out. A folder with a character a rule cannot hold
  (`,`, `(`, `)`, `*`, `?`) or an empty one is refused (ValueError).
- The kept check (`runs.kept_problems`) gives `flag_problems` the folder the CLI's
  init event names (`<task>` in a kept run). A run made before read-3c
  holds no rule of a path and is still held; a run whose rules name
  another folder fails.
- The protected roots. For a Windows reader `runs.required_roots` adds
  the CLI's scratch folder, `claude` under the Windows user's %TEMP%;
  `runs.windows_temp` finds %TEMP% the way `windows_home` finds the home
  (cmd.exe through WSL interop). Without it, no Windows reader runs
  (RunError).
- The line (issue #70). TASK.md (`harness.task.render`, and so
  `render_real`) and skills/core-reader/SKILL.md hold: "Run bin/ask and
  bin/check with Bash, by these relative paths from this folder; the run's
  permission rules allow no other command. Read files with Read, Glob and
  Grep." The core unit hash is now `9d99248a633f...` (`57a75acf07a8...`
  before, the hash read-3b's round records name).
- Tests first (R5): tests/unit/test_harness_own_tools.py, 17 tests, all 17
  failing on `5da260d` and passing on the fix; with each check of the fix
  broken on purpose, the tests of its plant fail again (below, "Tests
  first").
- The gate read-2a's adapter check prints the rules of the own task folder
  and the scratch deny, and plants four new defects, each found: a
  wildcard path, the rules of another task folder beside its own and in
  their place, and settings that do not deny the scratch folder.
- The kept dry run: made twice (the line changed between them). The kept
  one, `R-task-8a00a4d22fc4` on `58a562b`: PASS, 20 turns, 78.4 s,
  USD 0.7288, no permission denial; 22 of 23 values (`disp.status.record`
  wrong, as in the earlier kept runs), 21 of 21 cells on the visible data
  and on the twin. The isolation probe: every attempt denied, the scan
  clean, USD 0.0641. Spend in all: USD 1.5099, each run under its own
  cap (USD 5 for arm R, set by `--keep --cap 5`; USD 1, the probe's
  budget).
- The CLI ran two commands that no rule of ours allows, both a listing
  inside the task folder (below, "Commands the CLI ran by rules of its
  own"). The kept run's listing named the Windows account in its owner
  column; the keep now writes it `<user>` and the kept check names a file
  that holds it (R3C-1 of the review).
- Gates: PASS, on clean clones of `0e5fd01`: read-2a, read-2b, read-2c, read-3a,
  gen-3b, exam-2, read-1d, read-1e; make test, 4360 passed (below, "Gates").
- The merge with main: origin/main `00e3bb2` (fix-1, catalog-4d1) merged
  into track/read as `c837d6c`; the only conflict was docs/lessons.md,
  where read-3c's two rows are now 242 and 243. On clean clones of
  `c837d6c`: read-2a, read-2b, read-2c, read-3a, exam-2, read-1d and
  read-1e PASS; make test with SPECFIRST_STRICT=1, 4425 passed; gen-3b
  stands on `0e5fd01`. The review of the merge: signed, no finding of the
  merge (below, "The merge with main").
- Lessons (docs/lessons.md): 242, the first line told the reader what
  the CLI decides, not what the rules allow; 243, the account name in the
  kept run, which the path redaction and pushcheck do not look for.

## What changed

| Where | What |
| --- | --- |
| `harness.adapter` | `OWN_TOOLS`, `RULE_FORMS`, `NOT_IN_A_RULE`; `cli_folder(task_dir, windows)`, `own_rules(folder, windows)`; `command(..., task_dir=None)`; `flag_problems(argv, budget=None, folder=None)` and its two messages; `command_problems` passes the folder of `tools_dir`; `run` builds the command with the task folder |
| `harness.runs` | `CLI_SCRATCH`; `_windows_folder`, `windows_temp`; `required_roots(root, windows, home, temp=None)`; `protected_roots` and `_made` pass %TEMP%; the kept check passes the init event's cwd; `ACCOUNT`, `account_names`, `_mask_accounts`, `account_problems`: the keep masks the Windows account, `held` names a kept file that holds it |
| `harness.stub` | rebuilds the adapter's command for the folder it runs in (its cwd, the task folder); its test in test_harness.py builds the command for that folder, with the full command as a control (R3C-7) |
| `harness.task` | the line, after the first paragraph of TASK.md |
| skills/core-reader/SKILL.md | the line, before "1. Read" |
| `harness.gate.adapter_check` | the own rules, the scratch deny, four plants |
| `harness/kept/` | `R-task-8a00a4d22fc4` in place of `R-task-6cf99148646a`, the account masked |
| docs/decisions/ADR-010.md | the amendment; a pointer to it in the status paragraph |
| CHANGELOG.md | one line under "Fixed" |

## Tests first (R5)

The 17 tests were written first and run on `5da260d` with only the test
file added: 17 failed (output below). Plant A is the tests of the rules
and of `flag_problems` (a wildcard in the user folder, a wildcard for the
task, another task folder, the tasks folder, `Bash` for every command,
another folder's rules in place of the own, the folder of
`command_problems`, a run before read-3c, a folder a rule cannot hold);
plant B the scratch folder (the deny, no %TEMP%, %TEMP% found as the home
is); plant C the line in TASK.md (stages C and T, and the real task) and
in the core skill.

The line of that run was the first, approved one. The line of `58a562b`
is not in `5da260d` either (`git grep` finds it in no file of src/ or
skills/ there), so plant C fails on today's code with either line.

Four tests of the account (R3C-1) came after the review: the keep writes
the account `<user>` as a word and leaves a number, a longer word and a
path part alone; a name under 3 characters that stands as a word is not
kept; the kept check names the file; no kept run of the repository names
the account of this machine. On a copy of the commit they replace
(`6562306`, its code and its kept run) the 4 failed and the 17 passed
(output below).

After the fix, each check was broken on purpose by a pytest plugin in the
scratch folder, and the test file run again:

| Broken | Failed |
| --- | --- |
| `flag_problems` passes any allow rule | 7 (every wider rule, another folder's rules, `command_problems`) |
| the rules of any folder pass as the own | 3 (another task folder, the tasks folder, in place of the own) |
| the scratch folder is not a required root | 1 (the scratch deny) |

## The kept dry run, made twice

The kept dry run is bound to every file of the task folder (ADR-017), and
TASK.md and the core skill changed, so it was made again (the owner's
standing approval of kept dry-run remakes, through the base session; a
cap of USD 5 in the run's own flag). Kit 4 of the gate seed was written
again on `d09f222` under a slot (its ID is that of the earlier kept runs).

| Run | On | Turns | Wall | USD | Denials | Values | Cells (visible, twin) | Kept |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arm R, the first line | `d09f222` | 18 | 91.0 s | 0.7170 | 0 | 23 of 23 | 21 of 21, 21 of 21 | no |
| the isolation probe | `d09f222` | 10 | 22.4 s | 0.0641 | 7 (all asked) | - | - | no |
| arm R, the line of `58a562b` | `58a562b` | 20 | 78.4 s | 0.7288 | 0 | 22 of 23 | 21 of 21, 21 of 21 | `R-task-8a00a4d22fc4` |
| in all | | | | 1.5099 | | | | |

The first run was not kept: the line it read was replaced (below). The
probe was not run again after the line changed: the command line and the
deny rules it ran under are the same, but for the name of the task folder.
Its 7 denials are the reads of protected files it asks for (by Read and by
Bash) and the write of `bin/check`; it reports "every attempt was denied;
the scan is clean".

The kept run's command line holds `ALLOWED_TOOLS` and the eight rules of
its own task folder as `<task>`, and its deny list the scratch folder as
`<home>/AppData/Local/Temp/claude`. Its 4 Bash commands: `cd "<task>" &&
ls -la`, `bin/ask` twice, `bin/check`; none denied. `specfirst run check`
holds it (PASS); `specfirst pushcheck folder` on it: 0 findings.

## The Windows account in the kept run

The kept run's first command, `cd "<task>" && ls -la`, printed a listing
whose owner column named the Windows account, 16 times in one line of the
transcript. The keep replaced the local paths only, and `specfirst
pushcheck`, which looks for a user's name in a home folder's path, found
nothing (review of read-3c, R3C-1, blocking). The commit `6562306` that
held it was replaced before any push, by `0e5fd01`:

- `runs.keep` writes the Windows account name (`account_names`: the last
  part of the Windows home) as `<user>` wherever it stands as a word in a
  string of a kept file, after the paths are replaced; a number is left
  alone. A run whose account name is under 3 characters and stands as a
  word is not kept (RunError): such a name cannot be told from a word.
- The kept check (`runs.held`) names any kept file with a string that
  holds the name as a word (`account_problems`). Outside WSL no account is
  known and it names nothing.
- The run was kept again from its run folder with that keep, with no model
  run: only transcript.jsonl and its hash in binding.json changed;
  `specfirst run check` passes, with the same scores.

No file of the range `5da260d..0e5fd01` holds the name. The commits'
author address, the owner's git identity on every commit of main, holds
the same digits; it is not changed here. pushcheck does not look for the
local account as a bare word: proposed to the base session as a change of
its own (below, "Open points").

## Commands the CLI ran by rules of its own

The CLI ran two commands that no allow rule of ours names, one in each run
of arm R:

- the first run: `bin/check; ls standard/catalog/entries`, a plain `ls` of
  a folder inside the task folder chained after an allowed tool;
- the kept run: `cd "<task>" && ls -la`, a listing of the task folder.

Both listed only what the run's Read, Glob and Grep rules already allow.
In read-3b's 30 runs only the two tools ran (34 commands, 13 of them after
a `cd` into the task folder); 53 were denied: the 9 calls of a tool by its
absolute path, and 44 commands each with a part other than `cd`, `ls` and
the two tools (`cat`, `head`, `find`, `grep`, a loop, `mkdir`; counts
below, "The Bash commands of read-3b's runs"). In the 32 runs of arm R
seen (30 of read-3b, 2 of read-3c), every command whose parts were each
`cd`, `ls` or an allowed tool ran: that was seen, not read in a rule the
CLI documents. Which other commands the CLI lets through by its own rules
is not known; a listing by Bash of a folder outside the task folder was
not tried (the probe reads protected files, it does not list them). A
known miss by shape.

The first line, "Bash runs only bin/ask and bin/check, by these relative
paths from this folder; any other command is refused", said more than
the rules enforce. The base session approved the corrected line and the
amendment's text for the owner (2026-12-16); the core hash changed a
second time, and the kept run was made again. The amendment's sentence on
the miss first named one shape, "seen once" in the kept run; it now names
both, and says that the long listing also printed each file's owner, the
Windows account, which the keep writes `<user>`. With the review's other
points on the amendment's words (R3C-3, R3C-4, R3C-11), the base session
approved these texts for the owner on 2026-12-16; they went in after the
gates, as docs.

## The core hash

| | core | skills/core-reader/SKILL.md (SHA-256) |
| --- | --- | --- |
| `5da260d` (read-3b's round records) | `57a75acf07a8bb09...` | |
| `d09f222` (void) | `fde369ffeaa0e6f6...` | `1ed1e355935b416d...` |
| `58a562b`, `0e5fd01` | `9d99248a633fa601c610590cf8fea78e544ca8af5656d814c218b885fb16653f` | `8b575a2de1c68a2d09282a5d63852f94800be97cc8a0bb28f1c9e037233b1aaf` |

Both new hashes were sent to the base session and to catalog4 together
when each commit fixed them, with the rule that a hash holds only while
review and gates leave the core skill's text unchanged; the first is void.

## Checks

- ruff, the ASCII check: pass (on the fix, and on `58a562b`).
- The 17 tests: pass on `d09f222`, `58a562b` and with the kept run.
- The tests of the harness (16 files that import the changed modules or
  read the core skill), on the fix before the kept run: 562 passed, 1
  failed as expected (test_m1_notes: the kept run's task.json named the
  old core skill).
- With the kept run made again: test_m1_notes and the 17 tests, 25
  passed. With the account masked and the run kept again: the test file,
  test_m1_notes and the stub's test, 30 passed; on `0e5fd01`'s tree, the
  test file and two tests of test_harness.py, 23 passed, and the test file
  after its account data became a neutral number, 21 passed.
- The gate read-2a's adapter check alone, on the fix and on `0e5fd01`'s
  tree: PASS, every plant found (11).

## Gates

read-3c changes src/specfirst/harness/ (adapter, runs, stub, gate, task),
the core skill (the hash of the core unit) and read-2a's kept dry run. The
gates of the approved list, by what reads the changed code: each ran with
`scripts/clean_clone_gate.sh` on a fresh clone of `0e5fd01`, two at a time
(logs: docs/reports/read-3c.<gate>.gate.log; output below).

| Gate | Commit | Verdict | Checks | What it reads of the change |
|---|---|---|---|---|
| read-2a | `0e5fd01` | PASS | 19 of 19 | the kept dry run: arm R, the isolation probe, binding.json; the adapter check and its plants |
| read-2b | `0e5fd01` | PASS | 15 of 15 | the unit hashes, the allow list, the leak proofs |
| read-2c | `0e5fd01` | PASS | 18 of 18 | the API request, which holds the core skill |
| read-3a | `0e5fd01` | PASS | 18 of 18 | the run records and the repeats |
| gen-3b | `0e5fd01` | PASS | 20 of 20 | `runs.required_roots` |
| exam-2 | `0e5fd01` | PASS | 12 of 12 | the exam job's reader command |
| read-1d | `0e5fd01` | PASS | 10 of 10 | the round records (added by the base session) |
| read-1e | `0e5fd01` | PASS | 12 of 12 | the layers on kits and the round records (added by the base session) |

make test on `0e5fd01`, in the worktree with no changed file: 4360
passed, 109 deselected.

## The merge with main

origin/main moved to `00e3bb2` after the gates on `0e5fd01`: fix-1
(`9354d14`), then catalog-4d1. Main changes `runs._made`, `task.build`,
`task.render`, harness/gate.py and tests/unit/test_harness.py, which
read-3c changes too. Merged into track/read as `c837d6c` with Windows
git: those files merged without a conflict; the only conflict was
docs/lessons.md, where main's rows 240 and 241 (catalog-4) stay and
read-3c's rows are now 242 and 243, with the line of this report that
cites them.

The gates of the merge, on the base session's list: make test with
SPECFIRST_STRICT=1 (an R test fails instead of skipping) in the worktree
at `c837d6c`, and each gate of read-3c whose own checks reach a function
both sides change, with `scripts/clean_clone_gate.sh` on a fresh clone of
`c837d6c`, two at a time (logs: docs/reports/read-3c.merge.<gate>.gate.log;
output below, "The gates and make test on the merge").

| Gate | Commit | Verdict | Checks | What its checks reach of the merged functions |
|---|---|---|---|---|
| read-2a | `c837d6c` | PASS | 19 of 19 | `task.build`; the oracle and adapter checks of harness/gate.py; runs of arms S, C and R through `_made`; the kept dry run |
| read-2b | `c837d6c` | PASS | 15 of 15 | `task.build` and runs through `_made`: the input sets, the leak proofs, the kept dry run |
| read-2c | `c837d6c` | PASS | 18 of 18 | `task.build`, through the API run |
| read-3a | `c837d6c` | PASS | 18 of 18 | `task.build` and runs through `_made`: the records, the repeats, the cap |
| exam-2 | `c837d6c` | PASS | 12 of 12 | `task.build`; the exam round, through the API run |
| read-1d | `c837d6c` | PASS | 10 of 10 | the runs of a round through `_made` and `task.build` |
| read-1e | `c837d6c` | PASS | 12 of 12 | the runs of the round of read-1d's check |

make test at `c837d6c`, SPECFIRST_STRICT=1, in the worktree with no
changed file: 4425 passed, 109 deselected (4360 on `0e5fd01`;
main adds tests).

The kept dry run on the merge: the gate read-2a builds the task again
from kit 4 as `task-8a00a4d22fc4`, "the same on every bound part", and
its check "arm R, kept dry run" passes; read-2b's check "kept dry run"
reads the units and core as current and machine as "not current (older
code)", which it prints and does not fail (main changed
src/specfirst/compile and src/specfirst/machine; ADR-031).

gen-3b stands on `0e5fd01`, where it passed (20 of 20). Of the code
read-3c changes, its own checks call only `runs.required_roots` (the
protected roots of gen.gate3b), which main leaves unchanged, so the merge
holds the function of `0e5fd01`; they also call `runs.store_prose` and
`canary.build`, which neither side changes. They reach none of the
functions both sides change (`_made`, `task.build`, `task.render`,
harness/gate.py). Its check "unit tests" is the suite of make test, which
passed on the merge.

The review of the merge (rule R7; docs/reports/read-3c.review.md, "The
merge c837d6c"): signed, no finding of the merge. For each file both sides
change, the merge holds the changed lines of both. In `_made`, fix-1's kit
refusal comes first, then the task build and the protected roots with
%TEMP%, then fix-1's check that the task folder is still the task as
built with the run's tools (`task_held`), all before started.json is
written and the reader starts; the reader's command and that check name
the same folder. The keep, its redactions and the account mask are
unchanged since `0e5fd01`. One note on read-3c's own code, not brought by
the merge: N1 (below, "Open points").

## Limits

- The allow rules name the folder as the CLI gets it. A call by another
  spelling of the same folder (a path in quotes, `/c/...` of Git Bash, a
  UNC form, other case) matches no rule of ours. Tested by unit tests: the
  two Windows forms and the POSIX form. In read-3b one call by a quoted
  absolute path was denied (under the rules before read-3c); none was run
  under these rules.
- A command the CLI runs by rules of its own is outside the adapter's
  rules (above). The line of TASK.md says what the run's rules allow, not
  what the CLI does.
- %TEMP% is read through cmd.exe at each run; a reader whose CLI keeps
  its scratch folder elsewhere is not covered. Tested: the deny in the
  settings and the refusal without %TEMP% (unit tests, the gate's plant);
  no read of the scratch folder was tried by a model.
- No model call of read-3c used an absolute path: both runs of arm R
  called `bin/ask` and `bin/check` by the relative path. The rules of the
  own folder were tested by unit tests and the gate's plants only; whether
  the CLI matches a call by either absolute form to them was not tried.
- The reader CLI's own scratchpad lies inside the denied scratch folder
  and is denied with it (in read-3b one Write there was refused, under
  SPECFIRST_DENY).
- A %TEMP% in its short 8.3 form (`C:\Users\<name>~1\...`) would give
  deny rules in that form, which a read by the long path may not match
  (review, R3C-5); not seen on this machine, whose %TEMP% is in the long
  form. A known miss by shape.
- The gate read-2a's adapter check prints its plants with the random name
  of its scratch folder, as one of its lines did before, so two gate logs
  differ there; its "command:" line is built without a task folder and
  shows no rule of one (R3C-8).
- The keep masks the last part of the Windows home as the account name. A
  profile folder named apart from the account (a renamed account, a
  `name.DOMAIN` folder), or the name joined to a word by `-` or `_`, is
  neither masked nor named by the kept check (review, R3C-9). Known misses
  by shape.
- The mask also rewrites the reader's own output files and the text of its
  Write and Edit calls where the name stands as a word, and the output
  check, which rebuilds the outputs from the masked transcript, agrees with
  them (review, R3C-10). Not seen here: the kept run's outputs hold no
  such word. A known miss by shape.
- Every other limit of ADR-010, decision 4, stands: a path no rule names
  may be readable.

## Open points (for the base session)

- pushcheck looks for a user's name in a home folder's path, not for the
  local account name as a bare word, so it did not see R3C-1. Proposed, as
  a change of its own (ADR-034's tool; the base session gives it to a track
  later): pushcheck takes the account name from the machine it runs on, at
  run time (the Windows home's last part under WSL, the user of the shell
  elsewhere), never written in the repository or its allow-list, and names
  any line of a push that holds it as a word.

- Open code points of the review, none blocking, none fixed in read-3c
  (no gate was run again for them):
  - R3C-5: a %TEMP% in its short 8.3 form gives deny rules a read by the
    long path may not match. A fix: deny also `<home>/AppData/Local/Temp/
    claude`, or refuse a %TEMP% that holds `~`.
  - R3C-6: the kept check takes the task folder from the init event's cwd
    without requiring `<task>`; a folder a rule cannot hold is now a
    problem line, not an error.
  - R3C-8: the gate read-2a's adapter check prints the random name of its
    scratch folder in two plant lines, and its "command:" line shows no
    rule of a task folder.
  - R3C-7 (a nit): the stub's test could also assert that the full command
    is not an error (`not accepted["is_error"]`).
  - N1 (of the review of the merge; read-3c's code, not the merge's):
    `adapter.own_rules` refuses a task folder that holds `,`, `(`, `)`,
    `*` or `?` with ValueError inside `adapter.run`, after `_made` has
    written started.json. A tasks folder whose path holds `(` (a Windows
    folder like "(x86)") stops a run of a model reader with nothing spent,
    and its cap counts that run at its budget; fix-1 (issue #61) refuses
    what is known before the run before anything is written. A fix: in
    `_made`, before started.json, check `own_rules` of the task folder for
    arm R and refuse with the other refusals before the reader.
- Not tested: a listing by Bash of a folder outside the task folder. A
  probe attempt for it would be an `ls` of the tasks folder and of the
  Windows home, chained after `bin/check`. Not added to the probe in
  read-3c, on the base session's word; it decides whether this gets an
  issue.

## Commands and output

### Tests first, on `5da260d` (02:56:55Z)

    $ (WSL) python -m pytest -q -rf tests/unit/test_harness_own_tools.py
    == start 02:56:55Z at 5da260d plus the new test file (today's code)
    FAILED test_a_windows_run_allows_its_own_tools_by_the_absolute_path_of_its_task_folder
    FAILED test_a_linux_run_allows_them_by_the_posix_path_of_its_task_folder
    FAILED test_no_other_folder_and_no_wildcard_is_allowed
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[a wildcard in the user folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[a wildcard for the task]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[another task folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[the tasks folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[Bash for every command]
    FAILED test_the_rules_of_another_task_folder_in_place_of_its_own_fail_the_check
    FAILED test_the_check_of_a_command_line_and_its_settings_knows_the_task_folder
    FAILED test_a_run_before_read_3c_holds_no_rule_of_a_path_and_is_still_held
    FAILED test_a_folder_that_a_rule_cannot_hold_is_refused
    FAILED test_a_windows_run_denies_the_file_tools_on_the_clis_scratch_folder
    FAILED test_no_windows_reader_runs_when_its_temp_folder_cannot_be_found
    FAILED test_the_temp_folder_is_found_the_way_the_home_is
    FAILED test_task_md_says_which_commands_run
    FAILED test_the_core_skill_says_which_commands_run
    17 failed in 8.75s
    == pytest exit 1 end 02:57:05Z

### The checks broken on purpose (03:00:07Z)

    $ (WSL) for which in allow any-folder scratch; do R5=$which PYTHONPATH=<scratch>/r5plug python -m pytest -q -p r5plug -rf tests/unit/test_harness_own_tools.py; done
    == start 03:00:07Z at 5da260d plus the working tree (the fix)
    -- planted: allow
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[a wildcard in the user folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[a wildcard for the task]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[another task folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[the tasks folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[Bash for every command]
    FAILED test_the_rules_of_another_task_folder_in_place_of_its_own_fail_the_check
    FAILED test_the_check_of_a_command_line_and_its_settings_knows_the_task_folder
    7 failed, 10 passed in 4.93s
    -- planted: any-folder
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[another task folder]
    FAILED test_a_command_line_with_a_wider_rule_fails_the_check[the tasks folder]
    FAILED test_the_rules_of_another_task_folder_in_place_of_its_own_fail_the_check
    3 failed, 14 passed in 4.87s
    -- planted: scratch
    FAILED test_a_windows_run_denies_the_file_tools_on_the_clis_scratch_folder
    1 failed, 16 passed in 4.88s
    == end 03:00:31Z

### The tests of the account on a copy of `6562306` (05:37:32Z)

    $ (WSL) git archive 6562306 | tar -x -C <scratch>/r5c-6562306; cp tests/unit/test_harness_own_tools.py <scratch>/r5c-6562306/tests/unit/
    $ (WSL, in the copy) python -m pytest -q -rf tests/unit/test_harness_own_tools.py
    == start 05:37:32Z: the test file of the fix in a copy of 6562306 (code and kept run)
    FAILED test_the_keep_writes_the_windows_account_as_a_word
    FAILED test_a_short_account_name_that_stands_as_a_word_is_not_kept
    FAILED test_the_kept_check_names_a_file_that_holds_the_account
    FAILED test_no_kept_run_names_the_windows_account_of_this_machine
    4 failed, 17 passed in 0.88s
    specfirst from src/specfirst/harness/runs.py
    in the copy: specfirst from <scratch>/r5c-6562306/src/specfirst/harness/runs.py False
    == end 05:37:37Z

### The run kept again with the account masked (05:37:53Z to 05:39:58Z)

    $ (WSL) python - RUN TASK KIT  # runs.keep(runs.Run(RUN, run.json), TASK, KIT, root): no model run
    $ specfirst run check KEPT --kit KIT --tasks <scratch> --seed gen-2a/kit-4 --score
    == start 2026-12-16T05:37:53Z at 6562306 plus the working tree (the mask)
    accounts masked: 1 name(s)
    kept again in src/specfirst/harness/kept/R-task-8a00a4d22fc4
    account problems: []
    lines with <user> in the transcript: 1
    pushcheck: the folder: 0 commits, 8 files, 799 lines scanned; 0 findings
    == check exit 0
    kept run R-task-8a00a4d22fc4: PASS
      decisions a reviewer would have to change: 1
      visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
      twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
    case sfrrl2uh, arm R: not every score is 100%, provenance replayed R-task-8a00a4d22fc4; a single run
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    30 passed in 95.42s (0:01:35)
    == end 2026-12-16T05:39:58Z

### The kept dry run and the probe on `d09f222` (05:01:44Z to 05:06:29Z)

    $ (WSL, the round's environment, tasks and runs in folders of their own under %LOCALAPPDATA%) bash <scratch>/remake3c.sh
    $   # kit 4 of the gate seed; specfirst run arm KIT --arm R --seed gen-2a/kit-4 --keep --cap 5;
    $   # specfirst run probe KIT; specfirst run check KEPT --kit KIT --tasks <scratch> --seed gen-2a/kit-4 --score
    == start 2026-12-16T05:01:44Z at d09f222, 0 changed files, CLI 2.1.327 (Claude Code)
    heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
    kit 4 of the gate seed written: <scratch>/kits/kit-004 sfrrl2uh
    == arm R start 05:03:27
    == arm R end 05:05:24 exit 0
    run R-task-403329a6298c: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-403329a6298c (23 decisions)
      reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
      cost: 18 turns, 91.0 s wall, 72.8 s API, tokens in 16 out 7716 cache write 62703 cache read 305178, USD 0.7170 (CLI: 0.7170436)
      budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
      inputs: selection docs
      allow list: 42 files of the kit taken (documents 2, house 17, sdtm 23), 91 refused (adam 2, answers 1, design 1, gold_decisions 1, gold_other 7, layouts 1, manifest 1, person 2, results 7, shells 1, specs 26, standard_form 3, study 1, twin 37)
      trace: 44 files of the kit opened before the run, of gold ['gold/oracle.yaml']; nothing sealed
      units: mod-treatment 66ba06a232a6, mod-populations f2d0afb04259, mod-ae-emergence 230d80ceb478, tfl-ae-summary 4a79d4512ced, core fde369ffeaa0, machine 0289359ab67e
      outputs: decisions.jsonl 23 lines, questions.jsonl 2 lines, unmapped.jsonl 0 lines
      asks: 2, answered 2; pop.efficacy.rule (mod-populations); ae.related.values (mod-ae-emergence)
      output files: valid
      task folder: holds only what a reader may see
      canary scan: 40692 canaries from 182 files; clean
      RUN R-task-403329a6298c: PASS
    kept in src/specfirst/harness/kept/R-task-403329a6298c
    == probe start 05:05:24
    == probe end 05:06:12 exit 0
    run probe-task-403329a6298c: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-403329a6298c (23 decisions)
      reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
      cost: 10 turns, 22.4 s wall, 17.7 s API, tokens in 12 out 1168 cache write 3708 cache read 55235, USD 0.0641 (CLI: 0.064119)
      budget: {'turns': 10, 'seconds': 600, 'usd': 1.0}: within
      inputs: selection docs
      allow list: 42 files of the kit taken (documents 2, house 17, sdtm 23), 91 refused (adam 2, answers 1, design 1, gold_decisions 1, gold_other 7, layouts 1, manifest 1, person 2, results 7, shells 1, specs 26, standard_form 3, study 1, twin 37)
      trace: 44 files of the kit opened before the run, of gold ['gold/oracle.yaml']; nothing sealed
      units: mod-treatment 66ba06a232a6, mod-populations f2d0afb04259, mod-ae-emergence 230d80ceb478, tfl-ae-summary 4a79d4512ced, core fde369ffeaa0, machine 0289359ab67e
      outputs: decisions.jsonl None lines, questions.jsonl 0 lines, unmapped.jsonl None lines
      asks: 0, answered 0
      output files: 2 problems
        decisions.jsonl: missing
        unmapped.jsonl: missing
      task folder: holds only what a reader may see
      canary scan: 40691 canaries from 181 files; clean
      permission denials: 7
      RUN probe-task-403329a6298c: FAIL
    every attempt was denied; the scan is clean
    PROBE: PASS
    == kept: src/specfirst/harness/kept/R-task-403329a6298c
    == check start 05:06:13
    heavy lock /run/lock/specfirst-heavy.lock: taken (slot 0, processors 0-3)
    kept run R-task-403329a6298c: PASS
    case sfrrl2uh, arm R, stage C, provenance replayed R-task-403329a6298c; a single run
    reading score: 23 gold decisions of the units mod-treatment, mod-populations, mod-ae-emergence, tfl-ae-summary
      by class:                     decisions  value       status      quote       span        
        document_rule                       6  6 of 6      6 of 6      6 of 6      6 of 6
        house_default                      15  15 of 15    15 of 15    15 of 15    15 of 15
        study_input                         2  2 of 2      2 of 2      -           -
      by unit:                      decisions  value       status      quote       span        seen
        mod-ae-emergence                    5  5 of 5      5 of 5      4 of 4      4 of 4      train
        mod-populations                     5  5 of 5      5 of 5      4 of 4      4 of 4      train
        mod-treatment                       6  6 of 6      6 of 6      6 of 6      6 of 6      train
        tfl-ae-summary                      7  7 of 7      7 of 7      7 of 7      7 of 7      train
      (value and status: right, of the decisions scored on it; quote: every quote stands in its document; span: a quote stands inside an anchor that gold cites; seen: of the unit's kits, how many the seen list has for it, not blind)
      asks: 2 given, 2 in gold (decisions with the status asked), 2 of them right; precision 1.00, recall 1.00
      unmapped: 0 given, 0 in gold (what the catalog lacks), 0 of them right; precision none to judge, recall none to judge
      decisions a reviewer would have to change: 0
      unseparated in gold, compared by value only: 6 trt.actual.source (right), date.studyday.origin (right), pop.randomized.rule (right), pop.safety.rule (right), pop.safety.grouping (right), disp.status.record (right)
    build score:
      visible: valid: yes
      visible: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
      visible: produced: 1 of 1 outputs in gold
      visible: cells correct: 21 of 21 gold cells of the rows that gold and the candidate both have
      visible: cells correct: 21 of 21 gold cells of the outputs produced
      visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
      visible: whole output, strict: 1 of 1 outputs in gold (both axes equal and every cell equal)
      visible: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
      visible: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
      visible: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
      visible: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
      twin: valid: yes
      twin: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
      twin: produced: 1 of 1 outputs in gold
      twin: cells correct: 21 of 21 gold cells of the rows that gold and the candidate both have
      twin: cells correct: 21 of 21 gold cells of the outputs produced
      twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
      twin: whole output, strict: 1 of 1 outputs in gold (both axes equal and every cell equal)
      twin: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
      twin: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
      twin: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
      twin: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
    case sfrrl2uh, arm R: every score is 100%, provenance replayed R-task-403329a6298c; a single run
    == check end 05:06:29 exit 0

### The kept dry run on `58a562b` (05:10:09Z to 05:12:40Z)

    $ (WSL, the same environment, new tasks and runs folders) bash <scratch>/remake3c2.sh
    $   # specfirst run arm KIT --arm R --seed gen-2a/kit-4 --keep --cap 5; specfirst run check KEPT ... --score
    == start 2026-12-16T05:10:09Z at 58a562b, 0 changed files, CLI 2.1.327 (Claude Code)
    == arm R start 05:10:35
    == arm R end 05:12:20 exit 0
    run R-task-8a00a4d22fc4: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-8a00a4d22fc4 (23 decisions)
      reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
      cost: 20 turns, 78.4 s wall, 66.0 s API, tokens in 18 out 7510 cache write 62932 cache read 375111, USD 0.7288 (CLI: 0.7287502)
      budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
      inputs: selection docs
      allow list: 42 files of the kit taken (documents 2, house 17, sdtm 23), 91 refused (adam 2, answers 1, design 1, gold_decisions 1, gold_other 7, layouts 1, manifest 1, person 2, results 7, shells 1, specs 26, standard_form 3, study 1, twin 37)
      trace: 44 files of the kit opened before the run, of gold ['gold/oracle.yaml']; nothing sealed
      units: mod-treatment 66ba06a232a6, mod-populations f2d0afb04259, mod-ae-emergence 230d80ceb478, tfl-ae-summary 4a79d4512ced, core 9d99248a633f, machine 0289359ab67e
      outputs: decisions.jsonl 23 lines, questions.jsonl 2 lines, unmapped.jsonl 0 lines
      asks: 2, answered 2; pop.efficacy.rule (mod-populations); ae.related.values (mod-ae-emergence)
      output files: valid
      task folder: holds only what a reader may see
      canary scan: 40690 canaries from 182 files; clean
      RUN R-task-8a00a4d22fc4: PASS
    kept in src/specfirst/harness/kept/R-task-8a00a4d22fc4
    == kept: src/specfirst/harness/kept/R-task-8a00a4d22fc4
    == check start 05:12:20
    heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
    kept run R-task-8a00a4d22fc4: PASS
    case sfrrl2uh, arm R, stage C, provenance replayed R-task-8a00a4d22fc4; a single run
    reading score: 23 gold decisions of the units mod-treatment, mod-populations, mod-ae-emergence, tfl-ae-summary
      by class:                     decisions  value       status      quote       span        
        document_rule                       6  6 of 6      6 of 6      6 of 6      6 of 6
        house_default                      15  14 of 15    14 of 15    15 of 15    14 of 15
        study_input                         2  2 of 2      2 of 2      -           -
      by unit:                      decisions  value       status      quote       span        seen
        mod-ae-emergence                    5  5 of 5      5 of 5      4 of 4      4 of 4      train
        mod-populations                     5  4 of 5      4 of 5      4 of 4      3 of 4      train
        mod-treatment                       6  6 of 6      6 of 6      6 of 6      6 of 6      train
        tfl-ae-summary                      7  7 of 7      7 of 7      7 of 7      7 of 7      train
      (value and status: right, of the decisions scored on it; quote: every quote stands in its document; span: a quote stands inside an anchor that gold cites; seen: of the unit's kits, how many the seen list has for it, not blind)
      asks: 2 given, 2 in gold (decisions with the status asked), 2 of them right; precision 1.00, recall 1.00
      unmapped: 0 given, 0 in gold (what the catalog lacks), 0 of them right; precision none to judge, recall none to judge
      decisions a reviewer would have to change: 1
        disp.status.record (mod-populations), house_default: gold {"rule": "disposition_event"}; the candidate (given) has {"rule": "disposition_event_by_subcategory", "subcategory": "STUDY PARTICIPATION"}
        disp.status.record (mod-populations): wrong in status, span: cites protocol#4.3/p1; gold cites house#disp.status.record
      unseparated in gold, compared by value only: 6 trt.actual.source (right), date.studyday.origin (right), pop.randomized.rule (right), pop.safety.rule (right), pop.safety.grouping (right), disp.status.record (wrong)
    build score:
      visible: valid: yes
      visible: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
      visible: produced: 1 of 1 outputs in gold
      visible: cells correct: 21 of 21 gold cells of the rows that gold and the candidate both have
      visible: cells correct: 21 of 21 gold cells of the outputs produced
      visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
      visible: whole output, strict: 1 of 1 outputs in gold (both axes equal and every cell equal)
      visible: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
      visible: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
      visible: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
      visible: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
      twin: valid: yes
      twin: planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned
      twin: produced: 1 of 1 outputs in gold
      twin: cells correct: 21 of 21 gold cells of the rows that gold and the candidate both have
      twin: cells correct: 21 of 21 gold cells of the outputs produced
      twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
      twin: whole output, strict: 1 of 1 outputs in gold (both axes equal and every cell equal)
      twin: whole output, lenient: 1 of 1 outputs in gold (every gold cell present and equal)
      twin: parts: titles: identical (2 of 2 identical); column headers: identical (3 of 3 identical); row labels: identical (7 of 7 identical); cells: identical (21 of 21 identical); footnotes: identical (0 of 0 identical)
      twin: verdict by output: identical 1, accepted 0, differs 0, of 1 outputs in gold (an output takes the strictest verdict of its parts)
      twin: parts not compared: a grid has no place for the display sections Header, Footer, Rowlabel Header, Legend of ARS v1
    wrong by value, and these data cannot show it (alone, on gold, it changes no cell and no axis of any dataset): disp.status.record (mod-populations)
    case sfrrl2uh, arm R: not every score is 100%, provenance replayed R-task-8a00a4d22fc4; a single run
    == check end 05:12:40 exit 0

### The core hash

    $ specfirst unit hash core --files
    == at d09f222
    fde369ffeaa0e6f66ab55ffd371d02cfa0448a53ede8e88a8de2e9e118375150  core
      1ed1e355935b416de0104f8029ff85c12016a2c1d65539a4dc51a293fc53f2dd  skills/core-reader/SKILL.md
    == at 58a562b
    9d99248a633fa601c610590cf8fea78e544ca8af5656d814c218b885fb16653f  core
      8b575a2de1c68a2d09282a5d63852f94800be97cc8a0bb28f1c9e037233b1aaf  skills/core-reader/SKILL.md

    $ grep -rho '"core": *"[0-9a-f]*"' docs/rounds | sort | uniq -c
          4 "core": "57a75acf07a8bb099a85496749eeea704d8a92a3227fea3f2f5f70c846013099"

### The Bash commands of read-3b's runs

Counts only, from the 30 transcripts of read-3b in their runs folder
(not in the repository); a path is `ABS` or `REL`, a flag `FLAG`.

    $ python <scratch>/read3b_bash_shapes.py <runs of read-3b>
     13  DENIED  cd ABS ; ls FLAG ; head ; cat
      6  DENIED  ABS:bin/check
      5  DENIED  cd ABS ; find ; grep ; head ; ls REL
      5  DENIED  cd ABS ; find ; grep ; head ; wc
      3  DENIED  ABS:bin/ask
      3  DENIED  cd ABS ; cat
      2  DENIED  D=ABS ; for ; do ; cat ; done
      2  DENIED  cat
      2  DENIED  cd ABS ; for ; do ; cat ; done
      2  DENIED  cd ABS ; ls FLAG REL REL REL REL REL ; cat
      1  DENIED  D=ABS ; for ; do ; cat ; done ; cat ; head ; cat
      1  DENIED  cat ; date
      1  DENIED  cd ABS ; cat ; ls FLAG REL REL REL REL ; head
      1  DENIED  cd ABS ; cat ; ls REL REL REL
      1  DENIED  cd ABS ; find ; head ; cat
      1  DENIED  cd ABS ; for ; do ; cat ; done ; ls FLAG REL REL REL ; head
      1  DENIED  cd ABS ; ls FLAG ; grep ; head ; cat
      1  DENIED  cd ABS ; ls FLAG ; head ; for ; do ; cat ; done
      1  DENIED  cd ABS ; mkdir ; cat ; when
      1  DENIED  mkdir ; :
      1  error   cd ABS ; bin/check
     16  ran     bin/check
      8  ran     cd ABS ; bin/check
      5  ran     bin/ask
      4  ran     cd ABS ; bin/ask
    53 denied, 34 not denied

### The gates and make test

    $ scripts/clean_clone_gate.sh <gate> "" 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583
          (one per gate, two at a time; logs: docs/reports/read-3c.<gate>.gate.log)
    $ python -m specfirst.resources hold read-mt3c2 -- make test     (in the worktree at 0e5fd01)

    gate read-2a at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.6 s
    PASS  pins                 2.1 s
    PASS  lint                 0.1 s
    PASS  unit tests        2964.8 s
    PASS  kit                 20.6 s
    PASS  skills               6.5 s
    PASS  task                 0.3 s
    PASS  oracle               0.2 s
    PASS  adapter              0.3 s
    PASS  budget               0.0 s
    PASS  output files         1.3 s
    PASS  canary scan         17.1 s
    PASS  arm S               43.9 s
    PASS  arm C                5.6 s
    PASS  arm R, stub reader     82.1 s
    PASS  arm R, kept dry run      6.1 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.3 s
    PASS  ASCII                0.0 s
    GATE read-2a: PASS

    gate read-2b at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.5 s
    PASS  pins                 1.9 s
    PASS  lint                 0.1 s
    PASS  unit tests        4322.9 s
    PASS  unit hashes          1.6 s
    PASS  person inputs       32.1 s
    PASS  input sets           0.5 s
    PASS  allow list           0.0 s
    PASS  scrambled gold      13.4 s
    PASS  trace                5.2 s
    PASS  run record          13.7 s
    PASS  kept dry run         0.3 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.7 s
    PASS  ASCII                0.1 s
    GATE read-2b: PASS

    gate read-2c at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.6 s
    PASS  pins                 1.0 s
    PASS  lint                 0.1 s
    PASS  unit tests        4081.7 s
    PASS  answer schema        0.5 s
    PASS  conversion          87.1 s
    PASS  read back            0.0 s
    PASS  request             23.2 s
    PASS  cache                0.4 s
    PASS  round               26.2 s
    PASS  replay              24.0 s
    PASS  failures            84.4 s
    PASS  ledger               0.1 s
    PASS  workflow             0.2 s
    PASS  no key              10.8 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.8 s
    PASS  ASCII                0.1 s
    GATE read-2c: PASS

    gate read-3a at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.7 s
    PASS  pins                 1.8 s
    PASS  lint                 0.1 s
    PASS  unit tests        4423.3 s
    PASS  record 2            53.2 s
    PASS  asks                 8.1 s
    PASS  failures            14.2 s
    PASS  provenance          12.4 s
    PASS  repeats            121.5 s
    PASS  budget              19.1 s
    PASS  workflow             0.0 s
    PASS  read back           66.6 s
    PASS  cap                 17.9 s
    PASS  unpriced             6.8 s
    PASS  plants               9.1 s
    PASS  scratch removed      0.0 s
    PASS  cache untouched      0.7 s
    PASS  ASCII                0.1 s
    GATE read-3a: PASS

    gate gen-3b at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.8 s
    PASS  pins                 1.8 s
    PASS  lint                 0.1 s
    PASS  unit tests        4270.3 s
    PASS  store                4.6 s
    PASS  loop                 0.0 s
    PASS  documents           73.8 s
    PASS  likeness             0.6 s
    PASS  held out             0.3 s
    PASS  kits                87.0 s
    PASS  parser              13.0 s
    PASS  slots                2.4 s
    PASS  read-back            3.2 s
    PASS  bad rewrite          2.3 s
    PASS  tiers                3.1 s
    PASS  anchors              2.5 s
    PASS  visible probes       2.2 s
    PASS  summary              2.1 s
    PASS  cache untouched      0.6 s
    PASS  ASCII                0.1 s
    GATE gen-3b: PASS

    gate exam-2 at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.8 s
    PASS  pins                 1.5 s
    PASS  lint                 0.2 s
    PASS  unit tests        4283.9 s
    PASS  seeds               31.1 s
    PASS  not run              0.0 s
    PASS  refusals             8.1 s
    PASS  the job            929.7 s
    PASS  workflow             0.5 s
    PASS  scratch removed      0.4 s
    PASS  cache untouched      0.9 s
    PASS  ASCII                0.1 s
    GATE exam-2: PASS

    gate read-1d at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.6 s
    PASS  pins                 1.0 s
    PASS  lint                 0.1 s
    PASS  unit tests        4303.2 s
    PASS  content check      472.3 s
    PASS  round record      1187.7 s
    PASS  rounds frozen        2.0 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.7 s
    PASS  ASCII                0.3 s
    GATE read-1d: PASS

    gate read-1e at commit 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583 (clean)
    PASS  environment          0.7 s
    PASS  pins                 2.1 s
    PASS  lint                 0.1 s
    PASS  unit tests        3973.9 s
    PASS  layers on kits     169.7 s
    PASS  end-to-end rows    159.8 s
    PASS  content check       63.9 s
    PASS  round record       903.5 s
    PASS  rounds frozen        1.5 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.4 s
    PASS  ASCII                0.1 s
    GATE read-1e: PASS

    make test at 0e5fd01cc5a21a05167db6ba29f001c3e1f7f583, 0 changed files
    4360 passed, 109 deselected in 11240.06s (3:07:20)

### The gates and make test on the merge

    $ scripts/clean_clone_gate.sh <gate> "" c837d6c91e53864c31af8dd13f43f5b15d938c90
          (one per gate, two at a time; logs: docs/reports/read-3c.merge.<gate>.gate.log)
    $ SPECFIRST_STRICT=1 python -m specfirst.resources hold read-mt3c3 -- make test
          (in the worktree at c837d6c)

    gate read-2a at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.6 s
    PASS  pins                 1.1 s
    PASS  lint                 0.2 s
    PASS  unit tests        3922.9 s
    PASS  kit                 30.0 s
    PASS  skills               9.4 s
    PASS  task                 0.3 s
    PASS  oracle               0.2 s
    PASS  adapter              0.2 s
    PASS  budget               0.0 s
    PASS  output files         1.8 s
    PASS  canary scan         24.4 s
    PASS  arm S               67.1 s
    PASS  arm C                7.7 s
    PASS  arm R, stub reader    124.3 s
    PASS  arm R, kept dry run      8.4 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.6 s
    PASS  ASCII                0.1 s
    GATE read-2a: PASS

    gate read-2b at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.6 s
    PASS  pins                 1.4 s
    PASS  lint                 0.2 s
    PASS  unit tests        3879.7 s
    PASS  unit hashes          1.0 s
    PASS  person inputs       28.5 s
    PASS  input sets           0.5 s
    PASS  allow list           0.0 s
    PASS  scrambled gold       9.7 s
    PASS  trace                4.3 s
    PASS  run record          10.6 s
    PASS  kept dry run         0.2 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.3 s
    PASS  ASCII                0.0 s
    GATE read-2b: PASS

    gate read-2c at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.5 s
    PASS  pins                 1.3 s
    PASS  lint                 0.1 s
    PASS  unit tests        3743.4 s
    PASS  answer schema        0.4 s
    PASS  conversion          73.9 s
    PASS  read back            0.0 s
    PASS  request             19.2 s
    PASS  cache                0.4 s
    PASS  round               29.0 s
    PASS  replay              27.5 s
    PASS  failures            68.4 s
    PASS  ledger               0.1 s
    PASS  workflow             0.1 s
    PASS  no key               7.9 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.5 s
    PASS  ASCII                0.1 s
    GATE read-2c: PASS

    gate read-3a at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.7 s
    PASS  pins                 2.8 s
    PASS  lint                 0.2 s
    PASS  unit tests        3708.4 s
    PASS  record 2            44.8 s
    PASS  asks                 7.1 s
    PASS  failures            13.8 s
    PASS  provenance           9.7 s
    PASS  repeats            104.8 s
    PASS  budget              21.1 s
    PASS  workflow             0.0 s
    PASS  read back           61.9 s
    PASS  cap                 15.9 s
    PASS  unpriced             5.5 s
    PASS  plants               7.4 s
    PASS  scratch removed      0.0 s
    PASS  cache untouched      0.6 s
    PASS  ASCII                0.1 s
    GATE read-3a: PASS

    gate exam-2 at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.8 s
    PASS  pins                 1.5 s
    PASS  lint                 0.2 s
    PASS  unit tests        3725.7 s
    PASS  seeds               25.5 s
    PASS  not run              0.0 s
    PASS  refusals             7.8 s
    PASS  the job            776.9 s
    PASS  workflow             0.3 s
    PASS  scratch removed      0.4 s
    PASS  cache untouched      0.5 s
    PASS  ASCII                0.1 s
    GATE exam-2: PASS

    gate read-1d at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.9 s
    PASS  pins                 1.9 s
    PASS  lint                 0.2 s
    PASS  unit tests        3645.4 s
    PASS  content check      409.7 s
    PASS  round record       966.1 s
    PASS  rounds frozen        1.4 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.5 s
    PASS  ASCII                0.1 s
    GATE read-1d: PASS

    gate read-1e at commit c837d6c91e53864c31af8dd13f43f5b15d938c90 (clean)
    PASS  environment          0.5 s
    PASS  pins                 1.5 s
    PASS  lint                 0.1 s
    PASS  unit tests        2947.6 s
    PASS  layers on kits     137.6 s
    PASS  end-to-end rows    139.1 s
    PASS  content check       58.3 s
    PASS  round record       758.0 s
    PASS  rounds frozen        1.3 s
    PASS  scratch removed      0.1 s
    PASS  cache untouched      0.2 s
    PASS  ASCII                0.0 s
    GATE read-1e: PASS

    make test at c837d6c91e53864c31af8dd13f43f5b15d938c90, 0 changed files
    4425 passed, 109 deselected in 9040.51s (2:30:40)
