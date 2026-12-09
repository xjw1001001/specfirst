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

### ops-1, amendment: two slots of the heavy lock, a lock of CORE

The coordinating session's request of 2026-12-08, after an hour of the
machine was measured (ADR-034, the amendment; the report, section 9).
Approved by the base session for the owner on 2026-12-08. Status: merged
to main on 2026-12-09, after the gates ops-1, base-0 and gen-1a on clean
clones of `e2c19f2` and review pass 3, signed (docs/reports/ops-1.review.md).

- Two slots: slot 0 `/run/lock/specfirst-heavy.lock` on processors 0 to 3,
  slot 1 `/run/lock/specfirst-heavy.1.lock` on 4 to 7. A job takes the
  first free slot; slot 1 only with its memory floor and 4 GB more free
  (`SPECFIRST_SLOT_RESERVE`), else it lets slot 1 go and waits for slot 0.
  The job sets its own processors: no `taskset` by hand.
  `SPECFIRST_HEAVY_SLOTS=1` is the one lock of before.
- The lock of CORE, `/run/lock/specfirst-core.lock`: `cdisccore.validate`
  and the CORE step of a gen gate hold it, so two slots never run CORE at
  once. `specfirst doctor` prints one line per slot and one for CORE.
- A third slot waits for a run of CORE measured: the clean-clone gate
  gen-1a of this change ran on slot 0 under the sampler (report, section
  9.6). Its job took at most 2.63 GB, CORE 2.48 GB in two runs; with
  three heavy jobs at once, `MemAvailable` stayed at 10.10 GB or more. The
  third slot is a further amendment, proposed apart.
- The rule for heavy work from this merge: `python -m specfirst.resources
  hold JOB -- CMD`, or `specfirst gate`, `specfirst build` and
  `scripts/clean_clone_gate.sh` by themselves; no `flock` or `taskset` by
  hand. The interim forms by hand with `SPECFIRST_HEAVY_LOCK` rename the
  slots in doctor (review G6); the interim slot 2 (`specfirst-heavy.2.lock`,
  processors 8 to 11) is known to no code until the third slot is.
- Open from the review, for the third slot: H1 (a test asserts more than
  8 processors), H4 (`core_workers` counts the machine's processors, not
  the slot's), and "3000 MB" in the amendment, which is MiB (3.15 GB).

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

## Parallel sessions (2026-12-07)

The owner asked for several sessions at once on the issues #34 to #58.
Eight started from main `ba9e1bb`, each in its own worktree and branch,
with ADR numbers reserved so that none collide:

| Session | Issues | Worktree, branch | ADR | State file |
| --- | --- | --- | --- | --- |
| std-3 | std-3 (PLAN.md 13.4) with #45 | specfirst-std, track/std | ADR-028 | std.md |
| catalog4 | #35, #36, #34, #42 | specfirst-catalog4, track/catalog4 | ADR-029, ADR-030 | std.md |
| harness-ids | #46, #51, #44 | specfirst-read, track/read | ADR-031 | read.md |
| refcheck | #43; #39 items 1, 2, 4 | specfirst-real, track/real | ADR-032 | real.md |
| score-parts | #38, then #50 | specfirst-score, track/score | ADR-033 | read.md |
| ops | #49, #54; N1 of the clone-cleanup review | specfirst-ops, track/ops | ADR-034 | base.md |
| repo | #58, #55, #56 | specfirst-repo, track/repo | ADR-035, ADR-036 | base.md |
| api-prep | #41, #53 | specfirst-api, track/api | ADR-037 | read.md |

- Later, after the first wave: #47 and #52 (they need #46, #50, #51),
  #48 (needs #47), #57 (needs #53, #47 and a secret only the owner can
  set), #40 (read-3; model spend), #37, #39 item 3. For #47: report the
  runs of the input sets `person` and `extra` apart, by selection, since
  those sets give the value of some scored decisions by design
  (tfl.output.include, the rows and columns of a shell; ADR-031, point D,
  Q3). The round record can take score-parts' `part_counts`, `verdicts`
  and `planning` as they are (ADR-033).
- Shared formats go through the base session: run.json (harness-ids owns
  record version 2; api-prep adds its fields after that is on main),
  kit.yaml (catalog4's design record, score-parts' output IDs, refcheck's
  reference records), ci.yml (ops and repo, separate jobs), read-2a's kept
  dry run (one remake at a time, announced first). Each session renumbers
  its lessons after main's last before it merges.
- Owner points these may raise: ADR-028's reading of "equal" in 13.4;
  catalog4's schema changes; the public texts of #58; settings (ruleset,
  Pages, secrets, private vulnerability reporting); tags and releases;
  each new source of #55.
