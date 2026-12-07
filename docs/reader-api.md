# The reader through the public API

How to repeat a score without the owner's login, and what the owner sets up
before a live round (docs/decisions/ADR-037.md; issues #41 and #53).

## Repeat a kept round: no key, no cost

    specfirst run replay

Every round kept in `src/specfirst/harness/replies/rounds/` is given again
from the cache beside it: each answer is read back with the code of your
checkout, and the three output files must be the bytes the round's ledger
names. Nothing is sent. An answer that is missing is a failure, "cache
miss". CI runs this on every push and pull request
(`.github/workflows/reader.yml`, job `replay`).

To run the API reader on a kit of your own from a cache:

    specfirst run api KIT --cache DIR --tasks DIR --runs DIR [--score]

Without `--live` this is a replay: a request the cache does not hold fails
as `cache_miss` and is never sent. The request is a function of the task
folder and of the adapter version, so a checkout with other reading notes,
another catalog or another adapter asks another request than the one a
kept answer belongs to.

## What a run records

`<runs>/<name>/api.json`: the request keys, whether the answer is fresh or
replayed, the cost, and `failure` when the run gave no records: the
kind (`rate_limited`, `refusal`, `max_tokens`, `invalid_request`,
`cache_miss`, ...), the status, the stop reason and the full error. A
failed run writes no output file and has no score. It is counted in the
ledger of its round, `<runs>/<round>/ledger.json`:

    round 6 (live): live 5, replayed 0, failed 1 (rate_limited 1), scored 5 of 6 kits,
    USD 3.90 of a cap of USD 10.00

## Before the first live round: the owner's steps

No session does these. Do them in this order: a workflow that names an
environment that does not exist creates it without any protection.

1. Repository settings, Environments, New environment: `reader-live`.
2. In it: Required reviewers: yourself. Deployment branches and tags:
   Selected branches, `main` only.
3. In it: Environment secrets, Add: `ANTHROPIC_API_KEY`, the key. Do not
   store it as a repository secret: every job that runs on main could
   read that one.
4. At the provider, give the key's workspace a spend limit at or below
   what you are ready to lose. The cap of a round is the harness's own
   count; the provider's limit is the one that cannot be argued with.

Then a live round, on kits of the gate seed only: Actions, reader, Run
workflow, on main, with the name of the round (a new name), the kit
numbers ("1 2 3") and the cap in US dollars. The job waits for your review
before it gets the key. It uploads the artifact `reader-round`: the cache
entries and the ledger. To keep the round, copy the artifact's files into
`src/specfirst/harness/replies/` and commit them; from then on CI replays
it.

The same round from a terminal, with the key in the environment variable
`ANTHROPIC_API_KEY` of that shell only:

    specfirst run round NAME --gate-kits "1 2 3" --live --cap 5 --keep \
      --tasks DIR --runs DIR

## What keeps the key from a fork

- The job `replay`, which a pull request starts, names no secret. GitHub
  gives a workflow started by `pull_request` from a fork no secret anyway.
- The workflow has no `pull_request_target` trigger, which would run with
  the repository's secrets.
- The key is named once, in the `env` of one `run` step of the job `live`.
  That job runs only on a `workflow_dispatch` of main, which needs write
  access, and its environment releases the key only after your review.
- `specfirst run workflow` holds the file to these rules, and the gate
  `read-2c` plants a defect against each.

## Limits

- No call to the API has been made. The parameters, the bound of a
  request's cost and the transport were tried against planted answers
  only.
- The API reader is one request without tools: it sees no data, cannot
  run `bin/check` and cannot ask. It is another reader than the one of
  ADR-010; do not pool their scores.
- Answers on dev or test kits hold gold. They go to a cache outside every
  checkout (`--cache`, `SPECFIRST_API_CACHE`) and never into the store or
  an artifact.
