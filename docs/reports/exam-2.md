# exam-2: sealed seeds that only a CI job opens (report)

Part exam-2 of the track exam: issue #57. Choices:
docs/decisions/ADR-041.md (decisions 10 to 16; pyrage approved by the base
session for the owner on 2026-12-08; points E and G wait for the base
session). The owner's guide: docs/exam.md. Code: `src/specfirst/exam/seeds.py`,
`job.py`, `command.py`, `workflow.py`, `sealgate.py`, and changes of
`gen/command.py` (`read_seed`), `kit.py`, `score/rounds.py` (`seen`),
`cli.py`, `gates.py`. Review: docs/reports/exam-2.review.md. Data: `kits/seeds/` (README, an index with no recipient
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
| seed files | `exam.seeds`, `kits/seeds/` | `keygen`, `recipient`, `encrypt` (age, ASCII armored, through pyrage; `--new` draws the seed in memory, so no plaintext seed file exists); the index `seeds.yaml` (recipient; per name a split, the seed's SHA-256, its kits and a sealed seed's one freeze in the round record's form, written once; a sealed seed is no other seed of the index); `open_seed` decrypts in memory with SPECFIRST_SEED_KEY and holds the seed to the index |
| no plaintext in git | `seeds.problems`, `seeds.history_problems`, `specfirst exam check [--history]` | every maintained file, whole, line by line and each run of a seed's alphabet inside a line, against the SHA-256 of every seed of the index and of every seen kit's seed, and each run as the set seed of a seen kit; with `--history`, every blob of every commit; no private age key; the folder holds the files the index lists and the README |
| the job's steps | `exam.job`, `specfirst exam kits\|round\|record\|log` | kits: decrypt, refuse, write the kits outside every checkout; round: the API reader on them under a cap, the harness's output to a file; record: one round record of #47 per unit, its content check twice; log: the job's log read again |
| refusals | `job.refusals`, `job.recorded` | before any kit: a train kit, a seen kit, fewer than 5 kits, a round number already recorded, a sealed seed without a freeze tag or under another freeze than its own, a tag with a dev or test seed or of another form, one seed under a sealed name and another, a sealed seed whose code (fail closed: every path but docs/, kits/, tests/, scripts/, the rest of .github/ and the texts of the top folder; and the unit hashes) is not that of its freeze tag's commit (review N9; until 2026-12-11 a sealed seed while `job.SEALED_WAITS` named ADR-037 decision 13), a second sealed exam of a freeze; after the round, no record of a sealed round that scores no line or names a hash other than its freeze's, or of a line with some of the kits |
| N5 of read-1e | `seeds.kits_problems`, `seeds.freeze_problems` | the kits of a seed and a sealed seed's freeze, written once; a freeze has one sealed seed: two rounds' kit sets are equal or share no kit, with no ledger beside the sealed seeds |
| counts only | `job.LINE_FORMS`, `job.say_checked`, `job.log_problems` | each line has a form of fixed words, integers, amounts and labels; it and each label go through #47's `roundcheck.why` against the kits' content, plus a block list of the seed's lines and the kits' seeds and IDs; a failing line is withheld and fails the job; the mask commands go to descriptor 3, past the log file |
| not run | `job.not_run` | no recipient or no seed, no secret: a notice and a line each, no kit, exit 0; later steps say "not run" |
| the workflow | `.github/workflows/exam.yml`, `exam.workflow` | workflow_dispatch on main, environment `exam`, one job at a time, fixed workflow, job and step keys, the steps of `STEPS` in order, a checkout of main at its reviewed pin with the whole history and no credentials, the scripts of `RUN_SCRIPTS` character for character with the `env` of `ENVS`, keys in fixed scripts only, every step of the exam's own teed into exam.log, one upload (the round records) as the last step |
| `seen` in round records | `score.rounds.seen_of` | per line, of the kits it scored, how many the seen list marks for the unit (`splits.seen_count`) |
| gate | `exam.sealgate`, `specfirst gate exam-2` | seeds (the checkout, its history, plants in files and in a scratch repository), not run, refusals (a second sealed exam on a committed record), the job's steps as processes on five dev kits of a throwaway seed (planted API), its captured output held to the check, the workflow; scratch removed |

## The acceptance points of issue #57, each planted first (R5)

| Point | Check | Planted |
| --- | --- | --- |
| no plaintext seed in git | `seeds.problems` on the checkout (unit test `test_no_plaintext_seed_and_no_private_key_is_in_git`, plants in `test_each_plant_is_found`; gate check "seeds"); `seeds.history_problems` on every blob of the history (`exam check --history`: the job's first step and the gate) | a seed as a file, as one line, inside a line, on a command line, inside a longer run of hexadecimal digits; a seen kit's seed, the set seed of a seen kit; a seed committed and removed later; a private key: each refused |
| a second sealed run is refused | `job.refusals` reads docs/rounds/ (unit test `test_a_second_sealed_exam_of_a_freeze_is_refused`; gate check "refusals": a sealed record committed to the scratch state refuses the next exam of its freeze) | the first sealed exam passes; the second is refused before any kit |
| the job log passes #47's content check | `job.log_lines` with `roundcheck.why` (unit test `test_the_log_check_finds_each_planted_line`; gate check "the job" on what the processes of the kits, round and record steps printed, stdout and stderr) | a kit ID, a decision ID, a kit.yaml SHA-256, a gold value, the seed, a mask command of the seed, a kit's seed, the study ID, a canary, a line of another form, a mask of another string, a kit ID printed past the job's printer: each found, never repeated in the problem line |

## Commands and output

The checks of the gate exam-2 (all but doctor, the unit tests and the clean
tree, which the clean-clone gate below runs), on slot 2 of the heavy lock,
on the working tree of the review's changes (2026-12-09). The job's steps
run as processes of their own, as in the workflow; the lines marked `|` are
what they printed, stdout and stderr:

```text
$ bash dev_sealgate.sh 2 f6b   # sealgate.seeds_check, not_run_check, refusals_check,
                               # job_check, workflow_check, done, each in turn
== seeds_check
  kits/seeds/ and every maintained file of the checkout: passes
  seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
  a scratch state: two seeds encrypted to a throwaway key: passes
  the seed opens with its key and is the seed of its index: passes
  planted, the seed file as a file: refused (notes.md: holds a seed in plaintext)
  planted, the seed as one line of a file: refused (notes.md: holds a seed in plaintext)
  planted, the seed inside a line: refused (notes.md: holds a seed in plaintext)
  planted, the seed inside a run of hexadecimal digits: refused (notes.md: holds a seed in plaintext)
  planted, a kit's seed of a seen kit: refused (notes.md: holds a seed in plaintext)
  planted, the seed of the set of a seen kit, on a command line: refused (notes.md: holds a seed in plaintext)
  planted, a private key: refused (notes.md: holds a private age key)
  every blob of the history of the checkout: passes
  seeds: the history: 4327 blobs read
  planted, a seed committed and removed later (the tree is clean: 0 problems): refused (history: notes.md (blob cce6d4c0ac9f): holds a seed in pla ...
  planted, a file the index does not list: refused (kits/seeds/spare.age: a file the index does not list)
  planted, a second recipient: refused (kits/seeds/seeds.yaml has a recipient already; a new key is a decision of its own (ADR), and every seed is ...
  planted, a seed of fewer than 32 characters: refused (the seed file holds fewer than 32 characters: a dev, test or sealed seed holds at least 12 ...
  planted, a name written twice: refused (the seed 'dev-1' exists; a seed never changes, a new one is a new name)
  planted, a train kit among a dev seed's kits: refused (kit 1 of the set is a train kit, not a dev kit)
  planted, a sealed seed that names no freeze: refused (a sealed seed names the one freeze it serves (a tag: lower case letters, digits and . _ -, ...
  planted, a freeze served by two sealed seeds: refused (the freeze gate-freeze-1 is served by the seed 'sealed-1' already; a freeze has one seale ...
  planted, a freeze tag a round record refuses: refused (a sealed seed names the one freeze it serves (a tag: lower case letters, digits and . _ - ...
  planted, the seed of a dev seed as a sealed seed: refused (the seed is the seed 'dev-1' already; a sealed seed is no other seed of the index (a  ...
  planted, an index whose SHA-256 is not the seed's: refused (the seed 'dev-1' is not the one of kits/seeds/seeds.yaml (SHA-256 differs))
  planted, an index written by hand: a dev seed that names a freeze: refused (kits/seeds/seeds.yaml: seed 'dev-1': a dev seed serves no freeze)
  planted, an index written by hand: the sealed seed also a dev seed: refused (kits/seeds/seeds.yaml: the seeds 'dev-2', 'sealed-1' are one seed;  ...
-- PASS seeds_check (99.7 s)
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
  planted, a key that is not the recipient's (fails, never reported): refused (exam: the key does not open the seed sealed-1, or the seed is not t ...
-- PASS not_run_check (0.5 s)
== refusals_check
  planted, a train kit (an index written by hand); no kit written: refused (exam: refused: kit 2 of the set is a train kit, not a dev kit)
  planted, a kit of the seed on the seen list; no kit written: refused (exam: refused: kit 7 of the set is on the seen list)
  planted, fewer than five kits (an index written by hand); no kit written: refused (exam: refused: an exam takes at least 5 kits)
  planted, a round number already recorded; no kit written: refused (exam: refused: round 2 is recorded already (1 unit))
  planted, a sealed seed without a freeze tag; no kit written: refused (exam: refused: a sealed seed needs a freeze tag)
  planted, a sealed seed under another freeze; no kit written: refused (exam: refused: the seed sealed-1 serves another freeze)
  planted, a freeze tag with a dev seed; no kit written: refused (exam: refused: a freeze tag is for a sealed seed only)
  planted, a sealed exam while a record scores no API run; no kit written: refused (exam: refused: a sealed exam waits until a round record scores ...
  planted, the sealed seed also a dev seed (an index written by hand); no kit written: refused (exam: refused: the seed sealed-1 is also the seed  ...
  planted, a second sealed exam of the freeze, its record committed (acceptance; the wait lifted); no kit written: refused (exam: refused: a seale ...
-- PASS refusals_check (0.1 s)
== job_check
  exam kits: 5 dev kits written, a process of its own: passes
  exam round: the reader through a planted API, counts only: passes
  exam record: 4 round records, written once: passes
    mod-ae-emergence/round-001.json: split dev, freeze None, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
    mod-populations/round-001.json: split dev, freeze None, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
    mod-treatment/round-001.json: split dev, freeze None, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
    tfl-ae-summary/round-001.json: split dev, freeze None, 0 kits, 0 lines, left out 5 (set_unknown 5)
      #47's check of a committed record: passes
  a sealed exam waits while no record scores an API run (job.SEALED_WAITS: ADR-037, decision 13): passes
  | exam: seed dev-1 (dev), 5 kits, round 1
  | exam: 5 kits written (dev)
  | exam: ok
  | exam: round: 5 runs, 5 scored, 0 failed, 0 not started; USD 0.00 of a cap of USD 10.00
  | exam: ok
  | exam: record: mod-ae-emergence, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: record: mod-populations, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: record: mod-treatment, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: record: tfl-ae-summary, round 1: 0 kits, 0 lines, 5 runs left out; the content check passed
  | exam: ok
  the seed's mask commands past the log: 1 in their own file, 0 in the log: passes
  the job's log, the output of its processes, passes #47's content check (acceptance): passes
  planted, a kit ID printed past the job's printer, in the output of its process: refused (exam: log: line 16 holds a kit ID)
  planted, a kit ID as a seed's name: refused (exam: log: line 11 holds a kit ID)
  planted, a decision ID as a freeze tag: refused (exam: log: line 11 holds a decision ID)
  planted, the SHA-256 of a kit.yaml as a freeze tag: refused (exam: log: line 11 holds the SHA-256 of a kit.yaml)
  planted, a gold value as a seed's name: refused (exam: log: line 11 is not a line of the exam's own)
  planted, a line of the seed: refused (exam: log: line 11 holds a line of the seed)
  planted, a mask command of the seed in the log file: refused (exam: log: line 11 holds a line of the seed)
  planted, a kit's seed: refused (exam: log: line 11 holds a line of the seed)
  planted, the study ID: refused (exam: log: line 11 holds a kit ID)
  planted, a canary of the kits: refused (exam: log: line 11 is not a line of the exam's own)
  planted, a line of another form: refused (exam: log: line 11 is not a line of the exam's own)
  planted, a mask of another string: refused (exam: log: line 11 is not a line of the exam's own)
-- PASS job_check (851.8 s)
== workflow_check
  .github/workflows/exam.yml: passes
  planted, a second upload: refused (job exam, step 8: the one upload is the last step, on success alone (no `if`, no `env`), with {'name': 'exam- ...
  planted, an upload of the kits: refused (job exam, step 8: the one upload is the last step, on success alone (no `if`, no `env`), with {'name':  ...
  planted, a key in the record step: refused (job exam, step 6: the step that holds SPECFIRST_SEED_KEY runs one of the scripts of specfirst.exam.w ...
  planted, the kits copied into the records' folder: refused (job exam, step 3: the folder of the round records is named by RECORD_SCRIPT alone, s ...
  planted, no record step: refused (job exam: 0 steps run RECORD_SCRIPT and 1 upload; one of each: the round records are the job's one artifact)
  planted, a checkout of another ref: refused (job exam, step 1: the checkout's `with` is {'persist-credentials': False, 'fetch-depth': 0}, word f ...
  planted, a checkout of a fork: refused (job exam, step 1: the checkout's `with` is {'persist-credentials': False, 'fetch-depth': 0}, word for wo ...
  planted, continue-on-error on the step of the log's check: refused (job exam, step 7: the keys continue-on-error; a step of the exam has name, u ...
  planted, a container for the job: refused (job exam: the keys container; a job of the exam has if, runs-on, environment, timeout-minutes, permis ...
  planted, the records' folder written as ${RUNNER_TEMP}/rounds: refused (job exam: its `run` scripts are RUN_SCRIPTS of specfirst.exam.workflow,  ...
  planted, the mask commands into the log file: refused (job exam: its `run` scripts are RUN_SCRIPTS of specfirst.exam.workflow, word for word, in ...
-- PASS workflow_check (0.2 s)
== done
removed /tmp/specfirst-exam2-...
-- PASS done (0.0 s)
SEALGATE PASS
```

The records of the dev round score no line: each of the five runs is left
out as `set_unknown`, since the API reader's `api.json` did not yet name its
input selection. The round step's "5 scored" is the harness's count of
answers scored; the record's lines need the selection too. So the gate held
`job.SEALED_WAITS` set, and a sealed exam was refused. That was before the
merge of main `a9f80b1` (read-3a); since then each record scores a line,
the wait is lifted and a sealed exam is held to the code of its freeze
(below, "The merge of main a9f80b1 and pass 10").

The three test files of exam-2 and the light checks on the same tree:

```text
$ bash tests3.sh   # ruff; exam workflow; exam check --history; pytest of the three files
All checks passed!
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
seeds: 0 encrypted (dev 0, test 0, sealed 0); no recipient yet
seeds: the history: 4331 blobs read
seeds: ok
$ python -m pytest -q tests/unit/test_seeds.py tests/unit/test_exam_job.py tests/unit/test_exam_workflow.py
129 passed in 39.95s
```

What `exam check --history` costs on this repository (one process, under WSL
on a Windows drive), with no seen row and with one planted seen row, which
tries every run of every blob as the seed of a seen kit's set (before the
run is hashed once and each kit's suffix on a copy, which makes it cheaper):

```text
$ python probe_history_cost.py .
no seen row: 4327 blobs, 0 problems, 52.4 s
one seen row: 4327 blobs, 0 problems, 12260 runs tried, 65.9 s
```

Before the review, the first run of these checks on real kits found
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
starts a run, and lesson 185 says why the light tests missed it (the unit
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

## The review and what changed

The first fresh-context review (docs/reports/exam-2.review.md, on 0f15048)
did not sign: eight findings, F1 to F8, and nine notes, N1 to N9. Each is
answered in the code, its plant and the documents:

| Finding | Change | Planted (R5) |
| --- | --- | --- |
| F1 tag forms disagree | `seeds.TAG` is the round record's form (`roundcheck.FREEZE`); `catalog@4` is refused by `encrypt` and the job | `catalog@4`, `Catalog-4`, `4-freeze`; a test that the two forms are one |
| F2 a sealed exam scores nothing and closes its freeze | the job refuses a sealed seed while `job.SEALED_WAITS` names ADR-037 decision 13; the gate holds the flag to its dev records; `exam record` keeps no sealed round whose record scores no line; docs/exam.md step 6 | a sealed exam refused before any kit; a sealed record of no line refused |
| F3 the key and seeds on the agents' machine | `encrypt --new` (no plaintext seed file); the guide: key into the secret and a password manager, then deleted; steps 2 and 3 while no session runs; the limit names the agents' machine | a new seed leaves only its `.age` file |
| F4 one seed as dev and sealed | the index, `encrypt` and the job refuse a sealed seed that is any other seed of the index | in the index, in `encrypt` (dev then sealed, sealed then test, two sealed), in the job (both names) |
| F5 a seed inside a line, a seen set seed, history | runs of a seed's alphabet inside a line, 64-digit windows of hexadecimal runs, `<run>/kit-<n>` against the seen list; `exam check --history` (job and gate) | a seed in a line, on a command line, in a hexadecimal run; a seen kit's set seed; a seed committed and removed |
| F6 the log checked on the printer's list | the gate runs the kits, round and record steps as processes, `2>&1`, under `GITHUB_ACTIONS=true`, and checks what they printed; the check step is teed into exam.log | a kit ID printed past the printer |
| F7 the workflow check misses weakenings | fixed job and step keys; the checkout's `with` word for word; every `run` script one of `RUN_SCRIPTS` | another ref, a fork, a shallow checkout, continue-on-error (step and job), a container, services, an `if` elsewhere, `${RUNNER_TEMP}/rounds`, the records' folder from its parent, a script of its own |
| F8 the seed written to exam.log | mask commands to descriptor 3 (`exec 3>&1`, `--mask-fd 3`); a mask command in the log is refused | a mask command of the seed in the log; the mask lines go to their own channel |
| N1 | a line with some of the kits and not all fails `exam record` (`PartialLine`); "the exam's alone" stated as a rule | a line of 3 of 5 kits |
| N2 | docs/exam.md step 6: a seed whose kit cannot be written is done | - |
| N3 | the kits' secrets and content are read inside the `try`; class names only | an error that names a kit |
| N4 | cli.py help names `record` | - |
| N5 | docs/exam.md "What is in the repository" names the kits and the freeze | - |
| N6 | decision 10: the key pair and `.age` files are random by design, written once | - |
| N7 | the clean-clone section below | - |
| N8 | the acceptance test finds a seed once the index has one (the plants above show it) | - |
| N9 | decision 16 and the limit: a sealed exam runs main as it is | - |

Lessons 186 (a check of what a program shows reads the process's output) and
187 (one form, one constant).

The second review (pass 2 of docs/reports/exam-2.review.md, on a200136)
judged F1 to F6, F8 and the notes fixed and planted, F7 partly, and did not
sign for one new finding; its notes follow it:

| Finding | Change | Planted (R5) |
| --- | --- | --- |
| P2-F1 the workflow's keys and the steps' `env` | the workflow has no key but `TOP_KEYS` (no `env`, no `defaults`); each `run` step's `env` is the one `workflow.ENVS` gives its script, word for word; an action's step has none | `BASH_ENV` in the workflow's env and on the kits step, `PYTHONPATH`, `LD_PRELOAD`, `SPECFIRST_ROOT`, a working directory for every run, an env on the record step and on the checkout |
| P2-N1 one constant | `seeds.TAG` is `roundcheck.FREEZE` itself | the test holds them the same object |
| P2-N2 a seed the check cannot find in a line | `encrypt` refuses a seed that is not one line of 32 or more of A-Z a-z 0-9 _ - | a seed with spaces, of two lines, with dots |
| P2-N3 a shallow clone | `exam check --history` fails on a shallow clone | a clone of depth 1 |
| P2-N4 the gate's processes | the driver refuses another tree's specfirst; decision 15 states that the gate calls the steps' functions and the review ran the scripts word for word | - |
| P2-N5 the acceptance on a hand-made record | stated in decision 16, for the day `job.SEALED_WAITS` is lifted; done with the amendment of 2026-12-11 (pass 10): the gate runs a sealed round and refuses a second exam on its records | - |
| P2-N6 the key on a screen | docs/exam.md step 3: `gh secret set ... < key file`, never `cat` in the app's Terminal panel | - |

The gate's check of the workflow alone, and the three test files, on the
answer to pass 2:

```text
$ bash wfcheck.sh   # sealgate.workflow_check (light: no kit)
  .github/workflows/exam.yml: passes
  ...
  planted, BASH_ENV on the kits step: refused (job exam, step 4: its `env` is {...}, word for word: no other variable ...)
  planted, PYTHONPATH on the kits step: refused (job exam, step 4: its `env` is {...}, word for word: no other variable ...)
  planted, SPECFIRST_ROOT on the kits step (another index, other records): refused (job exam, step 4: its `env` is {...}, ...)
  planted, BASH_ENV in the workflow's env: refused (the workflow has the keys env; it has name, on, permissions, concurrency, jobs only (no env, no defaults))
  planted, defaults.run.working-directory: refused (the workflow has the keys defaults; it has name, on, permissions, concurrency, jobs only (no env, no defaults))
-- PASS workflow_check
$ bash tests3.sh
All checks passed!
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
seeds: the history: 4377 blobs read
seeds: ok
140 passed in 39.85s
```

The third review (pass 3, on 168796d, the merge of real-6) judged P2-F1
fixed and planted and the merge sound, and did not sign for two new
findings:

| Finding | Change | Planted (R5) |
| --- | --- | --- |
| P3-F1 any SHA passes as a pin; the action steps are free | each action is its reviewed pin (`workflow.CHECKOUT_USES`, `UPLOAD_USES`); the steps are `workflow.STEPS`, in order, each once | the checkout and the upload pinned to other commits, a second checkout, no checkout, two scripts swapped |
| P3-F2 scripts compared with line ends folded | every `run` is compared character for character; lesson 188 | `exec 3>&1` joined to the next line; a line end before the `2>&1 \| tee` of the kits, the round and the record |
| P3-N1, P3-N2 YAML tricks, a secret in a step's name | none: GitHub refuses such a file, and masks a secret no code receives | - |
| P3-N3 the test of one constant | the test reads the module's source for the import and `TAG = FREEZE` | - |
| P3-N4 a seed glued to other characters | a seed file's seed is 64 hexadecimal digits on one line, which the check finds glued to anything | a seed glued on both sides; seeds of other forms refused |
| P3-N5 `gh` is not in WSL here | docs/exam.md step 3: the editor route first, `gh` where it is installed | - |
| P3-N6 old lesson numbers in passes 1 and 2 | the reviews' texts stay as written: their lessons 133, 134 and 135 are 185, 186 and 187 (151 to 153 before the merge of main a9f80b1, 176 to 178 before that of c3ecbfc, 182 to 184 before that of 7d59929) | - |
| P3-N7 main moved | merged again before the gates of the final commit | - |

The gate's check of the workflow alone, and the three test files, on the
answer to pass 3 (the plants of P3-F1 and P3-F2 among those the earlier
passes planted):

```text
$ bash wfcheck.sh   # sealgate.workflow_check (light: no kit)
  .github/workflows/exam.yml: passes
  ...
  planted, the checkout pinned to another commit: refused (job exam, step 1: the action actions/checkout@1111... is not a reviewed pin (...): a commit SHA may name a fork's commit)
  planted, a second checkout: refused (job exam: its steps are STEPS of specfirst.exam.workflow, in order, each once: ...)
  planted, `exec 3>&1` joined to the next line (the masks into the log): refused (job exam: its `run` scripts are RUN_SCRIPTS of specfirst.exam.workflow, character for character, ...)
  planted, a line end before `2>&1 | tee` (the output past the log): refused (job exam: its `run` scripts are RUN_SCRIPTS ..., character for character, ...)
  planted, an env on the checkout: refused (job exam, step 1: an action's step of the exam has no `env`)
-- PASS workflow_check
$ bash tests3.sh
All checks passed!
.github/workflows/exam.yml: the key of the exam only in the step of the environment exam, every action pinned, counts only
seeds: the history: 4453 blobs read
seeds: ok
153 passed in 59.19s
```

The fourth review (pass 4, on 13323db) judged P3-F1 and P3-F2 fixed and
planted (24 edits of the workflow tried, none reached a step that holds the
key) and did not sign for one finding:

| Finding | Change | Planted (R5) |
| --- | --- | --- |
| P4-F1 the editor and the clipboard keep the key on the agents' machine | docs/exam.md step 3: no editor; `clip.exe < key file`, clipboard history and its sharing off first, the clipboard overwritten at once; "The limit" names the clipboard; ADR-041 decision 10 and point E | - (a step of the owner's, no code) |
| P4-N1 the gate plants 2 of P3-F1's 4 | the gate plants the upload pinned to another commit and no checkout too | the two plants |
| P4-N2 the key's variable in a step's name | none: masked, as P3-N2 | - |
| P4-N3 no output for the pass-3 answer; a stale row | the output above; the workflow row of "What was built" | - |
| P4-N4 `gh ... < file` in PowerShell | step 3 says bash | - |

The gate's check of the workflow alone on the answer to pass 4 (the two
plants of P4-N1 among the 23):

```text
$ bash wfcheck.sh   # sealgate.workflow_check (light: no kit)
  .github/workflows/exam.yml: passes
  ...
  planted, the upload pinned to another commit: refused (job exam, step 8: the action actions/upload-artifact@2222... is not a reviewed pin (...): a commit SHA may name a fork's commit)
  planted, no checkout: refused (job exam: its steps are STEPS of specfirst.exam.workflow, in order, each once: ...)
  ...
-- PASS workflow_check
$ bash tests3.sh
153 passed in 44.10s
```

The fifth review (pass 5, on efcd02f) judged P4-F1 fixed (a key with LF,
CRLF, two LF or blanks around it opens the seed; `clip.exe` is on WSL's
path) and the two new plants sound, and did not sign for one finding:

| Finding | Change | Planted (R5) |
| --- | --- | --- |
| P5-F1 a page of the browser's usual window may keep the pasted key in its saved session on C: | docs/exam.md step 3: both secrets in a private window of the browser, closed after; "The limit", ADR-041 decision 10, point E and its Consequences | - (a step of the owner's, no code) |
| P5-N1 which password manager | step 3: one locked by its own master password, or on another device; not the browser's saved passwords on this PC | - |
| P5-N2 other programs that keep the clipboard; the names in Settings | step 3: no clipboard manager, Phone Link or remote desktop; the names may differ by version | - |
| P5-N3 no output for the pass-4 answer | the output above | - |
| P5-N4 no test of the key's line end | `test_a_key_pasted_with_a_line_end_opens_the_seed` (LF, CRLF, two LF, blanks) | the key not stripped: 4 failed |
| P5-N5 the other texts of the limit | ADR-041's Consequences, the report's Limits and kits/seeds/README.md name the clipboard, an editor and a browser too | - |

```text
$ bash plant_strip.sh   # seeds._identity without .strip(), on a copy in /tmp
planted: the key is not stripped
...   (the last three lines of the output: two of the four FAILED lines)
FAILED tests/unit/test_seeds.py::test_a_key_pasted_with_a_line_end_opens_the_seed[around2]
FAILED tests/unit/test_seeds.py::test_a_key_pasted_with_a_line_end_opens_the_seed[around3]
4 failed, 65 deselected in 0.74s
$ bash tests3.sh
All checks passed!
157 passed in 43.15s
```

The sixth review (pass 6, on cc69436) signed: P5-F1 fixed, P5-N1 to P5-N5
answered, no finding that must change. Its notes, answered in the next
commit (pass 7 reviews that change alone):

| Note | Change |
| --- | --- |
| P6-N1 a password manager on another device has no route for the key | step 3: the vault opened in the same private window or in its own program; "another device" dropped |
| P6-N2 `ANTHROPIC_API_KEY` left on the clipboard | step 3: overwrite the clipboard again if it went through it, then close the window |
| P6-N3 cut output without a mark | the plant's output just above says which lines it shows |
| P6-N4 the owner's Windows session while steps 2 and 3 run | none in pass 6's answer, whose reason pass 7 (P7-N4) found in no text of the limit; docs/exam.md "The limit, stated" now states it |
| P6-N5 the key on the clipboard itself | ADR-041's Consequences, the report's Limits and kits/seeds/README.md name it |

The seventh review (pass 7, on c68320a) signed: docs only, P6-N1, P6-N2,
P6-N3 and P6-N5 answered, P6-N4 declined with a reason. Its notes, answered
in the next commit (pass 8 reviews that change: docs/exam.md step 3 and
"The limit, stated", ADR-041 point E, the report's order and
docs/state/gen.md):

| Note | Change |
| --- | --- |
| P7-N1 the pass-6 block before the pass-5 output | moved after it |
| P7-N2 the vault opened after the copy | step 3 in lettered steps a to f, in the owner's order: the vault opened in b, before the copy in c |
| P7-N3 "in its own program" on this PC | step 3: the password manager's web vault in the private window, encrypted by its service; not a vault file or program on this PC; ADR-041 point E says so |
| P7-N4 the reason for P6-N4 in no text; gen.md's wording | "The limit, stated" says steps 2 and 3 trust the owner's own Windows session; gen.md names where each note is answered |

The eighth review (pass 8, on b697ca6) signed: docs only, P7-N1 to P7-N4
answered, step 3 renders as intended. Its notes, answered in the next
commit (pass 9 reviews that change):

| Note | Change |
| --- | --- |
| P8-N1 a client of the vault signed in on this PC | step 3 b: not a vault kept in a file of this PC; a client signed in here is signed out first, unless it locks and opens only with the typed master password |
| P8-N2 the `gh` route after the shred | moved into step 3 d |
| P8-N3 "any file of this PC" and the key file | "any other file of this PC" |
| P8-N4 the scope of pass 8 in the report and gen.md; the P6-N4 row | both name every file of the change; the row says what P7-N4 found |
| P8-N5 the trust in the owner's Windows session only in docs/exam.md | ADR-041's Consequences, the report's Limits and kits/seeds/README.md state it too |

The ninth review (pass 9, on 1085a7f) signed: docs only, P8-N1 to P8-N5
answered, step 3 renders as intended, no finding. Its notes stay open for a
later pass (each would change docs/exam.md, and none breaks a goal of #57):

| Note | Open |
| --- | --- |
| P9-N1 a vault client signed in again later | step 3 b covers the client during step 3 only; "keep it signed out, or sign in only one that opens with the typed master password" would close it |
| P9-N2 the `gh` route's path | `~/specfirst-exam.key` is WSL's path, and gh is not in WSL here: in another shell the redirect fails and nothing is set (fails safe); a shell or a placeholder would say it |
| P9-N3 an encrypted vault cache on C: | step 3 b allows one (a client locked by the typed master password); the texts that say "no file of this PC" or "away from the machine" could say that such a vault counts as no key there |

## The merge of main a9f80b1 and pass 10 (2026-12-11)

`25bcb8f` merges main `a9f80b1` (catalog-4a, methods #32, ops' four slots,
read-3a) and `c1216c9` main `8f37da8` (docs, four BACKLOG records); the
conflicts kept both sides (docs/reports/exam-1.md, "The merge of
catalog@4"). This track's lessons 149 to 154 became 174 to 179 (180 to 185
after the merge of main `c3ecbfc`, 183 to 188 after that of `7d59929`); the texts
here cite the new numbers, the review passes and docs/state/gen.md keep the
old ones as written.

The tenth review (pass 10, on `261c553`) did not sign. read-3a carries out
ADR-037 decision 13: an API run writes run.json with its input selection
and unit hashes, so each record of the job's dev round scores a line, and
by decision 14 the gate's check of the job then fails ("a record scores the
API reader's runs: lift job.SEALED_WAITS"). The light tests did not see it
(lesson 189). The base session chose, for the owner, to lift the wait on
one condition: never without review N9, a sealed round held to its freeze
tag's commit, in the same change. It then asked that the scorer be held
too (the amendment's text was committed alone as `7549560` for it to read),
and approved the text with one change: the held paths fail closed (ADR-041,
the amendment of 2026-12-11).

| Finding or note | Change | Planted first |
| --- | --- | --- |
| P10-F1 the wait is over by the merge | `job.SEALED_WAITS` and its refusal removed; `specfirst.exam.freeze`: `exam kits` refuses a sealed seed whose tag the repository lacks, or whose code is not that of the tag's commit: every held path, fail closed (all but docs/, kits/, tests/, scripts/, the rest of .github/ and the texts of the top folder (README.md and the like: a module there is held, review P11-F1), the base session's change on approving the text; what `pip install -e .`, a system or an editor leave aside), then the unit hashes, the core reader, the machine; `exam record` checks the parts again and the hashes the records name, and keeps no record of the round that fails; the gate's dev records must each score a line; the gate runs a sealed round on a scratch tag; ADR-041 amended (7549560, the base session's ask to hold the scorer too: item 4 says why main is held to the tag rather than the tag checked out), docs/exam.md steps 5 and 6 and "The limit, stated", the job's docstring, exam.yml's header comment | tags whose commit changes a unit's skill, the machine, the scorer (in no unit's hash), a lock of env/, the workflow, third_party/sources.yaml, a folder no list names; a tag of changes to unheld paths only (no difference); a folder added to the checkout, a held file deleted; a tag the repository lacks, a branch of the tag's name; a record with another hash; an install's metadata, a cache, an editor's file and CRLF line ends that must not count: tests/unit/test_exam_freeze.py fails with no file compared, with a list that fails open, with every path held, with what a tool leaves counted, with the checkout's untracked files not read, on a check that finds nothing and on one that reads any ref (below); the gate's plants below |
| P10-F2 lessons cited by their old numbers | 151 to 154 -> 176 to 179 in this report (182 to 185 after the merge of main `c3ecbfc`, 185 to 188 after that of `7d59929`); docs/state/exam.md says it once | - |
| P10-N1 `run repeats` without a seen count | exam-1's P4-F3: each line of a unit says "seen k of n kits" | in exam-1's report |
| P10-N2 a round stops at the first run the cap holds back | docs/exam.md step 6: a cap covers every kit with the reserve on top | - |
| P10-N3 CLAUDE.md on provenance | no change asked | - |

The tests of the freeze, then the same with each guard broken in turn
(`freeze` patched in a script outside the checkout, rule R5), on the tree
of the commit after pass 11:

```text
$ ruff check .
All checks passed!
$ pytest -q tests/unit/test_exam_freeze.py tests/unit/test_exam_job.py
39 passed in 354.27s (0:05:54)
== no file compared (the unit hashes alone)
5 failed, 5 passed (a unit, the machine, code in no unit's hash, a record, the checkout's own paths)
== held by a list, fail open (the list before the base session's change)
3 failed, 7 passed (held fails closed, code in no unit's hash, the checkout's own paths)
== every path held, docs/ and kits/ too
4 failed, 6 passed (held fails closed, an unheld path, the checkout's own paths, every line named)
== what a tool leaves counted
1 failed, 9 passed (the checkout's own paths)
== the checkout's untracked files not read
1 failed, 9 passed (the checkout's own paths)
== the top folder's files unheld but pyproject.toml (the rule before review P11-F1)
3 failed, 7 passed (held fails closed, code in no unit's hash, the checkout's own paths)
== the tag's ref resolved as rev-parse resolves a name (before review P11-N1)
1 failed, 9 passed (a tag the repository does not hold: the branch refs/heads/refs/tags/fake)
== a check that finds nothing
6 failed, 4 passed
== a freeze read from any ref, not only a tag
7 failed, 3 passed (`show-ref --verify` takes a full ref only: every freeze is refused)
```

An earlier form of `record_problems` compared the checkout's files with the
tag's and also asked for the core reader and the machine, which only a
record names: every sealed record would have been refused. The test of a
record found it before the commit.

### Pass 11 (on `57d2cd0`)

The eleventh review did not sign. What changed, in the next commit:

| Finding or note | Change | Planted first |
| --- | --- | --- |
| P11-F1 the top folder's files are run, not held | every file of the top folder is held but ten named texts (README.md, CHANGELOG.md, PLAN.md, CLAUDE.md, LICENSE, CITATION.cff, CODE_OF_CONDUCT.md, CONTRIBUTING.md, SECURITY.md, Makefile): each step runs `python -m` there, which imports a module of the current folder first, and `pip install -e .` would run a setup.py; agreed by the base session for the owner; ADR-041 (the amendment, items 3, 5, 6), docs/exam.md, the job's docstring | `held` of setup.py, setup.cfg, yaml.py, specfirst.py, .gitattributes; a tag holding a top-level yaml.py; a specfirst.py and a setup.py added to a checkout; a changed README.md that must not count; the gate's third refusal is now a top-level yaml.py; the rule before the change fails 3 tests |
| P11-F2 two stale texts | "For the owner" here says the held paths; docs/state/exam.md says the job check runs a throwaway sealed round | - |
| P11-N1 a branch named `refs/tags/<tag>` taken as the freeze | `commit_of` matches the ref exactly (`git show-ref --verify`) | the branch `refs/heads/refs/tags/fake`; `rev-parse` of the name fails the test |
| P11-N2 the check is main's own code | ADR-041 item 6: it guards against drift, not a commit that changes the check | - |
| P11-N3 .gitignore and .gitattributes | held (P11-F1) | in the tests of P11-F1 |
| P11-N4 no gate output for the commit | the clean-clone gate below | - |
| P11-N5 no test of the check failing inside the job | `exam kits` and `exam record` with a `FreezeError`: no kit, no record, "exam: FAILED (FreezeError)" | test_exam_job.py |
| P11-N6 "code" is wider than it reads | ADR-041 item 3 lists every held folder and file | - |
| P11-N7 the Consequences omit the freeze | a bullet for the amendment | - |

Pass 12, on `9821779` (the answers to pass 11 and the merge of main
`c3ecbfc`): signed, no finding. Its planted defects: the rule of pass 11
fails three freeze tests, the tag resolved from any ref fails the test of
a missing tag, and a job that swallows a `FreezeError` fails both job
tests. Its notes, answered in a commit of texts only (the gates of
`9821779` stand):

| Note | Change |
| --- | --- |
| P12-N1 a symbolic ref under refs/tags/ made by hand | ADR-041 item 6: local only, a fetch makes none |
| P12-N2 no output of the gates and `make test` of the final commit | section "The gates of the final commit": ten gates and `make test` pass |
| P12-N3 "code merge" vaguer than the rule | ADR-041, docs/exam.md step 5, the Limits and the state file say a merge that changes a held path, naming the ten texts |
| P12-N4 small items | the repeated paragraph removed; the reason of the amendment's opening says "imports, installs from or runs" (README.md is read only into the metadata); both Limits name a change made on purpose; "ADR-031's list" reworded. The docstring of `job.write_kits` ("`repo` the tag") is left for the next change of code, to keep the gates of `9821779` |
| P12-N5 the job's reads not traced at run time | in the Limits |
| the report's sabotage "a freeze read from any ref" now refuses every freeze | stated in its output line above |

## The gate on clean clones

`scripts/clean_clone_gate.sh` on 0f15048, before the review's changes (one
after another, slot 0 or 1 as the script takes it):

```text
GATE exam-2: PASS   (unit tests 1713 s; the job 135 s)
GATE read-1d: PASS  (unit tests 1779 s; content check 534 s; round record 1015 s)
```

The chain started on a200136 was stopped after its first gate when pass 2
changed code; that gate passed (`GATE exam-2: PASS`, unit tests 2110 s, the
job 107 s). The gates of the final commit follow.

### The gates of the final commit (review P11-N4, P12-N2)

Ten gates ran on clean clones of `9821779` (the answers to pass 11 and
the merge of main `c3ecbfc`), one after another, each run of
`scripts/clean_clone_gate.sh <gate> <repo> 9821779` taking a slot of the
heavy lock itself (a time includes the wait for a slot; every slot was
held by other sessions' jobs when the chain started). Each ran the full
unit suite, `2976 passed, 96 deselected`. The commits after it change
docs only, so the gates stand for them.

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| exam-2 | 12-11 16:59 to 19:20 | 12 | 1779 s | GATE exam-2: PASS |
| exam-1 | 19:20 to 19:53 | 11 | 1704 s | GATE exam-1: PASS |
| read-3a | 19:53 to 20:29 | 14 | 1785 s | GATE read-3a: PASS |
| read-1d | 20:29 to 22:11 | 10 | 2026 s | GATE read-1d: PASS |
| read-1a | 22:11 to 23:10 | 14 | 1641 s | GATE read-1a: PASS |
| read-1b | 23:10 to 23:42 | 10 | 1628 s | GATE read-1b: PASS |
| read-1c | 23:42 to 12-12 00:19 | 12 | 1733 s | GATE read-1c: PASS |
| gen-2a | 00:19 to 01:03 | 13 | 1745 s | GATE gen-2a: PASS |
| repo-1 | 01:03 to 02:44 | 12 | 2292 s | GATE repo-1: PASS |
| read-2a | 02:44 to 04:21 | 19 | 2119 s | GATE read-2a: PASS |

`make test` on the worktree at `2031844` (docs only after `9821779`),
through `python -m specfirst.resources hold`, after 200 minutes' wait for
slot 2:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
2976 passed, 96 deselected in 7555.79s (2:05:55)
```

`make lint` (ruff) on `9821779`: `All checks passed!`. The FAIL line in
repo-1's output is its planted defect (another SHA-256 of
standard/methods/registry.json in the fetch folder: seen, refused).

The gate exam-2 (its log of `9821779` is docs/reports/exam-2.gate.log at
`ebac2bc`):

```text
PASS  environment          0.5 s
PASS  pins                 1.9 s
PASS  lint                 0.1 s
PASS  unit tests        1778.5 s
PASS  seeds                0.9 s
PASS  not run              0.0 s
PASS  refusals             4.5 s
PASS  the job            457.2 s
PASS  workflow             0.3 s
PASS  scratch removed      0.2 s
PASS  cache untouched      0.2 s
PASS  ASCII                0.0 s
GATE exam-2: PASS
```

Its sealed round, from the log:

```text
  a sealed round:
  exam kits: 5 sealed kits written, the code that of the freeze gate-freeze-1: passes
  exam round: the sealed kits through a planted API: passes
  exam record: 4 sealed round records, kept: passes
  planted, the same runs against a tag whose commit changes the scorer; no record kept: refused (exam: refused: src/ differs from the freeze gate-freeze-1)
  planted, a second sealed exam of the freeze, on the records the job wrote (acceptance): refused (exam: refused: a sealed round of the freeze gate-freeze-1 exists (4 records))
```

The probe of the gate's checks on `57d2cd0` had failed the record of the
sealed round with `exam: FAILED (RoundError)`, and so "second sealed exam
NOT REFUSED". The clean clone, where no commit moves HEAD during the
run, writes and keeps the four sealed records: the probe's failure was
the author's commit made during its record step (the round record's
conditions name the checkout's commit, ADR-039; lesson 190).

### The merge of main `6a68fdf` and its gates

`a4951d0` merges main `6a68fdf` (read-3a's amendment K11 to K14, ops-1
K2, the base session's SME-90) without a conflict. Where both sides
changed code git merged them: src/specfirst/gates.py, the check of
repeats in src/specfirst/harness/gate3a.py (exam-1's seen count beside
read-3a's new replay check, which counts no run and so passes no seen
list) and tests/unit/test_repeats.py. `make lint` passes; `make test`,
through a hold, after 147 minutes' wait for slot 1:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
2998 passed, 96 deselected in 6220.06s (1:43:40)
```

The three gates whose code both sides changed ran again on clean clones
of `a4951d0`, one after another (2026-12-12, UTC; a time includes the
wait for a slot), each with `2998 passed, 96 deselected`:

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| read-3a | 04:27 to 05:38 | 18 | 1591 s | GATE read-3a: PASS |
| exam-2 | 05:38 to 07:20 | 12 | 1563 s | GATE exam-2: PASS |
| exam-1 | 07:20 to 09:12 | 11 | 1558 s | GATE exam-1: PASS |

The gate exam-2 of `a4951d0` (its log: docs/reports/exam-2.gate.log) has
the same twelve checks and the same sealed round:

```text
  exam record: 4 sealed round records, kept: passes
  planted, the same runs against a tag whose commit changes the scorer; no record kept: refused (exam: refused: src/ differs from the freeze gate-freeze-1)
  planted, a second sealed exam of the freeze, on the records the job wrote (acceptance): refused (exam: refused: a sealed round of the freeze gate-freeze-1 exists (4 records))
```

### The merge of main `7d59929` (review P7-N2, P13-N1)

`3fc0610` merges main `7d59929` (read-3a's second amendment, K17 to K27
and item 4 of ADR-038), keeping both sides of its two conflicts:
src/specfirst/harness/repeats.py, where `collect` sets each draw's kit
seed for the seen list (exam-1) and then adds main's draws of the run
folders with a mark and no record (K24; such a draw has no kit and no
seed and stands on a line of its own, so it never enters a seen count),
and docs/lessons.md (main's rows 180 to 182, then this track's eight rows
as 183 to 190, texts unchanged). git merged src/specfirst/gates.py,
src/specfirst/harness/gate3a.py, tests/unit/test_repeats.py and
CHANGELOG.md. Light checks before the commit: ruff, ASCII, the lessons
against origin/main, the engine manifest, test_repeats.py and
test_gates.py (`83 passed`); the release check after it. Review pass 7
of exam-1 and pass 13 of exam-2 read both merges (their sections in the
review files).

Pass 13, on `3fc0610`: signed, no finding. P13-N1, the merge of
`7d59929` was not written up: above. P13-N2, `make test` and the gates
read-3a, exam-2 and exam-1 on `3fc0610` (the check "the job" of exam-2 is
the run that holds the planted round to main's wider canary scan):
below.

### The gates of `3fc0610` (review P13-N2)

`make lint` passes; `make test` on `3fc0610`, through a hold, after 124
minutes' wait for slot 2:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
3024 passed, 96 deselected in 6630.48s (1:50:30)
```

The gates read-3a, exam-2 and exam-1 ran on clean clones of `3fc0610`,
one after another (2026-12-12, UTC; a time includes the wait for a
slot), each with `3024 passed, 96 deselected`:

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| read-3a | 09:16 to 11:37 | 18 | 1665 s | GATE read-3a: PASS |
| exam-2 | 11:37 to 12:51 | 12 | 1693 s | GATE exam-2: PASS |
| exam-1 | 12:51 to 13:26 | 11 | 1748 s | GATE exam-1: PASS |

In the gate exam-2 of `3fc0610` (its log: docs/reports/exam-2.gate.log;
that of `a4951d0` is at `0bb108d`) the check "the job" runs the planted
rounds through main's canary scan: no run of either round is left out,
and the job's log and the sealed round's log pass #47's content check:

```text
  | exam: round: 5 runs, 5 scored, 0 failed, 0 not started; USD 0.00 of a cap of USD 10.00
  the job's log, the output of its processes, passes #47's content check (acceptance): passes
  exam record: 4 sealed round records, kept: passes
  planted, the same runs against a tag whose commit changes the scorer; no record kept: refused (exam: refused: src/ differs from the freeze gate-freeze-1)
  planted, a second sealed exam of the freeze, on the records the job wrote (acceptance): refused (exam: refused: a sealed round of the freeze gate-freeze-1 exists (4 records))
  the sealed round's log passes #47's content check, its mask commands past it: passes
```

`3fc0610` came to main as `b3e7a87` (2026-12-12; CI green: ci, reader,
pages), its state as `449dcaf` (docs only).

### The docstring of `job.write_kits` (review P12-N4)

`b922978` changes the docstring of `job.write_kits` only: `repo` is the
repository that holds the tag of a sealed seed's freeze, not the tag, as
the docstring of `record_round` says. No check of a gate is described
there, so no gate runs again (the base session, 2026-12-12). `make lint`
passes; `make test` on `b922978`, through a hold, after 60 s' wait for
slot 1:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
3024 passed, 96 deselected in 8336.76s (2:18:56)
```

Review pass 14 (on `b922978`, a fresh reviewer): signed, no finding and
no note (its section in docs/reports/exam-2.review.md).

`b922978` is not merged alone: it lands with read-1e's P3-N2 (ADR-041's
amendment of 2026-12-12) as one code merge, at `8696f1a` (the base
session, 2026-12-12). Its review with the merge of main `b9ff762` and
P3-N2 is pass 9 of exam-1 (docs/reports/exam-1.review.md): signed.
`make test` and the clean-clone gates of `8696f1a`, exam-2 among them,
stand in docs/reports/exam-1.md, section "The `seen` of a round line";
the gate exam-2's log of `8696f1a` is at `79f4af1` (that of `3fc0610` at
`25b144c`). At slot 7 (2026-12-13) track/exam merged main `151a4ac` and
`f4086c6` without a conflict (`ab1acdb`, `e868083`), and six gates, exam-2
among them, passed again on clean clones of `e868083`:
docs/reports/exam-1.md, section "The merges of main `151a4ac` and
`f4086c6`"; the gate exam-2's log of `e868083` is
docs/reports/exam-2.gate.log.

## For the owner

- The steps, in order: docs/exam.md, "The owner's steps" (ADR-041, point
  E). Until they are done the workflow can be run and ends well, saying
  which step is missing.
- After the merge every checkout runs `make install` once: pyrage is new in
  the lock.
- Keep the key and the seeds off this PC: put the key into the secret and a
  password manager through the clipboard as docs/exam.md step 3 says (no
  editor, clipboard history off, a private window of the browser, the
  clipboard overwritten at once) and
  delete the file; encrypt seeds with `--new`.
- A sealed exam needs its freeze tag first: tag the commit of main that
  freezes the reader and push the tag (docs/exam.md, step 5). The job holds
  main's held paths (all but docs/, kits/, tests/, scripts/, the rest of
  .github/ and the texts of the top folder) and unit hashes to that
  commit's, so commit the sealed seed and run the sealed exam before code
  is merged into main again; a later change of a held path needs a new
  freeze and a new sealed seed.
- An exam's round records come back as the artifact `exam-rounds`; they
  are committed into docs/rounds/ by hand, and that commit is what refuses
  a second sealed exam of the freeze.

## Limits

- The reader of the job is the API reader; since read-3a its run.json names
  its input selection and unit hashes (ADR-037, decision 13), and a record
  scores only the runs whose hashes are the checkout's.
- The owner holds the key: the job keeps seeds, kits and gold from agents
  and contributors, not from the owner, and trusts GitHub's hosted runner
  and the owner's own Windows session while steps 2 and 3 run.
  A key file or a plaintext seed on the machine the agents use would be
  theirs too, and so would the key on the clipboard or in its history, an
  editor's files or a browser's saved session (docs/exam.md, step 3,
  leaves none).
- A sealed exam runs main as it is, held to the code of its freeze tag's
  commit, fail closed: every path but docs/, kits/, tests/, scripts/, the
  rest of .github/ and the texts of the top folder, and the hashes of
  ADR-031 as a second guard. Not held: those, the
  runner's image
  and its Python, a tag on a commit that does not hold what was meant, and
  a tag moved after the freeze (a ruleset that protects tags is the owner's
  setting; the base session puts it to the owner), and a change made on
  purpose (the check is main's own code: it guards against drift, not a
  commit that changes the check). After the tag, a merge into main that
  changes a held path (standard/BACKLOG.yaml, .claude/ and a new top-level
  file included) stops that freeze's sealed exam.
- That the job reads no unheld path but kits/seeds/, kits/seen.yaml and
  docs/rounds/ rests on reading its code; no run traced its file reads
  (review pass 12, N5).
- A seed found in the history stops every exam until the owner has the
  history rewritten.
- A second sealed exam is refused only once the first one's records are
  committed. Between the two, the owner's review of the environment is the
  guard, and one exam runs at a time.
- A seed retyped with other spacing, cut into pieces, or encoded, is beyond
  the plaintext check (ADR-041, decision 12).
