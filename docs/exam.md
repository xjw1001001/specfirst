# The exam: sealed seeds that only a CI job opens

Issue #57; docs/decisions/ADR-041.md (decisions 10 to 16);
`.github/workflows/exam.yml`; `specfirst exam` (`specfirst.exam.seeds`,
`specfirst.exam.job`, `specfirst.exam.workflow`).

The seed of a dev, test or sealed kit is a secret: gold can be rebuilt from
it (PLAN.md section 6.7). Encrypted to a key that only the owner and one
Actions secret hold, it can be committed, and a job of GitHub's can write the
kits, run the reader on them and give the scores back as round records
(issue #47), while a contributor or an agent never sees a seed, a kit or
gold.

Everything up to the owner's steps below is built and gated (`specfirst gate
exam-2`). Until they are done, the job reports which step is missing, writes
no kit and ends without failing.

## What is in the repository

- `kits/seeds/seeds.yaml`: the public key (`recipient`, age1...) and, per seed,
  its split (`dev`, `test` or `sealed`) and the SHA-256 of the plaintext seed
  file.
- `kits/seeds/<name>.age`: each seed file, encrypted in the age format
  (age-encryption.org/v1, ASCII armored) to the recipient.
- `.github/workflows/exam.yml`: the job, by hand only, on main.

`specfirst exam check` holds the folder to that shape and reads every
maintained file of the checkout: none may hold a seed of the index or the
seed of a kit on the seen list in plaintext (as the whole file or as one
line), or a private key. A unit test runs the same check, so CI fails on such
a commit.

## The owner's steps, in order

Each step is the owner's act; no session creates a key, a secret or an
environment.

1. **The environment.** In the repository's Settings, Environments, create
   the environment `exam`: required reviewer, the owner; deployment branches,
   `main` only. Do this before step 3: a workflow that names an environment
   that does not exist creates it, without protection.
2. **The key pair**, on the owner's own machine, in WSL, outside every
   checkout:

   ```text
   specfirst exam keygen --out ~/specfirst-exam.key
   ```

   The private key goes into that file (mode 600) and is never printed; the
   public key is printed. Keep a copy of the key file where the owner keeps
   other keys: without it no seed opens again.
3. **The secrets** of the environment `exam`: `SPECFIRST_SEED_KEY`, the one
   line of the key file (AGE-SECRET-KEY-1...); `ANTHROPIC_API_KEY`, a key of
   the API for the reader (docs/reader-api.md). Never a repository secret:
   only a job of the environment gets an environment's secret, after the
   owner's review.
4. **The public key into the repository**, on a branch:

   ```text
   specfirst exam recipient age1...
   ```

   It writes `recipient` into `kits/seeds/seeds.yaml` and refuses a second,
   different one (a new key is a decision of its own, and every seed is
   encrypted again).
5. **The seeds.** A seed file holds at least 128 bits of randomness: the
   repository names a seen kit by the SHA-256 of "<seed>/kit-<n>", and a
   short or guessable seed could be found from that hash, and with it the
   gold. Make each new one, outside every checkout, with

   ```text
   python3 -c "import secrets; print(secrets.token_hex(32))" > ~/seeds/test.seed
   ```

   `specfirst exam encrypt` and `specfirst gen seen add` refuse a seed file
   of fewer than 32 characters. Each seed names, once, the kits of its set
   that the exam runs (at least 5; for a dev or test seed each of its split:
   kits 5 to 7 and 15 to 17 are dev, 8 to 10 and 18 to 20 are test, and so
   on), and a sealed seed the one freeze it serves. Then, for each seed file:

   ```text
   specfirst exam encrypt dev --split dev --kits "5 6 7 15 16" --seed-file ~/seeds/dev.seed
   specfirst exam encrypt test --split test --kits "8 9 10 18 19" --seed-file ~/seeds/test.seed
   ```

   and, when a freeze is made, a new sealed seed for it, under a new name:

   ```text
   specfirst exam encrypt sealed-4 --split sealed --kits "1 2 3 4 5" \
     --freeze catalog-4-freeze --seed-file ~/seeds/sealed-4.seed
   ```

   A name, its kits and its freeze are written once; a changed seed, other
   kits or another freeze is a new name, and a freeze has one sealed seed.
   So every exam of one seed runs the same kits, two seeds run other kits,
   and a sealed seed's kits run once (review N5 of read-1e: the kit sets of
   two rounds of a unit and split are equal or share no kit). A seed of
   kits/seeds/ is the exam's alone: no run outside the job reads its kits.
   The SHA-256 printed is that of the seed file (`sha256sum` says the same).
   Then
   `specfirst exam check`, `git status` (only `.age` files and the index have
   changed), `specfirst pushcheck commits origin/main..HEAD`, commit, merge to
   main and push.
6. **An exam.** Actions, workflow `exam`, Run workflow on `main`, with: the
   seed's name; for a sealed seed, the freeze it serves (as the index names
   it); the round number (1 to 999, one that no unit has in
   docs/rounds/ yet); the cap in US dollars (an amount the owner approved).
   A run starts only while what is spent and a reserve for the next run
   stay under the cap; the reserve is the largest of twice the dearest run,
   the bound of the request and USD 1 (`ledger.may_start`, ADR-016,
   decision 7). A run the cap holds back is counted "not started" and fails
   the job, so a cap under USD 1 or under the bound of one request starts
   no run at all.
   Approve the review of the environment. The job's log gives counts only.
7. **The records.** The job's one artifact, `exam-rounds`, holds one round
   record per unit (`<unit>/round-<NNN>.json`), each through #47's content
   check twice: when written, against the kits of the round, and again as
   a committed record. Download it, copy its folders into docs/rounds/ on a
   branch, run `specfirst round check`, commit, merge to main and push. For
   a sealed exam this commit is what refuses a second exam of the freeze.

Before the owner's steps are done, the job ends well and says what is
missing, with a notice on the run's page and these lines in its log:

```text
exam: not run: kits/seeds/seeds.yaml names no recipient or no seed yet (docs/exam.md, steps 4 and 5)
exam: not run: the secret SPECFIRST_SEED_KEY of the environment exam is not set (docs/exam.md, steps 1 to 3)
exam: round: no kits, not run
exam: record: no kits, not run
```

A wrong key, a seed name the index does not list, and every refusal below
fail the job.

## What the job refuses

The kits are those the index names for the seed. `specfirst exam encrypt`
and `specfirst exam check` hold them to the first two rules below; the job
holds them to every rule again, in case the index was written by hand.

- Fewer than 5 kits: a dev, test or sealed round record has at least 5 kits
  on each line (ADR-039, decision 7).
- A kit of a dev or test seed whose number gives another split: kits 1 to 4
  (11 to 14, ...) of a set are train kits (`kits.SPLIT_PLAN`), and the units
  train on train kits.
- A kit on the seen list (`kits/seen.yaml`, issue #37), for any unit: one run
  reads every unit of a kit.
- A sealed seed without a freeze tag, or with a tag other than the one the
  index names for it; a freeze tag with a dev or test seed; and a second
  sealed exam of one freeze: the job refuses when docs/rounds/
  holds a record with `conditions.split` sealed and `conditions.freeze` that
  tag.
- A round number that docs/rounds/ holds for any unit: a record is written
  once (ADR-039), and every unit of an exam takes the same number.

All refusals come before any kit is written.

## The log

Every line the job prints has one of the forms of `specfirst.exam.job.LINE_FORMS`:
fixed words, integers, amounts in US dollars, and labels of closed lists (a
seed's name, a split, a freeze tag, a unit). Each line, and each label in it,
also goes through #47's content check (`specfirst.score.roundcheck.why`)
against what the kits of the run hold: their IDs, the SHA-256 of each
kit.yaml, the seeds, the decision IDs, the strings of gold values and the
canaries, and anything of the form of a kit ID or a SHA-256. A block list adds
each line of the seed and each kit's seed. A line of another form, or one
that holds any of these, is withheld and fails the job. What the harness and
the scorer print, which names kits, goes to files in the runner's temporary
folder that are never uploaded. The step before the upload reads the job's
log again (`specfirst exam log`) against the same forms and checks. The
runner also masks each line of the seed (`::add-mask::`, a command the
runner takes and never shows, the one line of another form the check
allows), and GitHub masks the secrets themselves.

## What leaves the runner

The log, held to counts, and the artifact `exam-rounds`: the round records of
#47, written by `specfirst exam record` after their content check and
uploaded only when every step passed. `specfirst exam workflow` holds the
file to one upload, the last step, of that folder alone, which no other
script names.

## The limit, stated

The owner holds the key. This keeps gold from agents and contributors, not
from the owner. It trusts GitHub's hosted runner and GitHub's handling of
environment secrets. The protected environment is the owner's setting, which
no file shows. A sealed exam is refused a second time only once its round
record is committed: between a sealed run and the commit of its record, the
owner's review of the environment is the only guard, and the workflow lets
one exam run at a time. The lines of the runner itself (the names of the
steps, the environment's masked values) are GitHub's and outside the check.
The reader of the job is the API reader, whose run record (`api.json`) does
not yet name its input selection and unit hashes (ADR-037, decision 13): until
it does, a round record counts every run of the exam as `set_unknown` (left
out) and scores none. The job, the records and their checks are in place for
the day it does; the read track owns that change.
