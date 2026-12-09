# read-1d: the round record, counts only, written once (issue #47)

Track rounds, worktree `specfirst-rounds`, branch `track/rounds`. Choices:
docs/decisions/ADR-039.md (decided; approved through the coordinating session
with four changes, 2026-12-08) and the dated amendment of ADR-016, decision 4.
Folder: docs/rounds/README.md. Review: docs/reports/read-1d.review.md (rule
R7).

No model was called. Every run of the tests and of the gate is of arm S,
arm C, or the stub reader (a reader that writes what gold says). Spend:
USD 0. The "cost USD 0.0066" of a record below is what the stub reader's
token counts would cost at the price list; nothing was paid.

## What the part holds, by the acceptance points

| Issue #47, point | How it is held | Where |
| --- | --- | --- |
| a write-once record, `specfirst round record --unit U --round N --runs DIR...` | `docs/rounds/<unit>/round-<NNN>.json`, opened to be created: a second write is refused and the file is unchanged; into the checkout only on a tree that is its commit outside docs/rounds/ | gate check "round record"; tests/unit/test_rounds.py |
| counts only | schema `specfirst/round@0`, strict; integers, whole percents, dollars, hashes of the checkout, labels from closed lists | "content check"; test_schemas.py (3 valid, 16 planted) |
| the content check runs before the write | `rounds.write` runs `roundcheck.problems` first; a refused record is not written. Site (issue #48) and exam (issue #57) call it as `specfirst.score.rounds.content_problems(record) -> list[str]` | "content check"; tests |
| plants: a kit ID, a decision value in the input | planted in the record (kit ID, kit.yaml SHA-256, seed, decision ID as a class, gold value, canary string, foreign SHA-256, a float, a label from nowhere, one dev kit's counts, a kit of another split, freeze tags) and in a run's record the writer copies from (model = kit ID, selection = seed, model = gold value, model = decision ID, a kit's archetype = canary): each found, nothing written. No problem repeats the string it refuses | "content check"; tests |
| a committed record, checked with no kit given | a string of the form of a generated kit ID (`specfirst.roundfiles.KIT_ID`) is refused by its form, the freeze tag included (lesson 117 of site-1) | "content check" (plant `sf4k7mzq`); test_rounds.py |
| one split per record | `conditions.split`; runs on kits of two splits are refused at once; a sealed round, and only it, names its freeze tag (`--freeze`) | "content check"; tests |
| no committed round file changes in git history | every round file: name, canonical text, schema, closed lists; history: only additions, one content per path, merges against each parent | "rounds frozen"; `specfirst round check` |
| sets person and extra apart | a line per selection; `given` counts what the set gives by design (tfl.output.include; with shells, the decisions that change rows or columns), out of `reading` | "round record"; tests |
| places of score-parts | `build.parts`, `build.verdicts`, `build.planning`: typed, null | schema; ADR-039 decision 6 |
| read-3 provenance | `cost.provenance` {fresh, replayed, stored, none, unknown}, `usd_recorded`, `calls` {live, stored, retries}, `replay_only` (no scored run of arm R is fresh) | ADR-039 decisions 4 and 6 |
| catalog4's confirmed and unconfirmed | `reading.review` {confirmed, unconfirmed}: null until ADR-029 is on main | schema |
| exam's seen count | `seen` {seen, of} per line: null until `specfirst.gen.splits.seen_count` is on main | schema |
| spread from five kits, never a count of one kit outside train | min, median, max in whole percent from five kits; null under five; a dev, test or sealed round refuses a line or ceiling of 1 to 4 kits | "round record", "content check" |

## Commands and output

### The tests and the new checks, under one hold of the heavy lock

The round tests and the schema tests, then the three new checks of the gate
(`specfirst.score.roundgate`: content, record_check, frozen, then done) as
the gate calls them, run under one hold of the heavy lock (slot 0) on
194902e, the commit before the merge of main:

```
$ python -m pytest -q -p no:cacheprovider --durations=8 tests/unit/test_rounds.py tests/unit/test_schemas.py
============================= slowest 8 durations ==============================
398.08s call     tests/unit/test_rounds.py::test_every_kind_the_check_refuses_is_planted_in_the_record
238.69s call     tests/unit/test_rounds.py::test_a_module_has_the_outputs_it_reaches_and_the_cells_its_decisions_own
214.12s call     tests/unit/test_rounds.py::test_a_planted_label_of_the_input_is_refused_before_the_write
210.29s setup    tests/unit/test_rounds.py::test_the_record_of_the_four_runs
72.61s call     tests/unit/test_rounds.py::test_a_record_is_written_once_and_made_again_byte_for_byte
65.50s call     tests/unit/test_rounds.py::test_a_round_holds_the_runs_of_one_split
56.22s call     tests/unit/test_rounds.py::test_runs_left_out_are_counted_by_reason
26.09s call     tests/unit/test_rounds.py::test_the_record_of_the_four_runs
175 passed in 1314.58s (0:21:54)
== content
kit 1 of the set of the seed 'gen-2a': sfpbt5zj, train, generator read-2b.1, 132 files, kit.yaml 990e773c01286833
kit 2 of the set of the seed 'gen-2a': sfmyncmq, train, generator read-2b.1, 132 files, kit.yaml 8999894c220761fc
kit 3 of the set of the seed 'gen-2a': sfg5vbvq, train, generator read-2b.1, 131 files, kit.yaml 67d176bd8396940a
kit 4 of the set of the seed 'gen-2a': sfrrl2uh, train, generator read-2b.1, 132 files, kit.yaml d5979c7d76f59c1b
kit 5 of the set of the seed 'gen-2a': sflnykvq, dev, generator read-2b.1, 131 files, kit.yaml 03465755f22ad82b
kit 1 of the set of the seed 'read-1d': sfhc9tqm, train
train kit 1: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 2: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 3: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 4: arms S and C, the stub reader on docs, person, extra:shells: passed
train kit 5: arms S and C, the stub reader on docs, person, extra:shells: passed
dev kit 5: arm S: passed
the record of tfl-ae-summary on 5 kits: 0 problems
the same record as a sealed round with its freeze tag: 0 problems
  planted, a kit ID, in the record: found (kits/by_archetype (key): refused, a kit ID)
  planted, the SHA-256 of a kit.yaml, in the record: found (conditions/unit (value): refused, the SHA-256 of a kit.yaml)
  planted, a seed, in the record: found (kits/by_split (key): refused, a seed)
  planted, a decision ID, in the record: found (lines/0/reading/by_class (key): refused, a decision ID)
  planted, a string of a gold decision value, in the record: found (lines/0/model (value): refused, a string of a gold decision value)
  planted, a string of a run's canary list, in the record: found (lines/0/model (value): refused, a string of a run's canary list (from kit:gold/probes.jsonl))
  planted, a SHA-256 that is no hash of this checkout, in the record: found (conditions/machine (value): refused, a SHA-256 that is no hash of this checkout)
  planted, a number that is not an integer, in the record: found (lines/0/runs: a number that is not an integer)
  planted, a string outside the closed lists, in the record: found (lines/0/model (value): refused, a string outside the closed lists)
  planted, fewer than 5 kits, in the record: found (lines/0/kits: 1, in a round of kits outside train: the counts of fewer than 5 kits (ADR-016, decision 4))
  planted, a kit of another split, in the record: found (kits/by_split: a kit of another split than conditions/split)
  planted, names its freeze tag, in the record: found (conditions/freeze: a sealed round names its freeze tag, and only a sealed round does)
  planted, freeze (value): refused, a kit ID, in the record: found (conditions/freeze (value): refused, a kit ID)
  planted, freeze: a sealed round names, in the record: found (conditions/freeze: a sealed round names its freeze tag, and only a sealed round does)
  planted, a round of a train and a dev kit: found (the runs of tfl-ae-summary lie on kits of the splits dev, train: a round holds the runs of one split)
  planted, a kit ID, in a run's model: found (the content check refuses the record: lines/0/model: not a model of the price list; lines/0/model (value): refused, a kit ID)
  planted, a seed, in a run's selection: found (the content check refuses the record: schema: lines/0/selection: breaks `pattern`; lines/0/selection: not a selection of the input sets; lines/0/selection (value): refused, a seed)
  planted, a string of a gold decision value, in a run's model: found (the content check refuses the record: lines/0/model: not a model of the price list; lines/0/model (value): refused, a string of a gold decision value)
  planted, a decision ID, in a run's model: found (the content check refuses the record: schema: lines/0/model: breaks `pattern`; lines/0/model: not a model of the price list; lines/0/model (value): refused, a decision ID)
  planted, a canary string, as the archetype in a kit's kit.yaml: found (the content check refuses the record: kits/by_archetype: a key is no archetype; kits/by_archetype (key): refused, a string of a run's canary list (from planted))
== content: True (1996 s)
== record_check
round 001 of tfl-ae-summary (table_family): 5 train kits, 5 lines
  docs                               C C notes   none        runs   5  values 35/35  twin cells 105/105
  docs                               R C notes   stub        runs   5  values 35/35  twin cells 105/105
  docs                               S C notes   none        runs   5  values 16/35  twin cells 14/88
  extra/outputs,shells,start         R C notes   stub        runs   5  values 14/14  twin cells 105/105
  person/outputs,start               R C notes   stub        runs   5  values 30/30  twin cells 105/105
  left out: none; cost USD 0.0066
written: round-001.json
ceiling (arm C, docs): 5 kits, values 35/35, twin cells 105/105
given by design: person {'decisions': 5, 'value': {'of': 5, 'right': 5}}, extra:shells {'decisions': 21, 'value': {'of': 21, 'right': 21}}
written again: exit 1 (round record: tfl-ae-summary/round-001.json exists: a round record is written once)
made again from the same runs: the same bytes
mod-ae-emergence: kind module, arm S reaches 5 outputs (88 twin cells), 25 wrong cells owned; mod-ae-emergence/round-001.json
== record_check: True (2668 s)
== frozen
the checkout: 0 round files; 0 problems
a repository of two rounds: 0 problems
  planted, a round file changed: found (docs/rounds/tfl-ae-summary/round-001.json: changed in 148bcf0bc2ec; a round file is written once)
  planted, a round file deleted: found (docs/rounds/tfl-ae-summary/round-002.json: deleted in ffb10f51dc03; a round file is written once)
  planted, a round file renamed: found (docs/rounds/tfl-ae-summary/round-002.json: deleted in f4d610f88574; a round file is written once)
  planted, one round file added twice, a merge keeps one: found (docs/rounds/tfl-ae-summary/round-004.json: added with 2 contents; a round file is written once)
== frozen: True (2 s)
== done: True
{'content': True, 'record_check': True, 'frozen': True}
```

The kits are those of the gate seed `gen-2a` (kits 1 to 5; kit 5 is dev, so
kit 5 of the train kits is kit 1 of the seed `read-1d`, written apart); their
IDs stand in earlier reports of the gate seed. The dev kit gives the one run
of the planted round of two splits. The line of arm S on `docs` scores 88 of
the 105 twin cells: arm S builds what the documents alone reach.

### The gate on a clean clone

Run 1, on 0804890 (the signed c94a4ed, the review file, this report and
main's docs-only state merged): `scripts/clean_clone_gate.sh read-1d` on
slot 2 of the heavy lock, queued 01:13:51Z, run 02:48:08Z to 04:06:56Z
(2026-12-09). Every check of read-1d passed; one test of the light suite
failed. From build/gates/read-1d/clone/gate.log:

```
$ specfirst gate read-1d --clean
gate read-1d at commit 0804890f7d7773230992146673ec77a0ccdf8d3b (clean)
...
FAILED tests/unit/test_layout.py::test_claude_md_stays_under_60_lines - Asser...
1 failed, 2318 passed, 77 deselected in 2161.18s (0:36:01)
-- FAIL unit tests (2163.6 s)
...
the record of tfl-ae-summary on 5 kits: 0 problems
the same record as a sealed round with its freeze tag: 0 problems
...
  planted, a freeze tag of the form of a kit ID, no kit given: found (conditions/freeze (value): refused, a string of the form of a kit ID)
...
-- PASS content check (703.8 s)
...
given by design: person {'decisions': 5, 'value': {'of': 5, 'right': 5}}, extra:shells {'decisions': 21, 'value': {'of': 21, 'right': 21}}
written again: exit 1 (round record: tfl-ae-summary/round-001.json exists: a round record is written once)
made again from the same runs: the same bytes
...
-- PASS round record (1532.5 s)
...
  planted, a merge that alone changes a round file: found (docs/rounds/tfl-ae-summary/round-001.json: changed in 8d2dce440eba; a round file is written once)
  planted, a round file in a folder git quotes, deleted: found (docs/rounds/?/round-001.json: deleted in 0621c9e2f5a6; a round file is written once)
a repository of a committed dev round and the note: 0 problems
  planted, a record directly in docs/rounds/: found (docs/rounds/round-009.json: a round file is docs/rounds/<unit>/round-<NNN>.json)
  planted, a freeze tag of the form of a kit ID, committed: found (docs/rounds/round-009.json: conditions/freeze (value): refused, a string of the form of a kit ID)
  planted, a round file misnamed: found (docs/rounds/tfl-ae-summary/?: a round file is docs/rounds/<unit>/round-<NNN>.json)
  planted, a round file one folder deeper: found (docs/rounds/tfl-ae-summary/?/round-001.json: a round file is docs/rounds/<unit>/round-<NNN>.json)
  planted, a round file not in the canonical form: found (docs/rounds/tfl-ae-summary/round-004.json: not in the canonical form (sorted keys, indent 1))
  planted, a round file in the folder of no unit, named as a kit ID: found (docs/rounds/?/round-001.json: the record names another unit than its folder)
  problems that repeat a planted string or a folder of the machine: 0
-- PASS rounds frozen (1.7 s)
...
PASS  environment          0.9 s
PASS  pins                 2.8 s
PASS  lint                 0.2 s
FAIL  unit tests        2163.6 s
PASS  content check      703.8 s
PASS  round record      1532.5 s
PASS  rounds frozen        1.7 s
PASS  scratch removed      0.4 s
PASS  cache untouched      0.8 s
PASS  ASCII                0.1 s
GATE read-1d: FAIL
```

The bullet this part added to CLAUDE.md made the file 60 lines, and the
test holds it under 60. CI on the branch had failed on that test alone
since 7783b0d and was not read (lesson 123). The bullet now joins the one
before it, in the commit after 0804890; nothing else changed. The shells
give 21 decisions, the same count as before the given decisions became
pairs of decision and unit (N8; review P2-N5).

Run 2, on f0a3e66, the commit that joins the bullet. A first try on slot 1
was ended four minutes in, before its checks began, by another session that
took its holder for a waiting job of its own (the coordinating session
traced it); it ran again on slot 3, queued 04:55:55Z, run 04:58:05Z to
06:14:23Z (2026-12-09). All 33 plants were found. From
build/gates/read-1d/clone/gate.log:

```
$ specfirst gate read-1d --clean
gate read-1d at commit f0a3e66db965f0369572013dfb3c21454898ae36 (clean)
...
2319 passed, 77 deselected in 1881.73s (0:31:21)
-- PASS unit tests (1884.4 s)
...
the record of tfl-ae-summary on 5 kits: 0 problems
the same record as a sealed round with its freeze tag: 0 problems
...
-- PASS content check (783.0 s)
...
given by design: person {'decisions': 5, 'value': {'of': 5, 'right': 5}}, extra:shells {'decisions': 21, 'value': {'of': 21, 'right': 21}}
written again: exit 1 (round record: tfl-ae-summary/round-001.json exists: a round record is written once)
made again from the same runs: the same bytes
...
-- PASS round record (1606.6 s)
...
  problems that repeat a planted string or a folder of the machine: 0
-- PASS rounds frozen (1.2 s)
...
PASS  environment          0.7 s
PASS  pins                 2.1 s
PASS  lint                 0.2 s
PASS  unit tests        1884.4 s
PASS  content check      783.0 s
PASS  round record      1606.6 s
PASS  rounds frozen        1.2 s
PASS  scratch removed      0.2 s
PASS  cache untouched      0.5 s
PASS  ASCII                0.0 s
GATE read-1d: PASS

clean clone gate read-1d: PASS (clone: /tmp/specfirst-clean-lM5SL9/specfirst)
```

## Found on the way, fixed here

- The first heavy run failed every record on its own schema: the empty cost
  total still named `replayed`, which round@0 does not have (fixed in
  194902e).
- `canary.Canaries.find` squeezes a text, and a canary piece of a long line
  may begin or end with a blank: a record string that is the piece alone was
  not found. The round check matches the canaries itself
  (`roundcheck.CanaryList`; lesson 122). `specfirst.harness.canary` is not
  changed here: for the read track.
- Site-1 found (its lesson 117) that a committed record, checked with no kit
  given, let a freeze tag of the form of a kit ID through. The check now
  refuses the form (4013efa), planted in a unit test and in the gate.
- With `specfirst.score.rounds` on main, site-1's reader
  (`roundfiles.parse`) runs this check first. Four of site's tests in
  tests/unit/test_progress.py expected site's own messages for records
  this check now refuses first: three planted records (a schema of another
  version, `conditions.unit` not a SHA-256, no `build.twin`) and a unit of
  no catalog. Changed in 7783b0d, with the coordinating session's approval
  (site is merged and idle), on its conditions: every planted record is
  still refused; site's own reading is tested behind its kit-ID check alone
  (`roundfiles.kit_id_problems`); the reading main runs must refuse each
  one too; a new test holds this check's own words for the four. 53 tests
  of test_progress.py pass (49 before, 4 new), and site's gate check
  "round files" passes:

```
$ python -m specfirst.progressgate rounds
== rounds
  the content check: specfirst.score.rounds.content_problems (on the checkout) and specfirst.roundfiles.kit_id_problems
  the dev example of round@0 committed, with a README beside it: exit 0; tfl-ae-summary train 77.5%, state scored on train or dev, records read 1
  planted: a sealed round with a kit ID as its freeze tag, committed: exit 1: progress: docs/rounds/tfl-ae-summary/round-001.json: the content check refuses it: conditions/freeze (value): a kit ID; conditions/freeze (value): refused, a string of the form of a kit ID; files written: none
exit 0
```

  (on 7783b0d; run again on 0f916b2, whose tree the merge commit 6b83949
  takes: the same lines, exit 0).
- `scripts/pushcheck-allow.txt` names one more placeholder address, the
  one lesson 121 quotes (a reserved `.invalid` domain; fa03091). The scan
  reads every commit a push sends, and the lesson stands in a commit
  before the merge of main.

## Found, for other tracks (not changed here)

- Read track: `canary.Canaries.find` misses a canary piece that begins or
  ends with a blank when a string is the piece alone (lesson 122).
- Site track: `roundfiles.is_note` takes any file directly in docs/rounds/
  as a note (its docstring names this check's old glob `docs/rounds/*/*`),
  so the page skips a record put there; `round check` and the gate read-1d
  now refuse it. `roundfiles.parse` starts its errors with the raw path, so
  a folder named by a kit ID stands in the build's log (review P2-N3).
- CI: the job that runs the unit tests checks out one commit, so the
  history half of test_the_checkout_holds_no_round_file_that_fails reads
  one commit there; the gates on full clones read all of it (review
  P2-N4). `fetch-depth: 0` on that job would close it.

## The review, pass 1 (on 7783b0d): not signed, fixed in c94a4ed

| Finding | Fixed by | Planted in |
| --- | --- | --- |
| F1: some problems repeated what they refuse (the kind, a ceiling key, the unit and folder of a committed file) | fixed words; a ceiling key outside the lists and a path part that is no unit, round file or note shown as `?` (`roundcheck.shown_path`) | test_no_problem_of_a_committed_record_repeats_what_it_refuses; test_every_file_of_the_folder_of_rounds_is_checked; the gate's "rounds frozen" counts the problems that repeat a planted string or a folder of the machine |
| F2: `ceiling.<stage>.pilot_p2` took any object | null or `{right, of}` in round@0 (ADR-039, decision 6 names the shape) | an invalid example of round.examples.json (now 3 valid, 16 planted) |
| F3: `round check` read only `docs/rounds/*/*` | every file at any depth but the README beside the unit folders, held to its name, its canonical text and the content check | the unit test above and the gate's "rounds frozen", on a repository of its own with the checkout's standard linked in: a record directly in docs/rounds/, a kit-ID-form freeze tag committed, a misnamed file, a file one folder deeper, a non-canonical file, a folder of no unit |
| N1: a record of another shape raised | one plain line, never an error | test_a_record_of_another_shape_gives_problems_not_an_error |
| N2, N3: the history read side branches by a side effect of `-m`; a path git quotes was skipped | `--full-history`; `-z`, paths unquoted | a merge that alone changes a round file; a folder git quotes, deleted (unit test and gate) |
| N4: a committed freeze tag is held to its form only | said in docs/rounds/README.md | - |
| N6: a CLI run made before read-3 is not fresh, yet its call counts as live | said in the schema's description of `replay_only` | - |
| N8: given decisions were kept by ID | pairs (decision, unit); outputs.yaml gives for every unit | test_a_decision_a_shell_gives_is_given_for_its_unit_only |
| N9: the state said `kind` | the state says `source` | - |

N5 and N7 are limits, below. N10 is this report's clean-clone section.

## Limits

- Two records of one unit and split whose runs differ by the runs of one
  kit give that kit's counts by subtraction (review N5). The five-kit floor
  holds per record, as the amendment of ADR-016 says ("no record gives the
  counts of one kit outside train"). Fresh runs do not close it: arms S
  and C, the stub and replayed answers give the same counts again (review
  P2-N2). The rule is for the owner (see "For the owner").
- `build.outputs.extra` of a table family is 0 on generated kits: an extra
  output is counted for a unit only when the kit's manifest names the unit
  (review N7). A module counts all.
- API runs are left out as `set_unknown` until ADR-037, decision 13 puts
  the keys of record version 2 into api.json.
- `unmapped` is counted for the whole scope of a task: an anchor names no
  unit.
- A shell's decisions are found on the visible data of each kit: a
  decision whose other values change no row or column there is not
  counted as given, though a shell of another study might show it.
- No round file is committed in #47 (agreed with the coordinating session):
  the gate writes rounds of gate kits to scratch, and the first committed
  round comes from read-3's fresh runs.

## For the owner

ADR-039 and the amendment of ADR-016 were approved through the
coordinating session, per recommendation under the owner's standing answer
for this wave. One point is left open, the review's N5: two committed
rounds of one unit and split whose runs differ by one kit's runs give that
kit's counts by subtraction, and new runs do not help: arms S and C, the
stub and replayed answers give the same counts again (review P2-N2).
Recommended (per the reviewer): before the first dev, test or sealed round
is committed (read-3), a rule that for each line of a unit and split the
kit sets of any two rounds are equal or disjoint, held where the runs and
their kits are known (read-3's ledger of runs): a record holds counts only
and cannot show it. No round file is committed in #47, so nothing is
exposed now.
