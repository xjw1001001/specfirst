# Review of read-3c (rule R7)

Reviewed: track/read, the range `5da260d..6562306`, three commits:
`d09f222` (the code, the tests, the ADR-010 amendment, the CHANGELOG line),
`58a562b` (the line of TASK.md and the core skill), `6562306` (read-2a's kept
dry run made again). A fresh-context session, 2026-12-16. Measured against
the approved intent (the amendment of read-3c to ADR-010, points 1 to 5 of
the brief), base rule 1 (words), base rule 2 (blocking) and the secrecy
condition of the brief. docs/reports/read-3c.md is not written yet and is
not reviewed.

Not opened: any run, task, kit, seed, ledger or transcript outside the
checkout; D:\trial_work\reference and anything above the checkout. The only
transcripts read are the kept ones in the repository: the new
src/specfirst/harness/kept/R-task-8a00a4d22fc4/ and, by `git show
5da260d:...`, the one it replaces.

## What I read

- CLAUDE.md; docs/reports/read-3b.review.md (the form); docs/reports/read-3b.md
  ("The permission rules", "Paths outside the task folder", the section of
  the counts190 script); PLAN.md 11.1 (lines 1012-1016).
- `git diff 5da260d..6562306` whole; `git show 58a562b`.
- src/specfirst/harness/adapter.py (whole); runs.py (`_windows_folder`,
  `windows_home`, `windows_temp`, `required_roots`, `protected_roots`,
  `_made` lines 540-680, `_redact`, `redactions`, `keep`, `held`,
  `transcript_events`, `kept_problems`); stub.py (whole); gate.py
  (`_scratch`, `_holds`, `adapter_check`); task.py (the new line); api.py
  (header, system prompt lines 118-122); apigate.py (`replay`);
  src/specfirst/harness/replies/README.md; scripts/pushcheck-allow.txt.
- tests/unit/test_harness_own_tools.py (whole); tests/unit/test_harness.py
  (lines 175-212, 740-830); tests/unit/test_m1_notes.py (the changed line).
- docs/decisions/ADR-010.md (the amendment, lines 463-503, and line 171);
  CHANGELOG.md (lines 140-160); skills/core-reader/SKILL.md (lines 1-20).
- The kept run R-task-8a00a4d22fc4: run.json (reader, deny, budget, cost,
  end), binding.json, task.json, the transcript's init event and tool uses.
  The replaced run's transcript at 5da260d: its Bash calls and denials only.

## What I ran (R8)

Windows git (Git Bash) from the worktree, read-only. Python under WSL as
root, from Git Bash as `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu-24.04 -u root --
bash -c 'cd /mnt/d/trial_work/specfirst-read && . scripts/env.sh >/dev/null
2>&1 && <cmd>'`, written `wsl$ <cmd>` below; the pytest call through
powershell.exe as the brief gives it. Scripts went to python on stdin. I
wrote no file, but one probe made an empty folder (see the stub probe).

    $ git log --oneline 5da260d..6562306; git diff --stat 5da260d..6562306 | tail -1
    6562306 read-3c: read-2a's kept dry run made again under the rules of read-3c
    58a562b read-3c: the line of TASK.md and the core skill says what the rules allow
    d09f222 read-3c: the run's own tools by absolute path, the CLI's scratch folder denied, the rule in TASK.md
     20 files changed, 588 insertions(+), 229 deletions(-)

    $ git branch -r --contains 5da260d | cat; git branch -r --contains 6562306 | cat; echo done
      origin/HEAD -> origin/main
      origin/main
      origin/track/base
      origin/track/fix
      origin/track/real4
    done

So the three commits of read-3c are on no remote yet.

    $ powershell.exe -NoProfile -Command "wsl -d Ubuntu-24.04 -u root -- bash -c '... python -m pytest -q -p no:cacheprovider tests/unit/test_harness_own_tools.py \"tests/unit/test_harness.py::test_a_kept_run_is_held_to_the_cap_it_was_given\" \"tests/unit/test_harness.py::test_the_stub_refuses_a_command_line_that_is_not_the_adapters\" \"tests/unit/test_harness.py::test_the_command_line_and_the_settings_are_those_of_adr_010\" 2>&1 | tail -15'" | tr -d '\r'
    ....................                                                     [100%]
    20 passed in 6.70s

The new file holds 17 tests; the three others read the kept run and the
adapter.

R5, each check neutralized in memory: a pytest plugin replaces one function
for the session and runs the new file (`pytest.main(["-q", "-p",
"no:cacheprovider", "-rf", "--no-header",
"tests/unit/test_harness_own_tools.py"], plugins=[Patch(...)])`). The four
replacements: `flag_problems` without its lines "--allowedTools allows ...";
`command` that drops `task_dir`; `required_roots` without the folder named
`claude`; `render` and `render_real` with "Run bin/ask and bin/check"
replaced. The output went through `grep` for the lines `NEUTRALIZED`,
`FAILED` and the summaries; the rest is left out.

    wsl$ python - <<'EOF' ... EOF | grep ...
    NEUTRALIZED A: no check of a wider rule
    FAILED tests/unit/test_harness_own_tools.py::test_a_command_line_with_a_wider_rule_fails_the_check[a wildcard in the user folder]
    FAILED tests/unit/test_harness_own_tools.py::test_a_command_line_with_a_wider_rule_fails_the_check[a wildcard for the task]
    FAILED tests/unit/test_harness_own_tools.py::test_a_command_line_with_a_wider_rule_fails_the_check[another task folder]
    FAILED tests/unit/test_harness_own_tools.py::test_a_command_line_with_a_wider_rule_fails_the_check[the tasks folder]
    FAILED tests/unit/test_harness_own_tools.py::test_a_command_line_with_a_wider_rule_fails_the_check[Bash for every command]
    FAILED tests/unit/test_harness_own_tools.py::test_the_rules_of_another_task_folder_in_place_of_its_own_fail_the_check
    FAILED tests/unit/test_harness_own_tools.py::test_the_check_of_a_command_line_and_its_settings_knows_the_task_folder
    7 failed, 10 passed in 4.84s
    NEUTRALIZED A: command adds no own rules
    FAILED tests/unit/test_harness_own_tools.py::test_a_windows_run_allows_its_own_tools_by_the_absolute_path_of_its_task_folder
    FAILED tests/unit/test_harness_own_tools.py::test_a_linux_run_allows_them_by_the_posix_path_of_its_task_folder
    FAILED tests/unit/test_harness_own_tools.py::test_the_rules_of_another_task_folder_in_place_of_its_own_fail_the_check
    3 failed, 14 passed in 3.04s
    NEUTRALIZED B: no scratch folder in required_roots
    FAILED tests/unit/test_harness_own_tools.py::test_a_windows_run_denies_the_file_tools_on_the_clis_scratch_folder
    1 failed, 16 passed in 3.19s
    NEUTRALIZED C: no line in TASK.md
    FAILED tests/unit/test_harness_own_tools.py::test_task_md_says_which_commands_run
    1 failed, 16 passed in 3.22s

The kept check, probed in memory: the committed kept run, its argv with a
rule changed, and `runs.transcript_events` replaced to give another init
`cwd` (script: load `gate.kept_runs()`, change `reader.argv[--allowedTools]`,
call `runs.kept_problems`).

    wsl$ python - <<'EOF' ... EOF
    kept run: R-task-8a00a4d22fc4
    as kept: []
    own rules in the kept argv == own_rules('<task>', True): True
    a wildcard rule added: ['command: --allowedTools allows what no rule of ADR-010 names for this run: Bash(C:/Users/*/bin/ask *)']
    the rules of another folder added: ['command: --allowedTools allows what no rule of ADR-010 names for this run: Bash(<task>-y/bin/ask *), Bash(<task>-y/bin/ask:*), Bash(<task>-y/bin/check *), Bash(<task>-y/bin/check:*), Bash(<task>-y\\bin\\ask *), Bash(<task>-y\\bin\\ask:*), Bash(<task>-y\\bin\\check *), Bash(<task>-y\\bin\\check:*)']
    the own rules left out (a run before read-3c): []
    Bash for every command: ['command: --allowedTools allows what no rule of ADR-010 names for this run: Bash']
    init cwd D:/elsewhere, argv with the rules of D:/elsewhere: []
    init without cwd: ['command: --allowedTools allows what no rule of ADR-010 names for this run: Bash(<task>/bin/ask *), Bash(<task>/bin/ask:*), Bash(<task>/bin/check *), Bash(<task>/bin/check:*), Bash(<task>\\bin\\ask *), Bash(<task>\\bin\\ask:*), Bash(<task>\\bin\\check *), Bash(<task>\\bin\\check:*)']

The stub, called in process as tests/unit/test_harness.py:208-209 calls it,
with the adapter's argv and nothing removed (settings in a mkdtemp folder):

    wsl$ python - <<'EOF' ... EOF
    argv built without a task folder, nothing removed: True stub: the command line is not the adapter's
    argv built for the cwd, nothing removed: False done

The second call was accepted, and the stub then makes `out/` in its working
directory (stub.py:110-111), here the worktree root. I found an empty `out/`
there, made at 00:26:43, and removed it at once:

    $ ls -la --time-style=full-iso -d out; ls -A out; git status --short --ignored -- out
    drwxr-xr-x 1 <user> <number> 0 2026-12-16 00:26:43.913876400 -0500 out
    $ date --iso-8601=seconds
    2026-12-16T00:26:54-05:00
    $ rmdir out && ls -d out; git status --short
    ls: cannot access 'out': No such file or directory

(The owner and group columns of the first output are masked here; they are
those of R3C-1.) Nothing was written into the folder; `git status` is empty
after.

The kept transcript, the owner column of its one `ls -la` output against
the Windows user folder name (the script prints a comparison and counts,
never the name):

    $ python - <<'EOF' ... EOF
    owner column equals the Windows user folder name: True
    transcript line (1-based): 7
    src/specfirst/harness/kept/R-task-8a00a4d22fc4/transcript.jsonl 16
    $ python - <<'EOF' ... EOF    (where in line 7)
    7 .message.content[0].content 8
    7 .tool_use_result.stdout 8
    $ name=$(basename "$USERPROFILE") && git grep -c -w -e "$name" 6562306 -- . ':!*.parquet'
    6562306:src/specfirst/harness/kept/R-task-8a00a4d22fc4/transcript.jsonl:1
    $ git show 5da260d:src/specfirst/harness/kept/R-task-6cf99148646a/transcript.jsonl | grep -c "<the group number>"; grep -c "<the group number>" src/specfirst/harness/kept/R-task-8a00a4d22fc4/transcript.jsonl
    0
    1

The push scan, on the new kept folder and on the three commits:

    wsl$ specfirst pushcheck folder src/specfirst/harness/kept/R-task-8a00a4d22fc4; echo exit $?
    pushcheck: the folder: 0 commits, 8 files, 799 lines scanned; 0 findings
    exit 0
    wsl$ specfirst pushcheck commits 5da260d..6562306; echo exit $?
    pushcheck: 5da260d..6562306: 3 commits, 23 files, 1199 lines scanned; 0 findings
    exit 0

The kept run's hashes, and the replaced run's Bash calls:

    wsl$ specfirst unit current src/specfirst/harness/kept/R-task-8a00a4d22fc4/run.json; echo exit $?
    run R-task-8a00a4d22fc4: mod-ae-emergence: current
    run R-task-8a00a4d22fc4: mod-populations: current
    run R-task-8a00a4d22fc4: mod-treatment: current
    run R-task-8a00a4d22fc4: tfl-ae-summary: current
    run R-task-8a00a4d22fc4: core: current
    run R-task-8a00a4d22fc4: machine: current
    exit 0
    $ git show 5da260d:src/specfirst/harness/kept/R-task-6cf99148646a/transcript.jsonl | python -c "... count Bash tool uses and the result's permission_denials ..."
    Bash calls 6 denials 3 ['Bash']

Tool uses of the new kept transcript (script over its events; inputs cut
to 90 characters):

    1 Read <task>\TASK.md
    3 Bash cd "<task>" && ls -la
    8-22 Read the five skills, protocol.md, sap.md, STANDARD.md
    34 Glob standard/catalog/entries/*.yaml in <task>
    38-42 Read three catalog entries
    45, 46 Bash bin/ask "..." --decision ... --unit ...
    56, 58 Write out/decisions.jsonl, out/unmapped.jsonl
    61 Bash bin/check
    RESULT permission_denials [] num_turns 20 is_error False

(event numbers 0-based.) Its init event: cwd `<task>`, original_cwd
`<task>`, tools Bash, Edit, Glob, Grep, Read, Write, CLI 2.1.327,
scratchpad_path `<home>\AppData\Local\Temp\claude\<hex>\<session>\scratchpad`.

Lint and ASCII on the changed files:

    wsl$ python -m ruff check --no-cache src/specfirst/harness/adapter.py src/specfirst/harness/runs.py src/specfirst/harness/gate.py src/specfirst/harness/stub.py src/specfirst/harness/task.py tests/unit/test_harness_own_tools.py tests/unit/test_m1_notes.py; echo exit $?
    All checks passed!
    exit 0
    $ python -c "... every file of git diff --name-only --diff-filter=AM 5da260d..6562306, any byte > 127 ..."
    12 files; non-ASCII: []

## Checked and found right

- `own_rules` (adapter.py:123-139): refuses an empty folder and one that
  holds `,`, `(`, `)`, `*` or `?`; for a Windows reader it gives the `/` and
  the `\` form, the separator of `bin/ask` changed with it, 8 rules; for a
  Linux reader the POSIX form, 4 rules. No wildcard is written.
- `cli_folder` (117-120): `windows_path` (resolved, upper-case drive,
  `C:\...`; the WSL share form off a drive) for a Windows reader,
  `resolve().as_posix()` for any other. Both resolve, as the CLI's working
  directory is resolved; the kept init event says `<task>` for it.
- `command` (168-183) adds the rules only when given a task folder;
  `adapter.run` passes it and starts the CLI with `cwd=task_dir` (270, 275).
- `flag_problems` (186-227): a rule outside ALLOWED_TOOLS and the own rules
  fails ("--allowedTools allows what no rule of ADR-010 names for this run:
  ..."); a rule of ALLOWED_TOOLS left out fails ("--allowedTools leaves out
  ..."); the reader's kind comes from argv[0] as in `command`. No test or
  gate read the old message "--allowedTools is [...]".
- `command_problems` (236-237) takes the folder as `tools_dir.parent`;
  every caller passes `<task>/bin` (runs.py:658-660, gate.py:289, 319, 334,
  355, the tests) or no tools_dir.
- The kept check (runs.py:1072-1074): `redactions` (854-874) turns the
  `/mnt/c/...`, `C:\...`, `C:/...` and `/c/...` forms of the task folder into
  `<task>`, longest first, so the kept argv holds `Bash(<task>/bin/ask *)` and
  `Bash(<task>\bin\ask *)` and their kin, equal to `own_rules("<task>", True)`
  (probe above: True). The committed kept run passes; a wildcard, another
  folder's rules or a bare `Bash` added to it fail; its argv without the own
  rules (a run made before read-3c) passes; an init event without `cwd` makes
  the own rules fail (it fails closed).
- The stub: every harness path starts it through `adapter.run` with the
  task folder as cwd (gate.py, gate2b.py, gate3a.py, roundgate.py, the
  tests, the "model-reader" wrappers of gate3a.py:520-526 and
  test_harness.py:351-357, none named `.exe`). Its own command is built with
  `Reader(("stub",))`, POSIX, as the harness builds it for the stub reader
  (`sys.executable`). The one exception is the in-process call of R3C-7.
- `required_roots` (runs.py:125-143) raises RunError for a Windows reader
  without %TEMP% and appends `temp/claude`; `protected_roots` (158-160) and
  `_made` (554-555) pass `windows_temp()`; the only other caller,
  gen/gate3b.py:703, passes `windows` False. `_windows_folder` (97-108) gives
  None for an answer that is no drive path (a literal `%TEMP%`, a UNC path).
  The kept run's deny list holds `//<home>/AppData/Local/Temp/claude` and
  `/<home>/AppData/Local/Temp/claude`; its `command_problems` is [].
- gate.py `adapter_check` (279-357): each new plant is found for the reason
  it names (by reading: the wildcard and the two other-folder plants as
  "--allowedTools allows ...", the scratch plant as "the settings do not deny
  the file tools on /mnt/c/Users/x/AppData/Local/Temp/claude", the only
  protected root its settings lack). The printed line of the own rules shows
  `<task>` only; the made-up user `x` is in scripts/pushcheck-allow.txt.
  See R3C-8 for the rest of the printed lines.
- The line: task.py:570-572 in `render` (stages C and T; `render_real` calls
  `render`) and skills/core-reader/SKILL.md:14-16; after whitespace is
  joined it is the approved text. The API reader gets the core skill, but
  its system prompt already says it has no tools and cannot run `bin/check`
  or `bin/ask` (api.py:120-122); the store of API answers is empty
  (replies/README.md), so no stored request key changes with the core hash.
- The kept run: made on 58a562b (6562306's message), units, core and
  machine current (output above); USD 5 in its own flag; 20 turns, USD
  0.72875 in run.json; 0 denials; 4 Bash calls, all by the relative path or
  a `cd` into the task folder; the old folder is removed and
  tests/unit/test_m1_notes.py reads the new task.json.
- The ADR's figures: 9 calls in 6 runs (read-3b.md:239-242); 3 of 6 Bash
  calls of the replaced kept run denied (output above).
- R5: on 5da260d the 17 tests cannot pass (by reading: `cli_folder`,
  `own_rules`, `windows_temp`, the argument `task_dir` and the argument
  `temp` are missing, the line is absent), mostly by AttributeError or
  TypeError; the stronger evidence is the neutralization, re-run above:
  each plant's tests fail when its check is taken away.
- No caller of a changed signature is left behind (grep of src/ and
  tests/ for `command(`, `flag_problems(`, `command_problems(`,
  `required_roots(`, `windows_temp(`).
- Secrecy, apart from R3C-1: no e-mail, token or credential; the kit is kit
  4 of the gate seed, by number; the push scan finds nothing (output). Lint
  and ASCII are clean.

## Findings

### R3C-1: the kept transcript holds the Windows account name

- Where: src/specfirst/harness/kept/R-task-8a00a4d22fc4/transcript.jsonl,
  line 7 (`message.content[0].content` and `tool_use_result.stdout`, 8 times
  each); the command on line 4. Commit 6562306.
- What: the reader ran `cd "<task>" && ls -la`. The tool result lists 8
  entries; on each, the owner column is the Windows account name (it equals
  the last part of the home folder, which the keep writes as `<home>`), and
  the group column is a number derived from the account. `redactions`
  (runs.py:854-874) replaces paths only, so the bare name stayed. The push
  scan looks for a user name in a home-folder path only, and finds nothing
  here (0 findings over the folder and over the three commits, output
  above). It is the only hit in the tracked files at 6562306 (`git grep -w`
  above); the replaced kept run had none.
- Failure scenario: track/read is pushed as it is. The public repository
  then holds the account name in commit 6562306, and the pre-push hook and
  the CI job `pushcheck` both pass. A later commit that masks it does not
  take it out of the history.
- Blocking: yes, on the secrecy condition of the brief (no Windows user name
  in any changed file). It is not a leak of gold in the sense of base rule 2
  (no check of main finds it either); if the base session holds base rule 2
  as the only ground, read it as not blocking, but the fix before the first
  push stands either way.
- Fix: (1) before the first push, keep the same run again with the name
  masked (from its run folder, if it is still there; else make the dry run
  again) and replace commit 6562306 rather than add a commit on top: it is
  on no remote yet. (2) Make the keep hold the line: add the account name
  (the last part of `windows_home()`) to `redactions` as a whole word, to
  `<user>`, or let `keep` refuse a run whose kept text holds it as a word. A
  short or all-digit name needs word boundaries; a plain replace would change
  numbers. (3) Let the push scan look for the local account name as a word
  (it runs on the owner's machine and can read the name from the home path).
  (4) See R3C-3: a listing prints owners, which Read, Glob and Grep do not.

### R3C-2: adapter.py says "nothing else"

- Where: src/specfirst/harness/adapter.py:16-18.
- What: "Bash runs `bin/ask` and `bin/check` by their relative paths, and by
  the absolute path of the run's own task folder ..., nothing else." The
  kept run shows the CLI running `cd "<task>" && ls -la`, which no rule of
  ours allows. 58a562b changed TASK.md and the skill from "any other command
  is refused" to "the run's permission rules allow no other command" for
  this reason, but not this docstring.
- Failure scenario: a reader of the module takes the docstring as a
  guarantee and treats any other Bash command in a transcript as impossible
  (or as a fault of the harness).
- Blocking: no (words).
- Fix: "The allow rules name `bin/ask` and `bin/check` by their relative
  paths and by the absolute path of the run's own task folder, and no other
  command; the CLI may still allow a command by rules of its own (the
  amendment of read-3c to ADR-010)."

### R3C-3: the ADR's sentence on the CLI's own rules

- Where: docs/decisions/ADR-010.md:489-492.
- What: "seen once, a plain `ls` of a folder inside the task folder, chained
  after an allowed tool (read-3c's kept dry run); it reached nothing the
  run's Read, Glob and Grep rules do not already allow." The kept run's
  command is `cd "<task>" && ls -la`: a listing of the task folder itself,
  after a `cd`, not after a tool of ours. The chained form, `bin/check; ls
  standard/catalog/entries`, was the first remake on d09f222, not kept
  (58a562b's message). So it was seen twice, in two shapes. I agree with the
  author's proposed fix. One more point: the listing's output held the file
  owners, the Windows account name (R3C-1), which Read, Glob and Grep do not
  print; "reached nothing ... not already allow" holds for paths, not for
  what the output says.
- Failure scenario: a reader of the ADR looks for the miss after an allowed
  tool only, and misses `cd <folder> && <command>`.
- Blocking: no (words).
- Fix: name both shapes and both runs; say what the output can hold (file
  owners) and that the run's transcript keeps it.

### R3C-4: the ADR, a docstring and the CHANGELOG say more than was tested or than the code does

- Where: docs/decisions/ADR-010.md:481-484, 495-500; adapter.py:127-128;
  CHANGELOG.md:155-159.
- What: four small points.
  (a) "The check of a command line accepts exactly today's rules plus those
  of the run's own task folder": `flag_problems` accepts today's rules with
  all, some or none of the own folder's rules (only a rule outside both
  sets, or a missing rule of ALLOWED_TOOLS, fails). Its docstring says this
  for "none" (a run made before read-3c); the ADR does not.
  (b) "A path in quotes matches no rule and stays denied" (ADR, and the
  `own_rules` docstring): stated as fact. The one quoted call of read-3b was
  denied under rules that had no absolute form, so it says nothing about the
  new rules. Likewise, whether CLI 2.1.327 matches either absolute form at
  all, and how it reads a `\` inside a rule, is untested: the kept run called
  both tools by the relative path only, so the eight rules stood in its argv
  and none was used. The report should name these as untested.
  (c) Known misses by shape that stay denied and are not named: the Git Bash
  form `/c/Users/<user>/...` (what `pwd` prints in the Bash the Windows CLI runs;
  the kept run's `ls -la` output is Git Bash's), and a lower-case drive
  letter. Both fail closed.
  (d) The run's own scratchpad lies inside the denied folder (the kept init
  event's `scratchpad_path` is `<home>\AppData\Local\Temp\claude\...`), so
  the reader is denied its own scratchpad too; read-3b's reader wrote a
  script there once (read-3b.md:274-279). The ADR gives only "holds the
  scratch files of other sessions". The CHANGELOG's "is denied the CLI's own
  scratch folder" is the file tools' deny (ADR-010, decision 4).
- Failure scenario: the report or a later ADR cites "a quoted path stays
  denied" or "the absolute form works" as observed; or a reader of a later
  transcript counts denials in the scratchpad as a fault.
- Blocking: no (words).
- Fix: (a) "accepts today's rules with any of the own folder's rules, and
  refuses any other allow rule"; (b) "expected to match no rule (not tested
  against the CLI)", and the same for the absolute forms; (c) name the two
  shapes; (d) one sentence on the own scratchpad; "the file tools are denied
  on the CLI's own scratch folder" in the CHANGELOG.

### R3C-5: a %TEMP% given in its short (8.3) form

- Where: src/specfirst/harness/runs.py:116-118, 142.
- What: `windows_temp` takes what `cmd.exe /c echo %TEMP%` prints. For some
  accounts (a long name, the built-in Administrator) Windows gives TEMP in
  its short form, such as `C:\Users\<name>~1\AppData\Local\Temp`. The deny
  rule then names `//c/Users/<name>~1/AppData/Local/Temp/claude`, while the
  home, and so the other deny rules, use the long form. A read of the same
  folder by its long path is matched by no rule we wrote, unless the CLI
  turns short names into long ones before it matches (not tested). Not seen
  on this machine: the kept deny list names the folder under `<home>`.
- Failure scenario: on such an account a reader builds
  `<home>/AppData/Local/Temp/claude/...` from the home it sees and reads
  another session's scratch file.
- Blocking: no (not seen; a known miss to name).
- Fix: also deny `home / "AppData/Local/Temp" / "claude"` when it differs
  from `temp / "claude"`, or refuse a %TEMP% that holds `~`; name it in the
  ADR.

### R3C-6: the kept check takes the task folder from the transcript

- Where: src/specfirst/harness/runs.py:1072-1074; adapter.py:213.
- What: the folder of the own rules is the init event's `cwd`, whatever it
  says. In memory, a record whose init names `D:/elsewhere` and whose argv
  holds the rules of `D:/elsewhere` passes (output above). And a `cwd` that
  holds `,()*?` makes `own_rules` raise ValueError out of `flag_problems`,
  so `run check` stops with a traceback instead of a problem line. A run
  made and kept by the harness can do neither (`command` refuses such a
  folder; the keep writes `<task>`), so this is hardening.
- Failure scenario: a keep whose redaction missed the cwd's form (say a
  lower-case drive letter) gives a cwd that is not `<task>`: today it fails
  as "allows what no rule ... names" (it fails closed, with a misleading
  message); a hand-edited record with a matching argv passes.
- Blocking: no.
- Fix: in `kept_problems`, require the folder to be `<task>` ("command: the
  init event names the working directory X, not <task>") and turn a
  ValueError of `own_rules` into a problem line.

### R3C-7: the stub test no longer isolates its plant

- Where: tests/unit/test_harness.py:202-211.
- What: the test builds the argv with no task folder, removes
  `--strict-mcp-config`, and expects the stub to refuse it. The stub now
  builds its own command with the rules of its cwd, so the argv differs from
  it with nothing removed: the stub refuses it unplanted (probe above). The
  test would pass if the plant were taken out.
- Failure scenario: a change that lets the stub accept a command line
  without `--strict-mcp-config` goes unseen, while this test still passes.
- Blocking: no (the stub compares the whole list, so the check itself is
  intact).
- Fix: `monkeypatch.chdir(tmp_path)`, build the argv with
  `task_dir=tmp_path`, and assert first that the stub accepts it with
  nothing removed (accepting makes `out/` in the cwd, hence the chdir).

### R3C-8: the gate's printed lines

- Where: src/specfirst/harness/gate.py:295-298, 348-355.
- What: (a) the line "command: ..." still prints a command line with no
  rule of a task folder (`command` is called without one), while every run's
  command now holds 4 or 8 more rules; the next line prints the own rules of
  a Windows reader. (b) The plants "the rules of another task folder" and
  "... in place of its own" print, in their first problem, rules of the
  mkdtemp scratch folder (`//wsl.localhost/Ubuntu-24.04/tmp/specfirst-read2a-<random>/tasks/task-y/...`),
  so the gate log differs from run to run, as the older bin/ plant line
  already does (docs/reports/fix-2.read-2a.9255205.gate.log:166). Gate logs
  are committed under docs/reports/. No user path is printed.
- Failure scenario: a report quotes the "command:" line as the command line
  of a run of read-3c; two gate logs of the same commit differ in these
  lines.
- Blocking: no.
- Fix: print the command line with the own rules of `<task>` (or add "plus
  the rules of its task folder"); for these plants print a fixed label, or
  the scratch folder as `<scratch>`.

## Verdict (pass 1)

Not signed: R3C-1. The code does what the amendment says: the own rules of
one folder in both Windows forms and the POSIX form, nothing wider accepted,
the scratch folder denied for a Windows reader, the line in TASK.md and the
skill; the plants fail when their checks are taken away; a run made before
read-3c is still held and a wider rule in a kept run is caught. R3C-1 is the
only reason for holding the signature, on the secrecy condition of the brief;
it must be fixed by replacing 6562306 before the first push. R3C-2 to R3C-8
are not blocking.

## Pass 2 (0e5fd01)

Reviewed: track/read at `0e5fd01`, the range `5da260d..0e5fd01`: `d09f222`,
`58a562b`, `0e5fd01`. `0e5fd01` replaces `6562306`, which was never pushed
and which no branch or tag holds any more (output below). The same
fresh-context session as pass 1, 2026-12-16. Not opened: as in pass 1. The
ADR wording for R3C-3 and R3C-4 is judged from the coordinator's
proposals, which are in no file yet.

### What I read

- `git show 0e5fd01` (message and stat); `git diff 6562306 0e5fd01` of
  adapter.py, runs.py, binding.json, tests/unit/test_harness.py and
  tests/unit/test_harness_own_tools.py. In the kept run, only
  transcript.jsonl and binding.json differ.
- runs.py at 0e5fd01: `ACCOUNT`, `ACCOUNT_MIN`, `account_names`,
  `_account_word`, `_mask_accounts`, `_strings`, `_values`,
  `account_problems`, `keep`, `_kept_forms`, `held`.
- tests/unit/test_harness.py:202-220 (the stub test); the four new tests at
  the end of tests/unit/test_harness_own_tools.py; tests/conftest.py (no
  fixture writes into the checkout); pyproject.toml (the pytest options).
- The kept transcript at 0e5fd01, line 7; CHANGELOG.md, ADR-010.md and
  ADR-017.md at 0e5fd01, searched for the masking.

### What I ran (R8)

As in pass 1, with changes for the running `make test`:
- Python and pytest ran with PYTHONDONTWRITEBYTECODE=1 (and `python -B`).
- The in-memory scripts ran with /tmp as their working directory (`... &&
  . scripts/env.sh >/dev/null 2>&1 && cd /tmp && PYTHONDONTWRITEBYTECODE=1
  python -B -`, written `wsl/tmp$` below).
- There was no stub run, and no test outside the single file.

`git status --short` was empty after each step. The owner name and the
group number of a listing are written `<user>` and `<number>` here.

    $ git log --oneline 5da260d..0e5fd01
    0e5fd01 read-3c: read-2a's kept dry run made again; the keep masks the Windows account
    58a562b read-3c: the line of TASK.md and the core skill says what the rules allow
    d09f222 read-3c: the run's own tools by absolute path, the CLI's scratch folder denied, the rule in TASK.md
    $ git diff --stat 6562306 0e5fd01 | cat
     src/specfirst/harness/adapter.py                   |  26 ++++--
     .../harness/kept/R-task-8a00a4d22fc4/binding.json  |   2 +-
     .../kept/R-task-8a00a4d22fc4/transcript.jsonl      |   2 +-
     src/specfirst/harness/runs.py                      | 102 +++++++++++++++++++--
     tests/unit/test_harness.py                         |  13 ++-
     tests/unit/test_harness_own_tools.py               |  43 +++++++++
     6 files changed, 168 insertions(+), 20 deletions(-)
    $ echo "branches containing 6562306:"; git branch -a --contains 6562306; echo "tags:"; git tag --contains 6562306; echo "track/read at: $(git rev-parse --short track/read)"; echo "remote branches containing 0e5fd01:"; git branch -r --contains 0e5fd01; echo end
    branches containing 6562306:
    tags:
    track/read at: 0e5fd01
    remote branches containing 0e5fd01:
    end

The account name, searched in the range, the tree and the kept files (the
name comes from the environment and is never printed):

    $ name=$(basename "$USERPROFILE"); ...git log -p --format= 5da260d..0e5fd01 | grep -c -w -e "$name"; git grep -c -w -e "$name" 0e5fd01 -- . ':!*.parquet'; git log --format=%B 5da260d..0e5fd01 | grep -c -w -e "$name"
    word hits in the patches of 5da260d..0e5fd01: 0
    word hits in the tree at 0e5fd01:
    (end)
    word hits in commit messages: 0
    $ python -B - <<'EOF' ... EOF    (each kept file at 0e5fd01 by git show: the name as a word in pass 1's wider sense, and as a plain substring)
    kept files at 0e5fd01: 12 word hits: 0 substring hits: 0
    line 7 first two listing rows: ['drwxr-xr-x 1 <user> <number>    0 Dec 16 00:10 .', 'drwxr-xr-x 1 <user> <number>    0 Dec 16 00:10 ..']
    line 7 stdout equals content: True
    $ python -B -c "... sha256 of each kept file at 0e5fd01 against binding.json's files ..."
    asks.jsonl True
    run.json True
    task.json True
    transcript.jsonl True
    workspace/out/decisions.jsonl True
    workspace/out/questions.jsonl True
    workspace/out/unmapped.jsonl True

The mask and the kept check, in memory. The script loads the committed kept
run and reads 6562306's transcript with `git show`, run by a child `bash -c
'eval "$(python -m specfirst.paths)" && git show ...'` that runs git and
nothing else (CLAUDE.md, the gotcha on worktrees):

    wsl/tmp$ python -B - <<'EOF' ... EOF
    account names found: 1 | equal to the home folder name: True
    kept run: R-task-8a00a4d22fc4
    account_problems(kept): []
    kept_problems(kept): []
    old transcript read: 72 lines
    the check on the old transcript would name it: True
    old transcript masked again == committed transcript: True

The last line is `binding.kept_form("transcript.jsonl", old, lambda v:
runs._mask_accounts(v, names))` compared with the committed file: the keep
as it now is gives the committed transcript byte for byte.

R5 for the four new tests, each check neutralized in memory by a pytest
plugin (`-k account` picks the four; output filtered as in pass 1):

    wsl/tmp$ python -B - <<'EOF' ... EOF | grep ...
    NEUTRALIZED the keep masks nothing
    FAILED ../mnt/d/trial_work/specfirst-read/tests/unit/test_harness_own_tools.py::test_the_keep_writes_the_windows_account_as_a_word
    FAILED ../mnt/d/trial_work/specfirst-read/tests/unit/test_harness_own_tools.py::test_a_short_account_name_that_stands_as_a_word_is_not_kept
    2 failed, 2 passed, 17 deselected in 4.31s
    NEUTRALIZED the kept check names nothing
    FAILED ../mnt/d/trial_work/specfirst-read/tests/unit/test_harness_own_tools.py::test_the_kept_check_names_a_file_that_holds_the_account
    1 failed, 3 passed, 17 deselected in 2.31s
    NEUTRALIZED the name matched as a plain substring
    FAILED ../mnt/d/trial_work/specfirst-read/tests/unit/test_harness_own_tools.py::test_the_keep_writes_the_windows_account_as_a_word
    FAILED ../mnt/d/trial_work/specfirst-read/tests/unit/test_harness_own_tools.py::test_a_short_account_name_that_stands_as_a_word_is_not_kept
    FAILED ../mnt/d/trial_work/specfirst-read/tests/unit/test_harness_own_tools.py::test_the_kept_check_names_a_file_that_holds_the_account
    3 failed, 1 passed, 17 deselected in 2.87s

The fourth test (no kept run names this machine's account) passes when
`account_problems` gives nothing; its evidence is the probe above (the check
names the old transcript).

    $ powershell.exe -NoProfile -Command "wsl -d Ubuntu-24.04 -u root -- bash -c 'cd /mnt/d/trial_work/specfirst-read && . scripts/env.sh >/dev/null 2>&1 && PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider tests/unit/test_harness_own_tools.py 2>&1 | tail -5'" | tr -d '\r'
    .....................                                                    [100%]
    21 passed in 5.42s
    wsl$ specfirst pushcheck commits 5da260d..0e5fd01; echo exit $?
    pushcheck: 5da260d..0e5fd01: 3 commits, 27 files, 1365 lines scanned; 0 findings
    exit 0
    wsl$ python -m ruff check --no-cache src/specfirst/harness/adapter.py src/specfirst/harness/runs.py tests/unit/test_harness.py tests/unit/test_harness_own_tools.py; echo exit $?
    All checks passed!
    exit 0
    $ python -B -c "... every file of git diff --name-only --diff-filter=AM 5da260d..0e5fd01 at 0e5fd01, any byte > 127 ..."
    13 files; non-ASCII: []
    $ git grep -n -i "account" 0e5fd01 -- CHANGELOG.md docs/decisions/ADR-010.md docs/decisions/ADR-017.md
    0e5fd01:docs/decisions/ADR-010.md:352:   (PowerShell): run `claude`, type `/login`, choose the Claude account

Not run: `specfirst run check` (it builds kit 4 of the gate seed again: a
heavy job), the stub test of test_harness.py (the pass 2 rule). The binding
and output checks of the kept run are covered by the author's `run check`
and by the hashes above. Neither changed file is an output file.

### Pass 1's findings

- R3C-1: fixed. 6562306 is replaced and held by no ref. No commit of the
  range, no tracked file and no kept file holds the name, in any context
  (output above). The keep masks the name as a word after the path
  redaction (runs.py `_kept_forms`). The keep from the old transcript gives
  the committed one byte for byte. `held` names a kept file that holds the
  name, and would have named the old one. The push scan is unchanged; the
  author proposes that change as a follow-up. That part stays open outside
  this package, and is not blocking: the keep and the kept check now hold
  the line on the owner's machine. Two known misses and one risk of the mask
  are R3C-9 and R3C-10.
- R3C-2: fixed (adapter.py:16-20). It names the allow rules, says that
  `--permission-prompts none` denies a command no rule allows, and says
  that the CLI may run one by rules of its own ("seen: `cd` and `ls` inside
  the task folder").
- R3C-3: answered by proposal 4, which names both runs and both shapes. On
  the open choice, I suggest: "...; each listed only names of files that the
  run's Read, Glob and Grep rules already reach; the long listing also
  printed each file's owner, the Windows account, which the keep writes
  `<user>`." The owner is what a listing gives beyond Glob, and R3C-1 came
  from it.
- R3C-4: (a) answered by proposal 1 and the `flag_problems` docstring;
  both now say what the code does. (b) Answered by proposal 2 and the
  `own_rules` docstring, with two notes on proposal 2. "No model call in
  read-3c used an absolute path" is too wide: the kept run's Read calls
  all name `<task>\...` and its Glob names `<task>`; say "no call of
  `bin/ask` or `bin/check`". It also covers the first remake and the probe,
  which lie outside the repository and which I could not check. And "a
  known miss by shape" sits oddly beside "was not tried": "a possible miss
  by shape" says it. (c) Open: the Git Bash form `/c/...` and a lower-case
  drive letter are still unnamed. They fail closed; one clause in proposal
  2 would do. (d) Answered for the ADR by proposal 3. The CHANGELOG's "is
  denied the CLI's own scratch folder" is unchanged: a nit, open.
- R3C-5: open in the code. The author will name it in the report as a
  known miss by shape, which answers the words. Not blocking.
- R3C-6: fixed in part. `flag_problems` turns the ValueError of
  `own_rules` into a problem line and checks on with no own rules
  (adapter.py, the `try` around `own_rules`). The folder still comes from
  the init event without requiring `<task>`. That is open, as hardening,
  and not blocking.
- R3C-7: fixed, by reading (the pass 2 rule kept me from running it). The
  test changes to tmp_path and builds the command for tmp_path. As its
  control it runs the stub on the full command, and then on the plant. The
  stub's `out/` lands in tmp_path. A nit: the control checks only that
  "not the adapter's" is absent; `assert not accepted["is_error"]` would
  also catch any other refusal.
- R3C-8: open, not blocking (unchanged).

### R3C-9: the account name is the home folder's name, and some forms of it are neither masked nor named

- Where: src/specfirst/harness/runs.py, `account_names` and
  `_account_word`.
- What: (a) the name masked is the last part of `%USERPROFILE%`. A listing
  or `whoami` prints the account name, which can differ from the folder:
  a renamed account, or a profile folder such as `name.DOMAIN` or
  `name.000`. Then nothing is masked and nothing is named. (b) By design,
  the name is no word after a letter, digit, `_`, `.` or `-`, nor before a
  letter, digit, `_` or `-`. So `x-<name>`, `<name>-y` and `<name>_y` are
  neither masked by the keep nor named by the check: the test keeps
  `task-40213` and `40213-a` as they are. That spares hex IDs and slugs (the
  slugs under the home are already `<home-slug>`), but such a form passes
  the keep, the kept check and the push scan alike. (c) Off WSL nothing is
  known, and both are empty; the docstrings say so. Not seen here: 0 hits in
  any context, even as a substring.
- Failure scenario: on an account whose profile folder is `name.DOMAIN`,
  a kept run's `ls -l` prints `name`. The keep masks nothing, `run check`
  passes, and the name is committed.
- Blocking: no (not seen; a known miss to name).
- Fix: also take `%USERNAME%` (by `cmd.exe /c echo %USERNAME%`, as
  `_windows_folder` does) and mask both when they differ. Name (a) and (b)
  in the docstring of `account_names` and in the report.

### R3C-10: the mask also rewrites the reader's outputs, without a trace

- Where: runs.py `keep` and `_kept_forms` (every kept file, the workspace
  included); `held` (`binding.output_problems`).
- What: the mask applies to every string of every kept file. That includes
  workspace/out/decisions.jsonl and the Write and Edit inputs in the
  transcript, so a decision record that holds the name as a word is kept
  with `<user>` in its place. The output check writes the outputs again
  from the masked transcript and compares them with the masked workspace.
  The two agree, so nothing reports the change. With an all-digit name, a
  number inside a string counts (in a quote, say). With a name that is a
  common word, any use of that word counts. Not seen here: the name occurs
  in no kept file, and the masked transcript differs from the old one in
  line 7 only.
- Failure scenario: on an account named like a word that a quote or a
  statement uses, the kept decisions differ from what the reader wrote. The
  kept run's score is then that of an edited output, with no line that says
  so.
- Blocking: no (not seen).
- Fix: in workspace/ and in a tool input that writes out/, refuse rather
  than mask (as for a short name). Or have `keep` print how many strings it
  masked in each file, so the author sees it.

### R3C-11: the CHANGELOG and the ADRs do not name the masking or the new check

- Where: CHANGELOG.md:155-159; docs/decisions/ADR-010.md, the read-3c
  amendment; ADR-017 (what a kept run holds). The `git grep` above finds no
  mention.
- What: `keep` now writes the account `<user>`. It refuses a run whose
  short name stands as a word. `held`, and so `specfirst run check` and the
  gate's check "arm R", report a new problem ("kept: <file> names the
  Windows account ..."). Only the docstrings of runs.py say so.
- Failure scenario: a reader of the CHANGELOG or of the ADR does not learn
  why `run check` failed on a kept run, or why a kept transcript says
  `<user>`.
- Blocking: no (words).
- Fix: add to the CHANGELOG line, for example: "a kept run writes the
  Windows account name `<user>` where it stands as a word, and `specfirst
  run check` names a kept file that holds it". Put one sentence in the
  amendment beside the remade kept run, with the known misses of R3C-9.

### Checked and found right (pass 2)

- The mask (runs.py): it runs after the path redaction, on every string,
  keys included. JSON numbers are left alone. A name shorter than 3 that
  stands as a word raises RunError; one that does not stand as a word is
  kept (the test with "a tab and a cab").
- `account_problems` reads every kept file: JSON lines parsed, other text
  as is. The same word pattern as the mask.
- The kept run: transcript line 7 masked in `content` and in
  `tool_use_result.stdout`. run.json, task.json, asks and workspace are
  unchanged, so cost, budget and values are as in pass 1. Every kept file
  matches its hash in binding.json.
- Docstrings: adapter.py:16-20, `own_rules` and `flag_problems` say what the
  code does. `keep`, `_kept_forms` and `held` name the masking and the
  check.
- R5: each new check, neutralized, fails its test (output above). The 21
  tests of the file pass. The push scan, ruff and ASCII are clean.

## Verdict (pass 2)

Signed. R3C-1, the only blocking finding of pass 1, is fixed: no commit,
tracked file or kept file of the range holds the account name, and the keep
and the kept check now hold that line on the owner's machine. Still open,
none blocking:
- R3C-4 (c) and the CHANGELOG nit of (d).
- R3C-5 in the code; the report names it.
- The `<task>` part of R3C-6.
- R3C-8.
- New in pass 2: R3C-9, R3C-10, R3C-11.
- The change to the push scan, which the author proposes to the base
  session as a follow-up.

## The merge c837d6c (track/read <- origin/main 00e3bb2)

Fresh-context review under rule R7. Read only: git show, diff, log, merge-base,
grep, ls-tree in the checkout; one Python script (python -B) in the scratch
folder that reads blobs through `git show` and imports nothing from the
checkout; `ast.parse` of merged files piped from `git show`. No pytest, no
gate, no WSL. Paths under the Windows user folder are written `<user>`.

- Merge: c837d6c, parents 1255b18 (track/read, read-3c) and 00e3bb2 (main:
  9354d14 fix-1, then catalog-4d1).
- Base: `git merge-base 1255b18 00e3bb2` = 5da260d.

### 1. Does the merge keep both sides whole, in a sensible order?

#### Textual: the merge is the union of both sides

For each file both sides changed, the changed lines of one side (diff -U0
from the base, line numbers stripped) were compared with the change the merge
makes to the other parent:

```
$ cd /d/trial_work/specfirst-read && for f in <runs.py task.py gate.py test_harness.py CHANGELOG.md>; do
    git diff -U0 5da260d 00e3bb2 -- $f | grep '^[+-]' ... > a; git diff -U0 1255b18 c837d6c -- $f ... > b
    git diff -U0 5da260d 1255b18 -- $f ... > c; git diff -U0 00e3bb2 c837d6c -- $f ... > d
    cmp a b; cmp c d; done
src/specfirst/harness/runs.py main-side same: yes  read-side same: yes
src/specfirst/harness/task.py main-side same: yes  read-side same: yes
src/specfirst/harness/gate.py main-side same: yes  read-side same: yes
tests/unit/test_harness.py main-side same: yes  read-side same: yes
CHANGELOG.md main-side same: yes  read-side same: yes
```

Files only one side changed equal that side in the merge (blob IDs compared);
the one exception is docs/reports/read-3c.md, the intended lesson renumbering.
The combined diff agrees:

```
$ git show --cc c837d6c | grep '^diff --cc'
diff --cc docs/lessons.md
diff --cc docs/reports/read-3c.md
```

No duplicate top-level names in the merged runs.py, task.py, gate.py,
test_harness.py (grep of `def`/`class`/constants, `uniq -d`: empty); imports of
both sides present in runs.py (`import re` from read-3c, `dataclass, field`
used by main's `KitReads`). The merged runs.py, task.py, gate.py,
test_harness.py and test_harness_own_tools.py parse (`ast.parse`).

#### By function

- `runs._made` (src/specfirst/harness/runs.py:603-765). Order at the merge:
  seed check; fix-1's `kit_problems` and refusal (:614), before the catalog,
  the cap, the task build, the run folder and started.json, so nothing is
  written or spent; then under the trace: `tasks.build` (fix-1 staging),
  `protected_roots` and read-3c's `required_roots(..., windows_home(),
  windows_temp())` (:631); out of the trace, fix-1's `held =
  task_held(task, tools_before)` (:663) right before the branch that starts
  the reader; the `elif held:` refusal comes before `elif arm == "R":` and
  before started.json (:679); `adapter.run(reader, task.folder, ...)` (:683),
  in which read-3c builds the command with the task folder
  (adapter.py:278, :176); `folder_problems = held + tasks.problems(...)`
  (:708); `provenance` "fresh" only `and not held`. Both sides whole, sensible.
- Values shared between the two sides: the folder `task_held` checks, the
  folder the reader's command names (`adapter.command(..., task_dir)` ->
  `own_rules(cli_folder(task.folder, windows))`), the cwd of the reader
  (adapter.run) and the folder `command_problems` of the record checks
  (`cli_folder(tools_dir.parent)` with `tools_dir = task.folder / bin`) are
  all `task.folder`, which `tasks.build` returns as `tasks_dir / ident`
  after `_place` (task.py:595) both when it renames the staging folder in and
  when it keeps an identical folder already there. The stub rebuilds the
  command from its own cwd (stub.py: `task = Path.cwd()`), and `cli_folder`
  resolves the Linux path, so a stub run through runs.run (fix-1's new tests
  at test_harness.py:1591-1705 use `_model_reader`, the stub) sees the same
  rules. The staging folder `.building-*/task` never reaches the command,
  the record or the manifest (relative paths). read-3c's `%TEMP%` argument
  is read only by `protected_roots`/`required_roots`/`command_problems`;
  no fix-1 step reads it.
- On a refusal by `held`, the record's `command_problems` is run on the
  empty argv of `_no_reader`; it is non-empty with read-3c's
  `flag_problems` as with the base's (different words), and `no_score`
  names `task_folder` first in both, so fix-1's test assertion
  (`no_score(...).startswith("task_folder")`) is unaffected.
- `task.build` (task.py:523-597): fix-1's staging build, unchanged by
  read-3c. `task.render` (task.py:614-): fix-1/catalog-4d1's
  `v1 = recordsmod.split(catalog.record_schema)` (:619) and read-3c's line
  for issue #70 (:640-642), both present. `split` is unchanged since the
  base (`SPLIT = (V1, V2)`), so for catalog@3 (record `decision-record.v1`,
  standard/versions.yaml) and for catalog@1/@2 the text is what it was.
- harness/gate.py: main's one line in `oracle_problems` (:247) and read-3c's
  changes in `adapter_check` (:279-358, `allowing` :309, `required_roots`
  with a made-up %TEMP% :316, the four new plants) are disjoint and both
  present.
- tests/unit/test_harness.py: read-3c's change of
  `test_the_stub_refuses_a_command_line_that_is_not_the_adapters` (:202-)
  and main's 221 appended lines (fix-1's tests) are both present. Main's new
  tests do not call `required_roots`/`protected_roots` with a Windows reader,
  nor `adapter.command` directly (grep of main's added lines for
  `windows|home|temp|required_roots|flag_problems|keep(|held(`: none in
  test_harness.py).

### 2. read-2a's kept dry run (src/specfirst/harness/kept/R-task-8a00a4d22fc4)

#### Settled by reading

- Checkout side of the task. A script reads the kept task.json manifest and
  compares every file the checkout gives the task (`standard/...` with
  `standard/catalog/` read as `standard/catalog@3/`, `knowledge/<x>/SKILL.md`
  as `skills/<x>/SKILL.md`) with the blob at a revision:

  ```
  $ cd /d/trial_work/specfirst-read && cd C:/Users/<user>/AppData/Local/Temp/claude/s/550421383924/scratchpad \
      && python -B cmp_manifest.py D:/trial_work/specfirst-read c837d6c && python -B cmp_manifest.py ... 0e5fd01
  rev c837d6c: manifest 96 files; checkout-side files checked 53; differ []; missing []
  rev 0e5fd01: manifest 96 files; checkout-side files checked 53; differ []; missing []
  ```
- TASK.md. Between 0e5fd01 and c837d6c the only change inside `render` is
  the `split` line (`git diff 0e5fd01 c837d6c -- src/specfirst/harness/task.py`:
  hunks at the imports, the staging constants, RECORD_SCHEMAS,
  `manifest_problems`, `build_lock`/`_files_of`/`_place`, `build`, and the
  one `v1 =` line), equivalent for catalog@3 (above). `record_schema_path`
  still gives `decision-record.v1.schema.json` for catalog@3; RECORD_SCHEMAS
  only widens what a task folder may hold. So the merged render gives the
  TASK.md that 0e5fd01 gave, whose hash the kept manifest holds
  (`"TASK.md": "6f72affd..."`), assuming the same units and keys, which come
  from catalog@3 and the kit.
- Kit side. Main's generator changes (gen/gold.py, present.py,
  reference.py, separate.py, kitdesign.py) act from catalog@4 or by the
  design's catalog version; `versions.DEFAULT_CATALOG` is `catalog@3` on both
  sides; kit 4 names catalog version 3 (binding.json). Main's own gate logs
  show kit 4 still builds the base's task under main's code:
  `fix-1.read-2a.gate.log` at c1e09c4 (fix-1 staging build) and
  `catalog-4d.read-2a.0e1fbea.gate.log` at 0e1fbea (catalog-4d1 generator):
  "task task-806d044b5d5a: 96 files ... built twice in two folders: the same
  files", the task ID of the base; and `git diff 0e1fbea 00e3bb2 -- src/specfirst/gen
  src/specfirst/harness src/specfirst/compile src/specfirst/machine skills
  standard` is one docstring of gen/gold.py. read-3c's gate at 0e5fd01 gives
  `task-8a00a4d22fc4` (read-3c.read-2a.gate.log:146), the base task plus
  read-3c's TASK.md line and core skill. The `kit` section of the remade
  binding.json is byte-identical to that of main's kept run
  R-task-6cf99148646a (diff of the two binding.json files: only `core`,
  `files`, `machine`, `task.manifest_sha256` differ), and main's run held "the
  same on every bound part" at 0e1fbea. So the merge should build
  task-8a00a4d22fc4 from kit 4, with the bound kit parts unchanged.
- `core`/`machine`: main changed src/specfirst/compile and
  src/specfirst/machine, so the `machine` hash at the merge differs from the
  record's (0289359a...). binding.problems holds binding.json's hashes equal
  to the record only (binding.py:354-356); `units.currency_lines` in
  gate2b.kept only prints. A "not current" machine line is expected, and is
  no failure.
- Keep and kept check. `git diff 0e5fd01 c837d6c -- src/specfirst/harness/`
  touches runs.py only at kit_reads/kit_problems (new), kit_canaries,
  task_held (new) and _made; plus gate.py (:247), oracle.py, outputs.py,
  task.py. `keep`, `redactions`, `_kept_forms`, `_mask_accounts`,
  `account_names`, `account_problems`, `held` (incl. :1132), `kept_problems`
  and adapter.py, binding.py, canary.py are unchanged since 0e5fd01.
  What `held` calls that main changed is equivalent for catalog@3:
  `kit_canaries` (allowed texts in the same order: texts, design features,
  answers, NO_ANSWER/UNKNOWN, reader views, answer forms, control texts
  sorted as before, `CONTROL_READS` = sorted(reads)); `outputs.decision_problems`
  (`machine` = MACHINE_FIELDS_V1 for V1, as before); `oracle.ask`'s CITE for V1.

#### Only a run settles

That kit 4 written now has the bytes it had (the generator runs the
engines), so that the task ID is task-8a00a4d22fc4 on every bound part; the
replay of out/ from the transcript, the canary scan of the kit written now,
the account check on the gate machine, and the score (report only) under
main's scorer. The gate read-2a on the clean clone of c837d6c ("task", "arm R,
kept dry run") and read-2b ("kept dry run") settle these.

### 3. Cross-side readers and callers

- `kit_canaries` (main's refactor) is called by `held` for the kept run;
  equivalent (above). `task_held` reads `write_tools`/`tool_hashes`/TOOLS,
  which read-3c did not change. The adapter's command and `task_held` name
  the same folder (above).
- CHANGELOG.md, Unreleased: fix-1's entry under "Added" (:98) as on main,
  read-3c's under "Fixed" (:164) as on track/read; no heading doubled, no
  entry lost; no ADR added on either side, so "Decision records" needs nothing.
- docs/lessons.md: rows 235-243 consecutive; main's 240-241 as on main;
  242-243 carry read-3c's rows unchanged apart from the number (diff of the
  rows without the number: identical). docs/reports/read-3c.md:73 cites 242
  and 243; no other file of read-3c cites 240/241 (git grep over docs/,
  CHANGELOG.md, src, tests).
- No code or test names a kit-4 task ID (git grep for 806d044b5d5a,
  6cf99148646a, 8a00a4d22fc4 outside the kept folder: none). Main's
  test_records_v2_readers.py renders a catalog@4 TASK.md and asserts
  `'"class"' not in text`; read-3c's line holds no `"class"`.

### Findings

No finding of the merge. One note, not brought by the merge:

- N1 (not blocking; read-3c's, unchanged by the merge). Where:
  src/specfirst/harness/adapter.py:176 called from runs.py:683, after
  started.json is written at runs.py:679. What: `own_rules` raises
  ValueError for a task folder that holds one of `,()*?`; it is raised
  inside `adapter.run`, after started.json, and `run`/`_made` do not catch
  it. Scenario: a tasks folder whose path holds `(`, for example a Windows
  folder with "(x86)", run with a model reader under a cap: the run stops
  with ValueError, nothing spent, and started.json makes the cap count it
  at its budget. fix-1 (issue #61) set the rule that a refusal known before
  the run comes before anything is written. Fix: in `_made`, before
  started.json (with the other refusals before the reader), call
  `adapter.own_rules(adapter.cli_folder(task.folder, windows), windows)` for
  arm R and refuse through `_no_reader` or RunError. Not needed for this
  merge.

## Verdict (merge)

Signed. The merge is the exact union of read-3c and main in every file both
changed, with conflict resolution only in docs/lessons.md (rows 242-243) and
docs/reports/read-3c.md (the citations); fix-1's kit refusal precedes
everything written, task_held runs right before the reader on the same
folder the reader's command names, and the kept run's task and keep/check
code are, by reading, what 0e5fd01 made and checked. What a run settles
(kit 4's bytes, the kept check on the gate machine) rests with the gates
read-2a and read-2b now running on the clean clone of c837d6c.
