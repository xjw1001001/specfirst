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
| Tests | tests/unit/test_resources.py, test_gate_progress.py, test_clean_clone.py, test_pushcheck.py, test_ops_gate.py: 117 tests |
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
that must then fail. Run under WSL at commit `f10dfaa`:

```
$ taskset -c 0-3 bash docs/reports/ops-1.planted.sh
clone at f10dfaa; python: Python 3.12.3

== nothing planted: tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py
117 passed in 16.41s

== planted: a job under its floor is not refused (issue #54)
4 failed in 0.97s
caught

== planted: the heavy lock is reported as taken and never taken (issue #54)
4 failed in 22.47s
caught

== planted: no line when a check starts (issue #54)
1 failed in 0.93s
caught

== planted: the scan reads every commit of the branch, not only what the push sends (issue #49)
3 failed in 0.55s
caught

== planted: a home folder with a name is no finding (issue #49)
2 failed in 0.73s
caught

== planted: the hook lets every push through (issue #49)
1 failed in 0.26s
caught

== planted: the CI job reads no commits of a push (issue #49)
1 failed in 0.19s
caught

== planted: the log writer is not ended after the wait (review finding N1)
2 failed in 60.71s (0:01:00)
caught

== planted: a step keeps the descriptor of the lock (review finding N1, the lock)
1 failed, 1 passed in 3.27s
caught

planted defects not caught: 0
```

The point "the lock is freed when its holder is killed" has no planted
defect of the code: the kernel frees a `flock` lock when the last
descriptor of its holder closes, and the test observes that.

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

(The runs are listed here when they have ended.)

## 8. CI

(The runs of the job `pushcheck` are listed here when they have ended.)

## Not done, and limits

- The CI job on GitHub is shown passing. Its failing case is the unit test
  on a planted event file: a planted path is not pushed to a public
  repository to see a job fail.
- `core.hooksPath` is not set in the shared repository. Until it is, no
  push from this machine runs the hook, and the CI job is the only check.
- Item 4 of issue #49 (an exported kit) waits for `specfirst kit export`.
  `specfirst pushcheck folder DIR` is ready for it; the check of the pins
  is not built.
- macOS: the reading of available memory from `vm_stat` is tested on a
  sample of its output and was never run on a Mac.
- Commit messages are not scanned. Test suites and generator runs do not
  take the lock in code (`python -m specfirst.resources hold JOB -- CMD`).
- The floors are low guards, not measurements of what each gate needs.

## For the owner

1. `core.hooksPath`: the base session answered on 2026-12-07 that
   `make install` does not call `make hooks` in this wave, and that it
   runs `make hooks` once, after the eight sessions of the wave have
   merged. That is what is built.
2. GitHub push protection (a setting of the repository): recommended.
3. (Optional.) The commit `1ad238e` on main holds a Windows user folder name in two
   lines of docs/reports/read-2a.review.md. The tree no longer does. To
   remove it from the history, main would have to be rewritten and pushed
   by force, which changes every later commit ID that reports cite.
