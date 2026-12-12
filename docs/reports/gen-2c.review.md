# Review of gen-2c (rule R7)

## Pass 1 (2026-12-12, commit 4bf5ba5)

Commit: `4bf5ba53139326143732575737af46a9ae4a272a`, HEAD of track/gen
when this text was written: `b8fc151` (the merge of main `449dcaf` into
`d6c34d3`), then `23a6d04` and `181d2a8` (kit 10: an output that reads
only what the other value sets) and `4bf5ba5` (a test for C5 below),
which came while I reviewed. The working tree holds docs/reports/gen-2c.md
and docs/decisions/ADR-048.md changed and not committed (the report with
the fourth writing; the ADR with a proposed paragraph on decision 3); I
reviewed both as I found them. Correctness only (PLAN.md 2.2, R7).
`<scratch>` below is the gen session's scratch folder, read only; my own
scripts and outputs are in /root/gen-rest/review-2c1 under WSL, outside
the checkout.

### What I read

- CLAUDE.md; PLAN.md 2.2, 2.3, 6.8 and 13.5; docs/decisions/ADR-048.md in
  full, above all its amendments of gen-2c (the redraw over a Fisher
  bound with the paragraph on a decision whose every other value is
  refused; "what stopped the m1 kits of gen-2c": count.records, rule (2),
  the P2 half rule; the proposed paragraph on decision 3).
- docs/reports/gen-2c.md in full as it stood at b8fc151's time (1602
  lines), then its new sections: the fourth writing, kit 10, SME-120.
- `git diff a3b28cf..d6c34d3 -- src/ tests/ standard/ r/ docs/decisions/`,
  `git show b8fc151` (the merge and its three resolutions), and
  `git show` of 23a6d04, 181d2a8 and 4bf5ba5. With care:
  src/specfirst/gen/kits.py (fisher_refusal, _in_memory, fisher_walk,
  fisher_variants, m1_design, designs_redrawn, the P2 halves and P4 of
  _attempt_m1 and _check_m1, generate_apart, generate_checked); verify.py
  (HALF_PROOF, across_a_half, half_differences, p2_output,
  NOT_COMPUTED_BOUND, not_computed_by, both mutate_outputs with
  variant_reads, _level_of, _same_rows); gold.py (_read_elements,
  upstream, reach_by_output, _on_the_way, reads, resolve_groupings);
  reaches.py; plant_vitals.py (the three parts and their finders);
  plant_demog.py (_Lighter); reference_demog.py (other_side_of_halves,
  on_half, fisher_tables); conformance.py; decisions.py; gate2c.py;
  gen/__init__.py.
- count.records: standard/methods/count.records.yaml, machine/methods.py,
  machine/ard.py, r/specfirstr methods.R, engine.R and vectors.R, the
  recompute template, tests/methods/count_records.json and oracle.py.
- Tests: test_gen_fisher_redraw.py and test_gen_mutate_outputs.py (all of
  each), test_gen_reaches.py, test_gen_p2_halves.py,
  test_gen_vitals_parts.py, and the changes of test_gen_plant_vitals.py
  and test_gen_reference_vitals.py.
- The standard the new rows and parts stand on: open-default@3
  adam/advs.yaml and house.yaml; catalog@3 templates bds.window.table and
  date.studyday.origin, entry bds.eot.record. For C8:
  src/specfirst/gen/core_findings.yaml and gate.py (_holds, classify).
  standard/BACKLOG.yaml, record pv.fisher-large-tables.
- `<scratch>`: k9/fr.out to fr5.out, mo.out, mo2.out, parts.out,
  before.out, wt.out, rel.out, pva4.R and pva4.out, k9/plants/ (the six
  plugins), k8/run.out, k10/run.sh, m1cmp.py and run.out (the fourth
  writing, to its end "k10 done 16:52:03"); in /root/gen-rest/k7/kits-B
  the kit.yaml of kits 4 and 7 (third writing); in /root/gen-rest/k10 the
  B0 tree's kits.py and kits-B0/kit-2/kit.yaml.

### What I ran

Git: Windows git from Git Bash in the checkout, read only. Python: under
WSL in the checkout with scripts/env.sh sourced, one command after
another, by the scripts tests.sh, more.sh, kit10.sh, recheck.sh, head.sh
and c5.sh in /root/gen-rest/review-2c1 (each writes the command line, its
output and mostly `exit N` to a file there). The runs of tests.sh, more.sh
and kit10.sh (16:24 to 16:42 UTC) were at `b8fc151`, with no change of
src/ or tests/ in the working tree; recheck.sh and head.sh ran at
`181d2a8`, c5.sh at `4bf5ba5`. No kit was written, no gate, build or CORE
run, no model called. Lines over 80 characters are wrapped below, and a
few long outputs are cut where "..." or a note in brackets marks it;
nothing else is changed.

The commit and the generator versions (R4, question 4):

```text
$ git rev-list --count a3b28cf..b8fc151
104
$ for c in $(git rev-list a3b28cf..b8fc151); do \
    git show $c:src/specfirst/gen/__init__.py \
    | grep -E '^GENERATOR(_M1)? = ' | tr '\n' ' '; echo; done | sort | uniq -c
     79 GENERATOR = "read-2b.1"
     13 GENERATOR = "read-2b.1" GENERATOR_M1 = "gen-1b.1"
     12 GENERATOR = "read-2b.1" GENERATOR_M1 = "gen-2c.1"
$ git show origin/main:src/specfirst/gen/__init__.py | grep -c GENERATOR_M1
0
$ git rev-parse --short origin/main
449dcaf
```

The merge's three resolutions:

```text
$ git diff 449dcaf b8fc151 --stat -- docs/lessons.md standard/BACKLOG.yaml \
    env/engines.json
 docs/lessons.md       |  1 +
 env/engines.json      |  5 +++--
 standard/BACKLOG.yaml | 15 +++++++++++++++
 3 files changed, 19 insertions(+), 2 deletions(-)
$ git show b8fc151:env/requirements.lock | sha256sum
e1c6d24d633d2b64d95cc0afce72db8539f4dcf1c78bbe27277ea854c07703ac *-
$ git show b8fc151:standard/methods/registry.json | sha256sum
c803841ee369f1903a317c21e3e17d3ae9980a1be74a67c3f4f7709b507110b6 *-
$ git show b8fc151:env/engines.json \
    | grep -o '"name": "[a-z/.-]*", "sha256": "[0-9a-f]\{12\}' \
    | grep "requirements.lock\|registry.json"
"name": "env/core-requirements.lock", "sha256": "d90ef34c553d
"name": "env/requirements.lock", "sha256": "e1c6d24d633d
"name": "standard/methods/registry.json", "sha256": "c803841ee369
"name": "env/requirements.lock", "sha256": "595a534d3aa2
"name": "standard/methods/registry.json", "sha256": "00378d07862e
"name": "standard/methods/registry.json", "sha256": "6e0b3af7c3f4
$ git show b8fc151:standard/BACKLOG.yaml | grep -o "id: \(i40.canary-[a-z]*\
\|i45.per-output-events\|pv.fisher-large-tables\|pv.h8-safety-rule-texts\)"
id: i45.per-output-events
id: pv.fisher-large-tables
id: pv.h8-safety-rule-texts
id: i40.canary-escapes
id: i40.canary-forms
$ git show b8fc151:docs/lessons.md | grep -o "^| *1[89][0-9] |" \
    | tr -d ' |' | tr '\n' ' '
180 181 182 183 184 185 186 187 188 189 190 191
$ git show 449dcaf:docs/lessons.md | grep -o "^| *1[89][0-9] |" \
    | tr -d ' |' | tail -1
190
```

The single unit test files (tests.sh, at `b8fc151`):

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_mutate_outputs.py
13 passed in 6.21s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_p2_halves.py
11 passed in 5.06s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_count_records.py
4 passed in 7.30s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_shells.py
12 passed in 4.00s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_conformance.py
11 passed in 2.49s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_reaches.py
25 passed in 4.01s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_m1_defects.py
5 passed in 6.01s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_vitals_parts.py
13 passed in 32.78s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_fisher_redraw.py
9 passed in 477.36s (0:07:57)
```

Each ended `exit 0`. At `181d2a8` (head.sh), the two files 181d2a8
reaches, and the gen session's two new plants:

```text
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_mutate_outputs.py
14 passed in 6.48s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_m1_defects.py
5 passed in 5.99s
$ PYTHONPATH=<plants> python -m pytest -q -p no:cacheprovider \
    -p plant_novariantread tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_\
only_what_the_other_value_sets_reads_the_decision
1 failed, 13 passed in 4.84s
$ PYTHONPATH=<plants> python -m pytest -q -p no:cacheprovider \
    -p plant_alwaysread tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_does_not_\
read_the_decision_and_changes_is_a_defect
FAILED tests/unit/test_gen_mutate_outputs.py::test_an_output_that_reads_\
only_what_the_other_value_sets_reads_the_decision
2 failed, 12 passed in 4.79s
```

Two plants of the redraw (R5), `<plants>` being `<scratch>`/k9/plants and T
tests/unit/test_gen_fisher_redraw.py:

```text
$ PYTHONPATH=<plants> python -m pytest -q -p no:cacheprovider \
    -p plant_anyvalue $T::test_a_decision_with_one_refused_value_and_one_\
computed_is_kept
F                                                                [100%]
E       AssertionError: assert 'tfl.tests.include@tfl-demographics: every
        other value is refused: anova_fisher: visible: Race: the engines:
        test.fisher.exact: more than 10000000 tables to sum; the method
        does not approximate' is None
1 failed in 26.81s
exit 1
$ PYTHONPATH=<plants> python -m pytest -q -p no:cacheprovider \
    -p plant_twinonly $T::test_a_value_refused_on_the_visible_data_alone_\
counts
F                                                                [100%]
>       assert why is not None and "demo.race.pooling" in why and
        "visible: Race: planted" in why
E       assert (None is not None)
1 failed in 5.54s
exit 1
```

A plant of mine, plant_noclaim.py (a pytest plugin in
/root/gen-rest/review-2c1): kits.fisher_variants compiled again in memory
with its condition `not reaches.claimed(family, entry_id, view,
parameters)` replaced by `False`, every decision of the view checked,
claimed or not (C5). At `b8fc151` (more.sh) no test failed; at `4bf5ba5`
(c5.sh) the new test fails under it:

```text
$ PYTHONPATH=/root/gen-rest/review-2c1 python -m pytest -q \
    -p no:cacheprovider -p plant_noclaim \
    $T::test_a_decision_with_one_refused_value_and_one_computed_is_kept \
    $T::test_a_design_within_the_bounds_is_kept \
    $T::test_a_decision_whose_every_other_value_is_refused_draws_again
...                                                              [100%]
3 passed in 331.00s (0:05:30)
exit 0
$ python -m pytest -q -p no:cacheprovider $T::test_a_decision_no_output_\
claims_is_no_reason_to_draw_again
1 passed in 5.87s
$ PYTHONPATH=/root/gen-rest/review-2c1 python -m pytest -q \
    -p no:cacheprovider -p plant_noclaim $T::test_a_decision_no_output_\
claims_is_no_reason_to_draw_again
E       AssertionError: assert 'demo.race.pooling@mod-demographics: every
        other value is refused: not_pooled: visible: Race: planted' is None
FAILED tests/unit/test_gen_fisher_redraw.py::test_a_decision_no_output_\
claims_is_no_reason_to_draw_again
1 failed in 4.77s
```

The writing against the check of a written kit (C1), test_recheck.py, a
test file of mine in /root/gen-rest/review-2c1 run with the checkout's
tests/conftest.py as a plugin, at `181d2a8`. It uses the stand-in for
`gold.Workbench` of tests/unit/test_gen_mutate_outputs.py for
`bds.eot.record@mod-bds-visits`, gold value none (grid "-") and the two
other values (grids "120" and "121") on the vital signs table, with
`variant_reads` true for that table. It runs mutate_outputs as the
writing does (by_output from the gold reach: nothing), then as
kits._check_m1 does (by_output rebuilt from the kept matrix's "outputs"),
and compares the two matrices as _check_m1 does:

```text
$ PYTHONPATH=<checkout> python -m pytest -q -s -p no:cacheprovider \
    -p tests.conftest /root/gen-rest/review-2c1/test_recheck.py
written: defects [] unfit [] outputs ['tfl-vitals-by-visit']
  written none | last_on_treatment_value read True claimed True separated True
  written none | last_analysis_visit read True claimed True separated True
  written last_on_treatment_value | last_analysis_visit read False claimed
    False separated True
  recheck none | last_on_treatment_value read True claimed True separated True
  recheck none | last_analysis_visit read True claimed True separated True
  recheck last_on_treatment_value | last_analysis_visit read True claimed
    True separated True
recheck: defects [] unfit []
F
E       AssertionError: identifiability.json is not the matrix a new
        mutation gives
E         Differing items:
E         {'summary': {'decisions': 1, 'read': 1, 'applicable': 1,
          'separated': ['bds.eot.record@mod-bds-visits'], ...}} != ...
E         {'decisions': [{'id': 'bds.eot.record', 'unit': 'mod-bds-visits',
          'read': True, 'outputs': ['tfl-vitals-by-visit'], ...}]} != ...
1 failed in 5.08s
exit 1
```

Tables the hand calculation refuses and the engines compute (C3). gap.py
draws random tables of 2 to 6 rows, 3 or 4 columns and 60 to 330
subjects, keeps those whose `exact.walk_size` is above `exact.MAX_TABLES`
and counts their tables with the margins by a memoised walk, printing
`HAND-ONLY` when that count is at most `methods.FISHER_MAX_TABLES`. It was
stopped by `timeout 600` before its summary line:

```text
$ python /root/gen-rest/review-2c1/gap.py 1 3000
HAND-ONLY [[23, 25, 16], [64, 72, 34], [24, 22, 13]] walk 3931182 tables 3328285
HAND-ONLY [[13, 32, 11], [16, 29, 18], [40, 99, 63]] walk 3445500 tables 3118010
...
HAND-ONLY [[14, 28, 32], [18, 40, 54], [4, 21, 18]] walk 2033023 tables 1356546
$ grep -c HAND-ONLY gap.out
43
```

Two of them through the code itself (more.sh, handonly.py):

```text
$ python handonly.py
table [[14, 28, 32], [18, 40, 54], [4, 21, 18]]
  walk_size 2033023 MAX_TABLES 2000000
  engines p 0.5100986650854207
  hand calculation: CannotCalculate: Age group: Fisher's exact test: the
    table [[14, 28, 32], [18, 40, 54], [4, 21, 18]] is too large for an
    exact sum: the walk has a size of 2033023 partial tables, more than
    2000000
  kits.fisher_refusal: the hand calculation's walk has a size of 2033023
    partial tables, more than 2000000
  verify.not_computed_by applies to MethodError only: False
table [[12, 47, 16], [9, 58, 25], [20, 74, 38]]
  walk_size 2923533 MAX_TABLES 2000000
  engines p 0.5308730803815793
  hand calculation: CannotCalculate: Age group: Fisher's exact test: the
    table [[12, 47, 16], [9, 58, 25], [20, 74, 38]] is too large for an
    exact sum: the walk has a size of 2923533 partial tables, more than
    2000000
  kits.fisher_refusal: the hand calculation's walk has a size of 2923533
    partial tables, more than 2000000
  verify.not_computed_by applies to MethodError only: False
exit 0
```

Kit 10's design (kit10.sh: `kits.m1_design` for kit 10 of the seed
gen-2c, in memory, no kit written), the values that bear on its vital
signs table:

```text
$ python kit10.py
kit 10: designs drawn before 0 redrawn []
  bds.eot.record mod-bds-visits {'rule': 'none'}
  bds.window.table mod-bds-visits {'rule': 'protocol_windows', 'windows':
    [{'visit': 'WEEK 2', 'target': 15, 'low': 13, 'high': 17}, {'visit':
    'WEEK 4', 'target': 29, 'low': 27, 'high': 31}, {'visit': 'FOLLOW-UP',
    'target': 36, 'low': 34, 'high': 38}]}
  bds.window.tiebreak mod-bds-visits {'rule': 'closest_then_later'}
  disp.status.record mod-populations {'rule': 'disposition_event'}
  [seven lines of other options of tfl-vitals-by-visit left out]
  tfl.vs.scope tfl-vitals-by-visit {'rule': 'stated_lists', 'parameters':
    ['SYSBP', 'DIABP', 'PULSE', 'WEIGHT'], 'visits': ['Baseline', 'WEEK 2',
    'WEEK 4', 'End of Treatment']}
  trt.end.source mod-treatment {'rule': 'last_ex_end_date'}
exit 0
```

Read in the files of others, not run by me. `<scratch>`/k10/run.out, the
fourth writing on `b8fc151` (a `git archive` tree B): kits 1 to 9
"written", generator gen-2c.1; kit 2 with `designs_drawn_before 12` and
design 3 redrawn as `fisher_walk_variant`; kit 10 not written, with two
P4 defects of `bds.eot.record@mod-bds-visits` ("tfl-vitals-by-visit does
not read what the decision sets, and yet last_on_treatment_value changes
it", the same for last_analysis_visit). The B0 tree and its compare:

```text
$ tail -6 /root/gen-rest/k10/B0/src/specfirst/gen/kits.py
if __name__ == "__main__":
    sys.exit(main())


def fisher_variants(*args, **options):
    return None
$ grep -n "designs_drawn_before\|reason\|design:" \
    /root/gen-rest/k10/kits-B0/kit-2/kit.yaml | head -6
23:  designs_drawn_before: 12
38:  - design: 2
39:    reason: fisher_walk
40:  - design: 3
41:    reason: fisher_walk_variant
42:  - design: 4
```

and in run.out "files: 177 and 177; only in one: 0; differ: 0" for
kits-B0/kit-2 against kits/kit-2 (C2). The slice compare in the same
run.out: main `449dcaf` against B, "files: 1326 and 1326; only in one: 0;
differ: 10", each a kit.yaml, each diff line 19, `registry_sha256` from
`6e0b3af7...` to `c803841e...`. In /root/gen-rest/k7/kits-B, kit-4 and
kit-7 kit.yaml say `generator: gen-2c.1` (third writing).

### What holds (by question of the brief)

1. Redraw. `fisher_refusal` takes the walk first, then the engines'
   `fisher_exact_p`; `fisher_walk` holds the kit's own vector on the
   visible data and the twin; `fisher_variants` takes, for each claimed
   decision of the demographics view, `verify.options(...)[1:]` with
   `decisions.fit_slots`, under `Parameters.of_kit(design, view(vector,
   SLICE_OUTPUT))`, the parameters the twin's log line gives
   `mutate_outputs`; `options` reads only the entry's own value, so the
   view of the first family there is the same. The shortcut (no
   anova_fisher, or CannotCalculate on the way to the tables, counts as
   computed) and the memos (data per dataset per design, simulated with
   the kit's own vector as study.generate does; refusals per table counts,
   a pure function) cannot change an answer as far as I can see.
   `designs_redrawn` is written only when not empty and keeps 8e9cbef's
   entry form, so a kit with no redraw keeps its kit.yaml form (by the
   code; the compare that should show it does not, C2). count.records:
   Python, R, the vectors and the template agree on what is missing
   (None, "" and NaN; R `present`). Rule (2) and `unfit` in the m1
   `mutate_outputs` do what decision 7 as amended says (a refused gold
   vector is a defect; a pair not computed is neither separated nor
   unfit; a claimed decision with no computed separating variant is
   unfit). The P2 half rule decides on exact fractions and accepts only
   the other printed neighbour; see C6 for what it also accepts.
2. `_level_of` (a sorted tuple of the level's analyses) fixes the shell
   check under subjects_and_events. The five ADVS columns stand as the
   report's R output says (pva4.out is the report's block). The three
   rows of REACHES_M1 are exact as far as the templates go: TRTEDT is read
   only in `_EOTCAND`, which only the end-of-treatment row of
   last_on_treatment_value uses; disp.status.record reaches TRTEDT only
   through ds_date_when_ex_missing; ADY is read only by the window
   templates and `_AWDIFF`, which only the closest_* tiebreaks use. I
   checked by hand that the two subjects of each part separate every pair
   (the ten pairs of trt.end.source, the three values of
   disp.status.record).
3. R5: the four plants of the gen session I ran fail as the report says;
   the before and after outputs in `<scratch>`/k9 match the report.
4. GENERATOR is read-2b.1 in all 104 commits to `b8fc151` (and
   181d2a8 and 4bf5ba5 do not touch it); the slice kits on `b8fc151`
   differ from main's in `registry_sha256` alone. See C7 on GENERATOR_M1.
5. gen-1b's settled points: the parts are planted only where a row
   claims the decision (test of the parts, 13 passed); the changed
   assertions of test_gen_plant_vitals.py and test_gen_reference_vitals.py
   exclude the parts by their "@" and keep every probe of the table. The
   gate gen-1b's studies get the new shapes: C8. 181d2a8's refactor of
   `gold.reach_by_output` into `_on_the_way` keeps its logic.
6. SME-99: 17 READING comments (5, 2, 10), as the report says; SME-98:
   16 lines; SME-93: AVALU judged, per the R output; SME-120's table of
   kits 2, 3, 6 and 9 is the fourth writing's facts lines. These are per
   recommendation, pending SME review; I checked counts, not the domain.

### Findings

C1. BLOCKS. Kit 10: the rule of 181d2a8 writes a matrix that the check of
a written kit does not give again.

- Where: `verify.mutate_outputs` (scope m1): an output the gold reach
  does not read reads the decision through `reads_of` only for a gold
  pair whose other value changes it (verify.py about line 668), and the
  matrix's "outputs" then takes the union (`read_by_variant`);
  `kits._check_m1` (run by `specfirst gen verify` and by the gate gen-2c,
  gate2c.py line 309) rebuilds by_output from the kept matrix's "outputs"
  and requires identifiability.json to equal a new mutation;
  `generate_checked` (P1) writes the kit twice and runs no such check.
- Failure scenario: kit 10's `bds.eot.record` has three values (none,
  last_on_treatment_value, last_analysis_visit). In the writing the pair
  of the two other values keeps `read` and `claimed` false for the vital
  signs table (the gold reach); in the check the table reads the decision
  from the start, so that pair is read and claimed. The two matrices
  differ there and in the summary: test_recheck.py above. So kit 10, once
  the fifth writing writes it, fails the gate's check of the kit. The
  other way round, the limit the report and the ADR name (a gold pair the
  variant does not change is not asked) does not hold in the check: there
  the output reads the decision for every pair, so such a pair is claimed
  and, not separated, unfit in the check and not in the writing. And
  `gold.reads` runs in no unit test: test_gen_mutate_outputs.py stubs
  `variant_reads`, and both new plants replace the stub, so a defect of
  `gold.reads` itself (for example asking the gold build) fails no test
  (R5).
- What would settle it: one answer in both paths, for example deciding
  before the pairs which outputs read the decision (the gold reach and
  the builds of the gold pairs' other values) and using it for every
  pair, so that the check from the kept "outputs" gives the same matrix;
  a test that holds the check to the written matrix for a decision of
  three values (as test_recheck.py does); a test or plant that runs
  `gold.reads` on a real build; base's approval of the proposed
  paragraph on decision 3; then the fifth writing of the ten kits and a
  check of each with P4 (`specfirst gen verify` or the gate), shown in
  the report.

C2. BLOCKS (to be filled). The report is not complete, and the B0 compare
of the fourth writing does not test what it names.

- Where: docs/reports/gen-2c.md (working tree): the placeholders
  `ROBUST4` (line 1432; `<scratch>`/k9 has robust4.py and no robust4.out),
  `K10_COMPARES` (1534), `K11_RESULT` (1538), `K10_SME` (1807); "(to
  come)" at lines 154 and 339; "comes with the gate" at 1737; no gate run.
  `<scratch>`/k10/run.sh makes B0 by appending `def fisher_variants(...):
  return None` to the end of kits.py, after `if __name__ == "__main__":
  sys.exit(main())`. Each kit is written by `generate_apart`, which runs
  `python -B -m specfirst.gen.kits`: there kits.py is `__main__`, and
  main() runs and exits before that def. B0's kits were written with the
  real `fisher_variants`: its kit 2 lists design 3 as
  `fisher_walk_variant`, and every kit equals B's. standard/BACKLOG.yaml,
  pv.fisher-large-tables, says "6 of 70 m1 designs" for `fisher_walk`
  only, while the redraw amendment says the record holds "the count of
  each reason on the robustness run's 70 designs".
- Failure scenario: the sentence that a kit with no redraw for the new
  reason keeps its bytes would stand on a compare of B with B (R8); the
  placeholders are sentences without their output; the ADR and the
  BACKLOG record disagree.
- What would settle it: the patch of B0 placed before the `__main__`
  block (or the function replaced in the process that writes), and the
  compare run again, where B0's kit 2 must then differ from B's and kits
  without the new reason must not; the placeholders, the robustness count
  and the gates filled; the BACKLOG count. A later pass holds them to
  their files.

C3. Does not block. A variant that only the hand calculation refuses
stops the kit.

- Where: `kits.fisher_variants` (a value counts as refused under either
  bound); `verify.not_computed_by` (rule (2): the engines' MethodError
  "test.fisher.exact: more than 10000000 tables" only); `verify.p2_output`
  (CannotCalculate becomes "the reference cannot be calculated"); ADR-048,
  the redraw amendment: "A decision with one refused value and another
  that is computed is not a reason; rule (2) handles it", and "(... rule
  (2): a refused variant is not computed)".
- Failure scenario: a claimed decision of the demographics table with two
  other values, one giving a table whose walk is above 2,000,000 with at
  most 10,000,000 tables, the other computed. fisher_variants keeps the
  design; P4 builds the first variant, the engines compute it, and P2 of
  tfl-demographics calls the hand calculation, which raises
  CannotCalculate: a defect, and the kit is not written. Rule (2) does not
  apply (the engines did not refuse), and the design is not drawn again.
  Such tables are common at these sizes: 43 in ten minutes of random
  3 x 3 tables of about 150 to 330 subjects, two of them run through the
  code above. The kit fails closed (no wrong kit), the ADR's next sentence
  ("Any other refusal of the hand calculation is still a defect of the
  kit") covers the outcome, and none of the nine written kits met it; but
  "rule (2) handles it" holds only for the engines' bound, and the text
  goes to base with "ready".
- What would settle it: base decides: a variant the hand calculation
  refuses counts as not computed (rule (2) over the hand bound too,
  counted apart), or it is a reason to draw again, or it stays a defect
  and the sentence says so; a test with such a variant.

C4. Does not block. `fisher_variants` draws again where P4 would not need
it.

- Where: `kits.fisher_variants`: (a) a value refused on the visible data
  alone counts, though P4 builds variants on the twin only; (b) the claim
  is `reaches.claimed` alone, without the reach of the gold build that
  `mutate_outputs` also requires.
- Failure scenario: a design whose decision P4 could separate on the twin
  is passed over; the bias recorded in pv.fisher-large-tables grows; no
  wrong kit. (a) is base's rule as the report quotes it ("on the visible
  data or the twin").
- What would settle it: base confirms (a) when the text goes to it; the
  robustness count of `fisher_walk_variant` (C2) shows the size.

C5. Does not block; settled by `4bf5ba5`. The claim filter of
`fisher_variants` had no plant that failed (R5).

- Where: `kits.fisher_variants`, `if ... not reaches.claimed(family,
  entry_id, view, parameters): continue`.
- Failure scenario: at `b8fc151`, plant_noclaim (the filter dropped) left
  the three tests that run `fisher_variants` on a real design passing.
- What would settle it: done: `4bf5ba5` adds
  test_a_decision_no_output_claims_is_no_reason_to_draw_again, which
  passes and fails under plant_noclaim (above).

C6. Does not block. The P2 half rule also accepts a half that the engines
hold exactly.

- Where: `verify.p2_output` and `half_differences`,
  `reference_demog.other_side_of_halves`; ADR-048, "what stopped the m1
  kits", the P2 half rule.
- Failure scenario: a value that is exactly a half at its decimals and
  exact in binary (a mean of 45.25 shown with one decimal, a median of
  72.5 shown with none) leaves no floating error: the engines' printed
  neighbour is set by the rounding rule alone. If both engines rounded
  such a half the wrong way, P2 would accept the cell and count it as
  `half_in_floating_error`; P4 separates `tfl.rounding.rule` only where a
  probe plants a half. The method vectors of the rounding entries may
  already hold exact halves in both engines; I did not check.
- What would settle it: accept the other neighbour only when the ARD's
  value is not the exact half, or a sentence in the ADR on why the
  rounding vectors make that check unneeded.

C7. Does not block. `GENERATOR_M1` stays "gen-2c.1" over later changes of
m1 bytes.

- Where: src/specfirst/gen/__init__.py; ADR-048 decision 8 ("changed
  whenever the same design, vector and seed of its scope would give other
  bytes").
- Failure scenario: after 4768f94, where gen-2c.1 came in, 91ab717 (the
  parts in the twin), ee10cbb (weights of `_Lighter`), d6c34d3 (other
  designs, `fisher_walk_variant`) and 181d2a8 (kit 10's matrix) change
  what an m1 kit holds under the same version; kits 4 and 7 of the third
  writing carry gen-2c.1 with older contents. No m1 version is on main
  (origin/main has no GENERATOR_M1), decision 8 counts slice versions per
  merge to main, and the ADR's working tree lists 181d2a8 under gen-2c.1;
  no kit of record is affected.
- What would settle it: a sentence in the report that the version names
  the bytes of what leaves the track and that scratch kits of earlier
  trees are not kits of record; or a new version if a gen-2c.1 kit was
  recorded anywhere.

C8. Does not block. The three parts give new SDTM shapes to m1 twins,
which CORE has not seen.

- Where: plant_vitals `_origin` (RFSTDTC before the first dose),
  `_treatment_end` (an exposure record of dose zero without an end
  date), `_end_of_study` (a second disposition event); the gate's
  explanations in src/specfirst/gen/core_findings.yaml (gate.py takes a
  part's subjects under its probe's name, line 379).
- Failure scenario: CORE reports a finding on such a record that no entry
  explains, in a study of the gate gen-1b or gen-2c where a row claims
  the decision, if the gate checks that dataset; then the gate fails.
- What would settle it: the gates on the final commit, which the report
  lists, with no unexplained finding.

### What I did not check

- The work of gen-2c before the redraw that the report describes but I
  read only through the diff (count.records' ARD text in the gold of a
  kit, the SOC/PT events in the written kits).
- The kits of the fourth writing themselves: none opened but B0's kit 2
  kit.yaml; P4 counts by kit not held to kit.yaml.
- The fifth writing (not run when I looked), the robustness count (not
  run) and every gate (not run).
- `gold.reads` on a real build (C1); kit 10's graph.
- CORE on the parts' shapes (C8).
- `_Lighter`'s claim that no other demographics recipe reads a weight,
  beyond the plant test and finder on the tested seeds.
- Percent cells at an exact half; the method vectors of the rounding
  entries (C6).
- The domain of SME-93, SME-98, SME-99 and SME-120 (counts only).

### Verdict

NOT SIGNED. The fourth writing on `b8fc151` writes nine of the ten m1
kits of gen-2c; 181d2a8 lets kit 10 through P4 but writes a matrix that
the check of a written kit does not give again (C1), the fifth writing is
not shown, and the report still holds placeholders and a B0 compare that
compares B with B (C2). C3 to C8 do not block (C5 is settled by
`4bf5ba5`); C3, C4 and C6 are for base with the ADR text that goes to it.

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-2c
