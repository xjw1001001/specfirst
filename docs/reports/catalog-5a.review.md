# catalog-5a: review (rule R7)

- Package: catalog-5 (ADR-051), its first part catalog-5a: version 5 of
  the decision catalog and of the house standard as drafts, and what
  reads them; track catalog4
- Commits reviewed: cfc77993, fb0ba828, 9a7e64c1, 4f58ee85, 592c4e17,
  6f6b5b0a, b34573e1, 77e2aeca, 34f323ba, 19134b43, 9ff4bf51: the first
  parent line after 16c008d0, without the merge 283e049a of real-4. The
  ranges read: `git diff 16c008d0 6f6b5b0a` (235 files, most of them the
  copy of version 4, read as the difference of catalog@5 from catalog@4
  and of open-default@5 from open-default@4) and `git diff 283e049a
  9ff4bf51` (23 files, 1060 insertions, 60 deletions)
- Reviewer: a fresh context
- Date: 2026-12-21, ended 2026-12-22
- Every line number is of 9ff4bf51. The checkout moved while I worked
  (a merge of another session); I read git blobs and my own copies only.

Verdict: no blocker. Three findings to fix or to list as open (F1 to F3),
three notes (F4 to F6), of which F6 is older than the part. See the end.

## What I checked and how

All runs were in copies of my own (`git archive` of 9ff4bf51, 283e049a,
16c008d0, 6f6b5b0a, fb0ba828, 77e2aeca and 34f323ba, unpacked under
/tmp/catalog4-review-*), with `specfirst.__file__` asserted to lie in the
copy, on processors 16 to 31 under nice. No gate, no build, no CORE, no
model call. No file of the checkout was written.

1. The part's tests at 9ff4bf51 (test_layout_subjects,
   test_gen_subjects_v5, test_gen_reference_v5, test_versions_read_once,
   test_catalog5, test_gen_reaches_by_pair, test_gen_coverage_pinned,
   test_gen_reaches, test_gen_gate2c): `127 passed`. With the older tests
   of the generator, the references, the versions and the tiny study (19
   files): `295 passed in 862.60s`.

2. Frozen trees. The tree hashes of catalog@1 to @4, open-default@1 to @4
   and standard/schemas are the same at 16c008d0 and at 9ff4bf51, and
   those of the versions equal `versions.PINNED`. No commit of the part
   changes PLAN.md, standard/methods or standard/schemas (`git diff --stat`
   of both ranges over them is empty; what differs over the whole span
   came with the merge of real-4).

3. Version 5 against version 4. The differences are the labels, headers
   and READMEs, the two phrasings `plain`, the third probe with its line
   in the entry, migration.yaml (no line, a comment), `subjects: N` in the
   four layouts, the three spellings in both matches of ADVS, the change
   log and STANDARD.md, and the provenance file. Nothing else.

4. The amendment of ADR-003 is the approved text word for word (compared
   by words).

5. The numbers of the commit messages, run again on the states they name:

   ```
   fb0ba828, its six test files:                    39 failed, 41 passed
   test_layout_subjects on 283e049a:                28 failed (22 then)
   test_gen_subjects_v5 on 77e2aeca:                6 failed, 4 passed
   test_versions_read_once on 34f323ba:             3 failed, 6 passed
   181 files of the standard:  Python reader 0.848 s, C reader 0.083 s
   200,000 brackets:  Python RecursionError; C reader ends the process (exit -11)
   ```

   All as stated. "About 8 times faster" is 10 times on these files.

6. The YAML readers. Both readers over versions.yaml, the methods, every
   catalog, house and accepted version and kits/*/kit.yaml: 789 files, 0
   differ. `repoyaml` is called at compile/versions.py:127 and 262,
   compile/catalog.py:162 and machine/registry.py:259. I followed every
   caller of `catalogs.read_yaml` and `registry.load`: each reads
   standard/ of a root. harness/gate2b.py gives them a copy of the
   standard that it made itself. None reads a kit, a proposal, a fragment
   or an answer, so none can read a text from outside the repository.
   `versions.load` is right as it stands: the key is the bytes, an error
   is not kept, the caller gets its own dict.

7. My own plants: 48, one at a time in a copy, chosen before I opened the
   author's list. 32 caught, 16 missed. Of the 16, four change no output:
   the parts in the order of `shown` (the grid gives the same text); a
   result the ARD lacks left out (the build refuses it as before); `any`
   for `all` in gate2.by_pair (the four families of m1 have the same row);
   plant_vitals._reads at version 4 (it asks only about three entries
   whose rows are the same in both versions). The other twelve are F2.

## The four questions

### 1. The four layouts against the amendment

Yes. plan, fill, build, shell and compare_reference follow it, but for
two cases of compare_reference (F1, F5). A layout without the key is
untouched.

- A sweep with the pair set to version 5, over ten kinds of data, 25 to 65
  drawn vectors each, with both forms of the percentage, `subjects` and
  `subjects_and_events`, the thresholds, `side_by_side` and `stacked`,
  the total column and `subjects_with_data`. The data: the last arm (the
  control) gone; the first gone; both active arms gone; the last arm
  randomized and never dosed; both active arms so; an arm without vital
  signs; an arm without age, sex, race and ethnicity; no adverse event in
  the study; none in one arm; the unscheduled visits spelled Unscheduled
  and unscheduled with an arm gone. Grid against hand calculation:

  ```
  1324 tables compared, 839 of them with a column of (N=0),
  44 with a total column of (N=0)
  equal: 1323; differing: 1 (F6, not a matter of this part)
  ```

- Where the machine refused to build (a sort by a column the grid does
  not have, Fisher's test over its bound), the reference refused the sort
  too; the bound is the engine's own.
- Fill, by reading and by plants P01 to P14: the header's own count goes
  before the group's; a header result without a value is not 0; an extra
  column has no subjects; the zero template in force is the one whose
  parts count; the missing text with braces is text.
- The shell plans without rows, so the rule never applies there.
- Without the key: `_without_subjects` is not reached (grid.py:769-773),
  and the 135 results of question 3 below are the same bytes before and
  after.

### 2. The reference against the grid

The same rule, keyed on the subjects of the column (`without_subjects`,
reference.py; the plant that keys it on the denominator is caught). I
found no vector and no data where the two part on a column without
subjects or on the spelling of a visit. The one difference of the sweep
is F6: vital signs, columns with subjects, the same in version 4 and in
the code before this part.

The rows by pair of catalog@5 against the hand calculation (10 studies of
m1 planted under catalog@5, 8 vectors each, 4 tables, 6 pairs of rules):

  ```
  1920 pairs: claimed 333, all 333 differ; never 1587, all 1587 the same
  (96 of them, of demographics, compare a refusal of the reference)
  ```

### 3. `gen verify` on a kit of catalog@4

Nothing changes. Kits written and verified by each state of the code:

  ```
  283e049a against 9ff4bf51: slice kits 1, 4, 7 and m1 kits 1, 3
      (762 files): 0 differ, 0 problems on both sides, the words of
      gen verify the same
  16c008d0 against 6f6b5b0a: slice kit 4 and m1 kit 1 (314 files):
      0 differ, 0 problems, the same words
  6f6b5b0a against 9ff4bf51: only kit.yaml differs (it holds the hash of
      the method registry, which the merge of real-4 changed)
  ```

None of these kits has a column of 0, so I compared that case apart: the
pair of version 4, the last arm gone, the last arm never dosed, both
active arms gone, 12 vectors each, every grid and every reference hashed:

  ```
  283e049a  KEPT 135 0d71007a7f98eda5...
  9ff4bf51  KEPT 135 0d71007a7f98eda5...
  ```

The version followed: verify.reference_of reads the design
(verify.py:207), p2 gets it at gate2.py:172, kits.py:231 and 960 and
verify.py:435, the shifted reference of the halves goes through
reference_of (verify.py:230), P4 of m1 through reaches.tables
(verify.py:581) and p2_output, the slice's own file through reference_of
(kits.py:178 and 965). All name the design's catalog.

### 4. The planters that call the reference without a version

Every call without a version (`git grep` of the reference's functions over
src/ and scripts/):

| place | call |
| --- | --- |
| gen/probes.py:1140 (`spared_column`) | `reference.people` |
| gen/plant_demog.py:153 (`table`) | `reference.columns(.., [])` |
| gen/plant_socpt.py:95 (`counts_of`) | `reference.people`, and `probes.spared_column` |
| gen/plant_vitals.py:816 and 824 (`cells`) | `reference.columns(.., [])`, `reference_vitals.analysis_records` |
| gen/plant_vitals.py:1014 and 1015 (`table_apart`) | `reference_vitals.table(.., [])` |
| gen/plant_vitals.py:1036 (`mean_texts`) | `reference_vitals.table(.., [])` |
| gen/kits.py:441 (`fisher_walk`) and 487 (`fisher_variants`) | `reference_demog.fisher_tables`, which has no `version` to give |

What a wrong version does, today: nothing. Between versions 4 and 5 the
reference differs only in the cells of a column of 0 (reference.py:594)
and in the spelling of an unscheduled visit (reference_vitals.py:136).
The planters give no planned arms (`[]`), so they have no column of 0;
Fisher's tables are counts, not texts; generated visits are always
"UNSCHEDULED n.n". Shown by planting the same study twice (visible data,
twin, log of probes and Fisher's tables compared as one text):

  ```
  study of catalog@5, default pair 5 against 4: same 10 of 10
  study of catalog@4, default pair 4 against 5: same 10 of 10
  ```

At 5d, with version 5 as the default: the same, for studies of 4 and of 5.
A study of catalog@3 or older is another matter (`version < 4`,
reference.py:204 and 308) and needs its pair as the default, now as then.
The open item is not complete and claims an effect that is not there: F3.

## Kits of version 5, end to end

In my copy alone, with the default pair set to version 5 and the refusal
of a draft taken out of memory, I wrote the ten kits of gen-2a's seed and
the m1 kits 1, 3 and 5 of gen-2c's seed and verified each again: 0 problems in every kit (P1's hashes,
P2, P3, P4). gate2.coverage over the ten slice kits: no hole; the three
pairs with disposition_or_dosed are separated in kit 2, the other three
are pinned by pair as ADR-051 says. In m1 kit 1 the three are claimed and
separated, and no other pair is. No kit has a column of (N=0): see F3.

## Findings

### F1 (should fix): a value of the reference behind a missing text is not seen when another part of the cell has no text

Where: src/specfirst/machine/grid.py:1133-1138, before 1141.

What: in a column without subjects, a cell that shows the missing text
alone names all its parts. When the reference has a formatted text for
one part and none for another (the mean "5.0" of a group without
subjects, and no text for the SD), `without` is not empty, so the cell is
counted as not compared and the comparison goes on. The docstring of
`compare_reference` (lines 1063-1064), docs/state/std.md and the message
of 77e2aeca say that such a value is a difference. On the toy event of
test_layout_subjects:

```
mean/sd of C in the reference: '5.0' ''    -> cell:Out_AE/r3/c3: text '', reference '5.0': a difference with no class
mean/sd of C in the reference: '5.0' '1.00' -> a difference with no class
mean/sd of C in the reference: '5.0' None  -> no problem of the cell; sd, n, min and max in no_reference
```

No kit reaches it today: no layout of a kit with a reference names
`subjects`. It is a check that misses what it says it sees.

Fix: for a cell with `valued == ()`, look for a formatted text other than
the missing text among its parts before `without` sends the cell away,
and report it; one case in test_layout_subjects with one part formatted
and the other absent.

### F2 (should fix, before catalog-5d): twelve defects no unit test sees (rule R5)

Each was planted alone; the tests of the part and the older tests of the
generator and the reference that touch the place all passed (69 to 160
cases a plant). I did not run test_gen_kits, test_harness and
test_gen_fisher_redraw (over 8 minutes) on them. By reading, all three
use the default pair, version 4, where these defects change nothing.

- P4 of m1 by pair: verify.py:688 reading the row's `when` in place of
  `pair_condition`, and verify.py:581 taking `reaches.tables(4)`. A kit of
  catalog@5 on the randomized set would then fail P4. The code is right:
  my m1 kits of version 5 pass.
- gate2.one_catalog (gate2.py:510) accepting kits of two catalogs. No
  test calls it with two.
- The finder of the new probe (present.py:358) without its check of the
  exposure record, and without its check of the randomization. The test
  plants a disposition event only.
- The spelling through the table: `_record` or `table` of
  reference_vitals (lines 151 and 418) dropping the version. The tests
  call `scheduled` directly.
- The callers of `p2` giving None: kits.py:231 and 960, verify.py:435,
  gate2.py:172; and kits.fisher_variants (kits.py:474) at version 4.

Harm: none today, since the default pair is version 4 and no kit of
version 5 exists. At 5d the default moves, and most of these become the
default's own path; a wrong version then shows only for a kit of another
version than the default. test_gen_probes will ask for a defect of the
new probe when the default pair moves.

Fix: three small tests would hold most of it. `one_catalog` of two
designs raises; the finder refuses the probe's subject with an exposure
record, and without a randomization; `mutate_outputs` on a design of
catalog@5 with pop.adsl.subjects claims exactly the three pairs. For the
callers of p2, a stub of `verify.p2` that keeps the version it was given.

### F3 (should fix): the open item of docs/state/std.md on calls without a version is not complete, and says more than is so

Where: docs/state/std.md:1045-1049.

- It names `probes`, `plant_demog`, `plant_socpt` and `plant_vitals`. It
  does not name gen/kits.py:441 and 487 (`fisher_walk`,
  `fisher_variants`), nor `reference_demog.fisher_tables` (463), which
  takes no version at all.
- Two more places keep version 4's rule without a call of the reference:
  `plant_vitals._scheduled` (1197), which the finders of the vital signs
  probes use, reads UNSCHED in capitals only; `smefacts.premises`
  (smefacts.py:162) reads `REACHES_M1`, so SME-98's list would say of
  pop.adsl.subjects what catalog@4 says.
- "so they plant by the default pair's: a study of catalog@5 needs that
  pair set as the default" is right as a rule and has no effect between 4
  and 5 (question 4).
- For the item on the counts: the ten slice kits of gen-2a's seed and m1
  kits 1, 3 and 5 of gen-2c's, written under version 5, hold no column of
  0. If the other gate kits have none either, no gate reaches change c,
  and it rests on the unit tests alone (test_layout_subjects,
  test_gen_subjects_v5, test_gen_reference_v5). 5d should know that
  before it counts the gates as its check.

Fix: name these places in the item, and say that no output differs today.

### F4 (note): `gen verify` does not hold the catalog of the design to that of the manifest

Where: src/specfirst/gen/kits.py:929 and 1041; probes.py:287-294.

From 34f323ba the label in gold/design.yaml picks the reference and the
rows of REACHES. Nothing compares it with the catalog of kit.yaml. I
changed the label in a copy of slice kit 4, made the hash fit, and ran
`kits.check` without the mutation (P4 not run):

```
design "specfirst-m1 5", manifest catalog@4:  0 problems
design "specfirst-m1 3", manifest catalog@4:  0 problems
design "specfirst-m1 four":  raises ValueError out of `gen verify`
                             (283e049a: 0 problems)
```

It takes a person who edits the design and the manifest, and a wrong
version tends to fail P2 where it matters, so this is a note. Fix: in
both checks, a problem when `design.get("catalog")` is not
`study.catalog_label(catalog)`, as study.generate already asks
(study.py:206). It covers the malformed label too.

### F5 (note): the missing text of the reference beside a cell of a count of zero is a problem

Where: src/specfirst/machine/grid.py:1119-1122.

In a column without subjects, a row with a `zero` cell "{n}" shows "0" as
before, and the cell is not marked. When the reference has the missing
text "" for the percentage, the comparison reports "the reference formats
this result of the output (''), and no cell shows it" (2 problems on the
toy event), where the same reference passes for the template "{n} {pct}".
The docstring says the reference may have the missing text there. It is
the same without the key, it is loud, and no kit reaches it. Fix: say in
the docstring that the zero cell is held as before, or accept the missing
text there too.

### F6 (note, older than this part): the reference and ADVS part on a baseline record dated after the treatment start

Where: standard/houses/open-default@5/adam/advs.yaml, AVISIT and _ANLCAND
(the same in version 4); src/specfirst/gen/reference_vitals.py:346-352.

What: under bds.baseline.rule `scheduled_baseline_visit` the baseline
record may be dated after the treatment start, when
trt.date.imputation `first_day_of_month` moves a partial start date back.
By the words the record is then baseline and post-baseline.
docs/state/gen.md:738-740 knows the wording. ADVS gives it the analysis
visit Baseline only; the reference also lets it compete in its study day
window. Under `midpoint_windows` the tables differ. That is not only a
vector of mine on foreign data. Studies planted for their own vector,
under catalog@4 and on the code before this part (283e049a):

```
seed 0, midpoint_windows, twin:     19 differences ("n": the grid 67, the reference 68)
seed 2, midpoint_windows, visible:  10 differences;  twin: 10
the same seeds, protocol_windows and nominal_visit: 0
```

So a kit of m1 with these three decisions and a vital signs table would
fail P2 and not be written (by reading; I compared the tables and did not
run the kit writer on it). It is loud, and no kit is wrong. It is not this
part's: file a record in standard/BACKLOG.yaml, with the question of which
reading is right for the SME review.

## What I did not check

- The plants against the whole unit suite: only against the test files
  that touch the place, without the three named in F2.
- No gate, no `specfirst build`, no CDISC CORE, no clean clone, no run of
  the whole unit suite. I took the author's word for "11 failed, 4502
  passed" on 592c4e17 and for the 7 and 24 planted defects of the commit
  messages (I read the list of the 24 after my own plants).
- The coverage of gen-2c over ten m1 kits of version 5. I wrote only the
  m1 kits named above.
- compare_csr and the proofs of an exceptions file on a layout with
  `subjects` (machine/build.py:784): no kit has one; read only.
- The rendered STANDARD.md was compared by reading the difference, not
  rendered again. The clinical choices behind SME-131, 132 and 134 are for
  the SME review.
- The merge 283e049a, which has its own review.

## Verdict

No blocker: the part may be merged as far as this review goes, once its
gate has run. F1, F2 and F3 are to be fixed, or written in the list
"Open before part catalog-5d": F1 is a few lines and a test, F2 three or
four small tests, F3 a correction of the note. F4 and F5 are notes; F6
belongs to another part.

What the part claims holds. The four layouts, the grid and the reference
follow the amendment; kits of catalog@4 keep their bytes and verdicts;
no frozen tree changed; the rows by pair say exactly what the tables do;
the numbers of the commit messages that I ran again (point 5) are true.

## How the findings were settled (by the author, 2026-12-22)

This section is track catalog4's, not the reviewer's. The tests were
written first: on the code before the fixes the five test files give
`9 failed, 82 passed` (F1 one, F4 eight; the tests of F2 hold code that
was right and had no test; the commit message says 81, of a run before
the last test was added), after them `91 passed`. Then the twelve
defects of F2, two of F1 and one of F4 were planted one at a time in a
copy: 15 of 15 seen.

- F1, fixed: `compare_reference` takes the values the reference shows
  before it looks for parts without a text, so a cell of the missing text
  alone differs from any value there
  (test_a_planted_value_beside_a_part_the_reference_has_no_text_for_is_a_difference).
- F2, fixed: tests in test_gen_reaches_by_pair.py (kits of two catalogs,
  the finder of the third probe, P4 of m1 by pair),
  test_gen_reference_v5.py (the three spellings through the table of vital
  signs), test_gen_subjects_v5.py (the bounds of Fisher's test) and the
  new test_gen_versions_given.py (the callers of `verify.p2`). That last
  one reads the source: it says that a caller names the design's version,
  not that a wrong result would be seen.
- F3, fixed: the item "Open before part catalog-5d" of docs/state/std.md
  names every call without a version, and test_gen_versions_given.py holds
  the list; the item on the counts says that change c may rest on unit
  tests alone.
- F4, fixed: `gen verify` holds the catalog the design names to the
  manifest's, before it reads anything by it.
- F5, the words: the docstring of `compare_reference` says that a cell of
  a count of zero with a template of its own is held as before.
- F6, not of this part and not fixed: handed to the base session as a
  proposed record of standard/BACKLOG.yaml and a question for the SME
  review.

### Addendum: does acb09171 close F1 to F5?

- Commit: acb09171 (parent 3a24a320), track catalog4
- Reviewer: the reviewer of the text above; not the author of the fixes
- Date: 2026-12-22
- Scope: that commit against F1 to F5, and the words about them. Line
  numbers are of acb09171.

All five are closed. Three small things about the words and one test are
under "New", none of them a condition.

#### What I ran

Copies of my own under /tmp (`git archive` of acb09171 and of 3a24a320),
`specfirst.__file__` asserted to lie in the copy, processors 16 to 31.

1. My review in the commit. `diff` of the notes folder's file against
   docs/reports/catalog-5a.review.md: lines 1 to 390 are the same; the only
   difference is the section added after them.

2. The five test files, on the parent's code and on the commit's:

   ```
   3a24a320 with the new tests:  9 failed, 82 passed
   acb09171:                     91 passed
   ```

   The nine are F1 one and F4 eight, as said. It is 82, not 81 (New 3).

3. F1: `compare_reference` of both commits, on the toy event, 8 layouts
   with the key and without, 250 random references each (texts taken away,
   emptied, changed; some results with a class), against an oracle of my
   own for the cells of the missing text alone:

   ```
   without the key:  2000 references, 2000 with the same result before and after
   with the key:     2000 references, 1772 the same; the other 228 hold a cell of
                     the missing text with a value beside a part without a text
   cells of the missing text:  value and no text for another part  280, all differ
                               value, every part has a text       1003, all differ
                               no value                           1717, none differs
   disagreements with the oracle, a cell counted twice or not at all: 0
   ```

   In those 228 nothing else moved: no problem went away, `equal` and
   `no_reference` are the same, `uncompared` falls by those cells alone.

4. My plants, one at a time, against the five files (and test_grid.py for
   N04):

   ```
   the twelve of F2 (R05 R06 G03 G04 G06 G08 to G13 G15)      12 of 12 caught
   older ones on the same lines (P04 P06 P09 P10 R01 R02 G01 G02)  8 of 8 caught
   F1: the old order; the parts not filtered; the value passed;
       the branch taken in any column                          4 of 4 caught
   F4: no check; the check for the slice alone                 2 of 2 caught
   ```

   R05 and R06 are also seen by the table's own test
   (test_the_table_of_vital_signs_reads_the_three_spellings), without the
   reading of the source: 2 failed, 6 passed each.
   Missed: G14 (changes no output, as before) and those under "Not seen".

5. F3: every use of a function of the reference or of `verify` that takes a
   version, over all of src/specfirst, by a script of my own that resolves
   the imports: the calls without a version are the ten lines the list
   names, and `fisher_tables`' own. Outside specfirst.gen only score/kit.py
   imports one of these modules (`verify`), and it calls no `p2`.
   Fisher's tables with planned arms and one arm without subjects, under
   either default: 8 of 8 studies the same.

6. F4 on kits written by this commit, `specfirst gen verify --no-mutation`
   as a command, the hashes made to fit:

   ```
   slice kit 4 and m1 kit 1, as written:   exit 0, kit: ok
   design "specfirst-m1 5", "3" or "four": exit 1, gold/design.yaml: 'catalog' is
       'specfirst-m1 5', the manifest's is 'specfirst-m1 4'   (both scopes, all three)
   ```

7. ruff on the seven Python files: passed; ASCII: no hit.
   The older tests that call the changed functions (test_gen_kits,
   test_gen_m1_phrasing, test_grid): 126 passed.

#### Finding by finding

- F1: closed. A value behind the missing text is seen whatever the other
  parts have. No case is left there, and no cell that was right is now a
  problem. What stays unseen is a value beside a part without a text in a
  cell that shows parts, in any column: the documented "not compared", as
  before the key. Without `subjects`, `valued` is never set, so the path is
  the old one.
- F2: closed, all twelve. Reading the source is enough for the four calls
  of `verify.p2`: from F4 on, `kits.check` lets only the default pair's
  catalog through, and the kit writer and the gates sample the design for
  that same catalog, so None and the design's number give one result and
  no run could tell them apart. Only a fixed number could be wrong, and the
  test names it.
- F3: closed. The list is complete, and it is true that none of the calls
  changes an output between catalog@4 and catalog@5. One reason in it is
  not that of two of the calls (New 2).
- F4: closed. I found no kit and no planted defect that the check would now
  answer first. Every writer samples the design with
  `study.catalog_label` of the catalog it puts in the manifest
  (kits.py:314 and 743); the repository keeps no kit with a design; the
  plants of gen-2a, gen-2c and read-2b that reach `kits.check` change the
  matrix, the records, the manifest or the person's inputs; the one plant
  on gold/design.yaml (harness/gate.py) adds a comment and goes to
  `runs.held`, not to `kits.check`. A design with no `catalog` at all still
  ends in a DesignError out of `gen verify`, as on 3a24a320; the case
  `None` of the new test stubs the loader, so it does not show that.
- F5: closed by the words. The docstring says what the code does, for a
  value and for the missing text.

F6 is not of this commit; I did not look at how it was handed on.

#### New

1. (note, rule R5) test_gen_versions_given.py sees less than its docstring
   says ("a new one fails this test"). Planted, and all 91 tests pass:
   - `from specfirst.gen import reference` in score/kit.py with a call of
     `reference.people`: test_no_other_package_calls_the_reference looks
     for the text "gen.reference", which that import, the usual one in
     this package, does not hold;
   - a call of `verify.p2` without a version in score/kit.py;
   - in gen, a call through another alias (`reference as hand`) or of a
     name imported from the module (`from specfirst.gen.reference import
     people`).
   A call in the usual form in gen is seen. No such call exists today.
   Fix: resolve the names from the imports of each module, over all of
   src/specfirst; or say in the docstring which forms it reads.
2. (note) docs/state/std.md gives one reason for all the calls: "the
   planters give no planned arms, so no column of 0". `kits.fisher_walk`
   and `fisher_variants` do give the planned arms (kits.py:437 and 482), and
   a column of 0 stands in their tables. They do not change because
   Fisher's tables are counts, as the comment in the test says. Fix: that
   clause.
3. (note) "9 failed, 81 passed" in the commit message and in the section
   above: it is 9 failed, 82 passed. The commit is made; the report can be
   corrected.

Not seen by any of the five files, and harmless: the counts of the new
branch (`uncompared` raised for a compared cell, `no_reference` not
extended there); a version taken from the default pair, or from a changed
design, under an accepted name in `kits.check`. The line of
`DisplayComparison.lines` (grid.py:973-975) still says of all results without a
text "their cells are not compared"; in the new case the cell is.

#### What I did not check

- No gate, no build, no CORE, no whole unit suite, no P4 of the two kits.
- The author's "15 of 15 seen": I ran my own plants, not theirs.
- compare_reference on the grids of the pilot: no layout there names
  `subjects`; the toy event and the reading stand for it.
- The other commits since 9ff4bf51, F6, and the rest of the part again.

Signed.

### The three notes of the addendum (by the author, 2026-12-22)

1. test_gen_versions_given.py resolves the names from the imports of each
   module, at any depth and under any alias, over all of src/specfirst; a
   function handed on without a call is seen too. Eight forms of an import
   are planted, the three of the note among them. It found one module more
   that calls the reference, `present`, which gives the version. A function
   reached by getattr or through a table of another module is not seen, and
   the docstring says so.
2. The clause in docs/state/std.md gives the two calls of Fisher's test
   their own reason.
3. The count above is corrected: 82.

### Second addendum: the commits after acb09171, up to 8010ca27

- Commits: the first parent line acb09171..8010ca27: 3dbb55b6, 72b772d7,
  46163ffb, c0208a4a (its hand-made resolution), e1c88d6a, f2d9c760,
  8010ca27. The merges d2185b1e and 61adb437 have no hand edit
  (`git show --remerge-diff` of both is empty).
- Reviewer: a fresh context; not the author of any of it, and not the
  reviewer of the text above
- Date: 2026-12-22
- Scope: the gate catalog-5a (gates.py, gen/emptyarms.py and their tests)
  above all; the three notes of the first addendum; the tests that read the
  version from kit.yaml; the resolution of c0208a4a; the words. Not what the
  first review covered, and not what other sessions merged in. Line numbers
  are of 8010ca27.

No blocker. Two findings to fix before the freeze or in its commit (S1, S2),
six notes (T1 to T6). None changes a rule of version 5 or needs a change of
code before the freeze, so the gates that run on 8010ca27 are not wasted.

#### Version 5 is unchanged

`git ls-tree` at acb09171 and at 8010ca27, the same on both, and no commit
between them (merged ones included) touches the paths:

```
standard/catalog@5               99d25b26d98a0c41d02b79d47abfbabf1f1ff3fa
standard/houses/open-default@5   088168863c5cc122e43f30fee296d877414284c2
standard/versions.yaml (blob)    8553b5ee6e81fa9f324b21685858c17378e72a8c
```

catalog@4, open-default@4 and standard/schemas are the same on both too.
These are the trees of the draft. The frozen trees will be others: S1.

#### What I ran

In a copy of 8010ca27 without history, `specfirst.__file__` asserted to lie
in it, on processors 16 to 31 under nice, one run at a time. No gate, no
build, no CORE, no model call.

1. `pytest tests/unit/test_gates.py tests/unit/test_gen_versions_given.py
   tests/unit/test_gen_emptyarms.py`: `84 passed in 193.57s`.
   `ruff check` over ten of the changed files: `All checks passed!`.

2. `emptyarms.check(root, print)` in full, with what it does not print
   written beside it: the lines of docs/reports/catalog-5a.md again, each
   the same, `0 problems`, 335 s. The three vectors that did not build:

   ```
   two:  MethodError test.fisher.exact: more than 10000000 tables to sum
   one:  GoldError the sort descending_in_column names the column 'High Dose',
         which the grid has 0 times; the hand calculation: the column
         'High Dose' is 0 columns of the table
   ```

   Both reasons are what the check calls them. Beside them: 24 cells at an
   exact half, of which the check says nothing (S2).
   With version 4 as the default pair while the tables are built and
   compared (only the study made under version 5), two ways, three vectors
   each: `0 problems`. There the check does not lean on the default pair.

3. The cell of KNOWN, from the data: the exact mean is
   26.773499645549998265792961, the engine's double is 26.77349964555 (the
   row An_DM_BMIBL_Summ/Mth_ContSummQ_mean of the arm TNB50: 74 subjects, 73
   of them with a value).
   With the key `subjects` taken from the layout and the reference of
   version 4, the same cell and no other differs. It is listed rightly.

4. Defects planted in what the check reads, one at a time, each against two
   ways of emptying an arm and two vectors:

   ```
   `subjects: N` taken from each of the four layouts        4 of 4 found
   the machine takes the first empty column only            found, 7 problems
   the rule in every column, not the empty ones alone       found, 2 problems
   the reference keyed on the denominator, not on N         not found here
   ```

   The last is found by a unit test, tests/unit/test_gen_reference_v5.py
   (with test_gen_subjects_v5.py: `1 failed, 23 passed`).

5. Defects planted in the gate's list, against tests/unit/test_gates.py
   whole or its tests of these gates:

   ```
   the migration from version 3; a check on the default pair;
   catalog-5a made as catalog-4b                            3 of 3 found
   _empty_arms returns True; it runs one vector a way;
   "review list" runs the pins; "frozen" runs the backlog   0 of 4 found: T1
   ```

6. Defects planted in the check itself, against test_gen_emptyarms.py:

   ```
   unplanted                                                16 passed
   any failed build excused; the control run with the key   2 of 2 found
   a table that was not built is not said; NOT FOUND of
   the control is no problem; a table without a hand
   calculation is no problem; a table may be left out of
   the vector                                               0 of 4 found: T1
   DRAWN at 8                                               not found: T3
   ```

7. The three notes: the forms of New 1 planted in the package's own files
   (score/kit.py: an alias, the usual import, `verify.p2` without a version,
   a call in a class; gen/kits.py: an alias, an imported name; a listed
   call that is gone): 7 of 7 found by test_gen_versions_given.py.
   Three other forms are not found: T4.

8. The tests of f2d9c760 (`-k record` over its six files of tests/unit):
   `69 passed`. With catalog@3 and open-default@3 in the pilot's kit.yaml:
   `6 failed, 63 passed`, one in each file. With catalog@5 and
   open-default@5: `69 passed`.

9. test_layout_subjects_lead.py: `4 passed`. An extra column taken for one
   without subjects: 1 failed. The rule left out on the lead row: 2 failed.

10. The slice kits of the gate import-1 (seeds import-1/train/a, b and c),
    in memory, visible data and twin, under both pairs: no column of (N=0),
    VISITDY in every VS, every unscheduled visit UNSCHEDULED and without a
    planned day (T5).

#### Findings

##### S1 (should fix, in the freeze commit): what the freeze makes permanent

The two folders carry marks of a draft, so the freeze must change them, as
4237f9ad did for version 4, and after it nothing in them can be corrected.
Three marks are easy to miss, and no test asks for them:

- standard/houses/open-default@5/house.yaml:117 (and STANDARD.md:488,
  rendered from it): the change log gives version 5 the date 2026-12-21,
  the day of the draft. Versions 2 to 4 have the day of their freeze there;
  the draft of version 4 said `date: draft`, which nobody could overlook.
- standard/catalog@5/README.md:30: version 4 lists its gate after this line
  (`specfirst gate catalog-4c`), version 5 lists none. The gate catalog-5a
  did not exist when the draft was written.
- standard/catalog@5/catalog.yaml:5-6: "What changed from catalog@4 is in
  migration.yaml, each line with its record". That file has no line; the
  README says it rightly ("and its comment").

The others say "draft": catalog.yaml:3, the README at 4 and 33, the house's
README at 5, STANDARD.md:8.

Fix: these in the freeze commit; a test_version_5_says_it_is_frozen beside
test_versions.py:112, with the date of the change log and the gate's line.

##### S2 (should fix, the words before the freeze): 24 cells not said

Where: src/specfirst/gen/emptyarms.py:277; docs/reports/catalog-5a.md:48-51;
docs/state/std.md:1055-1058; the message of 46163ffb.

`verify.p2_output` accepts a cell whose value lies on an exact half and
was printed as the other neighbour, and names it in `halves` when the caller
gives a list. The check gives none, so such cells vanish. Over the 148
tables there are 24 of them in 13 tables, 20 of vital signs and 4 of
demographics, for example:

```
row 'Mean (SD)', column 'Observed':
    the grid '126.1 (12.456)', the reference '126.2 (12.456)'
row 'Median', column 'Total': the grid ' 0.0', the reference ' 0.1'
```

ADR-048 (P2 at an exact half) accepts them, and says that each is named with
its proof and counted; gen/kits.py does so for a written kit. Here the log
says "0 differ", the state file "one cell of one table different", the
commit "none different but one listed cell". The verdict of the check is
right: such a cell shows a value (a mean, a median, a quartile), which a
column without subjects never has, so none touches the rule of version 5.

Fix: say it in the report and the state file now. In the code, hand over a
list and print its count in the line of each way. That line can wait for
part catalog-5d: it changes no verdict, and the gates that run now stand.

##### T1 (note, rule R5): nothing holds that the gate runs its new check

Where: src/specfirst/gates.py:514; tests/unit/test_gates.py:652;
src/specfirst/gen/emptyarms.py:185, 233, 271, 291.

test_a_gate_of_a_version_runs_its_checks_on_the_pair_it_shows says that what
a check shows and what it runs are two texts, and then leaves out "columns
without subjects", "review list", "frozen" and "backlog". The four plants of
point 5 pass all 44 tests of the file. As it stands the code is right.
Fix: put the four in that test, "columns without subjects" with no `kinds`
and no `drawn`. Until then the gate's log is the proof: it must hold the
four lines of docs/reports/catalog-5a.md:48-51.

The same holds for four branches of the check itself (point 6). The one that
matters is line 233: with it gone the log says NOT FOUND and the check
passes. Fix: a test that takes the key from every layout beforehand and asks
for the problem of the control by its words.

##### T2 (note): the second reason for a refusal excuses any failure

Where: src/specfirst/gen/emptyarms.py:201-206.

A vector whose build fails is "refused by the hand calculation too" when the
reference refuses any of the four tables, whatever made the build fail.
Planted: every build fails with a RuntimeError that no decision causes. Of
the 40 vectors 39 are problems; vector 5 of "the control alone is left" is
counted as refused, because the reference cannot sort its table.
Today the one such vector fails for the reference's own reason (point 2).
Fix: ask for the error of the build too, as `verify.refused_by` reads it for
P4, or print the error in the line of the way.

##### T3 (note): a known difference that is not looked for is not missed

Where: src/specfirst/gen/emptyarms.py:19 and 282.

The docstring says that an entry of KNOWN is a problem once it is gone. It
is looked for only when its vector is drawn, builds and has the table. With
DRAWN at 8 the entry of vector 10 is never looked for, and all 16 tests of
test_gen_emptyarms.py pass. The same when Fisher's bound stops vector 10. At
8010ca27 the entry is met (point 2). Fix: after the ways, every entry of a
way that ran and that was not met is a problem.

##### T4 (note): None or a number as the version: seen for `verify.p2` alone

Where: tests/unit/test_gen_versions_given.py:158 and 173.

`reference.people(tables, values, None)` and `reference.people(tables,
values, 4)`, planted in gen/kits.py, pass all 16 tests. The first takes the
default pair's version as a call without one does. The docstring's list of
plants ("one with None, and one with a number") holds for `verify.p2` only.
A call through the import of another module (`verify.reference.people`) is
not seen either; the docstring's "reached in another way" covers it, though
its examples do not name it. I found no such call today, by the modules' own
names. Fix: count a literal None or number as a call without a version, or
say so.

##### T5 (note, rule R8): the counts over the gate seeds

Where: docs/reports/catalog-5a.md:19-37; docs/state/std.md:1068-1075;
src/specfirst/gen/emptyarms.py:6.

- "So no kit of a gate reaches change c or d" stands in a report written
  after the merge of import-1, whose gate builds three slice kits from seeds
  of its own. They are not among the 51 studies. I counted them (point 10):
  the sentence is true, its count is short of three.
- The table shows results without a command. The script is a scratch file of
  the author's, not of the repository, and its (N=0) are those of the hand
  calculation, not of the machine's tables: nothing is built. Fix: say
  both, and add the three kits.

##### T6 (note): what the gate's own check does not reach

Not a defect; for whoever counts on it. "columns without subjects" checks
change c alone, and not that the rule is keyed on N rather than on a
denominator (point 4). That, change a, the rows by pair of change b and the
three spellings of change d have no check of their own: the unit tests hold
them, which the gate runs. That no kit takes 'plain' (ADR-051, the table)
was counted once and is no check. The coverage by pair on kits of version 5
comes with catalog-5d.

#### The three notes of the first addendum

Settled, all three. New 1: point 7. New 2: the clause of docs/state/std.md
gives the two calls of Fisher's test their own reason. New 3: the count
reads 82, and the section says what the commit message says.

#### f2d9c760

The tests test what they tested. They hold the records to the pair the kit
names, and fail when that pair is wrong for them (point 8). The one thing
taken out, that the kit names version 4, is held by test_pilot_v4.py:143 and
test_kit.py:191. In tests/byresult the pair is only the label of the report
(byresult.py:1123, 1358); I read those three cases and did not run them.

#### The merge c0208a4a

Nothing is lost. In the six files edited by hand I looked in the result for
every line that a side added since the merge base 76f1ae63. Absent are only
the counts, and the names and comments that hold them, which the merge had
to add up, and they are added up rightly. The seventh file,
test_layout_subjects_lead.py, is new (point 9).

```
BACKLOG.yaml     216 records and 219: 223, none twice; i34.per-comparison
                 is gone because ADR-051 renames it i23.per-comparison
the pilot        141 records, 72 with a point: 27, 1, 8, 10, 6, 8, 5, 7
sme-review.md    140 headings, none twice; 78+5+7+42+6+1+1 = 140
ADR-003.md       both amendments whole, real-5's first
CHANGELOG.md     ADR-051, ADR-052, ADR-053
```

#### The words

True as far as I could check: the 215 records and 130 headings of 3dbb55b6;
the figures of SME-135 and of `i17.baseline-in-window` against F6; the 51
gates of the report's table, each gate of `gates.GATES` once; that a layout
refuses an analysis in two blocks since 70dc552c, and what 8010ca27 says of
the two plants, against docs/reports/real-5.md and the test. The refactoring
of `_catalog4` keeps the names, the order and the commands of the gates
catalog-4a to catalog-4c. Not exact: S2 and T5.

#### What I did not check

- No gate, build, CORE, clean clone, R engine or whole unit suite. The gates
  that run on 8010ca27 are not part of this verdict.
- tests/byresult, tests/importing and tests/defects: read, not run.
- The counts over the 51 studies, the 426 and 139 changed units and the
  column "Through" of the gate list: the author's scripts and their output
  were read, not run again. The output files of the 51 studies, added up
  again, give the 215, 102 and 68 of the report.
- The tests that need git history cannot run in the copy.
- The clinical choices (SME-131, 132, 134, 135) are for an SME.

#### Verdict

As far as this review goes, version 5 (catalog@5, open-default@5) may be
frozen. No finding is in its rules, and the gate catalog-5a sees the defects
it was made for: each layout without the key, a machine or a reference that
does not follow the rule, data without an empty arm. The conditions: the
gates that run on 8010ca27 pass, and the log of catalog-5a names the two
trees above as drafts and shows the four ways of "columns without subjects"
(T1); the words of S2 are put right before the owner is asked; the freeze
commit makes the corrections of S1, `git diff 8010ca27` over the two folders
shows marks of the freeze and nothing else, and the gate catalog-5a passes on
that commit too, because it pins two new trees. T1 to T6 may wait for part
catalog-5d.

Signed.

### How the second addendum was settled (by the author, 2026-12-22)

- S1: done in the freeze commit `58dd6488` (the marks, the test
  `test_version_5_says_it_is_frozen`); the gate runs again on it.
- S2: the words are put right in docs/reports/catalog-5a.md and
  docs/state/std.md. The author counted again, over all 148 tables: 24 cells
  in 13 tables, 20 of vital signs and 4 of demographics. The message of
  46163ffb stays as it was pushed. The line in the check's output comes with
  part catalog-5d.
- T1 to T4: open, for part catalog-5d (docs/state/std.md, "Open before part
  catalog-5d"). No code changes before the freeze, so that the gates stand
  on 8010ca27.
- T5: the report says how the counts were made and names the three kits of
  the gate import-1.
- T6: no change of code; the report's section "Not covered" says it.

### Third addendum: the freeze commit 58dd6488

- Commit: 58dd6488 (parent 5820835f), local, on no remote branch
- Reviewer: the reviewer of the second addendum; not the author
- Date: 2026-12-22
- Scope: the two folders against 8010ca27, the pinned trees, the test of the
  marks, and the new texts of 5820835f and 58dd6488. Line numbers are of
  58dd6488.

No finding changes a file of the two folders, so their trees stand and the
gate queued on 58dd6488 can run. Four notes (U1 to U4), all outside them.

#### What I ran

In the copy, brought to 58dd6488 file by file; no gate and no build.

1. `git diff 8010ca27 58dd6488` over the two folders: six files, 19 lines
   added and 14 taken away, all of them marks: both READMEs, the comments of
   catalog.yaml and migration.yaml, the date in house.yaml:117, STANDARD.md:8
   and :488. I also read version 5 against version 4 once more: besides
   labels and comments it differs by the changes a to d and nothing else.

2. The trees: `git ls-tree 58dd6488`, versions.yaml, `versions.PINNED` and
   `versions.tree_hash` of the folders give the same:

   ```
   standard/catalog@5               7e972e8aa1d2cfea7fe834d25006084d126fd873
   standard/houses/open-default@5   e3998353f89d80aecf5c28f5550bb126e568318a
   ```

   STANDARD.md is byte for byte what `house.standards_document` renders.
   `frozen_check`: 0 problems, versions 1 to 4 and accepted@1 with their old
   trees. `migration_check` from catalog@4: 0 changed in meaning, 0 lines, 0
   problems. `backlog_check`: passed. `provenance.check`: no problem.

3. `pytest tests/unit/test_versions.py tests/unit/test_catalog5.py
   tests/unit/test_reviewlist.py`: `47 passed in 270.20s`.

4. Twelve marks undone, one at a time, against
   test_version_5_says_it_is_frozen alone:

   ```
   STANDARD.md: the status; the date of the change log
   README of the catalog: the date; the gate; the last paragraph
   catalog.yaml: the date; "each line with its record"
   README of the house: the date
   versions.yaml: another date for the house            9 of 9 seen
   house.yaml: the date alone                           not seen here
   migration.yaml: "are accepted"                       not seen here
   versions.yaml: catalog@5 a draft                     not seen here
   ```

#### The four questions

1. The folders. Every changed sentence is true, and none depends on a tag:
   the README of catalog@5 calls a tag "an act of the owner, apart from the
   freeze", which holds with a tag and without one. "Were accepted" in
   migration.yaml is right: it says what happened to the two records and
   stays true now that they are done. No file of the two folders holds the
   word "draft". Some comments still say "pending SME review" (SME-134 in
   the two specs of ADVS, for one); version 4 was frozen with such words too,
   and an answer that changes something makes a new version.
2. The trees and STANDARD.md: point 2.
3. The test holds the marks of S1. The date in house.yaml it holds through
   STANDARD.md alone; when the two differ, the check "house standard" of the
   gate fails (I ran it on that plant: "STANDARD.md differs from its
   rendering"). The status of catalog@5 is held by
   test_the_frozen_folders_have_their_trees. The words of migration.yaml are
   held by no test before the freeze, and by the tree from now on. Nothing
   to add.
4. The texts. ADR-051, the report, the state file and the message of the
   commit say that the gates have not ended, that the approval is to come and
   that the commit is not pushed before it. Three places outside them state
   the approval as given: standard/versions.yaml:41 and :72, and
   src/specfirst/compile/gate.py:200. They are true from the approval on, and
   ADR-051:364-367 says so; so the commit must not leave this machine before
   it. The words of S2 and T5 in the report are right: 24 cells in 13 tables,
   20 in ten of vital signs and 4 in three of demographics, and the three
   kits of the gate import-1.

#### Findings

- U1 (note; matters only if the day slips). docs/state/std.md:1133-1134
  lists where the date changes. Missing are docs/decisions/ADR-051.md:350
  and, with the trees, 371-372; docs/reports/catalog-5a.md:157 and, with the
  trees, 161-162; CHANGELOG.md:271; src/specfirst/compile/gate.py:200; the
  message of the commit. No check compares them, so an old tree would stay
  in the ADR unseen. Fix: name them in that list, or search for the date and
  for both trees when it slips.
- U2 (note). CHANGELOG.md:33 still says "in four frozen versions", and line
  271 of the same file now lists a fifth. The state file leaves README.md:189
  and CLAUDE.md to the base session and does not name this line. Fix: with
  those two.
- U3 (note). ADR-051:354-362 gives the conditions of the freeze and the
  review as signed. The second addendum is signed under one more: that the
  log of catalog-5a is read, because no test holds that the gate runs its new
  check (T1). Fix: whoever approves reads the log of 58dd6488 for the two
  frozen trees above and for the four ways of "columns without subjects",
  ten vectors each.
- U4 (note). Two texts are behind: tests/unit/test_reviewlist.py:24 calls
  the newest pair "the draft pair of version 5"; the section "How the second
  addendum was settled" says "S1: open". With this addendum the review has
  three, where docs/reports/catalog-5a.md:8 and ADR-051:360 say two.

Put these right in a commit after 58dd6488 and not by amending it: the gate
is queued on this commit, and none of them touches the two folders.

#### What I did not check

- No gate, build, CORE or whole unit suite. Neither the 51 gates on 8010ca27
  nor catalog-5a on 58dd6488 is part of this verdict.
- The owner's delegation itself. I read what ADR-051 says of it ("Who
  decides": the freeze is the owner's, through the base session).
- test_the_pinned_trees_are_those_of_the_tag compares constants; no tag of
  version 5 exists to compare with.

#### Verdict

The freeze commit meets the conditions of the second addendum that a commit
can meet: the corrections of S1 are made, the words of S2 are right, and the
two folders differ from 8010ca27 by marks of the freeze and nothing else. I
found nothing in them to correct. As far as this review goes, 58dd6488 may
become the freeze of version 5 when the gates on 8010ca27 and the gate
catalog-5a on 58dd6488 have passed, its log has been read (U3), and the base
session has approved it for the owner on the day the marks name, 2026-12-23.
On another day the date and both trees change, and this reading has to be
made again for the new commit.

Signed.

### How the third addendum was settled (by the author, 2026-12-22)

- U1: docs/state/std.md names every place that holds the date or a tree.
- U2: with README.md and CLAUDE.md, left to the base session
  (docs/state/std.md names the line).
- U3: the log of catalog-5a on `58dd6488` is read before the base session is
  asked for the freeze (docs/state/std.md); the sentence for ADR-051 waits
  for the base session's approval.
- U4: the comment of tests/unit/test_reviewlist.py, the line on S1 above and
  the report are put right; ADR-051 with the sentence of U3.
