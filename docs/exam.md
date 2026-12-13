# The exam: sealed seeds that only a CI job opens

Issue #57; docs/decisions/ADR-041.md (decisions 10 to 16);
`.github/workflows/exam.yml`; `specfirst exam` (`specfirst.exam.seeds`,
`specfirst.exam.job`, `specfirst.exam.workflow`).

The seed of a dev, test or sealed kit is a secret: gold can be rebuilt from
it (PLAN.md section 6.7). Encrypted to a key that one Actions secret holds
(and the owner keeps a copy of, away from the machine the agents use), it
can be committed, and a job of GitHub's can write the kits, run the reader
on them and give the scores back as round records (issue #47), while a
contributor or an agent never sees a seed, a kit or gold.

Everything up to the owner's steps below is built and gated (`specfirst gate
exam-2`). Until they are done, the job reports which step is missing, writes
no kit and ends without failing.

## What is in the repository

- `kits/seeds/seeds.yaml`: the public key (`recipient`, age1...) and, per seed,
  its split (`dev`, `test` or `sealed`), the SHA-256 of the plaintext seed,
  the kits of its set that the exam runs and, for a sealed seed, the one
  freeze it serves; each written once.
- `kits/seeds/<name>.age`: each seed, encrypted in the age format
  (age-encryption.org/v1, ASCII armored) to the recipient. Age draws a new
  ephemeral key for every encryption, so an `.age` file is written once and
  never made again or compared byte for byte.
- `.github/workflows/exam.yml`: the job, by hand only, on main.

`specfirst exam check` holds the folder to that shape and reads every
maintained file of the checkout: none may hold a seed of the index or of a
kit on the seen list in plaintext, or a private key. A seed is found as the
whole file, as a line, or inside a line: every run of 32 or more characters
of a seed's alphabet (letters, digits, `_` and `-`), and every 64 digits in
a row of a longer run of hexadecimal digits, with and without a line end,
is hashed and compared with the index, and as `<run>/kit-<n>` (n 1 to 200)
with the seen list, which finds the seed of the set of a seen kit. `specfirst exam check --history`
reads every blob of every commit of the repository too: a seed committed
once and removed later is still public. A shallow clone, which has not all
of the history, fails it. The job runs that first, on a checkout of the
whole history, and stops on any finding. A unit test runs the check of the files, so CI fails on such a
commit.

## The owner's steps, in order

Each step is the owner's act; no session creates a key, a secret or an
environment. The machine the agents use (this PC's WSL, where every session
runs as root) must never keep the private key or a plaintext seed: a file
there is readable by every session. Do steps 2 and 3 while no agent session
runs.

1. **The environment.** In the repository's Settings, Environments, create
   the environment `exam`: required reviewer, the owner; deployment branches,
   `main` only. Do this before step 3: a workflow that names an environment
   that does not exist creates it, without protection.
2. **The key pair**, outside every checkout:

   ```text
   specfirst exam keygen --out ~/specfirst-exam.key
   ```

   The private key goes into that file (mode 600) and is never printed; the
   public key is printed.
3. **The secrets** of the environment `exam`: `SPECFIRST_SEED_KEY`, the one
   line of the key file (AGE-SECRET-KEY-1...); `ANTHROPIC_API_KEY`, a key of
   the API for the reader (docs/reader-api.md). Never a repository secret:
   only a job of the environment gets an environment's secret, after the
   owner's review. The key never goes on a screen a session reads (the
   app's Terminal panel: no `cat`), into an editor, into a page of the
   browser's usual window or into any other file of this PC: an editor may keep
   an open tab's text in files of its own after the key file is gone
   (Windows 11 Notepad restores its tabs), and a browser may keep what was
   typed into a page in its saved session, both on C:, which every session
   reads through /mnt/c. In this order:

   a. In Windows Settings, System, Clipboard, turn off clipboard history
      and the clipboard's sharing across devices (on this version
      "Clipboard history" and "Share across devices"; the names may
      differ): with them on, the key would stay in the history or reach
      Microsoft's cloud. No other program that keeps the clipboard may run
      (a clipboard manager, Phone Link, a remote desktop).

   b. Open a private window of the browser (InPrivate in Edge, Incognito
      in Chrome, a private window in Firefox), which saves no session. In
      it, sign in to GitHub and open the environment's page (Settings,
      Environments, `exam`, Add environment secret), and in a second tab
      the web vault of the password manager. The password manager holds
      the owner's one copy of the key, without which no seed opens again
      outside the job: a vault its service keeps encrypted, which opens
      only with a master password the owner types each time; not the
      browser's saved passwords, and not a vault kept in a file of this
      PC. A client of that vault signed in on this PC (an extension, a
      program) would sync the new item to a file on C:; sign it out
      first, unless it locks and opens only with the typed master password
      (no PIN, no remembered unlock).

   c. In a WSL shell, copy the key file to the clipboard without showing
      it:

      ```text
      clip.exe < ~/specfirst-exam.key
      ```

   d. Paste it as the secret `SPECFIRST_SEED_KEY` and as a new item of the
      vault, then at once overwrite the clipboard:

      ```text
      printf ' ' | clip.exe
      ```

      Where GitHub's CLI is installed with the owner's login (it is not in
      WSL on this PC), `gh secret set SPECFIRST_SEED_KEY --env exam <
      ~/specfirst-exam.key` in bash (Windows PowerShell 5.1 has no `<`)
      sets the secret instead of the paste; the copy into the vault still
      goes through c and d.

   e. Add `ANTHROPIC_API_KEY` in the same private window; if it went
      through the clipboard, overwrite the clipboard again as in d. Close
      the private window, every tab of it.

   f. Delete the key file:

      ```text
      shred -u ~/specfirst-exam.key
      ```

   A line end after the key is harmless: the job strips it.

4. **The public key into the repository**, on a branch:

   ```text
   specfirst exam recipient age1...
   ```

   It writes `recipient` into `kits/seeds/seeds.yaml` and refuses a second,
   different one (a new key is a decision of its own, and every seed is
   encrypted again).
5. **The seeds.** Each seed names, once, the kits of its set that the exam
   runs (at least 5; for a dev or test seed each of its split: kits 5 to 7
   and 15 to 17 are dev, 8 to 10 and 18 to 20 are test, and so on), and a
   sealed seed the one freeze it serves: a tag of lower case letters,
   digits and `.`, `_`, `-`, from a letter (`catalog-4`, not `catalog@4`:
   the round record takes no other form). `--new` draws the seed (256 bits)
   in memory and writes only its `.age` file; no plaintext seed is ever on
   the machine:

   ```text
   specfirst exam encrypt dev-1 --split dev --kits "5 6 7 15 16" --new
   specfirst exam encrypt test-1 --split test --kits "8 9 10 18 19" --new
   ```

   and, when a freeze is made, a new sealed seed for it, under a new name.
   The freeze is a git tag of the repository, the owner's: tag the commit of
   main that freezes the reader and push the tag first. The job holds main's
   code to that commit's (review N9): any path changed on main after the
   freeze but docs/, kits/, tests/, scripts/, the rest of .github/ and the
   ten texts of the top folder (README.md, PLAN.md, CHANGELOG.md,
   CLAUDE.md, LICENSE, CITATION.cff, CODE_OF_CONDUCT.md, CONTRIBUTING.md,
   SECURITY.md, the Makefile; any other file there is held, since `python
   -m` imports a module of the top folder first and `pip install -e .` runs
   a setup file) stops its sealed exam, and a new freeze takes a new tag
   and a new sealed seed. So tag main, commit the sealed seed and run the
   exam before a held path changes on main again (standard/BACKLOG.yaml,
   .claude/ and a new top-level file included). Until gen-3c writes the
   held-out phrasing family, the job refuses every sealed seed ("What the
   job refuses"): make no freeze for a sealed exam before then, or its tag
   and seed name are spent.

   ```text
   git tag catalog-4 <commit of main>
   git push origin catalog-4
   specfirst exam encrypt sealed-4 --split sealed --kits "1 2 3 4 5" \
     --freeze catalog-4 --new
   ```

   (`--seed-file FILE` encrypts a seed that exists already: 64 hexadecimal
   digits on one line, the form `--new` and `secrets.token_hex(32)` make,
   which the plaintext check finds inside any line; delete the file
   afterwards.) A name, its kits and its freeze
   are written once; a changed seed, other kits or another freeze is a new
   name, a freeze has one sealed seed, and a sealed seed is no other seed of
   the index (a kit's seed is `<seed>/kit-<n>` whatever the split). So every
   exam of one seed runs the same kits, two seeds run other kits, and a
   sealed seed's kits run once (review N5 of read-1e: the kit sets of two
   rounds of a unit and split are equal or share no kit). Then
   `specfirst exam check`, `git status` (only `.age` files and the index have
   changed), `specfirst pushcheck commits origin/main..HEAD`, commit, merge to
   main and push.
6. **An exam.** Actions, workflow `exam`, Run workflow on `main`,
   with: the seed's name; for a sealed seed, the freeze it serves (as the
   index names it); the round number (1 to 999, one that no unit has in
   docs/rounds/ yet); the cap in US dollars (an amount the owner approved).
   A run starts only while what is spent and a reserve for the next run
   stay under the cap; the reserve is the largest of twice the dearest run,
   the bound of the request and USD 1 (`ledger.may_start`, ADR-016,
   decision 7). A run the cap holds back is counted "not started" and fails
   the job, so a cap under USD 1 or under the bound of one request starts
   no run at all, and the round stops at the first run the cap holds back
   (read-3a): a cap should cover every kit of the seed, with that reserve on
   top (review P10-N2).
   Approve the review of the environment. The job's log gives counts only.
   A kit that cannot be written fails the job, and the seed's kits are
   written once: that seed is done. Encrypt a new name (dev, test), or a new
   seed for a new freeze tag (sealed).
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
- One seed under a sealed name and another name of the index.
- A sealed seed whose code is not that of its freeze (review N9; ADR-041,
  the amendment of 2026-12-11): a freeze tag the repository does not hold;
  a held path (fail closed: every path but docs/, kits/, tests/, scripts/,
  the rest of .github/ and the texts of the top folder) whose content at
  the checkout is not its content at the
  tag's commit, or that one side lacks; or, as a second guard, a
  unit of the catalog the kits are written with, the core reader or the
  machine whose hash (ADR-031) is not the tag's. The job says which, never a
  hash. `exam record` holds the checkout and the hashes the records of a
  sealed round name to the same commit again before it keeps one.
- A sealed seed without a freeze tag, or with a tag other than the one the
  index names for it; a freeze tag with a dev or test seed, or of another
  form than the round record's; and a second sealed exam of one freeze: the
  job refuses when docs/rounds/ holds a record with `conditions.split`
  sealed and `conditions.freeze` that tag.
- A round number that docs/rounds/ holds for any unit: a record is written
  once (ADR-039), and every unit of an exam takes the same number.
- A seed in plaintext in a file or in the history of the checkout (`exam
  check --history`, the job's first step).
- A sealed seed while its kits would be written in a test-only phrasing
  family (ADR-041, the amendment of 2026-12-13; ADR-049, decision 4): a
  sealed kit draws every paragraph from the held-out family, and until
  gen-3c that is the stand-in `h0-test`, so the job refuses every sealed
  seed until then. The gate exam-2 alone writes its throwaway seed's kits,
  through a keyword the command line does not have, passed as a constant
  by the gate's driver (no variable, file or argument sets it).

All refusals but one come before any kit is written. The one after: a kit
of any split whose manifest says `documents.test_only` is refused once it
is written, and the kits written are removed, so no round reads them.
After the round, `exam record`
keeps no record, and uploads nothing, of a sealed round whose record of a
unit scores no line, or of a round with a line that holds some of the kits
and not all.

## The log

Every line the job's steps print has one of the forms of
`specfirst.exam.job.LINE_FORMS`: fixed words, integers, amounts in US
dollars, and labels of closed lists (a seed's name, a split, a freeze tag, a
unit). Each line, and each label in it, also goes through #47's content
check (`specfirst.score.roundcheck.why`) against what the kits of the run
hold: their IDs, the SHA-256 of each kit.yaml, the seeds, the decision IDs,
the strings of gold values and the canaries, and anything of the form of a
kit ID or a SHA-256. A block list adds each line of the seed and each kit's
seed. A line of another form, or one that holds any of these, is withheld
and fails the job. What the harness and the scorer print, which names kits,
goes to files in the runner's temporary folder that are never uploaded.

Each step of the exam's own (the checks of the seeds and of the workflow, the
kits, the round, the records) writes its whole output, stdout and stderr,
into `$RUNNER_TEMP/exam.log`, and the step before the upload reads that file
again (`specfirst exam log`) against the same forms and checks. The gate
runs each step as a process of its own and checks what it printed, so a
line printed past the job's own printer is found too. The runner masks
each line of the seed: the kits step writes the mask commands
(`::add-mask::`, which the runner takes and never shows) to descriptor 3,
past exam.log, so no seed is written to the runner's disk; a mask command in
exam.log is refused. GitHub masks the secrets themselves. Outside the check
stay the lines of the runner itself (the names of the steps, the
environment's masked values), of the actions (checkout, upload), and of the
setup step (pip, quiet).

## What leaves the runner

The log, held to counts, and the artifact `exam-rounds`: the round records of
#47, written by `specfirst exam record` after their content check and
uploaded only when every step passed. `specfirst exam workflow` holds the
file to fixed keys of the workflow (no `env`, no `defaults`) and one job with
fixed keys (no container, services or continue-on-error), its steps in a
fixed order (`workflow.STEPS`): the checkout at its reviewed pin, of main,
with no credentials kept; the scripts of `workflow.RUN_SCRIPTS`, character
for character (bash ends a command at a line end), the `env` of each word
for word (no `BASH_ENV`, `PYTHONPATH`, `SPECFIRST_ROOT` or other variable
that brings other code or another state into a step); and one upload at its
reviewed pin, the last step, of the records' folder alone. An action pinned
to another commit is refused even when its SHA looks right: GitHub may
resolve a SHA to a fork's commit.

## The limit, stated

The key is in the environment's secret and in the owner's copy. This keeps
gold from agents and contributors, not from the owner. A key file or a
plaintext seed on the machine the agents use is theirs too (steps 2, 3 and
5 leave none), and so is the key while it is on the clipboard, in the
clipboard's history, in an editor's files or in a browser's saved session:
step 3 copies it with no editor, with the history and its sharing off,
pastes it in a private window of the browser, and overwrites the clipboard
at once, while no agent session runs. Steps 2 and 3 trust the owner's own
Windows session while they run: no program of the owner's watches the
screen, the clipboard or the browser. That a seed of kits/seeds/ is the exam's alone is a rule, not
a check: whoever holds the key can open a seed with `specfirst gen kits`. It
trusts GitHub's hosted runner and GitHub's handling of environment secrets.
The protected environment is the owner's setting, which no file shows. A
sealed exam is refused a second time only once its round record is
committed: between a sealed run and the commit of its record, the owner's
review of the environment is the only guard, and the workflow lets one exam
run at a time. A sealed exam runs main as it is, held to the code of its
freeze tag's commit, fail closed: every path but docs/ and kits/ (the
records, the seeds and the seen list, written after the tag), tests/,
scripts/, the rest of .github/ and the texts of the top folder, so the
reader's harness and API adapter, the scorer, the job itself and any module
of the top folder are those of the freeze. Not held: those paths, the runner's
image and its Python, a tag put on
a commit that does not hold what was meant, a tag moved after the freeze
(a ruleset that protects tags is the owner's setting), and a change made on
purpose: the check is main's own code, so it guards against drift between
the freeze and main, not against a commit that changes the check. A seed
found in the
history cannot be removed by a later
commit: it stops every exam until the history is rewritten, which is the
owner's act. The reader of the job is the API reader, whose run record
(run.json, record version 2) names its input selection and unit hashes
(ADR-037, decision 13, carried out by read-3a); a round record scores only
the runs whose hashes are the checkout's.
