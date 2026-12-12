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

## Pass 3

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-11.

Commits reviewed: `96e0b89` (ADR-038, "Amendment of read-3a
(2026-12-11): the review's findings K11 to K14"), `9df8431` (the plants,
tests only) and `b5010e9` (the fix) on `track/read`, against `8facc96`
(origin/main: read-3a as merged, signed in pass 2); `git diff
8facc96..b5010e9`, 12 files. Every file was read at its commit (`git
show b5010e9:<path>`), never from the worktree. Probes and tests ran on
trees of `git archive` in a scratch folder of their own under /tmp in
WSL: `new` (`b5010e9`), `old` (`8facc96`), `mix` (the src of `8facc96`
with the tests of `b5010e9`) and `mut` (a copy of `new` with one
mutation at a time). The brief asks: (1) does the code do what each
item of the amendment says, and close K11 to K14 as pass 2 described
them; (2) base's check 1, a run killed between run.json and the removal
of started.json is counted once; (3) base's check 2, each of the four
new gate checks fails on its plant; (4) rule R5 for the plants; (5)
does the change break what passed; (6) do the ADR, docs/reader-api.md,
CHANGELOG.md and the two commit messages claim only what the code
does.

### Files read, SHA-256

At `b5010e9` (`git show b5010e9:<path> | sha256sum`):

    7d5e6e274751c0490be28252e3603cebf7da51a44317ad8e53d6c951e39ed005  docs/decisions/ADR-038.md (the amendment; decision 6)
    3cd3a480b3593a909910233b7253812218c03938b2c57a4040f1aa6e8c21e861  docs/reader-api.md (the diff)
    fabea3721d2a495729539b9ffeb92816ff82fd9007a14317e81152d2f2736661  CHANGELOG.md (the diff)
    8bafe77f2fb597fefe684b6905a604c3a1fdd041fe60869c03dc8d56fc3d1ba2  src/specfirst/harness/runs.py
    6c90a129559ab6a2b017ee309b2027274097d2084f42f7ade76632cade1d35ec  src/specfirst/harness/record.py
    15050f5e2120e7df42c708085bcaea860a1bdc55d9ce845272aa2b75cdbee923  src/specfirst/harness/outputs.py
    6d4d3da65f7869e8a62b9d33a4c5a5f4cbc751ea296b75afc748370287579e9a  src/specfirst/harness/gate3a.py
    72dba960e047b28b207308bf9986ad63bc6d817aa3bb2ada88d13f093a5d73c1  src/specfirst/gates.py (the entry read-3a, _read3a)
    dca7bc125e9d006564908ae7a30124830ded8a54785ec1fcb76a6a2e6801d4ed  tests/unit/test_repeats.py
    d0b68968d17d3be4237f354b39a7d1ab4529df1735028f09f22bfcab37ea9390  tests/unit/test_harness.py (the diff)
    3b65876ef391c3f104a3ac4a2a17b0fc9e13d53b843e2003ff874ab12b4ec60a  tests/unit/test_api.py (the diff)
    52f250b216de49aea9b181435ed6df435c61bb3df5e1167a582975e112608e2e  tests/unit/test_ledger.py (the diff)
    6f8ef162d79d83a1d8866abcbeb9f47b613310dae12a0fda479230dd31b57bd5  src/specfirst/harness/adapter.py (run, command, Reader.stub)
    c4867682220f47c5445e96bbf7a48305dd52cd27204ef50d6a6558f0c5a6b0d3  docs/state/read.md (the read-3a part)

Unchanged by the three commits, read where the change reaches them (the
same hashes as in pass 2):

    3c1e5b80e9eaf97c84753bcbb1aa77376258cf0c6003fcf9351c953c259b7c70  src/specfirst/score/rounds.py
    b971f300f9e8ab96f5cf42ebbd4f43b62066756e72844d028e98d95d66e7a8e4  src/specfirst/harness/command.py
    315e48edf2ac8388cc68051d182e984c3f09210eae60592167a7d609d47ddeea  src/specfirst/harness/repeats.py
    635eb9796f63472163fb7d49810d8f93c9c51fa2684caf9c19179c1e60cbbbce  src/specfirst/harness/ledger.py
    047c0b9bb74c06ed77849b64988dff552b4a183ba66dfc5f8c7969df02b4a16e  src/specfirst/harness/api.py

At `8facc96`: docs/reports/read-3a.review.md,
`5cc94762b8e3296688c572241782053a6389d563bf01857fb43ec95a8a22013e`
(passes 1 and 2; the findings K11 to K16). `git diff --stat
8facc96..b5010e9` over src/specfirst/harness/kept,
src/specfirst/harness/replies, src/specfirst/score, standard, .github
and PLAN.md is empty, and `diff -rq` of the two archives over the same
folders finds no source file that differs.

The track session's logs in its scratch folder (`<scratch>`) were read:
plants-before.kept.log, plants-after.log, mutate.log, gatemut.log.

### Commands and output

No model was called, no key used, nothing spent; no gate was run here.
Under WSL, with scripts/env.sh sourced from the worktree for its Python
only. That environment holds an editable install of the worktree's
src (`import specfirst` gave /mnt/d/.../specfirst-read/src), so every
command set PYTHONPATH to the absolute src of the tree it tested (each
script printed where specfirst came from), which `adapter.run` hands
on to the stub reader's process (`{**os.environ, ...}`);
SPECFIRST_CACHE was an empty folder of the scratch folder
(/tmp/pass3-k17/cache). The scripts are in `<scratch>/pass3/`. Steps 1
to 4 build no kit and ran as they are; steps 5 and 6 ran under the
code's slot, one at a time (`python -m specfirst.resources hold
review3-plants -- bash inner.sh`, then `hold review3-stopped -- python
probe4.py`).

The track session's logs, read first: plants-before.kept.log ("start
... at 8facc96": 13 failed, 112 passed, the 13 failures the plants of
K11 to K13: five cases of `test_why_a_run_is_left_out`, three tests of
test_repeats.py, five of test_harness.py); plants-after.log ("start
... at 96e0b89": 306 passed); mutate.log (three K14 plants, each
failing on a file mutation; the mutations are named, not shown);
gatemut.log (two mutations of base's check 1, and the four gate checks
as they are and on 13 in-process mutations). plants-before.kept.log
names the worktree's test files (/mnt/d/.../specfirst-read/tests/...);
it and plants-after.log ended (09:28 and 10:34 UTC) before `9df8431`
and `b5010e9` were committed (10:39 UTC), and mutate.log began at
10:34: they ran on the worktree as it stood, not on the commits, so
step 5 runs them again on archives.

1. `probe1.sh`: in-memory probes at `b5010e9`, no kit (`probe1.py`),
   condensed:

        A. the kept runs
          R-task-65d0aae26078: record 2, outputs/decisions.jsonl lines 23, no records
            score_reasons []; no_score None; why_left_out not fresh: replayed; charged None
          probe-task-50024a8d7ca2: record 1, no purpose, decisions.jsonl lines None
            score_reasons [('not_read_back', 'out/decisions.jsonl is missing')]
            (at 8facc96, tree old: score_reasons [], no_score None)
        B. _read_back of a CLI record of arm R
          whole (3, 3): []           cut (3, 2): 1 of 3 lines ... are not JSON objects
          missing: out/decisions.jsonl is missing      (3, None): ... is not UTF-8
          empty file (0, 0): []      before the amendment, lines 3: []
          before the amendment, lines None: ... is missing
          no decisions.jsonl in outputs, or no outputs: the record does not show ... read back
          arm S or C with (3, 2): []
          API run (answers records 0): not read back: no score (the record does not show
            every answer read back into output files)
        C. a run that ended with a result, 40 turns of 30, a model with no price
          over_budget ['no price for claude-new-6', 'turns: 40 is over the budget of 30']
          score_reasons [('unpriced', ...), ('no_end', 'turns: 40 ...')]
          why_left_out unpriced; over USD 1.5 as well: unpriced
        D. a run of a model stopped at its time limit (no result event)
          record.cost(None, ...): usd 0.0, turns 0, unpriced_models []
          charged 0.0; spent of three such runs (0.0, 0.0, 3)
          cap_budget under a cap of USD 25: Budget(turns=100, seconds=2700, usd=10.0), None
        E. run.json and started.json in one folder (base's check 1)
          R-a (record 0.5); R-d (record 0.7, mark 1.5); R-u (record 0.2, unpriced, mark 1.5)
          charged 0.5, 0.7, 0.2; spent (1.4, 0.7, 3)
          unpriced_runs ['R-u used claude-new-6, which has no price']; cap_budget refuses on it
          without R-u: spent (1.2, 0.7, 2), cap_budget gives USD 10
          a stub's run.json beside a mark: charged None
          a run.json cut short beside a mark: charged and cap_budget raise JSONDecodeError
        F. the round record's kind of these CLI runs
          decisions missing: score_reasons not_read_back; rounds.cli_failure invalid_output
          unpriced: score_reasons unpriced; rounds.cli_failure over_budget
          in rounds.FAILURES: invalid_output True, over_budget True, not_read_back False,
            unpriced False

2. `lockprobe.sh`: `runs.cap_lock` held by a second process, on ext4
   (/tmp) and on drvfs (a folder under /mnt/c), the same output for
   both:

        holder: held
        second process while held: refused: another run under a cap holds ... (its lock
          .cap-lock): the runs of a capped series are made one after another
        holder: released / second process after release: taken
        same process, nested: refused
        after the holder was killed (SIGKILL): taken
        files: ['.cap-lock']

3. `probe2.sh`: a decisions.jsonl of two records, the first quote
   holding U+2028 (written with `ensure_ascii=False`):

        each line parses as JSON when split on \n: [True, True]
        _file_line: {'lines': 3, 'records': 1}
        outputs.read keeps: ['d2']
        _read_back: [('not_read_back', '2 of 3 lines of out/decisions.jsonl are not JSON objects')]

4. `probe3.sh`: the remedies of the stop on a model with no price.
   R-a used claude-opus-5-5, R-b the same tokens of claude-opus-5-5
   and of claude-new-6 (200,000 in, 40,000 out each; records made by
   `record.cost`):

        R-b as recorded: usd 1.6 unpriced_models ['claude-new-6']
        charged R-b: 1.6 ; spent: (3.2, 1.6, 2)
        cap_budget(25): R-b used claude-new-6, which has no price: ... add the price to
          specfirst.harness.record.PRICES, or move the run away
        with claude-new-6 now in record.PRICES:
          record.dollars of R-b's tokens now: 3.2
          charged R-b: 1.6 ; spent: (3.2, 1.6, 2)
          cap_budget(25): R-b used claude-new-6, which has no price: ... (the same)
        R-b moved away: spent (1.6, 1.6, 1) ; cap_budget(25): Budget(..., usd=10.0), None

5. `heavy1.sh` (12:38 to 12:43 UTC, slot 0, after a wait of 58
   minutes): `inner.sh`, each pytest run as

        cd /tmp/pass3-k17/<tree> && PYTHONPATH=/tmp/pass3-k17/<tree>/src \
          python -m pytest -q -p no:cacheprovider -rf <files> [-k <names>]

   and the mutations by `mutate.py`, each in a fresh copy of `new`:

        1. rule R5, the tests of b5010e9 on the src of 8facc96 (tree mix)
          test_repeats.py test_ledger.py: 8 failed, 110 passed
            FAILED test_why_a_run_is_left_out[change16..19-not_read_back] (4),
              [change21-unpriced], test_a_decisions_file_not_read_back_and_an_unpriced_
              model_are_named, test_a_run_whose_record_was_never_written_is_charged_at_
              its_budget, test_under_a_cap_a_run_whose_cost_is_not_known_stops_the_series
          test_harness.py -k (the five new tests): 5 failed
            decisions_do_not_read_back, did_not_finish_is_charged, never_share_a_folder,
            never_writes_over_a_probe, price_list_lacks
          test_api.py -k (the two new tests): 2 passed
        2. the same at b5010e9 (tree new): 118 passed; 5 passed; 2 passed
        3. one mutation at a time (tree mut), then its plant
          M1 api.preview: `if fallback == "free_text":` -> `if False:`
             test_with_the_fallback_the_bound_is_the_larger_of_the_two_requests: 1 failed
          M2 ledger._kept_problems: the version check -> `if False:`
             test_a_kept_ledger_of_another_version_is_not_whole: 1 failed
          M3 rounds.Scorer.score: `asked = set() if run.api else asks_of(run, units_of)`
             test_a_round_record_counts_the_asks_of_an_api_run: 1 failed
          M4 runs.charged: the mark read before run.json
             test_a_run_whose_record_was_never_written_is_charged_at_its_budget: 1 failed
          M5 runs._read_back: a record without `records` given not_read_back
             test_why_a_run_is_left_out[change20-None] (the record made before): 1 failed,
             22 passed
          M7 runs.cap_lock: LOCK_SH in place of LOCK_EX
             test_two_runs_under_a_cap_never_share_a_folder_of_runs: 1 failed
          M8 runs._file_line: `records` counted as the lines that are not blank
             test_a_cli_run_whose_decisions_do_not_read_back_has_no_score: 1 failed

   The totals of the first part, 13 failed and 112 passed, are those of
   plants-before.kept.log and of `9df8431`'s message, test for test.

6. `heavy2.sh` (`probe4.py`, 12:53 UTC, slot 2): K17 through
   `runs.run`. The stub behind a command of its own (gate3a's
   `_model_reader`, so `Reader.stub` is false), a plan that sleeps 60
   seconds after writing, a budget of 30 turns, 5 seconds and USD 1.5,
   under a cap of USD 5, repeat 1, on gate3a's first kit (its scratch
   removed after):

        reader adapter claude-code ; provenance fresh
        end: result False stopped True events 11
        cost.usd 0.0 ; budget {'turns': 30, 'seconds': 5, 'usd': 1.5}
        started.json left False
        charged 0.0 ; spent (0.0, 0.0, 1)
        cap_budget(5.0) (Budget(turns=30, seconds=5, usd=1.5), None)

7. The clean-clone gate read-3a of `b5010e9`, run by the track session
   from the worktree meanwhile (read, not run, here):
   build/gates/read-3a/clean-clone.log names commit
   b5010e99d4e1a5a545035453818d31cf59009aae and ends "clean clone gate
   read-3a: PASS"; clone/gate.log: "2529 passed, 96 deselected" (the
   unit tests) and all 18 checks PASS, among them:

        read back: whole lines 23, records 23; scored / cut lines 23, records 22;
          not read back ... (1 of 23 lines ...) / missing lines None; ... is missing;
          planted, cut short: found; planted, no out/decisions.jsonl: found
        cap: stopped before its record: started.json budget_usd 1.5; charged 1.5,
          spent (1.5, 1.5, 1); planted, the stopped run's folder under a cap: found;
          the next run: charged 0.00044, started.json removed True; planted, a second
          run under a cap while the first holds the folder: found; planted, a probe
          over a probe a model answered: found
        unpriced: reasons [('unpriced', 'no price for claude-new-6')]; planted, a
          charged run with a model of no price, under a cap of USD 25: found
        plants: preview USD 1.096393, with the fallback 1.104256 (the fallback's own
          1.104256); a kept ledger of version 1: found; the round record's asks
          given 1, gold 1, hits 1; a scorer that reads no ask of an API run: found
          (asks given 0 of 1)

   The other four gates of `b5010e9` (read-2a, read-1d, read-2c,
   read-2b) had not finished when this was written; the logs in
   build/gates/ for read-2a, read-1d and read-2b are of earlier commits.

### K11 to K14 at b5010e9

- K11, closed as pass 2 described it. `_file_line` (runs.py:615-623)
  now writes, for each output file, `records` beside `lines`:
  `outputs.records_read` (outputs.py:210-220) counts the objects of the
  same `_lines` (outputs.py:43-65) that `outputs.read` hands the scorer
  (outputs.py:223-226), so `records` is what the scorer reads back.
  `_read_back` (runs.py:1238-1256) runs in the branch of
  `score_reasons` for a run of arm R that is not an API run
  (runs.py:1224-1235: the CLI's and the stub's runs, not arms S and C):
  no block of the file, a missing file, a file not UTF-8, or more lines
  than records give `not_read_back` with words that say which; a block
  without `records` (a record made before) gives nothing unless the
  file is missing. `no_score` gives "not read back: no score (<words>)"
  (runs.py:1196-1197), and `runs.score`, `pilot.score` and `run
  repeats` read it as before. Step 1, B: each case as item 1 says; an
  empty file is scored on the house defaults (the reader gave no record,
  none was lost). The unit plants and the gate check "read back" hold
  the cut and the missing file (step 5; gatemut.log). Left: a valid line
  with a Unicode line separator is read as two broken lines (K21), and a
  key the task does not ask or a second record of a key is still scored
  for a CLI run (K22); pass 2 named neither.
- K12, closed for the three cases pass 2 named; K17 is one it did not
  name. (a) The mark: written only when `not reader.stub`
  (runs.py:515-520), after the trace check and just before
  `adapter.run`, with the budget `cap_budget` gave (runs.py:467-470:
  under a cap, what is left of it); removed after run.json
  (runs.py:611). `charged` (runs.py:1058-1074) reads run.json when it is
  there and the mark only when it is not (`_started`, 1077-1087, which
  refuses a mark without a number rather than count nothing); the check
  that a capped run never writes over a charged folder (runs.py:480-483)
  now refuses a folder that holds only a mark. (b) The lock: `run` wraps
  all of `_made` in `cap_lock(runs_dir)` for a run of arm R under a cap
  (runs.py:449-452), so it is held from `cap_budget` to run.json and the
  mark's removal; `cap_lock` (runs.py:1120-1137) takes `flock(LOCK_EX |
  LOCK_NB)` on `<runs>/.cap-lock` and refuses when it is held. Step 2:
  it holds between processes on ext4 and on drvfs, is released when the
  holder ends or is killed, and refuses a second hold in one process
  (which the gate check uses). `spent` and the round record read
  folders only, `run repeats` reads `*/run.json`: `.cap-lock` is
  skipped by all three. Two capped series in one folder can no longer
  run at once: a run of one is refused while a run of the other holds
  the lock, and each run reads all that was spent before it. (c) `runs.probe` refuses
  before `probe_targets` when `charged(runs_dir / name)` is not None
  (runs.py:720-724): a probe a model answered, or one stopped before its
  record. Two notes: `specfirst run probe` does not catch RunError
  (command.py:221-226), so the refusal reaches the person as a traceback
  (loud, nothing written in the folder of runs; every RunError of `run
  probe` was one before); and a run.json cut short by a kill while it
  was written makes `charged`, `spent` and `cap_budget` raise
  JSONDecodeError (step 1, E): loud, so the cap is not passed silently.
- K13, closed, but for the order of K19 and the way out of K18.
  `record.unpriced_line` (record.py:237-242) makes the line of
  `over_budget` (record.py:257-259) and the line `score_reasons`
  matches (runs.py:1228-1230): only that line becomes `unpriced`; "no
  limit or no figure in the record" stays `no_end`. Under a cap,
  `cap_budget` refuses while `unpriced_runs` names a charged run whose
  record names a model with no price (runs.py:1105-1118, 1144-1148); `run
  arm --cap` prints the refusal before the task is built
  (command.py:235-240, exit 2) and `runs.run` holds it again under the
  lock.
- K14, closed. The three plants: test_api.py
  `test_with_the_fallback_the_bound_is_the_larger_of_the_two_requests`
  (`preview` without and with `fallback="free_text"`: the larger bound,
  the same key), test_ledger.py
  `test_a_kept_ledger_of_another_version_is_not_whole` (versions
  `LEDGER - 1` and none) and test_api.py
  `test_a_round_record_counts_the_asks_of_an_api_run` (an API run with
  an ask, through `rounds.make`). Each fails on a mutation of the code
  it holds (step 5, M1 to M3; M3 is pass 2's own mutation of
  `Scorer.score`, `asked = set() if run.api else asks_of(...)`, which
  pass 2 could not run). The gate check "plants" holds the same three
  (the ledger at version 1 only). The state file says "but for two
  plants (K14)" since `8facc96`, as item 5 says; at `b5010e9` it still
  lists K11 to K14 as open, which is the track's to change after this
  pass.

Question 1, in short: a CLI run is no longer counted when its decisions
file is missing or does not parse, but one whose decisions name a key
the task does not ask, or a key twice, is (K22). A run of a model is no
longer lost to the cap when its record was never written, when two
capped runs start at once, or when a probe is made again; it still is
when it has no result event (charged USD 0, K17), and when the stop on
a model with no price is lifted the only way that works (moving the run
away, K18). No run is charged twice (below). No model with no price
passes as `no_end`; the reverse happens for a run over its turns,
seconds or USD (K19).

### Base's two checks

1. A run killed after run.json is written and before started.json is
   removed is counted once, at what its record says. `charged` returns
   from run.json whenever it is a file (runs.py:1066-1074), in both
   directions (a stub's run.json beside a mark is not charged); `spent`
   calls `charged` once per folder (runs.py:1094-1102); `unpriced_runs`
   reads run.json once per charged folder and skips a folder that has
   none (runs.py:1108-1110); `cap_budget` reads the two once each
   (runs.py:1144-1150); `runs.probe` calls `charged` once
   (runs.py:720). Step 1, E: the folder with run.json (USD 0.7) and a
   mark (USD 1.5) is charged 0.7, and three folders sum to 1.4, counted
   3; the unpriced one is named once. The plant
   (`test_a_run_whose_record_was_never_written_is_charged_at_its_budget`,
   folder R-d) passes at `b5010e9` and fails on M4, the mark read before
   run.json (step 5); gatemut.log has that mutation and a second (`spent`
   counting both files), each failing.
2. The four new checks of gate3a.py, read one by one:
   - "read back" (gate3a.py:492-519): three stub runs, the whole file,
     the last record cut to 30 characters, no file. Good: the whole run
     has no reason and `run score` scores it. Planted: the cut run's
     score is the refusal, the missing run's first reason is
     `not_read_back`, "out/decisions.jsonl is missing". With `_read_back`
     undone both are NOT FOUND (gatemut.log). The cut plant takes any
     reason (`if runs.no_score(...)`) and shows its words; it would
     hold for a wrong reason too, which no code here gives.
   - "cap" (gate3a.py:525-570): the stub behind a command of its own,
     which the harness takes for a model's reader (`Reader.stub` is
     false), under a cap of USD 5 and stopped by a mock of `kit_canaries`
     after the reader. Good: the mark with USD 1.5, no run.json, charged
     1.5, spent (1.5, 1.5, 1); the next run (repeat 2) leaves no mark and
     is charged its cost; no folder of repeat 3. Planted: the stopped
     run's folder refused under a cap; a run of repeat 3 while the check
     holds `cap_lock`; a probe over a planted probe record of a model
     (record unchanged). gatemut.log: each of five mutations (no mark,
     the mark not charged, the mark kept, no lock, the probe written
     over) makes it fail; step 5's M7 (a shared lock) fails its unit
     plant the same way.
   - "unpriced" (gate3a.py:576-596): a stub run whose plan's
     `model_usage` holds `claude-new-6`; good: its reasons are exactly
     [("unpriced", "no price for claude-new-6")]; planted: `cap_budget`
     over two planted records, one unpriced, refuses. Two mutations
     (gatemut.log) make it fail.
   - "plants" (gate3a.py:602-648): good: the bound with the fallback
     equals the fallback request's own and is above the plain one; a
     ledger of one API run has no problem; the round record of the API
     run counts its ask (given, gold, hits 1). Planted: a kept ledger of
     version 1; `asks_of` patched to nothing. The first "planted" line
     compares two outputs of the code as it is (the plain bound is below
     the fallback's), not a defect put in; the check still fails with the
     fallback's bound undone, through its good part (gatemut.log,
     "mutated preview").
   Each check's good part holds the fixed behaviour and fails with the
   fix undone (gatemut.log, 13 mutations, each "the check fails"); what
   the log prints of each mutated run agrees with the code. In the
   clean-clone gate read-3a of `b5010e9` (step 7)
   each of the four passes and prints each of its planted defects
   found.

Question 4, rule R5: step 5 confirms on archives what the track's logs
say of the worktree. The 13 plants of K11 to K13 fail on the src of
`8facc96` and pass at `b5010e9`; the three plants of K14 pass on
`8facc96` (they hold code that was there) and each fails on its own
mutation (M1 to M3); `9df8431`'s count (13 failed, 112 passed) is
the one step 5 finds. M4, M5, M7 and M8 show that the plants of base's
check 1, of a record made before, of the lock's exclusion and of the
count of `records` fail when that code is undone.

Question 5, what passed:
- The kept dry run: src/specfirst/harness/kept is unchanged; its record
  (record 2, `lines` 23, no `records`) gives no reason, reads
  `replayed`, is never charged (step 1, A), as at `8facc96`. The kept
  isolation probe probe-task-50024a8d7ca2 (record 1, no `purpose`, no
  decisions file) now gives `not_read_back` where it gave none; no code,
  test or gate scores it (`git grep`), and item 1 says a missing file
  shows (K20 for the commit message).
- A stub run of arm R writes no mark (`Reader.stub`, runs.py:515) and is
  never charged; its record gets `records`, and a stub plan whose
  decisions read back whole has no reason. The unit tests of the
  clean-clone gate read-3a pass at `b5010e9` (step 7: 2529 passed, the
  96 the gate deselects aside), so no stub run of a test relied on a
  decisions file that does not read back; the gates read-2a, read-1d,
  read-2c and read-2b of `b5010e9` had not finished (step 7).
- A scored API run: the API branch of `score_reasons` is unchanged, and
  `no_score` puts the API's own words in the parentheses, which are the
  words it printed before (step 1, B; test_repeats.py asserts them).
- The ledger: ledger.py unchanged; `scored` is `no_score is None`, and
  an API record gets no new reason.
- The round record of read-1d: rounds.py unchanged; it reads a CLI run's
  kind by `cli_failure`, not by `score_reasons`, and run folders only,
  so neither `records` nor `.cap-lock` reaches it (K20 for item 3).
- A record made before this change: with its decisions file there it
  reads as before (step 1, B; the case of `test_why_a_run_is_left_out`);
  without the file, or without a block of `outputs`, it now has
  `not_read_back`, as item 1 says.

Question 6: items 1, 4 (but its third point, K18) and 5 of the
amendment, docs/reader-api.md's paragraph (which leaves out "not
UTF-8", no false claim), CHANGELOG.md and `9df8431`'s message say what
the code does; item 2's order (K19), item 3's round record and
`b5010e9`'s "read as before" (K20) do not.

### New findings

#### K17 (not blocking): a run of a model with no result event is charged USD 0 under a cap

`record.cost` takes a run's cost from its `result` event only
(record.py:170-186), and `adapter.run` kills a reader at its time limit
(adapter.py:253-262), so a run stopped there has no result event, its
record says `cost.usd` 0.0, and `charged` returns that (runs.py:1074).
Step 6, through `runs.run` under a cap of USD 5: a run taken for a
model's, stopped at its 5 seconds, records `end.result` false and
`cost.usd` 0.0, is charged 0.0, and the next run gets its whole USD
1.5. Step 1, D: three such records are charged 0.0 each, `spent` is
(0.0, 0.0, 3), and under a cap of USD 25 the next run starts with USD
10, its arm's whole budget; each stopped run may have spent up to its
own `--max-budget-usd`. A CLI that ends with no result event for
another reason is charged the same. It is the case the mark answers (a
run whose cost is not known counts at the most it could have cost), but
with run.json written, so the mark is gone and the record's 0.0 counts;
decision 6's "charges every run ... that a model answered" holds with a
charge of nothing. The change did not make it (`charged` and `record.cost` are
`8facc96`'s here) and pass 2 did not name it. The kept dry run took 82
seconds of its 2,700, so a stop is rare, but a reader that hangs ends
there. Next to it: a folder that holds the mark and no run.json is
charged, but `run repeats` (`run_folders` reads `*/run.json`,
repeats.py:150) and the round record (`_record_of`, rounds.py:135-142)
do not list it, where decision 5 counts "every other run" left out by
reason.

Fix: in `charged`, a model's run whose record shows no result event
(`end.result` false) counts at its budget (`budget.usd`, in the record),
or at the usage its transcript's assistant events carry when that is
larger; plant a record with `end.result` false and `cost.usd` 0.0 that
is charged its budget. List a folder with a mark and no record in `run
repeats` as left out (for example `no_record`).

#### K18 (not blocking): a stop on a model with no price is lifted only by moving the run, and its cost, off the cap

`unpriced_runs` reads `cost.unpriced_models` as the record wrote it
when the run was made (runs.py:1105-1118), and `charged` reads its
`cost.usd` (runs.py:1074), which left that model's tokens out; neither
looks at `record.PRICES` again. So the first way out that item 4 of the
amendment ("until the price is added to `record.PRICES` (a change of
code) or the run is moved away", ADR-038.md:418-420) and the refusal
("add the price to specfirst.harness.record.PRICES, or move the run
away", runs.py:1146-1148) name lifts nothing. Step 4: R-b recorded
USD 1.6; with claude-new-6 priced, its tokens cost USD 3.2, `charged`
still says 1.6, and `cap_budget` refuses with the same words. Moved
away, `spent` falls from 3.2 to 1.6 and the next run starts: R-b's
whole USD 3.2 is off the cap, not only the part that had no price. The
stop itself is right: no run starts while a cost is not known.

Fix: in `unpriced_runs` name only the models `record.price` still
lacks, and in `charged` price the record's `cost.tokens_by_model` with
today's `PRICES` when the models it named are priced now (the record
stays as written); plant: with the price added (a monkeypatch of
`PRICES`) the stop is lifted and the run is charged its whole cost. Or
name only the way that works, and say that the run moved away leaves
the cap, so the cap must be lowered by its cost.

#### K19 (not blocking): `unpriced` comes before `no_end` for a run over its turns, seconds or USD

`over_budget` writes "no price for ..." before the lines of turns,
seconds and USD (record.py:257-266), and `score_reasons` keeps that
order (runs.py:1228-1230). For a run that ended with a result but over
its turns, seconds or USD and used a model with no price, the first
reason, the one `no_score` gives and `run repeats` counts, is
`unpriced`. Step 1, C: 40 turns of 30 and unpriced gives `unpriced`;
over USD too, the same. Item 2 of the amendment (ADR-038.md:385-386)
says "a run that did not end within its budget gives `no_end` first";
the plant has only a stopped run, whose `no_end` comes from `end`
(runs.py:1226-1227). The run is left out either way; only the reason it
is counted under differs.

Fix: put the `no_end` lines of `over_budget` ahead of `unpriced` in
`score_reasons`, and plant a run over its turns with a model of no price
in `test_why_a_run_is_left_out`; or write item 2 as the code is ("a run
with no result, an error result or a stop gives `no_end` first").

#### K20 (not blocking): claims the code does not back

- Item 3 of the amendment (ADR-038.md:395-400): "until then the content
  check refuses a round with such a run (loudly: no wrong record is
  written)". At `b5010e9`, as on main, the round record reads a CLI
  run's kind by `rounds.cli_failure` (rounds.py:188-202, 205-211), not
  by `runs.score_reasons`: a run whose decisions file is missing or does
  not parse is `invalid_output`, an unpriced run `over_budget`, both in
  `rounds.FAILURES` (step 1, F). No round is refused; it is recorded
  with such a run left out under those names. No count is wrong, but the
  sentence describes a state the code is not in, and holds only once the
  rounds track reads a CLI run's kind from `score_reasons`. Fix: say so
  in item 3.
- `b5010e9`'s message: "A record made before this has no count and is
  read as before." A record made before with no decisions file, or no
  block of `outputs`, now has `not_read_back` where it had no reason:
  the kept isolation probe probe-task-50024a8d7ca2 (record 1, no
  `purpose`) gives "not read back: no score (out/decisions.jsonl is
  missing)" where it gave none (step 1, A, on both trees). Item 1's own
  words ("only a missing file shows") are right, and nothing scores the
  kept probe; the message overstates. Fix: the report says so.
- The amendment's Consequences (ADR-038.md:439) and record.py's
  docstring put `records` in "a CLI run's record"; `_file_line` writes
  it for every arm, S and C too (runs.py:594). Harmless.

#### K21 (not blocking): a valid line with a Unicode line separator in a string is read as two broken lines

`outputs._lines` splits a file with `str.splitlines()` (outputs.py:53),
which also breaks at U+2028, U+2029 and U+0085; JSON lets these stand
unescaped in a string, and a model that copies a quote may write them
so. `_file_line` counts lines the same way (runs.py:621-622). Step 3: a
two-line decisions.jsonl whose first quote holds U+2028, each line JSON
when split at "\n", records `lines` 3 and `records` 1; `outputs.read`
keeps only the second record, and `_read_back` says "2 of 3 lines of
out/decisions.jsonl are not JSON objects". Before the amendment the
first record was lost and its decision took the house default; now the
run is left out, with words that miscount the file. Fix: split at "\n"
only (dropping a trailing "\r") in `_lines` and in `_file_line`'s count;
plant a quote with U+2028.

#### K22 (not blocking): a CLI run whose decisions name a key the task does not ask, or a key twice, is scored

ADR-037, decision 15 makes these two problems the failure
`invalid_output` of an API run (api.py:888-896,
`outputs.key_problems`, outputs.py:111-120) because they change which
decisions the scorer reads, and keeps the two readers comparable.
Nothing reads `key_problems` for a CLI run (`git grep`), and
`score_reasons` has no reason for them: a CLI record whose unit is
misspelt leaves the decision it answers on its house default, one of
two records of a key is scored, and `run repeats` counts the run. Not
K11 as pass 2 framed it, and the amendment claims nothing of it; it is
the other way a CLI run is still counted with a decision lost (question
1). Fix: count `outputs.key_problems` when the run is made and give a
CLI run a reason for it, with a plant; or decide in ADR-038 that a CLI
run is scored on them, and why the readers differ.

### The text correction of K18 to K20

Asked for by the base session after the section above. The correction
is not committed: it was read as `git diff -- docs/decisions/ADR-038.md`
in the worktree (HEAD `b5010e9`). Each changed sentence was held
against the code at `b5010e9`:

- Item 2 (K19): "a run that did not end (no result event, an error,
  stopped at its time limit) gives `no_end` first, but a run over its
  turns, seconds or USD that also used a model with no price gives
  `unpriced` first". This holds. `score_reasons` puts the `no_end` of
  `end` ahead of every line of `over_budget` (runs.py:1226-1230), and
  `over_budget` writes the line with no price before the lines of
  turns, seconds and USD (record.py:257-266). See step 1, C.
- Item 3 (K20): on main the round record files these runs under
  `invalid_output` and `over_budget`, both in `rounds.FAILURES`, and
  refuses no round. This holds (rounds.py:101-106, 188-211; step 1,
  F). One point is loose but not wrong: `cli_failure` gives the first
  kind of `CLI_FAILURES` that holds, so a run that also has command
  problems, a rewritten tool, a task problem, a sealed trace or a
  canary hit is filed under that kind instead. The sentence about the
  rounds track's amendment of ADR-039 is a plan of another track and
  cannot be checked at `b5010e9`.
- Item 4, third point (K18): the stop holds while the run is in the
  folder of runs; adding the price does not lift it, although the
  refusal says it does; moving the run away lifts it and takes the
  run's whole cost off the cap. This holds. `unpriced_runs` reads the
  record's `cost.unpriced_models` (runs.py:1105-1118), `charged` reads
  its `cost.usd` (runs.py:1074), and neither reads `record.PRICES`
  again; the refusal's words are runs.py:1146-1148. See step 4.
- Consequences (K20): `records` is in the record of every run that
  `runs.run` makes, arms S, C and R. This holds: `_file_line`
  (runs.py:594, 615-623) serves every arm, the probe included. "An API
  run's record has none" also holds: `api.run` writes its outputs
  with its own `_file_line`, which gives `lines` and `sha256` only
  (api.py:686-689, 978).
- Status: it names the correction, the base session's approval and a
  second amendment for the code of K17 to K22. It claims nothing about
  the code.

Two things the text-only correction leaves as they are, both
expected:
- record.py's docstring, which is code, still puts `records` in "the
  blocks of `outputs` of a CLI run" (record.py:49-50).
- The refusal in runs.py still offers adding the price as a way out.
  The ADR now says so.

The correction is ASCII with LF line ends. Nothing in it is still
wrong. The commit message's "read as before" is left to the report,
as the base session says.

### Verdict (pass 3)

K11 to K14 are closed in `b5010e9` as pass 2 described them: a CLI run
whose decisions file is missing, not UTF-8 or holds a line that is not
a JSON object has no score (`not_read_back`); a run of a model stopped
before its record is charged at its budget and never written over
under a cap; a second run under a cap in one folder of runs is refused
while the first holds it, between processes on a Windows drive too; a
probe a model answered is never written over; a model with no price
has a reason of its own and stops a capped series; and the three
missing plants are there. Base's check 1 holds: a folder with both
run.json and the mark is charged once, at its record. Each of the four
new gate checks passes in the clean-clone gate read-3a of `b5010e9`
and fails with its fix undone (gatemut.log; M4, M7 and M8 for the unit
plants of the same code). Rule R5 holds on archives: the 13 plants of
K11 to K13 fail on `8facc96`'s code, and the three of K14 pass there
and fail on M1 to M3 (M3 being pass 2's mutation, now run). Nothing
that passed is broken: the kept dry run, stub runs, a scored API run,
the ledger and the round record read as before, and the unit tests
pass in the gate (2529); the one record made before that reads
otherwise is the kept isolation probe, now `not_read_back`, which
nothing scores.

K17 to K22 are new and not blocking. K17 and K18 are what the cap still
does not see (a run with no result event charged USD 0; a stop on a
model with no price whose only working way out takes the run's cost
off the cap); they belong with K12 and K13, before a capped series runs
unattended, and the base session's hold on the owner's live round
should cover them. K19 and K20 are words (an order and three claims)
for the next text. K21 and K22 are what a CLI run's reading still
loses or mislays, best settled before the first live round.

signed

## Pass 4

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-11 (US Eastern; 2026-12-12 around 02:00 UTC).

Commits reviewed, on `track/read` at `3200620` against `c1ee7b5`
(origin/main: read-3a with its first amendment, signed in passes 1 to
3): `6725a31` (ADR-038, "Second amendment of read-3a (2026-12-11): the
review's findings K17 to K22"), `7db6981` (plants, tests only),
`bff373b` (item 4 widened to the canary scan and the binding of a kept
run), `3b2d079` (the fix of K17 to K22), `1620010` (plants of item 4)
and `3200620` (the fix of item 4); `git diff c1ee7b5..3200620`, 16
files. `c1ee7b5` is not an ancestor of `3200620`: it is main's merge of
`9bf9264`, the parent of `6725a31`, and `git diff --stat 9bf9264
c1ee7b5` is empty, so the diff is exactly the six commits. Every file
was read at its commit (`git show 3200620:<path>`), never from the
worktree. Probes and tests ran on trees of `git archive` under
/tmp/pass4 in WSL: `3200620`, `3b2d079`, `c1ee7b5`, `mix-c1ee7b5` and
`mix-3b2d079` (the src of the older commit with test_repeats.py,
test_canary_lines.py and test_harness.py of `3200620`), and `mut` (a
copy of `3200620` with one mutation at a time). The brief asks: (1)
does the code do what each item (1 to 6) of the second amendment says,
and close K17 to K22 as pass 3 described them; (2) item 4, the canary
scan; (3) the gate checks "read back", "cap" and "unpriced"; (4) rule
R5; (5) does the change break what passed; (6) do the ADR,
docs/reader-api.md, CHANGELOG.md, the backlog record and the six
commit messages claim only what the code does.

### Files read, SHA-256

At `3200620` (`git show 3200620:<path> | sha256sum`):

    83865f63bab6ab16d483ec14c2371d2327426b9d668a958222137c4304a2cc34  docs/decisions/ADR-038.md (the second amendment)
    917a4301d4a86f82217c7a4a8643de52cdc08ee166fdee860187f4c9c31e87ed  docs/reader-api.md (the diff)
    d6cfe3e75eb2e29ecebb900ab05be616cff7cf565228c8788273f7fab87601e0  CHANGELOG.md (the diff)
    340c5172169b29a2d3a83431fdecbb203b6992ef2b329eb6b0371e270c95af2e  standard/BACKLOG.yaml (i40.canary-escapes)
    19a7c8d03024ab43d1231e44e807a9768e6b5e9bf88fc969569b7a565d9a2de2  src/specfirst/harness/runs.py
    fbd51e0ad73e99d6c84753c9aa2259214bbc648ca4651e6031ee1d22f5173591  src/specfirst/harness/record.py
    a227e3342b450bf8164a89d4ce21514b166148ac236c4655e434b9c3b112e780  src/specfirst/harness/outputs.py
    9b59fb0bda8e1b22c7b864fa518a6253c644555ed757969eb02df3c46aed3a9e  src/specfirst/harness/pilot.py (the diff)
    ef961e5631b0536e86436acad4cb6ad1ae49482b784a1b6d2a51a7f5b33dbd73  src/specfirst/harness/repeats.py
    0a98d2c2cdc93d939d0e375f22e726048d7dc5b984314bcb66567981e77d777c  src/specfirst/harness/canary.py
    50072c23d3e8a46a106d6acdef9dc996e2f0038bd58d74b23b7df99984b94d4b  src/specfirst/harness/binding.py (kept_form, replay)
    baf52908fb8d4df013b645ca9763ed73eed0aa452122359b6d7fedbcfe2bab92  src/specfirst/harness/gate3a.py
    1c450fc41cb980a76ca3a317fc02218fc4afb2a4041f08d69e3ccc4b26dffb4c  src/specfirst/gates.py (the entry read-3a)
    734293347deac679dbb5fcf22700dfc3c3cfca4720a00b8dd7926cf3f062b362  tests/unit/test_repeats.py
    3ed7b77a47a49acc18875d2229a83a726ccbc42da571bf0d01298a98a35d0ee8  tests/unit/test_harness.py (the diff)
    80c6198ea688e75fab1c209acf49cad44e3b7d5ea7c9ca8507b9b3f263e0337a  tests/unit/test_canary_lines.py

Unchanged by the six commits, read where the change reaches them (the
same hashes as in pass 3):

    6f8ef162d79d83a1d8866abcbeb9f47b613310dae12a0fda479230dd31b57bd5  src/specfirst/harness/adapter.py (run, read_out)
    3c1e5b80e9eaf97c84753bcbb1aa77376258cf0c6003fcf9351c953c259b7c70  src/specfirst/score/rounds.py
    047c0b9bb74c06ed77849b64988dff552b4a183ba66dfc5f8c7969df02b4a16e  src/specfirst/harness/api.py
    635eb9796f63472163fb7d49810d8f93c9c51fa2684caf9c19179c1e60cbbbce  src/specfirst/harness/ledger.py

At `3200620`: docs/reports/read-3a.review.md,
`60cf78d86f5389358598748435ce1e90a038b49a26242ec0cd2e31ed9394e09b`
(passes 1 to 3), the same bytes as the worktree's file before this
section was added.

### Commands and output

No model was called, no key used, nothing spent; no gate and no test
that builds a kit was run here. Git ran in the worktree with Windows
git, read-only. Under WSL, scripts/env.sh of the worktree was sourced
for its Python only; every script set the tree's src first on the path
(PYTHONPATH, or `sys.path.insert` under `python -I`) and printed where
specfirst came from; SPECFIRST_CACHE and TMPDIR were folders of
/tmp/pass4. The scripts are in `<scratch>/pass4/`.

1. The track session's logs (`<scratch>`), read first:
   plants3.log ("start 2026-12-11T23:45:17Z at ?": 9 failed, 24
   passed: three cases of `test_why_a_run_is_left_out`, three tests of
   test_repeats.py, three of test_harness.py; it ran on the worktree
   before `7db6981` was committed at 23:56 UTC, without the plant of a
   run with no budget.usd); r5logs.log (on archives: test_repeats.py of
   `7db6981` on `c1ee7b5`'s code, 7 failed, 42 passed; test_canary_lines.py
   of `3200620` on `3b2d079`'s code, 5 failed, 1 passed);
   fix3check.log (ruff "All checks passed!", then the targeted tests
   "Terminated" while waiting for a slot); cc15.log and
   cc15-read-3a.out (the clean-clone gate read-3a of
   320062091e3868920abe2f84a2d0c9cf9a78aa4c: "2782 passed, 96
   deselected", 18 checks PASS, "GATE read-3a: PASS"); cc16.log (read-2a
   of the same commit: 19 checks PASS, among them "arm R, kept dry run"
   and "canary scan"); cc17.log (read-2c), cc18.log (read-2b) and
   cc19.log (read-1d): started, not ended when this was written (the
   last lines of cc17-read-2c.out are its resource checks, 02:00 UTC).

2. Git, condensed:

        git log --format='%h %p %s' -8 3200620
          3200620 1620010 ... / 1620010 3b2d079 ... / 3b2d079 bff373b ...
          bff373b 7db6981 ... / 7db6981 6725a31 ... / 6725a31 9bf9264 ...
        git merge-base c1ee7b5 3200620              -> 9bf9264...
        git log -1 --format='%h %p %s' c1ee7b5      -> c1ee7b5 cf80a27 9bf9264 Merge track/read ...
        git diff --stat 9bf9264 c1ee7b5             -> (empty)
        git diff --stat c1ee7b5..3200620            -> 16 files, 926 insertions, 65 deletions
        git diff --stat c1ee7b5..3200620 -- src/specfirst/harness/kept \
          src/specfirst/harness/replies src/specfirst/score standard/schemas PLAN.md \
          .github src/specfirst/harness/ledger.py src/specfirst/harness/api.py \
          src/specfirst/harness/adapter.py          -> (empty)
        git diff --stat 7db6981 3200620 -- tests/unit/test_harness.py \
          tests/unit/test_repeats.py                -> (empty)
        git grep -n splitlines 3200620 -- src/specfirst
          (in harness: api.py:691 bytes.splitlines; binding.py:252; canary.py:154;
           runs.py:201; gate.py, knowledge.py, leak.py, workflow.py, units.py,
           command.py; elsewhere: no reader of a run's files; see "Item 4")

3. `setup.sh`: `git archive` of the three commits (Windows git, into
   `<scratch>/pass4/`), each untarred into /tmp/pass4/<commit>; the
   two mix trees copied from them.

4. `r5.sh`, each tree as

        cd /tmp/pass4/<tree> && PYTHONPATH=/tmp/pass4/<tree>/src python -m pytest -q \
          -p no:cacheprovider -rf tests/unit/test_repeats.py tests/unit/test_canary_lines.py
        (then) ... tests/unit/test_harness.py -k \
          test_a_transcript_line_with_a_unicode_line_separator_is_one_event

   output:

        tree 3200620: specfirst from /tmp/pass4/3200620/src/...; 55 passed; 1 passed
        tree mix-c1ee7b5: 12 failed, 43 passed
          test_why_a_run_is_left_out[change23-no_end], [change24-no_end], [change25-keys]
          test_a_cli_run_with_no_result_event_is_charged_the_most_it_could_have_cost
          test_a_cli_run_with_no_result_event_and_no_budget_stops_a_capped_series
          test_a_folder_with_a_mark_and_no_record_is_listed_as_left_out
          test_a_price_added_after_the_run_lifts_the_stop_and_charges_the_whole_cost
          the five plants of test_canary_lines.py (the guard passed)
          test_harness.py: test_a_transcript_line_..._is_one_event: 1 failed
        tree mix-3b2d079: 5 failed, 50 passed (the five canary plants; every
          test_repeats.py test passed); test_harness.py light plant: 1 passed

5. `probes.sh`: `probe1.py` at `3200620` (records written by hand, no
   kit), condensed:

        A. K17, a CLI run with no result event (budget USD 1.5)
          no transcript: charged 1.5
          transcript with a line '[]': charged raises AttributeError: 'list' object has
            no attribute 'get'; cap_budget(25) raises the same
          a line 'null': raises AttributeError ('NoneType')
          a transcript cut mid-line (one message of 100,000 output tokens): charged 2.0
          `end` without the field result (stopped True): charged 0.0; score_reasons
            [('no_end', ...), ('not_read_back', ...)]
          asked claude-new-6, a message with no model: tokens
            {'claude-opus-5-5': {... 'output': 10 ...}}; _charge (1.5, [], False)
          provenance none: charged None; adapter stub, fresh: charged None
        B. K18 (R-1: cost.usd 5.0 and claude-new-6 tokens worth USD 2.5 once priced;
           R-2: no tokens_by_model; R-3: claude-new-6 and claude-new-7)
          no price yet: R-1, R-2, R-3 named
          claude-new-6 priced: ['R-2 used claude-new-6, which has no price',
            'R-3 used claude-new-7, which has no price']
          R-1 charged 5.0; R-2 charged 0.1
          cap_budget(25): "...: what it cost is not known, so the cap cannot be held; add
            the price to specfirst.harness.record.PRICES, or move the run away, which
            takes its whole cost off the cap"
        C. K22, score_reasons with key_problems ['decisions.jsonl:1: a second record of x (y)']
          CLI arm R: [('keys', ...)]   stub arm R: [('keys', ...)]
          arm S: []   arm C: []   API run (answers): []   probe: [('probe', ...)]
          a record with no key_problems field: []
        D. no_record (a mark in runs/R-x and in round/kit-1/R-y, no run.json)
          collect: [('R-y', 'no_record', 'fresh'), ('R-x', 'no_record', 'fresh')]
          lines: "left out: no_record 2; provenance fresh 2" (one line of its own)
          a mark cut short: collect raises JSONDecodeError; spent raises RunError
            ".../R-x/started.json: not the mark of a run (no budget_usd): ... move the
            folder away"

   `probe2.py`, the canary scan, at `3200620` and at `c1ee7b5` (a
   canary `pop.safety.rule "randomized and dosed" (adsl) for every
   arm`, as the plants use):

                                                         3200620  c1ee7b5
        1. two JSON records holding it, apart by
           LF / CRLF                                       1 / 1    1 / 1
           a lone CR, VT, FF, U+001C, U+001E                0        1
           U+0085, U+2028 (between the records)             0        1
        2. the canary in plain text, apart by LF, CR,
           U+2028                                           1        1
        3. a JSON document over 200,000 lines, nested
           100,000 deep, holding it                 RecursionError     1
           the same on one line                     RecursionError  RecursionError
        4. a transcript event that decodes, the canary
           only in its raw syntax ('"note": "..."')
           no separator in the line                         0        0
           U+2028 in another string of the line             0        1

6. `mutate.py` (`mut.sh`): one mutation at a time in a copy of
   `3200620`, then test_repeats.py and test_canary_lines.py (55 tests):

        MA runs._cost_now, K18: max(usd, priced) -> priced           55 passed
        MB record.transcript_tokens: no key by message id            1 failed (K17 test)
        MC runs._no_result: `is False` -> `is None`                  2 failed (K17, no budget)
        MD canary.strings_of: no raw text                            1 failed (the guard)
        ME runs._cost_now: no_budget = False                         1 failed (no budget)
        MF runs._cost_now: lacking = the models as recorded          1 failed (K18 test)
        MG runs._cost_now: no transcript term                        1 failed (K17 test)
        MH canary.strings_of: no whole-file decode                   1 failed (JSON over lines)

7. `gateparts.py`: the parts of the gate read-3a that build no kit,
   at `3200620` and with the fix undone in-process:

        _canary_scan: hits 1, 1, 1, 1; its three mutations found; returns True
        _canary_scan with scan_transcript and scan_files of 3b2d079: hits 0, 0, 0, 1;
          returns False
        _priced_later: refused, then with the price "unpriced [], charged 2.2 (USD 2.2
          in all), refused None"; its mutation found; returns True
        _priced_later with runs._cost_now giving the record's figures as written (the
          code of c1ee7b5): "unpriced ['R-later used claude-new-6, ...'], charged 0.2";
          returns False

8. `checks.py` at `3200620`:

        backlog.problems: []
        i40.canary-escapes: issue 40, layer code, kind "extend a check", status open, ADR-038
        src/specfirst/harness/kept: 12 files; U+2028, U+2029, U+0085, CR, VT, FF, U+001C
          to U+001E raw: none; the escapes of the three: none (an escaped \r in
          the probe's run.json and transcript)
        src/specfirst/harness/replies: 1 file; none raw, none escaped
        the 16 changed files: ASCII, no CR, a final LF

### K17 to K22 at 3200620

- K17 (item 1). `charged` goes through `_charge` and `_cost_now`
  (runs.py:1059-1129): a fresh or unknown run of arm R by claude-code
  whose `end.result` is false counts at the largest of `budget.usd`,
  its transcript's assistant messages priced at PRICES (each message
  once by its id: `record.transcript_tokens`, `record.priced`) and its
  `cost.usd`. A run stopped with no transcript is charged 1.5; with one
  message of 100,000 output tokens, 2.0, also when the last line is cut
  (step 5, A). A model of the transcript with no price, or no
  `budget.usd`, makes `unpriced_runs` name the run and `cap_budget`
  refuse, the second with "move the run away" only (unit tests; gate
  "cap"). So a CLI run with no result event is no longer charged less
  than its budget or its transcript's cost, and one with no budget.usd
  does not let a capped series go on. The record stays as written. An
  API run is charged as before. Two edges, neither a run `runs.run`
  writes: an `end` without the field `result` is charged its
  `cost.usd`, while `score_reasons` calls it `no_end` (`is False`,
  runs.py:1093, as item 1 says); a result event that carries no usage
  is still charged what it carries. A line of the transcript that is
  JSON but not an object stops `charged` (K24). The mark: `run repeats`
  lists a folder with started.json and no run.json as `no_record`,
  under a folder of runs and a round's folder, on a line of its own
  (step 5, D); the round record does not, as item 1 says.
- K18 (item 2). `unpriced_runs` names only the models `record.price`
  still lacks; `charged` prices such a record's `cost.tokens_by_model`
  at the checkout's PRICES (no clock; cache writes at the one-hour
  price) once all its models are priced, never below `cost.usd` (step
  5, B: 5.0 kept where its tokens now cost 2.5). With two models and
  one priced, the stop holds and names the other. The refusal names
  both ways out, and that moving the run takes its whole cost off the
  cap. The floor has no plant (K25). A record without
  `tokens_by_model` stays named as having no price after the price is
  added (R-2); `record.cost` always writes it, so only a record made by
  hand reads so.
- K19 (item 3). `_budget_reasons` (runs.py:1305-1310) gives every
  `no_end` line of `over_budget` before the `unpriced` one, after the
  `no_end` of `end`: over its turns or USD with a model of no price
  gives `no_end` (unit plants; gate "unpriced").
- K20 (item 6). record.py's docstring puts `records` and
  `key_problems` in the record of every run `runs.run` makes; the
  refusal names both ways out as they work, and only the move when no
  model lacks a price.
- K21 (item 4). `outputs.split_lines` splits at "\n" and drops a
  trailing "\r"; it is used by `outputs._lines` (so `read`,
  `records_read`, `key_problems`), `runs._file_line`, `pilot.records_of`,
  `runs.tool_writes`, `runs.transcript_events`, the cost of K17,
  `canary.scan_transcript`, `canary.strings_of`, `binding.kept_form`
  and `binding.replay`. The adapter writes the transcript by lines of
  b"\n" (adapter.py:230-243), so its events and these readers agree.
  A file of records apart by a lone CR or another break now reads as
  one line that is not JSON: `not_read_back`, no score, where
  `str.splitlines` read it; that fails closed.
- K22 (item 5). `_made` writes `key_problems`
  (`outputs.key_problems`) for every run (runs.py:602), and
  `score_reasons` gives `keys` inside the branch of a run of arm R that
  is not an API run (runs.py:1297-1298). Step 5, C: `keys` for a CLI
  run of arm R and for a stub's run of arm R (the CLI reader's stand-in,
  as for `no_end`), none for arms S and C, an API run (its key
  problems are its failure), the probe (`probe` first) or a record
  with no field (read as before).

### Item 4: the canary scan

- A canary holding a quote, in a transcript event or an out/*.jsonl
  line that also holds U+2028, U+2029 and U+0085, gives its hit at
  `3200620` and none at `3b2d079` (r5.sh: the plants; step 7: the gate
  part with the old scan gives hits 0, 0, 0, 1). One in a JSON file
  written over several lines gives its hit (`_whole`).
- Every workspace file is still scanned as raw text: `strings_of`
  starts with the text (canary.py:248), and MD (no raw text) fails the
  guard. A transcript line is read raw only when it does not decode
  (canary.py:209-213), as before the change; the module docstring's "a
  file is read as raw text, always" (canary.py:24-25) is true of a
  workspace's files only (K26).
- The change can lose a hit the old scan found (K23): a file of JSON
  records apart by a break other than LF or CRLF, a transcript event
  with U+2028 whose canary stands in its raw syntax, and a JSON
  document over many lines nested past the recursion limit, which now
  raises. So "a file that does not decode as JSON is scanned as
  before; decoding only adds what the raw text hides" (ADR-038.md:
  543-546) does not hold for those files; it holds for every file whose
  lines are apart by LF or CRLF and that is not nested so deep.
- `str.splitlines` where a run's files are read, in the six modules:
  none is left on a run's JSON lines. What is left: api.py:691,
  `bytes.splitlines` for the `lines` of an API run's own output files,
  which breaks at "\n", "\r" and "\r\n" only (U+2028 and its kin are
  several bytes in UTF-8), and json.dumps writes no raw CR: does not
  matter. binding.py:252 counts the lines of a Bash result's decoded
  text that start with the answer of `specfirst ask`, when a kept run
  is replayed: a U+2028 before such a line would add one, and the
  replay would name a mismatch (fails closed; the kept run holds none):
  does not matter now. canary.py:154 (`drawn`) splits the protected
  sources a canary is drawn from, not a run's files. Elsewhere,
  oracle.py:61 and score/command.py:39 iterate a file object (breaks at
  "\n", "\r", "\r\n", not U+2028), progress.py:281 reads the saved
  answers of the GitHub API, leak.py:85 a kit's gold, and
  edit/rebuild.py:1326 a person's changes: none reads a run's files by
  `str.splitlines`.
- The kept dry run and the kept replies hold none of the three
  characters, raw or escaped (step 8), as item 4 says; read-2a's check
  "arm R, kept dry run" passed on `3200620` with the fixed scan (cc16).
  Read-2c, which scans the kept replies, had not ended (step 1).

### The gate checks, rule R5, what passed, the claims

- Question 3. Each new part of "read back", "cap" and "unpriced"
  (gate3a.py:543-656, 707-779, 805-816) plants a real defect, the old
  code or a fix taken out: `str.splitlines` for `outputs.split_lines`
  (lines 24, records 22, no write seen), a scan without the whole-file
  decode or without the raw text, an `outputs.key_problems` that finds
  none, a `_no_result` that is false (charged 0.0 and 0.0, refused
  None), a `record.priced` that prices nothing (charged 0.2), the old
  order of `_budget_reasons`. Each "good" part holds the fixed
  behaviour: whole lines and records and a score; the Write seen; hits
  (1, 1, 1, 1); `keys` first; a stopped run charged 1.5 and a long
  transcript 2.0 (one message by id; MB would give 4.0); a refusal on
  no budget.usd; the price lifting the stop and charging 2.2; `no_end`
  first. With the fix undone each check fails: shown here for
  `_canary_scan` and `_priced_later` (step 7); for the parts that build
  a kit (`_separators`, `_keys`, the stopped run of `_no_result_event`)
  their mutations stand for the old code (the same functions replaced),
  and cc15-read-3a.out shows each found. The description of "read
  back" in gates.py does not name its canary part (K26).
- Question 4, rule R5. Run here on archives: every plant of
  test_repeats.py and test_canary_lines.py, and the transcript plant of
  test_harness.py, fails on the code before its fix, and the guards
  pass (step 4); 7db6981's "10 failed" is these 7, the transcript
  plant and the two test_harness.py plants that build a kit. Those two
  (U+2028 read back whole; keys) were not run here; their only
  evidence is plants3.log, on the worktree before the commit, whose
  failing lines (428, 448, 470) are those of the file at `7db6981`,
  unchanged to `3200620`. My mutations: MB, MC, MD, ME, MF, MG and MH
  each fail a plant; MA, the floor of item 2, fails none (K25).
- Question 5. `git diff` over kept/, replies/, score/ (rounds.py),
  ledger.py, api.py, adapter.py, standard/schemas, PLAN.md and .github
  is empty. The clean-clone gate read-3a of `3200620` passed its 18
  checks with 2782 unit tests (the tests of stub runs of arm R, API
  runs, the ledger and the round record among them; its log shows a
  fresh API record "passed True" and "round repeats (live): ... scored
  12 of 12 runs"); read-2a passed its 19 (the stub reader, the kept dry
  run). A record made before has no
  `key_problems` and gives no `keys` (step 5, C). `backlog.problems`
  is empty (step 8). The round record of read-1d is unchanged and does
  not know `keys` or `no_record` (item 5): a CLI run with a key problem
  has `problems`, so `cli_failure` files it `invalid_output`, a
  failure, and `find_runs` skips a folder with a mark only. Read-1d's,
  read-2b's and read-2c's gates had not ended.
- Question 6. CHANGELOG.md and the backlog record claim what the code
  does. ADR-038's items 1, 2, 3, 5 and 6 match the code but for the
  rule of item 5 (K26); item 4's sentence on files that do not decode
  overstates (K23). docs/reader-api.md: as item 5 (K26). The messages:
  `3b2d079`'s and `1620010`'s hold; `3200620`'s "a file that does not
  decode is read as raw text, as before" as item 4 (K23); `7db6981`'s
  counts are loose (K26).

### New findings

#### K23 (not blocking): the canary scan can lose a hit the old scan found

`canary.strings_of` decodes the lines of `outputs.split_lines` only
(canary.py:249-253), and `scan_transcript` reads a line raw only when
it does not decode (canary.py:209-213). The scan of `c1ee7b5` decoded
the lines of `str.splitlines` and read raw every piece that did not
decode. Step 5, `probe2.py`:
- two JSON records holding a canary with a quote, apart by a lone CR,
  VT, FF, U+001C, U+001E, U+0085 or U+2028: 1 hit at `c1ee7b5`, 0 at
  `3200620` (neither the file whole nor its one line decodes, and the
  raw text holds the quote escaped);
- a transcript event with U+2028 in one string and the canary in the
  event's own raw syntax (`"note": "..."`): 1 hit before, 0 now;
- a JSON document of 200,000 lines nested 100,000 deep: its hit before,
  RecursionError now (`_whole`, canary.py:257-263, catches
  JSONDecodeError only); in `runs._made` that stops a run of a model
  before its record (the mark stays: charged at its budget, no score),
  loud.
Each needs what no tool writes (records apart by a break that is not
LF, a canary of the CLI's own compact syntax, a nesting no reader
writes), so none is likely; but each contradicts item 4's "a file that
does not decode as JSON is scanned as before; decoding only adds what
the raw text hides" (ADR-038.md:543-546) and `3200620`'s message, and
the canary scan is the check of what reached a run. Fix: in
`strings_of`, decode the lines of both splits (decoding only adds
strings, so the union holds every hit of either scan); in
`scan_transcript`, scan the raw line as well as its strings (which
also makes the docstring's "raw text, always" true of the transcript);
catch RecursionError with JSONDecodeError in `_whole` and in the line
decode. Plant: two records apart by a lone CR holding the canary; an
event with U+2028 and the canary in its raw syntax; a deep document.

#### K24 (not blocking): a transcript line that is JSON but not an object stops `charged`

`record.transcript_tokens` calls `event.get("type")` before it checks
that the event is a dict (record.py:232-233); `tool_writes` and
`transcript_events` check (runs.py:349, 913-915). For a CLI run with
no result event `charged` reads the transcript (runs.py:1119-1123), so
a line `[]` or `null` raises AttributeError in `charged`, `spent`,
`unpriced_runs` and `cap_budget` (step 5, A): `run arm --cap`
(runs.py:468) and `run probe` (runs.py:721), whose folder holds such a
run, stop with a traceback. The CLI writes objects only, and a line cut
short is skipped and charged right, so it is loud and unlikely, not
wrong. Next to it, `repeats.no_record` (repeats.py:174) raises
JSONDecodeError on a mark cut short where `_started` gives a RunError
that names the folder (step 5, D), so `run repeats` stops with a
traceback. Fix: `if not isinstance(event, dict): continue` in
`transcript_tokens`; read the mark in `no_record` as `_started` does,
or list it as `no_record` with the words "the mark does not parse".

#### K25 (not blocking): the floor of item 2 has no plant

Item 2 says `charged` "never charges less than its `cost.usd`"
(ADR-038.md:509-510), and the code holds it (runs.py:1115; step 5, B:
cost.usd 5.0, its tokens now 2.5, charged 5.0). Mutation MA (`usd =
record.priced(by_model)[0]`) passes all 55 tests of test_repeats.py and
test_canary_lines.py (step 6), and the gate's `_priced_later` uses a
run whose whole cost is above its record's, so it would pass too. Rule
R5 leaves the claim unchecked. Fix: in the K18 plant, a record whose
`cost.usd` is above what its tokens cost at today's PRICES is charged
its `cost.usd`.

#### K26 (not blocking): words

- Item 5 (ADR-038.md:563-566) and docs/reader-api.md:88-91: "no round
  record is written from a run made after this" is a rule the code
  does not hold. rounds.py is unchanged: `find_runs` leaves a folder
  with a mark and no run.json out without a word, and a CLI run with a
  key problem is filed `invalid_output` (its `problems`), a failure as
  for an API run. No count of a run is wrong, but a `no_record` run
  would be missing from a round record silently. Fix: say who holds
  the rule until the rounds track's change (the owner and the base
  session, not a check), or have `round record` refuse a folder with
  started.json and no run.json, and a record with `key_problems`, until
  then.
- gates.py:1992-1994, the check "read back": its description does not
  name its canary part (known to the track session); gate3a.py:448-467
  does. Fix: add "a canary holding a quote, decoded" to it.
- canary.py:24-25, "A file is read as raw text, always": true of a
  workspace's files; a transcript line that decodes is read decoded
  only (canary.py:209-213). Fix: say so, or scan the raw line too
  (K23).
- record.py:221-225, `transcript_tokens`: "one with no model is the
  model asked for"; the code takes `record.MODEL` (record.py:242), not
  the record's `reader.model`: a run asked for claude-new-6 whose
  message names no model is priced as claude-opus-5-5 and not named
  unknown (step 5, A). The CLI names the model in every message, and
  the budget bounds the charge. Fix: pass the model asked, or say "the
  default model".
- `7db6981`'s message: "the 24 cases already there" were 23 (24 with
  the guard, in plants3.log); and its "a transcript whose lines hold
  U+2028, U+2029 and U+0085", like the ADR's list of plants
  (ADR-038.md:579-580), fits the unit plant only in part: its
  transcript holds U+2028 and U+2029, not U+0085 (the gate's holds all
  three).

### Verdict (pass 4)

K17 to K22 are closed in `3200620` as pass 3 described them: a CLI run
with no result event is charged the largest of its budget, its
transcript's cost and its record's figure, and one with no budget.usd
or a model of the transcript with no price stops a capped series; a
price added later lifts the stop and charges the whole cost at the
checkout's PRICES, never below `cost.usd`; every `no_end` comes before
`unpriced`; the words of K20 are mended; a run's JSON lines are split
at line feeds only wherever outputs, runs, pilot, canary and binding
read them; a CLI run of arm R with a key not asked or a key twice has
no score (`keys`), and no other run gets that reason; `run repeats`
lists a folder with a mark and no record as `no_record`. Item 4 holds
for what it was written for: a canary holding a quote in a line with
U+2028 and kin, or in a JSON file over several lines, is found, and
every workspace file is still read raw. The gate checks "read back",
"cap" and "unpriced" hold real plants and fail with each fix undone
(shown here for the parts that build no kit); rule R5 holds on
archives for every plant that builds no kit, and the log of the two
that do is consistent with their file. Nothing that passed is broken:
the kept dry run, the kept replies, rounds.py and the ledger are
unchanged, the clean-clone gates read-3a (18 checks, 2782 unit tests)
and read-2a (19 checks, the kept dry run with the fixed scan) of
`3200620` passed, a record made before reads as before, and the
backlog check is clean. The gates read-2c (the kept replies under the
fixed scan), read-2b and read-1d of `3200620` had not ended when this
was written.

K23 to K26 are new and not blocking. K23 is the one to settle before
the first live round: the line split of item 4 lost hits the old scan
had in narrow cases, which a union of the two splits and a raw scan of
each transcript line restore at no cost. K24 is robustness (loud
stops on input no CLI writes), K25 a plant for a claim that holds, and
K26 words, among them item 5's rule, which no code holds.

signed

### The fixes of K23 to K26 at ac6af25

Reviewer: the same agent as pass 4, asked by the base session to check
the fixes of its findings. Date: 2026-12-11 (US Eastern; 2026-12-12
around 02:20 UTC).

Commits: `80c7fd1` (pass 4 committed: its last 514 lines are the
section as written here, SHA-256 cdb399bb...), `b074014` (plants, tests
only: tests/unit/test_canary_lines.py, tests/unit/test_repeats.py) and
`ac6af25` (the fix: canary.py, record.py, repeats.py, runs.py,
gate3a.py, gates.py, docs/reader-api.md, CHANGELOG.md); `git diff
3200620..ac6af25`, 11 files, one of them this report. The tests at
`ac6af25` are those of `b074014` (`git diff --stat b074014 ac6af25 --
tests/` is empty). Every file was read at its commit. Probes and tests
ran on trees of `git archive` under /tmp/pass4b in WSL: `ac6af25`,
`3200620`, `c1ee7b5`, `mix-3200620` and `mix-c1ee7b5` (the src of the
older commit with the two test files of `ac6af25`), and `mut` (a copy
of `ac6af25` with mutation MA); all were removed after. No model, no
key, no spend; no gate and no test that builds a kit was run. The
scripts are in `<scratch>/pass4b/`.

At `ac6af25` (`git show ac6af25:<path> | sha256sum`):

    a60b8bf59901d1a7203a3f1f8fbd6a725e887074b52775555905571e3fa54ae8  src/specfirst/harness/canary.py
    deb993f30b41a95d9c4cf290358315a904719d658a8c4a9ece4aea545a10ab51  src/specfirst/harness/record.py
    8ecce9dd44a93df962e0f2ca22898ab33e00df1fdaed967626a38e7b30f0a279  src/specfirst/harness/repeats.py
    9b69f74c0cf61a41fed9dd06b5c6cb7e6dae48b29110fabd644ef1a9b4f7b867  src/specfirst/harness/runs.py
    8dc2065fef1fa33e03085c31dbae10cbd3855d24a2988307e82302147a1f830a  src/specfirst/harness/gate3a.py
    301585a9dc5049aeb0c55ed7ee01845f85df5a28a812c5b6f054f2233b2aaa08  src/specfirst/gates.py
    e102fee8659529158d2b0875c2296ed120196799783317c8b6e80812e0192f23  docs/reader-api.md
    d0415ab8d21396582bcca02109890451d3f240b72a59eb1c539a220c8d322330  CHANGELOG.md
    e01ccca4e3c4286adb7115a2267319a18963acd7983218d1d32f2c0358a1ece9  tests/unit/test_canary_lines.py
    d0870d77c550c4072b45d6c894a60cad670bb5e03934d36616c76e4b6ffd9fa8  tests/unit/test_repeats.py

Commands and output, condensed:

1. The track session's logs (`<scratch>`): plants4.log (the six plants
   on `3200620`: "4 failed, 2 passed"; the K23 plants on `c1ee7b5`: 3
   passed; the K25 plant under MA on `3200620`: "assert 0.02 == 3.0";
   ruff "All checks passed!"); deep4.log (Python 3.12.3, recursion
   limit 1000; the deep plant at depth 100000: fails on `3200620` with
   RecursionError, passes on `c1ee7b5`); light5.log (in the worktree at
   `ac6af25`: ruff clean; the two test files 61 passed; `_canary_scan`
   and `_priced_later` PASS with each mutation found; its backlog call
   failed with a TypeError of the call itself, `problems()` takes
   `root`). The gates of `3200620`: read-2c PASS (cc17.log, 02:08 UTC,
   its "replay" of the kept round among its checks); read-2b and read-1d
   ended with exit 143 at 02:06 (stopped, no result). The gates of
   `ac6af25` (cc20 to cc23: read-3a, read-2a, read-2c, read-2b) started
   at 02:12 and had not ended at 02:19.

2. `r5.sh`:

        ac6af25: specfirst from /tmp/pass4b/ac6af25/src/...; the two files: 61 passed
        the six plants on mix-3200620, together: 5 failed, 1 passed (K25's passes)
          split_another_way, raw_json_of_a_transcript_event, nested_too_deep,
          json_but_not_an_object, mark_cut_short
        the deep plant alone: 1 failed; after a test of test_repeats.py: failed;
          with both whole files: 5 failed, 56 passed
        the K23 plants on mix-c1ee7b5: 3 passed

3. `probes.sh` at `ac6af25` (my cases of pass 4), condensed:

        probe2, two JSON records with a quoted canary apart by
          LF, CRLF, CR, VT, FF, U+001C, U+001E, U+0085, U+2028     1 each (c1ee7b5: 1 each)
          a document over 200,000 lines nested 100,000 deep         1 (c1ee7b5: 1)
          a transcript event, the canary only in its raw syntax:
            no separator 1 (c1ee7b5: 0); U+2028 elsewhere 1 (c1ee7b5: 1)
        probe1, A: a run with no result event and a line '[]' or 'null': charged 2.0,
          cap_budget None; D: a mark cut short: collect lists it; spent raises RunError
        probe4, K24: lines [] null 3 "text" and one message: charged 2.0, cap_budget
          USD 10.0; a mark cut short, not UTF-8, or a list: ('R-x', 'no_record');
          spent raises RunError ("not the mark of a run ... move the folder away")
        probe4, K25: cost.usd 3.0, its tokens now worth 0.02: charged 3.0
        mutation MA (`_repriced` returns the priced tokens only): 1 failed
          (test_a_run_priced_again_is_never_charged_less_than_its_recorded_cost:
          assert 0.02 == 3.0), 60 passed

   `probe3`: (1) one line, a quoted canary in a JSON string at the
   bottom of d brackets, in a file and in a transcript event:

        depth   500, 900, 950: decodes, walked; c1ee7b5 / 3200620 / ac6af25: 1 / 1 / 1
        depth  1000 to 8000: json.loads decodes it, json_strings raises RecursionError;
                              RecursionError / RecursionError / 0
        depth 20000: json.loads raises RecursionError;  RecursionError / RecursionError / 0

   (2) 4000 random texts of JSON records, events, raw canaries,
   broken JSON and every line boundary, scanned as a file and as a
   transcript by `c1ee7b5` and `ac6af25`, with five canaries (a quote, a
   gold record's JSON, plain, a backslash, a combining accent): hits of
   `c1ee7b5` lost at `ac6af25`: 0; `ac6af25` finds more in 29 files and
   721 transcripts; neither scan raised.

   `probe4`, the gate's parts: `_canary_scan` at `ac6af25`: hits 1 in
   each of the seven, its six mutations found, True; with
   `scan_transcript` and `scan_files` of `3200620`: hits 1, 0, 1, 1, 1,
   0, RecursionError, False. `_priced_later`: "a run of cost.usd 3.0
   whose tokens by model now price at USD 0.02: charged 3.0"; "a
   runs._repriced with no floor at cost.usd: found (charged 0.02)"; True.

4. `checks.sh` at `ac6af25`: `backlog.problems` [] ; the ten changed
   files and the review: ASCII, no CR, a final LF.

(a) K23, K24 and K25 are closed as pass 4 described them. K23: my three
cases give their hits again (records apart by any of eight breaks; the
raw syntax of a transcript event, now also without a separator; the
deep document over many lines), through `event_strings` (a transcript
line raw, decoded, and its pieces decoded), `_pieces` (lines split both
ways) and `_decoded` (RecursionError caught). K24: `transcript_tokens`
passes over a line that is not an object, so `charged` and `cap_budget`
read past it; `no_record` lists a folder whose mark is cut short, not
UTF-8 or not an object, while `spent` still refuses on such a mark, as
it should (its cost is not known). K25: the floor is `runs._repriced`,
and MA now fails a plant.

(b) No hit that `c1ee7b5` found is missed at `ac6af25`, for a file or a
transcript. A file is read as [raw text, the whole decoded, every line
of both splits decoded] (`strings_of`), a superset of `c1ee7b5`'s [raw
text, every `str.splitlines` line decoded]: the one line skipped is the
text without its final CR and LF, whose decoding is the whole's. A
transcript line split at LF is read raw, decoded, and in pieces at
every `str.splitlines` boundary, decoded; every such boundary is
whitespace to `str.split`, so after the blanks are collapsed each
piece's raw text stands inside the line's, and `c1ee7b5`'s reading of a
piece (decoded, or raw when it does not decode) is covered. The 4000
random texts, each scanned both ways, agree (0 lost). The one change in
kind is where `c1ee7b5` stopped with RecursionError: that was no hit,
and it is K27.
Item 4's "decoding only adds what the raw text hides" now holds for a
transcript too. Read the other way, the scan finds more than before
(the raw text of every transcript line): read-2a's check of the kept
dry run under it had not ended.

(c) Rule R5 holds: on `3200620`'s code the five plants of K23 and K24
fail and K25's passes, as `b074014` says; K25's fails under MA, on
`3200620` (plants4.log) and on `ac6af25` (here); the three K23 plants
pass on `c1ee7b5`. plants4.log counts the deep plant among the passed
on `3200620`; deep4.log and every order run here fail it with the file
as committed (its hash is in plants4's copy too). I could not reproduce
that pass; a document shallower than the decoder's limit (about 8000
here) would end at the bare middle line in a JSONDecodeError, which
`3200620` catches, so plants4 may have run an earlier, shallower plant.
deep4.log and this run are the evidence.

(d) Each planted defect of the gate's canary part is real: each new
mutation is `3200620`'s code for its part (a decodable transcript line
read without its raw text; lines split at LF only; a decoder that lets
RecursionError through), and each changes only its own hit (light5.log
and here). With `3200620`'s scan the part gives 0 for the raw syntax
and for the records split at U+2028 and RecursionError for deep.json,
and returns False: it would not pass with the fix undone.
`_priced_later`'s new plant is real (MA) and its good part holds the
floor (3.0). The deep.json plant's middle line is bare text, so that
document never decodes: it plants the decoder's RecursionError, not the
walk's (K27).

(e) The words hold: gates.py's two descriptions; canary.py's and
record.py's docstrings; docs/reader-api.md (on main `find_runs` passes
over a child folder with no run.json, rounds.py:145-160, and
`cli_failure` files a run whose only problem is a key `invalid_output`,
rounds.py:188-202); CHANGELOG.md; `b074014`'s message (each count
checked) and `ac6af25`'s, which corrects `7db6981`'s two counts as pass
4 found them. One phrase overstates what the code does: "nests deeper
than the decoder goes" (canary.py:32-33, 283-284, and `ac6af25`'s
message); see K27.

(f) One new finding.

#### K27 (not blocking): a document the decoder takes but too deep to walk is read as raw text only, silently

`_decoded` (canary.py:281-288) catches RecursionError around both
`json.loads` and the recursive walk `json_strings` (canary.py:195-204).
Here `json.loads` takes a line nested up to 8000 deep, but
`json_strings` raises from about 1000 (probe3, 1). A quoted canary in a
string at the bottom of such a line, in a workspace file or in a
transcript event (a tool's input object is the reader's to shape):
`c1ee7b5` and `3200620` stopped with RecursionError (in `runs._made`
the run of a model then had no record: charged at its budget, no
score), `ac6af25` finds nothing and goes on. A loud stop became a
silent miss; beyond the decoder's limit (depth 20000) the same. It is
no hit `c1ee7b5` found, so (b) holds, and it needs a reader that nests
a gold line a thousand deep, so it is unlikely, of a kind with
i40.canary-escapes. Fix: walk the decoded value with an explicit stack,
so that every document the decoder takes gives all its strings, and
catch RecursionError around `json.loads` only (or count a document that
cannot be read as a problem of the run); say "deeper than the decoder
goes" only of what `json.loads` refuses. Plant: a line nested 2000 deep
with the quoted canary in its innermost string, found.

Verdict (the fixes): K23, K24 and K25 are closed at `ac6af25` as
described, each with a plant that fails on `3200620` (K25's under MA)
and a gate part that fails with its fix undone; the scan finds every
hit `c1ee7b5`'s found, for files and transcripts; K26's words and the
two new messages claim what the code does, but for the phrase of K27.
K27 is new and not blocking. The clean-clone gates of `ac6af25` had not
ended when this was written; read-2a's check of the kept dry run is the
one that shows whether the wider transcript scan stays clean on it.

signed

### The fix of K27 at b80a769

Reviewer: the same agent as pass 4. Date: 2026-12-11 (US Eastern;
2026-12-12 around 02:30 UTC). Commits: `afd35e3` (the plant, tests
only: tests/unit/test_canary_lines.py) and `b80a769` (the fix:
canary.py, gate3a.py); `git diff ac6af25..b80a769`, 3 files, read at
the commits. Trees of `git archive` under /tmp/pass4c in WSL:
`b80a769`, `ac6af25`, `3200620`, `c1ee7b5`, and three mix trees (the src
of an older commit with test_canary_lines.py of `b80a769`); removed
after. No model, no key, no spend, no gate, no test that builds a kit.
The scripts are in `<scratch>/pass4c/`.

At `b80a769` (`git show b80a769:<path> | sha256sum`), each ASCII with
LF line ends:

    1fd8bc89b47a76410d4a9027644b126c75936f58a5be3c5625086b7fda9f8b9b  src/specfirst/harness/canary.py
    114c5e6ce6ab5ed6e626288847af03e98a885751673b027ca22f4dce870b641b  src/specfirst/harness/gate3a.py
    cc4763eb6ddefa79bae92cb5a8358e9e7535b0c9933e2fcce5c6593220163182  tests/unit/test_canary_lines.py

Commands and output, condensed (`run.sh`):

    b80a769: test_canary_lines.py and test_repeats.py: 62 passed
    the K27 plant on the code of ac6af25: 1 failed (no hit)
      of 3200620: 1 failed (canary.py:200: RecursionError)
      of c1ee7b5: 1 failed (canary.py:192: RecursionError)
    probe5, a quoted canary in the innermost string; c1ee7b5 / ac6af25 / b80a769:
      depth   900: one line 1 / 1 / 1; over lines 1 / 1 / 1; transcript 1 / 1 / 1
      depth  1000, 3000, 8000 (json.loads takes it):
                   one line RecursionError / 0 / 1; over lines 1 / 1 / 1;
                   transcript RecursionError / 0 / 1
      depth 12000, 16000, 20000 (json.loads raises RecursionError):
                   one line RecursionError / 0 / 0; over lines 1 / 1 / 1;
                   transcript RecursionError / 0 / 0
      the deepest list json.loads takes here: 9994
    json_strings of b80a769 against the recursive walk of ac6af25: 20000 of 20000
      random decoded values, and 129 of 129 values nested 1 to 899 deep, give the same
      strings in the same order
    4000 random texts (nesting up to 400), each scanned as a file and as a transcript:
      b80a769 differs from ac6af25 in 0 scans; misses a hit of c1ee7b5 in 0; finds more
      than c1ee7b5 in 656; no scan raised
    gate5.py: _canary_scan at b80a769: hits 1 in each of eight, its seven mutations
      found, True; "a walk that recurses, its RecursionError caught": hits
      [1, 1, 1, 1, 1, 1, 1, 0]; with scan_transcript and scan_files of ac6af25:
      deep-line.json 0, False

The track session's logs agree: plants5.log (the plant of `afd35e3`,
whose copy has its hash: on `ac6af25` no hit, on `3200620` and `c1ee7b5`
RecursionError) and light6.log (in the worktree at `b80a769`: ruff
clean, 62 passed, both gate parts PASS, the order probe 5000 of 5000).
The clean-clone gates of `b80a769` (cc25 to cc28: read-3a, read-2a,
read-2c, read-2b) started at 02:26 and had not ended at 02:30.

(a) K27 is closed. `json_strings` (canary.py:196-210) walks with a
stack of its own, and `_decoded` (canary.py:287-296) catches
RecursionError around `json.loads` only. Every value the decoder takes
is now walked whole, so none is missed for its depth: a quoted canary
at the bottom of a line nested 1000 to 8000 deep is found in a file and
in a transcript event, where `c1ee7b5` and `3200620` stopped and
`ac6af25` found nothing. What the decoder refuses (here deeper than
9994) is read as raw text only, as the docstring says; see K28.

(b) The walk gives the same strings in the same order as before for
every value. It is a pre-order walk: a dict pushes its pairs reversed,
value under key, and a list its items reversed, so the first key or
item is popped first and its subtree is walked before the next. Other
values give nothing, as before. 20000 random values and 129 deep ones
agree. So no hit changes on a value the recursive walk could finish:
on 8000 random scans `b80a769` and `ac6af25` find the same.

(c) The plant is real on the three older codes (no hit on `ac6af25`,
RecursionError on `3200620` and `c1ee7b5`), and passes at `b80a769`.
The gate's new mutation is real: it is `ac6af25`'s `_decoded` (a
recursive walk, RecursionError caught around it), it changes only
deep-line.json's hit, and with `ac6af25`'s scan the part returns False.

(d) `b80a769`'s message claims what the code does: the stack, the order
(its probe compares with the recursive walk of `c1ee7b5`, the same
walk), RecursionError caught around `json.loads` only, the three
earlier behaviours (shown above), and the gate's new plant and mutation.
canary.py's docstring ("what the decoder takes is walked whole, however
deep") and gate3a.py's comment hold too.

(e) One new finding.

#### K28 (not blocking): the decoder's own depth limit is a known blind spot not on the backlog

A line nested deeper than `json.loads` goes (9994 here) is read as raw
text only (canary.py:30-34, 287-296), so a canary holding a quote at its
bottom is not seen: one line and transcript 0 at depths 12000 to 20000,
where `c1ee7b5` stopped with RecursionError. The docstring states it,
and it is what the fix of K27 chose; it needs a reader that nests a
gold line ten thousand deep. But standard/BACKLOG.yaml records the
scan's known limit as i40.canary-escapes, "a canary that a syntax other
than JSON escapes", and does not name this one. Fix: add it to
i40.canary-escapes' reason (a JSON text nested deeper than the decoder
goes is read as raw text only), or count such a text as a problem of
the run (fail closed).

Verdict (the fix of K27): K27 is closed at `b80a769`. Its plant fails
on `ac6af25`, `3200620` and `c1ee7b5` and passes at `b80a769`; the
gate's mutation is real; the walk keeps every string and its order, so
no hit changes on a value that is not deep; the message claims only
what the code does. K28 is new and not blocking: words for the
backlog. The clean-clone gates of `b80a769` had not ended.

signed

### The fix of read-2a's canary at 481b4b1

Reviewer: the same agent as pass 4. Date: 2026-12-11 (US Eastern;
2026-12-12 around 03:50 UTC). Commits: `17a73b4` (plants, tests only:
tests/unit/test_canary_lines.py) and `481b4b1` (the fix: canary.py,
gate3a.py, gates.py, ADR-038, standard/BACKLOG.yaml); `git diff
b80a769..481b4b1`, 6 files, read at the commits. Trees of `git archive`
under /tmp/pass4d and /tmp/pass4e in WSL: `481b4b1`, `b80a769`,
`3200620`, `c1ee7b5`, and three mix trees (the src of an older commit
with test_canary_lines.py of `481b4b1`); removed after. No model, no
key, no spend, no gate, no test that builds a kit. The scripts are in
`<scratch>/pass4d/`.

The cause was mine. K23's fix asked that the scan read every
transcript line as raw text too, and `ac6af25` did that. I did not see
that the raw JSON of an honest line escapes the task's own text the
same way a canary drawn from the raw JSON of a source is escaped. In my
fuzz of `ac6af25` I counted its extra hits (29 files, 721 transcripts)
as a gain. I did not ask which of them a reader that reads nothing
protected would get. The gate read-2a on `b80a769` found the false
positive. Its output is kept in `<scratch>/cc26-read-2a.out`:

- line 262: the gate's honest transcript of 137 events, 2 canaries;
- line 267: FAIL canary scan;
- lines 526-528: the kept dry run R-task-65d0aae26078, at transcript:22
  and :28;
- line 573: FAIL arm R, kept dry run.

Every hit is the same canary, store:calls/catalog-2c-readback-1.request.json:82.
It is a sentence of the house standard with its quote escaped (\").
The base session judged it a false positive, and so do I.

At `481b4b1` (`git show 481b4b1:<path> | sha256sum`), each file is
ASCII with LF line ends. The test file is the same at `17a73b4`.

    debbe834803c3f151f7b3db9e244f765c116e4ed7813a016c6626d4d6612d28e  src/specfirst/harness/canary.py
    dbb42053ca8d4b328b79f42759ec77ae55628cf051c7c16be9af4e3ac914dbc8  src/specfirst/harness/gate3a.py
    0d274b8d1224b6dd9c1899f498260ca1295b04efe5bdd66a72dc4124da092e81  src/specfirst/gates.py
    f1381a5f26abe2e57df081ca516e94a95f95509958feaf755ea1a24cd50b3858  tests/unit/test_canary_lines.py
    202eb123564259987023347e88c3fb33e2d9fb01b01b30e6380ff7c79792db19  docs/decisions/ADR-038.md
    a0d2996e3f6897ebf3194330cbbf810ee736a87293538e4b391ee7829abc4617  standard/BACKLOG.yaml

Commands and output, condensed (`run.sh`, `run7.sh`). Where four
figures stand, they are for c1ee7b5 / 3200620 / b80a769 / 481b4b1.

    481b4b1: test_canary_lines.py and test_repeats.py: 64 passed; ruff on the four
      changed Python files: clean; compile.backlog.problems: []
    test_canary_lines.py of 481b4b1 on the code of
      b80a769: 1 failed (the honest line: a hit at transcript:1)
      3200620: 5 failed (records on lines split another way, the raw JSON of a
               transcript event, a file nested too deep, the K27 plant, the guard)
      c1ee7b5: 6 failed (the five plants of item 4 and K21 with a line separator
               or a file over several lines; the K27 plant, RecursionError);
               the honest line and the guard pass
    probe6, the house sentence against the canary cut from it with JSON escapes:
      transcript, the line of the test (ensure_ascii true or false)   0 / 0 / 1 / 0
      transcript, U+2028 or U+0085 in another string, or U+2029 in
        the same string                                               1 / 0 / 1 / 1
      transcript, that line cut short; two events on one line         1 / 1 / 1 / 1
      file out/decisions.jsonl, the sentence as a statement           1 / 1 / 1 / 1
      file notes.md, the sentence as plain text                       0 / 0 / 0 / 0
    probe6, K23 and K27 cases (a canary holding a quote):
      two records joined by \n or \r\n, file and transcript           1 / 1 / 1 / 1
      joined by \r, \x0b, \x0c, \x1c, \x1e, U+0085, U+2028 or U+2029  1 / 0 / 1 / 1
      a canary only in the raw syntax of an event, no break           0 / 0 / 1 / 0
        U+2028 or U+0085 in another string of the event               1 / 0 / 1 / 1
      a transcript line that is not JSON                              1 / 1 / 1 / 1
      nested 3000 or 8000 deep, file and transcript
                                       RecursionError / RecursionError / 1 / 1
      nested 12000 deep                RecursionError / RecursionError / 0 / 0 (K28)
    probe6, 4000 random texts (records, raw words, records cut short, tool results
      of the house sentence; every separator str.splitlines knows), each scanned
      as a file and as a transcript:
      481b4b1 misses a hit of c1ee7b5 in 0 scans, of 3200620 in 0; finds a hit
      b80a769 did not in 0; files differ from b80a769 in 0; transcripts with
      fewer hits than b80a769: 179 (the store canary with \" in 47, a canary of an
      event's raw syntax in 72, a gold record as one JSON line in 62); no scan raised
    probe6, mutations of event_strings: the gate part _canary_scan; test_canary_lines.py
      none                                               True; 12 passed
      every line read raw too (ac6af25)                  False; the honest line fails
      no raw piece (pieces decoded only)                 False; 2 failed
      no piece at all (3200620's transcript scan)        False; 2 failed
      an unbroken line that does not decode, not read    True; the guard fails (K30)
    probe7, the kept dry run against the canary read-2a printed (its first 70
      characters): b80a769 transcript:22 and :28; c1ee7b5 and 481b4b1 none; the
      workspace none at all three; str.splitlines breaks no line of the transcript
    the gate part _canary_scan at 481b4b1: hits 1, 1, 0, 1, 1, 1, 1, 1, 1; its
      eight mutations found; True

The track session's logs agree:

- plants8.log: the two new tests. On `b80a769` the honest line fails
  with the hit; on `3200620` the guard fails; on `c1ee7b5` both pass.
- light9.log: ruff clean, 64 passed, the backlog test passed, both gate
  parts PASS, and the two new mutations found.

The clean-clone gates of `481b4b1` (cc30 to cc33: read-3a, read-2a,
read-2c, read-2b) started at 03:38 UTC. At 03:48 none had finished a
check.

(a) Yes, in transcripts and in files, and nothing beyond `b80a769`.
c1ee7b5 numbers a hit by `str.splitlines` and 481b4b1 by split_lines,
so I compare the canaries found in each text, as in pass 4. The fuzz
gives 0, 0 and 0, and the code shows why, not only for these texts:

- c1ee7b5 reads each piece that `str.splitlines` cuts from the whole
  transcript, by its decoded strings or by its raw text.
  `split_lines`, followed by `line.splitlines()` (canary.py:253-266),
  cuts the same pieces: a trailing \r is a boundary either way. 481b4b1
  reads each piece the same way, and reads the line's decoded strings
  besides.
- 3200620 reads each line of `split_lines`, decoded or raw.
  `_decoded_or_raw(line)` is the first thing 481b4b1 reads.
- Neither older scan catches RecursionError. Where they raise, 481b4b1
  reads on.
- Nothing beyond `b80a769`: `b80a769` read the raw line and every
  decoded string that 481b4b1 reads. A raw piece is the text between
  two line boundaries, and `squeeze` turns those boundaries into
  blanks. So a canary in a squeezed piece also stands in the squeezed
  line.
- Files: `strings_of` and its helpers are unchanged, and `_decoded`
  keeps its meaning through `_decode`.

Against `b80a769`, 481b4b1 gives up only hits that the raw JSON of an
unbroken line that decodes held: 179 transcripts. Among them are the
false positive and two canaries of raw JSON syntax that c1ee7b5 did
not find either. A read of a protected file is still a string of a
tool result, and a canary drawn from raw JSON stands there as it was
drawn.

(b) K23's case 2 is still found. The raw syntax of an event with U+2028
or U+0085 in another string gives 1 at 481b4b1, as at c1ee7b5, through
its raw pieces. The plant
test_a_canary_in_the_raw_json_of_a_transcript_event_is_found passes,
and it fails when the pieces are read decoded only. No other K23, K21
or K27 plant is lost: 12 of 12 pass in test_canary_lines.py, and they
fail on the older codes as before. With no break, the case gives 0
again, as at c1ee7b5 and 3200620. K23 did not count that case as a
loss, since c1ee7b5 never found it, and the docstring says so.

(c) The honest-line plant is real. It fails on `b80a769`'s code with a
hit at transcript:1, and it passes on c1ee7b5, 3200620 and 481b4b1. It
asserts that the file holds the escaped quote, so it tests the raw
form. The gate's case uses the same sentence; its canary, cut from
`json.dumps`, keeps the escape. It gives 0 hits at 481b4b1. The gate's
mutation "every line read raw too, as at ac6af25" brings the hit back
(1), and the part returns False. My own copy of that mutation does the
same and fails the unit plant. probe7 shows the fix on the real kept
transcript.

(d) Mostly.

- 17a73b4's message claims what its plants do (above).
- 481b4b1's message, item 4's new sentence and the BACKLOG record
  claim what the code does: decoded strings for a line that decodes,
  the raw text of a piece that does not decode, every hit of c1ee7b5
  and 3200620, none beyond `b80a769`, and files unchanged.
- Two sentences say more than the code does. canary.py:28 and 258 say
  "The raw JSON of a line that decodes is not read". gates.py:1996
  says "none in the raw JSON of an honest transcript line". When
  `str.splitlines` breaks a line, its raw pieces are read, and the
  false positive comes back (K29).
- The gate's mutation "a transcript scan that reads no piece of a line
  that does not decode" (gate3a.py:694) also leaves out the raw text of
  a whole line that does not decode. Its name says less than it does
  (K30).

(e) Two new findings, neither blocking.

#### K29 (not blocking): the false positive is narrowed, not gone, and two sentences say it is gone

At 481b4b1, the house sentence still gives the store canary in three
kinds of honest case (probe6):

- a transcript line that `str.splitlines` breaks: U+2028, U+2029 or
  U+0085 anywhere in it, characters a JSON writer may leave raw
  (JavaScript's JSON.stringify does);
- a transcript line that does not decode: cut short, or two events on
  one line;
- a JSON file of the workspace that quotes the sentence
  (out/decisions.jsonl).

c1ee7b5 gave the same in all of them, so nothing is worse than before item
4. A false positive fails closed: the run is refused, never scored.
Item 4 says the kept dry run and the kept rounds hold none of those
characters, and probe7 finds no broken line in the kept transcript.

The root cause is in standard/BACKLOG.yaml as i40.canary-forms, to be
done before any live round. Its fix (draw canaries from decoded
strings, compare the allow list decoded) ends all of them. But two
sentences hold only for a line that `str.splitlines` does not break:
canary.py's "The raw JSON of a line that decodes is not read", and the
check description in gates.py, "none in the raw JSON of an honest
transcript line". No text names the workspace case. The same record
could also name what the scan now gives up: a canary of raw JSON
syntax, in an event that decodes and is not broken, is no longer seen,
as before item 4.

Fix:
- add "unless `str.splitlines` breaks it" to both sentences;
- put the broken line, the line that does not decode and the workspace
  file in i40.canary-forms' reason, and plant them with its change.

#### K30 (not blocking): no plant of the gate part holds a transcript line that does not decode

`event_strings` reads such a line as raw text. That was c1ee7b5's first
behaviour: a line cut short, two events on one line, text that is not
JSON. probe6 has a mutation that drops that read and keeps the rest.
It passes the canary section of the gate part read back (True). Only
the unit guard test_every_hit_the_scan_before_item_4_found_is_still_found
catches it, and the gate's unit tests run that guard. The part's own
mutation "no piece of a line that does not decode" drops that read
too: it uses `_decoded(line)`. So the part catches it only through the
plant of the raw JSON of an event.

Fix:
- add a gate plant: a transcript line that does not decode, holding a
  canary without a quote, as plain.json does for files;
- make the mutation's name, or its body, match what it does.

Verdict (the fix of read-2a's canary): 481b4b1 fixes the false positive
that read-2a found on `b80a769`, for the lines it came from. An honest
transcript line that decodes is read by its decoded strings, and the
kept dry run gives no hit of that canary.

- 481b4b1 loses no hit that c1ee7b5 or 3200620 found, in transcripts
  or in files, and finds none that `b80a769` did not. For transcripts
  the code shows it; files are unchanged; 8000 random scans give 0, 0
  and 0.
- K23's case 2 and every K23, K21 and K27 plant still pass. K28 stays
  open, planned before any live round.
- The plants of 17a73b4 are real, and the gate's new mutation brings
  the false positive back.
- K29 and K30 are new and not blocking: words and a plant. The false
  positive stands only where c1ee7b5 had it, and its root cause is on
  the backlog.

The clean-clone gates of `481b4b1` had not ended.

signed

## Pass 5

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12 (US Eastern; around 08:30 UTC).

Commits reviewed, on `track/read` at `a6f8f27` against `e9b22d5`
(track/read as merged into main as `7d59929`; both trees are
`1fa83ee`): `be69d70` (plants of K28 and i40.canary-forms, tests only),
`8cdcbca` (the plant of K28 in the API reader, tests only), `67cfc6c`
(the fix of K28 to K30 and i40.canary-forms), `ee4b4ab` (plants of the
narrowed drop, tests only) and `a6f8f27` (the narrowed drop); `git diff
e9b22d5..a6f8f27`, 15 files. `481b4b1`, main's canary code, is an
ancestor of `e9b22d5`, and the two differ in docs only. Every file was
read at its commit (`git show <commit>:<path>`, `git diff`), never from
the worktree. Probes and tests ran on trees of `git archive` under
/tmp/rev5 in WSL: `a6f8f27`, `ee4b4ab`, `67cfc6c`, `e9b22d5`, `481b4b1`
and `be69d70`; two mix trees (the src of `e9b22d5` or of `67cfc6c` with
the tests of `a6f8f27`); four copies of `a6f8f27` with one mutation
each. The brief asks: (1) K28; (2) i40.canary-forms as narrowed, and
K29 by routes the plants do not cover; (3) the canary part of the gate
check "read back"; (4) rule R5; (5) what passed; (6) the texts; (7) the
counts on the gate kit.

### Files read, SHA-256

At `a6f8f27` (`git show a6f8f27:<path> | sha256sum`), each ASCII with
LF line ends and a final LF:

    0830d4cdce8dfa2ffee8a1f76522fe16719964deb959afbbdbb7ba98e7c195a5  CHANGELOG.md
    24661be6e2d1c2f03fa0eea1830202e031193e7aab0458f6dddc2d32ffdb78f8  docs/decisions/ADR-038.md
    469ce8c9cb13b041605917ad5a03de65f246726913ade7df7f038046e18616b2  src/specfirst/gates.py
    641c3390838c1f87141911b2ad591f1ba9e4b12a0f15dc4b828c2c4c4f7f2716  src/specfirst/harness/adapter.py
    e5d58c374ea8535991318f159c165c7b33066546f580c181f7d0246b52c8a909  src/specfirst/harness/api.py
    7e311012c27ea515f18cac24c5c9fe0ebfc99692fd273aacfb464e28944bfacd  src/specfirst/harness/binding.py
    07517e6504cd3c69172817485c18b15cb4c6cd1f3564a1b969c7c9a4d35d1802  src/specfirst/harness/canary.py
    f86b240f962b003148b4fe2e65bf2e32731d232ce7a20803a05b264e014348b3  src/specfirst/harness/gate3a.py
    cc17952636492b2356ea8263e4b6737bd10281e7a3bfc8c7b44b6ca969de5a10  src/specfirst/harness/outputs.py
    bc91e19fa92060109bfff93a86b337e77ef5e23af087afb6ce6eb7c19a9ffcea  src/specfirst/harness/record.py
    8e85e0cc64cbc27ba1075a08c3fc41fdd0f718a74b4697e50022344c45bd7f4d  src/specfirst/harness/runs.py
    7e42f39e4b52c253390db6640c5e763077a175e7454e439971560c12d2af4224  standard/BACKLOG.yaml
    5fe9466c23bed3c0bc9caf27dfba14c78401697f05c410b833d4ea3a1c4c03c7  tests/unit/test_api.py
    aa9144c383cc8ef522d4fbb01fd8323828821b285c76c82a5daee2eb900db38f  tests/unit/test_canary_forms.py
    23ef8522c22e8b7d3083af7df3d3f25ecbafa31ee5918deb7769e20ed710117c  tests/unit/test_canary_lines.py

Unchanged by the five commits, read where the change reaches them
(rounds.py and ledger.py: the same hashes as in pass 4):

    3c1e5b80e9eaf97c84753bcbb1aa77376258cf0c6003fcf9351c953c259b7c70  src/specfirst/score/rounds.py
    635eb9796f63472163fb7d49810d8f93c9c51fa2684caf9c19179c1e60cbbbce  src/specfirst/harness/ledger.py
    645b8f93dadf1619b22d03384a3dbb35dd3219630822545484450765cda359f0  src/specfirst/harness/answers.py

Also read at their commits: canary.py and gate3a.py at `67cfc6c` and
`481b4b1`; test_canary_forms.py at `be69d70`; pilot.py (records_of,
score); the store line src/specfirst/gen/rewrites/calls/
catalog-2c-readback-1.request.json:82 and
standard/houses/open-default@3/STANDARD.md:343, which hold the house
sentence of read-2a's false positive. At `a6f8f27`:
docs/reports/read-3a.review.md,
`b0e1f2457e0935d1b06e1a04fbd3e4b250a2fea2bc593df4ab2b61cafed28da8`, the
same bytes as at `e9b22d5` and as the worktree's file before this
section was added.

### Commands and output

No model was called, no key used, nothing spent; no gate and no test
that builds a kit was run here. Git ran in the worktree with Windows
git, read-only. Under WSL, scripts/env.sh of the worktree was sourced
for its Python (3.12.3) only; every script put the tree's src first on
the path (PYTHONPATH) and printed where specfirst came from;
SPECFIRST_CACHE and TMPDIR were folders of /tmp/rev5. The scripts are
in `<scratch>/rev5/`.

1. The track session's logs (`<scratch>`), read first:
   - plants11.log: the decoder takes 9990 levels, not 10000;
     be69d70's plants with test_canary_lines.py fail 16 on `c1ee7b5`,
     12 on `ac6af25`, 9 on `e9b22d5`; ruff clean. plants13.log: of the 9
     on `e9b22d5`, 2 raise RecursionError in decoder.py:353, the
     adapter's fails its assertion after its reading thread raised
     RecursionError, the rest fail an assertion. plants11b.log: the
     5,000-deep plant raises
     RecursionError on `c1ee7b5` and gives a clean scan on `ac6af25`.
   - plants12.log: the API plant on the worktree's code before
     `67cfc6c`: RecursionError in decoder.py:353. It ran on the
     worktree, not on an archive.
   - light15.log (tip `67cfc6c`): 97 passed (test_canary_forms,
     test_canary_lines, test_api); the backlog test 1 failed (the record
     was `done` there); read-2a's canary scan PASS (32461 canaries) and
     kept dry run PASS.
   - plants14.log and light18.log: ee4b4ab's plants on `67cfc6c`'s code:
     5 failed; on the build of `a6f8f27`: 26 passed; backlog 1 passed.
   - light17.log (an earlier build, before the last change of one
     mutation): read-2a's canary scan PASS, 32522 canaries, every planted
     leak found, the honest 137-event transcript no canary; kept dry run
     PASS. One plant failed then (the leak, "decodes"), and its count
     "as at 67cfc6c" read 32458, so that build was not `a6f8f27`; the
     plant passes at `a6f8f27` (step 10).
   - light19.log (`a6f8f27`): ruff clean; `_canary_scan` and
     `_priced_later` PASS; the counts (step 11).
   - mt19 and cc35 to cc39, at 08:30 UTC: `make test` (mt19) waits for
     a heavy slot; read-3a (cc35) has one and is installing its clone;
     read-2a (cc36) and read-2c (cc37) wait; read-2b and read-1d have
     not started. None has ended; build/gates/<wp>/clone/gate.log does
     not exist for read-3a, read-2a or read-2c.

2. Git, condensed:

        git log --format='%H %ad %s' e9b22d5..a6f8f27  -> the five commits, 02:19 to 03:04 -0500
        git rev-parse 7d59929^{tree} e9b22d5^{tree}    -> 1fa83ee... twice
        git diff --stat e9b22d5..a6f8f27               -> 15 files, 692 insertions, 104 deletions
        git diff --stat 481b4b1 e9b22d5                -> 10 files, all under docs/
        git diff --stat e9b22d5..a6f8f27 -- src/specfirst/harness/kept \
          src/specfirst/harness/replies src/specfirst/score src/specfirst/harness/ledger.py \
          src/specfirst/compile standard/schemas PLAN.md .github     -> (empty)
        git diff --stat ee4b4ab a6f8f27 -- tests       -> (empty)
        git diff --stat be69d70 67cfc6c -- tests       -> tests/unit/test_api.py only
        git grep -n "json\.load\|JSONDecodeError\|RecursionError" a6f8f27 -- src/specfirst/harness
          -> the sites of "K28 at a6f8f27", (d)
        git show e9b22d5:docs/reports/read-3a.amend2.read-2a.gate.log | grep "canaries from"
          -> 176: 31393 canaries from 110 sources (the clean-clone read-2a of 481b4b1)
        git grep "dose modification" a6f8f27 -- src/specfirst/gen/rewrites/paragraphs.jsonl \
          src/specfirst/gen/rewrites/filler.jsonl     -> (none)
        git grep -o "dose modification.\{0,3\}" a6f8f27 -- src/specfirst/harness/replies \
          src/specfirst/harness/kept  -> the kept transcript only: ". E", ".\n", ", l", " is"
        mutations in _canary_scan: 12 at 67cfc6c, 14 at a6f8f27

3. `extract.sh`: the six archives (Windows git, into `<scratch>/rev5/`)
   untarred into /tmp/rev5/<commit>. `py.sh <tree>` runs Python with
   that tree's src; `each.sh <probe> <tree>...` runs a probe on trees.

4. `probe1.py` at `a6f8f27` (K28 and its neighbours), condensed:

        decoder: 9500 levels decode, 10000 raise RecursionError
        1. a transcript, line 2 nested 100,000 deep, a canary written " in it
             -> ['transcript:2: nested deeper than the JSON decoder goes: not read whole']
           a file decoded whole, 100,000 deep, the canary raw inside -> the finding and the canary
           a file, its line 2 too deep        -> ['workspace:lines.jsonl: nested ... not read whole']
           a markdown file with a line of 20,000 '['                  -> the finding
           score_reasons, the finding only    -> [('canary', 'a text the canary scan cannot read
             whole (nested deeper than the decoder goes)'), ...]
           with a canary hit too              -> ('canary', 'a canary of the kit reached the run'),
             then the line above
           no_score -> "canary: a text the canary scan cannot read whole (nested deeper than the
             decoder goes): no score (and 2 more)" (no_end, not_read_back: a record by hand)
        2. an integer of 5,000 digits: json.loads raises ValueError, not JSONDecodeError
           canary.scan_transcript, canary.scan_files, outputs._lines, outputs.records_read,
           runs.transcript_events, runs.tool_writes, binding.replay, record.transcript_tokens
             -> each raises ValueError (decoder.py:353)
        3. a value json.loads takes, nested 5,000 deep
           canary.scan_files fine; runs._texts_of -> RecursionError (runs.py:219);
           json.dumps fine; json.dumps(indent=1) -> RecursionError; schemas.problems fine

5. `probe2.py` at `a6f8f27` (the catalog of the tree, no kit), a record
   of pop.safety.rule whose value is nested 5,000 deep:

        outputs.decision_problems          -> problems (citations, the value's type); no raise
        runs.own_records                   -> RecursionError at runs.py:219 (_texts_of)
        the same, value {'rule': ..., 'slot': <deep>} -> RecursionError at runs.py:219
        answers.read_reply, a slot that deep -> "a slot has exactly the fields name, value; got list"

6. `probe3.py`: the real store line 82 against the house standard
   open-default@3 as the allow list (atoms none), on three trees. The
   line squeezed is 199 characters; its pieces:

        0 '"meaning": "The rows and their order are those of the ARS example \"Common Safet'
        1 'y Displays\", output Out14-3-1-1, without its rows of related fatal events and o'
        2 'f events leading to dose modification."'      (39 characters; its end the closing quote)

                                                        481b4b1   67cfc6c   a6f8f27
        canaries of the line                            0, 1, 2   2         0, 2
        out/decisions.jsonl, a citation that quotes
          the sentence (json.dumps)                     1, 2      2         2
        notes.json {"note": <sentence>}                 1, 2      2         2
        notes.md, the sentence as plain text            none      none      none
        transcript, a text event that ends with it:
          decodes                                       none      none      none
          cut short                                     1, 2      2         2
          U+2028 in the event (ensure_ascii false)      1, 2      2         2

   (the hits, by piece number)

7. `probe4.py` and `probe5.py`: a store file written as the store's
   calls are (JSON, indent=1, ASCII) whose string the task gives; a
   padding puts a piece's edge where the route needs it; the reader's
   texts put words before and after the sentence, so no JSON delimiter
   of the store stands beside it. Hits in a workspace JSON file,
   481b4b1 / a6f8f27, written with ensure_ascii true; with ensure_ascii
   false in brackets (probe4's first five routes give the same in a
   transcript line cut short; probe5's last three scan files only):

        a piece starts after the backslash of \u00e9     1 / 1    (0 / 0)  canary 'u00e9 rows ...'
        a piece starts after the backslash of \n         2 / 1    (1 / 0)  canary 'n Meaning: ...'
        a piece starts after the backslash of \"         1 / 0    (1 / 0)
        a piece starts with a blank                      1 / 0    (1 / 0)
        a piece ends inside \u00e9 (\u0 cut)             1 / 1    (0 / 0)  canary '0e9 rows ...',
                                                                           the piece after it
        a character outside the BMP (U+1D707)            1 / 1    (0 / 0)  undone gives
                                                                           0xd835, 0xdf07
        the same with U+00B5 (in the BMP)                1 / 0    (0 / 0)
        a decoded string with literal backslashes
          (\d+\.\d+ and \t)                              1 / 0    (1 / 0)

8. `probe6.py` and `probe7.py`:

        the plants' own store line ("content": "Meaning: <sentence>") and a
        Write tool call whose input's content begins "Meaning: <sentence>":
          decodes 0 / 0; cut short 2 / 1; U+2028 in the line 2 / 1
          (a6f8f27: the head piece '"content": "Meaning: The rows and their order ...')
        a gold line "Treatment-emergent adverse events by system organ class"
          task ["Treatment-emergent adverse events", "by system organ class"]
                                                   481b4b1 a canary; a6f8f27 none
          task {"title": "...", "by": "by system organ class"}   a canary at both

9. `probe8.py`: `gate3a._canary_scan` at `a6f8f27` (`_scratch` sent to
   /tmp/rev5/work):

        a canary: hits in the transcript event with U+2028 1, the raw JSON of a transcript
          event 1, an honest transcript line 0, a transcript line that does not decode 1, a
          transcript line too deep to decode 1, a sentence the task gives ... 0, a leak of a
          span of gold that holds an escape 1, out/decisions.jsonl 1, notes.json 1,
          plain.json 1, split.jsonl 1, deep.json 2, deep-line.json 1
        14 mutations, each "found", among them:
          str.splitlines for outputs.split_lines          [0,1,0,1,1,0,1,0,1,1,1,2,1]
          a scan that decodes no JSON file whole          [1,1,0,1,1,0,1,1,0,1,1,1,0]
          lines split at line feeds only                  [1,1,0,1,1,0,1,1,1,1,0,2,1]
          a walk that recurses, its RecursionError caught [1,1,0,1,0,0,1,1,1,1,1,1,0]
          RecursionError leaves a text raw, as at 481b4b1 [1,1,0,1,0,0,1,1,1,1,1,1,1]
          nothing read of a line that does not decode     [1,1,0,0,1,0,1,1,1,1,1,2,1]
          as at 481b4b1 (K29); the escapes kept           [1,1,0,1,1,3,1,1,1,1,1,2,1]
          no JSON-escaped form                            [1,1,0,0,1,0,1,1,1,1,1,2,1]
          as at 67cfc6c                                   [1,1,0,1,1,0,0,1,1,1,1,2,1]
        the part returns True
        mine (the part with one more patch):
          undone without its rule for a cut escape        good tuple; True
          escaped: the ensure_ascii form only             good tuple; True
          escaped: the form without \u escapes only       good tuple; True
          the allow list compared raw (decoded_forms = list)  good tuple; True
          canary.drawn of 67cfc6c, loaded from its tree   [..,0 (the leak),..]; False
          canary.build of 67cfc6c, loaded from its tree   the same; False
          no marker class for a text too deep             deep transcript 0, deep.json 1; False

10. `r5.sh`: pytest -q on test_canary_forms.py and test_canary_lines.py:

        a6f8f27                26 passed
        mix-e9b22d5            12 failed, 14 passed: every test of test_canary_forms.py but the
                               guards (between the two limits, a line of gold, a piece the task
                               gives raw), and test_a_file_nested_too_deep_..._raw_text
        mix-67cfc6c            5 failed: the sentence the task gives, the canaries of decoded
                               strings, the leak of a span, the piece given undone, undone itself
        mut1 ESCAPE without the cut alternatives    1 failed (test_the_escapes_of_a_piece_...)
        mut2 escaped: the ensure_ascii form only    26 passed
        mut3 escaped: the other form only           26 passed
        mut4 decoded_forms returns the texts only   26 passed

11. `checks.sh` at `a6f8f27`: the 15 files ASCII, no CR, a final LF;
    ruff "All checks passed!"; `compile.backlog.problems`: []; pytest
    test_canary_forms.py, test_canary_lines.py, test_repeats.py: 78
    passed. The counts script (`<scratch>/forms_cover2.py`) was read, not
    run (it builds a kit); light19.log: as at 481b4b1 31393, as at
    67cfc6c 32461, now 32522; against 481b4b1 the same 31392, dropped
    1, added 1130; of the 62 that 67cfc6c dropped, 61 are canaries
    again; still dropped: piece 1 of store line 82.

12. `probe9.py`, the store of model text at `a6f8f27`: 480 lines of its
    JSON sources are longer than LONG; it holds no \uXXXX escape; 2
    pieces start inside an escape, both after the backslash of \"; 326
    of the 480 lines end with a last piece of 24 characters or more
    whose end is a closing quote.

### K28 at a6f8f27

(a) The finding lands where it should, and nothing worse happens.
`_decode` (canary.py:448-459) wraps `json.loads` and the walk; a
RecursionError gives `[DEEP]`, a marker subclass of str that `_found`
turns into `TOO_DEEP`. The walk keeps its own stack, so in practice
only `json.loads` raises. A transcript line too deep gives the marker
and its raw text (`_decoded_or_raw`), so it is read raw and reported
at transcript:<n>. A workspace file is read raw first, always; its
whole decode and each line's decode give the marker; the finding
stands at workspace:<name>, as every hit of a file does. probe1 shows
the three cases. A markdown file with a line of 20,000 '[' gets the
finding too. That fails closed, and an honest reader does not write
such a line.

(b) A CLI run has no score under the reason `canary`, in the words
"a text the canary scan cannot read whole (nested deeper than the
decoder goes)" (runs.py:1289-1296; probe1; the plant). No reason code
is new. A run with a canary hit as well gets both lines, both coded
`canary`. A hit is sorted by whether its line holds DEEP_WORDS, so a
hit in a workspace file whose name held those words would take the
second words only. The code is the same, so nothing turns on it.

(c) An API run: every hit, the finding included, makes the failure
`canary` (api.py:919-923). An answer whose text is too deep fails
earlier as `invalid_output` (api.py:732-738); `classify` and
`replayed_files` catch RecursionError. The plant builds a kit, so I
read plants12.log rather than run it.

(d) The decodes of text a run or a model supplies, checked against
`git grep`. Safe from RecursionError now: runs.transcript_events,
runs.tool_writes, the adapter's stream, binding.replay,
record.transcript_tokens, outputs._lines, api.classify, api.answer,
api.replayed_files, canary._decode. canary.is_json, which reads
sources, catches it too; canary.literals decodes one string literal at
a time, which cannot nest. Two sites are left:
- binding.kept_form (binding.py:130-139, through runs.keep, `run arm
  --keep`) has no except at all. A line that does not decode, too deep
  or cut short, stops the keep after run.json is written (K32).
- pilot.records_of (pilot.py:245-251) is not reached for such a text.
  pilot.score refuses a run with no score first, and a line too deep
  gives no score twice over: it does not read back, and the scan
  reports it.
The other decodes read files the harness or the kit wrote: run.json,
started.json, the cache's entries, the store, the gates' own copies.
Two neighbours of K28 still stop `specfirst run arm` before its record
(K32): a 5,000-digit integer, which raises ValueError at every site
that catches JSONDecodeError, and a value nested between the two
limits, which stops runs.own_records.

(e) The limit: 9500 levels decode and 10000 raise on CPython 3.12.3, as
i40.canary-depth says ("about 10,000").

K28 is closed as approved, for a text too deep to decode.

### i40.canary-forms, K29 and K30

(a) The rule as built.
- `drawn` (canary.py:223-243) gives every raw piece of every line. A
  line of a JSON source (`is_json`: the file decodes whole, or every
  line that is not blank decodes) also gives the pieces of each of its
  string literals, decoded and split at line boundaries.
- `build` (275-299) makes `given`: the allowed texts, then the decoded
  literals of each of their lines, joined and squeezed. A candidate is
  dropped when it stands in `given`, or when it holds a backslash and
  `squeeze(undone(it))` stands in `given`; then `mostly_in` applies, as
  before.
- `undone` (247-262) turns \" \\ \/ \b \f \n \r \t and \uXXXX into
  their characters. An escape that the end of the text cuts is
  dropped.
- `Canaries` finds each canary raw and in both `json.dumps` forms: with
  every character outside ASCII escaped, and with none escaped.
- `undone` runs on every candidate that holds a backslash. That covers
  the raw pieces of JSON sources, but also raw lines of other sources
  (R, LaTeX, YAML) and decoded strings with a literal backslash. In
  each case a drop needs the undone text in the allow list.

(b) Can a span that main found now be leaked unseen? Only a span that
the allow list itself gives, up to JSON syntax. For a canary that both
versions keep, the scan finds whatever 481b4b1 found. A canary's own
text is among its forms. `event_strings` and `strings_of` read what
481b4b1 read, plus the marker, and the raw text of a line or file too
deep is still read. So a hit of main is lost only when its canary is
dropped, and that happens in three ways:
1. A piece whose escapes, undone, stand in the allow list. This is by
   design. The cut-escape rule leaves out at most five characters, and
   they name no character.
2. A piece that stands in the decoded strings of an allowed text, also
   by design. But the strings are joined by a blank before the
   comparison (canary.py:285), so a span made of two adjacent strings
   of the task's JSON is dropped too (probe7). Main kept it as a
   canary.
3. The comparison is with the whole allow list, as main's raw
   comparison was: the task, the oracle's answers, the reader's form of
   gold, the design features, and arm C's protocol and SAP.
None of these spans holds anything the allow list does not give. On
the gate kit one canary is dropped: the piece the task gives (step 11).
The 48 spans that 67cfc6c lost are canaries again: the plant of
ee4b4ab, the gate's leak case, and light19 (61 of the 62).

(c) K29 by the routes the plants do not cover. A false positive fails
closed: the run is refused. A wrong drop fails open.
- A raw piece whose edge is a JSON delimiter. The last piece of a
  string's line ends with the string's closing quote; the first one
  starts with a key and the opening quote. Either stays a canary, and
  it holds a sentence the task gives. Store line 82 is the case: its
  piece 2, 'f events leading to dose modification."', gives a hit in
  out/decisions.jsonl when a citation quotes the house sentence, in
  notes.json, and in a transcript line cut short or broken by U+2028.
  The same hit stands at 481b4b1 and 67cfc6c (probe3). The head piece
  of the plants' own store line ('"content": "Meaning: ...') hits a
  Write call whose content begins "Meaning: <sentence>" (probe6). 326
  of the store's 480 long JSON lines end with a tail piece of that kind
  (probe9). Fails closed. This is K31, blocking.
- A piece that starts inside an escape other than \" (\uXXXX, \n),
  and a character outside the BMP (a surrogate pair). Each stays a
  canary, and a reader that writes its JSON with ASCII escapes
  (Python's default) and quotes the sentence hits it (probe4, probe5).
  Fails closed. Today's store holds neither case (probe9). K34, not
  blocking.
- Routes that hold: a piece that starts after the backslash of \"
  (undone keeps the quote), a piece with a leading or trailing blank
  (squeeze takes it off), a piece that ends inside an escape (the track
  session's rule), \uXXXX of a character in the BMP, and a decoded
  string with literal backslashes. Each gave a hit at 481b4b1 and gives
  none at a6f8f27.
- Fail open: only the drops of (b). Each needs the allow list to give
  the text.

(d) The track session's addition, the cut escape at a piece's end, is
sound. Without it, a piece that ends in \, \u, \u0, \u00 or \u00e
keeps a fragment no task text holds. It stays a canary, and wherever
raw text is read it gives a false positive. With the rule, the
comparison leaves out at most five characters, and they name no
character. The store has two such pieces, each ending with the
backslash of \" (probe9 counts the pieces after them). The rule is
planted in test_the_escapes_of_a_piece_are_undone_without_its_json
(mut1 fails it). It is not planted in the gate part, where my
mutation passes. It is one-sided: a piece that starts inside an escape
gets no such help (K34).

(e) K30 is closed. The gate part holds a transcript line that does not
decode (broken.jsonl: 1 hit). The mutation "a transcript scan that
reads nothing of a line that does not decode (K30)" gives 0 and now
does what its name says. The older mutation is renamed "nothing of a
line or a piece". The line's canary is written with \", so it is found
through its JSON-escaped form: with no escaped form, 0.

### The gate checks, rule R5, what passed, the claims

(a) The canary part, `_canary_scan`. It has 13 cases and 14
mutations; the brief counts 15, but there are 12 at `67cfc6c` plus
`a6f8f27`'s two. The good tuple (1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 2, 1)
is the fixed behaviour; deep.json counts 2, the finding and its raw
canary. Each planted defect is real: its mutation changes its own case
and the part returns False.
- The " canaries are found by decoding alone. `hidden` writes the
  quotes as ", and the scan looks for a canary raw (") and as \"
  only. plain.json, broken.jsonl and deep.json hold the canary raw or
  as \" on purpose.
- The four mutations that had gone unseen now fail the part:
  str.splitlines (out/decisions.jsonl 0), no whole-file decode
  (notes.json 0), line feeds only (split.jsonl 0), and a recursive walk
  (deep-line.json 0).
- "As at 67cfc6c" copies 67cfc6c's `drawn` line for line. With
  67cfc6c's own `drawn` or `build`, loaded from its tree, the counts
  are the same and the part returns False.
- "As at 481b4b1 (K29)" is 481b4b1's drawing and raw comparison;
  a6f8f27's escaped forms stay in.
- Not seen by the part: the cut rule (the unit plant catches it); each
  of the two escaped forms, and the decoded allow list (nothing catches
  them: K33); and K31. The part's sentence is cut short ("... related
  fatal events."), so its store line has no tail piece of 24
  characters.

(b) Rule R5. The plants of `a6f8f27` fail on `e9b22d5`'s code (12) and
on `67cfc6c`'s (5), as the logs say for be69d70 (9) and ee4b4ab (5).
The three guards pass on both. The API plant I take from plants12.log,
which ran on the worktree rather than an archive.

(c) What passed.
- src/specfirst/harness/kept and replies are unchanged (an empty diff).
  So are rounds.py, ledger.py, the schemas and PLAN.md.
- read-2a's canary scan and kept dry run: PASS in light17.log, on an
  earlier build (step 1), not on `a6f8f27`. It had 32522 canaries, the
  count light19 gives at `a6f8f27`; every planted leak was found, and
  the honest 137-event transcript gave none. I take it as evidence, not
  proof, for `a6f8f27`; the gate read-2a of `a6f8f27` (cc36) will show
  it. The kept transcript holds the house sentence followed by ". E",
  ".\n", ", l" or " is", never by a quote, so K31's tail piece does not
  hit it.
- backlog.problems [] at `a6f8f27`; 78 light tests pass.
- A stub run, a scored API run, the ledger and the round record are in
  `make test` and the gates, which had not run at 08:30 UTC. light15
  passed test_api at `67cfc6c`. `a6f8f27` changes only the drawing and
  the drop there; on the gate kit each canary it adds to `67cfc6c`'s
  was one at `481b4b1`, where read-2c passed.

(d) The claims.
- canary.py's docstring (lines 19-22 and 29-34), the CHANGELOG ("so a
  sentence the task gives is no canary"), the description of "read
  back" (gates.py:1995-1998) and 67cfc6c's message say that a sentence
  the task gives is no canary, or gives no hit in those texts. That
  holds for the gate's sentence, not for store line 82 (K31).
- ADR-038 item 4 says a raw piece is dropped "only when the task's
  text holds it with its escapes undone". The code compares with the
  whole allow list, raw or undone, as BACKLOG and canary.py say (K35).
- The CHANGELOG's "stops no reader of it": the keep still stops (K32).
- i40.canary-forms (open, its reason the rule as built) and
  i40.canary-depth hold. So do K28's sentences in the ADR, the
  docstring and the backlog, and gate3a.py's header comment.
- Messages: be69d70 and 67cfc6c print " where they mean "; the
  shell undid the escape. 67cfc6c calls i40.canary-forms done and set
  `done`, which a6f8f27 undid. ee4b4ab names nodes.jsonl:136, while
  the test names :153. a6f8f27's message claims what its code does.

(e) The counts. forms_cover2.py's "as at 481b4b1" is 481b4b1's drawing
and raw comparison: undone is made the identity, so the drop by
escapes adds nothing. Its "as at 67cfc6c" is 67cfc6c's drawing, line
for line, under a6f8f27's build, which also undoes the backslash
pieces of other sources. Both figures agree with runs of the real
code: 31393 in the clean-clone read-2a of 481b4b1, and 32461 in
light15 at the tip `67cfc6c`. The arithmetic holds: 31392 + 1 = 31393;
31392 + 1130 = 32522; 32461 + 61 = 32522.

### New findings

#### K31 (blocking): K29 stands on the store line it came from: a raw piece whose edge is a JSON delimiter

canary.py:223-243 (`drawn`) and 285-292 (`build`). A raw piece of a
JSON source is compared whole. The last piece of a string's line ends
with the closing quote (and a comma, if one follows); the first piece
starts with the key and the opening quote. The allow list never holds
those delimiters, so a piece that is otherwise a sentence the task
gives stays a canary. An honest reader that writes the sentence at the
end of a JSON string then gives a hit, wherever raw text is read.

The case is store:calls/catalog-2c-readback-1.request.json:82, read
against the house standard open-default@3, which holds the sentence
(probe3):
- piece 1, the one read-2a saw, is dropped;
- piece 2, 'f events leading to dose modification."', is a canary at
  481b4b1, 67cfc6c and a6f8f27;
- a citation in out/decisions.jsonl whose quote is the house sentence
  gives one hit, and so does notes.json. A transcript line cut short,
  or broken by U+2028, with the sentence at the end of a text gives
  one hit each;
- the head of a string's line does the same: the plants' own store
  line keeps '"content": "Meaning: The rows ...' as a canary, and a
  Write call whose content begins "Meaning: <sentence>" hits it in a
  transcript line cut short or broken (probe6).

These are exactly K29's three texts, and the approved claim says they
give no hit. A citation that quotes the house standard is the likeliest
of them. 326 of the store's 480 long JSON lines end with such a piece
(probe9). The plants miss it: the gate's and the tests' sentence is cut
short, so their tail piece is under MIN, and their readers put a line
number before the sentence. The words claim it as well (above, (d)).
This fails closed: an honest live run is refused. But it is the
deliverable of i40.canary-forms, approved to be done before any live
round, and it is not met on the line that caused the fault.

Fix:
- Compare each raw piece of a JSON source also with the JSON syntax at
  its edges taken off: at its end, an unescaped quote and the
  punctuation after it; at its start, an opening quote, or a key with
  its quotes and colon. Undo the escapes of what is left, and drop the
  piece when that core (MIN characters at least) stands in the allow
  list.
- Plant line 82 against STANDARD.md (both are in the repository) with
  the five texts of probe3 and the Write call of probe6.
- Give the gate part a sentence long enough to leave a tail piece.
- Correct the words.

The leak plant of nodes.jsonl should still pass, since its edges hold
gold, which the allow list does not give.

#### K32 (not blocking): texts a CLI reader writes still stop `specfirst run arm` before its record

Three cases:
1. An integer of more than 4300 digits. Python's `json.loads` raises
   ValueError for it, not JSONDecodeError. canary._decode
   (canary.py:454-459), outputs._lines (66-71), runs.transcript_events,
   runs.tool_writes, binding.replay, record.transcript_tokens and the
   adapter's stream catch only JSONDecodeError and RecursionError.
   probe1: a workspace file `{"n": 1` and 5,000 zeros `}` stops
   `scan_files`. In out/decisions.jsonl the same line stops
   outputs.problems (runs.py:540), before run.json. This predates item
   4. Whether the CLI's own stream can carry such a number I did not
   check.
2. A value nested between Python's recursion limit and the decoder's,
   1,000 to 9,993 levels. outputs.problems reads it, but
   runs.own_records recurses in `_texts_of` (runs.py:211-220) and
   raises RecursionError in kit_canaries (runs.py:542), before the scan
   (probe2). The API's read-back refuses such a value.
3. binding.kept_form (`run arm --keep`) raises on any line that does
   not decode, after run.json is written.

All three fail closed: there is no record and no score, and the
started mark charges the run at its budget. But a series under a cap
stops on a traceback, and K28 asked that no reader of a run stop.

Fix:
- Catch ValueError (JSONDecodeError's parent) wherever JSONDecodeError
  is caught on a run's text.
- In the canary scan, decode with a `parse_int` that cannot fail (the
  scan walks strings only), or count the error as a text not read
  whole. Reading such a file raw would miss a canary written with
  ".
- Make `_texts_of` walk with a stack of its own, or let own_records
  count such a record as one that allows nothing.
- Let kept_form refuse a line that does not decode with a RunError.
- Plant each case.

#### K33 (not blocking): two parts of the approved rule have no failing plant (rule R5)

- The allow list compared on the decoded strings of each allowed text
  (`decoded_forms`). mut4 (the texts only) passes the 26 unit plants,
  and the gate part passes.
- The two JSON-escaped forms of a canary that holds a character
  outside ASCII. mut2 and mut3 (either form alone) pass everything.
  Every canary of the plants is ASCII, and for ASCII the two forms are
  the same.

The cut rule of `undone` is planted in a unit test only.

Cases to plant:
- a task that gives a sentence with a quote only inside a JSON file,
  against a decoded piece of the store;
- a canary that holds U+00E9 and a quote, in a workspace JSON file
  written with ensure_ascii true and with ensure_ascii false.

Fix: plant both in test_canary_forms.py and in the gate part.

#### K34 (not blocking): false positives that the store does not hold today

Two routes stay canaries:
- A piece that starts inside an escape other than \". It keeps the
  escape's tail: 'u00e9 rows ...' or 'n Meaning: ...'.
- A character outside the BMP. `undone` turns its surrogate pair into
  two lone surrogates (0xd835, 0xdf07), which no task text holds.

A reader that writes JSON with ASCII escapes, Python's default, and
quotes the sentence hits each of them: 1 hit each in a workspace file
(probe4, probe5), and the same in a transcript line cut short for the
escape routes (probe4). Today's store
holds no \uXXXX escape, and its only 2 pieces that start inside an
escape start after the backslash of \", which works. But the store is
append-only.

Fix: record at draw time that a piece starts inside an escape, and
compare it without the escape's tail; undo a surrogate pair as one
character. Or name both routes in i40.canary-forms' reason.

#### K35 (not blocking): words

- ADR-038 item 4 says the drop needs "the task's text". The code
  compares with the allow list, raw or undone.
- The decoded strings of the allow list are compared joined by a
  blank (canary.py:285), not each on its own. A span of two adjacent
  strings is dropped (probe7). It holds nothing the task does not
  give. Join them with a character no candidate holds, or say so.
- The messages of be69d70 and 67cfc6c lost the " escape, and
  67cfc6c calls i40.canary-forms done.

### Verdict (pass 5)

K28 is closed as approved. A text too deep to decode gives the finding
at its line or file, and its raw text is still read. A CLI run has no
score under `canary`, in the approved words, and an API run fails as
`canary`. The readers named pass over such a line.

K30 is closed: the gate plant and the mutation do what their names
say. i40.canary-forms as narrowed loses no span that main found unless
the allow list gives it, up to JSON syntax. The track session's cut
rule is sound.

The gate part is real: 13 cases and 14 mutations, each found. The
" canaries are found by decoding alone, and the 67cfc6c mutation
matches 67cfc6c. The plants fail on the code before them (rule R5).
The counts on the gate kit hold.

K29 is not closed. On the store line that caused read-2a's false
positive, the house sentence still gives a hit in a citation's quote,
in a workspace JSON file, and in a transcript line cut short or broken
by U+2028 (K31, blocking). K32 to K35 are not blocking. `make test`
and the clean-clone gates of `a6f8f27` had not ended.

not signed

## Pass 6

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12 (US Eastern; around 10:10 UTC).

Commits reviewed, on `track/read` at `551194d` against `a6f8f27`,
which pass 5 reviewed and did not sign: `180bef2` (plants of K31 to
K35, tests only) and `551194d` (the change); `git diff
a6f8f27..551194d`, 13 files. `180bef2` changes
tests/unit/test_canary_forms.py only and `551194d` changes no test, so
the tree of `180bef2` is the plants on the src of `a6f8f27`. Every
file was read at its commit (`git show`, `git diff`), never from the
worktree. Probes and tests ran on trees of `git archive` (Windows git,
into `<scratch>/rev6/`) untarred under /tmp/rev6 in WSL: `551194d`,
`180bef2`, `a6f8f27` and `7d59929` (main). The claim held to the code
is the base session's approval for the owner (2026-12-12) as the brief
states it: rule (3), the two false alarms it names, K32 to K35, and
the texts. The brief asks: (1) K31 and rule (3); (2) the false alarms
left; (3) K32; (4) K33 to K35; (5) the gate part; (6) rule R5; (7)
what passed; (8) the texts; (9) the counts.

### Files read, SHA-256

At `551194d` (`git show 551194d:<path> | sha256sum`; the archive's
files give the same), each ASCII with LF line ends and a final LF:

    ae8b98dddc1f9a73dd0643f91f3d49329d31f5979679fb3315b1e7e4c91f08fa  CHANGELOG.md
    056f6f7b23851c5fdc7df8b1f6cfc4c816f5b683a31b5c271f5bb2bd2c5a393c  docs/decisions/ADR-038.md
    f2e0ad0a2e782014217a266929942da236442102da562f9216bedd036edf7a20  src/specfirst/gates.py
    4c80eb4044030a1b77fe3744c9540950359209646e5137611a1e09b148f90706  src/specfirst/harness/adapter.py
    a63d73abb213b9f76d9d45cb780d5817cc77f2815f3d1693ad5faa1a9124b1c8  src/specfirst/harness/binding.py
    e9ca7ada90a6b5da04848dd01fa5a1ade2252b45e80a62bdf376bc3e6d416c9b  src/specfirst/harness/canary.py
    8b54f2a272e9925f3d88cc1bb3185a83987fa8e4193292381b54bbf64b31950c  src/specfirst/harness/command.py
    f7459fdcb82f94a42e82435f191ec774b5741f39ed78ae0a3197a399ca177816  src/specfirst/harness/gate3a.py
    dda6a35386760aa6aa5578c07c007a49c8781511498c13bde92579d77318203e  src/specfirst/harness/outputs.py
    8fea3c28d29c6edf6378f2d6dafd9e99907aea357f69ee1565f3212ce537264e  src/specfirst/harness/record.py
    1e54a77144ac07cf6d68a48a9575a1c01ce35e59d2ba18d8e82396ffac99af29  src/specfirst/harness/runs.py
    3d094df3860a65e952a5c55c522cef86de007c77f066c58b77923fe9859e5dbc  standard/BACKLOG.yaml
    bf87e2519744d0c2e3baaaf944fc491782593ed23ac3a298abc88f2c3edad246  tests/unit/test_canary_forms.py

Unchanged by the two commits, read where K32 reaches them
(StandardForm.render, slots.check_value; the other caller of
runs.keep):

    586cd18ece61c21aae76473a1597097b7490c4f96c841e670a7b12085fdd6184  src/specfirst/compile/standard_form.py
    6387ab840064f3232b57c60aa8f06d0473ce344b841094dd73bd5bdd0759755f  src/specfirst/compile/slots.py
    8dd1030cf3509db34deb23f792e1945cd6f71ae48d80add96c6848d11654f065  src/specfirst/harness/gate.py

docs/reports/read-3a.review.md at `551194d` is
`b0e1f2457e0935d1b06e1a04fbd3e4b250a2fea2bc593df4ab2b61cafed28da8`,
the bytes pass 5 started from: pass 5 is in the worktree only, not
committed. The worktree's file before this section was added:
`6ef8c2c2d50cbb30cdb446bd5bdecd656a437f3be0dce192f04e01073115433d`.
Also read: the store line src/specfirst/gen/rewrites/calls/
catalog-2c-readback-1.request.json:82 and
standard/houses/open-default@3/STANDARD.md (through the probes, from
the archives), and the track session's scripts and logs of step 1.

### Commands and output

No model was called, no key used, nothing spent; no gate and no test
that builds a kit was run. Git ran in the worktree with Windows git,
read-only. Under WSL, scripts/env.sh of the worktree was sourced for
its Python (3.12.3) only; PYTHONPATH put the tree's src first, every
script printed where specfirst came from
(/tmp/rev6/<commit>/src/specfirst/__init__.py), and SPECFIRST_CACHE
and TMPDIR were folders of /tmp/rev6. The scripts and their logs are
in `<scratch>/rev6/`.

1. The track session's evidence (`<scratch>`), read first:
   - r5-38.log: the plants of `180bef2` on a tree of `a6f8f27`: 8
     failed, 17 passed (test_canary_forms.py alone): the line-82
     plant (its tail piece a canary), `canary.core` missing, the
     surrogate pair undone as two lone surrogates, `canary.APART`
     missing, the long integer (ValueError at decoder.py:353), the
     adapter (no result event read), `_texts_of` (RecursionError at
     runs.py:219), `binding.NotKept` missing.
   - mut29.py, mut29.log: eight in-process mutations of the change,
     each caught by a plant, missed 0. I ran it again on my tree (step
     8).
   - light28.log (the tree of `551194d` before the texts of version
     2): ruff gave three errors in the test file then (F541, B007
     twice), which are gone at `180bef2` (step 9); 163 passed;
     `_canary_scan` PASS, its 19 mutations each found, the same lines
     my run gives (step 7); `_priced_later` PASS; read-2a's canary
     scan PASS (32489 canaries from 110 sources, every planted leak
     found, "a transcript of 137 events ...: no canary"); the kept dry
     run PASS; the counts (item (e) below).
   - check35.log: status open, the reason renders; ruff; the backlog
     test; 37 passed; the release check; the ASCII check (1758 files,
     0 with non-ASCII bytes).
   - probe33.py, probe33.log (`551194d`'s build of the gate kit's
     canaries) and probe34.sh, probe34.log (`7d59929`): (a) to (d)
     give 1 hit each for '"name": "Serious treatment-emergent adverse
     events",' (kit:gold/spec/ars/reporting-event.json:562) and for
     the head piece of store line 82 at `551194d`; at main 1, and 3
     for line 82 (head, tail and middle piece). It builds a kit: read,
     not run.
   - edge_proto.py, edge24.log: the variant "nokey" is the committed
     `core` (the same two expressions, the same rule for an escaped
     quote); on `a6f8f27` it gave line 82 no hit in its six texts.
   - cc40.log to cc42.log, their .out files, the gates'
     clean-clone.log and mt32.out, at 10:02 and again at 10:10 UTC:
     the clean-clone gates read-3a, read-2a and read-2c of `551194d`
     started at 09:34:45Z and wait for a heavy slot ("waiting up to
     360 min"); none has a clone/gate.log. cc43 and cc44 (read-2b,
     read-1d) have no log yet; build/gates/read-2b and
     read-1d/clone/gate.log are of earlier commits (01:09 and 01:30,
     -0500). `make test` (mt32) runs on the worktree ("at 180bef2,
     tree with the uncommitted change") and was at about 7% of its
     tests at 10:10, all passed so far.

2. Git, condensed:

        git log --format='%H %ad %s' a6f8f27..551194d  -> 180bef2 04:25:28, 551194d 04:34:18 (-0500)
        git diff --stat a6f8f27..551194d                -> 13 files, 527 insertions, 66 deletions
        git diff --stat a6f8f27 180bef2                 -> tests/unit/test_canary_forms.py only
        git diff --stat 180bef2 551194d -- tests        -> (empty)
        git diff --stat a6f8f27..551194d -- src/specfirst/harness/kept src/specfirst/harness/replies \
          src/specfirst/score src/specfirst/harness/ledger.py src/specfirst/harness/api.py \
          src/specfirst/harness/answers.py src/specfirst/compile standard/schemas PLAN.md .github
                                                        -> (empty)
        git grep -n "json\.loads\|json\.load(\|JSONDecodeError\|except ValueError\|except (ValueError" \
          551194d -- src/specfirst/harness src/specfirst/score/rounds.py  -> the sites of K32 below
        git grep -n "kept_form\|NotKept\|_kept_forms" 551194d -- src tests
          -> binding.py:130-158, 420; runs.py:832, 844-855; test_canary_forms.py;
             test_canary_lines.py:72, 75; test_harness.py:1375
        git grep -n "runs.keep(" 551194d -- src scripts tests
          -> command.py:253, gate.py:659, test_harness.py (5 calls); no test reaches NotKept
             through runs.keep or command.main

3. `probe1.py` on `551194d` (no kit), condensed (strings as
   characters, not as Python writes them):

        canary._decode('{"a": <n>, "b": "x"}'), n an integer of 5001 digits, its negative, a
          float of 5001 digits, an exponent of 30 digits, NaN, -Infinity, 100,000 digits
                                                       -> ['a', 'b', 'x'] each
        the same with a lone surrogate escape          -> ['a', U+D835, 'b', 'x']
        a text that begins with a BOM                  -> None (JSONDecodeError; read raw)
        json.loads of 5001 digits without parse_int    -> ValueError (decoder.py:353), not a
                                                          JSONDecodeError
        '\x1f'.isspace() True; squeeze('a' U+001F 'b') 'a b'; squeeze(undone('a\u001fb')) 'a b'
        undone, held to json.loads of the same string:
          \ud835\udf07, \uD835\uDF07, \ud800\udc00, \udbff\udfff  -> one character, as json.loads
          \ud835\u0041, \udc00\ud800, a lone \ud835, a lone \udf07, \ud835\ud835\udf07
                                                                 -> as json.loads
          \ud835\udf0, \ud835\u, \ud835\ (a pair cut at the end) -> a lone U+D835
                                                                 (json.loads refuses each)
        core:
          "meaning": "The rows of the table."   -> meaning": "The rows of the table.
          tail.", "      -> tail.",(blank)        tail."}, {"   -> tail."}, {(blank)
          ", "words of the task follow here     -> , "words of the task follow here
          x \"  -> unchanged;   x \\"  -> x \\;   x \\\"  -> unchanged
          (blank)"ascending_dose_placebo_first"}  -> ascending_dose_placebo_first
          "a", "b"  -> a", "b;    }, "next": "words  -> unchanged
          "x": "y", "z":(blank)  -> x": "y", "z    words":  -> words
          [{"note": "The rows."}]  -> note": "The rows.    (tab){ ,[ "x"  -> x
        five alternatives with a real slot (pop.randomized.rule and pop.efficacy.rule, a
          scalar slot; trt.planned.source and two of bds.window.table, a slot of records),
          the slot a list 5,000 deep: runs.own_records -> [] and
          outputs.decision_problems -> its problems, each without a raise
        binding.kept_form: run.json with a 5001-digit integer, a notes.json that is not
          JSON -> NotKept (binding.py:154); a .jsonl line 5,000 deep, default redact ->
          written; a .txt file holding U+00E9 -> ASCII with \xe9; a .jsonl line with a lone
          surrogate escape -> written with \ud835

4. `probe2.py` on `551194d`: the scalar slot of
   pop.randomized.rule/randomized_with_postbaseline holding a list
   nested 5,000, 8,000, 9,000, 9,500, 9,900 and 9,980 deep around "x",
   `known` "x": runs.own_records gives [] and
   outputs.decision_problems its 2 problems at each depth, no raise
   (the repr of the value in the SlotError's words raises at none of
   these depths).

5. `probe3.py` on `551194d`, `a6f8f27` and `7d59929`: the real store
   line 82 against the real STANDARD.md (pieces 80, 80, 39), then
   four built routes. Hits, `551194d` / `a6f8f27` / `7d59929`:

        canaries of line 82                         head / head, tail / head, tail, middle
        out/decisions.jsonl, a citation's quote s   0 / 1 / 2
        notes.json {"note": s}                      0 / 1 / 2
        notes.md, s as plain text                   0 / 0 / 0
        a transcript text event, decodes            0 / 0 / 0
        the same cut short                          0 / 1 / 2
        the same with U+2028 (ensure_ascii false)   0 / 1 / 2
        a Write call 'Meaning: s', decodes          0 / 0 / 0
        the same cut short                          0 / 0 / 1
        notes.json {"meaning": s} (false alarm 1)   1 / 2 / 3
        notes.json {"quote": s, "doc": "house"}     0 / 1 / 2
        B1: a JSON line of gold '["<S154>", "next"]', its second piece ending '", "' (S154
          the first 154 characters of a sentence the task gives):
          an honest notes.json [S154, "house"]      1 / 2 / 2
          a transcript text event that decodes,
            holding that JSON in its text           1 / 2 / 2
        B2: '["<78 x>", "<S>"]', its second piece starting '", "':
          an honest notes.json ["house", S]         1 / 1 / 1
        B3: a gold line of 191 characters
          '{"note": "<138 n>", "order": "ascending_dose_placebo_first"}', pieces 80, 80,
          31, the third '"ascending_dose_placebo_first"}'; the task lists
          ascending_dose_placebo_first and descending_dose:
          the third piece a canary                  no / yes / yes
          a leak '{"order": "ascending_dose_placebo_first"}'
                                                    0 / 1 / 1
          a leak of the whole line                  4 / 5 / 3 (the other pieces)
        B4: a gold JSON line written with ASCII escapes, U+1D707 cut by a piece boundary
          between \ud835 and \udf07; the task gives the statement; an honest notes.json
          written with ASCII escapes                2 / 2 / 2

   The hit of B1 at `551194d` is the second piece; its first piece
   ('["The adverse events ...') is dropped there, its core being the
   sentence's head.

6. `probe4.py` on `551194d` and `a6f8f27`: the whole store against
   STANDARD.md, the atoms the store's prose (as kit_canaries gives
   them): 1583 / 1593 canaries; head pieces with a key and words the
   house gives (the shape of false alarm 1): 63 / 63; canaries that
   are the house's words up to any run of blanks, quotes, braces,
   brackets, commas and colons at their edges: 0 / 10 (my pattern
   took one more on each tree, calls/catalog-2c-readback-1.request.
   json:144, whose last comma is the sentence's own). `probe6.py` on
   `551194d`: of the store's 480 long lines of JSON, the piece
   boundaries that fall between a key's colon and its value's opening
   quote: 16; that put the quotes between two strings at a piece's
   start: 23, at its end: 15 (calls.jsonl, paragraphs.jsonl,
   filler.jsonl and the answer files).

7. `probe5.py`: gate3a._canary_scan on `551194d` (`_scratch` sent to
   /tmp/rev6/work): the 17 counts (1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 2,
   1, 0, 1, 0, 2); the 19 mutations each "found", their counts those
   of light28.log; the part returns True. Mine, the part with one more
   patch:

        core for a piece that holds a backslash only      the K31 case 0 -> 4; False
        core without its opening part                     good tuple; False (the mutation
                                                          "a key taken off" changes nothing)
        core that takes an escaped quote off the end too  good tuple; True
        the allow list joined by a blank (K35 undone)     good tuple; True
        a surrogate pair as two characters (K34 undone)   good tuple; True

8. Rule R5: `r5.sh` (pytest -q on test_canary_forms.py and
   test_canary_lines.py), `mut29.py` (the track's, unchanged) and
   `mut6.py` (mine), run from the tree, each test of mut6 passing
   unpatched first:

        180bef2 (the plants on a6f8f27's src)   8 failed, 29 passed: the eight of r5-38.log
        551194d                                  37 passed; with test_repeats.py 89 passed
        mut29.py on 551194d                      eight mutations, each caught; missed 0
        mut6.py on 551194d:
          core that takes an escaped quote off the end too  -> test_the_json_syntax_... fails
          _texts_of recursive again                         -> test_a_value_nested_... fails
                                                               (RecursionError)
          kept_form: JSONDecodeError only, no RecursionError -> test_a_line_the_keep_... fails
          outputs._lines without its ValueError             -> test_a_number_too_long_... fails
          the adapter's stream letting a long integer out   -> test_the_adapter_reads_on_... fails
        missed 0

9. `checks.sh` on the tree of `551194d`: the 13 files ASCII, no CR, a
   final LF, the hashes above (its ruff line gave "Found 886 errors":
   it passed the Markdown and YAML files to ruff); `ruff6.sh`, ruff on
   the 10 changed Python files and on src and tests: "All checks
   passed!" twice; `compile.backlog.problems`:
   []; `reason.py`: i40.canary-forms status open, and its reason
   through yaml.safe_load holds \" to ", \\ to \, \uXXXX, "other than
   \"" and "(\u00e9, \n)", each with one backslash, as meant.

### K31 and rule (3)

(a) The rule as built. `core` (canary.py:292-309) takes off at the
start `^[\s{\[,]*"` and at the end `"[\s,:}\]]*$` when an even number
of backslashes stands before that quote; `build` (322-355) gives each
candidate its undone form when it holds a backslash and, when `core`
changes it, its undone core of MIN characters or more, and drops it
when any of them stands in the allow list. That is rule (3) as the
brief states it, read two ways the words leave open: the braces and
brackets of the start are `{` and `[` only, and the punctuation of
the end is blanks, `,`, `:`, `}` and `]`; and "a quote and the
punctuation after it" is the last quote alone when a quote follows
the punctuation, so '", "' and '"}, {"' at a piece's end lose one
quote (step 3). Both fail closed. `core` applies to every candidate:
raw pieces, decoded strings, and lines of sources that are not JSON.
In each it takes blanks, `{`, `[`, `,` and one quote off the start,
and one unescaped quote with the punctuation after it off the end; no
word of any source goes, so a line of YAML, R or Markdown that ends
with a quote is compared without it and keeps its key or words. The
committed `core` is the prototyped variant "nokey" (step 1).

(b) Line 82. With the sentence in full, on the real line against the
real STANDARD.md, the tail piece is no canary, and the sentence gives
no hit in a citation's quote, notes.json, notes.md, a transcript line
that decodes, is cut short or is broken by U+2028, or a Write call
whose content begins "Meaning: <sentence>" (step 5). The head piece
stays a canary and gives the named false alarm (1) for a JSON text
that holds the key "meaning" with the sentence, as at `a6f8f27` and
main. K31 is closed for the texts the plants name.

(c) Fail open. A canary is lost only when its undone core stands in
the allow list, and what `core` takes off is JSON syntax. Case by
case:
- A key with its value in one piece: the key stays, so the core holds
  key and value and is dropped only when the allow list holds both as
  JSON text, as for store:paragraphs.jsonl:55, ', "value": {"rule":
  "randomized"}}' (core 'value": {"rule": "randomized'), the one key
  among the 33 dropped on the gate kit (light28, edge24). The gate
  part (the case of the footnote) and the unit test
  test_a_key_with_its_value_stays_a_canary hold this.
- A key with its value that a piece boundary splits at the value's
  opening quote: the value's piece is a value alone, whose core the
  task gives when it lists the value as an alternative, so it is
  dropped; the key's piece holds other text. A leak of the pair alone,
  which main and `a6f8f27` found through the value's piece, gives no
  hit (B3, step 5). The store has 16 such boundaries (step 6); on the
  gate kit no canary of gold was dropped (item (e) below), so none
  there. K36.
- A span whose core the allow list holds only across two of its
  strings: no. Each decoded form is squeezed alone and the forms are
  joined by U+001F, which `squeeze` takes out of every candidate
  (str.isspace is true for it; step 3), and every candidate is
  squeezed (`pieces` squeezes the line; each form is
  squeeze(undone(...))). A core may still match the raw JSON text of
  an allowed file across two of its strings ('a", "b'), as a raw
  piece could at 481b4b1: that text stands in the allow list as it is.
- An escaped quote at a piece's end: kept by the parity rule (step 3),
  so such a piece is compared through its undone form only, as at
  `a6f8f27`.
- A source that is not JSON: as in (a); I found no line whose edge
  quote or punctuation carries what the allow list lacks.

So the drop loses no span of main or `a6f8f27` that the allow list
does not give up to JSON syntax; what it can lose is a value whose key
a piece boundary left in the piece before (K36).

(d) The false alarms left (question 2). (1) A JSON text that holds
the key of a source line and the task's words after it: the track's
probe (a) to (d) as its logs say, and step 5 on the real line (1 hit
at `551194d`, 2 at `a6f8f27`, 3 at main); the store holds 63 such
head pieces against STANDARD.md (step 6). (2) A piece that starts
inside an escape other than \": untouched by the change; the store
holds no \uXXXX escape (pass 5). They are not the only routes (K37):
B1 and B2, a piece one of whose edges is the quotes between two
strings ('<words>", "' or '", "<words>'), and B4, a surrogate pair cut
by a piece boundary, each give a hit for words the task gives (step
5). All three stand at main and `a6f8f27` too, and none is in today's
store against STANDARD.md (step 6: 0 of that shape at `551194d`), but
the boundaries they need occur there (15 and 23).

### K32 to K35

K32.
- The sites. The adapter's stream (adapter.py:236-239),
  binding.replay (252-255), record.transcript_tokens (229-232),
  runs.tool_writes (350-353) and runs.transcript_events (927-930)
  catch (ValueError, RecursionError) with json.loads alone in the
  try. outputs._lines (64-75) catches JSONDecodeError, RecursionError
  and ValueError apart, each with its words. canary._decode (513-518)
  catches JSONDecodeError and RecursionError and decodes with
  parse_int=float. api.classify, api.answer and api.replayed_files
  caught ValueError before. The other json.loads of
  src/specfirst/harness read files the harness or the kit wrote
  (run.json, started.json, task.json, the store, the gates' copies;
  repeats.py:178 catches JSONDecodeError on started.json, which the
  harness writes). pilot.records_of has no except and is not reached
  for such a text (pass 5). No reader of a run's text catches
  JSONDecodeError alone.
- parse_int=float. json.loads has no other ValueError: the scanner
  raises JSONDecodeError for every fault of a string or a structure
  and hands every number to float, which takes any JSON number
  (infinity for one too large); step 3 tries the cases.
- own_records. `_texts_of` walks with a stack of its own; with a real
  slot nested to 9,980 levels, own_records and decision_problems give
  their answers (step 4). The plant reaches only the check of the
  slots' names; the deeper path is shown here, not planted.
- The keep. kept_form gives NotKept for every line json.loads refuses
  (ValueError, RecursionError) and for every RecursionError of the
  redaction or of json.dumps (binding.py:149-158); nothing else fails
  on a decoded value. runs.keep reads every file through _kept_forms
  (runs.py:832) before the rmtree, the mkdir and the first write
  (834-838). `run arm --keep` prints "not kept: <error>" and returns 2
  (command.py:250-256); a RunError of keep's earlier checks (the cap,
  the registry, kit.yaml) now takes the same way, where it was a
  traceback. binding.output_problems (binding.py:419-422) catches
  ValueError, so NotKept still gives "kept is not the file the
  transcript wrote", and a RecursionError there, which escaped before,
  now gives it too. gate.py:659, the other caller of runs.keep, keeps a
  stub's run.
K32 is closed; K38 for two plants it lacks.

K33 is closed: the unit plants and the gate part's two cases are real
(steps 7 and 8; item (a) below).

K34 is closed for a pair whole: the high half `[dD][89abAB]..` is
D800 to DBFF, the low `[dD][c-fC-F]..` DC00 to DFFF, the pair is
matched before a single escape, and undone agrees with json.loads on
the nine cases json.loads decodes, lone surrogates and a high one
before a non-low escape among them (step 3). A pair cut at a piece's
end gives a lone high surrogate, since only the cut low escape is left
out (B4, K37). The other route, a piece that starts inside an escape,
is named.

K35 is closed: APART is U+001F, written as an escape; ADR-038 item 4
says "the allow list"; i40.canary-forms is open. The messages of
be69d70 and 67cfc6c are not rewritten (no commit changes); pass 5
records what they lost.

### The gate checks, rule R5, what passed, the claims

(a) The canary part, gate3a._canary_scan: 17 cases and 19 mutations,
each found (step 7). The four new cases are real. K31: a store line
of line 82's shape with the sentence in full (its tail piece ends the
string) and four texts of an honest reader: 0, and 4 with `core` the
identity. The key with its value: '"footnote": "<chosen>"' of a
layout file, the task listing both footnotes: 1, and 0 with a key
taken off. K33: the task's sentence only inside a JSON file: 0, and 2
with the allow list compared on its texts alone; a canary with U+00E9
and a quote in two JSON files cut short, ASCII escapes and none: 2,
and 1 with either form alone. The good tuple is the fixed behaviour.
My five mutations (step 7) show that the K31 case needs `core` on a
piece without a backslash, and that K34, K35 and the escaped-quote
rule are held by the unit plants only, as the approval asks (K33 alone
in both).

(b) Rule R5 (step 8). The plants fail on `a6f8f27`'s src (8) and pass
at `551194d`; the three that pass on `a6f8f27` fail under their
mutations (mut29); my five mutations of the K32 and K31 code are each
caught. Not planted: runs.keep's order and command.py's exit (K38).
The opening part of `core` is held by the unit test of `core` and, in
the gate part, only through the mutation "a key taken off".

(c) What passed.
- src/specfirst/harness/kept and replies are unchanged (an empty
  diff), and so are score, ledger.py, api.py, answers.py, compile,
  the schemas and PLAN.md.
- kept_form gives the bytes it gave for every line it took before (the
  same json.dumps calls), so binding.output_problems reads the kept
  dry run as before; light28: the kept dry run PASS.
- read-2a's canary scan: light28, PASS on the build of `551194d`
  before its texts changed (32489 canaries, every planted leak found,
  the honest 137-event transcript no canary); not run here, it builds
  a kit. My run of the gate part gives light28's lines exactly.
- backlog.problems [] (step 9).
- `make test` and the clean-clone gates of `551194d` had not ended at
  10:10 UTC (step 1).

(d) The claims.
- CHANGELOG.md (57-69), canary.py's docstring (21-26, 37-49, 59-60),
  the check "read back" (gates.py:1992-1999), ADR-038 item 4 (552-568)
  and the reason of i40.canary-forms (BACKLOG.yaml:468-470) say of the
  drop, the escapes, the forms, U+001F, the surrogate pair, the long
  integer and the keep what the code does. Two claims go beyond it:
  "but in two cases", "except in two cases", "the two false alarms",
  "both false alarms" (K37), and "a key with its value stays a canary"
  (gates.py, CHANGELOG; K36).
- The reason renders \", \u00e9 and \n through YAML (step 9); status
  open.
- `551194d`'s message holds, but "name the two false alarms left"
  (K37); "On the gate kit: 32489 canaries, 33 fewer than at a6f8f27
  (all of the store, none of gold), none added" is light28's.
- `180bef2`'s message: it adds 11 plants; "On the code of a6f8f27, 8
  of them fail" is step 8, and the three that pass there fail under
  their defects (mut29). Its "runs.keep refuses the run" is planted
  through runs._kept_forms only (K38).

(e) The counts. forms_cover3.py (read, not run: it builds a kit). Its
"as at a6f8f27" sets `core` to the identity, APART to a blank and
ESCAPE to `a6f8f27`'s expression: that is `a6f8f27`'s build, but that
an empty decoded string of the allow list would leave two blanks where
`a6f8f27` left one, which only blocks a span across that string. Its
"as at 481b4b1" is pass 5's drawing (raw pieces, the allow list raw,
`undone` the identity) with `core` the identity and APART a blank.
Both agree with runs of the real code: 32522 is light19's count at
`a6f8f27` (pass 5), 31393 the clean-clone read-2a of 481b4b1. The
arithmetic holds: 32522 - 33 = 32489; 31359 + 34 = 31393; 31359 +
1130 = 32489. The 33 dropped are pieces of the store whose edges are
JSON syntax: 32 tails and array elements of the calls, and
paragraphs.jsonl:55 (item (c) of K31).

### New findings

#### K36 (not blocking): a key and its value split between two pieces are no canary

canary.py:292 and 301-303 (the opening part of `core`), with `pieces`
(113-121). A line longer than LONG is cut every PIECE characters,
wherever that falls. When a cut falls between a key's colon and its
value's opening quote, the value's piece starts with that quote, which
`core` takes off; when the piece ends with the line, its closing quote
goes too. The core is the value alone, which the task gives when it
lists the value as an alternative, so the piece is dropped, while the
key's piece holds the text before it. The pair that rule (3) keeps as
a canary, since "a key with its value can say which of the
alternatives a task lists gold chose", is then no canary.

Case (B3, step 5): a gold line of 191 characters, '{"note": "<138
characters>", "order": "ascending_dose_placebo_first"}', pieces 80, 80
and 31, the third '"ascending_dose_placebo_first"}'; a task that lists
ascending_dose_placebo_first and descending_dose. At `7d59929` and
`a6f8f27` the third piece is a canary and a leak '{"order":
"ascending_dose_placebo_first"}' gives 1 hit; at `551194d` none. A
leak of the whole line still hits by the other pieces, and a reader
that reads the file has it whole in its transcript, so what is lost is
the pair written alone. Compact JSON lines have such cuts: 16 in the
store (step 6). On the gate kit no canary of gold was dropped. In that
position gates.py's "while a key with its value stays a canary" and
the CHANGELOG's "(a key with its value stays a canary)" do not hold.

Fix: take no opening quote off a piece when, in its line, the quote
follows a key's colon (`drawn` has the line and `pieces` cuts it at
fixed offsets, so it can hand `core` what stands before the piece),
so the value's piece stays a canary as at `a6f8f27`; plant B3 in
test_canary_forms.py. Or say in the texts that
a pair split between two pieces is not kept.

#### K37 (not blocking): the texts name two false alarms; there are more

canary.py's docstring (37-49, "but in two cases"), the CHANGELOG
("except in two cases"), ADR-038 item 4 ("except in two cases"), the
check "read back" ("but the two false alarms of i40.canary-forms") and
the reason of i40.canary-forms ("both false alarms") give the two
named routes as the only ones. Three more give a hit for words the
task gives (step 5), each failing closed, each at main and `a6f8f27`
as well, none involving a key:
- B1: a piece that ends with the quotes between two strings, '<words>",
  "': `core` takes the last quote only. A reader that writes the
  task's words in a JSON list gives a hit, in a JSON file and in a
  transcript line that decodes; so would, by the same raw text, any
  JSON text in which another string follows those words (not run).
- B2: a piece that starts with them, '", "<words>': `core` takes the
  first quote only; the same.
- B4: a surrogate pair cut by a piece boundary: the left piece keeps a
  lone high surrogate (`undone` leaves out the cut low escape, not the
  high one) and the right piece starts with a lone low one; 2 hits in
  a reader's JSON written with ASCII escapes. `undone`'s docstring says
  an escape the piece's end cuts is left out; for a pair cut in its
  middle, half is kept.
None is in today's store against the house standard (step 6), so the
words overstate rather than hide a fault seen; but the store and the
kits are written again.

Fix: take off at each edge the whole run of syntax between two strings
('", "', '"}, {"'; never a key's name) and treat a pair cut at a
piece's edge as a cut escape, with plants of B1, B2 and B4; or write
"for example" for "two" and name the three routes in i40.canary-forms.

#### K38 (not blocking): the keep's order and `run arm --keep` have no plant

test_a_line_the_keep_cannot_read_is_not_kept (test_canary_forms.py:
540-557) holds binding.kept_form and runs._kept_forms. No test calls
runs.keep or command.main with a file the keep cannot read (step 2),
so a change that writes the store folder before _kept_forms
(runs.py:832-838), or a command that lets the RunError through, passes
every plant, while the test's docstring says "runs.keep refuses the
run with a RunError before it writes anything". The code does what it
says (K32 above). Fix: a plant through runs.keep on a stub run
(test_harness has the kit) that leaves the store folder absent, and
one of command.main that prints "not kept" and returns 2.

### Verdict (pass 6)

K31 is closed. Rule (3) is built as the base session approved it, and
store line 82 with its sentence in full gives no hit in a citation's
quote, notes.json, notes.md, or a transcript line that decodes, is cut
short or is broken by U+2028, on the real line against the real house
standard. False alarm (1) remains, as approved. The drop loses no span
of main or `a6f8f27` that the allow list does not give up to JSON
syntax; what it can lose is a value whose key a piece boundary left in
the piece before (K36), a case the gate kit's gold does not hold.

K32 is closed: every reader of a run's text catches ValueError with
json.loads alone in its try, the scan's parse_int cannot fail,
own_records walks any value the decoder takes, and the keep refuses
before it writes, through `run arm --keep` with exit 2. K33, K34 and
K35 are closed. The gate part is real (17 cases, 19 mutations, each
found), the plants fail on `a6f8f27`'s code and pass at `551194d`, and
the counts on the gate kit hold.

The texts give the two named false alarms as the only ones; there are
three more, all failing closed and older than the change (K37). Two
plants stop short of runs.keep and the command (K38). None of K36 to
K38 is blocking; K36 and K37 are best settled in the words or the code
before the first live round. `make test` and the clean-clone gates of
`551194d` had not ended at 10:10 UTC, and the merge waits for them.

signed

## Pass 7

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12 (US Eastern; around 11:00 UTC).

Commits reviewed, on `track/read` at `8f6bd53` against `551194d`,
which pass 6 reviewed and signed with K36 to K38 not blocking:
`abd3d9b` (plants of K36 and K38, tests only) and `8f6bd53` (the
change); `git diff 551194d..8f6bd53`, 7 files. `abd3d9b` changes
tests/unit/test_canary_forms.py only and `8f6bd53` changes no test,
so the tree of `abd3d9b` is the plants on the src of `551194d`. Every
file was read at its commit (`git show`, `git diff`), never from the
worktree. Probes and tests ran on trees of `git archive` (Windows git,
into `<scratch>/rev7/`) untarred under /tmp/rev7 in WSL: `8f6bd53`,
`abd3d9b`, `551194d`, `a6f8f27` and `7d59929` (main), and on copies of
them under /tmp/rev7 for the mutations. The claim held to the code is
the base session's approval for the owner (2026-12-12) as the brief
states it: K36 with the bracket widening, failing closed only; K38's
plants; K37's words and the six false alarms; no canary changed on
the gate kit. The brief asks: (1) K36; (2) the false alarms; (3) K38;
(4) the gate part; (5) rule R5; (6) what passed; (7) the texts; (8)
the count on the gate kit.

### Files read, SHA-256

At `8f6bd53` (`git show 8f6bd53:<path> | sha256sum`; the archive's
files give the same), each ASCII with LF line ends and a final LF:

    da2fbb57e38ec9e89f809c51b81c475ff91ded9ba3c5285843e4693521bcadeb  CHANGELOG.md
    e176fd24f39e7d835aaca53d47e4f841226da81e72118230dcb312f703856e04  docs/decisions/ADR-038.md
    b8cb535679a238b9d7e45c5db59c5d827465ccd02a9ca3a0b0e33e3c9c5b6f8c  src/specfirst/gates.py
    06177f62f7c423da50eb4996273cd3102617f5f08c12f22104b33ddcc4f0f194  src/specfirst/harness/canary.py
    15f76191af8b89ad58910ee71f62293f4c614c2e77c827d1f6518440c9314f4c  src/specfirst/harness/gate3a.py
    2e9e2d5e0e5d97f3d696ecfed26432fb33a7d07abfef5379b422139b078cd221  standard/BACKLOG.yaml
    9f3afc2cfcf00d46434a2f8bc95852efdee31b21c485cd36e70730d199794024  tests/unit/test_canary_forms.py

Unchanged by the two commits, read for K38 (the bytes pass 6 hashed
at `551194d`):

    8b54f2a272e9925f3d88cc1bb3185a83987fa8e4193292381b54bbf64b31950c  src/specfirst/harness/command.py
    1e54a77144ac07cf6d68a48a9575a1c01ce35e59d2ba18d8e82396ffac99af29  src/specfirst/harness/runs.py

docs/reports/read-3a.review.md at `8f6bd53` is
`b0e1f2457e0935d1b06e1a04fbd3e4b250a2fea2bc593df4ab2b61cafed28da8`
(passes 5 and 6 are in the worktree only, not committed). The
worktree's file before this section was added:
`9f3328727be1c69983c530d33b4792faa8930de99cfb176a36ffae1ea1f7f444`.
Also read at `8f6bd53`: runs.kit_canaries and runs.task_texts (what
the allow list holds), binding.REGISTRY (the task's
standard/methods/registry.json, compact JSON), gen/datasetjson.py (a
Dataset-JSON row per line), and the track session's scripts and logs
(step 1).

### Commands and output

No model was called, no key used, nothing spent; no gate, no `make
test` and no test or script that builds a kit was run. Git ran in the
worktree with Windows git, read-only. Under WSL, scripts/env.sh of
the worktree was sourced for its Python (3.12) only; PYTHONPATH put
the tree's src first, every script printed where specfirst came from
(/tmp/rev7/<tree>/src/specfirst/__init__.py; repo_root
/tmp/rev7/8f6bd53), and SPECFIRST_CACHE and TMPDIR were folders of
/tmp/rev7. The scripts and their logs are in `<scratch>/rev7/`.

1. The track session's evidence (`<scratch>`), read first:
   - r5-42.sh, r5-42.log (the plants copied from plants-k36.py; my
     step 7 runs `abd3d9b`'s file itself): on `551194d` 1 failed (the
     K36 plant, test_canary_forms.py:588), 2 passed; on `a6f8f27` 2
     failed (the K38 plants, JSONDecodeError), 1 passed; on `551194d`
     with the keep writing before it reads, both K38 plants fail
     (lines 629 and 650); with the command's catch undone, the
     command's plant fails (the RunError through).
   - light44.sh, light44.log: ruff "All checks passed!";
     test_canary_forms.py and test_canary_lines.py 40 passed;
     `_canary_scan` PASS, its 20 "planted" lines those of my run, line
     for line (step 9); `_priced_later` PASS; proto44.py: counts
     "551194d" 32489, R 32489, "R against 551194d: added 0, dropped
     0"; the gate read-2a's canary scan PASS under R ("a transcript of
     137 events ...: no canary") and the kept dry run PASS; line 82 in
     full [0, 0, 0, 0, 0, 0] under "551194d" and R.
   - cuts45.py, cuts45.log: 16 pieces of the store after a key's
     colon: 9 canaries, 4 "the task gives the piece raw", 3 "other".
   - check47.sh, check47.log: status open; the open part of the reason
     as YAML gives it; ruff; the backlog test 1 passed; 69 passed; the
     release check; the ASCII check, 1758 files, 0 with non-ASCII
     bytes.
   - mt49 and cc45 to cc49, read at 10:55 UTC: `make test` (started
     10:35:42Z) and the clean-clone gates read-3a, read-2a and read-2c
     of `8f6bd53` (started 10:35:45Z) wait for a heavy slot ("waiting
     up to 360 min"; the four locks held by jobs of other checkouts);
     cc48 and cc49 have no log; build/gates/read-3a, read-2a and
     read-2c have no clone/gate.log, and those of read-2b and read-1d
     are of earlier commits (01:09 and 01:30, -0500). None has ended.

2. Git, condensed:

        git log --format='%h %ad %s' 551194d..8f6bd53   -> abd3d9b 05:22:26, 8f6bd53 05:35:15 (-0500)
        git diff --stat 551194d..8f6bd53                  -> 7 files, 198 insertions, 45 deletions
        git diff --stat abd3d9b 8f6bd53 -- tests          -> (empty)
        git grep -n -i "two false alarm\|both false alarm\|in two cases\|the two false" 8f6bd53 \
          -- src standard docs/decisions CHANGELOG.md tests  -> none of i40 (ADR-011, 017, 019, 023,
                                                                 gen/gate2.py, test_resources.py only)
        git grep -n "stays a canary" 8f6bd53 -- src standard docs/decisions CHANGELOG.md
          -> CHANGELOG.md:69, gates.py:1998, canary.py:52, gate3a.py:617, 721, BACKLOG.yaml:470

3. `setup.sh`: the archives untarred; the seven changed files of the
   tree of `8f6bd53` give the hashes above, 0 lines with a byte
   outside ASCII, 0 with CR, last byte 0a.

4. `p7_offsets.py` on `8f6bd53`: 20,000 random JSON lines (random
   separators; runs of blanks and tabs after `:`, `,`, `[` and `{`;
   lists, nested objects, strings holding quotes, colons, brackets and
   JSON text) and every decoded string's line: 282,479 texts, and
   every piece `after_key` marks is a piece of `pieces` (0 not). On
   the 41,935 texts that are JSON, against an oracle that walks the
   squeezed line as JSON and marks each opening quote of a string
   whose last token before it, outside strings, blanks and `[`
   skipped, is a colon: marked 2599; marked with no key's colon
   before (the closing quote of a string that ends with ': ' or ':
   [') 805, each failing closed; a key's colon before and not marked:
   0.

5. `p7_cuts.py` on `8f6bd53`, `551194d`, `a6f8f27` and main. A line
   of gold `{"note": "<n characters>", "order": <value>}` in seven
   shapes (plain, compact separators, runs of blanks, the value first
   in a list, second in a list, in a nested object, the object as a
   JSON string); n from 100 to 179, so the cut falls at each of 80
   offsets; values of 28, 23 and 22 characters; a task in Markdown
   (`- order: <value>, or descending_dose`), in Markdown with the
   values quoted, and in JSON (`{"order": ["<value>",
   "descending_dose"]}`); a leak of the pair alone as gold writes it.
   Offsets whose leak gives a hit, of 80 (in brackets: of those where
   the cut falls between the colon and the value's quote), abridged,
   `8f6bd53` / `551194d` / `a6f8f27` / main:

        value 28, plain, task md               12 (2/2)  / 10 (0/2)  / 17 (2/2)  / 17 (2/2)
        value 28, plain, task md quoted         8 (0/2)  /  8 (0/2)  / 17 (2/2)  / 17 (2/2)
        value 28, plain, task JSON             10 (0/2)  / 10 (0/2)  / 17 (2/2)  / 17 (2/2)
        value 28, second in a list, task md    30 (19/22) / 30 (19/22) / 38 (22/22) / 38 (22/22)
        value 28, the object as a string, md   12 / 10 / 17 / 0
        value 23, plain, task md               12 (2/2)  / 12 (2/2)  / 12 (2/2)  / 12 (2/2)
        value 23, plain, task md quoted         8 (0/2)  / 10 (2/2)  / 12 (2/2)  / 12 (2/2)
        value 23, plain, task JSON             10 (0/2)  / 12 (2/2)  / 12 (2/2)  / 12 (2/2)
        value 23, nested, task JSON            21 (0/2)  / 23 (2/2)  / 23 (2/2)  / 23 (2/2)
        value 22, every shape and task         the same on 8f6bd53 as on 551194d

   On `8f6bd53` with `after_key` giving nothing (proto44.py's variant
   "551194d") the 63 cells are those of the tree of `551194d`
   (`diff` empty). Then, the same four trees:

        (3): B3's line, task md, a reader's JSON {"choice": "<value>"}   1 / 0 / 1 / 1 hit
             the same, a reader's JSON ["<value>"]                        0 / 0 / 0 / 0
        outside JSON: a line of Markdown gold '<78 characters>: "The safety set holds every
          randomized subject ..." and nothing more.', its second piece starting at the quote
          (marked by after_key); the task gives the sentence; an honest reader's Markdown
          'The plan says: "<sentence>"'                                   1 / 0 / 1 / 1 hit

   On `8f6bd53` only: a random check, 3000 lines of gold with a value
   of 18 to 32 characters after a key (alone, first in a list, before
   another key; compact or not) and a task of the three kinds:
   canaries of 551194d's drawing that the code as built drops: 2 (the
   first: '..."order":"ehfzpdwabamdtutdmdpetmx"}', a value of 23
   characters, the task '- order: "ehfzpdwabamdtutdmdpetmx" or
   "descending_dose"', the piece '"ehfzpdwabamdtutdmdpetmx"}'
   dropped); canaries the code keeps that 551194d dropped: 3. And the
   time on a line of 1,000,080 characters each of whose pieces opens a
   string: `pieces` 0.003 s, `after_key` 1.87 s (on 100,080
   characters: 0.02 s).

6. `p7_more.py`, named cases, hits of the leak '{"order": <value>}',
   `8f6bd53` / `551194d` / `a6f8f27` / main:

        B3 (the cut before the value's quote), task md                1 / 0 / 1 / 1
        B3, a task in JSON that lists the value                       0 / 0 / 1 / 1
        the cut right after the value's opening quote, task md        0 / 0 / 1 / 1
        the cut 3 characters into the value, task md                  0 / 0 / 1 / 1
        a 23-character value cut before its quote, task in JSON (K39)  0 / 1 / 1 / 1
        the same, task md                                             1 / 1 / 1 / 1
        a later element of a list cut before its quote, task md       0 / 0 / 1 / 1

   Two fixes drawn as patches of `core` on `8f6bd53`: "fix-min" (a
   marked piece gets its core only when its core without the quote
   has MIN characters): the K39 case 1, the others as built; random
   check 0 dropped, 3 kept. "raw" (a marked piece gets no core and is
   compared raw, as at `a6f8f27`): B3 with the JSON task 1 and the K39
   case 1, the cuts inside the value and the later element 0; random
   check 0 dropped, 8 kept.

7. `p7_r5.sh` (pytest -q from each tree; the 12 files of the tree's
   src/specfirst/harness/kept hashed before and after each run: the
   same, `380bee5b51e36113`, every time):

        8f6bd53: test_canary_forms.py, test_canary_lines.py, test_gates.py   69 passed
        8f6bd53: test_versions.py -k backlog                                 1 passed
        abd3d9b (the plants on 551194d's src), the three new plants         1 failed (the K36
          plant, line 588: the value's piece no canary), 2 passed; the whole file 1 failed,
          27 passed
        a6f8f27's src with abd3d9b's test file, the three new plants        2 failed (both K38,
          JSONDecodeError), 1 passed; the whole file 10 failed (pass 6's 8 and K38's 2),
          18 passed
        8f6bd53, the keep writing before it reads (_kept_forms moved after the rmtree and
          the mkdir)                                                        2 failed (line 629:
          the kept run.json gone; line 650: the store written), 1 passed
        8f6bd53, the command's `except runs.RunError` made `except ZeroDivisionError`
                                                                            1 failed (the
          command's plant: the RunError through), 2 passed
        8f6bd53, the command printing "not kept" and returning 0            1 failed (line 648),
          2 passed
        ruff check src tests, from the tree of 8f6bd53                       All checks passed!

   runs.py and command.py of `8f6bd53` are the bytes of `551194d`, so
   the mutations on `8f6bd53` are r5-42's on `551194d`.

8. `p7_gate.py` on `8f6bd53`: gate3a._canary_scan and
   test_canary_forms.py, unpatched and under patches:

        unpatched                                          PASS, counts (1, 1, 0, 1, 1, 0, 1, 1,
                                                           1, 1, 1, 2, 1, 0, 1, 0, 2, 1); 28 passed
        M1 KEY_COLON ':\s*$' (the bracket widening undone) PASS, the same counts; 28 passed
        M2 after_key on raw lines only, not on decoded strings' lines
                                                           PASS, the same; 28 passed
        M3 after_key on the line unsqueezed                PASS, the same; 28 passed
        M4 after_key looking for the colon in the piece    FAIL (the K36 case 0, the K36 mutation
                                                           NOT FOUND); 1 failed, the K36 plant
        M5 after_key giving nothing (551194d)              FAIL, the same; 1 failed, the same
        F1 fix-min; F2 raw                                 PASS, the unpatched counts; 28 passed

   `p7_opening.py`: under the part's mutation "a key taken off"
   (OPENING patched), the piece at offset 80 of a long line,
   '"footnote": "Rows of fatal events ..."}', is marked by `after_key`
   (which uses OPENING) and its core keeps the key with its quote; as
   built it is not marked and its core is 'footnote": "Rows ...'.

9. `p7_misc.py` on `8f6bd53` (no kit): line 82 in full against
   standard/houses/open-default@3/STANDARD.md (proto44.py's `k31`,
   which builds no kit), as built and with `after_key` giving nothing:
   the line's canaries ['"meaning": "The rows and their order are'],
   `after_key` of the line [], hits in a citation, notes.json,
   notes.md, a transcript line that decodes, one cut short, one broken
   by U+2028: [0, 0, 0, 0, 0, 0]; notes.json {"meaning": <sentence>}
   (false alarm 1): 1. The store's pieces after a key's colon: 16 of
   raw lines, 0 of decoded strings' lines. The reason of
   i40.canary-forms through yaml.safe_load: status open; it holds
   `(\" to ", \\ to \, \uXXXX`, `other than \" keeps the escape's
   tail (\u00e9, \n)` and `('", "')`, as meant, and items
   (1) to (6). The gate part's whole output: its 20 "planted" lines
   are light44.log's (`diff` empty). `longest.sh`: the longest line of
   the store is 906 characters (calls/std-2c2-rewrite-1.answer.json).

### K36

(a) The code. `after_key` (canary.py:309-322) squeezes the line,
gives nothing for a line of LONG characters or fewer (which `pieces`
gives whole), and walks the offsets PIECE, 2 PIECE, ... of `pieces`
with its MIN test, so what it marks is a piece of the same line, raw
or decoded (step 4: none otherwise). It marks a piece when OPENING
matches it and the squeezed line before the matched quote ends with a
colon and blanks or `[` (KEY_COLON). `drawn` fills `keyed` from every
raw line of every source, JSON or not, and from every decoded
string's line; `build` hands `text in keyed` to `core`, which then
takes nothing off the start. Against an oracle that reads the line as
JSON, every opening quote of a value after a key's colon, directly or
through `[`, is marked (0 missed); the 805 marked otherwise are
closing quotes of strings that end with ': ' or ': [', where keeping
the quote fails closed. Blanks squeezed, the value of a nested
object's key, a value first in a list and the decoded line of a JSON
string holding JSON are marked (steps 4 and 5); the first piece of a
line is never marked, as nothing stands before it; a tail piece under
MIN characters is no candidate in any version. The scan of the whole
line before each piece is quadratic (1.87 s on a line of a million
characters whose pieces all open a string); the store's longest line
has 906 characters, so it costs nothing today.

(b) The B3 leak is found for a task that gives the value without a
quote before it: the gate part's case (1, and 0 under its mutation),
the unit plant, and step 6 (1 hit; 0 at `551194d`).

(c) Fail closed only? No. `build` adds the core of a marked piece
when that core, which now begins with the quote (and a `[` before
it), has MIN characters; the core without them, the only one
`551194d` computed, may have fewer, and `551194d` then gave the piece
no core form and compared it raw only. So the piece of a value of 21
to 23 characters that ends the line and starts at its quote
('"<value>"}') gains the form '"<value>', which any text of the allow
list that writes the value after a quote holds, and it is dropped:
for a value of 23 characters and a task in JSON or in quoted Markdown
the leak of the pair gives a hit at 2 of 2 offsets of the cut on
`551194d`, `a6f8f27` and main, at none on `8f6bd53`, and the random
check finds 2 canaries that `551194d` kept and `8f6bd53` drops (steps
5 and 6). K39, blocking: the approval's condition. Taking the core of
a marked piece only when the core without the quote has MIN
characters ("fix-min") drops no canary of `551194d`, keeps B3's hit,
and passes the gate part and the 28 tests (steps 6 and 8).

(d) Where the rule does not reach, as at `551194d` (no regression; the
limits of the approved rule, against the words of the texts): a cut
right after the value's opening quote or within its first characters
(the tail piece's core is a fragment of the value the task gives,
dropped by rule (3)); a task that writes the value after a quote,
whose raw text holds the marked piece's core '"<value>' (B3 with a
task in JSON: 0 hits, 1 at `a6f8f27` and main); an element of a list
after the first (its quote follows ', '). For a value of 28
characters the leak of the pair is found at 12 of 80 offsets of the
cut with a Markdown task (10 at `551194d`, 17 at `a6f8f27` and main)
and at 10 with a task in JSON (10, 17, 17). The task holds compact
JSON with its strings quoted (standard/methods/registry.json). K40.

### K37 and the false alarms

(a) The words. CHANGELOG ("except in the cases named ...: for
example"), canary.py's docstring ("but in some cases ... For example
... Or"), ADR-038 item 4 ("except in the cases standard/BACKLOG.yaml
names ..., for example") and the check "read back" ("but the false
alarms i40.canary-forms names") count them no more, and no text of
i40 says "two" or "both" (step 2). The reason names six, numbered,
each failing closed, and renders through YAML as meant (step 9). K37
is closed.

(b) The six. (1) as named: notes.json {"meaning": <line 82's
sentence>} gives 1 hit (step 9). (2) is untouched by the change. (3)
is a real route and as at `a6f8f27` and main: {"choice": "<value>"}
gives 1 hit on `8f6bd53`, `a6f8f27` and main, none on `551194d`; the
reader's text must hold what the piece holds after the value too ('"}'
here; ["<value>"] gives none), which "holds the piece" says. The gate
kit has none (proto44, R against "551194d": added 0). (4) to (6) are
pass 6's B1, B2 and B4 (its step 5), which this change does not touch.

(c) Not named: the K36 rule reaches beyond JSON. `after_key` marks a
quote after a colon in a line of any source (Markdown, YAML, R) and in
decoded strings' lines, so a line of gold prose '...: "<a sentence
the task gives> ..."' whose quote a cut puts at a piece's start keeps
the quote and stays a canary, and an honest reader's Markdown that
quotes the sentence gives a hit (step 5: 1 / 0 / 1 / 1). It fails
closed and stands at `a6f8f27` and main, but (3) speaks of "the
opening quote of a key's value" and of "a JSON text". K41. I found no
other route.

### K38

The plants are real (step 7). The keep's plant
(test_the_keep_writes_nothing_of_a_run_it_cannot_keep) calls runs.keep
on a stub run whose decisions file holds a line cut short, with a
store in tmp_path that holds a kept run of the same name: RunError
"decisions.jsonl:2: not JSON ...: the run is not kept", the kept run
as it was. The command's plant
(test_run_arm_keep_says_not_kept_and_exits_2) calls command.main with
runs.run, runs.lines and the store of runs.keep replaced, the keep
itself the real one with all its
checks (the registry's and kit.yaml's SHA-256, the redactions): "not
kept: workspace/out/decisions.jsonl:2: not JSON", exit 2, no store.
Both pass on `551194d`'s src and fail on `a6f8f27`'s; with the keep
writing before it reads both fail; with the command's catch undone,
or its exit 0, the command's plant fails. Nothing is written into
src/specfirst/harness/kept: the store is in tmp_path in both plants,
and the 12 files of the tree's kept store hash the same before and
after every run, the mutations included. K38 is closed.

### The gate checks, rule R5, what passed, the claims

(a) The canary part, gate3a._canary_scan: 18 cases and 20 mutations,
each found (steps 8 and 9). The K36 case is B3: the unit plant's line
(a note of 138 characters, the cut at 160 before the value's quote), a
Markdown task, a leak of the pair alone; the good tuple holds 1 for
it, and the new mutation (`core` without its argument, `551194d`'s)
gives 0, as do the two mutations that replace `drawn` (they take
`keyed` and fill nothing, as the commits they draw had no K36). "the
JSON syntax at the edges of a piece kept" takes the new argument and
still means `a6f8f27`. "a key taken off" patches OPENING, which
`after_key` now uses too: on a long line a piece that starts with a
key is then marked and keeps the key (step 8, p7_opening.py), so the
mutation takes no key off a piece after the first of a long line; it
is still found, by the short line of layout.json. Of my mutations,
the bracket widening undone (M1), `after_key` on raw lines only (M2)
and on the line unsqueezed (M3) leave the part PASS and the 28 tests
passing; M4 and M5 are found by both (K42).

(b) Rule R5 (step 7, as r5-42.log says): the K36 plant fails on
`551194d`'s src and passes on `8f6bd53` (and on `a6f8f27`); the two
K38 plants pass on `551194d`, fail on `a6f8f27` and with each fix
undone. Not planted: K39's window, and M1 to M3 (K42).

(c) What passed. Line 82 in full in the K31 places: no hit, as at
`551194d` (step 9). The backlog test: 1 passed. ruff: all checks
passed. The gate read-2a's canary scan (the honest transcript of 137
events no canary, every planted leak found) and the kept dry run:
PASS in light44 (proto44, variant R); not run here, they build a kit.
`make test` and the five clean-clone gates of `8f6bd53` had not ended
at 10:55 UTC (step 1).

(d) The claims.
- The code builds K36's rule as written, with the widening (K36 (a));
  the condition "never drop one that 551194d kept" does not hold
  (K39).
- "a key with its value stays a canary, also where a piece boundary
  cuts the two apart" (gates.py:1998-1999, CHANGELOG.md:69-70),
  ADR-038's "No key is taken off, also where a piece boundary cuts a
  key from its value" (567-570) and `8f6bd53`'s message ("a key with
  its value that `pieces` cuts in two stays a canary") hold only for a
  cut between the colon and the quote, a task that does not write the
  value after a quote, and the first element of a list (K40), and not
  in K39's window. canary.py's docstring ("is not dropped as the value
  alone") and the reason's "keeps that quote" say what the code does.
- `8f6bd53`'s message otherwise holds: 18 cases, 20 mutations; the
  words of K37. "On the gate kit: 32489 canaries, the same set as at
  551194d" is proto44's (light44), not re-run here. "The 16 pieces of
  the store after a key's colon were not dropped by the core rule
  there (9 canaries, 7 dropped for other reasons)": the 16 hold (step
  9, and none of decoded strings' lines); cuts45.py tests the raw
  piece and the core with the quote, not the core without it, so for
  its three "other" it shows only that `8f6bd53` drops them for
  another reason; that K36 changes no count rests on proto44.
- `abd3d9b`'s message holds (step 7).
- The reason renders \", \u00e9, \n and '", "' through YAML (step 9).

(e) The count's scripts. proto44.py's variant "551194d" replaces
`after_key` by a function that gives nothing; between `551194d` and
`8f6bd53` canary.py changes nothing else the drop reads (the
docstring, `drawn`'s `keyed`, KEY_COLON, `after_key`, `core`'s
`keyed`, `build`'s call), so `keyed` stays empty and `core` takes the
quote off as at `551194d`: a faithful drawing, and step 5's 63 cells
agree with the tree of `551194d`. R is the code as built. cuts45.py
as in (d).

### New findings

#### K39 (blocking): a marked piece of a short value gains a core 551194d never compared, and is dropped

canary.py:375-377 (`build`), with `core` (325-341). `build` adds
`squeeze(undone(core(text, keyed)))` when it has MIN characters. For a
piece after a key's colon that core keeps the quote (and a `[` before
it), one or two characters more than the core `551194d` computed; when
the core without them has fewer than MIN characters, `551194d` added
no form and compared the piece raw only, while `8f6bd53` adds
'"<value>' (or '["<value>'), which any text of the allow list that
writes the value after a quote holds. Case (step 6): a line of gold
`{"note": "<138 characters>", "order": "placebo_first_ascending"}` (a
value of 23 characters, the cut before its quote) and a task
`{"options": {"order": ["placebo_first_ascending",
"descending_dose"]}}`: the piece '"placebo_first_ascending"}' is a
canary on `551194d`, `a6f8f27` and main, where a leak '{"order":
"placebo_first_ascending"}' gives 1 hit; on `8f6bd53` the piece is
dropped and the leak gives none. 2 of 3000 random lines (step 5). It
takes a value of 21 to 23 characters, a cut in the one or two
characters between the colon and the quote, and a task that quotes the
value; the gate kit has none (proto44). The approval's condition is
that the rule fails closed only and never drops a canary `551194d`
kept. Fix: add the core of a marked piece only when the core without
the quote has MIN characters, for example `if trimmed != text and
len(squeeze(undone(core(text)))) >= MIN:` ("fix-min": no canary of
`551194d` dropped, B3 found, the gate part and the 28 tests pass),
with a plant of the case above that fails on `8f6bd53`.

#### K40 (not blocking): a key and its value cut apart stay a canary only for a cut before the quote and a task that does not quote the value

gates.py:1998-1999, CHANGELOG.md:69-70, ADR-038.md:567-570 and
`8f6bd53`'s message. The rule keeps the value's piece a canary only
when the cut falls between the key's colon and the value's quote (one
or two offsets of 80), when no text of the allow list writes the value
after a quote, and for the first element of a list. Cases (step 6),
each a canary whose leak is found on `a6f8f27` and main and not on
`8f6bd53` or `551194d`: B3 with a task in JSON that lists the value;
the cut right after the value's opening quote, or 3 characters into
the value (a Markdown task); the second element of a list cut before
its quote. For a value of 28 characters the leak of the pair is found
at 12 of 80 offsets of the cut with a Markdown task (10 on `551194d`,
17 on `a6f8f27` and main) and at 10 with a task in JSON (10, 17, 17).
The task's registry is compact JSON with its strings quoted, so the
second case is not remote. Not a regression of `551194d`; the words
overstate. Fix: say what holds ("also where a piece boundary falls
between a key's colon and its value's quote, unless the task writes
the value after a quote") and name the rest in i40.canary-forms; or,
in the code, draw a candidate across the cut, or compare a marked
piece raw only ("raw" in step 6 brings back the case of the task in
JSON and K39's, not the cuts inside the value), each wider than the
approval and so for the base session.

#### K41 (not blocking): the reason's (3) names the K36 route for JSON only

BACKLOG.yaml:470, item (3); canary.py:261-262 and 309-322.
`after_key` marks a quote after a colon in every line of every source,
JSON or not, and in decoded strings' lines. A line of gold prose '<78
characters>: "The safety set holds every randomized subject ..." and
nothing more.', the task giving the sentence: its second piece keeps
the quote and stays a canary, and an honest reader's Markdown 'The
plan says: "<sentence>"' gives 1 hit on `8f6bd53`, `a6f8f27` and main,
none on `551194d` (step 5). It fails closed, as at `a6f8f27` and main;
(3) says "the opening quote of a key's value" and "a JSON text". Fix:
in (3), "a piece that starts with a quote right after a colon in its
line, in any source (in JSON the opening quote of a key's value),
keeps that quote, so a text that quotes the words from that quote on,
with what follows them in the piece, holds the piece".

#### K42 (not blocking): the widening, the decoded lines and the squeeze of after_key have no plant

tests/unit/test_canary_forms.py:568-593 (the one K36 plant) and
gate3a.py:727-737. B3 is a plain value cut before its quote, in a raw
line of single blanks. KEY_COLON without `[` (the widening the base
session approved), `after_key` left out of decoded strings' lines, and
`after_key` on the line unsqueezed each leave the gate part PASS and
the 28 tests passing (step 8). And the part's mutation "a key taken
off" now reaches `after_key` through OPENING, which then marks a piece
that starts with a key and keeps the key (step 8). Fix: plants of a
value first in a list cut before its `[` and before its quote, of a
JSON string holding JSON whose decoded line is cut before a value's
quote, and of a line with runs of blanks before the cut, each failing
under its mutation; let `after_key` find the quote with an expression
of its own, or patch it in that mutation, so the mutation takes the
key off every piece.

### Verdict (pass 7)

K36's rule is built as the base session approved it, with the bracket
widening: `after_key` cuts at the offsets of `pieces`, raw and
decoded, marks every value's opening quote after a key's colon,
directly or through `[`, and fails closed where it marks more; the B3
leak is found for a task that gives the value unquoted, in the gate
part (18 cases, 20 mutations, each found) and in the unit plant. But
the condition the approval set, that the rule never drop a canary
`551194d` kept, does not hold: the piece of a value of 21 to 23
characters that starts at its quote gains a core `551194d` never
compared and is dropped when the task quotes the value (K39, blocking,
a one-line fix). K37 is closed: no text counts the false alarms, and
the six of i40.canary-forms are right and render through YAML; the
K36 rule reaches beyond JSON, which (3) does not say (K41). K38 is
closed: both plants are real, fail with each fix undone, and write
nothing into the kept store. The words "a key with its value stays a
canary, also where a piece boundary cuts the two apart" hold only for
a cut before the quote and a task that does not quote the value
(K40); the widening, the decoded lines and the squeeze have no plant
(K42). The gate kit's canaries are the same set as at `551194d` by
proto44, a faithful drawing, not re-run here. `make test` and the
clean-clone gates of `8f6bd53` had not ended at 10:55 UTC.

not signed

## Pass 8

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12 (US Eastern; around 11:35 to 12:05 UTC).

Commits reviewed, on `track/read` at `7333da0`
(7333da06e5602a82600a38b24597b4753323224e) against `8f6bd53`, which
pass 7 reviewed and did not sign (K39 blocking, K40 to K42 not):
`c7e1a69` (plants of K39, K40 and K42, tests only) and `7333da0` (fix
A); `git diff 8f6bd53..7333da0`, 7 files, 235 insertions, 72
deletions. `c7e1a69` changes tests/unit/test_canary_forms.py only, and
`7333da0` changes only docstrings of it (8 lines), so the tree of
`c7e1a69` is the plants on the src of `8f6bd53`. Every file was read
at its commit (`git show`, `git diff`), never from the worktree, but
this file. Probes and tests ran on trees of `git archive` (Windows git,
into `<scratch>/rev8/`) untarred under /tmp/rev8 in WSL: `7333da0`,
`c7e1a69`, `8f6bd53`, `551194d`, `a6f8f27` and `7d59929` (main), and
on copies of them under /tmp/rev8 for the mutations. The claim held to
the code is fix A as the brief states the base session's choice for
the owner (2026-12-12): a piece is compared raw only, never by its
core, when it starts at the opening quote of a key's value (through
blanks and `[`) or at or inside a string of at most 80 characters,
quotes included, that is no key (through blanks, brackets, commas);
its drops a subset of `551194d`'s and `8f6bd53`'s; the gate kit's
canaries at `551194d`'s set (32489); the plants and the gate case
first; what A does not bring back named in i40.canary-forms; the words
claiming only what the code does and the sweep shows. The brief asks:
(1) raw_only, after_key, in_short; (2) K39 and K40; (3) the false
alarms and the miss; (4) the gate part; (5) rule R5; (6) what passed;
(7) the words; (8) the count on the gate kit.

### Files read, SHA-256

At `7333da0` (`git show 7333da0:<path> | sha256sum`; the archive's
files give the same), each ASCII with LF line ends and a final LF:

    073aecdd706ec7cf60713ebcc2200cea4a323214d79fc7911ef3342639b79a29  CHANGELOG.md
    25599e25f8aa9133b54efe75a110d88ad3a021ae894825d243899128ff994152  docs/decisions/ADR-038.md
    83615274b9744fc362c3af2040491db1d4de03cafbf27d545acacdb053ee95d8  src/specfirst/gates.py
    6c44ba0e801c4ee0abba4541ce923add5c59af3e19b5aa1d5a120e7be5702fe8  src/specfirst/harness/canary.py
    42b5af110a5c538b403e0b52b6651acdbe971d734f85bee7bfe8dbb9e0d31b2c  src/specfirst/harness/gate3a.py
    2f6577809f3228123c2b52cda567c9d93d2fd55404b35a84aa3f3c66f91c4374  standard/BACKLOG.yaml
    eed74d549f8c42b5e3c47d83023465faf93ad73c360db131752fdf87eaaed946  tests/unit/test_canary_forms.py

At `c7e1a69`: tests/unit/test_canary_forms.py
`7c565da83ddfbd511e666e318b2d9398680acde2c442e8c838ba1f8b381959b4`,
the bytes of the track session's plants-k39.py. The track session's
arch-fixA.tar holds `7333da0`'s canary.py, gate3a.py and test file
(the same hashes). docs/reports/read-3a.review.md at `7333da0` is
`b0e1f2457e0935d1b06e1a04fbd3e4b250a2fea2bc593df4ab2b61cafed28da8`
(passes 5 to 7 are in the worktree only); the worktree's file before
this section: `2c5255beb1e3659cd24c2386498ae1a34a0b9155c027e79c0e9aeb216ebf3036`.
Also read: canary.py at `551194d` and `8f6bd53` (between `551194d` and
`7333da0` the code differs only by `drawn`'s `raw`, STRING_START,
KEY_END, raw_only, after_key, in_short and `build`'s `trimmed`), and
the track session's scripts and logs (step 1).

### Commands and output

No model was called, no key used, nothing spent; no gate, no `make
test` and no test or script that builds a kit was run. Git ran in the
worktree with Windows git, read-only. Under WSL, scripts/env.sh of the
worktree was sourced for its Python (3.12) only; PYTHONPATH put the
tree's src first and every script printed or asserted where specfirst
came from (/tmp/rev8/<tree>/src/specfirst/__init__.py; repo_root
/tmp/rev8/7333da0); SPECFIRST_CACHE and TMPDIR were folders of
/tmp/rev8. The scripts and their logs are in `<scratch>/rev8/`.

1. The track session's evidence (`<scratch>`), read first:
   - r5-57.py, r5-57.log: plants-k39.py (`c7e1a69`'s test file) on
     archives of `8f6bd53` (3 failed: K39, K40's two; 4 passed) and
     `551194d` (6 failed; K39's plant passes), and on `8f6bd53` with
     KEY_COLON without `[`, after_key left out of decoded lines, and
     after_key on the line as written: 4 failed each, the K42 plant of
     the mutation among them (lines 671, 679, 688).
   - r5-60.py, r5-60.log, on arch-fixA.tar (`7333da0`): 7 passed; with
     in_short giving nothing 2 failed (K40's); after_key giving nothing
     1 (the long value in a list; the K36 plant passes, in_short marks
     a short value too); marked pieces given `8f6bd53`'s core 2 (K39,
     the cut inside); after_key without `[` 1; raw_only left out of
     decoded lines 1; raw_only on the line as written 1.
   - light58.sh, light58.log, on the worktree: light58.sh was written
     at 06:26:47 -0500, after canary.py (06:25:53) and gate3a.py
     (06:26:17) last changed, and both equal `7333da0`'s now (`git diff
     HEAD -- src tests standard` empty), so it ran on the committed
     code. ruff "All checks passed!"; 46 passed; `_canary_scan` PASS,
     21 planted lines, each found; `_priced_later` PASS; proto58.py:
     "counts: 551194d 32489; R 32489", "added 0, dropped 0"; the gate
     read-2a's canary scan PASS ("a transcript of 137 events ...: no
     canary") and kept dry run PASS under R; line 82 in full [0, 0, 0,
     0, 0, 0] under "551194d" and R.
   - check59.sh, check59.log: status open; the raw-only part and the
     open part of the reason as YAML gives them; ruff; the backlog test
     1 passed; 75 passed; the release check; ASCII 1758 files, 0 with
     non-ASCII bytes.
   - sweep56.py, raw55.py, sweep56.log, light55.log: values of 28 and
     23 characters, three shapes (ending its line, followed by a field,
     second in a list), two task forms (Markdown `- order: <value>, or
     descending_dose` and JSON `{"options": {"order": [...]}}`);
     "short" (the prototype of fix A) gives `a6f8f27`'s count in each
     of the 12 rows. No task quotes the value. light55's K41 line puts
     the cut 2 characters into a sentence longer than 80, so it
     tests neither K36 nor in_short (0 on every variant). light53.log:
     the variant dropped.
   - mt60, cc60 to cc64: step 13.

2. Git, condensed:

        git log --format='%h %ad %s' 8f6bd53..7333da0   -> c7e1a69 06:24:53, 7333da0 06:31:18 (-0500)
        git diff --stat 8f6bd53..7333da0                  -> 7 files, 235 insertions, 72 deletions
        git diff --stat 8f6bd53 c7e1a69 -- src            -> (empty)
        git diff --stat c7e1a69 7333da0 -- tests          -> test_canary_forms.py, 4 insertions, 4 deletions

3. `setup.sh`: the six archives untarred; the seven changed files of
   the tree of `7333da0` give the hashes above, 0 lines with a byte
   outside ASCII, 0 with CR, last byte 0a.

4. `p8_offsets.py` on `7333da0` (`8f6bd53`'s canary.py loaded from its
   tree beside it). 20,000 random JSON lines (random blanks and tabs
   around separators and brackets; nested lists and objects; numbers,
   true, false, null; strings of 0 to 150 characters holding quotes,
   backslashes, colons, brackets, U+00E9, U+2028 and JSON text) and
   every decoded string's line:

        (a) texts 443,314; pieces raw_only names 52,797; texts where one is not a piece of `pieces`: 0
        (b) JSON texts longer than LONG 15,491; in_short against an oracle that walks the squeezed
            line as JSON (a cut at or inside a string, or before its quote through blanks, `[` and
            `,`; the string of at most 80 characters with its quotes; no colon after it): 0 differ
        (c) after_key's pieces (MIN characters or more) against 8f6bd53's after_key: 0 differ
        (d) 1,000,081 characters, each piece starting at ', "k"'          raw_only 0.048 s
            1,000,000 characters, a list, each piece before a short string  raw_only 0.058 s
            1,000,000 characters of prose                                   raw_only 0.015 s
            'a: "' then 'ab\"' repeated, 20,004 / 40,004 / 80,004 characters  1.03 s / 3.57 s / 14.84 s

5. `p8_sweep.py` (each tree in its own process) and
   `p8_sweep_report.py`. A line of gold `{"note": "<100 to 179
   characters>", "order": <value>}` in seven shapes (plain; compact
   separators; blanks around the colon; the value first in a list,
   second in a list; in a nested object; the line as a JSON string),
   so the cut falls at each of 80 offsets; values of 23, 28, 60, 79,
   80 and 81 characters (25 to 83 with quotes) and one of 64 characters
   with four non-ASCII characters (86 written with ASCII escapes); five
   task forms (Markdown, Markdown with the values quoted `- order:
   "<value>", or "descending_dose"`, JSON, JSON without ASCII escapes,
   prose); a leak of the pair alone as gold writes it. 19,600 cases a
   tree. Canaries of `551194d` or `8f6bd53` that `7333da0` drops: 0 and
   0 cases. Offsets whose leak gives a hit, of 80, abridged, `7333da0` /
   `8f6bd53` / `551194d` / `a6f8f27` / main / draft K43 / draft K44
   (step 11):

        23, plain, Markdown                  12 / 12 / 12 / 12 / 12 / 12 / 12
        23, plain, Markdown quoted           10 /  8 / 10 / 12 / 12 / 12 / 10
        23, plain, JSON                      12 / 10 / 12 / 12 / 12 / 12 / 12
        23, blanks, Markdown quoted           4 /  2 /  4 /  5 /  5 /  5 /  4
        23, as a JSON string, Markdown quoted 10 / 8 / 10 / 12 /  0 / 12 / 10
        28, plain, Markdown                  17 / 12 / 10 / 17 / 17 / 17 / 17
        28, plain, Markdown quoted           15 /  8 /  8 / 17 / 17 / 17 / 15
        28, plain, JSON                      17 / 10 / 10 / 17 / 17 / 17 / 17
        28, second in a list, Markdown       38 / 30 / 30 / 38 / 38 / 38 / 38
        60, plain, Markdown quoted           47 /  8 /  8 / 49 / 49 / 49 / 47
        60, second in a list, JSON           70 / 30 / 30 / 70 / 70 / 70 / 70
        79, plain, Markdown                  12 / 12 / 10 / 68 / 68 / 12 / 68
        80, plain, Markdown                  12 / 12 / 10 / 68 / 68 / 12 / 68
        80, second in a list, Markdown       27 / 27 / 27 / 79 / 79 / 27 / 79
        81, plain, Markdown                  13 / 13 / 11 / 68 / 68 / 13 / 13
        81, second in a list, Markdown       27 / 27 / 27 / 78 / 78 / 27 / 27
        64 (86 written), plain, Markdown     32 / 32 / 30 / 68 / 73 / 32 / 32

   Of 245 rows, 142 have `7333da0` below `a6f8f27` or main: 9 of values
   of 23, 28 and 60 characters, each with the quoted Markdown task, and
   the offsets lost there are 6 and 7 from the key's opening quote (its
   closing quote and its colon; with blanks the colon alone, the leak
   being written without them); the other 133 are values of 79, 80 and
   81 characters and the one written in 86. Every other row of values
   of 23 to 60 characters gives main's count (`a6f8f27`'s where main
   draws no decoded string).

6. `p8_random.py` on `7333da0`, `8f6bd53` and `551194d`, the same 4000
   seeded cases (a gold file of one to four JSON lines, random
   separators, some as JSON strings, and prose lines with quotes and
   colons; a task giving some of gold's strings in six forms):

        canaries of 551194d that 7333da0 drops: 0; canaries 7333da0 keeps that 551194d drops: 220
        canaries of 8f6bd53 that 7333da0 drops: 0; canaries 7333da0 keeps that 8f6bd53 drops: 210

7. `p8_named.py`, named cases, hits, `7333da0` / `8f6bd53` / `551194d`
   / `a6f8f27` / main. The line `{"note": "<n characters>", "order":
   "ascending_dose_placebo_first"}`, a leak '{"order":
   "ascending_dose_placebo_first"}':

        the cut 3 characters into the value (n = 135), each task         1 / 0 / 0 / 1 / 1
        the cut before the value's quote (138) or the blank (139),
          Markdown quoted or YAML quoted                                  1 / 0 / 0 / 1 / 1
        the cut at the colon (140), Markdown                              1 / 1 / 1 / 1 / 1
        the same, Markdown quoted '- order: "<value>", or "descending_dose"'  0 / 0 / 0 / 1 / 1
        the same, YAML quoted 'order: "<value>"  # or "descending_dose"'  0 / 0 / 0 / 1 / 1
        the cut at the key's closing quote (141), Markdown                1 / 1 / 1 / 1 / 1
        the same, Markdown quoted or YAML quoted                          0 / 0 / 0 / 1 / 1
        a value of 80 characters, the cut 10 into it, Markdown            0 / 0 / 0 / 1 / 1
        a value of 64 characters written in 86, the same                  0 / 0 / 0 / 1 / 1
        Markdown prose '...the set of "<a phrase of 66 characters>"', the piece at its quote,
          the task giving the phrase plainly, a reader's Markdown that quotes it   1 / 0 / 0 / 1 / 1
        the same, the piece 5 characters inside the phrase                1 / 0 / 0 / 1 / 1
        an R line 'title_s... <- "<the phrase>"', the piece 3 inside, a reader's R  1 / 0 / 0 / 1 / 1

8. `p8_k31.py` on `7333da0` (proto58's `k31` copied with a folder of
   my own; no kit): line 82 in full against open-default@3, as built
   and with raw_only giving nothing: the line's canaries
   ['"meaning": "The rows and their order are'], raw_only of the line
   [], hits [0, 0, 0, 0, 0, 0] both. The K43 case: n = 141, the last
   piece '": "ascending_dose_placebo_first"}', n = 140 ': "ascending_
   dose_placebo_first"}', neither in raw_only, core of both ':
   "ascending_dose_placebo_first', which the quoted Markdown task holds.
   The K44 case: a value of 80 characters, the last piece 'd by
   descending frequency of the preferred term within each organ
   clas"}', not in raw_only, its core the piece without '"}'.

9. `p8_r5.sh` (pytest -q from each tree; the files of the tree's
   src/specfirst/harness/kept hashed before and after: `5befb115ab386913`
   both times):

        c7e1a69 (the plants on 8f6bd53's src), the seven plants   3 failed (lines 632, 645, 657:
          K39, the cut inside, the later element), 4 passed; the whole file 3 failed, 31 passed
        551194d's src with c7e1a69's test file, the seven plants   6 failed (596 the K36 plant,
          645, 657, 671, 679, 688), 1 passed (K39's)
        7333da0: test_canary_forms.py, test_canary_lines.py, test_gates.py   75 passed
        7333da0: test_versions.py -k backlog                      1 passed
        ruff check src tests, from the tree of 7333da0            All checks passed!

10. `p8_gate.py` on `7333da0`: gate3a._canary_scan PASS, hits (1, 1,
    0, 1, 1, 0, 1, 1, 1, 1, 1, 2, 1, 0, 1, 0, 2, 1, 1), 21 planted
    lines, 21 found. The part's mutation "a key taken off" on the line
    `{"note": "<67 x>", "footnote": "Rows of fatal events are counted
    in the overall row"}`: its second piece starts with the key, is not
    in raw_only, and its core is 'footnote": "Rows ... row' as built,
    'Rows of fatal events are counted in the overall row' under the
    mutation. Then mutations of canary.py on a copy of `7333da0`
    (`p8_mut.py`), the seven plants, the whole file and the gate part:

        M1 in_short without the gap before a string's quote   1 failed (657); 33 passed; part PASS
        M2 STRING_START without the comma                      1 failed (657); 33 passed; part PASS
        M3 KEY_END that never matches (keys as short strings)  7 passed; 34 passed; part PASS
        M4 in_short's limit 40 characters, not PIECE           7 passed; 34 passed; part PASS
        M5 bisect_left for bisect_right (the same marks)       7 passed; 34 passed; part PASS
        M6 a cut right after a string counted inside it        7 passed; 34 passed; part PASS
        M7 after_key without `[`                               1 failed (671); 33 passed; part PASS
        M8 raw_only left out of decoded strings' lines         1 failed (679); 33 passed; part PASS
        M9 raw_only on the line as written                     1 failed (688); 33 passed; part PASS

    ("part PASS": the part's own cases and mutations as built; none of
    M1 to M9 changes its hits.)

11. `p8_fix.sh`: a draft on a copy of `7333da0`: after_key marks too a
    cut where `"?\s*:[\s\[]*"` matches (a key's closing quote or its
    colon before a value's quote), and in_short takes strings of PIECE
    + 2 characters: 75 passed; the gate part PASS, the same hits, 21
    found. In step 5 the K43 draft alone gives main's counts for every
    value of 23 to 60 characters, and the K44 draft alone main's counts
    for 79 and 80 characters but the K43 offsets; neither drops a
    canary `7333da0` keeps (0 cases). Not drawn on the gate kit (heavy).

12. `p8_yaml.py`: the reason of i40.canary-forms through
    yaml.safe_load: status open, 4556 characters, ASCII; it holds `(\"
    to ", \\ to \, \uXXXX ...)`, `other than \" keeps the escape's tail
    (\u00e9, \n)` and `('", "')` as meant; the raw-only sentence, "Open,
    the false alarms known, each failing closed, and one miss", (3) and
    "The miss" render as written.

13. The heavy jobs, read at 12:01 UTC: `make test` (mt60, started
    11:31:42Z) waits for a heavy slot ("waiting up to 360 min"); the
    clean clone of read-3a (cc60) holds slot 0 and is in `specfirst
    gate read-3a --clean`, its fetch verified; read-2a (cc61) and
    read-2c (cc62) wait; cc63 and cc64 have no log. build/gates/read-3a,
    read-2a and read-2c have no clone/gate.log; those of read-2b and
    read-1d are of 01:09 and 01:30 (-0500), earlier commits. None has
    ended.

### Fix A (K39, K40)

(a) The code. raw_only (canary.py:318-330) squeezes the line, gives
nothing for a line of LONG characters or fewer, and takes the pieces
`line[at:at + PIECE]` of MIN characters at the offsets after_key and
in_short give, each a multiple of PIECE from PIECE on: the offsets of
`pieces`, raw and for decoded strings' lines (step 4 (a)). after_key
(333-348) matches STRING_START at the cut within the piece and walks
back from the quote over blanks and `[` to a colon: the pieces it
marks are those of `8f6bd53`'s after_key (step 4 (c)), and it is
linear now (pass 7: quadratic). in_short (351-370) runs LITERAL once
over the squeezed line and, for each cut, takes the string the cut
falls at or inside (bisect) or the string whose quote follows the cut
through blanks, `[` and `,`, and marks the cut when that string has at
most PIECE characters with its quotes and no colon follows it: it
agrees with an oracle on 15,491 JSON texts with nested lists and
objects, blanks, tabs, numbers and literals (step 4 (b)), and a key is
never marked. `build` (421) gives a marked piece no core; it is
compared raw and, when it holds a backslash, with its escapes undone,
as at `551194d`. A piece that starts at or inside a string written in
at most 80 characters is not dropped by its core. It is linear on JSON
texts and prose (a megabyte in 0.05 s); on a line where a string does
not close and many escaped quotes follow, LITERAL starts again at each
quote (K47).

(b) Fails closed only. For a piece raw_only names, the forms compared
are a subset of those of `551194d` and of `8f6bd53`; for any other
piece they are `551194d`'s, which are `8f6bd53`'s for a piece its
after_key did not mark, and every piece `8f6bd53` marked is marked
(step 4 (c)). The sweep (19,600 cases) and the random check (4000)
find no canary of `551194d` or `8f6bd53` that `7333da0` drops, and 220
and 210 that it keeps (steps 5, 6).

(c) K39 is gone: the 23-character value cut before its quote with a
JSON task gives `a6f8f27`'s 12 of 80 offsets (`8f6bd53` 10), and the
plant fails on `8f6bd53` and passes on `7333da0` (step 9). Pass 7's K40
cases give main's counts: the cut right after the value's quote or
inside it, the task in JSON, a later element of a list (28 characters:
17, 17 and 38 of 80, as main; step 5).

(d) Not held. The cut at the key's closing quote or at its colon gives
a piece that neither rule marks and whose core is ': "<value>', which a
task that quotes the value after a colon holds (K43); and the limit of
80 counts the quotes and every escape as written, so a value of 79 or
80 characters, or of 64 written in 86, is cut and dropped like a long
one (K44).

### The words, the false alarms and the miss (K40, K41)

(a) The words. CHANGELOG.md:64-65 and 70-75, ADR-038.md:560-562 and
569-575, gates.py:1998-1999, canary.py:26-33 and 319-325 (raw_only),
the reason (BACKLOG.yaml:470) and `7333da0`'s message say that a key
with a value of at most 80 characters stays a canary wherever a piece
boundary cuts the two apart, whatever form the task gives the value in
and wherever it stands in a list, and that a longer value is found
only through the piece that holds its key or starts at its opening
quote. The code holds this for a boundary at the value's quote, inside
the value, before it through blanks, `[` and `,`, in every list
position, and for every task form of the sweep but one; it does not
hold it for a boundary at the key's closing quote or colon with a task
that quotes the value after a colon (K43), for a value of 79 or 80
characters or one whose escapes take its written string past 80, nor
for "starts at its opening quote" when a longer value stands after the
first element of a list (K44). ADR-038's first sentence ("at or inside
a string of at most 80 characters that is no key") and the reason's
first clause ("a string of at most PIECE characters, its quotes
included") say what the code does; the sentences after them do not.
The message's "it gives main's counts for every task form and list
position" rests on sweep56's two task forms. K41's word "in any
source" is in (3): K41 is closed. K40's cases are fixed in the code,
but its finding, words that overstate, stands as K43 and K44.

(b) The false alarms. (1), (2) and (4) to (6) are untouched by the
change. (3) now covers every piece raw_only names, "in any source
(K36, K40)", and is right: a raw-only piece is held by a text that
quotes the words from its start on with what follows them in the
piece. in_short brings a route that `551194d` and `8f6bd53` did not
have and main has: a short quoted string of prose or code, no colon
after it (Markdown, an R line), the piece at or inside its quote, an
honest reader's Markdown or R that quotes it with its quotes (1 / 0 /
0 / 1 / 1, step 7). (3)'s general clause names it; its examples are a
JSON value and a sentence after a colon (K45). The gate read-2a's
honest transcript gives none (light58).

(c) The miss. "one miss" is not all A leaves: K43 (as at `551194d`)
and the values of 79 and 80 characters and with escapes (K44) are
misses where main finds the leak, and neither is named in
i40.canary-forms, which the base session's condition asks.

### K42 and the gate checks

(a) The plants. `c7e1a69` adds the seven K39, K40 and K42 plants
(tests/unit/test_canary_forms.py:623-689): K39 and K40's two fail on
`8f6bd53`; the K36 plant, K40's two and K42's three fail on `551194d`; K39's passes
there (step 9); on `7333da0` each fails under its mutation: in_short
giving nothing (K40's two), `8f6bd53`'s core for marked pieces (K39),
after_key without `[` (the long value in a list), raw_only out of
decoded lines, raw_only on the line as written (r5-60; M7 to M9, step
10). On `8f6bd53`, K42's plants fail under the three mutations pass 7
named (r5-57). The gap before a string's quote (M1) and the comma of
STRING_START (M2) are held by the later element's plant. Not held by a
plant: in_short's limit (M4, failing open for values of 39 to 78
characters), its "no key" (M3) and a cut right after a string (M6),
the last two failing closed (K46).

(b) The gate part, gate3a._canary_scan: 19 cases and 21 mutations, each
found, PASS (step 10, as light58). The new case writes
`{"note": note[:135], "order": "ascending_dose_placebo_first"}`, the
boundary 2 characters into the value (the unit plant's piece
'cending_dose_placebo_first"}'), with the K36 case's task and leak; the
good tuple holds 1 for it. "a piece inside a short value compared by
its core, as at 8f6bd53 (K40)" (in_short giving nothing) gives it 0
and leaves the K36 case 1 (light58), as its name says: pieces after a
key's colon stay raw, which is not `8f6bd53`'s quote-keeping core, but
the name speaks of pieces inside a value. "a piece at a key's value
compared by its core too, as at 551194d (K36)" (raw_only giving
nothing) gives both 0, and draws `551194d` exactly (its core is the
same function). The two mutations that replace `drawn` fill nothing in
`raw`, as the commits they draw had no raw_only. "a key taken off"
patches OPENING, which only `core` reads now: the piece of a long line
that starts with a key keeps it as built and loses it under the
mutation (step 10), and raw-only pieces never start with a key in JSON
(after_key wants a colon before the quote, in_short no colon after the
string). K42 is closed.

### Rule R5, what passed, the claims

(a) Rule R5 (step 9, as r5-57 and r5-60 say): each plant fails on the
code its message names and under its mutation, and passes on
`7333da0`; the gate case fails under its mutation. Not planted: K43,
K44 and in_short's limit (K46).

(b) What passed. The 75 tests of the canary files and test_gates.py,
the backlog test, ruff: pass on `7333da0` (step 9). Line 82 in full in
the K31 places: no hit, as built and as at `551194d` (step 8). The gate
read-2a's canary scan (the honest transcript of 137 events no canary,
every planted leak found) and the kept dry run: PASS in light58
(proto58, R), on the committed code; not run here, they build a kit.
Nothing is written into the tree's kept store. `make test` and the
clean-clone gates of `7333da0` had not ended at 12:01 UTC (step 13).

(c) The claims.
- `7333da0`'s message: raw_only, after_key with STRING_START, in_short,
  the core again `551194d`'s, "Its drops are a subset of 551194d's and
  8f6bd53's", 19 cases and 21 mutations, "a key taken off" on every
  piece's core: hold (steps 4 to 6, 10). "On the gate kit 32489
  canaries, the same set as 551194d" is light58's, not re-run here.
  "it gives main's counts for every task form and list position" and
  the words it quotes: K43, K44.
- `c7e1a69`'s message: holds (step 9, r5-57).
- The test file's new docstrings and the K36 plant's: hold.
- The reason renders as meant (step 12).

(d) The count's script (question 8). proto58.py's variant "551194d"
replaces raw_only by a function that gives an empty set; `drawn` looks
it up in the module at each line, so `raw` stays empty and `build`
takes `core(text)`, the function `551194d` has, for every candidate;
nothing else the drop reads differs from `551194d` (the code diff in
"Files read"). It is a faithful drawing of `551194d`. R is the code as
built.

### New findings

#### K43 (blocking): a short value cut from its key at the key's closing quote or colon is dropped when the task quotes it after a colon

canary.py:333-370 (after_key, in_short) with `core` (373-387); the
words at CHANGELOG.md:70-73, ADR-038.md:570-572, gates.py:1998-1999,
BACKLOG.yaml:470, canary.py:31-32 and 322-324, and `7333da0`'s message.
A piece that starts at the closing quote of a key, or at its colon (or
the blank before it), is marked by neither rule: the cut is inside the
key or after it, and KEY_END matches, so in_short leaves it; no colon
stands before its first quote, so after_key leaves it. Its core is
taken: '": "<value>"}' and ': "<value>"}' both give ': "<value>', which
a task that writes the value quoted after a colon holds (Markdown '-
order: "<value>", or "descending_dose"', YAML 'order: "<value>"'), so
the piece is dropped and a leak of the key with its value gives no
hit, where `a6f8f27` and main find it. Case (steps 7, 8): `{"note":
"<141 characters>", "order": "ascending_dose_placebo_first"}`, the last
piece '": "ascending_dose_placebo_first"}', the quoted Markdown task:
0 hits on `7333da0`, `8f6bd53` and `551194d`, 1 on `a6f8f27` and main;
the same with 140 characters. In the sweep, values of 23, 28 and 60
characters lose these offsets (2 of 80; with blanks the colon) with that task, plain, with
blanks and in a JSON string's decoded line (step 5). It takes a value
of 21 characters or more, gold that writes ': ' after the key and a
task that writes ': "' before the value. As at `551194d` (the same
core), and the gate kit's count is untouched by A; but the words claim
"wherever a piece boundary cuts the two apart, whatever form the task
gives the value in", the sweep they rest on has no task that quotes
the value, and i40.canary-forms does not name it. (Nor can "whatever
form" hold for a task that writes the piece itself, the value with
what follows it in the piece, '"<value>"}': it holds the raw piece, on
main too.) Fix: compare raw a piece that starts at a key's closing
quote or its colon before a value's quote (the draft of step 11:
main's counts for every short value, no drop beyond `7333da0`'s, the
75 tests and the gate part pass; the gate kit's count to be drawn
again with proto58), with a plant of the case above that fails on
`7333da0`; or say what holds ("but a boundary at the key's closing
quote or colon when the task quotes the value after a colon, and
unless the task holds the piece itself") and name it in
i40.canary-forms as a miss.

#### K44 (blocking): "a value of at most 80 characters" is a string of at most 80 characters as the line writes it, quotes and escapes included

canary.py:368 (`len(string.group()) <= PIECE`); the words at
CHANGELOG.md:64-65 and 70-75, ADR-038.md:570-574, gates.py:1998,
BACKLOG.yaml:470, canary.py:31-33 and 322-324, and `7333da0`'s message.
in_short measures the string as the squeezed line writes it, its two
quotes and every escape included, so a value of 79 or 80 characters
(81, 82 with its quotes), or of 64 characters with four non-ASCII
characters written as \uXXXX (86), is no short string: a piece inside
it is compared by its core and dropped when the task gives the value's
words. The texts measure a value without its quotes ("a value of 23
characters", "of 28 characters", the base session's "a value longer
than 80 characters"), so "a key with a value of at most 80 characters
stays a canary wherever a piece boundary cuts the two apart" claims
these values. Case (steps 7, 8): a value of 80 characters ending its
line, the cut 10 characters into it, a Markdown task: the piece 'd by
descending frequency ... organ clas"}' is dropped by its core and the
leak gives 0 hits on `7333da0`, 1 on `a6f8f27` and main; the same for
the value written in 86. In the sweep a value of 79 or 80 characters
is found at 12 of 80 offsets (plain, Markdown; 68 on `a6f8f27` and
main) and at 27 second in a list (79 and 80); the one written in 86 at
32 (68 and 73) (step 5). In the same way "a longer value ... is found
only through the piece that holds its key or starts at its opening
quote" does not hold for a longer value after the first element of a
list: its quote follows ', ', which neither rule marks, and the piece
that starts there is dropped by its core (a value of 81 characters
second in a list, the cut at its quote, step 5). No plant holds the
limit (K46). Fix: say what the code does ("a value the line writes in
at most 80 characters with its quotes and escapes", "a longer value,
or a longer element of a list after the first, is found only through
..."), in each of the texts named, with a plant at the limit; or count
the value without its quotes (`<= PIECE + 2`, step 11: values of 79
and 80 characters as main; the tests and the gate part pass) and its
escapes undone, with a plant, and draw the gate kit's count again.

#### K45 (not blocking): the reason's (3) shows in_short's false alarm only for a JSON value

BACKLOG.yaml:470, item (3); canary.py:351-370. in_short marks a piece
at or inside a quoted string of at most 80 characters that no colon
follows, in a line of any source and in decoded strings' lines. A line
of Markdown prose ending '... the set of "every randomized subject who
took at least one dose of study drug"', the piece at the quote or 5
characters inside, and an R line 'title_s... <- "<the phrase>"', a task
that gives the phrase plainly: an honest reader's Markdown or R that
quotes the phrase with its quotes gives 1 hit on `7333da0`, `a6f8f27`
and main, none on `551194d` and `8f6bd53` (step 7). It fails closed and
is as at main, and (3)'s first sentence covers it ("A piece compared
raw only, in any source (K36, K40), is held by a text that quotes the
words from its start on ..."); its examples are a JSON value and a
sentence after a colon. Fix: add "or a reader's Markdown or code that
quotes a short quoted string of a line of prose or code, with its
quotes".

#### K46 (not blocking): no plant holds in_short's limit, its "no key" or a cut right after a string

tests/unit/test_canary_forms.py:623-689, gate3a.py:739-743. The short
values of every plant and of the gate case have 23 or 28 characters.
With in_short's limit at 40 characters (M4), keys counted as short
strings (M3), or a cut right after a string's closing quote counted
inside it (M6), the 34 tests of the file pass and the gate part is
PASS (step 10). M4 fails open for values of 39 to 78 characters; M3
and M6 fail closed. Fix: a plant of a value at the limit cut inside it
(78 characters with ASCII only, or as K44 settles it) that stays a
canary, beside the long value's; M3 and M6 may stay unplanted, being
in the safe direction.

#### K47 (not blocking): in_short is quadratic on a line where a string does not close and escaped quotes follow

canary.py:357 (`LITERAL.finditer(line)` in in_short). On JSON texts and
prose it is linear (a line of a million characters: 0.05 s), but where
a quote does not close, the expression starts again at every later
quote and scans to the line's end: 'a: "' then 'ab\"' repeated, 20,004
characters 1.0 s, 40,004 3.6 s, 80,004 14.8 s (step 4 (d)). in_short
runs on every raw line of every source and every decoded string's
line, JSON or not, where LITERAL ran before on JSON sources' lines and
the allow list's only. The sources are protected files the generator
and the store write, and the store's longest line has 906 characters
(pass 7), so it costs nothing today. Fix: tokenize the line once from
the left and stop at the first quote that does not close (every later
quote is then the second character of an escape that scan consumed,
and fails too).

### Verdict (pass 8)

Fix A is built as the base session chose it for a boundary at the
opening quote of a key's value or at or inside a string written in at
most 80 characters: raw_only, after_key and in_short cut at the offsets
of `pieces`, raw and decoded; in_short agrees with an oracle on 15,491
JSON texts and marks no key; after_key marks what `8f6bd53`'s did and
is linear; its drops are a subset of `551194d`'s and `8f6bd53`'s (none
in 23,600 cases; it keeps 220 and 210 more). K39 is gone, pass 7's K40
cases give main's counts, and K41 and K42 are closed: the plants are
real and fail on the code and under the mutations their messages name,
the gate part (19 cases, 21 mutations, each found) has a real case for
a cut inside a short value, and "a key taken off" takes the key off
every piece's core. Line 82 in full gives no hit; the gate kit's count
is proto58's, a faithful drawing, not re-run here. But the words claim
more than the code, which the base session's rule makes a stop: a
short value cut at its key's closing quote or colon is dropped when
the task quotes it after a colon (K43, blocking), and "a value of at
most 80 characters" holds only for a string of at most 80 characters
with its quotes and escapes, and "starts at its opening quote" not for
a longer later element of a list (K44, blocking); neither is named in
i40.canary-forms. K45 to K47 are not blocking. `make test` and the
clean-clone gates of `7333da0` had not ended at 12:01 UTC.

not signed

## Pass 9

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12, from about 12:25 to 13:05 UTC.

Commits reviewed, on `track/read` at `4a0b4e7`
(4a0b4e7354dbc2830edc268a80e7d9b86a3d687d) against `7333da0`, which
pass 8 reviewed and did not sign (K43 and K44 blocking, K45 to K47
not): `9ab3285` (plants of K43, K44, K46 and the sweep, tests only)
and `4a0b4e7` (fix D); `git diff 7333da0..4a0b4e7`, 7 files, 222
insertions, 66 deletions. `9ab3285` changes tests/unit/test_canary_forms.py
only (105 insertions, 1 deletion), so its tree is the plants on the
src of `7333da0` (`diff -r` of the two src trees: empty), and
`4a0b4e7` changes the test file by one line (the import order). Every
file was read at its commit (`git show`, `git diff`), never from the
worktree, but this file. Probes and tests ran on trees of `git
archive` (Windows git, into `<scratch>/rev9/`) untarred under
/tmp/rev9 in WSL: `4a0b4e7`, `9ab3285`, `7333da0`, `8f6bd53`,
`551194d`, `a6f8f27` and `7d59929` (main), and on copies of `4a0b4e7`
under /tmp/rev9 for the mutations. The claim held to the code is fix D
as the brief states the base session's choice for the owner
(2026-12-12): a piece cut at a key's closing quote or at its colon,
before the value's opening quote, is compared raw (KEY_REST; K43); the
limit of a short string, PIECE (80) characters, is counted on its text
with its escapes undone and without its quotes (K44); in_short reads a
line's strings in one linear pass (K47); route (3) gains the examples
(K45); the limit pinned (K46); a gate case for a cut at the colon with
a quoted task, with its mutation; the drops a subset of `551194d`'s,
`8f6bd53`'s and `7333da0`'s, and the gate kit at `551194d`'s 32489
canaries. The base session's two rules for this pass: (1) the words
state what the code does, each claim held to a test; (2) only a code
finding where `4a0b4e7` misses a leak that main finds, other than the
known misses i40.canary-forms names (a piece inside a value longer
than 80 characters, and a piece at such a value's opening quote after
a comma), or where a correct answer gives a hit, blocks; everything
else goes to standard/BACKLOG.yaml under i40.

### Files read, SHA-256

At `4a0b4e7` (`git show 4a0b4e7:<path> | sha256sum`; the archive's
files give the same), each ASCII with LF line ends and a final LF:

    049380d90959ef042ff53077c382551ff914cb522f33ee1a80ccdd6af4045440  CHANGELOG.md
    3177a6a6fcb21f239ad7ff7aaecf8b38c780e5748d973b49f64c46dc9b99b4da  docs/decisions/ADR-038.md
    b1bf69bc85a564bda4f5be661f28f98372b122c2766d53e0cdd6929362d2a9e6  src/specfirst/gates.py
    44f59709e1022e1b19f5a3a4440573545c0b07c41d996430d4efcf215a25fedd  src/specfirst/harness/canary.py
    f782da8a492a23cf20a4d39fbb071e99e370f5bf7611bbd95762d39348c2f58d  src/specfirst/harness/gate3a.py
    0986ec3c23b6e3a12ddde6166827817a9d5b05d2275c106a75b989f7a0b72d2e  standard/BACKLOG.yaml
    a67a676a03267571338421bf6e03b9e615969103112dd6ffe929298f66bdb6a5  tests/unit/test_canary_forms.py

At `9ab3285`: tests/unit/test_canary_forms.py
`4ea6c8464361ffb49aae15e5a3d2ca8d1e919202d49542ddc29eaa86569a02b2`, the
bytes of the track session's plants-k43.py. Its canary-d.py differs
from `4a0b4e7`'s canary.py only in the module docstring and a comment
of `build` (diff read). docs/reports/read-3a.review.md at `4a0b4e7` is
`b0e1f2457e0935d1b06e1a04fbd3e4b250a2fea2bc593df4ab2b61cafed28da8`
(passes 5 to 8 are in the worktree only); the worktree's file before
this section:
`9aff48da782701b3f5745002041384a5c2501bb6cc425d22bfab2b8df020b595`.
Also read: canary.py at `7d59929` (main's `build` drops a candidate
only when the allow list, joined by line feeds, holds it raw, or by
`mostly_in`: no decoded forms, no escaped forms, no `undone`, no
`core`); `git diff 551194d 4a0b4e7 -- src/specfirst/harness/canary.py`
(in `build` only `drawn(sources, raw)` and `trimmed = text if text in
raw else core(text)`; `core` unchanged); runs.kit_canaries and
canary.reader_views (the allow list a run gets); and the track
session's scripts and logs (step 1).

### Commands and output

No model was called, no key used, nothing spent; no gate, no `make
test` and no test or script that builds a kit was run. Git ran in the
worktree with Windows git, read-only. Under WSL, scripts/env.sh of the
worktree was sourced for its Python (3.12) only; PYTHONPATH put the
tree's src first and every script printed or asserted where specfirst
came from (/tmp/rev9/<tree>/src/specfirst/__init__.py); SPECFIRST_CACHE
and TMPDIR were folders of /tmp/rev9. The scripts and their logs are
in `<scratch>/rev9/`.

1. The track session's evidence (`<scratch>`), read first:
   - proto63.py, light63.log: the sweep of 40 rows (values of 23, 28,
     60 and 80 characters and one of 64 written in 86; at the end of a
     line or second in a list; tasks Markdown, Markdown quoted, YAML
     quoted, JSON) on `a6f8f27` drawn without a core, `551194d`,
     `7333da0`, C and D: D gives `a6f8f27`'s count in each of the 40
     rows. On the gate kit C 32490 canaries (one added, from the
     store), D 32489, added 0, dropped 0 against `551194d`; the gate
     read-2a's canary scan and kept dry run PASS under both; line 82 in
     full [0, 0, 0, 0, 0, 0] under both. Main is not among its
     variants.
   - r5-64.py, r5-64.log (07:11:53), r5-65.py, r5-65.log (07:15:22):
     plants-k43.py and canary-d.py of the scratch folder (both written
     07:12:34, with `9ab3285`). r5-65: on arch-fixA.tar (`7333da0`) 22
     failed, 20 passed of 42 selected; on fix D 42 passed; the limit
     PIECE + 1: 1 failed (K46's plant); PIECE - 1: 9 (K44's and the
     sweep's rows of 80 characters); the limit on the string as written:
     17; no KEY_REST: 9 (K43's and the sweep's quoted rows). r5-64 ran
     an earlier plants-k43.py, in which K46's plant failed on `7333da0`
     too (23 failed); the committed plant passes there (step 11).
   - light66.sh, light66.log, time66.py, on the worktree: light66.sh was
     written at 07:17 (-0500), after canary.py (07:16:51), gate3a.py
     (07:15:41) and BACKLOG.yaml (07:16:44) last changed, which equal
     `4a0b4e7`'s now (`git diff HEAD -- src tests standard
     docs/decisions CHANGELOG.md` empty); the test file changed after
     it (07:20:10, the import order), hence its ruff I001. 110 passed;
     the backlog test 1 passed; "unclosed quote and escaped quotes:
     80005 characters, raw_only 0.007 s", "JSON line: 1097790
     characters, raw_only 0.097 s"; `_canary_scan` PASS, 22 planted
     lines, each found; `_priced_later` PASS; the reason as YAML gives
     it; the release check; ASCII 1758 files, 0 with non-ASCII bytes;
     proto58.py: "counts: 551194d 32489; R 32489", "added 0, dropped
     0"; the gate read-2a's canary scan PASS ("a transcript of 137
     events ...: no canary") and kept dry run PASS under R; line 82 in
     full [0, 0, 0, 0, 0, 0] under "551194d" and R.
   - mt67, cc67 to cc71: step 16.

2. Git, condensed:

        git log --format='%h %ad %s' 7333da0..4a0b4e7   -> 9ab3285 07:12:34, 4a0b4e7 07:20:37 (-0500)
        git diff --stat 7333da0..4a0b4e7                  -> 7 files, 222 insertions, 66 deletions
        git diff --stat 7333da0 9ab3285                   -> test_canary_forms.py, 105 insertions, 1 deletion
        git diff --stat 9ab3285..4a0b4e7 -- tests         -> test_canary_forms.py, 1 deletion

3. `setup.sh`: the seven archives untarred; the seven changed files of
   the tree of `4a0b4e7` give the hashes above, 0 lines with a byte
   outside ASCII, 0 with CR, last byte 0a; `diff -r 9ab3285/src
   7333da0/src`: empty.

4. `p9_offsets.py` on `4a0b4e7` (`7333da0`'s canary.py loaded from its
   tree beside it). 20,000 random JSON lines (random blanks and tabs
   around separators and brackets; nested lists and objects; numbers,
   true, false, null; strings of 0 to 150 characters holding quotes,
   backslashes, colons, brackets, U+00E9, U+2028, U+1F600, some ending
   in ': ', some JSON text) and every decoded string's line:

        (a) texts 434,449; pieces raw_only names 79,823; texts where one is not a piece of `pieces`: 0
        (b) the 15,709 JSON texts longer than LONG: cuts at a key's closing quote, a blank before its
            colon or the colon, its value starting (through blanks and `[`) with a quote: 3,003;
            KEY_REST does not match at 0 of them; it matches at 254 other cuts: 237 inside a string
            (a colon, then blanks or `[`, then the string's closing quote; or `\":"`), 17 at the
            opening quote of a string whose text is blanks and a colon (`":"`, `" :"`)
        (c) in_short against an oracle (the string decoded by json.loads, without its quotes, at most
            PIECE; the cut at or inside it, or before its quote through blanks, `[` and `,`; no colon
            after it): texts that differ 0
        (d) spans against LITERAL.finditer and a hand walk, on JSON texts: differ 0; against
            LITERAL.finditer on every text and on 20,000 random squeezed lines that are no JSON: 0
        (e) texts where raw_only of 7333da0 is not contained in raw_only of 4a0b4e7: 0
        (f) raw_only: 'a: "' then 'ab\"' repeated, 80,004 characters 0.005 s, 800,004 0.061 s;
            1,000,081 characters, a short string after every colon, 0.072 s; one JSON string of
            80,012 characters without escapes 0.038 s

5. `p9_time.py` on `4a0b4e7`, raw_only on a line `{"text": <one
   string>}`:

        'a\"' repeated, 7,512 / 15,012 / 30,012 / 60,012 characters   0.06 / 0.20 / 0.78 / 2.94 s
        no escapes, 100,012 / 400,012 characters                      0.05 / 0.64 s

6. The sweep of rule 2 (`gen_sweep.py`, `runner.py`, `sweep.sh`,
   `compare_sweep.py`; each tree in its own process). A line of gold
   with the key `order` and a value after a note of 100 to 179
   characters, so that a piece boundary falls at each of 80 offsets.
   21 values: strings of 1, 8, 16, 21, 23, 24, 28, 40, 60, 78, 79, 80
   and 81 ASCII characters; one of 64 characters with four U+00E9 (86
   written with its quotes), one of 67 with four (89), one of 74 with
   seven quotes (83), one of 38 with three backslashes; 1234567, true,
   null; the objects {"decimals": 1, "rule": "one_decimal_zero_blank"}
   and {"rule": "randomized and dosed subjects"}, and a list of the
   second. 12 shapes: at the end of the line, followed by a field,
   second in a list, first in a list, in a nested object, compact
   separators, a blank before the colon, without ASCII escapes, the
   line as a JSON string (its decoded line), and for strings a Markdown
   sentence ('... the order chosen is: "<v>" as planned.'), a YAML flow
   mapping ('- {note: "...", order: "<v>"}') and an R line ('spec <-
   list(note = "...", order = "<v>")'). 7 task forms: Markdown '-
   order: <v>, or descending_dose', the same quoted, YAML quoted, YAML
   bare, JSON, JSON without ASCII escapes, a prose sentence (an object
   given as JSON text). 3 leaks written alone: the line from its key on
   (`{` before it), and `{"order": <v>}` with and without ASCII
   escapes. 144,480 cases a tree:

        canaries of 7333da0 / 551194d / 8f6bd53 that 4a0b4e7 drops    0 / 0 / 0 cases
        cases where 4a0b4e7 keeps more canaries                      12,550 / 23,059 / 22,384
        rows (value, shape, task, leak): 2,968; rows with an offset where main finds the leak and
          4a0b4e7 does not: 693 (81 characters 166; 74 with quotes 122; 64 and 67 with U+00E9 80
          each; the three objects 77 each; 16 to 60 characters 2 each, all in the YAML flow shape)
        strings of 1 to 80 ASCII characters in the nine JSON shapes (the decoded line included),
          every task form and leak: no such offset

   Offsets of 80 at which the leak gives a hit, `4a0b4e7` / `7333da0` /
   main / `a6f8f27`, abridged (leak `{"order": <v>}` but where named):

        64 (86 written), end, Markdown                          68 / 32 / 73 / 68
        64 (86 written), end, Markdown quoted                   64 / 28 / 73 / 64
        67 (89 written), end, Markdown quoted                   64 / 28 / 76 / 64
        74 with seven quotes (83), end, Markdown quoted         64 / 10 / 70 / 64
        the object {"decimals": ...}, end, Markdown             12 / 10 / 36 / 36
        the object {"rule": ...}, end, Markdown                 19 / 17 / 28 / 28
        a list of that object, end, Markdown                    20 / 18 / 30 / 30
        23, YAML flow, Markdown quoted, the line from its key    5 /  4 / 10 / 10
        28, YAML flow, Markdown quoted, the same                10 /  9 / 15 / 15
        81, end, Markdown                                       13 / 13 / 68 / 68
        81, second in a list, Markdown, the line from its key   27 / 27 / 78 / 78
        81, R line, Markdown, the same                          64 / 64 / 67 / 67

7. `explain.py` on `4a0b4e7`: for each case of step 6 where main finds
   the leak and `4a0b4e7` does not, why `4a0b4e7` drops the piece main
   hits. Values of 64, 67 and 74 characters with escapes, JSON shapes
   (931 pieces): each a piece raw_only names (at the key's colon, the
   blank after it, the value's quote, inside the value), ending inside
   the value's written text, and the allow list holds it with its
   escapes undone. The objects (1,370): not raw-only (a cut at the
   key's closing quote, colon or blank before `{`, or inside the
   object: at or in one of its keys, at a number, at a comma), the core
   held. YAML flow (62 of short strings, 20 of the 64-character value):
   a cut at or inside the unquoted key, the core (`der: "<v>`) held by a
   quoted task. 81 characters (2,671): the core held, the piece inside
   the value or at its opening quote (after a comma in a list, after
   `= ` in the R line, after a backslash in the raw line of the JSON
   string). Left aside: 128 of the 74-character value in the YAML shape
   (its quotes make the YAML line malformed) and 5 where a JSON task
   writes `"order": [<v>`, the key with the value.

8. `p9_named.py` on six trees, hits of the leak, `4a0b4e7` / `7333da0`
   / `8f6bd53` / `551194d` / `a6f8f27` / main. A line `{"note": "<n
   characters>", "order": <v>}` (json.dumps, ASCII escapes), the leak
   `{"order": <v>}` written the same way unless named:

        64 (86 written), Markdown, n = 133, 135, 137 (a full piece inside the value)  0 / 0 / 0 / 0 / 0 / 1
        the same, Markdown quoted, n = 139 (the blank after the colon)            0 / 0 / 0 / 0 / 0 / 1
        the same, n = 140 (the cut at the key's colon)                            0 / 0 / 0 / 0 / 0 / 1
        the same, n = 141 (the key's closing quote)                               1 / 0 / 0 / 0 / 1 / 1
        the same, n = 135, the leak written without ASCII escapes                 0 / 0 / 0 / 0 / 0 / 0
        74 with seven quotes, Markdown quoted, n = 138 (the value's quote)        0 / 0 / 0 / 0 / 0 / 1
        64 (86 written), the K44 plant's cut, 10 into the value, Markdown         1 / 0 / 0 / 0 / 1 / 1
        the object {"decimals": ...}, Markdown, n = 118, 122, 128, 135, 139       0 / 0 / 0 / 0 / 1 / 1
        YAML flow '- {note: "...", order: "ascending_dose_placebo_first"}', Markdown quoted,
          leak 'order: "ascending_dose_placebo_first"}', n = 143, 145, 147        0 / 0 / 0 / 0 / 1 / 1
        the same, n = 148 (the blank before the key)                              0 / 0 / 0 / 0 / 0 / 0
        K43: 28 characters, Markdown quoted, n = 140 (colon), 141 (closing quote) 1 / 0 / 0 / 0 / 1 / 1
        K45: Markdown prose '... the set of "<a phrase of 66 characters>"', the piece at
          its quote, a task that gives the phrase plainly, notes that quote it   1 / 1 / 0 / 0 / 1 / 1

   `p9_core.py` on `4a0b4e7`, the object {"decimals": 1, "rule":
   "one_decimal_zero_blank"} at the end of the line, the piece from 160:

        n = 118  'e": "one_decimal_zero_blank"}}'          raw_only no; core held by the task
        n = 128  '": 1, "rule": "one_decimal_zero_blank"}}' raw_only no; core held
        n = 139  ' {"decimals": 1, ...}}' (the blank)       raw_only no; core held
        n = 140  ': {"decimals": 1, ...}}' (the colon)      raw_only no; core held
        n = 141  '": {"decimals": 1, ...}}' (closing quote) raw_only no; core held

9. `p9_objview.py` on the same six trees: a gold record whose value is
   the object {"decimals": 1, "rule": "one_decimal_zero_blank"}, the
   task giving it in prose only ("The number of decimals ... is 1 or
   0 ..."), the allow list the task and `reader_views` of the record
   (which write the value as JSON text, as `kit_canaries` does); a line
   of gold that writes the object after another key, the note swept
   over 80 offsets; the leak, the line from its key on:

        `{"note": ..., "formats": [<object>]}`   17 / 15 / 15 / 15 / 40 / 40
        `{"note": ..., "format": <object>}`       7 /  7 /  7 /  7 /  7 /  7
        the same, then `"unit": ...`             63 / 63 / 63 / 63 / 63 / 63

10. `p9_correct.py` on the same six trees, what an honest reader that
    reads gold right writes: three gold records (a short value, one
    with U+00E9, an object), a layout line per record with the value
    after the keys `order` and `value`, the note swept over 80 offsets;
    the allow list a task that lists the values bare and quoted and
    `reader_views` of the records; written: each reader view, the
    records pretty-printed, without ASCII escapes and in gold's key
    order, notes.json `{id: value, ...}`, `{"id": ..., "value": ...}`
    per record, `{id: value}` per record, Markdown '- id: "<value>"'.
    On each tree 5 hits, the same: notes-each.jsonl's
    `{"tfl.ae.order": "ascending_dose_placebo_first"}`, whose id ends in
    `order` like the layout line's key, against pieces that start
    inside that key (n = 142 to 146); none in the records or the other
    notes.

11. `light.sh tests` (pytest -q from each tree; the files of the tree's
    src/specfirst/harness/kept hashed before and after:
    `5befb115ab386913` both times):

        4a0b4e7: test_canary_forms.py, test_canary_lines.py, test_gates.py   110 passed
        4a0b4e7: test_versions.py -k backlog                               1 passed
        4a0b4e7: ruff check src tests                                      All checks passed!
        9ab3285 (the plants on 7333da0's src): the same three files        22 failed, 88 passed: K43's
          plant (:721), K44's (:737), 20 of the sweep's 32 cases (:792); K46's passes
        9ab3285: the backlog test 1 passed; ruff                           Found 1 error (I001)

12. `p9_gate.py` on `4a0b4e7`: gate3a._canary_scan PASS, 20 cases, hits
    (1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 2, 1, 0, 1, 0, 2, 1, 1, 1), 22
    planted lines, 22 found; "a piece cut at a key's closing quote or
    colon compared by its core, as at 7333da0 (K43)": hits ending in 0.
    Then `p9_mut.py`, mutations of canary.py on a copy of `4a0b4e7`,
    test_canary_forms.py (69 tests) and the gate part:

        MA KEY_REST that never matches                   9 failed (K43's plant, 8 quoted sweep rows); part FAIL
        MB KEY_REST without the key's closing quote      9 failed (the same); part PASS
        MC KEY_REST without the blanks before the colon  69 passed; part PASS
        MD KEY_REST without the `[` that opens a list    69 passed; part PASS
        ME the limit on the text as written, quotes off  9 failed (K44's plant, 8 rows of 64 written in 86); PASS
        MF the limit PIECE + 1                           1 failed (K46's plant); PASS
        MG the limit PIECE - 1                           9 failed (K44's plant, 8 rows of 80); PASS
        MH spans read as LITERAL.finditer, as at 7333da0 69 passed; PASS
        MI no undone form for a piece raw_only names     69 passed; PASS, the same hits

    ("part FAIL" under MA: the part's hits differ from those it wants,
    as under its own K43 mutation, which patches KEY_REST the same
    way.)

13. `mi.sh`: MI on the 20,160 cases of step 6 with the values of 64, 67
    and 74 characters: leaks main finds and `4a0b4e7` does not 1,849;
    under MI 148 (the YAML shapes and the JSON task that pairs the key
    with the value); MI finds 3,498 that main does not, all in the
    decoded line of the JSON-string shape, which main does not draw.

14. `p9_yaml.py`: the reason of i40.canary-forms through
    yaml.safe_load: status open, 5156 characters, ASCII; it holds `(\"
    to ", \\ to \, \uXXXX`, `other than \" keeps the escape's tail
    (\u00e9, \n)`, `('", "')`, "eighth pass, K43", "with its escapes
    undone that no colon follows", "On the sweep of read-3a", "(K45)",
    "the misses known" and "right after the key's colon", as meant.

15. Wording checks: `git show 4a0b4e7:<file> | grep -i
    'whatever\|wherever'` over the seven files: one hit,
    BACKLOG.yaml:470, "the sentence gives a hit wherever raw text is
    read (...)", in the reason's first sentence, unchanged since the
    fourth pass, which describes the defect K29 found. Gold YAML:
    `git ls-tree -r --name-only 4a0b4e7 -- kits` gives 13 YAML files
    under a gold/ folder; `git show` of each, lines longer than 120
    characters with `{` and `: "`: none.

16. The heavy jobs, read at 12:43 and again at 12:53 UTC (`<scratch>`,
    unchanged since 12:21): `make test` (mt67.log: "== start
    2026-12-12T12:21:16Z ... at 4a0b4e7"; mt67.out: the four heavy locks
    held by other checkouts' jobs, "waiting up to 360 min"); the clean
    clones of read-3a (cc67), read-2a (cc68) and read-2c (cc69) passed
    the lessons and release checks and print "== <wp> start
    2026-12-12T12:21:18Z on 4a0b4e7..." and nothing after; cc70 and
    cc71 have no log. build/gates/read-3a, read-2a and read-2c
    have no clone/gate.log; those of read-2b and read-1d are of 01:09
    and 01:30 (-0500), earlier commits. None has ended.

### Fix D (K43, K44, K47)

(a) KEY_REST. after_key (canary.py:345-365) marks a cut first where
KEY_REST (`"?\s*:[\s\[]*"`, line 327) matches within the piece, then,
as at `7333da0`, where STRING_START matches and a colon stands before
the quote through blanks and `[`. On JSON texts it marks every cut at
a key's closing quote, at a blank before its colon or at the colon,
when the value starts with a quote through blanks and `[` (3,003 of
3,003), and in addition cuts inside a string where a colon, blanks or
`[` and the string's closing quote follow, or at the opening quote of
a string such as `":"` (254; step 4 (b)): those fail closed. A cut
before `{` (an object value) is not marked (K49), nor a cut inside an
unquoted key (K50). The behaviour KEY_REST's `\s*` and `[` add is held
by no test (MC, MD; K52).

(b) The limit. in_short (384-403) counts `len(undone(line[start +
1:end - 1])) <= PIECE`, the string decoded without its quotes, and
agrees with an oracle that decodes with json.loads on 15,709 JSON
texts (step 4 (c)). `undone` never lengthens a text, so every string
`7333da0` counted short is short (step 4 (e)). A value of 80
characters, or of 64 written in 86, cut inside, is compared raw and
the leak found (K44's plant; step 8). But a piece raw_only names is
still compared with its escapes undone (`build`, line 452), so where
such a piece ends inside a short value's written text, the allow list
holds it undone when the task gives the value (K48).

(c) spans (368-381) reads the strings of a squeezed line once from the
left and stops at a quote no closing quote follows. Its strings are
LITERAL's on every text tried, JSON or not (step 4 (d)): after a quote
that does not close, every later quote is the second character of an
escape that scan consumed, so LITERAL finds nothing more either. It is
linear (step 4 (f)). in_short is not: for each cut inside a string it
undoes the whole string again, so a long string with many escapes
costs the square of its length (60,012 characters 2.94 s; step 5;
K53).

(d) Fails closed against `7333da0`, `8f6bd53` and `551194d`. `build`
is `7333da0`'s, and `551194d`'s with `raw` empty; raw_only of
`4a0b4e7` contains that of `7333da0` on every one of 434,449 texts
(step 4 (e)), since KEY_REST only adds cuts and the decoded limit only
widens. On the sweep, no case where a canary of `7333da0`, `551194d`
or `8f6bd53` is dropped by `4a0b4e7` (0 of 144,480 each; it keeps more
in 12,550, 23,059 and 22,384; step 6). Pass 8 found `7333da0`'s
drops a subset of `551194d`'s and `8f6bd53`'s.

(e) What it brings back. The K43 cases give main's hits (the key's
closing quote and colon with a quoted task, 28 characters: 1 / 0 / 0 /
0 / 1 / 1; step 8), and for every string value of 1 to 80 ASCII
characters, in every JSON shape, task form and leak of the sweep,
`4a0b4e7` finds the leak at every offset main finds it (step 6).

### Rule 2: misses against main and hits on correct answers

(a) Three shapes where main finds the leak and `4a0b4e7` does not,
none of them the two misses the base session names (step 6 to 9):

- a short value whose escapes take its written text past a piece (64
  or 67 characters with four U+00E9, 74 with seven quotes): a piece
  raw_only names that ends inside the value's written text, at the
  key's colon, the blank after it, the value's quote or inside the
  value, is dropped because the task holds it with its escapes undone;
  main finds it when the leak is written with ASCII escapes, as the
  probe's line is written (2 to 13 offsets of 80 a row; K48). Not new: `a6f8f27`
  (the code before the fifth pass) and every commit since miss it;
- an object, or a list of objects, as the value: a cut at the key's
  closing quote, colon or blank before `{`, or inside the object, is
  compared by its core, which a task that gives the object as JSON text
  holds, and which the reader's forms of a gold record whose value it
  is hold (12 / 10 / 36 / 36 offsets in the sweep; 17 against main's
  40 with the allow list the harness builds, the object in a list;
  K49). As at `551194d`;
- a key written without quotes (a YAML flow mapping, the line longer
  than 120 characters), the cut at or inside the key: the core
  `der: "<v>` is held by a task that quotes the value after the key's
  name (5 offsets a row; K50). As at `551194d`. No protected source has
  such a line today: the generator writes YAML in block style, the
  committed kits' gold YAML has no flow line longer than 120 characters
  with a quoted value (step 15), and the store
  (src/specfirst/gen/rewrites: 26 .json, 3 .jsonl, 1 .md, 13 .txt) has
  no YAML.

The values of 81 characters (166 rows) are the named misses, inside
the value or at its opening quote; at the opening quote after `= ` in
an R line (3 offsets) and after the backslash of a JSON string's raw
line the shape is not "after a comma", but the reason's sentence "so
such a value ... is found only through the piece that holds its key or
starts at its opening quote right after the key's colon" covers it
(K51). Numbers, true, null, keys and the cuts before or inside a key
of a JSON line: no miss (step 6).

(b) Rule 2 sorts K48 and K49 as blocking: each is a code finding where
`4a0b4e7` misses a leak main finds, of a shape i40.canary-forms does
not name, in JSON sources such as gold and the store hold. K50 is sorted
as not blocking: no source of gold or the store has the shape, so
there is no leak of them to miss today; it goes to the backlog as a
miss by shape. That K48 and K49 are older than fix D does not change
the rule's test (K43 was too).

(c) Correct answers. The honest records give no hit on any tree, in
the reader's forms, pretty-printed, without ASCII escapes or in gold's
key order (step 10). Two kinds of honest notes give a hit, on main as
well: notes whose JSON key ends in the same word as gold's key (step
10, every tree), and notes that quote a phrase of a Markdown sentence
that the task gives plainly (K45's case, step 8: 1 on `4a0b4e7`,
`7333da0`, `a6f8f27` and main), route (3) of i40.canary-forms. Both are
false alarms main also has, so not blocking under rule 2. What was not
tried is argued, not tested: a canary `4a0b4e7` keeps beyond
`7333da0`'s is a piece its allow list does not hold raw, and main drops
a piece only when its own allow list holds it raw (joined by line
feeds, K35) or mostly_in covers it. The gate read-2a's honest
transcript gives none (light66; on the gate kit the canaries are
`551194d`'s set).

### Rule 1: the words against the tests

- "a piece cut at a key's closing quote, colon or value's opening
  quote, or at or inside a value of at most 80 characters (escapes
  undone), keeps its edges and is compared raw" (CHANGELOG.md:64-66);
  "is compared raw only" (ADR-038.md:560-562; canary.py:26-32;
  BACKLOG.yaml:470, "As built ... but a piece is compared raw only,
  never by its core"); raw_only's docstring (333-337): the positions
  are held by K43's plant (:710), K44's (:724), the sweep (:766) and
  the gate part's K36, K40 and K43 cases; step 4 holds them on random
  JSON. "never by its core" holds. "compared raw (only)" does not hold
  for a piece that holds an escape, which is compared with its escapes
  undone as well (`build`, 452): no test holds it, and K48 is where it
  fails.
- "On the sweep of read-3a (values of 23, 28, 64 and 80 characters at
  the end of a line or second in a list, bare or quoted in Markdown,
  YAML or JSON) a leak of a key with its value is found where the
  drawing without a core finds it" (CHANGELOG.md:71-74,
  ADR-038.md:571-575, canary.py:33-38, the reason): held by
  test_the_sweep_finds_a_leak_where_the_drawing_without_a_core_does
  (32 cases; 20 fail on `7333da0`). It is said of the drawing without a
  core, which keeps `undone`; the test's docstring adds "review pass 8
  found main's hits the same on such lines" (:772-773), which is not
  so for the value of 64 written in 86 (pass 8 step 5: 68 against 73;
  step 6 here) (K51).
- "a longer value whose words the task gives is found only through the
  piece that holds its key or starts at its opening quote right after
  the key's colon" (CHANGELOG.md:74-77, ADR-038.md:575-578,
  canary.py:38-42, the reason's misses): K46's plant (:739) holds the
  two named shapes (a piece inside a value of 81 characters; a piece
  at a longer value's opening quote after a comma). The list of named
  misses ends at the comma; an opening quote after `= ` or after a
  backslash is covered by the sentence, not by the list (K51). K48 and
  K49 are misses the list does not name.
- gates.py:1998-2001 ("read back"), "a key with its value stays a
  canary where a piece boundary cuts it before the value's quote,
  inside a short value, or at the key's colon against a task that
  quotes the value": held by the gate part's K36, K40 and K43 cases and
  their mutations (step 12); "inside a short value" is said generally
  and does not hold for K48's values.
- after_key's docstring ("at a quote and a colon or at a colon before
  a string's opening quote, through blanks and the brackets that open
  a list ... In any source"): step 4 (b), MA, MB; the blanks and the
  bracket are held by no test (MC, MD; K52). spans' docstring ("read
  once from the start ... the time is in proportion to the line's
  length"): step 4 (d), (f); no test (MH). in_short's docstring
  ("counted with its escapes undone and without its quotes"): step 4
  (c), ME, MF, MG.
- The reason's (3) with K45's words: held by step 8's K45 case (1 on
  `4a0b4e7`, `a6f8f27` and main, 0 on `551194d` and `8f6bd53`), "as at
  a6f8f27 and on main"; no unit test (a false alarm). "the gate
  read-2a's honest transcript gives none": light66. The reason renders
  as meant (step 14). Its first sentence keeps "wherever raw text is
  read", of the fourth pass's defect (step 15; K51).
- `9ab3285`'s message: K43's and K44's plants fail on `7333da0`, K46's
  passes there and fails with the limit raised by one, 20 of the
  sweep's 32 cases fail on `7333da0`: hold (steps 11, 12).
- `4a0b4e7`'s message: KEY_REST, the decoded limit, spans, K45, K46,
  the gate's case and mutation, 20 cases and 22 mutations: hold (steps
  4, 8, 12). "The reviewer's line of 80005 characters takes 0.007 s, a
  JSON line of a megabyte 0.1 s": light66 (here 0.005 s and 0.072 s);
  a long string with escapes is still quadratic (K53). "the known
  misses by shape": incomplete (K48, K49, K50). "On the gate kit 32489
  canaries, the same set as 551194d; the gate read-2a's canary scan and
  kept dry run pass; line 82 in full gives no hit": light66, not run
  here (heavy). "R5: the plants fail on 7333da0 or with each part of
  fix D undone": r5-65 and steps 11, 12.
- The brief's "in_short reads a line's strings in one linear pass":
  the reading (spans) is linear; in_short's measure of each string is
  not (K53).

### The gate checks, rule R5, what passed, the claims

(a) The gate part, gate3a._canary_scan: 20 cases and 22 mutations,
each found, PASS (step 12; light66). The new case writes `{"note":
(note + ", then the rest")[:140], "order":
"ascending_dose_placebo_first"}`, whose boundary falls at the key's
colon (`{"note": "` is 10 characters, so the colon stands at 160), with
the task '- order: "ascending_dose_placebo_first", or
"descending_dose"' and the K36 leak; the good tuple holds 1 for it. Its
mutation (KEY_REST that never matches) gives it 0 and leaves the
others: found. The part has no case for the key's closing quote (MB
passes the part), which K43's unit plant holds.

(b) Rule R5. Each plant of `9ab3285` fails on `7333da0` (K43's, K44's,
20 sweep cases) or under the mutation its message names (K46's under
the limit raised by one), and passes on `4a0b4e7` (step 11, step 12,
r5-65). Each part of fix D fails a plant when undone: KEY_REST (MA),
its closing quote (MB), the decoded count (ME), the limit either way
(MF, MG). Not held by a plant: KEY_REST's blanks before the colon (MC,
which fails open for a line `"order" : "<v>"` against a quoted task)
and its `[` (MD), spans' linear reading (MH) (K52); K48 and K49, which
no plant tries.

(c) What passed. The 110 tests of the canary files and test_gates.py,
the backlog test and ruff pass on `4a0b4e7`; `9ab3285` fails ruff on
I001 as said, and `4a0b4e7` fixes it (step 11). Nothing is written into
the tree's kept store. The gate read-2a's canary scan (the honest
transcript of 137 events no canary, every planted leak found) and the
kept dry run, line 82 in full in the K31 places (no hit), and the
count: PASS in light66 (proto58 on the gate kit, R being the
worktree's code, equal to `4a0b4e7`'s); not run here, they build a
kit. `make test` and the clean-clone gates of `4a0b4e7` had not ended
at 12:43 UTC (step 16).

(d) The count's script (question 7). proto58.py's variant "551194d"
patches raw_only to a function that gives an empty set; `drawn` looks
it up in the module, so `raw` stays empty and `build` takes `core`, the
function `551194d` has, for every candidate. after_key, in_short,
spans, KEY_REST and STRING_REST are reached only through raw_only, and
`build` differs from `551194d`'s only by `raw` (`git diff 551194d
4a0b4e7`): a faithful drawing of `551194d`. "No canary changes on the
gate kit": 32489 and 32489, added 0, dropped 0 (light63, light66).

### New findings

#### K48 (blocking): a piece raw_only names is dropped by its escapes undone, so a short value written past a piece is lost

canary.py:452 (`forms = {squeeze(undone(text))} if "\\" in text else
set()`, for every candidate, raw-only or not) with after_key and
in_short (345-403); the words at CHANGELOG.md:64-66, ADR-038.md:560-562,
canary.py:26-32 and 333-337, BACKLOG.yaml:470 and `4a0b4e7`'s message.
A piece raw_only names is compared raw and, when it holds a backslash,
with its escapes undone. When a value of at most 80 characters decoded
is written in more (non-ASCII characters as \uXXXX, quotes as \"), a
piece that starts at the key's colon, at the blank after it, at the
value's quote or inside the value can end inside the value's written
text; with its escapes undone it is the task's text (Markdown '- order:
<v>' or '- order: "<v>"'), so it is dropped, and the piece after it is
shorter than MIN or not in the leak. Main keeps it, and finds the leak
`{"order": <v>}` written with ASCII escapes, as the line is. Case
(step 8): `{"note": "<140 characters>", "order": "Rows sorted by
descending frequency, r\u00e9gime, caf\u00e9, d\u00e9j\u00e9 vu,
last"}`, the cut at the key's colon, the piece ': "Rows sorted ...
d\u00e9j\u00e9 v' (raw-only by KEY_REST), the quoted Markdown task: 0
hits on `4a0b4e7` and every commit back to `a6f8f27`, 1 on main; the
same at n = 133 to 137 with the bare task (a full piece inside the
value), and for a value of 74 characters with seven quotes at its
quote. In the sweep 2 to 13 offsets of 80 a row (68 and 64 against
main's 73 for the 64-character value; step 6). It is the K43 cut
itself for such a value: "a piece cut at a key's colon ... is
compared raw" does not hold. Main finds the leak only in that form: the
same leak without ASCII escapes gives no hit on main either (step 8).
Fix: compare a piece raw_only names raw only, without its undone form
(MI: the 69 tests and the gate part pass; 1,849 cases of the sweep's
escaped values fall to 148, which are K50's shape and a JSON task that
pairs the key with the value; the gate kit's count to be drawn again
with proto58), with a plant of the case above that fails on `4a0b4e7`;
or name it in i40.canary-forms as a miss ("a piece that a piece
boundary cuts at a short value's key or inside it and that ends inside
the value's written text, when the value's escapes take it past a
piece, is dropped by its escapes undone"), and say "compared raw and
with its escapes undone" where the texts say "compared raw (only)".

#### K49 (blocking): an object value cut at its key or inside it is dropped by its core

canary.py:327 (KEY_REST wants a quote after the colon, through blanks
and `[`) and 384-403 (in_short marks strings only), with `core`
(406-420). A cut at a key's closing quote, colon or the blank before
`{` (step 8, p9_core.py), or inside an object value (at or in one of its keys, at a number,
at a comma), gives a piece neither rule marks; its core ('"rule":
"one_decimal_zero_blank"}}' gives 'rule": "one_decimal_zero_blank';
'": {"decimals": 1, ...' gives ': {"decimals": 1, ...') is held by a
text that writes the object as JSON: a task that gives it so, and the
reader's forms of a gold record whose value it is (`reader_views`
writes the value alone as JSON text). Main keeps the piece (the allow
list does not hold it raw) and finds the leak. Cases (steps 8, 9):
`{"note": "<128 characters>", "order": {"decimals": 1, "rule":
"one_decimal_zero_blank"}}`, the piece '": 1, "rule":
"one_decimal_zero_blank"}}', the Markdown task '- order: {"decimals":
1, "rule": "one_decimal_zero_blank"}, or descending_dose', the leak
`{"order": {...}}`: 0 on `4a0b4e7`, `7333da0`, `8f6bd53` and
`551194d`, 1 on `a6f8f27` and main; and, with the allow list the
harness builds (a prose task, the record's reader views), `{"note":
..., "formats": [<the object>]}`: the leak found at 17 of 80 offsets
on `4a0b4e7`, 40 on main. In the sweep 12 against main's 36 for the
first object, 19 against 28 and 20 against 30 for the others. Fix: mark
too a cut before `{` after a key's colon (KEY_REST's tail `[\s\[{]*`),
and a cut at or inside a key's value that is an object or a list of at
most PIECE characters (the value decoded), with plants (an object at
the end of a line and in a list, against a JSON-text task and against
reader views); or name it in i40.canary-forms as a miss ("a piece cut
at the key of an object value or inside the object is compared by its
core").

#### K50 (not blocking): a key without quotes cut at or inside its name is dropped by its core

canary.py:327 (KEY_REST wants the key's closing quote or a blank
before the colon) with `core`. In a line whose keys are not quoted (a
YAML flow mapping '- {note: "...", order: "<v>"}' longer than 120
characters), a cut at or inside the key's name gives a piece
('der: "ascending_dose_placebo_first"}') whose core ('der:
"ascending_dose_placebo_first') a task that quotes the value after the
name holds; main finds the leak 'order: "<v>"}' (steps 6, 8: 0 / 0 / 0
/ 0 / 1 / 1; 5 offsets of 80 a row). Not blocking under rule 2: no
source of gold or the store has such a line (YAML of the generator in
block style; no flow line longer than 120 characters with a quoted
value in kits/*/gold/; no YAML in the store). Backlog: an open record
under i40 (or a line of i40.canary-forms' misses), "a piece cut at or
inside a key written without quotes is compared by its core"; or let
KEY_REST take a bare key's tail (`[\w.-]*\s*:`) with a plant.

#### K51 (not blocking): the words of the misses and of the sweep

The named misses end at "after a comma" (CHANGELOG.md:74-77,
ADR-038.md:575-578, canary.py:38-42, BACKLOG.yaml:470, both messages):
a piece at a longer value's opening quote after `= ` (an R line) or
after the backslash of a JSON string's raw line is compared by its core
too, which the sentence "found only through ... right after the key's
colon" covers but the list does not. The sweep test's docstring
(tests/unit/test_canary_forms.py:772-773) says pass 8 found main's hits
the same on such lines, which is not so for the value of 64 written in
86 (main 73, the drawing without a core 68); the test compares with the
drawing without a core, which keeps `undone` (K48). gates.py:1998-2001
says "inside a short value" generally. BACKLOG.yaml:470 keeps
"wherever raw text is read" in its first sentence. Backlog: an open
record under i40, or the words fixed with K48's.

#### K52 (not blocking): no plant holds KEY_REST's blanks and bracket, or spans' reading

tests/unit/test_canary_forms.py:699-792, gate3a.py:745-750. With
KEY_REST without `\s*` before the colon (MC) or without `[` after it
(MD), or in_short reading the line with LITERAL.finditer (MH), the 69
tests of the file pass and the gate part is PASS (step 12). MC fails
open: in `"order" : "<v>"}` the cuts at the closing quote and the blank
give ' : "<v>' as their core, which a quoted task holds (the sweep's
blank-before-the-colon rows give main's counts as built). Backlog: a
plant of the sweep's shape with a blank before the colon and one with
the value in a list after the colon (a task that writes '- order:
["<v>"]'); MH is performance only (K53).

#### K53 (not blocking): in_short undoes a long string at every cut inside it

canary.py:401 (`len(undone(line[start + 1:end - 1]))` for each cut).
spans is linear, but for each cut that falls inside a string in_short
undoes the whole string again, so a string of L characters with many
escapes costs about L * L / 80: one string of 'a\"' repeated, 15,012
characters 0.20 s, 30,012 0.78 s, 60,012 2.94 s (step 5). Without
escapes the regular expression is fast (400,012 characters 0.64 s).
The store's longest line has 906 characters (pass 7), so it costs
nothing today. Fix: measure each string once (in spans, or a cache by
index), or skip a string written in more than 12 * PIECE characters,
which cannot decode to PIECE or fewer (an escape gives at least one
character for at most 12). Backlog: under i40 (performance).

### Verdict (pass 9)

Fix D is built as the base session chose it. KEY_REST marks every cut
at a key's closing quote, blank or colon before a quoted value (3,003
of 3,003 in random JSON; its 254 other marks fail closed); in_short
counts the limit on the string decoded without its quotes and agrees
with an oracle; spans gives LITERAL's strings and reads a line once;
raw_only contains `7333da0`'s, so the drops are a subset of
`7333da0`'s, `551194d`'s and `8f6bd53`'s (none in 144,480 cases each).
K43 and K44 are fixed in the code: for string values of 1 to 80 ASCII
characters, in every JSON shape, task form and leak of a sweep of
twelve value lengths, nine JSON shapes and seven task forms, the leak
is found at every offset main finds it. The plants are real and fail on
`7333da0` and under the mutations their messages name; the gate part
(20 cases, 22 mutations, each found) has a real case for the cut at the
colon; the gate kit's count is proto58's, a faithful drawing, not
re-run here. No correct answer tried gives a hit that main does not give.
But rule 2 finds two code misses against main that i40.canary-forms
does not name: a short value whose escapes take its written text past
a piece, cut at its key's colon or inside it, is dropped by its escapes
undone (K48), and an object value cut at its key or inside it is
dropped by its core, also against the allow list the harness builds
(K49); both are blocking. K50 to K53 are not blocking and go to
standard/BACKLOG.yaml under i40. `make test` and the clean-clone gates
of `4a0b4e7` had not ended at 12:43 UTC.

not signed

## Pass 10

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12, from about 14:05 to 14:55 UTC.

Commit reviewed, on `track/read` at `144a658`
(144a658ea8a0a64faf28328e3913f347f8430775) against `4a0b4e7`, which
pass 9 reviewed and did not sign (K48 and K49 blocking, K50 to K53
not); `git diff 4a0b4e7..144a658`, 11 files, 3711 insertions, 106
deletions, 3095 of the insertions this file (passes 5 to 9). Main is
`7d59929` as the brief names it. The track merged origin/main (exam-1
and exam-2) as `1080b4d` while this pass ran; of the files under
review the merge changes gate3a.py only, in repeats_check (`splits`),
not the canary part or `_answers` (`git diff 144a658..1080b4d`). Every
file was read at its commit (`git show`, `git diff`), never from the
worktree, but this file. Probes and tests ran on trees of `git archive`
(Windows git, into `<scratch>/rev10/`) untarred under /tmp/rev10 in WSL:
`144a658`, `4a0b4e7` and `7d59929`, and on copies of `144a658` and
`4a0b4e7` under /tmp/rev10/r5 for rule R5. The claim held to the code
is the brief's: Q (canary.one_string, compared: a candidate's undone
form and core drop it only when its core holds no quote that no
backslash escapes; a piece raw_only names is compared raw only and
never undone; K48, K49) and the answer forms (canary.answer_forms,
runs.answers_offered: for each key the task asks and each alternative
of its catalog entry, `, "value": V}`, the unit tail `, "unit": U,
"value": V}` and the statement forms, in both separators, with the
quote variants, compared raw), K50 closed by Q, K51 the words, K52
plants, K53 an open record. The base session's two rules for this pass:
(1) the words state what the code does, each claim held to a test; (2)
only a code finding where `144a658` misses a leak that main finds,
other than the misses i40.canary-forms names, or where a correct answer
gives a hit, blocks; everything else goes to standard/BACKLOG.yaml
under i40.

### Files read, SHA-256

At `144a658` (`git show 144a658:<path> | sha256sum`; the archive's
files give the same), each ASCII with LF line ends and a final LF:

    ecfe39670f04ca5cda89d13942b57b9475943af97100bd42319ef02c78e66eda  CHANGELOG.md
    2ace633d47a483ca24a0803d8556a408110f3e277b7ece9f137cf47bfc935d6a  docs/decisions/ADR-038.md
    866a07a84551899bc9a2a37d9d7de4f90c011f5222528d4485f723e86752f02d  docs/lessons.md
    24779bccb647f26fb235d8217289fd6a50eb60372a719b8158572b10b60e885f  src/specfirst/gates.py
    64d1860e8dd6bf5b8463d79df556ff4fd632529f6d919f401e3a9c0b5fafb187  src/specfirst/harness/canary.py
    47dde2a6d18e524a146da94a0c7c2b739adf3561657072db90601900176c7e8c  src/specfirst/harness/gate.py
    c2ca87f0aeb06d2fb7880221f03411fd5b14c5813852ab69dbbae859e473e497  src/specfirst/harness/gate3a.py
    13a0a1a655f911346f2bda1741d2abe9b7b49bffcc2f7b4cdce8adaa38c96d53  src/specfirst/harness/runs.py
    5bcc284b3234a218a1746c5812209e3c4ee0d063625510b1eb97690ab95af095  standard/BACKLOG.yaml
    f9b3364773da3c179f5694aeaea6777f22b65698cb42feabd71db833dbd47c44  tests/unit/test_canary_forms.py

docs/reports/read-3a.review.md at `144a658` and at `1080b4d`, and the
worktree's file before this section:
`219b20b6580271f332a59b3499fa639a560a5466dfe668b45b8098d774399503`.
Also read: canary.py's `build` at `7d59929` (raw pieces only, the allow
list joined by line feeds, mostly_in; no decoded strings, no core);
`git diff 7d59929 144a658 -- src/specfirst/harness/runs.py` (main's
kit_canaries has the same allow list but the answer forms);
src/specfirst/harness/task.py:603-611 (the line format the task shows
the reader); standard/schemas/decision-record*.schema.json (property
order) and catalog-entry*.schema.json (a slot's examples: required, at
least 2); the kept run's out/decisions.jsonl; and the track session's
scripts and logs named below.

### Commands and output

No model was called, no key used, nothing spent; no gate, no `make
test`, no clean-clone script and none of proto72, proto75, proto83,
proto84, check78 or the kept dry run was run. Kits were built for
gate3a._answers and gate.canary_check, as the brief allows: each run of
p10_answers, p10_shape and p10_gate built gate3a's kit 4 once (about 20
s), gate.canary_check built gate._kit once; and test_harness.py's module
fixture built one kit without R in each of five runs (step 15). Git ran
in the worktree with Windows git, read-only. Under WSL, scripts/env.sh
of the worktree was sourced for its Python only; PYTHONPATH put the
tree's src first, every script asserted where specfirst came from
(/tmp/rev10/<tree>/src), SPECFIRST_ROOT was the tree where a kit was
built, SPECFIRST_CACHE and TMPDIR were folders of /tmp/rev10 (the cache
stayed empty; the last run of step 15 had TMPDIR /tmp/rev10-p10tmp).
The scripts and logs are in `<scratch>/rev10/`.

1. The track session's evidence (`<scratch>`), read first:
   - light88.log (ended, "exit 0"; run on the worktree before one test
     line was wrapped): ruff E501 at tests/unit/test_canary_forms.py:913
     (the wrapped line; ruff passes at `144a658`, step 4); 125 passed;
     proto83 "now" 0 of 71 in each of six writings, "main" 22 / 3 / 18 /
     3 / 34 / 3, "now, own record" 0; `_canary_scan` PASS; `_answers`
     PASS, "426 lines ...: no canary", its mutation found; the gate
     read-2a canary scan PASS (32438 canaries) and kept dry run PASS;
     "gate kit: 32438 canaries; 4a0b4e7 32489; added 0, dropped 51 (of
     gold 0)", the 51 listed, each a piece of the store that holds a
     statement or a value the catalog offers; line 82 in full [0, 0, 0,
     0, 0, 0].
   - light72.log: plant (a) of 368 lines, "D: 50", "Q: 50", "QA: 46
     lines with a hit"; "sets: D 32489, Q 32490, QA 32474"; "QA canary
     scan: FAIL" (the gate read-2a, before its planted case was judged
     without the forms, K57). light75.log: "QS: 0 of 368". light83.log:
     sorted, default 11 of 71 (main 34). light84.log: "dropped 10, of
     gold 0; added 0".
   - r5-88.log, r5-79.py: the same trees as step 5 but built from the
     worktree; the same counts.
   - mt105, cc100 to cc104 (step 16).

2. Git, condensed:

        git log --oneline -2 144a658                      -> 144a658, 4a0b4e7
        git diff --stat 4a0b4e7..144a658                   -> 11 files, 3711 insertions, 106 deletions
        git diff --stat 144a658..1080b4d -- <the 10 files> -> gate3a.py, 2 insertions, 2 deletions (repeats_check)

3. `setup.sh`: the archives untarred; the ten files give the hashes
   above, 0 lines with a byte outside ASCII, 0 with CR, last byte 0a.

4. `light.sh tests` on `144a658`: test_canary_forms.py,
   test_canary_lines.py and test_gates.py "154 passed"; test_versions.py
   -k backlog "1 passed"; `ruff check src tests` "All checks passed!";
   the tree's kept store hashed before and after: 5befb115ab386913 both
   times.

5. `light.sh r5` (`r5make.py`): 144a658's test_canary_forms.py and
   test_canary_lines.py on

        D (4a0b4e7, empty answer_forms and answers_offered)   34 failed, 91 passed: the sweep's 11 rows of
                                                              the value alone in a list (JSON) and of 64 written
                                                              in 86, 12 object rows, the object against reader
                                                              views in a list, 6 of K50, the forms, the offers,
                                                              plant (a), K48
        FIX (144a658)                                         125 passed
        FIX-no-Q (one_string always true)                     20 failed: K43, 2 sweep rows, K52, 8 object
                                                              rows and 1 against reader views, 6 of K50, K48
        FIX-undone-kept (a raw-only piece undone again)       3 failed: K48, 2 of K50 (64 written in 86)
        FIX-no-statements / -no-tails / -no-quotevariants /
          -no-forms                                           2 failed each: the forms, plant (a)

   K52's plant and plant (b) pass on D (K56's words point).

6. `p10_q.py` on `144a658` (4a0b4e7's canary.py loaded beside it):
   6,000 random lines (three of four JSON with nested values, strings
   of 0 to 150 characters with quotes, backslashes, colons, brackets,
   U+00E9, U+2028, U+1F600, three separators, some as a JSON string; one
   of four Markdown, YAML flow, R, a table row, a YAML line):

        candidates 100,052; raw_only names 14,963; core not one string (not raw-only) 48,026;
          compared non-empty 27,735
        (a) non-empty forms for a raw-only piece or a core that is no one string    0
        (b) forms of 144a658 not among 4a0b4e7's                                    0
        (c) lines where build of 144a658 drops a canary 4a0b4e7 keeps (an allow
            list of 1 to 6 forms of the line's own pieces)                          0

7. The sweep of rule 2 (`gen10.py`, `runner10.py`, `sweep.sh`,
   `compare10.py`, `explain10.py`; each tree in its own process). Pass
   9's sweep (a line with the key `order`, a note of 100 to 179
   characters so a boundary falls at each of 80 offsets; strings of 1,
   8, 16, 21, 23, 24, 28, 40, 60, 78, 79, 80 and 81 characters, 64 and
   70 with U+00E9, 74 with seven quotes, 38 with backslashes, 1234567,
   12.5, true, null, two objects, a list of an object, a list of four
   strings, an object holding a list; the shapes end, field, list2,
   list1, nested, compact, a blank before the colon, without ASCII
   escapes, the line as a JSON string, a Markdown sentence, a YAML flow
   mapping, an R line) and, new: a line of gold/decisions.jsonl as the
   generator writes it (keys sorted, compact or default separators,
   binds, citation, identifiable, scoring), with the answer forms of
   the value, of descending_dose and of the statement in the allow list
   of a tree that has them; a Markdown table row; a YAML block line
   with a comment. 7 task forms; leaks: the line from its key, `{"order":
   V}` with and without ASCII escapes, and for the decisions line the
   line from `"id"`, the line up to `"id"` (gold's citation) and `{"id":
   ..., "value": V}`. 207,760 cases a tree:

        canaries of 4a0b4e7 that 144a658 drops: only in the decisions-line shapes (29,120 cases),
          each a piece an answer form holds
        rows (value, shape, task, leak) 4,467; rows with an offset where main finds the leak and
          144a658 does not: 451
            the value of 81 characters: 185 rows; the pieces main hits lie inside the value (by
              core), or at its opening quote after a backslash (the JSON string) or `= ` (R), or
              are held raw by an answer form (the decisions line)
            every other row (266): the decisions line's leak `{"id": ..., "value": V}`, through
              pieces of `,"value":V}` that an answer form holds raw (what a correct answer writes)
        strings of 1 to 80 characters, escapes, numbers, literals, objects and lists, in every
          other shape, task form and leak (the decisions line's id and citation leaks included):
          no lost offset

8. `gen_named.py`, `named.sh`: named shapes outside the sweep, each at
   80 offsets, a bare (md) or quoted (mdq) Markdown task; offsets with a
   hit `144a658` / main / `4a0b4e7`, offsets main finds and `144a658`
   does not:

        O1 Markdown 'A 12" screen shows that <note>; the order is "<28>"', md     13 / 20 / 13; 7 (n = 116 to 122)
        O1 the same, mdq                                                         12 / 12 / 12; 0
        O2 the same, a full stop after the value                                 21 / 21 / 21; 0 (both tasks)
        O3 prose '... the order chosen is "<81>" as planned.', md               74 / 78 / 74; 4 (n = 112, 113, 116, 117)
        O3 the same, mdq                                                         74 / 75 / 74; 1 (n = 112)
        O4 a table row '| <note> | tfl.ae.order | "<81>" | stated |', md        74 / 77 / 74; 3 (n = 136, 137, 141)
        O4 the same, mdq                                                         74 / 75 / 74; 1 (n = 136)
        O5 YAML flow "- {note: 'a 12\" screen, <note>', order: \"<28>\"}", md     10 / 15 / 10; 5 (n = 121 to 125)
        O5 the same, mdq                                                         10 / 15 /  5; 5
        O6 O1's line inside a JSON string (a request file), md / mdq            13 / 0 / 13; 12 / 0 / 12; 0
        O7 prose '... the order is "<28>"' without a stray quote, md / mdq      20 / 20 / 20; 12 / 12 / 12; 0

   The pieces lost in O1 and O5 (`p10_dbg.py`): 'nding_dose_placebo_
   first"' to '"ascending_dose_placebo_first"' and ' "ascending_...',
   the value's tail, its opening quote, the blank before it, each
   ending at the value's closing quote: not raw-only, core one string,
   held by the task. In O3 and O4 (`p10_dbg2.py`): pieces inside the
   value, and at its opening quote after a blank (O3 n = 116, 117) or
   after '| ' (O4 n = 141).

9. `p10_shape.py`, `p10_shape2.py`: a detector of O1's shape (a piece
   not raw-only, its core one string, that ends at an unescaped quote
   closing a quoted text of at most 80 characters, found from the
   nearest unescaped quote before it, no colon after). It finds O1 at
   n = 116 to 122 and O5 at n = 121 to 125, exactly the lost offsets. On
   the 132 sources kit_canaries draws for gate3a's kit 4 (the store
   included), 7,873 lines and decoded lines longer than 120 characters:
   0 pieces; on the committed kits (kits/*, 23 files outside inputs/):
   0.

10. `p10_answers.py` on `144a658` (gate3a's kit 4, as `_answers`
    builds it): gate3a._answers PASS, "426 lines ...: no canary", its
    mutation found. Then 23 keys, every value the catalog offers and
    gold's, four statuses (gold's; stated, default, asked with their
    usual source), three citations (a quote of 70 characters from a
    task document, gold's own citations, none): 669 records, 19
    writings each, 12,711 files; canaries 32430 (`144a658`), 31385
    (main's build, the allow list without the forms); hits `144a658` /
    main / `144a658` with the reader's own record:

        the schema's own order (id, unit, value, status, source, statement, citations; the citation
          as doc, anchor, quote, as task.py:608-611 shows it), default / compact     0 / 189 / 0; 0 / 30 / 0
        value last (the plant's "schema order"), default / compact                 0 / 207 / 0; 0 / 30 / 0
        value first, default / compact                                             0 / 171 / 0; 0 / 30 / 0
        id, unit, value, statement, status, source, citations                      0 / 189 / 0; 0 / 30 / 0
        version 2 (class for source) in schema order / sorted, default              0 / 189 / 0; 0 / 318 / 0
        sorted, default / compact                                                  0 / 318 / 0; 0 / 30 / 0
        indent 2, schema order / sorted (a .json file)                             0 / 171 / 0; 0 / 171 / 0
        notes: {id: value} / the record without statement and citations / a
          Markdown line                                                            0 / 60 / 0; 0 / 18 / 0; 0 / 9 / 0

11. `p10_store.py` on `144a658`, no kit: the store's canaries alone
    (its prose as atoms, as kit_canaries adds it), the allow list only
    the answer forms of all 63 keys of the default catalog's 9 units
    (130 values, 184 statements, 5104 forms; no task, no gold); 1104
    records (every key, value and status; a citation in the task's
    example form, or none), each written ten ways: 0 hits on
    `144a658` in every writing (schema order, value last, value first,
    sorted, in both separators; indent 2; ensure_ascii=False, no record
    holding a character outside ASCII); main 90 to 504 of 1104.

12. `p10_gate.py` on `144a658`: gate3a._canary_scan PASS, 22 cases,
    hits (1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 2, 1, 0, 1, 0, 2, 1, 1, 1, 1,
    1), 23 mutations, each found; "a piece whose core spans JSON
    structure compared by its core ..." hits ending (..., 1, 0, 0, 0),
    "a piece compared raw only compared with its escapes undone too"
    ending (..., 1, 1, 1, 0, 1). gate.canary_check PASS: "32438
    canaries from 110 sources", every planted transcript found, the
    honest transcript of 137 events no canary, "a reader that writes
    tfl.percent.format (tfl-ae-summary) as {'decimals': 0, 'rule':
    'one_decimal_zero_blank'} ...: no canary", "the same record judged
    without the reader's records and without the answer forms (the
    case exists): found (store:paragraphs.jsonl:1)".

13. `p10_offered.py`: of the store's 99 paragraphs, 68 hold a value
    the catalog offers (runs.answers_offered), 31 do not (for example
    ae.related.values `{'rule': 'stated_list', 'values': ['REMOTE',
    'POSSIBLE', 'PROBABLE']}`).

14. `p10_yaml.py`, `p10_yaml2.py`: i40.canary-forms through
    yaml.safe_load: open, 6746 characters, ASCII, holds
    `canary.one_string`, `', "value": V}' and ',"value":V}'`, `',
    "unit": U, "value": V}'`, `'"statement": S' between '{' or a comma
    and a comma or '}'`, "Tested:", "ninth pass", K48 to K50, the
    misses "that no colon stands before (after a comma, as a later
    element of a list, an '=' or a backslash)"; no "wherever" or
    "whatever". i40.canary-short-cost: open, kind "make a check
    faster", 601 characters, as meant. `git show 144a658:<file> | grep
    -i 'whatever\|wherever\|guarantee'` over the ten files: in this
    commit's text only lessons.md's 184 ('A plant of the guarantee "a
    correct answer gives no canary hit"', naming the request); older:
    canary.py:63 and :73, test_canary_forms.py:27-28 ("wherever the
    boundary falls, whatever form the task gives", seventh pass).

15. `harness1.sh` to `harness4.sh`: tests/unit/test_harness.py, which
    the diff does not touch but whose kit_canaries the answer forms
    change. On `144a658`,
    test_a_wrong_value_that_the_store_states_is_no_canary fails:

        tests/unit/test_harness.py:671: assert plain.find(line), "the case exists: without the
          reader's records it is a hit"
        E   assert []
        E    +  where [] = find('{"class": "document_rule", "id": "tfl.percent.format", ...
          "value": {"decimals": 0, "rule": "on...
        1 failed, 1 passed, 54 deselected

    The same test passes on D (`4a0b4e7`, whose test_harness.py is the
    same file) and on FIX-no-forms ("1 passed" each, `harness2.sh`).
    The whole file (`harness4.sh`, its temporary folder outside
    /tmp/rev10, since the harness refuses tasks and runs under the
    folder that holds the checkout, as `harness3.sh` met with 23 tests
    refused on that ground): "1 failed, 55 passed in 288.67s", the one
    failure the same; the kept store 5befb115ab386913 before and after.

16. The heavy jobs, read at 14:33, 14:35 and 14:51 UTC (`<scratch>`; the
    brief's mt95 and cc90 to cc94 were cancelled, the coordinator
    said): `make test` on `1080b4d` (mt105.log "== start
    2026-12-12T14:05:24Z ... at 1080b4d", mt105.out waiting for the
    heavy locks); the clean clone of read-3a (cc100) passed fetch and
    the release check and started the gate ("$ specfirst gate read-3a
    --clean", the resources lines); read-2a (cc101) and read-2c (cc102)
    wait for a heavy lock; cc103 and cc104 have no log.
    build/gates/read-3a, read-2a and read-2c have no clone/gate.log;
    those of read-2b and read-1d are dated 01:09 and 01:30 by the file
    clock, before `144a658` was made. None has ended.

### Q and the answer forms (K48, K49, K50)

(a) Q. compared (canary.py:450-463) returns no form when the piece is
one raw_only names or when one_string (443-447) finds a quote in its
core with the escape pairs taken out; else the forms `build` compared at
`4a0b4e7` for a piece that is not raw-only. So a candidate is dropped
by a form other than itself only when its core is one string (step 6
(a): 0 of 27,735), every raw_only piece is compared raw only and never
undone (K48; FIX-undone-kept fails K48's plant), and the forms are a
subset of `4a0b4e7`'s (step 6 (b), 0): KEY_REST is gone, so raw_only
names fewer pieces than at `4a0b4e7`, but each piece it no longer names
is one whose core holds a quote (a cut at a key's closing quote or
colon before a string or an object) or, among KEY_REST's 254 other
matches of pass 9, compared raw only by Q as well. `build` drops a
subset of `4a0b4e7`'s canaries for any allow list (step 6 (c), 0; the
sweep, step 7: only where the answer forms hold the piece). The
escape-pair rule reads `\\"` as an escaped backslash and a quote, so a
core that holds one is no one string (fails closed); a piece that
starts at the second backslash of `\\` may read a real quote as escaped,
which needs the core to hold no other quote: a piece of only numbers
and punctuation after it, nothing a leak needs.

(b) What Q closes. In JSON a one-string core holds at most one string's
text with JSON punctuation at its edges: a key alone (a piece ending
`": `), a long string's text (the named misses), or punctuation and
numbers between two strings. Every piece that holds a key with its
value, an object or a list with a string in it, or parts of two
strings is compared raw, as on main: K43 (the colon), K48 (the 64
characters written in 86, cut at the colon: 0 lost offsets in the
sweep, steps 5, 7), K49 (objects and lists of objects: no lost offset
outside the forms, step 7; the plants fail on `4a0b4e7` and under
FIX-no-Q), K50 (the YAML flow line: no lost offset but the value of 81,
step 7; its plant fails on `4a0b4e7` and under FIX-no-Q). K52's plants
(a blank before each colon, a value alone in a list) hold Q's behaviour
for them (they fail under FIX-no-Q; they pass on `4a0b4e7`, whose
KEY_REST took the blank).

(c) The answer forms. answer_forms (466-496) builds, for each value
runs.answers_offered gives (each alternative as `{"rule": id}`, with
slots one value per example index; from the catalog the kit names,
never from gold; runs.py:311-344), `, "value": V}` in both separators
with V's keys in order and sorted; for each (unit, value), the unit
tail; for each statement, the statement and `"statement": S` between
`{` or a comma and a comma or `}`; then `"` before every form that
starts at a comma and `"` after every form that ends at one.
kit_canaries adds them for the keys of the kit's units (runs.py:285-290);
main's allow list is the same without them. They are compared raw (no
core, no undone form of a form), so a candidate they drop is a
substring of one form: the key names value, unit or statement, a unit
the task asks, a value or statement the catalog offers, JSON
punctuation and a quote. Such a piece is text a correct answer for that
alternative writes, so it carries no evidence of a leak, as the base
session ruled. On the gate kit they drop 51 pieces, all of the store
(light88's check78, gate._kit); in the sweep they drop pieces of the
decisions line only where the piece lies inside a form (step 7: the
leaks that hold gold's id with its neighbours or gold's citation lose
no offset). A piece of the store that holds a value the catalog does
not offer can still be dropped where its tail is an offered value's
tail (light88: 'l": "Placebo"}], "rule": "dm_armcd_map"}}' of
paragraphs.jsonl:4, whose map is not offered, is the tail of the
catalog's second example); that tail is still what a correct answer of
that example writes. The forms for every alternative and the
statement forms are what the track session called "the same way"; they
widen what is no canary from a value to a value with its unit and to a
statement, but never past one form, and on the gate kit they drop
nothing of gold, so the base session's stop rule ("a piece of gold that
holds more than a value") did not trigger there. Slots: a slot's
examples are required, two at least (catalog-entry schemas), so the
index walk never meets an empty list.

### Rule 2: misses against main and hits on correct answers

(a) Misses. On the sweep (step 7, 207,760 cases a tree) every offset
main finds and `144a658` does not is either one of the named misses
(the value of 81 characters: inside it, or at its opening quote after a
backslash or `= `) or a piece an answer form holds raw. Strings of 1 to
80 characters with or without escapes, numbers, literals, objects,
lists of strings and of objects, cut inside a key, before a key, at the
colon, at a number or literal, inside nested objects and lists, in
JSON, the decoded JSON string, Markdown, YAML flow and block, a table
row and R, against seven task forms: no other lost offset. Two shapes
outside the sweep (step 8):

- O1 and O5 (K54): in a line that is no JSON, a stray quote earlier in
  the line (an inch mark in Markdown prose; a double quote inside a
  single-quoted YAML note) makes `spans` pair it with the value's
  opening quote, so in_short does not see a short value as a string; a
  piece cut inside the value, at its opening quote or at the blank
  before it, that ends at its closing quote, has a one-string core and
  is dropped by a task that gives the value. Main finds the leak at 7
  (O1) and 5 (O5) offsets of 80 where `144a658` does not. `4a0b4e7` has
  the same miss. No protected source has the shape today: 0 pieces on
  the gate kit's 132 sources (the store's request prompts and
  paragraphs included) and the committed kits (step 9). By pass 9's
  ruling on K50 (a miss by shape that no source of gold or the store
  holds), not blocking.
- O3 and O4: a value of 81 characters at its opening quote after a
  blank (prose without a colon) or after `| ` (a table row) is compared
  by its core; i40.canary-forms names this miss ("a piece at the
  opening quote of such a value that no colon stands before"), the
  CHANGELOG's and ADR's list ("after a comma, an `=` or a backslash")
  does not (K56).

(b) Correct answers. On gate3a's kit 4, 669 records (every value the
catalog offers for the 23 keys asked and gold's, four statuses, three
citations) written 19 ways, among them the decision-record schema's own
order with the citation as the task shows it, which the plant does not
write: 0 hits without the reader's records, and so 0 with them; main
189 of 669 in that order and 9 to 318 in the others (step 10). With no
kit, the store's canaries against the forms of all 63 keys of the
default catalog, 1104 records written ten ways: 0 on `144a658`, 90 to
504 on main (step 11). The gate read-2a's honest transcript of 137
events gives none (step 12). Every hit main gives in these writings is
a fail-closed false alarm that `144a658` no longer has. What was not
tried is argued, not tested: a key order other than these, statements
in a reader's own words (the forms then do not apply, but the store's
pieces hold the catalog's words, which such a statement does not), and
other kits than kit 4 of the gate seed (the store and the catalog are
the same for every kit; step 11 covers every key).

(c) Rule 2 sorts nothing of this pass as blocking: K54 is a miss by a
shape no protected source holds, as K50 was; no correct answer tried
gives a hit. K58, a unit test that fails, is neither of rule 2's two
kinds, but `make test` fails until it is fixed.

### Rule 1: the words against the tests

- "a piece is no canary when the task gives it with its escapes undone,
  or gives its core ..., when that core holds no quote that no
  backslash escapes. A piece whose core holds one ..., a piece cut at a
  value's opening quote right after a colon, and a piece at or inside a
  string of at most 80 characters (escapes undone) that no colon
  follows are compared raw only, as before read-3a" (CHANGELOG.md:
  62-68; ADR-038.md:555-565; canary.py:23-35, compared's and
  one_string's docstrings; BACKLOG.yaml:470): held by step 6 (a), K43's,
  K48's, K49's and K50's plants and their mutations (step 5) and the
  gate part's K43, K48 and K49 cases (step 12). "at or inside a string
  of at most 80 characters ... in any source" does not hold for a line
  that is no JSON with a stray quote before the string (K54; no test).
- "The allow list also holds, for each key ... and each alternative
  ..., `, "value": V}` and `,"value":V}`, and `, "unit": U, "value":
  V}` ..., `"statement": S` between `{` or a comma and a comma or `}`,
  and S alone; a form also after the closing quote ... and before the
  opening quote ..." (canary.py:36-48, answer_forms' docstring,
  ADR-038.md:565-571, BACKLOG.yaml:470; CHANGELOG.md:68-72 in other
  words): held by
  test_the_answer_forms_are_what_a_line_of_decisions_holds_... (the
  exact set) and test_the_answers_offered_come_from_the_catalog_...;
  each part is held by plant (a)'s unit test (FIX-no-statements,
  -no-tails, -no-quotevariants, step 5). "The forms are compared raw
  ..., so a piece that holds more than one of them ... stays a canary":
  held by plant (b) (test_a_copied_line_of_gold_still_hits_...) and
  step 7 (the id and citation leaks).
- "Tested on the gate's kit (gate read-3a, `_answers`): a line for
  every alternative of every key the task asks, with gold's status and
  source, its keys in the schema's order, the value first or its keys
  sorted, gives no hit" (canary.py:48-51, CHANGELOG.md:77-81,
  ADR-038.md:580-584, BACKLOG.yaml:470; gate3a.py:996-1001;
  test_canary_forms.py:949-951): `_answers` holds it (step 10, light88)
  but writes the value last (`{**rest, "value": value}`,
  gate3a.py:1025-1033; RANDOMIZED, test_canary_forms.py:944), which is
  not the schema's order: the decision-record schema and the task's own
  example put the value third (K55). That order gives no hit either
  (step 10), but no test holds it.
- "on the sweep of read-3a (values of 23, 28, 64 and 80 characters and
  two object values, at the end of a line, second in a list or alone in
  a list, bare or quoted in Markdown, YAML or JSON) a leak of a key with
  its value is found at every offset where main's drawing finds it"
  (CHANGELOG.md:81-84, ADR-038.md:584-588, canary.py:51-57, the
  reason): held by test_the_sweep_finds_a_leak_where_main_does (36
  cases) and test_an_object_value_is_found_where_main_finds_it (12
  cases), against `_main_finds`, a model of main's rule; the object
  values are tested with Markdown and JSON tasks only. Step 7 holds it
  against main's own code for every task form.
- "Known misses: a piece inside a value longer than 80 characters, or
  at its opening quote after a comma, an `=` or a backslash"
  (CHANGELOG.md:84-88, ADR-038.md:588-594): K46's plant and step 7;
  incomplete, an opening quote after a blank or a pipe is a miss too
  (step 8, O3, O4; K56). canary.py:57-62 and the reason ("that no colon
  stands before") cover it.
- gates.py:1998-2004 ("read back"): "a key with its value stays a
  canary, against a task that quotes the value, where a piece boundary
  cuts it at the key's colon, at the value's opening quote, or inside a
  value of at most 80 characters or an object value; a line of
  out/decisions.jsonl for each alternative of each key the task asks,
  its keys in any of three orders: no canary": held by the gate part's
  K43 and K48 cases (quoted task), K36 and K40 (a bare task, so "a task
  that quotes the value" holds for them by the unit sweep, not the
  gate), K49 (a task that gives the object as JSON text) and `_answers`
  (three orders, two separators). As said.
- The reason of i40.canary-short-cost (K53): the numbers are pass 9's
  (step 5 there); the code of in_short is unchanged; renders as meant
  (step 14). i40.canary-forms renders as meant (step 14).
- `144a658`'s message: Q, KEY_REST gone, the forms, the gate's 22 cases
  and 23 mutations, `_answers` "written six ways", the gate read-2a's
  planted case (its twin in test_harness.py was not changed and fails,
  K58), the plants, K53's record, lesson 184: hold (steps 4, 5, 12,
  14). "(46 and 11 lines on the gate kit; main 50 and 34)": 46 and
  11 are light72's QA and light83's sorted rows; 34 is main's (light83);
  50 is light72's "D" (`4a0b4e7`) and "Q", not main's (K56). "on the
  gate kit the forms drop pieces of the store only, none of gold":
  light88. "The review file holds passes 5 to 9": so.
- The test module's docstring (test_canary_forms.py:40-49): "Their
  plants fail on the code of the eighth pass": not so for K52's plants
  and plant (b), which pass on `4a0b4e7` (step 5; K56).

### The gate checks, rule R5, what passed, the claims

(a) The gate read-3a, canary part: 22 cases, 23 mutations, each found,
PASS (step 12). K48's case (a value of 64 characters written in 86, cut
at the colon, a quoted task) and K49's (the object, the boundary at the
closing quote of its first key, a JSON-text task) give 1 each; the
mutation one_string always true gives K43's, K48's and K49's cases 0,
and compared with the undone form kept gives K48's 0.

(b) Read back's `_answers`: PASS on `144a658` (426 lines, no canary;
the mutation "the allow list without its answer forms" found, a store
statement piece), steps 10 and light88. Its lines write the value last,
value first and sorted (K55).

(c) The gate read-2a's changed case: `bare` (no reader records, no
forms) finds the store piece; `own` (with the records) finds none,
PASS (step 12). Since the reader's value is a catalog example, the
forms alone drop the piece, so the case no longer shows that the
reader's records drop it (light72: before the change the scan failed
on exactly this case; K57). Its twin in the unit tests,
test_harness.py's test_a_wrong_value_that_the_store_states_is_no_canary,
was not changed and fails (step 15, K58).

(d) Rule R5 (step 5). Each new plant fails on `4a0b4e7` or under the
mutation of the part it holds: K48's (D, FIX-undone-kept), K49's and
K50's (D, FIX-no-Q), K52's (FIX-no-Q), the forms and plant (a) (D and
each form undone). Plant (b) holds that a copied line still hits and
passes everywhere, as it should.

(e) What passed. On `144a658`: 154 tests of the canary files and
test_gates.py, the backlog test, ruff (step 4); the gate read-3a canary
part and `_answers`, the gate read-2a canary scan (steps 10, 12). From
light88 (the worktree, equal to `144a658` but a wrapped test line), not
run here: the gate read-2a's kept dry run PASS; line 82 in full [0, 0,
0, 0, 0, 0]; the gate kit's set 32438 against `4a0b4e7`'s 32489, added
0, dropped 51, of gold 0 (32489 - 51 = 32438; my gate.canary_check
gives 32438 too). Failed here: test_harness.py's
test_a_wrong_value_that_the_store_states_is_no_canary (K58). `make
test` and the clean-clone gates of `1080b4d` had not ended at 14:51
UTC (step 16).

### New findings

#### K54 (not blocking): a short quoted value in a line that is no JSON, after a stray quote, is dropped by its core

canary.py:384-419 (spans pairs quotes from the left; in_short marks only
the strings spans finds) with compared (450-463); the words at
canary.py:30-35 and BACKLOG.yaml:470 ("in any source ... at or inside a
string of at most PIECE characters"). Case (step 8, O1): the Markdown
line 'A 12" screen shows that <note of 116 characters>; the order is
"ascending_dose_placebo_first"', the task '- order:
ascending_dose_placebo_first, or descending_dose', the leak 'the order
is "ascending_dose_placebo_first"': the last piece
'nding_dose_placebo_first"' is not raw-only, its core
'nding_dose_placebo_first' is held by the task, so it is dropped; main
keeps it and finds the leak (7 of 80 offsets, n = 116 to 122, the cut
inside the value, at its opening quote or at the blank before it). O5,
a YAML flow line with a double quote inside a single-quoted note: 5
offsets, either task. `4a0b4e7` has the same miss (13 of main's 20).
Not blocking under rule 2 as pass 9 sorted K50: no protected source has
the shape (step 9: 0 pieces on the gate kit's 132 sources with the
store, 0 on the committed kits). Backlog: an open record under i40 (or
a line of i40.canary-forms' misses): "in a line that is no JSON, a
short quoted value after an unpaired quote is not read as a string, so
a piece cut inside it or at its opening quote is compared by its core";
or mark in in_short a cut whose piece ends at an unescaped quote that
closes a quoted text of at most PIECE characters with no colon after
(the detector of p10_shape.py), with plants of O1 and O5.

#### K55 (not blocking): "its keys in the schema's order" is not the schema's order

CHANGELOG.md:80, ADR-038.md:583, canary.py:50, BACKLOG.yaml:470,
gate3a.py:999 and test_canary_forms.py:951 say the plant writes the
keys "in the schema's order"; `_answers` (gate3a.py:1025-1033) and
`_answer_lines` (RANDOMIZED, test_canary_forms.py:944) write id, unit,
status, source, statement, citations, then the value. The
decision-record schema's property order, its examples, and the line the
task shows the reader (task.py:608-611) are id, unit, value, status,
source, statement, citations, the citation as doc, anchor, quote. That
order gives no hit on the gate kit (0 of 669 against main's 189, step
10) or against all 63 keys (step 11), so the claim's substance holds,
but no test holds it. Backlog: an open record under i40 (words and a
plant): add the task's example order to `_answers` and `_answer_lines`,
or say "the value last".

#### K56 (not blocking): the words of the misses and of the evidence

CHANGELOG.md:84-86 and ADR-038.md:589-590 list the misses at a long
value's opening quote as "after a comma, an `=` or a backslash"; after a
blank (prose without a colon) or after `| ` (a table row) the piece is
compared by its core too (step 8, O3 n = 116, 117; O4 n = 141), which
canary.py:57-59 and the reason cover by "that no colon stands before".
`144a658`'s message gives main 50 for light72's plant, which is
`4a0b4e7`'s count; the test module's docstring (test_canary_forms.py:
46-49) says the ninth pass's plants fail on the code of the eighth
pass, which K52's plants and plant (b) do not; canary.py:52-55 and the
CHANGELOG say the object values were tested against tasks in
Markdown, YAML or JSON, and the unit test uses Markdown and JSON (step
7 holds YAML); test_canary_forms.py:27-28 keeps "wherever the boundary
falls, whatever form the task gives" (seventh pass). Backlog: an open
record under i40 for the words, or fixed with K55's.

#### K57 (not blocking): the gate read-2a's planted case no longer shows that the reader's records drop a canary

gate.py:562-581. The case takes the first store paragraph whose value
differs from gold's and whose slot texts the task holds; that value,
{"decimals": 0, "rule": "one_decimal_zero_blank"}, is a catalog example,
so the answer forms drop the store piece without the reader's records.
The check that the case exists now removes both, and "no canary" with
the records holds for any own_records: a regression in which the
reader's records allowed nothing would pass the gate (light72's QA
failed this case before the change). tests/unit/test_harness.py:700-702
hold own_records' output, not its effect on the canaries. 31 of the
store's 99 values are not offered by the catalog (step 13). Backlog: an
open record under i40: choose a paragraph whose value
runs.answers_offered does not give (with slot texts the task holds), or
add the case judged with the forms and without the records, which must
find the piece.

#### K58 (not blocking under rule 2; `make test` fails until it is fixed): the unit test of the reader's records fails on `144a658`

tests/unit/test_harness.py:647-674 (`_store_value`,
test_a_wrong_value_that_the_store_states_is_no_canary), a file the diff
does not touch. It picks the store paragraph as gate.py does (on the
test's kit the same item, tfl.percent.format with {"decimals": 0,
"rule": "one_decimal_zero_blank"}) and asserts at line 671 that
kit_canaries without the reader's records finds the line ("the case
exists"). kit_canaries now adds the answer forms, which drop the store
piece, so the assertion fails (step 15: "assert []"). It passes on
`4a0b4e7` and on `144a658` with the forms emptied. `make test` runs it
(Makefile:34-35, `pytest -m "not evidence"`; the test has no mark), so
`make test` fails on `144a658` and on `1080b4d`, and so does every gate
that runs `make test`. The gate's twin was patched (gate.py:575-578,
K57); this test was not, and the track session's light runs (light72 to
light88) ran test_canary_forms.py, test_canary_lines.py and
test_gates.py, not test_harness.py. Not a leak main finds and
`144a658` misses, nor a hit on a correct answer, so not blocking under
rule 2; but no backlog item either: fix it before the gates, with K57's
fix (a paragraph whose value runs.answers_offered does not give, in the
test and the gate alike), or judge the test's "case exists" without the
answer forms as gate.py:577 does; then run test_harness.py whole.

### Verdict (pass 10)

Q is built as the base session chose it: `compared` drops a candidate by
a form other than itself only when its core is one string, every piece
raw_only names is compared raw only and never undone, and the drops are
a subset of `4a0b4e7`'s for any allow list (0 of 27,735 non-empty forms
outside the rule, 0 drops beyond `4a0b4e7`'s in 6,000 random lines and
in the sweep but where an answer form holds the piece). K48, K49 and K50
are closed in the code: on a sweep of 207,760 cases a tree (values of 1
to 81 characters, escapes, numbers, literals, objects and lists; JSON,
the decoded JSON string, Markdown, YAML flow and block, a table row, R,
a decisions line as gold writes it; seven task forms) every offset main
finds and `144a658` misses is a named miss or a piece an answer form
holds. The answer forms drop only substrings of a form, text a correct
answer writes, and on the gate kit only pieces of the store. No correct
answer tried gives a hit: 12,711 writings on the gate kit (the schema's
own order, which the plant leaves out, included) and 11,040 against the
forms of every key of the catalog, with and without the reader's
records, where main gives hundreds. The plants are real (R5), the gate
part has real cases for K48 and K49, and `_answers` passes. Rule 2 finds
one more miss against main, K54 (a short quoted value after a stray
quote in a line that is no JSON), of a shape no protected source holds,
not blocking as K50 was. K54 to K57 are not blocking and go to
standard/BACKLOG.yaml under i40. K58 is outside rule 2's two kinds and
so not blocking, but test_harness.py's
test_a_wrong_value_that_the_store_states_is_no_canary fails on
`144a658`, so `make test` on `144a658` and `1080b4d` fails until it is
fixed (with K57's fix, or as gate.py:577 judges the case). `make test`
and the clean-clone gates of `1080b4d` had not ended at 14:51
UTC.

signed

## Pass 11

Reviewer: a fresh-context agent (Claude, model Opus 5.5) that wrote
none of the work under review and saw none of its sessions (rule R7).
Date: 2026-12-12, from about 14:58 to 15:08 UTC.

Commit reviewed, on `track/read` at `6b6d911`
(6b6d911a50e569e11e2ad774a80d307d07d6a124) against `1080b4d`
(1080b4df2f3bb1208c633ac45ffefe84d7e2f207, the merge of `144a658` and
main `b3e7a87`). `git diff 1080b4d..6b6d911`: 3 files, 717 insertions,
4 deletions: tests/unit/test_harness.py (8, 2), standard/BACKLOG.yaml
(16, 2) and this file (693, 0: pass 10, not under review). Every file
was read at its commit (`git show`, `git diff`; Windows git in the
worktree, read only), never from the worktree, but this file, which
equalled `6b6d911`'s before this section. Tests ran on trees of `git
archive` (into `<scratch>/rev11/`) untarred under /tmp/rev11 in WSL.
The brief's questions: (1) the test change against K58, and rule R5;
(2) the four new records against pass 10, K57's weakening stated; (3)
the K53 move, `backlog.problems`; (4) nothing else in the diff. Rule 2
of the base session: only a leak main finds and this misses, or a
correct answer that hits, blocks; everything else is an open record
under i40.

### Files read, SHA-256

At `6b6d911` (`git show 6b6d911:<path> | sha256sum`; the archive's
files give the same for the first six, each ASCII with LF line ends and
a final LF):

    d78f800f548db583f489609e9ae88965aa70b3efa5fbbe311d797ef5f68bf3f5  tests/unit/test_harness.py
    4c828606aebd30fa6ea6a0c1868074bcd25b03755ba47a77207a72026cae3af8  standard/BACKLOG.yaml
    dec7e812182dddcca6413c7cb02e0fdd972612adbb6702e6fa3e8938f35e23b3  docs/reports/read-3a.review.md
    47dde2a6d18e524a146da94a0c7c2b739adf3561657072db90601900176c7e8c  src/specfirst/harness/gate.py
    13a0a1a655f911346f2bda1741d2abe9b7b49bffcc2f7b4cdce8adaa38c96d53  src/specfirst/harness/runs.py
    64d1860e8dd6bf5b8463d79df556ff4fd632529f6d919f401e3a9c0b5fafb187  src/specfirst/harness/canary.py
    d828a14057a2a8d5b311de723362c4f134d7e0bf0eff10c47ba826c7188c8865  src/specfirst/harness/gate3a.py
    0b798752d6eee07751674064a57c9a26ca2a1a95834594213eda139791eee132  src/specfirst/harness/task.py
    f9b3364773da3c179f5694aeaea6777f22b65698cb42feabd71db833dbd47c44  tests/unit/test_canary_forms.py
    38fd1d48bc0340e2f5485c361402ab18a5fa4e9cd06bdf353ca9a0b8a56b74ac  CHANGELOG.md
    2ace633d47a483ca24a0803d8556a408110f3e277b7ece9f137cf47bfc935d6a  docs/decisions/ADR-038.md
    faefb08477ea004823301e17fe119756c09b89a011548758eb3985e47b80e078  src/specfirst/compile/backlog.py
    2c4b6fd3e41ab505c0628280c983f7d3c9a00285e3401df768a67d0f44f83eac  tests/conftest.py
    18683caf7af147c422510d30df3492df9499a37e4399de0533c9738b2f1cbd6b  Makefile

At `1080b4d`: tests/unit/test_harness.py
`3ed7b77a47a49acc18875d2229a83a726ccbc42da571bf0d01298a98a35d0ee8`,
standard/BACKLOG.yaml
`5bcc284b3234a218a1746c5812209e3c4ee0d063625510b1eb97690ab95af095`
(pass 10's hash at `144a658`). gate.py, runs.py, canary.py and
test_canary_forms.py give pass 10's hashes at `144a658`: the code the
test runs is the code pass 10 reviewed.

### Commands and output

No model was called, no key used, nothing spent; no gate, no `make
test`, no clean-clone script. The one heavy thing was the changed test
alone, once on each tree (step 3; each built the module's kit, about 30
s, not three minutes). Under WSL the worktree's scripts/env.sh was
sourced for its Python only; PYTHONPATH put the tree's src first and
each run printed `specfirst.__file__`
(/tmp/rev11/<tree>/src/specfirst/__init__.py); SPECFIRST_CACHE
/tmp/rev11-cache (it stayed empty), TMPDIR /tmp/rev11-tmp. The three
/tmp folders were removed at the end. Scripts and logs:
`<scratch>/rev11/` (setup.sh, r5.sh, p11_backlog.py, p11_backlog.sh and
their logs).

1. Git, condensed:

        git log --oneline -3 track/read                    -> 6b6d911, 1080b4d, 144a658
        git diff --numstat 1080b4d..6b6d911                -> 693 0 this file; 16 2 BACKLOG.yaml; 8 2 test_harness.py
        git diff -U0 1080b4d..6b6d911 -- <this file>        -> one hunk, @@ -5628,0 +5629,693 @@ (appended)
        git show 1080b4d:<this file> | sha256sum           -> 219b20b6... (pass 10's "before this section"),
          and the first 5628 lines of 6b6d911's            -> the same
        git diff --stat 1080b4d..6b6d911 -- . ':!<the three>' -> nothing
        git grep 'kit_canaries\|answer_forms' 6b6d911      -> answer_forms is called in runs.kit_canaries only
                                                              (runs.py:289, as canary.answer_forms), patched in
                                                              gate.py:577, gate3a.py:1054, test_harness.py:674

2. `setup.sh`: both archives untarred; the hashes above, 0 lines with a
   byte outside ASCII, 0 with CR, last byte 0a; `diff -rq` of the two
   trees: the three files only.

3. `r5.sh` (rule R5): `python -m pytest -q -p no:cacheprovider
   tests/unit/test_harness.py::test_a_wrong_value_that_the_store_states_is_no_canary`

        1080b4d  tests/unit/test_harness.py:671: assert plain.find(line), "the case exists: without
                   the reader's records it is a hit"
                 E   assert []
                 E    +  where [] = find('{"class": "document_rule", "id": "tfl.percent.format",
                   "statement": "The number of decimals ...", "status": "stated", "unit":
                   "tfl-ae-summary", "value": {"decim...
                 1 failed in 28.70s
        6b6d911  1 passed in 31.15s
        the kept store 5befb115ab386913 before and after, both trees; cache entries 0

4. `p11_backlog.sh` on `6b6d911` (1080b4d's file beside it,
   yaml.safe_load):

        records 137 -> 141; removed []; changed []
        added: i40.canary-stray-quote, i40.canary-answer-order, i40.canary-words, i40.canary-planted-store
        i40 before: escapes, forms, short-cost, depth
        i40 after:  escapes, forms, depth, short-cost, stray-quote, answer-order, words, planted-store
        i40.canary-short-cost identical: True; i40.canary-depth identical: True
        each new record: issue 40, status open, adr ADR-038, reason ASCII, 702 to 938 characters
        backlog.problems(root): []
        test_versions.py -k backlog: 1 passed, 16 deselected
        ruff check tests/unit/test_harness.py: All checks passed!
        python -m specfirst.asciicheck: RuntimeError: git ls-files failed ... not a git repository
          (an archive has no git; the ASCII check is step 2's)

5. On `6b6d911`: tests/unit/test_versions.py whole "17 passed in
   2.61s"; `ruff check src tests` "All checks passed!". With step 3, 18
   tests, the count the brief gives for the track session's light108
   (light108.sh runs them on the worktree; its output is not in
   `<scratch>`, so that "18 passed" is the brief's word, matched here on
   the tree).

6. Spot checks of what the records restate, at `6b6d911`:
   task.py:603-611 shows the line as id, unit, value, status, source,
   statement, citations; gate3a.py:1025-1033 writes `{**rest, "value":
   value}`, `{"value": value, **rest}` and the first sorted, `rest` being
   id, unit, status, source, statement, citations (K55).
   canary.py:51-55, CHANGELOG.md:81-83, ADR-038.md:585-587 and
   i40.canary-forms (BACKLOG.yaml:470) say the sweep's object values were
   tested with tasks "in Markdown, YAML or JSON"; test_canary_forms.py:843
   parametrizes the object test with "Markdown" and "JSON" (K56).
   canary.pieces (155-163) cuts only a line longer than LONG (120), so
   pass 10's shape scan (`<scratch>/rev10/p10_shape.py`), which read the
   lines longer than LONG, covers every line that has a piece boundary
   (K54's "none ... has the shape").

7. The track session's heavy jobs (`<scratch>`, read at 15:04 and 15:07 UTC):
   none had ended. mt115.log "== start 2026-12-12T14:58:32Z pid ... at
   6b6d911", mt115.out "waiting up to 360 min" (all four heavy slots held
   by jobs of other checkouts). cc110 (read-3a), cc111 (read-2a), cc112
   (read-2c): "lessons: 192 rows, numbered 1 to 192, and none of the new
   ones is on origin/main", `release check` exit 0, then the clean clone
   waiting for a heavy slot. cc113.log and cc114.log did not exist.

8. A note on pass 10 (not under review): its step 2 says the merge
   changes, of its ten files, gate3a.py only; `git diff --stat
   144a658..1080b4d` changes CHANGELOG.md (10 insertions: main's
   held-out kits entry and ADR-041's line) and docs/lessons.md (12, 2:
   main's rows 183 to 190, read-3a's 183 and 184 renumbered 191 and 192)
   too. Neither touches the canary text, and no file of `6b6d911`
   outside docs/reports/ cites a lesson from 183 to 192 by number (`git
   grep`).

### K58 and rule R5

(a) What the change does. test_harness.py:674-677: the check "the case
exists" builds `plain` under `mock.patch.object(canary, "answer_forms",
lambda *answers: [])`, the same call, character for character, as
gate.py:577 (runs.kit_canaries calls `canary.answer_forms(*...)` with
positional arguments only, so the lambda takes them; the patch is undone
when the `with` ends). The assertion's message now names both removals.
`own` (678-680) is built after the `with`, so with the answer forms and
with the reader's records, and still asserts no canary; the copied-quote
assertion (681-685) is unchanged; `_store_value` is unchanged; the only
other line is `from unittest import mock` (16). Ruff passes. Nothing
else in the file changed (`git diff`).

(b) Rule R5. On `1080b4d` the test fails at the check "the case exists"
(the store piece of tfl.percent.format, value {"decimals": 0, "rule":
"one_decimal_zero_blank"}, dropped by the answer forms); on `6b6d911`
it passes (step 3). So K58 is fixed as pass 10 proposed (its second
option, "judge the test's case exists without the answer forms as
gate.py:577 does"), and `make test` no longer fails on this test. That
the rest of test_harness.py passes is pass 10's step 15 (on `144a658`,
"1 failed, 55 passed", this test the one failure), not run here.

(c) What it does not do. Under the patch the "case exists" check holds
that the store piece is a canary when neither the records nor the forms
allow it; `own` cannot fail on a regression of own_records, since the
forms alone drop the piece (K57). The test's comment says why the forms
are removed, not that this leaves `own` without force; the record
i40.canary-planted-store says it and names the test in its target (see
below), so K58's fix is not taken as closing K57.

### The backlog records

- i40.canary-stray-quote (K54; BACKLOG.yaml:480-482): the shape (a line
  that is no JSON, a short quoted value after an unpaired quote, an inch
  mark in Markdown, a double quote in a single-quoted YAML note), the
  cuts (inside it, at its opening quote, at the blank before it), that
  `4a0b4e7` misses it too, that no source of the gate kit's 132 (the
  store included) nor the committed kits has the shape, and the fix
  (mark in in_short a piece that ends at an unescaped quote closing a
  quoted text of at most PIECE characters with no colon after, plants of
  both lines) are pass 10's. Its numbers are worded as main's hit count
  (K59).
- i40.canary-answer-order (K55; 483-485): the three orders, the first
  called the schema's but writing the value last; the schema, its
  examples and the task's line putting it third (step 6); 0 of 669 on
  the gate kit, main 189 (pass 10 step 10, default separators); none
  against all 63 keys (pass 10 step 11); no test. Pass 10 offered "add the
  task's order ... or say the value last"; the record asks for both,
  which is no new claim.
- i40.canary-words (K56; 486-488): the five items of pass 10's K56, as
  pass 10 gives them. Its target and its object-values item leave out
  places that carry the same words (K60).
- i40.canary-planted-store (K57; 489-491): the case, its value (a
  catalog example), "the check that the case exists judges it without
  both, in the gate and in the test (K58)", "no canary with the reader's
  records then holds for any own_records: a regression in which the
  reader's records allowed nothing would pass", 31 of the store's 99
  values not offered (pass 10 step 13), target gate.py (canary_check)
  and tests/unit/test_harness.py. K57's weakening is stated for both.
  The fix drops two things of pass 10's: the condition "(with slot texts
  the task holds)" and the alternative "add the case judged with the
  forms and without the records, which must find the piece" (K61).
- The K53 move: i40.canary-short-cost and i40.canary-depth parse
  identical at both commits (step 4); the comment "a text too deep to
  decode (... K28 ...)" now stands above i40.canary-depth, whose
  comment it is, and i40.canary-short-cost has a comment of its own
  ("the cost of a long string with escapes (review of read-3a, ninth
  pass, K53; ...)"). A move only. `backlog.problems(root)` gives [] on
  `6b6d911`, and the backlog test passes (step 4).
- Question 4: the diff touches the three files only (step 1); the two
  in review change as said, the third is pass 10 appended.

### New findings

#### K59 (not blocking): i40.canary-stray-quote words main's misses as its hits

standard/BACKLOG.yaml:482: "main finds the leak at 7 of 80 offsets of
a Markdown line and 5 of 80 of a YAML flow line". Pass 10's step 8: main
finds the leak at 20 of 80 offsets of O1 with a task that gives the
value bare (12 with a quoted one) and at 15 of 80 of O5; 7 and 5 are the
offsets where main finds it and `144a658` does not; and O1's 7 are with
the bare task (md), 0 with the quoted one (mdq), while O5's 5 hold for
both. Read alone, the record understates main and
does not say the miss depends on the task's form. Not a leak or a hit
(rule 2): words. Fix, in the record: "main finds the leak where the
code does not at 7 of 80 offsets of a Markdown line (a task that gives
the value bare; none with a quoted one) and at 5 of 80 of a YAML flow
line".

#### K60 (not blocking): i40.canary-words leaves out places that carry its words

standard/BACKLOG.yaml:486-488. Its reason says "canary.py and
CHANGELOG.md say the object values were tested against tasks in
Markdown, YAML or JSON"; its target lists CHANGELOG.md, ADR-038.md and
test_canary_forms.py, not canary.py; and the same words stand in
ADR-038.md:585-587 and in i40.canary-forms (BACKLOG.yaml:470), which the
item does not name (pass 10's K56 named canary.py and the CHANGELOG
only). A fix made from the record could leave canary.py and
i40.canary-forms saying "YAML". Words, not blocking. Fix, in the
record: add canary.py and standard/BACKLOG.yaml (i40.canary-forms) to
the target, and ADR-038 and i40.canary-forms to that item.

#### K61 (not blocking): i40.canary-planted-store's fix drops pass 10's condition

standard/BACKLOG.yaml:491: "choosing a paragraph whose value
runs.answers_offered does not give, in the gate and the test alike,
would close it". Pass 10 (K57) asked for such a paragraph "with slot
texts the task holds" (the case also needs a key of the task and a
value other than gold's, as gate.py:561-564 and `_store_value` choose),
or for a case judged with the forms and without the records that must
find the piece. Whether one of the 31 values not offered meets those
conditions on the gate's kit and the test's kit was checked neither by
pass 10 nor here (it needs a kit beyond this pass's one test). Not a
leak or a hit. Fix, in the record: keep the conditions, and say that
such a paragraph must first be found on both kits, or else the case is
built for it (a store paragraph with a value not offered whose slot
texts are planted in the task).

### Verdict (pass 11)

The test change does what K58 asked and nothing else: the check "the
case exists" is judged without the answer forms by the same patch as
gate.py:577; `own` is still judged with the forms and the records; the
copied-quote assertion is unchanged. The test fails on `1080b4d` and
passes on `6b6d911` (rule R5), so `make test` no longer fails on it; the
rest of test_harness.py is pass 10's evidence, not run here. The four
records say what pass 10 found, with its cases, numbers and fixes, and
K57's weakening, in the gate and in the test, is stated, so K58's fix
does not read as closing K57. The K53 move is a move only;
`backlog.problems` gives none; the diff touches nothing else. K59 to
K61 are words of the new records, not blocking under rule 2; each is an
edit of the record it names. `make test` (mt115) and the clean-clone
gates of `6b6d911` (cc110 read-3a, cc111 read-2a, cc112 read-2c) were
waiting for a heavy slot at 15:07 UTC, and cc113 (read-2b) and cc114
(read-1d) had no log: none had ended.

signed

### Addendum: the reword of K59 to K61 (2ffd775)

Read at 15:09 to 15:15 UTC, same reviewer. Commit `2ffd775`
(2ffd7752c2755613d1c20c25a755a455e065f95c) on `track/read`, parent
`6b6d911`. Every file was read at its commit (`git show`, `git diff`,
Windows git, read only); the backlog was checked on a tree of `git
archive 2ffd775` under /tmp/rev11b in WSL (light: no kit, no model, no
spend; the folders removed at the end; `<scratch>/rev11/p11b.sh`,
`p11b_backlog.py`, `p11b.log`).

Commands and output:

    git diff --numstat 6b6d911..2ffd775               -> 287 0 docs/reports/read-3a.review.md; 4 4 standard/BACKLOG.yaml
    git diff -U0 6b6d911..2ffd775 -- <this file>        -> one hunk, @@ -6321,0 +6322,287 @@ (appended)
    git show <c>:<this file> | head -n 6321 | sha256sum -> dec7e812... for 6b6d911 and for 2ffd775
    git show 2ffd775:<this file> | tail -n 287          -> a8d4922d..., the hash of the section as I wrote it
                                                           (<scratch>/rev11/pass11.md)
    git diff -U0 6b6d911..2ffd775 -- standard/BACKLOG.yaml -> lines 482, 486, 488, 491 only
    sha256 at 2ffd775: standard/BACKLOG.yaml 80ba12f9dd5f5e70190e40359718c0b21d60ac56cd7dbda70fa20323355bcb4d
                       docs/reports/read-3a.review.md 9e9244e192682e0b5cb50cf01712443c7be3fea8db899b9e81a10727069a9865
    p11b.sh (yaml.safe_load, 6b6d911's file beside it):
      records 141 -> 141; same ids in the same order: True
      changed: i40.canary-planted-store (reason, 761 -> 1106 characters), i40.canary-stray-quote
        (reason, 755 -> 922), i40.canary-words (reason and target, 938 -> 986); each reason ASCII
      backlog.problems(root): []
      standard/BACKLOG.yaml: 0 bytes outside ASCII, 0 CR, last byte 0x0a
      tests/unit/test_versions.py: 17 passed in 3.00s

The records against K59 to K61:

- i40.canary-stray-quote (line 482), K59: "main finds the leak where the
  code does not at 7 of 80 offsets of a Markdown line (of main's 20,
  with a task that gives the value bare; none with a task that quotes
  it) and at 5 of 80 of a YAML flow line (of main's 15, with either
  task)", citing "eleventh pass, K59". As asked; every number is pass
  10's step 8 (O1 md 13 / 20 / 13 and 7 lost, mdq 0 lost; O5 main 15
  and 5 lost with md and mdq). No new claim; the rest of the reason is
  unchanged.
- i40.canary-words (lines 486, 488), K60: the target adds
  `specfirst.harness.canary` and `standard/BACKLOG.yaml
  (i40.canary-forms)`; the item reads "canary.py, CHANGELOG.md, ADR-038
  and i40.canary-forms say the object values were tested against tasks
  in Markdown, YAML or JSON, and the unit test uses Markdown and JSON
  (eleventh pass, K60)". As asked; the places named are the ones step 6
  of this pass found. The rest unchanged.
- i40.canary-planted-store (line 491), K61: "The case needs a store
  paragraph for a key the task asks, with a value other than gold's
  that runs.answers_offered does not give and slot texts the task holds;
  whether the gate's kit and the test's kit have one is not yet checked
  (eleventh pass, K61). Such a paragraph found on both kits, or else a
  case built for it (a store paragraph with a value the catalog does not
  offer, its slot texts planted in the task), in the gate and the test
  alike, would close it". As asked, and it claims no more than K61 did.
  The code's choice has one more condition, a value of more than one
  key (`len(value) > 1`, gate.py:563, test_harness.py:658-659). Neither the
  record nor K61 names it. A value of the rule alone is always offered
  (answers_offered gives `{"rule": id}` for every alternative), so a
  value that is not offered is never excluded by it; no finding.

Everything else in both files is unchanged: the review file is
`6b6d911`'s with this pass's section appended byte for byte, and the
backlog's other 138 records parse identical in the same order.
`backlog.problems(root)` stays [].

The track session's evidence: light119.sh (on the worktree: backlog
problems, asciicheck, test_versions.py) has no output in `<scratch>`, so
its "[], ASCII clean, 17 passed" is the coordinator's word, matched
here on the tree (no asciicheck on an archive; the byte check above).
Heavy jobs, read at 15:12 UTC: the jobs on `6b6d911` were stopped while
waiting (mt115.log "Terminated", "make test exit 143 end
2026-12-12T15:08:20Z"; cc110 ended at 15:08:18Z without a clone
gate.log). On `2ffd775`, mt125 ("== start 2026-12-12T15:11:05Z ... at
2ffd775") and cc120 (read-3a), cc121 (read-2a) and cc122 (read-2c) had
passed lessons and `release check` (exit 0) and were waiting for a heavy
slot; cc123 and cc124 had no log. None had ended.

No new finding. K59 to K61 are closed by the reword.

signed
