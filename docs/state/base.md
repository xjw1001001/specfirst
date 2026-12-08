# Track base

Result: repository, environment, pins, shared formats (PLAN.md section 13.2).

## Passed

- base-0 Bootstrap. Gate: `specfirst gate base-0 --clean` exited 0 on a
  clean clone of commit `1b509d2` (2026-11-11). Evidence:
  docs/reports/base-0.md and base-0.gate.log. Review:
  docs/reports/base-0.review.md.
- clone-cleanup (2026-11-22, the owner's request): `scripts/clean_clone_gate.sh`
  deletes its clone when it ends and keeps the clone's build/gates/<wp>/
  in build/gates/<wp>/clone/ (lesson 73). Review finding N2 of base-0 (the
  script took the checkout from a caller's `SPECFIRST_ROOT`) was fixed in
  `4b12c86`; the runs of this change check it with `SPECFIRST_ROOT` set to
  another worktree. Evidence: docs/reports/clone-cleanup.md. Review:
  docs/reports/clone-cleanup.review.md.
- For the gen track: docs/state/gen.md (the note on lesson 39, about line
  492) still says that a clean clone lasts a minute after the last command.
  Since clone-cleanup the script deletes it and keeps build/gates/<wp>/ in
  build/gates/<wp>/clone/.
- Review N1 of clone-cleanup (the trap of `scripts/clean_clone_gate.sh`
  waited for tee without a time limit): settled by ops-1, below.

## ops-1

Issues #49 and #54 and review finding N1 of clone-cleanup (2026-12-07),
branch `track/ops`. Decisions: docs/decisions/ADR-034.md. Evidence:
docs/reports/ops-1.md. Review: docs/reports/ops-1.review.md.
Status: the clean-clone gates ops-1, base-0 and gen-1a PASS on `10b20ad`,
the code of record; 12 planted defects, 12 caught; the review is signed
(pass 2, of `a177040`); CI passed on every push of the branch. Merged
into main as `69c3edc` (2026-12-08). CI on main, run 47991973203: `checks`
and `pushcheck` success (1910 passed, 23 skipped for R or the fetch cache;
the scan of the push: 12 commits, 66 files, 0 findings; the tree of HEAD:
1292 files, 0 findings).

- Resources (#54): `specfirst.resources` holds the floors of disk and
  memory (`FLOORS`; `SPECFIRST_FLOORS` for one run) and the heavy lock
  `/run/lock/specfirst-heavy.lock` in code, with the same flock(2) lock as
  `flock` by hand, a wait limit (`SPECFIRST_HEAVY_WAIT`, 6 hours) and a
  note of the holder beside it. `specfirst gate`, `specfirst build` and
  `scripts/clean_clone_gate.sh` take it themselves, once (a caller that
  already holds it is found); CORE refuses under 2 GB of memory per
  worker. Refused jobs exit 75. `specfirst doctor` prints the numbers.
  Each gate writes build/gates/<wp>/progress.jsonl.
- The clean-clone script (N1): it waits for its log writer at most
  `SPECFIRST_TEE_WAIT` seconds (10), then ends it; no step inherits the
  descriptor of the lock.
- The scan (#49): `specfirst pushcheck hook|commits|tree|files|folder|ci`;
  the hook scripts/hooks/pre-push (under Windows git it runs the scan in
  WSL, `SPECFIRST_WSL_DISTRO`); scripts/pushcheck-allow.txt; the CI job
  `pushcheck`, separate from `checks`.
- `make hooks` sets `core.hooksPath` for the repository and every worktree.
  `make install` does not call it in this wave: the base session runs
  `make hooks` once, after the eight sessions of the wave have merged.
  Until then the CI job `pushcheck` is the only check of a push.
- For the owner: GitHub push protection, an optional setting. The commit
  `1ad238e` on main holds a Windows user folder name in two lines of
  docs/reports/read-2a.review.md; the tree no longer does (report,
  section 6).
- Not done: item 4 of #49 waits for `specfirst kit export`
  (`pushcheck.scan_folder` is ready for it); commit messages are not
  scanned; test suites and generator runs take the lock by hand or with
  `python -m specfirst.resources hold JOB -- CMD`.
- Git variables (lesson 98): tests/conftest.py removes GIT_DIR,
  GIT_WORK_TREE and the other variables that name a repository from every
  test run, and the scripts of ops-1 unset them. Evaluate
  `python -m specfirst.paths` only in a subshell that runs git itself.
- For the owner (review finding F10): the commits carry a personal address
  as author and committer, not a noreply one; the scan does not read them,
  and `user.email` is the owner's setting.
- For other tracks (review finding F11): the scan reads a kit.yaml with the
  code of the checkout that runs it. Scanned from main's code, the pushed
  commits of track/real and track/score gave 5 and 1 "data file" findings,
  their own code 0. The hook and CI of those tracks run their own code,
  and a merge runs code that reads both.

## Open

- ADR-000 is a proposal until the owner has read it. Four schema points in
  its item 7 need the owner's word, at N1 at the latest. One of them is
  review finding N1: which decision records must cite (std-1 owns it).
- ADR-005 (adverse event summary first: a slice through real-3, gen and
  read, with interim gates) was approved by the owner on 2026-11-17. The
  tracks real, gen and read follow it: real-3a and gen-1a come first.
  Items 2 to 4 of its last section are open questions for the owner.
- No container definition in env/ yet (section 12; needed in M2).
- The Ubuntu distribution has no Linux user; the environment is root's.
- `evidence/csr_hylaw_spike.py` holds typed-in CSR values: decide before
  the repository becomes public (report, finding 11).

## Next

- The track has no further work package. Changes to the environment or to
  the shared formats go through an ADR.
- Other tracks start from `main`: `scripts/worktree.sh <track>` with
  Windows git, then `make install` in the new worktree under WSL.
