# read-2b: the hash of a unit, the input set of a run, leak proofs that do not rely on the reader (report)

Part read-2b of the read track: issues #46, #51 and #44. Choices:
docs/decisions/ADR-031.md. Code: `src/specfirst/harness/` (`units.py`,
`trace.py`, `leak.py`, `gate2b.py`, and changes of `task.py`, `runs.py`,
`record.py`, `binding.py`, `outputs.py`, `command.py`),
`src/specfirst/gen/person.py`, `tests/unit/test_units.py`,
`tests/unit/test_harness.py`. Gate: `specfirst gate read-2b`. No check
calls a model; the kept dry run of arm R was made again once (below).

## What was built

| Piece | Where | What it does |
| --- | --- | --- |
| unit hash | `harness.units`, `specfirst unit hash\|current\|pair` | SHA-256 over a sorted manifest of (path, SHA-256) of what makes a unit up; `core` and `machine`; whether a record is current; whether two records pair |
| record version 2 | `harness.record`, `harness.runs` | `run.json` names `units`, `core`, `machine`, `inputs` (set, items, selection, the counts of the allow list, the trace) |
| binding format 2 | `harness.binding` | `binding.json` of a kept run holds the record's hashes; the check holds them equal to the record |
| input sets | `harness.task` (`INPUT_SETS`, `Inputs`, `EXTRAS`), `--inputs` | `docs`, `person`, `extra:<names>`; a registry of extras (`shells`, `define`); an item outside it is refused |
| person inputs | `gen.person`, `gen.kits` | `inputs/person/outputs.yaml` and `start.yaml` of every generated kit, from gold by a fixed rule; the check of the generator holds them to it |
| allow list | `harness.task` (`KINDS`, `considered`, `counts`) | every file kit.yaml lists gets a kind and is taken or refused per stage and set; the builder copies only what the list takes |
| scrambled gold | `harness.leak` | a copy of a kit with its answer side scrambled (every field of gold's decisions and of the oracle's answers changed but which decision it is); the task of both must be the same bytes; `leaky_build` is the plant |
| trace | `harness.trace` | an audit hook (PEP 578) records what the steps before a run open and list; the result is in the record, and a problem fails the run before a reader starts |
| gate | `harness.gate2b`, `specfirst gate read-2b` | eight checks of its own, each with planted defects |

## Review pass 1 and what changed

A fresh-context reviewer read the work at `b7a5e59`
(docs/reports/read-2b.review.md) and did not sign. Its findings and what
was done (commits `00d076c`, `ed932cf`):

| Finding | What was done |
| --- | --- |
| H1: catalog and house paths carried the version, so every unit changed with every new version | files of a version stand as `catalog/...` and `house/...`; the sentence of a rendered skill that names the versions is normalized; the gate copies the standard to `@99` and holds every hash equal, then changes one note and holds that only that unit changes |
| H2: the stub reader records the default model; arms S and C record none: they paired | pairing also needs equal arm, stage, condition and reader adapter (`units.SAME`) |
| H3: the scramble rotated records only: a field two records share, and the oracle's values, kept their bytes | every field but the key is changed (`leak.changed`); every field of an oracle answer but `decision` and `unit` |
| N2: catalog terms and house templates were in no unit hash | both are now parts of the unit |
| N3: the hash of a folder took every file on disk (`.DS_Store`, `Thumbs.db`, an editor's swap file, a `.orig`) | those are skipped |
| N5: a trace problem was found after the reader had run | no reader starts |
| N6: the gate's check "allow list" printed the counts and held no taken kind | it holds the taken kinds per stage and set (ADR-031, decision 9) and the kinds never taken |
| N7: the gate's line read as if out/ were written again on the scrambled copy | the wording says the out/ half uses the kit's own oracle (ADR-031, decision 10) |
| N8: a kept record holding the hash of only some of its units passed | its units must be its task's units |
| N9: `kind_of` classified `inputs/house/../../gold/x` as `house` | a path not in normal form is of no kind |
| N11: tests left a file beside the kit on failure | removed in `finally` |
| N1, N4, N10 | limits, below and in ADR-031 |

Q1 to Q4 of the review went by recommendation under the owner's standing
answer (ADR-031, point D). With them, by the base session: a record that
names no reader adapter counts as one of the CLI (`claude-code`), so the
records of today keep pairing while a run of the API never pairs with one
of the CLI; the canary scan draws no canary from `design.features` of a
kit's kit.yaml (the pilot's folder from read-1b states them, and the task
gives them to the reader; score-parts, its review's F10); PLAN.md sections
8, 11.1 and 11.2 take ADR-031's text (point B).

The review's pass 2, part 1 (at `8b55e5c`) found the evidence of H1 did
not run: the copy of the standard at `@99` holds no `src/`, and
`units.hashes` hashes the machine too; the test and the gate's check now
hash the units alone there (P2-H1). With it: every field of the answer
side is held changed field by field, with the first version's rotation as
the plant (P2-N1); a record that names no reader at all pairs with nothing
(P2-N2); two lines of the gate's log (P2-N3, P2-N4); the limit of what the
house states for every unit (P2-N5); planted tests of N8 and N9 (P2-N6).

## The kept dry run, made again

The kept dry run of arm R was record version 1 with a binding of format
1, and the generator `read-2b.1` changes its task: the version of the
generator stands in every SDTM file of a kit and in its Define-XML
(`gen.study`), and the task takes them (inputs/person/, which the version
also adds, is not in a task of the set `docs`; review P2b-N1). It was
made again once, on 2026-12-07, at `f44c176`, under
the owner's standing pre-approval of kept dry-run remakes (a cap of USD 5,
set in the run by `--keep`); the base session confirmed it as the only
remake of the part. Kit 4 of the gate seed was written as the gate writes
it (`gate.SEED`, `genkits.generate_apart`), outside every checkout; the
task and run folders lie on a Windows drive outside every checkout, as
the CLI needs.

```
$ specfirst run arm <kit-004> --arm R --seed gen-2a/kit-4 --tasks <T> --runs <R> --keep --score
run R-task-65d0aae26078: arm R, stage C, condition notes, kit sfrrl2uh (train), task task-65d0aae26078 (23 decisions)
  reader: claude-code, model claude-opus-5-5, used ['claude-opus-5-5'], CLI 2.1.327
  cost: 23 turns, 82.3 s wall, 66.0 s API, tokens in 22 out 8624 cache write 65001 cache read 458067, USD 0.7842 (CLI: 0.7841893999999998)
  budget: {'turns': 100, 'seconds': 2700, 'usd': 5.0}: within
  inputs: selection docs
  allow list: 42 files of the kit taken (documents 2, house 17, sdtm 23), 91 refused (adam 2, answers 1, design 1, gold_decisions 1, gold_other 7, layouts 1, manifest 1, person 2, results 7, shells 1, specs 26, standard_form 3, study 1, twin 37)
  trace: 44 files of the kit opened before the run, of gold ['gold/oracle.yaml']; nothing sealed
  units: mod-treatment 66ba06a232a6, mod-populations f2d0afb04259, mod-ae-emergence 230d80ceb478, tfl-ae-summary 4a79d4512ced, core 57a75acf07a8, machine c3902f438359
  outputs: decisions.jsonl 23 lines, questions.jsonl 2 lines, unmapped.jsonl 0 lines
  asks: 2, answered 2; pop.efficacy.rule (mod-populations); ae.related.values (mod-ae-emergence)
  output files: valid
  task folder: holds only what a reader may see
  canary scan: 31390 canaries from 110 files; clean
  permission denials: 2
  RUN R-task-65d0aae26078: PASS
kept in .../src/specfirst/harness/kept/R-task-65d0aae26078
...
  asks: 2 given, 2 in gold (decisions with the status asked), 2 of them right; precision 1.00, recall 1.00
  decisions a reviewer would have to change: 1
    disp.status.record (mod-populations), house_default: gold {"rule": "disposition_event"}; the candidate (given) has {"rule": "disposition_event_by_subcategory", "subcategory": "STUDY PARTICIPATION"}
...
  visible: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
  twin: cells correct: 21 of 21 gold cells (an output that was not produced counts as wrong)
case sfrrl2uh, arm R: not every score is 100%
```

22 of 23 values are right; `disp.status.record` is wrong, as in every run
before, and these data cannot show it. The oracle file is the one file
of gold the steps before a run open (the run copies it for `bin/ask`);
the trace names it and finds nothing sealed. `R-task-aa55fc6174d0` is
removed. The check of the kept run and whether its hashes are those of
the checkout:

```
$ specfirst run check src/specfirst/harness/kept/R-task-65d0aae26078 --kit <kit-004> --seed gen-2a/kit-4
kept run R-task-65d0aae26078: PASS
$ specfirst unit current src/specfirst/harness/kept/R-task-65d0aae26078
run R-task-65d0aae26078: mod-ae-emergence: current
run R-task-65d0aae26078: mod-populations: current
run R-task-65d0aae26078: mod-treatment: current
run R-task-65d0aae26078: tfl-ae-summary: current
run R-task-65d0aae26078: core: current
run R-task-65d0aae26078: machine: current
```

Its binding.json is format 2 (ADR-017) and holds the record's `units`,
`core` and `machine`; run.json is record version 2, selection `docs`.
Model use of the part: USD 0.7842, reported to the base session.

## On clean clones

track/read took main four times after the kept run was made:
`13681a1` (ops-1, ADR-034, and the list of SME points) in `dbab21f`,
`d386251` (std-3) in `e5bb6db`, `3c4ef98` (std-3's state) in `fdcf341`,
and `9d41fad` (read-2c, ADR-037) in `e6a98d1`. read-2c overlaps
`harness/__init__.py`, `harness/command.py`, `gates.py` and CLAUDE.md;
both sides are kept (the gate read-2b beside read-2c's, the commands
`unit` and `run api|round|replay|workflow`). An API run writes `api.json`
(ADR-037, decision 13), so no record of it meets `run.json` (Limits).
The lessons of this part are 107 to 109, after main's last.

Six gates ran on clean clones of `e6a98d1`, each under its own hold of
the lock, one after the other, on 2026-12-08 (times EST): read-2b;
read-2a, whose harness this part changes and whose kept dry run it made
again; read-1a and gen-2a, whose kits the generator `read-2b.1` changes
(inputs/person/); gen-3a, the natural form of those kits; and read-2c,
whose reader takes the same task. Each ran the full unit suite with
main's tests, `2145 passed, 77 deselected`.

```
flock /run/lock/specfirst-heavy.lock taskset -c 0-3 \
  bash scripts/clean_clone_gate.sh <gate> <repo>/.git e6a98d1
```

| Gate | Time | Checks | Result | Log |
| --- | --- | --- | --- | --- |
| read-2b | 11:30 to 11:49 | 15 | GATE read-2b: PASS | docs/reports/read-2b.gate.log |
| read-2a | 11:49 to 12:09 | 19 | GATE read-2a: PASS (the kept dry run `R-task-65d0aae26078` checks) | docs/reports/read-2b.read-2a.gate.log |
| read-1a | 12:09 to 12:48 | 14 | GATE read-1a: PASS | docs/reports/read-2b.read-1a.gate.log |
| gen-2a | 12:48 to 13:15 | 13 | GATE gen-2a: PASS | docs/reports/read-2b.gen-2a.gate.log |
| gen-3a | 13:15 to 13:34 | 15 | GATE gen-3a: PASS | docs/reports/read-2b.gen-3a.gate.log |
| read-2c | 13:34 to 13:54 | 18 | GATE read-2c: PASS | docs/reports/read-2b.read-2c.gate.log |

The gate read-2b:

```
PASS  environment          0.5 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests         965.7 s
PASS  unit hashes          0.9 s
PASS  person inputs       20.9 s
PASS  input sets           0.5 s
PASS  allow list           0.0 s
PASS  scrambled gold       6.7 s
PASS  trace                2.2 s
PASS  run record           4.8 s
PASS  kept dry run         0.2 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE read-2b: PASS
```

52 lines of its log say `planted, ...`, each `found` or `as it must be`;
none says `NOT FOUND`. Its check "kept dry run":

```
kept run R-task-65d0aae26078: record version 2, binding format 2, selection docs
  the hashes of its units, of core and of machine in binding.json are those of its record: yes
  run R-task-65d0aae26078: mod-ae-emergence: current
  run R-task-65d0aae26078: mod-populations: current
  run R-task-65d0aae26078: mod-treatment: current
  run R-task-65d0aae26078: tfl-ae-summary: current
  run R-task-65d0aae26078: core: current
  run R-task-65d0aae26078: machine: current
  its task built from the scrambled copy of the kit (task-65d0aae26078): the task it read; its out/ written again from its transcript (with the kit's own oracle): the files it wrote
  planted, the kept run against the task of a builder that copies gold into TASK.md: found (task: built again, 1 files differ from the task the run read, for example TASK.md)
  planted, a binding file whose machine hash is edited: found (binding: `machine` of binding.json is not that of the record, or is missing (the hashes of the units, ADR-031))
  planted, its record with a stale hash of mod-ae-emergence: as it must be (not current)
```

The gate read-2a holds the same kept run to its task, built again, and
to its binding; its three plants of a kept run are found.

## Limits

- "Current" compares with the checkout the command runs in. On a checkout
  of `main` that is the issue's "on `main` now"; nothing fetches `main`.
- The harness, the scorer and the generator are in no unit hash (ADR-031,
  decision 2): the commit that scored a run is not in its record until
  issue #40 adds `provenance`.
- `units.<unit>.code` is read when a catalog names it. No frozen version
  does, so today no unit's hash covers code of its own; `machine` covers
  `src/specfirst/compile/` and `src/specfirst/machine/` for all.
- A person's input is not yet counted as an ask by the reading score
  (ADR-031, decision 7): a `study_input` value taken from
  `inputs/person/` scores as a guess. No decision of the slice is stated
  by a person's input alone. The rule belongs with the round record
  (issue #47).
- `extra:define` is in the registry and no generated kit has an ADaM
  Define-XML: a run that names it is refused.
- The trace sees Python's `open` and the listing of a folder. It does not
  see a read by a C library with its own file calls (Arrow's Parquet
  reader) or by a subprocess, a file served from a cache of the process
  filled before the recording (the catalog's YAML cache), a name relative
  to a folder descriptor (`dir_fd`), or a path that differs in case on a
  case-insensitive folder; the steps before a run read no kit file in
  those ways today. It does not see `stat`: whether a file exists is not
  recorded. The scorer and the canary scan read gold after the reader has
  ended, by design, and are not traced.
- The scrambled-gold proof is about the task and what the harness writes.
  The oracle's answers reach a run by design (`bin/ask`), and a run that
  asks is told another answer on the scrambled copy. Which decisions a
  kit has, and how many, stay the same in the copy.
- What the house states for every unit (STANDARD.md, the parent specs of
  ADaM, the `adam` section of house.yaml) is in no unit hash, only in the
  task ID, which pairing does not compare: two scores across a version of
  the house that changes only those still pair (review pass 2, P2-N5).
- A row of probes.yaml that names entries of several units
  (`output_shape`) is a part of each of them whole: a change of one
  family's line changes every family the row names (review N1).
- `bin/check` does not hold the quote of a person's citation to the
  file, as it does not for an answer of the oracle (review N10).
- A run of the set `person` or `extra` is given the value of some scored
  decisions (`tfl.output.include` by outputs.yaml; rows and columns by
  the shells). That is what the set measures; the round record (issue
  #47) reports those decisions by selection (review Q3).
- No record of an exam on a sealed kit exists yet (issue #57). The trace
  is in every run record, so that record will show it beside the score.
- The three questions of `start.yaml` and the rule of each answer are per
  recommendation, pending SME review (ADR-031, decision 6; SME-75 in
  docs/state/sme-review.md).
- A run of the API reader (read-2c) still writes `api.json`, record 1 of
  ADR-037, not `run.json` of record version 2: it names no unit hash,
  `core`, `machine` or input set, and gets neither the canary scan nor
  the check of its task folder (ADR-037, decision 13). It writes
  `reader.adapter: "api"`, so once its keys are in `run.json` it pairs
  only with runs of the API. Moving them there is a later step, left open
  in docs/state/read.md (section "read-2c") and reported to the base
  session.
