# exam-2 review (rule R7)

Reviewer: an independent agent with a fresh context, which wrote none of the
work package. Date: 2026-12-09. Commits reviewed on branch `track/exam` at
`0f15048`: `433fb1d` (the work) and `9ba14f3` (the gate's planted round
takes a cap of USD 10, lesson 133). `0754d00` and `0f15048` merge
origin/main; what they bring is not reviewed, but where it meets the part's
files. The two commits change 28 files.

Every test and script ran under WSL from an export of `0f15048` (`git
archive`) in /tmp/review2-export, outside every checkout. Each script
sourced `scripts/env.sh` of the worktree, then put the export first on
PYTHONPATH and in SPECFIRST_ROOT (`specfirst.__file__` and `repo_root()`
were checked to be the export's). The export was made a repository of its
own (`git init`, `git add -A`, no commit) so that
`asciicheck.maintained_files` can list it. Plants, throwaway keys, made-up
seeds and kits were made in copies of the export, never in the worktree.
Nothing was committed, pushed or posted; no model was called; nothing was
spent.

## Files read, SHA-256 at 0f15048

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    193285aefc32e02cc81fbca3cb2560d621dcb4264cc7e0c08ac1edae2837605e  PLAN.md (6.7, 11.2)
    fda178b07f8897de563c7576e5c2f60dda944f5c976ca61cca6d7d4745b46ae7  docs/decisions/ADR-041.md
    1448f1dd396f59daf45b5ea4ad8c76344ed917065b62a2b1f9cd9b1e774f8ef1  docs/exam.md
    842535f810f90d5add6557f322bccbef082bf12b3035c9198b019e4addc4d186  docs/reports/exam-2.md
    280014b42941627bc69a3a30c1ce3c56696966a1c8f63e77c11ad06242b79d18  src/specfirst/exam/seeds.py
    9b6f3b8ea31db346a586a9fbb5571449fdbc2397af436a09725fa3717ff7828c  src/specfirst/exam/job.py
    af26e98113b8e2ad33221615f6b1e3f545108b4e659ffbc0a02a25a87854076d  src/specfirst/exam/command.py
    639b8e6d2bfe7c1cfb19c10f07fcfea2ffaf573d8c2c6ae8a3f02f84ee66119e  src/specfirst/exam/workflow.py
    d0f93be93cedb7d831aa5b7338866f5c82a18c1ab42838356761970d9a069895  src/specfirst/exam/sealgate.py
    d0611baad2f4b3f7930427e8ee3fc1c4380b53a2096b5d19b6d108e73877aff2  src/specfirst/cli.py (exam)
    5e2259c78d30a69d9298bef3045b57b12264cf6125a2f9d2489d81072bb81cef  src/specfirst/gates.py (exam-2)
    dce1871e188a52942517e34047751e13d4b951fd16b81effd272732cd9dd70dc  src/specfirst/gen/command.py
    33a6147df09a1e24afd23e9422afb310b34366f11964bf5e6c2bc3c5fce52cbf  src/specfirst/kit.py (seeds)
    aeed6583d4264673608ac65eb9598a3442d403935088f527f8365900067df8eb  src/specfirst/score/rounds.py
    a900a13fd5828018bf61fd3c25290c4d86422f181fbce57e87174ad58338e6b1  src/specfirst/score/roundcheck.py
    9c2183017a2c033def03c92bae2f69afe1947fac318c0c85eabdba8aa0153829  src/specfirst/gen/kits.py (parts)
    0b8aaae4de01a9b4375292b717c31a58d13ddf68c7c0b9998414aec613a14630  src/specfirst/gen/decisions.py (sample)
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py (parts)
    cf6cecaaa1dbea3a92ee4c306c50ce3583f39f80f5ae5671adaa3b900c7bcf09  src/specfirst/harness/workflow.py (constants)
    ce69a11daa14f6b5767138939ffcb6da5c9853f83d1491606fef7ec09c83a401  src/specfirst/asciicheck.py
    ab2c173a8f535cb3a39acb709eb8b8f7742da337e2dadef7a18d094809e0a372  .github/workflows/exam.yml
    3674f329a51d0ac46e5736b0dcda445e6d606110ea92b1d5428b07a7e5c05374  kits/seeds/README.md
    00853c6b846eaf03a76632cc7528762e10ffa222f622fc4c050772ed8c77472a  kits/seeds/seeds.yaml
    8ab2605d125974f87e60f6fb9415b8e457814882ac0e62853a2a2a38718a2256  env/requirements.in
    e1c6d24d633d2b64d95cc0afce72db8539f4dcf1c78bbe27277ea854c07703ac  env/requirements.lock
    c3fcd92c4b27945fe67a7424e9d2e1076457f9c82a55fb8ad279c6a324e4df37  env/engines.json
    079520f579e24171e4d14c64c163c585dc4e81a576809a624586d0d8a01614f1  tests/unit/test_seeds.py
    124b4b9874045d38adf0194461f9a2307a1ba55ac4eab135a67c0553902f8cf3  tests/unit/test_exam_job.py
    f3f602e0ba64cd321d6f9ab76773a40b04e9d04bd3d10123985bd2331b9d1e50  tests/unit/test_exam_workflow.py
    4e47887e5701bc0ac713fccd27c269e4a8e9c9213a0a746696ec238d5ee3b357  tests/unit/test_rounds.py (new test)
    996ab035abc08880dcb4e17f32de6d30dd75f49973a6c3966333d5e8eb489792  docs/rounds/README.md
    fe158ef417accb9b1fcab0cabfbf8b073130b78a7daf751d678a3ef795d4d0af  docs/state/gen.md (exam)
    8c83e0f2ebaa229e465445bb711060b803f51e65e428eab001e346914344de0a  CHANGELOG.md
    c1117a2c1c8127bdc7787b3eea56c48a9c2492fad60ecaa1dff20127b89735a2  docs/lessons.md (row 133)

Also read: issue #57 (`gh issue view 57`, read only); ADR-039 at the
freeze tag's form (line 162); the N5 of docs/reports/read-1d.review.md and
docs/state/read.md (where "equal or disjoint kit sets" comes from);
`.github/workflows/reader.yml`; the head of `specfirst.harness.api` (the
API reader has no tools); docs/reports/exam-1.review.md (the layout). No
folder named reference, no seed file of the owner, no model API.

## What was run

All under WSL, as root, from the export or a copy of it.

1. Light, outside any lock (scratch script light.sh):

       $ ruff check .
       All checks passed!
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_seeds.py \
           tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
       95 passed in 2.45s
       $ python -m specfirst exam check
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: ok                                              (exit 0)
       $ python -m specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of
       the environment exam, every action pinned, counts only  (exit 0)

2. The not-run path: the four scripts of exam.yml as the runner runs them
   (`bash -o pipefail`, `2>&1 | tee -a $RUNNER_TEMP/exam.log`,
   GITHUB_ACTIONS=true, no key, the committed empty index):

       ::notice title=exam::not run: kits/seeds/seeds.yaml names no recipient or no seed yet (docs/exam.md, steps 4 and 5)
       exam: not run: kits/seeds/seeds.yaml names no recipient or no seed yet (docs/exam.md, steps 4 and 5)
       ::notice title=exam::not run: the secret SPECFIRST_SEED_KEY of the environment exam is not set (docs/exam.md, steps 1 to 3)
       exam: not run: the secret SPECFIRST_SEED_KEY of the environment exam is not set (docs/exam.md, steps 1 to 3)
          kits: exit 0
       exam: round: no kits, not run
          round: exit 0
       exam: record: no kits, not run
          record: exit 0
       exam: log: 6 lines, 0 problems
       exam: ok
          log: exit 0
          left in RUNNER_TEMP: ./exam.log ./kits ./work ./work/record.out

3. The reviewer's probes, a test file outside every checkout
   (test_review2_probes.py). Each asserts what the code does; all 6
   passed, so each gap is real:

       g1  a seed of the index inside a line (SEED = "<seed>", --seed <seed>):
           seeds.problems finds nothing; the same seed alone on a line is found
       g2  the set seed T of a seen kit (row: SHA-256 of "T\n/kit-6") as a line
           of a file: nothing found
       g3  a seed committed, then removed in the next commit (git log -p
           holds it): seeds.problems of the checkout finds nothing
       g4  one seed file encrypted as dev-1 (dev, kits 5 6 7 15 16) and as
           sealed-1 (sealed, kits 1 2 3 4 5, freeze f-1): both accepted,
           seeds.problems is empty, job.refusals of sealed-1 is empty; its kit
           seeds are those of kits 1 to 5 of the dev seed's set (four train)
       g5  workflow.problems is empty for each of: the checkout given `ref:
           refs/pull/1/head`; given `repository: someone/fork`;
           `continue-on-error: true` on the log step; on the record step;
           `container:` on the job; the records' folder written as
           "${RUNNER_TEMP}/rounds" by the step "The seeds and this workflow"
       g6  the freeze tags catalog@4, Catalog-4 and 4-freeze: `encrypt` and
           `seeds.problems` accept each, job.TAG matches each, and
           rounds.content_problems refuses each ("conditions/freeze (value):
           refused, a string outside the closed lists"); catalog-4-freeze
           passes both

4. Plants (R5), one at a time in a fresh copy of the export, then
   `pytest tests/unit/test_seeds.py tests/unit/test_exam_job.py`:

       no-line-candidates  seeds.py: `for line in []:`
                           1 failed: test_each_plant_is_found[one line]
       no-sealed-records   job.py: `records = []`
                           1 failed: test_a_second_sealed_exam_of_a_freeze_is_refused
       no-content-check    job.py, content_kind: `found = None`
                           2 failed: test_a_line_with_a_secret_is_withheld_and_fails,
                                     test_the_log_check_finds_each_planted_line
       direct-print        job.py, write_kits: print(f"wrote kit {manifest['id']}")
                           65 passed (not found: F6)

5. Acceptance 1 on a checkout that has a seed: in a copy, a throwaway key,
   `exam recipient`, `exam encrypt dev-p --split dev --kits "5 6 7 15 16"`,
   `git add -A`; `test_no_plaintext_seed_and_no_private_key_is_in_git`:
   `1 passed`. With the seed as a line of docs/plant-notes.md: `1 failed`
   (`docs/plant-notes.md: holds a seed in plaintext`), `exam check` exit 1.
   With the line `SEED = "<the seed>"` instead: `seeds: ok`, exit 0 (F5).

6. The job's CLI in a process of its own, as the workflow runs it, with the
   unit test's writer of manifests for the kit generator (fake_driver.py),
   a throwaway key and a dev seed of a copy; kit IDs replaced by the
   reviewer in the listing:

       [committed]     unit tests of the job: 22 passed
                       | exam: seed dev-f (dev), 5 kits, round 1
                       | exam: 5 kits written (dev)
                       | exam: ok
                       exam log: exam: log: 3 lines, 0 problems / exam: ok
       [direct-print]  unit tests of the job: 22 passed
                       | exam: seed dev-f (dev), 5 kits, round 1
                       | wrote kit <a kit ID>
                       | exam: 5 kits written (dev)
                       | exam: ok
                       exam log: exam: log: 4 lines, 1 problems
                                 exam: log: line 2 holds a kit ID / exam: FAILED

7. Heavy, slot 2 (queued 12:49, slot taken 14:53:22, left 14:55:34
   UTC): the workflow's steps as the runner runs them (e2e.sh), a process
   each, `2>&1 | tee -a "$RUNNER_TEMP/exam.log"` under `bash -o pipefail`
   and GITHUB_ACTIONS=true, in a copy of the export with a commit, a
   throwaway key (`exam keygen`, `exam recipient`) and a made-up sealed
   seed (`exam encrypt sealed-r --split sealed --kits "1 2 3 4 5"
   --freeze review-freeze-1`). The round step is the reviewer's driver
   (round_driver.py): `job.run_round` with `print`, behind the gate's
   planted API (`sealgate._replies`), since `exam round` would call the
   API; the planted answers are built with fds 1 and 2 on /dev/null.

       exam check: seeds: 1 encrypted (dev 0, test 0, sealed 1); a recipient / seeds: ok
       step kits exit 0, step round exit 0, step record exit 0
       step log: exam: log: 12 lines, 0 problems / exam: ok
       exam.log (the mask command's text elided by the reviewer):
         ::add-mask::<a line of the seed>
         exam: seed sealed-r (sealed), 5 kits, round 1
         exam: sealed for the freeze review-freeze-1
         exam: 5 kits written (sealed)
         exam: ok
         exam: round: 5 runs, 5 scored, 0 failed, 0 not started; USD 0.00 of a cap of USD 10.00
         exam: ok
         exam: record: mod-ae-emergence, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
         (the same for mod-populations, mod-treatment, tfl-ae-summary)
         exam: ok
       the reviewer's scan of exam.log: 12 lines, 1 mask command; lines that
         hold a kit ID 0, a study ID 0, a kit.yaml SHA-256 0, a seed_sha256 0,
         a kit's seed 0, the seed 0 (outside the mask command); of no form 0
       what the upload would take: rounds/<unit>/round-001.json, 4 files
       a record (mod-ae-emergence): conditions.split sealed, freeze
         review-freeze-1, kits.count 0, lines [], left_out set_unknown 5,
         kits_without_run 5, cost.calls.live 5, no clock
       records committed into the copy; `round check`: 0 problems
       a second sealed exam of the freeze, round 2:
         exam: refused: a sealed round of the freeze review-freeze-1 exists (4 records)
         exam: FAILED                  exit 1; the kit folder not made
       the same, round 1:
         exam: refused: round 1 is recorded already (4 units)
         exam: refused: a sealed round of the freeze review-freeze-1 exists (4 records)

   So the job's real output is counts only today, and acceptance (b)
   holds on the CLI. The mask command, with the seed, is in exam.log on
   disk (F8). The committed sealed records of 0 lines pass `round check`
   and close the freeze (F2).

8. Heavy, slot 3 (queued 12:56, slot taken 13:49:59, left 13:54:14 UTC):
   the gate's check functions called in turn by a driver
   (sealgate_driver.py, not `specfirst gate`). As committed, on the
   export: seeds_check, not_run_check, refusals_check, workflow_check and
   done each PASS, every line the same as the report's (report lines
   54-95 and 133-143; the report shortens long problem lines; times
   differ: seeds_check 0.4 s here, 33.9 s there). Then job_check on a copy
   with the plant direct-print (kit IDs replaced by the reviewer):

       == job_check
       wrote kit <a kit ID>
         exam kits: 5 sealed kits written: passes
         exam round: the reader through a planted API, counts only: passes
         exam record: 0 round records, written once: FAILS: exam: ok; exam: FAILED (RoundError)
         ...
         the job's log passes #47's content check (acceptance): passes
         planted, a kit ID as a seed's name: refused (exam: log: line 9 holds a kit ID)
         ... (the ten plants of the log, each refused)
       wrote kit <a kit ID>
         planted, a second sealed exam of the freeze (acceptance): NOT REFUSED:
       -- FAIL job_check (245.9 s)

   The acceptance line passes while a kit ID went to the process's
   output (F6). The record step's RoundError is the copy's, not the
   code's: the copy had no commit (`git init`, `git add` only), so
   `gates.head` gave "unknown" for the record's commit and the strict
   content check refused it; with no record, the second exam was not
   refused. Run 7 has a copy with a commit.

9. Scans of the 28 files of the two commits at 0f15048: no byte outside
   ASCII, no CR, each ends with LF, no home folder; the two "e-mail" hits
   are `catalog@1.yaml` and `catalog@4.yaml`. CLAUDE.md has 59 lines.
   pyrage 1.4.0 in env/requirements.lock with five hashes; env/engines.json
   names the lock's new SHA-256 (e1c6d24d...) and supersedes the old one.

Not run: `specfirst gate exam-2` and scripts/clean_clone_gate.sh (the brief
forbids them), the whole light suite, tests/unit/test_rounds.py (about 30
minutes; its new test was read, and the report shows it planted first).

## Answers to the questions of the brief

1. **The acceptance points.**
   (a) No plaintext seed in git: holds for a seed of the index or the
   kit seed of a seen kit written as a whole file or as one line of a
   maintained file of the tree; shown on a planted seed (run 5) and by
   the plant of the check (run 4). It does not hold for a seed inside a
   longer line, for the set seed of a seen kit, or for history (F5). At
   0f15048 the index and the seen list are empty, so the committed test
   checks private keys only until the owner's step 5 (N8).
   (b) A second sealed run is refused: yes, once the first run's records
   are committed (job.py:236-244, the stated limit); the unit test fails
   on the plant no-sealed-records (run 4); on the CLI it holds (run 7).
   A freeze tag that `encrypt` takes may never give a record (F1), and a
   sealed exam run now gives records that score nothing but still close
   the freeze (F2).
   (c) The job's log passes #47's content check: the checks
   (`say_checked`, `log_problems`) find each planted line (the author's
   plants; run 4, no-content-check). But the tests and the gate hold the
   list of lines the printer got, not the job's output: a line printed
   past the printer passes every unit test (run 4, run 6) and is found
   only by the workflow's own log step, after it is in the public log
   (F6). "The whole log" is also wider than exam.log (F6). R5 holds for
   (a) and (b); for (c) only for lines that go through the printer.

2. **What can reach the log, the artifact or git.** The printer
   (`say_checked`, job.py:166-178) lets out only lines of LINE_FORMS with
   no block-list item; in `round` and `record` also #47's check. Two
   paths bypass it on purpose: the notices (fixed text, job.py:306-307)
   and the mask commands (job.py:321-322), which the runner takes and
   never shows, but which `tee` writes into $RUNNER_TEMP/exam.log, so the
   seed is written to the runner's disk (F8). Exceptions print their class
   only, inside the `try` blocks; `content_of` and `_kit_secrets` run
   before the `try` of `run_round` and `record_round`, and `exam log`
   catches SealError only, so an error there prints a traceback (N3).
   Harness and scorer output is redirected at the level of Python only
   (contextlib, job.py:396, 444); a library or subprocess writing to fd 1
   or 2 would reach the log. None did on five real sealed kits (run 7:
   12 lines, all of LINE_FORMS, nothing of the kits). The artifact is
   the folder $RUNNER_TEMP/rounds alone, written by `exam record` after
   `rounds.write`'s check and `rounds.content_problems`, a record that
   fails removed (job.py:449-472). Git gets what the owner commits from
   the artifact. The API reader has no tools, so it cannot read the
   runner's disk.

3. **The workflow.** Trigger `workflow_dispatch` only; `if` is a dispatch
   on refs/heads/main; environment `exam` (its reviewer and branch rule
   are the owner's settings, step 1); `contents: read`; concurrency
   `exam`, never cancelled; checkout and upload pinned by SHA (the same
   pins as ci.yml and reader.yml), checkout without credentials; inputs
   reach scripts through `env` only; SPECFIRST_SEED_KEY in the kits and
   log steps, ANTHROPIC_API_KEY in the round step, none in the record
   step; `shell: bash` (pipefail); one upload, last, no `if`, of
   $RUNNER_TEMP/rounds. Safe as committed. Its check misses weakenings
   that would matter (probe g5, F7): a checkout of another ref or
   repository (code the review never saw runs with the seed key; the
   issue's own "candidate commit" invites it), `continue-on-error` on the
   log step (the upload then runs after a failed log check), a
   `container`, and the records' folder named with braces.

4. **Refusals.** A train kit of a dev or test seed, a seen kit (any
   unit), fewer than five kits, a recorded round number, a sealed seed
   without a tag or under another tag, a tag with a dev or test seed, a
   second sealed exam of a recorded freeze: each refused, each before any
   kit is written (job.py:327-335 come before the loop at 336; the unit
   tests assert that the kit folder does not exist; on the CLI, run 7).
   Bypasses: a sealed entry with the SHA-256 of a dev or test entry runs
   that set's train kits (F4); the second sealed exam is refused only
   after the commit of the first one's records (stated). The issue's "a
   kit named in a train round record" is replaced by the split plan,
   with the reason (ADR-041 decision 14): accepted.

5. **N5.** Within the job, yes for the rounds it records: one seed's
   rounds have the seed's kits, written once; a recorded round has every
   kit, because the round step fails on any failed or unstarted run
   (job.py:408) and the record step then does not run. Two seeds give
   other kits only when their texts differ: one seed under a dev and a
   sealed name breaks it across splits (F4; N5 itself is per split, so
   per line it still holds). Outside the job: `read_seed`
   (gen/command.py) opens kits/seeds/<name>.age for every command that
   takes `--seed-file` where SPECFIRST_SEED_KEY is set, so whoever holds
   the key can write the kits and record rounds on any subset of them;
   "a seed of kits/seeds/ is the exam's alone" is a rule for the owner,
   not a check (N1), and the key file of the guide is readable by every
   session on the machine (F3).

6. **Not run.** Correct and honest (run 2, the gate's not_run_check in
   the report): no recipient or seed and no secret each give a notice and
   a line, no kit, exit 0; `round` and `record` say "no kits, not run";
   the log step passes; the upload finds no file. A wrong key or unknown
   seed fails (unit tests).

7. **The owner's steps.** In order and each doable from the GitHub web
   UI (1, 3, 6, the artifact of 7) and one machine (2, 4, 5, 7), from a
   checkout after `make install`. Gaps: step 6 does not say that until
   ADR-037 decision 13 a record scores nothing, so a sealed exam now
   spends the cap and closes the freeze (F2); steps 2 and 5 leave the key
   and the plaintext seeds where every agent session can read them (F3);
   a freeze tag of the wrong form fails only at the record step (F1);
   nothing says what to do when a kit of a seed cannot be written (N2).
   The limit (set_unknown) is stated in ADR-041 decision 16, the report
   and at the end of docs/exam.md, not where the owner decides to run.

8. **R4, R10, R8.** R4: no clock or unseeded draw in the exam's code;
   the round record has none (rounds.py:13); the `.age` files are random
   by age's design, written once and never compared (N6). R10: run 9.
   R8: the report's not-run lines are those of run 2, word for word; the
   gate's outputs see run 8. The clean-clone section of the report is
   empty (N7).

9. **Other.** See F1, N3, N4, N5, N9.

## Findings

### F1. A freeze tag that the index and the job take is refused by the round record

`seeds.TAG` (seeds.py:64) is `^[A-Za-z0-9][A-Za-z0-9._@-]{0,63}$`; the
round record's form of a freeze tag is `^[a-z][a-z0-9._-]{0,63}$`
(roundcheck.py:64, ADR-039 line 162), and any other string in
`conditions.freeze` is refused (roundcheck.py:394-397). `encrypt`, `exam
check` and `exam kits` take `catalog@4`, `Catalog-4` or `4-freeze`
(probe g6), the job writes the sealed kits and runs the paid round, and
`exam record` then fails in `rounds.write` (`exam: FAILED (RoundError)`):
no record, the cap spent, the sealed kits read, and since the tag is
written once with the seed and a freeze has one sealed seed, that freeze
can never be recorded. `catalog@4` is the form the repository uses for
its own versions. Fix: one regular expression (use `roundcheck.FREEZE` in
`seeds`), and a test that a tag `encrypt` accepts is one
`rounds.content_problems` accepts.

### F2. A sealed exam run now scores nothing and still closes its freeze

Until ADR-037 decision 13, every run of the job is left out as
`set_unknown` and a record has no line (report, gate output: "0 kits, 0
lines, left out 5"). A sealed record of 0 lines still has
`conditions.split` sealed and the freeze, so once committed (step 7) it
refuses every later sealed exam of the freeze (job.py:181-191), and the
freeze has one sealed seed (seeds.py:180-184, 316-320): the one exam of
the freeze is spent with no score, and the cap with it. Run 7 shows it:
four sealed records of 0 kits and 0 lines, `round check` 0 problems once
committed, and the next sealed exam of the freeze refused. docs/exam.md
step 6 (lines 104-114) says nothing of it; the limit is at the end of
the guide (lines 194-198) and in ADR-041 decision 16. The owner follows
the steps in order from a phone. Fix: in step 6 and in point E: run no
sealed exam before ADR-037 decision 13 is on main, and expect a dev or
test exam to spend its cap for counts of runs only; better also in
code: `exam record` fails, and uploads nothing, for a sealed round whose
records score no line.

### F3. The guide leaves the key and the plaintext seeds where every session can read them

Step 2 writes the private key to `~/specfirst-exam.key` "in WSL" and keeps
it there (lines 42-51); step 5 writes each seed, the sealed ones
included, to `~/seeds/*.seed` and never removes them (lines 66-91). "The
owner's own machine, in WSL" is, for this repository, the machine the
sessions work on: WSL there runs as root (`whoami`: root, HOME /root, in
this review's own scripts) and every agent session runs its commands
there as root, so both files are readable by any session. Then "a
contributor or an agent never sees a seed, a kit or
gold" (docs/exam.md:11-12, kits/seeds/README.md:18-19) and "Only the
workflow ... opens a seed" (README:15-16) are false: with the key,
`read_seed` opens any seed of kits/seeds/ (N1). Fix: say that the key
pair is made and kept off the machine the agents use (or the key file
removed from it once the secret is set and a copy is kept where the
owner keeps other keys), that each plaintext seed file is removed after
`encrypt` (the index keeps its SHA-256; a sealed seed is never needed
again in plaintext), and state in "The limit" that a key or seed file on
the agents' machine is theirs too.

### F4. One seed may be a dev or test seed and a sealed seed of the index

`_index_problems` refuses the same SHA-256 only with the same split
(seeds.py:173-176) and `encrypt` checks the name and the freeze only
(seeds.py:313-320). The same seed file encrypted as dev-1 and as
sealed-1 with kits 1 to 5 passes `encrypt`, `exam check` and the job's
refusals (probe g4). The kit seeds are `<seed>/kit-<n>` whatever the
split, and the split changes a kit only when a held-out design or
combination is drawn (kits.py:136-141, decisions.py:278), so the sealed
exam runs, in all likelihood, the set's train kits 1 to 4 and its dev
kit 5. The refusal of train kits is bypassed, and ADR-041 decision 11
("kits of two seeds are other kits", line 333) is false for one seed
under two names. Fix: refuse a sealed entry whose SHA-256 is that of any
other entry, and any entry whose SHA-256 is a sealed entry's, in
`_index_problems`, `encrypt` and the job; a plant each.

### F5. The plaintext check misses a seed inside a line, a seen kit's set seed, and history

`_plaintext_problems` (seeds.py:199-217) hashes each file whole and each
line whole. A seed quoted inside a line (`SEED = "<seed>"`, a command line
`--seed <seed>`), the likeliest way a seed reaches a report or a test, is
not found (probe g1, run 5); ADR-041 decision 12 (line 359) and the guide
name only "other spacing, or encoded" as beyond the check. The set seed
of a seen kit, from which gold of all its kits follows, is not found as a
line either (probe g2): only the whole file "<seed>\n/kit-<n>" matches.
And the check reads the tree: a seed committed and removed later stays in
git (probe g3), while CI tests the tree of the head of a push only;
"A test proves no plaintext seed is in git" (the issue) is met for the
tree. Fix: also hash every run of 32 or more characters of the seed
alphabet in each line (with and without a line end); for each such
candidate also `<candidate>\n/kit-<n>` (n 1 to 50) against the seen
list; and run the same scan on every commit a push sends
(`specfirst pushcheck commits`), or state each limit where decision 12
states its own.

### F6. The log's acceptance is checked on the printer's list, not on the job's output

The unit tests and the gate's `job_check` give `write_kits`,
`run_round` and `record_round` a `list.append` as printer
(sealgate.py:335, 345, 348; test_exam_job.py:63) and hold that list to
the content check (sealgate.py:365-369). In the workflow the log is the
process's stdout and stderr (`2>&1 | tee`, exam.yml:82, 91, 100). A line
printed past the printer (plant direct-print: a kit ID) passes all 65
tests of the two files (run 4) and the job's 22 (run 6); the workflow's
own log step finds it (run 6), but only after the runner has shown it in
the public log. The gate's `job_check` on that plant prints the kit ID
twice and still says "the job's log passes #47's content check
(acceptance): passes" (run 8). The real output is clean today (run 7),
so this is a gap of the check, not a leak. Also, "the job's whole log"
of the issue is checked for exam.log only: the step "The seeds and this
workflow" (`exam check`, `exam workflow`, exam.yml:67-71) and the setup
and upload steps are not in it, and its lines have no form of
LINE_FORMS; ADR-041
puts only "the runner's own lines" outside the check. Fix: in the gate,
run the steps as the workflow runs them (a process each, `2>&1`, under
GITHUB_ACTIONS=true) and hold the captured output with `exam log`, with
a plant that prints past the printer; tee the step "The seeds and this
workflow" into exam.log too (or give its lines forms) and state which
lines (the actions' own) stay outside.

### F7. `specfirst exam workflow` misses weakenings that hand the key to other code

`workflow.problems` holds the checkout's `with` to
`persist-credentials: false` only (workflow.py:133-136); it reads no
`continue-on-error`, `container` or `services`; and it finds the records'
folder by the substring `RUNNER_TEMP/rounds` (workflow.py:66, 150). Each
of these passes it (probe g5): `ref: refs/pull/1/head` or `repository:
someone/fork` on the checkout (code no one reviewed then runs with
SPECFIRST_SEED_KEY, and an expression in `with`, such as the issue's
"candidate commit" input, is allowed); `continue-on-error: true` on the
log step (the upload runs after a failed log check); a `container` image
for the job; `"${RUNNER_TEMP}/rounds"` written by another script. Fix:
hold the checkout's `with` to exactly `{persist-credentials: false}`;
refuse `continue-on-error`, `container` and `services` on the job and its
steps; refuse `rounds` after `RUNNER_TEMP` in any form outside
RECORD_SCRIPT; a plant each in test_exam_workflow.py.

### F8. "A seed is decrypted in memory and never written" is not so in the job

The kits step prints one `::add-mask::<line of the seed>` per line
(job.py:321-322, seeds.py:397-403) to stdout, and the step's script sends
stdout through `tee -a "$RUNNER_TEMP/exam.log"` (exam.yml:82): the seed is
written in plaintext to the runner's disk and stays there for the round
step (which holds the API key), the record step and the upload step; the
log check allows exactly these lines (job.py:540-544). ADR-041 decision 10
(line 318) and seeds.py:17-18 say the seed is never written. The risk is
small (a hosted runner is discarded, the API reader has no tools, the
upload takes rounds/ only), the statement is false. Fix: write the mask
commands to a descriptor that bypasses `tee` (`exec 3>&1` in the script,
the job writing them to fd 3), or correct decision 10, decision 15 and
the docstring.

### N1. "A seed of kits/seeds/ is the exam's alone" is a rule, not a check

`read_seed` opens `kits/seeds/<name>.age` for `gen kit`, `gen kits`, `gen
seen add` and every `--seed-file` where the key is set, and `round
record` takes any kits. With F3 fixed only the owner can do it; when
read-3's ledger (`conditions.kit_sets`, ADR-046) is on main, a round
outside the job could be refused on kits whose `seed_sha256` an index
seed's kits have (the index can name them, as the seen list does). Also
hold each line of an exam record to all of the seed's kits or none, so
that a future left-out kind (`kit_differs`, `not_current`) cannot make a
line a proper subset.

### N2. A kit that cannot be written ends a seed

`genkits.generate` raises on a kit it cannot write, and the job fails
(`FAILED (KitError)`). The seed's kits are written once, so that seed
never runs; for a sealed seed its freeze has no other seed. docs/exam.md
could say: a new name (dev, test), a new freeze tag (sealed).

### N3. Two print paths outside the `try`

`content_of` and `_kit_secrets` run before the `try` of `run_round`
(job.py:380-382) and `record_round` (430-432), and `exam log` catches only
SealError (command.py:101-106): an error there prints a traceback, with
paths and messages, into the log. Move them inside, class name only.

### N4. The help of `specfirst exam` in cli.py leaves out `record`

cli.py (p_exam help): `exam check|keygen|recipient|encrypt|kits|round|
log|workflow`.

### N5. docs/exam.md "What is in the repository" (lines 20-22)

It names, per seed, the split and the SHA-256; the index also holds the
kits and a sealed seed's freeze (decision 11).

### N6. R4 and the `.age` files

An age file is random by design (an ephemeral key per encryption); it is
written once and never compared or rebuilt. Say so in decision 10, as
the gate's docstring says of its key pair.

### N7. The report's clean-clone section is "To be filled in"

docs/reports/exam-2.md:199-201. The merge waits for the gate's PASS on a
clean clone of the final commit.

### N8. The committed acceptance test has no seed to find yet

At 0f15048 kits/seeds/seeds.yaml has no seed and kits/seen.yaml no row,
so `test_no_plaintext_seed_and_no_private_key_is_in_git` looks for
private keys only; run 5 shows it fails on a planted seed once there is
one.

### N9. A sealed exam runs main as it is, not the frozen commit

The job checks out main's head; nothing holds it to the commit of the
freeze tag, and an API run's record does not yet name unit hashes
(ADR-037 decision 13). A sealed record "of freeze X" may score units
changed after X. When decision 13 lands, hold the units of a sealed exam
to those of the tag's commit, or state it.

## Verdict

not signed. Eight findings must change first (F1 to F8); F1 to F3 are
the ones that cost the owner the one sealed exam of a freeze or the
secrecy of the seeds.
