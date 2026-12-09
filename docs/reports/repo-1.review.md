# repo-1: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-07. Subject: `git diff ba9e1bb d1f31b2`
on `track/repo` (commits `0e7106d`, `b7f2ee4`, `099bda1`, `f054215`,
`a216699`, `d1f31b2`). File and line numbers are those of `d1f31b2`. The
review began on `f054215`; every result below was taken again on `d1f31b2`.

## Scope and method

Read in full: CLAUDE.md, ADR-035, ADR-036, PLAN.md section 2;
src/specfirst/lessons.py, community.py, engines.py, release.py, repogate.py
and the diffs of fetch.py, sources.py, cli.py, gates.py; the four new test
modules (test_lessons, test_community, test_engines, test_release) and the
diffs of test_fetch, test_sources, test_kit, test_gates, tests/toy_kit.py;
.github/workflows/ci.yml and release.yml, the three issue forms, config.yml,
CODEOWNERS, the pull request template; CONTRIBUTING.md, SECURITY.md,
CODE_OF_CONDUCT.md, CHANGELOG.md, CITATION.cff; env/engines.json,
env/engine-files.txt, the diff of env/README.md, third_party/sources.yaml,
"Candidate sources" of third_party/SOURCES.md; lessons 93 to 98. Read in
part: kit.py (`parse_kit`, `tracked_data_problems`), gates.py (`_pins`,
`run_gate`), and the executor's report docs/reports/repo-1.md, which lies
in the worktree and is not committed.

Commands (Windows git in the worktree, reading only; light Python under WSL
through a helper script outside the checkout):

```text
$ git rev-parse --short HEAD; git rev-parse --short origin/track/repo; git status --short
d1f31b2; d1f31b2; clean but for the untracked docs/reports/repo-1.md
$ git diff --stat ba9e1bb d1f31b2
40 files changed, 4200 insertions(+), 11 deletions(-); PLAN.md and standard/ are not among them
$ for each of the 40 files: CR bytes, bytes above 0x7F, last byte of the blob at d1f31b2
all 40: cr=0 high=0, each ends with LF
$ the added lines of the diff against a pattern of an address or a user path
5 matches, all of them pytest decorators
$ wc -l CLAUDE.md; git tag --list 'v*' | wc -l
59; 0
$ python -m specfirst.lessons --against origin/main
lessons: 98 rows, numbered 1 to 98, and none of the new ones is on origin/main   (exit 0)
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest   (exit 0)
$ python -m specfirst.release adrs | wc -l      (ADR files under docs/decisions: 29)
29
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout   (exit 0)
$ python -m specfirst.asciicheck; python -m ruff check .
1300 files checked, 0 with non-ASCII bytes; All checks passed!
```

No gate, test suite, clean-clone run or kit build was started by me, and
nothing was read from the network. Two things stand in for them, and
neither replaces the suite or the gate:

- A `git archive` of `d1f31b2` was unpacked in a scratch folder outside the
  checkout (32 key files compared with the blobs: 0 differ). On it, test
  functions were called as plain Python functions, with a stub in place of
  pytest and the fixtures resolved by hand: all of the four new test
  modules and the new tests of test_fetch, test_sources, test_kit and
  test_gates. 85 calls, 85 passed. On `f054215` two had failed
  (tests/unit/test_release.py:131, tests/unit/test_engines.py:459);
  `d1f31b2` fixes both (lessons 97 and 98).
- The functions of the new modules were called on made-up inputs, and
  `specfirst.release` and `specfirst.repogate.release_check` on scratch git
  repositories of two or three commits (git 2.49.0). The outputs are quoted
  under the findings they support.

Not checked, for want of a network: the license quotes of the candidate
table, the labels the forms name, what GitHub does with the forms, with
CODEOWNERS and with `gh release create`.

## Findings

### F1. The gate's release check cannot pass at a release, nor after it

src/specfirst/repogate.py:184-199. `release_check` runs `check` without a
tag, takes the records listed under `[Unreleased]`, and returns False when
that list is empty (lines 190-191), without a line of output. ADR-036
decision 2 (docs/decisions/ADR-036.md:44-46) makes a new version "its own
commit with the gates run on it", and "The first release" empties
`[Unreleased]` into the release's section in that commit. On a scratch
repository with two records:

```text
commit A, records under [Unreleased]          release check: 0     gate check: True
commit B, section [0.1.0], version 0.1.0      release check v0.1.0: 0
                                              release check: 1  "[Unreleased]: git added ADR-000,
                                              ADR-001 in the history up to HEAD; the changelog
                                              does not list them"
                                              gate check: False
tag v0.1.0 on B, then commit C                release check: 0     gate check: False, nothing printed
```

So `specfirst gate repo-1` fails on the commit of the first release, before
and after the tag, and on every later commit until a session adds a
decision record. The gate is right today only because `[Unreleased]` holds
records. Why it matters: the first use of this work package by the owner is
that commit, and a gate that fails there without a reason will be taken for
a broken release or be skipped. Fix: when `[Unreleased]` lists no record,
run the check with the tag of the checkout's version if the changelog has
that section (and plant the missing record on that section, or on a made-up
changelog); never return False without a line; add a unit test of
`release_check` at a release commit and at the commit after the tag.

### F2. The changelog's list is not held to git for a renamed record

src/specfirst/release.py:236. `added_adrs` reads `git log --diff-filter=A`
with git's rename detection on. A record that was renumbered with `git mv`
(ADR-031 to ADR-033, title line changed) is a rename to git, not an add.
On a scratch repository:

```text
HEAD holds ADR-000, ADR-001, ADR-033          added_adrs -> ['ADR-000', 'ADR-001']
changelog that lists ADR-033                  "[Unreleased]: lists ADR-033, which git did not add ..."
changelog that leaves ADR-033 out             no problem
git log --no-renames --diff-filter=A ...      lists ADR-033.md
```

The check demands that a record of the checkout be left out of the
changelog. The answer also turns on the `diff.renames` setting of whoever
runs it and on how much of the text changed with the number (rule R4).
Renumbering after a merge is the very case issue #58 is about, and records
are numbered by the same habit as lessons. Acceptance point (c) of issue
#56 is not held for this case. Fix: pass `--no-renames`; add a test with a
renamed record, and make the case that the comment at
tests/unit/test_release.py:177 names ("one deleted and added again") but
the test does not build.

### N1. The lessons check compares numbers, not rows

src/specfirst/lessons.py:118-142 and :51-56; docs/decisions/ADR-035.md:47.

- A branch that merges main, keeps its own row 93 and drops or renumbers
  main's row 93 passes `problems` and `against` (both `[]` on a made-up
  pair). The number then names another row than on main, which is what the
  check exists to stop. Comparing the rows main holds (at least their
  `found_in` cell) with the same numbers of the branch would see it.
- The same row on both sides (a cherry-pick, a squashed merge) is reported
  as a clash, though the ADR says "under another row". Skip identical rows.
- A row whose closing bar is missing is no row to `_cells` (line 54) and is
  not reported: with it as the last line the file reads as 92 good rows.
  Report a line that starts with a bar and digits and is no row.

### N2. The CI step: sound, but the pull-request case can hardly be reached

.github/workflows/ci.yml:35-53; docs/decisions/ADR-035.md:52; lesson 96.
No injection (the head and the ref come through `env` and are quoted), the
step is skipped on main, and a session that merged main and renumbered
passes. Two limits:

- Two branches that each append a row at the end of the file conflict
  (`git merge-tree`: exit 1, "CONFLICT (content)", on a scratch
  repository), and GitHub starts no `pull_request` run for a pull request
  with a conflict (its documentation as I remember it; not read again). "A
  pull request fails on a clash" is then true only of rows that do not
  touch. The parts that work are the warning on a push and the unit test
  after the merge. Say so in the ADR.
- Line 47: `git fetch --unshallow` in a complete clone ends with "fatal:
  --unshallow on a complete repository does not make sense", exit 128. The
  step breaks the day the checkout step gets `fetch-depth: 0`. Test
  `git rev-parse --is-shallow-repository` first.

### N3. release.yml: holds what it says, and nothing holds it to that

.github/workflows/release.yml:13, :20, :23, :71. It runs only on a pushed
tag `v[0-9]*`, only in the project's own repository, drafts and does not
publish, gives `contents: write` to one job with `persist-credentials:
false`, and quotes the tag name. The order of its steps works on a fresh
runner as far as reading can tell. Limits: no test reads the workflow, so a
later edit can drop any of these (a unit test over the YAML would hold
them); "never overwrites" (docs/decisions/ADR-036.md:150) rests on `gh
release create` failing for a tag that has a release, which I could not
try, and a second run while the first release is still a draft may make a
second draft; a tag that fits the filter and is no `v0.MINOR.PATCH` is
stopped by `release check` (src/specfirst/release.py:282), not by the
filter.

### N4. release.py

- `check TAG` never looks at the tag: HEAD is taken for its commit, and
  `0.1.0` without the `v` is accepted (line 282). With a newer release tag
  merged into HEAD the range is wrong (`previous_tag`, 222-226). Compare
  `git rev-parse TAG^{commit}` with HEAD when the tag exists.
- Line 119: a heading `## 0.1.0 - 2027-01-01` (no brackets) is no section
  and no problem: `changelog_problems` returns `[]` and its records count
  under `[Unreleased]`. The same class as lesson 98. Report every `## `
  line that is no section heading.
- Older sections are never held to git, and a record deleted and added
  again in a later range belongs to two ranges, which the form forbids.

### N5. `engines pin` writes kit.yaml by text

src/specfirst/engines.py:452-477, :487-527.

- Line 463 finds an existing set only when the line is exactly
  `  engine_set:`. With a comment behind the key, or a flow mapping, a
  second key of the same name is appended; PyYAML keeps the last, so the
  function's own comparison (line 469) passes. Refuse a `pins` block that
  holds the key in another spelling.
- A kit.yaml that is not YAML ends in a traceback (`yaml.YAMLError` is not
  caught; nothing is written). A CRLF file gets LF lines.
- Line 522: only engines the manifest names by the kit's own name are
  compared. The R and pyarrow versions of `pins.engines` are compared with
  nothing, while docs/decisions/ADR-036.md:139-140 reads as if every engine
  version were. A first pin of a kit without `pins.registry_sha256` asserts
  the current engines with no evidence at all; `--rebuilt` should be the
  only way there.

Held on made-up kits: comments are kept, `pins` at the end of the file with
or without a newline, an empty `pins`, a flow-style `pins` is refused.

### N6. `engines fetch` and the manifest

- docs/decisions/ADR-036.md:126, "so that no checkout is needed", is not
  true of the command: `command` loads env/engines.json of a checkout
  before anything else (src/specfirst/engines.py:620) and never reads the
  engines.json that lies under `--from`. The copy the release uploads is
  read by nothing. Read it from `--from` when no checkout holds one, or
  change the sentence.
- `fetch` (353-402): urllib follows a redirect from https to another
  scheme, so "only https" is true of the first request only (the bytes are
  still held by their SHA-256); a folder at the target path ends in an
  uncaught OSError.
- `updated` (234): `by` records the first replacement only. After A, B, A,
  C the record of A still names B.

The asset and source names are held since `d1f31b2` (line 62): `..`, a
backslash, an absolute path and `file://` are refused on made-up manifests.

### N7. `ci_fetchable`: the CI environment also reaches the gate

src/specfirst/fetch.py:185-200, src/specfirst/gates.py:102-103,
src/specfirst/cli.py:343. A skip hides no failure of another source, and
the files of a skipped source are named. But `ci` is read from the
environment wherever `fetch.run` is called, the gate check "pins" among
them: a gate run under any tool that exports `CI=true` passes without the
pins of a source behind terms. No such source exists yet. Pass `ci=False`
from the gate, or let the gate say which sources it did not verify and why
that is allowed. docs/decisions/ADR-035.md:119, "as every CI service sets
it", is wider than what is known. The `--ci` flag itself and `engines pin`,
`--rebuilt`, `--from`, `--all` have no test through the command line.

### N8. community.py is not GitHub

src/specfirst/community.py:134-151. `/dir/*` matches files in subfolders
here and only files directly in `dir` on GitHub: `/standard/*` would count
as an owner of standard/schemas/a.json. `?` and `[ ]` follow fnmatch. No
line of CODEOWNERS uses these today. `form_problems` passes unknown
top-level keys and repeated options, and a prefilled `value` meets
"required". `.github/ISSUE_TEMPLATE/config.yml:1` leaves blank issues on
(decided in ADR-035), so "an issue opened from each form" is the most that
can be said.

### N9. Tracked data: a new kit names its own tier

src/specfirst/kit.py:561-567 (older than this diff). The tier comes from
the manifest of the kit folder itself, and tier A is skipped. A new folder
under kits/ whose kit.yaml says tier A may hold any data file. Acceptance
point (c) of issue #55 holds for tiers B and C. A list of the tier A kits
in the check, or the source's license class from third_party/sources.yaml,
would close it.

### N10. The public texts, for whoever holds the owner's delegation

- SECURITY.md:9-10 counts an address in the history as a leak to report
  privately; CONTRIBUTING.md:48-52 asks every commit of a pull request for
  a sign-off line with the contributor's address. One of the two needs a
  sentence.
- SECURITY.md:29 ("a first answer within a week") and :31-32 (removal
  "from the history") are promises. The second is a rewrite of a public
  branch that the worktrees follow, and docs/decisions/ADR-035.md:205
  proposes to block force pushes.
- The private route (SECURITY.md, the contact link of config.yml,
  CODE_OF_CONDUCT.md:10-12) leads nowhere until private vulnerability
  reporting is on. The executor's report says so. Switch it on before
  these files reach main, or the first reader is sent to a missing page.
- CONTRIBUTING.md:104-105 puts "a kit, run or record format, and a pinned
  source" under the ADR rule; CLAUDE.md and PLAN.md section 2 name PLAN.md
  and standard/schemas/ only. Line 128 reads as a must where ADR-035 makes
  the split optional. The pull request template asks an outside
  contributor for a clean-clone gate.
- The project's own commits carry no sign-off (0 of the last 30).
- docs/decisions/ADR-035.md:133 and the executor's report say seven
  candidates; the table has eight rows.
- docs/decisions/ADR-035.md:6, :106, :158 record the approval of these
  texts as the owner's standing answer through the base session. I cannot
  check that, and did not treat the texts as approved or not.

The author of CITATION.cff is the owner's choice (ADR-036 decision 9) and
was not reviewed; it is the one pyproject.toml names, with no address.

### N11. The changelog says of repo-1 what is not yet so

CHANGELOG.md:81-93 lists `repo-1` among the gates that passed "on a clean
clone, with its report and its signed review". At `d1f31b2` neither the
report nor a signed review is committed. The line becomes true with the
clean-clone gate on the final commit and a signed pass of this review, not
before. The list equals the gates the code defines (23 and 23), and
nothing holds it to them.

### N12. Gate and process

- src/specfirst/repogate.py:128-137: `manifest_check` plants nothing,
  though the module says each check does (the unit test plants it).
- src/specfirst/repogate.py:39: the plant for "a number main has" uses the
  same row on both sides, the case N1 says should not count.
- By ADR-036 decision 3 neither env/engines.json nor the changelog's list
  is held in CI. Any track that changes the registry or adds a record
  leaves main failing `release check` until someone runs this gate. A
  warning step in CI would show it sooner.
- CLAUDE.md:50 names `specfirst methods --write` as the thing to remember;
  `engines manifest --write` stands at line 18 only.

## Acceptance points

Issue #58

- (a) a planted duplicate number fails the unit test: held
  (`test_the_real_file_with_a_planted_duplicate_fails`,
  `test_a_number_twice_fails`; gate plant).
- (b) an issue opened from each form carries its required fields: held with
  a limit (`form_problems` and the headings tests; blank issues stay on, N8).
- (c) CODEOWNERS names an owner for each path CLAUDE.md gives to an ADR:
  held (`test_code_owners_cover_what_changes_only_through_an_adr`; N8).
- unique, consecutive numbers on main as it is: held (98 rows, exit 0).
- the CI step does not fail a session that merged main and renumbered: held
  (`test_a_branch_that_merged_main_and_renumbered_passes`,
  `test_the_command_on_branches_of_a_repository`; limits N1, N2).
- a "Split" column: held (the header of docs/lessons.md; no row changed).

Issue #55

- (a) license evidence of each candidate quoted in SOURCES.md: held with a
  limit (eight rows, each with a quote; the quotes were not checked).
- (b) `specfirst fetch` in CI skips every `ci_fetchable: false` source and
  says so: held (`test_ci_skips_a_source_behind_terms_and_says_so`,
  `test_the_environment_of_a_ci_service_is_recognised`; gate plant; N7).
- (c) the tracked-data check covers new kits: held with a limit
  (`test_a_new_kit_is_covered_without_naming_it_anywhere`; tier A, N9).
- no candidate pinned or fetched: held (13 sources, all `ci_fetchable:
  true`, none of them a candidate).

Issue #56

- (a) `engines fetch --verify` fails on a planted wrong hash: held
  (`test_verify_fails_on_a_planted_wrong_hash`; gate plant).
- (b) `engines pin` refuses a superseded entry and names it: held
  (`test_pin_refuses_a_superseded_entry_and_names_it`; limits N5).
- (c) the changelog's ADR list matches `git log` for the release range: not
  held for a renamed record (F2); held otherwise (the scratch-repository
  tests of test_release; 29 and 29 on the checkout).
- release workflow on a tag, wheel, sdist and engines.json, no publishing:
  held by reading (N3); no test, no run.
- written once: held for the manifest (`history_problems`) and the fetch
  folder (`fetch`); on the side of the workflow not verified (N3).
- CITATION.cff: held (one version with pyproject.toml, no address).

Rules

- R5: held for the unit tests; not for `manifest_check` of the gate (N12),
  and the release check of the gate cannot pass where it must (F1).
- R4: held (no clock in the new modules) but for F2, which turns on a git
  setting.
- R10 and rule 6: held (ASCII, LF, no address, no user path, no token; the
  workflow only drafts).
- PLAN.md, standard/schemas/ and the frozen versions untouched: held.
  CLAUDE.md: 59 lines.

## Verdict

not signed: fix F1, F2. The unit tests and the light checks hold on
`d1f31b2`, but the work package's own gate cannot pass on the release
commit ADR-036 prescribes, and the changelog check gives the wrong list for
a renumbered record.

## Pass 2 (0c4b100)

Reviewer: the reviewer of pass 1, continued, 2026-12-07. Subject: `git diff
d1f31b2 0c4b100` on `track/repo` (commits `de23ddb` and `0c4b100`; 21 files,
1117 insertions, 68 deletions; `ba9e1bb..0c4b100` is 43 files). File and
line numbers in this section are those of `0c4b100`. Pass 1 above is as it
was written.

The pass began on `de23ddb`; `0c4b100` came while it ran and changes three
files (tests/unit/test_engines.py, docs/decisions/ADR-035.md,
docs/reports/repo-1.md). What follows on the code was taken on `de23ddb`,
whose other files are the same blobs; the engines tests, lint, the ASCII
check and the commands of the checkout were taken again on `0c4b100`.

### What I checked

Read: both diffs in full; release.py and lessons.py in full again;
`tracked_data_problems` of kit.py; the three changed checks of repogate.py;
the section "Review (rule R7)" of docs/reports/repo-1.md, point by point
against the diff.

```text
$ git rev-parse --short HEAD; git rev-parse --short origin/track/repo; git status --short
0c4b100; 0c4b100; clean
$ for each of the 21 files: CR bytes, bytes above 0x7F, last byte of the blob
all 21: cr=0 high=0, each ends with LF; no added line holds an address or a user path
$ git diff --name-only d1f31b2 0c4b100 -- PLAN.md standard/ | wc -l; wc -l CLAUDE.md
0; 59
$ python -m specfirst.lessons --against origin/main
lessons: 98 rows, numbered 1 to 98, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m specfirst.release adrs | wc -l      (ADR files under docs/decisions: 29)
29
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m ruff check .; python -m specfirst.asciicheck
All checks passed!; ASCII check: 1301 files checked, 0 with non-ASCII bytes
```

Three checks of the gate module, called as functions on the worktree (they
read the checkout and write into a temporary folder only):

```text
repogate.lessons_check   True   planted: lesson 98 a second time: seen
                                planted: lesson 100 after lesson 98: seen
                                planted: a branch and main that each add another lesson 98: seen
                                planted: a branch that gives lesson 98 of main another row: seen
repogate.manifest_check  True   planted: a lock changed and the manifest not written again: seen
repogate.release_check   True   planted: [Unreleased] with a record git never added: seen
                                planted: [Unreleased] without ADR-036: seen
kit.tracked_data_problems on the 1301 maintained files: []
```

Test functions called as plain Python functions on the worktree, with a
stub in place of pytest, as in pass 1: every test of test_release (12),
test_lessons (20), test_engines (19), test_community (18), test_kit (36)
and test_fetch (14), and the repo-1 test of test_gates. On `de23ddb`: 120
calls, 119 passed, 1 failed (below). On `0c4b100` the 19 of test_engines
again: 19 passed.

No pytest, no gate and no clean-clone run was started by me, and nothing
was read from the network. Two pytest runs of single test files were put
into the queue of the heavy lock and taken out again before they started:
the queue held a dozen jobs, four clean-clone gates among them.

### The points of pass 1

- F1: fixed. `release.own_release` (src/specfirst/release.py:297),
  `_tag_problems` (:320), `repogate.release_check`
  (src/specfirst/repogate.py:200). On my own scratch repository, with an
  engine manifest in it (the unit test replaces `engine_problems`):

  ```text
  A  records under [Unreleased]            gate check True, 2 plants seen
  B  release commit, no tag                release check 0: "the checkout, the commit of the
                                           release v0.1.0, holds ..."; gate check True, the plants
                                           made in [0.1.0] and seen
  B  tagged (plain and annotated)          release check v0.1.0: 0; gate check True
  C  a commit after the tag                gate check True; "planted: [Unreleased] without a
                                           record: not made, it lists none ..."
                                           release check v0.1.0: 1, "the tag v0.1.0 is on ...,
                                           not on HEAD ...: check out the tag first"
  D  a new record under [Unreleased]       gate check True, 2 plants seen
  E  the next release commit, 0.2.0        own_release v0.2.0; gate check True, plants in [0.2.0]
  ```

  No state returns False without a line.
  `test_the_gate_check_at_a_release_and_after_it` passes. One limit: N13.
- F2: fixed. src/specfirst/release.py:242, `--no-renames`. A record
  renamed from ADR-031 to ADR-033: `added_adrs` gives ADR-000, ADR-001,
  ADR-033 under `diff.renames` true, copies and false; a changelog that
  lists ADR-033 passes, one that leaves it out or lists ADR-031 fails.
  `test_a_renumbered_record_is_added_under_its_new_number` passes.
- N1: fixed for the case I gave, with limits (N14).
  src/specfirst/lessons.py:122-153. A branch that keeps its own row 93 and
  moves or drops main's row 93 is reported ("keep the numbers of the rows
  the branch did not add"); the same row on both sides is no clash; a row
  without its closing bar is a problem, and the real file has none.
- N9: changed as far as it goes without a list. src/specfirst/kit.py:563,
  :569: a folder that calls itself tier A is spared the suffixes only. The
  test at tests/unit/test_kit.py:443 puts a copy of a pinned document and
  a Define-XML there, and both are found. Study data that nothing pins, in
  such a folder, still passes; docs/decisions/ADR-035.md says so now.
- The new command-line test,
  `test_fetch_from_assets_and_pin_rebuilt_through_the_command`
  (tests/unit/test_engines.py:357): on `de23ddb` it failed. Its last line
  counted the text "FAIL", which "engines: FAILED" holds too (2, not 1).
  `0c4b100` takes the one line that starts with "FAIL " and holds it to the
  registry; it passes. It holds `--from`, `pin` and `pin --rebuilt`. It
  does not hold `--all`: N16.
- The other notes: N2 (`--unshallow` only in a shallow clone; the conflict
  is written into ADR-035), N3 (a unit test reads release.yml), N4 (a tag
  is `v0.MINOR.PATCH` and on HEAD; a `## ` heading without brackets is
  reported), N5 (six spellings of the set tried: the block form and one
  with a trailing blank written once, four others refused; a file that is
  no YAML and a CRLF file refused), N6 and N10 (texts), N7 (`gates._pins`
  passes `ci=False`, held by a test under `CI=true`), N8 (one level for a
  wildcard at the end), N11 (waits for the merge), N12 (the gate plants a
  changed lock and a renumbered row): each is as the report says, read in
  the diff.

### Still open

Nothing that must be fixed before the merge. Four notes:

#### N13. Between the commit of a release and its tag, the check points the wrong way

src/specfirst/release.py:297-317; docs/decisions/ADR-036.md:63-67. While
the tag is absent, every commit after the release commit is taken for the
release, not only that commit. On a scratch repository:

```text
ADR-002 added after the release commit, listed under [Unreleased], no tag yet
    release check: 1  "[Unreleased]: lists decision records at the tag v0.1.0; they belong to [0.1.0]"
                      "[0.1.0]: git added ADR-002 in the history up to HEAD; the changelog does not list them"
the line moved into [0.1.0], as the message says      release check: 0
then the tag is put on the release commit             release check: 1
                      "[Unreleased]: git added ADR-002 in v0.1.0..HEAD; the changelog does not list them"
```

Each state fails with a line, and the workflow checks the commit of the
tag, so nothing wrong can be released. But several worktrees push to main,
tagging is the owner's act and may come later, and the message tells a
session to move a line that must move back once the release commit is
tagged. A sentence in ADR-036 would do (tag the release commit before the
next record reaches main, or leave the line and let the check fail until
the tag), or the message could say that the tag is missing.

#### N14. The limits of the row comparison

src/specfirst/lessons.py:135-140. Rows are compared by their `found_in`
cell only. Three made-up cases:

- the branch's row 93 and main's row 93 found in the same work package,
  main's moved or dropped: `against` returns `[]`;
- main's last row deleted on the branch: `[]`;
- the `found_in` of an old row corrected on a branch: reported, so a pull
  request cannot correct that cell. ADR-035 does not say so.

The first needs two sessions of one work package, the second shows in the
diff of the branch.

#### N15. The report refers to a gate log it does not hold

docs/reports/repo-1.md:31 and :208 say "the gate log below". The report has
no such section and the worktree no build/gates/repo-1/; the section "CI on
the branch" ends at `d1f31b2` and tells neither of the failure on `de23ddb`
nor of a run on `0c4b100` (rule R8). My signature is of the diff. It does
not stand for the gate: the clean-clone gate on the final commit, with its
log in the report, is owed before the merge (CLAUDE.md), and CHANGELOG.md's
line on `repo-1` is true only then.

#### N16. No test holds `--all`

tests/unit/test_engines.py:383-386; src/specfirst/engines.py:362. The last
command of the test, `engines fetch --verify --all`, fails on the current
registry, which is missing from the folder with or without the flag; the
superseded entry that `--all` adds is there and prints an "ok" line that
nothing asserts. With `engines.fetch` replaced in memory by one that
ignores the flag, the test function still passes (the function was called
with `superseded` False, then True, so the flag does arrive). No other test
calls `fetch` with `superseded=True`. The report's "`--all` ... have tests
through the command line" is true of the command line and not of the flag.
One more assertion would do: the "ok ... present" line of the superseded
entry is printed with `--all` and not without it. The release workflow and
the gate do not use the flag.

Smaller: a record deleted and added again after a release is still built by
no test (the comment at tests/unit/test_release.py:177 was cut instead);
git counts it in the new range, and the changelog can list it there only
when it is taken out of the older section.

### Verdict

signed. F1 and F2 are fixed and shown on scratch repositories, the failing
test of `de23ddb` is fixed in `0c4b100`, and what is left (N13 to N16) are
limits and one weak test; the signature covers the diff, not the gate,
which is still to be run on the final commit (N15).

## Pass 3 (fcda446)

Reviewer: the reviewer of passes 1 and 2, continued, 2026-12-07. Subject:
`git diff 0c4b100 fcda446` on `track/repo` (one commit, 5 files, 226
insertions, 1 deletion). File and line numbers are those of `fcda446`. Of
the 226 lines, 200 are pass 2 above, committed as I wrote it (the blob's
last 200 lines compared with my text: no difference).

### What I checked

Read: the diff in full.

```text
$ git rev-parse --short HEAD; git rev-parse --short origin/track/repo; git status --short
fcda446; fcda446; clean
$ for each of the 5 files: CR bytes, bytes above 0x7F, last byte of the blob
all 5: cr=0 high=0, each ends with LF; no added line holds an address or a user path
$ git diff --name-only 0c4b100 fcda446 -- PLAN.md standard/ | wc -l; wc -l CLAUDE.md
0; 59
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m specfirst.lessons --against origin/main
lessons: 98 rows, numbered 1 to 98, and none of the new ones is on origin/main
$ python -m ruff check .; python -m specfirst.asciicheck
All checks passed!; ASCII check: 1301 files checked, 0 with non-ASCII bytes
```

The 19 tests of test_engines called as plain Python functions on the
worktree, as in pass 2: 19 passed. No pytest, no gate and no clean-clone
run was started by me, and nothing was read from the network.

### The notes of pass 2

- N16: answered. tests/unit/test_engines.py:387-393. With `--all` the test
  takes the one line that ends with the SHA-256 of the superseded registry
  and holds it to "ok", the registry and "present"; without the flag that
  SHA-256 must not be printed. `engines.fetch` replaced in memory, the test
  function called again:

  ```text
  the flag ignored      FAILED at line 389: "not enough values to unpack (expected 1, got 0)"
  the flag always on    FAILED at line 393: AssertionError
  ```

  Both ways of losing the flag now fail the test.
- N13: written. docs/decisions/ADR-036.md:67-72 says that every commit
  between the commit of a release and its tag counts as that release, where
  a record added in that window is asked for before and after the tag, and
  that the release commit is tagged before anything is added after it. It
  is what the code does (pass 2, N13).
- N14: written. docs/decisions/ADR-035.md:65-69 names the three cases as I
  found them: two rows of one work package swapped and main's last row
  deleted pass, and a corrected `found_in` fails on a branch.
- N15: open, as the report says. docs/reports/repo-1.md:268 calls it "the
  next two sections"; at `fcda446` those sections are not there yet (the
  two that follow are the approval of the texts and what is left for the
  owner), and lines 31 and 208 still point at "the gate log below". The
  sentence becomes true with the log of the clean-clone gate and the CI run
  of the final commit in the report.

Nothing new was found in this commit.

### Verdict

signed. The one code change makes the command-line test hold `--all`, shown
by two changed copies of `fetch` that it now fails on; N13 and N14 are
written where a reader of the checks will look; the signature covers the
diff `ba9e1bb..fcda446`, not the gate, which is still to be run on the
final commit (N15).

## Pass 4 (e300810, the merge of main)

Reviewer: the reviewer of passes 1 to 3, continued, 2026-12-08. Subject: the
merge commit `e300810` on `track/repo`: its parents are `ecf5643` (which
commits pass 3 above as I wrote it, compared line by line, and 19 lines of
CI runs in the report) and `e432f91`, `origin/main` with the work package
ops-1. This pass is of what the merge itself decided: the resolutions of
the conflicts and the lines it wrote. The change of ops-1 has its own
review. File and line numbers are those of `e300810`.

### What I checked

Read: `git show --cc e300810`; `git diff ecf5643 e300810 -- CHANGELOG.md
docs/lessons.md docs/reports/repo-1.md`; `git diff fcda446 ecf5643`.

```text
$ git rev-parse --short HEAD; git rev-parse --short origin/track/repo; git rev-parse --short origin/main; git status --short
e300810; e300810; e432f91; clean
$ files of e300810 that differ from both parents
.github/workflows/ci.yml CHANGELOG.md CLAUDE.md docs/lessons.md docs/reports/repo-1.md
src/specfirst/cli.py src/specfirst/gates.py     (7; every other file is one parent's blob)
$ git merge-file -p ours base theirs, in a scratch folder, for the five files both sides changed
one conflict each; the committed file differs from that merge inside the conflict only
$ for each of the 7 files: CR bytes, bytes above 0x7F, last byte of the blob
all 7: cr=0 high=0, each ends with LF
$ python -m specfirst.lessons --against origin/main
lessons: 104 rows, numbered 1 to 104, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m specfirst.release adrs | wc -l      (ADR files under docs/decisions: 30)
30
$ specfirst engines manifest --check
engines: env/engines.json is the manifest of the checkout
$ python -m ruff check .; python -m specfirst.asciicheck
All checks passed!; ASCII check: 1319 files checked, 0 with non-ASCII bytes
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 11 commits, 87 files, 5675 lines scanned; 0 findings
$ specfirst pushcheck tree HEAD
pushcheck: the tree of HEAD: 1 commit, 1319 files, 273143 lines scanned; 0 findings
```

The resolutions, each against both sides:

- .github/workflows/ci.yml: both sides whole. The step "Lesson numbers
  against main" stays the last step of the job `checks`, and main's job
  `pushcheck` follows it. The file reads as YAML with the two jobs, and
  main's check of the hook (`pushcheck.hook_check`, called as a function)
  finds its job: True, 0 problems.
- CLAUDE.md: line 18 holds main's sentence on `specfirst pushcheck` and
  then this track's sentences, each as its side wrote it. 59 lines.
- src/specfirst/cli.py and src/specfirst/gates.py: the import lines of both
  sides. `gates._pins` keeps `ci=False` (:127), the gate repo-1 keeps its
  twelve checks, the gate ops-1 its eight.
- docs/lessons.md: the header with "Split"; rows 1 to 92 as on main; rows
  93 to 98 are main's rows of ops-1, byte for byte; this track's six rows
  follow as 99 to 104, their text unchanged but for the number. That is
  what ADR-035 asks of the branch that merges main.
- CHANGELOG.md, written by the merge: ADR-034 in its place in the list
  (git added it on main; `release check` holds it), `ops-1` among the gates
  (the code defines 24 gates and the list names the same 24), and one line
  under "Added".
- docs/reports/repo-1.md:312-313: "lessons 97 and 98" became "lessons 103
  and 104 (97 and 98 before the merge ...)".

Checks of the gate module called as functions on the worktree, six of its
seven (not "engines fetch", which reads the wheel from the network):
lessons 4 plants, forms and owners 6, sources in CI 2, study data in git 1,
engine manifest 1, release 2; each returned True and every plant was seen.

Test functions called as plain Python functions, as before, with
`SPECFIRST_HEAVY_LOCK` set to a scratch file as the fixture that came with
main does: every test of test_release, test_lessons, test_engines,
test_community, test_fetch and test_kit, and the repo-1 test of test_gates.
120 calls, 120 passed. No pytest, no gate and no clean-clone run was
started by me, and nothing was read from the network.

### Notes

#### N17. The lesson numbers in passes 1 to 3 are those before the merge

This file names lessons of this track by the numbers they had then: 93 to
98. Since the merge those numbers are rows of ops-1, and this track's rows
are 99 to 104. So "lesson 96" in N2 is lesson 102, "lessons 97 and 98" in
pass 1 are 103 and 104, and "lesson 98" in N4 is 104. The quoted outputs
("98 rows", "lesson 98 a second time") are of their commits and stand. No
other file of this change refers to one of this track's lessons by an old
number (searched in the tree of `e300810`; ADR-035 and test_lessons.py use
"lesson 93" as a made-up example), and no row of 99 to 104 names another
lesson.

#### N15, still open, and now of this commit

The report holds no gate log (lines 31 and 208 point at one, line 268 at
"the next two sections"). The merge brings the heavy lock and the resource
floors into the code every gate runs through, and the unit tests of both
work packages into one suite. The clean-clone gate that counts is therefore
the one on the merge result, with its log in the report, before `main`
moves.

Nothing else was found.

### Verdict

signed. The merge keeps both sides whole in each of the five conflicts,
renumbers this track's lessons after main's as ADR-035 asks, and brings the
changelog to what git and the code hold; the signature covers the diff, not
the gate, which is owed on the merge result (N15).
