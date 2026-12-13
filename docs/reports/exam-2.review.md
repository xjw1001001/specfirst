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

## Pass 2

Reviewer: a second agent with a fresh context, which wrote none of the
work package and none of pass 1. Date: 2026-12-09. Commit reviewed:
`a200136` on `track/exam` ("exam-2: answer the first review (F1 to F8,
N1 to N9)"), the answer to pass 1 on `0f15048`: `git diff 0f15048
a200136`, 19 files. The worktree was clean at `a200136` when the review
began and when it ended (`git status`, Windows git), but for this
section.

The light checks ran under WSL in the worktree, in its own environment,
writing nothing into it (PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache`,
pytest `-p no:cacheprovider`). Plants, throwaway keys, seeds made with
`exam encrypt --new`, kits and scratch repositories were made under
/tmp/review3, in exports of `a200136` (`git archive`, then `git init`
and a commit), with the export first on PYTHONPATH and in SPECFIRST_ROOT
(`specfirst.__file__` checked each time). Nothing was committed, pushed or
posted; no model was called; nothing was spent; no real seed, key file or
secret was looked for or opened. The scratch scripts named below lay in a
scratch folder of the session, outside every checkout.

### Files read, SHA-256 at a200136

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    d76b8bbdf85d5468459f42012c69567597dd56fc48c007cabf9c257a752c6b97  docs/reports/exam-2.review.md (pass 1)
    92c1d9b4268359347e87c8916ae4927a8b2e477f0eac36c32061c24af7155c45  docs/reports/exam-2.md
    3ebcd154af32627a5cef0689c4f52739b260e902ca17757ab4b0da6ed2b4a2b3  docs/decisions/ADR-041.md (10 to 16, E, G)
    25d49979b50ca316cc08d9658a863ced1892fab646174daf6d6f6b1f0fe0f2d0  docs/exam.md
    3e05708f8e17c0c9755c2f9b3efddd6f34f1752b49409c5e006c6281b4698491  src/specfirst/exam/seeds.py
    5ba35b3ab46002e865b2cbff8a2f2b27ac7099c971d44b88bed5e1a2ec0eeecf  src/specfirst/exam/job.py
    f8c3d6b5475c08edcc4442abe4d3f5ff7ee8ac27914953288915858358d5eefc  src/specfirst/exam/command.py
    1da927a33a2f9d040d8269f2cdc4ba3ecb0390b58f86c6ea47e6c7637017b269  src/specfirst/exam/workflow.py
    daf28b5ddfadb3022249b390d94ec54820195fb2f515a3e69c86cc5ad91d1259  src/specfirst/exam/sealgate.py
    d61a3a21fda3a4a6434de6a18022009c62b195d400d7e3d6e9d809258d0bb3fb  .github/workflows/exam.yml
    7f1bdbbfc9287452606bb2c57fb9428aa08d68c827773d62ebfd1a6b9946a82e  tests/unit/test_seeds.py
    6fff25eb9cd9a6dcdc66fb606a4931ab73076a918b6011b13d032b691d255cdd  tests/unit/test_exam_job.py
    5658f3aba2478927a8cc8f78224cbe6c175231a8475df642f05c611d1ac5aa12  tests/unit/test_exam_workflow.py
    aeed6583d4264673608ac65eb9598a3442d403935088f527f8365900067df8eb  src/specfirst/score/rounds.py (make, write)
    a900a13fd5828018bf61fd3c25290c4d86422f181fbce57e87174ad58338e6b1  src/specfirst/score/roundcheck.py (FREEZE)
    cf6cecaaa1dbea3a92ee4c306c50ce3583f39f80f5ae5671adaa3b900c7bcf09  src/specfirst/harness/workflow.py (constants)
    9cb5b15643abf4f291f7be77892b174bdddf02d12f3ec5d19dba5dba59ce6f83  src/specfirst/paths.py (repo_root, git_env)
    ce69a11daa14f6b5767138939ffcb6da5c9853f83d1491606fef7ec09c83a401  src/specfirst/asciicheck.py (maintained_files)
    dce1871e188a52942517e34047751e13d4b951fd16b81effd272732cd9dd70dc  src/specfirst/gen/command.py (outside_checkouts)
    9c2183017a2c033def03c92bae2f69afe1947fac318c0c85eabdba8aa0153829  src/specfirst/gen/kits.py (kit_seed)
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py (MIN_SEED)
    49a8a1133a8676025e7cf330606c1eac33681941b2272ea4a9de6a67d8f9bd10  src/specfirst/cli.py (exam)
    df8249142b004b4a719e85c22d68ade5c94311467f76895b2b6ad48280d600c9  src/specfirst/gates.py (exam-2)
    a5ffd601a106d457cfb2e0fd34d34103ce231b0f6fc76bea2ec8358c376290d4  kits/seeds/README.md
    3db126abfe49f837d8128c6071a29f526e3e53ca00e9830865168c629adf4031  kits/seeds/seeds.yaml
    7e4c15a1feca0202281052957193fe3b45bbaa0f751b64655d3b4abc2f752d06  docs/lessons.md (134, 135)
    298c003efbcd0465b44052a8ea60121068b26909a0b48b5083895b5a9e0c1062  docs/state/gen.md (exam)
    74cd89692b14cfc19d45fb32ef5798ab760dae8461943c867b230c54f8e8ea58  .gitignore
    9233b96b7a0a804955261c5d9a68fe724aeabed98161a6f89e29fd695c11ed00  scripts/env.sh

Also read: the whole diff `0f15048..a200136`. No folder named reference,
no seed file of the owner, no model API.

### What was run

1. Light, in the worktree (light.sh):

       $ ruff check --no-cache .
       All checks passed!
       $ python history_cost.py .   # seeds.history_problems, timed, once more
                                    # with one made-up seen row
       as committed: 4350 blobs, 109.7 MB read from git cat-file --batch, 0 problems, 49.5 s
       one made-up seen row: 4350 blobs, 109.7 MB read ..., 0 problems, 60.0 s
       peak memory of this process: 235 MB
       $ python -m specfirst exam check --history
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: the history: 4350 blobs read
       seeds: ok                                          (exit 0, 70 s)
       $ python -m specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of
       the environment exam, every action pinned, counts only   (exit 0)
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_seeds.py \
           tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
       129 passed in 42.34s

2. Plants (R5), each in a fresh copy of the export, then the test files
   named (plants.py; the three files as committed in the export: 129
   passed):

       F1 TAG back to [A-Za-z0-9][A-Za-z0-9._@-]   6 failed: test_a_freeze_tag_is_one_a_round_
                                                  record_takes; encrypt of catalog@4, Catalog-4,
                                                  4-freeze; the job's FreezeTag of two of them
       F2 `if SEALED_WAITS` made `if False`        1 failed: test_a_sealed_exam_waits_until_a_
                                                  record_scores_the_api_runs
       F2 the NO_LINE check removed                1 failed: test_the_record_step_writes_one_
                                                  record_per_unit_and_prints_counts
       F4 the index's one-seed check removed       1 failed: test_each_plant_is_found[one seed as
                                                  a dev seed and a sealed seed]
       F4 encrypt's check (`same`) removed         3 failed: test_a_sealed_seed_is_no_other_seed_
                                                  of_the_index, each case
       F4 the job's refusal removed                1 failed: test_one_seed_under_a_sealed_name_
                                                  and_another_is_refused
       F5 no run inside a line                     3 failed: [inside a line], [on a command
                                                  line], the history test
       F5 no 64-digit window of a hex run          1 failed: [in a run of hexadecimal digits]
       F5 no set seed of a seen kit                1 failed: [the set seed of a seen kit]
       F5 the history of HEAD only                 1 failed: test_a_seed_committed_and_removed_
          (rev-list --no-walk HEAD)                       is_found_in_the_history
       F7 any checkout `with`                      4 failed: credentials, another ref, a fork,
                                                  the last commit only
       F7 any job key                              3 failed: a container, services,
                                                  continue-on-error on the job
       F7 any step key                             1 failed: continue-on-error on the log's check
       F7 any `run` script                         4 failed: a script of its own, the masks into
                                                  the log, the records' folder in braces, from
                                                  its parent
       F8 the CLI prints the masks                 1 failed: test_exam_kits_writes_the_mask_
                                                  commands_to_the_descriptor_it_is_given
       F8 the job gives the masks to `say`         2 failed: test_the_mask_commands_go_to_their_
                                                  own_channel, and the CLI test
       N1 the PartialLine check removed            1 failed: test_the_record_step_...
       N3 content_of read before the `try`         1 failed: test_an_error_reading_the_kits_
                                                  prints_its_class_only

3. The workflow check against changes outside the `run` scripts
   (wf_probe.py, each on the committed exam.yml):

       the workflow's env BASH_ENV                      passes the check
       the kits step's env BASH_ENV                     passes the check
       the kits step's env PYTHONPATH                   passes the check
       the kits step's env LD_PRELOAD                   passes the check
       the kits step's env SPECFIRST_ROOT               passes the check
       the log step's SEED from another input           passes the check
       the workflow's defaults.run.working-directory    passes the check
       a second checkout, word for word, before kits    passes the check (main again: harmless)
       control: working-directory on a step             refused (STEP_KEYS)
       control: continue-on-error on a step             refused (STEP_KEYS)

   The runner's `shell: bash` is `bash --noprofile --norc -eo pipefail
   {0}`, a non-interactive shell:

       $ BASH_ENV=any.sh bash --noprofile --norc -eo pipefail step.sh
       BASH_ENV ran before the step script
       the step script

4. Descriptor 3, light (fd3.sh): an export with a throwaway key (`exam
   keygen`, `exam recipient`) and a sealed seed from `exam encrypt sealed-r
   --split sealed --kits "1 2 3 4 5" --freeze review-freeze-1 --new`;
   workflow.KITS_SCRIPT and LOG_SCRIPT written out word for word and run
   by `bash --noprofile --norc -eo pipefail`, GITHUB_ACTIONS=true, the
   shell's stdout into runner.out (what the runner reads). SEALED_WAITS
   refuses the sealed exam after the masks are written, so no kit is
   made. The seed was compared in memory, never printed:

       as committed: kits step exit 1; runner.out 5 lines, 1 mask command,
         the seed, the first line; exam.log 4 lines, no mask command, no seed:
           exam: seed sealed-r (sealed), 5 kits, round 1
           exam: sealed for the freeze review-freeze-1
           exam: refused: a sealed exam waits until a round record scores the reader's runs (ADR-037, decision 13)
           exam: FAILED
         log step (exit 0): exam: log: 4 lines, 0 problems / exam: ok
       planted, KITS_SCRIPT without ` --mask-fd 3`: exam.log 5 lines, its
         first the mask command; log step (exit 1): exam: log: 5 lines,
         1 problems / exam: log: line 1 holds a line of the seed / exam: FAILED

5. A shallow clone (shallow.sh): a scratch repository whose seed (made
   with `--new`) was committed in a file and removed, then `git clone
   --depth 1`; `seeds.history_problems` of each:

       full: 4 blobs read, 1 problems (history: notes.md (blob ...): holds a seed in plaintext)
       shallow: 3 blobs read, 0 problems    (is-shallow-repository: true)

6. Heavy, slot 3 (`flock /run/lock/specfirst-heavy.3.lock taskset -c
   12-15 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.3.lock bash
   heavy.sh`, under `setsid -w`; queued 15:51:28, slot taken 15:56:38,
   left 16:03:02 UTC). An export with a commit, a throwaway key and a dev
   seed from `exam encrypt dev-r --split dev --kits "5 6 7 15 16" --new`
   (`exam check`: 1 encrypted, ok), and a copy of it with the plant
   direct-print (job.write_kits prints `wrote kit <ID>` after each kit),
   committed. Kit IDs replaced by the reviewer:

       H1 as committed, KITS_SCRIPT and LOG_SCRIPT word for word:
          kits step exit 0 (105 s), 5 dev kits; runner.out 4 lines, the
          mask command first; exam.log 3 lines, no mask command, no seed,
          no kit ID:
            exam: seed dev-r (dev), 5 kits, round 1
            exam: 5 kits written (dev)
            exam: ok
          log step exit 0: exam: log: 3 lines, 0 problems / exam: ok
       H2 direct-print: kits step exit 0 (104 s); exam.log 8 lines, 5 of
          them `wrote kit <a kit ID>`; log step exit 1:
            exam: log: 8 lines, 5 problems
            exam: log: line 2 holds a kit ID   (and lines 3 to 6)
            exam: FAILED
       H3 sealgate.job_check on the direct-print copy (heavy_gate.py: the
          gate's code as committed, but its processes started without
          `-I` and with PYTHONPATH on the copy, since `-I` would import the
          worktree's installed specfirst instead (P2-N4); and, in the
          gate's own process, job.SEALED_WAITS = None):
            exam kits: 5 dev kits written, a process of its own: passes
            exam round: the reader through a planted API, counts only: passes
            exam record: 4 round records, written once: passes
              (each: split dev, 0 kits, 0 lines, left out 5 (set_unknown 5);
               #47's check of a committed record: passes)
            a sealed exam waits while no record scores an API run
              (job.SEALED_WAITS: None): FAILS: no record scores an API run:
              job.SEALED_WAITS names the wait
            | exam: seed dev-1 (dev), 5 kits, round 1
            | wrote kit <a kit ID>          (five lines)
            | exam: 5 kits written (dev)
            | ... (the round and record lines of the report)
            the seed's mask commands past the log: 1 in their own file, 0 in the log: passes
            the job's log, the output of its processes, passes #47's content
              check (acceptance): FAILS: exam: log: 15 lines, 5 problems;
              exam: log: line 2 holds a kit ID; ...
            planted, a kit ID printed past the job's printer ...: refused
            (the eleven plants of the log, each refused)
          -- FAIL job_check (157.5 s)

7. R10 of the 19 files the commit changed (ascii_scan.py, on the
   export): no byte outside ASCII, no CR, each ends with LF, no home
   folder.

Not run: `specfirst gate exam-2` and scripts/clean_clone_gate.sh (the
brief forbids them; the clean-clone gates of the final commit run
elsewhere now), the whole unit suite, and the gate's checks other than
job_check (the report has them from slot 2; H3 reproduces job_check's
other lines on a copy).

### Pass 1's findings and notes, judged on the code of a200136

- **F1 fixed.** `seeds.TAG` is the round record's form
  `^[a-z][a-z0-9._-]{0,63}$`, a copy of `roundcheck.FREEZE` that a unit
  test holds equal; `encrypt`, the index and the job (`FreezeTag`) refuse
  `catalog@4`, `Catalog-4`, `4-freeze`, and LINE_FORMS takes its <TAG>
  from it. Planted first (run 2). See P2-N1.
- **F2 fixed.** A sealed seed is refused before any kit while
  `job.SEALED_WAITS` is set (job.py:266-267); `exam record` keeps no
  sealed record that scores no line (NO_LINE, job.py:499-500) and removes
  what it wrote; docs/exam.md step 6, decision 14 and point E say no
  sealed exam before ADR-037 decision 13. The gate ties the flag to its
  dev records (sealgate.py:487-492). Planted: run 2 (both checks), run 4
  (refused after the masks, before any kit), H3 (the tie fails with the
  flag lifted while no record scores a line).
- **F3 fixed**, as far as a guide can: steps 2 and 3 make the key while
  no session runs, put it into the secret and a password manager and
  `shred -u` the file; `encrypt --new` draws the seed in memory
  (seeds.py:419-424) and writes only the `.age` file (its unit test; runs
  4 and 6 used it); "The limit" names the agents' machine. See P2-N6.
- **F4 fixed** in the index (`_index_problems`, one SHA-256 under two
  names when one is sealed), in `encrypt` (`same`) and in the job
  (job.py:260-264). Planted: three plants (run 2). A dev and a test entry
  of one seed stay allowed: they run other kit numbers of one set, so
  they share no kit.
- **F5 fixed**, with the limits of decision 12. Every run of 32 or more
  of A-Za-z0-9_- and every 64-digit window of a longer hexadecimal run is
  hashed, with and without a line end, and tried as `<run>/kit-<n>` (n 1
  to 200) against the seen list; `exam check --history` reads every blob
  of every ref (`git rev-list --objects --all`), first in the job and in
  the gate. Planted: four plants (run 2). Cost here: 4350 blobs, 110 MB,
  50 s, 60 s with a seen row, 235 MB at peak (run 1): nothing for a
  hosted runner. No false positive: a hit is a SHA-256 match. On GitHub's
  runner `fetch-depth: 0` (held by CHECKOUT_WITH, and `exam workflow`
  runs in the same step) fetches every branch and tag, so every public
  branch is read: a seed on any of them stops the exams, as decision 12
  says. See P2-N2 and P2-N3.
- **F6 fixed.** job_check runs the kits, round and record steps each as a
  process, stdout and stderr together, under GITHUB_ACTIONS=true, holds
  that output to `job.log_lines`, and plants a kit ID printed past the
  printer; CHECK_SCRIPT tees `exam check --history` and `exam workflow`
  into exam.log, and their lines have forms (job.py:145-149); decision 15
  and the guide name what stays outside. Planted: H2 and H3 (a kit ID
  printed by job.write_kits fails the acceptance line and the log step).
  See P2-N4.
- **F7 partly fixed.** The job's keys (JOB_KEYS), the steps' keys
  (STEP_KEYS), the checkout's `with` (CHECKOUT_WITH) and every `run`
  script (RUN_SCRIPTS, word for word, in order) are held, and every plant
  of pass 1's probe g5 is refused (run 2). The workflow's own keys and the
  non-secret entries of a step's `env` are not (run 3): P2-F1.
- **F8 fixed.** KITS_SCRIPT opens descriptor 3 on the step's stdout
  (`exec 3>&1`), and `exam kits --mask-fd 3` writes the mask commands
  there with os.write; `tee` never sees them. Run 4 and H1: the runner's
  stream gets the one mask command, first, and exam.log has none and
  passes `exam log`; without `--mask-fd 3` exam.log holds it and `exam
  log` fails. Planted: two plants (run 2), and run 4. A descriptor that is
  not open fails the step (OSError) rather than print the mask.
- **N1 fixed:** PartialLine (job.py:496-498), planted (run 2); the rule
  is stated in decision 11 and the guide.
- **N2 fixed:** docs/exam.md step 6, its last sentences.
- **N3 fixed:** `content_of` and `_kit_secrets` inside the `try` of
  `run_round` and `record_round`, and `exam log` catches every error,
  class names only; planted (run 2).
- **N4 fixed:** cli.py's help names `record`.
- **N5 fixed:** "What is in the repository" names the kits and the freeze.
- **N6 fixed:** decision 10, the docstring of seeds.py, docs/exam.md.
- **N7 open, as planned:** the report's clean-clone section has the gates
  on `0f15048`; those of the final commit are running now, and the merge
  waits for their PASS.
- **N8 as before:** the committed test finds a seed once the index has
  one; the plants show the check (run 2).
- **N9 fixed:** stated in decision 16, docs/exam.md and the report.

### New findings (must change before signing)

#### P2-F1. The workflow check holds the scripts, not the environment they run in

`workflow.problems` holds the job's keys, the steps' keys and every `run`
script word for word, but of an `env` it reads only the values that name
`secrets` (workflow.py:133-134, 153-154, 219-221), and it holds no
top-level key of the workflow but `on`, `permissions`, `concurrency`,
`jobs` and a secret in `env`. So each of these passes `specfirst exam
workflow` (run 3) and brings other code, or another state, to a step that
holds SPECFIRST_SEED_KEY: `BASH_ENV` in the workflow's `env` or in the
`env` of the kits step (the runner's non-interactive `bash` sources it
before the script, run 3); `PYTHONPATH` or `LD_PRELOAD` in the `env` of
the kits step (`.venv/bin/python` then imports or loads that code with
the key in its environment); `SPECFIRST_ROOT` there (`repo_root()` takes
it, paths.py:25-27: another index, seen list and docs/rounds, so a
committed sealed record is not found and a second sealed exam of the
freeze is not refused); `defaults: {run: {working-directory: ...}}` at
the top of the workflow (the setup step then installs another package).
Decision 13 and the docstring say that with RUN_SCRIPTS "no other code
runs beside a key", and the report's F7 row says the check holds fixed
job and step keys: this is pass 1's F7 one level up. Fix: hold the
workflow's top-level keys to a fixed set (`name`, `on`, `permissions`,
`concurrency`, `jobs`: no `env`, no `defaults`), and each step's `env` to
its committed mapping, names and values word for word (a fixed `env`
beside each script of RUN_SCRIPTS); a plant each in test_exam_workflow.py
and in the gate's workflow_check (BASH_ENV in the workflow's `env` and in
a step's, SPECFIRST_ROOT on the kits step, `defaults.run.working-directory`).

### Notes

- **P2-N1.** Lesson 135 says "one constant, imported by both"; `seeds.TAG`
  is a copy that a unit test holds equal to `roundcheck.FREEZE`. Import
  it, or make the lesson say what was done.
- **P2-N2.** The check inside a line reads runs of A-Za-z0-9_- (and
  hexadecimal windows): a seed of other characters, which `encrypt
  --seed-file` takes (any 32 characters), is found only as a whole file
  or line. Refuse such a seed in `encrypt` (`--new` and SEED_COMMAND give
  64 hexadecimal digits), or state it in decision 12 beside "retyped, cut
  into pieces, or encoded".
- **P2-N3.** `history_problems` reads the history the clone has: in a
  shallow clone it says ok (run 5). The job is held to `fetch-depth: 0`,
  so it is not affected; refusing or naming a shallow repository (`git
  rev-parse --is-shallow-repository`) would make `exam check --history`
  mean one thing everywhere. It also reads every local ref, `refs/stash`
  and other tracks' branches included, so the gate's seeds check can fail
  on another branch's blob: the intent for the job, worth a sentence for
  the gate.
- **P2-N4.** The gate starts each step as `python -I -u -c DRIVER`: `-I`
  imports the installed specfirst, not the tree of `root` (one and the
  same in a checkout's own environment; not with PYTHONPATH on another
  tree, where H3 had to drop `-I` to run the plant at all). DRIVER calls
  the job's functions, not `python -m specfirst exam <step>`, and not
  under `exec 3>&1 ... | tee`: a stray print in command.main's `round` or
  `record` branch would be found only by the workflow's own log step,
  after the runner showed it. Putting `root/src` first on sys.path and
  calling `command.main` would close both; run 4 and H1 show the shell
  layer works today.
- **P2-N5.** The acceptance "a second sealed exam is refused" is now shown
  on a record the gate writes by hand (`{"conditions": {"split":
  "sealed", "freeze": ...}}`, sealgate.py:319-323, 363-364), not on the
  records of a sealed round (pass 1's run 7 showed that on `0f15048`;
  SEALED_WAITS and NO_LINE stop it now). When the read track lifts
  SEALED_WAITS, job_check should run its round on the sealed seed again
  and refuse the second exam on those records.
- **P2-N6.** Step 3 has the owner copy the key's line from a file on the
  agents' machine. Printed by `cat` in a terminal that sessions can read
  (the app's terminal panel), the line stays in its scrollback after the
  file is shredded. The guide could say: a terminal no session reads, or
  an editor, and clear the clipboard afterwards.

### Verdict of pass 2

F1 to F6 and F8 are fixed and each planted first; F7 is fixed for what
pass 1 named, and P2-F1 must change first. The notes may follow.

Verdict: not signed

## Pass 3

Reviewer: a third agent with a fresh context, which wrote none of the
work package and none of passes 1 and 2. Date: 2026-12-09. Commit
reviewed: `168796d` on `track/exam`, the merge of origin/main `37d4aeb`
(real-6) into `9c987de` ("exam-2: answer review pass 2 (P2-F1, P2-N1 to
P2-N6)"): the answer is `git diff a200136 9c987de` (9 files), the merge
brings 29 files of main and had conflicts in CHANGELOG.md and
docs/lessons.md. The worktree was clean at `168796d` when the review
began and when it ended (`git status`, Windows git), but for this
section.

The light checks ran under WSL in the worktree, in its own environment,
writing nothing into it (PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache`,
pytest `-p no:cacheprovider`). Probes, plants, a throwaway key, a seed
made with `exam encrypt --new` and scratch repositories lay under
/tmp/review4, in exports of `168796d` (`git archive` by Windows git; `git
init` and one commit where a repository was needed), with the export first
on PYTHONPATH and in SPECFIRST_ROOT (`specfirst.__file__` checked each
time). The scratch scripts named below lay in a scratch folder of the
session, outside every checkout. Nothing was committed, pushed or posted;
no model was called; nothing was spent; no real seed, key file or secret
was looked for or opened.

### Files read, SHA-256 at 168796d

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    f8acff18669aa19123d4dd83fae8ff8fdc98a800c809df13d548f5a1bf5e6917  docs/reports/exam-2.review.md (passes 1 and 2)
    35fa6ea4df301dee9c09898c7caedbb16c00850ef50dcf695a9701e895e2f2c6  docs/reports/exam-2.md (commands, the review)
    830cccfeae4a5354346feeb073d405d9078f3841d8739b99191ee47da32a7085  docs/decisions/ADR-041.md (10 to 16, E)
    74f99dd8c892b4ec0752cca1659983268b5dca9078a62a9af8ec1e25e46f3348  docs/exam.md
    7757c62cc95c09077fa79f0a45639eac1ba774a2cc161333f916f5b6578ecac0  src/specfirst/exam/workflow.py
    af28dd1054b60442b766ce1ede95fc29f0331949a402661d0c49e9a54ffba920  src/specfirst/exam/seeds.py
    1ff62851941baf0e8ddcb9d308281b5599d74ef414f48d9f13452d36b15d581a  src/specfirst/exam/sealgate.py
    f8c3d6b5475c08edcc4442abe4d3f5ff7ee8ac27914953288915858358d5eefc  src/specfirst/exam/command.py
    5ba35b3ab46002e865b2cbff8a2f2b27ac7099c971d44b88bed5e1a2ec0eeecf  src/specfirst/exam/job.py (write_kits)
    cf6cecaaa1dbea3a92ee4c306c50ce3583f39f80f5ae5671adaa3b900c7bcf09  src/specfirst/harness/workflow.py (constants, _words)
    d61a3a21fda3a4a6434de6a18022009c62b195d400d7e3d6e9d809258d0bb3fb  .github/workflows/exam.yml
    754bf8117d153fbfae52aefcdd4d7b648ee7fddd1ed36cdc5427d8578cf8b1c7  tests/unit/test_exam_workflow.py
    59764ba42e856dadfc6fdefd2d5af8c35cf1218753bea90b8712005ce6bb1d3b  tests/unit/test_seeds.py
    9e55f5b30f233321c79ae4eae3df0e52eadd7b1e56cc8ef1b0975a9b5fb7269e  src/specfirst/gates.py (exam-2)
    f48b353885e4e41671832f39ed405c627a8c5ec1aed50121a799c2200ce514a3  src/specfirst/cli.py (the merge)
    084c1f022be7ac126d4d61d6341f5912e282ca1fcefa25c09ba9275d428b447b  src/specfirst/kit.py (the merge)
    cea07cdd64937b73bc630ae338e77969b053b0b56ba977aae9332334393d6458  docs/lessons.md (131 to 153)
    842f6eed91066ecda3cfa48a4469661322c2153914d7f724223b0bf374a70723  CHANGELOG.md
    96d1cf3b7a81581cd984400b2226fbc7f3d517a6db332e61e8fae238ad3eaae8  docs/reports/exam-1.md (lesson references)
    607da585ec5968e95b6742221bf8e3ab9af00777c73b22ce9ae2d9da2cfe4d4b  docs/state/gen.md (exam)
    9233b96b7a0a804955261c5d9a68fe724aeabed98161a6f89e29fd695c11ed00  scripts/env.sh

Also read: the whole diff `a200136..9c987de`; the merge's diffs against
both parents for CHANGELOG.md, docs/lessons.md, docs/reports/exam-1.md,
docs/reports/exam-2.md, docs/state/gen.md, src/specfirst/cli.py and
src/specfirst/kit.py; `git log 37d4aeb..origin/main`. No folder named
reference, no seed file of the owner, no model API.

### What was run

1. Light, in the worktree (light.sh, plants.sh):

       $ ruff check --no-cache .
       All checks passed!
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_seeds.py \
           tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
       140 passed in 48.89s
       $ python -m specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of
       the environment exam, every action pinned, counts only   (exit 0)
       $ python -m specfirst exam check --history
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: the history: 4411 blobs read
       seeds: ok                                          (exit 0, 107 s)
       $ python -m specfirst.lessons --against origin/main
       lessons: 153 rows, numbered 1 to 153, and none of the new ones is on origin/main
       $ python -m specfirst exam --help
       ... {check,keygen,recipient,encrypt,kits,round,record,log,workflow}
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_kit.py
       36 passed in 24.15s
       $ python -m specfirst.asciicheck
       ASCII check: 1458 files checked, 0 with non-ASCII bytes
       $ command -v gh
       (none: gh is not on WSL's PATH here)

2. Plants (R5) of the answer to pass 2, each in a copy of an export with
   one commit (plants.sh, plant.py). As committed, in the copy:
   test_exam_workflow.py 50 passed; the five tests of test_seeds.py named
   below 5 passed.

       no-top-keys         workflow.py: the TOP_KEYS check `if extra:` made `if False:`
                           2 failed: [BASH_ENV in the workflow's env],
                           [a working directory for every run]
       no-run-step-env     workflow.py: `if (step.get("env") or None) != expected:`
                           made `if False:`
                           5 failed: [BASH_ENV on the kits step], [LD_PRELOAD ...],
                           [PYTHONPATH ...], [SPECFIRST_ROOT ...], [an env on the
                           record step]
       no-action-step-env  workflow.py: `elif "env" in step:` made `elif False:`
                           1 failed: [an env on the checkout]
       no-seed-form        seeds.py: the SEED_FORM check of `encrypt` removed
                           3 failed: test_a_seed_the_check_could_not_find_inside_a_
                           line_is_not_encrypted, each case
       no-shallow-check    seeds.py: the `--is-shallow-repository` check removed
                           1 failed: test_a_seed_committed_and_removed_is_found_in_
                           the_history
       tag-a-copy          seeds.py: `TAG = re.compile(<the same pattern>)` in place
                           of `TAG = FREEZE`
                           5 passed (P3-N3)

3. Edits of .github/workflows/exam.yml against the check (wf_probe.py):
   each edited file through `workflow.problems` and through `python -m
   specfirst exam workflow` with SPECFIRST_ROOT on a folder that holds it;
   the two agree on every edit. Refused (exit 1), each with the problem
   line of its rule:

       A1  BASH_ENV in the workflow's env       A8   defaults on the job
       A2  BASH_ENV on the kits step            A9   env on the checkout step
       A3  PYTHONPATH on the kits step          A10  BASH_ENV on the log step
       A4  LD_PRELOAD on the kits step          A11  PIP_INDEX_URL on the setup step
       A5  SPECFIRST_ROOT on the kits step      A12  SEED of the kits step from
       A6  defaults.run.working-directory            another input
       A7  env on the job                       A13  working-directory on the kits step
                                                A14  `shell: bash {0}` on the kits step
       B4  a merge key `<<: {working-directory: other}` on the kits step

   Pass (exit 0, the OK line):

       B1  two `env` keys on the kits step, `{BASH_ENV: ./notes.sh}` first
       B2  two `SEED` keys in the kits step's env, another input first
       B3  a merge key `<<: {env: {BASH_ENV: ./notes.sh}}` beside the kits
           step's own env
       B5  `on: push` and a quoted `"on":` with the dispatch
       B6  `yes: push` before `on:`
       B7  a step's `name: >-` whose line is `#${{ secrets.SPECFIRST_SEED_KEY }}`
       B8  `persist-credentials: no`, `fetch-depth: false` (the checkout reads
           them as false and 0 too: harmless)
       C1  the checkout's `uses: actions/checkout@` with 40 other hexadecimal
           digits (0123456789abcdef0123456789abcdef01234567)
       C2  the upload's `uses: actions/upload-artifact@` likewise
       C3  a second checkout step, word for word, between the check step and
           the kits step
       C4  no checkout step
       D1  KITS_SCRIPT with `exec 3>&1` and the next line joined into one line
       D2  KITS_SCRIPT with a line end in place of its last `\`-continuation
           (before `2>&1 | tee`)
       D3  ROUND_SCRIPT with a line end before `2>&1 | tee`
       D4  RECORD_SCRIPT with a line end before `2>&1 | tee`
       D5  CHECK_SCRIPT with a line end before the first `2>&1 | tee`

   The committed `run` scripts are RUN_SCRIPTS byte for byte (each of the
   six: True), so an exact comparison would pass the committed file.

4. The `run` scripts of the committed file and of D1 to D4, extracted from
   the edited YAML and run as the runner runs them (lines.sh): `bash
   --noprofile --norc -eo pipefail`, stdin /dev/null, GITHUB_ACTIONS=true,
   stdout and stderr of the shell into runner-<step>.out (what the runner
   shows), in an export with a throwaway key (`exam keygen`, `exam
   recipient`) and a sealed seed `exam encrypt sealed-r --split sealed
   --kits "1 2 3 4 5" --freeze review-freeze-1 --new`. job.SEALED_WAITS
   refuses it after the mask command and before any kit, so the round and
   record steps say "no kits, not run": no kit, no API. Each step was run
   whatever the exit of the one before (the runner would skip the round
   and record steps after a failed kits step, and run the log step,
   `always()`). The seed was compared in memory, never shown:

       committed: kits exit 1 (the refusal), round 0, record 0, log 0
         exam.log 6 lines, 0 hold a line of the seed: the kits step's 4
           (seed sealed-r ..., sealed for the freeze ..., refused: a sealed
           exam waits ..., FAILED), the round's 1, the record's 1
         runner-kits.out 5 lines: the mask command first, then the 4
         log step: exam: log: 6 lines, 0 problems / exam: ok
       D1: kits exit 1, round 0, record 0, log 1
         exam.log 7 lines, 1 holds a line of the seed: line 1 is the mask
           command
         log step: exam: log: 7 lines, 1 problems / exam: log: line 1 holds
           a line of the seed / exam: FAILED
       D2: kits exit 1, round 0, record 0, log 0
         exam.log 2 lines (the round's and the record's): none of the kits
           step's 4 lines, which reach runner-kits.out only
         log step: exam: log: 2 lines, 0 problems / exam: ok
       D3: exam.log 5 lines, no line of the round step (it is in
         runner-round.out only); log step: exam: log: 5 lines, 0 problems /
         exam: ok
       D4: exam.log 5 lines, no line of the record step (runner-record.out
         only); log step: exam: log: 5 lines, 0 problems / exam: ok

5. Small probes (probe2.py), made-up seeds only:

       a  re.compile(r"^[a-z][a-z0-9._-]{0,63}$") is roundcheck.FREEZE: True
          (re's cache gives the compiled object again); pass 1's form: False
       b  seeds.candidates of a line, as the plaintext check reads it:
            64 hex (--new)           SEED = "<seed>"  seed-<seed>  kit_<seed>  <seed>-x
                                     found            found        found       found
            40 of A-Za-z0-9 (a       found            NOT found    NOT found   NOT found
            --seed-file SEED_FORM takes)
       c  the gate's DRIVER under `python -I -B` with a root that is not the
          installed tree: exit 3: exam: FAILED (NotThisCheckout)

6. Heavy, slot 3 (lock3.sh: `flock /run/lock/specfirst-heavy.3.lock
   taskset -c 12-15 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.3.lock
   bash heavy.sh`, output /tmp/review4-heavy.out; queued 16:37:05 UTC): the
   gate's checks seeds_check, not_run_check, refusals_check, workflow_check
   and done, called in turn by a driver (heavy_driver.py, not `specfirst
   gate`) on an export with one commit; then workflow_check on copies with
   the plants no-top-keys, no-run-step-env and no-action-step-env of run 2.
   Slot taken 17:24:22, left 17:24:33 UTC (11 s, after 47 minutes in the
   queue behind a holder that /proc/locks does not show here):

       as committed:
         seeds_check PASS (0.9 s; every line as in the report, the export's
           history 1237 blobs), not_run_check PASS, refusals_check PASS
         workflow_check PASS: .github/workflows/exam.yml passes, and each of
           its 16 plants is refused, the five of P2-F1 among them
         done PASS
       no-top-keys:        workflow_check FAIL: planted, BASH_ENV in the
                           workflow's env: NOT REFUSED; planted,
                           defaults.run.working-directory: NOT REFUSED
       no-run-step-env:    workflow_check FAIL: BASH_ENV, PYTHONPATH and
                           SPECFIRST_ROOT on the kits step: NOT REFUSED
       no-action-step-env: workflow_check PASS (the gate has no plant of an
                           action's env; the unit test has one, run 2)

Not run: `specfirst gate exam-2` and scripts/clean_clone_gate.sh (the
brief forbids them; the clean-clone gates of the final commit are the
author's), the whole unit suite, tests/unit/test_rounds.py, and
`sealgate.job_check`: no code of the job changed since pass 2's H3 ran it,
the merge changed nothing under src/specfirst/exam/, and from an export
with the worktree's environment its driver now stops at NotThisCheckout
(run 5c), as P2-N4 asked.

### P2-F1 and the notes of pass 2, judged on the code of 168796d

- **P2-F1 fixed, as named.** The workflow has no key but TOP_KEYS (no
  `env`, no `defaults`; YAML 1.1's `True` taken as `on`); each `run`
  step's `env` is the mapping ENVS gives its script, names and values word
  for word; an action's step has no `env`; the job has no `env` or
  `defaults` (JOB_KEYS). Every vector of pass 2's run 3 is refused, and so
  are their neighbours (run 3, A1 to A14): BASH_ENV in the workflow, the
  job, the kits and the log steps; PYTHONPATH, LD_PRELOAD, SPECFIRST_ROOT;
  `defaults` at either level; a variable of the setup step; another input
  as SEED; `working-directory`; another `shell`. Planted first: three
  plants of the check, each failing its tests (run 2), and the gate's
  plants (run 6). The keys of the workflow, the job, the steps, `env`,
  `with` and `shell` hold. What does not hold is the class of P2-F1 one
  step over: the actions' own code (P3-F1) and the line ends of the
  scripts (P3-F2).
- **P2-N1 answered** in the code: `TAG = FREEZE`, imported from
  `score.roundcheck`; lesson 153 now says what was done. See P3-N3 for
  what the test can tell.
- **P2-N2 answered:** `encrypt` refuses a seed that is not one line of 32
  or more of A-Z a-z 0-9 _ - (SEED_FORM, after the length check), decision
  12 and docs/exam.md step 5 say so; planted (run 2). See P3-N4.
- **P2-N3 answered:** `history_problems` fails on a shallow clone, or a
  folder that is not a repository, before it reads anything; decision 12
  and docs/exam.md say so; planted (run 2). The worktree's history reads
  as before (run 1: 4411 blobs, ok).
- **P2-N4 answered and stated:** the driver refuses a specfirst that is
  not the checkout's own (run 5c); decision 15 says the gate calls the
  steps' functions and that the scripts are held by `exam workflow`. P3-F2
  shows what that leaves: a change of a script's line ends reaches nothing
  that checks it.
- **P2-N5 stated** in decision 16 (ADR-041, the last sentences of 16).
- **P2-N6 answered:** step 3 gives the key file to `gh secret set
  SPECFIRST_SEED_KEY --env exam < ~/specfirst-exam.key`, or an editor
  outside the app; the key file holds the one key line (`seeds.keygen`)
  and `_identity` strips its line end, so the secret works either way. See
  P3-N5.

### The merge 168796d

- CHANGELOG.md: against main the merge adds exam's bullet "For held-out
  kits ..." and the line of ADR-041; against 9c987de it adds main's line
  of ADR-042. Both sides kept, nothing dropped, the ADR lines in order.
- docs/lessons.md: main's rows 131 to 148 (real-6) unchanged; exam's five
  rows follow as 149 to 153, word for word but for the number (131 to 149,
  ..., 135 to 153). References: docs/reports/exam-1.md lines 215, 249, 265
  (150, 149, 149); docs/reports/exam-2.md lines 214, 270-271 (151; 152 and
  153); docs/state/gen.md line 625 (149 and 150) and line 655 ("Lessons
  151 to 153", which was "134 and 135": now all three of exam-2's, 151
  included, which is right). No file of docs/, src/ or tests/ names 131
  to 135 for exam's lessons; "lesson 132" and "lesson 133" in
  docs/reports/real-6.md (lines 104, 110) are real-6's own rows. The
  lessons check passes against origin/main (run 1). See P3-N6.
- Main changed nothing under src/specfirst/exam/, the workflow or the
  three test files; kit.py keeps exam's SEEDS_FOLDER beside tier D; cli.py
  adds `reproduce` beside `exam`. On the merge: the three files, test_kit.py,
  ruff, the ASCII check, `exam workflow` and `exam check --history` on the
  merged history pass (run 1), and so do the gate's checks of exam-2 other
  than the job (run 6). Nothing main brought breaks exam-2.
- origin/main has moved on to `a257938` (docs only since `37d4aeb`:
  PLAN.md, docs/state/base.md, real.md, sme-review.md and
  docs/reports/sme-review.review.md; no lesson row); see P3-N7.

### New findings (must change before signing)

#### P3-F1. The check holds the form of an action's pin, not the reviewed pin, nor where the actions stand

`workflow.problems` asks of `uses` only that it match PINNED (any 40
hexadecimal digits, harness/workflow.py:41) and start with
`actions/checkout@` or `actions/upload-artifact@` (workflow.py:201-224);
it holds neither the commit nor the number and place of the action steps.
So `exam workflow` passes the checkout pinned to any other 40 digits (C1),
the upload likewise (C2), a second checkout before the kits step (C3) and
no checkout (C4). GitHub resolves `actions/checkout@<sha>` to a commit
anywhere in that repository's network, a fork's commit or a pull request's
head included (an "imposter commit"), so the 40 digits do not say whose
code runs; even another real commit of actions/checkout is a version no
review saw. The checkout runs first in the job, before the setup step: its
code can change the checked-out tree that `pip install -e .` then installs,
or write `$GITHUB_ENV` (PYTHONPATH and the like for every later step, the
variables P2-F1 just closed in the YAML), so the kits step and the log
step run that code with SPECFIRST_SEED_KEY, and the round step with
ANTHROPIC_API_KEY. An upload of another commit runs last, with no key, but
the sealed kits and their gold are still in $RUNNER_TEMP/kits: "nothing of
a kit ... leaves the runner" then rests on code no one read. The OK line
says "every action pinned"; decision 13 says "actions pinned" and "no other
code runs beside a key". Fix: hold `uses` word for word to the reviewed
pins (constants beside RUN_SCRIPTS, changed only by a reviewed change of
the code), and the steps to one fixed sequence (the checkout, once and
first; the six scripts; the upload, last); a plant each in
test_exam_workflow.py and in the gate's workflow_check (another SHA for
the checkout and for the upload, a second checkout, none).

#### P3-F2. "Word for word" folds the line ends that bash reads

The `run` scripts are compared as `_words` (harness/workflow.py:60-62:
`\`-newline and every blank folded into one space), and so is the lookup
of ENVS (workflow.py:180-185, 204-205, 230). Bash reads a line end as the
end of a command, so an edit that only moves line ends passes `exam
workflow` (run 3, D1 to D5) and changes what the step does (run 4, the
real CLI on a throwaway sealed seed):
- D1 joins `exec 3>&1` to the next line: inside the pipeline that command
  runs in a subshell, so descriptor 3 is the pipe into `tee`, and the
  seed's mask command is written to exam.log on the runner's disk, as
  before F8's fix. The log step then fails the job, at its end: in an
  exam whose kits are written, the round has been paid and the records
  written by then, and none is uploaded.
- D2 to D5 end the command before `2>&1 | tee`: the step's whole output,
  stdout and stderr, goes to the runner's log and never into exam.log, so
  the log step checks nothing of it and passes ("2 lines, 0 problems" with
  the kits step's lines missing). That is F6's acceptance ("the job's
  whole log passes #47's content check") undone for the kits, round,
  record or check step; today the printer keeps those lines to counts, and
  the log step is the one check of anything printed past it.

The gate's job_check calls the steps' functions, not the scripts (P2-N4,
decision 15), so nothing else sees the shell layer. Fix: compare each
`run`, and the key of the ENVS lookup, exactly (`step["run"] == script`:
the committed file already gives the constants byte for byte, run 3);
keep `_words` for expressions only; a plant each for D1 and D3 at least,
in test_exam_workflow.py and in the gate's workflow_check.

### Notes

- **P3-N1.** PyYAML and GitHub's parser read some files differently, and
  `exam workflow` passes files GitHub refuses: a key written twice (B1,
  B2, B5: PyYAML keeps the last; GitHub's parser stops on "'env' is
  already defined"), a merge key (B3: PyYAML merges, the step's own `env`
  winning; GitHub's parser takes anchors but not `<<`, and were it to, the
  same `env` would win), a top-level `yes:` (B6: PyYAML reads True, which
  the check takes as `on`; GitHub reads an unknown key). Such a file never starts a job, so none of them is a
  bypass. A loader that refuses duplicate keys and merge keys would make
  the check pass only files that GitHub reads as it does.
- **P3-N2.** The count of `secrets` skips every text line that starts with
  `#`, inside a block scalar too: a step's `name: >-` whose line is
  `#${{ secrets.SPECFIRST_SEED_KEY }}` passes (B7). GitHub evaluates
  `secrets` in a step's name and masks it in the log; no code gets it.
  Counting `secrets` in the parsed values instead of the text lines would
  close it.
- **P3-N3.** `seeds.TAG is roundcheck.FREEZE` cannot tell the import from a
  copy of the same pattern: `re.compile` gives the cached object again (run
  5a; the plant tag-a-copy passes, run 2). The code imports the constant
  and the test fails on any copy that differs, which is what matters; the
  report's "the test holds them the same object" claims a little more than
  the test can show.
- **P3-N4.** SEED_FORM takes any 32 or more of A-Za-z0-9_-, and the check
  finds such a seed inside a line only between characters outside that
  alphabet: a seed of `--seed-file` that is not 64 hexadecimal digits is
  not found glued to a letter, digit, `_` or `-` (`seed-<seed>`,
  `kit_<seed>`, run 5b); a 64-digit seed is, through the hexadecimal
  windows. Hold SEED_FORM to 64 hexadecimal digits and a line end (what
  `--new` and SEED_COMMAND write), or add "glued to characters of its
  alphabet" to the limits of decision 12 and to `encrypt`'s message.
- **P3-N5.** On this machine `gh` is not on WSL's PATH (run 1), and the key
  file of step 2 is in WSL's home; step 3's command then stops at "command
  not found" and the owner takes the editor route. The guide could say
  where `gh` runs (logged in, with the right to set an environment's
  secret), or give the editor route first.
- **P3-N6.** Passes 1 and 2 cite lessons by the numbers of their commits:
  "lesson 133" (pass 1, line 6) and the file lists' "row 133", "(134,
  135)", and P2-N1's "Lesson 135". Since the merge these are 151, 152 and
  153. A review record stays as written for its commit; this note maps
  them.
- **P3-N7.** origin/main is `a257938`, past the merged `37d4aeb` by docs
  only; the merge before exam-2 goes to main takes it, with no conflict
  expected in exam's files and no lesson to renumber.

### Verdict of pass 3

P2-F1 is fixed as named and planted first; P2-N1 to P2-N6 are answered or
stated; the merge kept both sides, its lesson numbers and their references
hold, and nothing main brought breaks exam-2's tests or checks. Two new
findings must change first: P3-F1 (an action of any commit, or a checkout
anywhere, passes the check and runs before the key's steps) and P3-F2 (a
change of a script's line ends passes the check and sends the seed's mask
into exam.log or a step's output past the log's check). The notes may
follow.

Verdict: not signed

## Pass 4

Reviewer: a fourth agent with a fresh context, which wrote none of the
work package and none of passes 1 to 3. Date: 2026-12-09. Commit
reviewed: `13323db` on `track/exam`, the merge of origin/main `a257938`
into `a8d12a0` ("exam-2: answer review pass 3 (P3-F1, P3-F2, P3-N1 to
P3-N7)"): the answer is `git diff 168796d a8d12a0` (12 files); the merge
brings five files of main, all docs (PLAN.md, docs/reports/
sme-review.review.md, docs/state/base.md, real.md, sme-review.md). The
worktree was clean at `13323db` when the review began and when it ended
(`git status`, Windows git), but for this section.

The light checks ran under WSL in the worktree, in its own environment
(`specfirst.__file__` the worktree's), writing nothing into it
(PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache`, pytest `-p
no:cacheprovider`). Plants and probes ran in an export of `13323db` (`git
archive` by Windows git) under /tmp/review5, made a scratch repository
with one commit, with the export or a copy of it first on PYTHONPATH and
in SPECFIRST_ROOT (`specfirst.__file__` checked each time). The scratch
scripts named below lay in a scratch folder of the session, outside every
checkout. Nothing was committed, pushed or posted; no model was called;
nothing was spent; no real seed, key file, secret or clipboard was looked
for or opened: the probes' seeds are SHA-256 digests of made-up strings.

### Files read, SHA-256 at 13323db

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    2df7ec47e1ddc697fea02da041772ea7c69aa649bed233c3bf80d4a948c0d411  docs/reports/exam-2.review.md (passes 1 to 3)
    8c7cc525ff0a4f9378412c64d3c53d7b441f9448c0adce1089032cc58167f236  docs/reports/exam-2.md
    36d2abcc3484b91679542d6ced0314cfe660abe0ee83a1b8bddd38dd60721b06  docs/decisions/ADR-041.md (10 to 16, E)
    17b19b8ca1dc7d3032c78c3c836a69114d6b315a5016bb501a438eb603b79655  docs/exam.md
    77469c5c9a7590f818dcca07a6d23fd7de12c4b69a07391dbf80e29cba98c34e  src/specfirst/exam/workflow.py
    63e5f27d1a09e371d3534e3ffae04f76795eaf7b397830d60a36a0f54e58b789  src/specfirst/exam/seeds.py
    7e832b7dae5b388364ae37a516f504a95a4014a00972f1a9a6788bdd27594055  src/specfirst/exam/sealgate.py
    f8c3d6b5475c08edcc4442abe4d3f5ff7ee8ac27914953288915858358d5eefc  src/specfirst/exam/command.py (usage)
    cf6cecaaa1dbea3a92ee4c306c50ce3583f39f80f5ae5671adaa3b900c7bcf09  src/specfirst/harness/workflow.py (constants)
    d61a3a21fda3a4a6434de6a18022009c62b195d400d7e3d6e9d809258d0bb3fb  .github/workflows/exam.yml
    6eef0e2cc3d3660e5a0f355c93e837dbdb4ab9d108fb2490040e3d7600778096  tests/unit/test_exam_workflow.py
    e39d2c1b650e5eec5217ee483ed5ae6ad535dd2605184d5c66d43af1bb7c123b  tests/unit/test_seeds.py (the diff)
    339f5532c0193aae2022ced8f48c6583aee08e5be06c6cf3d50988d5b95148fb  tests/unit/test_exam_job.py (the diff)
    cdc66719e44543d5866a65c8f7489ad21ccc8b40f79a434f678385e23f545819  docs/lessons.md (154)
    b1d2c1aa7f105fd6b91155eb5adc2d2278cd265512cd22a7ff7f95cec6f46e70  docs/state/gen.md (exam)
    9233b96b7a0a804955261c5d9a68fe724aeabed98161a6f89e29fd695c11ed00  scripts/env.sh
    9cb5b15643abf4f291f7be77892b174bdddf02d12f3ec5d19dba5dba59ce6f83  src/specfirst/paths.py (repo_root)
    4386b645292650043427c5fa0da6c4f835e1b29acd66e98fe9d6cdcc6b85ccae  PLAN.md (the merge's diff)

Also read: the whole diff `168796d..a8d12a0`; the merge against both
parents (`git diff a8d12a0 13323db` is main's five docs files and nothing
else; `git diff a257938 13323db` is exam's own files, and of those five
only PLAN.md, with exam-1's adopted text); `git log 13323db..origin/main`
(empty, on the local ref: no fetch); the `uses` lines of the other
workflows; `gen.command.read_seed`. No folder named reference, no seed
file of the owner, no model API.

### What was run

1. Light, in the worktree (light.sh, 17:43 to 17:45 UTC):

       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of
       the environment exam, every action pinned, counts only   (exit 0)
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_seeds.py \
           tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
       153 passed in 40.24s
       $ python -m specfirst.lessons --against origin/main
       lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
       $ python -m specfirst exam check --history
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: the history: 4469 blobs read
       seeds: ok                                          (exit 0, 73 s)
       $ python -m specfirst exam --help
       ... {check,keygen,recipient,encrypt,kits,round,record,log,workflow}

   153 is pass 3's 140, the nine new plants of test_exam_workflow.py and
   the four new cases of test_seeds.py. The committed exam.yml has not
   changed since `a200136` (the SHA-256 of passes 2 and 3); its six `run`
   scripts are RUN_SCRIPTS byte for byte, and its two actions are
   CHECKOUT_USES and UPLOAD_USES, the pins of ci.yml, pages.yml,
   reader.yml and release.yml.

2. `sealgate.workflow_check` alone, light (wfcheck.py, on the export):

       .github/workflows/exam.yml: passes
       ... (the 16 plants of passes 1 and 2, each refused)
       planted, the checkout pinned to another commit: refused (job exam, step 1: the action actions/checkout@1111... is not a reviewed pin ...)
       planted, a second checkout: refused (job exam: its steps are STEPS of specfirst.exam.workflow, in order, each once ...)
       planted, `exec 3>&1` joined to the next line (the masks into the log): refused (job exam: its `run` scripts are RUN_SCRIPTS ..., character for character ...)
       planted, a line end before `2>&1 | tee` (the output past the log): refused (... character for character ...)
       planted, an env on the checkout: refused (job exam, step 1: an action's step of the exam has no `env`)
       workflow_check: PASS

3. Plants (R5) of the answer to pass 3, each in a copy of the export
   (plants.sh, plant.py). As committed, in the export:
   test_exam_workflow.py 59 passed; the tests of test_seeds.py named below
   35 passed.

       no-reviewed-pin      workflow.py: `elif uses ... not in (CHECKOUT_USES, UPLOAD_USES):`
                            made `elif False:`
                            2 failed: [the checkout pinned to another commit],
                            [the upload pinned to another commit]
                            workflow_check FAIL: the checkout pinned to another commit:
                            NOT REFUSED (the STEPS problem is there, not this rule's)
       no-steps             `if shape != list(STEPS):` made `if False:`
                            2 failed: [a second checkout], [no checkout]
                            workflow_check FAIL: a second checkout: NOT REFUSED
       scripts-by-words     the RUN_SCRIPTS comparison through `_words` again
                            4 failed: [`exec 3>&1` joined to the next line], [a line
                            end before the tee of the kits], [... of the round],
                            [... of the record]
                            workflow_check FAIL: both plants of the line ends NOT
                            REFUSED by this rule (STEPS, the ENVS lookup and SCRIPTS,
                            exact now, still refuse them)
       seed-form-of-pass-3  SEED_FORM back to [A-Za-z0-9_-]{32,}
                            3 failed: test_a_seed_the_check_could_not_find_inside_a_
                            line_is_not_encrypted, its three new cases (a dashed
                            seed, upper case, 66 digits)
       tag-a-copy           `TAG = FREEZE` made a compiled copy of the same pattern
                            1 failed: test_a_freeze_tag_is_one_a_round_record_takes
                            (pass 3: passed)
       no-hex-windows       HEX_RUN made a pattern that never matches
                            2 failed: [glued to other characters], [in a run of
                            hexadecimal digits]

4. Edits of the committed exam.yml as text (wf_probe.py): each edited file
   through `workflow.problems` and through `python -m specfirst exam
   workflow` with SPECFIRST_ROOT on a folder that holds it; the two agree
   on every edit. Refused (exit 1):

       E1  the checkout at another SHA          E6   no checkout
       E2  the upload at another SHA            E7   pass 3's D1 (`exec 3>&1` joined)
       E3  the reviewed SHA in upper case       E8   D2 (the kits' last `\` a line end)
       E4  `Actions/Checkout@` at the reviewed  E9   D3 (a line end before the round's tee)
           SHA (GitHub reads either case)       E10  D5 (... before the check's first tee)
       E5  a second checkout after the kits     E11  a trailing blank after `exec 3>&1`
           step                                 E21  `if: ${{ always() }}` on the log step

   Pass (exit 0, the OK line):

       E12  a lone CR in place of the LF after `exec 3>&1`; E13 the whole
            file with CRLF line ends
       E14  the kits step's `name: The kits ${{ env.SPECFIRST_SEED_KEY }}`
       E15  the kits step's `name: >-` with the line
            `#${{ secrets.SPECFIRST_SEED_KEY }}` (pass 3's B7)
       E16  `runs-on: macos-latest`; E17 the environment as a mapping with
            a `url`; E18 a `default` for the input `seed`; E23 the job's id
            other than `exam`
       E19  `with:` on the setup step (a `run` step); E20 `shell: bash` on
            the checkout (an action's step)
       E22  `run: |+` on the log step; E24 `run: |2` on the record step

   None of them brings other code, another index or other records into a
   step that holds SPECFIRST_SEED_KEY, or a step's output past exam.log.
   E12 and E13 give the committed scripts: YAML takes CR, LF and CRLF each
   as one line break, and a block scalar's line break as LF, as Python's
   text read does before the check. E22 and E24 give the committed strings.
   E16 is a hosted runner; E17, E18 and E23 reach no script. E19 and E20
   are keys that GitHub's schema does not take on such a step, so the file
   never starts (P3-N1's class). E14 and E15 put the key's value into a
   step's name, which the runner masks once the name is evaluated and no
   code receives (P4-N2).

5. The seed form that `encrypt` now takes, glued (probe_glue.py): a
   made-up seed of 64 hexadecimal digits, in the index with and without a
   line end, written as `pre <left><seed><right> post` with each byte 0 to
   255 on the left, on the right and on both sides (once and three times),
   each pair of printable characters, and runs of hexadecimal digits on
   either side:

       a seed of the index (with a line end): 10249 glued forms, 0 not found
       a seed of the index (without a line end): 10249 glued forms, 0 not found
       the set seed of a seen kit (kit 6): 10249 glued forms, 0 not found
       control, another seed in the line: not found
       SEED_FORM of upper case, 63 digits, 65 digits, CRLF, a dash inside: False
       SEED_FORM of seeds.new_seed(): True

6. Heavy, slot 3 (heavy.sh: `flock /run/lock/specfirst-heavy.3.lock
   taskset -c 12-15 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.3.lock
   python heavy_driver.py <the worktree>`, output /tmp/review5-heavy.out;
   queued 17:46:15, slot taken 17:52:27, left 17:54:32 UTC): the gate's
   checks seeds_check, not_run_check, refusals_check, workflow_check and
   done, called in turn in one process by a driver (not `specfirst gate`)
   on the worktree; nothing of them starts a process with `-I`, so nothing
   was written into it (their scratch folder under /tmp, removed by done):

       seeds_check PASS (125.2 s): the checkout passes; its history 4473
         blobs (4469 in run 1: other tracks committed in between, and the
         check reads every ref), passes; the seven plants in a file, the
         seed committed and removed, and the twelve refusals of the index
         and of `encrypt`, each refused, each line as in the report's gate
         output but the blob count
       not_run_check PASS (0.1 s), the same lines as the report's
       refusals_check PASS (0.1 s): the ten plants refused, the second
         sealed exam of the freeze, its record committed, among them
       workflow_check PASS (0.3 s): the file passes, 21 plants refused
       done PASS: removed /tmp/specfirst-exam2-...

7. R10 of the files read above and the five files of the merge
   (ascii_scan.py): no byte outside ASCII, no CR, each ends with LF, no
   home folder.

Not run: `specfirst gate exam-2` and scripts/clean_clone_gate.sh (the
brief forbids them; the clean-clone gates of the final commit are the
author's), the whole unit suite, and `sealgate.job_check`: job.py and
command.py have not changed since pass 2's H3 ran it (`git diff a200136
13323db` of both is empty), sealgate.py has changed since in its driver's
NotThisCheckout check (pass 3, run 5c) and in workflow_check, and the
driver's `python -I` processes would write byte code into the worktree
while from an export they stop at NotThisCheckout.

### P3-F1, P3-F2 and the notes of pass 3, judged on the code of 13323db

- **P3-F1 fixed.** Each action is its reviewed pin, word for word
  (`CHECKOUT_USES`, `UPLOAD_USES`, workflow.py:81-82, 215-218), and the
  steps are `STEPS` (the checkout, the six scripts, the upload), in order,
  each once (workflow.py:193-198): another SHA for either action, the SHA
  in upper case, the owner and name in another case, a second checkout
  anywhere and no checkout are refused (run 4, E1 to E6). Planted first in
  the unit tests (four plants and a swap) and in the gate's workflow_check
  (another pin, a second checkout); each check fails its plants when it is
  taken out (run 3). The pins are those of the repository's other
  workflows. See P4-N1.
- **P3-F2 fixed.** Every comparison of a script is exact: the list of
  `run` scripts against RUN_SCRIPTS, the step of the one `if`, the ENVS
  lookup, the records' script and the scripts of SCRIPTS (workflow.py:189,
  210, 220, 245, 272), and STEPS compares the scripts exactly too. A moved
  line end is refused by RUN_SCRIPTS and STEPS, and in a step with an
  `env` also by the ENVS lookup and SCRIPTS (run 4, E7 to E11: two to five
  problem lines). `_words` is left for the job's `if`, an expression.
  Planted first: four plants in the unit tests and two in the gate, which
  fail without the exact comparison (run 3). Lesson 154 states it.
- **P3-N1 stated** in the report's table (GitHub refuses such a file); run
  4 adds E19 and E20 to the class.
- **P3-N2 stated** likewise (masked, no code receives it); see P4-N2.
- **P3-N3 answered:** the test reads the module's source for the import
  and `TAG = FREEZE`; the plant tag-a-copy, which passed in pass 3, now
  fails (run 3).
- **P3-N4 answered:** SEED_FORM is 64 hexadecimal digits and a line end
  (seeds.py:83, 484-487), the form `--new` writes; decision 11, docs/exam.md
  step 5 and `encrypt`'s message say so. Planted (run 3), and no glued form
  of such a seed escapes the check (run 5).
- **P3-N5 answered** in docs/exam.md step 3: the editor route first, `gh`
  where it is installed. The editor route as written is P4-F1; see also
  P4-N4.
- **P3-N6 stated** in the report's table.
- **P3-N7 answered:** `13323db` merges `a257938`, origin/main's head on the
  local ref; the merge is docs only, takes main's five files as main has
  them and keeps exam's own files; the lessons check passes with 154 rows
  (run 1), and the gate's checks other than the job pass on it (run 6).

### New findings (must change before signing)

#### P4-F1. Step 3's editor route leaves the key in the clipboard and in Notepad's saved session

docs/exam.md step 3 (lines 64-86), now the route for this PC (`gh` is not
in WSL, P3-N5), opens the key file with `notepad.exe` from WSL, has the
owner paste "its one line" into the environment's page and keep a copy in
a password manager, then `shred -u` the file. The line goes through the
Windows clipboard, and the step never clears it: it stays there until
something else is copied (and in the clipboard history, Win+V, when that
is on), where any later process of the owner's Windows session can read it
(`Get-Clipboard` in a session's PowerShell, `powershell.exe` from WSL, a
desktop tool that reads the clipboard). Windows 11's Notepad also, by
default, continues its previous session: it keeps each open tab's text in
its state folder under the owner's AppData (TabState) to restore it at the
next start, and that copy outlives the `shred -u` of the file and is
readable by every session that runs as the owner's Windows user, or as
root in WSL through /mnt/c. So "Do steps 2 and 3 while no agent session
runs" does not make "steps 2, 3 and 5 leave none" (docs/exam.md:248-250)
true, nor "the key never stays on the agents' machine" (ADR-041, point E)
or decision 10: pass 1's F3, one step over. Fix: in step 3, after pasting
into the page and into the password manager, close the key's tab in
Notepad (Ctrl+W, before Notepad itself, so its session keeps no copy) and
clear the clipboard (copy any other word; Win+V, Clear all, when the
history is on), or copy the line once into the password manager and paste
from it into the page if it clears the clipboard itself; and name the
clipboard and an editor's saved session beside the key file in "The
limit".

### Notes

- **P4-N1.** The gate's workflow_check plants two of the four plants P3-F1
  named (another pin of the checkout, a second checkout; not another pin
  of the upload, not "no checkout"). Each rule fails in the gate on one
  plant and the unit tests hold all four, so R5 holds; the two missing
  plants would make the gate's list match the report's "Planted" column.
- **P4-N2.** A step's name may read the key as `${{
  env.SPECFIRST_SEED_KEY }}` on a step whose `env` holds it (run 4, E14):
  the count of `secrets` does not see it, as it does not see pass 3's B7.
  The runner masks a fully evaluated name and no code receives it, so
  P3-N2's answer covers it; one rule, "a step's name holds no `${{`",
  would close both.
- **P4-N3.** The report shows no command output for the answer to pass 3
  (R8): the answer to pass 2 has its block (wfcheck.sh, tests3.sh), this
  one only the table. "What was built" still says the workflow has "pinned
  actions, the scripts of `RUN_SCRIPTS` word for word", and "Commands and
  output" shows workflow_check with the 11 plants of the first answer (21
  now). Runs 1, 2 and 6 above, or the gate log of the final commit, can
  serve.
- **P4-N4.** `gh secret set SPECFIRST_SEED_KEY --env exam < <the key
  file>` (step 3) is a redirection of bash or cmd; Windows PowerShell 5.1
  refuses `<` ("reserved for future use"). Where GitHub's CLI is a Windows
  program, the guide could name the shell.

### Verdict of pass 4

P3-F1 and P3-F2 are fixed and each planted first, in the unit tests and
in the gate's workflow_check; P3-N1 to P3-N7 are answered or stated. No
edit of exam.yml that `exam workflow` passes brings other code, another
index, other records or the seed's text into a step that holds
SPECFIRST_SEED_KEY, or a step's output past exam.log (run 4); a seed of
the form `encrypt` takes is found glued to anything (run 5); the earlier
fixes hold on `13323db` (runs 1, 2 and 6). One new finding must change
first: P4-F1, a few lines of the guide's step 3 (the key left in the
clipboard and in Notepad's saved session on the agents' machine). The
notes may follow.

Verdict: not signed

## Pass 5

Reviewer: a fifth agent with a fresh context, which wrote none of the
work package and none of passes 1 to 4. Date: 2026-12-09. Commit
reviewed: `efcd02f` on `track/exam` ("exam-2: answer review pass 4
(P4-F1, P4-N1 to P4-N4)"), one commit on `13323db`. `git diff 13323db
efcd02f` covers six files: docs/exam.md (step 3, "The limit, stated"),
docs/decisions/ADR-041.md (decision 10, point E), docs/reports/exam-2.md
(the pass-4 table, the pass-3 output, the workflow row, "For the owner"),
docs/reports/exam-2.review.md (pass 4), docs/state/gen.md, and
src/specfirst/exam/sealgate.py (two plants in workflow_check). No test,
workflow or other code changed. origin/main (the local ref, no fetch) is an
ancestor of `efcd02f` (`git merge-base --is-ancestor`, exit 0). The
worktree was clean when the review began (`git status`, Windows git) and
still is, apart from this section.

The light checks ran under WSL in the worktree, in its own environment
(`specfirst.__file__` the worktree's), and wrote nothing into it
(PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache`, pytest `-p
no:cacheprovider`). Plants and probes ran in an export of `efcd02f` (`git
archive` by Windows git) under /tmp/review6, one copy per plant, with that
copy first on PYTHONPATH (`specfirst.__file__` checked each time). The
scripts were in a scratch folder of the session, outside every checkout.
Nothing was committed, pushed or posted. No model was called and nothing
was spent. No clipboard was read or written: `clip.exe` was looked up
with `command -v` and never run. No Windows setting and no file of
another program was opened. No real seed, key file or secret was looked
for: the probe's key is a throwaway made in the probe, and its seed is
the SHA-256 of a made-up string.

### Files read, SHA-256 at efcd02f

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    f21b8413f1345b336745586464de6c5db440195766748c205dbf5e8fa75fc699  docs/reports/exam-2.review.md (passes 1 to 4)
    fde8bfcba7b4e6acd5bbbf0bd412b5ec592512057e66a75cebab128bfd7397e4  docs/reports/exam-2.md
    8ec9643b10e9d2fc1087c67e419339baeed7546ff781d51a1745dfafa194eb5e  docs/decisions/ADR-041.md (10 to 16, Consequences, E)
    4a7fd0486eacb3f2f25e9a57fdb23d6ffb025a85e30c14450f27d3665439afa6  docs/exam.md
    74c88f24abb0a2404cc76fbdc0b5569d29ce2ea0ad5092a3e5298729713eff2a  docs/state/gen.md (the diff)
    63e5f27d1a09e371d3534e3ffae04f76795eaf7b397830d60a36a0f54e58b789  src/specfirst/exam/seeds.py (docstring, constants, keygen, encrypt, _identity, open_seed)
    5ba35b3ab46002e865b2cbff8a2f2b27ac7099c971d44b88bed5e1a2ec0eeecf  src/specfirst/exam/job.py
    77469c5c9a7590f818dcca07a6d23fd7de12c4b69a07391dbf80e29cba98c34e  src/specfirst/exam/workflow.py
    4b717b193b3ec8f17db549903389bab205dc80820e90c8715cd885ca05924a3b  src/specfirst/exam/sealgate.py (_holds, workflow_check)
    f8c3d6b5475c08edcc4442abe4d3f5ff7ee8ac27914953288915858358d5eefc  src/specfirst/exam/command.py (keygen's message)
    d61a3a21fda3a4a6434de6a18022009c62b195d400d7e3d6e9d809258d0bb3fb  .github/workflows/exam.yml
    e39d2c1b650e5eec5217ee483ed5ae6ad535dd2605184d5c66d43af1bb7c123b  tests/unit/test_seeds.py (run; searched for the key's variable)
    339f5532c0193aae2022ced8f48c6583aee08e5be06c6cf3d50988d5b95148fb  tests/unit/test_exam_job.py (run; likewise)
    6eef0e2cc3d3660e5a0f355c93e837dbdb4ab9d108fb2490040e3d7600778096  tests/unit/test_exam_workflow.py (run; likewise)
    9233b96b7a0a804955261c5d9a68fe724aeabed98161a6f89e29fd695c11ed00  scripts/env.sh
    a5ffd601a106d457cfb2e0fd34d34103ce231b0f6fc76bea2ec8358c376290d4  kits/seeds/README.md
    6bb78faab47a859447ee209675fe0d6ecdb4d76006d4823ef18fa52999c24474  .github/workflows/ci.yml (the setup lines)

seeds.py, workflow.py, command.py, exam.yml, the three test files,
env.sh and CLAUDE.md have the same SHA-256 they had in pass 4. I also
read the whole diff `13323db..efcd02f`. I opened no folder named
reference, no seed file of the owner's and no model API.

### What was run

1. Light, in the worktree (light.sh, 18:05 to 18:08 UTC):

       $ command -v clip.exe
       /mnt/c/Windows/system32/clip.exe
       $ command -v powershell.exe
       /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
       $ command -v gh; command -v gh.exe
       (neither found, exit 1: as step 3 says, no gh in WSL here)
       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of
       the environment exam, every action pinned, counts only   (exit 0)
       $ python -m specfirst.lessons --against origin/main
       lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
       $ python -m specfirst exam check --history
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: the history: 4495 blobs read
       seeds: ok                                          (exit 0, 78 s)
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_seeds.py \
           tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
       153 passed in 42.15s

   The count is still pass 4's 153: the answer adds no unit test, because
   the two new plants are the gate's.

2. `sealgate.workflow_check` alone, light, on the export as committed
   (wfplant.py, variant `committed`):

       .github/workflows/exam.yml: passes
       ... (the 21 plants of passes 1 to 3, each refused, as in pass 4)
       planted, the upload pinned to another commit: refused (job exam, step 8: the action actions/upload-artifact@2222... is not a reviewed pin ...)
       planted, no checkout: refused (job exam: its steps are STEPS of specfirst.exam.workflow, in order, each once: ...)
       workflow_check: PASS

   That is 23 plants, each refused. Through `workflow.problems` alone, the
   upload at another pin gives 2 problems (STEPS and the reviewed pin) and
   no checkout gives 1 (STEPS).

3. Plants of the check itself (R5). Each ran in its own copy of the
   export, with workflow.py edited and workflow_check run on that copy:

       no-pin    `elif uses is not None and uses not in (CHECKOUT_USES, UPLOAD_USES):`
                 made `elif False:`
                 planted, the checkout pinned to another commit: NOT REFUSED: job exam: its steps are STEPS ...
                 planted, the upload pinned to another commit: NOT REFUSED: job exam: its steps are STEPS ...
                 the other 21 refused; workflow_check: FAIL
       no-steps  `if shape != list(STEPS):` made `if False:`
                 planted, a second checkout: NOT REFUSED (no problem at all)
                 planted, no checkout: NOT REFUSED (no problem at all)
                 the other 21 refused; workflow_check: FAIL
       neither   both edits: those four plants NOT REFUSED; the upload at
                 another pin and no checkout each give 0 problems

   Each new plant fails when its own rule is taken out. The gate's words
   (`not a reviewed pin`, `its steps are STEPS`) tie each plant to that
   rule: with the pin rule out, STEPS still refuses the upload at another
   pin, and the gate does not count that refusal for the pin plant.

4. The key with a line end after it (probe_key.py, on the export). The
   probe makes a throwaway key and encrypts a made-up seed to it. It then
   sets SPECFIRST_SEED_KEY to the key alone; the key with LF (what `clip.exe
   < key file` puts on the clipboard: the file's own line end); with CRLF
   (what a browser's form sends for a line break); with two LF; and with
   spaces around it. Each value opens the seed through `seeds._identity`
   and gives back the seed. `job.not_run` reads an empty value, a line end
   alone and a space as unset: the not-run notice, not a failure. Both
   read the variable with `.strip()` (seeds.py:513, job.py:296).

5. R10 (ascii_scan.py) of the six files the answer changed: no byte
   outside ASCII, no CR, each ends with LF, no home folder.

Not run: `specfirst gate exam-2` and scripts/clean_clone_gate.sh (the
brief forbids them), the whole unit suite, and the gate's checks other
than workflow_check (seeds, not run, refusals, the job). Since pass 4
(run 6 there, on 13323db) no code but workflow_check has changed, and the
answer adds no test. No heavy job was run, and slot 3 was not taken.

### P4-F1 and the notes of pass 4, judged on efcd02f

- **P4-F1: the editor and the clipboard are fixed.** Step 3 now opens
  the key in no editor, so Notepad and its restored tabs are gone from the
  route. The clipboard route as written works on this PC:
  - `clip.exe` is on WSL's PATH (run 1). It reads standard input and puts
    it on the Windows clipboard without showing it.
  - The key file is ASCII, so the code page `clip.exe` takes for text
    without a byte order mark changes nothing.
  - The file's line end comes along, and the job strips it (run 4).
  - Clipboard history and its sharing are turned off first (Windows 11:
    Settings, System, Clipboard, "Clipboard history" and "Share across
    devices"), so the key gets no history entry and does not leave the PC
    through the cloud clipboard.
  - `printf ' ' | clip.exe` then replaces the one item the clipboard
    holds, so no later process of the owner's Windows session finds the
    key there (`powershell.exe` is on the WSL PATH, run 1).

  "The limit, stated" names the clipboard, its history and an editor's
  files beside the key file. ADR-041 decision 10 ("no editor ... and no
  clipboard history") and point E ("through the clipboard, with no
  editor, with clipboard history and its sharing off, and the clipboard
  is overwritten at once") agree with the guide; decision 10 says it in
  fewer words. What step 3 still leaves on the agents' machine is the
  browser page the key is pasted into: P5-F1.
- **P4-N1 answered.** The gate also plants the upload pinned to another
  commit and no checkout. Both are refused (run 2), and each fails when
  its rule is taken out (run 3). The gate's list now matches the
  "Planted" column of P3-F1.
- **P4-N2 stated** in the report's table: the key's value in a step's
  name is masked and no code receives it, as P3-N2 said. The rule "a
  step's name holds no `${{`" is not taken; it is a note, and it stays one.
- **P4-N3 answered for the pass-3 answer.** The report now has the block
  of wfcheck.sh and tests3.sh output, and the workflow row of "What was
  built" matches decision 13. The answer to pass 4 has no output of its
  own in the report: P5-N3.
- **P4-N4 answered.** Step 3 now reads "in bash ... (Windows PowerShell
  5.1 has no `<`)".

### New findings (must change before signing)

#### P5-F1. Step 3 pastes the key into a browser page, whose saved session keeps it on the agents' machine

Step 3 has the owner paste the key into the environment's page in their
browser (Settings, Environments, `exam`, Add environment secret). The
secret's value box on that page is a text area, and it shows what is
pasted in clear.

Chromium browsers (Edge, Chrome) and Firefox keep the text typed or
pasted into a page's text area in the tab's saved state. Within seconds
they write that state to the session files of the browser profile, under
the owner's AppData, so that a restart, a crash restore or Back shows the
text again. The page's entry stays in the tab's history after the form is
sent, and in the list of recently closed tabs after the tab is closed.
That is the class of P4-F1's Notepad tabs: a copy of the key in another
program's files on C:, which `shred -u` does not touch. It is readable by
every session that runs as the owner's Windows user, or as root in WSL
through /mnt/c. With Claude in Chrome, an agent session also acts in the
owner's own browser, where Back on that tab could show the form again.
Whether GitHub's form opts out of that saved state (`autocomplete="off"`
on the form) cannot be seen without opening the owner's browser profile,
which the brief forbids, and the guide should not rest on it.

So for step 3 these claims are not yet shown: "steps 2, 3 and 5 leave
none" (docs/exam.md, "The limit, stated"), "the key never stays on the
agents' machine" (ADR-041, point E), and decision 10. And "The key is
never shown" (step 3) is not true: the page shows it. That is harmless
only because no session runs at that moment.

Fix, a few words:
- Open the environment's page in a private window (InPrivate,
  Incognito, Private Browsing), which keeps a page's state in memory
  only. Sign in there, add both secrets (ANTHROPIC_API_KEY too), close
  the window, then overwrite the clipboard.
- Say that the key is shown only in the secret's box of that window.
- Name the browser's saved session beside the clipboard and the editor
  in "The limit, stated", decision 10 and point E.

The `gh` route avoids both the clipboard and the browser, where `gh` is
installed.

### Notes

- **P5-N1.** Step 3 keeps "one copy where the owner keeps other keys"
  in a password manager. That copy is away from the agents' machine only
  in a vault locked by its own master password, or on another device. A
  browser's saved passwords on this PC can be opened by any process of
  the owner's Windows user, and a root session in WSL starts such
  processes through interop (`powershell.exe` is on its PATH, run 1).
  One clause in step 3 could say which kind of password manager.
- **P5-N2.** A clipboard tool of the owner's own keeps its own copy
  whatever the Windows setting: a clipboard manager, or a remote-desktop
  or phone link that shares the clipboard. The guide could add "with no
  such tool running". "Share across devices" is Windows 11's label;
  Windows 10 says "Sync across devices", and this PC's build may word it
  otherwise. That page was not checked, because the brief forbids opening
  Settings.
- **P5-N3.** R8: the report shows no output for the answer to pass 4
  (the two new plants refused, and each failing without its rule). Runs
  2 and 3 above, or the gate log of the final commit, can serve.
- **P5-N4.** The guide's "A line end after the key is harmless: the job
  strips it" holds (run 4), but no test holds it. A case in test_seeds.py
  with the throwaway key and a trailing LF and CRLF would catch a change
  to the `.strip()` of seeds.py:513.
- **P5-N5.** "The limit" still names only "a key file or a plaintext
  seed" in three other places: ADR-041's Consequences, the report's
  Limits and kits/seeds/README.md. docs/exam.md now also names the
  clipboard and an editor's files, and after P5-F1 will name the browser
  too. The three are not wrong, only narrower.

### Verdict of pass 5

P4-F1's editor and clipboard are fixed: no editor, history and sharing
turned off, the key copied with `clip.exe` (on the PATH here), and the
clipboard overwritten. The job takes the key with the line end that the
copy brings (run 4). The guide, "The limit", decision 10 and point E
agree. P4-N1 to P4-N4 are answered or stated, and the two new plants are
refused, each failing when its rule is taken out (runs 2 and 3). The
earlier fixes hold on `efcd02f` (run 1: tests, ruff, `exam workflow`,
`exam check --history`, the lessons check).

One finding must change first: P5-F1, a few words of step 3. The browser
page the key is pasted into keeps it in the profile's session files on
the agents' machine, and "The limit", decision 10 and point E need the
same words. The notes may follow.

Verdict: not signed

## Pass 6

Reviewer: a sixth agent with a fresh context, which wrote none of the
work package and none of passes 1 to 5. Date: 2026-12-09. Commit
reviewed: `cc69436` on `track/exam` ("exam-2: answer review pass 5
(P5-F1, P5-N1 to P5-N5)"), one commit on `efcd02f`. `git diff efcd02f
cc69436` covers seven files: docs/exam.md (step 3, "The limit, stated"),
docs/decisions/ADR-041.md (decision 10, the Consequences, point E),
docs/reports/exam-2.md (the output of the pass-4 answer, the pass-5
table and its output, "For the owner", "Limits"),
docs/reports/exam-2.review.md (pass 5 added at the end, nothing above it
changed), docs/state/gen.md, kits/seeds/README.md and
tests/unit/test_seeds.py (one new test). Nothing under src/, .github/,
env/ or scripts/ changed (`git diff --stat efcd02f cc69436 -- src .github
env scripts` is empty). origin/main (the local ref, no fetch) is an
ancestor of `cc69436` (`git merge-base --is-ancestor`, exit 0). The
worktree was clean when the review began (`git status`, Windows git) and
still is, apart from this section.

The light checks ran under WSL, as root, in the worktree, in its own
environment (`specfirst.__file__` the worktree's), and wrote nothing into
it (PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache`, pytest `-p
no:cacheprovider`). The plants ran in copies of an export of `cc69436`
(`git archive` by Windows git) under /tmp/review7, one copy per plant,
with that copy first on PYTHONPATH and in SPECFIRST_ROOT
(`specfirst.__file__` checked each time); /tmp/review7 was removed at the
end. The scripts lay in a scratch folder of the session, outside every
checkout. Nothing was committed, pushed or posted; no model was called;
nothing was spent. No clipboard was read or written, and no Windows
setting, browser profile or file of another program was opened. No real
seed, key file or secret was looked for: the keys are the throwaway keys
the tests make.

### Files read, SHA-256 at cc69436

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    b34c410a4c440dbcd14287674819d22a79ba6f75999cbdf3b99d4c1fac0e8e84  docs/reports/exam-2.review.md (passes 1 to 5)
    e4042e38f1a18d5f04d641a36f46ed8e45e83a3c83f01a4b0c881d9e6171350d  docs/reports/exam-2.md (the review and what changed, For the owner, Limits)
    7b5b1c43b3bca713e3e7a95a013d2a10b4471d36541e2ac28173d2605237a222  docs/decisions/ADR-041.md (10, Consequences, E)
    86c8e529e9b91bcff176232341b8ba9e40f9ab341f1f875a0c70875c820b06c6  docs/exam.md
    160e4a431b4f542fb48eef1be3c29d31d8927b535f85b57208fd4ff8d8afdeff  kits/seeds/README.md
    47b6c49aafecd8cf805b761bee671b69863792bcbf2cb2a3f63bd9916d6e1964  docs/state/gen.md (the diff)
    452117888389652cca6f5a8170ef041a2ed04695c262fbdced97474fa708c575  tests/unit/test_seeds.py (the helpers, the new test)
    def9fb594e8e2dccd93fe175a94df0f3eece715a037d96298f1be785afa08449  tests/conftest.py
    63e5f27d1a09e371d3534e3ffae04f76795eaf7b397830d60a36a0f54e58b789  src/specfirst/exam/seeds.py (IDENTITY, _identity, open_seed)
    4b717b193b3ec8f17db549903389bab205dc80820e90c8715cd885ca05924a3b  src/specfirst/exam/sealgate.py (docstring, _holds, workflow_check)
    86ad3810b398c30bd6e57c3a2bcf030e6bf1bbf2a5c3b92a4a597503ce4a3826  docs/reader-api.md (the owner's steps)

Run, not read again, each with the SHA-256 of pass 5: job.py
(5ba35b3a...), workflow.py (77469c5c...), .github/workflows/exam.yml
(d61a3a21...), test_exam_job.py (339f5532...), test_exam_workflow.py
(6eef0e2c...), scripts/env.sh (9233b96b...); seeds.py, sealgate.py and
CLAUDE.md above have pass 5's too. I also read the whole diff
`efcd02f..cc69436`. I opened no folder named reference, no seed file of
the owner's and no model API.

### What was run

1. Light, in the worktree (light.sh, 18:21 to 18:23 UTC):

       $ ruff check --no-cache .
       All checks passed!
       $ python -m pytest -q -p no:cacheprovider tests/unit/test_seeds.py \
           tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
       157 passed in 41.84s
       $ python -m specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of
       the environment exam, every action pinned, counts only   (exit 0)
       $ python -m specfirst.lessons --against origin/main
       lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
       $ python wfcheck.py   # sealgate.workflow_check(repo_root(), print), then done
         .github/workflows/exam.yml: passes
         ... (23 plants, each refused, the lines of pass 5's run 2)
       no scratch folder was made
       workflow_check: PASS
       $ python -m specfirst exam check --history
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: the history: 4508 blobs read
       seeds: ok                                          (exit 0, 75 s)

   157 is pass 5's 153 and the four cases of the new test, the count of
   the report's tests3.sh.

2. The strip of the key, planted (plants.sh, plant.py). In a copy each,
   line 513 of seeds.py, `value = environ.get(KEY_VARIABLE, "").strip()`,
   made weaker; then `pytest -k
   test_a_key_pasted_with_a_line_end_opens_the_seed`, whose cases around0
   to around3 put LF, CRLF, two LF, and blanks on both sides around the
   throwaway key:

       committed     .strip()            4 passed
       no-strip      (none)              4 failed: around0, around1, around2, around3
       rstrip        .rstrip()           1 failed: around3 (the blanks before the key)
       strip-lf      .strip("\n")        2 failed: around1 (CRLF), around3
       rstrip-crlf   .rstrip("\r\n")     1 failed: around3

   Without the strip all four cases fail, as the report says, and each
   weaker strip fails at least one.

3. R10 (ascii_scan.py) of the seven files the commit changed: no byte
   outside ASCII, no CR, each ends with LF, no home folder.

Not run: `specfirst gate exam-2` and scripts/clean_clone_gate.sh (the
brief forbids them), the whole unit suite, and the gate's checks other
than workflow_check. No code, workflow or lock changed since `efcd02f`,
and since pass 4 (run 6 there: seeds, not run, refusals, workflow) only
workflow_check, run above. No heavy job was run, and slot 3 was not
taken.

### Step 3, read as the owner reads it

In order, docs/exam.md lines 64-108:

1. The rule and its reason: the key never goes on a screen a session
   reads, into an editor, or into a page of the browser's usual window,
   since an editor's files and a browser's saved session are on C:, which
   every session reads through /mnt/c. The step no longer says the key is
   never shown (pass 5): the one place it is shown is the secret's box of
   the private window, while no session runs.
2. Clipboard history and sharing across devices off in Settings, with the
   caveat that the names may differ.
3. No other program that keeps the clipboard (a clipboard manager, Phone
   Link, a remote desktop).
4. A private window (InPrivate, Incognito, a private window of Firefox),
   signed in, on the environment's page, before the key is copied, so the
   key is on the clipboard for the shortest time.
5. `clip.exe < ~/specfirst-exam.key` in a WSL shell. It prints nothing,
   so even in the app's Terminal panel no line of the key appears; the
   file's line end comes along and the job strips it (run 2).
6. The paste into the page (Add environment secret) and into the password
   manager, then at once `printf ' ' | clip.exe`.
7. ANTHROPIC_API_KEY in the same window, then the window closed.
8. The `gh` route where it is installed, then `shred -u` of the key file.

Each instruction can be followed on this PC (`clip.exe` is on WSL's
path and `gh` is not, pass 5), but for one alternative in a parenthesis
(P6-N1). After the last of them the key is in the environment's secret
and in the owner's password manager, and nowhere on this PC where the
guide put it: no file (shredded), no editor, nothing on the clipboard or
in its history, and no session file of a browser (a private window of
Edge, Chrome or Firefox writes none, and the usual window never had the
key). The guide's own instructions make no other copy.

Outside the package's scope, and not raised as findings: the owner's
Windows session while steps 2 and 3 run. That covers a process left
running that reads the clipboard, the screen or another program's
memory, a screen recorder, the memory of the browser or of the password
manager, Windows' page file, and a closed private tab that the browser
keeps in memory while another private window of it stays open. The guide
creates none of them; at most they belong in the stated limit (P6-N4).

### P5-F1 and the notes of pass 5, judged on cc69436

- **P5-F1 fixed.** Step 3 has the owner open a private window before the
  key is copied, paste both secrets there and close it, and it forbids a
  page of the browser's usual window, with the reason (a saved session on
  C:). "The limit, stated" names the browser's saved session beside the
  clipboard, its history and an editor's files, and says step 3 pastes
  the key in a private window. ADR-041 decision 10 names the private
  window and review P5-F1; point E says "into a private window of the
  browser"; the Consequences, the report's "For the owner" and "Limits",
  and kits/seeds/README.md name the browser's saved session. The texts
  agree with the guide and with each other.
- **P5-N1 answered.** Step 3 names the kind: one locked by its own master
  password, or on another device, not the browser's saved passwords on
  this PC. See P6-N1 for "on another device".
- **P5-N2 answered.** Step 3 names the other programs that keep the
  clipboard and says the names in Settings may differ.
- **P5-N3 answered.** The report has the block of the pass-4 answer
  (wfcheck.sh and tests3.sh, the two plants of P4-N1 among the 23, as
  run 1 here prints them), and the pass-5 answer has its own block. See
  P6-N3.
- **P5-N4 answered.** `test_a_key_pasted_with_a_line_end_opens_the_seed`
  holds the strip: without it the four cases fail, and each weaker strip
  fails at least one (run 2).
- **P5-N5 answered.** ADR-041's Consequences, the report's Limits and
  kits/seeds/README.md now name the clipboard's history, an editor's
  files and a browser's saved session. See P6-N5.

### New findings (must change before signing)

None. Nothing in `cc69436` breaks a goal or an acceptance point of #57 or
a rule of CLAUDE.md.

### Notes

- **P6-N1.** Step 3 allows a password manager "on another device" but
  gives no route to it. With sharing across devices off and no Phone
  Link or remote desktop running, this PC's clipboard reaches no other
  device, and the key is never shown, so it cannot be typed there
  either. An owner whose only password manager is on a phone cannot
  follow step 3 as written. Either drop "or on another device", or say
  how (its web vault, opened in the same private window).
- **P6-N2.** ANTHROPIC_API_KEY is added after the clipboard is
  overwritten. If it comes through the clipboard (copied from the
  provider's console), it stays there for any later process of the
  owner's Windows session. It is not the seed's key and opens no seed,
  kit or gold, so this lies outside #57's goals (docs/reader-api.md adds
  the same secret the same way). "And overwrite the clipboard again"
  after it would close it.
- **P6-N3.** R8: the report's block for the pass-5 answer shows two of
  the four FAILED lines of plant_strip.sh (around2, around3) and the
  count "4 failed", with no mark that lines were cut; run 2 here prints
  all four. Show the four lines or mark the cut.
- **P6-N4.** "The limit, stated" says whom the job keeps gold from and
  what it trusts (GitHub's hosted runner and its handling of secrets),
  but not that steps 2 and 3 trust the owner's Windows session while
  they run: no process an earlier session left running (a background
  job, a scheduled task), no screen recorder, nothing that reads another
  program's memory. One clause would state it. The guide creates none of
  this, so it is not a finding.
- **P6-N5.** ADR-041's Consequences, the report's Limits and
  kits/seeds/README.md name "the key in the clipboard's history" but not
  the key on the clipboard itself, which docs/exam.md's limit names first
  and step 3 overwrites. Narrower, not wrong.

### Verdict of pass 6

P5-F1 is fixed. Step 3 now takes the key through the clipboard into a
private window opened before the copy and closed after it, never into a
page of the browser's usual window. "The limit, stated", decision 10,
point E, the Consequences, the report and the README say the same. Read
in order, each instruction of step 3 can be followed on this PC (but for
the "another device" of P6-N1) and leaves the key nowhere on the machine
the agents use. P5-N1 to P5-N5 are answered, and the new test holds the
strip of the key: without the strip, or with a weaker one, it fails
(run 2). The earlier fixes hold on `cc69436`: the three test files,
ruff, `exam workflow`, workflow_check with its 23 plants, `exam check
--history` and the lessons check pass (run 1), and no code, workflow or
lock changed since pass 5. The notes may follow.

This signature is for `cc69436`. A later commit that only adds the
clean-clone gates of the final commit to the report (pass 1's N7) and
updates docs/state/gen.md, or that merges main without touching the
package's files, leaves it standing. A change of code, of the workflow,
of docs/exam.md or of ADR-041 needs another pass.

Verdict: signed

## Pass 7

Reviewer: a seventh agent with a fresh context, which wrote none of the
work package and none of passes 1 to 6. Date: 2026-12-09. Commit
reviewed: `c68320a` on `track/exam` ("exam-2: answer the notes of review
pass 6 (P6-N1 to P6-N5)"), one commit on `933755f`, which commits pass 6
alone (`git diff --stat cc69436 933755f`: docs/reports/exam-2.review.md,
239 lines added). The question of this pass is narrow: does the change
`933755f..c68320a` keep the signature pass 6 gave `cc69436`? That change
covers five files: docs/exam.md (step 3), docs/decisions/ADR-041.md (the
Consequences, one line), docs/reports/exam-2.md (the pass-6 table, a mark
in an output block, Limits), kits/seeds/README.md (the limit) and
docs/state/gen.md; the review file is not among them. Nothing else
changed: `git diff --stat cc69436 c68320a -- src tests .github env
scripts Makefile pyproject.toml standard PLAN.md` is empty, so no code,
test, workflow, lock, schema or plan. `git diff --check cc69436 c68320a`
finds nothing. origin/main (the local ref, no fetch) is an ancestor of
`c68320a` (`git merge-base --is-ancestor`, exit 0). The worktree was
clean when the review began (`git status --short`, Windows git) and
still is, apart from this section.

The light checks ran once under WSL, as root, in the worktree
(`specfirst.__file__` the worktree's), with PYTHONDONTWRITEBYTECODE=1 and
`ruff --no-cache` (the brief's `ruff check .` without its cache), so they
wrote nothing into it. The scripts lay in a scratch folder of the
session, outside every checkout. Nothing was committed, pushed or
posted; no model was called; nothing was spent; no slot of the heavy
lock was taken. No clipboard was read or written, and no Windows
setting, browser profile or file of another program was opened. No
seed, key file or secret was looked for.

### Files read, SHA-256 at c68320a

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    956e1393058b5b648dcfade2aaec56a0b504b0c99e0b82210c3209ea9d2c9d9b  docs/reports/exam-2.review.md (pass 6, P5-N1; before this section)
    7ce274645d77b4325a3e0aa97347ed3e88500b3d488ebbdc4bdde7a351371f2f  docs/exam.md
    9e39fe7f44175560385cc068c0ff1351e294690ee29974e290fda645c9089ddb  docs/reports/exam-2.md (head, acceptance points, the review and what changed, For the owner, Limits)
    d7a5519df26d9f37046111ab53f60a30c2f8b1083a1569e22e87cfe4e7dbdaff  docs/decisions/ADR-041.md (10, Consequences, E, the PLAN.md text)
    0ed3ac0d25d22bbac146a759aa0539138f3cba13b1d52a166c05339dedcc3100  kits/seeds/README.md
    2bccecdf39888d364c3597a3f1df9dcc3821c405e8e4147a8064d466e3022746  docs/state/gen.md (the paragraph of exam-2)

CLAUDE.md has pass 6's SHA-256. I also read the whole diff
`cc69436..c68320a`, and the report's block of the pass-5 answer at
`cc69436` (`git show`). Searched, not read whole: src/specfirst/exam/ and
src/specfirst/harness/ for ANTHROPIC_API_KEY and `.strip()`, tests/ and
src/specfirst/ for the words of step 3 and for docs/exam.md. No test
reads the text of step 3; the code names docs/exam.md by step number
only, and no step number changed. I opened no folder named reference, no
seed file of the owner's and no model API.

### What was run

1. Windows git in the worktree: the diffs and checks named above.
2. Light (light.sh, 18:32 UTC), each exit 0:

       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst.lessons --against origin/main
       lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
       $ make ascii
       . scripts/env.sh && python -m specfirst.asciicheck
       ASCII check: 1458 files checked, 0 with non-ASCII bytes

3. R10 of the six files the two commits changed (files.sh: bytes outside
   ASCII, CR, the last byte, a home folder): no byte outside ASCII, no
   CR, each ends with LF, no home folder.

Not run (the brief): the unit tests, workflow_check, `exam check`,
`specfirst gate exam-2` and scripts/clean_clone_gate.sh. No code, test,
workflow or lock changed since `cc69436`, where pass 6 ran them.

### Step 3, read as the owner reads it

In order, docs/exam.md lines 64-111; the change touches items 6 and 7.

1. The rule and its reason: no screen a session reads, no editor, no
   page of the browser's usual window. Unchanged.
2. Clipboard history and its sharing across devices off. Unchanged.
3. No other program that keeps the clipboard. Unchanged.
4. A private window, signed in to GitHub, on the environment's page,
   before the copy. Unchanged.
5. `clip.exe < ~/specfirst-exam.key` in a WSL shell. Unchanged.
6. The paste into the page (Add environment secret) and into the
   password manager, "and at once overwrite the clipboard." New: the
   password manager is one locked by its own master password, "its vault
   opened in the same private window or in its own program; not the
   browser's saved passwords on this PC". Then `printf ' ' | clip.exe`,
   as before.
7. New: `ANTHROPIC_API_KEY` in the same private window; "if it went
   through the clipboard, overwrite the clipboard again as above"; then
   the private window closed.
8. The line end (the key there is SPECFIRST_SEED_KEY's, which seeds.py
   line 513 strips; the sentence follows the API key's as it did at
   `cc69436`), the `gh` route, `shred -u`. Unchanged.

Each can be followed on a Windows 11 PC with WSL. A password manager's
web vault is a page: it opens in a private window of Edge, Chrome or
Firefox and is gone with it. A password manager's own program on Windows
takes the paste from the same clipboard. `printf ' ' | clip.exe` is item
6's command, in the same WSL shell, and can be run again. After the last
item the key is in the environment's secret and in the password manager:
the file shredded, no editor, the clipboard overwritten after each secret
that went through it, its history off, the private window closed. The
change makes no new copy on the machine the agents use. It names one
that `cc69436` already allowed: a password manager in its own program
keeps its vault on this PC, encrypted under its master password, which
passes 5 (P5-N1) and 6 counted as away from the agents (P7-N3).

As in pass 6, the owner's Windows session while steps 2 and 3 run stays
outside the package.

### The notes of pass 6, judged on c68320a

- **P6-N1 answered.** "Or on another device" is gone, and step 3 names
  the route: the vault opened in the same private window (a web vault)
  or in its own program. Every common password manager has one of the
  two. See P7-N2 and P7-N3.
- **P6-N2 answered.** After `ANTHROPIC_API_KEY`, step 3 says to
  overwrite the clipboard again if the key went through it, then to
  close the private window.
- **P6-N3 answered.** The block of plant_strip.sh marks its cut: "...
  (the last three lines of the output: two of the four FAILED lines)".
  That agrees with pytest's short summary, which lists around0 to around3
  in order and the count last, and with pass 6's run 2 (four failed).
  See P7-N1 for where the block stands.
- **P6-N4 stated.** The report declines it: "none: outside the guide;
  the limit trusts the owner's own machine". A note may be declined;
  see P7-N4 for the reason given.
- **P6-N5 answered.** ADR-041's Consequences, the report's Limits and
  kits/seeds/README.md now say "the key on the clipboard or in its
  history", as docs/exam.md's limit does.

### New findings (must change before signing)

None. Nothing in `c68320a` breaks a goal or an acceptance point of #57
or a rule of CLAUDE.md.

### Notes

- **P7-N1.** R8, the report's order. The pass-6 paragraph and table
  stand between the pass-5 table and the output block of the pass-5
  answer (plant_strip.sh, tests3.sh), which at `cc69436` followed that
  table directly. Under "Its notes, answered in the next commit" the
  block reads as the output of the pass-6 answer, which changed no code
  and has none. The row of P6-N3 says "the plant's output above", but the
  block is below the row. Move the pass-6 paragraph and table after the
  block (then "above" holds), or head the block with a line that names
  pass 5.
- **P7-N2.** Step 3 says where the password manager's vault is opened
  only after the paste. Item 4 opens only the private window and the
  environment's page before the copy. An owner who reads in order copies
  the key first, then opens and unlocks the vault while the key waits on
  the clipboard. No copy is kept (history and clipboard tools are off),
  but the key stays on the clipboard longer than the order of item 4
  intends. Also, "and at once overwrite the clipboard." now ends with a
  full stop, two sentences before its command. Moving the sentence on the
  password manager into item 4 (open the vault there too, before the
  copy) would fix both.
- **P7-N3.** Step 3 now names a password manager "in its own program"
  as a place for the owner's copy. That program runs on this PC, so its
  vault, or the encrypted copy a synced one keeps, lies on C:, which
  every session reads through /mnt/c. Under a master password no session
  holds, that vault is no more open to an agent than an `.age` file is
  without the key. That is why passes 5 and 6 accepted it, and why this
  is a note. But two points in the texts say less than that.
  docs/exam.md's opening, ADR-041 decision 10 and kits/seeds/README.md
  say the copy is kept "away from the machine the agents use". And
  "locked by its own master password" does not exclude a vault set to
  open without it (never locked, an unlock it remembers, a key file on
  this PC). A process of the owner's Windows user may open such a vault,
  as it can open the browser's saved passwords (P5-N1). One clause would
  close this: on this PC, only a vault that opens with its master
  password alone.
- **P7-N4.** The report's reason for declining P6-N4, "the limit trusts
  the owner's own machine", is not in any text of the limit.
  docs/exam.md's "The limit, stated", ADR-041's Consequences, the
  report's Limits and kits/seeds/README.md name only GitHub's hosted
  runner, and its handling of secrets, as trusted. P6-N4's point was that
  the owner's session is not named. Declining the clause is the package's
  choice, but the reason should say "not stated" rather than cite the
  limit. Likewise docs/state/gen.md says P6-N1 to P6-N5 "are answered in
  docs/exam.md step 3 and the texts of the limit". In fact P6-N3 is
  answered in the report, and P6-N4 changed nothing.

### Verdict of pass 7

The change answers P6-N1, P6-N2, P6-N3 and P6-N5 and states its choice
on P6-N4. Read in order, each instruction of step 3 can still be
followed on a Windows 11 PC with WSL. The new ones (where the vault is
opened, the clipboard overwritten again after the API key) leave the key
nowhere on the machine the agents use beyond the password manager's
encrypted vault that passes 5 and 6 accepted. The texts of the limit
agree with step 3 and with each other. No code, test, workflow or lock
changed; ruff, the lessons check and the ASCII check pass. The notes may
follow.

This signature is for `c68320a`, on the terms of pass 6. A later commit
that only adds the clean-clone gates of the final commit to the report
and updates docs/state/gen.md, or that merges main without touching the
package's files, leaves it standing. Answers to P7-N1 and P7-N4 change
only the report and docs/state/gen.md, and leave it standing too. A
change of code, of the workflow, of docs/exam.md (P7-N2, P7-N3) or of
ADR-041 needs another pass.

Verdict: signed

## Pass 8

Reviewer: an eighth agent with a fresh context, which wrote none of the
work package and none of passes 1 to 7. Date: 2026-12-10. Commit
reviewed: `b697ca6` on `track/exam` ("exam-2: answer the notes of review
pass 7 (P7-N1 to P7-N4)"), one commit on `aede247`, which commits pass 7
alone (`git diff --stat c68320a aede247`: docs/reports/exam-2.review.md,
206 lines added). The question of this pass is narrow: does the change
`aede247..b697ca6` keep the signature of passes 6 and 7? That change
covers four files: docs/exam.md (step 3, "The limit, stated"),
docs/decisions/ADR-041.md (point E, one clause), docs/reports/exam-2.md
(the pass-6 block moved, the pass-7 table) and docs/state/gen.md; the
review file is not among them (`git diff aede247 b697ca6 --
docs/reports/exam-2.review.md` is empty). Nothing else changed: `git diff
--stat c68320a b697ca6 -- src tests .github env scripts Makefile
pyproject.toml standard PLAN.md kits` is empty, so no code, test,
workflow, lock, schema, plan or seed file. `git diff --check c68320a
b697ca6` finds nothing. origin/main (the local ref, no fetch) is an
ancestor of `b697ca6` (`git merge-base --is-ancestor`, exit 0). The
worktree was clean at `b697ca6` when the review began (`git status
--short`, Windows git) and still is, apart from this section.

The light checks ran under WSL, as root, in the worktree
(`specfirst.__file__` the worktree's), with PYTHONDONTWRITEBYTECODE=1 and
`ruff --no-cache`, so they wrote nothing into it. A first run came before
a restart of the app and of WSL; the checks ran again after it, and this
section reports that run alone. The scripts lay in a scratch folder of
the session, outside every checkout. Nothing was committed, pushed or
posted; no model was called; nothing was spent; nothing was installed; no
slot of the heavy lock was taken. No clipboard was read or written, and
no Windows setting, browser profile or file of another program was
opened. No seed, key file or secret was looked for.

### Files read, SHA-256 at b697ca6

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    fd2dc1016445f6786bdcfc9d983437cfd609bfd54d4629aae3bd30a5dcf4816f  docs/reports/exam-2.review.md (passes 6 and 7; before this section)
    979665e84c6841b05657fc582b1b6a2381421180cf1155cbeffb2384d86e2d85  docs/exam.md
    fb5133ae6630cf9628af0d0d4dfffb08964407ce5c2d80d899fa3cbd29287d42  docs/decisions/ADR-041.md (10, Consequences, E)
    97fb9947181d36f5feaf5b91abb5e13ba0e692d185232aaef2a7fdbb76b348cb  docs/reports/exam-2.md (head, the review and what changed from pass 4, For the owner, Limits)
    0ed3ac0d25d22bbac146a759aa0539138f3cba13b1d52a166c05339dedcc3100  kits/seeds/README.md
    8bca756c6a4f55226213281cfe26c5fa3b71552cf989624f19ec5b1f07bd2d17  docs/state/gen.md (the paragraph of exam-2)

CLAUDE.md and kits/seeds/README.md have pass 7's SHA-256. I also read the
whole diff `c68320a..b697ca6`. I opened no folder named reference, no
seed file of the owner's and no model API.

### What was run

1. Windows git in the worktree: the diffs and checks named above.
2. Light (light.sh, 02:20 to 02:21 UTC), each exit 0:

       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst.lessons --against origin/main
       lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
       $ make ascii
       . scripts/env.sh && python -m specfirst.asciicheck
       ASCII check: 1458 files checked, 0 with non-ASCII bytes

3. R10 of the five files the two commits changed (light.sh: bytes outside
   ASCII, CR, the last byte, a home folder): no byte outside ASCII, no
   CR, each ends with LF, no home folder.
4. Step 3's layout (light.sh: the leading spaces of docs/exam.md lines
   64-124) and its rendering (render.sh: markdown-it-py 3.0.0, Ubuntu's
   package of /usr/bin/python3, run with -I, preset "commonmark", whose
   rules for lists and fenced blocks are GitHub's). Blocks by line:

       64-123  list item 3 of the ordered list that starts at line 52
         64-74   paragraph "**The secrets** of the environment ..."
         76-81   paragraph "a. In Windows Settings, ..."
         83-92   paragraph "b. Open a private window ..."
         94-95   paragraph "c. In a WSL shell, ..."
         97-99   fence, text: clip.exe < ~/specfirst-exam.key
        101-102  paragraph "d. Paste it as the secret ..."
        104-106  fence, text: printf ' ' | clip.exe
        108-110  paragraph "e. Add `ANTHROPIC_API_KEY` ..."
        112      paragraph "f. Delete the key file:"
        114-116  fence, text: shred -u ~/specfirst-exam.key
        118-122  paragraph "A line end after the key is harmless: ..."
       124-132  list item 4

Not run (the brief): the unit tests, workflow_check, `exam check`,
`specfirst gate exam-2` and scripts/clean_clone_gate.sh. No code, test,
workflow or lock changed since `cc69436`, where pass 6 ran them.

### Step 3, rendered and read as the owner reads it

Each lettered paragraph starts at column 3, the content column of item 3
("3. "), and goes on at column 6. "a." to "f." are no list markers in
GitHub Markdown (an ordered marker is digits), so each renders as a
paragraph that begins with its letter, as intended. Each fence opens and
closes at column 6, three spaces into the item, within the 0 to 3 a fence
may have: a fenced block of item 3, not an indented code block, and its
line shows with no leading space. Item 4 follows at line 124, so the list
goes on. The list was loose before the change too (blank lines inside
items 2 and 3), so its spacing does not change.

In order, docs/exam.md lines 64-122, on a Windows 11 PC with WSL:

1. The rule: no screen a session reads, no editor, no page of the
   browser's usual window, and new, "or into any file of this PC"
   (P8-N3).
2. a. Clipboard history and its sharing off; no other program that keeps
   the clipboard. Unchanged in substance.
3. b. A private window; GitHub signed in, its "Add environment secret"
   form open; in a second tab of the same window the password manager's
   web vault, unlocked with the master password typed there. Both are
   open before the key is copied (P7-N2). A web vault in a private window
   keeps nothing on disk, and the browser's extensions are off there
   unless allowed. The step needs a password manager with a web vault
   that opens with a typed master password; an owner whose only one is a
   vault file or a program on this PC gets one first, as the text says by
   excluding the rest.
4. c. `clip.exe < ~/specfirst-exam.key` in a WSL shell: on WSL's path
   (pass 5), it prints nothing, and `~` is the home of step 2's keygen.
5. d. The paste into the secret's value and into a new item of the
   vault, then at once `printf ' ' | clip.exe`, the command now right
   after its sentence (P7-N2).
6. e. ANTHROPIC_API_KEY in the same window, the clipboard overwritten
   again if it went through it, the window closed with every tab.
7. f. `shred -u ~/specfirst-exam.key`.
8. After f: the line end, and the `gh` route, which "replaces the paste
   into the secret in d" (P8-N2).

Each instruction can be followed in that order. After f the key is in the
environment's secret and in the password manager's service, encrypted:
the key file shredded, no editor, the clipboard overwritten after each
secret that went through it and its history off, the private window and
its two tabs closed. The guide makes no copy on the machine the agents
use, and the one `c68320a` allowed (a vault program on this PC, P7-N3)
is now excluded; the manager's own sync can bring one back (P8-N1). The
owner's Windows session while steps 2 and 3 run is now a stated trust and
stays outside the package.

### The texts, side by side

- docs/exam.md's opening, ADR-041 decision 10 and kits/seeds/README.md:
  the owner's copy "away from the machine the agents use" now holds as
  step 3 b has it.
- ADR-041 point E: "its web vault, encrypted by its service, not a file
  of this PC": step 3 b, shorter (no "program", no master password typed
  each time); point E names docs/exam.md for the steps.
- "The limit, stated": no editor, the history and its sharing off, a
  private window, the clipboard overwritten at once, no agent session
  running; new, steps 2 and 3 trust the owner's own Windows session.
  Agrees with a to f.
- ADR-041's Consequences, the report's Limits and kits/seeds/README.md:
  the clipboard or its history, an editor's files, a browser's saved
  session, step 3 leaves none; GitHub's hosted runner trusted, the
  owner's session not named (P8-N5). Narrower, not contrary.
- The report's "For the owner": the key off this PC, into the secret and
  a password manager through the clipboard as step 3 says. Agrees.

### The notes of pass 7, judged on b697ca6

- **P7-N1 answered.** The pass-6 paragraph and table now follow the
  output block of the pass-5 answer (plant_strip.sh, tests3.sh), which
  again follows the pass-5 table directly, as at `cc69436`. The row of
  P6-N3 says "just above", which holds.
- **P7-N2 answered.** Step 3 is in lettered steps a to f; b opens the
  vault with GitHub's page, before the copy in c; d's "then at once
  overwrite the clipboard:" leads into its command.
- **P7-N3 answered.** Step 3 b names the password manager's web vault,
  kept encrypted by its service and opened only with a master password
  typed each time, and excludes the browser's saved passwords and a vault
  file or program on this PC; point E says the same. Both points of P7-N3
  are closed: the copy is off this PC, and a vault that opens without the
  master password is excluded. See P8-N1 for a sync of the same vault.
- **P7-N4 answered.** "The limit, stated" now says that steps 2 and 3
  trust the owner's own Windows session, so P6-N4 is answered rather than
  declined, and the report's row of P6-N4 says so. That row's "pass 7
  (P7-N4) asked for the limit to say it" is loose: P7-N4 asked only that
  the reason not cite the limit, and stating the trust is one of the two
  ways. docs/state/gen.md names where pass 6's notes went (step 3, the
  texts of the limit and the report); for pass 7's it repeats the slip
  (P8-N4).

### New findings (must change before signing)

None. Nothing in `b697ca6` breaks a goal or an acceptance point of #57
or a rule of CLAUDE.md.

### Notes

- **P8-N1.** A password manager's web vault is seldom its only client. If
  its browser extension or program is also signed in on this PC (in the
  usual window's profile, or a desktop app), the new item reaches it by
  sync and lies on C: in that client's cache. Under a client that also
  opens only with the typed master password, that is the encrypted copy
  pass 7 accepted; under one set never to lock, to unlock with a PIN, or
  to remember its unlock, a process of the owner's Windows user may open
  it, which is P7-N3's point again. Step 3 b's "which opens only with a
  master password the owner types each time" covers this if read as said
  of the vault on every device, but the owner may read it of the web
  vault in the private window alone, and "not a vault file or program on
  this PC" may read as "do not use the program for this step". One clause
  would settle it: no client of that vault on this PC, or only one that
  opens with the typed master password alone.
- **P8-N2.** The `gh` route comes after f. At `c68320a` it stood before
  "Then delete the key file"; now an owner who reads in order and has
  `gh` meets it after the key file is shredded, when `gh secret set ... <
  <the key file>` has nothing to read. Nothing is lost (a to f is whole
  without it), but the alternative cannot be used in the order given.
  Moving the paragraph into d, or before f, would fix it.
- **P8-N3.** Step 3's opening now says the key never goes "into any file
  of this PC", but step 2 has just put it into ~/specfirst-exam.key, which
  c reads and f deletes (WSL's disk is itself a file of this PC). "Any
  other file of this PC" says what is meant.
- **P8-N4.** R8, how the change is described. The report heads the
  pass-7 table "pass 8 reviews docs/exam.md step 3 alone", and
  docs/state/gen.md says pass 7's notes "are answered in step 3 ... and
  'The limit, stated', which pass 8 reviews alone". The change also moves
  a block of the report (P7-N1), changes ADR-041 point E (P7-N3) and
  gen.md, and this pass reviewed them all. It is the slip P7-N4 named for
  P6-N3.
- **P8-N5.** The trust in the owner's Windows session is stated in
  docs/exam.md alone. ADR-041's Consequences, the report's Limits and
  kits/seeds/README.md still name only GitHub's hosted runner as trusted
  (the README points to "The limit, stated"). Narrower, not wrong, as
  P6-N5 was; it may stay.

### Verdict of pass 8

The change answers P7-N1, P7-N2, P7-N3 and P7-N4. Step 3, now lettered a
to f, renders as intended in GitHub Markdown: eight paragraphs and three
fenced blocks inside list item 3, then item 4. Read in order, each
instruction can be followed on a Windows 11 PC with WSL (the `gh`
alternative only if read before f, P8-N2), and the whole leaves the
private key nowhere on the machine the agents use: the owner's copy is
now a web vault, off this PC, but for a sync the text does not name
(P8-N1). The texts of the limit, decision 10, point E and its
Consequences, the README and the report agree with step 3 and with each
other. No code, test, workflow or lock changed; ruff, the lessons check
and the ASCII check pass. The notes may follow.

This signature is for `b697ca6`, on the terms of passes 6 and 7. A later
commit that only adds the clean-clone gates of the final commit to the
report and updates docs/state/gen.md, or that merges main without
touching the package's files, leaves it standing; so does an answer to
P8-N4 alone. A change of code, of the workflow, of docs/exam.md (P8-N1,
P8-N2, P8-N3) or of ADR-041 (P8-N5) needs another pass.

Verdict: signed

## Pass 9

Reviewer: a ninth agent with a fresh context, which wrote none of the
work package and none of passes 1 to 8. Date: 2026-12-10. Commit
reviewed: `1085a7f` on `track/exam` ("exam-2: answer the notes of review
pass 8 (P8-N1 to P8-N5)"), one commit on `d6c3994`, which commits pass 8
alone (`git diff --stat b697ca6 d6c3994`: docs/reports/exam-2.review.md,
245 lines added). The question of this pass is narrow: does the change
`d6c3994..1085a7f` keep the signature of passes 6 to 8? That change
covers five files: docs/exam.md (step 3: its opening, b, d and the line
after f), docs/decisions/ADR-041.md (the limit in Consequences, one
clause), docs/reports/exam-2.md (the row of P6-N4, the head of the
pass-7 table, the pass-8 paragraph and table, Limits), docs/state/gen.md
and kits/seeds/README.md (the limit, one clause); the review file is not
among them (`git diff --stat d6c3994 1085a7f --
docs/reports/exam-2.review.md` is empty). `git diff --stat b697ca6
1085a7f -- src tests .github env scripts Makefile pyproject.toml standard
PLAN.md kits r` lists kits/seeds/README.md alone (2 lines added, 1
removed): no code, test, workflow, lock, schema, plan, index or `.age`
file changed. `git diff --check b697ca6 1085a7f` finds nothing.
origin/main (the local ref, no fetch) is an ancestor of `1085a7f` (`git
merge-base --is-ancestor`, exit 0). The worktree was clean at `1085a7f`
when the review began (`git status --short`, Windows git) and still is,
apart from this section.

The light checks ran under WSL, as root, in the worktree
(`specfirst.__file__` the worktree's), with PYTHONDONTWRITEBYTECODE=1 and
`ruff --no-cache`, so they wrote nothing into it. The scripts lay in a
scratch folder of the session, outside every checkout. Nothing was
committed, pushed or posted; no model was called; nothing was spent;
nothing was installed; no slot of the heavy lock was taken. No clipboard
was read or written, and no Windows setting, browser profile or file of
another program was opened. No seed, key file or secret was looked for.

### Files read, SHA-256 at 1085a7f

    2488ff221543fcafd17aa04c68e38e160e7760b885f4ead910ee25f0cbb44692  CLAUDE.md
    7a2ef6de9ffd53615e9fa95fc1ae40834d2d8213c8ca1346826190d2d7b461cf  docs/reports/exam-2.review.md (pass 8; P4-N4, P7-N3, P7-N4; before this section)
    6f2fdb311633001bc81e2533c2c4d08519a4a2a4d7acd801adcc26aea93c03b9  docs/exam.md
    a9437f454d7aef500a77355bcb042e2c07436f16ded3b31d86856120db53514f  docs/decisions/ADR-041.md (Consequences, E)
    5ccc7b843f3d1a690bd5ad34de7335a6bb54c405239ec5011133974537d1b0c6  docs/reports/exam-2.md (head, acceptance points, the review from the pass-5 table on, For the owner, Limits)
    f91a54e770f10840d40a0a2b7d650025f51e224ff70c0847a8f26b86565e551e  kits/seeds/README.md
    9f9da6b21b33df6c3b29c47d9cb11feb1b6ca5aea750c8795cc162e83ec25a33  docs/state/gen.md (the paragraph of exam-2)

CLAUDE.md has pass 8's SHA-256. I also read the whole diff
`b697ca6..1085a7f`. I opened no folder named reference, no seed file of
the owner's and no model API.

### What was run

1. Windows git in the worktree: the diffs and checks named above.
2. Light (light.sh, 02:28 to 02:29 UTC), each exit 0:

       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst.lessons --against origin/main
       lessons: 154 rows, numbered 1 to 154, and none of the new ones is on origin/main
       $ make ascii
       . scripts/env.sh && python -m specfirst.asciicheck
       ASCII check: 1458 files checked, 0 with non-ASCII bytes

3. R10 of the five files the commit changed (light.sh: bytes outside
   ASCII, CR, the last byte, a home folder): no byte outside ASCII, no
   CR, each ends with LF, no home folder.
4. Step 3's layout (light.sh: the leading spaces of docs/exam.md lines
   64-129) and its rendering (render.sh: markdown-it-py 3.0.0, Ubuntu's
   package python3-markdown-it 3.0.0-2 of /usr/bin/python3, run with -I,
   preset "commonmark"). Blocks by line:

       64-128  list item 3 of the ordered list that starts at line 52
         64-74   paragraph "**The secrets** of the environment ..."
         76-81   paragraph "a. In Windows Settings, ..."
         83-95   paragraph "b. Open a private window ..."
         97-98   paragraph "c. In a WSL shell, ..."
        100-102  fence, text: clip.exe < ~/specfirst-exam.key
        104-105  paragraph "d. Paste it as the secret ..."
        107-109  fence, text: printf ' ' | clip.exe
        111-115  paragraph "Where GitHub's CLI is installed ..."
        117-119  paragraph "e. Add `ANTHROPIC_API_KEY` ..."
        121      paragraph "f. Delete the key file:"
        123-125  fence, text: shred -u ~/specfirst-exam.key
        127      paragraph "A line end after the key is harmless: ..."
       129-137  list item 4

5. tools.sh: no `gh` and no `gh.exe` on WSL's path (as step 3 d says);
   no cmark or pandoc to render with.

Not run (the brief): the unit tests, workflow_check, `exam check`,
`specfirst gate exam-2` and scripts/clean_clone_gate.sh. No code, test,
workflow or lock changed since `b697ca6` (above), nor, by passes 7 and
8, since `cc69436`, where pass 6 ran them.

### Step 3, rendered and read as the owner reads it

As in pass 8, each lettered paragraph starts at column 3, the content
column of item 3, and goes on at column 6; "a." to "f." are no list
markers, so each renders as a paragraph that begins with its letter.
Each fence opens and closes at column 6, a fenced block of item 3. The
moved paragraph of the `gh` route (lines 111-115) starts at column 6,
three spaces into the item, one short of an indented code block: a
paragraph of item 3 after d's fence, so it reads as part of d. Its code
span runs over a line end (lines 112-113); markdown-it-py keeps the
three extra spaces of line 113 inside the span ("<    ~/..."), where
CommonMark's paragraph rule strips a line's leading spaces; bash reads
either alike. Item 4 follows at line 129. Item 3 now holds nine
paragraphs and three fenced blocks (pass 8: eight and three).

In order, docs/exam.md lines 64-127, on a Windows 11 PC with WSL:

1. The rule: no screen a session reads, no editor, no page of the
   browser's usual window, "or into any other file of this PC" (P8-N3):
   the key file of step 2 is no longer caught by it.
2. a. Unchanged.
3. b. A private window; GitHub's "Add environment secret" form; the web
   vault in a second tab. The copy is "not a vault kept in a file of
   this PC", and a client of the same vault signed in on this PC (an
   extension, a program) is signed out first, unless it locks and opens
   only with the typed master password (no PIN, no remembered unlock)
   (P8-N1). The owner can do this before c: see which clients are signed
   in and how each unlocks. Signed out, a client gets no copy of the new
   item while step 3 runs; one that opens only with the typed master
   password keeps an encrypted copy on C:, the copy passes 7 and 8
   accepted.
4. c. Unchanged.
5. d. The paste into the secret and into the vault, the clipboard
   overwritten at once; then the `gh` route, now inside d and before f
   (P8-N2). Where gh runs with the owner's login it reads the key file,
   which still exists, and sets the secret instead of the paste. An
   owner who reads in order meets it after the paste; run then, it sets
   the same value again, so nothing breaks. See P9-N2 for the shell.
6. e. Unchanged.
7. f. Unchanged.
8. After f: the line end alone.

Each instruction can be followed in that order. After f the key is in
the environment's secret and in the password manager's service,
encrypted: the key file shredded, no editor, the clipboard overwritten
after each secret that went through it and its history off, the private
window and its two tabs closed, and each client of the vault on this PC
signed out or locked under the typed master password. The guide makes
no copy on the machine the agents use beyond the encrypted one passes 7
and 8 accepted; a client signed in again after step 3 is P9-N1. The
`gh` route reads the key file in place and writes nothing.

### The texts, side by side

- "The limit, stated" (unchanged): steps 2 and 3 trust the owner's own
  Windows session while they run.
- ADR-041's Consequences, the report's Limits and kits/seeds/README.md
  now name that trust after GitHub's hosted runner (P8-N5), in the same
  words; the README still points to "The limit, stated". They agree with
  docs/exam.md and with each other.
- ADR-041 point E (unchanged): "its web vault, encrypted by its service,
  not a file of this PC": agrees with b's "not a vault kept in a file of
  this PC"; it does not name b's clause on clients (P9-N3).
- The report's "For the owner" (unchanged): the key off this PC, into
  the secret and a password manager as step 3 says. Agrees, as far as
  P9-N3 goes.
- The report's pass-8 table and gen.md name what `1085a7f` changed and
  where.

### The notes of pass 8, judged on 1085a7f

- **P8-N1 answered.** Step 3 b says a client of the vault signed in on
  this PC would sync the new item to a file on C:, so sign it out first,
  unless it locks and opens only with the typed master password (no
  PIN, no remembered unlock). That is the clause pass 8 asked for ("no
  client of that vault on this PC, or only one that opens with the typed
  master password alone"), said as a step. "Not a vault file or program
  on this PC" is now "not a vault kept in a file of this PC": the
  program is no longer excluded outright but held to the same lock. See
  P9-N1 for after step 3.
- **P8-N2 answered.** The paragraph now stands in d, after its fence and
  before e and f, and its command reads `~/specfirst-exam.key`, which
  exists until f. See P9-N2.
- **P8-N3 answered.** "Any other file of this PC".
- **P8-N4 answered.** The report heads the pass-7 table "pass 8 reviews
  that change: docs/exam.md step 3 and "The limit, stated", ADR-041
  point E, the report's order and docs/state/gen.md": every file of
  `aede247..b697ca6`, as pass 8 listed them. gen.md says pass 7's notes
  are answered in step 3, "The limit, stated", ADR-041 point E, the
  report's order and gen.md, and pass 8's in step 3, the texts of the
  limit, the report and gen.md, which is where `1085a7f` answers them.
  The row of P6-N4 now says "whose reason pass 7 (P7-N4) found in no
  text of the limit", which is what P7-N4 says.
- **P8-N5 answered.** ADR-041's Consequences, the report's Limits and
  kits/seeds/README.md state that steps 2 and 3 trust the owner's own
  Windows session, as "The limit, stated" does.

### New findings (must change before signing)

None. Nothing in `1085a7f` breaks a goal or an acceptance point of #57
or a rule of CLAUDE.md. The one place where the change makes an
instruction work in fewer places (P9-N2) is the optional `gh` route,
and there it stops before anything is read or set.

### Notes

- **P9-N1.** Step 3 b says to sign a client out "first", which holds
  while step 3 runs. Its own reason, that a client signed in on this PC
  syncs the item to a file on C:, holds as long as the vault holds the
  key: a client the owner signs in again after step 3, or sets up later,
  with a PIN or a remembered unlock, brings back P7-N3's point (a
  process of the owner's Windows user, and so a session that reads
  /mnt/c, may open its cache) once the guide is done. The opening's
  copy "away from the machine the agents use" covers it if read as
  standing, but b reads as a step. "Sign it out and keep it out", or
  "on this PC, sign in only a client that locks and opens only with the
  typed master password", would say so. A note, as P8-N1 was: the change
  narrows that gap and gives its reason.
- **P9-N2.** The `gh` route's path. At `b697ca6` it read `< <the key
  file>`; now `< ~/specfirst-exam.key`, right in WSL's bash, where step
  2 wrote the file. But the text says gh "is not in WSL on this PC"
  (tools.sh agrees) and adds "in bash (Windows PowerShell 5.1 has no
  `<`)", the answer to P4-N4, which was about a gh that is a Windows
  program. On this PC that bash is Git Bash, whose `~` is the Windows
  home folder: the redirect finds no file, bash says "No such file or
  directory" and gh does not run, so nothing is set and the paste of d
  stands. Naming the shell (where gh runs in the same bash as step 2),
  or keeping a placeholder for the path, would fix it. Outside a
  checkout `gh secret set` also needs `--repo` to know the repository,
  as before the change.
- **P9-N3.** Step 3 b now lets an encrypted copy of the key lie on C:,
  in the cache of a client that opens only with the typed master
  password, as passes 7 and 8 accepted. Some texts say less than that:
  step 3's opening ("never ... into any other file of this PC"),
  ADR-041 point E ("not a file of this PC"), the report's "For the
  owner" ("Keep the key and the seeds off this PC"), and docs/exam.md's
  opening and kits/seeds/README.md ("away from the machine the agents
  use"). They agree with b only if the key inside such a vault counts as
  no key on this PC. One clause, in b or in "The limit, stated", would
  say so; it is the point P7-N3 made of the vault program, back through
  the answer to P8-N1.

### Verdict of pass 9

The change answers P8-N1 to P8-N5. Step 3 renders as intended in GitHub
Markdown: nine paragraphs (six of them lettered a to f) and three fenced
blocks inside list item 3, then item 4. Read in order, each instruction
can be followed on a Windows 11 PC with WSL (the `gh` alternative where
gh runs in the bash that holds the key file, P9-N2), and the whole
leaves the private key nowhere on the machine the agents use beyond the
encrypted copy passes 7 and 8 accepted, now held to a stated lock (P9-N1
for a later sign-in). The texts of the limit agree with step 3 and with
each other (P9-N3 for how they put it). No code, test, workflow or lock
changed; ruff, the lessons check and the ASCII check pass. The notes may
follow.

This signature is for `1085a7f`, on the terms of passes 6 to 8. A later
commit that only adds the clean-clone gates of the final commit to the
report and updates docs/state/gen.md, or that merges main without
touching the package's files, leaves it standing. A change of code, of
the workflow, of docs/exam.md (P9-N1, P9-N2, P9-N3) or of ADR-041
(P9-N3) needs another pass.

Verdict: signed

## Pass 10 (the merge of main a9f80b1)

Reviewer: a fresh context (rule R7), asked by the base session; the
same reviewer wrote pass 4 of docs/reports/exam-1.review.md on the same
commits. Date: 2026-12-11. Commits reviewed, on `track/exam` at
`261c553`: the merge `25bcb8f` (parents `7d95e11`, the branch at pass 9's
signature, and `a9f80b1`, main: catalog-4a, methods #32, ops' four slots,
read-3a; merge base `a257938`) and `261c553` (exam-1's provenance file of
catalog@4, no file of exam-2). Pass 9 left its signature standing for "a
later commit ... that merges main without touching the package's files";
this merge changes package files (main's src/), and while it changes
none of exam-2's files, it changes what they do (P10-F1). Read in the
worktree; nothing written into it but this section and pass 4 of
docs/reports/exam-1.review.md; nothing committed. No `specfirst gate`,
no clean clone, no model, no spend; no seed file opened; no key of the
owner's handled (the probe of run 3 draws no key: it writes the gate's
throwaway dev kits without the encryption).

### Files read, SHA-256 at 261c553

    5ba35b3ab46002e865b2cbff8a2f2b27ac7099c971d44b88bed5e1a2ec0eeecf  src/specfirst/exam/job.py
    4b717b193b3ec8f17db549903389bab205dc80820e90c8715cd885ca05924a3b  src/specfirst/exam/sealgate.py
    77469c5c9a7590f818dcca07a6d23fd7de12c4b69a07391dbf80e29cba98c34e  src/specfirst/exam/workflow.py
    075ead27b4915423213f1dece37bf20e9e239e9a0b2f25a6d13c7d730f179c7d  src/specfirst/score/rounds.py
    ea5d78a9b897876375a5f3dccdb06e71d351130b1a38a7ff7d82f6fb57f18cd4  tests/unit/test_rounds.py
    047c0b9bb74c06ed77849b64988dff552b4a183ba66dfc5f8c7969df02b4a16e  src/specfirst/harness/api.py
    635eb9796f63472163fb7d49810d8f93c9c51fa2684caf9c19179c1e60cbbbce  src/specfirst/harness/ledger.py
    0b798752d6eee07751674064a57c9a26ca2a1a95834594213eda139791eee132  src/specfirst/harness/task.py
    ffe688f2b795f1b4609e87fd10fec3744847bdcb8423dece967e994bb9380b27  src/specfirst/harness/workflow.py
    6f2fdb311633001bc81e2533c2c4d08519a4a2a4d7acd801adcc26aea93c03b9  docs/exam.md
    ae52c7a59c9a5829e0db1ccd75481c57664434424368112bf52c0e9467804895  docs/decisions/ADR-038.md
    a9437f454d7aef500a77355bcb042e2c07436f16ded3b31d86856120db53514f  docs/decisions/ADR-041.md
    dc35b9f0127248ccce361a8c36ce2e94db04f4793fc4b919d1084bd979f294d8  docs/reports/exam-2.md
    4789c601db6795d90df2c3db1326c8ac4d1ff7b18f73c94043eed0bdb0abc3ea  docs/state/gen.md
    a0b19a4f022c47e6a8583a7b1f78ea23640a5bbe89dcae87ed75e9944cbbed58  docs/state/exam.md
    fbb9f8ba0ce42cfd42f4fd0ce1451bf1766141dfda85b44a6017eab6a01d3915  tests/unit/test_api.py
    4f8a94557cea94e9069b4ef7f4b39f3f55a35564f78f2d7148c9611109003ac2  docs/reports/exam-2.review.md (before this section)
    e8cc50ab0483255b6ce1bb21b211b31f9ccca525845b7f48fa093495496cce42  src/specfirst/gates.py
    edbe441e2e4c2a9dd4ca9c9a65b6d49b3a3dc650d5986a8d5c9c36986400f98b  CLAUDE.md
    ba8f8efdb74ae3520583639c3fc9b0b51a2beccd703a74ac626a1102c8fe2fa3  CHANGELOG.md
    81fdfad9b49c44809776c68b8cb118bb2fd3d845715990a90724c3251e544719  docs/lessons.md
    2a9ae50483b8bed79860b7178097d0ed6aa3b1f81ea54eafea4c3faca236599d  env/engines.json

Also read: the diffs `a257938..a9f80b1` of harness/workflow.py and
harness/ledger.py, and `7d95e11..25bcb8f` of score/rounds.py and
tests/unit/test_rounds.py.

### What was run (WSL, in the worktree; scratch outside it)

1. `ruff check .`: all checks passed. `pytest -q tests/unit/test_provenance.py
   tests/unit/test_gates.py tests/unit/test_release.py
   tests/unit/test_exam_job.py`: `117 passed in 28.92s`.
   `python -m specfirst.release check`: holds. `python -m specfirst.lessons
   --against a9f80b1`: 179 rows, none of the new ones on a9f80b1.
   `specfirst engines manifest --check`: the manifest of the checkout.
2. The three-way probe of the conflicted files (pass 4 of
   exam-1.review.md, run 5): gates.py keeps the gate exam-2 and `_exam2`
   whole beside read-3a; CLAUDE.md keeps the `exam ...` commands after
   read-3a's text; CHANGELOG.md keeps the line "For held-out kits ...";
   exam-2's lessons 151 to 154 are 176 to 179, their texts byte-equal;
   env/engines.json has one superseded entry, env/requirements.lock
   (pyrage), `by` the checkout's lock.
3. Under `python -m specfirst.resources hold review-m4-job`: a probe that
   does what the gate's check "the job" does, without the key: kits 5, 7,
   15, 16 and 17 of `sealgate.DEV` written as `exam kits` writes them
   (`genkits.generate`, `with_r=False`), `job.run_round` through
   `sealgate._replies` (the planted API: no model, nothing spent),
   `job.record_round`, all in /tmp, removed after. Waited 29 min for a
   slot, ran about 12 min:

        kits: 5 ['dev']
        exam: round: 5 runs, 5 scored, 0 failed, 0 not started; USD 0.00 of a cap of USD 10.00
        run.json files: 5 api.json files: 0
          adapter: api | inputs.selection: docs | units named: ['mod-ae-emergence',
          'mod-populations', 'mod-treatment', 'tfl-ae-summary'] | provenance: fresh
        exam: record: mod-ae-emergence, round 1: 5 kits, 1 lines, 0 runs left out; the content check passed
        exam: record: mod-populations, round 1: 5 kits, 1 lines, 0 runs left out; the content check passed
        exam: record: mod-treatment, round 1: 5 kits, 1 lines, 0 runs left out; the content check passed
        exam: record: tfl-ae-summary, round 1: 5 kits, 1 lines, 0 runs left out; the content check passed
          (each record: set_unknown 0)
        job.SEALED_WAITS: ADR-037, decision 13
        the gate's check 'the job' would say: FAILS: a record scores the API reader's runs:
          lift job.SEALED_WAITS
        removed /tmp/review-m4-job-... exists: False

### Checks

- What exam-2 calls of main's code keeps its form: `ledger.run_round`
  takes the job's call (eight positional arguments and `transport=`) as
  before (main adds `conditions` and `repeats` at the end); the cap rule
  `ledger.may_start` is the same but for rounding (`round(spent +
  reserve, 6)`), and a round now stops at the first run the cap
  refuses (read-3a, K5), which the job counts as not started and fails,
  as docs/exam.md step 6 says. exam/workflow.py imports from
  harness/workflow.py only names the merge did not change (CHECKOUT,
  EXPRESSION, HANDED_ON, HOSTED, LIVE_IF, PINNED, READ_ONLY, SECRETS,
  UPLOAD, `_environment`, `_words`); main's new LIVE_SCRIPT, LIVE_ENV and
  key-step rules (G2) are the reader's workflow's, and exam.yml has its
  own (P2-F1).
- What changed: read-3a carries out ADR-037, decision 13 (ADR-038,
  decision 3): `api.json` is gone, an API run writes `run.json`, record
  version 2, with `inputs.selection`, `units`, `core` and `machine`
  (main's test_api.py holds `rec["inputs"]["selection"] == "docs"`), and
  `rounds._record_of` reads `run.json` only. `rounds.make` leaves a run
  out as `set_unknown` only when it names no selection. So the runs of
  the exam's job are no longer `set_unknown`: P10-F1.

### Findings (must change)

#### P10-F1. The wait of sealed exams is over by the merge, and nothing says so

`job.SEALED_WAITS = "ADR-037, decision 13"` refuses a sealed exam until
"the API reader's run record names its input selection". The merge
brings that change (above). ADR-041 decision 14 says what follows: "The
gate exam-2 holds the flag to the records of its dev round: once they
score a line, the flag must go, and while they score none, it must
stay." The probe (run 3) does the check's dev round on `261c553`: the five
API runs write `run.json` with `inputs.selection: docs`, no run is
`set_unknown`, and each of the four records scores one line (exam-2's
report, before the merge: "0 lines, left out 5 (set_unknown 5)"). So on
`261c553` the gate exam-2's check "the job" fails
by its own rule ("a record scores the API reader's runs: lift
job.SEALED_WAITS"), and every text that states the limit is out of date:
docs/exam.md step 6 ("Run no sealed exam before ADR-037 decision 13 is
on main ... a dev or test exam spends its cap for counts of runs only")
and "The limit, stated" (`api.json`, `set_unknown`); ADR-041 decisions 14
and 16; docs/reports/exam-2.md (the gate's output, lines 113 to 121 and
167 to 171, and Limits, lines 470 to 480); the docstring of job.py (lines
28 to 31) and `job.WAITS`. docs/state/gen.md (lines 635 to 637 and 647)
says the same, but its section "exam" stays as written (docs/state/exam.md,
lines 7 to 9), so the new state belongs in docs/state/exam.md. That file
(line 60) lists "ADR-037 decision 13 (read track) lifts
`job.SEALED_WAITS`" as a follow-up, and docs/exam.md (line 314) gives the
lifting to the read track; read-3a did not touch exam's files, so the
follow-up falls due with this merge, on this branch. The light
tests do not see it: test_exam_job.py asserts `job.SEALED_WAITS` and
passes.

Lifting the flag is not only a constant: it opens the one sealed exam of
a freeze. Decision 16 names what then becomes possible and was waiting
(review N9: hold a sealed round's unit hashes to those of the freeze
tag's commit, now that an API run names them; P2-N5: the gate runs a
sealed round and holds the next exam of its freeze to its records).

Fix: either lift `job.SEALED_WAITS` (None), with the gate's refusal plant
"a sealed exam while a record scores no API run" and test_exam_job.py's
assertion changed, the texts above brought to the new state, and the
gate's check of the job run on a sealed round as decision 16 foresees;
or, if the base session wants sealed exams to wait for N9, give the flag
that reason, change the gate's rule of decision 14 to it, and say so in
the same texts. Which of the two is the base session's (and the owner's,
as it opens the sealed exam); the merge cannot stay as it is, since the
gate exam-2 fails on it.

#### P10-F2. Texts cite exam-2's lessons by their old numbers

After the renumbering 149 to 154 -> 174 to 179, main's lessons 151 to 154
are issue-32's (the engines manifest, a heavy slot, waiting flocks, a
gate before a merge). Stale: docs/reports/exam-2.md line 214 ("lesson
151", now 176), lines 270 and 271 ("Lessons 152 ... and 153", now 177 and
178), line 315 ("lesson 154", now 179). docs/state/gen.md line 655
("Lessons 151 to 153", now 176 to 178) and line 658 ("lesson 154", now
179) are in the section "exam", which stays as written. The merge's own
message cites "lesson 151" for main's lesson, which is right. Passes 3
and 4 of this file cite "lesson 153" (line 1197) and "Lesson 154" (line
1591) as they were then; read them as 178 and 179. Fix: renumber the
references in docs/reports/exam-2.md, and let docs/state/exam.md say once
that exam's lessons 149 to 154 are 174 to 179 from `25bcb8f` on (for
gen.md and the earlier passes).

### Notes (not blocking)

- **P10-N1.** read-3a's `run repeats` scores units over kits without a
  seen count; it is exam-1's rule (pass 4 of exam-1.review.md, P4-F3).
  The round records of the job keep their `seen` per line.
- **P10-N2.** docs/exam.md step 6 asks for a cap the owner approved;
  with read-3a a round stops at the first run the cap refuses, so a cap
  that leaves no reserve for the last kit fails the job after spending
  on the others. The text already says a run held back fails the job; it
  could say that the cap should cover all the kits of the seed with the
  reserve (the bound of one request) on top.
- **P10-N3.** CLAUDE.md now says, in one line, "every score line carries
  [provenance]" (read-3a) and describes `specfirst exam ... holds its log
  to counts`; the exam's log prints no score line and so names no
  provenance, which is right for counts only. No change asked.

### What the signature would cover

The merge `25bcb8f` as it bears on exam-2's code, workflow and texts, and
`261c553` (no file of exam-2). Not the clean-clone gates, nor the
author's `make test` on `261c553` (queued).

Verdict (pass 10): not signed

## Pass 11 (the lift of the wait and N9, fail closed)

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work package and none of passes 1 to 10, and wrote pass 5 of
docs/reports/exam-1.review.md on the same commits. Date: 2026-12-11.
Commits reviewed on `track/exam`: `7549560` (ADR-041, the amendment of
2026-12-11, text only) and `57d2cd0` (the amendment's final text, with
`specfirst.exam.freeze`, the job, the gate, the tests and the documents).
Between `261c553` (pass 10) and them lies `c1216c9`, the merge of main
`8f37da8` (docs and four records of standard/BACKLOG.yaml, no conflict, no
file of exam-2). The worktree was clean at `57d2cd0` (Windows git). The
checks ran under WSL in the worktree with PYTHONDONTWRITEBYTECODE=1 and
`ruff --no-cache`; the scripts lay in a scratch folder of the session,
outside every checkout; scratch repositories and output went to /tmp and
were removed; every scratch git ran with no GIT_* variable of the caller.
Nothing was written into the worktree but this section and pass 5 of
exam-1; nothing committed, pushed or posted. No `specfirst gate`, no clean
clone, no model, no spend; no seed file opened, no key made or drawn, no
kit written. A probe of a whole sealed round asked for a slot of the
heavy lock and never got one (run 9).

### Files read, SHA-256 at 57d2cd0

    689ae0d476bba16fd4713d16b575480eaca1bc2e7516bd50b3ab84265c84aea8  src/specfirst/exam/freeze.py
    d23146687850c96b600da4f7edd706727c4015e8f6171736e29762c746e8e127  src/specfirst/exam/job.py
    60a7ceef860a6bbd781832e40d2b7fad1fe62fd296edf83b54b322bfd70dc0c6  src/specfirst/exam/sealgate.py
    77469c5c9a7590f818dcca07a6d23fd7de12c4b69a07391dbf80e29cba98c34e  src/specfirst/exam/workflow.py
    63e5f27d1a09e371d3534e3ffae04f76795eaf7b397830d60a36a0f54e58b789  src/specfirst/exam/seeds.py
    3c686960bc906346cbadb0c9b785e8b9ab8f96ebaaa754ead8ea86c659b136b7  src/specfirst/harness/units.py
    075ead27b4915423213f1dece37bf20e9e239e9a0b2f25a6d13c7d730f179c7d  src/specfirst/score/rounds.py
    9cb5b15643abf4f291f7be77892b174bdddf02d12f3ec5d19dba5dba59ce6f83  src/specfirst/paths.py
    737543622cdcd51326ed146a15f7a122ce8a5d9ddafbcc7589d0a19cce692807  src/specfirst/gates.py
    9c2183017a2c033def03c92bae2f69afe1947fac318c0c85eabdba8aa0153829  src/specfirst/gen/kits.py
    35492615e2aabbd269d4c9855a6b62ba832532db9d001d2988ae0e03c833112d  src/specfirst/compile/versions.py
    b8fb7a730315d1b5485a6822a01d67e6611ac7bf8031bac2df2cb1466beab15b  tests/unit/test_exam_freeze.py
    cf796d04ed082618e7852fe78c4d48a0d89aff8c7990dece15937d95ae34ce95  tests/unit/test_exam_job.py
    07f4248cb358fef74947a0db8f0b5f2366817a971dc3742d3243aa5ae3ca1a6a  .github/workflows/exam.yml
    368e869e0be706786234b8e3e766755e2462cb63513e0e0e7abf9563899beec1  docs/exam.md
    a5fa3e2c6d1070e977e701312152fbeedcd7c0dab38fefc52e36a2c0b71ffc48  docs/decisions/ADR-041.md
    dd74af5d523fd40320140e6e0424dac0e78f55857b2364f704edb22b583783df  docs/reports/exam-2.md
    d50028e063e9b1a525f9761ee360e6c7d80a1f2b8de75ee6f886569d0d2f7da2  docs/state/exam.md
    6956c338da6413b7567fe0b92976ef5cf110f92869a673b9ef2da6aff97012c8  docs/lessons.md
    25777155fd0ff68d04bd5e9a1dc57f74362b8841aa2e27fcfce5e9585c2b49ba  CHANGELOG.md
    86e8e21bd0e1106da0246a4d612de0449b9258076e55890ee059cf8eb13076b3  CLAUDE.md
    e041864ada8cd9fffa39049d5315918963b81cf41a2b47f9f526a6304fbc674b  pyproject.toml
    74cd89692b14cfc19d45fb32ef5798ab760dae8461943c867b230c54f8e8ea58  .gitignore
    5d921570fe00b83d772a261e9fb4ddbd9eaaed5f77fe2c55cea9bb090b81587f  .gitattributes
    73ba0cdcea9834d6698075f95dc6fb8c2f9ac1f9590e38418eb93d585923ff34  docs/reports/exam-2.review.md (before this section)

Also read: the whole diff `c1216c9..57d2cd0` and `261c553..7549560`
(Windows git), `7549560..57d2cd0` of ADR-041, and `git ls-files -s` (no
symlink, mode 120000, in the repository).

### What was run

1. Light checks (WSL, 15:23 to 15:25 UTC), each in the worktree: `ruff
   check --no-cache .` (all checks passed), `python -m
   specfirst.release check` (holds), `python -m specfirst.asciicheck`
   (1751 files, 0 with non-ASCII bytes), `pytest -q -p no:cacheprovider
   tests/unit/test_exam_job.py tests/unit/test_repeats.py
   tests/unit/test_gates.py` (91 passed in 7.73s), and:

       $ specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
       $ specfirst exam check
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: ok
       $ python -m specfirst.lessons --against origin/main     (exit 1: main moved, P11-N6)

2. `pytest -q -p no:cacheprovider tests/unit/test_exam_freeze.py` (15:29
   to 15:35 UTC): `10 passed in 355.15s (0:05:55)`.
3. `freeze.held` and `_left_by_a_tool` on names (probe, read only):

       pyproject.toml: held, part pyproject.toml
       setup.py, setup.cfg, MANIFEST.in, specfirst.py, yaml.py, pip.py,
       sitecustomize.py, .gitattributes, .gitignore, Makefile, README.md: not held
       Docs/x.py, KITS/x.py: held, part "another part of the code"
       docs/x.py, .github/actions/a/action.yml, .github/workflows/exam.yaml: not held
       .venv/lib/python3.12/site-packages/evil.pth: held, part "another part of the code"
         (not left by a tool: only /.venv/ in .gitignore keeps it out)

4. `python -m` and the working folder (probe; a folder of /tmp as the
   working folder, the checkout's venv and editable install):

       a yaml.py there:     python -m specfirst exam workflow       -> exit 7, "SHADOWED: a yaml.py of the working folder ran"
       the same with -P:    python -P -m specfirst exam workflow    -> exit 0, the workflow check's line
       a specfirst.py there, printing one line:
                            python -m specfirst exam kits x         -> exit 0, "exam: the code is that of the freeze catalog-4"

5. setuptools 84.2.1 (env/requirements.lock), read with `inspect`:
   `setuptools.build_meta._BuildMetaBackend.run_setup` reads `setup.py`
   of the project folder and `exec()`s it; with no file it runs the
   default `from setuptools import setup; setup()`.
6. Scratch repositories in /tmp (probe; `freeze.commit_of`, and the files
   part of the check, `differences` over `files_of(held_paths(clone))`
   and `hashes_of(repo, tag, [])`, since those trees hold no standard):

       commit_of: a lightweight tag A; an annotated tag A; a tag on a tree None;
         a tag `dup` on A and a branch `dup` on B: A; `main` None; a missing name None;
         a branch named refs/tags/brtag (refs/heads/refs/tags/brtag) on B, no such tag: B   (P11-N1)
       a held src/a[1].py, the checkout the tag's own commit:          []
       a held symlink src/link.py, the checkout the tag's own commit: ['exam: refused: src/ differs from the freeze linktag']
       a held name that is not UTF-8:                                 raises UnicodeDecodeError
       main adds yaml.py, setup.py, setup.cfg and sitecustomize.py at the top after the tag:  []

7. The checkout, read only: 1125 held paths, 7.2 MB; none with a glob or
   pathspec magic character; the held parts are those of `freeze.NAMED`;
   the only held file of the top folder is pyproject.toml.
8. A sound exam on this checkout (probe, 15:42 to 15:44 UTC, read only;
   the gate's `sealgate._freeze_repo` builds the scratch repositories in
   /tmp and `sealgate.cleanup` removes them):

       freeze repo of the held paths built in 19 s
       kits_problems, the tag of the checkout's held paths: [] 24 s
       kits_problems, the scorer's tag: ['exam: refused: src/ differs from the freeze gate-freeze-1'] 43 s
       scratch removed: /tmp/specfirst-exam2-1mudnw7i True

9. Not run: a whole sealed round under an audit hook (the gate's sealed
   kits, its planted round, `exam record` with and without the scorer's
   tag, and which unheld paths each step opens or writes). Queued as
   `python -m specfirst.resources hold review-p11-audit` at 15:22:49 UTC,
   it waited 21 minutes behind four jobs of other sessions and was
   cancelled by its name at 15:44 UTC before it started. What it would
   have shown is read from the code below, and the gate's sealed round
   (the author's queued probe) runs the same steps.

### The findings and notes of pass 10, judged on 57d2cd0

- **P10-F1 answered, as the base session decided** (option a, with N9 in
  the same change): `job.SEALED_WAITS`, `job.WAITS` and their refusal are
  gone (test_exam_job.py asserts it); `specfirst.exam.freeze` holds a
  sealed seed's checkout to its tag's commit in `exam kits` before any
  kit and in `exam record` before any record is kept; the gate's check of
  the job now fails when a record of its dev round scores no line, and
  runs a sealed round on a scratch tag; ADR-041 (decisions 14 and 16,
  point E, the amendment), docs/exam.md (steps 5 and 6, the refusals, the
  limit), the job's and the gate's docstrings, exam.yml's header comment,
  the report and docs/state/exam.md say so. What the decision holds is
  held as the code says, except the top folder (P11-F1); two texts were
  not brought along (P11-F2).
- **P10-F2 answered.** exam-2.md cites 176 to 179 (lines 217, 273, 318;
  the row of P3-N6 names both numbers); docs/state/exam.md says once that
  149 to 154 are 174 to 179 from `25bcb8f` on. They move again with the
  next merge of main (P11-N6).
- **P10-N1** answered by exam-1's P4-F3 (pass 5 of exam-1: planted,
  answered). **P10-N2** answered in docs/exam.md step 6. **P10-N3**: no
  change asked, none made.

### The freeze check (N9), adversarially

- **A path the rule misses.** The top folder: P11-F1. Nothing else the
  job runs or installs lies outside the held paths: the workflow's steps
  (exam.yml lines 64 to 118) run `.venv/bin/python` on src/ (held) with
  env/requirements.lock (held) and pyproject.toml (held), and use no
  local action (`workflow.STEPS` pins the two actions). The workflow's
  own rules already keep `PYTHONPATH`, `BASH_ENV` and the like out of the
  steps (decision 13, review P2-F1); the working folder on `sys.path` is
  the same kind of door (P11-F1).
- **Unheld state the job reads.** Read from the code (run 9 did not
  run): of docs/ and kits/, the job's path reads kits/seeds/ (seeds.py),
  kits/seen.yaml (splits.py) and docs/rounds/ (job.py), and `exam check
  --history` reads every file only to look for a plaintext seed; no module
  of src/ imports tests or scripts. Item 3 says so. `exam round` writes its
  tasks, runs and cache under `--work` ($RUNNER_TEMP), and `exam kits` and
  `exam record` refuse an output folder inside the checkout
  (`_empty_outside`), so the second check meets the checkout as the first
  left it.
- **Symlinks.** A held symlink has no SHA-256 on either side, and a path
  whose hash `here` lacks differs: refused even when both sides hold the
  same link (run 6). Fail closed; the repository holds no symlink today
  (P11-N3).
- **A file git ignores but Python imports.** On the runner the checkout
  is a fresh clone, so every file of a held folder is tracked: `ls-files
  --cached` lists it whatever .gitignore says, and `ls-tree` lists it on
  the tag's side, so a module force-added under an ignored name is
  compared. Untracked files come only from the job's own steps (/.venv/,
  src/specfirst.egg-info/, /build/, `__pycache__/`), all ignored, and
  those in src/ also skipped by `_left_by_a_tool`; the steps are held
  (exam.yml), but a top-level setup.py run by the install is not
  (P11-F1).
- **Tags.** An annotated tag peels to its commit; a tag on a tree or a
  blob has no commit and is refused as no tag; a tag and a branch of one
  name give the tag; a branch named `refs/tags/<tag>` is taken (run 6,
  P11-N1, not reachable on the runner).
- **Case and Unicode.** `held` compares bytes, case-sensitively: Docs/ or
  KITS/ is held ("another part of the code"), docs/ is not. A path name
  that is not UTF-8 raises UnicodeDecodeError, which `exam kits` and
  `exam record` turn into "exam: FAILED (UnicodeDecodeError)". A name
  with glob characters archives and compares as itself (run 6).
- **The order.** `write_kits`: the tag's form, the round, the folder, the
  owner's steps, the seed decrypted, then every refusal and, for a sealed
  seed with a tag, `kits_problems`; no kit and no "the code is that of
  the freeze" while any line refuses. A sealed seed without a tag, or a
  tag with a dev or test seed, is refused there. `record_round`:
  `rounds.make` raises on sealed kits without `--freeze` and on dev kits
  with one; with a tag the records are written into the empty folder,
  then the content checks, PartialLine, NO_LINE and `record_problems`;
  any refusal or exception removes every record of the round
  (`_remove`), and the upload step, which has no `if`, runs only when
  every step passed. No route keeps a sealed record without the check.
- **When git fails.** `commit_of` turns a failing `rev-parse` into "no
  tag" (refused). Any other FreezeError, a missing git
  (FileNotFoundError), an archive member the tar "data" filter refuses and
  a UnicodeDecodeError reach the `except Exception` of `write_kits` and
  `record_round`: "exam: FAILED (<class>)", exit 1. `_unit_hashes`
  swallows errors, but then the checkout's core reader and machine are
  None, which `differences` refuses, and the tag's missing units differ.
  No failure lets an exam through. No test plants a git failure in the
  job (P11-N5).
- **A sound exam refused on the runner?** Before `exam kits` the steps
  write the venv (/.venv/), the editable install (src/specfirst.egg-info/,
  perhaps /build/) and Python's caches (`__pycache__/`), all ignored by
  the top .gitignore; `exam check --history` and `exam workflow` write
  nothing into the checkout. On this checkout, a tag of its own held paths
  gives no line and the scorer's tag gives src/ (run 8). So a runner whose
  main has the tag's held paths passes. That rests on two unheld files of the top
  folder: .gitignore must keep ignoring /.venv/ and /build/, or every
  sealed exam is refused ("another part of the code", fail closed), and
  .gitattributes decides the bytes of both sides (P11-N3).

### The lines the job prints

The freeze's lines are those of `LINE_FORMS` (a part from the closed list
`NAMED` + `OTHER`, a unit as a label, "the core reader", "the machine",
the tag); `write_kits` and `record_round` print them through
`say_checked`, so each is held to its form, the block list and #47's
content check, and `exam log` reads them again. `part_of` names a held
folder of the top, the workflow file or pyproject.toml, never a path
below a part; no line names a hash (test
`test_every_line_is_a_line_of_the_job_and_names_no_hash`, every unit of
the catalog). A unit whose name falls outside the label form would be
withheld, and the job still fails. An error prints its class only.

### The plants and the tests (rule R5)

- test_exam_freeze.py: each test names its defect and would fail on it:
  a unit (skills/ and the unit's line), the machine, the scorer, a lock,
  the workflow, third_party/sources.yaml and a folder no list names on
  the tag's side; a folder added and a held file deleted on the
  checkout's; an unheld change and what a tool leaves that must not
  count; a missing tag and a branch of the tag's name; a record's core
  hash. The report's seven sabotages agree with what each test asserts.
  None plants the top folder (P11-F1).
- test_exam_job.py: the sealed exam calls `kits_problems(root, root,
  tag)`, prints its line and writes no kit; with no problem it prints
  "the code is that of the freeze" before the kits; a dev seed is not
  checked; a record that `record_problems` refuses is removed. Each fails
  on its defect (a check not called, called with another repository, a
  record kept).
- The gate (sealgate.refusals_check, `_sealed_round`): the four tags of
  the amendment's item 5, each refused with its line and no kit; the
  sealed round's records kept, the same runs against the scorer's tag
  keeping none, a second exam refused on the records the job wrote. Each
  plant fails if its guard goes (no check, inclusion by name, the record
  not held). The new check "each record of the dev round scores a line"
  has no plant of its own; it reads the records the dev round wrote. The
  gate's steps run `python -I -u -c DRIVER`, not `python -m specfirst`
  from the checkout, so they cannot see P11-F1. The gate's output on
  `57d2cd0` is not in the report (P11-N4); the author's probe of it is
  queued, and run 8 does the check of `exam kits` with the gate's first
  and second tags on this checkout.

### Texts

ADR-041 (decision 14, point E, decision 16, the amendment), docs/exam.md,
the docstrings of freeze, job and sealgate, gates.py's description of the
check, CHANGELOG.md, exam.yml's header, the report's new section and
Limits, and docs/state/exam.md agree with the code and with each other on
what is held, the four exceptions, the two checks, the lines and the
limits, and the old wait (`job.SEALED_WAITS`) now stands only as history:
ADR-041 (decision 16's text, line 465, and item 1), docs/state/exam.md,
and the report's gate output of an earlier commit (line 121), which lines
167 to 173 explain (the dev records then left out as `set_unknown`, before
read-3a). Not brought along: P11-F2. The parts are named by exclusion everywhere, as the base
session approved.

### Findings (must change)

#### P11-F1. The top folder's files are not held, and the job runs them

Item 3 of the amendment holds every path but docs/, kits/, tests/,
scripts/, the rest of .github/ and "the files of the top folder but
pyproject.toml" (`freeze.held`: a path without "/" is held only if it is
pyproject.toml). It gives a reason for the first four (the job reads
nothing else of docs/ and kits/, and does not run tests/ or scripts/) and
none for the last two. Two steps of exam.yml do run files of the top
folder:

- Every step of specfirst is `.venv/bin/python -m specfirst ...` with the
  checkout as working folder (lines 76 to 117), and the setup step calls
  `.venv/bin/python -m pip`. `python -m` puts the working folder first on
  `sys.path` (no `-P`, `-I` or PYTHONSAFEPATH), before site-packages and
  the editable install's src/. A top-level `yaml.py` then runs in place
  of PyYAML, a `pyrage.py`, `pyarrow.py` or `numpy.py` in place of theirs,
  a `pip.py` in place of pip, and a `specfirst.py` in place of the whole
  job (run 4: the last printed "exam: the code is that of the freeze
  catalog-4" and exited 0).
- `pip install --no-build-isolation -e .` runs setuptools' build backend
  in the checkout, which `exec()`s a top-level setup.py and reads
  setup.cfg (run 5): code that runs before any check and can write into
  /.venv/, which no check reads.

With such a file committed on main after the tag, `kits_problems` finds
nothing (run 6: "[]"), so a sealed exam runs and its records are
kept while code the job runs is not the freeze's. Item 4's "when they are
equal, running main is running the tag" does not hold, and at the top the
rule is not fail closed: a file added there later is unheld by default.
In good faith such a file is unlikely (a setup.py shim, a tasks.py), but
fail closed was asked so that what no list foresaw is held.

Fix (the set is the one the base session approved, so the change is
theirs to approve): hold the top folder's files too, but a named list of
texts the job never reads or runs (README.md, CHANGELOG.md, PLAN.md,
CLAUDE.md, LICENSE, CITATION.cff, CODE_OF_CONDUCT.md, CONTRIBUTING.md,
SECURITY.md, Makefile, .gitignore), so that setup.py, setup.cfg, any
module and any file added later are held ("another part of the code"),
and .gitattributes with them (P11-N3). Plant it: `held("setup.py")` and
`held("yaml.py")` true, `held("README.md")` false, and a tag whose
commit lacks a top-level file main has refused. Then item 3, decision 14,
docs/exam.md (step 5, the refusals, the limit), the docstrings, the
report and docs/state/exam.md. Running each step with `python -P` would
close the `sys.path` half alone, not setup.py, and would change scripts
exam.yml holds character for character; the named list suffices.

#### P11-F2. Two texts still describe the check before the base session's ask

- docs/reports/exam-2.md, "For the owner" (lines 531 to 535): "The job
  holds main's units to that commit's, so run the sealed exam before
  main changes a unit; a later change of any unit needs a new freeze and
  a new sealed seed." The job holds every held path: a change of the
  scorer, a lock or the workflow, which changes no unit, stops the sealed
  exam too. This is the list the owner reads. Fix: say "main's code
  (every path but ...)" as docs/exam.md step 5 does.
- docs/state/exam.md, Follow-ups (lines 75 and 76): "No test or gate of
  exam writes a real sealed kit (the job check runs a dev seed), so gen-3b
  breaks none of them." The job check now writes five sealed kits of the
  throwaway seed `sealed-1` and takes them through `exam kits`, `round`
  and `record`; the same follow-up makes `exam kits` refuse a sealed set
  whose manifest says `documents.test_only`. Whether gen-3b breaks the
  gate's sealed round is now a point to check in that follow-up, not
  "none". Fix: name the sealed round there.

### Notes (not blocking)

- **P11-N1. A branch named `refs/tags/<tag>` is taken as the freeze.**
  `git rev-parse --verify "refs/tags/<tag>^{commit}"` applies git's
  lookup rules to the full name: with no tag `<tag>`, it finds
  `refs/heads/refs/tags/<tag>` (run 6: B). On the runner the checkout's
  branches are `refs/remotes/origin/*`, which those rules do not reach
  from that name, so it does not arise there; freeze.py's "a branch ...
  is no freeze" holds only so far. `git show-ref --verify --hash
  refs/tags/<tag>` (an exact name), then `^{commit}`, would make it exact.
- **P11-N2. The check is main's own code.** `exam kits` and `exam
  record` run main's freeze.py: it holds main to the tag against a change
  made in good faith, not against a main whose freeze.py, job.py or
  exam.yml was changed to pass; there the owner's review of the
  environment is the guard. Item 6 ("What is not held") could say so.
- **P11-N3. Two unheld files of the top folder bear on the check, and a
  held symlink always differs.** .gitignore must keep ignoring /.venv/
  and /build/, or the venv the job makes is "another part of the code"
  and every sealed exam is refused (fail closed). .gitattributes decides
  the bytes of the checkout (eol, ident, working-tree-encoding), while
  `git archive` applies the tag's own attributes (and export-ignore,
  export-subst) to the other side; with CRLF read as LF a change of eol
  passes. Holding .gitattributes (P11-F1) closes that. A held symlink is
  refused even when the tag holds the same link; comparing link targets
  would take it, if the repository ever holds one.
- **P11-N4. "the gate's plants below".** The report's row of P10-F1 ends
  "the gate's plants below", but no output of the gate's new checks
  ("refusals" with four tags, "the job" with its sealed round) on
  `57d2cd0` stands in the report; R8 wants it there with the gates of
  the final commit.
- **P11-N5. No plant of a git failure.** That an error in `freeze`
  fails the job is the work of the generic `except` of `write_kits` and
  `record_round`; no test of the job makes `kits_problems` or
  `record_problems` raise. A test with each raising FreezeError would
  hold it.
- **P11-N6. Main moved, and "code" is wider than it reads.** origin/main
  is `c3ecbfc` (read-1b, read-1c and base), not in `57d2cd0`: the lessons
  check against it fails, the next merge renumbers exam's lessons 174 to
  180 as 180 to 186, and it changes 18 files of src/ and standard/, nine
  of them in src/specfirst/score/ (scorer.py, kit.py, build.py among
  them), which `rounds.make` calls: a pass like pass 10 then (pass 5 of
  exam-1, P5-N1). And the held paths include files that do not read
  as code: standard/BACKLOG.yaml (the base session's records, as in
  `8f37da8`), third_party/SOURCES.md, .claude/settings.json, evidence/
  and viewer/. docs/exam.md step 5 lists the exceptions exactly, but
  "before code is merged into main again" (there, item 3 and
  docs/state/exam.md's "before the next code merge") could name them, so
  that a BACKLOG record after a freeze is not merged in the belief that
  it changes no code.
- **P11-N7. Small things.** ADR-041's Consequences list exam-2's new
  modules without `specfirst.exam.freeze`. Item 3 says "ADR-031's list"
  of what a tool leaves; freeze skips its folders, names and suffixes
  but not ADR-031's names that start with a dot (stricter, so .claude/ is
  held). `write_kits`'s docstring says "`repo` the tag of a sealed seed's
  freeze" for the repository that holds the tag.

### What the signature would cover

`7549560` and `57d2cd0` as code, workflow and text for exam-2. Not the
clean-clone gates of the final commit, the author's `make test` and probe
of the gate's checks on `57d2cd0` (queued), or the next merge of main
(P11-N6).

Verdict (pass 11): not signed

## Pass 12 (the answers to pass 11 and the merge of main c3ecbfc)

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work package and none of passes 1 to 11, and wrote pass 6 of
docs/reports/exam-1.review.md on the same commits. Date: 2026-12-11.
Commits reviewed on `track/exam`: `f7d971a` (the answers to pass 11:
freeze.py, job.py's and sealgate.py's texts and plant, the two test
files, ADR-041, docs/exam.md, the reports, docs/state/exam.md) and
`9821779`, the merge of main `c3ecbfc` (read-1b, read-1c, ADR-033, the
base session's `797bc48`), parents `f7d971a` and `c3ecbfc`. The merge
changes no file of src/specfirst/exam/, tests/unit/test_exam_*.py or
.github/workflows/exam.yml. The worktree was clean at `9821779` (Windows
git). The checks ran under WSL in the worktree with
PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache` and `pytest -p
no:cacheprovider`; the scripts and the plant plugin lay in a scratch
folder of the session, outside every checkout; scratch repositories and
output went to /tmp and were removed; every scratch git ran with no GIT_*
variable of the caller and GIT_CONFIG_GLOBAL=/dev/null. Nothing was
written into the worktree but this section and pass 6 of exam-1; nothing
committed, pushed or posted. No `specfirst gate`, no clean clone, no
model, no spend; no seed file opened and no key drawn.
One heavy job was queued, `python -m specfirst.resources hold
review-p12-audit -- python -P <scratch>/audit.py` (run 7); it never had
a slot (queued 17:06 UTC, cancelled 17:51 UTC after 45 minutes: all four
slots were held by other sessions' gates and tests the whole time) and was
cancelled by its exact name, unrun.

### Files read, SHA-256 at 9821779

    25591c93bad7a42a72df67c68e9081f40102fa6cf7ba304ffd81f24be7426e5e  src/specfirst/exam/freeze.py
    d07427318ac29a29cb8af005cb4fd14aef7ca17188d8371db615946649b01344  src/specfirst/exam/job.py
    fee4dc87baa9de738d5cd497b222fe7d4260edf2df3460a54b081eca9c01b563  src/specfirst/exam/sealgate.py
    77469c5c9a7590f818dcca07a6d23fd7de12c4b69a07391dbf80e29cba98c34e  src/specfirst/exam/workflow.py
    f8c3d6b5475c08edcc4442abe4d3f5ff7ee8ac27914953288915858358d5eefc  src/specfirst/exam/command.py
    9cb5b15643abf4f291f7be77892b174bdddf02d12f3ec5d19dba5dba59ce6f83  src/specfirst/paths.py
    46a27525d1517da180ed8e77c3ee68bb1b7d5a17fd2c583680f2ebc47a458e9d  src/specfirst/score/scorer.py
    da50acbd4d2bc05dd3662497fd7c39007f184a5edc99194d51b8f53116964d1d  src/specfirst/score/kit.py
    075ead27b4915423213f1dece37bf20e9e239e9a0b2f25a6d13c7d730f179c7d  src/specfirst/score/rounds.py
    cae7e82c525942b3869539249de90c7eac79eec995f4ad30696677faeb460c95  src/specfirst/score/pilot.py
    33122a69db600c31c00ca6774b2f9f08049ab99c053620217670fe3c2aa99439  tests/unit/test_exam_freeze.py
    4f7fe75cc260fe5b10229db005bc4465dff53c77ecc9a1685ce67e0ec6bb2571  tests/unit/test_exam_job.py
    07f4248cb358fef74947a0db8f0b5f2366817a971dc3742d3243aa5ae3ca1a6a  .github/workflows/exam.yml
    21653279b07dfde50982b25de8f09147c814b32e85bd8bf9e19530660b2e88d8  docs/exam.md
    824da278b96bbe09f4d0eb589884ffe87dcf7aad9db1b0d3d7ed278638d9acc3  docs/decisions/ADR-041.md
    a66841792bf2d6b6fcd33f5710800a6ac2d91b48d01a751c80f1fb434a5bc2a2  docs/reports/exam-2.md
    49c95dfe5ada2dcf063a9e9cda1cc8d5283f783c58b5ef07a019bbe28fe8e4e6  docs/state/exam.md
    ee3cac10accb2c01c7ec5c0c3831f6ef6d98e71a91e5defe402031ec06d2a653  docs/lessons.md
    36e769c094192bd5e0fe9eafc89936d2d0a75f29cb2d86f128fcc4d6b2972642  CHANGELOG.md
    78ba26d68a3824bb9274131d5339bc145e4a0e9a35702fcfb26d0381e471e1fe  CLAUDE.md
    e041864ada8cd9fffa39049d5315918963b81cf41a2b47f9f526a6304fbc674b  pyproject.toml
    74cd89692b14cfc19d45fb32ef5798ab760dae8461943c867b230c54f8e8ea58  .gitignore
    5d921570fe00b83d772a261e9fb4ddbd9eaaed5f77fe2c55cea9bb090b81587f  .gitattributes
    52727712cd5ae02e681b6d4bf4973c3d11ed8302e14e4cc50397e192870ab522  docs/reports/exam-2.review.md (before this section)

Also read (Windows git): the whole `git diff 57d2cd0 f7d971a`, `git show
9821779` (message and `--stat`), `git diff c3ecbfc 9821779` of
src/specfirst/score/, src/specfirst/kit.py, CLAUDE.md and CHANGELOG.md,
`git diff f7d971a 9821779` of exam's texts and of score/build.py, and in
the checkout src/specfirst/score/roundcheck.py, harness/units.py (the
skipped names), gates.py (the checks of exam-2), the callers of
`kit.load_kit` and `score.pilot.features`, and `git ls-files -s` (no mode
120000 or 160000).

### What was run

1. Light checks (WSL, about 17:08 UTC), each in the worktree: `ruff check
   --no-cache .` (All checks passed!), `python -m specfirst.release check`
   (holds), `python -m specfirst.asciicheck` (1778 files, 0 with
   non-ASCII bytes), `specfirst run provenance` (ok), and:

       $ specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
       $ specfirst exam check
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: ok
       $ python -m specfirst.lessons --against origin/main
       lessons: 186 rows, numbered 1 to 186, and none of the new ones is on origin/main
       origin/main c3ecbfc; git merge-base --is-ancestor origin/main HEAD: exit 0

2. `pytest -q -p no:cacheprovider tests/unit/test_exam_job.py
   tests/unit/test_repeats.py tests/unit/test_gates.py
   tests/unit/test_exam_workflow.py` (17:13 UTC): `150 passed in 11.64s`.
3. `pytest -q -p no:cacheprovider tests/unit/test_exam_freeze.py` (17:13
   to 17:19 UTC): `10 passed in 356.50s (0:05:56)`.
4. Plants (rule R5): a pytest plugin in the scratch folder, loaded with
   `-p`, replaces one function before the tests run; nothing in the
   checkout changes:

       swallow     the job takes a FreezeError of the check for no problem (job.freezes wrapped)
                   2 failed: test_a_sealed_exam_runs_only_on_the_code_of_its_freeze,
                   test_the_record_step_writes_one_record_per_unit_and_prints_counts (assert (0 == 1))
       top-unheld  freeze.held of 57d2cd0: the top folder's files unheld but pyproject.toml
                   3 failed in 163 s: test_held_fails_closed (AssertionError: setup.py),
                   test_code_in_no_units_hash_changed_after_the_freeze_is_refused (freeze top: []),
                   test_the_checkouts_own_paths_fail_closed
       any-ref     commit_of as `rev-parse --verify <tag>^{commit}`: any ref of that name
                   1 failed: test_a_tag_the_repository_does_not_hold_is_refused (the branch `branch`: [])
       full-name   commit_of of 57d2cd0, `rev-parse --verify refs/tags/<tag>^{commit}`
                   1 failed: the same test (the branch refs/heads/refs/tags/fake: [])

5. `freeze` on names and on scratch repositories (probe, read only for
   the checkout):

       held, "another part of the code": setup.py, setup.cfg, MANIFEST.in, yaml.py, specfirst.py,
         venv.py, sitecustomize.py, conftest.py, .python-version, requirements.txt, readme.md,
         README.MD, README.rst, LICENSE.txt, GNUmakefile, tox.ini, yaml/__init__.py, Docs/x.py,
         docs and kits as files
       held, named: .gitignore, .gitattributes, .github/workflows/exam.yml
       not held: the ten texts, docs/x.py, tests/conftest.py, kits/seen.yaml,
         .github/workflows/Exam.yml, .github/actions/a/action.yml
       the line "exam: refused: <part> differs from the freeze gate-freeze-1" for the 13
         parts of NAMED and for OTHER: has a form of LINE_FORMS and is printed by say_checked
       the checkout: 1129 held paths; top-level held files .gitattributes, .gitignore,
         pyproject.toml; parts named: the 13 of NAMED, no OTHER
       commit_of, loose refs and again after `git pack-refs --all` (same):
         light A, annotated A, an annotated tag of an annotated tag A, on a tree None,
         on a blob None, tag dup on A with branch dup on B: A, main None,
         branch refs/heads/refs/tags/brtag only: None, an upper-case name None,
         symtag, a symbolic ref refs/tags/symtag -> refs/heads/main made by hand: B   (P12-N1)
       a runner's checkout after the steps before `exam kits`: a scratch repository with the
         checkout's .gitignore and .venv/bin/python, .venv/pyvenv.cfg, a .pth in the venv,
         src/specfirst.egg-info/PKG-INFO, a __pycache__ .pyc, build/lib and build/bdist files:
         held paths ['.gitignore', 'pyproject.toml', 'src/specfirst/__init__.py'] (the tracked ones);
         with a top-level exam.log and .eggs/x.egg added: both held (refused, fail closed)

6. The merge's lessons and CLAUDE.md: as run 2 of pass 6 of exam-1 (main's
   rows kept; exam's 174 to 180 are 180 to 186 with their texts; 59
   lines). Main's light new tests beside exam's (`test_score_parts.py
   test_outputid.py test_seen.py test_provenance.py`): `117 passed in
   17.64s`.
7. Not run: an in-process sealed round of the gate's throwaway seed
   under `sys.addaudithook`, to list every checkout path the job opens
   or writes. Queued as `review-p12-audit` at 17:06 UTC; no slot of the
   heavy lock came free in 45 minutes; cancelled at 17:51 UTC
   (`python -m specfirst.resources cancel review-p12-audit`). What the
   job reads is judged by reading below.

### The findings and notes of pass 11, judged on f7d971a and 9821779

- **P11-F1 answered, true to the code.** `freeze.held` holds every path
  of the top folder but `UNHELD_TOP_FILES`, the ten texts README.md,
  PLAN.md, CHANGELOG.md, CLAUDE.md, LICENSE, CITATION.cff,
  CODE_OF_CONDUCT.md, CONTRIBUTING.md, SECURITY.md and Makefile, which are
  the repository's tracked top-level files but .gitattributes, .gitignore
  and pyproject.toml; any other file there, and any file added later, is
  held as "another part of the code" (run 5). None of the ten can be
  imported (no `.py`, no folder), the workflow runs no `make`, and
  `.gitignore` and `.gitattributes` are named parts. ADR-041 (the
  amendment's preamble and items 3, 5 and 6, decision 14, Consequences),
  docs/exam.md (step 5, the refusals, the limit), the docstrings of
  freeze, job and sealgate, the report and docs/state/exam.md say so;
  item 3 names the same ten, docs/exam.md and the report's table say
  "README.md ... and the like" (P12-N3). Planted: `held` of setup.py,
  setup.cfg, yaml.py, specfirst.py, .gitattributes and .gitignore; a tag that holds a
  top-level yaml.py; a specfirst.py and a setup.py added to a clone; a
  README.md that must not count; the gate's third refusal is now a
  top-level yaml.py. The rule of `57d2cd0` fails three tests (run 4).
- **P11-F2 answered.** exam-2.md's "For the owner" says main's held paths
  (named by exclusion) and unit hashes, and that a later change of a held
  path needs a new freeze and a new sealed seed; docs/state/exam.md's
  follow-up names the gate's throwaway sealed round (`sealed-1`, kits 1 to
  5) as what gen-3b's refusal of a test-only manifest must leave writable.
- **P11-N1 answered.** `commit_of` takes `show-ref --verify --hash
  refs/tags/<tag>`, an exact ref, then peels it: the branch
  `refs/heads/refs/tags/<tag>` is no freeze (run 5), planted (run 4). A
  symbolic ref under refs/tags/ still resolves to its target (P12-N1).
- **P11-N2 answered** in item 6 of the amendment ("a change made on
  purpose"); the two "Limits" lists that follow item 6 do not carry it
  (P12-N4).
- **P11-N3 answered**: .gitignore and .gitattributes are held and named.
  A held symlink still differs even when the tag holds the same link (fail
  closed); the repository holds none.
- **P11-N4 not answered yet.** The report's row says "the clean-clone gate
  below", but "The gate on clean clones" holds the gates of `0f15048` and
  `a200136` only; the author's gates of the final commit are queued
  (P12-N2).
- **P11-N5 answered.** Both job tests make the check raise FreezeError:
  no kit, no record, "exam: FAILED (FreezeError)", exit 1; the plant
  "swallow" fails both (run 4).
- **P11-N6 answered in part.** Item 3 now lists every held folder and
  file; the new Consequences bullet ("Every code merge into main after a
  freeze tag stops that freeze's sealed exam"), the report's Limits ("Any
  code merged into main after the tag") and docs/state/exam.md ("before the
  next code merge") keep the word (P12-N3).
- **P11-N7 answered in part.** The Consequences have a bullet for the
  amendment; item 3 still says "ADR-031's list" for what freeze skips
  (freeze does not skip ADR-031's dot-names), and `write_kits`'s
  docstring still calls `repo` "the tag of a sealed seed's freeze"
  (P12-N4).

### The freeze check (N9), adversarially

- **A path the rule misses.** With the top folder held, what the
  workflow's steps run is held: `python3 -m venv` and every
  `.venv/bin/python -m ...` put the checkout first on `sys.path`, where
  only held files can be a module now; `pip install -e .` reads
  pyproject.toml and would read a setup.cfg, setup.py or MANIFEST.in, all
  held; the two actions are pinned
  (`workflow.STEPS`). Of the ten texts, README.md is read by the install as
  the package's long description (pyproject.toml, `readme`) and PLAN.md is
  looked for, not read, by `paths.repo_root` and the harness's test of a
  checkout; neither runs, and without PLAN.md `paths.repo_root` finds no
  checkout (SystemExit, fail closed). The unheld folders docs/, kits/, tests/ and scripts/ are
  importable names on that `sys.path` (namespace packages: none has an
  `__init__.py`), but nothing the job runs imports a module of those
  names, and a regular package of the name elsewhere on the path would
  win over a namespace portion.
- **Unheld state the job reads.** By reading (run 7 did not run):
  beside the held paths, the job reads kits/seeds/, kits/seen.yaml and docs/rounds/
  (through `state`; the refusals read them, and they are the exam's
  own state, which must change after a freeze), and what `$RUNNER_TEMP`
  holds. kits/<name>/kit.yaml is read by `kit.load_kit` and, from
  read-1b, by `score.pilot.features`; their callers (the pilot's
  paths, the edit loop and rebuild, gen/separate.py, machine/build.py,
  recompute, viewer, reproduce, smefacts, gates.py) are not on the
  job's path of src/specfirst/exam/, the generator, the harness's
  rounds or score/rounds.py. Nothing there reads docs/ but docs/rounds/,
  tests/ or scripts/. The dynamic list stays undone (P12-N5).
- **Symlinks.** Unchanged since pass 11: a held symlink has no hash on
  either side and differs (fail closed); none in the repository.
- **A file git ignores but Python imports.** On the runner every file of
  the clone is tracked and compared whatever .gitignore says (`ls-files
  --cached`; `ls-tree` on the tag's side), and .gitignore itself is now
  held, so a change of what it ignores after the freeze is refused.
  Untracked files come only from the steps; run 5 shows what they leave
  (.venv/, `*.egg-info`, `__pycache__/`, build/) outside the held paths,
  and that a top-level file a step might write would be held (refused);
  the workflow writes exam.log, the kits, the runs and the records under
  `$RUNNER_TEMP`. `_left_by_a_tool` would skip an untracked sourceless
  `.pyc` beside its package's modules, which Python imports, but
  .gitignore ignores `*.pyc` anyway and no step writes one outside
  `__pycache__/`.
- **Tags** (run 5). Lightweight, annotated and nested annotated tags peel
  to their commit; a tag on a tree or a blob is no tag; a tag and a branch
  of one name give the tag; a branch, or a branch named
  `refs/tags/<tag>`, is no freeze; loose and packed refs agree. Only a
  symbolic ref under refs/tags/ follows its target (P12-N1).
- **Case and Unicode.** As in pass 11: bytes, case-sensitive (readme.md,
  README.MD, Docs/ are held); a name that is not UTF-8 fails the job.
- **The order.** Unchanged: `write_kits` collects every refusal and, for a
  sealed seed with its tag, `kits_problems` before any kit, and prints "the
  code is that of the freeze" only when none refuses; `record_round`
  writes the records into an empty folder outside the checkout, then runs
  the content checks, PartialLine, NO_LINE and `record_problems`, and any
  refusal or exception removes every record of the round; the upload step
  runs only when every step passed. The paid round runs between the two
  checks on a checkout that no step changes.
- **When git fails.** `commit_of` turns a failure of either git call into
  "no tag" (refused); any other FreezeError, a missing git, a tar member
  the "data" filter refuses or a UnicodeDecodeError reaches the generic
  `except` of both steps: "exam: FAILED (<class>)", exit 1, now planted
  (run 4). `_unit_hashes` turns an error into missing hashes, which
  `differences` refuses. No failure lets an exam through.
- **A sound exam refused on the runner?** No step before `exam kits` writes
  a held file: run 5 for what the venv, the editable install and Python's
  caches leave, and the workflow's own files go to `$RUNNER_TEMP`.
  .gitattributes, now held, decides the bytes on both sides alike (`git
  archive` applies the tag's own, equal to main's). No .gitattributes
  holds `export-ignore` or `export-subst`, which would make the tag's side
  lack or change a file (refused, fail closed). The file comparison reads
  CRLF as LF (item 3 says so); with `* text=auto eol=lf` that only matters
  for a binary file changed in nothing but CR bytes.

### The lines the job prints

`.gitignore` and `.gitattributes` joined `freeze.NAMED`, from which
`LINE_FORMS` builds the alternation of the part line: each of the 14 part
lines (the 13 of NAMED, and OTHER) has a form and is printed by
`say_checked` (run 5), and the job's tests of the freeze lines and of the
log check pass (run 2).
A top-level file is named "another part of the code", never by its name;
no line names a path below a part or a hash. "exam: FAILED (FreezeError)"
fits `exam: FAILED \([A-Za-z]{1,40}\)` and holds no message of git.

### The plants and the tests (rule R5)

- test_exam_freeze.py: each new assertion fails on its defect (run 4):
  the rule of `57d2cd0` fails three tests, a resolution of any ref and the
  resolution of `57d2cd0` each fail the test of a missing tag. The
  report's sabotage "a freeze read from any ref, not only a tag" now
  refuses every freeze (`show-ref --verify` takes a full ref only), so it
  no longer shows what its name says; plant any-ref does.
- test_exam_job.py: the FreezeError cases fail when the job swallows the
  error (run 4).
- The gate (read, not run): the third refusal plants a top-level yaml.py
  on the tag's side; under the rule of `57d2cd0` that file would be unheld
  on both sides and the plant would print "NOT REFUSED". The folder case
  stays in the unit tests (tag `new`). The gate's output on these commits
  is the author's (queued, P12-N2).

### The merge 9821779

The three conflicts kept both sides: scorer.py's `Case` and `Result`,
docs/lessons.md and CLAUDE.md (pass 6 of exam-1 and run 6). Nothing of
read-1b or read-1c changes what exam-2 does: `rounds.make` is unchanged by
the merge, its counts come from `build_counts`, which reads the strict,
lenient and cell scores that main's parts and verdicts do not enter, and
round@0 is unchanged (`parts`, `verdicts` and `planning` stay empty, as
rounds.py's docstring says). `kit.tracked_data_problems` keeps exam's skip
of kits/seeds/ beside main's changes of kit.py. Main's new code
(src/specfirst/outputid.py, score/parts.py, score/gate.py and its changes
of score/, kit.py, harness/pilot.py, edit/ and gen/separate.py) lies in
held paths, so a freeze tag made before this merge would not pass on it,
as item 3 says. score/pilot.py now reads the pilot's design features from
kits/cdiscpilot01/kit.yaml, an unheld path; only the pilot's own paths
call it, none of the exam's.

### Texts

ADR-041 (decision 14, the amendment's preamble and items 3, 5 and 6, the
Consequences), docs/exam.md (step 5, "What the job refuses", "The limit,
stated"), the docstrings of freeze, job and sealgate, exam.yml's header,
exam-2.md (the table of the parts, the rows of P10-F1 and pass 11, For
the owner, Limits) and docs/state/exam.md agree with the code and with
each other on what is held (by exclusion; the ten texts are named in
item 3 and freeze.py, "and the like" elsewhere), the two checks, the
exact tag and the lines. `job.SEALED_WAITS` stands only
as history (decision 14's "that stood here", item 1, the report's gate
output of an earlier commit and its explanation, docs/state/exam.md); "the
units are those of the freeze" is gone; no text names the held parts by
inclusion as the rule. What is left is in the notes: P12-N3 and P12-N4.

### Findings (must change)

None.

### Notes (not blocking)

- **P12-N1. A symbolic ref under refs/tags/ is taken.** `git show-ref
  --verify` resolves a symbolic ref: a ref refs/tags/<tag> made by hand as
  a symbolic ref to refs/heads/main gives main's commit, so main would
  always be "that of the freeze" (run 5). A fetch writes each tag it
  takes as a plain ref to the object the remote names, so on the runner's
  fresh clone it does not arise, as P11-N1's branch did not;
  `git symbolic-ref -q refs/tags/<tag>` failing first, or `for-each-ref
  --format=%(symref)`, would make "the ref is matched exactly" hold here
  too.
- **P12-N2. The gate on the final commit.** P11-N4's answer points to "the
  clean-clone gate below", which is not there yet; R8 wants the gate's
  output of the final commit (the checks "refusals" with the yaml.py plant
  and "the job" with its sealed round) in the report, with the author's
  `make test` on `9821779`.
- **P12-N3. "code merge" and "and the like", where the owner reads.** The
  Consequences' new bullet, the report's Limits and docs/state/exam.md
  say a "code" merge stops a sealed exam, while a merge that changes
  standard/BACKLOG.yaml, third_party/SOURCES.md, .claude/, .gitignore or a
  new top-level text stops it too (docs/exam.md step 5 also ends "before
  code is merged into main again"); docs/exam.md step 5 names the unheld
  texts as "README.md, PLAN.md, CHANGELOG.md and the like", and the
  report's row of P10-F1 as "README.md and the like", while a text
  outside the ten (a NOTICE, an AUTHORS file) is held. Both fail closed (a
  refused exam, then a new tag and a new sealed seed); "a merge that
  changes a held path" and the ten names, or "the ten texts ADR-041 item 3
  names", would say it exactly.
- **P12-N4. Small things.** exam-2.md repeats, after the table of pass
  11 (lines 527 to 530), the paragraph that follows pass 10's sabotages
  (lines 506 to 509), so pass 11's answer reads as if it had that event
  too. The amendment's preamble gives the rule "an excluded path the job
  reads stays held", while the install reads README.md (and copies
  LICENSE into the metadata); freeze.py's "no step imports, installs or
  runs" is the rule the code keeps. docs/exam.md's "The limit, stated"
  and the report's Limits list what is not held without item 6's "a
  change made on purpose". Item 3's "ADR-031's list" and `write_kits`'s
  "`repo` the tag" (P11-N7) stand.
- **P12-N5. The job's reads were not traced.** Run 7 (a sealed round of
  the gate's seed under an audit hook, listing every unheld checkout
  path the job opens) found no slot; the claim that the job reads no
  unheld path but kits/seeds/, kits/seen.yaml and docs/rounds/ rests on
  reading the code. The gate's check "the job" runs the same sealed
  round; a later pass, or the author with that check, can trace it.

### What the signature would cover

`f7d971a` and `9821779` as code, workflow and text for exam-2. Not the
author's `make test` on `9821779`, the gate's output on these commits or
the clean-clone gates of the final commit (queued), or a later merge of
main.

Verdict (pass 12): signed

## Pass 13 (the merges of main 6a68fdf and 7d59929)

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work package and none of passes 1 to 12, and writes pass 7 of
docs/reports/exam-1.review.md on the same commits (its runs are those
listed there; the ones that bear on exam-2 are repeated here). Date:
2026-12-12. Commits reviewed on `track/exam`: `a4951d0`, the merge of
main `6a68fdf` (read-3a's amendment K11 to K14, ops-1 K2, the base
session's SME-90), no conflict, and `3fc0610`, the merge of main
`7d59929` (read-3a's second amendment, K17 to K27 and item 4), with
conflicts in src/specfirst/harness/repeats.py (exam-1's) and
docs/lessons.md; `0bb108d` between them changes docs only. Neither merge
changes a file of src/specfirst/exam/, tests/unit/test_exam_*.py or
.github/workflows/exam.yml. The worktree was clean at `3fc0610`
(Windows git). Checks under WSL in the worktree with
PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache` and `pytest -p
no:cacheprovider`; scripts in a scratch folder of the session, scratch
output in /tmp, removed. Nothing was written into the worktree but this
section and pass 7 of exam-1; nothing committed, pushed or posted. No
`specfirst gate`, no clean clone, no heavy job, no model, no spend; no
seed file opened and no key drawn.

### Files read, SHA-256 at 3fc0610

    d07427318ac29a29cb8af005cb4fd14aef7ca17188d8371db615946649b01344  src/specfirst/exam/job.py
    075ead27b4915423213f1dece37bf20e9e239e9a0b2f25a6d13c7d730f179c7d  src/specfirst/score/rounds.py
    047c0b9bb74c06ed77849b64988dff552b4a183ba66dfc5f8c7969df02b4a16e  src/specfirst/harness/api.py
    635eb9796f63472163fb7d49810d8f93c9c51fa2684caf9c19179c1e60cbbbce  src/specfirst/harness/ledger.py
    9b69f74c0cf61a41fed9dd06b5c6cb7e6dae48b29110fabd644ef1a9b4f7b867  src/specfirst/harness/runs.py
    deb993f30b41a95d9c4cf290358315a904719d658a8c4a9ece4aea545a10ab51  src/specfirst/harness/record.py
    debbe834803c3f151f7b3db9e244f765c116e4ed7813a016c6626d4d6612d28e  src/specfirst/harness/canary.py
    a227e3342b450bf8164a89d4ce21514b166148ac236c4655e434b9c3b112e780  src/specfirst/harness/outputs.py
    ea2773f5d426f23485c889524bba1ed5c44e290d948ab43f41758be2bf46e25a  src/specfirst/gates.py
    07f4248cb358fef74947a0db8f0b5f2366817a971dc3742d3243aa5ae3ca1a6a  .github/workflows/exam.yml
    db32d633581aab38cc8eefc2d5752c0b5d2e78e8d0a1221d474312a6829ffa12  docs/lessons.md
    fd89bc713b643c5cfa4cdb1cafc8f54fb14f52fe781ac312457dde8d16226467  docs/reports/exam-2.md
    7f42b3d5dfcc8814ae4f270bb2fc1367f981c593fb9711b15db470d9bed030c2  docs/state/exam.md
    1778d37a384d838de724d13a27c1b8109746cefb078adaae5c6500e4dcf3e493  CHANGELOG.md
    78ba26d68a3824bb9274131d5339bc145e4a0e9a35702fcfb26d0381e471e1fe  CLAUDE.md
    e24c915989dde5a11c0f314e1adc21c9773532f2726aa1d9d32bf43883082cf7  docs/reports/exam-2.review.md (before this section)

job.py, rounds.py and exam.yml hash as in pass 12. Also read (Windows
git): the two merges' messages and `--stat`; `git diff --stat` of each
merge against its branch parent over src/specfirst/exam, the exam's test
files, .github, harness/api.py, harness/ledger.py, harness/units.py and
src/specfirst/score (empty for both); `git diff 9821779 3fc0610` of
runs.py, record.py, canary.py, outputs.py, binding.py and pilot.py; `git
diff 7d59929 3fc0610` and `git diff 0bb108d 3fc0610` of gates.py and
exam's texts.

### What was run

1. The light checks of pass 7 of exam-1, run 1 (ruff, the lessons
   check against origin/main `7d59929`: 190 rows, release, ASCII: 1793
   files, provenance: ok), and (09:30 UTC):

       $ specfirst exam workflow
       .github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
       $ specfirst exam check
       seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
       seeds: ok

2. Each side against each merge (pass 7 of exam-1, run 2): for src/ and
   tests/ both merges hold exactly the changes of both sides.
3. docs/lessons.md (pass 7 of exam-1, run 3): rows 1 to 182 are main's,
   183 to 190 are the branch's 180 to 187 with their texts and tracks;
   185 to 190 are exam-2's.
4. Tests (pass 7 of exam-1, run 4): test_repeats.py `54 passed in
   3.85s`; `pytest -q -p no:cacheprovider tests/unit/test_seen.py
   test_canary_lines.py test_gates.py test_exam_job.py
   test_exam_workflow.py test_provenance.py` (09:50 UTC): `191 passed in
   20.07s`. Not run: test_exam_freeze.py (the merges change no file it
   tests; it is in the author's `make test`) and test_rounds.py, whose
   fixture generates a kit (a first run with it was stopped, as pass 7
   says).

### Answers to the questions of the brief, for exam-2

- **The merges keep both sides** (run 2). gates.py at `3fc0610` is main's
  file with the gates exam-1 and exam-2 and their helpers `_exam1`,
  `_exam2` added unchanged; read-3a's new checks (read back, cap,
  unpriced with their K17 to K22 texts) are main's.
- **Main's new code and the exam's job.** The job runs the API reader
  (`ledger.run_round`) and writes the records with `rounds.make`;
  api.py, ledger.py, units.py, score/rounds.py and score/roundcheck.py are
  unchanged by both merges. In `runs.score_reasons` the API branch (a
  failure, the purpose, sealed, canary, task folder, every answer read
  back) is unchanged; main's new reasons `unpriced`, `keys` and the CLI's
  `not_read_back` by `outputs.records` stand under `arm == "R"` for CLI
  runs, and `runs.run`'s mark (`started.json`) and `key_problems` are
  written by the CLI path, which the job does not take. `record.cost`
  sums the same four kinds (`KINDS`). What does reach an API run is
  main's canary scan (item 4, K23, K27; api.py lines 912 to 913): it reads
  a JSON file whole and line by line, splits lines at line feeds only, and
  by K23 finds every hit the scan before it found; the raw JSON of a
  decoded transcript line is not read (lesson 182), so an honest
  transcript stays clean. A hit would make a run of the round unscored
  (`canary`), which the job counts and the gate's planted round would
  show; that check is the author's gate exam-2 on `3fc0610` (queued,
  P13-N2). `outputs._lines`, which the scorer uses to read a run's out/
  files, now splits at line feeds only: a record holding U+2028 now reads
  back instead of breaking. The round record's counts and its `seen` per
  line come from `rounds.make`, unchanged.
- **The freeze.** Main's new code lies in held paths (src/), so a freeze
  tag made before `3fc0610` would be refused on it, as ADR-041 item 3
  says; none exists (`exam check`: no seed, no recipient).
- **The lessons and exam-2's citations**, each read against its row:
  exam-2.md 185 (line 217, the stubbed `ledger.run_round`), 186 and 187
  (lines 273 to 274, a process's output; one form, one constant), 188
  (line 318, scripts compared character for character), 189 (line 462,
  the tripwire `job.SEALED_WAITS`), 190 (line 628, a probe that straddled
  a commit); the chains of P3-N6 (133 to 135 -> 151 to 153 -> 176 to 178
  -> 182 to 184 -> 185 to 187, line 323), of P10-F2 (151 to 154 -> 176 to
  179 -> 182 to 185 -> 185 to 188, line 472) and of the track's six (149
  to 154 -> 174 to 179 -> 180 to 185 -> 183 to 188, line 452); and
  docs/state/exam.md lines 17 to 21 (183 to 188; 189 and 190 new, 186 and
  187 before). All point where they mean. exam-1's line 131 does not
  (pass 7 of exam-1, P7-F1); it is exam-1's text.

### Findings (must change)

None.

### Notes (not blocking)

- **P13-N1. docs/state/exam.md is one merge behind.** Its status says
  "main merged up to c3ecbfc" and has a bullet for `a4951d0` but none for
  `3fc0610` (its two conflicts, and its `make test` and gates once they
  have run); exam-2.md has a section for `6a68fdf` and names `7d59929`
  only in the renumbering parentheses.
- **P13-N2. The gates of `3fc0610`.** The author's `make test` and the
  clean-clone gates read-3a, exam-2 and exam-1 of `3fc0610` are queued;
  the gate exam-2's check "the job" is the one run that holds the
  planted round to main's new canary scan. Their output belongs in the
  reports (R8).

### What the signature covers

The merges `a4951d0` and `3fc0610` as code, workflow and text for exam-2.
Not the author's `make test` on `3fc0610`, its clean-clone gates, or a
later merge of main.

Verdict (pass 13): signed

## Pass 14 (on `b922978`): the docstring of `job.write_kits` (P12-N4)

Checked with `git show b922978` and `git show --stat b922978`; the code
of `write_kits` (`grep -n repo src/specfirst/exam/job.py`); the line
lengths (`awk 'length>100'` on job.py, against `line-length = 100` in
pyproject.toml). Not rerun: the author's `make test` (3024 passed).

- **The docstring is right.** `repo` is a `Path | None`; line 376 passes
  `root if repo is None else repo` to `freezes.kits_problems` as the
  repository whose tag is the freeze. "The repository that holds the tag
  of a sealed seed's freeze (default: the checkout)" says that, and
  matches `record_round`'s docstring ("its freeze tag in `repo`").
- **Nothing else changed.** One file, `src/specfirst/exam/job.py`, 3
  lines added and 2 removed, all inside the docstring. No code line, no
  gate check text (sealgate.py and gate1.py are not in the commit).
- **Line lengths.** The new lines are at most 92 characters; none is
  over 100.

### Findings (must change)

None.

### Notes (not blocking)

None.

### What the signature covers

The docstring of `write_kits` in `b922978`, as text only. Not a rerun of
the author's `make test`, or the gates.

Verdict (pass 14): signed

## After pass 14: the review of `b922978` with P3-N2 (pass 9 of exam-1)

`b922978` is not merged alone: it lands with read-1e's P3-N2 (ADR-041's
amendment of 2026-12-12) as one code merge (the base session,
2026-12-12). A fresh reviewer read its docstring again in the merged code,
with the merge of main `b9ff762` and P3-N2: pass 9 of
docs/reports/exam-1.review.md, on `355c8cf`, with an addendum on
`8696f1a`. Verdict there: signed, no finding. This file holds no new pass.
