# Review of read-1d (issue #47, ADR-039)

Reviewer: a fresh-context session (rule R7). Correctness only, no style.

Commit reviewed: 7783b0d206d96bb5c32ff0b513a55fc8678700d2 (branch
track/rounds). The work package is `git diff origin/main fa03091` (main
merged in as 3bc4d50); 7783b0d adds only the change of
tests/unit/test_progress.py that the coordinating session approved. The
report docs/reports/read-1d.md is an uncommitted draft (its clean-clone
section is empty). docs/state/read.md has uncommitted changes in the
worktree; I read its committed text only.

Read: issue #47; ADR-039; the amendment at the end of ADR-016; CLAUDE.md
(the `round` line, the rules); docs/rounds/README.md; the diff
origin/main..fa03091 (rounds.py, roundcheck.py, roundgate.py, the gate
read-1d in gates.py, the `round` parser in cli.py, schemas.py,
round.schema.json and its examples, test_rounds.py, test_schemas.py,
scripts/pushcheck-allow.txt, lessons 119 to 122, the section "rounds" of
docs/state/read.md); the diff fa03091..7783b0d; the draft report; and the
context it relies on: harness/canary.py, harness/runs.py (`kit_canaries`),
harness/units.py (selection, adapter, model, pairing), harness/api.py (the
record of an API run, `call`, `no_score`), gen/kits.py (manifest,
`kit_seed`, the outputs of a kit), gen/rng.py (`seed_sha256`),
score/build.py (`extra_outputs`), roundfiles.py (site-1's reader).

## Commands and output

All under WSL in /mnt/d/trial_work/specfirst-rounds after
`. scripts/env.sh`, HEAD 7783b0d; probe output under /tmp/rv-read1d only.
My probes are in <scratch>/review/ (hist.py, hist2.py, nom.sh, content.py,
light.sh). No kit was written and no run made: I ran no heavy test and no
gate check; the full test_rounds.py and the three new checks of the gate
are the report's run on 194902e.

Light tests by node ID (never `-k`, lesson 119):

```text
$ python -m pytest -q -p no:cacheprovider \
    tests/unit/test_rounds.py::test_a_freeze_tag_of_the_form_of_a_kit_id_is_refused_without_its_kit \
    tests/unit/test_rounds.py::test_a_cli_run_that_did_not_pass_has_the_first_kind_that_holds \
    tests/unit/test_rounds.py::test_a_spread_needs_five_kits_and_is_in_whole_percent \
    tests/unit/test_rounds.py::test_what_a_selection_gives_by_design \
    tests/unit/test_rounds.py::test_where_answers_came_from_and_what_calls_were_made \
    tests/unit/test_rounds.py::test_a_canary_piece_with_a_blank_at_its_edge_is_found \
    tests/unit/test_rounds.py::test_the_history_holds_every_round_file_written_once \
    tests/unit/test_rounds.py::test_the_checkout_holds_no_round_file_that_fails \
    tests/unit/test_schemas.py \
    tests/unit/test_progress.py::test_a_round_file_that_does_not_fit_its_place_is_refused \
    tests/unit/test_progress.py::test_the_round_sessions_content_check_refuses_these_first_by_its_own_words \
    tests/unit/test_progress.py::test_a_round_of_a_unit_with_no_row_stops_the_build
183 passed in 66.89s (0:01:06)
```

History probe (`python <scratch>/review/hist.py`): each case a repository
of its own under /tmp/rv-read1d/hist, `roundcheck.history_problems` on it
(git 2.43.0):

```text
== 0 both add, merge -s ours: ['docs/rounds/tfl-ae-summary/round-004.json: added
   with 2 contents; ...', 'docs/rounds/tfl-ae-summary/round-004.json: changed in
   a629c39a7edb; ...']
== 1 side changes and restores: ['.../round-001.json: changed in 2b2326b42d7e; ...',
   '.../round-001.json: changed in d295b7f92f5f; ...']
== 2 side adds then deletes: ['.../round-002.json: deleted in 9c336ba93a05; ...']
== 3 main changes, merge restores side's content: ['.../round-001.json: changed in
   13efc0a59915; ...', '.../round-001.json: changed in 6a9ee0d1b712; ...']
```

(1: a side branch changes a round file and changes it back, then is
merged; 2: a side branch adds a round file and deletes it; 3: main changes
a round file and the merge takes the side's content back.)

The same `git log` without `-m` (`bash <scratch>/review/nom.sh`) shows
none of these: on each repository it lists only the first addition of
main, because without `-m` git prunes the side branches (history
simplification); with `-m` it lists every change above.

`python <scratch>/review/hist2.py`:

```text
evil merge: ['docs/rounds/tfl-ae-summary/round-001.json: changed in 75aa989d0c81; a round file is written once']
  the same log without -m: 0
a deleted round file in a folder git quotes: []
  git's raw lines: ['"docs/rounds/a\\"b/round-001.json"', '"docs/rounds/a\\"b/round-001.json"']
```

Content probe (`python <scratch>/review/content.py`) on the valid
instances of standard/schemas/examples/round.examples.json. `<K>` stands
for a string of the form of a generated kit ID that the probe makes from
the generator's alphabet (no kit's ID); the probe prints `<K>` in its
place and says whether a problem line holds it:

```text
examples: valid 3 invalid 15
baseline dev example: []
-- (a) kind planted: 3 problems; a problem repeats the planted string: True
    schema: kind: breaks `enum`
    kind: the unit is a table_family, not <K>
    kind (value): refused, a string of the form of a kit ID
-- (b) a ceiling key planted, 2 kits, dev: 3 problems; a problem repeats the planted string: True
    schema: ceiling: breaks `enum`
    ceiling/<K>/kits: 2, in a round of kits outside train: the counts of fewer than 5 kits (ADR-016, decision 4)
    ceiling (key): refused, a string of the form of a kit ID
-- (c) name_problems, unit planted: 1 problems; a problem repeats the planted string: True
    docs/rounds/tfl-ae-summary/round-001.json: in the folder of tfl-ae-summary, a record of <K>
-- (c2) name_problems, folder planted: 1 problems; a problem repeats the planted string: True
    docs/rounds/<K>/round-001.json: in the folder of <K>, a record of tfl-ae-summary
(d) decision IDs: 45 ; of them in the closed lists or schema words: []
(e) models outside the schema's pattern: []
    failure kinds outside the counts pattern: []
    selections outside the pattern: []
(f) conditions a list: 3 problems
(f) unit a list: raises TypeError: unhashable type: 'list'
(f) kits a list: 1 problems
(f) a selection an object: raises TypeError: unhashable type: 'dict'
(f) lines an object: raises AttributeError: 'str' object has no attribute 'get'
(g) pilot_p2 holding keys the schema does not name: []
(h) freeze tag = a decision ID: ['conditions/freeze (value): refused, a decision ID']
(h) freeze tag = x- and a decision ID: []
(i) content_problems of the record put directly in docs/rounds/: ['conditions/freeze (value): refused, a string of the form of a kit ID']
-- (i) committed_problems of that root: 0 problems; a problem repeats the planted string: False
```

(g): the dev example with `ceiling.C.pilot_p2 = {"values": {"right": 1,
"of": 1}, "cells_twin": {"right": 3, "of": 7}, "usd": 1.5, "kits": 1,
"tfl-ae-summary": 2}`. (i): a git repository under /tmp/rv-read1d/root
with `standard/` linked to the worktree's, the honest train example
committed as docs/rounds/tfl-ae-summary/round-001.json, and the sealed
example with the freeze tag `<K>` committed as docs/rounds/round-009.json.

## What holds

- Privacy rests on the closed lists, and they hold. Every key and string
  value of a record is walked (`roundcheck.walk`); a string passes only as
  a schema key or enum, a label of a closed list, a hash or the commit of
  the checkout (strict) or of the record's own conditions (committed), or
  the version; everything else is refused, whatever it is. The schema pins
  every string place (enums for arm, stage, condition, adapter, split,
  kind, class, ceiling and part keys; patterns for the rest) and
  `_place_problems` holds the selection, model, failure kinds, archetype,
  unit, catalog and house to their own list. No decision ID is a word of
  the closed lists or of the schema (probe d), so a decision ID is refused
  anywhere, beside a class or not. The models, failure kinds and
  selections of the code all fit the schema's patterns (probe e).
- The strings the writer copies from its input (model, selection, the
  archetype and split of a kit, an API run's failure kind, arm, stage,
  condition, adapter) all pass the same walk; the plants in a run's record
  and in a kit's kit.yaml are the real case. The only free strings are the
  freeze tag and, in a committed record, the hashes (see N4); ADR-039
  decisions 7 and 8 say so.
- The check runs before every write: `rounds.write` checks the record with
  the secrets of every kit folder the round names, and opens the file with
  `x` only after it passes; an existing file is refused before anything is
  written. Into the checkout only on a tree that is its commit outside
  docs/rounds/.
- One split per record (refused in `make` for the runs past
  `kit_differs`, and by `split_problems`); a sealed round and only it
  names its freeze tag (in `make` and in the check); a dev, test or sealed
  line or ceiling of 1 to 4 kits is refused (`few_kits`), the ceiling
  planted in the unit test. The freeze tag is held to the schema's pattern
  and to every kind, and to the form of a kit ID with no kit given.
- History: change, deletion, rename (as a deletion) and a path added
  twice are found; merges are read against each parent; a side branch
  that changes a file and changes it back, or adds and deletes one, and a
  merge that alone changes a round file are found too (probes above).
- Counts: one line per pairing key (selection, arm, stage, condition,
  adapter or `none`, model); left out in ADR-039's order; failed runs
  counted per line by kind, never scored; `given` out of `reading`, null
  for docs; spread only from five kits, whole percent half up from exact
  fractions; gap only when every kit of the line has a ceiling run, null
  for arm C; provenance by `provenance.source` (dict or string), anything
  else `unknown`, never fresh, `id` never read; API calls `live`,
  `stored` (read-2c's `replayed`), `retries`; `replay_only` when no scored
  run of arm R is fresh.
- R4: no clock and no unseeded randomness reach the record; lines sorted
  by their key, keys sorted, runs read in sorted order, shares exact; the
  gate shows the same bytes made again.
- The change of 7783b0d to tests/unit/test_progress.py: site's own reading
  stays tested behind `roundfiles.kit_id_problems` with its own words;
  the reading main runs must refuse each planted record too; the new test
  pins this check's words for the four records that it now refuses first;
  every planted record is still refused. No finding. (The build test now
  accepts either message by an alternation; the new test pins which one
  comes for that record.)

## Findings

F1. Blocking. Problem lines repeat the string they refuse, against
ADR-039 decision 7 ("No problem it reports repeats the string it
refuses") and lesson 120:

- src/specfirst/score/roundcheck.py:279-281: `kind: the unit is a
  {kind}, not {record['kind']}` prints the record's `kind` (probe a).
- roundcheck.py:314-321 (`few_kits`): `ceiling/{stage}/kits` prints a
  ceiling key as it is; the walk shows the same key as `?` (probe b).
- roundcheck.py:406-411 (`name_problems`): prints `record['unit']` and
  `record['round']` (probe c), and the folder name (probe c2);
  `committed_problems` (:464, :469) and `history_problems` (:448-450)
  prefix every problem with the path, whose folder is never held to the
  closed lists.

Failing input: a committed record whose `kind`, a ceiling key or `unit`
is a kit ID, or a record in a folder named by one; `specfirst round
check`, the gate's log and site's `roundfiles.parse` (whose RoundError
carries these lines into the build's log) print the kit ID. The writer
itself never sets these from its input, so this reaches committed records
and the readers of `content_problems`, which is where the check is the
only guard. test_no_problem_repeats_what_it_refuses plants keys and
values elsewhere and misses these places. Fix: print fixed words (`kind:
not the kind of the unit in the catalog`; `the record names another unit`
or `another round`); show a ceiling key and a folder that are not in the
closed lists as `?` (`shown_of`); add kind, a ceiling key, the unit and a
folder name to that test. The draft report's "No problem repeats the
string it refuses" holds after the fix.

F2. Blocking. `ceiling.<stage>.pilot_p2` is `{"type": ["null",
"object"]}` (standard/schemas/round.schema.json:65): any keys, any
nesting. ADR-039 decision 2 says the schema is strict, "no key the
schema does not name, anywhere", and decision 6 says each place left
empty is "typed in round@0 so that filling it does not change the
schema"; every other such place (parts, verdicts, planning, review,
uncompared, reference, seen) is typed, this one is not. Failing input:
probe g, a dev record whose pilot_p2 holds `values`, `cells_twin`,
`usd: 1.5`, `kits: 1` and a unit name as a key: `content_problems`
gives `[]` (the walk lets keys of the lists through, and a float under
any key `usd`). Typing it later needs an ADR. Fix: type it now as the
issue describes it (#47 item 6, "the gold decisions' own reproduction
share"): `null` or a `ratio` `{right, of}` (or a closed object of named
counts), and add an invalid example with a key outside it.

F3. Blocking. `specfirst round check` does not read every committed file
of docs/rounds/. `committed_problems` reads `base.glob("*/*")`
(roundcheck.py:459), so a file directly in docs/rounds/ (other than
README.md) is held to nothing: not its name, not the schema, not the
content check. ADR-039 decision 8: "hold every file of `docs/rounds/` to
its name". Failing input: probe i, a sealed record with a freeze tag of
the form of a kit ID committed as docs/rounds/round-009.json:
`content_problems` refuses it, `committed_problems` of that repository
gives 0 problems (its history passes too: one addition). Site's reader
skips the same file as a note (`roundfiles.is_note`, written to match
this glob), so nothing reads it. A file one level deeper is reported only
as an OSError whose text holds the absolute host path. Rule R5 is not met
for this half of the gate check "rounds frozen": it runs
`committed_problems` on the checkout, which holds no round file, and so
does test_the_checkout_holds_no_round_file_that_fails; the glob, the
canonical-text check and the name check of committed files never fail on
a plant (the plants of "rounds frozen" are history only). Fix: walk
docs/rounds/ recursively, files only; README.md directly in docs/rounds/
is the one note; every other file must be `<unit>/round-<NNN>.json` and
is read and checked; a problem names the path relative to the root. Plant
on the gate's repository of its own (with `standard/` beside it, as probe
i did with a link) and in a unit test: a record directly in docs/rounds/,
a misnamed file, a file not in the canonical form, and a record with a
string of the form of a kit ID; each found by `committed_problems`.

N1. Non-blocking. `content_problems` raises on a record of the wrong
shape instead of returning its problems (probe f: `unit` a list, a
line's `selection` an object, `lines` an object), at roundcheck.py:277,
:288, :287 (set membership and `.get` on unchecked types; `few_kits` and
`split_problems` likewise on a non-empty list). It fails closed, but the
contract is "one plain line per problem", and `roundfiles.parse` lets
the TypeError through instead of a RoundError. Fix: test types before
membership, and plant one record of the wrong shape.

N2. Non-blocking. The walk of side branches rests on a side effect of
`-m`: without it, `git log -- docs/rounds/` prunes side branches and none
of the four history cases above is seen (nom.sh). It works on git 2.43;
add `--full-history` (roundcheck.py:428) so the intent does not depend on
it. A merge that alone changes a round file (probe hist2, found) is not
among the plants; add it.

N3. Non-blocking. A path git quotes in `--raw` (a folder with a quote,
a tab or a non-ASCII byte) is skipped: the last part is `round-001.json"`
and `FILE` does not match (roundcheck.py:439-443), so the deletion of
such a file is not found (probe hist2). No unit has such a name, and such
a file in the checkout fails its name; use `-z`.

N4. Non-blocking (ADR-039 says it). In a committed record (`round
check`, `content_problems`) the hashes are held to their form only, and
the freeze tag is refused as a seed, a gold value or a kit.yaml SHA-256
only by the writer, which knows the kits; a tag that only holds one of
them as a part (probe h: `x-` and a decision ID; a prefix of a kit.yaml
SHA-256) passes both. The tag comes from the person who runs the
command; worth one sentence in docs/rounds/README.md.

N5. Non-blocking, for the owner. The five-kit floor holds per record. Two
records of one unit and split whose runs differ by the runs of one kit
(the same current runs recorded again as a new round with one kit more)
give that kit's counts by subtraction. ADR-016's amendment says "no
record gives the counts of one kit outside train", which holds; a rule
that a scored run, or a kit, counts in one round of a split only would
close the pair.

N6. Non-blocking. For a CLI run made before read-3 by the claude-code
adapter, `calls.live` counts one live call (rounds.py:384-385: unknown
counts as live) while `replay_only` counts it as not fresh (:582, :649):
a round of such runs says `calls.live: N` and `replay_only: true`. Both
follow ADR-039 as written; a reader of the record sees a contradiction.
Say it in the schema's description of `replay_only` or in the report's
limits.

N7. Non-blocking. `build.outputs.extra` of a table family is always 0 on
generated kits: an extra output is counted only when the kit's manifest
names its unit (rounds.py:295-296), and an extra output is by definition
not among the kit's outputs (one, Out_AESUM). A module counts all. Map an
extra output to its family another way, or state it in the limits.

N8. Non-blocking. The decisions a shell gives are kept by decision ID,
not by (ID, unit) (rounds.py:471), and `reading_counts` moves every item
of the unit with that ID out of `reading` (:311). When one decision ID
has records for two units of the scope and only one of them changes a
shell, the other unit's item is counted as given. Keep the pairs.

N9. Non-blocking. The committed docs/state/read.md (section "rounds",
"Left open") says the writer reads provenance as "a string or a dict
with `kind`"; the code and ADR-039 decision 4 read `source`
(rounds.py:362-368).

N10. Non-blocking, the report. The full test_rounds.py and the gate's
three checks ran on 194902e, before 4013efa changed the content check;
the light tests cover that change and the clean-clone gate on the final
commit will run the rest. The clean-clone section is still to be filled.

## Verdict of pass 1

Verdict: NOT SIGNED (pass 1; blocking: F1, F2, F3)

## Pass 2

Commit reviewed: c94a4edf901e9734a60969fbdada381f1e4e61c2 (track/rounds),
the delta `git diff 7783b0d c94a4ed`: roundcheck.py, rounds.py,
roundgate.py, round.schema.json and its examples, test_rounds.py, ADR-039
(decisions 6 and 8), docs/rounds/README.md, docs/state/read.md. Read too:
the draft report's table of pass 1, its limits and "For the owner"
(uncommitted).

### Commands and output

Under WSL, HEAD c94a4ed, the worktree clean but the two untracked
reports; output under /tmp/rv-read1d only. My pass-1 probes again,
unchanged, and hist3.py (a round file in a folder whose name holds a line
break and then `@`, or a line break and then a raw line of git, or a tab,
or the form of a kit ID, each added and deleted; a rename). In the
history lines `...` stands for "a round file is written once":

```text
$ bash <scratch>/review/pass2.sh
HEAD c94a4ed
######## content.py
examples: valid 3 invalid 16
baseline dev example: []
-- (a) kind planted: 3 problems; a problem repeats the planted string: False
    schema: kind: breaks `enum`
    kind: not the kind of its unit in the catalog
    kind (value): refused, a string of the form of a kit ID
-- (b) a ceiling key planted, 2 kits, dev: 3 problems; a problem repeats the planted string: False
    schema: ceiling: breaks `enum`
    ceiling/?/kits: 2, in a round of kits outside train: the counts of fewer than 5 kits (ADR-016, decision 4)
    ceiling (key): refused, a string of the form of a kit ID
-- (c) name_problems, unit planted: 1 problems; a problem repeats the planted string: False
    docs/rounds/?/round-001.json: the record names another unit than its folder
-- (c2) name_problems, folder planted: 1 problems; a problem repeats the planted string: False
    docs/rounds/?/round-001.json: the record names another unit than its folder
(d) decision IDs: 45 ; of them in the closed lists or schema words: []
(e) models outside the schema's pattern: []
    failure kinds outside the counts pattern: []
    selections outside the pattern: []
(f) conditions a list: 3 problems
(f) unit a list: 2 problems
(f) kits a list: 1 problems
(f) a selection an object: 3 problems
(f) lines an object: 3 problems
(g) pilot_p2 holding keys the schema does not name: ['schema: ceiling/C/pilot_p2: breaks `oneOf`']
(h) freeze tag = a decision ID: ['conditions/freeze (value): refused, a decision ID']
(h) freeze tag = x- and a decision ID: []
(i) content_problems of the record put directly in docs/rounds/: ['conditions/freeze (value): refused, a string of the form of a kit ID']
-- (i) committed_problems of that root: 2 problems; a problem repeats the planted string: False
    docs/rounds/round-009.json: a round file is docs/rounds/<unit>/round-<NNN>.json
    docs/rounds/round-009.json: conditions/freeze (value): refused, a string of the form of a kit ID
######## hist.py
git git version 2.43.0
== 0 both add, merge -s ours: ['docs/rounds/?/round-004.json: added with 2 contents; ...',
   'docs/rounds/?/round-004.json: changed in 62a9a8be5d48; ...']
== 1 side changes and restores: ['docs/rounds/?/round-001.json: changed in 48b49e2b2249; ...',
   'docs/rounds/?/round-001.json: changed in ee90de921510; ...']
== 2 side adds then deletes: ['docs/rounds/?/round-002.json: deleted in 7ef6bb6aca6a; ...']
== 3 main changes, merge restores side's content: ['docs/rounds/?/round-001.json: changed in
   49a9ae788dc0; ...', 'docs/rounds/?/round-001.json: changed in 79963538159e; ...']
######## hist2.py
evil merge: ['docs/rounds/?/round-001.json: changed in 8032a99db9e4; a round file is written once']
  the same log without -m: 0
a deleted round file in a folder git quotes: ['docs/rounds/?/round-001.json: deleted in 645e0a316bee; a round file is written once']
######## hist3.py
== line break and @: ['docs/rounds/?/round-001.json: deleted in ac44ceb6a719; ...']; repeats <K>: False
== line break and :: ['docs/rounds/?/round-001.json: deleted in 3ac83466968f; ...']; repeats <K>: False
== tab: ['docs/rounds/?/round-001.json: deleted in 71b73e278585; ...']; repeats <K>: False
== kit-ID-form folder: ['docs/rounds/?/round-001.json: deleted in bd2a0054360c; ...']; repeats <K>: False
== rename: ['docs/rounds/tfl-ae-summary/round-001.json: deleted in a98b4a70a8ba; ...']
```

(The probes call `history_problems` without units, so every folder shows
as `?`; hist3 passes the one unit, and its rename shows the unit.)

The light tests, the new ones of c94a4ed among them, by node ID (each
node ID is a separate argument in the script; written here in brace form):

```text
$ bash <scratch>/review/light2.sh
HEAD c94a4ed
$ python -m pytest -q -p no:cacheprovider \
    tests/unit/test_rounds.py::{test_a_freeze_tag_of_the_form_of_a_kit_id_is_refused_without_its_kit,
      test_no_problem_of_a_committed_record_repeats_what_it_refuses,
      test_a_record_of_another_shape_gives_problems_not_an_error,
      test_a_decision_a_shell_gives_is_given_for_its_unit_only,
      test_a_cli_run_that_did_not_pass_has_the_first_kind_that_holds,
      test_a_spread_needs_five_kits_and_is_in_whole_percent,
      test_what_a_selection_gives_by_design,
      test_where_answers_came_from_and_what_calls_were_made,
      test_a_canary_piece_with_a_blank_at_its_edge_is_found,
      test_the_history_holds_every_round_file_written_once,
      test_the_history_reads_every_merge_and_every_path,
      test_every_file_of_the_folder_of_rounds_is_checked,
      test_the_checkout_holds_no_round_file_that_fails} \
    tests/unit/test_schemas.py \
    tests/unit/test_progress.py::{test_a_round_file_that_does_not_fit_its_place_is_refused,
      test_the_round_sessions_content_check_refuses_these_first_by_its_own_words,
      test_a_round_of_a_unit_with_no_row_stops_the_build}
189 passed in 116.43s (0:01:56)
$ ruff check .
All checks passed!
$ python -m specfirst.asciicheck
ASCII check: 1400 files checked, 0 with non-ASCII bytes
```

Not run by me: the gate's checks, `roundgate.frozen` included, and the
module fixtures of test_rounds.py (they write a kit). For those I take the
coordinating session's facts: `roundgate.frozen` with `done`: True, its 6
history plants and 6 committed-file plants found, 0 problems that repeat
a planted string, 0 problems on the honest repository; test_progress,
test_lessons and test_gates: 100 passed; `python -m specfirst.progressgate
rounds`: exit 0. The gate read-1d on a clean clone is queued.

### The findings of pass 1

- F1: fixed. Fixed words for the kind and for a unit or round that differs
  from the path (roundcheck.py `_place_problems`, `name_problems`); a
  ceiling key outside the closed lists shown as `?` (`few_kits`); every
  path of `committed_problems` and `history_problems` shown by
  `shown_path` (the folder `docs/rounds`, a unit of a catalog, a round
  file's name or the note; anything else `?`). Probes a, b, c, c2 and
  hist3: nothing repeated. Planted in
  test_no_problem_of_a_committed_record_repeats_what_it_refuses,
  test_every_file_of_the_folder_of_rounds_is_checked and the gate's
  "rounds frozen" (which also counts a problem that names the scratch
  folder).
- F2: fixed. `pilot_p2` is null or a ratio `{right, of}`; ADR-039 decision
  6 names the shape; a new invalid example. Probe g is refused (`oneOf`).
- F3: fixed. `committed_problems` reads every file of docs/rounds/ at any
  depth but docs/rounds/README.md, as ADR-039 decision 8 now says; an
  unreadable file's problem names no host path. Probe i: both problems
  found. Planted (R5) in a unit test and in the gate on a repository of its
  own: a record directly in docs/rounds/, a committed kit-ID-form freeze
  tag, a misnamed file, a file one folder deeper, a non-canonical file, a
  folder of no unit. These are the real case: committed files.
- N1: fixed. A record that is not an object gives one line; a failure of
  `_place_problems` on a record of another shape gives one line (the
  schema's problems say where). Probe f: no error. For a record that
  passes the schema nothing there raises, so the five-kit check always
  runs; a record that does not is refused anyway.
- N2: fixed (`--full-history`; a merge that alone changes a round file is
  planted in the unit test and the gate).
- N3: fixed (`-z`; `_raw_changes` takes the token after each raw line as
  the path, whatever it holds; hist3: a line break followed by `@` or by a
  raw line, a tab, all found; planted with a quote in the unit test and
  the gate, which fails without `-z`).
- N4: written in docs/rounds/README.md. N6: written in the schema's
  description of `replay_only`. N9: fixed in the state.
- N5, N7: limits of the report; N5 also under "For the owner" (see P2-N2).
- N8: fixed. `given` is a set of (decision, unit); outputs.yaml gives
  `(tfl.output.include, None)`, for every unit; a unit test with one
  decision of two units.
- N10: open until the clean-clone gate has run (see P2-N5).

### New in pass 2 (none blocking)

P2-N1. ADR-039 decision 2 still says "three valid, fifteen planted
defects" (docs/decisions/ADR-039.md:64-65); since c94a4ed there are
sixteen. The draft report's first table says "3 valid, 15 planted" too
(its table of pass 1 says 16).

P2-N2. For the owner, on the report's recommendation for N5 ("each such
round is made from runs no earlier round of its unit and split scored"):
it does not close the pair for a line whose counts a new run repeats:
arms S and C, the stub, and a reader whose answers are replayed or
stored. A new run of arm S on a kit gives the counts of the old one, so
two rounds whose arm-S lines score kits 1 to 5 and kits 1 to 6 give kit
6's arm-S counts by subtraction (values right by class, `to_change`:
where its gold differs from the house defaults), and so do two rounds on
the same six kits when one kit's run fails in the second. A rule on kits
closes it: for each line key of a unit and split outside train, the kit
sets of any two rounds are equal or disjoint, held where the runs and the
kits are known (read-3's ledger), since a record cannot show them. Worth
settling before the first committed dev round, as the report says.

P2-N3. Site's reader repeats a folder name: `roundfiles.parse` prefixes
every RoundError with the path as it stands (src/specfirst/roundfiles.py,
`place` and every raise after it), and a folder named by a
kit ID passes its UNIT pattern, so site's build log prints it where this
check now shows `?`. Site's code, for the site track; the class of F1.

P2-N4. Missed in pass 1. CI's job `checks` checks out one commit
(actions/checkout's default depth; .github/workflows/ci.yml:20), so on CI
`test_the_checkout_holds_no_round_file_that_fails` reads a history of one
commit and finds no change of a round file; only the gates, on full
clones, hold the history. `fetch-depth: 0` on that job, or a test that
fails on a shallow repository (`git rev-parse --is-shallow-repository`),
would hold it on every push. The gate check that #47 asks for holds it.

P2-N5. N8 changed what `given` counts, and the gate's "round record"
holds the set extra:shells to more than five given decisions; pass 1's
report shows 21 on 194902e. The heavy tests and the gate have not run on
c94a4ed: the clean-clone gate will give the new numbers, and the report
should quote them from its log.

### Verdict of pass 2

No blocking finding remains. F1 to F3 are fixed, each planted in the real
case (a committed record, a committed file, a history), and my pass-1
probes now give the problems they should, with no planted string
repeated. The signature is of the code as I read and ran it; the gate
read-1d on a clean clone of this commit is still to pass (P2-N5, N10), and
a later commit that changes code needs a new look.

Commit signed: c94a4edf901e9734a60969fbdada381f1e4e61c2 (track/rounds)

Verdict: SIGNED
