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
| #41, 2: read-back by type, capitalization recorded | `"30"` read as 30 and `"18, 65"` as [18, 65]; `Stated` read as `stated` and recorded; a slot text that is not its type, an unknown rule, an unknown status give a problem and no record | "read back"; tests/unit/test_answers.py |
| #41, 3: the conversion check | 393 existing records: the gold of the ten gate kits (296, exact), the kept dry run (23), the pilot (74); 367 come back the same, 26 are `custom:` and counted apart; 260 probes of every slot type with hard texts; the converter that collapses blanks ("SCREENING  1") is caught, and one that sorts list items | "conversion" |
| #41, 4: no silent fallback | a 400 "Schema is too complex for compilation.", a refusal, a stop at `max_tokens`: each a recorded failure with its full error, no output file, no score; the fallback only with the setting `free_text`, labelled; the setting `stop` ends a round | "failures" |
| #53, acceptance 1: a planted 429 after the last retry is a recorded failure, not a score | six 429 answers: five retries after 1, 2, 4, 8, 16 s, then `failure: rate_limited`, no output file, `api.score` refuses it; the ledger says "scored 5 of 6 kits"; a record with the failure taken out would be scored (planted, found) | "round" |
| #53, acceptance 2: a replay gives byte-identical outputs; a miss fails | the round of the example replayed from the cache: 5 of 5 output sets byte-identical, USD 0, nothing sent; the failed run is a `cache_miss`; a kept round given again from the store without a kit; an entry taken out, a ledger naming other bytes: found | "replay" |
| #53, acceptance 3: the ledger sums equal the run records | every figure computed again from the run records; one cent more, a dropped failed run, a replay counted live, a failed run counted scored, no cap, a cap below the spend: found; the cap rule stops runs it cannot pay | "ledger" |
| #53, acceptance 4: no job from a fork can read the key | `reader.yml`: no `pull_request_target`, `contents: read`, actions pinned by commit, no stored credentials, one secret in one `run` step of the job of the environment `reader-live` on a `workflow_dispatch` of main; twelve planted defects found. That the environment protects the key is the owner's setting (below) | "workflow" |
| the key in no file | a live run with a planted key: 0 of the files the gate wrote hold it; no text file of the checkout holds a text of the shape of a key | "no key" |

## Commands and output

GATE_OUTPUT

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

## Found, not fixed here

- `records.statement_problems` compares a statement with its rendering
  after collapsing blanks, and `outputs.problems` does not compare a
  reader's statement with its value. Two of the 23 records of the kept dry
  run state a text slot without its double quotes (`disp.status.record`,
  `tfl.columns.total`) and pass today's checks. The conversion check lists
  them; the answer form renders the statement and carries none (ADR-037,
  decision 3).

## For the owner

Steps, in this order (docs/reader-api.md has them in full). A workflow
that names an environment that does not exist creates it without any
protection, so the environment comes before any live run:

1. Repository settings, Environments, New environment: `reader-live`.
2. In it: Required reviewers: the owner. Deployment branches: `main` only.
3. In it: Environment secrets: `ANTHROPIC_API_KEY`, the key. Not a
   repository secret.
4. At the provider: a spend limit on the key's workspace.
5. A live round needs an amount: the cap of the round, given when the
   workflow is started by hand. Its answers come back as an artifact, and
   a person commits them into `src/specfirst/harness/replies/`.
