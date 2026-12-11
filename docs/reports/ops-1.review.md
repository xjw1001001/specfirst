# ops-1: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-07. Subject: `git diff ba9e1bb b13f0ca`
on `track/ops`. The commits are `3ab42dc`, `859570a`, `a249c20`, `f10dfaa`,
`ee212c1` and `6af2f83`, and `b13f0ca`. b13f0ca is the answer to F2, made
while this review ran; the subject moved to it on the coordinator's word.
File and line numbers are those of `b13f0ca`. Most of the review was done on
`6af2f83`; b13f0ca changes only the files named in "The fix b13f0ca" below.

## Scope and method

Read in full:
- CLAUDE.md, docs/decisions/ADR-034.md, docs/reports/ops-1.md;
- src/specfirst/resources.py and src/specfirst/pushcheck.py;
- scripts/clean_clone_gate.sh, scripts/hooks/pre-push and
  scripts/pushcheck-allow.txt;
- the changes to cli.py, gates.py, cdisccore.py, doctor.py, Makefile,
  .github/workflows/ci.yml, tests/conftest.py, docs/lessons.md and
  docs/state/base.md;
- the five test files and the three scripts of the report;
- docs/reports/clone-cleanup.review.md, for the form and for N1.

Commands. Windows git in the worktree, reading only:

```text
$ git log --oneline -8; git diff --stat ba9e1bb 6af2f83
25 files changed, 4366 insertions(+), 29 deletions(-)
$ git diff --stat f10dfaa 6af2f83      (the planted run of the report is at f10dfaa)
Makefile (make install no longer calls make hooks), a comment of the hook, docs only
$ for each of the 25 files: CR bytes, bytes above 0x7F, last byte of the blob at 6af2f83
checked 25 files; none with a CR, a high byte or a missing final LF
$ git ls-files -s scripts/hooks/pre-push scripts/clean_clone_gate.sh
100755 ... scripts/clean_clone_gate.sh; 100755 ... scripts/hooks/pre-push
$ git check-attr -a -- a.json a.jsonl a.yaml a.csv a.txt
text: auto, eol: lf for all (no -diff or binary attribute that would hide a
text file from the scan of a commit's patch)
$ git log --format='%ae|%ce' ba9e1bb | sort | uniq -c
342 commits, one identity (see F10)
$ git rev-parse --short origin/track/ops
6af2f83          (at the time; b13f0ca later)
$ git diff --stat 6af2f83 b13f0ca
9 files changed, 97 insertions(+), 1 deletion(-): CLAUDE.md, docs/lessons.md,
the three scripts of the report, scripts/clean_clone_gate.sh, tests/conftest.py,
tests/unit/test_clean_clone.py, tests/unit/test_ops_gate.py
$ for each of the 25 files of ba9e1bb..b13f0ca: CR bytes, bytes above 0x7F, last byte
checked 25 files; none with a CR, a high byte or a missing final LF; both scripts 100755
```

Under WSL. These are script files in `<scratch>`, each run as
`wsl -d Ubuntu-24.04 -u root -- bash <scratch>/rN.sh` with `. scripts/env.sh`
and `taskset -c 0-3`:

```text
$ python -m specfirst.pushcheck commits ba9e1bb..6af2f83
note: 859570afcc4f changes scripts/pushcheck-allow.txt: read what it allows
pushcheck: ba9e1bb..6af2f83: 6 commits, 37 files, 4385 lines scanned; 0 findings
$ python -m specfirst.pushcheck tree 6af2f83
pushcheck: the tree of 6af2f83: 1 commit, 1288 files, 265696 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1288 files checked, 0 with non-ASCII bytes
$ (no GIT_ variable in the environment) python -m pytest -p no:cacheprovider -q tests/unit/<file>
test_resources.py 32 passed in 13.27s; test_gate_progress.py 4 passed in 3.77s;
test_ops_gate.py 6 passed in 2.57s; test_pushcheck.py 64 passed in 6.40s;
test_clean_clone.py 11 passed in 16.95s     (117 at 6af2f83, as the report says)
$ python -m specfirst.pushcheck commits ba9e1bb..b13f0ca
note: 859570afcc4f changes scripts/pushcheck-allow.txt: read what it allows
pushcheck: ba9e1bb..b13f0ca: 7 commits, 46 files, 4482 lines scanned; 0 findings
$ python -m specfirst.pushcheck tree b13f0ca
pushcheck: the tree of b13f0ca: 1 commit, 1288 files, 265792 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1289 files checked, 0 with non-ASCII bytes     (this review file included)
```

The fix b13f0ca (`r9.sh`, no GIT_ location variable in the shell). The new
test of test_ops_gate.py runs on a copy of b13f0ca made with `git archive`
in `<scratch>`. In the planted copy, the loop of tests/conftest.py that
removes the variables is replaced by `pass`.

```text
== worktree at b13f0ca
test_ops_gate.py::test_a_test_run_never_writes_into_the_repository_that_git_variables_name
test_clean_clone.py::test_git_variables_of_the_caller_reach_no_repository
2 passed in 7.21s
== copy of b13f0ca, fixed
1 passed in 5.50s
== copy of b13f0ca, planted (the loop of tests/conftest.py taken out)
FAILED tests/unit/test_ops_gate.py::test_a_test_run_never_writes_into_the_repository_that_git_variables_name
1 failed in 6.37s
```

The scan of ops-1 on what the other tracks had pushed ahead of main at the
time of the review (`r6.sh`; the last line of each command):

```text
$ python -m specfirst.pushcheck commits origin/main..origin/track/<t>; ... tree origin/track/<t>
api       1 commit, 21 files: 0 findings      tree: 0 findings
base      4 commits, 4 files: 0 findings      tree: 0 findings
catalog4  1 commit, 2 files: 0 findings       tree: 0 findings
read      2 commits, 26 files: 0 findings     tree: 0 findings
real      2 commits, 37 files: 5 findings     tree: 19 findings
repo      6 commits, 49 files: 0 findings     tree: 0 findings
score     1 commit, 27 files: 1 finding       tree: 17 findings
std       1 commit, 17 files: 0 findings      tree: 0 findings
(gen has nothing ahead of main)
```

Every finding on real and score is of the kind "data file". The first is
`kits/cdiscpilot01: data file: no usable kit.yaml (...)`, and then every file
of that kit folder follows as "a tier ? kit folder holds kit.yaml, README.md
...". Both tracks change src/specfirst/kit.py (113 and 97 lines). `r7.sh`
runs the same scan with each track's own src. That src is extracted by
`git archive origin/track/<t> src` into `<scratch>`, with pushcheck.py of
6af2f83 added. The result:

```text
== track/real with its own src
pushcheck: origin/main..origin/track/real: 2 commits, 37 files, 4561 lines scanned; 0 findings
pushcheck: the tree of origin/track/real: 1 commit, 1289 files, 265735 lines scanned; 0 findings
== track/score with its own src
pushcheck: origin/main..origin/track/score: 1 commit, 27 files, 3110 lines scanned; 0 findings
pushcheck: the tree of origin/track/score: 1 commit, 1281 files, 264402 lines scanned; 0 findings
```

So the findings come from the kit parser of ops-1, which is older than
theirs. See F11.

A probe of `pushcheck.scan_line` on lines built at run time: `exp_scan.py`,
run with the environment of the checkout. Every path, address and host in it
is made of parts, as the tests do.

```text
(<name> stands for a name of 5 letters in the probe)
C:\Users\<name>\x                     -> host path
c:\users\<name>\x                     -> (nothing)
C:\USERS\<name>                       -> (nothing)
/mnt/c/users/<name>/x                 -> (nothing)
/home/<name>/x                        -> host path
\\wsl.localhost\<distro>\home\<name>\x (and the doubled form)
                                      -> UNC path; with the allow-list: (nothing)
//<host>/<share>/plan, smb://<host>/<share>  -> (nothing)
an address of 5 letters at a company domain  -> e-mail address: <5 characters>@<the domain, printed>
NoReply or x-noreply at a company domain     -> (nothing)
```

### An incident during this review

The first run of the test files (`r3.sh`) was made in a shell where
`eval "$(python -m specfirst.paths)"` had exported GIT_DIR and GIT_WORK_TREE
of this worktree. The `git` fixture of tests/conftest.py at 6af2f83 did not
clear them, so the `repo` fixture ran `git init` in the real git folder of
the worktree.
That re-initialisation wrote `core.worktree = /mnt/d/trial_work/specfirst-ops`
into the common config of the shared repository; its last write was at
2026-12-07 23:20:24 UTC. Its `git add` and `git commit` then ran against this
worktree. The commit failed (nothing to commit), but the index and
COMMIT_EDITMSG of the worktree were rewritten.

Windows git in the main checkout then failed on every command (`fatal: Invalid
path '/mnt'`). In the linked worktree specfirst-ops, Windows git still found
its top level and gave a clean status; no other worktree was tried. Checked
with Windows git afterwards, reading only:
- no new commit and no new reflog entry on track/ops;
- the worktree is clean;
- no ref is authored by the test identity;
- main is unchanged at ba9e1bb and the URL of origin is unchanged;
- no branch named by a test (track/x, track/new) exists.

The fixture `remote`, which would `git remote add origin` and `git push`,
never ran, because `repo` failed first. That run's results (4 errors, 11
failures, and test_pushcheck stopped) are void. The results above come from a
shell with no GIT_ variable. My attempt to remove the key was refused by the
permission system; the coordinating session removed it. This is finding F2,
answered by b13f0ca.

No gate, clean-clone run, kit build, generator run or CORE was started, and
the heavy lock of the machine was not taken. No git setting was changed by me.

## Findings

### F1 (blocking): a Windows user folder in another case passes the scan

`HOST_PATH` (src/specfirst/pushcheck.py:110-111) matches `Users` and `home`
in their case only, and so does the cheap first test `_TRIGGER` (lines
151-153). Windows paths are case-insensitive, and so is a Windows drive
mounted under WSL. As the probe above shows, these pass the hook and the CI
job: `c:\users\<name>`, `C:\USERS\<name>` and `/mnt/c/users/<name>`. A Python
`os.path.normcase` gives the first form, and an agent can type the last one
from WSL. All three name the same folder on this machine as the form that is
caught. ADR-034 (docs/decisions/ADR-034.md:125-126) says the scan finds "a
`Users` folder of a Windows drive in any of its spellings, also seen from WSL
and Git Bash". No test plants a spelling in another case
(tests/unit/test_pushcheck.py:52-67).

Fix:
- make `Users` case-insensitive in `HOST_PATH` and in `_TRIGGER`, for the
  Windows forms at least (`(?i:users)`);
- add the three lines above to
  `test_a_home_folder_with_a_name_is_a_host_path`;
- show the test failing on the old pattern (rule R5).

### F2 (blocking at 6af2f83; resolved by b13f0ca): the tests acted on the real repository when git variables were set

At 6af2f83 the `git` fixture (tests/conftest.py:29-50 there) set the sandbox
config and the identity, but it left GIT_DIR, GIT_WORK_TREE and
GIT_INDEX_FILE as the caller had set them. `push_scan`
(tests/unit/test_pushcheck.py:216-225) also calls git directly. CLAUDE.md and
the brief of this review used `eval "$(python -m specfirst.paths)"` for git
under WSL. In a shell where it was evaluated, every test that uses `repo` ran
these commands against the shared repository:
- `git init`, which writes core.worktree into the common config;
- `git add` and `git commit`;
- in ops-1's new tests, `git checkout -b`, `git rebase`, `git merge`,
  `git remote add origin` and `git push origin main`.

That is the incident above. It broke git in the main checkout for the eight
sessions while three clean-clone gates of this change were running. Only the
order of the fixtures stopped a `git push` of the real repository to the
public origin: `remote add origin` fails there because origin exists. The
fixture predates ops-1, but ops-1 adds dozens of tests that use it (in
test_pushcheck.py, test_clean_clone.py and test_gate_progress.py), among them
the first that push to a remote named origin. The brief asked for the effect
on the other sessions, and this effect was seen.

What was asked (pass 1, at 6af2f83):
- the `git` fixture removes GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE,
  GIT_COMMON_DIR, GIT_OBJECT_DIRECTORY and GIT_ALTERNATE_OBJECT_DIRECTORIES;
- or a session fixture refuses to run when GIT_DIR is set;
- a test sets GIT_DIR to a decoy repository and shows it unchanged after the
  `repo` fixture;
- a lesson records it.

The fix b13f0ca answers it:
- tests/conftest.py:14-25 removes eight variables from `os.environ` when the
  file is imported: GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, GIT_COMMON_DIR,
  GIT_OBJECT_DIRECTORY, GIT_ALTERNATE_OBJECT_DIRECTORIES, GIT_NAMESPACE and
  GIT_PREFIX. That covers every test, every fixture, `push_scan`'s direct
  git calls and every process a test starts, not only the `git` fixture.
- The fixture `named_by_git_variables` (tests/conftest.py:80-106) makes a
  throwaway repository with a linked worktree. It records the common
  config, the worktree's index, HEAD, the refs and the status.
- `test_ops_gate.py::test_a_test_run_never_writes_into_the_repository_that_git_variables_name`
  runs `tests/unit/test_gates.py::test_gate_names_the_commit`, which uses
  `repo`, in a child pytest with those variables set. It then holds all
  five unchanged. It passes at b13f0ca and fails with the loop of
  conftest.py taken out (`r9.sh` above), so rule R5 holds. The decoy is the
  test's own, so even the planted run wrote nowhere else.
- scripts/clean_clone_gate.sh:42-46 and the three scripts of the report
  unset the same variables at their start.
  `test_clean_clone.py::test_git_variables_of_the_caller_reach_no_repository`
  passes. It was not shown failing on the old script, and probably would
  not have failed: the old script already unset GIT_DIR and GIT_WORK_TREE
  before `git clone`, and the test passes the repository and the commit, so
  `in_checkout` is not called. It is a guard, not a planted check.
- CLAUDE.md's gotcha now says to evaluate `python -m specfirst.paths` only
  in a subshell that runs git itself. Lesson 98 records the incident.

Two small points, not blocking:
- Lesson 98 says that "every Windows git command in all nine checkouts
  failed". What I saw was the main checkout failing and the linked worktree
  specfirst-ops still working (above); I did not try the others. The lesson
  also counts "three minutes" from the last write. The first `git init` of
  my run came with test_gate_progress.py, a few minutes before the last
  write at 23:20:24 UTC; the exact time is not known.
- GIT_CONFIG (the file `git config` writes when it is set), and
  GIT_CONFIG_PARAMETERS or GIT_CONFIG_COUNT (settings injected into every
  git command), are not removed. `specfirst.paths` does not export them, so
  this is only for completeness.

### F3 (blocking): the gates and CI of the commit are not in the report

Report sections 7 and 8 (docs/reports/ops-1.md:412-428) hold only "(The runs
are listed here when they have ended.)". "Not done, and limits"
(ops-1.md:432) says "The CI job on GitHub is shown passing", but nothing shows
it. Rule R8: the gates ops-1, base-0 and gen-1a on a clean clone, and the
runs of the jobs `checks` and `pushcheck`, are the evidence of record. That
includes the first run of the new job on a real push, whose output this
review has not seen. b13f0ca does not change the report. Add the runs, with
their commit, and pass 2 reads them. The clean-clone gates of b13f0ca are
queued now; if F1 changes code, the gates are run again on the commit that
holds that fix.

### F4 (not blocking): the allow-list can allow its own commit

`scan_commits` uses the allow-list of the working tree (`load_allow(root)`,
pushcheck.py:92-96, 449). A commit that adds `user <a real name>` to
scripts/pushcheck-allow.txt therefore passes the hook and the CI job with
that name in the same push. The only output is a `note:` line and exit 0
(pushcheck.py:463-465). The test
`test_a_change_of_the_allow_list_is_named` (test_pushcheck.py:363-369)
asserts exactly that. The value in the list is not scanned as a name either:
`user <name>` has no folder in front of it. In CI nobody reads the log of a
green job. Two smaller points:
- the hook reads the list from the working tree, so an uncommitted edit
  allows a push without any note;
- the hook and CI can therefore judge one push by two different lists.

Recommended:
- read the list from the remote's side: in the hook, the remote-tracking
  ref of the default branch; in CI, `before` or the base of the pull
  request;
- or fail, not note, when a pushed commit adds an entry, and let the owner
  approve such a push with `--no-verify` and a red CI that is read.

### F5 (not blocking): the lock in code is not handed to children, unlike flock(1)

`flock FILE cmd` leaves its open file to `cmd` and to everything `cmd`
starts, so the lock lasts until the last of them ends. The lock taken in code
is the same kernel lock on the same file. But it is held on a descriptor that
Python makes non-inheritable (resources.py:522-524; `hold` runs its command
with `subprocess.call`, line 687). `specfirst gate`, `specfirst build` and
`hold` therefore free the lock as soon as their own process dies, while the
processes they started run on. Examples are a CORE run, R, or a pytest worker
pool after a SIGKILL or an out-of-memory kill of the parent.
`test_the_lock_is_freed_when_its_holder_is_killed`
(test_resources.py:323-341, "the holder only: its command lives on") asserts
that the next job starts while the killed holder's command still runs. Lesson
32 is about exactly such processes.

The script's choice is deliberate (N1: a process left behind must not keep
the lock), and the issue's acceptance asks that the lock be freed when its
holder is killed. But ADR-034 decision 2 (ADR-034.md:80-83) only says "what
flock(1) takes". Recommended:
- say in the ADR that children do not hold the lock, and what follows from
  that;
- for `hold`, consider passing the descriptor to the command
  (`os.set_inheritable`, `pass_fds`), which would match flock(1) for the
  jobs that are wrapped in it.

### F6 (not blocking): other spellings that pass

- A Linux home folder written with backslashes after a WSL share:
  `\\wsl.localhost\<distro>\home\<name>` and the same with every backslash
  doubled. The host is on the allow-list (scripts/pushcheck-allow.txt:23-24),
  and `HOST_PATH` reads `/home/` with forward slashes only
  (pushcheck.py:110-111). On this machine WSL runs as root, so the risk is
  small.
- A UNC path with forward slashes, `//<host>/<share>`, which Windows accepts,
  and an `smb://` address (pushcheck.py:120-121).

Recommended: read `home` and `Users` after any separator of `_SEP`, and add
these forms to the tests, with the allow-list's hosts still allowed.

### F7 (not blocking): a finding prints the domain of the address

`scan_line` prints `<N characters>@<domain>` (pushcheck.py:202). The report,
lesson 94 and ADR-034 say that reports quote the output of the scan. The
domain of an employer, or of a person's own mailbox, would then go into a
pushed report (rule 7: the one-way flow). Recommended: print the top-level
domain only, or the number of characters, unless the domain is in the
allow-list.

### F8 (not blocking, read only, not run): two ways the scan reads the whole history

- `git push <url> <branch>` without a remote name: git gives the hook the
  URL as its first argument. `--remotes=<url>` (pushcheck.py:402) then
  matches no ref, so a new branch is scanned down to its root. It meets the
  two findings of `1ad238e` (report section 6), and the push is refused for
  something already public.
- A CI push event on main whose `before` is not in the clone, as after a
  forced push: `left_out` is empty and `rev_list(after)` reads all of history
  (pushcheck.py:601-607). The job is red, and no commit can make it green
  while `1ad238e` is in the history.

Neither case was run. The second matters only if main is ever rewritten, and
then `1ad238e` may be gone. Recommended: with no remote name, refuse with
exit 2 and say why; in CI on the default branch with `before` unknown, bound
the scan by the tags or say so in the job's output.

### F9 (not blocking): progress.jsonl when a gate does not start

`cli._heavy` (cli.py, the new function) returns 75 before `run_gate` makes its
Context. A refused gate, or one that waits up to 6 hours for the lock,
therefore leaves the progress.jsonl and gate.log of the previous run in
place. A fresh agent that reads progress.jsonl sees an older run and no sign
of the refusal or the wait. Recommended: one line in progress.jsonl (or a
note beside it) when a gate is refused or starts to wait. Otherwise say in
ADR-034 decision 3 that the file describes the last run that started.

### F10 (not blocking; for the owner): the address of the commits

Every commit, the 342 of main and the 6 here, carries as author and committer
an address that is a personal mailbox, not a noreply one. Issue #49 asks for
no address other than noreply in what is pushed. ADR-034 puts author and
committer under "Not covered" (ADR-034.md:162-163), and that is stated
honestly. A noreply address in `user.email` is the owner's setting (rule 6);
this review does not name the address.

### F11 (not blocking): a kit.yaml the scan cannot read becomes data findings

`_data_findings` (pushcheck.py:417-428) hands the files of a commit to
`kit.tracked_data_problems` of the code that runs the scan. When that code
cannot parse a kit.yaml, `tracked_data_problems` (src/specfirst/kit.py:557-564)
reports `no usable kit.yaml` and then every file of the kit folder as "a tier ?
kit folder holds ...". The scan prints all of these as "data file" findings
and exits 1. On the pushed commits of track/real and track/score this gives
5 and 1 findings, and on their trees 19 and 17. Their own parser, which reads
a newer kit.yaml, gives 0 (Scope and method, r6 and r7).

At a merge the merged code reads both, so the CI job of a merged branch is
not affected. But a scan run from a checkout that is older than what it
scans reports study data that is not there. That happens when the report's
own section 6 scans the other tracks, or when a branch is pushed from
another worktree. Report section 6 scanned three tracks only; real and score
had pushed since.

Recommended: a kit.yaml that the scan cannot read is "cannot scan" (exit 2,
with the parser's message and a hint to run the scan from a checkout of
that commit), not a data finding on each of its files.

### F12 (not blocking): what holds

- **The acceptance points of #54.** A planted small `statvfs` (5.1 GB
  against 8) refuses `require`. `cli._heavy` runs nothing (exit 75), and the
  script clones nothing (`test_under_the_floor_nothing_is_cloned`). Two jobs:
  the second waits and then runs, in code and by flock(1), in each order, and
  through the script. The lock is freed when its holder is killed (but see
  F5). A run killed inside its second check leaves `"result": "started"` for
  that check as the last line of progress.jsonl. The file is opened and
  closed for each line (gates.py, `Context.progress`).
- **Same file and same lock as by hand.** `/run/lock/specfirst-heavy.lock`,
  opened as flock(1) opens it (read only, created when missing), with
  `flock(2) LOCK_EX`. `holding_ancestor` reads `/proc/<pid>/fdinfo`, where
  the kernel shows a flock against the open file that carries it. So
  `flock <lock> specfirst gate x` does not wait for itself. It is tested for
  a wrapper by hand, a holder in code, and a wrapper whose descriptor the
  child closed.
- **Floors against this machine.** The report's numbers (957 and 1005 GB
  free, 500 GB on drive C, 15.6 GB of memory) are far above every floor. The
  floors are taken after the lock, so another job's use is not counted
  against a job that waited. MemAvailable is read, not MemFree, and a test
  holds that.
- **N1.** The wait for tee is bounded (scripts/clean_clone_gate.sh:180-190),
  and tee is then ended. The test reads the output through a pipe, as a
  caller does. A run without a process left behind does not wait
  (`test_a_run_without_a_process_left_behind_does_not_wait`, so bash reaps
  tee and `kill -0` fails at once). The inherited descriptor of a flock(1)
  wrapper is closed (lines 112-118), and no step inherits the script's own
  (line 230).
- **#49.** The hook scans `<local> --not <remote sha> --remotes=<remote>`.
  The commits of a rebase on main, of a merge of main, and those under a new
  branch are left out, each with a test. A line that a merge adds itself is
  read (`--cc`, marks `++`). An earlier commit is not cleared by a later one.
  The CI job is a separate job (`checks` is unchanged), has a full history,
  and holds the commits of the event and the whole tree. Its command fails on
  a planted path pushed with `--no-verify`. The scan of this push and of the
  tree of 6af2f83 finds nothing (above).
- **The planted defects.** ops-1.planted.sh plants nine defects of the code
  at f10dfaa. Later commits change a comment of the hook and the `install`
  target of the Makefile (the hook check still finds `git config
  core.hooksPath scripts/hooks` in the Makefile). b13f0ca adds the removal
  of the git variables (F2). None of this changes what those tests
  exercise, so the run still applies. The gate's check "planted defects" fails when an
  acceptance test is missing, skipped or failed, and test_ops_gate.py plants
  all three.
- **The shared files.** ci.yml gets a new job; the job `checks` is
  untouched. The Makefile gets a target `hooks`; `make install` does not
  call it at b13f0ca, so no session's push changes until the base session
  runs `make hooks`. The autouse fixture gives every test of every track a
  lock file of its own, so a suite never waits for the machine's lock. The
  pushed commits and trees of the eight other tracks with commits ahead of
  main pass the scan: six under the code of ops-1, and real and score under
  their own code (Scope and method; F11).
- **Repository rules.** The 25 changed files are ASCII and LF only at
  b13f0ca. The scan of the seven commits finds no host path, UNC path,
  token, address, log or data file. The paths in the report scripts are WSL paths or placeholders.
  The hook keeps mode 100755.

## Summary

The resource gates, the lock, the resume points and the bounded end of the
clean-clone script do what the issues ask, and the tests show it, apart
from F5. F5 is a stated choice that the ADR should spell out. The scan reads
what a push sends and only that, and passes on main.

Two things still block at b13f0ca:
- F1: the scan misses the commonest host path of this machine when it is
  written in another case, and the ADR claims it does not.
- F3: the gates and the CI runs of the commit are not yet in the report.

F2 was resolved by b13f0ca, and its test fails on a planted defect. At
6af2f83 the tests, run in a shell that CLAUDE.md's own advice produced,
wrote into the shared repository. That happened during this review and
broke git in the main checkout.

F4 to F11 are recommendations. Two are most worth doing before `make hooks`
is run:
- F4: the allow-list can allow its own commit;
- F11: a kit.yaml of a newer track reads as study data to an older scan.

Verdict: NOT SIGNED (pass 1): blocking findings F1, F3

## Pass 2

Reviewer: the same agent, 2026-12-07.

Part 1: subject `git diff b13f0ca 10b20ad` on `track/ops`. That covers
`cd6d85c`, which is pass 1 of this file, committed as written, and
`10b20ad`, the answers to pass 1. Part 1 checks F1, F2 and F6 to F8, as the
coordinator asked. F3 waits for the clean-clone gates of 10b20ad, now queued,
and part 2 reads them. No verdict is written in part 1. File and line
numbers are those of `10b20ad`.

### Scope and method (part 1)

Read: the whole diff. It touches ten files: ADR-034, lesson 98, the four
scripts that unset the git variables, src/specfirst/pushcheck.py,
tests/conftest.py, tests/unit/test_pushcheck.py and this file.

Commands. Windows git, reading only:

```text
$ git diff --stat b13f0ca 10b20ad
10 files changed, 574 insertions(+), 25 deletions(-)
$ git show cd6d85c:docs/reports/ops-1.review.md | diff - docs/reports/ops-1.review.md
(no output: pass 1 is committed as written)
$ for each of the 10 files: CR bytes, bytes above 0x7F, last byte of the blob at 10b20ad
checked 10 files; none with a CR, a high byte or a missing final LF
```

Under WSL. These are script files in `<scratch>`, with `. scripts/env.sh`,
`taskset -c 0-3` and no eval of `python -m specfirst.paths`. Each script
removes the git location variables first and prints that none is left.

`r11.sh` runs the tests of the scan in the worktree. It then runs the four
new or changed tests on two copies of 10b20ad, made with
`git archive 10b20ad` into `<scratch>`. In the planted copy,
src/specfirst/pushcheck.py is that of b13f0ca, the code before the fixes.
It also scans the push and the trees.

```text
== worktree at 10b20ad: tests/unit/test_pushcheck.py
71 passed in 6.65s
== copy of 10b20ad, as committed
18 passed in 1.57s
== copy of 10b20ad, planted (pushcheck.py of b13f0ca)
FAILED ...test_a_home_folder_with_a_name_is_a_host_path[c:\\users\\<name>]
FAILED ...test_a_home_folder_with_a_name_is_a_host_path[C:\\USERS\\<name>\\x]
FAILED ...test_a_home_folder_with_a_name_is_a_host_path[c:/uSeRs/<name>]
FAILED ...test_a_home_folder_with_a_name_is_a_host_path[/mnt/c/users/<name>/x]
FAILED ...test_a_home_folder_with_a_name_is_a_host_path[/c/USERS/<name>]
FAILED ...test_a_linux_home_folder_behind_a_wsl_share_is_found
FAILED ...test_an_address_is_a_finding_unless_it_is_a_noreply_address
FAILED ...test_a_push_to_an_address_is_bounded_by_every_remote_tracking_ref
8 failed, 10 passed in 1.88s
$ python -m specfirst.pushcheck commits ba9e1bb..10b20ad
note: 859570afcc4f changes scripts/pushcheck-allow.txt: read what it allows
pushcheck: ba9e1bb..10b20ad: 9 commits, 56 files, 5056 lines scanned; 0 findings
$ python -m specfirst.pushcheck tree 10b20ad
pushcheck: the tree of 10b20ad: 1 commit, 1289 files, 266341 lines scanned; 0 findings
$ python -m specfirst.pushcheck tree ba9e1bb      (main, under the wider rules)
pushcheck: the tree of ba9e1bb: 1 commit, 1274 files, 261359 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1289 files checked, 0 with non-ASCII bytes
```

(The test names in the FAILED lines are cut at `...`; each is in
tests/unit/test_pushcheck.py. `<name>` stands for the test's planted
name, so that this file passes the scan.)

`exp_scan2.py` probes the rules of 10b20ad on lines built at run time.
`<name>` stands for the planted name, which is not on the allow-list.

```text
c:\users\<name>, C:\USERS\<name>, /mnt/c/users/<name>  -> host path
the long-path form of C:\Users\<name> (with its \\?\ prefix) -> host path
file:///C:/Users/<name>                               -> host path
file:///c%3A/Users/<name> (the form of a VS Code link)  -> host path (by /Users/)
the WSL share forms with \home\<name>, single and doubled backslashes
                                                      -> host path (with the allow-list too)
//wsl.localhost/<distro>/home/<name>                  -> host path
a bare lowercase /users/<name>; //<host>/<share>      -> (nothing; out by decision)
D:\data\home\x                                        -> host path (x is on the allow-list)
a web route in code: a one-letter segment, then `users`,
then a number of 3 digits                             -> host path, a name of 3 characters
an address at a company domain                        -> <5 characters>@<a domain of 16 characters>
```

`r12.sh` scans, with the code of 10b20ad, the whole history of `origin/main`
and the commits of every other track on origin
(`origin/main..origin/track/<t>`). "Data findings" counts the findings that
are about data files, which are those of F11.

```text
== the history of origin/main
1ad238eb06ad docs/reports/read-2a.review.md:32: host path: a name of 5 characters under C:\Users\
1ad238eb06ad docs/reports/read-2a.review.md:51: host path: a name of 5 characters under C:\Users\
pushcheck: origin/main: 342 commits, 3227 files, 282790 lines scanned; 2 findings
api: 1 commit, 21 files, 4792 lines scanned; 0 findings; data findings 0
base: 6 commits, 6 files, 408 lines scanned; 0 findings; data findings 0
catalog4: 1 commit, 2 files, 475 lines scanned; 0 findings; data findings 0
gen: 0 commits, 0 files, 0 lines scanned; 0 findings; data findings 0
read: 5 commits, 40 files, 4419 lines scanned; 0 findings; data findings 0
real: 2 commits, 37 files, 4561 lines scanned; 5 findings; data findings 5
repo: 7 commits, 70 files, 5331 lines scanned; 0 findings; data findings 0
score: 2 commits, 45 files, 4168 lines scanned; 1 finding; data findings 1
std: 1 commit, 17 files, 3620 lines scanned; 0 findings; data findings 0
```

The wider rules find nothing new. The history of main gives the two
findings of `1ad238e` that pass 1 saw. On the other tracks, every finding is
a data finding of F11. No other session's next push is refused by the
changes of 10b20ad.

### The findings of pass 1, after 10b20ad

- **F1: resolved.**
  - `HOST_PATH` (pushcheck.py:112-114) now reads the `Users` folder of a
    drive in any case. That covers the drive letter, a `/mnt/<drive>` and a
    Git Bash `/<drive>` form. `_TRIGGER` (line 154) matches it in any case
    too.
  - The five spellings of the parametrized test (test_pushcheck.py:63-68)
    pass on 10b20ad and fail on the code of b13f0ca (above), so rule R5
    holds.
  - ADR-034.md:127-129 now says "with any separator and in any case".
  - The wider rule finds nothing on the tree of main or of 10b20ad.
  - One side effect, not blocking. The WSL and Git Bash form
    `(?:/mnt)?/[A-Za-z]/(?i:users)/` is not anchored, so any one-letter
    path segment before `users` counts (the web route above).
    The same goes for a `home` folder behind any separator (`D:\data\home\x`).
    Neither occurs in any tree scanned. A placeholder in the allow-list, or
    other wording, settles one if it comes.
- **F2: resolved by b13f0ca (pass 1); 10b20ad completes it.**
  - GIT_CONFIG and GIT_CONFIG_PARAMETERS are now removed in
    tests/conftest.py:23 and unset in the four scripts.
  - GIT_CONFIG_COUNT, with its GIT_CONFIG_KEY_<n> and GIT_CONFIG_VALUE_<n>,
    is still not removed. `specfirst.paths` does not export it, so this is
    only for completeness.
  - Lesson 98 now gives the failure in the worktrees as the base session's
    account. That agrees with what each of us saw.
  - The report is to call the clean-clone test a guard, not a planted
    check. Part 2 reads that with F3.
- **F6: resolved for the WSL share.**
  - The alternative `{_SEP}home{_SEP}` reads a home folder behind a share
    written with backslashes, single or doubled.
  - `test_a_linux_home_folder_behind_a_wsl_share_is_found`
    (test_pushcheck.py:87-96) fails on the old code. The share's host is
    still allowed, and `<home>` still passes.
  - A UNC path with forward slashes and a bare lowercase `/users/` are left
    out by decision, with the reason, in ADR-034.md:182-184. Accepted.
- **F7: resolved.** An address prints as
  `<N characters>@<a domain of M characters>` (pushcheck.py:205-206). The
  changed test fails on the old output, and ADR-034.md:132-134 says why.
- **F8: the first case is resolved, the second is documented.**
  - `pushed_commits` (pushcheck.py:395-413) bounds a push whose remote has
    no remote-tracking ref by every remote-tracking ref (`--remotes`).
  - `test_a_push_to_an_address_is_bounded_by_every_remote_tracking_ref`
    (test_pushcheck.py:330-340) fails on the old code. The forced push to
    main on CI is in "Not covered" (ADR-034.md:185-187). Accepted.
  - Two small points, not blocking:
    - (a) The code applies `--remotes` to any remote without a ref of its
      own, so a named remote that was never fetched is covered too.
      ADR-034.md:121-123 speaks only of a push to an address. For such a
      remote, a commit that only another remote holds is no longer scanned
      before it goes there, which is the reason the ADR gives for
      `--remotes=<remote>` (lines 119-120). With one remote here, nothing
      changes. One sentence in the ADR would make it exact.
    - (b) The test's second assertion, "a remote that has refs of its own
      is still bounded by them only", would also pass with `--remotes`.
      Only a second remote that holds a commit origin lacks would show
      "only".
- **F4 and F5: stated as decisions.** ADR-034.md:135-139 says that a
  commit adding a real name to the allow-list passes with a note. Lines
  178-181 say that the lock in code is not handed down to children, unlike
  flock(1). Both are now true descriptions of the design.
  - F4's residual risk stands as written: a green CI job is seldom read.
    That is a choice for the base session and the owner.
- **F9 to F11: unchanged.** F10 and F11 go to the base session, as the
  coordinator wrote.
- **F3: open.** Part 2 reads the gates and the CI runs.

### Summary of part 1

10b20ad answers F1 and F6 to F8, and completes F2. Each new test fails on
the code before the fix and passes after it. The wider host-path rule finds
nothing on main, on this branch or on its push. F4 and F5 are now stated in
the ADR. Of the blocking findings, F3 remains, and part 2 decides the
verdict.

### Part 2

Subject: `git diff 10b20ad a177040` on `track/ops`. a177040 changes
documents only: the report's sections 1, 5, 7 and 8, the three gate logs,
ops-1.planted.sh, ADR-034, docs/state/base.md and part 1 of this pass as
written. Part 2 reads them for F3. The code of record is still 10b20ad.

#### Scope and method (part 2)

Windows git, reading only:

```text
$ git diff --stat 10b20ad a177040 -- src tests scripts .github Makefile CLAUDE.md
(no output: no code, test, script, CI or Makefile change)
$ git diff --stat 10b20ad a177040
 8 files changed, 1085 insertions(+), 20 deletions(-)
$ git status --short
(no output: part 1 of this pass is committed as written)
$ for each of the 8 files: CR bytes, bytes above 0x7F, last byte of the blob at a177040
none with a CR, a high byte or a missing final LF
$ git show a177040:docs/reports/ops-1.<wp>.gate.log | cmp - build/gates/<wp>/clean-clone.log
ops-1 (166 lines), base-0 (302 lines), gen-1a (231 lines): identical
$ tail -n 1 build/gates/<wp>/clone/progress.jsonl      (each of the three)
{"commit": "10b20ad9c6c9e1c0b466901ca0391cc1d8fe9d31", "event": "end", "result": "PASS", "wp": "<wp>"}
```

The lines of record in the three logs (`grep`, cut to the point):

```text
ops-1   commit: 10b20ad9...  1933 passed, 60 deselected  planted defects: 119 passed  GATE ops-1: PASS (8 checks)
base-0  commit: 10b20ad9...  1933 passed, 60 deselected  evidence: 8 passed           GATE base-0: PASS (7 checks)
gen-1a  commit: 10b20ad9...  1933 passed, 60 deselected  CORE: 20 runs, 0 unexplained GATE gen-1a: PASS (8 checks)
$ grep -iE "skipped|SKIP" on the three logs
(no line)
```

Each log begins with the lock held by the `flock` that started it ("not
taken again") and the floors against this machine. Line 62 of each shows the
gate's own command finding the lock held by its caller. The paths in the
logs are the clone's under /tmp, the repository's on drive D and the
package manager's address. There is no home folder and no user name.

The CI runs, with the portable gh, reading only:

```text
$ gh run list --branch track/ops
47989499685 a177040 push completed success   (ended 05:07Z, after this was first read)
47946594418 10b20ad push completed success
47944915087 b13f0ca push completed success
47941507516 6af2f83 push completed success
$ gh run view <id> --json jobs     (each)
47941507516 6af2f83: pushcheck success; checks success
47944915087 b13f0ca: checks success; pushcheck success
47946594418 10b20ad: checks success; pushcheck success
47989499685 a177040: pushcheck success; checks success
$ gh run view <id> --log | grep -E "pushcheck: |note: |passed|ASCII check"
47941507516  note: 859570afcc4f changes scripts/pushcheck-allow.txt: read what it allows
             pushcheck: the event 'push': 6 commits, 37 files, 4385 lines scanned; 0 findings
             pushcheck: the tree of HEAD: 1 commit, 1288 files, 265696 lines scanned; 0 findings
             1901 passed, 23 skipped, 60 deselected in 632.91s (0:10:32)
47944915087  pushcheck: the event 'push': 1 commit, 9 files, 97 lines scanned; 0 findings
             pushcheck: the tree of HEAD: 1 commit, 1288 files, 265792 lines scanned; 0 findings
             1903 passed, 23 skipped, 60 deselected in 679.98s (0:11:19)
47946594418  pushcheck: the event 'push': 2 commits, 10 files, 574 lines scanned; 0 findings
             pushcheck: the tree of HEAD: 1 commit, 1289 files, 266341 lines scanned; 0 findings
             ASCII check: 1289 files checked, 0 with non-ASCII bytes
             1910 passed, 23 skipped, 60 deselected in 797.63s (0:13:17)
47989499685  pushcheck: the event 'push': 1 commit, 8 files, 1085 lines scanned; 0 findings
             pushcheck: the tree of HEAD: 1 commit, 1292 files, 267406 lines scanned; 0 findings
             ASCII check: 1292 files checked, 0 with non-ASCII bytes
             1910 passed, 23 skipped, 60 deselected in 1011.39s (0:16:51)
$ gh run view 47946594418 --log | grep SKIPPED      (the reasons, counted)
12 lines; every reason is "Rscript is not installed" or "no fetch cache";
none is in a test file of ops-1
```

Under WSL, `r13.sh` in `<scratch>` runs the same way as r11. Each of the
three planted defects that a177040 adds to ops-1.planted.sh goes into its
own copy of 10b20ad (`git archive`), with the same replacement as the script.
The text must be found once. The script then runs the tests that the
planted script names. Last, it scans the push and the tree of a177040.

```text
== copy of 10b20ad, nothing planted
17 passed in 4.99s
== planted: a push to an address is bounded by no remote-tracking ref (F8)
pushcheck.py: planted (text found once)
FAILED tests/unit/test_pushcheck.py::test_a_push_to_an_address_is_bounded_by_every_remote_tracking_ref
1 failed in 1.23s
== planted: the user folder in one spelling of its case only (F1)
pushcheck.py: planted (text found once)
FAILED ...test_a_home_folder_with_a_name_is_a_host_path   (the five spellings of part 1)
5 failed, 10 passed in 1.26s
== planted: the tests keep the git variables of their caller (lesson 98)
conftest.py: planted (text found once)
FAILED tests/unit/test_ops_gate.py::test_a_test_run_never_writes_into_the_repository_that_git_variables_name
1 failed in 5.49s
$ python -m specfirst.pushcheck commits 10b20ad..a177040
pushcheck: 10b20ad..a177040: 1 commit, 8 files, 1085 lines scanned; 0 findings
$ python -m specfirst.pushcheck tree a177040
pushcheck: the tree of a177040: 1 commit, 1292 files, 267406 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1292 files checked, 0 with non-ASCII bytes
```

`r14.sh` runs the lesson 98 plant again to read the cause. The child run
of the test stops in its fixture with `git add README.md: fatal: pathspec
'README.md' did not match any files`. Its `git` acts on the worktree that
the variables name. So the first assertion of the test (the child's exit
code) catches the defect, and the state comparison is not reached. That is
enough for R5.

#### The findings after a177040

- **F3: resolved.**
  - Section 7 of the report now holds the gates ops-1, base-0 and gen-1a on
    a clean clone of 10b20ad. All three PASS and no test is skipped.
  - 10b20ad is the commit that holds the fix of F1, as F3 asked. a177040
    changes no code, test, script, CI file or Makefile, so 10b20ad stays
    the code of record.
  - The committed logs are byte for byte the logs in the build folder. Each
    clone's progress.jsonl ends with PASS for 10b20ad.
  - Section 8 holds the CI runs of every push, with their commits. Both
    jobs passed each time, and the run of a177040 itself passed too (above).
  - The first run of the new job on a real push (47941507516) read the six
    commits that main does not hold, with 0 findings. Each later push read
    only the commits it sent.
  - "The CI job on GitHub is shown passing" (report, "Not done") now has
    its evidence.
- **R5 on the new planted defects: holds.** Section 1 reruns
  ops-1.planted.sh at 10b20ad: 12 planted, 12 caught. I applied the three
  added defects myself on copies of 10b20ad. Each text is found once and
  each named test fails (r13, above).
- **F2: closed.** Report section 5 calls
  `test_clean_clone.py::test_git_variables_of_the_caller_reach_no_repository`
  a guard, not a planted check, and says why. The lesson 98 defect has its
  own planted check now.
- **F8, F9 and F11: stated.**
  - ADR-034 now covers F8 point (a): a remote never fetched is bounded like
    a push to an address. That agrees with the code (pushcheck.py:395-413).
  - ADR-034 decision 3 says progress.jsonl describes the last run that
    started (F9).
  - "Not covered" in ADR-034 explains F11. docs/state/base.md gives it to
    the other tracks.
  - Report "Not done" and "For the owner" list the residual points:
    GIT_CONFIG_COUNT, the unanchored form, F4, F9, F11 and F10.
- **Left as recommendations, not blocking:**
  - F8 point (b): the "only" assertion of
    `test_a_push_to_an_address_is_bounded_by_every_remote_tracking_ref`
    would also pass with `--remotes`.
  - Report sections 3 and 4 (the hook on a throwaway clone, and N1) show
    runs at f10dfaa, before b13f0ca and 10b20ad. They are demonstrations.
    For the code of record, the gate's hook check, the unit tests and the
    planted defects rerun at 10b20ad cover the same points.
- **The 8 sessions.** ci.yml and the Makefile are unchanged since pass 1.
  The job `checks` passed on every push. Under the rules of 10b20ad, no
  other track's commits give a finding except the data findings of F11
  (r12 in part 1). Those do not arise in a track's own hook or CI, or after
  a merge.

#### Summary of pass 2

The fixes of 10b20ad answer F1 and F6 to F8 and complete F2. Each new test
fails on the code before its fix. a177040 adds the evidence that F3 asked
for: the clean-clone gates ops-1, base-0 and gen-1a, all PASS on 10b20ad,
and CI success for both jobs on every push of the branch, a177040 included.
F4, F5, F9 and F11 are stated in ADR-034. F10 is with the owner. No
blocking finding remains.

Verdict: SIGNED (pass 2) of a177040

## Pass 3

Reviewer: a fresh-context agent, 2026-12-08.

Part 1: subject `git diff c523570 3d96f88` on `track/ops`. That is the
amendment of ADR-034 (two slots of the heavy lock, a lock of CDISC CORE):
its code, tests, planted defects, sampler and documents, 18 files. I did not
write the change. The decisions that the coordinating session approved (two
slots, the reserve of 4 GB, processors 4k to 4k+3) are not reopened here.
Part 1 checks that the code does what the text says and that the text's
numbers match the samples. Part 2 follows when they end: the planted run
(docs/reports/ops-1.planted.sh), the clean-clone gates ops-1, base-0 and
gen-1a with the measurement of CORE, and CI. No verdict is written in part 1.
File and line numbers are those of 3d96f88. While part 1 ran, 79344a3 landed
on the branch. It changes docs/reports/ops-1.sampler.py only (a line that
names the unit), so the code read and tested here is that of 79344a3 too.

### Scope and method (part 1)

Read: the whole diff; src/specfirst/resources.py, scripts/clean_clone_gate.sh
and the new tests in full; every caller of `cdisccore.validate` and
`gen.gate.run_core`; tests/conftest.py and the module and session fixtures
of tests/; the sampler; and the raw samples of the hour (samples.csv and
summary.txt in `<scratch>`, outside the repository).

Windows git, reading only:

```text
$ git diff --stat c523570 3d96f88
18 files changed, 1204 insertions(+), 107 deletions(-)
$ for each of the 18 files: CR bytes, bytes above 0x7F, last byte of the blob at 3d96f88
none with a CR, a high byte or a missing final LF
$ git diff --stat 3d96f88 79344a3
docs/reports/ops-1.sampler.py | 5 ++++-
```

Under WSL, script files in `<scratch>/review3/`. Each runs `. scripts/env.sh`
with the git location variables unset, and none evaluates
`python -m specfirst.paths`. `r31.sh` and `stats.sh` only read and took no
lock. `r32.sh` and `r33.sh` ran tests, each as a background job inside
`flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7`.

`r31.sh` (its output, condensed where marked):

```text
$ nproc
32
$ python -m specfirst.pushcheck commits c523570..3d96f88
pushcheck: c523570..3d96f88: 1 commit, 18 files, 1204 lines scanned; 0 findings
$ python -m specfirst.pushcheck tree 3d96f88
pushcheck: the tree of 3d96f88: 1 commit, 1341 files, 292257 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1341 files checked, 0 with non-ASCII bytes
$ ruff check <the 11 changed Python files>
All checks passed!
$ bash -n scripts/clean_clone_gate.sh && bash -n docs/reports/ops-1.planted.sh
syntax ok
$ python3 -m specfirst.resources slot-paths
/run/lock/specfirst-heavy.lock
/run/lock/specfirst-heavy.1.lock
exit 0
$ SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.1.lock: slot_files(), core_lock_file()
(condensed: PosixPath(...) dropped)
[/run/lock/specfirst-heavy.1.lock, /run/lock/specfirst-heavy.1.1.lock] /run/lock/specfirst-core.lock
$ SPECFIRST_HEAVY_SLOTS=two python3 -m specfirst.resources slot-paths
exit 75; stdout: SPECFIRST_HEAVY_SLOTS: 'two' is not a number of slots (1 or more)
$ SPECFIRST_SLOT_RESERVE=lots; heavy() on a lock file in /tmp, slot 0 free
['heavy lock /tmp/<tmp>/h.lock: taken (slot 0)'] slot 0
```

(No shellcheck is installed here.)

`stats.sh` recomputes the figures of the amendment from samples.csv. The
CSV holds GiB with two decimals in its `_gb` columns; MemTotal (15.49 GiB)
is taken from summary.txt. Each figure times 1.073741824 is in GB of 1000^3
bytes. The output, condensed to the figures that the amendment quotes:

```text
$ python3 review3/stats.py slots/samples.csv 15.49
rows 1189; rows without a holder 0; waiting min/max 4 8
MemTotal 16.632 GB
MemAvailable min/median 13.121 / 14.603 GB
the rest (total - available - holder PSS) min/median/max 0.891 / 0.966 / 1.353 GB
peak PSS of each holder: 306869 (clean-clone std-2a) 2.330 GB; 321068 1.106 GB;
  318215 0.880 GB; 358938 0.215 GB
at the peak (summary.txt, 1.25 and 0.92 GiB): by-result tests 1.342 GB, the gate 0.988 GB
swap max 0.0; busy processors median 1.0, max 4.1; load1 median 1.57, max 4.38;
  runs of CORE max 0
two jobs at the peak and the rest: 6.013 GB, left 10.619; three: 8.343 GB, left 8.289
samples with MemAvailable under 6 GB (a clean-clone floor and the reserve): 0
```

Every figure of the amendment agrees with the samples to the rounding
shown: in ADR-034, in table 9.1 of the report, in the comment at
resources.py:288-293 and in lesson 110 ("about 7 percent"; 1 - 1/1.0737 is
6.9 percent). The figures are 2.33, 1.34, 0.99, 1.11, 0.89 to 1.35 with
median 0.97, 13.12, 14.60, 16.63, 1.0 and 4.1, 1.57 and 4.38, 6.0 and 10.6,
and 8.3. `gen.gate.core_workers` gives 2 runs at the median: 13.60 GiB is
13926 MiB, and (13926 // 2) // 3000 is 2.

`r32.sh` ran on throwaway clones in /tmp (`git clone` of the shared
repository, then `git checkout`): /tmp/rev3-new at 3d96f88, and
/tmp/rev3-old at c523570 with the four test files of 3d96f88 copied in
(tests/conftest.py, test_resources.py, test_clean_clone.py,
test_gen_gate.py). In the old copy only, the time limit of the clean-clone
fixture was cut from 120 s to 30 s: on the old script those tests end on
that limit either way. /tmp/rev3-gap is /tmp/rev3-new with one change to
scripts/clean_clone_gate.sh line 122 (G2 b). The review's own test,
`<scratch>/review3/test_review3.py`, runs the script under `flock <slot 1>`
by hand with a process left behind; it was copied into the new copy and the
gap copy only. Each step runs pytest with the Python of the worktree and
PYTHONPATH set to the copy's src. Step 2 runs only the 10 acceptance tests
on the old code, not `test_the_gate_check_passes_in_slot_1`, which hangs
there (G8). While the job was still queued, the author's warning about that
test came. Before the job started, each pytest of r32 and r33 was put under
`timeout -k 10 900`, and step 2 under `SPECFIRST_HEAVY_WAIT=20`.

```text
== lock taken 22:52:35; processors [4, 5, 6, 7]
== 1. 3d96f88: tests/unit/test_resources.py, tests/unit/test_clean_clone.py,
      test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs,
      test_ops_gate.py::test_every_acceptance_test_is_a_test_of_the_files_the_gate_runs
62 passed in 30.31s
== 2. c523570 (old code and script) with the new test files: the 10 new acceptance tests
FAILED tests/unit/test_resources.py::test_with_slot_0_held_a_second_job_takes_slot_1_at_once[hand]
FAILED tests/unit/test_resources.py::test_with_slot_0_held_a_second_job_takes_slot_1_at_once[code]
FAILED tests/unit/test_resources.py::test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed[0]
FAILED tests/unit/test_resources.py::test_with_both_slots_held_a_job_waits_and_takes_the_first_slot_freed[1]
FAILED tests/unit/test_resources.py::test_under_the_reserve_slot_1_is_let_go_and_the_job_waits_for_slot_0
FAILED tests/unit/test_resources.py::test_a_job_under_a_wrapper_of_slot_1_takes_no_slot
FAILED tests/unit/test_resources.py::test_a_job_runs_on_the_processors_of_its_slot
FAILED tests/unit/test_clean_clone.py::test_with_slot_0_held_the_script_takes_slot_1
FAILED tests/unit/test_clean_clone.py::test_a_process_left_behind_keeps_neither_slot
FAILED tests/unit/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot
FAILED tests/unit/test_resources.py::test_two_runs_of_core_never_overlap - At...
FAILED tests/unit/test_gen_gate.py::test_the_core_step_holds_the_core_lock_while_core_runs
12 failed in 186.91s (0:03:06)
== 3. 3d96f88: the review's test (script wrapped by hand in slot 1)
1 passed in 1.73s
== 4. 3d96f88 with the gap planted (inherited descriptor of slot 0 only is closed)
-- the repository's tests of the script
15 passed in 12.79s
-- the review's test
/tmp/rev3-gap/tests/unit/test_review3.py:32: AssertionError: slot 1 is held by the process left behind
1 failed in 2.06s
== done 22:56:31
```

How the old code fails step 2, from the error lines (condensed):

- the `hold` jobs time out after 30 s waiting on slot 0;
- `[0]` takes slot 0 but lacks the line of the two slots;
- the reserve test lacks "free, but";
- the wrapper of slot 1 waits 2 s on slot 0 and is refused;
- `alone` prints no processors ("heavy lock ...: taken");
- the three script tests time out waiting on slot 0;
- the two CORE tests stop at `resources.core_lock_file`, which the old code
  lacks.

Each fails for the reason it names, and no test of step 1 was skipped.

`r33.sh` plants "a job stays on the processors it had" (the replacement of
ops-1.planted.sh:160-162) in a copy of /tmp/rev3-new. It runs the two tests
that the planted script names, one at a time, on processors 4-7:

```text
== lock taken 22:56:31; processors [4, 5, 6, 7]
planted: the text to break is there 1 time(s)
-- tests/unit/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot
FAILED tests/unit/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot
1 failed in 1.01s
-- tests/unit/test_resources.py::test_a_job_runs_on_the_processors_of_its_slot
FAILED tests/unit/test_resources.py::test_a_job_runs_on_the_processors_of_its_slot
1 failed in 0.64s
```

Both fail. The clean-clone test fails on 4-7 too, because it also asserts
the line "taken (slot 1, processors 4-7)". The processors it reads add
nothing on that runner (G1).

`r35.sh` (same way, on 4-7) was to keep the line but pin the wrong process:
in `acquire`, `_pin(slot, 0)` instead of `_pin(slot, 0 if pid is None else
pid)`, then run test_resources.py and test_clean_clone.py in full. It never
ran. It waited for slot 1 from 22:56:59 to 23:57:44, while another
session's hand wrapper held the slot, and I stopped it then (exit 143) and
removed the copies in /tmp myself. What follows is read from the code:

```text
$ git show 3d96f88:src/specfirst/resources.py | grep -nE '_pin\(|sched_setaffinity\('
367:def _pin(slot: int, pid: int) -> list[int]:
380:        os.sched_setaffinity(pid, cpus)
705:    cpus = _pin(slot, 0 if pid is None else pid)
762:            os.sched_setaffinity(0, held.cpus_before)
$ git show 3d96f88:tests/conftest.py | grep -nE 'HEAVY_PIN|--pid'
44:    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "0")
$ git show 3d96f88:tests/unit/test_resources.py | grep -nE 'HEAVY_PIN|--pid'
442:        f'"{sys.executable}" -m specfirst.resources lock --fd 9 --job "a script" --pid $$ '
445:        f'"{sys.executable}" -m specfirst.resources release --pid $$'
649:    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "1")
667:    monkeypatch.setenv("SPECFIRST_HEAVY_PIN", "1")
$ git show 3d96f88:tests/unit/test_clean_clone.py | grep -nE 'HEAVY_PIN|--pid'
251:        code, log = env.run(path, commit, SPECFIRST_HEAVY_PIN="1", **TWO_SLOTS)
```

Line 705 is the only pin. Only the command `lock` passes a `pid`
(resources.py:919-921); `hold` and `heavy` pass none, so the plant changes
nothing for them. The test of a shell (test_resources.py:442) passes a
`pid` but runs with the pin off (conftest.py:44). That leaves the
clean-clone test (test_clean_clone.py:244-257). With the plant, the helper
`resources lock` pins itself, prints "taken (slot 1, processors 4-7)" and
exits, and the script's shell keeps the runner's processors. On a 4-7
runner the gate then reads 4-7 and the test passes; on 0-3 or 0-7 it reads
those and fails (G1).

`r34.sh` (light: a file in a temporary folder, no lock of the machine)
does what clean_clone_gate.sh does. A shell opens the file, and a child puts
the lock on the inherited descriptor and exits. The shell keeps the lock.
The state is then asked from a process outside the shell's tree (a double
fork), as `doctor` or a waiting job would ask it. In B, a live process holds
the lock instead:

```text
== A. the shell holds the lock; its taker, a child, has exited
$ flock -n FILE true   (1: held)
exit 1
$ lines of /proc/locks on the inode
0
$ grep lock: /proc/$$/fdinfo/9
lock:	1: FLOCK  ADVISORY  WRITE 0 08:30:581686 0 EOF
$ _locks_pid | _state | describe_holder, asked from outside
parent 494850 | None | free | a process this one cannot name
== B. a live process holds the lock
$ lines of /proc/locks on the inode
1
parent 494850 | 494874 | held by pid 494874 (python3), wrapped by hand | pid 494874 (python3), wrapped by hand
```

### Findings (part 1)

G8 and G9 are blocking. Their cause was reported by the author of the
change, through the coordinator, while part 1 ran. I checked each one
myself (r34, and the reading below) before writing it here.

#### G1 (not blocking): two tests of the processors cannot tell when the runner already sits on the processors they expect

- tests/unit/test_clean_clone.py:244-257 is the only test that turns the
  pin on where `resources lock --pid $$` must move the script's shell. It
  asserts two things: the log line "taken (slot 1, processors 4-7)" and the
  processors that the stand-in gate reads. The line catches a pin dropped
  altogether, on 4-7 too (r33). Only the read can tell that the shell was
  moved and not the helper. But the script inherits the runner's
  processors, and under `taskset -c 4-7` the gate reads 4-7 whatever was
  pinned. That is the form that every session uses for slot 1 now, and any
  gate that the machine puts in slot 1. So the plant of r35, which pins the
  helper (`_pin(slot, 0)`), passes every test of test_resources.py and
  test_clean_clone.py on a 4-7 runner. This is read from the code (see
  r35 above), not run. test_resources.py:648 does not cover it, because
  `hold` passes no `pid`. ops-1.planted.sh has no such plant.
- tests/unit/test_resources.py:665-671 (the processors come back when the
  slot goes) compares the set after the block with `before`. On a runner on
  0-3, `before` is `{0, 1, 2, 3}`, the set of slot 0 itself. That is
  `taskset -c 0-3`, the habit of ADR-034 decision 2, or any gate in slot 0,
  which the script pins to 0-3. There the pin changes nothing and the
  restore is never exercised, so the planted defect "the processors are not
  given back" (ops-1.planted.sh:166-168) passes. On 4-7, where the planted
  run of part 2 is to run, it is caught. I did not run this on 0-3, because
  the owner's rule keeps these runs on 4-7; the code shows it directly.
- Failure scenario: a later change pins the helper instead of the
  script's shell, and the gate ops-1 runs in slot 1 (4-7); or it drops the
  restore, and the gate runs in slot 0 (0-3). The gate is green either way.
  The first change then lets a clean-clone gate started from a plain shell
  run on all eight processors, over a job in slot 0, which item 4 is there
  to prevent. The second leaves an in-process caller on the processors of
  a slot it has given back.
- Fix: start each test from a set that differs from the one expected. Run
  the script (and the `hold` job) with its processors first set to all of
  the machine's, for example
  `preexec_fn=lambda: os.sched_setaffinity(0, range(os.cpu_count()))`. In
  the restore test, set this process to all processors before the slot is
  taken and back in a `finally`. Or assert inside the block that the set
  changed. Add the plant of r35 to ops-1.planted.sh, naming the clean-clone
  test.

#### G2 (not blocking): three parts of the amendment have no test that fails without them (R5)

- (a) The floor in the reserve of slot 1. ADR item 3 asks "its floor
  (decision 1) and 4 GB more". `_slot_memory` adds `floor(floor_of)`
  (resources.py:357). `cli._heavy` passes `floor_of=job` (cli.py:383), and
  the script passes `--floor clean-clone` (clean_clone_gate.sh:227).
  - No test makes the floor matter. The jobs of `hold` in the tests
    (`big`, `second`, `beside` and the others) are not in FLOORS.
    `test_the_gate_check_passes_in_slot_1` calls `heavy()` without
    `floor_of`. The script's tests pass `--floor clean-clone` with a
    reserve of 0, on a machine with many GB available, so 2 GB or 0 GB
    makes no difference. The one test of the reserve plants 99999 GB, which
    refuses with or without the floor.
  - Nor does any test read the default of 4 GB (SLOT_RESERVE_GB,
    resources.py:296). Every test of two slots sets SPECFIRST_SLOT_RESERVE,
    and SLOT_RESERVE_GB appears in no test.
  - So `base = 0.0` at line 357, a dropped `floor_of=job`, a dropped
    `--floor clean-clone`, or SLOT_RESERVE_GB = 0.4 each leave every test
    green. Failure scenario: a clean-clone gate starts in slot 1 with
    4.5 GB available, where the text asks for 6.
- (b) The script closing a descriptor of slot 1 that it inherits
  (clean_clone_gate.sh:119-129). ADR item 5 says every step runs with all
  of them closed.
  - Every test that wraps the script by hand wraps slot 0
    (test_clean_clone.py:81).
  - r32 step 4 cuts the loop to slot 0 (`"${lockfiles[@]:0:1}"`, line
    122). test_clean_clone.py then passes in full. The review's test fails,
    because the process left behind keeps slot 1. On 3d96f88 as committed,
    the review's test passes (step 3).
  - Failure scenario: exactly the form that the sessions use now,
    `flock /run/lock/specfirst-heavy.1.lock ... scripts/clean_clone_gate.sh`.
- Fix:
  - (a) Add one test with the `machine` fixture at, say, 5.0 GB available
    and the default reserve. With slot 0 held by hand,
    `heavy(..., floor_of="clean-clone")` lets slot 1 go (5.0 < 2 + 4), and
    a job without a floor takes it (5.0 >= 4). Assert
    SLOT_RESERVE_GB == 4.0, and add a planted defect for each part.
  - (b) Add the review's test, which can be taken as it is, and a planted
    defect on line 122.

#### G3 (not blocking): section 9.1 of the report shows output that its command does not give, and the table of figures has no command (R8)

- docs/reports/ops-1.md section 9.1 prints
  `$ python3 docs/reports/ops-1.sampler.py /run/lock/specfirst-heavy.lock 3600 3 OUT`
  and then "MemTotal 15.49 GB" and "peak tree PSS 2.17 GB". The sampler of
  3d96f88 divides by 1000^3 and would print 16.63 and 2.33.
- The run was of an earlier copy in the scratch folder that divided by
  1024^3, as the next paragraph says.
- The table that the ADR quotes is "recomputed from its samples.csv",
  with no command and no output, and samples.csv is not in the repository.
- The figures are right (stats.sh above). So this is about the record,
  not about the decision.
- Fix: label the block as the output of the earlier copy (GiB under the
  label GB), not of the committed file. Add the recomputation with its
  command and output; the output of stats.sh above may serve.

#### G4 (not blocking in part 1; part 2 reads it): the ADR and the state record a run of gen-1a that the commit does not hold

- ADR-034 (the amendment, the paragraph after item 7) says "the
  clean-clone gate gen-1a of this change ran under the sampler on slot 0
  (the report, section 9, gives its peak)". docs/state/base.md says the
  same.
- At 3d96f88, section 9 ends with "The tests, the planted defects, the
  gates on a clean clone and CI follow." The text states as done what this
  commit does not yet hold.
- The sampler also watches only the one file it is given
  (ops-1.sampler.py:24 and 47). A gen-1a run that takes slot 1 is not
  seen. It also finds the holder in /proc/locks (line 37), which leaves
  out a lock whose taker has exited (G9). A clean-clone script that takes
  its slot itself, through `resources lock --fd`, is that case: the
  sampler would record "(free)" for the whole run. The run must therefore
  be wrapped by hand in `flock` on the file the sampler watches, so that a
  live process holds it. The hour of section 9.1 saw its holders only
  because a live process took each lock: `flock` by hand, or
  `resources hold`.
- Part 2 checks that the report holds that run and its peak of CORE. If it
  does not, the two sentences must change.

#### G5 (not blocking): three messages about the configuration or a refusal leave out the reason

- (a) clean_clone_gate.sh:108-112. When `resources slot-paths` refuses, as
  with SPECFIRST_HEAVY_SLOTS=two (r31: exit 75, with the reason on
  stdout), the reason lands in `$slots` and is dropped. The script prints
  only "cannot find the slots of the heavy-job lock (python3 -m
  specfirst.resources slot-paths)" and exits 2. Fix: print `$slots` too,
  or send the reason to stderr.
- (b) resources.py:643-645. A job that let slot 1 go for memory and then
  waited out the limit is refused with "no slot of the heavy lock (...) was
  free after 360 min; ...; heavy lock <slot 1>: free". The numbers were
  given once, at line 632, possibly hours earlier. Fix: give the reason in
  the state of a slot that was let go ("free, but under the reserve:
  <numbers>").
- (c) resources.py:344-351 and 357. SPECFIRST_SLOT_RESERVE, and
  SPECFIRST_FLOORS for the floor, are read only when slot 1 is asked.
  - With slot 0 free, a malformed value passes unseen (r31: `lots`, slot 0
    taken, nothing said).
  - With slot 0 held, the job is refused when slot 1 is asked, at once or
    hours later, and the message lacks "refused: <job>:".
  - Fix: read both at the start of `acquire`.

#### G6 (not blocking; for the state): the interim form works, but renames the slots in doctor

- The form that other sessions use now is
  `flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.1.lock <cmd>`.
  It stays correct with this code (r31).
  - The walk finds the wrapper on what that variable makes slot 0, and
    takes nothing.
  - The clean-clone script closes the inherited descriptor.
  - The CORE lock stays /run/lock/specfirst-core.lock.
- But the variable renames the slots.
  - `specfirst doctor`, the first check of every gate, prints
    /run/lock/specfirst-heavy.1.lock as "slot 0 ... (processors 0-3)".
  - It prints /run/lock/specfirst-heavy.1.1.lock as "slot 1 ...
    (processors 4-7)".
  - The clean-clone script creates that second file
    (clean_clone_gate.sh:218).
- Fix, in docs/state after the merge: drop `env SPECFIRST_HEAVY_LOCK=...`
  from the form, since the walk now covers both slot files. Keep
  `taskset -c 4-7` for a wrapper by hand, which sets no processors (ADR
  "Not covered").

#### G7 (not blocking; no failure today): the CORE lock is re-entered per process, not per holder

- `_exclusive` (resources.py:723-727) treats the lock as held when any open
  file of this process carries it. A second thread therefore gets
  `Held(fd=None)`. When the first thread's block ends (`release`, line
  758), the machine's lock goes while the second thread's run of CORE goes
  on.
- Today the only code that runs CORE from threads is `_core_check`, and
  `core_check` holds the lock around all of it (gen/gate.py:538-543), so
  nothing overlaps. A later caller that ran `cdisccore.validate` from a
  pool without that outer lock would lose the exclusion, with no sign.
- Also, resources.py:16-17 says "one run of CDISC CORE at a time in the
  machine", and so does the first line of the comment at cdisccore.py:424.
  A gate step runs up to `core_workers()` (at most 4) runs at once under
  one lock. The docstring of `core_lock` says it right ("one run or step of
  CORE at a time"), and the rest of the comment at cdisccore.py:425-426
  explains the step.
- Fix: say in `core_lock` that re-entry is per process and that threads
  need the outer lock (or count the holders in the process). Write "one
  run or step" in the module docstring.

#### G8 (blocking): a regression of the slots hangs a test for 6 hours instead of failing it

- tests/unit/test_resources.py:720-733 (`test_the_gate_check_passes_in_slot_1`)
  holds slot 0 by hand in a child. It then calls `resources.heavy()` in
  the test's own process and expects slot 1.
- The `slots` fixture removes SPECFIRST_HEAVY_WAIT (line 286), and
  `heavy()` is called without `wait_s`. So the wait has the default limit
  of 6 hours (resources.py:286).
- On c523570, which knows one slot, and on any change that stops taking
  slot 1, the test does not fail. It waits on slot 0 for 6 hours, held by
  its own child. Whatever the run holds is kept that long.
- That is what happened: the author ran the new tests on the old code
  inside the `flock` of the machine's slot 1, and slot 1 stayed held for an
  hour until another session flagged it.
- The tests that wait in a subprocess have limits of 30 s or 120 s; this
  one does not. Rule R5 asks a checker to fail on its planted defect, and
  a 6-hour wait on a shared machine is not a usable failure.
- A SPECFIRST_HEAVY_WAIT in the caller's environment does not shorten
  this wait, because the fixture removes the variable. A run of new tests
  on old code needs a `timeout` around pytest, or must leave this test
  out, as r32 step 2 does.
- Fix: give every in-process wait of the tests a short limit, for example
  `heavy("gate demo", ..., wait_s=5)` in this test. Better, let the `slots`
  and `lock` fixtures set SPECFIRST_HEAVY_WAIT to a few seconds and
  `environment()` restore the default only where a test asserts "waiting
  up to 360 min". Then a regression fails in seconds.

#### G9 (blocking): a slot held by the clean-clone script reads "free" in doctor and in the waiting and refusal lines

- `_state` (resources.py:596-602) says "held" only when `holding_ancestor`
  finds the caller, or when `_locks_pid` finds the lock in /proc/locks.
- /proc/locks leaves out a flock whose taker has exited, and every waiter
  behind it. The kernel shows such a lock with pid 0 in fdinfo and skips it
  in /proc/locks.
- The clean-clone script is exactly that case. `resources lock --fd N`
  puts the lock on the shell's open file and exits, and the shell holds the
  slot for the whole gate.
- r34 A shows it on a temporary file. `flock -n` fails, fdinfo shows
  `FLOCK ADVISORY WRITE 0`, /proc/locks has no line, and `_state` says
  "free". B, with a live taker, says "held by".
- So, for a slot that a clean-clone script holds:
  - `specfirst doctor` prints "free" (report, resources.py:822-829). That
    is the first check of every gate, and item 7 of the amendment says
    doctor prints who holds each slot.
  - The waiting line and the refusal of `_take` (lines 635 and 643-645)
    call such a slot "free" while the job waits on it.
  - `describe_holder` without a note says "a process this one cannot name".
  - The sampler cannot see the run at all (G4).
- Failure scenario: a session reads "heavy lock slot 0 ...: free" in doctor
  or in a refusal, while a clean-clone gate holds that slot. It then
  concludes that the lock is stuck, or plans around a free slot that is
  not free.
- The bug is older than the amendment: ops-1's `report()` had it for the
  one lock. The amendment adds a line per slot, and the `_states` text in
  the wait and in the refusal.
- No test catches it. `test_the_lock_can_be_put_on_an_open_file_of_a_shell`
  (test_resources.py:436-457) sets up exactly this case, but asserts only
  `describe_holder`, which reads the note.
- Fix: in `_state` (and in `describe_holder` without a note), trust the
  note beside the lock first, when its pid is alive and `holds_lock` says
  so, as `describe_holder` already does. Without a note, scan the fdinfo of
  the processes for an exclusive flock on the inode before saying "free".
  Assert `report()` and the wait line in that test of a shell.

### What holds (part 1)

- Slot choice and waiting follow items 2 and 3 (`_take`,
  resources.py:609-647).
  - Every slot is asked without waiting, in order.
  - A slot after the first is held to the reserve only after it is taken.
    It is given back with LOCK_UN on the same descriptor, so a descriptor
    that the script handed in is unlocked in the script's open file too.
  - The job then waits on slot 0 in steps of SLOT_POLL_S and asks the
    others again. With one slot it waits the whole limit, as before.
  - The limit is counted from the start, and the refusal names every slot
    and its holder (but see G5 b and G9).
- Descriptors, in the process: all slots are opened, all are closed on a
  refusal, the others are closed when one is taken, and `release` closes
  the one taken.
- Descriptors handed in by the script (`own` false): Python closes none.
  The script keeps all of them. Every step closes all of them in its
  subshell (clean_clone_gate.sh:248-262), and `finish` closes them after
  `release --pid $$`. A refusal of `lock` or of `require` ends the script
  through `finish` with 75.
- The walk (resources.py:681-685) asks every slot file before any is
  opened. So `flock` by hand on either slot is seen, and so is the interim
  form (G6). The code stays compatible with old code that holds slot 0 by
  hand or in code.
- Processors.
  - `_pin(slot, 0)` moves the calling thread. In `gate`, `build` and
    `hold` that is the main thread, before any pool starts, and its
    children and later threads inherit the set. `release` gives back the
    set of that thread.
  - For the script, `--pid $$` moves the shell, so every step forked after
    `lock` inherits the set. tee started before and is not moved, which
    costs nothing.
  - SPECFIRST_HEAVY_PIN=0 comes from the autouse fixture of
    tests/conftest.py, and the tests of the processors set it back to 1.
- CORE.
  - `cdisccore.validate` is the only code that starts `core.py validate`
    (grep of src, scripts and tests). Every caller goes through it: gen
    check, the gate's planted run and its pool.
  - The step holds its lock from before the planted run to after the pool.
    A refusal becomes CoreError in `validate` and a failed check in the
    step.
- No test can take the machine's locks.
  - The CORE lock sits beside SPECFIRST_HEAVY_LOCK, which the autouse
    fixture points at the session's temporary folder for every test.
  - No module or session fixture of tests/ takes a lock or runs CORE.
  - No test starts a command that takes a slot or runs CORE (gate, build,
    hold, gen check) in a subprocess with an environment of its own. The
    environments of their own in tests/ are those of the reader harness,
    which uses neither specfirst.resources nor cdisccore.
- The script's step subshell keeps the exit code (FAIL with the step's
  code) and the signals: the TERM tests pass (r32 step 1). `trap finish
  EXIT` is not run in the subshell.
- R5 on the 10 new acceptance tests: each fails on c523570 (r32 step 2)
  and passes on 3d96f88 (step 1). Reading the script, each new planted
  defect of ops-1.planted.sh names at least one test that fails on it,
  with G1, G2 and G8 as stated. The planted run itself is part 2.
- The figures of the amendment agree with the samples (stats.sh).
- The pushed text is ASCII with LF endings and a final newline, with no
  home folder and no address (pushcheck: 0 findings on the commit and on
  the tree).

Part 2 follows.

### Part 2

Written 2026-12-09 (UTC), by the reviewer of part 1.

Subject: `git diff 3d96f88 e2c19f2` on `track/ops`, the four commits that
answer part 1. e53ad27 answers G8 and G9. 15b856c fixes a planted text
that was found twice. 317e265 answers G1, G2, G5 and G7, and e2c19f2 adds
the plant of r35. They change 10 files:
- the code: resources.py, the script and gates.py;
- the tests: conftest.py, test_resources.py and test_clean_clone.py;
- lessons 111 and 112, the sampler, ops-1.planted.sh, and a new
  ops-1.r5.sh.

Part 2 also covers the author's runs on e2c19f2 and the drafts of the
report's sections 9.1 and 9.3 to 9.6 (G3, G4). Those drafts, the three gate
logs and ops-1.cases.sh are not committed yet. The code of record is
e2c19f2: the coordinating session says no code has changed since.

#### Scope and method (part 2)

Read:
- the whole diff;
- `_keeper`, `_state`, `_states`, `_take`, `_settings`, `acquire`,
  `describe_holder`, `holding_ancestor` and `report` at e2c19f2;
- `gen.gate.core_workers`;
- every fixture and helper of the two test files that sets the
  environment or starts a process;
- ops-1.planted.sh, ops-1.r5.sh and ops-1.cases.sh;
- the author's outputs in build/;
- the uncommitted section 9.1 of docs/reports/ops-1.md;
- the drafts of 9.3 to 9.6 in `<scratch>`.

Windows git and gh, reading only:

```text
$ git log --oneline 3d96f88..e2c19f2
e2c19f2 ops-1 amendment: plant the helper pinning itself, not the script's shell (review G1)
317e265 ops-1 amendment: review pass 3, part 1 (G1, G2, G5, G7)
15b856c ops-1 amendment: the planted lock defect targets the slot loop (its old text is now there twice)
e53ad27 ops-1 amendment: no test waits hours; a slot the script holds is not reported free
$ git diff --stat 3d96f88 e2c19f2
10 files changed, 424 insertions(+), 37 deletions(-)
$ git status --short
 M docs/reports/ops-1.md
 M docs/reports/ops-1.review.md
?? docs/reports/ops-1.amendment.base-0.gate.log
?? docs/reports/ops-1.amendment.gen-1a.gate.log
?? docs/reports/ops-1.amendment.ops-1.gate.log
?? docs/reports/ops-1.cases.sh
$ cmp build/amend2.<wp>.out docs/reports/ops-1.amendment.<wp>.gate.log   (ops-1, base-0; amend.gen-1a.out for gen-1a)
(no output for any of the three: identical)
$ git grep -n every_processor e2c19f2 -- tests src     (cut)
tests/conftest.py:53:def every_processor():
tests/unit/test_clean_clone.py:296:def test_the_script_and_its_gate_run_on_the_processors_of_the_slot(clean_clone, every_processor):
tests/unit/test_clean_clone.py:297:    assert len(every_processor) > 8  # the script does not start on 4-7
tests/unit/test_resources.py:715:                                                  every_processor):
tests/unit/test_resources.py:716:    assert len(every_processor) > 8  # neither set below is the one the job starts with
tests/unit/test_resources.py:735:                                                                    every_processor):
tests/unit/test_resources.py:738:    assert before == every_processor and {0, 1, 2, 3} < before
$ gh run list --branch track/ops --limit 8     (cut)
48192302097 e2c19f2 ci push completed success 2026-12-09T00:02:18Z
48192302085 e2c19f2 reader push completed success 2026-12-09T00:02:18Z
48190093177 317e265 ci push completed success
48188624246 15b856c ci push completed success
48178506330 e53ad27 ci push completed success
$ gh run view 48192302097 --log | grep ...     (jobs pushcheck and checks: success)
pushcheck: the event 'push': 1 commit, 1 files, 5 lines scanned; 0 findings
pushcheck: the tree of HEAD: 1 commit, 1342 files, 292644 lines scanned; 0 findings
2142 passed, 26 skipped, 77 deselected in 746.21s (0:12:26)
SKIPPED [1] tests/unit/test_clean_clone.py: processors 0 to 7 are needed
SKIPPED [1] tests/unit/test_resources.py: processors 0 to 7 are needed     (2 lines)
```

The other 23 skips in CI are for R and the fetch cache. The three tests of
the processors therefore run only in the gates on the machine (32
processors), and there they run: ops-1 and base-0 report "2168 passed",
with nothing skipped.

The author's runs, read from build/ (outputs condensed):

```text
amend2.r5.out (docs/reports/ops-1.r5.sh, slot 1, 00:45 to 00:55)
== 1. clone at c523570 with the new tests; Python 3.12.3
24 failed in 473.92s (0:07:53)          (22 functions, two with two parameters)
== 2. the code of this checkout, e2c19f2
88 passed in 71.22s (0:01:11)
amend2.planted.out (docs/reports/ops-1.planted.sh, slot 1, 00:55 to 01:04)
clone at e2c19f2; nothing planted: 149 passed in 39.76s
== planted: slot 1 is never asked (amendment, item 2)               4 failed in 191.26s, caught
== planted: a slot the clean-clone script holds is reported free     1 failed in 0.80s, caught
== planted: the helper pins itself, not the script's shell (G1)     1 failed in 1.06s, caught
planted defects not caught: 0            (33 planted)
amend.planted.out (clone at e53ad27, before 15b856c)
== planted: the heavy lock is reported as taken and never taken (issue #54)
src/specfirst/resources.py: the text to break is there 2 times, not once
planted defects not caught: 1
ops-1.amendment.ops-1.gate.log   commit e2c19f2; 2168 passed, 77 deselected in 1768.93s;
                                 27 acceptance tests named, 0 problems; GATE ops-1: PASS
ops-1.amendment.base-0.gate.log  commit e2c19f2; 2168 passed; evidence 8 passed; GATE base-0: PASS
ops-1.amendment.gen-1a.gate.log  commit e2c19f2; 2168 passed; CORE lock /run/lock/specfirst-core.lock: taken;
                                 CORE on 20 datasets: no unexplained finding; GATE gen-1a: PASS
```

`r40.sh` (light: it reads /proc and takes no lock of the machine) times
`_keeper` and `_state` on a free file. That is their slowest case, because
every open file of every process is read. It then reads the three locks as
doctor would:

```text
processes 101, open files 1160
_keeper(free file): min 0.050 s, max 0.083 s
_state(free file): min 0.045 s, max 0.109 s
/run/lock/specfirst-heavy.lock | held by pid 496425 (flock), wrapped by hand
/run/lock/specfirst-heavy.1.lock | held by pid 584257 (flock), wrapped by hand
/run/lock/specfirst-core.lock | free
three states: 0.017 s
```

At 02:40, a run of the same script read slot 0 as "held by pid 498293:
clean-clone read-1a in specfirst-score". That clean-clone gate of another
session had taken the slot itself. The sampler named the same pid at
02:36:05 ("holder: 498293 bash scripts/clean_clone_gate.sh read-1a"). The
taker of that lock, `resources lock`, had ended, so the name came from
fdinfo (lesson 112).

`r42.sh` (light: a file in a temporary folder) runs the committed sampler
on the case of lesson 112. A shell keeps the lock that `flock -x 9` took on
its open file, and the taker has ended. In a second run nothing holds the
file. The columns are utc, holder_pid, holder and waiting, with the command
line cut:

```text
keeper shell pid 666584; flock -n: 1 (1: held)
lines of /proc/locks on the inode: 0
2026-12-09T01:19:06Z,666584,"666584 bash -c exec 9<'...heavy.lock' && flock -x 9 && ...",0
2026-12-09T01:19:07Z,666584,"666584 bash -c exec 9<'...heavy.lock' && flock -x 9 && ...",0
2026-12-09T01:19:07Z,666584,"666584 bash -c exec 9<'...heavy.lock' && flock -x 9 && ...",0
== free
2026-12-09T01:19:08Z,0,"(free)",0
2026-12-09T01:19:09Z,0,"(free)",0
```

`r41.sh` (on slot 1, processors 4-7, a throwaway clone of e2c19f2) runs
three checks:
- A: a test file of the review, which checks that `every_processor` gives
  this thread's processors back after a test that pins itself and fails,
  after a slot whose processors `release` does not give back, and after a
  thread that the test started;
- B: the plant of r35 on the clean-clone processors test, to see which
  assertion fails;
- C: that test with nothing planted.

It waited for slot 1 from 01:18:12 to 03:21:31, and ran in 28 s:

```text
== lock taken 03:21:31; processors [4, 5, 6, 7]
clone at e2c19f2
== A. the fixture
PASSED tests/unit/test_review3b.py::test_2_after_it_the_set_is_back
PASSED tests/unit/test_review3b.py::test_3_a_slot_whose_processors_are_not_given_back
PASSED tests/unit/test_review3b.py::test_4_after_it_the_set_is_back
PASSED tests/unit/test_review3b.py::test_5_a_thread_started_in_the_test_keeps_the_wide_set
PASSED tests/unit/test_review3b.py::test_6_after_it_the_set_is_back
XFAIL tests/unit/test_review3b.py::test_1_a_test_that_pins_itself_and_fails
5 passed, 1 xfailed in 0.14s
== B. planted: _pin(slot, 0)
planted: the text is there 1 time(s)
        assert f"heavy lock {env.slot1}: taken (slot 1, processors 4-7)" in log
>       assert seen.read_text(encoding="ascii").split() == ["Cpus_allowed_list:", "4-7"]
E       AssertionError: assert ['Cpus_allowed_list:', '0-31'] == ['Cpus_allowed_list:', '4-7']
1 failed in 1.19s
== C. nothing planted
1 passed in 1.18s
== end 03:21:59; /tmp/rev3p2 left: 0
```

In A, the set the file starts with is the runner's, {4, 5, 6, 7}:
- test_1 pins its thread to 0-3 and fails, and test_2 then finds the
  runner's set;
- test_3 takes slot 0 with the pin on, and drops `cpus_before` so that
  `release` gives nothing back, and test_4 finds the runner's set;
- a thread started inside the fixture sees every processor (test_5), and
  test_6 finds the runner's set after it.

In B, the line of the log holds and the processors read fails: 0-31, where
4-7 is expected. That is the case of part 1's G1, now caught on a runner
on 4-7.

The cases run (docs/reports/ops-1.cases.sh, build/amend2.cases.out) took
slot 1 just before r41, at 03:20:47. Nothing planted, its four tests
pass. Each case fails on the assertion that its item is about:
- item 3: the `big` job ends at once, where it should wait;
- item 5: the inner job is refused (75), where it should run;
- item 6: "DID NOT RAISE Refused" for the second run of CORE, and
  `[False, False, False]` for the lock held during the step.

The sampler of gen-1a. Its summary is reproduced in the draft of 9.6. Two
scripts of the review read the 2413 samples of holder 496425 (the `flock`
around gen-1a) from its samples.csv. The author's breakdown (`core.py`)
gives the same figures when run again:

```text
$ python3 gen1a_stats.py samples.csv 496425
rows 6961, of holder 496425: 2413, from 2026-12-09T01:12:53Z to 2026-12-09T02:36:03Z
max tree_pss_gb: 2.63 at 2026-12-09T02:01:28Z (core_runs 2, mem_available_gb 11.30)
max core_pss_gb: 2.48 at 2026-12-09T02:01:28Z (core_runs 2, mem_available_gb 11.30)
max swap_used_gb: 0.02 at 2026-12-09T01:12:53Z (core_runs 0, mem_available_gb 14.73)
min mem_available_gb: 10.10 at 2026-12-09T02:05:48Z (tree_pss_gb 2.22, core_runs 2)
samples with CORE running: 1414, from 2026-12-09T01:46:36Z to 2026-12-09T02:35:49Z; core_runs max 2
  1 run(s) at once: 150 samples, core PSS max 1.09 GB
  2 run(s) at once: 1264 samples, core PSS max 2.48 GB
$ python3 gen1a_more.py samples.csv 496425
busy_cpus over the 2413 samples of the holder: median 4.3, max 27.0
2026-12-09T01:46:34Z core_runs 0 mem_available_gb 14.55
2026-12-09T01:46:36Z core_runs 1 mem_available_gb 14.57
samples after 02:30:38 (base-0 ended): 156, CORE running in 149, mem_available_gb at least 11.30
$ python3 core.py samples.csv 496425
0 runs of CORE: 999 samples; CORE PSS at most 0.00 GB, MemAvailable at least 11.68 GB
1 runs of CORE: 150 samples; CORE PSS at most 1.09 GB, MemAvailable at least 12.12 GB
2 runs of CORE: 1264 samples; CORE PSS at most 2.48 GB, MemAvailable at least 10.10 GB
```

What else ran at the time. The sampler watches slot 0 only. A listing of
processes at 02:40:52 shows the interim form of a third slot (G6), on
`/run/lock/specfirst-heavy.2.lock` and processors 8-11. The listing is cut
to those lines, and "started" is 02:40:52 less the elapsed seconds:

```text
$ ps -eo pid,ppid,etimes,args --forest    (02:40:52Z)
573832 flock /run/lock/specfirst-heavy.2.lock taskset -c 8-11 env SPECFIRST_HEAVY_LOCK=...  etimes 10997, started 23:37:35
698551  \_ bash scripts/clean_clone_gate.sh read-2a ...                                       etimes 2216, started 02:03:56
704431      \_ ... python -m pytest -m not evidence -q                                        etimes 1932, started 02:08:40
663177 flock /run/lock/specfirst-heavy.2.lock taskset -c 8-11 env SPECFIRST_HEAVY_LOCK=...  etimes 5219 (waiting)
```

flock(1) starts its command only when it has the lock. So another
process held the file of that third slot from 23:37:35 at the latest
until 02:03:56; I cannot tell what it ran. From 02:03:56, a clean-clone
gate of read-2a held it. That covers all of gen-1a's run, 01:12 to 02:36.

`date`, `cmp` and the reading of /proc above are mine. The runs of the
author are read from their outputs only.

#### The findings of part 1, after e2c19f2

- **G1: resolved.**
  - Each of the three tests of the processors now starts with this
    process on every processor of the machine (fixture `every_processor`,
    conftest.py:52-65). A runner under `taskset -c 4-7`, or in slot 0, no
    longer makes them pass by itself.
  - The restore test asserts that its starting set differs from slot 0's.
  - The plant of r35 is in ops-1.planted.sh, and the clean-clone test
    catches it (1 failed).
  - The fixture, read: `sched_setaffinity(0)` acts on the calling thread,
    and pytest sets the fixture up, runs the test and tears it down in the
    main thread. The `finally` gives back the set it read, after a test
    that fails or pins the thread itself. Only the three tests use the
    fixture. What they start inherits every processor and ends within the
    test (each `hold` job ends, and the hand holders are released in
    `finally`).
  - r41 A runs it: the runner's set comes back after a test that pins
    itself and fails, and after a slot whose processors are not given back.
    r41 B shows the plant of r35 failing on the processors read, on a
    runner on 4-7.
  - See also H1.
- **G2: resolved.**
  - (a) test_slot_1_asks_the_floor_of_the_job_and_4_gb_more uses the
    `machine` fixture at 4.5 GB. A gate through `cli._heavy` lets slot 1
    go (1 + 4 > 4.5), and the refusal gives the reason. A job without a
    floor keeps the slot, and SLOT_RESERVE_GB == 4.0 is asserted.
  - test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone sets the
    floor and the reserve each to 0.7 of the memory available. Without the
    floor, slot 1 would be kept.
  - (b) The review's test is in, as
    test_the_script_wrapped_by_hand_in_slot_1_leaves_no_slot_behind.
  - Each of the five parts has its plant, and each was caught.
- **G3: resolved in the draft, not yet committed.**
  - The uncommitted section 9.1 says that its block is GiB from an earlier
    copy of the sampler. It shows the recomputing command
    (`stats.py`, kept in `<scratch>` because the CSV names other sessions'
    jobs) and its output.
  - Every figure of the table agrees with that output: 2.33, 1.34, 0.99
    and 1.11 GB; the rest 0.89 to 1.35 GB; MemAvailable at least 13.12 GB
    of 16.63; 6.0 and 8.3 GB for two and three jobs.
- **G4: resolved for the run.** gen-1a ran on slot 0, wrapped by hand in
  `flock` (pid 496425), so a living process held the file the sampler
  watches. The sampler was started at 22:38:41Z, 35 s after e53ad27 was
  committed, and the file has not changed since e53ad27
  (`git diff --stat e53ad27 e2c19f2 -- docs/reports/ops-1.sampler.py`: no
  output). The figures are read above. The text of the draft of 9.6 is H3.
- **G5: resolved.**
  - (a) The script prints the reason from `slot-paths` (`${slots:-no
    output}`), with a test.
  - (b) `_states(locks, short)` gives the reason a free slot 1 was let go,
    in the waiting line and in the refusal. The test of G2 (a) asserts the
    end of the refusal.
  - (c) `_settings` (resources.py:710-724) reads the slots, the reserve
    and the floor before anything else, with a test.
  - Each has its plant, caught. One side effect: a job under a wrapper is
    now refused at once when SPECFIRST_SLOT_RESERVE cannot be read, where
    before it ran. That is a refusal of a configuration error, and I take
    it as intended.
- **G6: open, as the author states.** It is to be recorded in
  docs/state/base.md and the report, which do not have it yet. The listing
  above shows that the sessions also use an interim third slot,
  heavy.2.lock on processors 8-11 (see H3).
- **G7: resolved.** The module docstring says "one run or step", and
  `core_lock`'s docstring says that re-entry is per process and that
  threads need one block around them. The comment at cdisccore.py:424
  still opens with "One run of CORE at a time", but its next lines explain
  the step. That is enough.
- **G8: resolved.**
  - conftest.py:49 sets SPECFIRST_HEAVY_WAIT=120 for every test, and the
    `lock` and `slots` fixtures no longer remove it.
  - test_the_gate_check_passes_in_slot_1 waits 10 s (test_resources.py:797)
    and is named under "slot 1 is never asked".
  - On c523570 the 24 new tests failed in 474 s with no hang, and that plant
    failed in 191 s.
  - Subprocesses are a separate matter: H2.
- **G9: resolved.**
  - `_state` asks `_keeper` (resources.py:487) when /proc/locks names
    no taker. `describe_holder` says "on an open file whose taker has
    ended".
  - test_a_lock_kept_after_its_taker_ended_is_held covers the case, and
    its plant was caught.
  - A free slot costs 0.05 to 0.11 s (r40). The sampler finds such a
    holder (r42), and did so on the machine at 02:36:05.
  - `_keeper` matches the `lock:` lines of fdinfo by device and inode,
    written as /proc/locks writes them. There the kernel lists only the
    locks granted on that open file, never a wait, as the docstring
    says.
- **Found by the author, not by part 1: 15b856c.** Since the amendment, the
  planted text of "the heavy lock is reported as taken and never taken"
  (issue #54) is found twice. The 8-space line of `_exclusive` also occurs
  inside the 12-space line of `_take`, so `mutate` refused it, and the
  planted run at e53ad27 reported "not caught: 1". The plant now targets the
  slot loop and is caught. Part 1 read the planted script but did not
  check that each old text is found once.

#### New findings (part 2)

H3 is blocking for section 9.6 as drafted, and for nothing else. H1, H2
and H4 are not blocking.

##### H1 (not blocking): two tests of the processors fail on a machine of exactly 8 processors

- test_resources.py:716 and test_clean_clone.py:297 assert
  `len(every_processor) > 8`. `needs_eight` (test_resources.py:709,
  test_clean_clone.py:99) runs them from 8 processors up.
- With 8 processors, `every_processor` is {0, ..., 7}. That differs from
  both {0-3} and {4-7}, which is all the comments ask for. So `> 8` makes
  both tests fail there, instead of testing.
- The machine has 32, and CI skips them, so nothing fails today.
- Failure scenario: a runner or a WSL setting of 8 processors fails the
  gate ops-1 on two tests that would pass.
- Fix: `>= 8`. Or assert what is meant: that the starting set differs from
  `slot_cpus(0)` and `slot_cpus(1)`.

##### H2 (not blocking): "every wait in a test 120 s at most" does not hold for the jobs the tests start

- conftest.py:49 bounds the waits of the test process. But `environment()`
  (test_resources.py:242-247) and the `clean_clone` fixture
  (test_clean_clone.py:59-61) remove SPECFIRST_HEAVY_WAIT from what they
  start. So `hold` jobs and the script wait with the default of 6 hours.
  Some tests rely on that, for example the assertion of
  "waiting up to 360 min".
- Each such wait is bounded only by the subprocess timeout of its test
  (20 to 120 s). A `Popen` whose `communicate(timeout=30)` expires is not
  killed: it stays and waits on the test's file.
- Failure scenario: a regression in which a waiting job never takes a freed
  slot fails the test after 30 s, as it should. But it leaves a `hold`
  process alive for up to 6 hours in each such test. The processes hold
  none of the machine's slots, because pytest's `subprocess` closes
  inherited descriptors. They are clutter, not a hang.
- Lesson 111, conftest's docstring and the draft of report 9.2 ("every
  wait in a test 120 s at most") claim more than this.
- Fix: say "in the test process". Or give `environment()` and the fixture
  a default of 120 s that the tests about 360 min override, and kill a
  `Popen`'d job in `finally` when it has not ended.

##### H3 (blocking for section 9.6 as drafted): the measurement is described with a wrong unit and too few jobs

The draft of 9.6 (`<scratch>`/slots/sec9d.md) is the evidence that G4
asked for, and the next amendment (a third slot) is to cite it. Five
points do not match the data:

- (a) "`gen.gate.core_workers` gave the step two runs (about 13.6 GB
  available ...)". The sampler gives 14.57 GB at the first sample with
  CORE (01:46:36Z). 13.6 is that figure in GiB (14.57 / 1.0737 = 13.57),
  which is lesson 110 again.
- (b) "3000 MB a run" and "`CORE_RUN_MEMORY_MB` (3000) is about twice what
  a run took". `available_memory_mb` divides kB by 1024
  (gen/gate.py:380-388), so 3000 is MiB, or 3.15 GB. One run alone peaked
  at 1.09 GB, and two at 2.48 GB, 1.24 GB each. 3000 MiB is 2.5 to 2.9
  times that.
- (c) "For all 83 minutes, slot 1 held the gates ops-1 and then base-0".
  base-0 ended at 02:30:38. For the last 5.4 minutes of gen-1a (156
  samples, CORE running in 149), slot 1 held another session's
  clean-clone gate gen-2a. Its script (pid 723627) is a child of the
  `flock` on slot 1 (pid 604988), and at 02:45:08 it had run 866 s, so it
  started at 02:30:42.
- (d) "The two slots ran at once, with CORE in one of them", then "A third
  job as large as gen-1a, beside that point, would leave about 7.5 GB". By
  then a third heavy job was already running. The interim third slot
  (heavy.2.lock, processors 8-11) was held during all of gen-1a's run.
  Until 02:03:56 I cannot name the process that held it. From then on, a
  clean-clone gate of read-2a held it (listing above). The lowest point,
  10.10 GB at 02:05:48, came two minutes after that gate started. So the
  10.10 GB was with three jobs, and the 7.5 GB describes a fourth.
- (e) The command block shows ops-1 and base-0 as two `flock` commands.
  They ran under one `flock` on slot 1, after the R5 and planted runs (the
  author's gates2.sh). That should be said, or the command shown as run.
- Failure scenario: the amendment for a third slot cites "two slots, 10.10
  GB left, room for a third". That would undercount the load the machine
  carried by one job, in a GB that is partly GiB.
- What the data supports is, if anything, stronger. Three heavy jobs, one
  of them with two runs of CORE, left at least 10.10 GB, and swap stayed
  at 0.02 GB. But the report must say what ran.
- Fix:
  - write 14.6 GB (or 13.6 GiB, labelled);
  - write 3000 MiB (3.15 GB), about 2.5 to 2.9 times a run;
  - date the end of base-0, and name gen-2a after it;
  - state the interim third slot and its job, with the listing or its own
    evidence, and that the sampler did not follow it;
  - show the command of gates2.sh.
  - The same "3000 MB" in 9.1 should be "3000 MiB"; its count of two runs
    at 14.60 GB is right.

##### H4 (not blocking; for the amendment of a third slot): the CORE step counts the machine's processors, not its slot's

- `core_workers` takes `processors = os.cpu_count()`, which is 32
  (gen/gate.py:372-376), while the slot gives the gate 4.
- With POOL_SIZE 1 and MAX_WORKERS 4, the rule allows 4 runs, and so do
  the processors. Only memory holds the step to 2 here. A third run needs
  18000 MiB available, because the step uses half at 3000 MiB a run, and
  this machine has 16.63 GB in all.
- So nothing changes today. On a machine with more memory, a slot of 4
  processors would start 4 runs of CORE on them.
- Fix, with the third slot: count `len(os.sched_getaffinity(0))`.

#### What holds (part 2)

- The code of e2c19f2 does what G1, G2, G5, G8 and G9 asked, each with a
  test and a plant. The planted run catches 33 of 33, the plant of r35
  included.
- R5:
  - the 24 new tests fail on c523570, with no hang, and pass on e2c19f2
    (r5.sh);
  - the R5 run on e53ad27 that draft 9.3 mentions (19 tests, 19 failed)
    has no output that I saw; I do not rely on it.
- The gates ops-1, base-0 and gen-1a pass on clean clones of e2c19f2. The
  committed copies of their logs are byte for byte the outputs.
- doctor prints one line per slot and one for CORE, and it names a hand
  wrapper and the caller (gen-1a log, lines 38-40). The CORE step of
  gen-1a takes the CORE lock.
- The workflows ci and reader passed on all four pushes. On e2c19f2, both
  jobs of ci passed, and pushcheck found 0 findings on the push and on the
  tree.
- `_keeper` costs at most about 0.1 s and runs only when /proc/locks names
  no taker. A slot that a clean-clone script holds is now named, in the
  repository's test, in r42, and on the machine at 02:36 and 02:40.
- The drafts of 9.3 to 9.5 agree with the outputs they quote. Their
  counts check out: 12 + 12 + 9 = 33 plants, and 24 tests from 22
  functions.
- ops-1.cases.sh plants the same three texts as ops-1.planted.sh (items 3,
  5 and 6). Its output (build/amend2.cases.out, read above) shows each one
  failing on the assertion of its item. The placeholder of draft 9.5 is to
  take that output.

#### Summary of pass 3

Part 1 found two blocking points in 3d96f88: a regression could hang a test
for 6 hours (G8), and a slot held by the clean-clone script read "free"
(G9). e53ad27 to e2c19f2 fix both, together with G1, G2, G5 and G7. Each
fix has a test that fails without it. The three clean-clone gates pass on
e2c19f2, and so does CI. G3 is fixed in the draft of 9.1. G4's run was
made and its numbers hold. G6 is with the author, for the state.

H3 must be fixed before section 9.6 is committed. It is a matter of the
text, not of the code: a figure in GiB labelled GB, a MiB constant called
MB, and a third heavy job left out. H1, H2 and H4 are recommendations.

Verdict: SIGNED (pass 3) of e2c19f2, the code, tests and gates. Section 9.6
of the report is signed only as corrected for H3: the commit that adds
sections 9.3 to 9.6 needs a check of H3 and nothing else.

#### Check of H3 on b8ffb2d

b8ffb2d adds sections 9.3 to 9.7 of the report, the three gate logs and
ops-1.cases.sh, commits this file as it was left, and updates
docs/state/base.md. As asked, I checked H3 and nothing else.

```text
$ git diff --stat e2c19f2 b8ffb2d -- src tests scripts .github Makefile
(no output: no code, test, script, CI or Makefile change)
$ git show b8ffb2d:docs/reports/ops-1.md | grep -n "CORE_RUN_MEMORY_MB\|3000 M"     (cut)
646:half the free memory allows at 3000 MiB (3.15 GB) each (2 at the median above), so
925:  available when the first started (01:46:36), and it counts 3000 MiB
926:  (`CORE_RUN_MEMORY_MB`, 3.15 GB) a run. That is 2.9 times what one run
1032:- ADR-034's amendment says "3000 MB" a run of CORE; the constant is in
$ git show b8ffb2d:docs/reports/ops-1.md | grep -n "7\.5 GB\|13\.6\|about twice\|For all 83"
(no output)
```

Section 9.6, read against the data of part 2:
- (a) It says 14.57 GB was available at 01:46:36, when the first run of
  CORE started, which is the sampler's figure.
- (b) It says 3000 MiB (`CORE_RUN_MEMORY_MB`, 3.15 GB) a run: 2.9 times
  one run alone (1.09 GB) and 2.5 times a run of two (1.24 GB). 9.1 says
  "3000 MiB (3.15 GB)". The ADR's "3000 MB" is listed under "Not done"
  (line 1032).
- (c) It says slot 1 held ops-1 until 01:38, base-0 until 02:30:38, and
  another session's gen-2a gate from 02:30:42.
- (d) It names the interim third slot (heavy.2.lock, processors 8 to 11)
  as held all along. read-2a's gate held it from 02:03:56, and before that
  a process the review could not name. It says the 10.10 GB low point had
  three heavy jobs, and at most 6.53 GB of 16.63 GB in use. The line
  "7.5 GB for a third" is gone.
- (e) The command block shows the one `flock` on slot 1 as run (R5, the
  planted run, then ops-1 and base-0), and the `flock` on slot 0 with the
  sampler, with the output files left out.

H3: resolved. H1, H2, H4 and G6 are under "Not done" in the report and in
docs/state/base.md, for the amendment of a third slot. No blocking finding
remains.

Verdict: SIGNED (pass 3) of b8ffb2d (code of record e2c19f2)

#### Check of the merge of main

Written 2026-12-09 (UTC). The subject is two commits:
- 78f2b27 merges origin/main (da974f5) into track/ops (b8ffb2d).
- 6ec672d commits the check of H3 above.

Main had moved since c523570 (repo-1, phmpt-assess, site-1), and its code
in cli.py and gates.py came with it. Windows git, reading only:

```text
$ git log --format='%h %p' -1 78f2b27; git rev-parse --short=7 origin/main; git merge-base b8ffb2d origin/main
78f2b27 b8ffb2d da974f5
da974f5
c523570                                   (the base of this change)
$ git diff --name-only origin/main 78f2b27, less the files c523570..b8ffb2d changes
CHANGELOG.md
$ the files only main changed, where 78f2b27 differs from origin/main
CHANGELOG.md
$ the files only the branch changed, where 78f2b27 differs from b8ffb2d
docs/reports/ops-1.md  docs/reports/ops-1.planted.sh  docs/reports/ops-1.r5.sh
docs/reports/ops-1.sampler.py  src/specfirst/resources.py  tests/conftest.py
tests/unit/test_resources.py
$ the files both changed: the changed lines of each side (sorted), against what 78f2b27 adds to the other side
CLAUDE.md, docs/state/base.md, src/specfirst/cli.py: equal, both ways
src/specfirst/gates.py: equal, but for "# lesson 112: ..." now "# lesson 121: ..."
docs/lessons.md: main's rows kept; the rows 110-112 of b8ffb2d are 119-121, equal but for the number
$ git diff -U0 b8ffb2d 78f2b27 -- (the seven files above, and gates.py)     (every changed line)
"lesson 110" -> "lesson 119", "lesson 111" -> "lesson 120", "lesson 112" -> "lesson 121";
in ops-1.md also a note at the head of section 9 on the old numbers
$ git grep -nE "lesson(s)? (11[0-9]|12[0-9])|lessons? [0-9, and]*1(1[0-9]|2[01])\b" 78f2b27 -- src tests scripts CLAUDE.md docs/state docs/decisions docs/reports/ops-1.*
the old numbers remain only at ops-1.md:790 and :902, inside quoted output; the rest cite 119-121,
and docs/state/base.md:271 cites main's lesson 117
$ git diff origin/main 78f2b27 -- CHANGELOG.md
+  and a CI job). The heavy lock has two slots, each with its own
+  processors, and a run of CDISC CORE holds a lock of its own (the
+  amendment of ADR-034).
$ git diff --stat 78f2b27 6ec672d; git status --short
 docs/reports/ops-1.review.md | 42 ++++++++++++++++++++++++++++++++++++++++++
(no output: the check of H3 is committed as it was left)
```

`r43.sh` is light: no test suite and no lock of the machine. It runs the
two checks the coordinating session named at HEAD, and the release check
also on origin/main, in a throwaway clone of da974f5:

```text
== HEAD: python -m specfirst.lessons --against origin/main --head HEAD
lessons: 121 rows, numbered 1 to 121, and none of the new ones is on origin/main
== HEAD: python -m specfirst.release check
release: [Unreleased]: git added ADR-043 in the history up to HEAD; the changelog does not list them
release: FAILED
== origin/main (da974f5): python -m specfirst.release check
release: [Unreleased]: git added ADR-043 in the history up to HEAD; the changelog does not list them
release: FAILED
== origin/main: python -m specfirst.lessons --against HEAD --head HEAD
lessons: 118 rows, numbered 1 to 118, and none of the new ones is on HEAD
```

- The merge keeps every change of each side. Only lines of this branch
  were edited, and only to renumber its three lessons. The note at the
  head of section 9 explains the old numbers in the quoted outputs and in
  this review.
- The release check fails on origin/main exactly as on HEAD, on ADR-043,
  which main added. The merge adds no ADR. That check runs in
  release.yml, on a tag only, and in main's gate repo-1. It does not run
  in the workflow ci, so it is main's to fix before a tag. It is not a
  finding of this change.
- The new form is already in use. In build/amend3.planted.out, the `hold`
  of planted.sh takes "slot 1, processors 4-7" itself. In
  build/amend3.gen-1a.out, the script waits, naming both holders from
  their notes (the clean-clone gate of read-1a on slot 0, the `hold` on
  slot 1).

When this was written, these were still running on 6ec672d:
- the workflow ci (the workflow reader had passed);
- the planted run (its first 10 plants caught);
- the clean-clone gates ops-1, base-0 and gen-1a.

They are not part of this check. The coordinating session reads their
outputs, build/amend3.{planted,ops-1,base-0,gen-1a}.out.

The merge itself raises no finding.

Verdict: SIGNED (pass 3) of 6ec672d for the merge of main, on the
condition that CI and the three gates on 6ec672d pass

#### Check of the second merge of main

Written 2026-12-09 (UTC).

The condition above is met:
- The gate logs that 22b51c1 commits (docs/reports/ops-1.merge.<wp>.gate.log)
  name commit 6ec672d, and end "GATE ops-1: PASS", "GATE base-0: PASS" and
  "GATE gen-1a: PASS".
- The workflows ci and reader passed on 6ec672d.
- 22b51c1 changes docs only. This file in it is the check above, as
  written.

The subject is 391713c, which merges origin/main (93d04eb, the merge of
read-1d) into track/ops (22b51c1). Their merge base is da974f5, the main of
the first merge. Main changed 20 files in 10 commits. The branch changed four
of them too: cli.py, gates.py, CLAUDE.md and lessons.md. Main also took
lessons 119 to 123. Windows git, reading only, with the same method as
the first check:

```text
$ git log --format='%h %p' -1 391713c; git rev-parse --short=7 origin/main; git merge-base 22b51c1 origin/main
391713c 22b51c1 93d04eb
93d04eb
da974f5
$ the files only main changed (da974f5..93d04eb), where 391713c differs from 93d04eb
(none)
$ the files where 391713c differs from 93d04eb, less the files of the branch
(none)
$ the files only the branch changed, where 391713c differs from 22b51c1
docs/reports/ops-1.md  docs/reports/ops-1.planted.sh  docs/reports/ops-1.r5.sh
docs/reports/ops-1.sampler.py  src/specfirst/resources.py  tests/conftest.py
tests/unit/test_resources.py
$ the files both changed: the changed lines of each side (sorted), against what 391713c adds to the other side
CLAUDE.md, src/specfirst/cli.py: equal, both ways
src/specfirst/gates.py: equal, but for "# lesson 121: ..." now "# lesson 126: ..."
docs/lessons.md: rows 1 to 123 equal to 93d04eb's (119 to 123 are read-1d's); 124 to 126 are
22b51c1's 119 to 121, equal but for the number; 126 rows, in order
$ git diff -U0 22b51c1 391713c -- (the seven files above, and gates.py)   (the citations of lessons)
removed: lesson 119 (3), lesson 120 (5), lesson 121 (7), "lesson 121, and 9", "lessons 120 and 121"
added:   lesson 124 (3), lesson 125 (5), lesson 126 (7), "lesson 126, and 9", "lessons 125 and 126"
17 lines of citations; gates.py also gains read-1d's lines (as on 93d04eb); besides these, only
the note at the head of section 9 and, in 9.8, "lessons are 119 to 121" made "became 119 to 121"
$ git grep -nE "lessons? [0-9, and]*\b1(09|1[0-9]|2[0-9])\b" 391713c -- src tests scripts CLAUDE.md docs/state docs/decisions docs/reports/ops-1.* ...
the branch's files cite 124-126; the old numbers remain only at ops-1.md:791 and :903, inside quoted
output; read-1d's citations (lesson 117, 120, 121, 122, 123 in roundcheck.py, roundgate.py,
pushcheck-allow.txt, docs/state/read.md, test_rounds.py) are in files only main changed: untouched
$ git show 391713c:CLAUDE.md | wc -l          (test_layout.py: under 60)
59
```

The note at the head of section 9 now reads "At the merges with main they
became 119 to 121, then 124 to 126, since main had taken 110 to 123
meanwhile". 9.8's account of the first merge keeps "119 to 121", which was
true of that merge, now in the past tense. CLAUDE.md holds read-1d's
bullet on `specfirst round`
and this change's bullet on the slots.

`r44.sh` is light: no test suite and no lock. It runs the lessons check
and the release check at HEAD, and the release check on 93d04eb in a
throwaway clone:

```text
== HEAD: python -m specfirst.lessons --against origin/main --head HEAD
lessons: 126 rows, numbered 1 to 126, and none of the new ones is on origin/main
== HEAD: python -m specfirst.release check
release: [Unreleased]: git added ADR-039, ADR-043 in the history up to HEAD; the changelog does not list them
release: FAILED
== origin/main (93d04eb): python -m specfirst.release check
release: [Unreleased]: git added ADR-039, ADR-043 in the history up to HEAD; the changelog does not list them
release: FAILED
```

- The merge keeps every change of each side. Read-1d's code in cli.py and
  gates.py is there line for line, and so is the gate read-1d. Only this
  branch's lines were edited, to renumber its three lessons a second
  time.
- The release check fails the same way on main, now on ADR-039 as well
  as ADR-043. Both come from main, so this is main's gap, as before.
- When this was written, the workflow reader had passed on 391713c. The
  workflow ci and the three gates on 391713c (build/merge2.<wp>.out) were
  still running, so they are not part of this check.

Verdict: SIGNED (pass 3) of 391713c for the second merge of main, on the
condition that CI and the three gates on 391713c pass

## Pass 4

Reviewer: a fresh-context agent, 2026-12-09 (UTC).

Subject: the second amendment of ADR-034 (four slots, `cancel`, the queue
by hand named) on `track/ops`, `git diff a257938 f6bad51`. a257938 is
origin/main and f6bad51 merges it, so the diff is exactly the track's
change; the first amendment is already on main. The commits are 6573d16
(the change), 035cdaa (two tests corrected), b92ba4e (merge of main),
4fe6461 (the fix of CI, lesson 151) and f6bad51 (merge of main's docs).
Also read: the draft of section 10 of the report (not yet in the
repository; its TODO markers are filled after the gates), the outputs
build/second.{tests,planted,ops-1,base-0,gen-1a}.out, the author's run
scripts and their outputs in `<scratch>` (outside the repository), and the
failed CI run 48343528401. I did not write the change. The decisions the
base session approved for the owner (four slots, the reserve, `cancel` as
specified) are not reopened; the review checks that the code, tests and
texts do what the amendment says.

### Scope and method

Read in full: the second amendment of ADR-034; the new and changed code of
src/specfirst/resources.py and every function it calls (`_take`,
`acquire`, `_exclusive`, `holds_lock`, `_keeper`, `describe_holder`,
`report`, `main`); `gen.gate.core_workers`; gates.py (OPS_TEST_FILES,
OPS_ACCEPTANCE, `ops_problems`, `junit_problems`); the new and changed
tests and tests/conftest.py; docs/reports/ops-1.planted.sh (its helper and
the 11 new plants); docs/reports/ops-1.hooks-worktrees.sh; the lock and
trap of scripts/clean_clone_gate.sh; scripts/env.sh and env/install.sh;
CLAUDE.md, CHANGELOG.md, lessons 149 to 151, and the changed parts of
docs/state/base.md and docs/reports/ops-1.md.

Windows git, reading only:

```text
$ git log --oneline a257938..f6bad51
f6bad51 Merge origin/main into track/ops: base's SME list pass 18 and PLAN.md section 6 (docs only)
4fe6461 ops-1 second amendment: the test of the queue by hand pins the count of processors (CI has 4); lesson 151
b92ba4e Merge origin/main into track/ops: site-2 and real-6; lessons 149 and 150 follow main's 148
035cdaa ops-1 second amendment: two tests read the new notes right; the gate names the new tests
6573d16 ops-1 second amendment: four slots, cancel, the hand queue named (ADR-034)
$ git diff --stat a257938 f6bad51 | tail -n 1
 14 files changed, 765 insertions(+), 63 deletions(-)
$ git diff --stat 4fe6461 f6bad51          (what the last merge brings; condensed)
PLAN.md, docs/reports/sme-review.review.md, docs/state/base.md, docs/state/real.md,
docs/state/sme-review.md: 430 insertions(+), 27 deletions(-); no file of the track's code
$ git diff a257938 f6bad51 -- docs/decisions/ADR-034.md | grep -c '^-[^-]'
0                                          (the amendment is appended; nothing above it changes)
$ for each of the 14 files: CR bytes, bytes above 0x7F, final LF of the blob at f6bad51
none with a CR or a high byte; every one ends in LF
$ git show f6bad51:CLAUDE.md | wc -l
59
$ git grep -nE "lessons? 1(2[7-9]|[3-5][0-9])\b" f6bad51 -- src tests scripts CLAUDE.md CHANGELOG.md
    docs/state/base.md docs/decisions/ADR-034.md docs/reports/ops-1.* .github     (condensed)
six citations, of lesson 149 (ADR-034, ops-1.md, base.md, resources.py, test_resources.py)
and lesson 151 (test_resources.py); none of 127, the number of the approved text
$ git rev-parse --short 859570a^
3ab42dc
```

Under WSL (Ubuntu-24.04, as root), with script files in
`<scratch>/review4/`. Each starts with `cd` into the checkout and
`. scripts/env.sh`, with the git location variables unset. `light.sh`,
`exp.sh`, `exp2.sh` and `cc8.sh` are light: no test suite and no slot of
the machine. `exp.sh` and `exp2.sh` set SPECFIRST_HEAVY_LOCK to a fresh
folder in /tmp (two slots, reserve 0, no pinning), never the files of
/run/lock, and delete it. `outer.sh` runs `inner.sh` under
`python -m specfirst.resources hold review-ops`.

`light.sh`:

```text
$ nproc
32
$ python -m specfirst.lessons --against origin/main --head HEAD
lessons: 151 rows, numbered 1 to 151, and none of the new ones is on origin/main
exit 0
$ python -m specfirst.pushcheck commits a257938..f6bad51
pushcheck: a257938..f6bad51: 5 commits, 27 files, 776 lines scanned; 0 findings
exit 0
$ python -m specfirst.asciicheck
ASCII check: 1428 files checked, 0 with non-ASCII bytes
$ ruff check src/specfirst/resources.py src/specfirst/gen/gate.py src/specfirst/gates.py tests/unit/test_resources.py tests/unit/test_gen_gate.py
All checks passed!
exit 0
$ bash -n docs/reports/ops-1.planted.sh && bash -n docs/reports/ops-1.hooks-worktrees.sh
syntax ok
$ python3 -m specfirst.resources slot-paths   (PYTHONPATH=src)
/run/lock/specfirst-heavy.lock
/run/lock/specfirst-heavy.1.lock
/run/lock/specfirst-heavy.2.lock
/run/lock/specfirst-heavy.3.lock
$ python -m specfirst.resources cancel no-such-job-of-review4
no job named 'no-such-job-of-review4' of this checkout holds or waits for a slot
exit 1
$ SPECFIRST_HEAVY_SLOTS=x python -m specfirst.resources cancel anything
SPECFIRST_HEAVY_SLOTS: 'x' is not a number of slots (1 or more)
exit 75
$ the notes in /run/lock at the time: keys (the value of root not printed); whether the pid lives
specfirst-waiting/1466616.json keys checkout,job,pid,since,start,root alive
specfirst-heavy.1.lock.holder keys job,pid,since alive
specfirst-heavy.3.lock.holder keys checkout,job,pid,since,start,root alive
specfirst-heavy.lock.holder keys checkout,job,pid,since alive
```

`outer.sh` (`inner.sh` runs pytest with `-p no:cacheprovider -q -rfs`;
"as on N processors" loads a plugin from a temporary folder,
`os.cpu_count = lambda: N`, into the test process; output condensed to the
summary lines):

```text
== queued at 2026-12-09T17:47:25Z
heavy lock /run/lock/specfirst-heavy.lock: held by pid 1394229: review, since 2026-12-09T17:45:48Z; heavy lock /run/lock/specfirst-heavy.1.lock: held by pid 1298912: gate, since 2026-12-09T16:08:35Z; heavy lock /run/lock/specfirst-heavy.2.lock: held by pid 1370142 (flock), wrapped by hand; heavy lock /run/lock/specfirst-heavy.3.lock: held by pid 1415461: ops-tests3, since 2026-12-09T17:39:27Z (1 waiting by hand, who take it before this job); waiting up to 360 min
heavy lock /run/lock/specfirst-heavy.lock: taken after 108 s (slot 0, processors 0-3)
== slot taken at 2026-12-09T17:49:14Z; processors 0-3
$ pytest tests/unit/test_resources.py tests/unit/test_gen_gate.py::test_runs_of_core_are_counted_by_the_processors_of_the_slot
55 passed in 24.41s
$ pytest -p cpu4 tests/unit/test_resources.py          (as on 4 processors)
SKIPPED [1] tests/unit/test_resources.py:902: more than 8 processors are needed
SKIPPED [1] tests/unit/test_resources.py:922: more than 16 processors are needed
SKIPPED [1] tests/unit/test_resources.py:943: more than 8 processors are needed
51 passed, 3 skipped in 22.38s
$ pytest -p cpu8 tests/unit/test_resources.py          (as on 8; the same three skips)
51 passed, 3 skipped in 22.32s
$ pytest -p cpu12 tests/unit/test_resources.py         (as on 12)
SKIPPED [1] tests/unit/test_resources.py:922: more than 16 processors are needed
53 passed, 1 skipped in 22.63s
== hold exit 0 at 2026-12-09T17:50:47Z
```

`cc8.sh`, the other test of pass 3's H1, as on 8 processors:

```text
$ (os.cpu_count 8) pytest -q -rfs tests/unit/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot
E       assert 8 > 8
E        +  where 8 = len({0, 1, 2, 3, 4, 5, ...})
FAILED tests/unit/test_clean_clone.py::test_the_script_and_its_gate_run_on_the_processors_of_the_slot
1 failed in 7.29s
```

`exp2.sh`: a job of the code (`python -m specfirst.resources hold JOB --
true`, started directly, so that `$!` is its pid) waits while both slots
are held by `flock` by hand; then the slot is let go, or the job is ended
by a signal, then `cancel JOB`; last, the walk of /proc that `cancel`
makes, timed. (A first form, `exp.sh` parts a to d, started the job
through a shell function: `$!` named the subshell, so those parts tested
nothing and are left out. Its parts e to g are below.)

```text
== a: a waiter takes slot 0 when it is let go
note while it waits: present
exit 0; its note: removed
== a waiter ended by kill -TERM (not by cancel)
note while it waits: present
exit 143; its note: left
not stopped: pid 1465646: job-TERM, waiting for a slot, in specfirst-ops: it has ended (its note is removed)
cancel exit 1; its note: removed
== a waiter ended by kill -KILL (not by cancel)
note while it waits: present
exit 137; its note: left                   (condensed: bash's line "Killed" dropped)
not stopped: pid 1465688: job-KILL, waiting for a slot, in specfirst-ops: it has ended (its note is removed)
cancel exit 1; its note: removed
== the walk of /proc that cancel makes (resources._tree), 5 times
processes: 95; ms: 2.5, 1.7, 1.6, 1.7, 1.6
== scratch folder removed: yes
```

`exp.sh`, parts e to g. In e, a note is planted for a live `sleep` with
this checkout's root and its start time plus one; in f, a holder note of
slot 0 for the same process, with its true start and no `root`, as the
code before this change writes it; in g, `hold forker-N -- bash -c 'while
:; do sleep 23.45N & sleep 0.005; done'` takes a free slot, and after
0.5 s `cancel forker-N --holder`; then the processes whose command line is
exactly that `sleep` are counted (condensed: lines of bash about processes
that ended while the count read /proc dropped):

```text
== e: a note whose pid lives but is not the job (start differs), cancel twice
not stopped: pid 1460096: job-e, waiting for a slot, in specfirst-ops: the process is not the one recorded (its start time differs)
exit 1
not stopped: pid 1460096: job-e, waiting for a slot, in specfirst-ops: the process is not the one recorded (its start time differs)
exit 1; the note: left; the process alive: yes
== f: a holder note of this checkout without root (written by the code before the amendment)
not stopped: pid 1460096: job-f, holding slot 0 (/tmp/review-ops-exp.kjQUDl/heavy.lock), in specfirst-ops: a job of another checkout
exit 1
== g: cancel --holder on a job that starts a process every 5 ms
stopped pid 1460231: forker-1, holding slot 0 (/tmp/review-ops-exp.kjQUDl/heavy.lock), in specfirst-ops; and every process under it
trial 1: job exit 143; processes started under it still running after cancel: 0
(trials 2 and 3 the same: exit 143, 0 still running)
== scratch folder removed: yes
```

GitHub, read only, with the portable gh (condensed to the lines named):

```text
$ gh run view 48343528401 --json headSha,conclusion,headBranch,workflowName
{"conclusion":"failure","headBranch":"track/ops","headSha":"b92ba4e465ae8be855ca17bca5a562e20cf1136d","workflowName":"ci"}
$ gh run view 48343528401 --log-failed | grep -E "FAILED|passed|failed|processors 4-7|no processors"
E         - y.1.lock (processors 4-7): held by pid 6447 (flock), wrapped by hand; waiting by hand: pid 6451
E         + y.1.lock (no processors of its own here): held by pid 6447 (flock), wrapped by hand; waiting by hand: pid 6451
FAILED tests/unit/test_resources.py::test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not - AssertionError: ...
1 failed, 2383 passed, 28 skipped, 91 deselected in 824.91s (0:13:44)
$ gh run list --branch track/ops --limit 2        (at 2026-12-09T17:59:53Z)
ci      f6bad51  completed  success  (48364198674)
reader  f6bad51  completed  success  (48364198379)
$ gh run view 48364198674 --log | grep -E " passed| failed|pushcheck: |lessons: "
checks: 2384 passed, 28 skipped, 91 deselected in 1062.92s (0:17:42)
checks: lessons: 151 rows, numbered 1 to 151, and none of the new ones is on origin/main
pushcheck: pushcheck: the event 'push': 2 commits, 3 files, 4 lines scanned; 0 findings
pushcheck: pushcheck: the tree of HEAD: 1 commit, 1428 files, 340085 lines scanned; 0 findings
```

The figures of the amendment's four-slot sample, recomputed from the
author's sample file (`<scratch>/four/samples.csv`, outside the
repository; the CSV of docs/reports/ops-1.sampler.py):

```text
$ python3: rows, min and median of mem_available_gb, rows under 8 GB, max of swap_used_gb, busy_cpus, core_runs
rows 2327 first 2026-12-09T04:56:37Z last 2026-12-09T06:56:36Z
MemAvailable min 7.16 median 12.45
samples under 8 GB: 06:03:59Z 7.94, 06:04:02Z 7.16, 06:04:05Z 7.16 (core_runs 0 in each)
swap max 0.02 busy max 10.5
core_runs max 0
```

Each block of the draft of section 10 was compared with its source:
10.2 with the author's R5 output (`r5b`), 10.3 with `t3`, `t4`, `t5q`,
build/second.tests.out, build/second.planted.out and the CI log above,
10.4 with `report-live1` and `demo`, 10.6 with `hooks-worktrees` (all in
`<scratch>`).

### Findings

None is blocking. J1, J2 and J5 are corrections of the record that the
final section 10 can carry with its TODO markers.

#### J1 (not blocking): pass 3's H1 is half done, and the skips stop the gate ops-1 on machines where the tests hold

- H1 named two tests that assert `len(every_processor) > 8` and run from
  8 processors: test_resources.py's
  `test_a_job_runs_on_the_processors_of_its_slot` and test_clean_clone.py's
  `test_the_script_and_its_gate_run_on_the_processors_of_the_slot`. The
  change moved the first to `more_processors_than(8)`. The second is
  unchanged at f6bad51 (`needs_eight`, `< 8`, test_clean_clone.py:99;
  the assertion at :297). `cc8.sh`: on 8 processors it still fails,
  `assert 8 > 8`.
- ops-1.md ("H1: ... Done in the second amendment: they skip by count"),
  docs/state/base.md ("done in the second amendment") and the draft of
  section 10 (10.1: "The tests of the processors skip on a machine of 8
  processors or fewer") say both are done.
- A skip does not save the gate: `gates.ops_problems` counts a skipped
  test as a problem ("a gate never passes by skipping",
  gates.py:104). On 8 processors the gate ops-1 fails (one failure, three
  skips). From this change it also fails on 9 to 16, on the skip of
  `test_slots_2_and_3_run_on_processors_8_to_15`; before it, those passed.
  A machine of exactly 16 has every processor slots 2 and 3 need, and its
  starting set {0..15} differs from both slot sets, as 8 does for slots 0
  and 1. The bounds are one too strict, which is H1's own point.
- Nothing fails today: this machine has 32, and CI skips these tests and
  runs no gate.
- Fix: `more_processors_than(7)` and `(15)`, or assert what the comments
  mean (the starting set differs from each set the test expects); the same
  in test_clean_clone.py; and the record says what was done.

#### J2 (not blocking): a waiting note outlives a job ended by a signal, and its removal on taking a slot has no test

- `exp2.sh`: a waiter that takes slot 0 removes its note. A waiter ended
  by `kill -TERM` or `kill -KILL` leaves it: Python's default SIGTERM ends
  the process without its `finally`. The next `cancel` of that name
  removes it ("it has ended (its note is removed)").
- `exp.sh` part e: if the pid is in use again by then, the note stays for
  good. Every `cancel` of that name then prints "not stopped ... (its start
  time differs)" and exits 1. /run/lock is emptied only when WSL restarts.
- The draft of section 10 (10.1) says the note is "removed when it takes
  a slot or ends". That holds for an end inside Python (refused,
  interrupted), not for an end by a signal, which is how sessions stop a
  process.
- R5: no test fails when `_remove_waiting(holder)` (resources.py:884) is
  dropped. Of the tests that see a note, the one of `cancel` sees it
  removed by `cancel` itself, and test_a_job_waiting_by_hand... does not
  look after the job has run.
- Fix: the words (removed when the job takes a slot, is refused or is
  cancelled; a job killed leaves it until `cancel` finds its process
  ended). `cancel` may also remove a note whose pid now has another start:
  it names no live job. One assertion in
  test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not that the
  note is gone once the job ran, with a plant.

#### J3 (not blocking): three lines of `cancel` and doctor say less than they know, or the wrong thing

- (a) "a job of another checkout" is printed also when the note records
  no `root`, and when this code is not in a checkout (`code_root()` is
  None). `exp.sh` part f, a holder note of this checkout without `root`:
  "in specfirst-ops: a job of another checkout". That is the form every
  checkout writes until it merges this change; two of the four holder
  notes on the machine had no `root` (`light.sh`). Refusing is right; the
  reason given is not. Fix: "its checkout is not recorded" and "this code
  is not in a checkout".
- (b) "stopped pid N: ...; and every process under it" is printed once
  SIGTERM is sent. A clean-clone script then runs its trap (copies the
  clone's gate folder, deletes the clone, lets its slot go), which can take
  minutes, while its holder note is already removed. Fix: "sent SIGTERM to
  pid N and the K processes under it".
- (c) A job of `hold` records `root` but no `checkout`: `main` passes none
  to `heavy` (resources.py:1234). Doctor and the waiting line name it
  without its checkout (`outer.sh`: "held by pid 1415461: ops-tests3,
  since ..."), although from this change `hold` is the form for every heavy
  command but gate, build and the script. `cancel` already falls back to
  the folder name of `root`; `describe_holder` could do the same, or `hold`
  could pass the folder name. The draft's 10.1 says each note names "its
  checkout's folder"; a note of `hold` does not.

#### J4 (not blocking): `cancel` signals the tree it saw once

- `_tree` (resources.py:1015) lists /proc once; then SIGTERM goes to the
  job's process first and to its descendants after. A process that a
  member starts after the listing is not signalled. When its parent has
  already ended it runs on as an orphan, outside any slot (the lock taken
  in code is on a descriptor that children do not inherit, ADR-034 "Not
  covered"). The window is the walk plus the kills: the walk took 1.6 to
  2.5 ms here (`exp2.sh`, 95 processes). In `exp.sh` part g, three trials
  on a job that starts a process every few ms, none escaped. Rare, and not
  seen.
- A process that a step left behind earlier (already reparented) is not
  under the job, so it is not stopped either (the history of N1 of
  clone-cleanup shows that such processes occur).
- A waiter that takes its slot between the listing of the notes and the
  kill is stopped without `--holder`. It is the job named exactly, so the
  harm is to the letter of item 5 only.
- Fix (any one): walk again after the kills until no new member appears,
  or stop the members first (SIGSTOP), walk again, then SIGTERM and
  SIGCONT; and name left-behind processes under "Not covered".

#### J5 (not blocking; R8): what the amendment and the draft of section 10 quote without its command, or describe wrongly

- (a) The amendment's third bullet (all four slots held, 04:56 to 06:56
  UTC, 2327 samples, MemAvailable at least 7.16 GB for 9 seconds at 06:04,
  median 12.45 GB, swap at most 0.02 GB, at most 10.5 of 32 processors
  busy) is in no section of the report and not in the draft of section 10.
  The figures agree with the author's sample file (recomputed above). But
  that sampler follows slot 0 (the gate of std-2d), and its column of CORE
  runs counts runs inside the followed job's tree: 0 in every row. So
  "while gen-1a ran CORE in slot 1" is shown by no output. It is plausible:
  by lesson 149, gen-1a took slot 1 at about 04:57 after 86 minutes.
  Fix: a subsection with the sampler's command, its summary, and the source
  of the timing of CORE.
- (b) 10.3, second block: no command line. Its prose says "the same files
  with test_pushcheck.py". But that run (the author's `t4`) ran
  test_resources, test_gate_progress, test_clean_clone, test_pushcheck,
  test_ops_gate and test_gen_gate: not test_cdisccore.py, which the first
  block's run had. The numbers (178 passed in 141.85 s; 145 s; 627 s; 0
  not caught) agree with build/second.tests.out and `t4`'s output.
- (c) Smaller. 10.2's block holds two lines ("== started", "== done")
  that its wrapper prints, not the command shown. 10.3's block of plants
  drops the blank lines of build/second.planted.out without saying
  "condensed". 10.6's line of the push ("3 commits, 24 files, 772 lines")
  and its count of 17 checkouts show no command.

#### J6 (not blocking; R5): the baseline of the planted script, and one acceptance test that never failed

- The "nothing planted" run of docs/reports/ops-1.planted.sh (`ALL`,
  line 63) still names one node of test_gen_gate.py. It does not name
  `test_runs_of_core_are_counted_by_the_processors_of_the_slot`, the
  test that plant 2 names, so the script never shows that test passing
  unplanted. Other runs do: 178 passed in build/second.tests.out, and 55
  in `outer.sh`.
- `test_slots_2_and_3_run_on_processors_8_to_15` passed on the code
  before (10.2 says so), and no plant names it, yet it is in
  OPS_ACCEPTANCE. A plant that pins every slot after the first to slot 1's
  processors (`slot_cpus(min(slot, 1))` in `_pin`) would show that it can
  fail.
- Fix: add the node to `ALL`; add that plant.

#### J7 (not blocking): docs/reports/ops-1.hooks-worktrees.sh checks the fetch URL

- The script sets `origin` of its clone to the bare scratch remote and
  checks `git remote get-url origin` before every push, in the worktree
  that pushes. The clone and the remote are `--shared` (alternates;
  nothing is written to the source), and the scratch folder is deleted at
  the end, also when `run` fails. That is what lesson 150 asks.
- `get-url` without `--push` returns the fetch URL. A
  `remote.origin.pushurl` (a fresh clone has none) or a
  `url.<base>.pushInsteadOf` in the user's global configuration (not read
  here) would send the push elsewhere with the check green. `git remote
  get-url --push origin` checks the URL the push uses.
- No trap: an interrupted run leaves its scratch folder behind (a clone
  without checkout and two worktrees).

#### J8 (not blocking; for the record): who set `core.hooksPath`

- ADR-034's header keeps "One point is the owner's and is not taken here:
  when `core.hooksPath` is set in the shared repository". Its "For the
  owner" item 1 adds "The coordinating session times this". ops-1.md and
  docs/state/base.md now record that the base session set it on
  2026-12-09, without naming the answer it acted on. One clause would close
  the gap. This is not the change's code.

### What holds

- Item 1. `SLOTS` is 4. `slot_files` puts slot k beside slot 0 as
  `<stem>.<k><suffix>`, so slots 2 and 3 are the files the coordinating
  session used by hand. `slot_cpus(k)` is 4k to 4k+3, cut at the machine.
  `holding_ancestor` walks every slot, so a job wrapped by hand in slot 2
  or 3 takes none. The reserve is unchanged (`_slot_memory` for every slot
  after the first: floor plus 4 GB; 5 GB for a gate, 6 for a clean clone).
  The amendment's arithmetic holds: 4 x 2.63 + 1.35 = 11.87; 16.63 - 11.87
  = 4.76; 4.76 - 2.63 = 2.13; 16.63 - 3 x 2.63 - 1.35 = 7.39. The comment
  at resources.py:293-299 says the same.
- Item 3. `core_workers` counts `len(os.sched_getaffinity(0))`. A job
  pins its own thread (gate, `hold`) or, with `lock --pid`, the script's
  shell. The CORE step runs in that thread or under that shell, so it
  reads the slot's 4 processors: 4 // 2 = 2 runs. Its test fails on the
  old line (4 == 2, the draft's 10.2, and plant 2).
- Item 4. `waiting_by_hand` names a process only when its command is
  `flock`, it has the slot's file open, and no fdinfo of that file shows a
  granted flock (fdinfo shows granted locks only, lesson 126). A job of
  the code (python or bash) is never named. A waiter by hand on slot 0
  that inherited a held slot 1 is named for slot 0 only. The waiting line
  adds the count for the slots after the first, which a job of the code
  polls; doctor names the pids for every slot. On the machine, `outer.sh`'s
  waiting line named one waiter by hand on slot 3.
- Item 5. `cancel` compares the name with `!=`. It refuses another
  `root`, compared as paths. `code_root()` writes that path: the
  checkout the code was loaded from. The clean-clone script runs this
  module with PYTHONPATH of its checkout, and each checkout's
  environment installs its own src, editable (scripts/env.sh,
  env/install.sh:24). It refuses a process with another start (field 22 of
  /proc/PID/stat, index 19 after the command, as `process_start` reads
  it), and a holder without `--holder`. It never signals itself, and it
  removes the note. Exit codes: 0 when it stopped one, 1 when not, 75 on a
  setting it cannot read (`light.sh`). Both checks come before any signal,
  so it stops no job of another checkout and no process with a reused pid
  (`exp.sh` part e: refused, the process still alive).
- Notes. `_note` writes pid, job, since, checkout when given, root and
  start. The waiting note is written once, when the job starts to wait,
  under the pid the note names (the script's for `lock --pid`). It is
  removed in `finally` (`exp2.sh` a). Only `cancel` reads `root`, and it
  prints the folder name only; `describe_holder`, `report` and the gate's
  check print none of it, and neither does the draft. The CORE lock's note
  now carries root and start too (the same writer), under /run/lock.
- R5. The new tests fail on the code before (the draft's 10.2: 8 failed;
  the ninth, which passed, is explained there). Each of the 11 new plants
  breaks what its name says, and each named test fails for that reason,
  read from the code and from the times in build/second.planted.out:
  1, SLOTS 2: `SLOTS == 4` and the report's three slots after the first;
  2: 4 == 2; 3: the first `until` times out (20.66 s);
  4: the job of the code is named on slot 0 (1.05 s);
  5: the waiting line lacks the count; 6: `until(note.exists)` times out
  (20.60 s); 7: the other checkout's job is stopped (`cancel` returns 2);
  8: the longer name is stopped; 9: the first `cancel` returns 1;
  10: the reused pid is stopped; 11: the process under the job is not gone
  (20.88 s). Each old text is in the code once (the script's `mutate`
  checks it).
- The fix of CI. 4fe6461 pins `os.cpu_count` in the test process, where
  `report()` runs. The `hold` subprocess prints no processors.
  test_resources.py passes as on 4, 8, 12 and 32 processors (`outer.sh`),
  and no other test of it or of test_gen_gate.py depends on the count:
  the report test pins 32, and the other tests of the processors skip by
  count. The one dependence left is test_clean_clone.py's (J1). CI on
  f6bad51 passed: 2384 passed, 28 skipped, the 2384 of b92ba4e's run.
- R8. Every block of the draft that I could trace agrees with its source,
  but for J5: 10.2 (8 failed, 1 passed, 69 deselected in 8.72 s; 09:37:38
  to 14:03:43 is 4 h 26 min), 10.3 (3 failed, 114 passed in 147.65 s; the
  178; the 11 plants; the CI lines; 54 passed, and 51 passed with 3
  skips), 10.4 (the report at 14:05:41 and the demo of `cancel`, exit 1
  then 0, job exit 143), and 10.6 (859570a^ is 3ab42dc).
- Point 6 of the brief: the hooks-worktrees script pushes only to its
  scratch remote as its configuration stands (J7 for the hardening), and
  deletes its folder.
- Point 7: CLAUDE.md has 59 lines, and its bullet says what the code
  does: four slots on 4k to 4k+3, floor and 4 GB after the first, `cancel
  JOB [--holder]` for this checkout's job of that exact name, doctor naming
  who waits by hand. Every changed file is ASCII with LF endings.
- Lessons 149 to 151 follow main's 148. Lesson 149's waits agree with
  build/amend3.gen-1a.out ("taken after 86 min") and amend3.base-0.out
  ("taken after 113 min").

### Summary

The code does what the second amendment says: four slots on their own
processors, the reserve unchanged, CORE counted by the slot's processors,
the waiters by hand named in doctor and in the waiting line, and `cancel`
held to the exact name, the checkout and the start time, with a holder
only on `--holder`. The 11 plants each catch what they claim, and the fix
of CI is right. No finding blocks.

J1 corrects the record of H1: test_clean_clone.py still fails on 8
processors, and the gate ops-1 now needs more than 16. J2 and J3 are
words and small improvements. J2: a note outlives a job ended by a signal,
and its removal is untested. J3: three messages give a wrong or a missing
reason. J4 is a narrow race in `cancel`'s walk. J5 to J8 are gaps in the
record and in the planted script. J1, J2 and J5 belong in the final
section 10 and in ops-1.md's "Not done" before the merge. CI of f6bad51
passed at 17:59 UTC. The three clean-clone gates on f6bad51 were still
running when this was written.

Verdict: SIGNED (pass 4) of f6bad51, on the condition that CI of f6bad51 and the clean-clone gates ops-1, base-0 and gen-1a on it pass.

#### Check of the fixes (8bfcdc1)

Written 2026-12-10 (UTC), by the reviewer of pass 4. The subject is
8bfcdc1, which follows c0c0437 (pass 4, committed as written), so
`git diff c0c0437 8bfcdc1` holds the fixes. Also read: the uncommitted
docs/reports/ops-1.md and docs/state/base.md, and the draft of section 10
with its new 10.7. No test was run for this check: the machine had been
restarted and the base session had ordered the slots. The code was read,
and so were the outputs that the author's chain had written by then.

Windows git and gh, reading only:

```text
$ git log --oneline -3
8bfcdc1 ops-1 second amendment: the findings of review pass 4
c0c0437 ops-1 second amendment: review pass 4 (SIGNED of f6bad51, on CI and the gates; J1 to J8, none blocking)
f6bad51 Merge origin/main into track/ops: base's SME list pass 18 and PLAN.md section 6 (docs only)
$ git show c0c0437:docs/reports/ops-1.review.md | tail -n 498 | cmp - <scratch>/review4/pass4.md
(no output: pass 4 is committed as written; 8bfcdc1 does not change this file)
$ git diff --stat c0c0437 8bfcdc1
 docs/reports/ops-1.hooks-worktrees.sh | 20 +++++----
 docs/reports/ops-1.planted.sh         | 33 +++++++++++++-
 src/specfirst/resources.py            | 38 +++++++++++-----
 tests/unit/test_clean_clone.py        |  2 +-
 tests/unit/test_resources.py          | 85 +++++++++++++++++++++++------------
 5 files changed, 127 insertions(+), 51 deletions(-)
$ git status --short
 M docs/reports/ops-1.md
 M docs/state/base.md
$ CR, bytes above 0x7F, final LF: the five files at 8bfcdc1 and the two in the worktree
none with a CR or a high byte; every one ends in LF
$ grep -c '^planted "' docs/reports/ops-1.planted.sh
49
$ gh run view 48371544775 --json headSha,conclusion,workflowName
{"conclusion":"success","headSha":"8bfcdc1d0c2b88fd37630c0ce8258fc653530f9e","workflowName":"ci"}
$ gh run view 48371544775 --log | grep -E " passed| failed|pushcheck: |lessons: "   (condensed)
checks: 2384 passed, 28 skipped, 91 deselected in 1182.73s (0:19:42)
checks: lessons: 151 rows, numbered 1 to 151, and none of the new ones is on origin/main
pushcheck: the event 'push': 2 commits, 6 files, 625 lines scanned; 0 findings
pushcheck: the tree of HEAD: 1 commit, 1428 files, 340659 lines scanned; 0 findings
```

Finding by finding:

- J1: fixed.
  - test_resources.py:
    - `more_processors_than(7)` with `len(every_processor) >= 8` for slots
      0 and 1.
    - `(15)` with a new `>= 16` for slots 2 and 3.
    - `(4)` for the test in one process, which asserts
      `{0, 1, 2, 3} < before` and so needs 5.
  - test_clean_clone.py:297 asserts `>= 8` under `needs_eight` (which
    skips below 8). So the test runs from 8 processors, where cc8.sh of
    pass 4 failed.
  - The decorator's docstring calls `count` "the highest processor a test
    expects". For the test in one process it is 4, one above that, for
    the docstring's second condition. A wording point only.
  - ops-1.md ("Not done"), base.md and the draft's 10.1 now say that the
    gate ops-1 needs 16 processors, and that H1 was done after J1. That
    is right: below 16 the test of slots 2 and 3 skips, and the gate
    counts a skip.
  - CI's skips are unchanged: 28 in both runs.
- J2: fixed as far as it was asked; the rest is under "Not done".
  - `cancel` removes a note whose start time differs (`_forget`), and its
    line says so. It keeps a note with no start time, and its line says
    why.
  - test_cancel_stops_no_process_but_the_one_recorded holds both cases:
    the first note is removed, the second kept.
    test_a_job_waiting_by_hand_is_named_and_a_job_of_the_code_is_not
    asserts that the job's waiting note is gone once the job has run. A
    plant names each.
  - Residual (not blocking): `_forget` compares the pid only. Suppose a
    job of the code gets the same pid and writes its own waiting note
    between `cancel`'s read and the removal. That job loses its note and
    cannot be cancelled until it holds a slot. The window is
    milliseconds, after a pid wrap. Comparing `start` in `_forget` too
    would close it.
  - The draft's 10.1 and ops-1.md's "Not done" say what remains: a job
    killed from outside leaves its note until the next `cancel` of its
    name, and doctor does not read waiting notes.
- J3: fixed.
  - (a) `cancel` now gives three reasons, in this order: "this code is
    not in a checkout", "its checkout is not recorded", "a job of another
    checkout". The test plants a note without `root`, and runs `cancel`
    with `code_root` returning None. A plant names the message of a note
    without `root`.
  - (b) The line is now "SIGTERM sent to ...; and to every process under
    it". The docstring counts jobs signalled and says that a clean-clone
    script can take minutes to end.
  - (c) `hold` passes `code_root().name` as the checkout. The holder test
    asserts the six keys and "first in <checkout>". A plant sets
    `checkout=None`.
- J4: not changed, and recorded under "Not done" in ops-1.md with the
  three cases of pass 4. Agreed.
- J5: answered in the draft.
  - (a) 10.7 gives the sampler's summary and the recomputation. It says
    that the sampler's count of CORE runs follows slot 0 only, and it
    dates CORE from gen-1a's log. docs/reports/ops-1.merge.gen-1a.gate.log
    names commit 6ec672d and "PASS CDISC CORE (2317.0 s)", followed by
    checks of 1.9, 2.6 and 0.4 s. Table 9.8 (ops-1.md:1022) ends that gate
    at 06:09:48. 2317 s before about 06:09:43 is about 05:31, so CORE ran
    over 06:04. The draft says that the sampler's command line was not
    kept.
  - (b) The second block of 10.3 shows its command and says that
    test_cdisccore.py was not in it.
  - (c) 10.2 says whose the "==" lines are. The block of plants says
    "condensed". 10.6 names the push and gives the count of worktrees
    (`git worktree list --porcelain`). It also says that the first count
    of 17 listed the folder above the checkouts, and was dropped for
    that.
  - New in the draft: 10.4's block of `cancel` on the gates of f6bad51 is
    the author's stop6 output, line for line. Two sentences show no
    output: doctor naming pid 1482804 as waiting by hand before the
    cancel, and the hooks script run "on f6bad51 with that change". A
    small R8 point for the final text.
- J6: fixed.
  - `ALL` names the test of CORE by the slot's processors.
  - There are five new plants, 49 in all:
    - slots 2 and 3 pinned to slot 1's processors (`_pin` with
      `slot_cpus(min(slot, 1))`);
    - the waiting note kept after the slot is taken;
    - the note of another start time kept;
    - the message of a note without `root`;
    - `hold` without a checkout.
  - Each old text occurs in the code once. Each named test fails on what
    its plant changes, read from the code: the processors printed, the
    note's existence (twice), the message, the note's keys.
  - Plant 10 now reads `if process_start(pid) != start:` to `if False:`.
    The reused pid is then stopped, which its test refuses.
- J7: fixed.
  - The check reads `git remote get-url --push origin`.
  - An EXIT trap deletes the scratch folder (only a path of the script's
    own form), and INT, TERM and HUP exit through it.
  - The script's status is `run`'s, since the trap does not call `exit`.
    TERM exits 130, not 143: cosmetic.
- J8: the draft's 10.6 now says that the report records no answer of the
  owner's own on when to set the hook path, for the base session's
  record. That is all the finding asked.

The runs on 8bfcdc1, the author's chain started at 02:21 UTC in slot 2 by
hand as the base session ordered, as far as they were written at 02:24
UTC:

```text
$ tail -n 8 <scratch>/t8.out
== queued for slot 2 at 2026-12-10T02:21:11Z
== slot 2 taken at 2026-12-10T02:21:11Z; processors 8-11
........................................................................ [ 40%]
........................................................................ [ 80%]
..................................                                       [100%]
178 passed in 133.28s (0:02:13)
== 1. tests exit 0 at 2026-12-10T02:23:25Z
== as on 8 processors
$ ls build/pass4.planted.out
ls: cannot access 'build/pass4.planted.out': No such file or directory
```

On 8bfcdc1 the test files of the gate's checks pass (178, the same as
build/pass4.tests.out). Three runs had not ended when this check was
written, so they are not part of it: the runs as on 8 and 16 processors,
the planted run of 49 plants, and the three gates. The five new plants
are checked above from the code only, so the verdict also waits for the
planted run.

No new finding blocks.

Verdict: SIGNED (pass 4, the fixes) of 8bfcdc1, on the condition that the clean-clone gates ops-1, base-0 and gen-1a pass on it and that build/pass4.planted.out ends "planted defects not caught: 0".

### Review pass 5: the merges of main and the test of free_bytes (7fd9a44)

Reviewer: a fresh-context agent, 2026-12-10 (UTC). I did not write the
change.

Subject: what `track/ops` gained after 8bfcdc1, which pass 4's check of
the fixes signed: 798e6a3 (merge of main 4c86b7c, issue-32), 44b08f3 (the
test of `free_bytes`, a plant, lesson 158), dbba01f (docs) and 7fd9a44
(merge of main 2ef068f, docs only). Also read: section 10 of
docs/reports/ops-1.md in full (not committed yet), docs/state/base.md, the
three logs docs/reports/ops-1.second.{ops-1,gen-1a,base-0}.gate.log
(base-0's not committed yet), build/pass4.{tests,planted}.out,
build/merge2.test.out, the build/final.*.out files as they stood, and the
CI runs of the table of 10.8. Windows git and gh read only; under WSL the
lessons check, ruff, and one test node with three plants under `hold`.
One command wrote to the object store, no ref: `git merge-tree
--write-tree` (K4).

#### a. 798e6a3, the merge of issue-32

```text
$ git log --oneline --first-parent 8bfcdc1..7fd9a44
7fd9a44 Merge origin/main into track/ops: the base session's docs (2ef068f)
dbba01f ops-1 second amendment: review pass 4's check of the fixes, gate logs of 8bfcdc1, status
44b08f3 ops-1 second amendment: the test of free_bytes holds the folder it asks; lesson 158
798e6a3 Merge origin/main into track/ops: issue-32; lessons 149 to 151 become 155 to 157
$ git show --remerge-diff --stat 798e6a3 | tail -n 6
 docs/decisions/ADR-034.md             | 2 +-
 docs/lessons.md                       | 9 +++------
 docs/reports/ops-1.hooks-worktrees.sh | 2 +-
 src/specfirst/resources.py            | 4 ++--
 tests/unit/test_resources.py          | 4 ++--
 5 files changed, 9 insertions(+), 12 deletions(-)
$ git show --remerge-diff 798e6a3      (condensed)
docs/lessons.md: "remerge CONFLICT (content)"; the markers and this track's rows 149 to 151
removed, the same three rows added after main's 154 as 155 to 157; the other four files
change a citation only: lesson 149 to 155 (ADR-034.md, resources.py twice,
test_resources.py), 150 to 156 (hooks script), 151 to 157 (test_resources.py)
$ rows 149 to 154 of docs/lessons.md at 4c86b7c, diffed with those of 798e6a3 and 7fd9a44
main rows 149-154 identical in 798e6a3
identical in 7fd9a44
$ rows 149 to 151 at 8bfcdc1, renumbered 155 to 157, cmp with rows 155 to 157 at 798e6a3
rows 149-151 of 8bfcdc1 = rows 155-157 of 798e6a3 but for the number
$ git diff 4c86b7c 7fd9a44 -- docs/lessons.md | grep -c '^+|'; ... | grep -c '^-|'
4
0
```

Every lesson cited in the files of this track's code, mapped to the
work package of the row it names (`grep -ohE 'lessons? [0-9]+'` over
resources.py, test_resources.py, test_clean_clone.py, gen/gate.py,
test_gen_gate.py, ops-1.planted.sh, ops-1.hooks-worktrees.sh, ADR-034.md):

```text
lesson 32   gen-1a
lesson 73   base, 2026-11-22
lesson 98   ops-1
lesson 108  read-2b
lesson 125  ops-1 amendment
lesson 126  ops-1 amendment
lesson 155  ops-1 second amendment
lesson 156  ops-1 second amendment
lesson 157  ops-1 second amendment
lesson 158  ops-1 second amendment
$ grep -nE 'lessons? (1[45][0-9])' docs/reports/ops-1.md docs/state/base.md CHANGELOG.md
    docs/decisions/ADR-034.md .github/workflows/ci.yml CLAUDE.md docs/reports/ops-1.planted.sh
ops-1.md: 155 (lines 1133, 1760), 157 (1320, 1647), 156 (1572), 158 (1664), and 1190, the
sentence that tells the renumbering; base.md: 132 ("lessons 155 to 157"), 148 (155),
and 118 ("Lesson 155", capital L, found by a second grep); ADR-034.md:323 (155);
ops-1.planted.sh:333 (158)
$ git diff --stat 4c86b7c 7fd9a44 -- 'docs/reports/issue-32*'
(no output)
$ git grep -nE 'lessons? 1(49|5[01])' 7fd9a44 -- 'docs/reports/issue-32*'
docs/reports/issue-32.md:143 (lesson 149, main's Cox control)
docs/reports/issue-32.review.md:878 (lessons 149 and 154)
```

No file this track changes names its lessons 149 to 151 any more, except
docs/reports/ops-1.review.md. That file quotes what pass 4 read
(b92ba4e's subject "lessons 149 and 150 follow main's 148", "lessons: 151
rows", lesson 149 in pass 4's findings). A review is a record of what was
read at a commit; renumbering it would make those quotes false. That is
acceptable; for a reader: lessons 149 to 151 in pass 4 are 155 to 157 now.
Main's citations in docs/reports/issue-32* are untouched.

src/specfirst/gates.py, changed on both sides:

```text
$ git merge-base 8bfcdc1 4c86b7c
a257938431be58979ab86866bf00f9bc30b7de7f
$ the +/- lines of gates.py: a257938..8bfcdc1 cmp 4c86b7c..798e6a3; a257938..4c86b7c cmp 8bfcdc1..798e6a3
track's gates.py lines (13) arrive unchanged
main's gates.py lines (37) arrive unchanged
$ git diff --stat 798e6a3 7fd9a44 -- src/specfirst/gates.py | wc -l
0
```

So 798e6a3 has this track's OPS_TEST_FILES and OPS_ACCEPTANCE lines and
main's ISSUE32_METHOD_TESTS, SURVIVAL_TESTS, `_method_vectors_32`,
`_survival_pilot` and gate `issue-32`, and nothing else; 7fd9a44 does not
touch it. CHANGELOG.md and CLAUDE.md also merged without a conflict, and
both sides' lines are there (`git diff a257938 4c86b7c` and `git diff
4c86b7c 7fd9a44` on each; CLAUDE.md has 59 lines).

```text
$ python -m specfirst.lessons --against origin/main     (WSL; origin/main is 14c3a6d)
lessons: 158 rows, numbered 1 to 158, and none of the new ones is on origin/main
exit 0
$ python -m ruff check tests/unit/test_resources.py src/specfirst/resources.py src/specfirst/gates.py
All checks passed!
```

#### b. 44b08f3, the test of free_bytes

`free_bytes` (resources.py:116, unchanged since 8bfcdc1) walks from `os.path.abspath(path)` up to the nearest folder that exists
and returns `f_bavail * f_frsize` of `os.statvfs` of it. The new test
replaces `os.statvfs` with a function that records each path and returns
7 blocks of 4096 bytes, calls `free_bytes` on `tmp_path/not/yet/made` and
on `tmp_path`, and asserts 7 * 4096 twice and `asked == [tmp_path,
tmp_path]`.

- No reading of the disk is left: the only call to the machine is
  `probe.exists()` on the test's own folder. Free space that moves, or a
  full /tmp, cannot change the result; the test holds on this machine.
- The walk removed asks `made` itself: `asked` differs. Caught (below).
- A wrong folder: one level too far fails the first entry of `asked`;
  the parent of a folder that exists fails the second, which is why the
  second call is there. Caught (below, the first).
- The bytes: `f_bfree` or `f_bsize` raise AttributeError on the stand-in.
  Caught (below, `f_bfree`).

The test node and three plants, on 7fd9a44 under `hold`. Each plugin in
`<scratch>/k5` compiles `free_bytes` again from its own source with one
line changed, into the module's namespace (planted_walk: the line of the
plant of ops-1.planted.sh to `while False:`; planted_far: `probe =
probe.parent` before the `statvfs` call; planted_bfree: `f_bfree` for
`f_bavail`). My filter kept four lines per run, so the summary line of
the first two plants is cut; their assertion is shown:

```text
$ SPECFIRST_HEAVY_WAIT=5400 python -m specfirst.resources hold review-ops -- bash <scratch>/k5/run.sh
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 6 min (slot 1, processors 4-7)
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists
1 passed in 3.91s
$ PYTHONPATH=<scratch>/k5 python -m pytest -p no:cacheprovider -p planted_walk -q tests/unit/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists
E         At index 0 diff: PosixPath('/tmp/pytest-of-root/pytest-219/test_free_bytes_asks_the_neare0/not/yet/made') != PosixPath('/tmp/pytest-of-root/pytest-219/test_free_bytes_asks_the_neare0')
$ PYTHONPATH=<scratch>/k5 python -m pytest -p no:cacheprovider -p planted_far -q tests/unit/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists
E         At index 0 diff: PosixPath('/tmp/pytest-of-root/pytest-220') != PosixPath('/tmp/pytest-of-root/pytest-220/test_free_bytes_asks_the_neare0')
$ PYTHONPATH=<scratch>/k5 python -m pytest -p no:cacheprovider -p planted_bfree -q tests/unit/test_resources.py::test_free_bytes_asks_the_nearest_folder_that_exists
E   AttributeError: 'types.SimpleNamespace' object has no attribute 'f_bfree'
1 failed in 3.69s
exit 0
```

The plant of ops-1.planted.sh, as its `mutate` counts it:

```text
$ python: text.count('    while not probe.exists() and probe != probe.parent:\n')
    over git show 7fd9a44:src/specfirst/resources.py
1
$ grep -c '^planted "' docs/reports/ops-1.planted.sh        (49 at 8bfcdc1)
50
```

Lesson 158 against what I can check:

```text
$ git log -1 --format='%h %s' d00e0aa
d00e0aa Merge origin/main (a257938: site-2, real-6, base) into track/catalog4
$ git show d00e0aa:tests/unit/test_resources.py | grep -A1 'def test_free_bytes_asks'
def test_free_bytes_asks_the_nearest_folder_that_exists(tmp_path):
    assert resources.free_bytes(tmp_path / "not" / "yet" / "made") == resources.free_bytes(tmp_path)
$ echo $((983389995008-983389990912))
4096
$ git log --oneline -S'test_free_bytes_asks_the_nearest_folder_that_exists' -- tests/unit/test_resources.py
3ab42dc ops-1: resource gates in code, and a bound on the script's wait for tee
```

The lesson is right: the test of 3ab42dc (on main since ops-1) compared
two readings, they differed by one block of 4096 bytes, and any gate's
unit tests run it. One phrase is loose: the second reading was of
`tmp_path`, the nearest folder that exists, three levels above the
folder not yet made, not "the folder above it". Its last clause ("is
caught") holds: my run above, and build/final.planted.out on 7fd9a44
(the final runs, below).

The other tests of this track that read the machine, in test_resources.py,
test_clean_clone.py, test_gen_gate.py, test_gate_progress.py,
test_ops_gate.py, test_pushcheck.py, test_cdisccore.py and
tests/conftest.py (`grep -nE 'free_bytes|available_memory|cpu_count|
sched_getaffinity|statvfs|disk_usage|meminfo|core_workers'`, read one by
one):

- test_resources.py: every test that reads the disk plants `statvfs`
  (`fake_statvfs`, and the new test); memory comes from the `machine`
  fixture's file or a file the test writes; `os.cpu_count` is pinned
  where a line names processors (236, 754). Lines 987 to 991 and
  conftest.py:60 to 65 compare `os.sched_getaffinity(0)` with itself
  before and after: the test's own process, which only the test changes.
  The skips read `os.cpu_count()` once.
- test_gen_gate.py:220 to 233: `core_workers` with memory and processors
  given, or `cpu_count` and `sched_getaffinity` pinned.
- test_clean_clone.py:256, test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone:
  two live readings of memory, one in the test and one in the script
  (K2). It is the only one.

#### c. 7fd9a44, the merge of main's docs

```text
$ git log -1 --format='%h %p' 7fd9a44
7fd9a44 dbba01f 2ef068f
$ git diff --stat 4c86b7c 2ef068f        (main's side)
 docs/reports/sme-review.review.md | 170 ++++++++++++++++++++++++++++++++++++++
 docs/state/base.md                |  38 ++++++++-
 docs/state/sme-review.md          |  35 ++++----
 3 files changed, 225 insertions(+), 18 deletions(-)
$ git diff --stat dbba01f 7fd9a44        (what the merge brought)
(the same three files and counts)
$ git show --remerge-diff --format= 7fd9a44
(no output: no conflict, nothing changed by hand)
$ docs/state/base.md, merge base 4c86b7c: the +/- lines of 4c86b7c..2ef068f cmp dbba01f..7fd9a44,
  and of 4c86b7c..dbba01f cmp 2ef068f..7fd9a44
main's base.md changes arrive unchanged in 7fd9a44
track's base.md changes arrive unchanged in 7fd9a44
```

Main's side is docs only, and base.md holds both sides' changes with
nothing lost.

#### d. Section 10 against the evidence

The rows of 8bfcdc1 in the table of 10.5:

```text
$ grep -nE '^commit:|taken after|passed|PASS|unexplained' docs/reports/ops-1.second.<gate>.gate.log   (condensed)
ops-1:  commit 8bfcdc1d0c2b88fd37630c0ce8258fc653530f9e; slot 1 taken after 61 min;
        2412 passed, 91 deselected, PASS unit tests (1022.8 s); planted defects: 149 passed
        in 33.02s, 35 acceptance tests named, 0 problems; GATE ops-1: PASS
gen-1a: commit 8bfcdc1d0c...; slot 1 taken after 21 min; 2412 passed, 91 deselected
        (1048.4 s); "CORE on 20 datasets (10 seeds, visible and twin): no unexplained
        finding", PASS CDISC CORE (1203.4 s); GATE gen-1a: PASS
base-0: commit 8bfcdc1d0c...; slot 0 taken after 39 min; 2412 passed, 91 deselected
        (1124.5 s); evidence tests 8 passed, PASS (282.9 s); 7 checks PASS; GATE base-0: PASS
$ cmp docs/reports/ops-1.second.<gate>.gate.log build/pass4.<gate>.out
identical, for each of the three
$ high bytes, CR, final LF: the base-0 log, docs/reports/ops-1.md, docs/state/base.md
0, 0, LF for each
```

build/pass4.planted.out: "clone at 8bfcdc1", 49 plants, 49 lines
"caught", last line "planted defects not caught: 0"; the five plants of
pass 4 quoted in 10.3 match it line for line. build/pass4.tests.out ends
"178 passed in 133.28s (0:02:13)". build/merge2.test.out holds only the
waiting line of `make-test ops`, as a job stopped by `cancel` before it
took a slot would leave. The ASCII count of 10.5 ("1447 files") agrees
with CI's scan of 798e6a3 ("the tree of HEAD: 1 commit, 1447 files").

CI, the table of 10.8 (`gh run view ID --json headSha,conclusion` and
`--log`, condensed):

```text
48343528401 b92ba4e  failure  checks: 1 failed, 2383 passed, 28 skipped, 91 deselected; pushcheck success
48364198674 f6bad51  success  checks: 2384 passed, 28 skipped, 91 deselected
48371544775 8bfcdc1  success  checks: 2384 passed, 28 skipped, 91 deselected in 1182.73s; pushcheck success
48473443002 798e6a3  success  checks: 2402 passed, 36 skipped, 96 deselected in 1403.34s; pushcheck success
48474567139 7fd9a44  success  checks: 2402 passed, 36 skipped, 96 deselected in 1112.05s;
                              lessons: 158 rows, numbered 1 to 158, ...;
                              pushcheck: the event 'push': 3 commits, 9 files, 665 lines scanned; 0 findings;
                              the tree of HEAD: 1 commit, 1449 files, 347865 lines scanned; 0 findings
```

Every number of the table that names a run agrees. The row of 7fd9a44
can be filled now (K8).

R8: the commands of 10.5 and 10.9 are shown with their output. What I
could not hold to a kept output: the runs as on 8 and 16 processors in
10.3 (K7), the line of the push in 10.6 (seen by pass 4 in the draft),
and 10.9's run of the test alone (my run above gives the same result).
What says more than the evidence: "(main)" for d00e0aa in 10.9 (K5).
Stale against 10.9: 10.3's "the final commit of the code" and "49
defects now" (K6). The status in docs/state/base.md is out of date (K1).

#### Findings

K1 (not blocking for the code; to be done before the merge): the status
in docs/state/base.md, section "ops-1, second amendment" (lines 128 to
133), is that of before 44b08f3. It says "base-0 runs" and "`make test`
on it is next", while base-0 passed on 8bfcdc1
(docs/reports/ops-1.second.base-0.gate.log), the `make test` was stopped
by `cancel` (10.5), and 44b08f3 (lesson 158, 50 plants), 7fd9a44 and the
final runs are not named. The brief says base.md is changed in the
worktree, but it is not:

```text
$ git status --short
 M docs/reports/ops-1.md
?? docs/reports/ops-1.second.base-0.gate.log
$ git hash-object docs/state/base.md; git rev-parse HEAD:docs/state/base.md
59af3c14e54e1a0654e295c40e6d495a41c71e42
59af3c14e54e1a0654e295c40e6d495a41c71e42
```

Either the edit was lost or it is still to be made. The status should
name 7fd9a44 as the final code, base-0's PASS on 8bfcdc1, lesson 158,
this pass, and the final runs.

K2 (not blocking): test_clean_clone.py:247,
test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone, compares two
live readings of memory, the kind lesson 158 now rules out. The test
reads `resources.available_memory()` (A) and plants the floor of a clean
clone and the reserve of slot 1 at 0.7 A each; the script reads memory
again (B) when it asks slot 1 (`_slot_memory`), about a second later and
once more after its wait of 1 s (SPECFIRST_HEAVY_WAIT=1). The script
takes a slot before it checks the floor (clean_clone_gate.sh:213), so a
B below 0.7 A still ends in the refusal the test expects; but a B of
1.4 A or more lets the script take slot 1, clone and exit 0, and the test
fails (`assert code == 75`). The margin is wide: memory must rise by 40 %
within two seconds, for example from the lowest seen, 7.16 GB (10.7), to
10 GB, more than the largest job tree measured (2.63 GB, 9.6) ending at
that moment. Rare, unlike the 4096 bytes of lesson 158, but of the same
kind, in a test that every gate's unit tests run on the shared machine.
Either a way to plant the memory a subprocess reads (for example an
environment variable that names the meminfo file, for tests), or a line
under "Not done" that names the test and its margin.

K3 (not blocking; for the verdict's condition): when I began, the files
that 10.9 waits for already held the runs on f6bad51 of 2026-12-09 (its
gates were stopped by `cancel`, 10.4): build/final.planted.out ("clone
at f6bad51", 44 plants), whose last line was already "planted defects
not caught: 0"; build/final.ops-1.out naming commit f6bad51, with
"Terminated" before the lines of the script's trap; build/final.gen-1a.out
(f6bad51) and build/final.tests.out (178 passed). A check of the last
line alone would have passed on the old files. By the end of this pass
final.checks.out and final.planted.out were rewritten on 7fd9a44 (below)
and final.ops-1.out restarted; final.gen-1a.out and final.tests.out are
still f6bad51's, and 10.9 does not use them. The condition below names
the commit.

K4 (not blocking; to be done before the merge): main has moved on.
origin/main is 14c3a6d, two merges of track/base after 2ef068f (docs
only: docs/reports/sme-review.review.md, docs/state/base.md,
docs/state/sme-review.md). A merge into main as `git commit-tree <tree of
track/ops> -p main -p track/ops` from 7fd9a44 would drop those changes.
Merge origin/main into track/ops first; it is clean:

```text
$ git log --oneline 2ef068f..origin/main          (two subjects cut at "...")
14c3a6d Merge track/base: SME-85 (rounds) in the SME list; SME number blocks for gen-rest and real4; review pass 21 signed
604425f base: SME-85 (rounds, ADR-046 decision 1, at 1d85b91 of track/rounds) in the SME list; ...
44a2b0c Merge track/base: SME-91 and SME-92 (gen-3b) in the SME list, SME-85 to SME-90 held; review pass 20 signed
c1432c8 base: SME-91 and SME-92 (gen-3b, ADR-049, at 3d92210 of track/gen3) in the SME list; ...
$ git diff --stat 2ef068f origin/main
 docs/reports/sme-review.review.md | 380 ++++++++++++++++++++++++++++++++++++++
 docs/state/base.md                |  20 +-
 docs/state/sme-review.md          | 156 ++++++++++++++--
 3 files changed, 537 insertions(+), 19 deletions(-)
$ git merge-tree --write-tree --name-only 7fd9a44 origin/main
994272f6c310f933d9107455b2ba74c4ef2689cc      (a tree id alone: no conflict)
```

Docs only, so the gates need not run again; the merged base.md should be
read once (K1's edit and main's 20 lines meet there).

K5 (not blocking): 10.9 says "catalog4's gate read-2b failed on d00e0aa
(main)". d00e0aa is catalog4's merge of main a257938 into track/catalog4
(subject above), not a commit of main; the test came from main (3ab42dc).
Lesson 158 has it right. Its loose phrase ("one for the folder above
it"; it was the nearest folder that exists) can be mended at the same
time.

K6 (not blocking): words of 10.3 and 10.5 that 10.9 made stale or that say
a little more than the log: "On 8bfcdc1, the final commit of the code"
(10.9: the final code is 7fd9a44); "The script plants 49 defects now"
(50 from 44b08f3); 10.5 "Each log of 8bfcdc1 ... ends:" with the PASS
line, which is the fifth line from the end (four lines of the script's
trap follow). 10.5 also lists what issue-32 changes as src/, tests/,
r/specfirstr/, standard/methods/ and env/engines.json; it changed
CLAUDE.md, CHANGELOG.md and docs too, which merged cleanly (a. above).

K7 (not blocking, R8): 10.3 quotes the runs as on 8 and on 16 processors
as "71 passed, 1 skipped in 49.13s" and "72 passed in 49.13s": the same
time to the hundredth of a second for two runs. Neither output is kept in
build/ or docs/reports/ (build/pass4.tests.out holds only the 178), so I
could not check them, and one line may be a copy of the other. Quote both
from `<scratch>/t8.out` as written there, or say which time is not known.

K8 (not blocking): the row of 7fd9a44 in the table of 10.8 has two
placeholders, TODO-CI-7FD and TODO-PC-7FD (the brief names the first
only). Run 48474567139 has ended: checks success, 2402 passed, 36
skipped, 96 deselected; pushcheck success. Both can be filled now.

#### What holds

- 798e6a3: main's rows 149 to 154 are intact; this track's rows are 155
  to 157 with their text unchanged; every mention of them in a file of
  this track's code or report follows; main's issue-32 reports are
  untouched; gates.py holds both sides exactly; the lessons check passes.
- 44b08f3: the test is sound, reads no live disk, catches the walk
  removed, a wrong folder and a wrong field, and holds on a machine whose
  /tmp changes. The plant's old text is in resources.py once; the script
  has 50 plants.
- 7fd9a44: docs only from main, no conflict, base.md merged with nothing
  lost.
- On 7fd9a44: the checks of the merge, the test files of the gate and
  the planted run (50 of 50) pass; CI is green.
- Section 10's numbers for 8bfcdc1 agree with the three gate logs
  (identical to build/pass4.*.out), build/pass4.planted.out and
  build/pass4.tests.out; every CI run of the table agrees with GitHub.
- review.md keeping the old lesson numbers of what pass 4 read is
  acceptable.
- The diff `git diff 8bfcdc1 7fd9a44 -- src tests scripts
  docs/reports/ops-1.planted.sh docs/decisions/ADR-034.md docs/lessons.md
  CLAUDE.md .github`: besides main's issue-32 (src/specfirst/machine,
  recompute, gates.py, tests/methods, tests/survival, five unit test
  files, CLAUDE.md), the track's part is the citations of 798e6a3 and the
  test, plant and lesson of 44b08f3. Nothing else of it is wrong that I
  found.

#### The final runs on 7fd9a44, as far as they had gone at 05:33 UTC

The base session's checks of a merge, the test files of the gate ops-1
and the planted script ran under one `hold` in this worktree (HEAD
7fd9a44; only docs uncommitted) while I wrote; the planted script clones
HEAD. Read when they ended:

```text
$ sed -n 2,31p build/final.checks.out      (condensed: the progress dots and env lines cut)
heavy lock /run/lock/specfirst-heavy.1.lock: taken after 27 min (slot 1, processors 4-7)
$ make lint
All checks passed!
== exit 0
$ make ascii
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
$ python -m pytest -p no:cacheprovider -q -rfs tests/unit/test_resources.py tests/unit/test_gate_progress.py tests/unit/test_clean_clone.py tests/unit/test_pushcheck.py tests/unit/test_ops_gate.py tes...
178 passed in 130.60s (0:02:10)
== exit 0
$ bash docs/reports/ops-1.planted.sh > build/final.planted.out
50
planted defects not caught: 0
== exit 0
$ head -n 1 build/final.planted.out; grep -c '^== planted'; grep -c '^caught'; grep -c 'NOT caught'
clone at 7fd9a44; python: Python 3.12.3
50
50
0
$ grep -A3 'nothing planted' build/final.planted.out | tail -n 1
156 passed in 35.97s
$ grep -A2 'lesson 158' build/final.planted.out
== planted: free_bytes asks the path itself, not the nearest folder that exists (lesson 158)
1 failed in 0.39s
caught
$ tail -n 1 build/final.planted.out
planted defects not caught: 0
```

So on 7fd9a44 every check of the merge exits 0, the test files of the
gate pass (178, as on 8bfcdc1), and the planted run catches 50 of 50, the
plant of lesson 158 included; lesson 158's "is caught" stands, and
TODO-FINAL-CHECKS can be filled from this output. The clean-clone gate
ops-1 on 7fd9a44 (build/final.ops-1.out, rewritten at 05:30 UTC) was
waiting for a slot when I finished; it is not part of this pass.

No finding blocks.

Verdict: SIGNED of 7fd9a44 on condition that: build/final.ops-1.out names `commit:     7fd9a44...` and holds `GATE ops-1: PASS` and `clean clone gate ops-1: PASS` (its planted defects check naming 35 acceptance tests, 0 problems); docs/state/base.md's status of the second amendment is brought up to date (K1); and origin/main (14c3a6d or later, docs only) is merged into track/ops before the merge into main, with the merged base.md read once (K4). Already seen: every check in build/final.checks.out exits 0, build/final.planted.out begins "clone at 7fd9a44" and ends "planted defects not caught: 0" with 50 of 50 caught, and CI of 7fd9a44 (run 48474567139) is green.

### Review pass 6: K2, the memory a test plants for a process it starts (629af26)

Reviewer: a fresh-context agent, 2026-12-11 (UTC). I did not write the
change.

Subject: what `track/ops` gained after review pass 5: e34ac27 (merge of
main c3ecbfc), 629af26 (the code: resources.py, tests/conftest.py,
test_clean_clone.py, test_resources.py, ops-1.planted.sh) and b17249e
(docs: section 11 and the K2 bullet under "Not done" of
docs/reports/ops-1.md, lesson 158, docs/state/base.md). Also read: K2 of
pass 5, ADR-034 where it names variables, scripts/clean_clone_gate.sh
where it calls `python3 -m specfirst.resources`, every caller of
`available_memory` and `report` in src/, build/k2.checks.out,
build/k2.planted.out and build/k2.ops-1.out. Windows git read only. Under
WSL: ruff on four files, the three test nodes of K2, the six plants of K2
through pytest plugins in `<scratch>` (nothing in the worktree changed),
and a probe of the variable whose locks are files of a scratch folder in
/tmp. One run went wrong; see "An incident during this pass".

#### a. e34ac27, the merge of main

```text
$ git log -1 --format='%h %p %s' e34ac27
e34ac27 d273870 c3ecbfc Merge origin/main into track/ops: main at c3ecbfc (read-1b, read-1c of track/score; base documents)
$ git merge-base d273870 c3ecbfc
d2738703eb12e557a45ed721c36f000f1fc69318
$ git rev-parse e34ac27^{tree} c3ecbfc^{tree}
5b8fa2f34aca3aaec0bc5a552417298eb5a9307a
5b8fa2f34aca3aaec0bc5a552417298eb5a9307a
$ git show --remerge-diff --format= e34ac27 | wc -l
0
$ git diff --stat d273870 e34ac27 -- env Makefile src/specfirst/resources.py scripts/clean_clone_gate.sh
    tests/conftest.py tests/unit/test_resources.py tests/unit/test_clean_clone.py
    docs/reports/ops-1.planted.sh docs/decisions/ADR-034.md src/specfirst/doctor.py
    src/specfirst/cli.py src/specfirst/cdisccore.py src/specfirst/gen/gate.py
 src/specfirst/cli.py | 30 +++++++++++++++++++++++++-----
 1 file changed, 25 insertions(+), 5 deletions(-)
$ git merge-base --is-ancestor 40d4b1d origin/main && echo yes; git log -1 --format=%h origin/main
yes
c3ecbfc
```

The tip of track/ops before the merge, d273870, is the merge base: the
second amendment was already on main (40d4b1d). The merge is clean, and
its tree is main's tree exactly. Of the files that hold or call the
code of K2, only cli.py changed on main, and only `status --review` and
`kit cut`; `_heavy` is untouched. env/, the Makefile, resources.py, the
script and their tests did not change, so no `make install`, as 11.1
says. origin/main is still c3ecbfc.

#### b. 629af26, the code

`memory_source()` (resources.py:150) gives SPECFIRST_MEMINFO's file and
the note " (SPECFIRST_MEMINFO)", or /proc/meminfo and "". In
`available_memory()` (161) an OSError on the named file, or a named file
without a number, raises Refused; unset, the flow is that of before (an
OSError falls through to `vm_stat` on macOS, a file without MemAvailable
gives None). The note is added to the line and the refusal of `require`
(293 to 303), to `_slot_memory` (390) and to doctor's line (`report`,
1142 to 1148, which catches Refused). `_settings` (850) reads the memory
when the job starts with two slots or more.

Unset, the texts are those of before (the f-strings were only split), and
the only new work is one more reading of memory when a job with two slots
or more starts (on macOS one more `vm_stat`). An empty or blank variable
is unset. The callers of `require` handle the Refused: `cli._heavy` exits
75, `cdisccore` raises CoreError, `gate_check` prints it and fails, and
the clean-clone script's `resources require` exits 75. `acquire` refuses
with the job's name before it opens a slot file. `gen.gate.available_memory_mb`
reads /proc/meminfo itself, which is right for the number of CORE runs.

The probe (`<scratch>/l6/probe.sh` under WSL, in a shell that sourced
scripts/env.sh; `py` runs `python -c` and prints the last line and the
exit code; every lock is a file of the scratch folder $D):

```text
--- unset, empty, blank: the source
(PosixPath('/proc/meminfo'), '')        (three times, exit 0)
--- a folder
specfirst.resources.Refused: SPECFIRST_MEMINFO: cannot read /tmp/l6probe.Mk1FCT: Is a directory
--- a file with a UTF-8 byte order mark (as PowerShell writes one)
UnicodeDecodeError: 'ascii' codec can't decode byte 0xef in position 0: ordinal not in range(128)
exit 1
--- the same file: report (doctor's lines), require, lock
$ python -m specfirst.resources report
UnicodeDecodeError: 'ascii' codec can't decode byte 0xef in position 0: ordinal not in range(128)
exit 1
$ python -m specfirst.resources require core
UnicodeDecodeError: 'ascii' codec can't decode byte 0xef in position 0: ordinal not in range(128)
exit 1
$ SPECFIRST_HEAVY_SLOTS=2 python -m specfirst.resources hold review-l6 -- true
UnicodeDecodeError: 'ascii' codec can't decode byte 0xef in position 0: ordinal not in range(128)
exit 1
$ ls $D
bom
--- hold, slot 0 held by hand, a planted 1000 GB against a reserve of 999 GB
$ SPECFIRST_MEMINFO=$D/big SPECFIRST_HEAVY_SLOTS=2 SPECFIRST_SLOT_RESERVE=999 python -m specfirst.resources hold review-l6 -- true
heavy lock /tmp/l6probe.Mk1FCT/heavy.1.lock: taken (slot 1)
exit 0
--- the same, unset (SPECFIRST_HEAVY_WAIT=1)
heavy lock /tmp/l6probe.Mk1FCT/heavy.1.lock: free, but 14.5 GB of memory available, 999 GB needed with the reserve of 999 GB of slot 1 (SPECFIRST_SLOT_RESERVE); waiting for slot 0
...
refused: review-l6: no slot of the heavy lock (...) was free after 1 s; ...
exit 75
```

A file that is not ASCII is not handled (L1), and `hold` says nothing of
the variable when it takes a slot after the first (L2). In the probe no
slot file was made: the error comes from `_settings`, before any slot is
opened.

#### c. The test of K2 and the new tests

test_clean_clone.py:247 writes `MemAvailable: 1000000 kB` (1.024 GB) to
a file of the test and passes it to the script as SPECFIRST_MEMINFO.
The floor and the reserve are each 0.7 of that, "0.72", so 1.44 GB is
needed. The test reads no memory of the machine (no `available_memory`
is left in test_clean_clone.py), and it asserts the whole line, numbers
included. To see it fail when the script ignores the variable, a plugin
(`<scratch>/l6/l6_plant.py`) points the fixture's link `src` at a copy of
specfirst/__init__.py and resources.py, with or without plant 1 of
ops-1.planted.sh (`path, note = _MEMINFO, ""`):

```text
$ python -m pytest -p no:cacheprovider -q tests/unit/test_clean_clone.py::test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone
1 passed in 3.79s
$ L6_PLANT=0 ... -p l6_plant ... (the same node, the copy unchanged)
1 passed in 3.39s
$ L6_PLANT=1 ... -p l6_plant ... (the same node, plant 1)
E         heavy lock /tmp/pytest-of-root/pytest-377/test_the_script_asks_slot_1_wi0/lockdir/heavy.1.lock: taken (slot 1)
E         GATE demo: PASS
E         clean clone gate demo: PASS (clone: /tmp/pytest-of-root/pytest-377/.../clones/specfirst-clean-YJvwNj/specfirst)
E       assert 0 == 75
1 failed in 2.63s
```

So the test holds what the code asks: with the variable read, slot 1 is
refused on 1.0 GB; ignored, the script takes slot 1 on the machine's
memory, clones and passes. This is the test of the code before 629af26
(rule R5).

The two tests of test_resources.py and ruff:

```text
$ python -m pytest -p no:cacheprovider -q tests/unit/test_resources.py::test_a_planted_memory_is_read_and_named
1 passed in 4.66s
$ python -m pytest -p no:cacheprovider -q tests/unit/test_resources.py::test_a_planted_memory_that_gives_no_number_refuses_the_job_at_once
2 passed in 3.53s
$ python -m ruff check src/specfirst/resources.py tests/conftest.py tests/unit/test_clean_clone.py tests/unit/test_resources.py
All checks passed!
```

test_a_planted_memory_is_read_and_named holds the reading, the line and
the refusal of `require`, doctor's line, the waiting line of slot 1 (slot
0 held by hand, reserve 4, floor of core 2: 6 GB needed, 3.1 GB planted)
and, unset, the fixture's file again. The parametrized test holds a
missing file and a file without MemAvailable through `require`, through
`acquire` with slot 0 free (refused with the job's name, nothing said, no
slot file made) and through doctor's line. tests/conftest.py:48 clears
the variable for every test, and the script's test passes it explicitly.

#### d. The six plants

Each old text, counted over `git show 629af26:src/specfirst/resources.py`
by a `planted` function of my own that evaluates the K2 block of
ops-1.planted.sh (`<scratch>/l6/count.sh`):

```text
1  x  SPECFIRST_MEMINFO is not read: memory is the machine's (K2)
1  x  slot 1's message does not say the memory was planted (K2)
1  x  a planted memory file that cannot be read gives the machine's memory, or none (K2)
1  x  a planted memory file without MemAvailable leaves memory unchecked (K2)
1  x  slot 1's memory is not read when the job starts, but with the slot taken (K2)
1  x  doctor fails on a planted memory that gives no number (K2)
$ git show b17249e:docs/reports/ops-1.planted.sh | grep -c '^planted "'
56
```

Each plant against the tests the script names for it, run again by me.
The plugin `<scratch>/l6/l6_inproc.py` compiles `available_memory`,
`_slot_memory`, `_settings` and `report` again from the module's source
with the plant (the same old and new texts) into the module's namespace,
and `l6_plant.py` above serves the script's test; plant 0 is the control:

```text
plant 0, l6_inproc, test_resources.py (both tests): 3 passed in 5.02s
plant 1, l6_inproc, test_a_planted_memory_is_read_and_named: 1 failed in 4.30s
plant 2, l6_inproc, test_a_planted_memory_is_read_and_named: 1 failed in 5.51s
plant 3, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 1 failed, 1 passed in 4.71s
plant 4, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 1 failed, 1 passed in 4.71s
plant 5, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 2 failed in 4.43s
plant 6, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 2 failed in 3.93s
plant 2, l6_plant, test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone: 1 failed in 3.47s
```

Each plant breaks what its title says and is caught by the tests named
for it, as in build/k2.planted.out ("clone at 629af26", 56 plants, 56
"caught", 0 "NOT caught", "nothing planted" 159 passed, last line
"planted defects not caught: 0"). The note of `require` and of doctor's
line is not planted, but the exact asserts of test_a_planted_memory_is_read_and_named
hold it.

#### e. b17249e, the documents, against the code and the outputs

```text
$ (section 11.2's first block) cmp (build/k2.checks.out without its first line and the progress lines)
identical
$ (section 11.2's block of the six plants) cmp (build/k2.planted.out from "== planted: SPECFIRST_MEMINFO is not read")
identical
$ non-ASCII bytes, CR, final LF in the eight files of 629af26 and b17249e (git show b17249e:<file>)
0, 0, LF for each
$ git log -1 --format='%h %p %s' 40d4b1d
40d4b1d 93c7b87 d273870 Merge track/ops: ops-1 second amendment of ADR-034, four slots of the heavy lock, cancel, the queue by hand named
```

Section 11 agrees with the code and the outputs except where L1, L2 and
L4 say. The placeholders GATE_K2_PENDING and REVIEW_K2_PENDING are
expected. Under "Not done", the K2 bullet is right (pass 5's numbers, now
fixed). Lesson 158's added sentence is right: the plant that ignores the
variable is caught (above). docs/state/base.md, lines 139 to 150, agrees
with 40d4b1d and with section 11. ruff finds nothing; two of the added
lines of ops-1.planted.sh are over 100 characters, as ten lines of the
script were before, and no check reads that file's line length.

#### An incident during this pass

My first run of the node of K2 put the node in a shell variable inside
`wsl -d Ubuntu-24.04 -u root -- bash -c '...'`. WSL's shell expanded the
variables before bash had set them, so pytest got an empty argument and
began the whole unit suite of the worktree. It held no slot of the
machine (the tests' lock files are their own, tests/conftest.py). I
stopped it with SIGTERM after about 215 s (pids 527548 and 527557).
Afterwards neither process was alive, no process of mine was left among
those started in that window, no note under /run/lock named either pid
(12 notes read), and no file of the worktree was newer than my first
probe script (`find -newer`, outside .git). For those minutes it used the
shared machine's processors and memory without a slot, which the brief
forbids. Every later run went through a script file that refuses a node
that is not `tests/unit/...::test_...`.

#### Findings

L1 (not blocking; a fix before the merge is recommended): if the file
SPECFIRST_MEMINFO names is not ASCII, the code raises UnicodeDecodeError
instead of Refused. `available_memory` catches OSError only, and
`read_text(encoding="ascii")` raises a ValueError. `specfirst doctor`
(through `report`), `resources require`, the floors of gate, build and
CORE, and every job with two slots or more (through `_settings`) then
end in a traceback with exit 1, not with the reason and exit 75 (b. above).
A UTF-8 file with a byte order mark, as PowerShell 5.1's `>` and
`Out-File` write, is enough. No slot is held, and nothing runs on wrong
numbers. But 11.1 and the commit message say "A named file that cannot
be read ... is Refused with the reason ... Doctor prints the reason and
does not fail", and ADR-034 says doctor "never fails on them". Unset, the
variable changes nothing: /proc/meminfo is ASCII. Fix: catch
UnicodeDecodeError beside OSError, with a message of its own (it has no
`strerror`), add a third case to the parametrized test (bytes with 0xef)
and add a plant.

L2 (not blocking): 11.1's "A variable left set by mistake shows in every
log" does not hold for `python -m specfirst.resources hold JOB -- CMD`,
nor for `lock` alone. When such a job takes a slot after the first on the
planted memory, its only line is "taken (slot 1)", and no line gives
memory. A stray SPECFIRST_MEMINFO with a large number then turns off the
reserve of slot 1 for `hold` without a word: in the probe, 1000 GB
planted against a reserve of 999 GB took slot 1 at once, while the same
run without the variable was refused on 14.5 GB. Gate and build
(`cli._heavy`) and the clean-clone script call `require` after the slot,
and its line says "(SPECFIRST_MEMINFO)". The reserve is what guards the
shared machine (lesson 32). Either write "every message that gives
memory; `hold` gives none", or have `acquire` name the source in its
"taken" line when the variable is set.

L3 (not blocking; for the base session): ADR-034. I do not agree with
11.1's reason for leaving it unchanged. The ADR names every SPECFIRST_
variable of the module and of the script, those for the tests included:
`SPECFIRST_HEAVY_PIN=0` "(the tests)", and `SPECFIRST_HEAVY_LOCK`, by
which "the tests ... never take the lock of the machine". SPECFIRST_MEMINFO
changes what decision 1's floors and item 3's reserve read, adds a
refusal, and changes doctor's line. One sentence belongs beside
`SPECFIRST_FLOORS` in decision 1 ("It is how the tests and the gate plant
a floor"), which covers both the floors and the reserve, rather than in
item 3 of the amendment only. The text is the base session's to decide,
as 11.1 says.

L4 (not blocking): wording.
(a) test_resources.py:727, "# not the 15.4 GB of the machine": the
`machine` fixture's file gives 15393996 kB, which the code shows as
15.8 GB, as the last assert of the same test says. The planted file's
MemAvailable (3000000 kB) is also above its MemTotal (2000000 kB):
harmless, since only MemAvailable is read, but odd.
(b) 11.1, "a `Refused` there would leave the slot held": that is true for
the open files of a caller (`lock --fd`, the clean-clone script) until the
caller closes them, which its trap does at exit. For a job's own files,
`acquire` closes them on any exception, and the slot goes. Reading the
file early is still right: the job is refused, with its name, before it
takes any slot.
(c) "has no line MemAvailable" is also said of a line MemAvailable that
is not in kB.
(d) 11.2's first block is build/k2.checks.out without its first line
(the waiting line) and its progress lines. Say "condensed" (R8), as
9.1, 9.5 and 10.3 do.

#### What holds

- e34ac27 is a clean merge, and its tree is main's (c3ecbfc). Nothing of
  env/, the Makefile, resources.py, the script, their tests, the planted
  script or ADR-034 changed.
- Unset, the behaviour on Linux and macOS is that of before: the same
  source, flow and texts, with one more reading of memory when a job
  starts with two slots or more.
- A missing file, a folder, or a file without MemAvailable is refused
  with the reason by every caller: doctor prints it, a job is refused
  before any slot, `require` refuses. The one exception is a file that is
  not ASCII (L1).
- The test of K2 reads no memory of the machine, asserts the whole line,
  and fails when the script ignores the variable (my run of plant 1).
- The six plants are each in resources.py once, and each is caught by the
  tests named for it, in my runs as in the author's. 56 plants, 0 not
  caught.
- Section 11, the "Not done" bullet, lesson 158 and base.md agree with
  the code and the kept outputs, except for L1, L2 and L4. ASCII, LF and
  ruff are clean.

When I finished (16:03 UTC), build/k2.ops-1.out held "clean clone gate
ops-1" and a line waiting for a slot (all four held). By `ps`, its script
runs on 629af26a4ca05470801fefbc83064b0e7b3c2b74. It is not part of this
pass.

No finding blocks.

Verdict: SIGNED (pass 6) of b17249e (code of record 629af26), on the condition that the clean-clone gate ops-1 on 629af26 passes (build/k2.ops-1.out names commit 629af26... and holds `GATE ops-1: PASS` and `clean clone gate ops-1: PASS`, its planted defects check naming 35 acceptance tests, 0 problems), and that GATE_K2_PENDING and REVIEW_K2_PENDING are filled from that output and this pass. L1 to L4 do not block. A fix of L1 or L2 in code is a new code of record: its checks, the planted run, the gate ops-1 and a reviewer's look are needed again.

#### Check of the fixes (2b47720)

Reviewer: the same fresh-context agent, 2026-12-11 (UTC), after pass 6.
Subject: 2b47720 (code: resources.py, test_resources.py,
ops-1.planted.sh) and 4b8d49d (docs: pass 6 as I wrote it, ADR-034
decision 1, section 11.1 to 11.5 of docs/reports/ops-1.md). Windows git
read only. Under WSL I ran the three test nodes of K2, ruff, the eight
plants of K2 and pass 6 through the plugins of pass 6 (`<scratch>/l6`,
with `acquire` added to the functions compiled again), and the probe again,
with every lock a file of a scratch folder. Every node is written out
literally, and the script refuses one that is not `tests/unit/...::test_...`.

```text
$ git diff --stat 2b47720 4b8d49d -- src tests scripts
(no output: 4b8d49d is docs only)
$ git show 4b8d49d --stat --format= -- docs/reports/ops-1.review.md
 docs/reports/ops-1.review.md | 333 +++++++++++++++++++++++++++++++++++++++++++
$ (the lines 4b8d49d adds to review.md) | git hash-object --stdin; (lines 3242 to the end) | git hash-object --stdin
695ab862571ddbc70f64ccfcf34bd362032736f9
695ab862571ddbc70f64ccfcf34bd362032736f9
```

Pass 6 is committed as I left it, with my last edit ("9.1, 9.5 and 10.3
do"), and no line of the file was removed.

The code. In `available_memory`, `except UnicodeDecodeError` gives
Refused "is not ASCII text" when the variable is set and re-raises
otherwise, which is the behaviour of before for /proc/meminfo. The handler
comes after `except OSError`, and the two do not overlap (a ValueError,
not an OSError). The refusal of a file without the line now says
"has no line 'MemAvailable: <n> kB'". `acquire` adds "memory from PATH
(SPECFIRST_MEMINFO)" to the line of the slot taken when the variable is
set, and nothing when it is not. The other lines of `acquire` do not
change: "held by the caller" and `_exclusive` decide nothing on memory.

```text
$ python -m pytest -p no:cacheprovider -q (the three nodes of K2, each written out)
5 passed in 7.26s
$ python -m ruff check src/specfirst/resources.py tests/unit/test_resources.py
All checks passed!
--- probe: a file with a byte order mark; report, require core, hold (SPECFIRST_HEAVY_SLOTS=2)
SPECFIRST_MEMINFO: /tmp/l6probe2.61x4ct/bom is not ASCII text      (the end of report's first line)
exit 0
SPECFIRST_MEMINFO: /tmp/l6probe2.61x4ct/bom is not ASCII text
exit 75
refused: review-m: SPECFIRST_MEMINFO: /tmp/l6probe2.61x4ct/bom is not ASCII text
exit 75
$ ls $D
big
bom
--- hold, slot 0 held by hand, 1000 GB planted against a reserve of 999 GB
heavy lock /tmp/l6probe2.61x4ct/heavy.1.lock: taken (slot 1, memory from /tmp/l6probe2.61x4ct/big (SPECFIRST_MEMINFO))
exit 0
--- hold, slot 0 free, unset
heavy lock /tmp/l6probe2.61x4ct/heavy.lock: taken (slot 0)
exit 0
```

L1 and L2 are fixed: doctor prints the reason, `require` and `hold` are
refused with exit 75 and no slot file made, and a slot taken on a planted
memory names the file.

The plants. My counter (`<scratch>/l6/count_all.sh`) evaluates every
`planted` call of ops-1.planted.sh and counts its old text in its file at
the commit:

```text
$ bash count_all.sh 2b47720
58 plants at 2b47720, 0 not once (or unchanged)
$ bash count_all.sh 629af26
56 plants at 629af26, 0 not once (or unchanged)
```

Each plant of K2 and pass 6 against the tests the script names for it
(7: `if False:` for the not-ASCII refusal; 8: no "memory from" in the
line of a slot taken; 0 is the control):

```text
plant 0, l6_inproc, test_resources.py (both tests): 4 passed in 4.61s
plant 1, l6_inproc, test_a_planted_memory_is_read_and_named: 1 failed in 3.79s
plant 2, l6_inproc, test_a_planted_memory_is_read_and_named: 1 failed in 4.73s
plant 8, l6_inproc, test_a_planted_memory_is_read_and_named: 1 failed in 4.61s
plant 3, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 1 failed, 2 passed in 3.77s
plant 4, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 1 failed, 2 passed in 3.79s
plant 5, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 3 failed in 4.23s
plant 6, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 3 failed in 4.40s
plant 7, l6_inproc, ...gives_no_number_refuses_the_job_at_once: 1 failed, 2 passed in 3.91s
plant 0, l6_plant, test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone: 1 passed in 3.44s
plant 1, l6_plant, test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone: 1 failed in 12.76s
plant 2, l6_plant, test_the_script_asks_slot_1_with_the_floor_of_a_clean_clone: 1 failed in 3.67s
```

The third case of the parametrized test (a byte order mark) and the
case with "MemAvailable: 3000 MB" hold L1 and L4 (c), and the new lines
of test_a_planted_memory_is_read_and_named hold L2. Each plant is caught
by the tests named for it.

The documents. ADR-034's new bullet stands beside `SPECFIRST_FLOORS`, as
L3 asked, and changes no decision. In section 11.1 to 11.3 the fixes are
described as made, and L4 (a), (b) and (d) are done. The stop of the
gate on 629af26 agrees with what I found: build/k2.ops-1.out ends
"Terminated" after its waiting line, pids 522328 and 522340 are not
alive, and no note under /run/lock names them (10 notes read). The
output of `cancel` quoted in 11.3 is not kept in build/. ASCII, LF and a
final LF hold for the six files of 2b47720 and 4b8d49d. origin/main is
still c3ecbfc. The new "taken" line prints the file's path, as the
refusals of 629af26 already did; a gate log that carried a home folder
would meet pushcheck before a push.

What I saw of the queued runs at 16:09 UTC: build/k2b.checks.out held
one line, the job "ops-k2b" waiting for a slot (all four held; its
waiting note is under /run/lock/specfirst-waiting). build/k2b.planted.out
and build/k2b.ops-1.out did not exist yet. Section 11 holds the
placeholders CHECKS_K2B_PENDING, GATE_K2_PENDING and REVIEW_K2_PENDING.

Findings:

M1 (not blocking, wording): ADR-034's new bullet ends "a file that gives
no number refuses the job before any slot is taken", and
docs/state/base.md says the same. That holds with two slots or more, the
default of four. With SPECFIRST_HEAVY_SLOTS=1, `_settings` reads no
memory: gate and build take slot 0, and `require` then refuses, and the
slot goes back; `hold` reads no memory at all and runs. Its line of the
slot taken still names the file. Section 11.1 says "With two slots or
more"; the ADR's sentence needs the same words.

M2 (not blocking, wording): 11.3, "the reviewer took slot 1 on 1000 GB
planted". It was slot 1 of a scratch lock in /tmp, not the machine's.
Say so, since a reader of this report counts the machine's slots. 11.1,
"the only line `hold` and `lock` print": that is so when a slot is free
at once; a job that waits also prints its waiting lines.

M3 (not blocking; before the merge): docs/state/base.md (lines 143 to
150) still names 629af26 as the code and "56 of 56". The code of record
is 2b47720 with 58 plants, the gate on 629af26 was stopped, and the
checks and the gate on 2b47720 are still to come. Bring it up to date
with the final runs, as K1 of pass 5 asked for the second amendment.

No finding blocks.

Verdict: SIGNED (pass 6, the fixes) of 4b8d49d (code of record 2b47720), on the condition that build/k2b.checks.out shows every check exiting 0; build/k2b.planted.out begins "clone at 2b47720" and ends "planted defects not caught: 0" with 58 of 58 caught; the clean-clone gate ops-1 on 2b47720 passes (build/k2b.ops-1.out names commit 2b47720... and holds `GATE ops-1: PASS` and `clean clone gate ops-1: PASS`, its planted defects check naming 35 acceptance tests, 0 problems); CHECKS_K2B_PENDING, GATE_K2_PENDING and REVIEW_K2_PENDING are filled from those outputs and this check; and docs/state/base.md is brought up to date before the merge (M3). None of those outputs existed when I finished, except the waiting line of build/k2b.checks.out.
