# Independent correctness review of the AE comparison views

Reviewed by the Codex independent review agent under PLAN.md R7. I did
not write the implementation or tests. This automated review carries no
human signature or DCO certification.

I reviewed the working tree against 41bdd0a, including the AE study
entry point, presentation and ratio modules, and their tests. I used
invented records only. I found no remaining blocker in this scope.

## Rechecks after the first review

- Ordering or adding a contrast previously dropped a SOC with no coded
  PT. It now keeps the parent and its original count. Explicit selection
  still hides parents with no qualifying terms.
- A comparison heading could duplicate an arm or total label. Both
  collisions now raise an error.
- A blocked opening row could lose its section heading. The heading now
  follows the first visible row of that section. The missing row remains
  listed in the blocked report.
- Low ambient decimal precision could change an incidence decision.
  Integer comparisons now distinguish 0.949 from 0.950 percent at the
  one-decimal inclusion boundary. The display floor uses a separate
  strict comparison and leaves zero counts unchanged.

I checked that the ratio uses the two named arms and their own population
counts. The score inversion applies the combined sample correction.
Tests cover unequal sizes, reciprocal limits, zeros, full incidence,
comparison eligibility and selection across a third arm. I also probed
an empty comparison arm and an empty event window. Suppression did not
trigger CI selection. The empty window retained the configured overview
rows. The opt-in views keep source ARD references and leave canonical
grids intact. I found no study-specific branch in the reviewed changes.

## Evidence

With src on the Python import path, I ran these commands. Both git checks
produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_view.py tests/test_ae_study.py tests/test_ae_display.py tests/test_ae_ratio.py tests/test_ae_presentation.py
........................................................................ [ 56%]
........................................................                 [100%]
128 passed in 4.34s
```

This review covers the adapter and targeted tests. It does not certify
upstream derivations, external matches, independent statistical validation,
pagination or a clean-clone work package gate.
