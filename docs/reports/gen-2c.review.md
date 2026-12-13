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

## Pass 2 (2026-12-12, commit a3fdfbb)

Commit: `a3fdfbb7fb4cab0d031c87d57e245309dfa8cd4a`, HEAD of track/gen,
working tree clean. New since pass 1: `87c6704` and `bbcce1a` (C1),
`dc581f9` (the merge of main `b9ff762`, read-1e), `f167ef1` and `3a185c5`
(P3 through `specfirst.score.layers.mark`) and `a3fdfbb` (docs only).
The rules of pass 1 hold: correctness only, `<scratch>` read only, my
scripts and outputs in /root/gen-rest/review-2c1 under WSL. Two things
that are not done do not block on their own: the robustness count
(robust4.py waits for a slot) and the gates gen-1b and gen-2c, which wait
for gen-3b's merge.

### What I read

- `git show` of 87c6704, bbcce1a, f167ef1 and 3a185c5. With care:
  verify.py (`mutate_outputs` of m1: `asked`, `read_by_variant`,
  `readers`, the matrix's `outputs` and `read_through_variants`, the
  unfit rule and the state; `p3`; `p4_coverage`), kits.py (`kept_reach`,
  the P4 parts of `_attempt_m1` and `_check_m1`), gold.py (`reads`,
  `_on_the_way`), conformance.py (`printed_or_used`, `orphans`,
  `listed_but_used`, `report`, `read_kit`), the stand-in `used_by_layers`
  at 4bf5ba5, and src/specfirst/score/layers.py (`mark`, `_derives`,
  `_read`).
- Tests: test_gen_gold_reads.py; the new and the changed test of
  test_gen_mutate_outputs.py; the plants plant_firstonly,
  plant_outputsunion and plant_markall in `<scratch>`/k9/plants.
- dc581f9: `git diff b9ff762 dc581f9 -- CHANGELOG.md docs/lessons.md`.
- `git diff 4bf5ba5 HEAD -- docs/decisions/ADR-048.md` (decision 6 as
  amended, the C3 and C6 sentences, the paragraph on decision 3, what the
  three reach); standard/BACKLOG.yaml, pv.fisher-large-tables; the diff of
  docs/state/gen.md; lesson 197.
- docs/reports/gen-2c.md at a3fdfbb: the count of decisions P4 checked,
  the robustness count, kit 10, the fifth and sixth writings, the merge
  and P3, the answers to pass 1, SME-98's unclaimed pairs, the gates,
  SME-120.
- `<scratch>`: k9/mo.out, mo2.out, c1.out, p3.out; k11/run.sh, b0patch.py,
  run.out; k12/run.sh, check.py, run.out, p4run.out, diff10.out, k7.out,
  k7b.out, mergechk.out, docchk.out, ps.out.
- /root/gen-rest/k12/kits (read only): gold/summary.md,
  gold/decisions.jsonl and gold/identifiability.json of the ten kits;
  twin/gold/graph/coverage.json of kits 5, 8, 9 and 10; kit 2's
  inputs/docs/sap.md.
- gen-3b on track/gen3 at `ff9dac6` (`git show`, read only):
  src/specfirst/gen/documents.py (`summary`, `max_lines`, `max_width`,
  `home_of`), src/specfirst/gen/rewrites/families/m1.jsonl, ADR-049
  decision 9. Here: standard/catalog@3/phrasings/demo.age.groups.yaml and
  the slot check of natural.py.

### What I ran

As in pass 1: Windows git read only; Python under WSL in the checkout
with scripts/env.sh sourced, by marks.sh, pass2.sh and limit.sh in
/root/gen-rest/review-2c1, one command after another; store.py and the
count of summary lines from Git Bash over the WSL share, reading the kits
only. All at a3fdfbb. No kit written, no gate, build or CORE run, no
model called. Long lines are wrapped; "[...]" marks a cut or a note.

P3 on the written kits: old_layers.py is `used_by_layers` as
`git show 4bf5ba5:src/specfirst/gen/conformance.py` has it; marks.py runs
`conformance.read_kit` on each dataset of each kit of the sixth writing,
then the stand-in, `conformance.printed_or_used` (layers.mark) and
`conformance.orphans`:

```text
$ python marks.py /root/gen-rest/k12/kits
kit 1 visible: columns 86; stand-in 75, layers.mark 75; only stand-in [];
  only layers.mark []; orphans []
kit 1 twin: columns 86; stand-in 75, layers.mark 75; only stand-in [];
  only layers.mark []; orphans []
[18 more lines of that form; columns, stand-in, layers.mark by kit, the
 same on the visible data and the twin: 2: 86, 75, 75; 3: 87, 76, 76;
 4: 86, 73, 73; 5: 88, 77, 77; 6: 87, 75, 75; 7: 87, 76, 76;
 8: 86, 74, 74; 9: 86, 76, 76; 10: 86, 70, 70; every line "only
 stand-in []; only layers.mark []; orphans []"]
exit 0
```

pass2.sh: ruff, the single test files, the plants of the gen session, and
test_recheck2.py, mine: a stand-in Bench as in test_gen_mutate_outputs.py
for `bds.eot.record`, whose own value none sets nothing; the writing runs
`mutate_outputs` with the gold reach, the check takes the reach from the
kept matrix with `kits.kept_reach` and mutates again, with one stand-in
for `gold.reads` in both.

```text
$ ruff check src/specfirst/gen/verify.py src/specfirst/gen/kits.py
  src/specfirst/gen/gold.py src/specfirst/gen/conformance.py
All checks passed!
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_mutate_outputs.py
15 passed in 9.91s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_gold_reads.py
4 passed in 4.19s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_conformance.py
11 passed in 4.77s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_m1_defects.py
5 passed in 7.19s
$ python -m pytest -q -p no:cacheprovider tests/unit/test_layers.py
44 passed in 4.44s
$ PYTHONPATH=<scratch>/k9/plants python -m pytest -q -p no:cacheprovider
  -p plant_firstonly tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::
  test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
1 failed, 14 passed in 4.74s
$ PYTHONPATH=<scratch>/k9/plants python -m pytest -q -p no:cacheprovider
  -p plant_outputsunion tests/unit/test_gen_mutate_outputs.py
FAILED tests/unit/test_gen_mutate_outputs.py::
  test_an_output_that_reads_only_what_the_other_value_sets_reads_the_decision
FAILED tests/unit/test_gen_mutate_outputs.py::
  test_the_check_of_a_written_kit_gives_the_matrix_read_through_variants
2 failed, 13 passed in 5.90s
$ PYTHONPATH=<scratch>/k9/plants python -m pytest -q -p no:cacheprovider
  -p plant_readsnothing tests/unit/test_gen_gold_reads.py
FAILED tests/unit/test_gen_gold_reads.py::
  test_an_output_that_reads_a_column_the_decision_sets_reads_it
FAILED tests/unit/test_gen_gold_reads.py::
  test_an_output_whose_layout_the_decision_sets_reads_it
2 failed, 2 passed in 3.53s
$ PYTHONPATH=<scratch>/k9/plants python -m pytest -q -p no:cacheprovider
  -p plant_markall tests/unit/test_gen_conformance.py
[seven FAILED lines: test_an_orphan_column_is_reported,
 test_a_conformance_rule_taken_away_or_a_decision_missing_is_reported,
 test_an_analysis_no_cell_shows_makes_what_it_reads_used,
 test_the_columns_of_advs_that_kit_10_of_gen_2c_left_unused_are_named,
 test_a_conformance_column_left_off_the_list_fails_and_a_decided_one_passes,
 test_the_report_counts_both_rules, test_p3_marks_the_layers_of_read_1e]
7 failed, 4 passed in 3.80s
$ PYTHONPATH=<checkout> python -m pytest -q -s -p no:cacheprovider
  -p tests.conftest test_recheck2.py
[both variants read VS] written: defects []; unfit []; outputs [];
  read_through_variants ['tfl-vitals-by-visit']; identifiable separated
  [three pairs: VS read True, claimed True, separated True]
  kept_reach: {}
  check: defects []; unfit []; same matrix True
[gold reads DM, VS read through variants] written: defects []; unfit [];
  outputs ['tfl-demographics']; read_through_variants
  ['tfl-vitals-by-visit']; identifiable separated
  [three pairs: VS read True, claimed True, separated True]
  kept_reach: {'Out_DM': []}
  check: defects []; unfit []; same matrix True
[only one variant reads VS] written: defects ['bds.eot.record@mod-bds-visits:
  tfl-vitals-by-visit does not read what the decision sets, and yet
  last_analysis_visit changes it']; unfit []; outputs [];
  read_through_variants ['tfl-vi... [cut]
  none | last_on_treatment_value: VS read True, claimed True, separated True
  none | last_analysis_visit: VS read False, claimed False, separated True
  last_on_treatment_value | last_analysis_visit: VS read True, claimed True,
  separated True
  kept_reach: {}
  check: defects [the same defect]; unfit []; same matrix True
[the two variants give one VS (the named limit)] written: defects [];
  unfit []; outputs []; read_through_variants ['tfl-vitals-by-visit'];
  identifiable separated
  none | last_on_treatment_value: VS read True, claimed True, separated True
  none | last_analysis_visit: VS read True, claimed True, separated True
  last_on_treatment_value | last_analysis_visit: VS read False,
  claimed False, separated False
  kept_reach: {}
  check: defects []; unfit []; same matrix True
4 passed in 3.70s
exit 0
```

limit.sh runs test_limit.py, mine (the Bench of test_recheck2.py): the
kit's own value none, the twin giving the vital signs table of none under
last_on_treatment_value, whose build reads what it sets (D2):

```text
$ PYTHONPATH=<checkout>:/root/gen-rest/review-2c1 python -m pytest -q -s
  -p no:cacheprovider -p tests.conftest test_limit.py
[both values give none's table] asked []; defects []; unfit []
  read False; outputs []; read_through_variants None; identifiable
  unseparated; applicable False; reason the output does not read what the
  decision sets
  [three pairs: VS read False, claimed False, separated False]
[last_on_treatment_value gives none's table] asked
  [('last_analysis_visit', 'Out_VS'), ('last_on_treatment_value',
  'Out_VS')]; defects []; unfit []
  read True; outputs []; read_through_variants ['tfl-vitals-by-visit'];
  identifiable unseparated; applicable False; reason the output reads it,
  but under the other decisions of the kit its alte... [cut]
  none | last_on_treatment_value: VS read False, claimed False,
  separated False
  none | last_analysis_visit: VS read True, claimed True, separated True
  last_on_treatment_value | last_analysis_visit: VS read True,
  claimed True, separated True
2 passed in 3.83s
exit 0
```

The summaries of the ten kits against gen-3b's bound (D1):

```text
$ for n in 1 ... 10; do f=$K/kit-$n/gold/summary.md; [lines; lines
  starting "| "; lines from "Visible probes"; widest line]; done
kit 1: lines 87, table lines 65, probe-list lines 11, widest 99
kit 2: lines 91, table lines 65, probe-list lines 14, widest 100
kit 3: lines 90, table lines 64, probe-list lines 14, widest 98
kit 4: lines 89, table lines 65, probe-list lines 12, widest 100
kit 5: lines 89, table lines 65, probe-list lines 12, widest 100
kit 6: lines 86, table lines 64, probe-list lines 10, widest 99
kit 7: lines 87, table lines 64, probe-list lines 11, widest 96
kit 8: lines 88, table lines 65, probe-list lines 11, widest 100
kit 9: lines 89, table lines 65, probe-list lines 13, widest 99
kit 10: lines 89, table lines 65, probe-list lines 12, widest 100
$ git show ff9dac6:src/specfirst/gen/documents.py | sed -n 510,525p
MAX_LINES, MAX_WIDTH = 60, 100
[a comment: a kit of more than one table family, about 63 records, 80
 lines of 110 characters, ADR-049 decision 9]
MAX_LINES_FAMILIES, MAX_WIDTH_FAMILIES = 80, 110
[...]
def max_lines(records: list[dict]) -> int:
    """The lines of a kit's summary page, at most."""
    return MAX_LINES_FAMILIES if _several_families(records) else MAX_LINES
$ diff <(git show HEAD:src/specfirst/gen/documents.py | sed -n
  '/^def summary(/,/^def summary_problems/p') <(git show ff9dac6:... same)
[only the row's name and its "where" differ: gen-3b names the unit of an
 entry the kit holds in several units; no line is added or taken away,
 rows are never wrapped, and the probe list wraps at MAX_WIDTH (100) in
 both]
```

Every decision the ten kits state, held to gen-3b's store of the m1
statements (`git show ff9dac6:src/specfirst/gen/rewrites/families/
m1.jsonl`, saved as m1_store_ff9dac6.jsonl):

```text
$ py -3 store.py <review-2c1> <k12/kits>
store: 105 lines, 105 entry and value
kit 1: records 63, stated 63, stated without an accepted text 0 []
kit 2: records 63, stated 29, stated without an accepted text 0 []
kit 3: records 62, stated 62, stated without an accepted text 0 []
kit 4: records 63, stated 28, stated without an accepted text 0 []
kit 5: records 63, stated 26, stated without an accepted text 0 []
kit 6: records 62, stated 62, stated without an accepted text 0 []
kit 7: records 62, stated 22, stated without an accepted text 0 []
kit 8: records 63, stated 25, stated without an accepted text 0 []
kit 9: records 63, stated 63, stated without an accepted text 0 []
kit 10: records 63, stated 28, stated without an accepted text 0 []
```

Lookups over the share, read only: no file of kit 10 holds "printed or
used" (`grep -rl` over the kit: nothing), so a kit holds no P3 mark or
count; in the ten matrices only kit 10 has `bds.eot.record` with the own
value none; in kits other than 7, 27 decisions are written "unseparated"
and not read (and one with no alternative), none of their pairs with the
own value separated.

### What holds (by question)

- C1 is settled. The writing and the check now take one path: an output
  the gold build does not read asks the builds of the pair's values other
  than the kit's own, for any separated pair; the matrix keeps the gold
  readers in `outputs` and the others in `read_through_variants`;
  `kept_reach` gives the check the gold reach from `outputs` alone. The
  kit-10 test and test_recheck2.py (four cases, among them a variant that
  reads and one that does not, and a decision the gold build reads in
  another output) give the same matrix in both; plant_firstonly and
  plant_outputsunion (181d2a8's two behaviours) fail it. `gold.reads` has
  tests (layout binds, an output not shown), with `_read_elements`
  stubbed; plant_readsnothing fails them. On a real build: the check of
  the written kit 10 (k12/run.out) decides P4 again and finds the matrix
  equal and no P4 problem, with `read_through_variants`
  ['tfl-vitals-by-visit'] for `bds.eot.record`. `p4_coverage` takes the
  gold reach in the writing and the kept `read` in the check; with the
  matrices equal, both hold. The limit both paths now share is D2.
- P3 through `layers.mark` is right. `printed_or_used` hands it the
  dataset's ADaM column names, the ARS file as read (mark indexes it;
  `verify.p3` passes `ars_file`, not the index), the graph's edges (mark
  keeps `derives_from` from ADaM to ADaM), the working columns, and every
  bound element as one decision (mark keeps the `adam:` ones); no cell
  paths, so no column is printed, which P3 does not need (it keeps all
  but conformance). The stand-in followed the graph's `reads` edges and
  every `derives_from`; P3 holds those edges to the ARS file, and on these
  kits no `derives_from` out of ADaM leads back to an ADaM column. The
  tests pass, and plant_markall fails seven of test_gen_conformance.py.
  marks.py shows the two mark every dataset of the ten kits alike (D4 on
  how the report shows it).
- R8. The P4 count by kit, SME-98's unclaimed pairs and the facts of
  SME-120 (kit 10: 164 cells of events, 53 above their subjects, ADAE 659,
  645, 643) are those of k12/p4run.out; the fifth writing, B0 (kit 2 not
  written, kits 1 and 3 to 10 the same as B) and the slice compare (1326
  files, 0 differ) those of k11/run.out; the sixth writing, the checks of
  kits 10 and 2 and their problem counts (45 and 42) those of
  k12/run.out; kit 10's two changed files those of k12/diff10.out; kit 7
  those of k7.out and k7b.out. The merge dc581f9 keeps both CHANGELOG
  lines and renumbers gen-2c's lesson to 196 after main's 195
  (mergechk.out: 196 rows, release and engines checks pass, ruff clean);
  lesson 197 follows. The ADR's paragraph on decision 3 says what the
  code does, limit included; "a kit with no such pair keeps its matrix
  and its bytes" stands on kits 1 to 9 of the fifth writing equal to the
  fourth's. Where the text does not hold: D3, D4, D5.

### The reading of the documents problems

I agree for two of the three, not for the summary.

- No accepted text for the m1 statements: gen-3b's. Its store holds an
  accepted text for the entry and value of every decision the ten kits
  state (store.py), and the 22 and 20 "missing" paragraphs of kits 10 and
  2 are statements of m1 that the store here lacks. Whether each text
  passes its read-back on the merged kits, the writing on the merge shows.
- The slot check of `demo.age.groups` (kit 2): gen-3b's store too. Kit
  2's paragraph is the phrasing template of catalog@3 ("... ages in years,
  ...: {cuts}."), which puts "years" before the number while the statement
  has "50 years"; catalog@3 is frozen, so the template stays, but gen-3b's
  store has an accepted text for `stated_cuts` with the number first ("...
  each of the ages {cuts} years, ..."), which should take the template's
  place; the writing on the merge shows it.
- The summary over 60 lines: not settled by gen-3b's rule (D1).

### Findings

D1. BLOCKS (the gates). Every m1 kit's summary is longer than gen-3b's
bound for a kit of several families.

- Where: `documents.summary` and `summary_problems`; on ff9dac6
  `max_lines` gives 80 for a kit of several families (ADR-049 decision
  9: "about 63 records: its page may hold 80 lines"); the report's sixth
  writing ("its summary takes `max_lines(records)` in place of 60") and
  docs/state/gen.md ("which gen-3b's store and summary rule are for").
- Failure scenario: the ten kits' summaries hold 86 to 91 lines: 10 or
  11 before the table, 64 or 65 lines of table (its head and one row per
  record, never wrapped), a blank line and a list of visible probes of 10
  to 14 lines. gen-3b's `summary` makes the same lines, so on the merge
  `kits.check` reports "the summary has N lines, more than 80" for every
  m1 kit, and the gates gen-1b and gen-2c fail after the merge too.
- What would settle it: base's choice before the final writing: an
  amendment of ADR-049 decision 9 with a bound the m1 kits meet (91 here,
  more with a longer probe list), or a shorter page for a kit of several
  families (for example the probes as a count); a unit test that holds
  the summary of a real m1 kit's records and probes to the bound; the
  writing on the merge with no "summary" problem.

D2. BLOCKS until base decides. The limit of the paragraph on decision 3
lets a kit through P4 that the claim of decision 3 should refuse.

- Where: `verify.mutate_outputs`, the pair loop: a variant's build is
  asked only `if not read and separated`; unfit and the state come from
  the pairs with the kit's own value, and a pair is claimed only where it
  is read. ADR-048, the proposed paragraph: "A pair that does not change
  the output is not asked, so a claim that rests only on a variant's
  build and that the pair does not separate is not seen: a limit".
- Failure scenario: the case decision 3 is for. The kit's own value of
  `bds.eot.record` is none, `tfl.vs.scope` lists End of Treatment, and a
  probe fails, so the twin gives none's vital signs table under
  last_on_treatment_value, whose build reads what it sets. The claim
  holds and the pair is unseparated: the kit should be unfit. test_limit
  gives no unfit and no defect; the decision is written unseparated, not
  applicable, with the reason "does not read what the decision sets", or
  NO_PROBE_M1 where the third value changes the table. In that second
  case the build of last_on_treatment_value was asked (for its separated
  pair with last_analysis_visit) and read the table, and its pair with
  none still keeps `read` false: one build, two answers. So P4 cannot
  refuse a kit on this claim when the own value sets nothing, and no
  plant of that case can fail it (R5). The check takes the same path, so
  it passes such a kit too (at 181d2a8 the check would have reported it
  unfit, pass 1 C1). No kit of the sixth writing is hit: kit 10, the only
  one with the own value none, separates its pairs. Whether one of the 27
  decisions written unseparated and not read in kits 1 to 6 and 8 to 10
  is read through another value's build, the kits' files do not tell (for
  kit 9's `pop.safety.grouping`, whose own value binds nothing in
  coverage.json, it would take the other value's build).
- What would settle it: either ask the other value's build for every
  computed pair with the kit's own value, separated or not (the builds
  exist; at most one `gold.reads` per value and output, which `asked`
  already keeps), with both cases of test_limit as plants that must give
  unfit, and the writing showing whether a kit changes; or base
  approves the limit with its consequence written in the ADR (P4 does not
  refuse a kit whose own value sets nothing when the twin fails the
  claim; the decision is written unseparated).

D3. Does not block beyond the robustness count. The answer to C2 says
filled what is not.

- Where: the report, "The findings of the first review", C2: "filled in
  this report (the robustness count, ..., the gates);
  standard/BACKLOG.yaml `pv.fisher-large-tables` gives the count of each
  reason, as the ADR says". The robustness count is "(to come ...)"
  (line 1464), the gates too (line 2045), and the BACKLOG record still
  says "6 of 70 m1 designs of gen-1b's robustness run", for `fisher_walk`
  alone.
- Failure scenario: a reader takes C2 as answered (R8).
- What would settle it: the answer says what is still to come; then the
  robustness count in the report and in the BACKLOG record, with
  `fisher_walk_variant` counted apart.

D4. Does not block. The report's ground for "the stand-in and
`layers.mark` mark a kit alike" holds no marks.

- Where: the sixth writing ("Kits 1 to 9 are byte for byte those of the
  fifth writing ..., so P3 through `layers.mark` changes no byte of
  them") and the merge section ("so the two should mark a kit alike. The
  sixth writing compares every kit with the fifth").
- Failure scenario: a written kit holds no P3 mark or count (P3's counts
  are printed by the check only), so equal bytes show only that P3 found
  no orphan in either tree; two markings that differ without an orphan
  would leave the bytes equal.
- What would settle it: a compare of the marks themselves. marks.py does
  it: every dataset of the ten kits alike, no orphans. The report can
  cite such a compare for the claim.

D5. Does not block. ADR-048's sentence for C6 names halves "under both
rules" that one file holds.

- Where: the P2 half rule, "Their vectors hold halves that a double holds
  exactly (0.125, 0.5, 2.5, 6.25, 18.75 and negatives) under both rules".
- Failure scenario: 6.25 and 18.75 stand in
  display_round_half_even.json only; display_round_half_away_from_zero.json
  holds the halves 0.125, 0.5, 2.5, 123456789012.5, -0.125 and -0.5. The
  argument holds (each rule's vectors hold exact halves); the list
  overstates.
- What would settle it: the halves of each file named, or "under both
  rules" moved to the halves both hold.

### What I did not check

- The robustness count (not run) and every gate (not run); the writing
  on the merge of gen-3b, and the trial merge's conflicts (`<scratch>`
  mt.out) beyond D1 and the reading above.
- Whether gen-3b's texts pass their read-back and slot checks on these
  kits, and whether a row of gen-3b's summary, with its unit names, stays
  within 110 characters.
- `gold.reads` on a variant's build other than through the check of the
  written kit 10; kit 10's graph.
- Whether any of the 27 decisions written unseparated and not read is
  read through another value's build (D2).
- The read-1e work merged by dc581f9 beyond its CHANGELOG and lessons
  resolution and `layers.mark` (reviewed under read-1e).
- The domain of SME-98 and SME-120 (counts only).

### Verdict

NOT SIGNED, while the gates and the robustness count are missing. C1 is
settled (code, tests, plants, and the check of the written kit 10), and
P3 through `layers.mark` is right. Beyond those two missing things, D1
blocks (every m1 kit's summary exceeds gen-3b's 80 lines, so the gates
fail on the merge as well) and D2 blocks until base decides (the limit of
decision 3 lets P4 pass a kit whose own value sets nothing when the twin
fails the claim). D3 goes with the robustness count; D4 and D5 do not
block. On the documents problems: I agree that the missing texts and the
slot check of `demo.age.groups` are gen-3b's; the summary is not (D1).

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-2c

## Pass 3 (2026-12-13, commit 0715a89)

Commit: `0715a89334a6bc48c01070607fe1fef85a0e16a3`, HEAD of track/gen,
working tree clean. New since pass 2: `27fc9a8`, `18bd37f` (D2);
`c4ea335`, `922b470`, `5a8a6b1`, `37a2c54` (D3 to D5, base's answer on
D1, the robustness count, the seventh writing); `ea2ce4d` (base's
approval of six texts); `3d59980` (the merge of main `2327578`: gen-3b,
catalog-4b, exam, read-1e, phmpt-1); `e3896bd` (the m1 kits take gen-3b's
phrasing families; a summary of several families holds 100 lines);
`aa2e4e2` (ADR-049's amendment of decision 9, SME-120, the comment of
`GENERATOR_M1`); `0715a89` (docs: the fourth slice compare, the eighth
writing, the gates of the change). The rules of pass 1 hold; my scripts
and outputs are in /root/gen-rest/review-2c3 under WSL. The 18
clean-clone gates on 0715a89 were running when I wrote this (`<scratch>`
g3/A.out and g3/B.out at 05:23 UTC: gen-2c and read-2a, the first gate
of each chain, started at 05:04); I did not wait for them.

### What I read

- `git diff a3fdfbb..0715a89` of src/specfirst/gen/ (verify.py,
  kits.py, documents.py, gold.py, `__init__.py`, layoutcheck.py) and the
  new tests (the two of test_gen_mutate_outputs.py,
  test_gen_m1_phrasing.py, test_gen_summary_lines.py); `git show --cc
  3d59980` and, for each of its six conflicted files, the lines of each
  parent that the merge does not hold; `git diff e3896bd 0715a89`.
- docs/decisions/ADR-048.md, the amendment of gen-2c (fisher_walk_variant,
  decision 3, the P2 half rule, C3, C6); ADR-049 decisions 4 and 9 and
  the amendment of decision 9; standard/BACKLOG.yaml
  `pv.fisher-large-tables`; docs/state/sme-review.md, SME-120;
  docs/lessons.md, rows 196 to 205.
- docs/reports/gen-2c.md at 0715a89: the robustness count, D2 of the
  second review, the answers to pass 1, the merge of 2327578, the
  phrasing families, the summary of 100 lines, the eighth writing,
  SME-120 and the comment, "What the change reaches", "Gates".
- src/specfirst/gates.py: the checks of every gate, for which of them
  call code the change touches; `git diff 2327578 0715a89` of
  src/specfirst/gen/gate.py and layoutcheck.py; score/gate.py
  (`write_kits`), score/roundgate.py, harness/gate3a.py (`_kits`),
  compile/reviewlist.py, compile/gate.py (`backlog_check`);
  tests/unit/test_gen_gate.py; docs/reports/catalog-4b.md (std-2c1).
- `<scratch>`: k14/run.out; m3/pre.out, lines.out, plant2.out, t1.out,
  decdiff.out; k9/robust4.out; k13/marks.out and marks.py; g3/chain.sh,
  launch.sh, A.out, B.out.
- /root/gen-rest/k14/kits (read only): kit.yaml and gold/summary.md of
  the ten kits.

### What I ran

Windows git read only; Python under WSL in the checkout with
scripts/env.sh sourced, by pass3.sh in /root/gen-rest/review-2c3; the
kits read from Git Bash over the WSL share. All at 0715a89. No kit
written, no gate, build or CORE run, no model called. Long lines are
wrapped; "[...]" marks a cut or a note.

The slice's `GENERATOR` over the commits of the change (D6):

```text
$ git rev-parse --short origin/main
2327578
$ git rev-list --count origin/main..0715a89
89
$ for c in $(git rev-list origin/main..0715a89); do git show
  $c:src/specfirst/gen/__init__.py | grep '^GENERATOR = '; done
  | sort | uniq -c
      4 GENERATOR = "gen-1b.1"
     85 GENERATOR = "read-2b.1"
$ git show origin/main:src/specfirst/gen/__init__.py | grep '^GENERATOR = '
GENERATOR = "gen-1b.1"
[the four commits with gen-1b.1: 3d59980, e3896bd, aa2e4e2, 0715a89]
$ git ls-tree --name-only 0715a89 src/specfirst/harness/kept/
src/specfirst/harness/kept/R-task-6cf99148646a
src/specfirst/harness/kept/probe-task-50024a8d7ca2
```

The merge: the lines of each parent that 3d59980 does not hold
(`comm -23` of the sorted unique lines), then the lines main added since
the merge base `b9ff762` that it does not hold:

```text
file                    ea2ce4d  2327578  main's added lines
CHANGELOG.md                  4        0        0
standard/BACKLOG.yaml         4        0        0
docs/lessons.md               2        0        0
docs/state/gen.md             2       25        6
src/specfirst/gen/__init__.py 1        0        0
src/specfirst/gen/gold.py     1       22        0
[track lines dropped: CHANGELOG's list of gates passed as main rewrote
 it; the "waits" lines of two catalog-4b records, done on main; lessons
 196 and 197 (now 204 and 205); in gen.md the lesson number and
 "documents.py and gate3.py; gen-1b and gen-2c do not touch them" (no
 longer true); GENERATOR "read-2b.1"; the compile line without
 allow_proposed. gold.py's 22 lines of main are lines the track
 rewrote, none changed on main since the base; gen.md's 6 are main's
 old Next section, rewritten in the track (gen-3c next, line 559).]
```

pass3.sh: ruff, seven single test files, my plant of D2's old
condition, and two test files of mine. test_recheck2.py is pass 2's (a
stand-in Bench for `bds.eot.record`, whose own value none sets
nothing). test_limit3.py builds on it: D2's case, the
vital signs table read only in the builds of the two other values, and
the twin giving none's table under one or both of them; it asserts the
kit unfit, each (build, output) asked once, and the check of the written
kit giving the same matrix, defects and unfit. plant_separatedonly puts
back `if not read and separated:`.

```text
$ ruff check src/specfirst/gen/verify.py src/specfirst/gen/kits.py
  src/specfirst/gen/documents.py src/specfirst/gen/gold.py
  src/specfirst/gen/__init__.py
All checks passed!
$ python -m pytest -q -p no:cacheprovider tests/unit/test_gen_mutate_outputs.py
17 passed in 5.46s
$ [the same] tests/unit/test_gen_gold_reads.py
4 passed in 3.25s
$ [the same] tests/unit/test_gen_m1_phrasing.py
4 passed in 3.81s
$ [the same] tests/unit/test_gen_summary_lines.py
3 passed in 2.70s
$ [the same] tests/unit/test_gen_conformance.py
11 passed in 3.48s
$ [the same] tests/unit/test_gen_m1_defects.py
5 passed in 6.49s
$ [the same] tests/unit/test_m1_refusals.py
5 passed in 6.39s
$ PYTHONPATH=/root/gen-rest/review-2c3 python -m pytest -q
  -p no:cacheprovider -p plant_separatedonly
  tests/unit/test_gen_mutate_outputs.py
FAILED [...]::test_a_claimed_pair_read_only_through_the_other_value_
  that_does_not_separate_is_unfit
FAILED [...]::test_a_value_s_build_reads_the_decision_for_every_pair_of_it
2 failed, 15 passed in 5.50s
$ PYTHONPATH=<checkout>:/root/gen-rest/review-2c3 python -m pytest -q -s
  -p no:cacheprovider -p tests.conftest test_limit3.py test_recheck2.py
[both values give none's table] asked [(last_analysis_visit, Out_DM),
  (last_analysis_visit, Out_VS), (last_on_treatment_value, Out_DM),
  (last_on_treatment_value, Out_VS)]; defects []; unfit
  ['bds.eot.record@mod-bds-visits: [...]']
  read True; outputs []; read_through_variants ['tfl-vitals-by-visit'];
  identifiable unseparated; applicable True
  none | last_on_treatment_value: VS read True, claimed True,
    separated False
  none | last_analysis_visit: VS read True, claimed True, separated False
  last_on_treatment_value | last_analysis_visit: VS read True,
    claimed True, separated False
[last_on_treatment_value gives none's table] [the same asks, no defect,
  the kit unfit; none | last_on_treatment_value separated False, the
  other two pairs separated True]
[the four cases of test_recheck2.py as in pass 2: both variants read VS,
  gold reads DM and VS through variants, the two variants give one VS:
  no defect, not unfit; only one variant reads VS: the defect "does not
  read what the decision sets"; the check the same in each]
6 passed in 3.34s
exit 0
$ [the same, test_limit3.py alone, with -p plant_separatedonly]
FAILED [...]test_limit3.py::[...][both values give none's table]
FAILED [...]test_limit3.py::[...][last_on_treatment_value gives none's
  table]
2 failed in 2.27s
```

The summaries of the eighth writing, read from the kits:

```text
$ for n in 1 .. 10: wc -l and the widest line of gold/summary.md, and
  scope and generator of kit.yaml, under /root/gen-rest/k14/kits/kit-$n
kit-1 lines 87 widest 108 scope: m1 generator: gen-2c.1
kit-2 lines 91 widest 99   kit-3 lines 90 widest 108
kit-4 lines 89 widest 101  kit-5 lines 89 widest 99
kit-6 lines 86 widest 108  kit-7 lines 87 widest 97
kit-8 lines 88 widest 99   kit-9 lines 89 widest 105
kit-10 lines 89 widest 99  [every kit: scope m1, generator gen-2c.1]
```

And the robustness count of the report against its output:

```text
$ diff <(sed -n 1489,1560p docs/reports/gen-2c.md)
  <(grep -v '^held-done\|^\$ ' <scratch>/k9/robust4.out | tail -72)
  && echo "same 72 lines"
same 72 lines
```

### What holds

- D2 is settled. `mutate_outputs` asks a value's build for every pair of
  it (`if not read:`), once per (value, output) (`asked`), and a claimed
  gold pair no claiming output separates is unfit. Both of D2's cases
  now make the kit unfit, and the check of the written kit finds the same
  matrix. The two new tests fail on the old condition, and so do mine.
  The seventh writing shows no kit changed bytes, so none of the 27
  decisions written unseparated and not read is read through a variant
  (my open point of pass 2). Decision 3 of ADR-048 says what the code
  does; its "a claimed pair the twin does not separate is unfit" stands
  "as before", for the gold pairs (`verify.mutate_outputs`' docstring:
  "a gold pair that an output claims"), as my case "the two variants give
  one VS" shows.
- D1 is settled by base's option (a): ADR-049's amendment of decision 9
  (100 lines of 110 for a summary of several families),
  `documents.MAX_LINES_FAMILIES, MAX_WIDTH_FAMILIES = 100, 110`, and
  test_gen_summary_lines.py, which fails at 80, 99 and 101 and passes at
  100 (m3/lines.out), with the slice still at 60 lines and one family
  plus tfl.output.include counted as the slice (m3/plant2.out). The ten
  summaries hold 86 to 91 lines, at most 108 wide; the eighth writing's
  kits.check gives 0 problems for each kit (k14/run.out).
- D3 is settled: the robustness count is in the report, its 72 lines are
  robust4.out's, and `pv.fisher-large-tables` holds its counts
  (fisher_walk 11: the hand calculation's walk 7, the engines' bound 4;
  fisher_walk_variant 1; kept 58) and C3's "fails closed". D4: the marks
  of the stand-in and `layers.mark` on both data of the ten kits of the
  sixth writing are the same (k13/marks.out, a symmetric difference).
  D5: the C6 sentence names each rule's halves.
- The merge 3d59980: `GENERATOR = "gen-1b.1"` (main's, the bump shared
  by gen-1b and gen-3b) with `GENERATOR_M1 = "gen-2c.1"`, and
  `compile_records` with `house_view(house, datasets)` and
  `allow_proposed=True`, are right. Main's lines all survive in the six
  files, and the track lines it drops are ones main rewrote or that no
  longer hold (table above). Lessons: 205 rows, 196 to 203 main's, 204
  and 205 gen-2c's (m3/pre.out).
- e3896bd: `_attempt_m1` hands the split to `documents.write`;
  `phrasing_problems` (the held-out family in every paragraph of a sealed
  kit, in none of another) serves `check` and `_check_m1`; the plants of
  m3/t1.out each fail one test. The ten kits draw from m1 and m2 only,
  `test_only` None (m3/decdiff.out), as they must, no kit being sealed.
  `git diff e3896bd 0715a89` touches docs and one comment of
  `__init__.py` only, so the eighth writing stands for the final commit.
- `GENERATOR_M1` riding gen-3b's documents: I agree. ADR-049 asks a
  bump of it only "if an m1 kit has been kept under its first value".
  origin/main has no `GENERATOR_M1`; kits/seeds/seeds.yaml holds
  `seeds: {}` and kits/seen.yaml `seen: []`; the kept dry run is a slice
  kit. No kit of the scope m1 has left the track under gen-2c.1 either,
  so the kits of the merged commit are the first named gen-2c.1.
- The reason for leaving out real-1 to real-6, issue-31 and phmpt-1
  holds. Against main the machine gains a branch for `count.records`
  alone (ard.py +2, methods.py +5, the R engine likewise); no file under
  kits/ names count.records or "Count of records"; the ARS binding goes
  by a method's name, and the new name is its own; their check
  "registry" is issue-32's and repo-1's, which run; a real kit pins
  yamaa, not the registry. std-2a and std-2d (the pilot) stand on the
  same reason.
- Other gates that read files the change edits are held by the unit
  tests every gate runs: standard/BACKLOG.yaml by test_versions.py
  (`backlog.problems(root) == []`, the problems of `backlog_check`);
  docs/state/sme-review.md by test_reviewlist.py (the review list of the
  data against the real file; SME-120 is a heading no data names yet).
  The compile reads no method registry, so the checks of catalog@n do not
  meet count.records.
- m3/pre.out: lessons, ASCII (1999 files), ruff, the release check and
  `pushcheck commits origin/main..HEAD` (89 commits, 0 findings) pass.

### Findings

D6. BLOCKS (text only). "What the change reaches" states as fact for
the read-2a bullet something that is false at the reviewed commit.

- Where: docs/reports/gen-2c.md, the read-2a bullet: "The slice's
  `GENERATOR` is `read-2b.1` in every commit of the change", with the
  output of `git rev-list --count origin/main..HEAD` (59) and 59 commits
  of read-2b.1; and the bullet's head, the kept run
  src/specfirst/harness/kept/R-task-65d0aae26078.
- Failure scenario: at 0715a89 the change has 89 commits, 85 with
  read-2b.1 and 4 with gen-1b.1 (above), and R-task-65d0aae26078 is gone
  from kept/. A reader who runs the printed commands gets other numbers
  (rule R8). What the bullet needs holds: the change sets no slice
  `GENERATOR` of its own (the final commit's is main's gen-1b.1), and
  the kept run of the final commit, R-task-6cf99148646a, binds the same
  four entries with `pins` unbound, as its last sentence says.
- What would settle it: the bullet written for the final commit, with
  the kept run R-task-6cf99148646a and an output that shows the change
  sets no `GENERATOR` against main (for example `git diff origin/main
  HEAD -- src/specfirst/gen/__init__.py | grep '^[-+]GENERATOR'`, which
  should show only `GENERATOR_M1`).

D7. BLOCKS (the gates). The list of the gates the change reaches leaves
out, without a reason, gates whose checks run code the change edits or
write slice kits with the changed generator, the rule by which the list
takes the eight of the seed gen-2a, exam-1, exam-2 and read-1e.

- gen-1a: its four checks call src/specfirst/gen/gate.py, which the
  change rewrites for both scopes: `design_of`, `decided`, `units_of`;
  `planted_probe_defects` with a new first plant ("no unit, so no
  decision of the study to check") and the plant of the parts of the
  per-table probes; `nothing_to_check`; the line of the probes. The slice
  studies also pass through study.py, sdtm.py, subjects.py, terms.py
  and pgfix.py, all edited. Its last clean-clone log
  (build/gates/gen-1a/clone/gate.log) is of 2026-11-23, commit 4de3db2.
  test_the_gate_checks_see_their_planted_defects runs the determinism
  and probe checks with their plants on one slice seed in every gate's
  unit tests; CORE and the controlled terms on the ten slice seeds run
  only in gen-1a. "The gate gen-1a stays as it is" (docs/state/gen.md,
  gen-1b) names its definition, not a run.
- std-2c1: its check "layout v0" writes the ten slice kits of gen-2a and
  runs `layoutcheck.check`, to which the change adds `m1_refusal`;
  catalog-4b edited layoutcheck.py on main (`c6885dc`), and the two
  edits meet first in 3d59980. catalog-4b ran std-2c1 on main's side
  only (1015407, docs/reports/catalog-4b.md).
- read-3a: `gate3a._kits` writes kits 4 and 5 of the slice of
  `gate2.SEED` by `kits.generate(..., with_r=False)`, through kits.py,
  which the change edits. The fourth compare covers those kits as
  written with R; the harness is unchanged against main. Low risk, but
  by the list's rule it belongs.
- read-1d: its four checks (content check, round record, rounds frozen,
  scratch removed) are four of read-1e's, which is in the list. A line
  saying so is enough.
- Failure scenario: a gate the change breaks (gen-1a's CORE or probe
  check on a slice seed, std-2c1's layout v0 with both edits of
  layoutcheck) is first found after the merge into main.
- What would settle it: gen-1a, std-2c1 and read-3a on clean clones of
  the final commit (gen-1a about 20 minutes, most of it CORE; std-2c1
  writes ten kits), or a reason for each that base accepts, in the list;
  read-1d named as covered by read-1e.

### What I did not check

- Every gate (running), including the ones D7 names.
- The kits of the eighth writing beyond kit.yaml and gold/summary.md;
  their documents' read-back and slot checks stand on k14/run.out
  (kits.check, 0 problems each).
- The work merged by 3d59980 (catalog-4b, exam, read-1e, phmpt-1, gen-3b)
  beyond the six resolutions and where it meets gen-2c
  (`gold.compile_records`, layoutcheck.py, the phrasing families,
  the summary limits); each was reviewed in its own package.
- Kits written with `with_r=False` (read-3a's path) against kits written
  with R.
- The domain of SME-120 (counts only).

### Verdict

NOT SIGNED while the gates run. D1 to D5 are settled: D2 in code with
tests that fail on the old condition, D1 by base's amendment of ADR-049
and a limit the ten kits keep with 9 lines to spare, D3 to D5 in the
documents. The merge's resolutions are right, and I agree that gen-3b's
document changes may ride on gen-2c.1 and that real-*, issue-31 and
phmpt-1 may stay out. D6 (a stale paragraph and output in the impact
list) and D7 (gen-1a, std-2c1 and read-3a reached but neither run nor
left out with a reason; read-1d covered by read-1e) block. I sign when
the 18 gates and D7's pass on clean clones of the final commit, or base
accepts the reasons, and D6 is corrected.

Reviewer: a fresh-context agent (Claude, Opus 5.5) that did not write
gen-2c

Result: waiting for the gates
