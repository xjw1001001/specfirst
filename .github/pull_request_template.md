## What this changes

<!-- One paragraph: the work package or the issue, and what is different after the change. -->

## Evidence

<!-- The commands you ran and what they printed (rule R8), or the report under docs/reports/. -->

- [ ] `make test`, `make lint` and `make ascii` pass.
- [ ] Gate: `scripts/clean_clone_gate.sh <wp>` passed on the last commit, for every gate
      this change touches; the logs are under `docs/reports/`. Gates:
- [ ] Review: a reviewer who did not write the change signed
      `docs/reports/<wp>.review.md` (rule R7).
- [ ] Every check this change adds failed on a planted defect first (rule R5).
- [ ] ADR: `docs/decisions/ADR-nnn.md` records each change of `PLAN.md`,
      `standard/schemas/`, a kit, run or record format, or a pinned source. Or: no
      such change.
- [ ] No frozen version of the standard is changed (`standard/versions.yaml`).
- [ ] A new row of `docs/lessons.md` has the number after the last one on `main`.

## Clean room

- [ ] Public sources only. Every imported file or adapted code has its row in
      `third_party/SOURCES.md` with URL, commit and license.
- [ ] No study data and no study document is in the change.
- [ ] Nothing comes from an employer's or a sponsor's studies, tools or documents.
- [ ] No credential, token, e-mail address or personal path is in a file or a log.
- [ ] Every commit is signed off (`git commit -s`; CONTRIBUTING.md, "Sign-off").
