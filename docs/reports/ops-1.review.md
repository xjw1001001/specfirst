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
