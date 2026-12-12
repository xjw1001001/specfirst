# The reader through the public API

How to repeat a score without the owner's login, and what the owner sets up
before a live round (docs/decisions/ADR-037.md; issues #41 and #53).

## Repeat a kept round: no key, no cost

    specfirst run replay

Every round kept in `src/specfirst/harness/replies/rounds/` is given again
from the cache beside it: each answer is read back with the code of your
checkout, and the three output files must be the bytes the round's ledger
names. Nothing is sent. An answer that is missing is a failure, "cache
miss", and so is a kept ledger that is not whole (an entry taken out or
turned to not scored, a sum that is not the sum of its entries). CI runs
this on every push to main or a track branch and on every pull request
(`.github/workflows/reader.yml`, job `replay`).

To run the API reader on a kit of your own from a cache:

    specfirst run api KIT --cache DIR --tasks DIR --runs DIR [--score]

Without `--live` this is a replay: a request the cache does not hold fails
as `cache_miss` and is never sent. The request is a function of the task
folder and of the adapter version, so a checkout with other reading notes,
another catalog or another adapter asks another request than the one a
kept answer belongs to.

## What a run records

`<runs>/<name>/run.json`, record version 2 as every run of the harness
(ADR-038): the unit hashes, the inputs and the trace of the task's build,
the canary scan, the request keys, the provenance of the answer (`fresh`:
the API answered now; `stored`: the cache answered, with the request key),
the cost, and `failure` when the run did not give a record for every
answer of its reply: the kind (`rate_limited`, `refusal`, `max_tokens`,
`invalid_request`, `invalid_output`, `cache_miss`, `canary`, ...), the
status, the stop reason and the full error. A reply with no decision, with
one answer that cannot be read back, with a second record of a key or with
a key the task does not ask, is `invalid_output`; a citation of an anchor
the document lacks is a problem of the run, which is scored (ADR-037,
decision 15). A failed run writes no output file and has no score: the
scorer would put the house default in the place of what it lacks. It is
counted in the ledger of its round, `<runs>/<round>/ledger.json`:

    round 6 (live): fresh 5, stored 0, failed 1 (rate_limited 1), scored 5 of 6 runs,
    USD 3.90 of a cap of USD 10.00

`specfirst run score RUN --kit KIT` scores an API run as any run, and names
its provenance on its first and last line.

## Fresh repeats

One run of a kit is one draw of the model. A round can run every kit under
both conditions, three fresh repeats each, repeat by repeat:

    specfirst run round NAME --kits DIR --live --cap USD --conditions notes,catalog \
      --repeats 3 --tasks DIR --runs DIR --cache DIR

and `specfirst run repeats --runs DIR --kits DIR` gives, per dimension, the
mean and the range of the fresh runs, a difference between the conditions
only where the ranges do not overlap, and the decisions that change
between fresh runs, by unit and class (ADR-038). A stored or replayed run
is never counted as fresh (a kept run is replayed, read from its folder),
and neither is a run without a score (`runs.no_score`: a failed run, the
isolation probe, a run cut short or over its budget, a leak). The CLI
reader does the same run by run, all runs in one folder:
`specfirst run arm KIT --arm R --condition COND --repeat N --cap USD`;
under a cap a folder that holds a charged run is never written over, so a
run that failed is made again under a new repeat number. The runs of a
capped series are made one after another: a run under a cap holds a
lock on its folder of runs, and a second one there is refused. A run of a
model stopped before its record (its folder holds started.json and no
run.json) is charged at its budget and never written over under a cap;
a run that used a model with no price stops a capped series, since its
cost is not known. A CLI run whose out/decisions.jsonl is missing or
holds a line that is not a JSON object has no score (`not_read_back`).
Run the isolation probe in another folder of runs than the series: a
probe a model answered is never written over (ADR-038, amendment of
K11 to K14). A CLI run with no result event (stopped at its time limit)
is charged the most it could have cost: its budget, or what its
transcript's messages cost when that is more; one whose record names no
budget.usd stops a capped series. A run that used a model with no price
is charged its whole cost once the checkout has the price; moving it
away takes that cost off the cap. A CLI run whose decisions name a key
the task does not ask, or a key twice, has no score (`keys`), as an API
run with one fails; `run repeats` lists a folder with started.json and
no run.json as left out (`no_record`). The round record does not know
these two reasons yet: until the rounds track takes them, no round
record is written from a run made after this (ADR-038, second
amendment). That is a rule for whoever runs `round record`, and no code
holds it yet: on main, `round record` files a CLI run whose only
problem is a key as `invalid_output`, and passes over a folder with
started.json and no run.json inside a folder of runs.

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
   When it is reached the API answers an HTTP 400 with no code of its
   own, so the run records `invalid_request` (only the tier's monthly cap
   comes as `spend_limit`); two of them in a row stop the round.
5. ADR-037, decision 15 is carried out (read-3a): one wrong anchor in a
   reply is a problem of the run, not a failure.

Then a live round, on kits of the gate seed only: Actions, reader, Run
workflow, on main, with the name of the round (a new name), the kit
numbers ("1 2 3"), the cap in US dollars, the conditions and the number of
fresh repeats. The job waits for your review
before it gets the key. Its cache starts as a copy of the store, so an
answer kept there is given again and not paid for, and a round name kept
there is refused before anything is sent; for a fresh answer to a kept
request, run with `--repeat N` from a terminal. It uploads the artifact
`reader-round`: the store with the round's new cache entries and ledger.
To keep the round, copy the artifact's files into
`src/specfirst/harness/replies/` (the files already there are the same
bytes) and commit the new ones; from then on CI replays it.

The same round from a terminal, with the key in the environment variable
`ANTHROPIC_API_KEY` of that shell only:

    specfirst run round NAME --gate-kits "1 2 3" --live --cap 5 --keep \
      --tasks DIR --runs DIR

## What keeps the key from a fork

- The job `replay`, which a pull request starts, names no secret. GitHub
  gives a workflow started by `pull_request` from a fork no secret anyway.
- The workflow has no `pull_request_target` trigger, which would run with
  the repository's secrets.
- The key is named once, in the `env` of one `run` step of the job `live`,
  whose script is fixed and never names the key or writes `GITHUB_ENV`.
  That job runs only on a `workflow_dispatch` of main, which needs write
  access, and its environment releases the key only after your review.
  Every job runs on a GitHub-hosted runner.
- The transport follows no redirect: the key goes to the API's URL only.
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
