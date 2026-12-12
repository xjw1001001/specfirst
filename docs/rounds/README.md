# Round records

One file per unit and round: `<unit>/round-<NNN>.json`, what a round of runs
scored for the unit, as counts only (issue #47, docs/decisions/ADR-039.md;
schema standard/schemas/round.schema.json, `specfirst/round@0`).

- Written once by `specfirst round record --unit U --round N --runs DIR...
  [--kits DIR] [--ledger FILE]`, or by the exam job (`specfirst exam record`,
  ADR-041), after the content check of specfirst.score.roundcheck: no kit
  ID, seed, decision ID, value or canary string. Site and exam call the same
  check as `specfirst.score.rounds.content_problems(record)`.
- A record holds the runs of one split (`conditions.split`); a sealed one is
  written by the exam job and names its freeze tag (`conditions.freeze`),
  with nothing of the form of a kit ID in it. The writer refuses a
  secret of the round's kits as the tag, but the check of a committed record
  knows no kit and holds the tag to its form only, so never put a seed, a
  value or a hash in it. With one split per record, a dev, test or sealed
  round needs at least 5 kits on each line (ADR-016, decision 4, its amendment
  of read-1d).
- For each line, the kit sets of two rounds of a unit and split are equal or
  share no kit (ADR-046, decision 8). `conditions.kit_sets` says how: "ledger"
  for a dev or test round of `round record --ledger FILE`, held to a ledger of
  kit sets that lies outside every checkout (it names kit IDs); "seeds" for a
  round of the exam job; null for train. `round record --out DIR` of a dev
  or test round still appends its line to the ledger: the number is then
  held there (a record of the same number is refused, "in the ledger
  already"), and `round check --ledger` says nothing of a line whose record
  is not committed. Preview such a round with a scratch copy of the ledger.
- Never changed, deleted or renamed: `specfirst round check` and the gate
  read-1d hold every file here, at any depth, to its name, its schema and the
  history of git. This README is the one file here that is no record.
- A line is a set of runs that pair (ADR-031, decision 3). The sets `person`
  and `extra` are lines of their own, and what they give by design is counted
  in `given`, not in `reading` (ADR-031, point D, Q3).
- A line reads as one path (ADR-046, decision 5), on the visible data and on
  the twin: decisions right, ADaM printed (`build.<dataset>.adam`: the values
  of the kit's gold ADaM by layer, printed, used and conformance; the last
  credited to no one), results (`ard`), cells, outputs by verdict
  (`verdicts`; the parts and the plan beside them, ADR-033), and the units on
  the path with their hashes (`conditions.path`). `specfirst round show FILE`
  prints these rows.
- `seen`, per line: of the kits the line scored, how many the seen list
  (kits/seen.yaml) marks for the unit (issue #37, ADR-041, decision 8).
- The exam's job (.github/workflows/exam.yml, issue #57, docs/exam.md) writes
  its records with `specfirst exam record`, uploads them as its one artifact,
  and the owner commits them here. A sealed record of a freeze makes the job
  refuse a second sealed exam of that freeze, and every round number here
  is refused for the next exam.
