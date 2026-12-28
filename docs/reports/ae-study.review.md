# Independent correctness review of the AE study adapter

Reviewed by Codex independent review agent (PLAN.md R7). I did not write
the implementation or its tests. This is an automated review. It carries
no human signature or DCO certification.

I reviewed the working tree against 936b540, including the compiler and
candidate changes, the new AE package and its three test modules. I used
invented records only. I found no blocking defect in the reviewed scope.

## Rechecks after the first review

- An event with no matching subject now fails before population and window
  filtering. A known subject outside the population remains excludable.
- Comparing a numeric day with text now raises an error. Equality,
  inequality, membership and treatment matching have negative tests.
- A missing alias source cannot bypass key protection. Optional missing
  inputs block dependent rows, while a valid empty window yields zeros.
- A predicate reading a prior row's generated flag is blocked. An input
  column that would be overwritten also fails. The original window flag
  can be preserved under a separate alias before view normalization.
- A tables-only compile rejects SDTM before the plain compile shortcut.
  A same-name SDTM build after a successful ADaM build is rejected before
  cache lookup. Ordinary compilation still checks for upstream writers.

The tables-only path is opt-in. The version 4 and 5 tests check counts,
the absence of generated ADaM files and consistency of the reporting event
with its serialized form. The display is separate from the canonical grid.
No frozen standard file changed. Rules and field bindings are supplied by
the caller. I found no study-specific branch in the adapter.

## Evidence

With src on the Python import path, I ran the following commands. Both
git commands produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_view.py tests/test_ae_study.py tests/test_ae_display.py
....................................................................     [100%]
68 passed in 3.45s
```

This review covers the adapter and targeted regression tests. It does not
certify upstream derivations, external accuracy, an independent R check
of the optional intervals, or a clean-clone work package gate.
