# Review of site-1 (issue #48, ADR-040)

Reviewer: a fresh-context session (rule R7). Correctness only, no style.

Commit reviewed: 53ad271 (branch track/site), on top of main c523570.

## Pass 1: code, tests, workflow, ADR

The report docs/reports/site-1.md is not written yet; it is read in pass 2.
The coordinator has announced two changes for pass 2 (the stale rule as a
Python function with a byte check of the script, node only in pages.yml; the
stub named `specfirst.score.rounds.content_problems`). This pass reviews
53ad271 as it stands.

Read: issue #48, ADR-040, CLAUDE.md, ADR-031 decision 3, ADR-029 decision 3
on origin/track/catalog4, the diff c523570..53ad271 (progress.py,
roundfiles.py, progressgate.py, viewer/progress.html, pages.yml, gates.py,
cli.py, test_progress.py, the fixtures, README.md), and
`specfirst.harness.units.pairing`.

## Commands and output

All under WSL in /mnt/d/trial_work/specfirst-site after `. scripts/env.sh`;
output written under /tmp/rv only. My probes are in
<scratch>/review/probe.py.

```text
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
33 passed in 17.12s
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1351 files checked, 0 with non-ASCII bytes
$ python -m specfirst.progressgate workflow
.github/workflows/pages.yml: 0 problems
  planted: an action pinned by tag: found
  planted: a deploy job without the variable: found
  planted: contents: write: found
  planted: a build job with a condition: found
  planted: an API step that stops the build: found
  planted: no push scan of the page: found
$ specfirst progress --out /tmp/rv/site --api tests/unit/progress_fixtures/api \
    --built-at 2026-12-08T06:00:00Z
progress: 9 rows (9 not scored); commit 53ad2719ebaf; API available; wrote ...
  branches read: 11 (unmerged: track/catalog4, track/real, track/repo,
  track/score); no branch problem; "/tmp" in progress.json: False
```

The action pins, checked against their tags with `gh api
repos/actions/<name>/git/ref/tags/<tag>` (read-only):

```text
upload-pages-artifact tags/v5.0.0: fc324d3547104276b827a68afc52ff2a11cc49c9 commit
deploy-pages tags/v5.0.1: 368f82528645a54fb793d4d04e342629a3f51346 commit
checkout tags/v6.1.0: d23441a48e516b6c34aea4fa41551a30e30af803 commit
```

(checkout is the same pin as ci.yml lines 20 and 44.)

Probes (`python <scratch>/review/probe.py`), each on a repository of HEAD's
committed files made by `progressgate.repository_with_round`, with commits
added there:

```text
A problem: [{'name': 'track/old', 'commit': 'a9312a4...', 'merged': False,
  'problem': "standard/versions.yaml: [Errno 2] No such file or directory:
  '/tmp/specfirst-progress-rilou8ve/branch-33a408fac4fe/standard/versions.yaml'"}]
A same progress.json twice: False
B names before/after an uncommitted .mailmap: ['planted'] ['planted']
C state: scored on test train: 97.9% {'against': 1, 'points': '+0.7'}
  test: 95.8% gap: {'points': '2.1', 'not_comparable': []} current: True
D state: scored on test train: 99.3% False gap: {'points': None,
  'not_comparable': ['unit: 0000...0000 against 4a79d451...']} current: False
E rounds counted: 5 rows with tfl-nowhere: []
```

- A: an unmerged branch `track/old` whose tree has no
  standard/versions.yaml (built twice, same commit, same refs, no API).
- B: an uncommitted `.mailmap` in the working tree does not change the
  contributors (`%an` is not mapped): not a finding.
- C: rounds 1 (train), 2 (dev), 3 (test) of tfl-ae-summary on the current
  unit, core and machine hashes: state, change, gap and "current" as
  ADR-040 says (1410/1440 - 1380/1440 = 2.08 points, shown 2.1).
- D: a newer dev round 4 on an older unit hash: "older code", not
  comparable, state stays "scored on test" (the test round is current).
- E: a committed round of a unit that has no row.

## What holds

- Acceptance 1: the build reads `git archive` of one commit, git log and the
  local refs `refs/remotes/origin/track/*` only; the template comes from
  `git show <commit>:viewer/progress.html`. The test
  `test_a_file_that_is_not_committed_is_not_read` plants a loose round file
  with a kit ID in the real repository of the build: the real case. Same
  bytes across hash seed, time zone, locale and folder, and other API
  answers give another progress.json: both checked by the gate and by a
  unit test, and real (but see finding 1).
- Acceptance 2: every row, state and the build time stand in the HTML; the
  plant moves the rows into a script and is found. ASCII by
  `encode("ascii", "xmlcharrefreplace")` and `ensure_ascii`.
- Acceptance 3: the plant is a committed round file in a repository the
  build reads, so it is the real case (lesson 9); the build exits 1 and
  writes nothing. The kit ID sits in a string the page never shows, so it is
  the content check and not the later leak guard that stops it.
- Acceptance 4: the label turns stale strictly after 26 hours; 25 and 27
  hours are run, and a never-stale script is found. (The use of node is
  being replaced in pass 2; not reviewed further.)
- Workflow: build always runs and has no condition; deploy only with
  `vars.PAGES_ENABLED == 'true'` on refs/heads/main, environment
  github-pages; permissions as #48 states, build narrowed to
  `contents: read`; one concurrency group, not cancelled; every action
  pinned by a full SHA that is the tag's; `fetch-depth: 0` fetches
  `refs/remotes/origin/*`. The API step runs under GitHub's default
  `bash -e`, so a failed `gh api` call (also on a later page of
  `--paginate`) ends the step before the `mv`, the folder `api` does not
  exist, and `read_api` reports "the API answer pulls.jsonl is missing";
  `continue-on-error` keeps the job going. The list endpoints of pulls and
  issues answer a token without `pull-requests` or `issues` permission for a
  public repository; on a private one the step would fail and the page says
  so.
- Determinism otherwise: sets are sorted before output, git runs with
  LC_ALL=C and TZ=UTC, times are UTC seconds, `json.dumps(sort_keys=True)`.
- Rows: states, scores (exact fractions, half away from zero), "older
  code", "current", Confirmed (matches the format of ADR-029 decision 3 on
  track/catalog4: `defaults_schema: house-defaults.v1` in house.yaml,
  `provisional` on a default or a case), Open, Contributors, Branches: as
  ADR-040 says (probes C and D).

## Findings

1. Blocking. progress.json is not a function of the commit, the branch tips
   and the API answers when an unmerged track branch has a standard that
   cannot be read: the problem text carries the path of the scratch folder.
   `read_tree` writes `f"standard/versions.yaml: {error}"` with the
   OSError's full path (src/specfirst/progress.py:149; also the message of
   any exception at :161-162, which for a missing file names the path), and
   `collect` puts it into `inputs.branches[].problem` (:455-456, :580).
   Failing case: probe A, an unmerged `track/old` without
   standard/versions.yaml: two builds of the same commit and refs write
   different progress.json, each naming
   `/tmp/specfirst-progress-<random>/branch-<id>/standard/versions.yaml`.
   This breaks rule R4 and ADR-040 decision 1 ("a function of those inputs
   ... write the same bytes"), and puts a machine path in the public JSON.
   The code itself expects such branches ("a branch may hold a standard
   this code cannot read"). No branch of origin triggers it today, which is
   why the gate's "same bytes" check passes. Fix: say the problem with the
   path relative to the export (or the exception's class and a fixed text),
   and add the case to the twice check or a unit test.

2. Non-blocking. The pairing of a train and a test round
   (src/specfirst/roundfiles.py:38, :193-202) is a second implementation of
   ADR-031 decision 3, which says (ADR-031 line 387) that the round record
   "pairs by `units.pairing`". It leaves out the arm, the stage and the
   condition that decision 3 also requires, and it treats a missing model as
   "not comparable" where `units.pairing` compares models by equality only
   (two rounds with adapter `api` and no model pair there, not here). The
   arm is fixed (R) and #47's example carries no stage or condition, so the
   omission may be right, but ADR-040 decision 2 ("the rule of ADR-031,
   decision 3") should say which parts are dropped and why, or the round
   reader should map a round's conditions onto `units.pairing`.

3. Non-blocking. Every file under docs/rounds/ is parsed as a round
   (src/specfirst/progress.py:345), so a `docs/rounds/README.md` or any
   other non-round file that #47's round session may commit stops the build
   with "a round file is docs/rounds/<unit>/round-<NNN>.json".
   `roundfiles.is_round_file` (src/specfirst/roundfiles.py:169) is defined
   and never used. ADR-040 decision 4 does not say that any other file under
   docs/rounds/ is refused; decide which it is, and say it.

4. Non-blocking. A committed round of a unit that has no row (not in the
   default or newest catalog, nor a house family, nor on a track branch) is
   counted in "N round records read" and shown nowhere (probe E: 5 counted,
   no row for `tfl-nowhere`; src/specfirst/progress.py:503, :597). Either
   refuse it (as `parse` refuses a unit that does not match its folder) or
   list it.

5. Non-blocking. No test reaches the state "scored on test" or a number in
   "Train - test": the only round in the tests is the issue's example, a dev
   round on hashes that are never current
   (tests/unit/test_progress.py:159-168). Probes C and D show the logic is
   right today; a test with a train and a test round on the current hashes,
   and one with a newer round on older code, would hold it (rule R5 for the
   columns of decision 2).

6. Non-blocking. ADR-040 decision 5 says the API step is "the only step
   that gets the read-only GITHUB_TOKEN". actions/checkout also receives it,
   as the default of its `token` input, to fetch (.github/workflows/pages.yml:45);
   `persist-credentials: false` removes it afterwards, so no later step,
   and not `specfirst progress`, can read it. The property that matters
   holds; the sentence (and the workflow check's "exactly one step gets the
   token", progressgate.py:102-105, which only sees explicit uses) should
   say "the only step of ours".

7. Non-blocking. `content_check` falls back to the stub on any ImportError
   (src/specfirst/roundfiles.py:88-91), so a round session's module that is
   on main but fails to import (a missing dependency, a typo) silently runs
   the stub. The page prints the name of the check, so it is visible, but
   the gate does not hold it. Catch only ModuleNotFoundError whose `name` is
   the module itself. (The module name changes in pass 2.)

## Not reviewed in this pass

The report docs/reports/site-1.md; the announced changes of pass 2 (the
stale rule without node, the stub's module name); the clean-clone gate run
(another session runs it).

Verdict: NOT SIGNED (pass 1)
