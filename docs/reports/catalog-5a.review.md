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
