# site-1: a progress page built from git only (issue #48, report)

Track site, branch `track/site`. Decisions: docs/decisions/ADR-040.md.
Review: docs/reports/site-1.review.md. Gate log: docs/reports/site-1.gate.log.
The plan went to the coordinating session before the work began (work
package site-1, ADR-040). PLAN.md, `standard/schemas/`, every frozen
version, ci.yml and the kept dry run of read-2a are unchanged. No kit,
task or run changes. Spend: none.

## What was asked, and where it is

| Item of #48 | Where |
| --- | --- |
| 1. `specfirst progress --out DIR`: `index.html` (self-contained) and `progress.json` from committed files only | `src/specfirst/progress.py`, `viewer/progress.html`, `specfirst progress` in `src/specfirst/cli.py` |
| 2. One row per unit and table family: state, newest unit hash, newest train and test scores with their change and a mark for older code, train minus test for a pair the pairing rule allows, confirmed against pending, open questions, contributors, branches and PR state | `progress.collect`; the round records through `src/specfirst/roundfiles.py`, the one place their format lands |
| 3. Freshness: the head commit and its time in progress.json, the build time on the page, "stale" after 26 hours by one small script, readable with scripts off | `progress.render`, `progress.freshness`, the script of `viewer/progress.html` |
| 4. `.github/workflows/pages.yml` | the file; held by `python -m specfirst.progressgate workflow` |
| 5. Enabling Pages is the owner's act | the last section |
| The four acceptance points | the gate `site-1` (`src/specfirst/gates.py`), with the checks of `src/specfirst/progressgate.py` |

## The answers of the coordinating session, and what they changed

- Q1, the name of #47's content check: `specfirst.score.rounds.content_problems`
  (plural). `roundfiles.content_check` imports it when it is on the commit.
  Only a missing module falls back; a module that is there and breaks is an
  error. The kit-ID check of `specfirst.roundfiles` always runs beside it:
  see "The round session's check" below.
- Q2, the fifth state `not scored`: yes.
- Q3, confirmed and pending from the newest house version that marks
  provisional defaults, "-" until then: yes.
- Node is not approved for the gate (WSL has none). The page's script is a
  fixed part of the template, and the build writes nothing into it. Its
  SHA-256 is pinned beside `progress.freshness`, the rule in Python with the
  same constant. The gate holds the page's script to the pin, holds the
  label's values, and tests the rule at the hours around the limit. Node runs the real script in pages.yml only (step
  "The stale rule of the page, by node"). A failure there fails the build
  job of pages, not main's ci.
- The round records follow `specfirst/round@0` (origin/track/rounds
  123d7de). The fixtures are the three valid instances of its
  `round.examples.json`, unchanged
  (tests/unit/progress_fixtures/rounds/README.md). The issue's invented
  example is gone.

## The acceptance points

| Acceptance point of #48 | Check of the gate | Planted |
| --- | --- | --- |
| The page builds on a clean clone with no network but the one API step; the JSON is the same for the same commit and API answers | "same bytes, no network": two builds in two processes (hash seed, time zone, locale, folder) with the network cut, the same bytes; a repository with an unmerged track branch whose standard cannot be read, built twice, the same bytes and no folder of the build named | a connection opened under the same cut is refused; other API answers give another progress.json |
| It reads with scripts off; it passes the ASCII check | "page": every row and its state, and the time of the build, in the page without its script; "ASCII" | the rows written by a script |
| A planted round file with a kit ID stops the build | "round files": the dev example of round@0, committed with a README beside it, is read (77.5%); a sealed round whose freeze tag is the kit ID `sf4k7mzq`, committed, stops the build, names the place and not the ID, and writes nothing | that round |
| A late build shows "stale" after 26 hours | "page": the page's script is the pinned one (`progress.SCRIPT_SHA256`); the label holds the build time in ms and 26; the rule says Fresh at 0, 25 and 26 hours, Stale at 26 h 1 s, 27 h and 30 days. In pages.yml node runs the script at the same times | a committed template whose script says Fresh when stale, built; a limit of 2600 hours in the label; a rule an hour late; in pages.yml, a script that never says stale |

The push scan of the output (`specfirst pushcheck folder`) and the kit-ID
guard of the built page are in the check "page", each with its plant (an
e-mail address in the page, a kit ID in the page). pages.yml runs the same
push scan before the upload.

## The gate

On a clean clone of `1465315`, from the worktree. That commit holds the
merge of main `84981e7` (repo-1, phmpt-assess; conflicts in
`src/specfirst/cli.py` and `src/specfirst/gates.py`, both sides kept) and
the fixes of the review up to P2-7. The heavy lock is slot 2, by the
coordinating session's interim rule:

```
flock /run/lock/specfirst-heavy.2.lock taskset -c 8-11 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.2.lock scripts/clean_clone_gate.sh site-1 "" 1465315dcea567e0b50cd45f737ef3bae31b1cde
```

The script's own output ends `clean_clone_gate exit 0`. Its log is
docs/reports/site-1.gate.log; the summary and the planted lines:

```
gate site-1 at commit 1465315dcea567e0b50cd45f737ef3bae31b1cde (clean)
2272 passed, 77 deselected in 1389.86s (0:23:09)
.github/workflows/pages.yml: 0 problems
  planted: an action pinned by tag: found
  planted: a deploy job without the variable: found
  planted: contents: write: found
  planted: a build job with a condition: found
  planted: an API step that stops the build: found
  planted: no push scan of the page: found
  planted: no stale rule by node: found
  planted: a connection under the cut: refused (socket.gaierror: [Errno -3] Temporary failure in name resolution)
  index.html and progress.json of the two builds: the same bytes
  planted: other API answers: progress.json differs
  track/unreadable, a standard that cannot be read: problem 'standard/versions.yaml cannot be read (FileNotFoundError)'; two builds: the same bytes; a folder of the build named: no
  the content check: specfirst.roundfiles.kit_id_problems (until specfirst.score.rounds is on main)
  the dev example of round@0 committed, with a README beside it: exit 0; tfl-ae-summary train 77.5%, state scored on train or dev, records read 1
  planted: a sealed round with a kit ID as its freeze tag, committed: exit 1: progress: docs/rounds/tfl-ae-summary/round-001.json: the content check refuses it: conditions/freeze (value): a kit ID; files written: none
  scripts off: 9 rows, 0 problems
  planted: rows written by a script: 9 problems (found)
  planted: a committed template whose script says Fresh when stale: build exit 0
  the script is the pinned one: 0 problems; planted: 1 found
    planted: the page's script (SHA-256 c9c9f012f26c) is not the one whose rule progress.freshness holds (d5f329c9da5b)
  the label: 0 problems; planted: 1 found
    planted: data-stale-hours ['2600']: not 26
  the rule at 0 h, 25 h, 26 h, 26 h 1 s, 27 h, 30 d: 0 problems; planted: 2 found
    planted: 26 h 1 s after the build: Fresh, 26 h; not Stale, 26 h
    planted: 27 h after the build: Fresh, 27 h; not Stale, 27 h
  pushcheck folder: 2 files, 0 findings
  planted: an e-mail address in the page: 1 findings
  kit IDs on the page: 0; planted: 1 found
ASCII check: 1388 files checked, 0 with non-ASCII bytes
PASS  environment          4.5 s
PASS  lint                 1.7 s
PASS  unit tests        1397.0 s
PASS  workflow             0.1 s
PASS  same bytes, no network     13.3 s
PASS  round files          2.3 s
PASS  page                 4.9 s
PASS  ASCII                0.1 s
GATE site-1: PASS
```

`specfirst doctor` notes three system packages newer than env/system.lock
(ca-certificates, git, libssl-dev); notes, not failures, and the same on
every checkout of the machine. The commits after `1465315` add this
report, the gate log, the state and the review's sign-off, and nothing
else. Earlier runs, queued on
`19c631b` (slot 0), `8d028cc` and `49fc996` (slot 2), were each stopped
while they still waited, before they took the lock: main was merged first,
by the rule that saves the lock, and the review's points P2-4 to P2-7
changed src/ after them.

## Review pass 1 and what changed

Pass 1 (on 53ad271) did not sign. Its blocking finding 1: a track branch
whose standard cannot be read put the error's text, with the scratch
folder of the build, into `inputs.branches[].problem`. So two builds of
one commit differed, and the public JSON named a folder of the machine. No
branch of the day triggers it, so the gate passed. Now a problem names
the error's type only (`Tree.problems`), and its text goes to the log
(`Tree.details`). The gate's check "same bytes, no network" and the unit
test `test_a_branch_whose_standard_cannot_be_read_gives_the_same_bytes` build
that branch twice (lesson 116).

The non-blocking findings:

| # | Finding | Now |
| --- | --- | --- |
| 2 | the pairing reimplemented ADR-031's rule and dropped arm, stage and condition | `roundfiles.pairing` calls `specfirst.harness.units.pairing` on the round in the shape of a run record (`as_run`) |
| 3 | every file under docs/rounds/ was parsed, so a README stopped the build | a file directly in docs/rounds/ is skipped, as `roundcheck.committed_problems` reads `docs/rounds/*/*`; any other must be a round file |
| 4 | a round of a unit with no row was counted and shown nowhere | it stops the build (also a round of another kind than its unit) |
| 5 | no test reached "scored on test" or a number in "Train - test" | `test_scored_on_test_with_a_change_and_train_minus_test`: train, dev and sealed rounds on the commit's hashes (77.5% (+2.5), dev; 75.5% (first), sealed; 2.0), then a dev round on older code (not comparable) |
| 6 | ADR-040 said only the API step gets the token; checkout uses it as its default input | ADR-040, decision 5, says so |
| 7 | the stub ran on any ImportError | only a missing module falls back |

## Review pass 2 and what changed

Pass 2 found all seven findings of pass 1 fixed in 0938356, and three new
ones:

| # | Finding | Now (19c631b) |
| --- | --- | --- |
| P2-1, blocking | the gate held the page's script to the template of the same commit, so a committed template whose script changed passed; its plant edited the built page, which a build never does | `progress.SCRIPT_SHA256` pins the script beside `progress.freshness`; the gate holds the page's script to it; the plant is a committed template whose script says Fresh when stale, built in a repository of its own; a unit test holds the committed template to the pin on every push |
| P2-2 | the check "same bytes" builds the live checkout, whose remote-tracking refs move when another session pushes, so it could fail falsely | the builds are compared only when they read the same branch tips, else built again, up to three times |
| P2-3 | the round session's `content_problems(record)` reads the standard of the checkout that runs it, not of the exported commit | the exported tree is passed as `root=` when the function takes one; ADR-040, "Not covered", says what it reads until then; the note for the round session asks for the parameter |

The second delta of pass 2 (0938356..19c631b) found P2-1 to P2-3 fixed
and one more, not blocking:

| # | Finding | Now (49fc996) |
| --- | --- | --- |
| P2-4 | `parse(path, data)` with no `check` calls `content_check()` without a root; once the round session's function takes `root`, the name would say "on the commit" while that call reads the checkout. The build never takes that path | the name says "on the checkout" unless a root is given (`roundfiles.content_check`); the unit test of the content check holds both names |

The third delta (19c631b..49fc996: the merge of main and P2-4) found the
merge lost nothing of either side and P2-4 fixed, and three more, none
blocking:

| # | Finding | Now (1465315) |
| --- | --- | --- |
| P2-5 | with P2-4 fixed, the page took the check's name from a second call without a root, so a round module that takes `root` ran on the export while progress.json said "on the checkout" | `progress._rounds` returns the name of the check it ran; `test_the_page_names_the_check_it_ran_on_the_commit` (planted first: it fails on 49fc996) |
| P2-6 | `python -m specfirst.release check`: the changelog's "Unreleased" did not list ADR-040 (ADR-036) | CHANGELOG.md lists ADR-040 and the page under "Added". The check still fails on ADR-043, which came from main (phmpt) and is not this work package's |
| P2-7 | the gate's text of the check "page" still said the script is the template's | it says the pinned one |

## The round session's check

On the tree of origin/track/rounds (123d7de) exported to /tmp, its
`content_problems` passes the three fixtures, and it also passes the planted
record: a sealed round with freeze tag `sf4k7mzq`. A committed record comes
with no kits, so the check does not know that string is a kit ID, and the
string has the form of a freeze tag. The command, under WSL in the
worktree after `. scripts/env.sh`:

```
mkdir -p /tmp/site-theirs
( eval "$(python -m specfirst.paths)" && git archive --format=tar 123d7de ) | tar -x -C /tmp/site-theirs
SPECFIRST_ROOT=/tmp/site-theirs PYTHONPATH=/tmp/site-theirs/src python - <<'EOF'
import json
from importlib import import_module
theirs = import_module("specfirst.score.rounds")
base = "tests/unit/progress_fixtures/rounds/"
for name in ("dev-table-family", "sealed-table-family", "train-module"):
    record = json.load(open(base + name + ".json", encoding="ascii"))
    print(name, "->", theirs.content_problems(record))
record = json.load(open(base + "dev-table-family.json", encoding="ascii"))
record["conditions"]["split"] = "sealed"
record["conditions"]["freeze"] = "sf4k7mzq"
record["kits"]["by_split"] = {"sealed": record["kits"]["count"]}
print("planted freeze tag sf4k7mzq ->", theirs.content_problems(record))
record["kits"]["planted_note"] = "the kit sf4k7mzq"
print("planted note in kits ->", theirs.content_problems(record))
EOF
rm -rf /tmp/site-theirs
```

Its output:

```
dev-table-family -> []
sealed-table-family -> []
train-module -> []
planted freeze tag sf4k7mzq -> []
planted note in kits -> ['schema: kits: breaks `additionalProperties`', 'kits (key): refused, a string outside the closed lists', 'kits/? (value): refused, a string outside the closed lists']
```

So the page always runs the kit-ID pattern beside it (lesson 117). The
note for the round session is with the coordinating session.

## Confirmed and pending on catalog4's house

Main has no house version that marks provisional defaults, so the column
says "-". On the tree of origin/track/catalog4 (56a054b, open-default@4,
`defaults_schema: house-defaults.v1`), `progress.review_counts` reads. The
command, under WSL in the worktree after `. scripts/env.sh`:

```
python - <<'EOF'
import tempfile
from pathlib import Path
from specfirst import progress
git = progress.Git(Path("."))
rev = git.text("rev-parse", "56a054b").strip()
with tempfile.TemporaryDirectory() as scratch:
    git.export(rev, ("standard", "skills"), Path(scratch))
    tree = progress.read_tree(Path(scratch), want_default=False)
    print("origin/track/catalog4", rev[:12], "newest catalog", tree.catalog.label,
          "newest house", tree.house.label, "problems", tree.problems)
    for unit in tree.catalog.units:
        print(unit, progress.review_counts(tree, unit))
EOF
```

Its output:

```
origin/track/catalog4 56a054b8751c newest catalog catalog@4 newest house open-default@4 problems []
mod-treatment {'confirmed': 6, 'pending': 0, 'of': 6, 'house': 'open-default@4'}
mod-populations {'confirmed': 4, 'pending': 2, 'of': 6, 'house': 'open-default@4'}
mod-demographics {'confirmed': 4, 'pending': 0, 'of': 4, 'house': 'open-default@4'}
mod-ae-emergence {'confirmed': 5, 'pending': 0, 'of': 5, 'house': 'open-default@4'}
mod-bds-visits {'confirmed': 6, 'pending': 0, 'of': 6, 'house': 'open-default@4'}
tfl-demographics {'confirmed': 13, 'pending': 0, 'of': 13, 'house': 'open-default@4'}
tfl-ae-summary {'confirmed': 6, 'pending': 1, 'of': 7, 'house': 'open-default@4'}
tfl-ae-soc-pt {'confirmed': 9, 'pending': 0, 'of': 9, 'house': 'open-default@4'}
tfl-vitals-by-visit {'confirmed': 8, 'pending': 0, 'of': 8, 'house': 'open-default@4'}
```

## Limits

- Until `specfirst.score.rounds` is on main, only the kit-ID check runs on
  a round record (no schema, no closed lists). The import switches by
  itself, and the page names the check that ran.
- The node run of the script is in pages.yml, not in the gate. The gate
  sees a change of the script as a script that is not the pinned one; that
  the pinned script and `progress.freshness` say the same is held by node
  on each run of pages.yml, before the upload (ADR-040, "Not covered").
- The no-network cut under CI (not root) is a refusing socket in Python.
  git, which the build also runs, is not cut, and it runs no remote
  command.
- The API step is checked on GitHub only. Whether it succeeds with the
  build job's `contents: read` is seen on the first run of pages.yml on
  main; docs/state/base.md, section "site", records it. If it fails, the
  page says so and the job stays green.

## For the owner

In this order, each a setting (rule 6); nothing here does them:

1. Settings, Pages, "Build and deployment", Source: "GitHub Actions".
   GitHub then creates the environment `github-pages` that the deploy job
   names.
2. Settings, Secrets and variables, Actions, tab Variables: a repository
   variable `PAGES_ENABLED` with the value `true`.
3. Actions, the workflow "pages", "Run workflow" on main once (or wait for
   the next push to main or the daily run). The page is then at
   `https://xjw1001001.github.io/specfirst/`.

To stop publishing, delete the variable or set it to anything else: the
build keeps running and nothing is deployed.
