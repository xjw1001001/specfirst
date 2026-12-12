# Fixtures of the progress page (issue #48, ADR-040)

- `rounds/`: the three valid instances of the round session's examples,
  `standard/schemas/examples/round.examples.json` (`specfirst/round@0`,
  ADR-039) at commit 123d7de of `track/rounds`, with `conditions.kit_sets`
  added (ADR-046, decision 8: "ledger", "seeds", null), each in the
  canonical text of a round file (sorted keys, indent 1, ASCII):
  - `dev-table-family.json`: `tfl-ae-summary`, round 1, five dev kits;
    arm R on docs has 310 of 400 twin cells right (77.5%);
  - `sealed-table-family.json`: the same on sealed kits, freeze tag
    `freeze-1`;
  - `train-module.json`: `mod-ae-emergence`, round 0, one train kit; arm R
    on docs (adapter api) has 80 of 80.
  Their hashes are invented (`1111...`), so they are never on current
  code; a test that needs current code writes the commit's hashes in.
  Once `standard/schemas/examples/round.examples.json` is on main, the
  tests can read it there and these copies go.
- `api/`: invented answers of the GitHub API in the form the workflow
  `.github/workflows/pages.yml` saves them (one JSON object per line). The
  branch `track/example` does not exist; the issue numbers are invented.
