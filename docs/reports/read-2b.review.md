# read-2b Unit hashes, input sets, leak proofs that do not rely on the reader: independent review (pass 1)

Rule R7 of PLAN.md. Reviewer: an agent with a fresh context that did not
write the work. Date: 2026-12-07. Correctness only, no style.

Reviewed: branch `track/read`, commits `a0db8a1` (the hash of a unit, the
input set of a run, the leak proofs; ADR-031) and `b7a5e59` (a person's
planned outputs by the output ID of #38; the owner's answers A and C),
base `ba9e1bb` (main). `git diff ba9e1bb..b7a5e59`: 22 files, 3460 lines
in, 109 out. `PLAN.md`, `standard/` (schemas, frozen versions, methods)
and `env/` are not changed by the two commits.

Result: NOT SIGNED (pass 1). Three findings block (H1 to H3); eleven do
not (N1 to N11); four questions are the owner's (Q1 to Q4). The known
and expected failures (the kept dry run of arm R is record version 1 on
the old generator, so the check "kept dry run" of read-2b, the check
"arm R" of read-2a and the unit test
`test_a_kept_run_is_held_to_the_cap_it_was_given` fail until it is made
again) are not findings. What blocks: the unit hash names every catalog
and house file by a path that holds the version label, and every skill
names the version in its text, so the one change that can happen to a
unit's knowledge (a new frozen version) changes the hash of every unit:
the per-unit property of #46 holds only for an edit inside a frozen
folder, which the versioning rules forbid (H1). The pairing rule says
"comparable" for a stub-reader run against a model run, and for arm S
against arm C (H2). The scrambled copy leaves part of the answer side
unchanged (the oracle's structured `value`, and every field a gold
record shares with the next record), so a builder that copies those
passes "same bytes" (H3). None of the three needs a model run to fix.
H1 settled by changing the manifest changes every unit hash; made after
the kept dry run, it leaves that run "not current" from the start (no
check fails, ADR-031 decision 4), so it is better settled first.

## How the review was done

- Windows git from Git Bash for the diff and the files at `b7a5e59`
  (`git -C /d/trial_work/specfirst-read diff|show ...`); nothing
  committed, branched, stashed or checked out. Nothing was read, listed or
  searched outside the worktree. `reference/` was not touched.
- The three issues read with `gh issue view 46|51|44` (read-only).
- Read in full at `b7a5e59`: ADR-031; `harness/units.py`, `trace.py`,
  `leak.py`, `gate2b.py`, `task.py`; `gen/person.py`; the diffs of
  `runs.py`, `binding.py`, `record.py`, `outputs.py`, `command.py`,
  `gates.py`, `cli.py`, `gen/kits.py`, `gen/__init__.py`, `CLAUDE.md`,
  `docs/state/read.md`, `docs/reports/read-2b.md`; the read-2b sections of
  `tests/unit/test_harness.py` and all of `tests/unit/test_units.py`.
  Parts: `task.build` and `render` at `ba9e1bb`; `harness/pilot.py`
  (`write`); `runs.run`, `keep`, `held`, `kept_problems`,
  `protected_roots`, `windows_home`; `gate.py` helpers; `compile/catalog.py`
  (loader); `gen/kits.py` (`_generate`, `check`, `all_files`);
  `gen/documents.py` (the oracle file); `oracle.write_oracle`;
  `adapter.Reader`; `standard/catalog@3/catalog.yaml`, `probes.yaml`, the
  entry `tfl.output.include`; `standard/houses/open-default@3/defaults.yaml`
  and the file list of that house; the heads of `skills/*/SKILL.md`;
  `PLAN.md` sections 2, 8, 10, 11.
- Nothing was run: no test, no gate, no generator, no model. Every
  finding below is from the code at `b7a5e59`; the scenario given with
  each is what the code does, traced by hand. Where a number would settle
  a point (H3) the place to print it is named.
- No file of the repository was changed but this one.

## Blocking findings

### H1. A new version of the standard changes the hash of every unit, so the per-unit property of #46 never holds where it is needed

Where: `src/specfirst/harness/units.py:113` (`base =
catalog.directory.relative_to(root)`: every catalog file and part is
named `standard/catalog@<n>/...`), `:135` (the house defaults are named
`standard/houses/<house>@<n>/defaults.yaml#<entry>`); the rendered skills
`skills/<unit>/SKILL.md` lines 3 and 8 name "version 3" and
`open-default@3` in their text; ADR-031 decision 1 (line 70: "A unit of
an older catalog version is an older unit").

What is wrong. Everything that is a unit's knowledge in the catalog (its
entries, reading notes, phrasings, templates, probe rows) and its house
defaults lies in a versioned folder. A frozen version never changes
(ADR-020; the gate check "frozen"), and no kit, task, run or score may
name a draft version. So the only way a unit's knowledge changes between
two scores is a new frozen version, and then every path of every unit's
manifest changes (`catalog@3` to `catalog@4`, `open-default@3` to
`open-default@4`) and every rendered skill changes its header. Every unit
hash changes, whatever changed.

Failing scenario (the issue's own example). A reading note of
`mod-populations` changes: it goes into `catalog@4` with `open-default@4`
(a house names its catalog), the skills are rendered again, kits of round
5 name `catalog@4`. `units.pairing` then says "not comparable" for every
unit between round 4 and round 5, and `units.currency` marks every round-4
score "not current (older code)", `tfl-ae-summary` included. Issue #46
expects `tfl-ae-summary` "still at 3f2a...: its score is current".
Acceptance 2 ("a one-line change in one unit's knowledge changes only that
unit's hash") is shown by the tests and the gate only by editing a file
inside the frozen `catalog@3` folder of a copy
(`test_one_line_of_a_reading_note_changes_only_that_unit`,
`gate2b.unit_hashes`), a change the versioning rules forbid in a
checkout. Within one frozen version, the only parts of a unit that can
change are `skills/<unit>/` (rendered from the frozen notes) and `code`
(named by no version). So the unit hash is, for catalog and house
content, no finer than the version label the kit already records.

What would settle it. Either (a) name the catalog and house parts by
their path inside the version folder (`catalog/entries/<id>.yaml`,
`house/defaults.yaml#<entry>`), hash a skill without the lines that name
the version (or render them without it), and add a test with a second
version folder (a copy of `catalog@3` and `open-default@3` under new
labels in a scratch `versions.yaml`) in which one note changes and only
its unit's hash changes; then N2 below matters. Or (b) the owner keeps
"an older catalog version is an older unit" (Q1), and ADR-031, the state
file and the proposed PLAN text say plainly that every new version of the
standard makes every score not current and not comparable, and that
acceptance 2 holds only for an edit of a draft, which no run may name.
The choice is best made before the kept dry run is made again: (a)
changes every unit hash, and a kept run made before it is "not current"
from the start (it fails no check, ADR-031 decision 4).

### H2. The pairing rule says "comparable" for a stub-reader run against a model run, and for arm S against arm C

Where: `src/specfirst/harness/units.py:214-239` (`model_of` reads
`reader.model`); `src/specfirst/harness/adapter.py:63` (`Reader.model`
defaults to `MODEL`, and `stub_reader()` keeps the default);
`src/specfirst/harness/runs.py:491` (`"model": reader.model if reader else
None`).

What is wrong. The rule compares the unit hash, `core`, `machine`,
`inputs.selection` and `reader.model`. A run of arm R with the stub
reader records `reader.model` = `claude-opus-5-5` (adapter `stub`); a run
of arm S or C records `None`. Arm, stage, condition and
`reader.adapter` are compared nowhere.

Failing scenarios. (1) `specfirst run arm KIT --arm R --stub PLAN` and
a run of arm R with the model on the same kit from the same checkout (the
dry run, say): `units.pairing(...)` is `[]`, `specfirst unit pair` prints
"comparable" and exits 0, although one is the stub's plan and the other
the model.
(2) Arm S and arm C on one kit: both models are `None`, so they pair.
(3) A run of condition `catalog` and a run of condition `notes` (the
first never saw the unit's skill), or stage C and stage T of
`tfl-ae-summary`: comparable. The round record (#47) is to pair by this
rule.

What would settle it. Compare `arm`, `stage`, `condition` and
`reader.adapter` too, and refuse a record whose model is `None` or whose
adapter is not `claude-code` for an arm-R pairing (or record the stub's
model as `stub`); a test with a stub record against a model record. If
the owner wants the issue's five fields and no more (Q2), the ADR must at
least say that a stub record carries the default model.

### H3. The scrambled copy leaves part of the answer side as it is, so "the same bytes" does not prove that gold had no influence

Where: `src/specfirst/harness/leak.py:78-85` (`changed_oracle` changes
`answer` and keeps every other field of an answer), `:65-75`
(`permuted`: each record takes the fields of the next one);
`src/specfirst/gen/documents.py:367` (an oracle answer holds `value`, the
gold value of the decision in its structured form, beside `answer`);
`src/specfirst/harness/gate2b.py:381-394` and
`tests/unit/test_harness.py` (`test_gold_has_no_influence_on_a_task`):
the plant copies a `statement`, and the gate and the test count only
statements (and oracle `answer` texts) as changed. ADR-031 decision 10
(lines 261-271): "every answer of the oracle changed", "the gold decision
records permuted".

What is wrong. (1) The oracle's `value` of every asked decision is the
same in the kit and in its scrambled copy. (2) A rotation by one changes a
field of a record only when the next record has another value there.
`status` and `source` take two or three values over the 20-odd records
of the slice, in catalog order, so a record keeps its status and source
whenever its neighbour has the same, which with so few values is to be
expected for many records (whether the documents state the decision or
the house default holds is an answer the reader is scored on; I did not
count it on kit 4, see "What would settle it"); a `value` equal to the
next record's (two entries whose rule is `none`, say) stays too; and
every property of the set of answers (how many are stated, which rules
occur) is the same in both copies. (3) The planted defect copies a `statement`, the one field the
rotation is sure to change, so the plant does not reach these gaps.

Failing scenario. A builder that writes "the person answers: <value of the
first answer of gold/oracle.yaml>" into TASK.md, or one that lists the
decisions whose gold status is `default`, gives two tasks with the same
bytes: `leak.same_task` returns `[]`. The trace does see such a builder
open `gold/oracle.yaml` or `gold/decisions.jsonl` in the gate's
builder-only check (`gate2b.traced`), but `runs.run` allows the oracle
file (`trace.ORACLE`), and the trace sees no read that bypasses Python's
`open` (N4); each proof is claimed to stand on its own.

What would settle it. Change every answer-side field of every record and
of every oracle answer: the oracle's `value` too (another alternative of
the entry), the status and source of each record to another valid one, a
value to another alternative of its entry rather than the neighbour's;
then hold in `scramble_problems`, the gate and the test that every such
field of every record differs (print the counts per field in the gate
log), and add a plant that copies a status and one that copies an
oracle `value`. Or narrow ADR decision 10 and the proposed PLAN text to
"the fields the scramble changes" and list those it does not.

## Non-blocking findings

### N1. A probe row that names entries of several units is hashed whole into each

`units.py:126-130` puts `probes.yaml#<probe>` whole into the manifest of
every unit one of whose entries the row names. The row `output_shape`
names `tfl.output.include` and `tfl.columns.total` (shared by the four
table families) and also `tfl.demog.rows` (tfl-demographics),
`tfl.ae.summary.rows` (tfl-ae-summary), `tfl.ae.socpt.counts`
(tfl-ae-soc-pt), `tfl.vs.scope` and `tfl.vs.layout`
(tfl-vitals-by-visit). A one-line change of `varies: tfl.demog.rows:
[rows]` changes the hash of all four families. ADR-031 line 57 ("a change
of another unit's row ... changes nothing here") is true per row, not per
line; the test of shared rows (`test_a_row_of_a_shared_file_changes_only_
the_units_it_names`) uses a row that names one unit only. Settle: hash of
a row only the keys that name the unit's entries plus the fields every
reader of the row needs (`kind`, `recipe`, `needs`, `domains`), or state
the limit in the ADR. (With H1 as it stands this is masked by the
version label.)

### N2. Parts of a unit that are in no hash

Not in any manifest: `terms` of `catalog.yaml` (each term names its entry,
and the house standard prints the text to the reader: "randomized
subject" is `pop.randomized.rule`, mod-populations); the house's files per
table family (`layout/ae-summary.yaml`, `ars/ae-summary.yaml` and the
others of `standard/houses/open-default@3/`) and its parent specs
(`adam/*.yaml`); the rendered `STANDARD.md`. A change of the text of
"randomized subject" changes what the reader reads and no hash. Today the
version label (H1) hides this; once H1 is settled by (a), the manifest
should take `catalog.yaml#terms.<term>` for the terms whose entry is the
unit's, and the house's files of a table family for that family (or the
ADR names them as outside the hash).

### N3. The hash of a folder reads the file system, not what git tracks

`units.py:76-89` (`_tree`) skips only `__pycache__` and `.pyc`/`.pyo`.
Any other file under `skills/<unit>/`, `skills/core-reader/`,
`src/specfirst/compile/` or `src/specfirst/machine/` is hashed:
`.DS_Store` (macOS Finder; listed in `.gitignore`), `Thumbs.db`, an editor
swap file, a `*.orig` of a merge. Acceptance 1 of #46 is "the same on
Linux and macOS clones". Settle: hash only the files `git ls-files`
lists (through `specfirst.paths.git_env`), or skip what `.gitignore`
ignores, and refuse (rather than hash) an untracked file.

### N4. What the trace cannot see is not said where the claim is made

`trace.py:22-28, 53-63, 130`. Not seen: a read that does not go through
Python's `open` (Arrow and pyarrow open Parquet files in C++; a
subprocess); a read served from an in-process cache filled before the
recording (`compile/catalog.py:150-153`, `_YAML_CACHE`, gives a copy with
no `open` when the file is unchanged; in the gate one process reads kit
files many times); `os.open(name, dir_fd=fd)` gives a relative name that
`examine` resolves against the current folder, not against `fd`
(`shutil.rmtree` does this inside the recorded block; harmless today, a
false attribution in general); a path that differs in case on a
case-insensitive folder of a Windows drive. The module docstring and the
report's Limits name the first; ADR-031 decision 11 names none, and the
proposed PLAN 11.2 text says the trace "shows no twin, no seed, no other
kit, and of gold only the listed files". Settle: state the limits in the
ADR and in the PLAN text (Q4).

### N5. A trace problem is known before the reader starts, and the paid run goes on

`runs.py:437-445`: `opened` is computed, then `adapter.run` starts the
reader, and only `made["passed"]` (line 521) takes the trace into
account. A trace problem (a real one, or a false positive on a new
machine layout) on the kept dry run of arm R spends up to USD 5 and then
fails. Refuse before the reader starts when `opened["problems"]` is not
empty (at least for arm R), as `parse_inputs` refuses before anything is
written; or run the stub with the same folders first. Worth doing before
the paid run.

### N6. The three proofs and `task.problems` all take the allow list as their reference; the gate's check "allow list" does not hold it

`leak.scramble` leaves a taken file alone, the trace's gold set in
`runs.run` is `task.taken`, and `task.problems` with a stage protects
what `considered` refuses. A wrong rule in `target_of` (say one that
takes `gold_decisions` at stage C under `inputs/extra/`) passes all of
them. Only the unit test `test_the_allow_list_gives_every_file_of_a_kit_
a_kind_and_counts_it` pins the taken kinds (C/docs and T). The gate's
`allow_list` (`gate2b.py:332-356`) prints the counts and holds none of
them, and its term `len(plan) == len(files) + 1` cannot fail. Settle:
hold the taken kinds per case in the gate against the table of ADR-031
decision 9.

### N7. The out/ half of the kept-run check does not involve the scrambled copy

`gate2b.py:555-564`: the task is built from the scrambled copy, but
`binding.output_problems` writes out/ again from the transcript with the
oracle answers of the original kit (`gendocs.read_oracle(folder)`); it is
the check "arm R" of read-2a again and cannot fail because of the
scramble. The gate line ("its task built from the scrambled copy ..., and
its out/ written again from its transcript: the task it read, the files it
wrote") reads as if both halves were on the copy. Issue #44 item 2 asks
"Replaying the kept run on it must give the same output files"; ADR-031
decision 10 states what is done. The stub's `same_outputs` shows only
that the harness writes nothing of gold into out/ (the stub acts by its
plan). Wording only, unless the owner wants the replay on the copy.

### N8. A kept record that holds the hash of only some of its units passes

`runs.py:864-868` (`kept_problems`) asks for a non-empty `units` dict and
string `core` and `machine`; `binding.problems` holds the binding equal to
the record. Nothing holds `set(units)` to the task's scope (ADR-031: "for
every unit in the scope of the task") or a hash to 64 hex digits. Add
`set(made["units"]) == set(made["task"]["units"])` (the gate's `records`
check does this for fresh runs, not for a kept one).

### N9. The allow list classifies a path of kit.yaml without normalizing it

`task.py:310-319` (`kind_of`) matches prefixes on the string as kit.yaml
gives it: `inputs/house/../../gold/decisions.jsonl` is kind `house` and is
taken to the same relative target. Today it is caught later (the task path
`gold/...` is outside `ALLOWED`; the trace normalizes it to `gold/`), and
kit.yaml is written by the generator. Refuse a path with `..`, a leading
`/` or a backslash in `considered`, so that the list itself holds.

### N10. A citation of a person's input is not held to the file

`outputs.py` (`_answer_problems`): an anchor `person/<item>` is accepted
when the task holds the item; the quote is not compared with the file,
though TASK.md asks for "the words of the file as the quote". The same
holds for `ask-<n>` today, so this is consistent; say so in ADR-031
decision 7, or check the quote.

### N11. A test leaves a fake sealed kit beside the module's kit

`tests/unit/test_harness.py:923` creates `kit_dir.parent / "kit-sealed"`
with a `kit.yaml` and does not remove it (the gate removes its own in a
`finally`). Harmless in the module as it is; a later test that treats the
kit's folder as a folder of kits meets it. Remove it at the end of the
test.

## Questions for the owner

- Q1 (scope). H1: is a unit the same unit across versions of the
  standard when its content is the same (H1 (a), the reading of issue #46
  and its example), or is every unit of a new version a new unit (ADR-031
  as written, H1 (b))? (a) changes every unit hash; settled before the
  kept dry run of arm R is made again, that run's hashes are current from
  the start (after it, they read "not current"; no new paid run is
  needed either way, ADR-031 decision 4).
- Q2 (scope). H2: the issue's rule compares five things. Should two
  scores also pair only on the same arm, stage and condition, and only
  between runs of the model (not the stub)?
- Q3 (scope, SME). `outputs.yaml` lists the outputs whose gold decision
  `tfl.output.include` is `included`, and that decision is scored for
  `tfl-ae-summary`; `extra:shells` gives the rows and columns of the blank
  shell, which other scored decisions of the family decide. So a run of
  the set `person` or `extra` is given the value of scored decisions. That
  is how #51 measures "what a person's inputs are worth"; please confirm
  that the round record (#47) is to report those decisions by selection
  and not as reading results.
- Q4 (PLAN.md, point B). The proposed text for 11.1 and 11.2 at the end of
  ADR-031 repeats the claims of H1, H3 and N4 ("Scores pair only on an
  equal selection, equal hashes and an equal model"; "A task built from a
  copy of the kit whose gold is scrambled has the same bytes"; "A trace
  ... shows no twin, no seed, no other kit, and of gold only the listed
  files"). It should follow the fixes before the base session approves it
  on the owner's behalf.

## What I checked and found sound

- Input set `docs` gives the task of before on the same kit. `render` with
  `DOCS` adds no line (the two new blocks are conditional on
  `inputs.person` and `inputs.extras`), so TASK.md is the same text;
  `render_real` passes the set through and is otherwise unchanged. The
  files: the old builder took the two documents by `is_file`, the house
  and SDTM trees by `rglob` and, at stage T, `gold/data/adam/*.parquet` by
  `glob`; the new one takes what kit.yaml lists by the same rules
  (`house` and `sdtm` take nested files, `adam` only files directly in the
  folder). A generated kit's kit.yaml lists every file (`all_files`, after
  `person.write`), and so does the pilot folder of `harness/pilot.py`
  (`rglob` before kit.yaml is written), so the tier C pilot task at stage T
  gets the SAP, the house and the two ADaM files as before. The unit test
  holds C and T against the old rule.
- No item outside the registry reaches a task: `parse_inputs` refuses an
  unknown set, `extra` without items, an unknown or repeated item, items
  on `docs` or `person`; an `Inputs` built by hand is re-parsed from its
  label in `build`. `runs.run` parses before it writes anything;
  `command.main` too. `inputs_problems` refuses a record with an unknown
  set or item, an extra on a set that is not `extra`, wrong names, a wrong
  selection, a missing SHA-256.
- No person file in a `docs` task: `target_of` takes `person` only for the
  names of `inputs.person` (empty for `docs`); `task.problems` with a stage
  refuses the path and, anywhere in the folder, the bytes. Canaries: in a
  `docs` run the two files are sources (`kit_canaries`), in a `person` or
  `extra` run they are not, and their text is task text either way; the
  kept check uses the set of the record. `bin/check` reads the set from
  task.json.
- `person.problems` admits exactly the rule's output: the keys of both
  files, the format, the fixed questions in order with their texts, the
  form of each answer, equality with what the design states (else "a
  derived value"), equality of the outputs with `planned`, the bytes, and
  no other file in `inputs/person/` (it lists the folder). The rule reads
  only the design (placebo arm, planned populations, cutoff) and gold's
  `tfl.output.include`. `kits.check` reaches it once the hashes agree; the
  plants rewrite kit.yaml so that it is this check that finds them.
- `kind_of`: every folder rule ends with `/`, so `inputs/house2/`,
  `twinx/` and the like fall to `other`; suffix rules take only files
  directly in the folder (the gate and the test plant a nested Parquet
  file); rule order puts `define.xml` before the ADaM rule and the shells
  before `results`.
- Record version 2 and binding format 2 are written as ADR-031 decisions 3
  and 4 say; the hashes and the trace are computed before the reader
  starts (a `UnitError` stops the run before any spend); `keep` does not touch
  the run folder, and `binding.make` reads the hashes with `.get`.
  `kept_problems` refuses a record of version 1, another selection, a
  trace with problems or with `sealed`, missing hashes; `binding.problems`
  refuses a binding whose hashes differ from the record or are missing.
- The trace on an honest run, including a Windows reader with the kit,
  tasks and runs on `/mnt/c`: the recorded steps open kit.yaml, the taken
  files, `gold/oracle.yaml`, the checkout, and the task and run folders
  (`apart`); `windows_home` runs `cmd.exe` (no `open` event); the listing
  of the tasks folder is `apart`. I found no step that would give a
  problem. An exception in the block resets the state (`finally`); a
  nested recording is refused; bytes paths are decoded; the hook is added
  once per process. One layout would give false positives: a seed file
  whose folder holds the checkout or the Python environment (a module
  imported for the first time inside the block opens its file there);
  none of the recorded steps imports lazily today.
- Every plant of `gate2b` that filters by words fails for the reason it is
  planted for; the others (`gate._holds` with any problem) can only fail
  for that reason in the code as it is (I traced each), with one caveat:
  in `gate2b.kept` the plant "a builder that copies gold into TASK.md" is
  `binding.task_problems` unfiltered, and today it is "found" because the
  kept task is of the old kit, whatever the builder does. The check still
  fails then on its honest half (`passed` needs that half), so this
  misleads only the log line; filter it to `TASK.md`.
- The new steps after the reader in `runs.run` (`outputs.problems` and
  `task.problems` with the set, `kit_canaries` with the set) take a set
  already parsed and raise nothing new.
- `PLAN.md`, `standard/` (schemas, frozen versions, the method registry)
  and `env/` are not changed. The signatures of `task.build`, `render`,
  `problems`, `protected_hashes`, `kit_canaries`, `outputs.problems` and
  `binding.make` keep their old calls working; the read-2a gate still
  calls `task.problems` without a stage.

## What I could not check

- I ran nothing (the machine is shared and the lock queue long; every
  finding could be read from the code): not the unit tests, not the gate,
  not a stub run. The counts in H3 (how many records keep their status,
  value or source under the rotation) are not measured; the gate log can
  print them.
- No Windows run and no paid run; the trace on a real Windows reader is
  read from the code only.
- The scorer's treatment of a record cited `person/<item>` (ADR-031
  decision 7, issue #47) is outside this part.

## Pass 2, part 1: the fixes (not signed yet)

Reviewed: `git diff b7a5e59..8b55e5c` on `track/read`: `00d076c` (H1 to
H3, N3, N5 to N9, N11 in code), `ed932cf` (N2), `456ffb4` (ADR-031,
state, report, lessons 107 to 109, numbered 93 to 95 before the merges
of main) and `8b55e5c` (PLAN.md sections 8, 11.1
and 11.2 take ADR-031's text; a record without `reader.adapter` counts as
`claude-code`; `runs.design_features`). Date: 2026-12-07. The gate logs of
the clean clones and the remade kept dry run come in part 2; this part
does not sign.

How: read from the diff and the files at `8b55e5c`, as in pass 1. One
targeted run was queued, under `flock /run/lock/specfirst-heavy.lock
taskset -c 0-3` from a script outside the worktree, with no bytecode or
pytest cache written: five tests of `tests/unit/test_units.py` (the new
test of H1, the manifest, the shared rows with N2, the skipped files of
N3, the pairing). It had not reached the lock when this part was written;
nothing here rests on it (P2-H1 is read from the code, and the gate log
of part 2 will show it). No gate, no suite, no model; no shell of mine
ran `python -m specfirst.paths`.

Result of part 1: every finding of pass 1 is settled in code or as a
stated limit, but the evidence of H1 does not run: the new unit test and
the gate's copy of the standard as `@99` both stop on a `UnitError`
(P2-H1, blocking; a small fix). Six new points do not block (P2-N1 to
P2-N6). Not signed: part 2 (the gate logs, the remade kept dry run)
follows.

### Finding by finding

| Pass 1 | Now | Where |
| --- | --- | --- |
| H1 | settled in design, NOT yet in evidence (P2-H1): catalog and house files stand as `catalog/...` and `house/...`; `RENDERED` matches both forms of the version sentence in all four rendered skills (line 3 plain, line 8 with backticks and "version"), each on one line; core-reader has no such sentence; the test's plant (a note after the house label) shows the pattern hides nothing else | `units.CATALOG_PART`, `HOUSE_PART`, `RENDERED`, `skill_sha256`; `test_a_unit_is_the_same_unit_in_another_version_of_the_standard`; `gate2b._next_version` |
| H2 | settled: pairing also needs equal arm, stage, condition and `reader.adapter` (`units.SAME`); `runs.run` writes `none`, `stub` or `claude-code`, so stub against model and S against C no longer pair; tests and gate plants for each; see P2-N2 for the default of `8b55e5c` | `units.py` 266-314 |
| H3 | settled in code: `leak.changed` changes every non-key field of every record (a text reversed and marked, anything else wrapped), `changed_oracle` every field of an answer but `decision` and `unit`, `_nothing` only for an empty file. The scrambled run still runs: `canary.reader_views` skips citations that are not a list of dicts, `oracle.write_oracle` takes the changed `answer`. No check fails if the change is undone (P2-N1) | `leak.py` 73-106, 167-175 |
| N1 | settled as a limit: ADR-031 decision 1 ("Two limits"), report | |
| N2 | settled: terms by entry (`catalog/catalog.yaml#terms.<name>`), a family's ARS and layout templates by `house.yaml` (`ars.families`, `layout.families`, keyed by unit) and `ars/common.yaml` with an ARS template; tests plant a term and one family's layout. STANDARD.md and the ADaM parent specs are a stated limit; see P2-N5 for its wording | `units.py` 158-169 |
| N3 | settled: dot names (file or folder), `Thumbs.db`, `desktop.ini`, `.pyc`, `.pyo`, `.orig`, `.rej`, `.swp`, `~`, tested; `git ls-files` of every hashed folder (skills, catalog@3, open-default@3, compile, machine) holds no file the list skips | `units.py` 76-79, 107-128 |
| N4 | settled: ADR-031 decision 11, the report's limits and PLAN.md 11.2 (C library, subprocess, with a pointer to decision 11) | |
| N5 | settled: `runs.run` takes `_no_reader` when `inputs.trace` has problems, before any arm; the test holds the message | `runs.py` 461-471 |
| N6 | settled: `TAKEN` by (stage, set), `NEVER`, two documents; the unit test holds the same kinds (test_harness 859-869). See P2-N3 | `gate2b.py` 389-412 |
| N7 | settled: the log line and ADR-031 decision 10 say the out/ half uses the kit's own oracle. See P2-N4 | `gate2b.py` 630-634 |
| N8 | settled in code: a v2 kept record's `units` must be its task's units. No plant (P2-N6) | `runs.py` 887-894 |
| N9 | settled in code: a backslash, an empty, `.` or `..` part gives `other`; a real path of kit 4 has none. No plant (P2-N6) | `task.py` 310-326 |
| N10 | settled as a limit: ADR-031 decision 7, report | |
| N11 | settled: `finally` in the test (the gate had one already) | test_harness 958-972 |
| Pass-1 caveat (`gate2b.kept` leaky plant) | settled: filtered to problems that name `TASK.md`; with a current kept run that file is the only one that differs | `gate2b.py` 638-642 |
| Q1 to Q4 | settled by ADR-031 point D (owner's standing answer through the base session); Q4: PLAN.md 8, 11.1, 11.2 now carry the text, and it says what the code does (11.1's "the same across versions" holds once H1's evidence runs) | ADR-031, PLAN.md |

### New in pass 2

**P2-H1 (blocks). The evidence of H1 stops on a `UnitError`.**
`units.hashes(root, ...)` always hashes `core` and `machine` under the
`root` it is given (units.py 244-251: `shared_hash(root, MACHINE)` ->
`_tree(root, "src/specfirst/compile")`, which raises "no such file or
folder in the checkout" when the folder is missing). The copy of the
standard as the next version holds `standard/` and `skills/` only: in
`test_a_unit_is_the_same_unit_in_another_version_of_the_standard` the
copy is `tmp_path/next` and `hashes_of()` calls
`units.hashes(other, ...)["units"]`; in the gate, `gate2b._next_version`
calls `units.hashes(copy_of / "next", ...)` on a folder it fills with the
catalog, the house and `skills/` only. So the test fails with an error
at its first `hashes_of()`, and the gate's check "unit hashes" raises
before it prints the line of the next version. Fix: take the unit hashes
alone there (`units.unit_hash(root, unit, catalog, house)` for each
unit), or copy `src/specfirst/compile` and `src/specfirst/machine` into
the copy too. The design under test is right (table above); only the
proof does not run. I read this from the code; the targeted run above was
still queued.

**P2-N1. H3's fix has no check that fails when it is undone (rule R5).**
`test_gold_has_no_influence_on_a_task` and the gate's check "scrambled
gold" count the records whose `statement` differs and the answers whose
`answer` differs. The rotation of pass 1 passes both (statements are one
per record, the answers were reversed already), so going back to it, or
a `changed` that returns a non-text value as it is, fails nothing. Add,
record by record, that every field but `id` and `unit` differs, and for
every answer every field but `decision` and `unit`; the gate can print
that count by field.

**P2-N2. A record without a reader pairs again (8b55e5c).**
`units.adapter_of` now gives `claude-code` for a record without
`reader.adapter`. Two records with neither a model nor an adapter (no
`reader` at all) then pair: `model_of` is None on both sides, and the
`is None` test of `SAME` no longer fires for the reader. `runs.run` always
writes the adapter (`none`, `stub`, `claude-code`), so no record of this
harness is touched; a hand-made or foreign record is. The new test holds
only `reader: None` against a full record. Suggest: default the adapter
only when the record names a model, or make a missing model not
comparable unless the adapter is `none`.

**P2-N3. The failure line of `gate2b.allow_list` prints braces.**
`" or does not refuse all of {sorted(NEVER)}"` is a plain string joined
to an f-string (gate2b.py 410-411), so the log shows the braces, not the
kinds. Seen only when the check fails.

**P2-N4. The kept check's label looks at the first problem only.**
`gate2b.kept` says "the task it read" unless `found[0]` starts with
`task:` (gate2b.py 630-634). `binding.task_problems` can put `binding: no
binding.json ...` first and a `task:` problem after it; the line then
says "the task it read" beside a failing check. Log only: `passed` uses
every problem. Test for any problem that starts with `task:`.

**P2-N5. The limit of decision 1 does not say what it means for
pairing.** ADR-031 decision 1 says the house's STANDARD.md and the ADaM
parent specs are in no unit hash, but "in the task, so in the task ID".
True (a kit copies the whole house into `inputs/house/`, and the task
takes it), but the pairing rule compares no task ID (a train task and a
test task always differ). So a new house version that changes only
`adam/adae.yaml`, or the `adam:` section of `house.yaml` (columns,
`optional`, `without`), changes no unit hash, no machine hash, and two
scores across it pair. Say so in the limit, and name `house.yaml`'s own
sections with it.

**P2-N6. N8 and N9 have no planted test (rule R5).** One assertion
each: a v2 kept record whose `units` hold one of its task's two units is
refused by `runs.kept_problems`; `kind_of` gives `other` for
`inputs/house/../../gold/x`, for a backslash path and for `/kit.yaml`.

**8b55e5c otherwise.** PLAN.md sections 8, 11.1 and 11.2 carry ADR-031's
closing text, with the base session's one edit of 11.2, and say what the
code does; no file of `standard/` or `env/` changed in
`b7a5e59..8b55e5c`. `runs.design_features` changes nothing on the slice:
no generator on this branch writes `design.features` into kit.yaml. For
the pilot's folder it allows only `name: value` lines of the stated
features, and its test plants a gold line beside them that stays a
canary. That the pilot's task gives those features to the reader is a
claim of read-1b and score-parts; I did not check it.

### For part 2

- P2-H1 fixed, and the new test and the gate's check "unit hashes"
  shown passing (the line of the next version: "the same hashes of every
  unit", then the plant `[mod-ae-emergence]`).
- The gate logs of read-2b, read-2a, read-1a, gen-2a, gen-3a from clean
  clones, and the remade kept dry run (record version 2, binding format
  2, its units current, the check "kept dry run" of read-2b and "arm R"
  of read-2a passing).
- P2-N1 to P2-N6 at the authors' choice; none blocks.

## Pass 2, part 2: the evidence, the remade kept run, the merges

Reviewed: `git diff 8b55e5c..854c01c` on `track/read` (worktree at
`854c01c`, clean): `4fc0bc6` (PLAN.md 11.2, "every other file") and
`f44c176` (P2-H1, P2-N1 to P2-N6); `f762bf2` (the kept dry run made again
as `R-task-65d0aae26078`, ADR-031 decision 6 and point A cite SME-75);
the merges of main `dbab21f` (`13681a1`, ops-1), `e5bb6db` (`d386251`,
std-3), `fdcf341` (`3c4ef98`) and `e6a98d1` (`9d41fad`, read-2c); and
`854c01c` (six gate logs, the report's section "On clean clones", the
state). The whole change against main: `git diff 9d41fad...854c01c`, 41
files; no file of `standard/`, `env/` or `standard/schemas/`. Date:
2026-12-08.

How: read the diffs, the kept run's files and the six logs. The run that
part 1 queued (five tests of `tests/unit/test_units.py`, see above) ran
at `f44c176`, after the fix of P2-H1: 5 passed. Nothing else run.

Result: SIGNED (pass 2). Every blocking finding (H1 to H3 of pass 1,
P2-H1 of pass 2, part 1) is settled in code and shown in a gate log of a
clean clone; every non-blocking finding is settled or stated as a limit;
the kept dry run is made again, current, and passes the checks of
read-2b and read-2a. One new point does not block (P2b-N1).

### The findings of part 1

| Finding | Now | Evidence |
| --- | --- | --- |
| P2-H1 | settled: the test and `gate2b._next_version` hash the units alone in the `@99` copy (`units.unit_hash` per unit) | read-2b.gate.log 94-95: "the same hashes of every unit", then the plant `['mod-ae-emergence']`; the unit suite of every log, `2145 passed` |
| H1 | settled, with P2-H1 | as above |
| H2 | settled | read-2b.gate.log 104-111: another unit, machine, selection, model, the stub reader, another arm, a record of version 1, each "not comparable"; stage and condition in the unit test |
| H3 | settled, and held (P2-N1) | read-2b.gate.log 154-167: four cases, the same bytes, each plant found; `test_gold_has_no_influence_on_a_task` holds that no field but the key keeps its value, in gold's decisions and in the oracle's answers, with the rotation of the first version as its plant |
| P2-N1 | settled | as above |
| P2-N2 | settled: `adapter_of` gives `claude-code` only to a record that names a model; one that names no reader pairs with nothing (the test: "reader: None against None"); ADR-031 decision 3 and the state say so | units.py, test_units |
| P2-N3 | settled: the line is an f-string | gate2b.py 414 |
| P2-N4 | settled: "NOT the task it read" on any problem that starts with `task:` or `binding:` | gate2b.py 634-635 |
| P2-N5 | settled: the limit of ADR-031 decision 1 and of the report names the ADaM parent specs, STANDARD.md and the `adam` section of house.yaml, and says pairing does not see them | ADR-031, report |
| P2-N6 | settled: five paths not in normal form give `other` and are not taken; a kept record with the hash of one of its task's four units is refused | test_harness |
| N1 to N11, Q1 to Q4 | as in part 1 (settled or stated limits); the gate checks of N6 and N7 and the unit tests of N5, N8 and N9 pass in the logs | read-2b.gate.log |

### The kept dry run made again

- `R-task-65d0aae26078` replaces `R-task-aa55fc6174d0`, which is gone
  from `src/specfirst/harness/kept/`. run.json: record 2, arm R, stage
  C, condition notes, selection `docs` with no items, reader
  `claude-code`, model and models used `claude-opus-5-5`, CLI 2.1.327, 23
  turns, USD 0.784189 against a budget of 100 turns, 2700 s and USD 5.0
  (the cap of `--keep`, under the owner's pre-approval of kept dry-run
  remakes); `over_budget` empty, `valid`, `passed`, no canary hit, no
  task problem, no tool changed. Its trace: 44 files of the kit opened
  before the run, of gold only `gold/oracle.yaml` (the run's copy for
  `bin/ask`), nothing sealed, no problem. Its `units` are the task's four
  units (N8).
- binding.json: format 2; `units`, `core` and `machine` equal those of
  run.json; the kit part names generator `read-2b.1`, catalog
  `specfirst-m1` 3, house `open-default@3`; the registry part the four
  reached entries. No home folder, user name or address in the kept
  files; the deny list's `//wsl.localhost/...` share is a host
  pushcheck allows.
- The checks: read-2b.gate.log 204-217 (record 2, binding 2, every hash
  current, its task built from the scrambled copy is the task it read,
  its out/ written again from its transcript, three plants found);
  read-2b.read-2a.gate.log 398-441 ("arm R, kept dry run": the task
  built again is `task-65d0aae26078`, within budget, valid, canary scan
  clean; 22 of 23 values, `disp.status.record` wrong as in every run
  before, 21 of 21 cells on the visible data and on the twin); read-2c's
  conversion check reads it too (read-2b.read-2c.gate.log 129). The unit
  test `test_a_kept_run_is_held_to_the_cap_it_was_given`, which failed
  on the old run, passes in every log.
- The report's section "The kept dry run, made again" shows the command
  and its output (R8) and agrees with run.json (cost, tokens, asks, the
  score); the state and ADR-031 cite SME-75 for the three start
  questions, still pending SME review.

### The merges of main

- Where main and the part change the same file (CLAUDE.md, cli.py,
  gates.py, harness/__init__.py, harness/command.py), the combined diff
  of each merge (`git show --cc`) shows the lines of both sides set side
  by side and none dropped: in `e6a98d1` the gates read-2b and read-2c
  and their helpers, the module lists, the two additions to CLAUDE.md's
  line of the harness; in `dbab21f` and `e5bb6db` the commands and gates
  of ops-1 and std-3 beside the part's. read-2c adds modules of its own
  (answers, api, apicommand, apigate, ledger, workflow) and changes none
  of the part's modules but harness/__init__.py and harness/command.py,
  beside its lines. No merge touches gen/, the part's other harness
  modules (units, task, leak, trace, runs, binding, outputs, record,
  gate2b) or test_units.py and test_harness.py.
- An API run writes `api.json`, not `run.json` (ADR-037 decision 13): no
  record of it meets the pairing rule today; the report states moving its
  keys into record version 2 as a later step, its new last limit.
- The lessons of this part are 107 to 109 (part 1's text corrected).
- The merges did not make the kept run stale: in every log its units,
  `core` and `machine` are current, and the task built again is its task.

### The gates on clean clones

Six logs, each `gate <wp> at commit e6a98d1... (clean)`, each with
`2145 passed, 77 deselected` and every check PASS: read-2b 15 of 15,
read-2a 19 of 19, read-1a 14 of 14, gen-2a 13 of 13, gen-3a 15 of 15,
read-2c 18 of 18. `854c01c` adds only these logs and two docs to
`e6a98d1`, so they are the gates of the code under review. In the
read-2b log, 52 lines say `planted, ...` and none says `NOT FOUND` or
`NOT as it must be`; no log holds `FAIL`. Doctor's three notes of system
packages newer than the lock (ca-certificates, git, libssl-dev) are
notes; the check "environment" passes with them ("doctor: ok").

### New in part 2

**P2b-N1 (does not block). Why the kept task changed.** The report and
the state say the generator `read-2b.1` "changes kit 4 (it adds
inputs/person/), so its task". A task of the set `docs` does not take
inputs/person/. The old and new task differ in its 23 SDTM files only
(task.json of both runs: the same 95 file names, every other hash
equal), because the generator writes its version into every SDTM
dataset and the Define-XML (gen/study.py 58, 128, 136). The remake was
needed all the same (CLAUDE.md: a change of GENERATOR needs it); only the
stated reason is not the cause. One sentence in the report and the state
would say it.

### Verdict

Signed for `854c01c` (the code of `e6a98d1`): issues #46, #51 and #44 as
ADR-031 carries them out, PLAN.md sections 8, 11.1 and 11.2 as applied,
and the kept dry run `R-task-65d0aae26078`.

**It does not cover:**
- the SME review of the three start questions (SME-75) and of their
  rules;
- record version 2 for an API run (a later step, stated as a limit);
- the round record's treatment of decisions a set `person` or `extra`
  gives (issue #47, ADR-031 point D, Q3);
- a Windows run of the trace, and the claim that the pilot's task gives
  `design.features` to the reader (read-1b, score-parts).

Verdict: SIGNED
