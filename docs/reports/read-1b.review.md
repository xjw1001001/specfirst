# read-1b: review (rule R7)

- Package: read-1b (issue #38, ADR-033 decisions 1 to 4), track score
- Commits reviewed: `b339de6` against `ba9e1bb` (main). `git diff --stat
  ba9e1bb b339de6`: 27 files, 3110 insertions, 67 deletions. The commit
  also holds read-1c (issue #50, ADR-033 decisions 5 to 7), reviewed by
  someone else: the parts of an output (score/parts.py, score/defects.py,
  score/command.py, the parts and the second row pass of score/build.py,
  tests/unit/test_score_parts.py but one test, docs/reports/read-1c.md)
  are read here only where they meet decisions 1 to 4.
- Reviewer: a fresh context
- Date: 2026-12-07

## What I checked and how

- Read CLAUDE.md, docs/reports/read-1b.md, docs/decisions/ADR-033.md in
  full, issue #38 (`gh issue view 38 --repo xjw1001001/specfirst`,
  read-only), PLAN.md section 2, section 5.2 item 7 ("Output inclusion is
  a decision too ... in which variants") and section 9.2 ("inclusion:
  precision and recall"), ADR-005 decision 4, and the form of
  docs/reports/std-2d.review.md.
- Read line by line: src/specfirst/outputid.py; kit.py (`Display.variant`,
  `Kit.displays`, `Kit.variants`, `Kit.features`, the additions to
  `parse_kit`, `cut`, `run_cut`, and `lock`, `assemble` as they were);
  cli.py; the diff of kits/cdiscpilot01/kit.yaml and kits/README.md;
  score/pilot.py (`features`, `feature_problems`, `_KitFeatures`,
  `standard_vector`, `given_vector`, `labels`, `run`); harness/pilot.py
  (`write`, `features_of`, `score`); score/scorer.py (`Case.outputs`,
  `planned`, `planning`, the call in `run`); score/kit.py (`outputs_of`,
  `case`); score/build.py (the planning field, its lines, `perfect`);
  score/gate.py (`identity`, `planning`); gates.py (the gate read-1b and
  the eleven gates of the report's table); and the tests the brief names.
  What they call: compiler.py `_output_id` (826-834) and the places that
  append `output:<id>` to `pending` (880-890, 925-935, 1035-1040);
  score/candidate.py `vector`, `Build`, `Machine.compile`; harness/task.py
  on a pilot folder; harness/runs.py `kit_canaries` and harness/canary.py.
- Hard rules. `git diff --stat ba9e1bb b339de6 -- PLAN.md standard/`
  prints nothing. For each of the 27 files, `git show b339de6:<file> |
  tr -d '\000-\177' | wc -c` and `tr -cd '\r' | wc -c` give 0: ASCII, no
  CR ("scanned 27 files", no line flagged). A grep of the added lines of
  the diff for e-mail addresses, Windows user folders, `C:/Users`,
  `/mnt/c/Users`, `ghp_`, `github_pat`, `api key`, `password`, `bearer`
  matches only three `@pytest.mark.parametrize` lines.
- Issue #38 item by item, in the code:
  1. `outputid.variant`, `Variant.id`, `parse` (the axes in the order of
     `AXES`, each once; `one.id != text` refuses another order),
     `identity_problems` (one variant ID twice; a table whole and in
     components), `tables`. Every pilot output names `family`, the vital
     signs `variant: {component: ...}`, the three ANCOVA tables
     `variant: {period: week-N}`. `parse_kit` refuses an unknown axis, a
     missing family, mixed named and unnamed outputs, two outputs with one
     variant ID, an output ID in two events. Holds.
  2. `kit.cut`/`run_cut` and `specfirst kit cut`; `harness.pilot.write`
     cuts the kit for `Out14-3-1-1` (harness/pilot.py:153-158) and writes
     `cut` and `design.features` into the folder manifest (`pilot-2`);
     `score` reads the features through `features_of`, checked against the
     SHA-256 of the folder's kit.yaml in run.json (`runs.py:457` writes
     `sha256_file` of it; `features_of` compares the same). Holds.
  3. `outputid.plan`, `Planning.lines`, `missing_by_axis`,
     `extra_by_axis`; `scorer.planned`, `scorer.planning`;
     `BuildScore.planning`, its lines and `perfect`. Holds, but for F1.
  5. `build.score` pairs two maps by output ID (unchanged); the kit refuses
     an ID in two events (kit.py:398-403). Holds; see F5 on its test.
  Item 4 is out of scope as the brief says; the report and ADR-033 ("What
  it does not do") say so.
- Item 5 of the brief, the features. `git show
  ba9e1bb:src/specfirst/score/pilot.py`: `PILOT_FEATURES` at lines 218 to
  224, ten names, all true. A scratch script (probe.py, below) parses that
  literal with `ast` and loads the kit at `b339de6`: "equal (names and
  values): True"; catalog@3's `design_features` are the same ten names;
  "PILOT_FEATURES view equals kit: True". `git grep` at `b339de6` for
  `"features"` and `.get("features")` in src: kit.py:416 and
  harness/pilot.py:209, 233, both under `design`; score/kit.py's
  `designs.features(kit.design)` reads a generated kit's
  gold/design.yaml, not kit.yaml. Nothing reads a top-level `features`
  (but see F7).
- Readers of the new keys: `grep -rln -E "\.variant\b|\.variants\(\)|
  kit\.features|PILOT_FEATURES|outputid" src/specfirst` gives edit/rebuild,
  gen/separate, harness/pilot, kit, score/build, score/gate, score/kit,
  score/pilot, score/scorer; the same grep in machine/, recompute/,
  viewer/ gives nothing. As the report says.
- Item 4 of the brief, the gates and the bytes of kit.yaml. Of the 19
  gates in `GATES`, those whose own checks load or build the pilot kit are
  real-1, real-2, real-3a, real-3, real-5a, real-5b, issue-29, issue-31,
  std-2a, std-2b, std-2d: the report's eleven; read-1a, read-1b and read-1c
  read it through `score pilot`. Not in the table: the catalog gates read
  every kits/*/kit.yaml through `compile.versions.kits_named`, for labels
  only (`kit_labels` reads a top-level `catalog` and `house`, which the
  pilot kit does not have), so they cannot change (F8). The bytes:
  `kit_manifest_sha256` is written at machine/build.py:120 and read only
  by `compare_builds` (build.py:723), two builds of one checkout;
  tests/unit/test_build.py:209 uses a toy value; no file of the
  repository holds the hash. `lock` (kit.py:668-697) keeps everything
  before "\nfiles:\n", and `files:` is still the last top-level key
  (kit.yaml:206; the keys are kit, id, title, tier, pins, build, standard,
  design, results, documents, trace_gaps, files); the diff of kit.yaml
  touches no line of `files:`. harness/binding.py binds the kit.yaml
  (without `pins`) of the kept run's generated kit. The check "frozen"
  compares trees under standard/. edit/rebuild.py and gen/separate.py
  read `PILOT_FEATURES` and gold/decisions/, not the bytes; std-2d's
  matrix SHA-256 is printed, never compared with a committed value.
  recompute/static.py checks the direct imports of src/specfirst/recompute
  only, so kit.py's new `import outputid` does not touch issue-29's
  "independence". The claim that no gate binds kit.yaml's bytes holds.
- Commands I ran (light, from PowerShell: `wsl -d Ubuntu-24.04 -- bash
  .../review-1b/x.sh`, the script starting `cd
  /mnt/d/trial_work/specfirst-score && . scripts/env.sh`):

      $ specfirst kit cut cdiscpilot01 --outputs Out14-3-1-1
      kit cdiscpilot01: Out14-3-1-1 = tfl-ae-summary
      kit cdiscpilot01: the cut takes 1 of 10 outputs, every component of each table it takes
      exit 0
      $ specfirst kit cut cdiscpilot01 --outputs Out14-3-3-1b Out14-3-3-1a
      ... Out14-3-3-1a = tfl-vitals-by-visit[component=horizontal]
      ... Out14-3-3-1b = tfl-vitals-by-visit[component=vertical]
      ... the cut takes 2 of 10 outputs, ...
      exit 0
      $ specfirst kit cut cdiscpilot01 --outputs Out14-3-3-1a
      kit cdiscpilot01: cut refused: kit cdiscpilot01: tfl-vitals-by-visit is one table in 2 components: the cut takes Out14-3-3-1a and leaves Out14-3-3-1b; take every component or none
      exit 1
      $ specfirst kit cut cdiscpilot01 --outputs Out14-3-01
      ... Out14-3-01 = custom:efficacy-ancova[period=week-24] ... exit 0
      $ specfirst kit cut cdiscpilot01 --outputs Out14-9-9
      kit cdiscpilot01: cut refused: kit cdiscpilot01: the kit has no output Out14-9-9
      exit 1
      $ specfirst kit cut cdiscpilot01 --outputs Out14-3-1-1 Out14-3-1-1
      kit cdiscpilot01: cut refused: kit cdiscpilot01: the output Out14-3-1-1 is taken twice
      exit 1
      $ specfirst kit cut cdiscpilot01
      kit cdiscpilot01: the cut takes 0 of 10 outputs, every component of each table it takes
      exit 0

  The first five are the report's, line for line. probe.py (outputid, kit
  and `scorer.planned` called directly): the two `parse` lines of the
  report, character for character; `custom:`, `TFL-x`, `tfl-x[]`,
  `tfl-x[subset=a=b]` and `tfl-x[subset=a]\n` refused; a kit table with a
  single component gives no identity problem and can be cut; and

      == 5. scorer.planned: a waiting output that gold does not name
      planned: {'Out_AESUM': 'tfl-ae-summary'}
      plan lines: ['planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1 outputs planned'] extra: () perfect: True

  for a build with the compiled layout of Out_AESUM and
  `pending = {"output:Out_AESOC": ...}` (F1). extra_waits.py (compile only,
  no build): HAND01's control, and the control with
  `tfl.output.include` of tfl-ae-soc-pt set to `included`, both compile to
  the layout of tfl-ae-summary alone with no waiting output: outside
  `case.units` the vector takes gold's value (candidate.vector), and every
  scored scope holds one table family (hand.UNITS, probes.SLICE_UNITS). So
  F1 is reached by no case today.
- R5, what each new test matches. test_outputid: each refusal by its own
  message; the issue's example by exact lines; the under-plan by
  `missing_by_axis() == {"subset": [...]}` and `by_family` true. test_kit
  (#38 section): five parser plants by distinct messages; the listed-twice
  plant; the cut by message; the features (an empty map, "yes", a list, a
  key 1, a design record that is a list) by message, and a top-level
  `features` by `features is None`. test_harness_pilot: each refusal of
  `features_of` by its message, one defect per plant. test_score_hand:
  the control, the not_included plant (planning lines 1 and 2 by text),
  `planned` on hand-made builds, `perfect` with and without an extra
  plan. test_score_parts' pairing test: an order-paired map against the
  same grids, `{"differs": 2}` and strict 0. The gate's checks carry
  their plants inline (the first component alone; `design.always` left
  out; not_included; the under-plan). See F2 and F5 for what no plant
  reaches.
- Not run: no pytest, no gate, no build, no `specfirst score`; I took no
  heavy lock. I never ran `eval "$(python -m specfirst.paths)"`; git ran
  only as Windows git from the Bash tool, and none of my git commands
  failed. The four changed unit test files are queued by the coordinating
  session; their result is not covered here.

## Findings

### F1 (blocking): a waiting output that gold does not name is never planned

Where: src/specfirst/score/scorer.py:127-150 (`planned`, line 148: `and
name in known`); its docstring (129-131); ADR-033 decision 4, "The
outputs a candidate planned are those its decisions ask for: one per
compiled layout, and each output left out only because a decision it
needs has no value (ADR-014: it is planned, and waits)" and "A build whose
plan has an output more than gold is not perfect"; the report's row for
item 3.

What: `planned` counts a waiting `output:<id>` only when gold's map
already names that ID. A candidate that plans a table gold does not have
and leaves one of its decisions without a value (for a family gold leaves
out, `candidate.vector` gives its other decisions no value at all, since
gold has no record of them) gets an output that waits: it is not built,
so not in `extra_outputs`, and `planned` drops it, so not in
`planning.extra`. Recall and precision read as if the table had never been
planned, and `BuildScore.perfect` can be true. probe.py shows it on a
hand-made build: "precision 1 of 1 ... extra: () perfect: True". The
restriction is stated nowhere and no test holds it. Two related points:
a waiting `tfl.output.include` (compiler.py:880-890, "whether the output
is planned waits for the decision itself") counts as planned when gold
has the output and is ignored when gold lacks it, so the rule is
asymmetric either way; and `_output_id` returns the unit when the
template's ID cannot be evaluated (compiler.py:826-834), a name no gold
ID matches.

Why it matters: item 3 of the issue is about over-planning ("a reader can
over-plan as easily as it under-plans"); this is the over-plan a reader
makes when it adds a table and does not settle all of its decisions. It is
reached by no case today (every scored scope has one table family, the
catalog has no variants: extra_waits.py above), which is why no gate sees
it; it becomes live with the next catalog version and with wider scopes,
exactly when the score starts to matter, and nothing would then fail.
ADR-033 is about to be approved with the sentence that says otherwise.

Fix, either: (a) count such an output with its family; the compiler has
`unit` at each place it appends `output:<id>` and can hand it on (in
`Build.outputs` or a map of waiting outputs to units), and decide in the
ADR whether a waiting `tfl.output.include` is a plan; or (b) state the
limit in ADR-033 decision 4, in `planned`'s docstring and in the report
("What it does not do"): a waiting output that gold does not name is not
counted, so an extra table that waits lowers neither precision nor
`perfect`; with a unit test that holds the stated behaviour (a build
like probe.py's). Either way the text the base session approves must be
the corrected one.

### F2 (note; R5): no check holds the ten values, only their names

Where: tests/unit/test_kit.py:574-575; score/gate.py:238-250.

What: `pilot.features(root) == kit.features == dict(pilot.PILOT_FEATURES)`
reads one file three ways (`PILOT_FEATURES` is now a view of it), and
`feature_problems` compares names only. A kit with
`design.has_exposure: false` passes every unit test and the gate check
"output identity"; it would show only as changed numbers in the heavy
gates (pilot report, std-2b, std-2d). The move itself is right (probe.py,
"equal (names and values): True"). Suggest: the clean-clone std-2d
matrix SHA-256 equal to main's (below) as the evidence of the move, and a
test that ties the values to something outside kit.yaml (for example the
house default of `pop.safety.rule` the pilot's vector takes).

### F3 (note): `PILOT_FEATURES` reads the checkout of the working directory, not the caller's root

Where: src/specfirst/score/pilot.py:249-271 (`features(repo_root())`,
cached per process); edit/rebuild.py:1013-1022 (`pilot_vector(machine,
root)`); gen/separate.py:484-487 (`pilot_matrix(root, ...)`).

What: `repo_root()` follows SPECFIRST_ROOT, then the working directory.
Both callers have `root` (and `machine.root`) at hand, while the view's
docstring says it is "for a caller that has no root at hand". A run on a
copy of the kit in another root (a test that plants a feature there, or
SPECFIRST_ROOT set to another checkout) reads the gold decisions from
`root` and the features from elsewhere, silently. Fix: `pilot.features(root)`
in both callers; keep the view only if something else needs it.

### F4 (note): the features are held against the machine's default catalog, not the kit's

Where: score/pilot.py:280 (`feature_problems(machine.catalog, ...)`),
score/gate.py:238, tests/score/test_score_pilot.py:175 (`Machine(root)`
default pair); tests/unit/test_kit.py:564 (the kit's `standard`).

What: today both are catalog@3. When the default pair moves to catalog@4
before the pilot kit does, `score pilot`, `run pilot`, the pilot tests and
the gate check refuse ("the design feature design.crossover is not
stated") while the kit still names catalog@3. ADR-033 decision 3 ties the
refusal to "the part that moves the kit to the new catalog". docs/state/
read.md names the catalog@4 point; it could add that moving the default
pair breaks the pilot until `design.features` is extended, or the check
could take the kit's own catalog.

### F5 (note; R5): parts of the new checks are never seen failing

Where: tests/unit/test_score_hand.py (`test_the_checks_of_read_1b_and_read_1c_hold`);
score/gate.py:201-249; harness/pilot.py:153-158, 167;
tests/unit/test_score_parts.py:355-365.

What: no test makes `gate.identity` or `gate.planning` return False
(read-1c has `test_the_parts_check_fails_when_...`). The in-check plants
cover the partial cut, the left-out feature, not_included and the
under-plan; the sub-condition `named` (every output named, every family a
table family of the catalog or `custom:`) has no plant: a misspelt family
(`tfl-ae-sumary`) passes `parse_kit` and `kit cut`, and only `unknown` and
the unit test's family comparison would see it. The two new refusals of
`harness.pilot.write` (the cut refused, caught as `KitError`; the output
not of `tfl-ae-summary`) have no test. The pairing test of item 5 plants
the defect in the input map, not in a code path that builds the map, so
it shows that `build.score` is sensitive to the pairing rather than that
any caller pairs by ID; item 5 holds by construction (both sides are
`Build.grids`, keyed by output ID). Suggest a monkeypatched kit with one
family misspelt for `gate.identity`, and a test of each refusal of
`write`.

### F6 (note): an empty cut is accepted

Where: src/specfirst/cli.py:52-54 (`--outputs`, `default=[]`);
kit.py:439-456 and 700-714.

What: `specfirst kit cut cdiscpilot01` prints "the cut takes 0 of 10
outputs, every component of each table it takes", exit 0 (run above). A
task of no output is a mistake. `--outputs` given to `assemble` or `lock`
is accepted and ignored. Fix: refuse an empty cut in `cut` (or make
`--outputs` required for `cut`).

### F7 (note): a top-level `features` is ignored without a word

Where: src/specfirst/kit.py:173-418 (no check of unknown top-level keys);
issue #38 ("Where it lands: ... a `features` field").

What: the issue's own words put `features` at the top; a kit written that
way parses with `features is None`. For the pilot `pilot.features` then
fails loudly, but `parse_kit` and every other reader say nothing; the
test asserts the silence (test_kit.py "Planted: the features at the top
of the manifest are not the features of the kit"). Suggest refusing a
top-level `features` with "use design.features (ADR-033)".

### F8 (note; docs and words)

1. kit.py:403 says "listed by two reporting events" also when one event
   lists an ID twice (the count is over all displays).
2. harness/pilot.py:241: a folder whose features hold "yes" is told it was
   "written before pilot-2".
3. tests/unit/test_harness_pilot.py:297-299 and the report's R5 row
   ("a folder of `pilot-1`"): the planted folder is `real_dir`, whose
   manifest says `generator: pilot-2` (it takes `pilot.GENERATOR`) and has
   no `design`. The refusal is by the missing key, which is what a
   pilot-1 folder lacks, so the test holds; the words overstate it.
4. The report (98-99, 167-168): `PILOT_FEATURES` is defined in score/pilot
   and no longer read there; its importers are edit/rebuild, gen/separate
   and tests/unit/test_kit.py.
5. The report's table of gates could add that the catalog gates read
   every kits/*/kit.yaml for labels only, and that every gate's "unit
   tests" reads the pilot kit through test_kit.py.
6. "cut refused: kit cdiscpilot01: ..." names the kit twice (run_cut
   prefixes what `cut` already prefixes).

### F9 (note; for SME-54 and SME-55): what "component" means in the issue

Where: issue #38, "Cutting" ("an exam that holds out a family ... must
take every component of a family") and "Identity" (serious or not,
horizontal or vertical, the data cut, all called "the component");
ADR-033 decision 2 ("Two variants of a family are two tables: a cut may
take one").

What: the ADR reads "component" as the layout axis only, so a cut of
`Out14-3-01` alone is accepted. The issue's title ("one ID per component
or variant ... every component travels together") supports that reading,
and the ADR records it as a decision. Worth one sentence in SME-55's
framing: an exam that holds out a family must name all its variants
itself; `kit cut` does not enforce it.

### F10 (note): new canaries in the pilot folder

Where: harness/runs.py:240-249 (`kit_canaries` draws every line of the
folder's kit.yaml); harness/canary.py:37 (`MIN = 24`).

What: lines such as "design.collects_adverse_events: true" (36
characters) and "design.multiple_arms: true" (26) are now canaries of an
arm R run on the pilot, while STANDARD.md shows the reader "design.randomized
holds". A reader that writes a feature in that YAML form fails its canary
scan. Low risk, and it errs on the safe side; worth knowing before the
paid pilot runs.

## For the pending sections

- PENDING-PLANNING: the lines of the check "planning" from the gate log of
  the final commit: for visible and twin, "HAND01, the control, ...:
  planned outputs: recall 1 of 1 outputs in gold; precision 1 of 1
  outputs planned"; the not_included plant with "recall 0 of 1 ...;
  precision none to judge (no output planned)", "missing: on the axis
  family: tfl-ae-summary" and "produced 0 of 1"; the example "recall 4 of
  4 ...; precision 4 of 6 outputs planned" with "extra: on the axis cut:
  tfl-ae-soc-pt[cut=final], tfl-ae-soc-pt[subset=serious][cut=final]";
  the under-plan "missing: on the axis subset: tfl-ae-soc-pt[subset=serious]";
  and the summary line with "yes" twice. If F1 is fixed by (a), also one
  case where an extra table waits and is counted.
- PENDING-GATE: in place, `specfirst gate read-1b` at the final commit
  (named, with or without uncommitted changes): GATE PASS, ten checks,
  the "unit tests" count with its command; "output identity" with the ten
  `name = variant ID` lines equal to the report's table, "10 of 10 outputs
  say which output they are, in 9 tables ...: yes", the three cut runs,
  "planted, a cut that takes the first alone is refused: yes", "the task of
  the pilot, Out14-3-1-1, is a cut: yes", "states 10 features ...: yes;
  planted, a kit that leaves out design.always: refused (...)"; "pilot"
  and "pilot tests" (P1 to P4 passed, P3 holding `cut` and
  `design.features`). Then the eight clean-clone gates the report names
  (real-3, real-5b, std-2b, std-2d, read-1a, read-1b, read-1c, read-2a),
  each with its commit, GATE PASS and log path. Specifically: std-2d's
  "matrix" and "reproducible" with the same SHA-256 as the last std-2d
  run on main (the strongest evidence that the features moved unchanged,
  F2); std-2b "rebuild" and "P1 of the diff" PASS; read-1a's kits of gen-2a
  with their planning lines (recall 1 of 1, precision 1 of 1 on each) and
  `perfect` unchanged for every kit against read-1a's earlier log (the
  rule of `perfect` changed); read-2a's "arm R, kept dry run" the same on
  every bound part; real-3 and real-5b with P1, grids and efficacy PASS.
  The report should also say whether the arm S pilot report differs from
  main's other than by read-1c's lines of the parts.
- PENDING-VERDICT: one paragraph that agrees with those ends, and the list
  of what is not covered.
- PENDING-REVIEW: this review, pass 1 not signed for F1, then the pass
  that checks the fix, with the commits.
- PENDING-APPROVAL: the base session's approval of ADR-033 with its date,
  of the text as corrected for F1 (decision 4), and the ADR's status line
  saying so.

## Verdict

Not signed (pass 1): F1 (a waiting output that gold does not name is never
counted as planned; ADR-033 decision 4, `scorer.planned`'s docstring and
the report say every waiting output is, and that a build whose plan has an
output more than gold is not perfect). Fix the code or state the limit
with a test, as F1 says. F2 to F10 are notes. Everything else I checked
holds: items 1, 2, 3 and 5 of the issue are in the code; the ten features
are main's ten, names and values; nothing binds kit.yaml's bytes;
PLAN.md, standard/ and the frozen versions are unchanged; the changed
files are ASCII with LF and hold no credential, address or user path.

2026-12-07, reviewer: a fresh context.

## Pass 2

- Commit reviewed: `c8f0ddd` ("read-1b, read-1c: the findings of review
  pass 1; ADR-033 approved") against `b339de6`. `git diff --stat b339de6
  c8f0ddd`: 18 files, 1058 insertions, 60 deletions, the two review files
  among them. The worktree is at `c8f0ddd`; this file equals its committed
  pass 1 before this section. score/attribute.py and
  tests/unit/test_score_parts.py change for read-1c only (a grep of their
  diff for plan, outputid, variant, features finds nothing).
- Reviewer: a fresh context (the reviewer of pass 1)
- Date: 2026-12-07

### What I checked and how

- Read `git diff b339de6 c8f0ddd` of every file but the two review files
  and read-1c.md: cli.py, edit/rebuild.py, gen/separate.py,
  harness/pilot.py, kit.py, score/pilot.py, score/scorer.py, ADR-033,
  docs/reports/read-1b.md, docs/state/read.md, and the tests of
  test_kit.py, test_harness_pilot.py, test_score_hand.py.
- ADR-033's approval. The file at `c8f0ddd` has 346 lines, SHA-256
  `1972cee3...`. With its two approval edits taken back (the two lines
  "Approved 2026-12-07 ... base session." under the status, and "For the
  owner" back to "Nothing to approve: ...") it has 343 lines and SHA-256
  `433aab9164af1cbb0715349f92a852447e55aa81e0f13289db5991c480306ec9`, the
  text the base session approved. So the committed ADR is the approved
  text plus the approval lines, nothing else.
- Hard rules on the fix: `git diff --stat b339de6 c8f0ddd -- PLAN.md
  standard/ kits/` prints nothing; the 18 blobs at `c8f0ddd` have no byte
  above 127 and no CR ("scanned 18 files", none flagged); a grep of the
  added lines for addresses, user folders and token patterns matches only
  the words of the two review files that describe such a grep.
- `git grep PILOT_FEATURES c8f0ddd -- src tests`: score/pilot.py (the
  view and its docstring) and tests/unit/test_kit.py only.
- Light probes (probe2.py, from a fresh `wsl ... bash x.sh` that sources
  only scripts/env.sh; no pytest, no build, no gate):

      kit assemble: --outputs is an option of `kit cut` only
      exit 2
      kit lock: --outputs is an option of `kit cut` only
      exit 2
      kit cdiscpilot01: cut refused: name the outputs the cut takes (--outputs ID...)
      exit 1
      kit cdiscpilot01: cut refused: tfl-vitals-by-visit is one table in 2 components: the cut takes Out14-3-3-1a and leaves Out14-3-3-1b; take every component or none
      exit 1
      == F7: a top-level features
      refused: ['features: the features of the design stand under design.features (ADR-033, decision 3)']
      == F1: a waiting output gold does not name
      planned: {'Out_AESUM': 'tfl-ae-summary'}
      == F5: gate.identity on a misspelt family (as the new test plants it)
      identity: False
      ['kit cdiscpilot01: 10 of 10 outputs say which output they are, in 9 tables; no two are one output, and every family is a table family of specfirst-m1@3 or custom: NO (unknown: tfl-ae-sumary)']
      identity on the real kit: True

  (`assemble` and `lock` were given a kit that does not exist, so a
  refusal that failed could not have touched the pilot kit.)
- Not run: the changed unit test files, the suite and the gates; they are
  the coordinating session's queued job (/root/scratch-score/check2.log)
  and the clean-clone gates. I never ran `eval "$(python -m
  specfirst.paths)"`; git ran as Windows git only.

### The findings of pass 1

- F1: resolved, by remedy (b). ADR-033 decision 4 states the limit ("an
  output that waits (ADR-014) is planned when gold has it; one that gold
  does not have is not counted at all, neither planned nor more"), which
  also settles the waiting `tfl.output.include` and the unit-named ID;
  `planned`'s docstring says the same; the report lists it under
  "Limits"; `assert scorer.planned(waits, {}) == {}` holds it (a build
  with a waiting `output:Out_VS` and no layout, nothing known). The
  approved ADR text is the corrected one (above).
- F2: resolved. test_kit.py holds `kit.features` equal to the ten names,
  each true, as a literal beside the comparison with the view.
- F3: resolved in the code: `pilot_vector` and `pilot_matrix` call
  `scorepilot.features(root)`; no module of src reads `PILOT_FEATURES`.
  Two docs still say the old thing (G1).
- F4: resolved as a rule: ADR-033 decision 3 says the change that makes a
  catalog with more features the default states them in the kit too.
- F5: resolved. `test_the_identity_check_fails_on_a_family_the_catalog_does_not_have`
  plants the misspelt family in the parsed kit, patches `load_kit` (which
  `gate.identity`, `run_cut` and `pilot.features` all reach through the
  module) and matches the line ending "NO (unknown: tfl-ae-sumary)": the
  plant under test (probe above). `test_the_planning_check_fails_on_outputs_paired_by_their_family`
  patches `outputid.plan` with a pairing by family; HAND01's control and
  its not_included plant still pass under it (one family each side, or
  none), so the False comes from the example and the under-plan (G5 on
  how the test says so). `test_the_pilot_folder_is_refused_when_the_kit_cannot_be_cut_for_its_output`
  plants `OUTPUT` as one vital signs component ("leaves Out14-3-3-1b") and
  as Out14-1-1 ("Out14-1-1 tfl-demographics: the task of the pilot is the
  one output of"); both refusals come before the fetch cache is read
  (harness/pilot.py:138-158).
- F6: resolved: `cut` refuses no outputs, the CLI refuses `--outputs` with
  `assemble` and `lock` (exit 2), and the test holds the empty cut's line.
- F7: resolved: `parse_kit` refuses a top-level `features`, and the test
  now expects the refusal.
- F8: items 1, 2, 3 and 4 resolved (kit.py's "listed twice (by two
  reporting events, or twice by one)"; `features_of`'s message; the
  pilot-1 plant is now a copy with `kit: 1`, `generator: pilot-1` and no
  `design`; the report's paragraph on the callers). Item 5 is half done
  (G4). Item 6 is fixed in the code, but the report still quotes the old
  output (G2).
- F9: resolved: SME-55 in ADR-033 "For the owner" carries the sentence on
  `component`.
- F10: resolved for this part: the report's "Limits" names it; the base
  session passes it to issue #44.

### New findings

#### G1 (should fix; docs, the approved ADR): two sentences still say the rebuild and the matrix read `PILOT_FEATURES`

Where: docs/decisions/ADR-033.md:125-127 ("`PILOT_FEATURES` stays as a view
of the kit's file for the callers that import it (the pilot's vector of the
rebuild, std-2b, and its matrices, issue #30 and std-2d): they read the same
ten values from the kit") and 299-300 ("`std-2b` and `std-2d`, whose
rebuild and matrix of the pilot read the features through
`PILOT_FEATURES`"); docs/reports/read-1b.md:159 (std-2b: "`pilot_vector`
reads the features through `PILOT_FEATURES`").

What: since F3's fix both call `score.pilot.features(root)`, and nothing
in src imports the view. The decision does not change, only its
description. Fix: "they call `features(root)` with their own root;
`PILOT_FEATURES` stays as a view of the kit of this checkout for a caller
without a root" in the ADR, and the same in the report's row. The ADR's
approved text changes by these words: tell the base session.

#### G2 (should fix; R8): the report quotes output the code no longer prints

Where: docs/reports/read-1b.md:66 and 73.

What: "kit cdiscpilot01: cut refused: kit cdiscpilot01: ..." is the output
of `b339de6`; at `c8f0ddd` the line is "kit cdiscpilot01: cut refused:
tfl-vitals-by-visit is one table ..." (probe above), and likewise for
Out14-9-9. Fix: run the five commands again and quote them, with the cut
of no outputs and the refusal of `--outputs` with `lock` beside them.

#### G3 (should fix; docs, R5): the report's table of planted defects is from pass 1

Where: docs/reports/read-1b.md:131-140.

What: the row "The features" says "the features at the top of the
manifest (not read)"; they are now refused. The table has no row for the
plants of the fixes: the cut of no outputs; `--outputs` with another
action; the misspelt family that fails the gate's check "output
identity"; the pairing by family that fails the check "planning"; the two
refusals of `harness.pilot.write`; the limit of F1 held by
`scorer.planned(waits, {}) == {}`. Fix: update the row and add those.

#### G4 (should fix; docs): the sentence on the gates of the catalog

Where: docs/reports/read-1b.md:164-166.

What: the gates that read every kits/*/kit.yaml do so through the check
"frozen" (`compile.gate.frozen_check` -> `versions.frozen_problems` ->
`kits_named`), which catalog-2a, catalog-2b and std-2c1 have and std-1
does not; and `versions.kit_labels` reads a top-level `catalog` and
`house`, not `standard` (the pilot kit has neither, so it names no label
there). Fix: "The gates catalog-2a, catalog-2b and std-2c1 (check
"frozen") read only a top-level `catalog` and `house` of each kit.yaml
(`compile/versions.py`, `kit_labels`), which the pilot kit does not have
and this change does not add."

#### G5 (note; R5): the planning plant is held by its result only

Where: tests/unit/test_score_hand.py, `test_the_planning_check_fails_on_outputs_paired_by_their_family`.

What: it asserts `gate.planning(...) is False` and nothing about which
part said NO. By the reading above it is the example and the under-plan;
asserting the last line ("...: NO; planted, ...: NO") would make the test
say so, as the identity test does.

### For the pending sections

As pass 1 lists them, with two changes: PENDING-APPROVAL is filled (the
approval lines of ADR-033 and the report's header); and the unit test
count of PENDING-GATE must include the new and changed tests of this
commit (the three plants of F5, the literal of F2, the limit of F1, the
refusals of F6 and F7, the pilot-1 plant of F8), each passed.

### Verdict, pass 2

Signed on conditions: before the merge G1 to G4 are fixed in the docs
(G1 in ADR-033 with the base session told, since it changes words of the
approved text and no decision), and the pending sections are filled from
the queued check job and the clean-clone gates as pass 1 and this pass
list. The code is right: F1 to F10 are resolved as above, every fix I
could construct a case for behaves as its test says, and PLAN.md,
standard/ and kits/ are unchanged by the fix. G5 is a note. This signature
does not cover the queued unit tests or the clean-clone gates, which had
not run when it was written.

2026-12-07, reviewer: a fresh context.

## Pass 3

- Commits reviewed: `d55fd4e` (main `d386251`, std-3, merged in),
  `790cfc5` (main `9d41fad`, read-2c, merged in) and `66a3fe7` (the edit
  loop reads `features(root)`; the test of ADR-033 decision 3; the
  report), on `507f8e3`. `git diff --shortstat 507f8e3 66a3fe7`: 47
  files, 15429 insertions, 30 deletions, nearly all of them main's;
  `66a3fe7` alone: 3 files, 47 insertions, 7 deletions. The worktree is at
  `66a3fe7` and clean; this file equals its committed text before this
  section. The merge base of `507f8e3` and `9d41fad` is `13681a1`.
- Reviewer: a fresh context
- Date: 2026-12-08

### What I checked and how

Git ran as Windows git only. Nothing was built, tested or gated, and I
never ran `eval "$(python -m specfirst.paths)"`.

1. The change of loop.py. Read `git show 66a3fe7`; edit/loop.py:321-345
   (`known_records`), 410-415 (`decisions_view`), 481-493 (`_study`),
   657-715 (`_finish`, `main`); score/pilot.py:229-272 (`features`,
   `_KitFeatures`); edit/rebuild.py:1154-1197 (`pilot_vector`, `study`);
   cli.py:406 and 455-459; compile/house.py:423-436. `known_records` has
   one caller, `decisions_view`, whose one caller is `_finish`, reached
   from `main` with the root the CLI passes (`repo_root()`, cli.py:406);
   the gate std-3 reaches it through scripts/edit_demo.sh, which runs
   `specfirst edit cdiscpilot01` in processes of its own. The view gave
   `features(repo_root())`; the call now reads the kit of the same `root`
   whose kits/cdiscpilot01/gold/decisions/safety.jsonl the function reads
   two lines below, and from which `_study` -> `rebuild.study` ->
   `pilot_vector(machine, root)` already read the study's vector. For
   every caller in the repository `root` is `repo_root()` of the same
   process, so the value is the same ten features as before; only a root
   other than the working checkout changes, where the house defaults and
   the records used to come from two kits. The value is now a dict, the
   type `houses.default_decisions` declares, read the same way. The error
   on a kit that states no features does not change: `PilotError`
   (score/pilot.py:235-237), raised first by `pilot_vector` inside
   `rebuild.study`, which `_study` calls before `known_records` can run;
   before the change the view raised the same error later, and only when
   a default by design was evaluated. The view's cache per process is no
   longer on this path: one `load_kit` more per Decisions view. No test
   reaches the changed branch (H2); H5 is a note on that error.
2. The test. tests/unit/test_kit.py:584-590;
   `git show 790cfc5:src/specfirst/edit/loop.py` (lines 331 and 333 name
   `PILOT_FEATURES`); `git grep -n PILOT_FEATURES 790cfc5 -- src`
   (loop.py and score/pilot.py); at `66a3fe7` a grep of src/, tests/ and
   scripts/ finds score/pilot.py and test_kit.py only. On `790cfc5` with
   the test the list is `['edit/loop.py']` and the assert stands at line
   590, as the report quotes; at `66a3fe7` it is empty. `rglob("*.py")`
   does not take the `.pyc` files of `__pycache__`. It reads 138 files,
   2.8 MB (`find src/specfirst -name "*.py" | wc`), once per run of the
   unit suite, after the test has loaded the kit and the catalog;
   tests/pilot/test_pilot.py:302 already reads every .py of src/ and
   tests/. Acceptable. What it holds and what it does not: H4.
3. CLAUDE.md. `git diff --word-diff=plain` of CLAUDE.md for
   `9d41fad..66a3fe7`, `507f8e3..66a3fe7`, `d386251..d55fd4e`,
   `507f8e3..d55fd4e` and `d55fd4e..790cfc5`. Against main `9d41fad` the
   only changes are this track's: "(those of section 9.5, then the three
   of the parts of an output)", the sentence of the build score (the plan
   and the parts, read-1b, read-1c), `specfirst kit cut <kit> --outputs
   ID...` in the list of the kit commands, and the `kit cut` sentence
   before `smefacts`. Against `507f8e3` the only changes are main's:
   std-3's "the diff says whether every change was predicted ... and a
   custom one" after "(std-2b, ADR-026)", and read-2c's sentence of
   `specfirst run api|round|replay|workflow` after "SPECFIRST_RUNS)". Each
   merge added exactly the other side's text. Both sides are kept, word
   for word.
4. docs/lessons.md. `git diff 507f8e3 66a3fe7` and `git diff 9d41fad
   66a3fe7` of the file; the SHA-256 of each row compared by script.
   Rows 99 to 106 are main's of `9d41fad`, byte for byte; rows 107, 108
   and 109 are this track's 99, 100 and 101 of `507f8e3` after the
   number; against main the file only adds the three rows. A grep of
   docs/, src/, tests/, scripts/, .claude/, CLAUDE.md and PLAN.md for
   lesson numbers 90 to 119: the only reference to this track's lessons is
   read-1c.review.md:107, "lesson 107" (the column pass: right). It said
   "lesson 93" at `507f8e3`, stale since the merge of ops-1 had moved the
   lesson to 99; `d55fd4e` made it 104 and `790cfc5` 107. The other hits
   are main's own (std-3.md and std-3.review.md: 99 to 103;
   tests/unit/test_edit.py:264, "lesson 100", std-3's custom record) and
   right as they stand.
5. The files git merged. For every file either merge touched, the
   changed lines of one side (`git diff 13681a1 507f8e3`, `git diff
   13681a1 9d41fad`) compared, as a SHA-256 of the -/+ lines, with the
   diff of the other parent to `66a3fe7`. All equal, except CLAUDE.md and
   docs/lessons.md (items 3 and 4), the three files of `66a3fe7`, and
   read-1c.review.md (the reference). So gates.py has this track's read-1b
   and read-1c and main's std-3 (gates.py:1464-1477) and read-2c
   (1706-1737), with their helpers (`_edit_demo_run` 880, `_api` 1148);
   rebuild.py's `pilot_vector` calls `scorepilot.features(root)` (1170)
   beside std-3's changes; docs/state/read.md keeps this track's section
   (406) and read-2c's (505). The modules from main that read what this
   track changed: edit/loop.py (`PILOT_FEATURES`, fixed by `66a3fe7`);
   edit/rebuild.py (`pilot_vector`; `kitscore.case`, which now also reads
   `outputs_of(kit.manifest)`, for a generated kit's folder);
   harness/api.py `score` (`kits.case`, `scorer.run`, `report.lines`: the
   build score with the plan and the parts). The calls read-2c makes fit
   this track's signatures (`git diff 13681a1 507f8e3 --
   src/specfirst/score/kit.py` adds `outputs` to the case, read by
   `outputs_of`, and changes no signature; `scorer.run` takes `arm`,
   `asked` and `unmapped` as before).
   harness/apigate.py reads the pilot's gold decision files, which this
   track leaves as they are (`git diff --stat 13681a1 507f8e3 -- kits/`:
   kits/cdiscpilot01/kit.yaml and kits/README.md), and writes the kits of
   the gate seed with `score.gate.write_kits`, unchanged. edit/page.py and
   score/candidate.py read nothing of this track. read-2c's gate scores an
   answered run: H1.
6. The report. docs/reports/read-1b.md:118-146 and 188-224 against the
   code and `git show 66a3fe7`. The paragraph says what the code does:
   "two lines and a comment" (an import, an assignment, two lines of
   comment); the rest of loop.py is std's (`git log 13681a1..507f8e3 --
   src/specfirst/edit/loop.py` is empty); the test as written. The table
   has twelve rows, so "Twelve gates" holds; five say Yes (real-3,
   real-5b, std-2b, std-2d, std-3), and with read-1a, read-1b, read-1c and
   read-2a that is "Nine gates". The row std-3 is right: the gate reads
   kit.yaml through `rebuild.study` (`load_kit(root, PILOT).standard`,
   `pilot_vector`) and now through `known_records`. The quoted blocks: H3.
7. Hard rules. `git diff --stat 507f8e3 66a3fe7 -- PLAN.md standard/
   kits/` prints nothing, and ADR-033 is not touched (the changed ADRs are
   main's 010, 028, 037). The files of `66a3fe7`, CLAUDE.md,
   docs/lessons.md and read-1c.review.md have no byte above 127 and no CR.
   The added lines of `66a3fe7` hold no user folder, address or token;
   the one path, /mnt/d/trial_work/specfirst-score in the quoted pytest
   line, names no user.

### New findings

#### H1 (should fix; the gate list): read-2c's gate now scores a run with this track's scorer

Where: src/specfirst/harness/api.py:899-919 (`score`: `kits.case`,
`scorer.run`, `report.lines`); harness/apigate.py:405-420 (check "round":
`api.score` on kit 4 of the gate seed, prints `scored[:6]`, holds that
`scored[0]` starts with neither "failed" nor "problem");
docs/reports/read-1b.md:209-212; ADR-033 "Consequences" (lines 297-302).

What: the report runs again "the gates of this track that score the pilot
or a generated kit with the changed scorer". Since `790cfc5` read-2c is
one: its check "round" scores an answered run with the plan and the parts
of this track, and its logs in docs/reports/read-2c*.gate.log were made
with main's scorer. No unit test of read-2c scores an answered run
(tests/unit/test_api.py:536 and 635 score failed runs, which never reach
the scorer). The six lines the check prints are the reading score
(read-2c.merged.gate.log:187-192), which this track does not change, and
read-1a's check "kits of gen-2a" scores the same ten kits with the same
scorer, so the risk is small; but the list should say so. Fix: add
read-2c to the gates of the final commit (ten), with the base session's
answer as for std-3, or say under the list why it need not run (the
reasons above). ADR-033's list predates both merges; it need not change
while the report carries the list.

#### H2 (note; R5): no test runs the changed line; the gate std-3 is its only run

Where: docs/reports/read-1b.md:136-146; tests/unit/test_edit.py;
tests/edit/test_edit_loop.py:63; tests/edit/test_edit_reading.py:41 and
67-68; docs/reports/std-3.gate.log:239-250.

What: the 175 tests quoted pass, but none calls `known_records` on the
pilot: test_edit.py never builds the pilot's study, test_edit_loop.py runs
the loop on SEP01, and test_edit_reading.py (marker `evidence`, not in the
quoted run) reads the pilot through `rebuild.study` and `reach_of`, not
the Decisions view. "The tests of the files this change and std-3 touch"
also leaves out std-3's tests/edit/. The static test is the R5 check of
decision 3; the value is checked by the gate std-3 only, and that check
can be sharp. Of what the loop reads on the pilot, this track changes
kit.yaml (new keys), kit.py (the parser), gen/separate.py and
edit/rebuild.py (`features(root)`); nothing of src/, scripts/, kits/ or
standard/ changed between std-3's gated commit `156596f` and `d386251`
(`git diff --stat 156596f d386251 -- src/ scripts/ kits/ standard/`
prints nothing), and no file of the demo holds a hash of kit.yaml. So the
clean-clone std-3 log of the final commit should print, for every file of
the demo folder, the SHA-256 of std-3.gate.log:239-250 (decisions.view.json
`39afd4f8...`, index.html `cf9cd8ed...`). Suggest the report compares
them and explains any that differ.

#### H3 (note; R8, lesson 102): the quoted blocks are excerpts and name no log

Where: docs/reports/read-1b.md:128-134 and 140-143; line 123.

What: with `-q` pytest also prints a progress line and, on a failure,
the rules "FAILURES" and "short test summary info"; neither block shows
them, so both are cut from longer output, and neither names the log it
was cut from, which lesson 102 asks for. The first block has the line
"Left contains one more item: 'edit/loop.py'" above the `--tb=line`
line; whether pytest 9.2 prints it with `--tb=line` I could not check
without running pytest. The commands carry runs of five blanks where
continuation lines were joined. The facts the blocks state hold by the
code (item 2). Fix: mark them as excerpts and name the scratch log, or
quote the whole output. Line 123, "catalog-4d changes `edited_record`
and `custom_record` there", states a plan of another track as done
(track/catalog4 has no commit to edit/loop.py but its merge of std-3,
`277106f`): "will change", with its source.

#### H4 (note): what the test holds

Where: tests/unit/test_kit.py:584-590.

What: (a) It holds the name, not a read: a comment or docstring that
names `PILOT_FEATURES` in another module fails it. That is stricter than
decision 3 ("no module of src/ reads it") and safe, since such a failure
is loud and names its file; the comment above the test says "reads"
where the test holds "names". (b) It cannot see a module that reads the
kit of the checkout without the name, by `features(repo_root())` or
`pilot._KitFeatures()`; today every call of `features(` in src/ passes
`root` or `machine.root`, the view itself (score/pilot.py:259) excepted.
(c) It sits in the middle of the kit's test: when it fails, the two
`feature_problems` refusals after it are not run, and the failure carries
the name of the kit test. A test of its own, named after decision 3,
would say what failed. None of this needs a change for this part.

#### H5 (note; not of this commit): a pilot kit without features ends `specfirst edit` and `specfirst rebuild` with a traceback

Where: src/specfirst/score/pilot.py:102 (`PilotError(RuntimeError)`) and
235-237; edit/loop.py:713; edit/rebuild.py:1368.

What: `loop.main` turns `EditError`, `RebuildError`, `KitError`,
`OSError`, `ValueError` and `KeyError` into "edit: FAIL (...)", and
`rebuild.main` the same list without `EditError` into "rebuild: FAIL
(...)"; `PilotError` is none of them. A
pilot kit that states no `design.features` therefore ends both commands
with a traceback from `pilot_vector`, as it did before `66a3fe7` (item
1). The pilot kit states its features, so nothing fails today. A
follow-up can add `PilotError` to both lists.

### For the pending sections

As passes 1 and 2 list them, and: the gate std-3 on a clean clone of the
final commit, with the comparison of H2; read-2c as H1 settles it; the
unit test count of PENDING-GATE includes the test of decision 3; "The
review" (read-1b.md:249-262) names pass 3 and what became of H1 to H4.

### Verdict, pass 3

Signed on one condition: H1, that the report either adds read-2c to the
gates of the final commit, with the base session's answer, or says why
it need not run. The change of loop.py is right: `features(root)` reads
the kit of the root whose records the function reads, gives every caller
in the repository the ten values the view gave, and changes no error.
The test holds decision 3 and fails on std-3's `loop.py` as quoted. Both
merges keep both sides: CLAUDE.md word for word; lessons 99 to 106 as
main's and this track's three as 107 to 109, text unchanged, with the one
reference; every file git merged as the union of the two sides' changes.
H2 to H5 are notes. The signature covers the code and the documents at
`66a3fe7`; it does not cover the unit suite on this commit or the
clean-clone gates, which have not run.

2026-12-08, reviewer: a fresh context.
