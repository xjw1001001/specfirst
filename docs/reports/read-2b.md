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
| scrambled gold | `harness.leak` | a copy of a kit with its answer side scrambled; the task of both must be the same bytes; `leaky_build` is the plant |
| trace | `harness.trace` | an audit hook (PEP 578) records what the steps before a run open and list; the result is in the record, and a problem fails the run |
| gate | `harness.gate2b`, `specfirst gate read-2b` | eight checks of its own, each with planted defects |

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
- The trace sees Python's `open` and the listing of a folder. A file read
  by a C library with its own file calls is not seen; the steps before a
  run have none. It does not see `stat`: whether a file exists is not
  recorded. The scorer and the canary scan read gold after the reader has
  ended, by design, and are not traced.
- The scrambled-gold proof is about the task and what the harness writes.
  The oracle's answers reach a run by design (`bin/ask`), and a run that
  asks is told another answer on the scrambled copy.
- No record of an exam on a sealed kit exists yet (issue #57). The trace
  is in every run record, so that record will show it beside the score.
- The three questions of `start.yaml` and the rule of each answer are per
  recommendation, pending SME review (ADR-031, decision 6).
