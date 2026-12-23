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
  `make install` does not call it in this wave. The base session set it
  in the shared repository on 2026-12-09: each worktree runs the hook of
  its own branch, one whose branch predates the hook runs none, and one
  without an environment has its pushes stopped until `make install`
  (docs/reports/ops-1.hooks-worktrees.sh; report, section 10.6).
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
clones of `e2c19f2`, of `6ec672d` (the merge of main into `track/ops`,
in the new form: each job took its slot itself) and of `391713c` and
`9696158` (the merges of read-1d and of main's docs), and review pass 3,
signed (docs/reports/ops-1.review.md; report, sections 9.7, 9.8).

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
  three heavy jobs at once, `MemAvailable` stayed at 10.10 GB or more.
  On these figures the coordinating session asked for four slots of the
  code (slots 0 to 3, processors 4k to 4k+3, the lock of CORE over every
  slot): the second amendment, after this merge.
- The rule for heavy work from this merge: `python -m specfirst.resources
  hold JOB -- CMD`, or `specfirst gate`, `specfirst build` and
  `scripts/clean_clone_gate.sh` by themselves; no `flock` or `taskset` by
  hand. The interim forms by hand with `SPECFIRST_HEAVY_LOCK` rename the
  slots in doctor (review G6); the interim slots 2 (`specfirst-heavy.2.lock`,
  processors 8 to 11) and 3 (`specfirst-heavy.3.lock`, 12 to 15, from
  2026-12-09) are known to no code until the second amendment.
- A job queued by hand (`flock` without `-n`) on slot 1 takes it before
  any job of the code, which asks slot 1 every 5 s: gen-1a waited 86
  minutes and lost slot 1 to a job queued after it (report, "Not done").
  Lesson 155 and its check: the second amendment (below).
- From the review: H1 (a test asserts more than 8 processors), H4
  (`core_workers` counts the machine's processors, not the slot's), and
  "3000 MB" in the amendment, which is MiB (3.15 GB): done in the second
  amendment (below).

### ops-1, second amendment: four slots, `cancel`, the queue by hand named

The coordinating session's request of 2026-12-09 (ADR-034, the second
amendment; the report, section 10). Approved by the base session for the
owner on 2026-12-09. Status: on `track/ops`; review pass 4 signed f6bad51
with eight findings, none blocking; J1 to J3, J6 and J7 are fixed in
8bfcdc1, J4 and part of J2 are under "Not done". On 8bfcdc1 the planted
script catches 49 of 49, and the clean-clone gates ops-1, gen-1a and
base-0 PASS. Main at 4c86b7c is merged as 798e6a3 (lessons 155 to 157);
44b08f3 makes the test of `free_bytes` hold the folder it asks, at the base
session's request (lesson 158); main's docs at 2ef068f are merged as
7fd9a44, the final code. On 7fd9a44 the base session's merge checks and
the test files pass, the planted script catches 50 of 50, CI passes, and
the clean-clone gate ops-1 PASS (2026-12-11, run again after the restart
of 2026-12-10). Review pass 5 signed 7fd9a44 on conditions, now met, with
eight findings, none blocking. Main's docs are merged after it (14c3a6d,
93c7b87), each with the base session's checks of a docs-only merge.
Merged into main as 40d4b1d on 2026-12-11.

K2 of review pass 5 (a test of two live readings of memory), asked on
2026-12-11 (the report, section 11): main at c3ecbfc is merged as e34ac27;
629af26 makes the test of slot 1's floor plant the memory the script's
own process reads, through `SPECFIRST_MEMINFO` (a file in the form of
/proc/meminfo; every message that gives memory, and the line of a slot
taken, then names it; a file that gives no number, or is not ASCII,
refuses the job, with two slots or more before any slot is taken).
ADR-034, decision 1, names the variable in one bullet; lesson 158 names
the test. Review pass 6 signed b17249e with four findings, none blocking;
L1 (a file that is not ASCII), L2 (the line of a slot taken) and L4 are
fixed in 2b47720, the code of record, and L3 in the ADR; the gate on
629af26 was stopped while it waited. On 2b47720 the checks pass, the
planted script catches 58 of 58, and the clean-clone gate ops-1 PASS
(2026-12-11, 2747 tests). The check of the fixes signed 4b8d49d on those
runs, with three wording findings (M1 to M3), fixed. The merge follows in
section 11.5.

- Four slots: slot k is `/run/lock/specfirst-heavy.<k>.lock` (slot 0
  `specfirst-heavy.lock`) on processors 4k to 4k+3, the files and
  processors of the slots run by hand until now. The reserve is
  unchanged. No form by hand is needed from this merge.
- `python -m specfirst.resources cancel JOB [--holder]`: stops the jobs of
  that exact name whose recorded checkout is the caller's, after checking
  the process's start time; a holder only with `--holder`; SIGTERM to the
  process and every process under it ("SIGTERM sent to ..."); a line for
  each job it does not stop says why. A job of the code that waits for a
  slot leaves a note in `/run/lock/specfirst-waiting/`; a job killed from
  outside leaves it until the next `cancel` of its name (code before
  ops-2; from ops-2 the next waiter removes it). A job of `hold`
  names its checkout in doctor.
- `specfirst doctor` and the waiting line name the jobs that wait for a
  slot by hand (`resources.waiting_by_hand`, lesson 155).
- The CORE step counts the processors of its slot (H4); the tests of the
  processors run from 8 processors (16 for slots 2 and 3), so the gate
  ops-1 needs 16 (H1, J1); ADR-034 says 3000 MiB (3.15 GB).
- CI: the job `checks` checks out with `fetch-depth: 0`.

### ops-2: waiters in order (ADR-034, third amendment)

Asked by the base session on 2026-12-16 (lesson 244). Merged into `main`
as `fc4d7cd3` on 2026-12-17, with `b4310fac` (the line of CLAUDE.md):
the gates ops-1 and base-0 on a clean clone of `bef595bd`, planted
defects 72 of 72 and the review signed in its third pass
(docs/reports/ops-2.md); ci, reader and pages green on `b4310fac`.
Each job of the code that waits for a slot holds
a ticket `q-<arrival>-<pid>.json` in `/run/lock/specfirst-waiting/` (also
its note for `cancel`); only the oldest live ticket asks the slots, a
ticket of a process that has ended, or that cannot be read, is passed
over and removed, and a job that finds a slot free and no ticket takes it
at once. `specfirst doctor`
lists the waiters in the order of the queue. Until a track merges main,
its jobs still race as before (safe: no deadlock, no lost slot).

### ops-3: the unit suite of a gate in parts (ADR-034, fifth amendment)

Asked by the base session on 2026-12-21, branch `track/ops`. Evidence:
docs/reports/ops-3.md. Review: docs/reports/ops-3.review.md, signed for
`9d300b97` in its third pass. Status: the clean-clone gate ops-1 PASS on
`9d300b97` (5345 tests in 24 parts), planted defects 42 of 42, ci green on
the same commit.

- The check "unit tests" of every gate (`gates._unit_tests`) runs
  `specfirst.unitparts`: it collects the suite, splits whole files into 24
  parts by the seconds in tests/unit-weights.json, runs up to four at once
  on the processors of the gate's slot (fewer when memory is short), and
  compares by node ID what ran with what was collected. A test that is
  missing or runs twice, a part without a report and 60 minutes without the
  end of a test fail the check.
- By hand: `python -m specfirst.unitparts`. `python -m pytest`, `make test`
  and CI run in one process as before; CI is the control.
- The suite takes 30 to 54 minutes in a gate in place of 107 to 115 (40 gates
  on 2026-12-22 until 17:06Z, mean 38; no failure, no skip). A gate held at
  most 1.33 GB in it, four at once 4.12 GB together.
- Two numbers behind the floors of ADR-034 are out of date, not through the
  parts: gate std-2d held 2.99 GB (2.63 in the ADR), and what runs outside
  the slots up to 5.0 GB (1.35 in the ADR). The floors stay for now; WSL had
  at least 6.5 GB available all day.
- New seconds by file: `python -m specfirst.unitparts --write-weights`,
  under `resources hold`. A file without a weight counts as 40 s, so this
  is for the time only, never for which tests run.
- No fifth or sixth slot: Windows had 1.7 GB free on average with four
  slots at work, and two more slots would bring about 10 to 20% more work.
- Over the 51 gates of 2026-12-22 and 23, on a machine busy with other programs:
  30 to 103, median 47 minutes for the suite.
- Merged on 2026-12-23 (`1c1ea511`): five gates failed on that busy machine in
  tests whose code was right (lesson 297; docs/reports/ops-3.md, section 10).
  The tests wait for events now, a limit only stops a hang, and
  tests/conftest.py names the host drive for every test (`e81fe959`, four test
  files; review passes 4 to 6, signed). Three runs under load, 137 of 137 each;
  planted defects 112 of 112; right code made slow, 10 of 10. No gate was run
  again for it: no code and no check changed, and ci runs these tests.
- Open: standard/BACKLOG.yaml, `i54.module-skip-strict` and `i54.hold-stdin`
  (`i54.versions-read-once` is done with `catalog@5`); review V18 (the folders
  of all parts stay when one has failed; disk only).

## spike-csr

The owner's decision of 2026-12-14 on finding 11 of base-0 (typed-in CSR
values in `evidence/csr_hylaw_spike.py`), branch `track/spike`. Evidence:
docs/reports/spike-csr.md. Review: docs/reports/spike-csr.review.md.

- E26 parses page 138 of the pinned CSR.pdf from the fetch cache (held to
  its SHA-256 in sources.yaml; poppler through `csrparse.page_text`) with a
  fail-closed reading of its own; no CSR value or arm name is typed in.
  Usage, variants and output unchanged (38, 45 and 51 of 51). csrparse.py
  is unchanged: `main`'s parser refuses this page (arm label and N on one
  line), so no kit is re-locked (base's option A).
- E26 now needs p6 and pdftotext (`tests/evidence_cases.py`). PLAN.md
  section 3.1 said "E24, E25: needs pdftotext" and ran E26 in a bare
  environment; ADR-050 (2026-12-20) says what E26 needs there.
- Later: the spike can move to real-4's wide reader once it is on `main`
  (it read this page with `{stub: 0}`: 36 cells and both p-values right,
  the column labels shifted by one).
- Done on `c7c1ebe`: the clean-clone gate base-0 passed (unit tests 4266
  passed, evidence 8 passed; docs/reports/spike-csr.base-0.clean-clone.gate.log);
  the review signed on its third pass. Merged into `main` as cbe417c on 2026-12-14.

## Open

- ADR-000's four schema points of item 7: the owner took ADR-004's
  recommendations at N1 (2026-11-17); ADR-024 applied points 3 and 4 in
  `catalog@3` (standard/BACKLOG.yaml, `i20.record-points`, done).
- ADR-005 (adverse event summary first: a slice through real-3, gen and
  read, with interim gates) was approved by the owner on 2026-11-17. The
  tracks real, gen and read follow it: real-3a and gen-1a come first.
  Items 2 to 4 of its last section are open questions for the owner.
- No container definition in env/ yet (section 12; needed in M2).
- The Ubuntu distribution has no Linux user; the environment is root's.
- After site-2 (2026-12-09): P4-3 of its review, the round reader of the
  progress page (`roundfiles._shown`) hides only the parts of a path that
  have the form of a kit ID, while read-1d's `shown_path` hides every part
  that is not the folder, a catalog unit, a round file name or the README;
  roundfiles should use read-1d's function. And read-1e's `kit_sets` on
  the plant `with_kit_id` of `progressgate` ("seeds", so the kit-ID check
  alone catches it): site-2 merged first, so it goes with rounds' merge.

- Merged on 2026-12-09, each checked by the base session (parents, the
  signed and gated commits, only docs after them, no hand resolution in
  src/ or tests/, ci green): ops-1's amendment (`5b02b63`), site-2
  (`b58f27f`; the live page seen at 375 px), real-6, the kit
  pharmaverse-generic (`37d4aeb`). The pre-push hook is on for the
  repository and every worktree since 2026-12-09 (`core.hooksPath
  scripts/hooks`, set by the base session after ops' test; a dry-run push
  ran it).
- For the owner: commit `3088171` on the public branch track/real holds,
  in two lines of docs/reports/issue-43.review.md, a path under the
  Windows user folder; a push script ignored pushcheck's exit. A clean
  copy waits in refcheck's worktree. Rewriting the public branch (a push
  with lease) is the owner's act; until then nothing goes on top of it,
  and main never takes it.
- The branch track/methods (`80f6b22`) was deleted on origin on
  2026-12-10; a local branch still holds it and is never pushed.
- Merged on 2026-12-09 (-0500; 2026-12-10 UTC), checked by the base
  session: issue #32 (methods, ADR-045) as one squash commit, `8ee14f0`,
  of track/methods at `b1f9dc8` (tree equal, `git diff` empty; the commit
  `80f6b22`, which followed the steps of an LGPL function for the median,
  is not reachable from `main`), then its record `4c86b7c` (documents
  only); ci, reader and pages green on both. Issue #32 closed.
- The pre-push hook (`core.hooksPath scripts/hooks`) was set by the base
  session on 2026-12-09 under the owner's standing delegation of this wave
  ("decide by recommendation", 2026-12-07), not on a word of the owner's
  on the hook itself; ADR-034 leaves when to set it to the owner (ops'
  review, J8). For the owner: keep it, or turn it off.
- The machine slept from 13:42 to 19:37 on 2026-12-09 and WSL stopped:
  every gate and test run of every track died (a clone got SIGHUP), and
  the tracks started them again after 21:03. While heavy jobs run, the
  base session holds the app's keep-awake and a watcher task; a closed lid
  or a chosen sleep still stops them.
- Issue #19 closed (done in `catalog@3`, ADR-024). Issues #16, #17, #20
  and #25 are done but for items that need a record in
  standard/BACKLOG.yaml first (#16: the purpose term of demographics.yaml;
  #17: BASETYPE and AGEGR1N; #20: point 1, imported `cites` edges
  re-pointed to the deciding record; #25: an option of `specfirst
  compile` for the SDTM's columns, and the generator passing them),
  written after catalog4's merge. #13 waits for catalog@4, #23 for real-4.
- PLAN.md section 6's heading said "three tiers" over the table of four
  (real-6, review finding N2h; ADR-042, "For the owner", left it to the
  base session): "four tiers" since 2026-12-09, approved by the base
  session under the owner's delegation of this wave; "five tiers" with
  tier E of ADR-052, which the owner approved on 2026-12-21.
- Merged on 2026-12-21, checked by the base session: catalog-4d, part
  4d2 (`1e2dfc58`, parents `eb8bb9c4` and `62652c66`, its tree equal to
  git's own merge), the slice on catalog@4 and open-default@4. Gates: 21
  of 38 PASS on clean clones of `516ba895`, the other 17 PASS on clean
  clones of `f2e8c8c8` after their fixes; the strict unit suite on
  `c3dc4bea`, 4534 passed, 0 skipped; review pass 7 signed, its
  conditions met. CLAUDE.md's two lines on the default pair are those of
  the report's open points. Issues #34, #35, #36 and #42 stay open: each
  keeps records of standard/BACKLOG.yaml that are open or wait
  (i34.conflict-tier, i34.per-comparison, i34.reader-asks;
  i35.kit-review-lines; i36.byresult-rows, i36.plain-phrasing-dm,
  i36.randomized-undisposed-probe, i36.generator-probes;
  i42.empty-column-cell).
- Merged on 2026-12-22, checked by the base session: real-4 (`f8482cf0`,
  parents `f5ccd41f` and `9d300b97`, its tree that of the tip), the 16
  descriptive tables of the CSR (ADR-044), and with it the code of ops-3
  (ADR-034, fifth amendment). `main` moved to `b3cb91f2`, which adds
  ops-3's report and the base session's own edits. Gates on clean clones:
  40 of 40 PASS, 12 on `53edd58f`, 7 on `56a60487`, which adds the fixes of
  the final review's findings, and 21 on `9d300b97`, which adds ops-3's
  four commits; each line of the list in docs/reports/real-4.md was held
  against its log. tests/defects strictly: 117 passed. ci and reader green
  on `b3cb91f2` before `main` moved. The final fresh review: pass with
  conditions, both met in `56a60487`. The base session's own edits: the 30
  entries SME-100 to SME-119, SME-121 to SME-129 and SME-145; notes under
  ADR-030, ADR-032 and ADR-044; README.md, CHANGELOG.md,
  standard/BACKLOG.yaml; and lines of CLAUDE.md in place. Of the last, the
  owner approved the exception to rule 4 (two footnotes, 2026-12-21); base
  added the 16 grids, the words of the CSR and the scope of `recompute`
  under the delegation of this wave. Left open, a note of the final review
  (F6): the part tests of real-4 call `csr_against` without the kit's map
  of arms, which the check passes; on the pilot no verdict changes.
- Merged on 2026-12-22, checked by the base session: read-3d (`139d42bc`,
  parents `b3cb91f2` and `2e333513`, its tree equal to git's own merge),
  the 16 open records of the reader's checks: 14 done, `i40.canary-forms`
  cut to the shapes it names and still open, `i40.canary-depth` rejected
  (it fails closed already). Evidence: docs/reports/read-3d.md; review:
  docs/reports/read-3d.review.md, signed. On `2e333513` the strict unit
  suite passes (5392 passed, 0 skipped), and 14 gates pass on clean
  clones; each committed log was held against its clone's. ci and reader
  green on `9185866c`, to which `main` then moved. Pushcheck now refuses
  the local account's name as a word, in lines and in file names (ADR-034,
  fourth amendment). The base session approved the texts of the six ADRs
  for the owner; the owner gave the word for the push and for its gates on
  2026-12-21. The words those texts gained afterwards (the report, "Words
  beyond the approved texts") were read against the approved ones on
  2026-12-22 and stand. After the reviewer's signature came one idiom of the
  test A5, set by the base session, and the merge of `9d300b97`, read against
  git's own merge: its two conflicts keep both sides. Not done, a finding of
  the review (R3D-12): `resources.host_drive` starts reg.exe with the
  caller's standard input, so what is piped to a caller of
  `resources require` is lost (`hold`, which the finding named, starts no
  reg.exe; ops-3 ran both on 2026-12-23): the backlog record
  `i54.hold-stdin`.
- Merged into track/base on 2026-12-23, checked by the base session:
  real-5, import-1, part catalog-5a and the freeze of version 5 as one
  train (`2733c525`, parents `1190f761` and `32a34bc8`, its tree equal to
  git's own merge), because they change the same files. All 51 gates PASS
  on clean clones of `8010ca27`, and the gate catalog-5a again on the
  freeze commit `58dd6488`; the base session read each log (commit, checks,
  6164 unit tests passed, 6165 on the freeze commit). `main` moved to
  `da4ec6de` on 2026-12-23, when ci and reader were green on it. The whole
  unit suite also passed there on a clone under WSL, with the 164 tests that
  ci skips: 6182 passed.
  - Four of the 51 gates did not pass at their first start, nor did
    catalog-5a on the freeze commit, and none because of the code: gen-3b,
    real-6 and std-2c1 passed at their second start, gen-3a at its third.
    gen-3a had once stopped in its install, before any check, when
    github.com could not be resolved. The other stops were unit tests that
    miss a limit of time on a busy machine, for one of two reasons. A test
    paused 0.5 s and then took it that a waiting job had read the slots;
    the base session reproduced it on the unchanged code (with a wait for
    the job's line in place of the pause, 28 of 28 runs pass). And a
    stand-in run of the clean-clone script asks Windows for the drive of
    the WSL disk, a call that can take up to its limit of 20 s: in the kept
    logs the two runs whose call ran into that limit are the two that
    failed. Each log was read and the whole gate run again; the gates
    started after 05:28Z name the drive (SPECFIRST_HOST_DRIVE) in place of
    asking for it. The tests are mended: ops-3, above.
  - real-5 (ADR-053; docs/reports/real-5.md): the other nine model-based
    tables, so all 30 tables of the CSR are built and compared. Every cell
    that differs has one class with its proof: 1,949 of 14,657. Its gate
    ran before the train on `b1af0d7a` for owner node N2; the first run,
    on `d4b6d339`, failed in two tests of tests/defects, whose gap was
    mended, no result changed.
  - import-1 (issue #69, ADR-052, approved by the owner on 2026-12-21):
    `specfirst kit import`, a study's folder as a kit of tier E outside
    every checkout, its draft design confirmed by nobody. The reviewer
    signed at `9da1833a`; the settling of the conflicts with read-3d in
    five files came after it and was read by the base session, line by
    line against git's own merge (`54fc87b2` and `40056890`), which stands
    as the review of that merge.
  - catalog-5a (ADR-051, decisions 1 to 3): `catalog@5` and
    `open-default@5`. The default pair stays version 4 until part
    catalog-5d.
  - The freeze (ADR-051, "The freeze of version 5"), approved by the base
    session for the owner on 2026-12-23: `catalog@5` is tree `7e972e8a`,
    `open-default@5` tree `e3998353`. Between the drafts and the freeze
    only the marks of the two folders changed; the base session read them
    line by line, and the review is signed with its addenda
    (docs/reports/catalog-5a.review.md). The tags `catalog@5` and
    `open-default@5` stand on the merge `2733c525`, made and pushed on the
    owner's yes of 2026-12-23. Part catalog-5d,
    which moves the default pair and the kits to version 5, is not started
    (the owner's decision of 2026-12-22, "Next" below). It would start from
    here; its preparation, four commits that nobody has reviewed and no
    gate has run, is the branch `parked/catalog-5d` (`88a1cc33`), pushed as
    a backup on the owner's yes of 2026-12-23. ci does not run on it, and it
    is not for `main` as it stands.
- Merged after it on 2026-12-23: the window's edit on the CSR tables
  (`e6c6ea09`, parents `2733c525` and `36713d4c`; ADR-028, the amendment of
  catalog4; PLAN.md 13.4), which the plan asked for after real-4. Its run
  with `--build` passed on `f69370e4`, against a finished build that
  `specfirst check` passes. The loop on that build is the backlog record
  `i45.edit-own-build`.
- Merged last on 2026-12-23: track/ops (`1c1ea511`, second parent
  `561f6c61`), the tests that a slow machine failed and the report of ops-3's
  parts over 40 gates (ops-3, above), and the list of the 51 gates in
  docs/reports/catalog-5a.md (`7e7ae6f8`, second parent `0f921e6a`).
- Where M1 stands. D1, D2 and D3 are built. Owner node N2 is answered
  (2026-12-22, ADR-053, "Owner node N2"): the classes and the five rules
  stand as built. Node N3 is answered (2026-12-23, ADR-013, amendment): all
  three may be shown, D3 with its limits beside its scores. Each text for
  someone else still goes to the owner first (rule 6).

## Next

- The work rests, by the owner's decision of 2026-12-22. The gates have
  ended, `main` holds what they cover, and node N3 is answered. Nothing new
  starts (no part catalog-5d, no track, no open issue) until the owner asks
  for it.
- What waits then: part catalog-5d (docs/state/std.md); the issues #13, #23,
  #34, #35, #36, #39 (its item 3), #42, #57 (its key is the owner's act),
  #60, #65, #66 and #67; the open records of standard/BACKLOG.yaml; and the
  143 points of docs/state/sme-review.md, which wait for an SME.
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
- Started on 2026-12-09 on the owner's word ("Start both"): gen-rest
  (gen-1b and gen-2c, ADR-048: every M1 table family in a generated kit;
  specfirst-gen, track/gen) and gen-docs (gen-3b, ADR-049: phrasing
  families of the statement templates, a stand-in for the family held out
  for the exam; specfirst-gen3, track/gen3). ADR-048 and ADR-049 were
  approved by the base session for the owner. The held-out family is
  written only once the exam's recipient exists, encrypted to it (gen-3c).
  Next free numbers: ADR-051. SME-85 is rounds' (ADR-046, decision 1),
  SME-86 to SME-90 are phmpt's points P1 to P5 (in the list, checked at
  `1fa0db4` of track/phmpt), SME-91 and SME-92 are gen-docs', SME-93 to
  SME-99 are held for gen-rest (SME-93: the columns kept for conformance
  alone, to be read with SME-85), and real4's start at SME-100.
- Windows Update restarted the machine at 01:31 and 01:33 on 2026-12-10
  (-0500; the process TrustedInstaller, a security update, a .NET update
  and a driver): WSL and every job of every track died, and nothing ran
  until 00:43 on 2026-12-11. The tracks kept every gate that had passed
  on the same commit and ran the rest again. Keep-awake does not stop
  such a restart; active hours or a pause of updates while gates run are
  the owner's settings.
- Merged on 2026-12-11, each verified by the base session on origin
  (parents, tree, gate logs, review) and with CI green:
  - ops-1's second amendment (four slots of the heavy lock, `cancel`) as
    `40d4b1d`; #49 and #54 closed. Every heavy job takes its slot through
    the code from then on, never `flock` or `taskset` by hand.
  - read-3a (ADR-038: fresh runs, provenance, spread) as `4a2ff9f`, with
    a docs-only `8facc96` after it; #40 closed. Its amendment for the
    review's findings K11 to K14 (ADR-038, approved by the base session
    on 2026-12-11) is on track/read; the first live round (30 runs on
    five unseen dev kits, a cap of USD 25 proposed) waits for the owner.
  - catalog-4a (catalog@4 and open-default@4, drafts; ADR-029, ADR-030)
    as `a9f80b1`, CI green. #34, #35, #36 and #42 stay open: catalog-4a
    is their first part, and catalog-4b, catalog-4c, the freeze (the
    owner's act) and catalog-4d hold the rest (docs/reports/catalog-4a.md,
    "The acceptance points of the issues, by part"). SME-60 to SME-74 are
    on main with it. From this merge the checks of
    a docs-only merge add tests/unit/test_reviewlist.py, which reads this
    list (H5 of catalog-4a's review).
- Approved for the owner on 2026-12-11: the narrowing of ADR-044,
  decision 7 (real-4: no option `leading_zero`); the amendment of
  ADR-039 by read-1e (a round leaves out the runs `runs.no_score` gives
  no score); the amendment of ADR-038 for K11 to K14. read-2a's kept dry
  run was made again by gen-docs (gen-3b) on 2026-12-11 for USD 0.738,
  the first of the two remakes of this wave.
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


## repo-1 (track repo): issues #58, #55, #56

Handover of the work package repo-1 (branch `track/repo`, from `main`
`ba9e1bb`; ADR-035 and ADR-036). Evidence: docs/reports/repo-1.md and the
gate logs it names. Review: docs/reports/repo-1.review.md. The public
texts (CONTRIBUTING.md, SECURITY.md, CODE_OF_CONDUCT.md, the issue forms,
the pull request template, CODEOWNERS, CITATION.cff) and the candidate
table of third_party/SOURCES.md were approved on 2026-12-07 by the
owner's standing answer, through the base session (ADR-035).

Passed:

- Gates on clean clones of `043b22c`, the merge of main with read-2c:
  repo-1 PASS (12 checks, every plant seen) and base-0 PASS
  (docs/reports/repo-1.merged.gate.log, repo-1.merged.base-0.gate.log);
  repo-1 also passed on `e300810` (docs/reports/repo-1.gate.log). CI on
  `043b22c` green (run 48061428170). Review signed (passes 2 to 4).
  The merge of read-2b after it had no conflict in src/ or tests/; make
  test and make lint passed on it (docs/reports/repo-1.md). This track's
  lessons are 110 to 115.
- Merged to main as `e0ff2ab` (2026-12-08); CI on main green (run
  48173050390: 2200 passed, pushcheck 0 findings; `reader` 48173050405).
- Lesson numbers (#58): `tests/unit/test_lessons.py` holds
  docs/lessons.md to 1, 2, 3, ... on every commit; `python -m
  specfirst.lessons --against origin/main` compares what a branch added
  with main, and is the last step of CI's job `checks` (a pull request
  fails, a track branch gets a warning, main is not compared). The file
  has a fifth column, "Split", optional.
- `ci_fetchable` (#55): required for every source of
  third_party/sources.yaml; `specfirst fetch --ci`, or `CI=true`, skips a
  source that has `false` and names it.
- The engine manifest (#56): env/engines.json, written by `specfirst
  engines manifest --write`; `specfirst engines fetch [--verify]`,
  `assets`, `pin KIT`. CHANGELOG.md and `python -m specfirst.release check
  [TAG]`. .github/workflows/release.yml runs on a tag `v*` only.

What every session needs to know:

- After a change of a lock file in env/ or of
  standard/methods/registry.json: `specfirst engines manifest --write` and
  commit env/engines.json. No unit test fails when it is stale; the gate
  repo-1 and the release check do.
- A new decision record gets its line in CHANGELOG.md under
  "Unreleased", "Decision records" (`python -m specfirst.release adrs`
  prints the lines). No unit test fails without it; the gate repo-1 and
  the release check do.
- A lesson is a new row at the end of docs/lessons.md. After merging
  main, renumber the rows you added to follow main's last; CI warns on a
  track branch until then. Two branches that each append a row conflict
  in git first: keep both rows, main's first, and renumber yours. Never
  renumber a row of main (the check fails on it).
- A manifest of sources written by a test needs `ci_fetchable`
  (tests/toy_kit.py has it).

Open, the owner's own acts (ADR-035 and ADR-036, "The owner's acts"; none
is done):

- Private vulnerability reporting: off until the owner switches it on;
  SECURITY.md, the forms' contact link and CODE_OF_CONDUCT.md point at it.
- A ruleset for `main`: CODEOWNERS has no effect without one, and a
  ruleset that requires a pull request would stop the sessions' direct
  pushes to `main` unless the owner's role may bypass it.
- The first tag (the first run of release.yml), immutable releases,
  Zenodo and the DOI.
- Registering with the NIDA Data Share and with Project Data Sphere
  before either is pinned.
- Three lines for PLAN.md (sections 2.4, 6.1 and 12), proposed at the end
  of ADR-035; not made.

Next:

- `specfirst engines pin` into a kept run's binding, after the harness
  identifiers of issue #46 (ADR-036, decision 7). No kit is pinned yet.
- A kit on a candidate source: first a pin, with its row under "Pinned
  sources" (ADR-035, decision 6). No candidate is pinned.
- The pull request path of the CI step (`--head`) has run in the unit
  tests only: the repository has had no pull request.

## site

Issue #48 (2026-12-08), work package site-1, branch `track/site`.
Decisions: docs/decisions/ADR-040.md. Evidence: docs/reports/site-1.md and
site-1.gate.log. Review: docs/reports/site-1.review.md.
Status: the clean-clone gate site-1 PASS on `1465315` (2026-12-08;
8 checks, every plant found; the merge of main `84981e7` included).
The merge to main, its CI and the first run of pages.yml: under
"After the merge" below.

- `specfirst progress --out DIR [--rev REV] [--api DIR] [--built-at TIME]`
  writes index.html and progress.json from committed files and git only
  (`specfirst.progress`, template `viewer/progress.html`). progress.json
  holds no build time; `--built-at` is the workflow's clock, shown on the
  page only.
- The round records (`specfirst/round@0`, ADR-039) are read by
  `specfirst.roundfiles` only. The score of a round is the twin's gold
  cells of arm R on docs. Test takes test or sealed. Pairing is
  `units.pairing` itself. The fixtures are copies of the valid examples of
  round.examples.json (tests/unit/progress_fixtures/rounds/). Once rounds
  is on main, they may read that file instead.
- The content check is `specfirst.score.rounds.content_problems` when it is
  on the commit, always with `roundfiles.kit_id_problems` beside it. The
  round session's check of a committed record passes a kit ID used as a
  freeze tag (report, "The round session's check"; lesson 117). Until
  rounds is on main, only the kit-ID check runs, and the page names which
  check ran.
- "Confirmed" counts the defaults of the newest house version that marks
  provisional defaults (`defaults_schema: house-defaults.v1`, ADR-029). It
  shows "-" until catalog4's open-default@4 is on main.
- `.github/workflows/pages.yml`: the build job always runs, and runs the
  page's script under node (`python -m specfirst.progressgate stale`; the
  gate cannot, WSL has no node). The deploy job runs only when the
  repository variable `PAGES_ENABLED` is `true` on main.
- For the owner, in order (settings, rule 6):
  1. Settings, Pages, Source "GitHub Actions".
  2. The repository variable `PAGES_ENABLED` = `true`.
  3. Run the workflow "pages" once on main.
  ADR-040, "For the owner".
- The gate `site-1`: `specfirst gate site-1`; the gate of record is
  `scripts/clean_clone_gate.sh site-1`.

After the merge:

- Merged to main in `fd9886f` (2026-12-09 UTC), by `git commit-tree` from
  the tree of the tip `7baa9bd`, right after `git merge-base --is-ancestor
  origin/main` held (lesson 72); 0 lines of diff against the tip. main and
  `track/site` pushed.
- Runs on `fd9886f`, all success: ci (48194005376), reader (48194005659),
  pages (48194005419).
- pages on main: the build job is green. The API step, with the
  read-only GITHUB_TOKEN of the build job, got its answers ("API
  available"). The page has 9 rows, all "not scored". Node ran the
  page's script: Fresh at 0, 25 and 26 h, Stale at 26 h 1 s, 27 h and
  30 d, 0 problems, and its plant found. The push scan of the page: 2
  files, 0 findings. The deploy job was skipped: `PAGES_ENABLED` is not
  set. Nothing is published until the owner's three steps above.

Next:

- Once rounds is on main, its content check runs on the round files of
  the commit by itself, and progress.json names it. The note for the
  round session (a kit ID as a freeze tag passes its check; a `root`
  parameter for the exported commit) is with the coordinating session.
- CHANGELOG.md does not list ADR-043 (phmpt-assess, from main), so
  `python -m specfirst.release check` fails on main. ADR-040 is listed.

### site-2: the page as a dashboard

Asked by the owner through the coordinating session (2026-12-09), on
`track/site`. Decisions: ADR-040, "Amendment of site-2". Evidence:
docs/reports/site-2.md and site-2.gate.log. Review:
docs/reports/site-2.review.md (five passes; pass 5 signed `e262c73`).
Status: the clean-clone gate site-2 PASS on `e262c73` (2026-12-09; 11
checks, every plant found); main's amendment of ADR-034 merged after it
(`fa42f5a`), with `make test` and `make lint` on the merge commit. The
follow-ups: read-1e's `kit_sets` on the plant `with_kit_id` of
`progressgate` for whichever of site and rounds merges second; P4-3, the
round reader's paths through read-1d's `shown_path`.

- The page: a header with the commit linked and the freshness pill; seven
  summary tiles; "Overall", the outputs of the newest round of each row by
  class (strict, lenient, produced, not produced), one bar per column;
  the table, a card per row under 43.75rem; lettered notes; "How to read
  this page"; light and dark themes from the tokens of `:root`. On a
  phone the tiles stand three to a row and the notes, "The standard" and
  "How this page was built" fold (`progress._fold`, classes `fold` and
  `wide`).
- progress.json format 2: each score holds `outputs` (strict, lenient,
  produced, gold of the scored line, `build.twin.outputs`). A scored line
  whose outputs are missing or not nested stops the build.
- The script labels freshness and filters rows; `progress.SCRIPT_SHA256`
  pins it. pages.yml is unchanged: `progressgate stale` reads the pill's
  class list.
- The gate `site-2`: the checks of site-1, then "no-JS reading", "card
  layout" and "contrast" (`specfirst.progressgate` nojs, cards, contrast),
  each on the checkout's page and on a page with scored rounds
  (`progressgate.scored_repository`). `python -m specfirst.progressgate
  demo OUT [BUILT_AT]` builds that page, for screenshots.
- Contrast pairs live in `progressgate.PAIRS`: a new pairing of tokens in
  the stylesheet needs a line there.
