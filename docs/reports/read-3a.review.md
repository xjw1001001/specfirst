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

## Pass 2

Reviewer: the same agent as pass 1 (Claude, model Opus 5.5), which wrote
none of the fixes. Date: 2026-12-08 and 2026-12-09.

Commits reviewed: `1660347` on `track/read` ("read-3a: the review's
findings K1 to K10"), against `c059435` (`git diff c059435..1660347`);
then, as the track session asked, the resolution of
src/specfirst/gates.py in the merge `dd74383` (origin/main, read-1d, into
`track/read`), `a5de975` (the round record reads an API run of read-3a
as one) and `1b25784` (one assert of test_rounds.py). Every file was
read at its commit (`git show <commit>:<path>`), and the probes and
tests ran on trees made by `git archive` of `1660347`, of `c059435`'s
src and of `a5de975`, never on the worktree, which was to merge
origin/main meanwhile; `1b25784` was read only (step 5). The brief asks: (1) does each fix close its
finding, and does its plant fail on the code of `8d1abea` (rule R5);
(2) does a fix break what passed (the kept dry run, a stub run of arm R
in a gate, a scored API run, the ledger's `scored`); (3) can a run still
be counted as fresh that is not a fresh reading run, be charged wrongly,
or be lost to the cap; (4) do ADR-038 and docs/reader-api.md claim only
what the code does.

### Files read, SHA-256

At `1660347`:

    c57249fc686b8e4825be0dab6498cc4bfdc444fd93d94b965cb5666681f77140  CLAUDE.md (the diff)
    ae52c7a59c9a5829e0db1ccd75481c57664434424368112bf52c0e9467804895  docs/decisions/ADR-038.md
    6c3c6794be7f3e16a3a96b4816f4cbb5b491f9ad5604eff387b109cac133d448  docs/decisions/ADR-037.md (the diff)
    b78180cbb22dc4016f200939a14858d3f6314d46938de0d54e4af333c44f0369  docs/reader-api.md (the diff)
    1fff81478e4ee0d9acf88f2bbf70592b6df1c7045579a3492c7f990d56007ca9  docs/reports/read-3a.md
    3fb2fcda9876b51f680f931d8898baeea098c53e624dfbcae537757b613316a4  docs/lessons.md (111 to 113)
    1f85bac430ad6141d82a521b629267637bb75ff0d613b0c1abe897d68cf3227f  docs/state/read.md (the diff)
    4b1b73e080b2c9c69db73ef1b03afbeeb923b1abe4efc705a406f1457324cbe8  src/specfirst/harness/runs.py
    315e48edf2ac8388cc68051d182e984c3f09210eae60592167a7d609d47ddeea  src/specfirst/harness/repeats.py
    635eb9796f63472163fb7d49810d8f93c9c51fa2684caf9c19179c1e60cbbbce  src/specfirst/harness/ledger.py
    047c0b9bb74c06ed77849b64988dff552b4a183ba66dfc5f8c7969df02b4a16e  src/specfirst/harness/api.py
    ffe688f2b795f1b4609e87fd10fec3744847bdcb8423dece967e994bb9380b27  src/specfirst/harness/workflow.py
    b971f300f9e8ab96f5cf42ebbd4f43b62066756e72844d028e98d95d66e7a8e4  src/specfirst/harness/command.py
    b47658e5ed91ddf5711db2d0c7fea234666b4523506cbec4a94262901bb6d6e9  src/specfirst/harness/pilot.py
    1460b5c395a3d416d8a8239708767a8f21b856a64b5cfc2d5caf1ca9d5e9ca30  src/specfirst/harness/gate3a.py
    909cf3cf858b1ee39e3265313109f5450df3735fe13132d27018bad569754021  src/specfirst/harness/apigate.py (the diff)
    d2016e68963277fc0df4531f7f5b6a24d65742243343b61d9908a9f34f8ae7e8  src/specfirst/harness/record.py
    bea1403b06747370b8c67fdd335095c521b2c855297ec2ad9258d69196f4a2c5  src/specfirst/harness/outputs.py
    8ed9c9cc4f2e30bc6bdbbcf076f36418cec0b65aef1d38948e93fa2e0b446d23  tests/unit/test_repeats.py
    45dba22651378670bf7cbc888d6eb95740cfcccff9bf8dc7d7e3d523e5c36940  tests/unit/test_harness.py (the diff, and the tests it runs)
    fbb9f8ba0ce42cfd42f4fd0ce1451bf1766141dfda85b44a6017eab6a01d3915  tests/unit/test_api.py (the diff)
    008896125b90e18a01837a3ce1aad50ffbec46b1109497c017e9f43fc33943b9  tests/unit/test_ledger.py (the diff)

At `a5de975` (rounds.py, roundcheck.py and gates.py are the same at
`1b25784`):

    3c1e5b80e9eaf97c84753bcbb1aa77376258cf0c6003fcf9351c953c259b7c70  src/specfirst/score/rounds.py
    a900a13fd5828018bf61fd3c25290c4d86422f181fbce57e87174ad58338e6b1  src/specfirst/score/roundcheck.py (the failure kinds)
    02af895fd2cc9e701d7b21cd59aca4d6bb97331063cfdaaeb05c13be5be4fc84  src/specfirst/gates.py (the entries read-3a and read-1d)

At `1b25784`:

    74e2dca2f38c329b1bf23b866daaee21d3d41f5daa9ca693531ae7dde6aab40b  tests/unit/test_rounds.py

`git diff --stat c059435..1660347` over src/specfirst/harness/kept,
src/specfirst/harness/replies, .github and standard is empty: the kept
dry run, the kept rounds and reader.yml are unchanged.

### Commands and output

No model was called and no key was used. No gate was run here. Under
WSL, with scripts/env.sh sourced from the worktree only for its Python
environment, SPECFIRST_CACHE pointed at an empty folder in /tmp (nothing
could reach the fetch cache), and each tree in a folder of its own (a
run denies the folder that holds its checkout, `runs.required_roots`;
with a tree straight in /tmp, which also holds pytest's folders, four
tests of test_harness.py fail for that reason alone). pytest's ini sets
`pythonpath = ["src", "tests"]`, so every test ran from inside the tree
whose code it tests. Every test ran under
`flock /run/lock/specfirst-heavy.N.lock taskset -c ... env
SPECFIRST_HEAVY_LOCK=...` (slot 2, then slot 3, as the track session
asked); the script is `<scratch>/r3b/final.sh`.

1. In-memory probes, no kit (`<scratch>/r3b/probe2.py`, `probe3.py`
   and `probe5.py`), condensed:

        A. the kept runs, as 1660347 reads them
          R-task-65d0aae26078: record 2, claude-code, binding True; end result True, no error,
            not stopped; over_budget [], command_problems [], tools_changed [], hits []
            runs.provenance replayed; score_reasons []; why_left_out 'not fresh: replayed';
            charged None; a score's first line: provenance replayed R-task-65d0aae26078; a single run
          probe-task-50024a8d7ca2: record 1, no binding: unknown; 'not fresh: unknown'
        B. pass 1, section 1 (records of `runs.run`, one field changed each)
          a good fresh CLI run: why_left_out None; no_score None
          the isolation probe (purpose probe): 'probe'; 'probe: not a reading run: no score'
          ended with an error: 'no_end'
          over its USD budget: 'no_end'
          command problems: 'command'
          the reader rewrote bin/ask: 'tools'
          an unpriced model (over_budget "no price for m" only): 'no_end'
        C. a kept folder (binding.json, a record that says fresh): collect gives
          ('R-task-abc', 'replayed', 'not fresh: replayed')
        D. canary hit: 'canary: ...: no score'; sealed: 'sealed: ...'; no result event:
          'no_end: ...'; arm S sealed: 'sealed: ...'; arm S good: None;
          an API run with problems of decision 15, every answer read back: None
        E. reader.yml as committed: []; a container of the live job: "job live: has
          `container`, ..."; a checkout of someone/fork at refs/pull/1/head before the key
          step: "... takes no input but `persist-credentials: false` (not ref, repository) ..."
        F. charged: a fresh CLI run 2.0; a CLI run before read-3a 3.0; a CLI run refused
          before its reader started None; the probe 0.4; a stored API run None; a fresh API
          run that failed invalid_output 0.5; a kept run None
          spent (5.9, 3.0, 4); a cap of USD 9: refused (5.90 spent, 6.00 held)
          cap_problem(3.9, 2.1, 0.9) None; may_start(1.3, 0.1 + 0.2, 0, 0.5) None
        G. version_of: 'cli 2.1.0', 'cli 2.2.0', 'api-1 schema', 'api-1 free_text_fallback'
        H. A counted on k1, B only stored, k2 only no_end: conditions ['A'], uncounted ['B'],
          set ['k1'], short k2 of A; the words name condition B and kit k2
        K11. a CLI run with "decisions.jsonl: missing", and one with a line not JSON:
          why_left_out None; no_score None
        K12. a folder with a transcript and no run.json: charged None; spent leaves it out
        K13. over_budget ["no price for claude-new-6"]: 'no_end'
        a5de975. in rounds.FAILURES: no_time True, sealed False, task_folder False,
          canary True; an API run.json that failed sealed: run.api True, failure_of 'sealed'
          a kept run (binding.json, record fresh): rounds.provenance_of 'fresh',
          runs.provenance 'replayed', calls live 1
          a folder with api.json only: RoundError "... holds no run (run.json) and no folder
          of one"

2. Tests at `1660347`: test_repeats.py and test_ledger.py, 107 passed;
   test_harness.py `-k "under_a_cap or opens_what_is_sealed or
   stub_reader_and_its_kept_run or arm_s_and_arm_c"`, 4 passed;
   test_api.py `-k "cap_and_starts or asked_answer or live_run_writes or
   version_2"`, 4 passed. The full suite ran in the track's clean-clone
   gate read-3a of `ca609e8` (origin/main merged into `1660347`; no file
   of read-3a's code or tests differs): its log,
   build/gates/read-3a/clone/gate.log, says "2344 passed, 77 deselected"
   and "GATE read-3a: PASS", 14 checks.

3. The tests of `1660347` on the code of `c059435` (`8d1abea` but
   `record.SINGLE`): test_repeats.py and test_ledger.py, 19 failed, 88
   passed: every plant of K1 (five cases of `test_why_a_run_is_left_out`),
   K2 and K9 (`..._read_on_its_own_kit`), K3
   (`test_a_failed_run_of_either_reader_has_no_score`), K4 and the cent
   (`test_what_a_cap_charges`, `test_a_run_that_fits_the_cap_to_the_cent_starts`),
   K6 (three cases), K7 (`test_the_line_of_a_record`) and K10; five
   older tests of the spread fail too (not plants; why each fails was
   not run down). test_harness.py:
   `test_under_a_cap_a_charged_run_is_never_written_over` and
   `test_the_trace_finds_a_step_that_opens_what_is_sealed` failed;
   test_api.py: `test_a_live_round_needs_a_cap_and_starts_no_run_it_cannot_pay`
   failed.

4. Rule R5 at `1660347`, closer than step 3: each fix undone alone in a
   copy of the tree, and its plant run from inside the copy
   (`<scratch>/r3b/mutate.py`):

        sanity: no_score gives no reason at all: FAILS (1 failed)
        K1 probe / error end / over budget / command / tools: FAILS, each
        K2 collect reads the record's provenance: FAILS
        K3 sealed / canary / pilot.score without no_score: FAILS, each
        K3 provenance `fresh` for a run refused before its reader (R-leaky): FAILS
        K4 unknown not charged / kept read by record / stub charged /
           cap_budget without min: FAILS, each
        K4 a charged folder written over: FAILS
        K5 the first refusal does not stop the round: FAILS
        K5 preview without the fallback's bound: PASSES (107 passed): no plant
        K6 container and services / a checkout's inputs: FAILS, each
        K7 version_of left out of the line: FAILS
        K10 conditions of every run / a set without a counted run: FAILS, each
        the cent, runs.cap_problem / ledger.may_start not rounded: FAILS, each
        a5de975 `_record_of` as at the merge: FAILS (1 failed)

5. At `a5de975`, on a tree of `git archive`: test_rounds.py, 4 failed,
   19 passed. `test_the_record_of_the_four_runs` failed on its assert of
   provenance (`unknown` 4; `1b25784` changes it to `none` 4); the three
   others failed because the tree was no git repository (the record's
   `conditions/commit` is empty, "git log -m: fatal: not a git
   repository"), which a checkout does not hit. A second run, at
   `1b25784` in a tree made a repository of one commit, and a mutation
   of `Scorer.score` (`asked = set() if run.api else asks_of(...)`),
   were queued on slot 3 behind the track's five gates of `1b25784` and
   withdrawn before they started; the full suite at `1b25784` is in
   those gates. Read instead: the plant of `a5de975` calls `asks_of`
   itself (test_rounds.py:456-482); the runs that test_rounds.py and the
   gate read-1d score through `rounds.make` are arms S and C and two
   stub runs of arm R, all CLI runs (test_rounds.py:46-61,
   score/roundgate.py:98-115). So no test or gate scores an API run
   through `Scorer.score`, and the use of `asks_of` there (rounds.py:458)
   has no plant (K14).

### Pass 1's findings at 1660347

- K1, closed. `runs.score_reasons` (runs.py:1103-1133) gives a CLI
  record of arm R the reasons `probe` (`purpose`, a new key of every
  record, runs.py:527; `runs.probe` passes `purpose="probe"`), `no_end`
  (no result, an error result, stopped, and every line of
  `over_budget`), `command` and `tools`; `repeats.why_left_out`
  (repeats.py:96-104) takes the first of them. Probe B; plants fail
  (steps 3, 4).
- K2, closed. `repeats.collect` reads `runs.provenance(folder, made)`
  and hands it to `why_left_out` and `draw` (repeats.py:154-184). Probe
  C. `draw` without `given` still reads the record alone; only
  `collect` reads folders, which is enough here (but K16 for the round
  record).
- K3, closed. A run refused before its reader started records `none`
  (runs.py:533); `no_score` refuses `sealed`, `canary`, `task_folder`
  for every arm and `no_end`, `command`, `tools` for a CLI run of arm R;
  `pilot.score` calls it first (pilot.py:236). Probe D.
- K4, closed. `runs.charged` (runs.py:1021-1035) charges a model's run of
  arm R (adapter `claude-code` or `api`) whose provenance, read from its
  folder, is `fresh` or `unknown`; `runs.run(..., cap=)` refuses over the
  cap before anything is written (runs.py:445-448) and refuses to write
  over a folder that holds a charged run (runs.py:458-461); `run arm
  --cap` hands the cap to it (command.py:234-248). Probe F. What the cap
  still does not see: K12.
- K5, closed. The first refusal sets `stopped` (ledger.py:245-252);
  `preview` with the fallback `free_text` holds the larger of the two
  bounds (api.py:786-806, the same `build_request(..., FREE_TEXT)` that
  `api.run` sends); decision 6 says that `run api --live` and `run arm`
  without `--cap` hold the run's own budget only. The fallback's bound
  has no plant (K14).
- K6, closed. `container` and `services` of the job of the key, and a
  checkout before the key step with any input but
  `persist-credentials`, are refused (workflow.py:148, 162-166); the
  value `false` is held by the older check beside it. Probe E.
- K7, closed. `repeats.version_of` (repeats.py:76-84): the API adapter's
  version with its answer mode, or `reader.cli_version`, which every CLI
  record holds (runs.py:549). The CLI's prompt is one fixed sentence
  (adapter.PROMPT) and its task text is in the core hash, so the CLI's
  version is what changes. Probe G.
- K8: see question 4 below.
- K9, closed but for two checks (K14): `kit_missing`, `kit_differs`,
  `no_gold`, `line_of` from records and the budget the cap hands a run
  are planted; the gate's "whole repeats" is answered by the unit plant
  of K5.
- K10, closed, with the gate's first finding: the conditions of a line
  are those of its counted runs, the others are named (`uncounted`), and
  a line with no counted run has no set (repeats.py:264-276). Probe H.

The other two changes of `1660347` hold: the gate's check `asks` and two
tests of test_api.py now count the decisions gold marks `asked` (a
planted reply asks them, and an API run logs every ask), and the plant
(the log removed) still fails, the count being at least one; the cap's
sum is rounded to 6 places before it is held to the cap (runs.py:1065,
ledger.py:196), planted with 2.1 + 1.8 against 3.9 and 3.89. Rounding
lets a sum pass a cap by under USD 0.000001: nothing.

Question 1. Each fix closes its finding (the list above), and every
plant fails on the code before the fixes (step 3) and with its own fix
alone undone (step 4), except the two checks of K14 that have no plant.

Question 3. Through `run repeats`, a probe, a CLI run with no result,
an error, a stop, a line of `over_budget`, command problems or a
rewritten tool, a failed API run, a stored or replayed run and a kept
run (read from its folder) are left out; only K11's run, which lost its
decisions file in part or whole, is still counted. Through the round
record a kept run whose record says `fresh` is counted as fresh (K16).
No run was charged wrongly in the probes: a run a model answered is
charged, fresh or of unknown provenance, failed or not, the probe
included, and a kept, stored, refused or stub's run is not. A run can
still be lost to the cap when its run.json was never written, when two
capped series run at once, or when a probe is made again (K12).

Question 2, what passed. The kept dry run gives no reason (probe A:
`score_reasons []`), reads `replayed`, is never charged, and the first
line of its score ends `provenance replayed R-task-65d0aae26078; a
single run`, as ADR-038 says. A stub run of arm R records `none` and is
never charged. Every reason of `score_reasons` but `probe` implies
`passed` false (runs.py:578-580; `over_budget` holds the end), so no run
that passed, a gate's stub runs and arms S and C among them, loses its
score. An API run with problems of decision 15 and every answer read
back is scored (probe D). The ledger's `scored` is `no_score is None`:
for a record that `api.run` writes, the new reasons `sealed`, `canary`
and `task_folder` come with the failure of the same kind, so no entry
changes.

### The merge dd74383, commits a5de975 and 1b25784

`dd74383` keeps both sides of src/specfirst/gates.py: the helpers
`_read3a` and `_rounds`, and the entries read-3a and read-1d, each
once; the entry read-3a is byte for byte that of `1660347`.

`a5de975` makes score/rounds.py read a run.json of read-3a's API reader
as an API run: `_record_of` (rounds.py:135-142) reads run.json only and
sets `api` from `units.adapter_of(made) == "api"`; `asks_of`
(rounds.py:415-422) reads the log of asks for both readers, and
`Scorer.score` uses it (rounds.py:458). Before it, such a run was read
as a CLI run (`rate_limited` came back as `over_budget`, its calls as 0).
The fix does what it says; its plant
(`test_an_api_run_in_run_json_is_read_as_one`) fails with `_record_of`
as it was at the merge (step 4). `1b25784` changes one assert of
`test_the_record_of_the_four_runs`, provenance `unknown` 4 to `none` 4:
right, since from read-3a arms S and C and a stub's runs record `none`
(ADR-038, decision 4). Findings K15 and K16.

### Question 4: the claims

ADR-038, decisions 2 to 6, say what the code does, with three gaps
named below: decision 3's list of a CLI run's reasons leaves out "no
price" (K13) and says nothing of a decisions file that does not parse
(K11, not a false claim: the list is closed); decision 6's "charges
every run in the folder of runs that a model answered" and
docs/reader-api.md's "a folder that holds a charged run is never
written over" do not hold for a run whose run.json was never written
(K12). ADR-037's decision 14 as amended matches workflow.py. The record
of the kept dry run's score in "Consequences" is what the code gives
(probe A). CLAUDE.md's line matches. docs/state/read.md says every
finding is "fixed and planted, or answered": two checks of K9 and K5
are neither (K14).

### New findings

#### K11 (not blocking): a CLI run whose decisions file is missing or does not parse is counted, the house default in place of each record lost

A CLI run that ends with a result within its budget but wrote no
out/decisions.jsonl, or a line of it that is not JSON or not an object,
has the problem in `problems` and `valid: false` (outputs.py:43-65,
runs.py:572-573) and does not pass. `score_reasons` reads neither for a
CLI record (runs.py:1103-1133), so `run repeats` counts the run and
`runs.score` scores it: `outputs.read` drops the lines it cannot read
(outputs.py:210-213), and the scorer gives each decision without a
record its house default (`runs.reading_of`; `no_score`'s docstring:
"the score of the house defaults in their place"). Probe K11. For the
API reader the same loss is a failure or `not_read_back` (ADR-037,
decision 10). A quote copied from a document is a likely place for a
JSON line to break, and ADR-038 recommends the CLI reader for the first
live round (the owner's item 2). The round
record of read-1d, now merged, leaves the same run out as failed
(`invalid_output`, rounds.py:188-202): two read-3 entry points disagree
on it.

Fix: for a CLI record of arm R, a reason (`not_read_back`, as the API
reader's) when its decisions file is missing, not UTF-8, or has a line
that is not a JSON object (best counted at run time, not read back from
the words of `problems`); plant both in `test_why_a_run_is_left_out`.
Or decide in ADR-038, decision 3, that a CLI run is scored on the
records it wrote, and say so in `no_score`.

#### K12 (not blocking): what the cap of `run arm --cap` still does not see

- A run whose run.json was never written: `runs.run` writes it last
  (runs.py:581), after the reader spent. A harness stopped in between
  (Ctrl-C, a closed WSL, an error in the canary scan or the output
  check) leaves a folder that `charged` does not count and `spent`
  leaves out (probe K12), and `runs.run` writes over it under a cap
  (runs.py:458-462): up to one run's budget per such stop.
- Two `run arm --cap` started together read the same `spent`.
- `run probe` writes over `probe-<task>` with no cap (runs.py:684, 701).
  A probe is charged later as a fresh run of arm R (probe F), but a
  second probe in the same folder takes the place of the first.

Fix: write a first run.json (or a marker with the budget) before the
reader starts, and charge a folder without a final record at its
budget; hold a lock on the folder of runs for the length of a run under
a cap; say in docs/reader-api.md that the runs of a capped series are
made one after another, and that the probe runs in another folder.

#### K13 (not blocking): a run with a model the price list lacks is left out for good, as `no_end`

`score_reasons` turns every line of the stored `over_budget` into
`no_end` (runs.py:1129). `over_budget` also holds "no price for
<model>" and "no limit or no figure in the record" (record.py:242-248).
A CLI run that ended within its budget but used a model missing from
`record.PRICES` (the CLI may add a helper model) is left out of the
spread under a reason that says it did not end (probe K13); the list is
written when the run is made, so a price added later does not bring it
back. ADR-038, decision 3, does not name it. The kept dry run used one
priced model, so nothing is lost today.

Fix: a reason of its own (`unpriced`), named in decision 3; and in the
steps of the first live round, read the first run's `unpriced_models`
before the next run starts.

#### K14 (not blocking): plants still missing, and a claim of the state

- The fallback's bound in `api.preview` (K5): no test or gate calls
  `preview` with `fallback`; undone, every test passes (step 4).
- The version check of `ledger._kept_problems` (pass 1, K9): still no
  plant, and the row K9 of docs/reports/read-3a.md does not answer it;
  docs/state/read.md says every finding is "fixed and planted, or
  answered".
- `Scorer.score`'s use of `asks_of` (a5de975): the plant calls
  `asks_of` itself, and no test or gate scores an API run through
  `Scorer.score` (step 5, by reading; the mutation was not run), so
  `Scorer.score` without asks for an API run would pass them.

Fix: a plant each (a preview with the fallback whose bound is the
larger; a kept ledger of another version; a scored API run with an ask
through `rounds.make`).

#### K15 (not blocking): a round record refuses a round with an API run that failed `sealed` or `task_folder`

`rounds.FAILURES` (rounds.py:101-106) is the closed list of failure
kinds the content check allows (roundcheck.py:132, 291-296). It holds
read-3a's `no_time` (`api.NOT_SENT`) and `canary` (from the CLI's
list), not `sealed` and `task_folder`, which `api.run` gives
(api.py:865, 868). Since `a5de975`, `failure_of` returns an API run's
kind as it is (rounds.py:205-211); probe a5de975: `sealed` and
`task_folder` come back as such and are not in the list. The record of
such a round has the key `failed/sealed`, and `rounds.write` refuses it
("the content check refuses the record: lines/N/failed: a key is no
failure kind", rounds.py:762-764). Before `a5de975` the run was read as
a CLI run (`trace`, `task`). The refusal is loud, so no wrong record is
written, but a round of API runs with one such run cannot be recorded.

Fix: add `sealed` and `task_folder` to `API_FAILURES`, best from one
list of the kinds in api.py; plant an API run that failed `sealed`
through `rounds.make` and the content check.

#### K16 (not blocking): what else the round record reads of read-3a's records

- Provenance from the record alone: `rounds.provenance_of` reads
  `provenance.source` (rounds.py:370-377), never the folder's
  binding.json, so a kept run made from read-3a on (its record says
  `fresh`) counts as fresh, as one live call, and makes `replay_only`
  false (rounds.py:602). Probe a5de975: `fresh`, where `runs.provenance`
  says `replayed`. This is K2 in the round record; ADR-038, decision 4,
  says a kept run is `replayed` when read from its folder. No kept run
  with such a record exists yet. Fix: read `runs.provenance(run.folder,
  made)`.
- The round record no longer reads api.json (a read-2c run folder is
  not found: probe a5de975, "holds no run (run.json)"), where it was
  left out and counted as `set_unknown`. The refusal is loud, so nothing
  is miscounted; but the module docstring still names api.json under
  `set_unknown` (rounds.py:27-28), where the message of `a5de975` says
  it no longer does. Fix: the docstring.
- `line_key` (rounds.py:214-219) has no reader version: K7's gap in the
  round record (ADR-039, decision 4, after ADR-031, decision 3). Fix, or
  say so in ADR-039: `api.adapter_version` and `answer_mode`, or the
  CLI's version, in the line.

### Verdict (pass 2)

K1 to K4, the blocking findings of pass 1, are closed in `1660347`,
each by a change whose plant fails when the change alone is undone; K5
to K10 are closed or answered, but for the two plants of K14. Nothing
that passed is broken: the kept dry run, the stub runs of the gates, a
scored API run and the ledger's `scored` read as before. `dd74383`'s
gates.py, `a5de975` and `1b25784` do what they say. K11 to K16 are not
blocking; K11 and K13 are best settled before the first live round,
K12 before a capped series runs unattended, K15 before a round of API
runs is recorded, and the first point of K16 before a run is kept from
read-3a on.

signed
