# read-2c: the reader through the public API (issues #41 and #53)

Track read, worktree `specfirst-api`, branch `track/api`. Choices:
docs/decisions/ADR-037.md. Guide and the owner's steps: docs/reader-api.md.
Review: docs/reports/read-2c.review.md (rule R7).

No call to the API was made and no key exists. Every answer in the tests
and in the gate is planted: a planted transport gives a message, an error
or a stop of the shapes the provider documents. Model use: none. Spend:
USD 0.

## What the part holds, by the acceptance points

| Issue, point | How it is held | Where |
| --- | --- | --- |
| #41, 1: an answer schema, not the record schema | the answer form: every field required, every value text, closed names as enums; 0 optional parameters and 0 unions for all 63 decisions of `catalog@3`; the record schema (`oneOf`, `minLength`) and a typed value per entry (42 unions) are planted and found | gate check "answer schema" |
| #41, 2: read-back by type, capitalization recorded | `"30"` read as 30 and `"18, 65"` as [18, 65]; `Stated` read as `stated` and recorded, and the run is scored; a slot text that is not its type, an unknown rule, an unknown status give a problem and no record, and the run is the failure `invalid_output`: never scored with the house default in its place | "read back", "failures"; tests/unit/test_answers.py, test_api.py |
| #41, 3: the conversion check | 393 existing records: the gold of the ten gate kits (296, exact), the kept dry run (23), the pilot (74); 367 come back the same, 26 are `custom:` and counted apart; 260 probes of every slot type with hard texts; the converter that collapses blanks ("SCREENING  1") is caught, and one that sorts list items | "conversion" |
| #41, 4: no silent fallback | a 400 "Schema is too complex for compilation.", a refusal, a stop at `max_tokens`: each a recorded failure with its full error, no output file, no score; a reply with no decision, one answer of many not read back, an answer given twice (refused as output): each `invalid_output`, no output file, no score, not counted scored; the fallback only with the setting `free_text`, labelled; the setting `stop` ends a round | "failures" |
| #53, acceptance 1: a planted 429 after the last retry is a recorded failure, not a score | six 429 answers: five retries after 1, 2, 4, 8, 16 s, then `failure: rate_limited`, no output file, `api.score` refuses it; the ledger says "scored 5 of 6 kits"; the record with its failure taken out, and also marked valid, is still not scored (planted, found). One deadline per run, the fallback's request included; `x-should-retry` read; a cut answer is `connection`; no redirect is followed | "round"; tests/unit/test_api.py |
| #53, acceptance 2: a replay gives byte-identical outputs; a miss fails | the round of the example replayed from the cache: 5 of 5 output sets byte-identical, USD 0, nothing sent; the failed run is a `cache_miss`; a kept round given again from the store without a kit; an entry taken out of the cache, a ledger naming other bytes, two entries taken out of the ledger, an entry turned to not scored, a sum changed: found | "replay" |
| #53, acceptance 3: the ledger sums equal the run records | every figure computed again from the run records; one cent more, a dropped failed run, a replay counted live, a failed run counted scored, no cap, a cap below the spend: found; the cap rule stops runs it cannot pay | "ledger" |
| #53, acceptance 4: no job from a fork can read the key | `reader.yml`: no `pull_request_target`, `contents: read`, actions pinned by commit, no stored credentials, one secret in one `run` step of the job of the environment `reader-live`, whose condition (a `workflow_dispatch` of main) and script are held word for word; no script names the key or writes `GITHUB_ENV`; GitHub-hosted runners only; eighteen planted defects found. That the environment protects the key is the owner's setting (below) | "workflow" |
| the key in no file | a live run with a planted key: 0 of the files the gate wrote hold it; no text file of the checkout holds a text of the shape of a key | "no key" |

## The review, and what changed after it

The first review (docs/reports/read-2c.review.md, of commit `3db80fe`)
was not signed: three blocking findings of ten. Each was fixed with a
planted defect that the old code let through:

| Finding | Fix | Planted in |
| --- | --- | --- |
| F1 (blocking): a reply with no decision was a passed, scored run | a reply read back with no record is `invalid_output` | test_api.py; gate "failures" |
| F2 (blocking): a run with an answer not read back was scored with the house default in its place | any answer not read back, and any output file `outputs.problems` refuses, makes the run `invalid_output`, with no output file; `no_score` also refuses a record that is not valid; the ledger counts a run scored exactly when `no_score` gives no reason | test_api.py; gate "failures", "round" |
| F3 (blocking): no command output in the report | the gates' commands and output below, and their logs beside this report | this report |
| F4: the workspace spend limit comes as a 400 | two `invalid_request` in a row stop a round; ADR-037 and docs/reader-api.md say so | test_api.py |
| F5: the time budget was held per call; `x-should-retry` not read | one deadline per run, the fallback's call included; a request gets the time left; the header overrides the kind | test_api.py |
| F6: the workflow check missed a negated condition, a key handed on, a self-hosted runner | the live job's `if` and the key's script word for word; no script names the key or writes `GITHUB_ENV`, `GITHUB_OUTPUT`, `GITHUB_PATH`; hosted runners only | test_ledger.py; gate "workflow" |
| F7: an emptied kept round replayed as good | a kept ledger must be whole: entries, failures, sums, every scored entry given again | test_api.py; gate "replay" |
| F8: an entry could be written twice across the CI path | entries created exclusively; the live job starts from a copy of the store; `--keep` refuses a kept name before the round | test_api.py; gate "workflow" |
| F9: a redirect could carry the key; a cut answer crashed the round | no redirect is followed; `http.client.HTTPException` is `connection` | test_api.py |
| F10: "every push" | "every push to main or a track branch, and every pull request" | ADR-037, reader.yml, docs/reader-api.md |

## Commands and output

Two gates ran on clean clones of `59f40a3` (the review's fixes), one after
the other under one hold of the lock, on 2026-12-08 (times EST): read-2c,
and read-2a, whose harness this part extends (the kept dry run, the
adapter, the output files). Each ran the full unit suite,
`1967 passed, 60 deselected`.

```
flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash -c '
  bash scripts/clean_clone_gate.sh read-2c "" 59f40a3...
  bash scripts/clean_clone_gate.sh read-2a "" 59f40a3...'
```

| Gate | Time | Checks | Result | Log |
| --- | --- | --- | --- | --- |
| read-2c | 00:51 to 01:09 | 18 | GATE read-2c: PASS | docs/reports/read-2c.gate.log |
| read-2a | 01:09 to 01:27 | 19 | GATE read-2a: PASS (the kept dry run `R-task-aa55fc6174d0` checks) | docs/reports/read-2c.read-2a.gate.log |

The gate read-2c:

```
PASS  environment          0.5 s
PASS  pins                 1.5 s
PASS  lint                 0.1 s
PASS  unit tests         879.6 s
PASS  answer schema        0.2 s
PASS  conversion          58.7 s
PASS  read back            0.0 s
PASS  request             17.6 s
PASS  cache                0.3 s
PASS  round                2.6 s
PASS  replay               1.1 s
PASS  failures             1.2 s
PASS  ledger               0.1 s
PASS  workflow             0.1 s
PASS  no key               0.4 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE read-2c: PASS
```

From its checks (lines cut at the end are marked `...`; the log holds
them whole):

```
existing records: 393; 367 come back the same after canonical
  serialization; 26 are `custom:` records, which no catalog entry types
  and no answer carries
round 6 (live): live 5, replayed 0, failed 1 (rate_limited 1), scored 5
  of 6 kits, USD 3.90 of a cap of USD 10.00
the waits before the five retries: [1.0, 2.0, 4.0, 8.0, 16.0] seconds
  (retry-after 1, the backoff when it is longer); no reply was left
  unsent: True
score of the failed run: failed: rate_limited: no score (a failed run is
  counted, never scored as empty output)
  planted, the failure taken out of the record of the stopped run: never
  scored as empty output: found (not valid: no score ...)
  planted, the failure taken out and the record marked valid: ...: found
round 6-replay (replay_only): live 0, replayed 5, failed 1 (cache_miss
  1), scored 5 of 6 kits, USD 0.00, no cap
kept round: 6.json: 5 of 5 outputs byte-identical, 1 failed runs kept as
  failures, nothing sent
  planted, two entries taken out of the kept ledger: found (6.json: not
  whole: 4 entries, and the ledger says 6 runs)
  planted, a kept entry turned to not scored: found (6.json: not whole:
  sfpbt5zj-r0: scored False with the failure None)
  planted, a sum of the kept ledger changed: found (6.json: not whole:
  usd: the ledger says 0.0, its entries give 3.9)
one answer of many whose slot text is not its type: failed:
  invalid_output; out/ written: False; the ledger counts it scored: False
a reply with no decision: failed: invalid_output; out/ written: False;
  the ledger counts it scored: False
an answer given twice (read back, refused as output): failed:
  invalid_output; out/ written: False; the ledger counts it scored: False
a live run with a planted key in ANTHROPIC_API_KEY: the transport got it
  (True), the run passed (True); of the 809 files the gate wrote (tasks,
  runs, caches, ledgers), 0 hold it
.github/workflows/reader.yml: jobs replay, live; the key is named 1 time,
  in the `env` of one step of the job of the environment reader-live; 0
  problems
```

The check "workflow" then finds each of its 18 planted defects; among
them the live job's condition negated, the key handed to every later
step, the environment written into the uploaded folder, the live round
without the store, and the replay job on a self-hosted runner.

The figures of the round (USD 3.90, 225000 input tokens) are those of
planted answers: no call was made.

The same two gates ran again on clean clones of the merge of main
`ceca528` (std-3, `d386251`), one after the other under one hold of the
lock, on 2026-12-08 (times EST). Each ran the full unit suite with main's
tests, `2119 passed, 77 deselected`.

```
flock /run/lock/specfirst-heavy.lock taskset -c 0-3 bash -c '
  bash scripts/clean_clone_gate.sh read-2c "" ceca528...
  bash scripts/clean_clone_gate.sh read-2a "" ceca528...'
```

| Gate | Time | Checks | Result | Log |
| --- | --- | --- | --- | --- |
| read-2c | 06:53 to 07:10 | 18 | GATE read-2c: PASS | docs/reports/read-2c.merged.gate.log |
| read-2a | 07:10 to 07:29 | 19 | GATE read-2a: PASS (the kept dry run `R-task-aa55fc6174d0` checks) | docs/reports/read-2c.merged.read-2a.gate.log |

The figures of read-2c are those of `59f40a3`: the ten gold sets give
296 records, each the same; 393 records, 367 the same, 26 `custom:`; 260
probes; "scored 5 of 6 kits, USD 3.90"; 52 lines say `planted, ...:
found`, the 18 of the workflow among them, and none says `NOT FOUND`.

## Limits

- The live path never ran. The parameters (ADR-037, decision 6), the
  bound of a request's cost and the transport were tried against planted
  answers only. The first live call may change them; that is a new adapter
  version and new request keys.
- The API reader is one request without tools: it sees no data, cannot run
  `bin/check` and cannot ask. It is another reader than the CLI reader of
  ADR-010, and their scores are not pooled. Record version 2 pairs runs by
  `reader.adapter`.
- `custom:` records have no answer form: 26 of the pilot's 74 records.
- Until record version 2 is on main (read-2b), an API run writes
  `api.json` beside its transcript and gets neither the canary scan nor
  the check of its task folder (ADR-037, decision 13).
- The rule "no job from a fork can read the key" is held by the shape of
  the workflow and by what GitHub documents. It was not tried: there is no
  environment and no key.
- A spend limit of the organization or the workspace comes back as an HTTP
  400 with no code of its own: the run records `invalid_request`, and two
  in a row stop the round. Only the tier's monthly cap is `spend_limit`.
- The fallback, when the setting allows it, follows any 400 of the request
  with the schema: no code of the API says that a 400 is about the schema.

## Found, not fixed here

- `records.statement_problems` compares a statement with its rendering
  after collapsing blanks, and `outputs.problems` does not compare a
  reader's statement with its value. Two of the 23 records of the kept dry
  run state a text slot without its double quotes (`disp.status.record`,
  `tfl.columns.total`) and pass today's checks. The conversion check lists
  them; the answer form renders the statement and carries none (ADR-037,
  decision 3).
- The second review's notes G1 to G6 (docs/reports/read-2c.review.md,
  pass 2), none blocking, are open:
  - G1: one citation of an anchor the document lacks makes the whole run
    `invalid_output`, so none of its decisions is scored, where the CLI
    reader's run is scored and its citations graded. Decided 2026-12-08
    (ADR-037, decision 15, through the base session): only a second
    record of a key and a key the task does not ask void a run. Not
    carried out here; a precondition of the first live round.
  - G2: the workflow check holds the key step's script, not its other
    `env` names, its `shell` or a `defaults` of the job: a `BASH_ENV`
    file written by an earlier step would run with the key. The committed
    workflow has none of them.
  - G3: the last request of a run may get a fraction of a second; urllib's
    timeout bounds each socket operation, not the request.
  - G4: the early refusal of `run round --keep` has no plant of its own.
  - G5: a round name is not checked: `2026/12` is kept where the replay
    does not look.
  - G6: wording (`not_valid` in `ledger._sums`, ledger.py's docstring,
    decision 10's table and `x-should-retry`).

## For the owner

Steps, in this order (docs/reader-api.md has them in full). A workflow
that names an environment that does not exist creates it without any
protection, so the environment comes before any live run:

1. Repository settings, Environments, New environment: `reader-live`.
2. In it: Required reviewers: the owner. Deployment branches: `main` only.
3. In it: Environment secrets: `ANTHROPIC_API_KEY`, the key. Not a
   repository secret.
4. At the provider: a spend limit on the key's workspace (reached, it
   comes back as `invalid_request`; two in a row stop the round).
5. A live round needs an amount: the cap of the round, given when the
   workflow is started by hand. Its answers come back as an artifact, and
   a person commits them into `src/specfirst/harness/replies/`.
