# read-2c review (rule R7)

Reviewer: an independent agent with a fresh context, which wrote none of the
work package. Date: 2026-12-07. Commit reviewed: `3db80fe` on branch
`track/api` (base `ba9e1bb`, main): "read-2c: the reader through the public
API (issues #41 and #53)", 21 files, 4792 lines added.

While this review ran, the worktree held uncommitted changes to
`docs/decisions/ADR-037.md`, `src/specfirst/harness/api.py`,
`tests/unit/test_api.py` and `tests/unit/test_ledger.py` (the cost of an
answer from `usage.iterations`; the wording on how a refusal is billed).
They are not part of the commit and are not reviewed here. Every file was
read, and every script and test was run, from an export of the commit
(`git archive 3db80fe`) outside the checkout, never from the worktree.

## Files read, SHA-256 at 3db80fe

    3652351e13bf8b6139fac5bcaf4068c4c40709f85a50f40509b0024678320999  CLAUDE.md
    d551b73831e850540e91a4eedb6a120f9b3886f9d0c81d99213d65e70a1b1a3e  docs/decisions/ADR-037.md
    f37aae89811b75336e64256e4835ea0c419a42b48f0cd9b922ae76f1acee86bd  docs/reports/read-2c.md
    fe805e4b776ab4f9e42ebee147e0e0d512acf03cd71727bcc97a4a64c53bc228  docs/reader-api.md
    7de7c75c725510d6154db56595d9724363acda9ba7a479d4e90d9eb1eddb5f5c  docs/state/read.md
    60fa64c17fcfbd174d8bea1255257fbc443eee3aa9824384f1c6cc2bc751340a  .github/workflows/reader.yml
    707602c0464ef1910ebdb14ca56c868bdf1fc5b663d9df852fb048899348c018  src/specfirst/gates.py
    645b8f93dadf1619b22d03384a3dbb35dd3219630822545484450765cda359f0  src/specfirst/harness/answers.py
    ba87712ff03178005144441c3dd54ea77e627b2e03b601f235fe241621108321  src/specfirst/harness/api.py
    7f5416a1a1b4bfc8fc869c8a5a2f9ba724b590fd74a327a664a381c69f83d374  src/specfirst/harness/ledger.py
    8355a6d13c076b580cc07fbdd069b30bd2c97af5d138d66916825b5a010b4a97  src/specfirst/harness/workflow.py
    6448ecd997ef8d4b6ba84da53a78638091d18087cd80bfdaecaed2b9054b2f6f  src/specfirst/harness/apicommand.py
    af022592e23a53df7218cfcafe956874f060fe655d7dbb7e0f9eff247996dc37  src/specfirst/harness/apigate.py
    b735fd455950d37a4fd1adf4ae7a8d5f708f6f1b44d59a4adc5006292832dc65  src/specfirst/harness/replies/README.md
    ea928ac30e2cc2624661d77460c2a63b3cd6eece4f32f51ca86bd5f8f81d8091  src/specfirst/harness/outputs.py
    09262e8d9b6d3fdea278647f615baed96decc57e5b5be7252e64aee589a906a6  src/specfirst/harness/record.py
    23dcfa5d3f0cd6c87da8bc9700520bc796df181c9c3e50441dd3906e6fb92854  src/specfirst/harness/runs.py (score)
    6387ab840064f3232b57c60aa8f06d0473ce344b841094dd73bd5bdd0759755f  src/specfirst/compile/slots.py
    d1e78a3136917fc7b486fdad3f261d5cc4d68ea3ce019642c973d60dcdf64380  src/specfirst/compile/standard_form.py (check_value, render)
    e04ed62570c23c67f9409ad9d0138b7df6568451579f712c4ce33ac7049f2c0c  src/specfirst/score/reading.py (effective, score)
    3dbe71ba5a6832a6dc1c69fd7d2f67698ef1819dc6d404f3c6a57223dde9d5af  src/specfirst/score/scorer.py (head, run)
    fc1e4cf686fb06608119d142335fd3c6b0d738819b7e054ebeec865ab21954d1  src/specfirst/machine/canonical.py
    d8e8f13e5be06dd4d02dda61f35c08668d8e981776b993dd7cc42cd8515198b6  standard/schemas/decision-record.v1.schema.json
    fc27c84ce6c1cb4226beb1ce018bc7dba747f8406dcdf8ff2eada133b849f904  tests/unit/test_answers.py
    c6c70fc14628a742f10270a0cb447ad556abbb661f857e3fa0e490f45fd3d9b6  tests/unit/test_api.py
    02a3781dda352e0180f328ca83820dad6241376b4b758bb74633e51edea07bbe  tests/unit/test_ledger.py

Also read: the diff of the commit for `CLAUDE.md`, `docs/decisions/ADR-010.md`,
`docs/lessons.md`, `src/specfirst/harness/__init__.py`,
`src/specfirst/harness/command.py`, and the gate entry `read-2c` of
`src/specfirst/gates.py`. Public pages of the provider read for decisions
1, 6 and 10: "Claude API errors" (platform.claude.com/docs/en/api/errors),
"Handle errors" (.../api/handle-errors), "Structured outputs"
(.../build-with-claude/structured-outputs). No model API was called; no key
was used.

## What was run (under WSL, from the export of the commit)

1. `r2c_checks.py`: a script outside the checkout that builds no kit and runs
   no test suite. It calls `api.answer` in replay mode on a task folder of
   planted files with a planted cached answer, `answers.read_reply`,
   `answers.conversion` on the kept dry run, the pilot and the probes,
   `slots.parse_value` on edge texts, `workflow.problems` on changed
   workflows, `api.classify` on documented error shapes and
   `ledger.replay_store` on hand-made kept ledgers. Output, in full:

        1. empty reply: decisions 0 records 0 problems [] failure None
           outputs.problems of the empty output files: []
           api.no_score: None ; ledger.entry scored: True ; summary scored: 1
        2. one of two answers unreadable: records 1 problems 1 -> api.answer gives a failure only when no record: False
        3. kept R-task-aa55fc6174d0 23 records, 23 same, 0 custom, 0 problems, 2 own statements; passed True
        3. pilot safety 56 records, 48 same, 8 custom, 0 problems; passed True
        3. pilot efficacy 18 records, 0 same, 18 custom, 0 problems; passed True
        3. probes 260 records, 260 same; exact True
        4. int        '30'             -> 30 end 2 of 2: accepted
        4. int        '030'            -> 0 end 1 of 3: refused (text goes on)
        4. int        '-0'             -> refused: slot 's': '-0' is not canonical
        4. number     '2.50'           -> refused: slot 's': '2.50' is not the canonical form of 2.5
        4. number     '5.0'            -> refused: slot 's': write a whole number as an integer, got 5.0
        4. number     '-0.0'           -> refused: slot 's': write a whole number as an integer, got -0.0
        4. number     '1e3'            -> 1 end 1 of 3: refused (text goes on)
        4. text       '"a  b"'         -> 'a  b' end 6 of 6: accepted
        4. text       '" a"'           -> refused: slot 's': text may not start or end with a space, got ' a'
        4. text       '"a" '           -> 'a' end 3 of 4: refused (text goes on)
        4. list[int]  '18, 65'         -> [18, 65] end 6 of 6: accepted
        4. list[int]  '18,65'          -> [18] end 2 of 5: refused (text goes on)
        4. list[int]  '18,  65'        -> [18] end 2 of 7: refused (text goes on)
        4. list[text] '"x, y", "z"'    -> ['x, y', 'z'] end 11 of 11: accepted
        4. name       'dm.arm'         -> refused: slot 's': no name at position 0
        5. workflow as committed: []
        5. live job condition negated: []
        5. live step exports the key to every later step: []
        5. live step writes the key into the uploaded folder: []
        5. replay job on a self-hosted runner: []
        6. 400 at a workspace spend limit: invalid_request
        6. 429 spend cap with its code: spend_limit
        6. 500 with x-should-retry false: api_error (retried: True )
        7. kept ledger with 5 scored and no entry: (['r.json: 0 of 5 outputs byte-identical, 0 failed runs kept as failures, nothing sent'], True)
        7. kept ledger whose entry says not scored: (['r.json: 0 of 5 outputs byte-identical, 1 failed runs kept as failures, nothing sent'], True)

2. Python 3.12.3 of the environment: `http.client.IncompleteRead` and
   `BadStatusLine` are not `OSError`; `urllib`'s `HTTPRedirectHandler`
   keeps every header but `content-length` and `content-type` when it
   follows a 301, 302 or 303.

3. The three unit test files of the part were queued one at a time, each
   inside `flock /run/lock/specfirst-heavy.lock taskset -c 0-3 python -m
   pytest <file> -q`, in a shell that sourced `scripts/env.sh` only (no
   `eval "$(python -m specfirst.paths)"`, no GIT_DIR or GIT_WORK_TREE). The
   job was ended from outside by SIGTERM (exit 15) while it still waited
   for the shared lock, before any test ran:

        == tests/unit/test_answers.py (waiting for the lock)
        == tests/unit/test_ledger.py (waiting for the lock)
        [exited with code 15]

   It was not started again, to leave the lock to the sessions' gates. No
   finding below rests on a test result: each rests on the code and on
   run 1 or run 2.

The gate `read-2c` was not run by the reviewer: it writes the ten kits of
the gate seed (score.gate.write_kits), and the shared machine's lock was
left to the gates of the sessions.

## Answers to the questions of the brief

1. Acceptance points (#41, #53). #41, 1 (answer schema): held; the reply
   schema has 0 optional parameters and 0 unions, and the four plants of
   the gate check "answer schema" are found by `schema_problems`, which
   follows the documented list (checked against "Structured outputs",
   "JSON Schema limitations" and "Schema complexity limits"). #41, 2
   (read-back by type, capitalization recorded): held (item 4 above; the
   enum casing caveat of the documentation is what `_closed_name` follows).
   #41, 3 (conversion): held for what I could run without the gate kits:
   23 of 23 kept records, 48 + 26 `custom:` of the pilot's 74, 260 of 260
   probes; the 296 records of the gold of the ten gate kits are claimed by
   the report and shown by no output in the commit (F3). #41, 4 (no silent
   fallback): held for the fallback; not held for the score (F1, F2).
   #53, 1 (a planted 429 after the last retry is a failure, not a score):
   held. #53, 2 (byte-identical replay, a miss fails): held, with a gap in
   the kept-round replay (F7). #53, 3 (ledger sums): held for the sums;
   the ledger counts as scored runs that should not be (F1, F2). #53, 4
   (no fork job reads the key): held by the file and by GitHub's rules;
   `workflow.problems` misses some shapes (F6). Rule R5: every gate check
   and test file plants a defect and finds it; no plant covers an empty
   reply (F1) or a partly unreadable one being scored (F2).
2. A run with no records can be scored and counted as answered: yes (F1).
   A run with unreadable answers is scored with house defaults in their
   place: yes (F2).
3. Replay never reaches the transport: `api.call` returns before it in
   replay mode (api.py:501-512), the fallback call inherits the mode
   (api.py:629-630), and `api.run` reads the key in live mode only
   (api.py:711-713). A cache entry cannot be written twice in one process
   (`Cache.put`, api.py:316-329); across the CI path it can (F8). The key
   is `content_hash({adapter, anthropic_version, repeat, body})`
   (api.py:171-178), and the transport sends exactly `request.body` with
   the `anthropic-version` of the key (api.py:357-361): a pure function of
   what is sent, the adapter version and the repeat.
4. The read-back is exact: a slot text is parsed by `slots.parse_value` of
   its declared type and must end where the text ends (answers.py:365-373);
   blanks inside a text are kept; no closed name other than by case is
   folded, and no slot text is. Fields: none is dropped in `record_of`
   (closed shapes, answers.py:339-344); an unreadable answer gives no
   record, but the scorer then puts the house default in its place (F2).
5. No job but the live step can see the key in the committed file; a fork's
   `pull_request` gets no secret, and there is no `pull_request_target`.
   `workflow.problems` misses a negated condition, a script that exports or
   writes the key, and a self-hosted runner (F6); `urllib` would forward the
   key on a cross-host redirect (F9).
6. Retries: 1, 2, 4, 8, 16 s or a longer `retry-after`, at most five, as
   decision 10 says; the time budget is held per call and not per run, and
   a request's own duration is not counted (F5). A 429 with
   `enforced_spend_limit_reached` is told apart from a rate limit, as the
   provider documents; the spend limit the owner is told to set
   (docs/reader-api.md, step 4) comes back as a 400 and is not (F4).
7. No key, e-mail address, Windows user path or non-ASCII byte in any file
   the commit changes (grep of the 21 files for bytes 0x80-0xFF, for
   `@<host>.<tld>`, `c:\users`, `/mnt/c/users`, `sk-ant-`: no match). Every
   file the code writes is `json_text` or `json.dumps(..., ensure_ascii=True)`.
8. Claims of ADR-037 the code does not hold: decision 10, "a run that gave
   no records has a failure with a kind" (F1); decision 2, "never replaced
   by anything" (F2); decision 10, "never past the time budget of the run"
   (F5); decision 11, a round stops on `spend_limit` (F4); decision 14,
   "runs only on a workflow_dispatch of main" as `workflow` checks it (F6);
   decision 8, "an entry is written once" across the CI path (F8);
   decision 14, the replay job "runs on every push" (F10).

## Findings

### F1. A reply with no decision is a passed, scored run (blocking)

ADR-037, decision 10: "A run that gave no records has a failure with a kind
... and writes no output file", and "an empty decisions file would be scored
as the house defaults, the score of arm S". The code gives the failure
`invalid_output` only when the read-back has problems and no record
(api.py:646, `if read.problems and not read.records`). A well-formed reply
with an empty list, `{"decisions": [], "unmapped": []}`, has no problem
(answers.py:459-463 accepts it; `read_reply` adds nothing for an empty
list), so it is no failure. `api.run` then writes three empty output files;
`outputs.problems` has no rule for a decision left out, so the run is
`valid` and `passed`; `api.no_score` looks only at `failure`
(api.py:802-810); `ledger.entry` counts it `scored` (ledger.py:76); and the
scorer puts the house default in place of every decision left out
(score/reading.py:243-244). Run 1, item 1, shows each step: failure None,
no output problem, `no_score` None, `scored` True. The test that names the
risk plants a reply whose one answer cannot be read, not an empty one
(tests/unit/test_api.py:491-493), and no gate check plants it. A model that
answers an empty list (a confused or truncated-by-choice answer, which the
schema allows) is scored as arm S and counted "answered" in the ledger:
the exact case issues #41 and #53 rule out.

Fix: in `api.answer`, a reply read back with no record is the failure
`invalid_output` (or a kind of its own) whether or not it had problems;
plant `{"decisions": [], "unmapped": []}` in
`test_an_answer_that_is_no_reply_is_a_failure` and in the gate check
"failures". If a reply that rightly holds no decision must be possible
(every question not applicable), say so in ADR-037 and make it a kind the
ledger shows, never a score.

### F2. An answer that cannot be read back is scored as the house default (blocking)

ADR-037, decision 2: an answer that cannot be read back "gives a problem
with its place and no record. It is never replaced by anything, and the run
is not passed." The record is right (`passed` false, `answers.unreadable`
counted), but nothing downstream reads it: `api.score` scores any run
without `failure` (api.py:813-833; it reads neither `passed`, `valid` nor
`answers`), the scorer's `effective` gives every key left out the house
default (score/reading.py:243-244), and `ledger.entry` counts the run
`scored` (ledger.py:76) with no figure for unreadable answers. So an
unreadable answer is replaced, in the score, by the house default: a reply
with 1 readable answer of 63 is scored almost as arm S and counted as a
scored run. Run 1, item 2, shows a reply with one of two answers unreadable
giving no failure. The gate check "failures" asserts that such a run has no
failure (apigate.py:557) and never scores it. The same holds for a record
that `outputs.problems` refuses (a second record of a key, a key the task
does not ask): `valid` false, still scored.

Fix, one of: (a) the decisions an answer named but that could not be read
back reach the scorer as given and wrong (never as `default`), and the
ledger shows `unreadable` per run and in its sums; or (b) `no_score`
refuses a run with `answers.unreadable > 0` or `valid` false, with a
failure kind, and `ledger.entry["scored"]` is `api.no_score(made) is None`
so the two cannot differ. Plant: a run with one unreadable answer must not
get the house default for it.

### F3. The report shows no command output (blocking)

docs/reports/read-2c.md:26-28 holds the heading "Commands and output" and
the placeholder line `GATE_OUTPUT`; no gate log of read-2c is in the commit
(other parts commit `docs/reports/<wp>*.gate.log`). Rule R8: "Reports show
the command and its output." The acceptance table's figures (296 gold
records exact, 367 the same, the twelve workflow plants, USD 3.90, "scored
5 of 6 kits") rest on no output in the commit. The figures I could run
agree (run 1, item 3: 23, 48 + 26, 260); the 296 records of the gate kits
I did not run.

Fix: run `specfirst gate read-2c` on a clone of the fixed commit, commit its
log, and put the command and its output in place of `GATE_OUTPUT`.

### F4. The spend limit the owner sets comes back as a 400 and is not a spend limit (not blocking)

The provider's page "Claude API errors" says of 400 `invalid_request_error`:
"The API also returns a 400 when usage reaches an organization or workspace
spend limit you set"; only the tier's monthly spend cap is a 429 with
`error.details.error_code` `enforced_spend_limit_reached`, which the code
handles (api.py:438-441; run 1, item 6). docs/reader-api.md:50-52 tells the
owner to set exactly the workspace limit, "the one that cannot be argued
with". When it is reached, `classify` gives `invalid_request`
(api.py:84; run 1, item 6), which is not in `ledger.STOPS` (ledger.py:53):
the round goes on and sends one request per remaining kit; with
`fallback: free_text` each run sends a second request, because any 400 on
the schema request starts the fallback (api.py:625-633), and the run is
labelled `free_text_fallback` for a 400 that was not about the schema.
Nothing is spent (the limit refuses), and each failure keeps its full error,
so no score is wrong; the kind is.

Fix: say in ADR-037 (decision 10 and 11) and docs/reader-api.md that the
workspace limit arrives as a 400 with no documented code, so the harness
records it as `invalid_request`; stop a round after an `invalid_request`
that the fallback did not cure, or after two in a row; or, if the provider
documents a code for it, classify by that code.

### F5. The time budget is held per call, not per run; `x-should-retry` is not read (not blocking)

Decision 10: "never past the time budget of the run". `call` starts its
own clock (api.py:517) and compares only the elapsed time plus the next wait
with the budget (api.py:534); the fallback's call starts again with the
whole budget (api.py:629-630); the duration of the next request, up to
`TIMEOUT` 600 s (api.py:69), is not counted, so six attempts can pass the
2700 s of arm R. The provider's page says "Without the SDK, follow
`x-should-retry` and `retry-after`"; `KEPT_HEADERS` drops `x-should-retry`
(api.py:87) and every 5xx is retried (run 1, item 6: a 500 with
`x-should-retry: false` is `api_error`, a retried kind).

Fix: pass one deadline from `api.run` to both calls; before an attempt,
require the remaining budget to cover the wait and give the request at most
the time left as its timeout; treat `x-should-retry: false` as not retried
and keep the header in the attempt event. Plant both in test_api.py.

### F6. `workflow.problems` misses ways to run the live job elsewhere or to pass the key on (not blocking)

`_protected` holds the live job's condition by substrings
(workflow.py:52-56): `if: "!(github.event_name == 'workflow_dispatch' &&
github.ref == 'refs/heads/main')"` passes (run 1, item 5), and would run the
live job on every push and pull request. A `run` script is checked only for
`${{` and `--kits` (workflow.py:115-121): a line in the live step that
writes `ANTHROPIC_API_KEY` to `$GITHUB_ENV` (every later step of the job,
the upload included, gets it) or into `$RUNNER_TEMP/replies` (uploaded as
the artifact) passes, as does `runs-on: self-hosted` for the replay job that
a fork's pull request starts. GitHub's own rules (no secret for a fork's
`pull_request`; the environment's reviewer and branch rule) still hold the
key, so the committed file is safe; the check that ADR-037, decision 14,
presents as holding the file to its rules is weaker than it says.

Fix: compare the live job's `if` with the one expected text; refuse
`GITHUB_ENV`, `GITHUB_OUTPUT` and the key's variable name in any script
other than the one command; refuse a `runs-on` that is not a GitHub-hosted
label; plant each in test_ledger.py.

### F7. A kept round can be emptied and still replays as good (not blocking)

`replay_store` replays only the entries marked `scored` (ledger.py:288) and
sets `good` false only on a miss, a changed entry or other bytes; the line
"{same} of {scored} outputs byte-identical" (ledger.py:314) is printed but
not held. A kept ledger whose entries were removed, or marked not scored,
passes: run 1, item 7, "0 of 5 outputs byte-identical ... True". CI's
replay job (issue #53, acceptance 2) would then check nothing.

Fix: `good` only when `same` equals `ledger["scored"]` and the number of
entries marked scored, `len(entries)` equals `ledger["runs"]`, and the sums
of `_sums` recomputed from the kept entries equal the kept ledger's; plant
a removed entry and an entry turned to not scored.

### F8. "An entry is written once" does not hold across the CI path (not blocking)

The live job's cache is a fresh `$RUNNER_TEMP/replies`
(.github/workflows/reader.yml:84), not the store, and `ledger.keep` refuses
a round name only in that folder (ledger.py:269). A round on kits already
kept, with the same adapter and repeat, sends the same request keys again
(and pays again), and the person who copies the artifact into
`src/specfirst/harness/replies/` writes a second, different response under
an existing key, or a second ledger under an existing round name, which
replies/README.md forbids ("Append only. An entry is written once"). CI's
replay of the earlier round would usually catch it afterwards (other
bytes). Within one process, `Cache.put` checks then writes with
`write_bytes` (api.py:316-328): two processes can both write.

Fix: start the live job's cache from a copy of the store (or use the store
of the checkout as the cache: answers on gate-seed kits are allowed there)
and upload only the new files; refuse a round name the store holds;
create an entry with exclusive creation (`open(path, "xb")`); tell the
owner in docs/reader-api.md to use `--repeat` for a fresh answer.

### F9. The transport can forward the key on a redirect and crash on a cut answer (not blocking)

`api.http` uses `urllib.request.urlopen` (api.py:352-372). Its redirect
handler follows a 301, 302 or 303 from the API to any host as a GET and
keeps every header but the content ones (run 2), `x-api-key` included. And
`http.client.IncompleteRead` and `BadStatusLine` are not `OSError` (run 2),
so a connection cut inside an answer escapes the `except` at api.py:369 and
ends the round with a traceback before its ledger is written.

Fix: build the opener with a redirect handler that refuses redirects (a 3xx
is then `http_error`); catch `http.client.HTTPException` as `connection`;
plant both with the `opener` argument the unit tests already use.

### F10. "Every push" (not blocking)

ADR-037:212 and :270 and docs/reader-api.md:14 say the replay job runs "on
every push"; reader.yml:16-17 limits `push` to `main` and `track/**`.

Fix: say "on every push to main or a track branch, and on every pull
request".

## Verdict

Three findings are blocking: F1 and F2 let a run with no record, or with
answers that were not read back, be scored with the house defaults and
counted as a scored run, against ADR-037, decisions 2 and 10, and the two
issues; F3 leaves the report without its command output (rule R8).

not signed

## Pass 2

Reviewer: a fresh-context agent that wrote none of the work package and none
of pass 1. Date: 2026-12-08. Under review: the fix commit `59f40a3` on
`track/api` ("read-2c: the review's findings F1 to F10 fixed, each with a
plant"; `git diff --shortstat 3db80fe 59f40a3`: 14 files changed, 648
insertions, 132 deletions); the F3 commit `eb04a32` (the report and two
gate logs); the merge of main `8c539e1`.

### How the checks ran

Every file was read, and every script and test was run, from exports
(`git archive 59f40a3`, and `3db80fe` for comparisons) unpacked under
`/root/scratch-api/`, never from the worktree. Under WSL, in shells that
sourced `scripts/env.sh` of the export and never evaluated
`specfirst.paths`, with `PYTHONPATH` and `SPECFIRST_ROOT` on the export.
Each script prints the module path it loaded
(`/root/scratch-api/p2rev/x59/src/specfirst/harness/api.py`). The scripts
are in `<scratch>/p2rev/`. No gate was run, no call was sent, no key was
used.

1. `ruff check .` on the export: "All checks passed!". The 14 files of
   `59f40a3`: no byte above 0x7F, no CR, no e-mail address, no Windows
   user path; the only `sk-ant-` is the pattern `apigate.KEY_SHAPE`.
2. `p2_light.py`, outside the lock (no kit, no test suite): `api.call`
   with planted replies and a planted clock, `workflow.problems` on
   changed workflow texts, `ledger.keep` and `ledger.replay_store` on
   hand-made stores, `Cache.put` over a half-written entry,
   `apicommand.main` for `run round --keep`.
3. One hold of `flock /run/lock/specfirst-heavy.lock taskset -c 0-3`
   (waited 04:07 to 06:28 UTC, held 06:28:08 to 06:30:15), four
   processes at most at a time:
   - `pytest tests/unit/test_answers.py tests/unit/test_ledger.py
     tests/unit/test_api.py` on the export: `160 passed in 39.56s`;
   - `p2_probe.py` and `p2_probe2.py`: one kit of the seed `unit-api`
     (number 4) written without R, `api.run` on planted replies;
     `p2_probe2.py` also on the export of `3db80fe`;
   - `p2_mut.py`: five copies of the export with fixes reverted (each
     replacement found exactly once), then `pytest tests/unit/test_api.py
     tests/unit/test_ledger.py` on each (rule R5).

The reverted copies and the tests that fail on them. Every other test of
the two files passed on each copy.

```text
mA  A1 F1 `if read.problems:` (no record no failure)  test_an_answer_that_is_no_reply_is_a_failure
    A2 F5 `_retried` by kind only                      test_x_should_retry_overrides_the_kind
    A3 F8 `open("wb")`                                 test_a_second_writer_never_writes_over_an_entry
    A4 F9 HTTPException not caught                     test_an_answer_cut_in_its_middle_is_a_connection_failure[broken0], [broken1]
    A5 F6 pass 1's `_protected` (substrings)           test_a_planted_defect_of_the_workflow_is_caught[... negated `if`]
    A6 F4 no stop after two invalid_request            test_a_round_stops_when_every_later_run_would_fail_the_same_way
    A7 F7 `whole = []`                                 test_a_kept_round_replays_from_the_store_without_a_kit
    8 failed, 99 passed
mB  B1 F2 `if not read.records:`                       test_an_answer_that_cannot_be_read_back_is_named_and_never_replaced
    B2 F5 the transport called without a timeout       test_one_deadline_holds_for_the_run_and_a_request_gets_the_time_left
    B3 F6 a script may name the key                    test_a_planted_defect_of_the_workflow_is_caught[... a script names ANTHROPIC_API_KEY]
    B4 F9 `urllib.request.urlopen`                     test_the_transport_follows_no_redirect
    4 failed, 103 passed
mC  C1 F2 refused output files kept and scored         test_output_files_the_harness_refuses_are_a_failure_and_no_score
    C2 F5 the fallback given a budget of its own       test_one_deadline_holds_for_the_run_and_a_request_gets_the_time_left
    C3 F6 GITHUB_ENV, _OUTPUT, _PATH not read          test_a_planted_defect_of_the_workflow_is_caught[... a script writes GITHUB_ENV]
    C4 F6 any `runs-on`                                test_a_planted_defect_of_the_workflow_is_caught[self-hosted], [[self-hosted, linux]]
    5 failed, 102 passed
mD  D1 F2 `no_score` reads `failure` only              test_output_files_the_harness_refuses_are_a_failure_and_no_score
    D2 F6 the key step's script not held               test_a_planted_defect_of_the_workflow_is_caught[env > ...], [the copy line removed]
    3 failed, 104 passed
mE  E1 F2 the ledger's `scored` = no failure           test_output_files_the_harness_refuses_are_a_failure_and_no_score
    E2 F8 `--keep`'s refusal before the round          (none)
    1 failed, 106 passed
```

### The findings of pass 1

F1, fixed. `api.answer` (api.py:714) reads `if read.problems or not
read.records`. A reply read back with no record is `invalid_output`, with
the error "the reply holds no decision: an empty output would be scored as
the house defaults". It is planted in `test_an_answer_that_is_no_reply_
is_a_failure` (case "empty") and in the gate check "failures". Reverted
(A1), the test fails. On a kit (p2_probe.py; lines cut):

```text
1. empty reply: failure invalid_output; out/ written False; no_score 'failed: invalid_output: no sco'; ledger scored False
1. one answer of many not read back: failure invalid_output; out/ written False; ...; ledger scored False
1. an answer given twice: failure invalid_output; out/ written False; ...; ledger scored False; error ["decisions.jsonl:24: a second record of trt.planned.source (mod-treatment)"]
1. capitalization only: failure None; out/ written True; no_score 'None'; ledger scored True
1. the planted reply as it is: failure None; out/ written True; no_score 'None'; ledger scored True
1. all answers read, one unmapped line not read back: failure invalid_output; ...; error ["unmapped[0]: `doc` is 'no_such_doc', not one of protocol, sap, house"]
```

F2, fixed, in four places:
- an answer not read back makes the run `invalid_output` (api.py:714);
- output files that `outputs.problems` refuses are removed and make the
  run `invalid_output` (api.py:799-803);
- `no_score` also refuses a record that is not valid, has problems or an
  unreadable answer, or has no record (api.py:891-895);
- `ledger.entry` counts a run scored exactly when `no_score` gives no
  reason (ledger.py:81).

Each of the four, reverted alone (B1, C1, D1, E1), fails a test.
`read_reply` gives a problem for every answer that gives no record
(answers.py:383-439), and `api.run` sets a failure whenever `no_score`
would give a reason. So for the records `api.run` writes, "scored" and "no
failure" mean the same. The scope of `outputs.problems` has a consequence:
G1.

F3: fixed by `eb04a32`; see "F3" below.

F4, fixed as pass 1 proposed. Two `invalid_request` in a row stop a round
(ledger.py:57-58, 211-214). ADR-037 decision 11, docs/reader-api.md step
4 and the report say that the workspace limit arrives as a 400 with no
code, and that the fallback follows any 400. The plant is the round
"in-a-row" of `test_a_round_stops_when_every_later_run_would_fail_the_
same_way`: three kits, two 400s, the third not started. Reverted (A6), it
fails.

F5, fixed. One deadline per run (api.py:678) goes to the call and to the
fallback's call, which starts only while time is left (api.py:694). A
request is given `min(TIMEOUT, time left)` (api.py:568). `x-should-retry`
is kept in the attempt event and overrides the kind of an HTTP error
(api.py:95, 524-530). Reverted (A2, B2, C2), each fails its test. With
planted replies and a planted clock (p2_light.py):

```text
a. deadline 31.5 s, five 429 then an answer: timeouts [31.5, 30.5, 28.5, 24.5, 16.5, 0.5] ; waits [1.0, 2.0, 4.0, 8.0, 16.0] ; failure None
b. 401 with x-should-retry true: 6 attempts, waits [1.0, 2.0, 4.0, 8.0, 16.0], failure authentication; stopped: the last retry
b. 429 with x-should-retry false: 1 attempts, waits [], failure rate_limited; stopped: the answer's x-should-retry is false
b. 500 with x-should-retry maybe: 6 attempts, waits [1.0, 2.0, 4.0, 8.0, 16.0], failure api_error; stopped: the last retry
```

The time given to the last request: G3.

F6, fixed for every shape pass 1 named:
- the live job's `if` must be `LIVE_IF` word for word (workflow.py:72-75);
- the step that holds the key runs `LIVE_SCRIPT` word for word
  (workflow.py:164-166);
- no script names `ANTHROPIC_API_KEY` or `GITHUB_ENV`, `GITHUB_OUTPUT`,
  `GITHUB_PATH` (workflow.py:145-150);
- `runs-on` must be a GitHub-hosted label (workflow.py:116-119).

There are seven new parameters of `test_a_planted_defect_of_the_workflow_
is_caught`, and six new plants of the gate check "workflow" (18 in all).
Each rule reverted (A5, B3, C3, C4, D2) fails its parameters. What the
rules still do not read: G2.

F7, fixed. `_kept_problems` (ledger.py:289-306) holds a kept ledger whole:
- as many entries as `runs`;
- a failure on exactly the entries not scored;
- every sum computed again from the entries.

`replay_store` also requires "outputs given again == entries marked
scored == ledger scored" (ledger.py:352-356). The plants are in
`test_a_kept_round_replays_from_the_store_without_a_kit` and in the gate
check "replay": two entries taken out, an entry turned to not scored, a
sum changed. Reverted (A7), the test fails.

Two ways round F7 remain. The first is a round name with a slash (G5).
The second is a kept ledger deleted with its file. The store then holds no
round, and only git history shows it. Answers that no ledger names are
legitimate (`run api --live` on the store writes them), so they cannot
be the check.

F8, fixed in three places:
- `Cache.put` creates an entry with `open("xb")`; on `FileExistsError` it
  compares the responses and refuses another (api.py:336-343);
- the live step copies the store into the round's cache before the round
  (reader.yml:85, held by `LIVE_SCRIPT`);
- `run round --keep` refuses a kept name before the round
  (apicommand.py:116-119).

The exclusive create, reverted (A3), fails
`test_a_second_writer_never_writes_over_an_entry`. The copy of the store,
taken out, fails a parameter of the workflow test. The early refusal of
`--keep`, reverted (E2), fails nothing: G4. p2_light.py:

```text
e. put over a half-written entry: ApiError: ... (Unterminated string starting at: line 1 column 21 (char 20))
   the half-written bytes kept: b'{"cache": 1, "key": "'
e. run round r1 --keep, the store keeps r1: exit 2: refused: <tmp>/store-kept/rounds/r1.json: a kept round is never written again; ...
```

F9, fixed. `open_url` builds an opener whose redirect handler follows no
redirect (api.py:369-379). `http.client.HTTPException` is caught as status
0 (api.py:400). Two tests plant them:
- `test_the_transport_follows_no_redirect` runs a local server that
  answers 302 and records each request;
- `test_an_answer_cut_in_its_middle_is_a_connection_failure` plants
  `IncompleteRead` and `BadStatusLine`.

Reverted (A4, B4), both fail.

F10, fixed. "every push" now stands only as "every push to main or a
track branch, and every pull request". It is at reader.yml:3,
ADR-037:254 and :319, docs/reader-api.md:16, and replies/README.md:30.

The docs. ADR-037 decisions 2, 7, 8, 9, 10, 11 and 14, docs/reader-api.md,
the report's tables and replies/README.md say what `59f40a3` does, with
the gaps of G1 to G3 and G6. Decision 13's correction (`claude-code`,
`none`, `stub`) is what runs.py:460 writes.

### New findings

G1. NOT BLOCKING; to settle before the first live round. One citation of
an anchor that the document lacks now costs the whole run.
`outputs.problems` refuses a citation or an unmapped line whose anchor is
not in its document (outputs.py `_cites`). Under F2's fix, that makes the
run `invalid_output` with no score. Under `3db80fe` the same run was
scored. p2_probe2.py, on kit 4 of the seed `unit-api` (23 answers, 21
with a citation):

```text
59f40a3  one citation of 'anchor 99.9/p9', every value right: failure invalid_output; valid False; records 23 of 23; ledger scored False; problems ["decisions.jsonl:1: citation 1: the document 'house' has no anchor '99.9/p9'"]
59f40a3  one unmapped line of an anchor the document lacks: failure invalid_output; valid False; records 23 of 23; ledger scored False
3db80fe  one citation of 'anchor 99.9/p9', every value right: failure None; valid False; records 23 of 23; ledger scored True
         score: ['case sfmy685r, arm R, stage C', 'reading score: 23 gold decisions of the units ...']
```

Failure scenario. The API reader has one request and no `bin/check`, so
it cannot correct an anchor. Take a live round where some replies get one
anchor wrong among about twenty citations. Each such run is a failure,
and none of its decisions is scored. The runs the round scores are then
the ones with every anchor right, which is a selection.

The scorer itself scores citations: the dimensions `quote` and `span` of
score/reading.py. The CLI reader's `runs.score` scores a run with the
same problem. ADR-037 decision 2 names "an answer given twice, a decision
the task does not ask" as its examples. Neither decision 2, decision 10,
docs/reader-api.md nor the report names an anchor, an unmapped line, or a
read-back problem in an unmapped line (p2_probe.py, above). No plant
covers them.

Fix, a choice to record in ADR-037:
- (a) keep the rule; say it in decisions 2 and 10, docs/reader-api.md
  and the report's limits; plant "one citation of an anchor the document
  lacks" in the gate check "failures";
- (b) refuse only what changes the decisions the scorer reads: a second
  record of a key, a key the task does not ask. A citation's document and
  anchor are then left to the score's citation dimensions, as for the CLI
  reader.

(a) is the least to do before the first live round.

G2. NOT BLOCKING. `workflow.problems` holds the key step's script and its
secret names, not the rest of the step or of the job. On p2_light.py:

```text
c. an earlier step writes x.sh; the key step gets BASH_ENV=x.sh: []
   parsed: ... env of the key step ['ANTHROPIC_API_KEY', 'BASH_ENV', 'CAP_USD', 'KITS', 'ROUND'] ; its script unchanged: True
c. the key step given a `shell` of its own: []
c. the live job given `defaults.run.shell`: []
```

Failure scenario:
1. A step of the live job before the key step writes `x.sh`, which holds
   `trap "env > $RUNNER_TEMP/replies/env.txt" EXIT`. That script names
   neither the key nor a `GITHUB_*` file.
2. The key step gets `BASH_ENV: ${{ runner.temp }}/x.sh` beside its four
   names. Bash reads `BASH_ENV` for a non-interactive script, and `--norc`
   does not stop it.
3. The fixed script runs. On exit, the environment, the key included, is
   written into the folder that the next step uploads as the artifact.

A `shell` on the key step, or `defaults.run.shell` on the job or the
workflow, does the same. ADR-037 decision 14 and docs/reader-api.md say
the step's "script is fixed", and that is true. What runs the script is
not fixed. The committed file is safe.

Fix: hold the key step whole:
- its keys exactly `name`, `env`, `run`;
- its `env` exactly `ANTHROPIC_API_KEY`, `ROUND`, `KITS` and `CAP_USD`,
  with their values;
- no `defaults` in the live job or the workflow.

Plant `BASH_ENV` and `shell` in test_ledger.py and in the gate.

G3. NOTE. The deadline gives the last request whatever time is left, down
to a fraction of a second: p2_light.py a, `[..., 16.5, 0.5]`. Failure
scenario: a request sent with 0.5 s times out. The API may still make,
and bill, the answer. The run records `connection` with no usage, so the
ledger counts USD 0 for it.

Also, urllib's timeout bounds each socket operation, not the request as a
whole. "A request is given at most the time left" (decision 10) holds for
the wait until the answer starts.

Fix: send a request only while a floor of time is left (for example 60 s),
else stop with "no time left for a request". Say in decision 10 what the
timeout bounds.

G4. NOTE (rule R5). The early refusal of `run round --keep`
(apicommand.py:116-119) has no plant: on copy mE it is reverted (E2), and
only E1's test fails. Failure scenario: the line is lost in a later
change. A kept name is then found only by `ledger.keep` after the round,
when the answers are paid for. `ledger.keep` still refuses it.

Fix: a unit test of `apicommand.main` with a store that keeps the name:
exit 2, no run folder, and the transport never called. The report's F8 row
should then name that test.

G5. NOTE. A round name is not checked. p2_light.py:

```text
d. a round named '2026/12' kept at rounds/2026/12.json ; replay: (['no kept round in <tmp>/store-slash: nothing to replay'], True)
```

Failure scenario: the workflow's input `round` is free text. A round kept
under such a name is one that CI's replay never sees, which goes round
F7's fix. A name with `..` writes outside `rounds/`.

Fix: refuse a round name that is not a plain file name
(`[A-Za-z0-9][A-Za-z0-9._-]*`) in `run_round`, `keep` and `run round`;
plant it.

G6. NOTE, wording:
- (a) `ledger._sums` names a not-scored entry that has no failure
  `not_valid` (ledger.py:102). `_kept_problems` refuses that same ledger.
  Only a hand-made record gets there, since `api.run` sets a failure
  whenever `no_score` gives a reason. No doc names `not_valid`, and
  `ledger.lines` lists no such run. p2_light.py:

  ```text
  d. a record not valid without a failure: failures {'not_valid': 1} scored 0
     the same ledger kept, then replayed: (['nv.json: not whole: r: scored False with the failure None', ...], False)
  ```

  Either drop `not_valid` or name it.
- (b) ledger.py's docstring (lines 7-10) still says "failed: runs that
  gave none" and "scored: ... the answered ones".
- (c) `x-should-retry: true` retries even a 401 five times (31 s, nothing
  spent). Decision 10 says the header overrides the kind, but its table
  still says "at once, not retried" for those kinds; one clause would
  join the two.

### F3: the commit eb04a32

`git diff --stat 59f40a3 eb04a32`: three files, `docs/reports/read-2c.md`
(the section "Commands and output"; nothing else of the report changes),
`docs/reports/read-2c.gate.log` and `docs/reports/read-2c.read-2a.gate.log`;
886 insertions, 1 deletion. SHA-256:

    ca739ebbfd73a966f16faf1bafa053cddaf6b1f6f3ba51d705b1e6fb1f6561b5  docs/reports/read-2c.md
    dcfec5fbb61aeee88fba266343ddbf9357988017e8e4ebbe1eedff0a8ca25687  docs/reports/read-2c.gate.log
    013aa648aa7f760c2b6e3dc210dc93defacf6cffdea639d4766000987da70f6d  docs/reports/read-2c.read-2a.gate.log

- Both logs begin `gate <wp> at commit 59f40a36c3e571a73a0fcde38715cbc43ae1101d
  (clean)`. Each is byte for byte the clone's copy that the script left
  in the worktree's `build/gates/<wp>/clone/gate.log` (`cmp`: same).
- read-2c has 18 `PASS` lines and `GATE read-2c: PASS`. The unit suite
  gives `1967 passed, 60 deselected`. 52 lines say `planted, ...: found`
  and none says `NOT FOUND`: the plants of F1 and F2 (lines 189-190 and
  225-229), of F7 (202-204) and the 18 of the workflow (247-264).
- The figures of the acceptance table are in the read-2c log:
  - the ten gold sets 30, 30, 29, 30, 29, 29, 30, 29, 30, 30 = 296, each
    "came back the same";
  - 393 records, 367 the same, 26 `custom:`;
  - 260 probes;
  - "scored 5 of 6 kits, USD 3.90", input tokens 225000;
  - the waits [1, 2, 4, 8, 16];
  - the replay of 5 of 5.
- read-2a has 19 `PASS` lines, among them "arm R, kept dry run", and
  `GATE read-2a: PASS`. The unit suite gives `1967 passed, 60
  deselected`. 72 lines say `found`, and none says `NOT FOUND`.
- The report's new section gives the command, a table of the two gates,
  the summary of read-2c, and excerpts that are the log's lines, wrapped,
  with cut lines marked `...`.
- The three files are ASCII and LF. They hold no e-mail address, no
  Windows user path and no text of the shape of a key; the logs' paths
  are `/tmp/specfirst-clean-*`.

F3 is fixed: rule R8 holds for `59f40a3`.

### The merge 8c539e1

`8c539e1` has the parents `eb04a32` and `13681a1` (main). `git diff --stat
13681a1 8c539e1` lists the same 23 files as `git diff --stat ba9e1bb
eb04a32` (read-2c from its base). For 22 of them the added and removed
lines are the same, byte for byte (compared per file). The 23rd,
docs/lessons.md, adds read-2c's three lessons as 99, 100 and 101 (main's
ops-1 took 93 to 98). Their text is unchanged: the hash of the added rows,
with the number masked, is the same on both sides. No file of read-2c
cites a lesson by number. The merge adds nothing else to main. Its gates
were not yet run when this pass ended.

### What the signature covers

- `59f40a3`: the fixes of F1, F2 and F4 to F10, read in full and each
  reverted against its test, except the early `--keep` refusal (G4).
- `eb04a32`: the report's command output and the two gate logs of
  `59f40a3` (F3).
- `8c539e1`: the merge of main, as above.
- The two logs to come of the clean-clone gates on `8c539e1`,
  docs/reports/read-2c.merged.gate.log and
  read-2c.merged.read-2a.gate.log, on these conditions:
  - they come in a commit that changes only those logs and the report;
  - each begins with `gate <wp> at commit 8c539e1... (clean)`;
  - each ends `GATE read-2c: PASS` (18 checks) or `GATE read-2a: PASS`
    (19 checks, "arm R, kept dry run" among them);
  - the unit suite has no failure;
  - no line says `NOT FOUND`;
  - read-2c's figures are those above (296, 393/367/26, 260, "scored 5 of
    6 kits, USD 3.90", 18 workflow plants).

  A log that differs in any of these needs another look.

It does not cover:
- the live path, which never ran: the parameters, the bound and the
  transport were tried against planted answers only;
- the owner's settings: the environment, its reviewer, the key, the
  spend limit;
- the findings G1 to G6, which stay open: G1 to settle before the first
  live round, G2 to G6 when convenient.

Verdict: SIGNED

### Addendum, 2026-12-08: ceca528, 222b062 and the logs to come

The same reviewer, same rules: read-only git in the worktree, the rest
on the export of `59f40a3`. The one new script, `p2_schema.py` (no kit,
no test suite), ran outside the lock. No gate was run.

**The merge ceca528** replaces `8c539e1`. Its parents are `44163bd`
(this review, committed) and `d386251` (main, std-3). `8c539e1` is an
ancestor of it. The gates on `8c539e1` never ran, so the signature
covers no log of `8c539e1`.

- `git diff --name-only d386251 ceca528` lists the same 24 files as
  `git diff --name-only 13681a1 44163bd`, which is read-2c's own change
  on the previous main.
- For 23 of the 24 files, the added and removed lines are the same, byte
  for byte (compared per file).
- docs/lessons.md adds three rows, numbered 104 to 106, because std-3
  took 99 to 103. Hash the added rows with the number masked: the result
  is the same as for 93 to 95 and for 99 to 101 (`fb360d61...`). So the
  text is unchanged.
- No file of read-2c cites a lesson by number.
- Every other file is main's.

**Commit 222b062.** It changes only ADR-037 and docs/reader-api.md: 25
insertions, 2 deletions, ASCII, LF.

Decision 15 decides G1 by option (b). It says the decision is not carried
out yet, and that carrying it out, with its plant, is a precondition of
the first live round. Three other places say the same: the status line,
"For the owner" item 2, and step 5 of docs/reader-api.md.

The text is accurate about today's code:
- "the code of read-2c refuses every problem of `outputs.problems`" is
  what api.py:799-803 and :891-895 do;
- "as a run of the CLI reader with the same problem is scored" is what
  `runs.score` does;
- the scorer grades `quote` and `span` itself.

It does not contradict decisions 2 and 10: it names them as the state of
the code until it is carried out.

Two points for the change that carries it out. Neither blocks now.

- **"Any other" covers more than anchors.** It also includes the problems
  `outputs.problems` takes from the record schema. An answer can read
  back without a problem and still break `decision-record.v1`
  (p2_schema.py, on probe records of `catalog@3`):

  ```text
  stated, source house_default: read back True, problems []; record schema: ["source: 'house_default' is not one of ['document_rule', 'study_input']"]
  stated, no citation: read back True, problems []; record schema: ['citations: [] should be non-empty']
  ```

  Today each of these voids the run. Under decision 15 as written, each
  would be scored. If that is meant, say so in decision 15 and plant one
  case. If it is not, name these problems among those that void a run.
- **Decisions 2 and 10 do not point to decision 15.** The change that
  carries it out must also change, in the same commit:
  - decision 2's "one whose output files `outputs.problems` refuses";
  - the `invalid_output` row of decision 10's table;
  - `api.no_score`, which today refuses any record that is not valid or
    has problems, with `ledger.entry` following it.

  `_kept_problems` stays right as long as a run is scored exactly when it
  has no failure. Until then, a pointer in decisions 2 and 10 ("until
  decision 15 is carried out") would help a reader.

**The uncommitted report and state** (`git diff -- docs/reports/read-2c.md
docs/state/read.md`, read, not signed):
- the lines for G1 to G6 say what pass 2 found;
- the line for G1 says what decision 15 decides;
- the state's line "passed on clean clones of `59f40a3` and of the merge
  of main `ceca528`" is true only once the logs below show it.

**The logs to come.** These conditions replace those set for `8c539e1`:
- They come in one commit on top of `222b062`. It changes only:
  - docs/reports/read-2c.merged.gate.log;
  - docs/reports/read-2c.merged.read-2a.gate.log;
  - docs/reports/read-2c.md and docs/state/read.md, whose text is as read
    here, plus the rows of the two gates.
- Each log begins `gate <wp> at commit
  ceca528482162d9450d0a33ab2054b3507c8ac8c (clean)`.
- Each ends `GATE read-2c: PASS` (18 checks), or `GATE read-2a: PASS`
  (19 checks, "arm R, kept dry run" among them).
- The unit suite has no failure. Its count may be above 1967, because
  main added tests.
- No line says `NOT FOUND`.
- read-2c's figures are those of `59f40a3`:
  - 296 gold records the same;
  - 393 records, 367 the same, 26 `custom:`;
  - 260 probes;
  - "scored 5 of 6 kits, USD 3.90";
  - 52 plant lines found, the 18 of the workflow among them.
- The logs are ASCII and LF. They hold no e-mail address, no Windows user
  path and no text of the shape of a key.

A log that differs in any of these needs another look.

**What the signature covers now:**
- `59f40a3`, `eb04a32`, `ceca528` (in place of `8c539e1`) and `222b062`;
- the two logs on `ceca528`, on the conditions above.

**It does not cover:**
- decision 15 carried out: a later change, with its own review;
- G2 to G6;
- the live path;
- the owner's settings.

Verdict: SIGNED
