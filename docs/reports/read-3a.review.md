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
