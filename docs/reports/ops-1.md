# ops-1: resource gates in code, a scan of what a push sends, a bounded end of the clean-clone script

Track base, work package ops-1, to 2026-12-07. Branch `track/ops`, which
starts from `main` `ba9e1bb`. Decisions: docs/decisions/ADR-034.md.

Three changes were asked for:

- issue #54: resource gates in code (a floor of disk and memory before a
  heavy job, the heavy-job lock, resume points);
- issue #49: a check before a push over only the commits the push sends;
- review finding N1 of clone-cleanup: the trap of
  `scripts/clean_clone_gate.sh` waited for `tee` without a time limit.

No model was called and nothing was spent. PLAN.md, `standard/schemas/` and
the frozen versions are not changed.

## What was built

| Part | Where |
| --- | --- |
| Floors and the heavy lock | `src/specfirst/resources.py`; called by `specfirst gate`, `specfirst build` (`cli._heavy`), `cdisccore.validate`, `scripts/clean_clone_gate.sh`; two lines in `specfirst doctor` |
| Resume points | `gates.Context.progress`, `run_gate`: `build/gates/<wp>/progress.jsonl` |
| The end of the clean-clone script | `scripts/clean_clone_gate.sh`: `SPECFIRST_TEE_WAIT`, the lock on a descriptor of its own that no step inherits |
| The scan | `src/specfirst/pushcheck.py`, `specfirst pushcheck hook, commits, tree, files, folder, ci`; `scripts/pushcheck-allow.txt` |
| The hook | `scripts/hooks/pre-push`; `make hooks` |
| CI | the job `pushcheck` in .github/workflows/ci.yml, beside the job `checks` |
| The gate | `ops-1` in `gates.GATES`: environment, lint, unit tests, resources, planted defects, hook, pushed tree, ASCII |
| Tests | tests/unit/test_resources.py, test_gate_progress.py, test_clean_clone.py, test_pushcheck.py, test_ops_gate.py: 126 tests |
| Scripts of this report | docs/reports/ops-1.planted.sh, ops-1.hook.sh, ops-1.n1.sh |

## The acceptance points

Each point has a test that plants the defect and holds the check to catch
it. The gate's check "planted defects" fails when one of these tests is
missing from the test report, fails or is skipped
(`gates.OPS_ACCEPTANCE`, `gates.ops_problems`).

| Point | Test (tests/unit/) | What is planted |
| --- | --- | --- |
| #54: with a planted small `statvfs` result the job refuses before any work | `test_resources.py::test_a_planted_small_statvfs_refuses_the_job`, `::test_a_refused_job_does_no_work`, `test_clean_clone.py::test_under_the_floor_nothing_is_cloned` | 5.1 GB free against a floor of 8 GB (the issue's example, and its line: "refused: clean-clone: 5.1 GB free on the build path, 8 GB needed"); a floor of 99999 GB for the script, which then exits 75 with no clone made |
| #54: two heavy jobs at once: the second waits, then runs | `test_resources.py::test_of_two_heavy_jobs_the_second_waits_then_runs` (in code and by `flock` by hand, each way round), `test_clean_clone.py::test_a_second_job_waits_for_the_lock_then_runs` | a first job that holds the lock until the test lets it go; the order of the two is read from a file both write |
| #54: the lock is freed when its holder is killed | `test_resources.py::test_the_lock_is_freed_when_its_holder_is_killed` | SIGKILL to the holder; the note it left beside the lock is then not believed |
| #54: `progress.jsonl` names the last check that ran | `test_gate_progress.py::test_a_run_that_is_killed_names_the_check_it_stopped_in` | a gate of three checks killed inside its second |
| #49: a planted host path in a new commit fails the hook | `test_pushcheck.py::test_a_planted_host_path_in_a_new_commit_is_found`, `::test_the_hook_stops_a_push_with_a_planted_path_and_lets_a_clean_one_through` (a real `git push` with the hook) | a home folder with a name in a new commit |
| #49: the same path already on `origin/main` does not fail after a rebase | `::test_the_same_path_already_on_the_remote_does_not_fail_after_a_rebase`, `::test_a_merge_of_main_is_not_held_to_what_main_published` | the path is pushed to the remote's main first; the branch is then rebased on it, or merges it |
| #49: a new branch with no remote tip scans only its own commits | `::test_a_new_branch_with_no_remote_tip_scans_only_its_own_commits` | a remote main that holds the path; a new branch with one clean commit |
| #49: the CI job fails on the planted path when the hook was skipped | `::test_ci_fails_on_the_planted_path_when_the_hook_was_skipped` | a push made with `--no-verify`, then the command of the CI job on the event file of that push |
| N1: a process left behind keeps neither the script nor the lock | `test_clean_clone.py::test_a_process_left_behind_keeps_neither_the_script_nor_the_lock` (in code and by hand) | an install step that leaves `sleep 30` behind; the output of the script read through a pipe |

## 1. The planted defects, on the code itself

`docs/reports/ops-1.planted.sh` clones the HEAD of the checkout into a
folder under /tmp, breaks one thing at a time there, and runs the tests
that must then fail. Run under WSL at commit `10b20ad`, the code of
record, under the heavy lock:

```
$ flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash docs/reports/ops-1.planted.sh
clone at 10b20ad; python: Python 3.12.3

== nothing planted: tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py
126 passed in 17.24s

== planted: a job under its floor is not refused (issue #54)
4 failed in 3.00s
caught

== planted: the heavy lock is reported as taken and never taken (issue #54)
4 failed in 22.40s
caught

== planted: no line when a check starts (issue #54)
1 failed in 0.62s
caught

== planted: the scan reads every commit of the branch, not only what the push sends (issue #49)
3 failed in 0.44s
caught

== planted: a push to an address is bounded by no remote-tracking ref (review finding F8)
1 failed in 0.18s
caught

== planted: a home folder with a name is no finding (issue #49)
2 failed in 0.73s
caught

== planted: the user folder is found in one spelling of its case only (review finding F1)
5 failed, 10 passed in 0.15s
caught

== planted: the tests keep the git variables of their caller (lesson 98)
1 failed in 0.81s
caught

== planted: the hook lets every push through (issue #49)
1 failed in 0.22s
caught

== planted: the CI job reads no commits of a push (issue #49)
1 failed in 0.15s
caught

== planted: the log writer is not ended after the wait (review finding N1)
2 failed in 60.62s (0:01:00)
caught

== planted: a step keeps the descriptor of the lock (review finding N1, the lock)
1 failed, 1 passed in 2.63s
caught

planted defects not caught: 0
```

The point "the lock is freed when its holder is killed" has no planted
defect of the code: the kernel frees a `flock` lock when the last
descriptor of its holder closes, and the test observes that. Three of the
planted defects were added after pass 1 of the review: those of findings
F8 and F1 and of lesson 98 (section 5).

## 2. This machine against the floors

The floors must not stop the gates on the machine as it is. Read on
2026-12-07 in the worktree of this branch (the first command went through
`grep`, the rest are as typed):

```
$ specfirst doctor | grep -E "^(resources|doctor|FAIL)"
resources  957.1 GB free on the build path; 1005.5 GB free on the temporary folder; 500.8 GB free on the host drive C: of the WSL disk (registry); 15.6 GB of memory available
resources  heavy lock /run/lock/specfirst-heavy.lock: held by pid 8816 (flock), wrapped by hand
doctor: ok
exit 0

$ python -m specfirst.resources report
1005.5 GB free on the temporary folder; 500.8 GB free on the host drive C: of the WSL disk (registry); 15.6 GB of memory available
heavy lock /run/lock/specfirst-heavy.lock: held by pid 8816 (flock), wrapped by hand

$ python -m specfirst.resources require clean-clone --path "the build path=build"
resources: 957.1 GB free on the build path, floor 8 GB
resources: 15.6 GB of memory available, floor 2 GB
exit 0
$ python -m specfirst.resources require gate --path "the build path=build"
resources: 957.1 GB free on the build path, floor 2 GB
resources: 15.6 GB of memory available, floor 1 GB
exit 0
$ python -m specfirst.resources require build --path "the build path=build"
resources: 957.1 GB free on the build path, floor 2 GB
resources: 15.6 GB of memory available, floor 1 GB
exit 0
$ python -m specfirst.resources require core --path "the build path=build"
resources: 957.1 GB free on the build path, floor 0.5 GB
resources: 15.6 GB of memory available, floor 2 GB
exit 0

$ SPECFIRST_FLOORS="clean-clone.disk=99999" python -m specfirst.resources require clean-clone --path "the build path=build"
refused: clean-clone: 957.1 GB free on the build path, 99999 GB needed (from SPECFIRST_FLOORS)
exit 75

$ grep -E "MemTotal|MemFree|MemAvailable" /proc/meminfo; df -B1000000000 --output=avail,target / /mnt/c /mnt/d; nproc; uname -r
MemTotal:       16238712 kB
MemFree:        14326468 kB
MemAvailable:   15253224 kB
Avail Mounted on
 1006 /
  501 /mnt/c
  958 /mnt/d
32
6.6.87.2-microsoft-standard-WSL2
```

`df` rounds up to whole GB. The build path of the worktree is on drive D;
the temporary folder is in WSL's virtual disk, whose file is on drive C,
which the report line names with how it was found. Every job is above its
floor: clean-clone 8 GB disk and 2 GB memory, gate and build 2 GB and 1 GB,
core 0.5 GB and 2 GB for each worker. The heavy lock was held by another
session's job at the time; `doctor` names the holder and does not fail.

## 3. Finding N1, before and after

`docs/reports/ops-1.n1.sh` runs the script of main and the script of this
branch on a stand-in repository whose install step leaves `sleep 30`
behind. The output is read through a pipe, as a caller reads it:

```
$ bash docs/reports/ops-1.n1.sh
== the script of ba9e1bb
copied: the clone's build/gates/demo/ to build/gates/demo/clone/ here
clone deleted: <scratch>/clones/specfirst-clean-eevEx5
old script: exit 0; 30.1 s until the reader of its output saw the end
the process left behind has ended
the lock is free
(no line about the log writer in the log)

== the script of this checkout (f10dfaa)
copied: the clone's build/gates/demo/ to build/gates/demo/clone/ here
clone deleted: <scratch>/clones/specfirst-clean-qAgGai
new script: exit 0; 11.3 s until the reader of its output saw the end
the process left behind still runs
the lock is free
log writer stopped after 10 s: a process that a step left behind keeps the output open
```

Before, the reader waited the 30 s of the process left behind. Now it
waits the 10 s of `SPECFIRST_TEE_WAIT`, the log says why, and the process
left behind neither holds the lock nor is ended by the script.

## 4. The hook under the git that runs it

`docs/reports/ops-1.hook.sh` makes a clone of the branch with a bare remote
of its own under a temporary folder, and pushes from it. `core.hooksPath` is
set in that clone only; the first line of each run shows that the shared
repository has none.

Under Linux git, in WSL:

```
$ bash docs/reports/ops-1.hook.sh
git: git version 2.43.0, Linux; clone at f10dfaa on track/ops
core.hooksPath in the repository of this file: (not set)

== 0. make hooks without an environment fails and sets nothing
. scripts/env.sh && git_of_the_checkout="$(python -m specfirst.paths)" && eval "$git_of_the_checkout" \
  && git config core.hooksPath scripts/hooks \
  && echo "core.hooksPath = $(git config --get core.hooksPath): git push runs scripts/hooks/pre-push"
/bin/bash: line 1: python: command not found
make: *** [Makefile:23: hooks] Error 127
exit 2; core.hooksPath: (not set)

== 1. no environment for this checkout: the push is stopped
pre-push: no specfirst environment for this checkout (run make install): the push is stopped
pre-push: git push --no-verify skips this hook; CI runs the same scan
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip f10dfaa, local tip a7542c0

== 2. make hooks
. scripts/env.sh && git_of_the_checkout="$(python -m specfirst.paths)" && eval "$git_of_the_checkout" \
  && git config core.hooksPath scripts/hooks \
  && echo "core.hooksPath = $(git config --get core.hooksPath): git push runs scripts/hooks/pre-push"
core.hooksPath = scripts/hooks: git push runs scripts/hooks/pre-push
exit 0

== 3. a clean commit goes out
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 0 findings
To <scratch>/remote.git
   f10dfaa..a7542c0  track/ops -> track/ops
exit 0; remote tip a7542c0, local tip a7542c0

== 4. a commit with a planted home folder is stopped
e2e65474791a hook-demo.md:1: host path: a name of 5 characters under /home/
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 1 finding
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip a7542c0, local tip e2e6547

== 5. the path taken out in a later commit: the earlier commit is still stopped
e2e65474791a hook-demo.md:1: host path: a name of 5 characters under /home/
pushcheck: push to origin: 2 commits, 2 files, 2 lines scanned; 1 finding
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip a7542c0, local tip 3b3742f

== 6. a new branch with no remote tip: only its own commit is scanned
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 0 findings
To <scratch>/remote.git
 * [new branch]      track/demo-new -> track/demo-new
exit 0; remote tip 06de2fb, local tip 06de2fb

== 7. a commit with a planted token is stopped, and the token is not printed
8d3f43ae4d92 hook-demo-3.md:1: token: GitHub token, 40 characters
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 1 finding
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip none, local tip 8d3f43a

== 8. --no-verify skips the hook: the planted path of step 4 goes out (CI is then the check)
exit 0; remote tip 3b3742f, local tip 3b3742f
```

Under Windows git, from Git Bash. This is how every push from this machine
runs: the hook starts the scan in WSL.

```
$ bash docs/reports/ops-1.hook.sh
git: git version 2.49.0.windows.1, MINGW64_NT; clone at f10dfaa on track/ops
core.hooksPath in the repository of this file: (not set)

== 1. no environment for this checkout: the push is stopped
pre-push: no specfirst environment for this checkout (run make install): the push is stopped
pre-push: git push --no-verify skips this hook; CI runs the same scan
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip f10dfaa, local tip 2a9859a

== 2. core.hooksPath set as make hooks sets it (Git Bash has no make)
core.hooksPath = scripts/hooks

== 3. a clean commit goes out
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 0 findings
To <scratch>/remote.git
   f10dfaa..2a9859a  track/ops -> track/ops
exit 0; remote tip 2a9859a, local tip 2a9859a

== 4. a commit with a planted home folder is stopped
48ebfeb664d0 hook-demo.md:1: host path: a name of 5 characters under /home/
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 1 finding
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip 2a9859a, local tip 48ebfeb

== 5. the path taken out in a later commit: the earlier commit is still stopped
48ebfeb664d0 hook-demo.md:1: host path: a name of 5 characters under /home/
pushcheck: push to origin: 2 commits, 2 files, 2 lines scanned; 1 finding
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip 2a9859a, local tip fdedfd2

== 6. a new branch with no remote tip: only its own commit is scanned
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 0 findings
To <scratch>/remote.git
 * [new branch]      track/demo-new -> track/demo-new
exit 0; remote tip 218f6c7, local tip 218f6c7

== 7. a commit with a planted token is stopped, and the token is not printed
09c86a653619 hook-demo-3.md:1: token: GitHub token, 40 characters
pushcheck: push to origin: 1 commit, 1 files, 1 lines scanned; 1 finding
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
error: failed to push some refs to '<scratch>/remote.git'
exit 1; remote tip none, local tip 09c86a6

== 8. --no-verify skips the hook: the planted path of step 4 goes out (CI is then the check)
exit 0; remote tip fdedfd2, local tip fdedfd2
```

## 5. What these runs found in the change itself

Four defects were found by the runs above before anything was pushed. Each
is fixed, and each has a test or a script that now catches it (lessons 93
to 96):

1. **The name of the remote was lost under Windows git.** The first run
   under Windows git (the hook at commit `550c7a3`, since made again)
   printed, for the clean push:

   ```
   pushcheck: push to : 1 commit, 1 files, 1 lines scanned; 0 findings
   ```

   wsl.exe hands its command line to a shell, which read the `$@` of the
   hook's inline script a second time. With an empty name the scan ran
   `git rev-list ... --remotes=`, which leaves out the commits of every
   remote. Now the hook runs itself again in WSL with a command line that
   holds no `$` and no quote, the name travels in the environment, and an
   empty name is exit 2.
2. **The scan failed on its own files.** The hook, run by hand on the
   commits of this branch as git would run it, said:

   ```
   550c7a3709b9 src/specfirst/pushcheck.py:112: UNC path: a share on <a host of 4 characters>
   550c7a3709b9 tests/unit/test_pushcheck.py:169: e-mail address: <1 character>@b.example
   550c7a3709b9 tests/unit/test_pushcheck.py:171: e-mail address: <1 character>@b.example
   note: 550c7a3709b9 changes scripts/pushcheck-allow.txt: read what it allows
   pushcheck: push to origin: 3 commits, 24 files, 3278 lines scanned; 3 findings
   ```

   An example in a comment and an example address in a test. A later
   commit does not clear an earlier one, so the three unpushed commits of
   the scan were made again as one (`859570a`, the same tree). The same
   run now:

   ```
   note: 859570afcc4f changes scripts/pushcheck-allow.txt: read what it allows
   pushcheck: push to origin: 4 commits, 28 files, 3532 lines scanned; 0 findings
   ```
3. **The output of the scan was itself a finding.** A host path was
   printed as the folder followed by a placeholder, and a report that
   quoted it would have been stopped. The name now comes first;
   `test_what_the_scan_prints_passes_the_scan` failed on the old wording.
4. **`make hooks` went on without an environment.** In the first run in a
   clone, `eval` of an empty text succeeded after "python: command not
   found". Step 0 of the run under Linux git above shows it failing now.

And a fifth, in N1 itself: bounding the wait was not enough, because the
caller's pipe is held by `tee`, which the process left behind keeps alive.
The script now ends its log writer after the wait (lesson 95).

Pass 1 of the review (docs/reports/ops-1.review.md) found more. Each was
fixed in `b13f0ca` or `10b20ad`, with a test that fails on the code before
the fix:

- **F2, and an incident.** The reviewer ran the unit tests under WSL in a
  shell where `eval "$(python -m specfirst.paths)"` had exported GIT_DIR
  and GIT_WORK_TREE, as my brief to it had suggested. A test's `git init`
  then went to the shared repository and set `core.worktree` there. Windows
  git failed in the shared checkout and, by the base session's account, in
  the worktrees, until the base session took the line out three minutes
  later (lesson 98). Now tests/conftest.py removes the git location
  variables for every test, and the scripts of this change unset them.
  `test_ops_gate.py::test_a_test_run_never_writes_into_the_repository_that_git_variables_name`
  runs a test of the suite with those variables naming a throwaway
  repository and its worktree; it failed on the old conftest. The test
  `test_clean_clone.py::test_git_variables_of_the_caller_reach_no_repository`
  is a guard, not a planted check: it passed before the fix too, because
  the script's git calls name their own repository. CLAUDE.md now says to
  run that `eval` only in a subshell that runs git and nothing else.
- **F1.** A Windows user folder written in another case passed the scan.
  The `Users` folder of a drive is now read in any case, as Windows reads
  it.
- **F6.** A Linux home folder behind the WSL share, written with
  backslashes, passed the scan. It is now a finding; the share's host is
  still allowed.
- **F7.** A finding printed the domain of an address. It now prints the
  number of characters of each part.
- **F8.** A push to an address, with no remote name, was scanned down to the
  root of the branch. A push to a remote with no remote-tracking ref of its
  own is now bounded by all of them.

Findings F4, F5, F9 and F11 are stated in ADR-034, and F10 is for the
owner (the last section).

## 6. The scan on what is already there

On the tree of main, as the task asked, before the merge. The first scan
gave 86 findings of the kind "UNC path", all false: kept transcripts and
tests write a backslash doubled on each side of a folder. The rule for UNC
paths was narrowed to the two forms that are one, and the scan of main
`ba9e1bb` then gave:

```
$ specfirst pushcheck tree ba9e1bb
pushcheck: the tree of ba9e1bb: 1 commit, 1274 files, 261359 lines scanned; 0 findings
```

On what other tracks had pushed ahead of main on 2026-12-07 (they will
meet the CI job at their merge):

```
$ specfirst pushcheck commits origin/main..origin/track/base
pushcheck: origin/main..origin/track/base: 2 commits, 2 files, 90 lines scanned; 0 findings
$ specfirst pushcheck commits origin/main..origin/track/catalog4
pushcheck: origin/main..origin/track/catalog4: 1 commit, 2 files, 475 lines scanned; 0 findings
$ specfirst pushcheck commits origin/main..origin/track/repo
pushcheck: origin/main..origin/track/repo: 3 commits, 40 files, 4140 lines scanned; 0 findings
```

On the whole history of main, for information: these commits are public
and no check can take them back.

```
$ specfirst pushcheck commits origin/main
1ad238eb06ad docs/reports/read-2a.review.md:32: host path: a name of 5 characters under C:\Users\
1ad238eb06ad docs/reports/read-2a.review.md:51: host path: a name of 5 characters under C:\Users\
pushcheck: origin/main: 342 commits, 3227 files, 282790 lines scanned; 2 findings
pushcheck: FAIL. A placeholder that names no one goes in scripts/pushcheck-allow.txt; anything else is taken out of the commit before it is pushed.
```

One commit of 2026-11-18, `1ad238e`, added two lines to a review file that
name a scratch folder under a Windows user folder. A later commit took
them out, so the tree of main is clean, and the history still holds them.
What to do about a published commit is the owner's decision; see the last
section.

## 7. The gates on a clean clone

Every gate this change touches runs through `scripts/clean_clone_gate.sh`
on a clean clone of the commit of record, each as its own background job:

- `ops-1`, the gate of this work package;
- `base-0`: doctor, the layout of the repository, the Makefile and CI;
- `gen-1a`: CDISC CORE, which now refuses to start under its memory floor.

The script itself changed, so every run of it also runs the new code of
the lock, the floor and the end.

All three ran on `10b20ad`, the code of record, under
`flock /run/lock/specfirst-heavy.lock taskset -c 0-3`, queued at
2026-12-07T23:40Z one after another behind other sessions' jobs:

| Gate | Commit | Unit tests | Result | Ended (UTC) | Log |
| --- | --- | --- | --- | --- | --- |
| ops-1 | `10b20ad` | 1933 passed, 60 deselected | GATE ops-1: PASS (8 checks) | 2026-12-08T02:14 | docs/reports/ops-1.ops-1.gate.log |
| base-0 | `10b20ad` | 1933 passed, 60 deselected; evidence 8 passed | GATE base-0: PASS (7 checks) | 2026-12-08T02:36 | docs/reports/ops-1.base-0.gate.log |
| gen-1a | `10b20ad` | 1933 passed, 60 deselected | GATE gen-1a: PASS (8 checks) | 2026-12-08T01:57 | docs/reports/ops-1.gen-1a.gate.log |

```
$ flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash scripts/clean_clone_gate.sh ops-1
clean clone gate ops-1
heavy lock /run/lock/specfirst-heavy.lock: held by the caller (pid 56357); not taken again
resources: 1004.1 GB free on the folder of the clone (/tmp), floor 8 GB
resources: 494.6 GB free on the host drive C: that holds the WSL disk (registry), floor 8 GB
resources: 15.7 GB of memory available, floor 2 GB
repository: /mnt/d/trial_work/specfirst/.git
commit:     10b20ad9c6c9e1c0b466901ca0391cc1d8fe9d31
...
== [4/8] resources: specfirst.resources.gate_check: every job above its floor here, a planted floor refused, this run under the heavy lock
...
planted floor (gate.disk=99999999): refused: gate: 999.8 GB free on the build path, 99999999 GB needed (from SPECFIRST_FLOORS); 999.8 GB free on the temporary folder, 99999999 GB needed (from SPECFIRST_FLOORS)
heavy lock /run/lock/specfirst-heavy.lock: held for this run by pid 56357
-- PASS resources (0.0 s)

== [5/8] planted defects: pytest tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py: none skipped, the acceptance tests ran
...
119 passed in 14.28s
13 acceptance tests named, 0 problems
-- PASS planted defects (14.5 s)
...
PASS  environment          0.4 s
PASS  lint                 0.1 s
PASS  unit tests         861.0 s
PASS  resources            0.0 s
PASS  planted defects     14.5 s
PASS  hook                 0.0 s
PASS  pushed tree          1.7 s
PASS  ASCII                0.0 s
GATE ops-1: PASS
```

Each run shows the new code at work. The script found the lock held by
the `flock` that started it and did not take it again (it would otherwise
have waited for itself). It printed every floor against what this machine
had, and the gate's own commands, which take the lock in code, found it
held by an ancestor too (line 62 of each log). No test was skipped in any
of the three. The logs hold the clone's paths under /tmp and the
repository's path on drive D, nothing else of this machine; they were
scanned with `specfirst pushcheck files` before they were committed.

## 8. CI

Every push of `track/ops` ran both jobs of .github/workflows/ci.yml on
GitHub Actions, and both passed:

| Commit | Run | `checks` | `pushcheck` |
| --- | --- | --- | --- |
| `6af2f83` (first push) | 47941507516 | success | success |
| `b13f0ca` | 47944915087 | success | success |
| `10b20ad` (code of record) | 47946594418 | success | success |

```
$ gh run view 47941507516 --log | grep "pushcheck: "
pushcheck: the event 'push': 6 commits, 37 files, 4385 lines scanned; 0 findings
pushcheck: the tree of HEAD: 1 commit, 1288 files, 265696 lines scanned; 0 findings
$ gh run view 47946594418 --json jobs --jq '.jobs[] | .name+": "+.conclusion'
checks: success
pushcheck: success
$ gh run view 47946594418 --log | grep -E "pushcheck: |passed|ASCII check"
ASCII check: 1289 files checked, 0 with non-ASCII bytes
All checks passed!
1910 passed, 23 skipped, 60 deselected in 797.63s (0:13:17)
pushcheck: the event 'push': 2 commits, 10 files, 574 lines scanned; 0 findings
pushcheck: the tree of HEAD: 1 commit, 1289 files, 266341 lines scanned; 0 findings
```

The first push read the six commits of the branch that main does not hold,
as the hook did by hand before it (section 5, "4 commits" then, 6 now).
Each later push read only the commits it sent: `cd6d85c` and `10b20ad` in
the last. The 23 tests skipped on GitHub need R or the fetch cache, which
the runner does not have (the log gives "Rscript is not installed" and "no
fetch cache" as the reasons); in the clean-clone gates of section 7 none is
skipped.

The run of CI on main after the merge is recorded in docs/state/base.md,
under ops-1.

## 9. The amendment: two slots of the heavy lock, a lock of CORE

On 2026-12-08 the coordinating session asked whether the heavy lock could
take a second job, measured first and without heavy work of this session.
The decisions are the amendment of ADR-034; this section holds its
evidence. Branch `track/ops`, from `main` `c523570`.

The lessons of this change were written as 110 to 112. At the merges with
main they became 119 to 121, then 124 to 126, since main had taken 110 to
123 meanwhile. The outputs quoted below and the review cite them by the
numbers they had then.

### 9.1 The machine for one hour

The sampler (docs/reports/ops-1.sampler.py) reads `/proc/locks` every 3
seconds for the holder of the lock, adds up the PSS and RSS of the
holder's process tree, and reads `MemAvailable`, swap, the load and the
busy processors of the whole machine. It takes no lock and starts nothing.

The hour ran an earlier copy of the sampler, in the session's scratch
folder, that divided by 1024^3 and printed the result as GB (lesson 124).
Its output, condensed where marked; every "GB" in this block is GiB:

```
$ python3 <scratch>/sampler.py /run/lock/specfirst-heavy.lock 3600 3 OUT
samples: 1189, every 3 s, from 2026-12-08T20:06:41Z; 32 processors, MemTotal 15.49 GB
lowest MemAvailable: 12.22 GB at 2026-12-08T20:41:36Z (holder: 306869 bash scripts/clean_clone_gate.sh std-2a; its tree PSS 2.05 GB)

holder: 306869 bash scripts/clean_clone_gate.sh std-2a
  seen 2026-12-08T20:06:44Z to 2026-12-08T20:56:04Z
  peak tree PSS 2.17 GB (RSS 2.25 GB, 6 processes) at 2026-12-08T20:51:58Z, MemAvailable then 12.44 GB; most processors busy 4.1
  peak PSS of CDISC CORE 0.00 GB (0 runs at once then)
    PSS 1.25 GB  RSS 1.28 GB  python -m pytest tests/byresult -s -q --junitxml=...
    PSS 0.92 GB  RSS 0.96 GB  python specfirst gate std-2a --clean
...
holder: 321068 flock specfirst-heavy.lock taskset -c 0-3 bash -c ...
  peak tree PSS 1.03 GB (RSS 1.05 GB, 4 processes) at 2026-12-08T21:00:45Z, MemAvailable then 13.59 GB; most processors busy 3.0
...
```

ADR-034 and `specfirst.resources` count GB as 1000^3 bytes; the committed
sampler does too, and prints its unit first. The figures below were
recomputed from the hour's samples.csv, which holds GiB, with the
reviewer's script of pass 3 (`stats.py`). The CSV and the script stay in
the scratch folder: the CSV names the jobs of other sessions. The output,
condensed to the lines the table uses:

```
$ python3 review3/stats.py slots/samples.csv 15.49
rows 1189
holders empty: 0
waiting min/max/median 4 8 7
MemTotal GB 16.632
MemAvailable min/median/max GB 13.121 14.603 15.623
rest min/median/max GB 0.891 0.966 1.353
  pid 306869 peak PSS 2.17 GiB = 2.330 GB  n=978
  pid 321068 peak PSS 1.03 GiB = 1.106 GB  n=78
  pid 318215 peak PSS 0.82 GiB = 0.880 GB  n=24
  pid 358938 peak PSS 0.20 GiB = 0.215 GB  n=109
swap max 0.0
busy median/max 1.0 4.1
load median/max 1.57 4.38
core runs max 0
two jobs at peak + rest: 6.013 GB, left 10.619
three jobs at peak + rest: 8.343 GB, left 8.289
GiB->GB of 2.17, 1.25, 0.92, 1.03, 12.22, 15.49: [2.33, 1.342, 0.988, 1.106, 13.121, 16.632]
samples where MemAvailable GB < 2 + 4: 0
```

Pid 306869 is the clean-clone gate of std-2a; at its peak (the block
above) the by-result tests had 1.25 GiB and the gate 0.92 GiB. In GB of
1000^3 bytes:

| Measure | Over the hour |
| --- | --- |
| Holder | always one: the lock was never free; 4 to 8 jobs waited |
| Largest holder's process tree (PSS) | 2.33 GB, the clean-clone gate of std-2a (by-result tests 1.34 GB, the gate 0.99 GB) |
| Every other holder | 1.11 GB or less |
| The rest of the machine (total less available less the holder) | 0.89 to 1.35 GB, median 0.97 GB |
| `MemAvailable` | at least 13.12 GB, median 14.60 GB, of 16.63 GB |
| Swap in use | 0 |
| Busy processors | median 1.0, at most 4.1, of 32 |
| Load over one minute | median 1.57, at most 4.38 |
| Runs of CDISC CORE | none |

Two jobs at their peaks would hold about 6.0 GB with the rest of the
machine and leave 10.6 GB; three, 8.3 GB. The machine waited for the lock,
not for memory or processors. CORE is the exception that the hour did not
show: `gen.gate.core_workers` gives a CORE step as many runs at once as
half the free memory allows at 3000 MiB (3.15 GB) each (2 at the median above), so
two CORE steps that start together would take all of it. Hence the lock of
CORE, and a third slot only after a run of CORE is measured (9.6).

### 9.2 What was built

| Part | Where |
| --- | --- |
| Slots, their order, the reserve, the processors | `resources.slot_files`, `slot_cpus`, `_take`, `_slot_memory`, `_pin`, `acquire`, `release`; `SPECFIRST_HEAVY_SLOTS`, `SPECFIRST_SLOT_RESERVE`, `SPECFIRST_HEAVY_PIN` |
| The lock of CORE | `resources.core_lock`, `core_lock_file`; held by `cdisccore.validate` and by the CORE step of `gen.gate` |
| The clean-clone script | one descriptor per slot from `resources slot-paths`, `resources lock --fd N --fd M --floor clean-clone`; an inherited descriptor of any slot is closed, and every step closes all of them |
| doctor | `resources.report`: one line per slot, one for the lock of CORE |
| The gate ops-1 | `gates.OPS_ACCEPTANCE`: 14 more tests named |
| A holder that has ended | `resources._keeper`: the lock read from fdinfo when /proc/locks names no living taker (lesson 126) |
| Tests that never wait for hours | tests/conftest.py: every wait in a test 120 s at most (lesson 125) |
| The sampler | docs/reports/ops-1.sampler.py |

### 9.3 The new tests fail on the code before them (rule R5)

docs/reports/ops-1.r5.sh copies the 24 new tests of the amendment (22
functions; two run with two parameters) into a clone of `c523570`, main
before the change, and runs them on that clone's code. It then runs the
affected test files on the code of the final commit. One job on slot 1,
each pytest under `timeout`:

```
$ flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 bash docs/reports/ops-1.r5.sh
== 1. clone at c523570 with the new tests; Python 3.12.3
FAILED tests/unit/test_resources.py::test_the_slots_are_the_lock_and_a_numbered_file_beside_it
FAILED tests/unit/test_resources.py::test_with_slot_0_held_a_second_job_takes_slot_1_at_once[hand]
FAILED tests/unit/test_resources.py::test_with_slot_0_held_a_second_job_takes_slot_1_at_once[code]
FAILED tests/unit/test_resources.py::test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed[0]
FAILED tests/unit/test_resources.py::test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed[1]
FAILED tests/unit/test_resources.py::test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0
FAILED tests/unit/test_resources.py::test_a_job_under_a_wrapper_of_slot_1_takes_no_slot
FAILED tests/unit/test_resources.py::test_with_no_slot_free_in_time_the_job_is_refused
FAILED tests/unit/test_resources.py::test_a_job_runs_on_the_processors_of_its_slot
FAILED tests/unit/test_resources.py::test_in_one_process_the_processors_come_back_when_the_slot_goes
FAILED tests/unit/test_resources.py::test_two_runs_of_core_never_overlap - At...
FAILED tests/unit/test_resources.py::test_a_run_of_core_holds_the_core_lock
FAILED tests/unit/test_resources.py::test_the_gate_check_passes_in_slot_1 - s...
FAILED tests/unit/test_resources.py::test_the_report_gives_numbers_and_a_line_per_slot_and_for_core
FAILED tests/unit/test_resources.py::test_a_lock_kept_after_its_taker_ended_is_held
FAILED tests/unit/test_resources.py::test_slot_1_asks_the_floor_of_the_job_and_4_gb_more
FAILED tests/unit/test_resources.py::test_a_reserve_or_floor_that_cannot_be_read_refuses_the_job_at_once
FAILED tests/unit/test_clean_clone.py::test_with_slot_0_held_the_script_takes_slot_1
FAILED tests/unit/test_clean_clone.py::test_a_process_left_behind_keeps_neither_slot
FAILED tests/unit/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot
FAILED tests/unit/test_clean_clone.py::test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind
FAILED tests/unit/test_clean_clone.py::test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone
FAILED tests/unit/test_clean_clone.py::test_slots_that_cannot_be_read_stop_the_script_with_the_reason
FAILED tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs
24 failed in 473.92s (0:07:53)
== 2. the code of this checkout, e2c19f2
88 passed in 71.22s (0:01:11)
```

Every new test fails on the code before the change, and none hangs: the
longest end at the bound of 120 s that tests/conftest.py now sets (9.4).
On the code of the change the five files pass in full; nothing is
skipped, so the tests of processors 0 to 7 ran too (this machine has 32).
The same run on `e53ad27`, before review pass 3, had 19 new tests: 19
failed and 83 passed.

### 9.4 Two failures found on the machine

The first run of 9.3 did wait. `test_the_gate_check_passes_in_slot_1`
holds the slot-0 file of its test folder in a child and then takes the
lock in the test process. The old code knows no slot 1 and waited for that
file with the default limit of 6 hours, while the outer `flock` held slot 1
of the machine. Another session found it after an hour, with seven jobs
queued behind it; the run was stopped (lesson 125). A regression of the
new code would have done the same inside a gate. tests/conftest.py now
gives every wait in a test at most 120 s, and that test waits 10 s. The
reviewer of pass 3 found the same from the code (G8).

Looking for the stopped run, slot 0 of the machine showed no line at all
in /proc/locks while 7 jobs waited for it. Linux leaves out of /proc/locks
a flock whose taker has ended, and every waiter behind it. That is the
lock of the clean-clone script: `resources lock --fd N` takes it on the
script's open file and exits. The fdinfo of the script's file still showed
it:

```
$ cat /proc/<script>/fdinfo/10 | grep ^lock
lock:	1: FLOCK  ADVISORY  WRITE 0 00:3e:3 0 EOF
$ grep -c 00:3e:3 /proc/locks
0
```

So `specfirst doctor` and the waiting message, which read /proc/locks
alone, reported a slot held by a clean-clone gate as free; the code of
ops-1 had the same gap (lesson 126). `resources._keeper` now reads the
lock from the fdinfo of the open files that carry it when /proc/locks
names no living taker; `test_a_lock_kept_after_its_taker_ended_is_held`
plants it with `flock 9` on a shell's open file, and the gate ops-1 names
that test. The sampler reads fdinfo the same way, and matches the lock by
device and inode, not inode alone. The reviewer of pass 3 found the gap
too, and reproduced it on a file of its own (G9). The hour of 9.1 is not changed by
this: every holder of that hour was wrapped by hand or held by `hold`,
whose takers lived, and the sampler found a holder in every sample.

### 9.5 The planted defects (rule R5)

docs/reports/ops-1.planted.sh breaks one thing at a time in a throwaway
clone of the final commit and runs the tests that must then fail: 12
defects of ops-1, 12 of the amendment and lesson 126, and 9 from review
pass 3. The output, condensed to one line per defect (what is broken,
then the count of the tests named; the full output gives each count and
"caught" on lines of their own):

```
$ flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 bash docs/reports/ops-1.planted.sh
clone at e2c19f2; python: Python 3.12.3

== nothing planted: tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py
  tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs
149 passed in 39.76s
caught: a job under its floor is not refused (issue #54) (4 failed)
caught: the heavy lock is reported as taken and never taken (issue #54) (4 failed)
caught: no line when a check starts (issue #54) (1 failed)
caught: the scan reads every commit of the branch, not only what the push sends (issue #49) (3 failed)
caught: a push to an address is bounded by no remote-tracking ref (review finding F8) (1 failed)
caught: a home folder with a name is no finding (issue #49) (2 failed)
caught: the user folder is found in one spelling of its case only (review finding F1) (5 failed, 10 passed)
caught: the tests keep the git variables of their caller (lesson 98) (1 failed)
caught: the hook lets every push through (issue #49) (1 failed)
caught: the CI job reads no commits of a push (issue #49) (1 failed)
caught: the log writer is not ended after the wait (review finding N1) (2 failed)
caught: a step keeps the descriptors of the slots (review finding N1, the lock) (2 failed, 1 passed)
caught: slot 1 is never asked (amendment, item 2) (4 failed)
caught: the script hands over the descriptor of slot 0 only (amendment, item 5) (1 failed)
caught: a job waiting on slot 0 never asks slot 1 again (amendment, item 2) (1 failed)
caught: slot 1 is kept under the reserve (amendment, item 3) (1 failed)
caught: a wrapper of slot 1 is not seen (amendment, item 5) (1 failed)
caught: a job stays on the processors it had (amendment, item 4) (2 failed)
caught: the processors are not given back with the slot (amendment, item 4) (1 failed)
caught: the lock of CORE locks nothing (amendment, item 6) (2 failed)
caught: a run of CORE takes no lock (amendment, item 6) (1 failed)
caught: the CORE step of a gate takes no lock (amendment, item 6) (1 failed)
caught: a slot the clean-clone script holds is reported free (lesson 112) (1 failed)
caught: doctor names slot 0 only (amendment, item 7) (1 failed)
caught: slot 1 asks the reserve but not the floor of the job (amendment, item 3) (2 failed)
caught: the reserve of slot 1 is 0.4 GB, not 4 (amendment, item 3) (1 failed)
caught: gate and build ask slot 1 without their floor (amendment, item 3) (1 failed)
caught: the script asks slot 1 without the floor of a clean clone (amendment, item 3) (1 failed)
caught: the script closes an inherited descriptor of slot 0 only (review G2 b) (1 failed)
caught: a refusal says slot 1 is free, not why it was let go (review G5 b) (1 failed)
caught: the reserve and the floor are read only when slot 1 is asked (review G5 c) (1 failed)
caught: the helper pins itself, not the script's shell (review G1) (1 failed)
caught: the script drops the reason the slots cannot be read (review G5 a) (1 failed)

planted defects not caught: 0
```

The three cases the coordinating session asked to see, items 3, 5 and 6
of the amendment, each with the assertion its test fails on
(docs/reports/ops-1.cases.sh plants the same three defects):

```
$ flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 bash docs/reports/ops-1.cases.sh
clone at e2c19f2

== nothing planted
4 passed in 5.08s

== item 3: slot 1 is kept under the reserve
-            why = _slot_memory(slot, floor_of) if slot > 0 else None
+            why = None
_____ test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0 _____
E   AssertionError: assert (0 is None)
E    +  where 0 = poll()
1 failed in 1.83s

== item 5: a wrapper of slot 1 is not seen
-    for slot, path in enumerate(locks):
+    for slot, path in enumerate(locks[:1]):
______________ test_a_job_under_a_wrapper_of_slot_1_takes_no_slot ______________
E   AssertionError: heavy lock <tmp>/heavy.lock: held by pid 750326 (flock), wrapped by hand; ...
E     refused: inner: no slot of the heavy lock (<tmp>/heavy.lock, <tmp>/heavy.1.lock) was free after ...
E   assert 75 == 0
1 failed in 2.88s

== item 6: the lock of CORE locks nothing
-    held = _exclusive(job, core_lock_file(), out, wait_s, "CORE lock", quiet_held=True)
+    held = Held(core_lock_file(), None, None, None)
_____________________ test_two_runs_of_core_never_overlap ______________________
E   Failed: DID NOT RAISE Refused
____________ test_the_core_step_holds_the_core_lock_while_core_runs ____________
E   assert [False, False, False] == [True, True, True]
E     At index 0 diff: False != True
E     Use -v to get more diff
2 failed in 2.83s
```

(Condensed: the paths of the test folder are shortened to `<tmp>`, and
two lines that repeat a process object are left out.)

- Item 3, the reserve refusing slot 1. Slot 0 is held by hand, and the
  reserve is one no machine has (99999 GB): the job must let slot 1 go and
  wait for slot 0. Planted, it kept slot 1, ran at once and had ended (exit
  0) when the test looked a second later. The reserve at its default and
  the floor of the job are the test of 9.3,
  `test_slot_1_asks_the_floor_of_the_job_and_4_gb_more`, which four of
  the defects above make fail.
- Item 5, a child under a held slot taking none. `flock <slot 1>` by hand
  around `python -m specfirst.resources hold inner ...`, with slot 0 held
  by another job. Planted, the walk asks slot 0 only, does not see its
  wrapper of slot 1, waits for slot 0 and is refused after 2 s (exit 75).
- Item 6, two runs or steps of CORE never at once. With the lock of CORE
  held, a second run must wait and be refused at its limit; planted, it
  did not wait (`DID NOT RAISE`). And the CORE step of a gen gate must
  hold the lock at each of its runs: planted, it held it at none.

### 9.6 The gates on a clean clone, and a run of CORE measured

The gates the change touches, each on a clean clone of `e2c19f2`, the
last commit of code. One job on slot 1, wrapped by hand in `flock` without
`SPECFIRST_HEAVY_LOCK`, ran the R5 run of 9.3, the planted run of 9.5 and
then the gates ops-1 and base-0, one after the other; the script found the
wrapper and took no second slot. gen-1a ran in slot 0, as the coordinating
session asked, wrapped by hand in `flock` on slot 0, so that a living
process held the file the sampler watches (review G4). The two jobs, as
run (their scripts are in the scratch folder; output files left out):

```
$ flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 bash -c '
    bash docs/reports/ops-1.r5.sh
    timeout 3600 bash docs/reports/ops-1.planted.sh
    for wp in ops-1 base-0; do bash scripts/clean_clone_gate.sh "$wp"; done'
$ python3 docs/reports/ops-1.sampler.py /run/lock/specfirst-heavy.lock 86400 2 OUT &
$ flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash -c '
    bash scripts/clean_clone_gate.sh gen-1a'
```

| Gate | Commit | Ran | Checks | Result |
| --- | --- | --- | --- | --- |
| ops-1 | `e2c19f2` | 01:04 to 01:38, slot 1 | environment, lint, unit tests (1771 s), resources, planted defects, hook, pushed tree, ASCII | PASS |
| base-0 | `e2c19f2` | 01:38 to 02:30, slot 1 | environment, pins, lint, unit tests (2015 s), evidence tests (856 s), R packages, ASCII | PASS |
| gen-1a | `e2c19f2` | 01:12 to 02:36, slot 0 | environment, lint, unit tests (1752 s), identical hashes, CDISC CORE (2955 s), controlled terms, probes, ASCII | PASS |

The logs of the script: docs/reports/ops-1.amendment.ops-1.gate.log,
ops-1.amendment.base-0.gate.log and ops-1.amendment.gen-1a.gate.log. Each
begins with `heavy lock <slot>: held by the caller (pid N); not taken
again`, and the CORE step of gen-1a with `CORE lock
/run/lock/specfirst-core.lock: taken`.

The sampler followed the holder of slot 0 from 22:38, when gen-1a was
queued, to its end at 02:36. Its summary, condensed to its first lines and
to the block of gen-1a (the other holders were jobs of other sessions):

```
units: GB = 1000^3 bytes, as specfirst.resources counts them (lesson 110)
samples: 6961, every 2 s, from 2026-12-08T22:38:41Z; 32 processors, MemTotal 16.63 GB
lowest MemAvailable: 10.10 GB at 2026-12-09T02:05:48Z (holder: 496425 bash scripts/clean_clone_gate.sh gen-1a; its tree PSS 2.22 GB)
...
holder: 496425 bash scripts/clean_clone_gate.sh gen-1a
  seen 2026-12-09T01:12:53Z to 2026-12-09T02:36:03Z
  peak tree PSS 2.63 GB (RSS 3.08 GB, 11 processes) at 2026-12-09T02:01:28Z, MemAvailable then 11.30 GB; most processors busy 27.0
  peak PSS of CDISC CORE 2.48 GB (2 runs at once then)
    PSS 0.68 GB  RSS 0.73 GB  python -B core.py validate -s sdtmig -v 3-4 -of JSON -o twin ...
    PSS 0.66 GB  RSS 0.72 GB  python -B core.py validate -s sdtmig -v 3-4 -of JSON -o visible ...
    ...
```

The samples of gen-1a by the number of runs of CORE at once (a short
script over the sampler's samples.csv, kept with it in the scratch folder):

```
$ python3 core.py OUT/samples.csv 496425
0 runs of CORE: 999 samples; CORE PSS at most 0.00 GB, MemAvailable at least 11.68 GB
1 runs of CORE: 150 samples; CORE PSS at most 1.09 GB, MemAvailable at least 12.12 GB
2 runs of CORE: 1264 samples; CORE PSS at most 2.48 GB, MemAvailable at least 10.10 GB
```

What this measures, for a third slot:

- One run of CORE took at most 1.09 GB, two at once 2.48 GB (1.24 GB
  each). `gen.gate.core_workers` gave the step two runs: 14.57 GB was
  available when the first started (01:46:36), and it counts 3000 MiB
  (`CORE_RUN_MEMORY_MB`, 3.15 GB) a run. That is 2.9 times what one run
  alone took, and 2.5 times a run of two at once.
- The whole job of gen-1a, CORE included, took at most 2.63 GB: the
  largest job measured, above the 2.33 GB of std-2a in 9.1.
- The sampler followed slot 0 only. What else ran, from the gate logs
  and from the listing of processes in review pass 3 (H3):
  - Slot 1 held the gate ops-1 of this change until 01:38, then base-0
    until 02:30:38, then from 02:30:42 a clean-clone gate of gen-2a of
    another session, until after gen-1a ended.
  - The interim third slot, by hand on `/run/lock/specfirst-heavy.2.lock`
    and processors 8 to 11, was held all along. From 02:03:56 a
    clean-clone gate of read-2a held it. Before that, a process the
    review could not name held it: a `flock` that waited for that slot
    from 23:37:35 got it only at 02:03:56.
- So at the lowest point, 10.10 GB available at 02:05:48, three heavy
  jobs ran at once: gen-1a with two runs of CORE in slot 0, base-0 in
  slot 1, and read-2a's gate in the third slot. At most 6.53 GB of
  16.63 GB was in use. Swap stayed at 0.02 GB or less, and the number of
  busy processors had a median of 4.3.

Three heavy jobs, one of them with CORE, left at least 10.10 GB, more
than the 6 GB a slot after the first asks for (the floor of a clean
clone, 2 GB, and the reserve, 4 GB). That is the number a third slot
waited for. It is proposed apart, as a further amendment of ADR-034 (the
decision of the coordinating session): this change keeps two slots.

### 9.7 Review and CI

Review pass 3, a fresh-context reviewer, is in docs/reports/ops-1.review.md.
Part 1 read `3d96f88` and found nine points, G1 to G9. Two were blocking:
G8, a test that waited 6 hours on a regression, and G9, a slot held by
the clean-clone script read as free. Both are fixed in `e53ad27`
(lessons 125 and 126), and G1, G2, G5 and G7 in `317e265` and `e2c19f2`.
G3 and G4 are in this report (9.1, 9.6), and G6 is under "Not done".
Part 2 read `e2c19f2`, the runs of 9.3 to 9.6, and CI. Its verdict:
signed (pass 3) of `e2c19f2`, the code, the tests and the gates, with
section 9.6 signed as corrected for H3. H3 is the unit and the jobs of
the draft of 9.6, corrected above. H1, H2 and H4 are under "Not done".

CI (workflow `ci`: the job `checks`, the unit tests and lint on GitHub,
and the job `pushcheck`) on every push of `track/ops` for the amendment:

| Commit | Run | Result |
| --- | --- | --- |
| `3d96f88` | 48167784300 | success: 2136 passed, 26 skipped |
| `79344a3` | 48168337395 | success |
| `e53ad27` | 48178506330 | success: 2137 passed, 26 skipped |
| `15b856c` | 48188624246 | success |
| `317e265` | 48190093177 | success |
| `e2c19f2` | 48192302097 | success: 2142 passed, 26 skipped, 77 deselected |

The tests of the processors are among the skipped on CI (fewer than 8
processors there); they ran in 9.3 and in the gates.

### 9.8 The merge of main, and the gates in the new form

Main moved 20 commits while the amendment was made (repo-1, phmpt-assess,
site-1). `78f2b27` merges it into `track/ops`; only docs/lessons.md
conflicted (main took 110 to 118, so the amendment's lessons became 119
to 121), and CHANGELOG.md gains a sentence on the two slots and the lock
of CORE. `6ec672d` adds the reviewer's check of H3.

```
$ python -m specfirst.lessons --against origin/main --head HEAD
lessons: 121 rows, numbered 1 to 121, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: [Unreleased]: git added ADR-043 in the history up to HEAD; the changelog does not list them
release: FAILED
```

The release check fails the same way on `origin/main` (`da974f5`): main's
changelog does not list ADR-043 (phmpt-assess). The check runs on a tag
and in the gate repo-1, not in CI; it is left to main.

The gates ran again on clean clones of `6ec672d`, in the form of the rule
this merge brings: no `flock` and no `taskset` by hand, each job takes a
free slot itself. Two chains, started at 03:31:11 UTC:

```
$ python -m specfirst.resources hold ops-planted -- bash docs/reports/ops-1.planted.sh
$ bash scripts/clean_clone_gate.sh ops-1
$ bash scripts/clean_clone_gate.sh base-0
```
```
$ bash scripts/clean_clone_gate.sh gen-1a
```

| Job | Slot | Waited | Ran (UTC) | Result |
| --- | --- | --- | --- | --- |
| planted defects | 1 | no | 03:31:11 to 03:40:30 | 33 of 33 caught; with nothing planted 149 passed |
| ops-1 | 1 | no | 03:40:30 to 04:15:01 | PASS |
| gen-1a | 1 | 86 min | about 04:57 to 06:09:48 | PASS; the lock of CORE taken in slot 1 |
| base-0 | 1 | 113 min | about 06:10 to 06:50:42 | PASS |

```
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
planted defects not caught: 0

heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
commit:     6ec672dcf23beaaa2c534f153c32e1e30036b668
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 774397); not taken again
-- PASS unit tests (1757.5 s)
-- PASS planted defects (46.2 s)
clean clone gate ops-1: PASS

heavy lock /run/lock/specfirst-heavy.1.lock: taken after 86 min (slot 1, processors 4-7)
commit:     6ec672dcf23beaaa2c534f153c32e1e30036b668
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 751935); not taken again
-- PASS unit tests (1592.2 s)
CORE lock /run/lock/specfirst-core.lock: taken
-- PASS CDISC CORE (2317.0 s)
clean clone gate gen-1a: PASS

heavy lock /run/lock/specfirst-heavy.1.lock: taken after 113 min (slot 1, processors 4-7)
commit:     6ec672dcf23beaaa2c534f153c32e1e30036b668
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 794764); not taken again
-- PASS unit tests (1593.7 s)
-- PASS evidence tests (604.7 s)
clean clone gate base-0: PASS
```

Every job asked slot 0 and slot 1. Slot 0 was held all the while: by
read-1a's clean-clone gate until about 03:52, then by catalog4's chain
of gates, wrapped by hand. The gate inside each clean-clone script found
the slot held by the script and took none. When ops-1 let slot 1 go at
04:15:01, it went to read-1d's gate, queued there by hand at 04:11:56,
not to gen-1a, which had waited since 03:31 (under "Not done"); gen-1a
took it when read-1d's gate ended, and base-0 when gen-1a's ended. The
logs: docs/reports/ops-1.merge.*.gate.log.

CI of `6ec672d` (run 48221412439): success, 2269 passed, 26 skipped, 77
deselected; `pushcheck` success. The reviewer's check of the merge, in
docs/reports/ops-1.review.md: signed of `6ec672d`, on the condition that
CI and the three gates pass, as they did.

Main moved again before the merge: read-1d (`93d04eb`, code), then the
changelog and the SME list (`283e431`, docs only). `391713c` merges
read-1d; again only docs/lessons.md conflicted (read-1d took 119 to 123,
so the amendment's lessons became 124 to 126, and the 17 lines of this
change that cite them changed with them). `9696158` merges `283e431`
without a conflict; its changelog lists ADR-039 and ADR-043, so the
release check passes now:

```
$ python -m specfirst.lessons --against origin/main --head HEAD
lessons: 126 rows, numbered 1 to 126, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

The gates ran a third time, in the same form, two chains started at
06:54:34 UTC on `391713c`. base-0, started last, cloned `9696158`,
which differs from `391713c` only in the three files of `283e431`
(CHANGELOG.md and the SME list; of them the unit tests read only the
form of the changelog).

| Job | Slot | Waited | Ran (UTC) | Result |
| --- | --- | --- | --- | --- |
| gen-1a | 1 | 30 min | about 07:24 to 08:32:25 | PASS; the lock of CORE taken in slot 1 |
| ops-1 | 1 | 98 min | about 08:32 to 08:58:09 | PASS |
| base-0 | 1 | no | 08:58:09 to 09:30:05 | PASS |

```
heavy lock /run/lock/specfirst-heavy.lock: held by pid 659513 (flock), wrapped by hand; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 917507 (flock), wrapped by hand; waiting up to 360 min
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 30 min (slot 1, processors 4-7)
commit:     391713cad7b9dfdca868e4a3914713b01d00272f
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 934206); not taken again
-- PASS unit tests (1696.9 s)
CORE lock /run/lock/specfirst-core.lock: taken
-- PASS CDISC CORE (2138.3 s)
clean clone gate gen-1a: PASS

heavy lock /run/lock/specfirst-heavy.1.lock: taken after 98 min (slot 1, processors 4-7)
commit:     391713cad7b9dfdca868e4a3914713b01d00272f
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 934195); not taken again
-- PASS unit tests (1296.9 s)
-- PASS planted defects (31.4 s)
clean clone gate ops-1: PASS

heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
commit:     9696158da81db165e53b709d4c63f56b5cd283df
heavy lock /run/lock/specfirst-heavy.1.lock: held by the caller (pid 1032670); not taken again
-- PASS unit tests (1341.3 s)
-- PASS evidence tests (360.6 s)
clean clone gate base-0: PASS
```

Slot 0 was held by hand all the while (by two jobs in turn, pids 659513
and 912713), and slot 1 by a third job by hand until about 07:24, so
gen-1a waited 30 minutes for slot 1, and ops-1 98 minutes, until gen-1a
ended. The logs: docs/reports/ops-1.merge2.*.gate.log. CI of `391713c`
(run 48247477229): success, 2316 passed, 26 skipped, 77 deselected. CI
of `9696158` (run 48262372379): success, 2316 passed, 26 skipped, 77
deselected; `pushcheck` success. The reviewer's check of the second
merge, in docs/reports/ops-1.review.md: signed of `391713c`, on the
condition that CI and the three gates pass, as they did; `9696158` adds
only main's docs to it.

## 10. The second amendment: four slots, `cancel`, the queue by hand named

The coordinating session asked on 2026-12-09, after the measurement of
9.1 and 9.6, for four slots of the code, a way for a session to stop its
own job, and a check of the queue by hand (lesson 155); the base session
approved ADR-034's second amendment as written for the owner the same
day. With it: review findings H1 and H4 of pass 3, the correction of
"3000 MB", and `fetch-depth: 0` for the unit tests in CI.

### 10.1 What was built

- `resources.SLOTS` is 4. Slot k is `specfirst-heavy.<k>.lock` beside slot
  0, on processors 4k to 4k+3 (`slot_cpus`): slots 2 and 3 are the files
  and processors of the slots run by hand until now, so a job wrapped by
  hand in one of them is its holder for the code too. The reserve of 4 GB
  for a slot after the first is unchanged.
- `gen.gate.core_workers` counts the processors this process may run on
  (`os.sched_getaffinity(0)`), not those of the machine: a gate in a slot
  of 4 runs CORE at most twice at once (H4).
- `resources.waiting_by_hand(lock)`: the processes of `flock` with the
  slot's file open and no lock granted on it (no `lock:` line in that
  file's fdinfo). A job of the code is never named: its command is not
  `flock`. The waiting line of a job of the code adds, for a slot after
  the first, "(N waiting by hand, who take it before this job)", and
  `specfirst doctor` adds "; waiting by hand: pid A, pid B" to the line of
  the slot.
- A job of the code that waits for a slot leaves a note,
  `/run/lock/specfirst-waiting/<pid>.json`. It is removed when the job
  takes a slot, is refused, ends inside Python (an exception, Ctrl-C) or
  is stopped by `cancel`. A job ended by a signal from outside (`kill`)
  leaves it: Python's default SIGTERM skips `finally`. The next `cancel`
  of that name removes it, once the process has ended or its pid is
  another process's (review J2 of pass 4, below). That note and the
  holder's note beside each slot name the job, its checkout's folder (a
  job of `hold` too, from review J3), the full path of the checkout the
  code was loaded from (`root`; only on the machine, under /run/lock,
  never in a log or report) and the process's start time (field 22 of
  /proc/PID/stat).
- `python -m specfirst.resources cancel JOB [--holder]` reads those notes
  and takes each whose job is JOB as given, not a pattern. It stops none
  of another checkout (its `root` is not the caller's), none whose
  checkout is not recorded (a note of the code before this amendment),
  none whose process is not the one recorded (another start time: a pid
  used again), and a holder only with `--holder`; each line says which.
  Otherwise it sends SIGTERM to the process and every process under it
  (by the parent pids in /proc), removes the note and prints "SIGTERM
  sent to ..."; a job can take minutes to end after that (the clean-clone
  script deletes its clone first). Exit 0 if it signalled a job, 1 if
  not.
- The tests of the processors run from the processors they need and skip
  below: 8 for slot 1, 16 for slots 2 and 3, 5 for the test in one
  process (`more_processors_than(7)`, `(15)`, `(4)`; H1 of pass 3, J1 of
  pass 4). The gate ops-1 counts a skip as a failure, so from this
  amendment it needs a machine of 16 processors or more; this one has 32,
  and CI runs the tests, not the gate.
- `.github/workflows/ci.yml`: the checkout of the job `checks` fetches the
  whole history (`fetch-depth: 0`): unit tests of read-1d read the history
  of the round records.
- CLAUDE.md: the gate bullet names the four slots and `cancel`, words
  replaced, no line added (59 lines). Lesson 155: the approved text named
  it 127; main had taken 127 to 148 by the merge of 37d4aeb, so it became
  149, and 149 to 154 by the merge of 4c86b7c, so lessons 149 to 151
  became 155 to 157. The rows and every mention follow main's last (the
  number only changed); review.md keeps the numbers of the commits it read.

### 10.2 The new tests fail on the code before them (rule R5)

The new and changed tests, on the code of `4057818` (src unchanged, the
test files new), under `hold`:

```
$ python -m specfirst.resources hold ops-r5b -- python -m pytest -p no:cacheprovider -q \
    tests/unit/test_resources.py tests/unit/test_gen_gate.py \
    -k "report_gives or slots_are or slots_2_and_3 or waiting_by_hand or cancel or counted_by_the_processors"
== started 2026-12-09T09:37:38Z
...
E       assert 4 == 2
E        +  where 4 = <function core_workers at 0x7b460d6aab60>(available_mb=640000)
...
FAILED tests/unit/test_resources.py::test_the_report_gives_numbers_and_a_line_per_slot_and_for_core
FAILED tests/unit/test_resources.py::test_the_slots_are_the_lock_and_a_numbered_file_beside_it
FAILED tests/unit/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not
FAILED tests/unit/test_resources.py::test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so
FAILED tests/unit/test_resources.py::test_cancel_stops_only_its_own_job_and_by_its_exact_name
FAILED tests/unit/test_resources.py::test_cancel_stops_a_holder_only_with_holder
FAILED tests/unit/test_resources.py::test_cancel_stops_no_process_but_the_one_recorded
FAILED tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
8 failed, 1 passed, 69 deselected in 8.72s
== done 2026-12-09T14:03:43Z
```

The lines that begin with `==` are printed by the script that ran the
command. The one that passes, `test_slots_2_and_3_run_on_processors_8_to_15`, sets
`SPECFIRST_HEAVY_SLOTS=4`, which the code before already honoured; it
holds the processors of slots 2 and 3 on a machine of more than 16, and
the number of slots is held by `test_the_slots_are_...` (planted defect
1 below). The run waited 4 h 26 min for a slot and ran in 9 s.

### 10.3 The tests and the planted defects on the new code

The test files of the gate's checks, on 6573d16 under `hold`:

```
$ python -m specfirst.resources hold ops-tests -- python -m pytest -p no:cacheprovider -q -rfs \
    tests/unit/test_resources.py tests/unit/test_clean_clone.py tests/unit/test_ops_gate.py \
    tests/unit/test_gate_progress.py tests/unit/test_cdisccore.py tests/unit/test_gen_gate.py
FAILED tests/unit/test_resources.py::test_of_two_heavy_jobs_the_second_waits_then_runs[code-code]
FAILED tests/unit/test_resources.py::test_of_two_heavy_jobs_the_second_waits_then_runs[code-hand]
FAILED tests/unit/test_resources.py::test_cancel_stops_a_waiting_job_of_this_checkout_and_says_so
3 failed, 114 passed in 147.65s (0:02:27)
```

The code was right; the tests were not. The first held the holder's note
to the keys of the first amendment ({pid, job, since}), and the note now
names `root` and `start` too; the second read the start time of the job's
process after the process had ended. 035cdaa holds the note to its five
keys and to their values, and reads the start time while the process
lives. Two planted defects of that run name these tests, so its planted
run was made again on the fixed tests. `make test` in this worktree
stopped at its limit of 3600 s at 76 %, with no failure: a checkout on
/mnt/d is slow (lesson 10). The whole suite runs in each clean-clone gate
(10.5).

On b92ba4e (035cdaa with main merged), the test files of the gate's
check "planted defects" with test_ops_gate.py and all of test_gen_gate.py
(not test_cdisccore.py, which the first run had), then the planted
script, under one `hold` (the lines with `==` are the wrapper's):

```
$ python -m specfirst.resources hold ops-tests2 -- bash -c '
    python -m pytest -p no:cacheprovider -q -rfs       tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py       tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py
    bash docs/reports/ops-1.planted.sh'
178 passed in 141.85s (0:02:21)
== 1. tests exit 0 after 145 s
== 2. planted exit 0 after 627 s
planted defects not caught: 0
```

The script plants 44 defects, one at a time, in a clone of HEAD and runs
the tests that name each; the 11 of the second amendment follow (the script
names the tests each runs; condensed: the blank lines between plants left
out):

```
== planted: the slots are two again (second amendment, item 1)
2 failed in 0.53s
caught
== planted: the runs of CORE are counted by the machine's processors (second amendment, item 3)
1 failed in 0.53s
caught
== planted: a waiter by hand is not named (second amendment, item 4)
1 failed in 20.66s
caught
== planted: a job of the code is named as a waiter by hand (second amendment, item 4)
1 failed in 1.05s
caught
== planted: the waiting line does not say who comes first (second amendment, item 4)
1 failed in 0.81s
caught
== planted: a job of the code that waits leaves no note (second amendment, item 5)
1 failed in 20.60s
caught
== planted: cancel stops a job of another checkout (second amendment, item 5)
1 failed in 0.55s
caught
== planted: cancel takes the name as a pattern (second amendment, item 5)
1 failed in 0.60s
caught
== planted: cancel stops a holder without --holder (second amendment, item 5)
1 failed in 0.76s
caught
== planted: cancel stops a process whose pid was used again (second amendment, item 5)
1 failed in 0.57s
caught
== planted: cancel stops the job's process only, not those under it (second amendment, item 5)
1 failed in 20.88s
caught
```

The three clean-clone gates passed on b92ba4e too, but CI failed on it:

```
FAILED tests/unit/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not
  - y.1.lock (processors 4-7): held by pid 6447 (flock), wrapped by hand; waiting by hand: pid 6451
  + y.1.lock (no processors of its own here): held by pid 6447 (flock), wrapped by hand; waiting by hand: pid 6451
1 failed, 2383 passed, 28 skipped, 91 deselected in 824.91s (0:13:44)
```

CI's runner has 4 processors, and doctor's line of slot 1 names
processors only on a machine that has them; this machine has more than 8,
so the gates did not see it. The test now pins `os.cpu_count` to 32, as
the report test beside it does (lesson 157). test_resources.py on the fix,
as here and with a plugin that makes `os.cpu_count` return 4, both under
one `python -m specfirst.resources hold ops-cpu4`:

```
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py
54 passed in 27.95s
$ # <scratch>/cpu4/cpu4.py: os.cpu_count = lambda: 4
$ PYTHONPATH=<scratch>/cpu4 python -m pytest -p no:cacheprovider -p cpu4 -q -rfs \
    tests/unit/test_resources.py
SKIPPED [1] tests/unit/test_resources.py:902: more than 8 processors are needed
SKIPPED [1] tests/unit/test_resources.py:922: more than 16 processors are needed
SKIPPED [1] tests/unit/test_resources.py:943: more than 8 processors are needed
51 passed, 3 skipped in 25.42s
```

The three skips are those of CI. The fix is 4fe6461; f6bad51 merges
main's docs into it (base's SME list, PLAN.md section 6's heading).

On 8bfcdc1, the code of the fixes of review pass 4, under slot 2 taken by hand as
the base session asked after the restart of the app (`<scratch>/t8.sh`:
`flock` on slot 2 with `taskset -c 8-11`, the one heavy job of this
amendment not wrapped by the code, at the base session's word): the test
files of the gate's check "planted defects" with test_ops_gate.py and all
of test_gen_gate.py; test_resources.py and test_clean_clone.py as on 8 and
on 16 processors (plugins that make `os.cpu_count` return 8 or 16, review
J1); then the planted script. The two runs as on 8 and 16 processors went
to the script's own output, `<scratch>/t8.out`, kept in the scratch folder
only (review K7); each printed the time shown:

```
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py \
    tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py \
    tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py
178 passed in 133.28s (0:02:13)
$ PYTHONPATH=<scratch>/cpu8 python -m pytest -p no:cacheprovider -p cpu8 -q -rfs \
    tests/unit/test_resources.py tests/unit/test_clean_clone.py
SKIPPED [1] tests/unit/test_resources.py:950: more than 15 processors are needed
71 passed, 1 skipped in 49.13s
$ PYTHONPATH=<scratch>/cpu16 python -m pytest -p no:cacheprovider -p cpu16 -q -rfs \
    tests/unit/test_resources.py tests/unit/test_clean_clone.py
72 passed in 49.13s
$ bash docs/reports/ops-1.planted.sh
planted defects not caught: 0
```

The script planted 49 defects on 8bfcdc1, in a clone of it; the five of
review pass 4 follow, each named for the finding it plants (condensed as
above):

```
== planted: slots 2 and 3 run on the processors of slot 1 (review J6)
1 failed in 0.69s
caught
== planted: a job of the code that took its slot leaves its waiting note (review J2)
1 failed in 0.60s
caught
== planted: cancel keeps a note whose pid is another process's now (review J2)
1 failed in 0.57s
caught
== planted: cancel calls a note with no checkout a job of another checkout (review J3 a)
1 failed in 0.37s
caught
== planted: a job of hold names no checkout (review J3 c)
2 failed, 1 passed in 2.12s
caught
```

The plant of the pid used again now plants `if False:` for the test of the
start time (J2), and the run with nothing planted names the test of the
runs of CORE by the slot's processors, which plant 2 names, so the script
shows that test passing unplanted (J6).

### 10.4 On the machine

`specfirst doctor`'s lines of the lock, from the new code at 14:05:41 UTC,
with every slot held (`python -m specfirst.resources report`):

```
2026-12-09T14:05:41Z
982.0 GB free on the temporary folder; 435.9 GB free on the host drive C: of the WSL disk (registry); 14.2 GB of memory available
heavy lock slot 0 /run/lock/specfirst-heavy.lock (processors 0-3): held by pid 1173816: review, since 2026-12-09T14:03:43Z
heavy lock slot 1 /run/lock/specfirst-heavy.1.lock (processors 4-7): held by pid 1102027: gate issue-29 in specfirst-methods, since 2026-12-09T12:36:27Z
heavy lock slot 2 /run/lock/specfirst-heavy.2.lock (processors 8-11): held by pid 1127539 (flock), wrapped by hand; waiting by hand: pid 1136615
heavy lock slot 3 /run/lock/specfirst-heavy.3.lock (processors 12-15): held by pid 1183447 (flock), wrapped by hand
CORE lock /run/lock/specfirst-core.lock: free
```

Slot 2 was held by `flock` by hand, and a second `flock` waited for it by
hand: that one takes the slot before any job of the code, and the line
says so. Slot 3 was held by hand too; no one waited for it by hand.

`cancel`, on a job of this checkout that waited for a slot: the job in
the background, then `cancel` with a part of its name and with its name
(the lines after each command are its output; the last two lines are the
script's own checks):

```
$ python -m specfirst.resources hold ops-demo -- true &
heavy lock /run/lock/specfirst-heavy.lock: held by pid 1161759: clean-clone read-1d in specfirst-exam, since 2026-12-09T14:06:16Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 1102027: gate issue-29 in specfirst-methods, since 2026-12-09T12:36:27Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 1127539 (flock), wrapped by hand (1 waiting by hand, who take it before this job); heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 1183447 (flock), wrapped by hand; waiting up to 360 min
$ python -m specfirst.resources cancel ops-dem
no job named 'ops-dem' of this checkout holds or waits for a slot
exit 1
$ python -m specfirst.resources cancel ops-demo
stopped pid 1198897: ops-demo, waiting for a slot, in specfirst-ops; and every process under it
exit 0
the job's exit: 143 (143 is SIGTERM)
its note is removed
```

That is the code of 6573d16. From review J3 the line reads "SIGTERM sent
to pid ...: ...; and to every process under it", since the job may still
be ending.

`cancel` in use, at 18:05 UTC: the clean-clone gates ops-1 and gen-1a of
f6bad51 were stopped once review pass 4 asked for changes (10.8), by the
code of f6bad51; then doctor's lines 20 seconds later (`<scratch>/stop6.sh`):

```
$ python -m specfirst.resources cancel 'clean-clone ops-1' --holder
stopped pid 1466615: clean-clone ops-1, holding slot 3 (/run/lock/specfirst-heavy.3.lock), in specfirst-ops; and every process under it
exit 0
$ python -m specfirst.resources cancel 'clean-clone gen-1a' --holder
stopped pid 1466616: clean-clone gen-1a, holding slot 1 (/run/lock/specfirst-heavy.1.lock), in specfirst-ops; and every process under it
exit 0
heavy lock slot 0 /run/lock/specfirst-heavy.lock (processors 0-3): held by pid 1191549: clean-clone read-1d in specfirst-read, since 2026-12-09T17:51:28Z
heavy lock slot 1 /run/lock/specfirst-heavy.1.lock (processors 4-7): held by pid 1472067: gate, since 2026-12-09T18:05:48Z
heavy lock slot 2 /run/lock/specfirst-heavy.2.lock (processors 8-11): held by pid 1482867 (flock), wrapped by hand
heavy lock slot 3 /run/lock/specfirst-heavy.3.lock (processors 12-15): held by pid 1482804 (flock), wrapped by hand
CORE lock /run/lock/specfirst-core.lock: free
```

Before the cancel, doctor had named pid 1482804 as waiting by hand for
slot 3; it took slot 3 when ops-1 let it go, as the waiting line says. A
gate of another checkout took slot 1; its note names no checkout (code of
before this amendment). Each stopped script ran its trap: its log ends
"copied: the clone's build/gates/<wp>/ to build/gates/<wp>/clone/ here"
and "clone deleted: /tmp/specfirst-clean-...".

### 10.5 The gates on a clean clone

`scripts/clean_clone_gate.sh <wp> "" <commit>` for the three gates the
change touches, each taking its slot itself (the log of each is the
script's whole output):

| commit | gate | slot | unit tests | other checks | result | log |
|---|---|---|---|---|---|---|
| `b92ba4e` | ops-1 | slot 2 | 2412 passed, 91 deselected (1603.5 s) | 8 of 8 | GATE ops-1: PASS | build/second.ops-1.out (not kept) |
| `b92ba4e` | gen-1a | slot 3 | 2412 passed, 91 deselected (1621.3 s) | 8 of 8 | GATE gen-1a: PASS | build/second.gen-1a.out (not kept) |
| `b92ba4e` | base-0 | slot 2 | 2412 passed, 91 deselected (2198.3 s) | 7 of 7; evidence tests 547.2 s | GATE base-0: PASS | build/second.base-0.out (not kept) |
| `f6bad51` | ops-1, gen-1a | slots 3 and 1 | - | - | stopped by `cancel` (10.4) when review pass 4 asked for changes | - |
| `8bfcdc1` | ops-1 | slot 1 after 61 min | 2412 passed, 91 deselected (1022.8 s) | planted defects: 149 passed, 35 acceptance tests named | GATE ops-1: PASS | docs/reports/ops-1.second.ops-1.gate.log |
| `8bfcdc1` | gen-1a | slot 1 after 21 min | 2412 passed, 91 deselected (1048.4 s) | CDISC CORE 1203.4 s, 10 seeds, 0 unexplained | GATE gen-1a: PASS | docs/reports/ops-1.second.gen-1a.gate.log |
| `8bfcdc1` | base-0 | slot 0 after 39 min | 2412 passed, 91 deselected (1124.5 s) | 7 of 7; evidence tests 282.9 s | GATE base-0: PASS | docs/reports/ops-1.second.base-0.gate.log |

b92ba4e's logs were not copied into docs/reports/: CI failed on it, and
its code is not the final one. Each log of 8bfcdc1 names the commit
(`commit:     8bfcdc1d0c2b88fd37630c0ce8258fc653530f9e`), and its line of
the result, before the four lines of the script's cleanup, reads:

```
clean clone gate ops-1: PASS (clone: /tmp/specfirst-clean-TIOErI/specfirst)
clean clone gate gen-1a: PASS (clone: /tmp/specfirst-clean-wHKqzI/specfirst)
clean clone gate base-0: PASS (clone: /tmp/specfirst-clean-Or5JCv/specfirst)
```

Main then moved to 4c86b7c (issue-32, survival methods: src/, tests/,
r/specfirstr/, standard/methods/, env/engines.json, with CLAUDE.md,
CHANGELOG.md and docs/). Its merge, `798e6a3`,
conflicted in docs/lessons.md only; src/specfirst/gates.py, which both
sides change, merged without a conflict, and nothing in src/ or tests/
conflicted. As the base session set for that case, `make lint`, `make
ascii` and `make test` on the merge keep the gates. Lint and ASCII on
798e6a3 (`<scratch>/mt.sh`):

```
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1447 files checked, 0 with non-ASCII bytes
```

Its `make test`, queued under `hold` as `make-test ops`, was stopped by
`cancel` before it took a slot, when the base session asked for a change
of a test (10.9): the whole suite runs instead in the clean-clone gate
ops-1 on the final commit (10.9).

```
$ python -m specfirst.resources cancel "make-test ops"
SIGTERM sent to pid 205894: make-test ops, waiting for a slot, in specfirst-ops; and to every process under it
exit 0
```

### 10.6 `make hooks` in every worktree

The base session asked whether `core.hooksPath scripts/hooks` could be set
once in the shared repository for every worktree, including branches that
do not carry the hook. `docs/reports/ops-1.hooks-worktrees.sh` answers it
in a scratch clone with linked worktrees, under Windows git:

```
$ bash docs/reports/ops-1.hooks-worktrees.sh
git: git version 2.49.0.windows.1; core.hooksPath in the scratch clone: scripts/hooks
core.hooksPath in the repository of this file: (not set)

== wt-hook at 6573d16: scripts/hooks/pre-push present
pre-push: no specfirst environment for this checkout (run make install): the push is stopped
pre-push: git push --no-verify skips this hook; CI runs the same scan
error: failed to push some refs to '<scratch>/remote.git'
exit 1
-- the same from a subfolder (docs/)
pre-push: no specfirst environment for this checkout (run make install): the push is stopped
pre-push: git push --no-verify skips this hook; CI runs the same scan
error: failed to push some refs to '<scratch>/remote.git'
exit 1

== wt-nohook at 3ab42dc: scripts/hooks/pre-push absent
To <scratch>/remote.git
 * [new branch]      HEAD -> wt-nohook
exit 0
-- the same from a subfolder (docs/)
To <scratch>/remote.git
 * [new branch]      HEAD -> wt-nohook-sub
exit 0
```

The relative path runs the hook of each worktree's own branch, also from
a subfolder; a branch from before the hook (859570a) pushes with no hook.
The hook stops a push in a checkout with no environment. On the machine,
of the 17 checkouts, one branch had no hook (track/gen) and one checkout
had the hook but no environment (specfirst-phmpt); the other 15 had an
environment that loads `specfirst.pushcheck`. That count was made by a
scratch script that listed the folder above the checkouts; it was
deleted when the base session ruled out listing that folder the same
day, so its command is not shown. `git worktree list --porcelain | grep
-c '^worktree '` gave 17 at 18:12 UTC.

The base session set `core.hooksPath scripts/hooks` in the shared
repository on 2026-12-09, on this track's answer, and told phmpt to run
`make install` first; a dry run of a push from track/base ran the hook.
It had answered on 2026-12-07 that it runs `make hooks` once ("For the
owner", item 1). ADR-034's header leaves when to set it to the owner.
The base session's answer to review J8: it set it under the owner's
standing delegation of this wave ("decide by recommendation",
2026-12-07), not on a word of the owner's about the hook; it records that
in docs/state/base.md and in the owner's report, so that the owner can
keep the setting or undo it.
This branch's next push, `git push origin track/ops`, printed the hook's
line "pushcheck: push to origin: 3 commits, 24 files, 772 lines scanned;
0 findings".

The first form of the script pushed to the clone's `origin`, which was the
shared repository, not the scratch remote beside it: two branches with a
test commit were written there and deleted a minute later; GitHub never
had them (lesson 156). The script sets `origin` now, and from review J7
checks the URL a push uses (`git remote get-url --push origin`) before
each push and deletes its scratch folder on any exit. On f6bad51 with
that change, after the base session had set the hook path: the same
result, the line "core.hooksPath in the repository of this file:
scripts/hooks", and no scratch folder or branch left.

### 10.7 The measurement behind four slots

The amendment's third bullet ("With all four slots held ...") comes from
the sampler of section 9 (docs/reports/ops-1.sampler.py) on slot 0, every
3 seconds for 2 hours from 04:56 UTC on 2026-12-09, while slot 0 held the
gate of std-2d, slot 1 the gate gen-1a of 6ec672d (9.8), and slots 2 and
3 jobs by hand. Its summary (`<scratch>/four/summary.txt`):

```
units: GB = 1000^3 bytes, as specfirst.resources counts them (lesson 119)
samples: 2327, every 3 s, from 2026-12-09T04:56:34Z; 32 processors, MemTotal 16.63 GB
lowest MemAvailable: 7.16 GB at 2026-12-09T06:04:05Z (holder: 659513 bash scripts/clean_clone_gate.sh std-2d; its tree PSS 1.02 GB)
```

The median, swap and processors, from its samples.csv:

```
$ python - four/samples.csv    # min, median, swap, busy; the samples under 8 GB
samples 2327 2026-12-09T04:56:37Z 2026-12-09T06:56:36Z
min 7.16 ['2026-12-09T06:04:02Z', '2026-12-09T06:04:05Z'] median 12.45
swap max 0.02 busy max 10.5
under 8 GB: [('2026-12-09T06:03:59Z', '7.94'), ('2026-12-09T06:04:02Z', '7.16'), ('2026-12-09T06:04:05Z', '7.16')]
```

The sampler follows slot 0's tree only, so its count of CORE runs is 0 in
every row: it does not show that gen-1a ran CORE at 06:04 (review J5).
That comes from gen-1a's log (docs/reports/ops-1.merge.gen-1a.gate.log)
and the table of 9.8: the gate ended at 06:09:48, and its checks after
CDISC CORE took 4.9 s (controlled terms 1.9 s, probes 2.6 s, ASCII 0.4
s), so the 2317.0 s of CORE ran from about 05:31 to 06:09, over 06:04.
The exact command line of that sampler run was not kept.

### 10.8 Review and CI

Review pass 4 (docs/reports/ops-1.review.md), a fresh context, of
f6bad51: signed on the condition that CI of f6bad51 and the three gates
pass on it, with eight findings, none blocking. What was done with each:

- J1, the tests of the processors one processor too strict, and the test
  of the clean-clone script unchanged (pass 3's H1 half done): fixed in
  8bfcdc1 (10.1). It was a fault of this change: from it the gate ops-1
  could not pass on a machine of 9 to 16 processors.
- J2, a waiting note left by a job ended by a signal, and no test of its
  removal: `cancel` removes a note whose pid is another process's now; a
  test holds that a job that took its slot leaves no note, with a plant;
  the words of 10.1. The rest is under "Not done".
- J3, three lines that said less than they knew: fixed (10.1).
- J4, `cancel` reads the tree once: under "Not done".
- J5, output quoted without its command: the commands in 10.2 and 10.3,
  and 10.7 for the measurement of four slots.
- J6, the baseline of the planted script, and a test no plant named: the
  baseline runs the test of CORE's runs by the slot; five plants more,
  49 in all (10.3).
- J7, the hooks script checked the fetch URL and had no trap: fixed
  (10.6).
- J8, who set `core.hooksPath`: answered by the base session (10.6).

The gates of f6bad51 were stopped when the findings came (10.4) and run
again on 8bfcdc1 (10.5). The reviewer's check of the fixes, in the same
file: signed of 8bfcdc1 on the condition that the three gates pass on it
and the planted run ends "planted defects not caught: 0", as they did
(10.3, 10.5). One new point, not blocking, is under "Not done".

CI (the job `checks` runs the unit tests without R and the cache; the
job `pushcheck` the scan):

| Commit | Run | checks | pushcheck |
|---|---|---|---|
| `b92ba4e` | 48343528401 | failure: 1 failed, 2383 passed (lesson 157) | success |
| `f6bad51` | 48364198674 | success: 2384 passed, 28 skipped, 91 deselected | success |
| `8bfcdc1` | 48371544775 | success: 2384 passed, 28 skipped, 91 deselected | success |
| `798e6a3` | 48473443002 | success: 2402 passed, 36 skipped, 96 deselected | success |
| `7fd9a44` | 48474567139 | success: 2402 passed, 36 skipped, 96 deselected | success |

### 10.9 After the review: a test that read a changing disk, and main's docs

The base session, 2026-12-10: catalog4's gate read-2b failed on d00e0aa
(a merge commit of track/catalog4) on one test of this track,
test_free_bytes_asks_the_nearest_folder_that_exists, with `assert
983389995008 == 983389990912`. The test compared two live readings of the
free bytes of /tmp, for a folder not yet made, three levels below
pytest's folder of the test, and for that folder, the nearest one that exists,
and other jobs wrote to /tmp between the two calls. 44b08f3: the test
replaces `os.statvfs`, and holds the folder that `free_bytes` asked and
the bytes it gives back; ops-1.planted.sh plants a `free_bytes` that asks
the path itself (`while False:` for the walk up to the nearest folder that
exists), 50 plants in all; lesson 158. The test alone, on the fix:

```
$ python -m pytest -p no:cacheprovider -q -rfs \
    "tests/unit/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists"
1 passed in 3.15s
$ python -m specfirst.lessons --against origin/main
lessons: 158 rows, numbered 1 to 158, and none of the new ones is on origin/main
```

Main then moved by docs only to 2ef068f (docs/state/sme-review.md,
docs/state/base.md, docs/reports/sme-review.review.md); its merge,
`7fd9a44`, had no conflict. The final code is 7fd9a44: since 8bfcdc1, main's
4c86b7c and 2ef068f, the lesson numbers and the test of 44b08f3. On it,
under one `hold` (`<scratch>/fin_inner.sh`), the base session's checks of
a merge, the test files of the gate ops-1 and the planted script; then the
clean-clone gate ops-1, which runs the whole suite on a clean clone:

```
$ python -m specfirst.resources hold ops-final -- bash <scratch>/fin_inner.sh
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 27 min (slot 1, processors 4-7)
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
== exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1450 files checked, 0 with non-ASCII bytes
== exit 0
$ python -m specfirst.lessons --against origin/main
lessons: 158 rows, numbered 1 to 158, and none of the new ones is on origin/main
== exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
== exit 0
$ python -m pytest -p no:cacheprovider tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
130 passed in 141.94s (0:02:21)
== exit 0
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py \
    tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py \
    tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py
178 passed in 130.60s (0:02:10)
== exit 0
$ bash docs/reports/ops-1.planted.sh > build/final.planted.out
== exit 0
$ head -n 1 build/final.planted.out; grep -c "^caught$" build/final.planted.out; tail -n 1 build/final.planted.out
clone at 7fd9a44; python: Python 3.12.3
50
planted defects not caught: 0
```

The clean-clone gate ops-1 on 7fd9a44 first waited for a slot from 05:30
UTC on 2026-12-10, until Windows Update restarted the machine at 01:31
local time; WSL and every waiting job ended, before it took a slot. It ran
again on 2026-12-11, once all four slots were free
(`<scratch>/rerun.sh`; log docs/reports/ops-1.final.ops-1.gate.log):

```
$ bash scripts/clean_clone_gate.sh ops-1 "" 7fd9a446ae95e958c14576511cad9823834f78c3
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
commit:     7fd9a446ae95e958c14576511cad9823834f78c3
gate ops-1 at commit 7fd9a446ae95e958c14576511cad9823834f78c3 (clean)
2438 passed, 96 deselected in 1159.36s (0:19:19)
149 passed in 32.86s
35 acceptance tests named, 0 problems
pushcheck: the tree of HEAD: 1 commit, 1449 files, 347865 lines scanned; 0 findings
PASS  environment          0.5 s
PASS  lint                 0.1 s
PASS  unit tests        1160.5 s
PASS  resources            0.0 s
PASS  planted defects     33.1 s
PASS  hook                 0.0 s
PASS  pushed tree          1.8 s
PASS  ASCII                0.0 s
GATE ops-1: PASS
clean clone gate ops-1: PASS (clone: /tmp/specfirst-clean-ZRO30V/specfirst)
```

Main moved by docs only again, to 14c3a6d (the same three files of the
base session); its merge, `ef2ef7c`, had no conflict, and both sides of
docs/state/base.md arrive whole (review K4). The base session's checks of
a docs-only merge on ef2ef7c, under `hold` (`<scratch>/mc_inner.sh`):

```
$ python -m specfirst.resources hold ops-merge4 -- bash <scratch>/mc_inner.sh
heavy lock /run/lock/specfirst-heavy.1.lock: taken (slot 1, processors 4-7)
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
== exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1450 files checked, 0 with non-ASCII bytes
== exit 0
$ python -m specfirst.lessons --against origin/main
lessons: 158 rows, numbered 1 to 158, and none of the new ones is on origin/main
== exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
== exit 0
$ python -m pytest -p no:cacheprovider tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
130 passed in 149.94s (0:02:29)
== exit 0
```

Main moved by docs only once more, to 93c7b87 (the same three files);
its merge, `61f56a1`, had no conflict, and both sides of
docs/state/base.md arrive whole. The same checks on 61f56a1, run directly
at the base session's word (they are light, and the job queued for a slot
was stopped with `cancel ops-merge5`):

```
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
== exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1451 files checked, 0 with non-ASCII bytes
== exit 0
$ python -m specfirst.lessons --against origin/main
lessons: 158 rows, numbered 1 to 158, and none of the new ones is on origin/main
== exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
== exit 0
$ python -m pytest -p no:cacheprovider tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
130 passed in 155.71s (0:02:35)
== exit 0
```

Review pass 5's conditions are met: gate ops-1 PASS on 7fd9a44 with its
planted defects check naming 35 acceptance tests and 0 problems, the
status in docs/state/base.md (K1), and main merged before the merge into
main (K4).

## 11. K2: the memory a test plants for a process it starts

Asked on 2026-12-11, after the merge of section 10 into main (40d4b1d):
fix K2 of review pass 5 on track/ops, with the gates and a review.

K2: test_clean_clone.py's
test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone read the
available memory in the test (A) and planted the floor of a clean clone
and the reserve of slot 1 at 0.7 A each; the script read memory again in
a process of its own (B). A B of 1.4 A or more let the script take slot
1, clone and exit 0. Rare, but a test of two live readings of a machine
other jobs use, the kind lesson 158 rules out. The test cannot replace a
function of the script's process, as the test of `free_bytes` replaces
`os.statvfs`: the script runs `python3 -m specfirst.resources`.

### 11.1 What changed

- e34ac27: main merged at c3ecbfc (read-1b and read-1c of track/score,
  the base session's documents), with no conflict. Nothing in env/, the
  Makefile, resources.py, the clean-clone script or their tests changed on
  main, so no `make install`; the lessons of this track were already on
  main, so none is renumbered. The full suite runs in the gate of 11.4.
- 629af26, `specfirst.resources`:
  - `memory_source()`: `SPECFIRST_MEMINFO` names a file in the form of
    /proc/meminfo that `available_memory()` reads instead. Unset, it is
    /proc/meminfo, as before (and `vm_stat` on macOS).
  - Every message that gives memory then says so, "(SPECFIRST_MEMINFO)":
    the floors (`require`), the reserve of a slot after the first
    (`_slot_memory`) and doctor (`report`); from 2b47720 also the line of
    a slot taken, "memory from PATH (SPECFIRST_MEMINFO)", the only line
    `hold` and `lock` print when a slot is free at once (L2 of review pass
    6). A variable left set by mistake shows in every log.
  - A named file that cannot be read, is not ASCII text (from 2b47720, L1
    of review pass 6) or has no line `MemAvailable: <n> kB` is `Refused`
    with the reason: neither the machine's memory nor no check of memory
    instead. With two slots or more the job reads it when it starts
    (`_settings`), with the reserve and the floor, before any slot is
    taken: the slot loop takes slot 1 before it asks the memory, and a
    `Refused` there would leave slot 1 held by a caller's open file, as the
    clean-clone script's (`acquire` closes the files it opened itself).
    Doctor prints the reason and does not fail.
- The test plants 1 GB in the script's process: the floor and the reserve
  0.72 GB each, 1.44 GB needed. It asserts the whole line, numbers
  included: `heavy lock .../heavy.1.lock: free, but 1.0 GB of memory
  available (SPECFIRST_MEMINFO), 1.44 GB needed with the reserve of 0.72
  GB of slot 1 (SPECFIRST_SLOT_RESERVE); waiting for slot 0`. On the
  machine's own memory slot 1 would be taken, so a script that ignores
  the variable fails it.
- tests/conftest.py clears a stray `SPECFIRST_MEMINFO` for every test.
- test_resources.py: test_a_planted_memory_is_read_and_named (the reading,
  the note in the floor, the refusal, doctor, slot 1 let go and, from
  2b47720, slot 0 taken; unset, the machine's file again) and
  test_a_planted_memory_that_gives_no_number_refuses_the_job_at_once (a
  missing file, one without a line `MemAvailable: <n> kB` and, from
  2b47720, one with a byte order mark: `require`, `acquire` with slot 0
  free and no slot file made, doctor).
- Six plants in docs/reports/ops-1.planted.sh on 629af26, 56 in all; two
  more on 2b47720 for L1 and L2, 58 in all. The first ignores the
  variable, which is the code before 629af26 for the test of K2: there
  the test fails, as it must (rule R5).
- Lesson 158's check names this test as well: a process the test starts
  reads the memory the test planted.
- ADR-034, decision 1: one bullet beside `SPECFIRST_FLOORS` names
  `SPECFIRST_MEMINFO` (the tests), as the ADR already names
  `SPECFIRST_HEAVY_PIN=0` and `SPECFIRST_HEAVY_LOCK` (L3 of review pass 6;
  629af26 had left the ADR as it was). It describes a variable for tests,
  and changes no decision; the base session is told before the merge.

### 11.2 The checks on 629af26

Under one slot of the code (`python -m specfirst.resources hold ops-k2`),
in the worktree, on 2026-12-11 (build/k2.checks.out, condensed: the
waiting line and pytest's dots are left out):

```
heavy lock /run/lock/specfirst-heavy.lock: taken after 21 min (slot 0, processors 0-3)
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
== exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1743 files checked, 0 with non-ASCII bytes
== exit 0
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
== exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
== exit 0
$ python -m pytest -p no:cacheprovider tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
131 passed in 171.53s (0:02:51)
== exit 0
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py
181 passed in 142.60s (0:02:22)
== exit 0
$ bash docs/reports/ops-1.planted.sh > build/k2.planted.out
56
planted defects not caught: 0
== exit 0
```

The six plants of K2 (build/k2.planted.out; the script clones 629af26):

```
== planted: SPECFIRST_MEMINFO is not read: memory is the machine's (K2)
2 failed in 1.10s
caught

== planted: slot 1's message does not say the memory was planted (K2)
2 failed in 3.11s
caught

== planted: a planted memory file that cannot be read gives the machine's memory, or none (K2)
1 failed, 1 passed in 0.49s
caught

== planted: a planted memory file without MemAvailable leaves memory unchecked (K2)
1 failed, 1 passed in 0.52s
caught

== planted: slot 1's memory is not read when the job starts, but with the slot taken (K2)
2 failed in 0.46s
caught

== planted: doctor fails on a planted memory that gives no number (K2)
2 failed in 0.56s
caught

planted defects not caught: 0
```

The two plants with "1 failed, 1 passed" each break one of the two cases
of the parametrized test, a file that cannot be read and one without
MemAvailable; the other case is the passing one.

### 11.3 Review pass 6, and its fixes in 2b47720

Review pass 6 (docs/reports/ops-1.review.md) signed b17249e, code of
record 629af26, on the condition of the gate ops-1, with four findings,
none blocking:

- L1: a file SPECFIRST_MEMINFO names that is not ASCII (a byte order
  mark, as PowerShell writes) raised UnicodeDecodeError: doctor,
  `require` and `hold` crashed with a traceback. Fixed in 2b47720: it is
  `Refused`, "is not ASCII text"; unset, a /proc/meminfo that is not ASCII
  still raises, as before.
- L2: `hold` and `lock` print only the line of the slot taken, so a
  variable left set did not show there (the reviewer took slot 1 of a
  scratch lock in /tmp, not the machine's, on 1000 GB planted). Fixed in
  2b47720: that line names the file.
- L3: ADR-034 should name the variable, as it names the other variables
  of the tests. Done (11.1).
- L4, wording: the test's comment and its planted MemTotal; "has no line
  MemAvailable" also for a line not in kB (now "has no line
  'MemAvailable: <n> kB'"); "would leave the slot held" is true of a
  caller's open file only; 11.2's block was condensed without saying so.
  All four fixed.

The reviewer also records an incident of its own: one command started
the whole unit suite in the worktree without a slot, for about 215 s,
before it stopped it; nothing was left behind.

The gate ops-1 on 629af26, still waiting for a slot, was stopped with
`python -m specfirst.resources cancel "clean-clone ops-1"` ("SIGTERM sent
to pid 522328: clean-clone ops-1, waiting for a slot, in specfirst-ops;
and to every process under it"), since 2b47720 is the new code of record.

The checks on 2b47720, as in 11.2, queued at 16:07 UTC and run from 17:12
(build/k2b.checks.out, condensed the same way). The worktree was then at
46ff267, whose code is 2b47720's: `git diff --stat 2b47720 46ff267`
names docs/decisions/ADR-034.md, docs/reports/ops-1.md and
docs/reports/ops-1.review.md only (6, 91 and 475 lines), and nothing the
checks or the planted script run.

```
heavy lock /run/lock/specfirst-heavy.lock: taken after 65 min (slot 0, processors 0-3)
$ make lint
. scripts/env.sh && python -m ruff check .
All checks passed!
== exit 0
$ make ascii
. scripts/env.sh && python -m specfirst.asciicheck
ASCII check: 1743 files checked, 0 with non-ASCII bytes
== exit 0
$ python -m specfirst.lessons --against origin/main
lessons: 179 rows, numbered 1 to 179, and none of the new ones is on origin/main
== exit 0
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
== exit 0
$ python -m pytest -p no:cacheprovider tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py -q
131 passed in 155.40s (0:02:35)
== exit 0
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tests/unit/test_gen_gate.py
182 passed in 131.83s (0:02:11)
== exit 0
$ bash docs/reports/ops-1.planted.sh > build/k2b.planted.out
58
planted defects not caught: 0
== exit 0
```

The eight plants of K2 and of L1 and L2 (build/k2b.planted.out, which
begins "clone at 46ff267; python: Python 3.12.3": the script clones the
HEAD of the moment it starts, the same code as 2b47720, above; with
nothing planted, "160 passed in 37.36s"):

```
== planted: SPECFIRST_MEMINFO is not read: memory is the machine's (K2)
2 failed in 1.31s
caught

== planted: slot 1's message does not say the memory was planted (K2)
2 failed in 3.48s
caught

== planted: a planted memory file that cannot be read gives the machine's memory, or none (K2)
1 failed, 2 passed in 0.58s
caught

== planted: a planted memory file without MemAvailable leaves memory unchecked (K2)
1 failed, 2 passed in 0.59s
caught

== planted: slot 1's memory is not read when the job starts, but with the slot taken (K2)
3 failed in 0.59s
caught

== planted: doctor fails on a planted memory that gives no number (K2)
3 failed in 0.66s
caught

== planted: a planted memory file that is not ASCII crashes the job and doctor (L1 of pass 6)
1 failed, 2 passed in 0.71s
caught

== planted: a slot taken does not say the memory was planted (L2 of pass 6)
1 failed in 1.76s
caught

planted defects not caught: 0
```

The parametrized test now has three cases (a missing file, no line
`MemAvailable: <n> kB`, a byte order mark), so a plant that breaks one
case reads "1 failed, 2 passed", and one that breaks all, "3 failed".
The other 50 plants are caught as on 629af26; 58 of 58 in all.

### 11.4 The gate on a clean clone

`bash scripts/clean_clone_gate.sh ops-1 "" 2b47720fae8cdaee12f920ec365eeeac8fd953b4`,
queued at 17:31 UTC after the checks, ended at 18:50 UTC with exit 0
(build/k2b.ops-1.out; the gate's own log is
docs/reports/ops-1.k2.ops-1.gate.log):

```
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 45 min (slot 1, processors 4-7)
commit:     2b47720fae8cdaee12f920ec365eeeac8fd953b4
doctor: ok
fetch: every pin verified
gate ops-1 at commit 2b47720fae8cdaee12f920ec365eeeac8fd953b4 (clean)
2747 passed, 96 deselected in 1664.80s (0:27:44)
153 passed in 37.10s
35 acceptance tests named, 0 problems
pushcheck: the tree of HEAD: 1 commit, 1743 files, 401072 lines scanned; 0 findings
ASCII check: 1743 files checked, 0 with non-ASCII bytes
PASS  environment          0.6 s
PASS  lint                 0.1 s
PASS  unit tests        1666.2 s
PASS  resources            0.0 s
PASS  planted defects     37.4 s
PASS  hook                 0.0 s
PASS  pushed tree          2.2 s
PASS  ASCII                0.0 s
GATE ops-1: PASS

clean clone gate ops-1: PASS (clone: /tmp/specfirst-clean-VpobR8/specfirst)
clone deleted: /tmp/specfirst-clean-VpobR8
```

The full suite of the clone (2747 tests) is the code merge's rule of a
full `make test`; it holds the merge of main at c3ecbfc (e34ac27) as
well. Main has not moved since (fetched at 19:00 UTC).

### 11.5 Review of the fixes, and CI

A fresh-context reviewer checked 2b47720 against L1 to L4
(docs/reports/ops-1.review.md, "Check of the fixes (2b47720)") and signed
4b8d49d, code of record 2b47720, on conditions. Each, and how it is met:

- build/k2b.checks.out shows every check exiting 0: so (11.3).
- build/k2b.planted.out begins "clone at 2b47720" and ends "planted
  defects not caught: 0" with 58 of 58 caught: 58 of 58 caught and 0 not
  caught, but it begins "clone at 46ff267". 46ff267 is 2b47720 with the
  two documents commits of the review on top, which change no file the
  script runs (11.3). The condition is met in substance, not to the
  letter; the base session is told so before the merge.
- The clean-clone gate ops-1 on 2b47720 passes, naming 35 acceptance
  tests, 0 problems: so (11.4).
- The three placeholders of this section are filled from those outputs
  and the review: this commit.
- docs/state/base.md brought up to date before the merge (M3): this
  commit.

Its findings, none blocking:

- M1: ADR-034's new bullet said a file that gives no number refuses the
  job before any slot is taken; that holds with two slots or more (with
  `SPECFIRST_HEAVY_SLOTS=1`, gate and build take slot 0 and `require`
  then refuses; `hold` reads no memory). Fixed in 46ff267 in the ADR, and
  in docs/state/base.md in this commit.
- M2: in 11.3, the slot the reviewer took on 1000 GB planted was slot 1 of
  a scratch lock in /tmp; in 11.1, the line of the slot taken is the only
  one when a slot is free at once. Fixed in 46ff267.
- M3: docs/state/base.md named 629af26 and 56 plants. Fixed in this
  commit.

CI of 46ff267 (code of 2b47720), pushed at 18:52 UTC: workflow ci, run
48852132585, success (jobs pushcheck and checks); workflow reader, run
48852132582, success. CI of main at c3ecbfc: ci, reader and pages
success.

## Not done, and limits

- The CI job on GitHub is shown passing. Its failing case is the unit test
  on a planted event file: a planted path is not pushed to a public
  repository to see a job fail.
- `core.hooksPath` was not set in the shared repository until 2026-12-09:
  until then no push from this machine ran the hook, and the CI job was
  the only check. The base session set it that day (section 10.6). A
  worktree whose branch predates the hook (859570a) runs none until it
  merges main.
- Item 4 of issue #49 (an exported kit) waits for `specfirst kit export`.
  `specfirst pushcheck folder DIR` is ready for it; the check of the pins
  is not built.
- macOS: the reading of available memory from `vm_stat` is tested on a
  sample of its output and was never run on a Mac.
- Commit messages are not scanned. Test suites and generator runs do not
  take the lock in code (`python -m specfirst.resources hold JOB -- CMD`).
- The floors are low guards, not measurements of what each gate needs.
- From the review: GIT_CONFIG_COUNT and its GIT_CONFIG_KEY_<n> and
  GIT_CONFIG_VALUE_<n> are not removed for the tests (`specfirst.paths`
  does not export them). The WSL and Git Bash form of a drive's `Users`
  folder, and a `home` folder, are not anchored to the start of a path, so
  a one-letter folder before `users` counts too; no tree scanned holds one.
  A commit that adds a real name to the allow-list passes with a note
  (F4). A gate that is refused or waits for the lock writes no line in
  progress.jsonl (F9). A scan run from a checkout older than the commits it
  reads may report the files of a kit folder whose kit.yaml it cannot parse
  (F11).
- The amendment (review pass 3, G6): the interim form by hand of slot 1
  before this merge, `flock /run/lock/specfirst-heavy.1.lock taskset -c
  4-7 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.1.lock CMD`,
  still works with this code, but the variable renames the slots: doctor
  calls that file slot 0, and a job under it that asks for a slot of its
  own creates `specfirst-heavy.1.1.lock` as slot 1. After the merge the
  rule is `python -m specfirst.resources hold JOB -- CMD`, or gate, build
  and the clean-clone script by themselves. The interim slot 2 by hand
  (`specfirst-heavy.2.lock`, processors 8 to 11, with the variable) was
  known to no code until the second amendment: from it, slots 2 and 3 are
  slots of the code (section 10).
- The sampler follows one lock file: a job in slot 1 is not seen by a
  sampler of slot 0. The lock of CORE is re-entered per process, not per
  thread; threads that run CORE take it once around all of them (G7). The
  tests of the processors need 8 processors (16 for slots 2 and 3) and are
  skipped on a smaller machine, as on CI. The gate ops-1 counts a skip as
  a failure, so from the second amendment it needs a machine of 16
  processors or more (review J1 of pass 4; this one has 32).
- From review pass 3, part 2, not blocking:
  - H1: two tests of the processors asserted more than 8 processors; on a
    machine of exactly 8 they failed. Done in the second amendment, after
    review J1 of pass 4 found the test of the clean-clone script unchanged
    and the new bounds one too strict: they run from 8 processors
    (section 10.1).
  - H2: a wait in the test process lasts 120 s at most, but the jobs a
    test starts in a subprocess (`environment()`, the fixture of the
    clean-clone script) have no SPECFIRST_HEAVY_WAIT and are bounded only
    by the test's timeout of 20 to 120 s; a job whose timeout passed is
    not killed. It waits on a lock file of the test, never on a slot of
    the machine.
  - H4: `gen.gate.core_workers` counts the processors of the machine
    (32), not those of the job's slot (4); memory alone held CORE to two
    runs. Done in the second amendment: it counts the slot's (section
    10.1).
- ADR-034's amendment says "3000 MB" a run of CORE; the constant is in
  MiB (3.15 GB). Corrected by item 6 of the second amendment.
- A job that waits by hand (`flock` without `-n`) sleeps in the kernel
  and is woken the moment the slot is let go. A job of the code does the
  same on slot 0 only (5 s at a time, item 2 of the amendment); slot 1 it
  asks every 5 s (`SLOT_POLL_S`) with `flock -n`, so it never wins slot 1
  against a waiter by hand. In the interim this happened to the gates of
  9.8: gen-1a waited for either slot from 03:31 UTC; slot 1 came free at
  04:15:01 and went to a job queued by hand at 04:11:56. The rule (no
  `flock` by hand) ends it, and from the second amendment `specfirst
  doctor` and the waiting line name the waiters by hand (lesson 155,
  section 10). Among jobs of the code, a slot after the first goes to the
  first that asks after it is let go, not to the one that waited longest
  (lesson 108).
- From review pass 4 (section 10.8), not changed:
  - J4: `cancel` reads the process tree once, then signals it. A process
    that a member starts in that time (about 2 ms) is not signalled, and
    when its parent has ended it runs on outside any slot. A process that
    a step left behind earlier (adopted by init) is not under the job
    either. Not seen in three trials of the reviewer's.
  - J2, in part: a job of the code ended by a signal from outside leaves
    its waiting note until a `cancel` of its name finds the process ended
    or its pid used again; /run/lock is emptied only when WSL restarts.
    doctor does not read the waiting notes, so nothing is reported wrong
    meanwhile.
  - The check of the fixes: `_forget` removes a note when it still names
    the pid, without comparing the start time. A new job given the same
    pid between `cancel`'s read of the note and its removal (a window of
    about a millisecond) would lose its note: `cancel` could then not
    find that job, and nothing else reads the note.
- From review pass 5 (K2): test_clean_clone.py's
  test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone planted the
  floor and the reserve at seven tenths of memory read once by the test,
  and the script read memory again a second or two later; a rise of 40 %
  or more in that time (from 7.16 GB, the lowest seen in 10.7, to 10 GB)
  failed it. Fixed after the merge of section 10 into main: the test
  plants the memory the script reads (`SPECFIRST_MEMINFO`, section 11).

## For the owner

1. `core.hooksPath`: the base session answered on 2026-12-07 that
   `make install` does not call `make hooks` in this wave, and that it
   runs `make hooks` once. It set `core.hooksPath scripts/hooks` in the
   shared repository on 2026-12-09 (section 10.6).
2. GitHub push protection (a setting of the repository): recommended.
3. (Optional.) The commit `1ad238e` on main holds a Windows user folder name in two
   lines of docs/reports/read-2a.review.md. The tree no longer does. To
   remove it from the history, main would have to be rewritten and pushed
   by force, which changes every later commit ID that reports cite.
4. (Review finding F10.) Every commit of main and of this branch carries
   as author and committer a personal address, not a noreply one, and
   issue #49 asks for noreply only. The scan does not read author and
   committer. A noreply address in `user.email` is the owner's setting.
