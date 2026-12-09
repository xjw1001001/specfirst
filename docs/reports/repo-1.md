# repo-1: contributions, sources behind terms, releases (issues #58, #55, #56)

Track repo, 2026-12-07. Branch `track/repo`, which starts from `main`
`ba9e1bb`. Decision records: ADR-035 (issues #58 and #55) and ADR-036
(issue #56). Gate: `specfirst gate repo-1`.

Commands were run under WSL (Ubuntu 24.04) after `. scripts/env.sh`; every
test suite and gate inside `flock /run/lock/specfirst-heavy.lock taskset -c
0-3`. Output is quoted as printed, shortened only where "..." says so.

## What was asked, and where each point is held

| Issue | Acceptance point | Held by |
| --- | --- | --- |
| #58 | a planted duplicate lesson number fails the unit test | `tests/unit/test_lessons.py`: `test_the_real_file_with_a_planted_duplicate_fails`, on the file of the checkout; gate check "lessons" |
| #58 | an issue opened from each form carries its required fields | `tests/unit/test_community.py`: each form against `specfirst.community.REQUIRED`, and the headings GitHub writes; gate check "issue forms and owners" |
| #58 | CODEOWNERS names an owner for each path CLAUDE.md says changes only through an ADR | the same test file: the paths are read out of CLAUDE.md's sentence; the frozen versions of `standard/versions.yaml` are covered |
| #58 | the test of unique, consecutive numbers passes on main as it is | the header gained a cell and no row changed; `python -m specfirst.lessons` on `ba9e1bb`'s rows, below |
| #58 | the CI step does not fail the merge of a session that has renumbered | `test_a_branch_that_merged_main_and_renumbered_passes`, `test_the_command_on_branches_of_a_repository`; on main the step does not run |
| #55 | each source's license evidence is quoted in SOURCES.md | `third_party/SOURCES.md`, "Candidate sources (issue #55): not pinned": eight rows (the issue's seven, pilots 1 and 3 apart) |
| #55 | `specfirst fetch` in CI skips every source with `ci_fetchable: false` and says so | `tests/unit/test_fetch.py` (three tests); gate check "sources in CI" |
| #55 | the tracked-data check covers the new kits | `tests/unit/test_kit.py`: `test_a_new_kit_is_covered_without_naming_it_anywhere`; gate check "study data in git" |
| #56 | `specfirst engines fetch --verify` fails on a planted wrong hash | `tests/unit/test_engines.py`: `test_verify_fails_on_a_planted_wrong_hash`; gate check "engines fetch", with the real wheel |
| #56 | `specfirst engines pin` refuses a superseded entry and names it | `test_pin_refuses_a_superseded_entry_and_names_it`; gate check "engines fetch" |
| #56 | the changelog's ADR list matches `git log` for the release range | `tests/unit/test_release.py`: the range with tags in a scratch repository; gate check "release", on this repository |

## Planted defects (rule R5)

Each check failed on its defect before it counted. The gate plants them
again on every run (`specfirst.repogate`); the lines "planted: ...: seen"
of the gate logs (`docs/reports/repo-1.gate.log` and
`docs/reports/repo-1.merged.gate.log`, "Gates on a clean clone" below)
are those runs.

| Check | Planted | Where |
| --- | --- | --- |
| lesson numbers | a second row of the last number; a number left out; a branch and main that each add another row under one number; a branch that gives a row of main another number; a row without its closing bar | unit tests; all but the last also in the gate |
| lesson numbers in CI | the merge checkout of a pull request, where nothing looks new; a clone without the other ref | unit tests |
| issue forms | a required field made optional; a field removed; a field twice; a file that is no form | unit tests and gate |
| CODEOWNERS | a path of CLAUDE.md without the owner; a later line that gives it to someone else | unit tests and gate |
| `ci_fetchable` | a manifest without the key, or with a text for it; a source behind terms fetched in CI; a failure of another source next to a skip | unit tests and gate |
| study data in git | a data file in a second kit of tier C; a folder under `kits/` without a manifest; a folder of tier A holding a pinned document and a Define-XML | unit tests; the first two also in the gate |
| engine manifest | a changed lock; a lost and a rewritten entry; a wheel the lock does not hold; an asset name with a folder in it; a source with ".." or another scheme | unit tests; the changed lock also in the gate, on a copy |
| engines fetch | a file with another SHA-256 in the fetch folder; fetched bytes with another SHA-256; a release asset that was replaced | unit tests; the first also in the gate, on the real files |
| engines pin | a kit that holds a superseded entry; a kit whose own build record names another registry or engine version, or a registry SHA-256 YAML reads as a number; a `pins.engine_set` the command cannot edit safely; a manifest with CRLF or no YAML | unit tests; the first also in the gate |
| release | versions that differ; a version that is no 0.MINOR.PATCH; a changelog without a decision record git added, and with one git did not add; a record renumbered by a rename, under each `diff.renames`; a release section without its date or a part; a heading without brackets; a tag not on HEAD; a shallow clone | unit tests; the changelog with a record git did not add and without its last record also in the gate, in "Unreleased" or, on the commit of a release, in its section |

## Trials outside the gate

### The real engine files, fetched by hash

```text
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ specfirst engines fetch --to /tmp/specfirst-repo1-engines/by-hash
engines: /tmp/specfirst-repo1-engines/by-hash
ok   env/core-requirements.lock       d90ef34c553d  fetched  sha256 d90ef34c553df4ce7318c955e426d82ee4c04cee719a77038ef62993ec86b124
ok   env/core-sdist.txt               c9f21a973762  fetched  sha256 c9f21a973762a50edfaf037ab66598768b01f9682af5bb9d6e773b591df038c1
ok   env/core-source.txt              v1.0.0 f3282a0d870bbdf57e326e9992cceea3ed0d9af5  fetched  sha256 c5eea4f009254c90c89160a4d9586a4c054c19c38a415a36f9dcc91c2aebedda
ok   env/r-packages.lock              da0e23f50b99  fetched  sha256 da0e23f50b9945f01a1deb3c9eee76f28f7248030b541fdf3081305c047d82fe
ok   env/r-repo.txt                   2026-11-10  fetched  sha256 fe939ffb0ef37f1ae21edcc149f2eb7045df3ed2cb422feb50596c76c294d10d
ok   env/r-version.txt                4.6.2-1.2404.0  fetched  sha256 a0818bb6f17fe905b6b73eae1b09ef5ae5fee8a2ca274b359ba8679ea5306943
ok   env/requirements.lock            595a534d3aa2  fetched  sha256 595a534d3aa28977c338fe8e49f42cb46ba4eb77666375e07f0f3caccbba19d7
ok   env/system.lock                  fd4a834cd862  fetched  sha256 fd4a834cd8627294ce8a6d9a449590e3e4246736772ce26ba644b2bb7ccdbfb1
ok   standard/methods/registry.json   00378d07862e  fetched  sha256 00378d07862e1508bab1617bacf0eb8d8f3b9853a2f4cc7115545374dc503389
ok   yamaa                            0.7.0  fetched  sha256 39bfd94c81930fb9ceb8632084fea2006ec0f886fa7d232053c40b7fb9f2e341
engines: 10 files, every SHA-256 as the manifest has it
$ specfirst engines fetch --to /tmp/specfirst-repo1-engines/by-hash --verify | tail -1
engines: 10 files, every SHA-256 as the manifest has it
$ specfirst engines assets /tmp/specfirst-repo1-engines/assets --to /tmp/specfirst-repo1-engines/by-hash | tail -1
engines: the assets of 10 entries
$ specfirst engines fetch --from /tmp/specfirst-repo1-engines/assets --to /tmp/specfirst-repo1-engines/again | tail -1
engines: 10 files, every SHA-256 as the manifest has it
```

The wheel came from its pinned URL on PyPI (6,270,362 bytes) and has the
SHA-256 that `env/requirements.lock` holds. Its `dist-info/licenses/`
holds `LICENSE.txt` (MIT, "Copyright (c) 2026 yamaa contributors") and the
notices of its components. The scratch folder was removed.

### The wheel and the sdist, as the release workflow builds them

On a copy of `src/`, `pyproject.toml`, `README.md` and `LICENSE` under
`/tmp`, with the locked setuptools and no other build tool:

```text
$ python -m pip wheel --quiet --disable-pip-version-check --no-deps --no-build-isolation --wheel-dir dist .
wheel exit: 0
$ python -c "from setuptools import build_meta; print(build_meta.build_sdist('dist'))"
specfirst-0.0.0.tar.gz
sdist exit: 0
dist/specfirst-0.0.0-py3-none-any.whl 137 files; 131 py; ['py', 'txt']
dist/specfirst-0.0.0.tar.gz 155 members; ['LICENSE', 'PKG-INFO', 'README.md', 'pyproject.toml', 'setup.cfg', 'src']
```

The wheel holds the Python package only (ADR-036, decision 4): no
standard, no lock file, no kit.

### A pin, on a copy of the pilot kit

`kits/cdiscpilot01` itself is not pinned and not touched (ADR-036,
decision 7). On a copy of its folder under `/tmp`:

```text
$ specfirst engines pin KIT
engines pin: 10 entries written to pins.engine_set of /tmp/specfirst-repo1-pin.QyotWi/cdiscpilot01/kit.yaml
exit: 0
$ diff before after
24a25,35
>   engine_set:
>     "env/core-requirements.lock": "d90ef34c553df4ce7318c955e426d82ee4c04cee719a77038ef62993ec86b124"
>     "env/core-sdist.txt": "c9f21a973762a50edfaf037ab66598768b01f9682af5bb9d6e773b591df038c1"
>     "env/core-source.txt": "c5eea4f009254c90c89160a4d9586a4c054c19c38a415a36f9dcc91c2aebedda"
>     "env/r-packages.lock": "da0e23f50b9945f01a1deb3c9eee76f28f7248030b541fdf3081305c047d82fe"
>     "env/r-repo.txt": "fe939ffb0ef37f1ae21edcc149f2eb7045df3ed2cb422feb50596c76c294d10d"
>     "env/r-version.txt": "a0818bb6f17fe905b6b73eae1b09ef5ae5fee8a2ca274b359ba8679ea5306943"
>     "env/requirements.lock": "595a534d3aa28977c338fe8e49f42cb46ba4eb77666375e07f0f3caccbba19d7"
>     "env/system.lock": "fd4a834cd8627294ce8a6d9a449590e3e4246736772ce26ba644b2bb7ccdbfb1"
>     "standard/methods/registry.json": "00378d07862e1508bab1617bacf0eb8d8f3b9853a2f4cc7115545374dc503389"
>     "yamaa": "39bfd94c81930fb9ceb8632084fea2006ec0f886fa7d232053c40b7fb9f2e341"
$ the manifest still loads, and the rest is unchanged
parse_kit: cdiscpilot01 C 70 files
equal but for pins.engine_set: True
$ specfirst engines pin KIT   (a second time)
engines pin: /tmp/specfirst-repo1-pin.QyotWi/cdiscpilot01/kit.yaml holds the 10 current entries already
exit: 0
```

### The CI step, on a clone of depth 1

What `actions/checkout` leaves on a runner is a clone of depth 1 of the
pushed ref. The step's fetch, on such a clone of `track/repo`:

```text
$ git clone --quiet --depth 1 --branch track/repo https://github.com/xjw1001001/specfirst.git ci-sim
shallow: true, commits: 1
$ git merge-base HEAD origin/main
fatal: Not a valid object name origin/main
$ git fetch --quiet --unshallow origin "+refs/heads/main:refs/remotes/origin/main" "$GITHUB_REF"
fetch exit: 0
shallow: false, commits: 345
merge-base: ba9e1bb54ccf9510eb5d396506f447093a0d0eb0
```

The pull request path of the step (`--head`) has no run on GitHub: the
repository has no pull request, and opening one is not this work
package's to do. It is held by the unit test
`test_the_head_of_a_pull_request_is_compared_not_its_merge`.

### The release workflow

It has not run and cannot until the owner pushes a tag `v*`: that is its
only trigger. Its steps were run one by one above (the checks of CI, the
wheel and the sdist, the engine files, the fetch from the assets alone),
except the last, which creates the draft release. `python -m
specfirst.release check v0.1.0` on this commit fails, as it must: no
commit is a release yet.

### The checks of a commit and of a release, on this branch

```text
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
exit: 0
$ python -m specfirst.release check v0.1.0
release: the tag v0.1.0 needs the version 0.1.0; the files state 0.0.0
release: no section '## [0.1.0] - YYYY-MM-DD' for the tag v0.1.0
release: [Unreleased]: lists decision records at the tag v0.1.0; they belong to [0.1.0]
release: [0.1.0]: git added ADR-000, ADR-001, ADR-002, ADR-003, ADR-004, ADR-005, ADR-006, ADR-007, ADR-008, ADR-009, ADR-010, ADR-011, ADR-012, ADR-013, ADR-014, ADR-015, ADR-016, ADR-017, ADR-019, ADR-020, ADR-021, ADR-022, ADR-023, ADR-024, ADR-025, ADR-026, ADR-027, ADR-035, ADR-036 in the history up to HEAD; the changelog does not list them
release: FAILED
exit: 1
$ python -m specfirst.release check 0.1.0
release: 0.1.0: a release tag is v0.MINOR.PATCH
release: FAILED
exit: 1
```

On the commit of a release (its version has its own section, its tag is
absent or on HEAD) the check without a tag is that of the release, and
the gate plants its defects in that section; a tag that exists and is not
on HEAD fails ("check out the tag first"). `test_the_gate_check_at_a_release_and_after_it`
runs the gate check on a scratch repository before the release, at the
release commit, after the tag and after the next commit.

### The lessons, on this branch and on main as it was

```text
$ python -m specfirst.lessons
lessons: 98 rows, numbered 1 to 98
exit: 0
$ python -m specfirst.lessons --against origin/main
lessons: 98 rows, numbered 1 to 98, and none of the new ones is on origin/main
exit: 0
$ python -c "... lessons.problems(<docs/lessons.md of main ba9e1bb>)"
92 rows; problems: []
```

The last line is the file of `ba9e1bb`, with its header of four cells:
the check passes on main as it is.

### A fetch in CI, with the thirteen pinned sources

```text
$ CI=true specfirst fetch --verify | tail -2
ok   p6:documents/SAP.pdf  sha256 210b7f1fdb0fd95e1b00b64fe1c7527d0000bd4e66b6ae31fdc08e2741af1bc7
fetch: every pin verified
```

Every pinned source has `ci_fetchable: true`, so nothing is skipped. The
skip itself is in the gate log, on a planted source (check 7).

## Review (rule R7)

A reviewer with a fresh context read the range `ba9e1bb..d1f31b2` and did
not sign (`docs/reports/repo-1.review.md`, pass 1): two findings and twelve
notes. What changed after it:

- F1, the gate's release check could not pass on the commit of a release
  or after its tag: the check without a tag now takes the release from the
  version when that version has its own section and its tag is absent or
  on HEAD (`release.own_release`); a tag not on HEAD fails; the gate plants
  in the section it checks. Test on a scratch repository through the four
  states.
- F2, a record renumbered by a rename was not "added" under git's default
  `diff.renames`: `git log --no-renames`. Test under `diff.renames` true,
  copies and false.
- N1: a row of main that a branch renumbers fails; the same row on both
  sides is no clash; a row without its closing bar is reported.
- N2: the CI step fetches with `--unshallow` only in a shallow clone; the
  conflict of two appended rows is written in ADR-035 as a limit.
- N3: a unit test reads release.yml (a tag `v[0-9]*` only, this
  repository only, a draft); ADR-036 says a re-run can leave a second
  draft.
- N4: a tag must be `v0.MINOR.PATCH` and on HEAD, which also fixes the
  range; a `## ` heading without brackets is reported; older sections are
  held to their form only (ADR-036).
- N5: `engines pin` refuses a `pins.engine_set` it cannot edit safely, a
  kit.yaml with CRLF and one that is no YAML; ADR-036 says R and pyarrow
  are not compared and a first pin without a build record is the
  writer's statement.
- N6: ADR-036 says the manifest is always the checkout's, a redirect is
  followed, `by` names the first replacement; a folder in the way ends in
  a FAIL line, not a traceback.
- N7: a gate verifies every pin whatever `CI` says; ADR-035 says "as
  GitHub Actions sets it"; `fetch --ci`, `engines fetch --from`, `--all`,
  `pin` and `pin --rebuilt` have tests through the command line.
- N8: a wildcard at the end of a CODEOWNERS path matches one level, as on
  GitHub.
- N9: a folder that calls itself tier A is spared the suffixes only; a
  copy of a pinned file or a Define-XML in it fails. The tier is still
  the folder's own word (ADR-035).
- N10, the public texts: two edits (SECURITY.md, the address of a
  sign-off is no leak; CONTRIBUTING.md, the split "may" be named), sent to
  the base session as exact text and approved as written under the
  owner's standing answer. SECURITY.md's "a first answer within a week"
  and its removal from the history "where it is needed", and
  CONTRIBUTING.md's formats under the decision-record rule, stay as
  approved before.
- N11: the changelog's line on repo-1 becomes true with this merge.
- N12: the gate plants a changed lock and a renumbered row; CLAUDE.md
  names `engines manifest --write` next to `methods --write`; ADR-036
  says CI does not warn of a stale manifest or changelog.

Pass 2, on `d1f31b2..0c4b100`: signed, with four notes. N13 (between the
commit of a release and its tag every commit counts as the release) and
N14 (rows are told apart by number and `found_in` only) are now written
in ADR-036 and ADR-035. N16 (no test held `--all`): the command-line test
now asserts the superseded registry's "ok ... present" line with `--all`
and its absence without. N15 (the gate log and the CI of the last commit)
is the sections "Gates on a clean clone" and "CI on the branch".

Pass 3, on `fcda446` alone: signed. Pass 4, on the merge of main
(`e300810`, ops-1): signed; N17 notes that passes 1 to 3 name this
track's lessons by their numbers before the merges of main.

This track's six lessons were written as 93 to 98. The merge of ops-1
(`e300810`) made them 99 to 104, after ops-1's 93 to 98; the merge of
std-3 made them 104 to 109, after std-3's 99 to 103; the merge of read-2c
(`043b22c`) made them 107 to 112, after read-2c's 104 to 106; the merge of
read-2b made them 110 to 115, after read-2b's 107 to 109. The review's
passes name them by the numbers of their day; this report by the last.

## Approval of the public texts

CONTRIBUTING.md, SECURITY.md, CODE_OF_CONDUCT.md, the three issue forms
with config.yml, the pull request template, CODEOWNERS, and the section
"Candidate sources" with the engines paragraph of third_party/SOURCES.md
were sent to the base session as exact texts and approved on 2026-12-07 by
the owner's standing answer, through the base session, with two changes
that follow the owner's own answers of that day (commit `a216699`):

- CITATION.cff: `authors` is the person pyproject.toml names, not the
  account as an entity. pyproject.toml is unchanged.
- CONTRIBUTING.md, "Sign-off": asked of every commit of a pull request,
  and nothing checks it. The sentence "A commit without the line is not
  merged" is gone.

The code of conduct is adopted by a link only, as drafted.

## Gates on a clean clone

`scripts/clean_clone_gate.sh <wp> <repository> <commit>`: a fresh clone,
a fresh install and fetch, then `specfirst gate <wp> --clean`. The script
takes the heavy lock itself since ops-1.

The gates ran first on `e300810`, the merge of main with ops-1, which
holds every change of this work package; the later merge of std-3
(`6feac4f`) changes no file of this work package's code and not ci.yml
(`git diff --stat e300810 6feac4f` over them is empty). The repo-1 run
waited 296 minutes for the lock and passed. The base-0 run on `e300810`
was still waiting for the lock when read-2c reached main; it was stopped
before it started.

The merge of read-2c (`043b22c`) had a conflict in src/specfirst/gates.py:
both branches added their gate at the end of the table of gates, read-2c's
first, then repo-1's. By the base session's rule (a conflict in src/ or
tests/ runs the clean-clone gate again; a base-0 run not yet started runs
on the merge), repo-1 and base-0 ran on `043b22c`. That commit holds
CHANGELOG.md with ADR-037 and the gate read-2c; the commits after it
change only this report and the state file.

repo-1 on `043b22c`, the whole log in `docs/reports/repo-1.merged.gate.log`:

```text
heavy lock /run/lock/specfirst-heavy.lock: taken after 173 min
...
gate repo-1 at commit 043b22c5579a22a285310394628aac17bb2de862 (clean)
== [4/12] unit tests: pytest -m "not evidence" -q
2197 passed, 77 deselected in 880.18s (0:14:40)
...
PASS  environment          0.4 s
PASS  pins                 1.7 s
PASS  lint                 0.1 s
PASS  unit tests         881.2 s
PASS  lessons              0.0 s
PASS  issue forms and owners      0.0 s
PASS  sources in CI        0.0 s
PASS  study data in git      0.1 s
PASS  engine manifest      0.0 s
PASS  engines fetch        0.2 s
PASS  release              0.0 s
PASS  ASCII                0.0 s
GATE repo-1: PASS

clean clone gate repo-1: PASS (clone: /tmp/specfirst-clean-7o5I6z/specfirst)
```

base-0 on `043b22c`, the whole log in
`docs/reports/repo-1.merged.base-0.gate.log`:

```text
heavy lock /run/lock/specfirst-heavy.lock: taken after 187 min
...
gate base-0 at commit 043b22c5579a22a285310394628aac17bb2de862 (clean)
2197 passed, 77 deselected in 911.26s (0:15:11)
...
8 passed in 305.03s (0:05:05)
...
PASS  environment          0.4 s
PASS  pins                 0.9 s
PASS  lint                 0.1 s
PASS  unit tests         912.2 s
PASS  evidence tests     305.2 s
PASS  R packages           1.8 s
PASS  ASCII                0.0 s
GATE base-0: PASS

clean clone gate base-0: PASS (clone: /tmp/specfirst-clean-gCztxh/specfirst)
```

On `043b22c`, in the worktree, before the push (the unit tests on that
commit are the gate's, above, and CI's, below):

```text
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m specfirst.lessons --against origin/main
lessons: 112 rows, numbered 1 to 112, and none of the new ones is on origin/main
$ make lint
All checks passed!
$ make ascii
ASCII check: 1353 files checked, 0 with non-ASCII bytes
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 15 commits, 100 files, 6140 lines scanned; 0 findings
```

The seven checks of `specfirst.repogate` run one by one on the merge in
the worktree before it was committed: six passed with every plant seen;
`release` failed only because ADR-037 was not yet in the history of HEAD,
and passes on the commit (above).

Then read-2b reached main (`c523570`). Its merge (`0799517`) had
conflicts in CLAUDE.md (one line) and docs/lessons.md only, none in src/
or tests/, so by the base session's rule the gates of `043b22c` stand and
`make test` and `make lint` ran on the merge, in the worktree (the tests
inside the heavy lock, `python -m specfirst.resources hold`):

```text
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m specfirst.lessons --against origin/main
lessons: 115 rows, numbered 1 to 115, and none of the new ones is on origin/main
$ make ascii
ASCII check: 1370 files checked, 0 with non-ASCII bytes
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 17 commits, 109 files, 6896 lines scanned; 0 findings
$ make lint
All checks passed!
$ python -m specfirst.resources hold make-test-repo-1 -- taskset -c 0-3 make test
heavy lock /run/lock/specfirst-heavy.lock: taken after 102 min
2223 passed, 77 deselected in 3930.63s (1:05:30)
```

The test run took the lock after `8639257` was committed (lessons 110 to
115 without an empty fifth cell, as the base session asked; docs only), so
it ran on that commit.

repo-1 on `e300810`, the whole log in `docs/reports/repo-1.gate.log`:

```text
gate repo-1 at commit e3008103e4e2e7824b2be6a84903d5e4e47ad7bd (clean)
== [4/12] unit tests: pytest -m "not evidence" -q
2011 passed, 60 deselected in 879.98s (0:14:39)
...
PASS  environment          0.4 s
PASS  pins                 1.1 s
PASS  lint                 0.1 s
PASS  unit tests         880.9 s
PASS  lessons              0.0 s
PASS  issue forms and owners      0.0 s
PASS  sources in CI        0.0 s
PASS  study data in git      0.1 s
PASS  engine manifest      0.0 s
PASS  engines fetch        0.2 s
PASS  release              0.0 s
PASS  ASCII                0.0 s
GATE repo-1: PASS

clean clone gate repo-1: PASS (clone: /tmp/specfirst-clean-3fXlJm/specfirst)
```

On `6feac4f`, the merge of std-3, in the worktree: the seven checks of
`specfirst.repogate` (every plant seen), `python -m specfirst.lessons
--against origin/main` (109 rows), `release check`, `engines manifest
--check`, ruff, the ASCII check (1333 files) and `specfirst pushcheck
commits origin/main..HEAD` (12 commits, 0 findings) all pass.

## What is left for the owner

None of these is done; each is described in ADR-035 or ADR-036 under "The
owner's acts".

- Private vulnerability reporting: off. SECURITY.md, the forms' contact
  link and CODE_OF_CONDUCT.md point at its form, which does not exist
  until the owner switches it on.
- A ruleset for `main`. CODEOWNERS has no effect without one. A ruleset
  that requires a pull request with a code owner's review would stop the
  sessions' direct pushes to `main` unless the owner's role may bypass it.
- The first tag, and with it the first run of the release workflow; the
  setting "immutable releases" before the first release is published;
  Zenodo and the DOI.
- Registering with the NIDA Data Share and with Project Data Sphere, and
  accepting their terms, before either becomes a pinned source.
- Three lines for PLAN.md (sections 2.4, 6.1 and 12), proposed at the end
  of ADR-035 and not made.

## CI on the branch

The first push, `f054215` (run 47914684362): ASCII, lint passed; unit
tests 2 failed, 1851 passed, both failures in tests of this work package
(a SHA-256 of digits only that YAML reads as a number, and a release
heading with its date in another form). The step of the lesson numbers
was skipped after them. Fixed in `d1f31b2`; lessons 114 and 115 (97 and 98
when they were written).

`d1f31b2` (run 47941288334): every step passed.

```text
checks  Lint                         All checks passed!
checks  Unit tests                   1853 passed, 23 skipped, 60 deselected in 668.29s (0:11:08)
checks  Lesson numbers against main  lessons: 98 rows, numbered 1 to 98, and none of the new ones is on origin/main
```

That is the step on a push to a track branch, with the history fetched by
the step itself from a clone of depth 1.

After review pass 1:

- `de23ddb` (run 47945511925): unit tests 1 failed, 1861 passed. The
  failure was the new command-line test of `engines`, which counted the
  word FAIL inside "engines: FAILED". Fixed in `0c4b100`.
- `0c4b100` (run 47947805840): every step passed; 1862 passed.
- `fcda446` (run 47948457765), the commit the review signs and the gates
  run on:

```text
checks  ASCII check                  ASCII check: 1301 files checked, 0 with non-ASCII bytes
checks  Lint                         All checks passed!
checks  Unit tests                   1862 passed, 23 skipped, 60 deselected in 1000.61s (0:16:40)
checks  Lesson numbers against main  lessons: 98 rows, numbered 1 to 98, and none of the new ones is on origin/main
```

Locally, the tests of the changed modules on `fcda446` (inside the lock):
`166 passed in 47.47s`; ruff: `All checks passed!`.

`e300810` (run 47997968243), the merge of main (ops-1), with its job
`pushcheck`:

```text
pushcheck  The commits of this push  pushcheck: the event 'push': 2 commits, 9 files, 105 lines scanned; 0 findings
pushcheck  The whole tree            pushcheck: the tree of HEAD: 1 commit, 1319 files, 273143 lines scanned; 0 findings
checks     ASCII check               ASCII check: 1319 files checked, 0 with non-ASCII bytes
checks     Lint                      All checks passed!
checks     Unit tests                1988 passed, 23 skipped, 60 deselected in 1026.95s (0:17:06)
checks     Lesson numbers            lessons: 104 rows, numbered 1 to 104, and none of the new ones is on origin/main
```

Before the push: `specfirst pushcheck commits origin/main..HEAD` gave
`pushcheck: origin/main..HEAD: 11 commits, 87 files, 5675 lines scanned;
0 findings`.

`cb907a1` (run 48046597945), after the merge of std-3 (`6feac4f`):

```text
pushcheck  The commits of this push  pushcheck: the event 'push': 2 commits, 7 files, 146 lines scanned; 0 findings
pushcheck  The whole tree            pushcheck: the tree of HEAD: 1 commit, 1333 files, 281596 lines scanned; 0 findings
checks     ASCII check               ASCII check: 1333 files checked, 0 with non-ASCII bytes
checks     Lint                      All checks passed!
checks     Unit tests                2014 passed, 23 skipped, 77 deselected in 687.96s (0:11:27)
checks     Lesson numbers            lessons: 109 rows, numbered 1 to 109, and none of the new ones is on origin/main
```

`043b22c` (run 48061428170), the merge of main with read-2c:

```text
pushcheck  The commits of this push  pushcheck: the event 'push': 2 commits, 6 files, 319 lines scanned; 0 findings
pushcheck  The whole tree            pushcheck: the tree of HEAD: 1 commit, 1353 files, 289905 lines scanned; 0 findings
checks     ASCII check               ASCII check: 1353 files checked, 0 with non-ASCII bytes
checks     Lint                      All checks passed!
checks     Unit tests                2174 passed, 23 skipped, 77 deselected in 1076.96s (0:17:56)
checks     Lesson numbers            lessons: 112 rows, numbered 1 to 112, and none of the new ones is on origin/main
```

read-2c's workflow `reader` (run 48061428217) passed on the same commit.

`0799517` (run 48140517199), the merge of main with read-2b:

```text
pushcheck  The commits of this push  pushcheck: the event 'push': 2 commits, 9 files, 756 lines scanned; 0 findings
pushcheck  The whole tree            pushcheck: the tree of HEAD: 1 commit, 1370 files, 297890 lines scanned; 0 findings
checks     ASCII check               ASCII check: 1370 files checked, 0 with non-ASCII bytes
checks     Lint                      All checks passed!
checks     Unit tests                2200 passed, 23 skipped, 77 deselected in 765.30s (0:12:45)
checks     Lesson numbers            lessons: 115 rows, numbered 1 to 115, and none of the new ones is on origin/main
```

The workflow `reader` (run 48140517033) passed on the same commit.

