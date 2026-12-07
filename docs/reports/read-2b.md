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
  recommendation, pending SME review (ADR-031, decision 6).
