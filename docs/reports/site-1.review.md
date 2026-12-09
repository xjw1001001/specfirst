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

## Pass 2

Delta reviewed: 53ad271..0938356 (track/site). Read: the diff of
roundfiles.py, progress.py, progressgate.py, pages.yml, gates.py,
test_progress.py, the fixtures and ADR-040; on origin/track/rounds 123d7de
standard/schemas/round.schema.json, standard/schemas/examples/round.examples.json,
src/specfirst/score/rounds.py (`content_problems`),
src/specfirst/score/roundcheck.py (`problems`, `committed_problems`) and
docs/rounds/README.md. The report docs/reports/site-1.md is not written
yet; this pass covers the code delta only.

### Commands and output

Under WSL after `. scripts/env.sh`, output under /tmp/rv2, /tmp/rv3 and
/tmp/rv4 only; probes in <scratch>/review/probe2.py, probe3.py, probe4.py.

```text
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
47 passed in 29.40s
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1354 files checked, 0 with non-ASCII bytes
$ python -m specfirst.progressgate workflow rounds page twice
== workflow
.github/workflows/pages.yml: 0 problems
  planted: ... (the six of pass 1): found
  planted: no stale rule by node: found
== rounds
  the content check: specfirst.roundfiles.kit_id_problems (until specfirst.score.rounds is on main)
  the dev example of round@0 committed, with a README beside it: exit 0;
    tfl-ae-summary train 77.5%, state scored on train or dev, records read 1
  planted: a sealed round with a kit ID as its freeze tag, committed: exit 1:
    progress: docs/rounds/tfl-ae-summary/round-001.json: the content check
    refuses it: conditions/freeze (value): a kit ID; files written: none
== page
  scripts off: 9 rows, 0 problems
  planted: rows written by a script: 9 problems (found)
  the script is the template's: 0 problems; planted: 1 found
  the label: 0 problems; planted: 1 found
  the rule at 0 h, 25 h, 26 h, 26 h 1 s, 27 h, 30 d: 0 problems; planted: 2 found
  pushcheck folder: 2 files, 0 findings
  planted: an e-mail address in the page: 1 findings
  kit IDs on the page: 0; planted: 1 found
== twice
  planted: a connection under the cut: refused (socket.gaierror: ...)
  first build: exit 0 ...; second build: exit 0 ...
  index.html and progress.json of the two builds: DIFFERENT
  planted: other API answers: progress.json differs
exit 1
```

The "DIFFERENT" above is not a fault of the build (finding P2-2): the
reflog shows a push from another session moving
refs/remotes/origin/track/real from bcc2e6e to 319dcae at 21:03:11 UTC,
while the check ran. Run again (probe3, the same three run_build calls):

```text
exits 0 0 0
== progress.json one vs two: 0 diff lines
== progress.json one vs three: 0 diff lines
== index.html one vs two: 0 diff lines
== index.html one vs three: 0 diff lines
```

Probes:

```text
P1 freshness_check passes on a template whose script never says stale: False
    the script is the template's: 0 problems; planted: 0 found
P1b freshness_check passes on a template whose script says Fresh when stale: True
    the script is the template's: 0 problems; planted: 1 found
    the label: 0 problems; planted: 1 found
    the rule at 0 h, 25 h, 26 h, 26 h 1 s, 27 h, 30 d: 0 problems; planted: 2 found
P2 [{'name': 'track/old', 'commit': '10eaa5d...', 'merged': False,
     'problem': 'standard/versions.yaml cannot be read (FileNotFoundError)'}] same bytes: True
P3 valid[0].instance of round.examples.json at 123d7de == dev-table-family.json: True
P3 round.schema.json (jsonschema, draft 2020-12), errors: dev 0, sealed 0, train 0
```

- P1 and P1b: a repository of HEAD's committed files with a changed
  viewer/progress.html committed, built, and `progressgate.freshness_check`
  run on its page and its template, as page_check does. P1 (`var stale =
  false;`) fails only because the plant `never_stale` then finds nothing to
  replace; P1b swaps the two words in the script's text and passes.
- P2: pass 1's probe A again: an unmerged branch without
  standard/versions.yaml, two builds: the same bytes, no folder named.

### Pass 1 findings

1. Fixed. `read_tree` keeps only the error's type in `problems`
   (progress.py:163-168, 181-182); the text goes to `details`, used only in
   the error of a build that stops. The twice check and
   `test_a_branch_whose_standard_cannot_be_read_gives_the_same_bytes`
   build such a branch twice (probe P2 agrees).
2. Fixed. `roundfiles.pairing` puts each round's conditions and scored
   line into the shape of a run record (`as_run`) and calls
   `units.pairing` itself, with arm, stage, condition, adapter and model
   from the line.
3. Fixed. A file directly in docs/rounds/ is skipped (`is_note`), as the
   round session's `committed_problems` reads `docs/rounds/*/*`; any other
   file must be a round file; ADR-040 decision 4 says so. The rounds check
   commits a README beside the record.
4. Fixed. A round of a unit without a row, or of another kind than its
   unit, stops the build (progress.py:512-521; test).
5. Fixed. `test_scored_on_test_with_a_change_and_train_minus_test`.
6. Fixed in ADR-040 decision 5 (checkout uses the token as its default
   input and keeps none; the check counts the one step that names it).
7. Fixed. Only a ModuleNotFoundError of `specfirst.score.rounds` or
   `specfirst.score` falls back (roundfiles.py:106-119); the kit-ID check
   always runs beside the round session's.

Also checked: the fixtures are the round session's valid examples
(P3); the scored line is arm R on `docs` with the most kits; Test takes
test or sealed; problems name the place and not the refused string (the
rounds check holds `sf4k7mzq` out of the output); the Python rule
`progress.freshness` is the script's arithmetic (strictly more than 26 h;
whole hours floored; 0 for a negative age); pages.yml runs
`progressgate stale` between the page and the push scan, and a failure
there fails the build job, so deploy (needs build) does not run.

### New findings

P2-1. Blocking. The gate's check of acceptance 4 does not fail on the real
defect, a changed script in the committed template. `script_problems`
compares the page's script with the template of the same commit
(progressgate.py:458-467), so a change of the template changes both sides;
`label_problems` and `rule_problems` hold the label and the Python
function, not the script. Its plant, `never_stale(page)`, edits the
rendered page, which the build never does: a simpler cousin of the
defect (rule R5). Failing case: probe P1b, viewer/progress.html with
`(stale ? "Fresh: " : "Stale: ")` committed: `freshness_check` passes,
and the page says "Fresh" 27 hours after its build. A change of the
`var stale` line itself is caught only by accident (P1: the plant finds
nothing to replace). ADR-040 "Not covered" says "a change of the script is
seen by the gate as a change of the template only"; the gate does not see
it at all. The published page is protected (pages.yml runs the script
under node before the upload, and deploy needs build), but the gate
counts a check that cannot fail on the defect it names. Fix within the
coordinator's rule (no node in the gate): pin the SHA-256 of the
template's script beside `progress.freshness` (for example
`progress.SCRIPT_SHA256`) and hold the page's script to it in
`script_problems`, so a changed script fails the gate until the pin and
the rule are changed together; make the plant a committed template whose
script differs (P1b is one); and correct the sentence in "Not covered".

P2-2. Non-blocking. The twice check builds the live checkout twice and
compares the bytes, but the build reads the remote-tracking refs, which
other sessions on this machine move by push (one moved during my run:
origin/track/real bcc2e6e to 319dcae at 21:03:11 UTC); the check then
says "DIFFERENT" and fails (progressgate.py:236-264). It is a false fail,
never a false pass, and the clean-clone gate is not exposed to it in the
same way. Compare `inputs.branches` of the two builds first and say "the
branch tips moved between the builds" (or build both from a snapshot of
the refs), so a failure of this check means the build.

P2-3. Non-blocking now, to settle before #47's module is on main. The
round session's `specfirst.score.rounds.content_problems(record)` at
123d7de calls `roundcheck.problems(repo_root(), record, strict=False)`,
which reads standard/versions.yaml, every catalog, the schema and the
default pair of the checkout's working tree (`labels`, `decision_ids`,
`unit_hashes.pair`), not the commit that `specfirst progress` exports.
Once it is imported (roundfiles.py:106-119), whether a build stops will
depend on uncommitted files and, with `--rev`, on another commit than the
one read; that contradicts ADR-040 decision 1 ("committed files only").
Ask the round session for a root argument and pass the export, or call
`roundcheck.problems(export, record, strict=False)`; until then ADR-040
"Not covered" should say it.

### Verdict on the code delta

One blocking finding (P2-1); pass 1's findings are all fixed.

Verdict on the code delta (pass 2): NOT SIGNED, pending P2-1 and the report

### Pass 2, second delta: 0938356..19c631b

Read: the diff of progress.py, progressgate.py, roundfiles.py,
test_progress.py and ADR-040 (decisions 6, 7 and "Not covered").

```text
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider
48 passed in 39.12s
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1354 files checked, 0 with non-ASCII bytes
$ python -m specfirst.progressgate workflow rounds page twice
== workflow
.github/workflows/pages.yml: 0 problems   (seven plants: found)
== rounds
  the dev example of round@0 committed, with a README beside it: exit 0;
    tfl-ae-summary train 77.5% ...
  planted: a sealed round with a kit ID as its freeze tag, committed: exit 1:
    ... conditions/freeze (value): a kit ID; files written: none
== page
  planted: a committed template whose script says Fresh when stale: build exit 0
  the script is the pinned one: 0 problems; planted: 1 found
  the label: 0 problems; planted: 1 found
  the rule at 0 h, 25 h, 26 h, 26 h 1 s, 27 h, 30 d: 0 problems; planted: 2 found
  pushcheck folder: 2 files, 0 findings
== twice
  index.html and progress.json of the two builds: the same bytes
  planted: other API answers: progress.json differs
  track/unreadable, a standard that cannot be read: problem 'standard/versions.yaml
    cannot be read (FileNotFoundError)'; two builds: the same bytes; a folder of
    the build named: no
exit 0
$ python (the script of viewer/progress.html at 19c631b, by git show)
scripts 1 committed template hash == pin: True
```

P2-1. Resolved. `progress.SCRIPT_SHA256` (progress.py:139) pins the
template's one script beside `progress.freshness`; `script_problems(page)`
(progressgate.py:486) holds the page's one script to the pin, so a changed
template fails the gate whatever the line changed. The plant is
`with_template_script_changed` (progressgate.py:501): the template with the
words swapped, committed in a repository of its own and built, which is
my case P1b and the real defect. `test_the_pages_script_is_the_pinned_one_...`
holds the template's script to the pin in main's ci, and
`test_a_committed_template_whose_script_changed_is_found` the plant. What
the gate still cannot hold, that the pinned script and `freshness` say the
same, is the node run of pages.yml before the upload; ADR-040 "Not
covered" now says exactly that.

P2-2. Resolved. `twice_check` (progressgate.py:247) compares the bytes
only when the three builds list the same `inputs.branches`, and builds
again otherwise, at most ATTEMPTS (3) times, then fails without comparing;
a difference with the same tips still fails. A flaky pass is not possible:
nothing is compared across different tips.

P2-3. Resolved as far as this branch can. `content_check(root)`
(roundfiles.py:109) gives the round session's check the exported tree as
`root=` when its signature takes one, and `_rounds` passes the export
(progress.py:371); with 123d7de's `content_problems(record)` it reads the
checkout and the name says "(on the checkout)". ADR-040 "Not covered"
states what it reads until then and that in pages.yml the checkout is the
commit. The unit test covers both shapes.

New in this delta, non-blocking:

P2-4. `parse(path, data)` with no `check` calls `content_check()` without
a root (roundfiles.py, `parse`), and when the round session's function
takes `root` the name would say "(on the commit)" while that call reads
the checkout. The build never takes that path (`_rounds` passes the check
of `content_check(export)`, and the name it prints, progress.py:617, is
right for it); only other callers of `parse` would. Let the name depend on
whether a root was given, or make `check` required.

Verdict on the code delta 0938356..19c631b: P2-1 to P2-3 resolved, no
blocking finding open in the code. Not signed: the report
docs/reports/site-1.md is still to be read.

### Pass 2, third delta: 19c631b..49fc996

Three commits: 65a07f8 (this review's pass 2 committed), 8d028cc (merge of
origin/main 84981e7: repo-1 and phmpt-assess) and 49fc996 (P2-4).

```text
$ git merge-base 65a07f8 84981e7
c523570fd563cbf20185b845e52ed1f6ebc7668f
$ git show 65a07f8:docs/reports/site-1.review.md | diff -q - docs/reports/site-1.review.md
(no difference: the pass 2 section was committed unchanged)
$ git show --cc 8d028cc -- src/specfirst/cli.py src/specfirst/gates.py
cli.py: the parser `progress` and then `engines.add_parser(commands)`; in
  main(), `fetch.run(..., ci=...)` from main, then the dispatch of
  `progress`, then of `engines`
gates.py: GATES ends with "site-1" (its eight checks, its own ASCII check)
  and then "repo-1" (its twelve checks, its own ASCII check)
$ for f in cli.py gates.py: the changed lines of c523570..65a07f8 against
  84981e7..8d028cc, and of c523570..84981e7 against 65a07f8..8d028cc
src/specfirst/cli.py site-side equal: yes; main-side equal: yes
src/specfirst/gates.py site-side equal: yes; main-side equal: yes
```

Under WSL (light commands only):

```text
$ python -m pytest tests/unit/test_progress.py tests/unit/test_gates.py -q -p no:cacheprovider
75 passed in 41.16s
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1388 files checked, 0 with non-ASCII bytes
$ specfirst progress --help ; specfirst engines --help
usage: specfirst progress [-h] --out OUT [--rev REV] [--api API] ...
usage: specfirst engines [-h] {manifest,fetch,assets,pin} ...
$ python -m specfirst.release check
release: [Unreleased]: git added ADR-040, ADR-043 in the history up to HEAD;
  the changelog does not list them
release: FAILED
$ python <scratch>/review/probe6.py   (a stand-in specfirst.score.rounds whose
    content_problems(record, root=None) records its root; one collect)
the check was given root: ['head']
the page prints: specfirst.score.rounds.content_problems (on the checkout) and
  specfirst.roundfiles.kit_id_problems
```

The merge. Nothing of either side is lost in cli.py and gates.py: the
lines each side changed against the merge base are the lines the merge
changes against the other side, and both commands and both gates run
(test_gates passes, `specfirst progress --help` and `specfirst engines
--help` answer). No file of site-1's change was touched by main's side
besides these two.

P2-4. Resolved as proposed (roundfiles.py:128): "(on the commit)" only
when the function takes `root` and a root is given; the unit test holds
the name without a root.

New in this delta, non-blocking:

P2-5. The fix of P2-4 makes the name that the page prints wrong in the
other direction once the round session's function takes `root`.
`collect` takes the name from a second call without a root,
`check_name, _ = roundfiles.content_check()` (progress.py:617), while
`_rounds` ran the check given the export (progress.py:371). Failing case:
probe6 above: the check was given the exported tree, and progress.json
and the page say "(on the checkout)". Today the module is absent and the
name is that of the kit-ID check, so nothing shown is wrong yet. Let
`_rounds` return the name of the check it ran and print that one.

P2-6. `python -m specfirst.release check` (ADR-036, decision 3: "the
rules of every commit"; the gate repo-1 and release.yml run it) fails on
the branch: CHANGELOG.md's "Unreleased" does not list ADR-040, which this
work package adds. ADR-043 is missing too, but it came from main
(84981e7), so main fails the same way already. Add the line for ADR-040
under "Decision records" before or at the merge to main.

P2-7. The description of the gate check "page" in gates.py (site-1) still
says "the script is the template's"; since 19c631b it is the script
pinned by `progress.SCRIPT_SHA256`. Text only; the check is right.

Not reviewed: an uncommitted change of docs/lessons.md in the worktree;
it is not part of 49fc996.

Verdict on the delta 19c631b..49fc996: no blocking finding; P2-4
resolved; P2-5 to P2-7 non-blocking. Not signed: the report
docs/reports/site-1.md is still to be read.

### Pass 2, last part: 49fc996..5ce12ac and the report

Read: the diff 49fc996..1465315 (progress.py, gates.py, test_progress.py,
CHANGELOG.md, docs/lessons.md rows 116 to 118, this review's third-delta
notes), and 5ce12ac: docs/reports/site-1.md, docs/reports/site-1.gate.log
and the section "site" of docs/state/base.md. 1465315..5ce12ac changes no
file under src/, tests/, viewer/, .github/, docs/decisions/ or
CHANGELOG.md, so the gate of 1465315 is the gate of the code signed.

```text
$ git show 1465315:docs/reports/site-1.review.md | diff - docs/reports/site-1.review.md
(no difference: the third-delta notes were committed unchanged)
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider \
    -k names_the_check_it_ran -o "pythonpath=/tmp/rv7/old/src tests"
  (49fc996's src/ and its fixtures exported to /tmp/rv7/old)
E  AssertionError: ... 'specfirst.score.rounds.content_problems (on the checkout)
   and specfirst.roundfiles.kit_id_problems'.startswith(... '(on the commit) and')
1 failed, 48 deselected in 4.99s
$ python -m pytest tests/unit/test_progress.py -q -p no:cacheprovider -k names_the_check_it_ran
1 passed, 48 deselected in 5.69s
$ python -m specfirst.release check
release: [Unreleased]: git added ADR-043 in the history up to HEAD; the changelog
  does not list them
release: FAILED
$ python <scratch>/review/probe7.py
fixture dev-table-family.json is a valid instance unchanged: True
fixture sealed-table-family.json is a valid instance unchanged: True
fixture train-module.json is a valid instance unchanged: True
catalog4 catalog@4 open-default@4 problems []
  mod-treatment {'confirmed': 6, 'pending': 0, 'of': 6, ...}
  mod-populations {'confirmed': 4, 'pending': 2, 'of': 6, ...}
  ... (the nine rows of the report's section on catalog4, the same numbers)
  tfl-ae-summary {'confirmed': 6, 'pending': 1, 'of': 7, ...}
$ (cd /tmp && PYTHONPATH=/tmp/rv7/rounds/src SPECFIRST_ROOT=/tmp/rv7/rounds \
    python <scratch>/review/probe8.py)   (123d7de's src, standard, skills exported)
dev-table-family -> []
sealed-table-family -> []
train-module -> []
planted freeze tag sf4k7mzq -> []
planted note in kits -> ['schema: kits: breaks `additionalProperties`',
  'kits (key): refused, a string outside the closed lists',
  'kits/? (value): refused, a string outside the closed lists']
```

The delta 49fc996..1465315.

- P2-5. Resolved. `_rounds` returns the name of the check it ran on the
  export (progress.py, `_rounds` and `collect`); the second call without
  a root is gone. The new test fails on 49fc996's code with the name
  "(on the checkout)", as my probe6 of the third delta did, and passes on
  1465315: a real plant.
- P2-6. Resolved for this work package: CHANGELOG.md lists ADR-040 under
  "Decision records" and the page under "Added"; `release check` now
  names only ADR-043, which came from main.
- P2-7. Resolved: the gate's text says "the script is the pinned one".
- Lessons 116 to 118 say what the review found (the scratch folder in
  progress.json, the kit ID as a freeze tag, the plant that edited the
  built page) and the check that now catches each; they follow main's
  115.

The report docs/reports/site-1.md.

- R8: the gate is shown with its command line and an excerpt of its
  output. Every line of the excerpt (report lines 74 to 113) is a line of
  docs/reports/site-1.gate.log, with the same numbers: commit 1465315
  (clean), 2272 passed and 77 deselected, the seven workflow plants, the
  same bytes, the unreadable branch, the round files with the content
  check named, the page with each plant, ASCII 1388 files, eight PASS
  lines and "GATE site-1: PASS". The log itself shows the environment
  (three system-package notes, which the report states) and each check in
  full.
- The rows of pass 1 (findings 1 to 7) and of pass 2 (P2-1 to P2-7) are
  true of the code as I read and ran it in each delta. The numbers of
  finding 5's row (77.5% (+2.5), dev; 75.5% (first), sealed; 2.0) are
  the assertions of `test_scored_on_test_with_a_change_and_train_minus_test`.
  P2-5's "fails on 49fc996" I reproduced above.
- "The round session's check" and "Confirmed and pending on catalog4's
  house": I reproduced both outputs (probe7, probe8), the same lines. The
  report gives these two outputs without their exact command; R8 is better
  served with the commands written out (non-blocking).
- The fixtures are the three valid instances of round.examples.json at
  123d7de, unchanged, as the report and the fixtures' README say.
- The section "site" of docs/state/base.md agrees with the report and
  ADR-040, and leaves the merge, main's CI and the first run of pages.yml
  for "After the merge".

Non-blocking notes on the report (text only):

- "Limits", second item: "A change of the script shows in the gate as a
  change of the template only; its behaviour shows on the next run of
  pages.yml." Since P2-1 a change of the script fails the gate (its
  SHA-256 is not the pin) until the pin and `progress.freshness` change
  with it; what only pages.yml shows is whether the new script and the
  rule agree. ADR-040 "Not covered" already says it that way; the report
  should use the same words.
- "The commits after 1465315 change this report, the review, the state
  and nothing else": 5ce12ac also adds docs/reports/site-1.gate.log, and
  it does not change the review.

Not reviewed: the clean-clone run itself (I read its log, not the run);
the first run of pages.yml on GitHub, which the report and the state
leave for after the merge.

No blocking finding remains. Pass 1's blocking finding 1 and pass 2's
blocking P2-1 are fixed and each has a plant that is the real case; the
gate site-1 passed on a clean clone of 1465315, and 5ce12ac adds only the
report, the gate log and the state.

Commit signed: 5ce12acfaba282f4605c30901374c40b251b9076 (track/site; its code is that of 1465315dcea567e0b50cd45f737ef3bae31b1cde, gate site-1 PASS on a clean clone)

Verdict: SIGNED
