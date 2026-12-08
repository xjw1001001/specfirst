# Security policy

## What to report privately

- **A leak of data.** Study data or a study document in a file, a log, a
  run record or the git history. The repository commits none (PLAN.md
  section 2.1, rule 4). The same holds for anything that comes from an
  employer's or a sponsor's work and is not public.
- **A credential.** A password, a token, an API key, an e-mail address or a
  personal path in a file, a log, a run record or the git history. The
  address of a `Signed-off-by` line or of a commit's author is given on
  purpose and is not a leak.
- **A leak towards a reader.** A way for a reader agent to see what it must
  not see: the gold of a kit, its twin, or the seeds of dev, test or sealed
  kits (PLAN.md sections 8 and 11.2).
- **A vulnerability** in the code or in a workflow of this repository.

## How to report

Use GitHub's private vulnerability reporting: "Report a vulnerability" under
the Security tab of this repository, or
https://github.com/xjw1001001/specfirst/security/advisories/new.

Do not open a public issue or a pull request for any of the above, and do
not copy the leaked content into the report. Name the file, the commit and
the line; that is enough to find it.

## What happens then

The maintainer (`xjw1001001`) answers in the advisory. This is a one-person
project: expect a first answer within a week.

- Leaked data or a document is removed from the branch and, where it is
  needed, from the history, and the source of the leak gets a check
  (`docs/lessons.md`).
- A credential is treated as compromised from the moment it was pushed.
  Removing the commit does not undo that: its owner revokes it.
- A fix is released as a new version. A published release is never
  replaced.

## Supported versions

The project is a prototype (versions 0.x). Only the `main` branch and the
latest release are maintained.
