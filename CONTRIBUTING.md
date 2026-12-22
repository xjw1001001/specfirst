# Contributing to specfirst

specfirst is a prototype with one maintainer, the GitHub account
`xjw1001001`. Questions, proposals and defect reports are welcome as issues;
a pull request is welcome after an issue has agreed what it should do.

[PLAN.md](PLAN.md) is the plan and the contract. The rules below are its
section 2, written for a contributor. They are conditions for a
contribution, not advice.

## Clean room

These have no exceptions.

1. **Public sources only.** Everything you contribute comes from a public
   source or is your own work. Each file you import, and each piece of code
   you adapt, gets a row in
   [third_party/SOURCES.md](third_party/SOURCES.md) with its URL, its commit
   or version and its license. Code adapted from a source keeps that
   source's copyright notice and license text.
2. **Nothing from an employer or a sponsor.** No study data, document,
   specification, program, macro, template, tool name, study number, metric
   or lesson from an employer's or a sponsor's work enters this repository,
   an issue or a pull request, in any form, retyped or summarized. If you
   are not sure whether something is public, it is not.
3. **Names come from public standards.** Unit names, module boundaries and
   table families follow the public standards and guides that PLAN.md
   section 2.1 names. A catalog entry cites its source.
4. **No study data and no study document is committed.** Third-party data
   and documents are fetched at pinned commits into an ignored cache
   (`specfirst fetch`) and stay there. A kit folder of real data holds its
   manifest and files of our own only. Data you need for a test or an
   example is invented.
5. **Your contribution is under the MIT license** of this repository
   ([LICENSE](LICENSE)).
6. **A source with terms is not a source yet.** A new data source is pinned
   only after the maintainer has checked its terms. Do not register for,
   or accept the terms of, a data source in order to contribute its
   content.
7. **One way.** The framework may be used anywhere. Nothing produced with it
   on an employer's machines or studies comes back here. A defect found
   there is first reproduced on public or invented data, then reported.

Maintained files are ASCII only and use LF line endings (`make ascii`).

`specfirst pushcheck` (the pre-push hook that `make hooks` turns on, and a
job of CI) refuses a pushed line or file name that holds a home folder, an
address, a token, or the name of your account on your machine as a word. A
contributor whose account name is an ordinary word adds it to
`scripts/pushcheck-allow.txt`.

## Sign-off

Every commit of a pull request is asked to carry a `Signed-off-by` line
with your name and an address at which you can be reached:

```text
Signed-off-by: Your Name <your address>
```

`git commit -s` adds it. With that line you certify the Developer
Certificate of Origin 1.1 (https://developercertificate.org/): that you
wrote the contribution or otherwise have the right to submit it under the
license of this repository, and that you understand it is public and kept
with your sign-off. The sign-off is asked of every commit of a pull
request; nothing checks it.

## Run the checks

The reference platform is Ubuntu 24.04 on x86_64, also under WSL2
([env/README.md](env/README.md)).

```bash
sudo bash env/system.sh    # once per machine: Python, R, poppler, git, make
make install               # the Python environment and the R library from the lock files
. scripts/env.sh           # once per shell
make test                  # unit tests
make lint                  # ruff
make ascii                 # the ASCII check
```

A work package has one gate, a single command that exits 0 only when every
check of the package passes:

```bash
specfirst fetch                        # the pinned public sources, into the ignored cache
specfirst gate <wp>                    # in your checkout; the log is build/gates/<wp>/gate.log
scripts/clean_clone_gate.sh <wp>       # the same gate on a fresh clone with a fresh install
```

A name that is no gate makes `specfirst gate` list the gates there are. A
gate that counts runs on a commit, not on a tree with uncommitted changes.

## How a change is accepted

- **Tests first.** A checker or a scorer counts only after it has failed on
  a defect planted for it (rule R5). Plant the real case, not a simpler one.
- **Evidence.** A report shows the command and its output, not a summary
  (rule R8): `docs/reports/<wp>.md`.
- **Review.** A reviewer who did not write the change reviews the diff
  against the plan and signs `docs/reports/<wp>.review.md` (rule R7).
- **Determinism.** No clock, no unseeded randomness, sorted output: the
  same inputs give the same bytes (rule R4).
- **Pins.** Engines by version, inputs by commit and SHA-256 (rule R3).
- **Scope.** One work package or one issue per pull request (rule R9).

## Decision records

`PLAN.md` and `standard/schemas/` change only through a decision record
that the maintainer approves; so does a kit, run or record format, and a
pinned source. A frozen version of the standard (`standard/versions.yaml`)
never changes: a change is a new version.

A decision record is a file `docs/decisions/ADR-nnn.md` with the next free
number. It states the context, the options that were looked at with their
evidence, the decision, and what the decision changes and does not change.
Open an issue first; the record is written when the direction is agreed.

## Proposals for the standard

- A catalog entry: the question, the alternatives, a public source for each
  alternative, and invented records on which the alternatives give
  different results. Use the issue form "Catalog entry proposal".
- A method: what it computes as numbered statements, its options, and test
  vectors. Use the issue form "Method semantics".
- A defect: the command and its output. Use the issue form "Defect".

## Lessons

A failure that a check now catches is recorded once in
[docs/lessons.md](docs/lessons.md), as a new row at the end with the next
number. Merge `main` first: if `main` has gained lessons since you
branched, give yours the numbers after its last one. A lesson found on a
kit may name the kit's split in the last column (`train`, `dev`, `test`,
`sealed`, or `real` for a study of real data).

## Security and conduct

Report a leak of data or a credential, or a vulnerability, privately:
[SECURITY.md](SECURITY.md). Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
