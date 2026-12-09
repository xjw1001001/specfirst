# Round records

One file per unit and round: `<unit>/round-<NNN>.json`, what a round of runs
scored for the unit, as counts only (issue #47, docs/decisions/ADR-039.md;
schema standard/schemas/round.schema.json, `specfirst/round@0`).

- Written once by `specfirst round record --unit U --round N --runs DIR...
  [--kits DIR] [--freeze TAG]`, after the content check of
  specfirst.score.roundcheck: no kit ID, seed, decision ID, value or canary
  string. Site and exam call the same check as
  `specfirst.score.rounds.content_problems(record)`.
- A record holds the runs of one split (`conditions.split`); a sealed one names
  its freeze tag (`conditions.freeze`), with nothing of the form of a kit ID
  in it. With one split per record, a dev, test or sealed round needs at least
  5 kits on each line (ADR-016, decision 4, its amendment of read-1d).
- Never changed, deleted or renamed: `specfirst round check` and the gate
  read-1d hold every file here to its name, its schema and the history of git.
- A line is a set of runs that pair (ADR-031, decision 3). The sets `person`
  and `extra` are lines of their own, and what they give by design is counted
  in `given`, not in `reading` (ADR-031, point D, Q3).
