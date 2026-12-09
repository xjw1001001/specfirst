# read-3a review (rule R7)

Reviewer: an independent agent with a fresh context (Claude, model Opus
5.5), which wrote none of the work package and saw none of its sessions.
Date: 2026-12-08.

Commit reviewed: `8d1abea` on `track/read`, against its parent `c523570`
(`git diff c523570..8d1abea`). Every file below was read at that commit
(`git show 8d1abea:<path>`); the probes ran on a tree of that commit made
by `git archive 8d1abea`, not on the worktree.

The worktree moved while this review ran: it first held uncommitted
changes, and the branch is now at `c059435` (`102b6ea` and `c059435` on
top of `8d1abea`). Those two commits change, in code, only the words
"; a single run" after a score's provenance (`record.SINGLE`; record.py,
runs.py, pilot.py, gate3a.py, test_api.py); `repeats.py`, `command.py`,
`ledger.py`, `workflow.py` and `api.py` are byte for byte those of
`8d1abea`, so K1 to K7 hold at `c059435` too. Its ADR-038 rewrites the
cost of the first live round (five dev kits, 30 runs) and recommends the
CLI path with all 30 runs in one `--runs` folder: the path on which K1
and K4 bite. Those commits are not reviewed here beyond that.

## Files read, SHA-256 at 8d1abea

    e28a519d12510d6fcb81c049dd15d37ea0c2d5b8be6d1f43364fdbb0fefa75c9  CLAUDE.md
    cf368c1bfd7a1d70a57cc65a8371d127ff4179a5adff4c3bc756b5ec9ef17819  PLAN.md (the diff)
    65fc5685997c9a480a78c68d5838fdf870de59b57413630feba34644c2ced35d  docs/decisions/ADR-038.md
    56db1394ee863d2d369b6fd53cb120cad5547e92e3de60a4dae767e09d3d438f  docs/decisions/ADR-037.md (the diff)
    e819484948292db5a535a3130378dbbeb4b7873d1e6539a73bc9057489da1d05  docs/reports/read-3a.md
    f075b045133b1283519a1b455c21aefa43bc77737971dd115e34887a9cb61d7f  docs/reader-api.md
    b4bbbe38f21acc9e32301884a60282aadc060af68530644deb4862c1e9fcbc47  docs/state/read.md (read-2c, read-3a)
    ccfc09c2d8013df4b98d231f5ecc076e7781d787cb50e68c539c981e85ace899  .github/workflows/reader.yml
    ebf5a361e3f07084c9318898862c1bf49badebf86efe86ba7e11f44d4062b2c0  src/specfirst/harness/api.py
    de5241d1f2e1fd09b026fc1f5f590922d03f61572bb9e485f87df4e72fe131ed  src/specfirst/harness/runs.py
    4ec35e3c7eb15be8eb6e3bfb3c21b5177e524eb902e5909f035a3f64de256f00  src/specfirst/harness/record.py
    ea9b8785045a77a3b9466eaf91d25d2d616642fe37b260b9a02002a16e1fe3dc  src/specfirst/harness/ledger.py
    bea1403b06747370b8c67fdd335095c521b2c855297ec2ad9258d69196f4a2c5  src/specfirst/harness/outputs.py
    fba03862b80156446c262acf71d51b452ccd36d814d669d3c6789ec8f6f7fe0d  src/specfirst/harness/oracle.py
    6470d3c2f59a359aab5c4f869a8b902fb72994bb60fadb560c2cce272958dd34  src/specfirst/harness/workflow.py
    89ee810d979ebf2c6ba7b698e84ca13e42649be9905b5c1fc4f883983d694495  src/specfirst/harness/apicommand.py
    6461e4e00c42a98c21b36d88c9e2f990fbc78396671b165ca64e13b52beebcd0  src/specfirst/harness/command.py
    98970333d4b5b75a6d6600cb90edaea668d0bface667751d57b03c68d9d7b3ba  src/specfirst/harness/pilot.py
    4f7b03581f142424b1e7d1736c29d1f392991a639e5c495b1dca42da9efebc2b  src/specfirst/harness/repeats.py
    9eeece2aac02e23ac7f92bfdbaf3196c9fad9ee2e68ab0b0e460e767694a0097  src/specfirst/harness/gate3a.py
    86c89d5d8175bb99e92fef102f7d53c25a0caffc1f8a3b3018f22caae8a776c9  src/specfirst/harness/apigate.py (the diff)
    b6488fa32acd41d6d33e17fc95fe2dbb419864e0eb1cd8df6ef547f1c7351f60  src/specfirst/gates.py (the diff)
    a9f1c00b079c8cbff3bfcd604c072338ed2247b6ec07ffc4472c8f4e7b41db50  src/specfirst/score/report.py
    3c686960bc906346cbadb0c9b785e8b9ab8f96ebaaa754ead8ea86c659b136b7  src/specfirst/harness/units.py
    e04ed62570c23c67f9409ad9d0138b7df6568451579f712c4ce33ac7049f2c0c  src/specfirst/score/reading.py
    3dbe71ba5a6832a6dc1c69fd7d2f67698ef1819dc6d404f3c6a57223dde9d5af  src/specfirst/score/scorer.py (run)
    645b8f93dadf1619b22d03384a3dbb35dd3219630822545484450765cda359f0  src/specfirst/harness/answers.py (read_reply)
    0b798752d6eee07751674064a57c9a26ca2a1a95834594213eda139791eee132  src/specfirst/harness/task.py (parts)
    90f2a4b146e67d1ffa2fc332124174cef49467f82698e00f3ce520b9b77737fb  tests/unit/test_api.py
    3118c0a0d9f31bffffe46e7eee998f3200a2e613507bca9a27208ccdbd8844a1  tests/unit/test_ledger.py (the diff)
    5208da134423b2ae777ccbd8f86e28ea0bf2998345d10ad79c2c64a5f86a9b03  tests/unit/test_repeats.py

## Commands and output

No model was called and no key was used. No gate and no test that writes
a kit was run (the heavy lock was busy). Under WSL, on a tree of
`8d1abea` extracted with `git archive` into /tmp (PYTHONPATH set to it:
`specfirst from /tmp/r3a-tree.<random>/src/specfirst/__init__.py`):

    $ python -m pytest -q -p no:cacheprovider tests/unit/test_repeats.py
    22 passed in 0.54s

and a probe script of in-memory records (no kit; run as
`wsl -d Ubuntu-24.04 -u root -- bash <scratch>/probe.sh`, outside the
repository), whose output was:

    == 1. repeats.why_left_out on CLI records the ADR would not count ==
      a good fresh CLI run: why_left_out = None; runs.no_score = None
      the isolation probe (run probe-<task>, probe budget, no output files): why_left_out = None; runs.no_score = None
      ended with an error (end.is_error, over_budget): why_left_out = None; runs.no_score = None
      over its USD budget: why_left_out = None; runs.no_score = None
      command problems (deny rules not in force): why_left_out = None; runs.no_score = None
      the reader rewrote bin/ask: why_left_out = None; runs.no_score = None
    == 2. a kept run (binding.json beside run.json) as runs.provenance and repeats read it ==
      runs.provenance(folder) = {'source': 'replayed', 'id': 'R-task-abc'}
      repeats.why_left_out(record) = None; repeats.draw(record, None).source = 'fresh'
      repeats.run_folders([kept store]) finds ['R-task-abc']
    == 3. runs.no_score on failed or leaked CLI records ==
      canary hit: runs.no_score = None; provenance fresh
      sealed (refused before the reader started): runs.no_score = None; provenance fresh
      no result event: runs.no_score = None; provenance fresh
    == 4. workflow.problems on changes of the live job not held by G2 ==
      as committed: []
      the live job in an unpinned container: []
      a checkout of another repository and ref before the key step: []
    == 5. a cap refusal does not stop a round: a later, smaller request still starts ==
      kit A (bound USD 2.50): 'USD 2.00 spent, and USD 2.50 held for the next run (the largest of twice the dearest run, the bound of the request and USD 1), would pass the cap of USD 4.00'
      kit B (bound USD 0.50): None
    == 6. run arm --cap: a run written again under the same name drops its cost ==
      after one run of USD 2: spent (2.0, 2.0, 1); cap 7: None
      after a second run of USD 2 under the same name (USD 4 spent in all; 4 + 4 > 7): spent (2.0, 2.0, 1); cap 7: None
      what the rule gives on the true figures: 'USD 4.00 spent, and USD 4.00 held for the next run (the larger of twice the dearest run and USD 1), would pass the cap of USD 7.00'
      with a CLI run of arm R made before read-3a (USD 3, no provenance): spent (2.0, 2.0, 1)

The records of section 1 are a run record of `runs.run` with one field
changed each (the probe's: its name, the probe budget, no output file).
Section 6 writes the second record over the first, as `runs.run` does
(it removes the folder of the same name first, runs.py:441-442).

Also checked: `git diff --stat c523570..8d1abea -- src/specfirst/harness/kept`
is empty (the kept dry run, its run.json and binding.json are untouched);
no file of the commit holds a byte over 127 (`LC_ALL=C grep -c
$'[\x80-\xff]'` on each, all 0); the only `@` words in the diff are
`@pytest`; no user path, no key; `git ls-files --eol` gives `i/lf w/lf`
for the new files.

## Findings

### K1 (blocking): `run repeats` counts as fresh reading runs CLI records that are not

`repeats.why_left_out` (repeats.py:78-97) leaves a run out for its
provenance, a `failure`, `runs.no_score`, canary hits, trace problems,
task problems and a missing or stopped end; nothing else. A CLI record
also says `end.is_error` (runs.py:537), `over_budget` (runs.py:554),
`reader.command_problems` (runs.py:530-532), `tools_changed`
(runs.py:547) and its `budget` (runs.py:533), and none of them is read.
`runs.no_score` gives no reason for any CLI record (runs.py:1021-1041).
So, as section 1 shows, these are counted:

- the isolation probe: `runs.probe` (runs.py:678-679) makes an arm R
  run at stage C, condition `notes`, named `probe-<task>`, with the probe
  budget, through `runs.run`, which records it `fresh` (runs.py:510-511),
  in the same `--runs` folder (SPECFIRST_RUNS by default) as `run arm
  --repeat N`. Its line (repeats.py:70-75) is that of the arm R runs of
  its kit, and with no output file it is scored as the house defaults;
- a run that ended with an error result (max turns, max budget, an API
  error in its middle): its partial output is scored with the house
  default in the place of what it lacks, which ADR-037, decision 10,
  forbids for the API reader. `run arm --cap` makes this likelier: it
  hands each run only what is left of the cap (command.py:240-241);
- a run whose command line did not hold the deny rules, and one whose
  reader rewrote `bin/ask` or `bin/check`.

Each enters the mean and the range of its kit and condition, and can
widen, shift, hide or fake a difference. ADR-038, decision 5 ("has a
score: not failed, ... an end") is not held for the CLI reader, and the
path ADR-038 now recommends (all CLI runs in one `--runs` folder) is the
one where the probe lands beside them.

Fix: leave out a record with a non-empty `over_budget` (it already holds
the error end, a missing end, a stop, an unpriced model, turns, seconds
and USD over the budget), non-empty `reader.command_problems` or
`tools_changed`, and every run that is not a reading run (record its
purpose, `probe`, or require the arm's budget or its kept or capped form
and a name that is not `probe-`); best in `runs.no_score` for a CLI
record, so that every entry point agrees (K3). Plant each in
`test_why_a_run_is_left_out`.

### K2 (blocking): a kept run is counted as fresh by `run repeats`

ADR-038, decision 4, and record.py's docstring: `replayed` is "given
when it is read from a folder with its binding file
(`runs.provenance`)", and a kept run.json keeps what it said when made.
`runs.provenance` does that (runs.py:936-946), but `repeats` never calls
it: `why_left_out` and `draw` read `record.provenance_of(made)` without
the folder (repeats.py:80, 126-131), and `collect` (repeats.py:144-173)
never looks for `binding.json`. `run_folders` finds a kept store's runs
(`src/specfirst/harness/kept/<run>/run.json` is `*/*/run.json` of
`src/specfirst/harness`). A run kept with `run arm --keep` from this
commit on records `provenance: fresh` (runs.py:510-511; `runs.keep`
copies run.json as made). Section 2: `runs.provenance` says `replayed`,
`why_left_out` says counted and `draw(...).source` says `fresh`.
docs/reader-api.md ("A stored or replayed run is never counted as
fresh") is then false. Today's kept runs have no field (`unknown`, left
out); the next remake of the dry run (after any change of the bound
registry entries or of GENERATOR) would be counted.

Fix: in `collect`, take `runs.provenance(folder, made)` and hand it to
`why_left_out` and `draw` (or give them the folder); plant a folder with
`binding.json` and a fresh record in test_repeats.py.

### K3 (blocking): a CLI run refused before its reader started is recorded `fresh`, and a failed or leaked CLI run is scored as fresh

runs.py:466-470: when the trace of the build has problems, no reader
starts (`_no_reader`); runs.py:510-511 still writes `provenance: fresh`
for every arm R run that is not a stub. ADR-038, decision 4: `none` is
"a run that failed before any answer". And `runs.no_score`
(runs.py:1021-1041) refuses only a record with a `failure` or an API
record not read back; a CLI record has no `failure`, so `runs.score`
(runs.py:1044-1059: `specfirst run score`, `run arm --score`, `run check
--score`) scores a sealed CLI run (no out/decisions.jsonl: every decision
takes its house default, the score of arm S), a run with canary hits and
a run with no result event, each "provenance fresh" (section 3). ADR-038,
decision 3, and docs/state/read.md say `runs.no_score` "refuses a failed
run ... for either reader", and lesson 110 asks for that one gate. A
third entry point, `pilot.score` (pilot.py:220-245, `specfirst score
pilot --run`), does not call `no_score` at all: an API run made on the
pilot folder that failed would be scored as the house defaults (not
tried here).

Fix: `provenance: none` when the reader did not start (trace problems);
in `no_score`, for a record without `failure`, refuse one whose trace has
problems, whose end is missing, stopped or an error, or whose canary scan
hit (the reasons `repeats` uses, so `why_left_out` can rest on
`no_score`); call `no_score` first in `pilot.score`. Plant a sealed CLI
run and a CLI run with a hit through `runs.score`, and check that no gate
scores a planted CLI run with hits on purpose.

### K4 (blocking): `run arm --cap` loses the cost of a run written again under its name, and never charges an older run

command.py:234-241 reads `runs.spent(runs_dir)` before the run;
`runs.run` then removes a folder of the same name (runs.py:441-442:
`R-<task>` for repeat 0, the default, `R-<task>-r<N>` for N) and writes
the new record. `runs.spent` (runs.py:998-1006) sums only the records in
the folder whose provenance is `fresh`, so the first run's cost is gone
from every later check, and a CLI record of arm R made before read-3a
(`unknown`) is never charged. Section 6: two runs of USD 2 under one name
read as USD 2 spent, and a cap of USD 7 starts a third, which the rule on
the true figures (USD 4 spent, USD 4 held) refuses. Re-running a repeat
that failed or was cut short, the natural repair, does this, and
`specfirst run arm KIT --arm R --cap C` without `--repeat` does it on
every call. ADR-038, decision 6 ("holds the rule over the fresh runs of
arm R in the folder of runs").

Fix: under `--cap`, refuse a run whose folder already holds a record
with a cost (or keep it: never remove a folder whose record is a fresh
run), and charge arm R records of provenance `unknown` whose reader is
`claude-code` or `api`; plant both in test_repeats.py.

### K5 (not blocking): a refused run does not stop a round; the fallback, `run api --live` and `run arm` without `--cap` are outside the rule

ledger.py:237-245: a run the cap refuses is skipped (`continue`), and
the next is checked again. The reserve is the largest of twice the
dearest run, the bound of the request and USD 1, so a later kit with a
smaller bound starts after an earlier kit was refused (section 5). The
round then holds a kit with more repeats than another, which ADR-038,
decision 6, and ledger.py's docstring say the repeat-major order rules
out ("leaves whole repeats"); no started run is over the rule, so this is
about the claim, not the spend. The gate's check "budget" uses two kits
of the same reserve and cannot see it. The free-text fallback's request
(api.py:716-725) is sent without a bound check of its own, and its body
(the schema in the text) is larger than the one the round checked.
`specfirst run api --live` (apicommand.py:110-114) and `run arm --arm R`
without `--cap` hold no cap, while decision 6 opens with "Every fresh run
is a run under the rule".

Fix: on the first refusal by the cap set `stopped`, so every later run of
the round is listed as not started; check the fallback's bound before it
is sent; word decision 6 as what holds (a round, and `run arm --cap`), or
require `--cap` for `run api --live` and `run arm --repeat N`.

### K6 (not blocking): G2 leaves two ways to change what runs the key step

`workflow.problems` reads no `container` of a job, and of a checkout's
`with` only `persist-credentials` (workflow.py:165-168). Section 4: the
live job in `container: someone/image:latest`, and a checkout of
`repository: someone/fork`, `ref: refs/pull/1/head` before the key step,
give no problem. In a container the key step's `bash` and `cp`, and the
`python3` that built .venv, are the image's, and `container.env` sets a
variable (a `BASH_ENV` among them) in every step, the key step included,
past the rule "no env of the job"; another repository or ref checked out
over the workspace runs other code with the key. The committed
reader.yml has neither and the live job runs on main only: a gap of the
check, not of the file.

Fix: refuse `container` and `services` in the job that holds the key, and
allow a checkout before the key step no `with` but `persist-credentials:
false`; plant both in test_ledger.py and the gate read-2c "workflow".

### K7 (not blocking): a line pools runs of different reader versions

`line_of` (repeats.py:70-75) groups by `reader.adapter` (`api` or
`claude-code`), not by `api.adapter_version` (api.py:83: "a change of the
prompt, the parameters or the read of an answer: a new one"), nor by
`api.answer_mode` (a labelled `free_text_fallback`), nor by the CLI's
version or command line. The API reader's prompt (`api.SYSTEM`) is in
neither the core nor the machine hash (units.py, SHARED). So runs of
`api-1` and of a later adapter with another prompt, or schema answers
and labelled fallbacks, make one range. `units.pairing` (ADR-031) has the
same gap.

Fix: add `api.adapter_version` and `api.answer_mode`, and for the CLI
reader its `cli_version` or a hash of its command line, to `line_of`; or
leave labelled fallbacks out of a line.

### K8 (not blocking): claims the commit does not back; the cost arithmetic

- ADR-038, "Consequences" ("A score of a single fresh run is still a
  score, and says that it is one") and PLAN.md 11.1 ("a score is the
  mean and the range of three fresh runs or more"): at `8d1abea`,
  `runs.score` and `pilot.score` print one run's score without saying
  so. Done at `102b6ea` (`record.SINGLE`), outside this review.
- docs/reader-api.md, "A stored or replayed run is never counted as
  fresh": K2. ADR-038, decision 3, "for either reader": K3. Decision 6,
  "Every fresh run is a run under the rule" and "whole repeats": K4, K5.
- The cost of the first live round at `8d1abea` is right as written: 4 x
  2 x 3 = 24 runs; 24 x 0.78 = USD 18.72; 23 x 0.78 + 2 x 0.78 = 17.94 +
  1.56 = USD 19.50. At the unrounded USD 0.784189: USD 18.82 and USD
  19.60, under the USD 20 recommended. The figures of `c059435` also
  hold: 30 x 0.78 = 23.40; 29 x 0.78 + 1.56 = 24.18 (24.31 unrounded);
  31 x 0.80 = 24.80 within USD 25; 31 x 0.96 = 29.76 within USD 30. Both
  take an API run at the CLI dry run's price (one request against many
  tool turns), as they say; no API run of this size has been measured.

### K9 (not blocking): checks without a failing plant (rule R5)

- `repeats.collect`'s reasons `kit_missing`, `kit_differs` and `no_gold`
  (repeats.py:157-170): no test or gate plants them.
- `line_of` is never planted from records:
  `test_runs_of_other_hashes_are_another_line` builds `Draw`s with their
  line given, and the gate's round has one line. A `line_of` that
  returned a constant would pass both.
- `run arm --cap` giving the run min(the arm's budget, cap - spent) as
  its budget (command.py:240-241) has no test; the report's table names
  test_repeats.py and the gate "budget" for it, which test `spent`,
  `cap_problem` and the refusal only.
- `_kept_problems`'s check of the ledger's version has no plant.
- The gate's check of "whole repeats" cannot fail on K5 (equal reserves).

Fix: a plant for each.

### K10 (not blocking): a run that is not counted can empty the set

`repeats.summary` takes the conditions and the kits of a line from all
its runs, counted or not (repeats.py:250, 254). A stored, failed or
`unknown` run of a condition no fresh run has (a replay folder given
beside a live one) makes every kit short of it, so the set is empty and
no spread is given for any condition. No false claim follows, but a good
spread is hidden without a word. Fix: take the conditions from the
counted runs and name the others among those left out.

## What was checked and holds

- Decision 15 (question 1): `outputs.key_problems` (outputs.py) voids an
  API run with a second record of a key or a key not asked
  (api.py:877-888: `invalid_output`, out/ removed); every entry point
  (`runs.score`, `api.score`, the ledger's `scored`, `repeats`) refuses
  it through `failure`. Other problems are recorded and the run scored;
  an answer not read back stays a failure (api.py:737-746) and
  `no_score` refuses a record whose `answers` do not show it. Planted in
  test_api.py and the read-2c gate. `sealed` and `task_folder` stop an
  API run before anything is sent; a canary hit after the answer is the
  failure `canary` with out/ removed (api.py:853-859, 903-909).
- Provenance of the API reader (question 3): `fresh` for an answer
  received now, `stored` with the request key from the cache (a
  fallback's second request included), `none` with no answer; `cost.usd`
  is 0 unless fresh and `usd_recorded` keeps the answer's cost. Arms S and
  C and a stub are `none`. The first and last line of `runs.score` and of
  the pilot report name it (except K3's cases). The kept dry run's
  run.json and binding.json are untouched and read as `replayed`.
- The spread (question 4) is decision 5's rule: per kit the mean, lowest
  and highest right count of its counted runs, summed over the set; a
  kit with fewer than three counted runs of a condition named and left
  out; no set, no spread and no claim; a difference only when one range
  lies wholly above the other (touching ranges overlap); the issue's
  example gives 76 to 84 against 84 to 88, no difference. The `of` of a
  dimension depends on gold alone (reading.py), so the sums add like
  with like. The changing decisions are counted by unit and class and no
  value is printed. Stored, failed and `unknown` runs are left out (but
  K1, K2).
- Budget (question 5): in a round a stored run costs and is charged
  nothing, and a fresh run is held to the rule before it is sent; the
  plan is repeat by repeat, condition by condition, kit by kit
  (ledger.py:232-233), tested in order (but K4, K5).
- G2 to G6 (question 6): the key step's keys, its `env` word for word,
  no `env` or `defaults` of its job or the workflow, no action before it
  but the checkout, each planted; the key appears once outside comments;
  CONDITIONS and REPEATS reach the script through the step's `env` only
  (but K6). G3's floor of 60 s and the waits; G4's early refusals; G5's
  round names; G6's words.
- Question 9: nothing found (see "Commands and output").

## Verdict

K1, K2, K3 and K4 are blocking: a run that is not a fresh reading run (a
probe, a run cut short, a kept run) can be counted in the spread, a CLI
run that never started is recorded and scored as fresh, and the cap of
`run arm --cap` can be passed without a refusal. K5 to K10 are not
blocking.

not signed
