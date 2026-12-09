# exam-2: sealed seeds that only a CI job opens (report)

Part exam-2 of the track exam: issue #57. Choices:
docs/decisions/ADR-041.md (decisions 10 to 16; pyrage approved by the base
session for the owner on 2026-12-08; points E and G wait for the base
session). The owner's guide: docs/exam.md. Code: `src/specfirst/exam/seeds.py`,
`job.py`, `command.py`, `workflow.py`, `sealgate.py`, and changes of
`gen/command.py` (`read_seed`), `kit.py`, `score/rounds.py` (`seen`),
`cli.py`, `gates.py`. Data: `kits/seeds/` (README, an index with no recipient
and no seed). Workflow: `.github/workflows/exam.yml`. Lock: pyrage 1.4.0 in
env/requirements.in and env/requirements.lock (five hashes); env/engines.json
written again (`specfirst engines manifest --write`). Tests:
`tests/unit/test_seeds.py`, `test_exam_job.py`, `test_exam_workflow.py`, a
new test in `test_rounds.py`. Gate: `specfirst gate exam-2`. No check calls a
model; nothing was spent.

The key pair, the secrets and the environment `exam` are the owner's acts
(ADR-041, point E). Everything up to them is built and gated; until they are
done the job reports which step is missing, writes no kit and ends well.

## What was built

| Piece | Where | What it does |
| --- | --- | --- |
| seed files | `exam.seeds`, `kits/seeds/` | `keygen`, `recipient`, `encrypt` (age, ASCII armored, through pyrage); the index `seeds.yaml` (recipient; per name a split, the seed's SHA-256, its kits and a sealed seed's one freeze, written once); `open_seed` decrypts in memory with SPECFIRST_SEED_KEY and holds the seed to the index |
| no plaintext in git | `seeds.problems`, `specfirst exam check` | every maintained file, whole and line by line, against the SHA-256 of every seed of the index and of every seen kit's seed; no private age key; the folder holds the files the index lists and the README |
| the job's steps | `exam.job`, `specfirst exam kits\|round\|record\|log` | kits: decrypt, refuse, write the kits outside every checkout; round: the API reader on them under a cap, the harness's output to a file; record: one round record of #47 per unit, its content check twice; log: the job's log read again |
| refusals | `job.refusals`, `job.recorded` | before any kit: a train kit, a seen kit, fewer than 5 kits, a round number already recorded, a sealed seed without a freeze tag or under another freeze than its own, a tag with a dev or test seed, a second sealed exam of a freeze |
| N5 of read-1e | `seeds.kits_problems`, `seeds.freeze_problems` | the kits of a seed and a sealed seed's freeze, written once; a freeze has one sealed seed: two rounds' kit sets are equal or share no kit, with no ledger beside the sealed seeds |
| counts only | `job.LINE_FORMS`, `job.say_checked`, `job.log_problems` | each line has a form of fixed words, integers, amounts and labels; it and each label go through #47's `roundcheck.why` against the kits' content, plus a block list of the seed's lines and the kits' seeds and IDs; a failing line is withheld and fails the job |
| not run | `job.not_run` | no recipient or no seed, no secret: a notice and a line each, no kit, exit 0; later steps say "not run" |
| the workflow | `.github/workflows/exam.yml`, `exam.workflow` | workflow_dispatch on main, environment `exam`, one job at a time, pinned actions, keys in fixed scripts only, one upload (the round records) as the last step |
| `seen` in round records | `score.rounds.seen_of` | per line, of the kits it scored, how many the seen list marks for the unit (`splits.seen_count`) |
| gate | `exam.sealgate`, `specfirst gate exam-2` | seeds, not run, refusals, the job on five sealed kits of a throwaway seed (planted API), the workflow; scratch removed |

## The acceptance points of issue #57, each planted first (R5)

| Point | Check | Planted |
| --- | --- | --- |
| no plaintext seed in git | `seeds.problems` on the checkout (unit test `test_no_plaintext_seed_and_no_private_key_is_in_git`, plants in `test_each_plant_is_found`; gate check "seeds") | a seed as a file, a seed as one line of a file, a seen kit's seed, a private key: each refused |
| a second sealed run is refused | `job.refusals` reads docs/rounds/ (unit test `test_a_second_sealed_exam_of_a_freeze_is_refused`; gate check "the job": the records of the job, copied into the scratch state, refuse the next run) | the first sealed exam passes; the second is refused before any kit |
| the job log passes #47's content check | `job.log_lines` with `roundcheck.why` (unit test `test_the_log_check_finds_each_planted_line`; gate check "the job" on the real log of kits, round and record) | a kit ID, a decision ID, a kit.yaml SHA-256, a gold value, the seed, a kit's seed, the study ID, a canary, a line of another form, a mask of another string: each found, never repeated in the problem line |

## Commands and output

The checks of the gate exam-2 (all but doctor, the unit tests and the clean
tree, which the clean-clone gate below runs), on slot 2 of the heavy lock,
on the working tree of 0754d00 (main merged) with the fix below
(2026-12-09):

```text
$ bash dev_sealgate.sh 2 sg3   # sealgate.seeds_check, not_run_check, refusals_check,
                               # job_check, workflow_check, done, each in turn
== seeds_check
  kits/seeds/ and every maintained file of the checkout: passes
  seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
  a scratch state: two seeds encrypted to a throwaway key: passes
  the seed opens with its key and is the seed of its index: passes
  planted, the seed file as a file: refused (notes.md: holds a seed in plaintext)
  planted, the seed as one line of a file: refused (notes.md: holds a seed in plaintext)
  planted, a kit's seed of a seen kit: refused (notes.md: holds a seed in plaintext)
  planted, a private key: refused (notes.md: holds a private age key)
  planted, a file the index does not list: refused (kits/seeds/spare.age: a file the index does not list)
  planted, a second recipient: refused (kits/seeds/seeds.yaml has a recipient already; ...)
  planted, a seed of fewer than 32 characters: refused (the seed file holds fewer than 32 characters: ...)
  planted, a name written twice: refused (the seed 'dev-1' exists; ...)
  planted, a train kit among a dev seed's kits: refused (kit 1 of the set is a train kit, not a dev kit)
  planted, a sealed seed that names no freeze: refused (a sealed seed names the one freeze it serves ...)
  planted, a freeze served by two sealed seeds: refused (the freeze gate-freeze-1 is served by the seed 'sealed-1' already; ...)
  planted, an index whose SHA-256 is not the seed's: refused (the seed 'dev-1' is not the one of kits/seeds/seeds.yaml (SHA-256 differs))
  planted, an index written by hand: a dev seed that names a freeze: refused (kits/seeds/seeds.yaml: seed 'dev-1': a dev seed serves no freeze)
-- PASS seeds_check (33.9 s)
== not_run_check
  no key pair, no seed, no secret: exit 0, 4 lines, no kit written
    ::notice title=exam::not run: kits/seeds/seeds.yaml names no recipient or no seed yet (docs/exam.md, steps 4 and 5)
    exam: not run: kits/seeds/seeds.yaml names no recipient or no seed yet (docs/exam.md, steps 4 and 5)
    ::notice title=exam::not run: the secret SPECFIRST_SEED_KEY of the environment exam is not set (docs/exam.md, steps 1 to 3)
    exam: not run: the secret SPECFIRST_SEED_KEY of the environment exam is not set (docs/exam.md, steps 1 to 3)
  its log, held to the content check: passes
  the seeds, no secret: exit 0, 1 lines, no kit written
    exam: not run: the secret SPECFIRST_SEED_KEY of the environment exam is not set (docs/exam.md, steps 1 to 3)
  its log, held to the content check: passes
  the next step: exam: round: no kits, not run: passes
  the next step: exam: record: no kits, not run: passes
  planted, a key that is not the recipient's (fails, never reported): refused (exam: the key does not open the seed sealed-1, or the seed is not the one of its index)
-- PASS not_run_check (0.8 s)
== refusals_check
  planted, a train kit (an index written by hand); no kit written: refused (exam: refused: kit 2 of the set is a train kit, not a dev kit)
  planted, a kit of the seed on the seen list; no kit written: refused (exam: refused: kit 7 of the set is on the seen list)
  planted, fewer than five kits (an index written by hand); no kit written: refused (exam: refused: an exam takes at least 5 kits)
  planted, a round number already recorded; no kit written: refused (exam: refused: round 2 is recorded already (1 unit))
  planted, a sealed seed without a freeze tag; no kit written: refused (exam: refused: a sealed seed needs a freeze tag)
  planted, a sealed seed under another freeze; no kit written: refused (exam: refused: the seed sealed-1 serves another freeze)
  planted, a freeze tag with a dev seed; no kit written: refused (exam: refused: a freeze tag is for a sealed seed only)
-- PASS refusals_check (0.1 s)
== job_check
  exam kits: 5 sealed kits written: passes
  exam round: the reader through a planted API, counts only: passes
  exam record: 4 round records, written once: passes
    mod-ae-emergence/round-001.json: split sealed, freeze gate-freeze-1, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
    mod-populations/round-001.json: split sealed, freeze gate-freeze-1, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
    mod-treatment/round-001.json: split sealed, freeze gate-freeze-1, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
    tfl-ae-summary/round-001.json: split sealed, freeze gate-freeze-1, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
  | exam: seed sealed-1 (sealed), 5 kits, round 1
  | exam: sealed for the freeze gate-freeze-1
  | exam: 5 kits written (sealed)
  | exam: ok
  | exam: round: 5 runs, 5 scored, 0 failed, 0 not started; USD 0.00 of a cap of USD 10.00
  | exam: ok
  | exam: record: mod-ae-emergence, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: record: mod-populations, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: record: mod-treatment, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: record: tfl-ae-summary, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: ok
  | (1 mask commands, which the runner takes and never shows)
  the job's log passes #47's content check (acceptance): passes
  planted, a kit ID as a seed's name: refused (exam: log: line 13 holds a kit ID)
  planted, a decision ID as a freeze tag: refused (exam: log: line 13 holds a decision ID)
  planted, the SHA-256 of a kit.yaml as a freeze tag: refused (exam: log: line 13 holds the SHA-256 of a kit.yaml)
  planted, a gold value as a seed's name: refused (exam: log: line 13 is not a line of the exam's own)
  planted, a line of the seed: refused (exam: log: line 13 holds a line of the seed)
  planted, a kit's seed: refused (exam: log: line 13 holds a line of the seed)
  planted, the study ID: refused (exam: log: line 13 holds a kit ID)
  planted, a canary of the kits: refused (exam: log: line 13 is not a line of the exam's own)
  planted, a line of another form: refused (exam: log: line 13 is not a line of the exam's own)
  planted, a mask of another string: refused (exam: log: line 13 is not a line of the exam's own)
  planted, a second sealed exam of the freeze (acceptance): refused (exam: refused: a sealed round of the freeze gate-freeze-1 exists (4 records))
-- PASS job_check (674.9 s)
== workflow_check
  .github/workflows/exam.yml: passes
  planted, a second upload: refused (job exam, step 8: the one upload is the last step, ...)
  planted, an upload of the kits: refused (job exam, step 8: the one upload is the last step, ...)
  planted, a key in the record step: refused (job exam, step 6: the step that holds SPECFIRST_SEED_KEY runs one of the scripts ...)
  planted, the kits copied into the records' folder: refused (job exam, step 3: the folder of the round records is named by RECORD_SCRIPT alone, ...)
  planted, no record step: refused (job exam: 0 steps run RECORD_SCRIPT and 1 upload; one of each: ...)
-- PASS workflow_check (0.1 s)
== done
removed /tmp/specfirst-exam2-...
-- PASS done (0.0 s)
SEALGATE PASS
```

The records score no line: each of the five runs is left out as
`set_unknown`, since the API reader's `api.json` does not yet name its input
selection (see Limits). The round step's "5 scored" is the harness's count
of answers scored; the record's lines need the selection too.

The first run of these checks on real kits (the run before, same slot) found
a defect of the gate itself: its planted round had a cap of USD 1, under
the reserve `ledger.may_start` holds for the next run (the largest of twice
the dearest run, the bound of the request and USD 1). All five runs were
"not started", no record was written, and so the second sealed exam was not
refused:

```text
  exam round: the reader through a planted API, counts only: FAILS: exam: round: 5 runs, 0 scored, 0 failed, 5 not started; USD 0.00 of a cap of USD 1.00; exam: FAILED
  exam record: 0 round records, written once: FAILS: exam: FAILED; exam: FAILED (RoundError)
  planted, a second sealed exam of the freeze (acceptance): NOT REFUSED:
-- FAIL job_check (810.1 s)
SEALGATE FAIL
```

The planted round now takes the cap of read-2c's gate, USD 10
(`sealgate.CAP_USD`; nothing is spent), docs/exam.md says in step 6 which cap
starts a run, and lesson 129 says why the light tests missed it (the unit
test of the round step stubs `ledger.run_round`).

(Long problem lines shortened with "..." here; the gate log holds them whole.)

The whole light unit suite on the tree of 433fb1d (exam-2, before main was
merged), on slot 2:

```text
$ python -m pytest -m "not evidence" -q -p no:cacheprovider
2478 passed, 77 deselected in 5823.54s (1:37:03)
```

The new `seen` count of the round records, planted first (R5): a pytest
plugin that replaces `rounds.seen_of` by one that counts no kit as seen
(no fill) fails the new test of tests/unit/test_rounds.py; as committed, the
file passes (slot 2, 2026-12-09):

```text
$ bash r5_seen.sh 2   # pytest -p r5_noseen tests/unit/test_rounds.py, then without it
== planted: no fill
>       assert scored and all(line["seen"] == {"seen": 1, "of": 1} for line in scored)
E       AssertionError: assert ([{'selection': 'docs', 'arm': 'C', ...}, ...] and False)
tests/unit/test_rounds.py:119: AssertionError
FAILED tests/unit/test_rounds.py::test_a_kit_on_the_seen_list_counts_as_seen_for_its_unit_only
1 failed, 22 passed in 1719.21s (0:28:39)
== as committed
23 passed in 2036.06s (0:33:56)
```

## The gate on clean clones

To be filled in from the gate logs.

## For the owner

- The steps, in order: docs/exam.md, "The owner's steps" (ADR-041, point
  E). Until they are done the workflow can be run and ends well, saying
  which step is missing.
- After the merge every checkout runs `make install` once: pyrage is new in
  the lock.
- An exam's round records come back as the artifact `exam-rounds`; they
  are committed into docs/rounds/ by hand, and that commit is what refuses
  a second sealed exam of the freeze.

## Limits

- The reader of the job is the API reader. Its `api.json` does not yet name
  its input selection and unit hashes (ADR-037, decision 13), so
  `rounds.make` counts each run of the job as `set_unknown` and a record of
  the job scores no line. The read track owns that change; the job, the
  records and their checks are in place for it.
- The owner holds the key: the job keeps seeds, kits and gold from agents
  and contributors, not from the owner, and trusts GitHub's hosted runner.
- A second sealed exam is refused only once the first one's records are
  committed. Between the two, the owner's review of the environment is the
  guard, and one exam runs at a time.
- A seed retyped with other spacing, or encoded, is beyond the plaintext
  check (ADR-041, decision 12).
