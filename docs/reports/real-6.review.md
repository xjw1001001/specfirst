# real-6: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-08. Subject: commit `d1d565d` on
`track/pvkit`, the work of real-6 as `git diff origin/main...d1d565d`
(merge base `84981e7`): 22 files, 3153 insertions, 22 deletions. File and
line numbers are those of `d1d565d`.

Two notes on the subject. First, origin/main moved to `fd9886f` (site-1
merged) after this branch merged main at `46daab1`, so the two-dot diff
`origin/main..d1d565d` of the brief also shows site-1's files reversed
(the `progress` command removed from cli.py, and so on); the three-dot
diff above is the work, and it is what I reviewed. Second, `track/pvkit`
is at `9a44668`, one commit after the subject (docs only: the SME numbers
76 to 78, the target and reason of `pv.bds-visits-by-name`, ADR-042
decision 5). I read its diff; it is not reviewed here, and no finding
below depends on it (N7 is the point it answers).

## Scope and method

Read in full: CLAUDE.md; PLAN.md 2.1 to 2.4 and 6.1, and the rows the
diff adds to appendix A; docs/decisions/ADR-042.md at `d1d565d`;
src/specfirst/reproduce.py, rda.py, r/rda_export.R; the diffs of kit.py
(and `tracked_data_problems` whole), cli.py, compile/backlog.py and
gates.py (the real-6 part); kits/pharmaverse-generic (kit.yaml, README.md,
gold/decisions/generic.jsonl, gold/exceptions.yaml);
tests/unit/test_reproduce.py, tests/reproduce/test_reproduce_pharmaverse.py,
the diffs of tests/unit/test_kit.py and test_sources.py; the `pv.*`
records of standard/BACKLOG.yaml; the diffs of third_party/sources.yaml,
SOURCES.md, docs/lessons.md and docs/state/real.md; the draft
docs/reports/real-6.md (untracked; its `<<...>>` sections not judged).
Read in part: ADR-043 decisions 5 and 6; ADR-041 decision 3 by search, as
it stands on `origin/track/exam` (not on main); PLAN.md 8 (the kit
format); the catalog@3 entries ae.start.imputation,
bds.unscheduled.use, bds.eot.record, bds.window.table,
bds.window.tiebreak, ae.teae.no_start; machine/compare.py `kind`;
kits/cdiscpilot01/gold/exceptions.yaml (the form of its entries); the form
of docs/reports/phmpt-assess.review.md.

From the fetch cache (read only, under WSL): admiral 1.5.0's
inst/templates/ad_adsl.R, ad_adae.R, ad_advs.R and R/derive_var_trtemfl.R
in full with line numbers; pharmaverseadam's R/*.R `@source` lines and
NEWS.md.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, tests/reproduce, the clean-clone script. My scripts lived in a
scratch folder outside the worktree and read the saved Parquet tables of
/root/pvkit/dev with the project's environment
(`PYTHONPATH=.../specfirst-pvkit/src`, venv-specfirst-pvkit-399153790).

Commands and what they gave (Windows git for git; WSL for the rest):

```text
$ git log d1d565d..origin/main --oneline | head -1
fd9886f Merge track/site: site-1, a progress page built from git only ...
$ git merge-base origin/main d1d565d
84981e73a9352459c133b3d5df30d5b4aff2956a
$ git diff --stat origin/main...d1d565d
22 files changed, 3153 insertions(+), 22 deletions(-)
$ each of the 22 blobs at d1d565d: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 22)
$ pytest -q -p no:cacheprovider tests/unit/test_reproduce.py   (WSL, the venv)
33 passed in 5.38s

$ python: compare() and explain(load_exceptions(...)) on in_*/built_*.parquet
ADSL ref 306 built 306 matched 306 only_ref 0 only_built 0; equal 22
  differ {AGEGR1: 306, EOSDT: 52}; not_built 32; not_ref 6
ADAE ref 1191 built 1191 matched 1191; equal 16
  differ {ASTDT: 11, ASTDTF: 11, ASTDY: 11, TRTEMFL: 11}; not_built 85; not_ref 6
ADVS ref 65032 built 32092 matched 31722 only_ref 33310 only_built 370; equal 9
  differ {ASEQ: 31722, ADT/ADY/VSSEQ/VISIT/VISITNUM: 1931 each, AVISIT: 21575,
          AVISITN: 21577, PARAM: 8771, AVAL: 1726, CHG: 6046, ANL01FL: 8821}
entries 239: template_rule 161, catalog_gap 60, not_in_reference 14, form 4
every proof holds; unexplained []; ok True

$ python: record_problems on the assembled kit (build/kits/pharmaverse-generic)
records 30 (stated/scored 21, not_applicable 6, default 3); problems []
backlog_problems(entries) []; compile.backlog.problems(root) []

$ python: facts behind the exceptions (saved tables)
ref rows: collected 29643, LOV of collected parameters 2079, AVERAGE 20060
  (13225 + 6835 of MAP/BMI/BSA), MAP/BMI/BSA without DTYPE 12305, their LOV 945
ours: collected 29643, LOV 2449 (2079 matched, 370 only ours)
each of our 2449 LOV rows repeats the last ANL01FL record with AVISITN > 5: 2449/2449
each of our LOV rows repeats AVAL, ADT, VISITNUM of its VSSEQ record: 2449/2449
ours CHG = AVAL - BASE on all LOV rows and on 4320 AMBUL/RETRIEVAL/UNSCHED rows
ours ASEQ is 1..n in each of 254 subjects; 0 of 31722 ASEQ cells equal
AVISITN map over all 21862 matched rows with a reference AVISITN: 0 broken
  (equal cells not in the map: 0 -> 0 on 2783, 8 -> 8 on 2077)
AVISIT map over the same 21862 rows: 0 broken
year-only AE starts: 11, years 1977 to 2007, each before the TRTSDT year;
  ref ASTDT 1 January, ASTDTF M, TRTEMFL missing; ours ASTDT missing, TRTEMFL Y
EOSDT: the 52 differing cells are the 52 screen failures; ref missing,
  ours = their DS disposition date
admiral_adsl vs pharmaverseadam ADSL: SAFFL differs on 52 (missing vs N,
  the screen failures, who have no AE or VS row); no other common column differs
our end-of-treatment rows that differ (1931 matched) or are ours only (370),
  by the record they repeat: after week 12 1484 + 33, off treatment 247 + 133,
  RETRIEVAL 200 + 160, AMBUL ECG REMOVAL 0 + 44

$ the gold's and exceptions' line citations against the templates (by eye):
all right; record_problems holds every quote to its lines
$ pharmaverseadam R/<dataset>.R at the 28 lines BACKLOG.yaml cites
each is the "@source Generated from <package> (template ...)" line
$ git cat-file -t f36cb47... in the pharmaversesdtm cache
fatal: bad object (shallow clone at v1.6.0; ADR-042:101-105 not checked)
```

The planted cases of the findings below were run the same way: a copy of
one table or of the entries changed in memory, then `compare` and
`explain`; nothing was written outside my scratch folder.

The saved tables are a build of the `d1d565d` vector as far as I can tell
(`after` 5: every one of our end-of-treatment rows repeats the last
flagged record with VISITNUM above 5). build/reproduce/pharmaverse-generic/
report.txt in the worktree is older (18:39, 32199 rows built, 477 ours
only, 231 unexplained): a run with `after` 4 before the exceptions were
written. The gate's own run is still owed.

What holds, checked against the code and the data: the counts of ADR-042
decision 12 and of the draft report (306, 1191, 31722, 65032; 22, 16 and
9 equal; 239 entries by class; 23 backlog records, 16 of them named by an
entry); every line citation of the gold records, the exceptions' `sources`
and the 16 Generic backlog reasons; the class of each `not_built`,
`not_reference` and `form` entry; the keys (65032 reference rows, 65032
keys); the pins in kit.yaml, sources.yaml, SOURCES.md and PLAN.md
appendix A (15 files pinned: 6 SDTM, 3 ADaM, admiral_adsl, 3 templates, 2
functions); no data in git; no frozen version touched; PLAN.md changed in
6.1 and appendix A only; ASCII and LF throughout. The exact proofs work:
the `cells` entry with `absent` for VSSEQ, ADT, ADY, VISIT and VISITNUM
selects exactly the 1931 end-of-treatment rows whose record the template
does not take, so a regression that picks another eligible record fails
it. r/rda_export.R and specfirst.rda: no bug found.

## Findings

### F1. `follows` grounds nothing: two entries that follow each other explain anything

src/specfirst/reproduce.py:43-45 says the cause is a variable "explained
by its own entries"; ADR-042.md:178-180 says every cell of the share is
on a row where the cause differs too. The code (reproduce.py:508-517)
checks only the second: `share - set(cause.differ)`. It never asks how the
cause's cell on that row is explained, so a cause explained by a `follows`
whose cause is the first variable closes a loop that no condition, map or
input grounds.

Shown on the saved tables. The ADAE entry of the 11 start dates with a
year only (exceptions.yaml:46-50) replaced by four entries, `TRTEMFL
follows ASTDT`, `ASTDT follows TRTEMFL`, `ASTDTF follows ASTDT`, `ASTDY
follows ASTDT`, none with a condition: `explain` ok = True. Then 5 more
rows of our ADAE planted wrong (TRTEMFL emptied, ASTDT one day later): the
kit's own entries fail, the loop passes with no problem. Any two
variables that differ on the same rows can be filed this way.

The kit's two `follows` (AVAL from VSSEQ, CHG from AVAL) are grounded
today: VSSEQ is the exact `cells` with `absent`. So this is a hole of the
check, not of the present explanation; but the gate's claim is that the
check, not the author, decides.

Fix: a cell of a `follows` share counts only when the cause's cell on the
same row is in the share of an entry that is not `follows`, directly or
through a chain of `follows` that ends in one; a loop is a problem. Plant
a two-entry loop and a chain whose root misses one row.

### F2. `relabel` holds its map on the differing cells only: a code that means another visit passes as equal

ADR-042.md:176-177: `relabel` is "a one-to-one map of the reference's
values" that "gives ours". `_relabel_problems` (reproduce.py:523-540)
tests `share`, the differing cells; the equal cells the entry selects are
never held to the map. The kit's AVISITN map (exceptions.yaml:186-190)
has 4 and 12 both as keys and as values (Week 2 -> 4 and Week 4 -> 5;
Week 12 -> 9 and Week 24 -> 12): a record of Week 4 that our build
numbers 4, the number it gives Week 2, is an equal cell.

Shown on the saved tables: our AVISITN of three WEEK 4 records set to 4.
The differing AVISITN cells drop from 21577 to 21574 and the check passes.

The one-to-one test also compares the text of the values
(reproduce.py:529-531: `{2: 4, 3: 4.0}` passes, both give 4.0 after
`_plain`) and ignores the values the map leaves as they are (a map
`{A: B}` beside cells that keep B).

On the saved tables the stronger rule holds: over all 21862 matched rows
where the reference has an analysis visit, the map, with the identity for
the values it does not name (0, 8, Baseline, End of Treatment), gives
ours for AVISITN and for AVISIT. So the fix costs the kit nothing.

Fix: hold the map on every selected matched cell, equal or not, with
`same`; check one-to-one over the map together with the identity on the
selected values it does not name, comparing with `same`. Plant the case
above.

### F3. No proof holds our value in a cell it explains; the kit's comments state our values and nothing checks them

A proof reads one side (ADR-042.md:170-171). `cells` (reproduce.py:496-497)
checks which cells differ, never what ours is; `follows` likewise. The
comments of gold/exceptions.yaml state what ours does ("ours leaves it
missing", lines 44-45; "ours dates its disposition event", 101-102; "ours
names it Baseline", 209-210), and the class is chosen on that ground, but a
regression of our build inside an explained cell passes the gate. Shown
on the saved tables, each with ok = True:

- our ADVS.ASEQ missing on all 32092 rows: the `cells` entry with no
  condition (exceptions.yaml:244-247) explains all 31722 matched cells,
  whatever they hold;
- our EOSDT of the 52 screen failures moved 100 days (exceptions.yaml:
  103-107);
- our AVAL + 0.123 on the 1931 end-of-treatment rows whose VSSEQ differs,
  so that CHG no longer equals AVAL - BASE there (exceptions.yaml:173-176
  and 205-208).

In this kit 67216 matched cells are explained this way (63764 by `cells`,
3452 by `follows`), against 43079 by `relabel`, whose map does read ours.
The draft report's "What the checks do not cover" (real-6.md:124-138)
names the `not_built` variables and the one-sided selection but not this.

What ours holds in those cells today is what the comments say (Scope):
ASEQ 1 to n per subject, EOSDT the DS date, each end-of-treatment row the
copy of its VSSEQ record, CHG = AVAL - BASE.

Fix, at least: say it in ADR-042 decision 7 and in the report, with the
counts. Better: let an entry hold the other side too (a condition on ours
for `cells`, such as ASTDT missing or EOSDT present; a `follows` that also
holds the repeated value, or a `repeats` proof), which the facts above say
would hold now.

### F4. Rule R5: checks that ADR-042 names were never made to fail

- The relabel's map check (reproduce.py:532-535, "cells differ under the
  map"), the proof of all four `form` entries. test_reproduce.py:236-249
  and P8 (test_reproduce_pharmaverse.py:177-184) plant a merged map and an
  unused value. The merged map trips this check too, but nothing asserts
  it, so a broken check passes every test.
- The record check's "each decision once" (reproduce.py:736-737), "with a
  SHA-256, the pinned one" (755-757) and "a stated record citing a
  program" (766-767), the three listed in ADR-042.md:130-132; and "no
  document of the kit" (750-752) and the house quote (745-748). No test
  plants any of them: a search of tests/ for their messages finds none
  (the SHA-256 message found is kit.py's, test_kit.py:309). Planted by hand
  on the assembled kit, the first two fire; that is not a test.

Fix: one planted case each in tests/unit/test_reproduce.py, asserting the
message.

### N1. Two classes that do not match their own backlog records

a. ADVS.AVISIT and AVISITN on the 265 baseline records from a screening
   visit are `template_rule` (exceptions.yaml:209-215; ADR-042.md:290-292).
   The line that makes them is ad_advs.R L134, SCREEN -> no analysis
   visit: the rule `pv.bds-visits-by-name` names ("no analysis visit for a
   visit whose name holds SCREEN, ...", BACKLOG.yaml:345-347;
   ADR-042.md:258, "no analysis visit for screening, ..."). Either
   `catalog_gap` with that record, or one sentence on why the analysis
   visit of a baseline record is no matter of the catalog.
b. 44 of the 370 end-of-treatment rows only ours has repeat an AMBUL ECG
   REMOVAL record (VISITNUM 6): inside our bound (after 5) and inside an
   upper bound at week 12 (VISITNUM 9). The template leaves them out only
   because an AMBUL visit has no AVISITN, which is
   `pv.bds-visits-by-name`; they are filed under `pv.eot-window`
   (exceptions.yaml:153-161), whose "add a slot" (BACKLOG.yaml:351-353)
   would not remove them. The 360 RETRIEVAL rows (VISITNUM 201) are
   covered by the upper bound.

### N2. Words and counts of ADR-042 and the draft report

a. "Equal: ... among them ... the treatment-emergent flag on 1180 of 1191
   records" (ADR-042.md:285-287; real-6.md:23-26): TRTEMFL is one of the
   four ADAE variables that differ, not one of the 16 equal.
b. "every collected record of ADVS (31722 of the reference's 65032 rows"
   (ADR-042.md:283-285; real-6.md:19-22): the collected records are 29643;
   31722 adds 2079 of the reference's 3024 end-of-treatment rows. Neither
   text says there that ours has 370 end-of-treatment rows the reference
   lacks.
c. "No difference is of class `input`: our ADAE and ADVS build no variable
   of ADSL that admiral's ADSL gives another value" (ADR-042.md:294-296;
   test_reproduce_pharmaverse.py:23-24): admiral_adsl's SAFFL is missing
   for the 52 screen failures, where pharmaverseadam's ADSL and ours have
   N, and our ADAE and ADVS build SAFFL. No row of ADAE or ADVS belongs to
   those subjects, so no cell shows it: say "on any row of ADAE or ADVS".
d. The parenthesis of `template_rule` (ADR-042.md:290-292) leaves out
   ASEV, AREL, ASEVN, PARAMN and BASETYPE (5 of the 161).
e. ADR-042.md:5-6: "Decisions 1, 2 and 4 change PLAN.md"; the diff of
   PLAN.md carries decisions 1 and 4. Decision 2 changes kit.py only.
f. real-6.md:75: "three more forms of proof", followed by four bullets.
g. src/specfirst/kit.py:29: "R: a reproduction kit"; the tier is D.
h. PLAN.md section 6 is headed "three tiers" over a table of four (one
   word; outside the lines ADR-042 changes).
i. exceptions.yaml:42-45: "so ASTDT is before the treatment start" holds
   because the 11 years (1977 to 2007) all precede the year of the
   treatment start; with the start in that year the template takes the
   start date and the event is emergent, as ours is.

### N3. Parser gaps that widen a proof without a word

A condition on a column the side lacks reads None (reproduce.py:255), so
`missing: true` on a misspelled column holds on every row; `absent.by` is
not checked to name columns of both sides, though the error text says so
(337); `proof.side` is not validated, and any value but `reference` reads
our rows (374, 436-438). The exactness checks catch most of this for
`cells` and `rows`, not for a narrowed `relabel` or `follows`. Check the
column names at load against the compared tables.

### N4. P1 compares the report, not the datasets

`_reproduce_again` (gates.py:659-673) compares report.json: counts, names,
entries. Two runs that build other values with the same counts pass. A
SHA-256 of each built dataset (canonical form) in report.json would make
P1 bite on the build itself.

### N5. More checks never planted (R5, beyond F4)

`follows` with a cause not on both sides (reproduce.py:509-512); a `rows`
entry where the side has no rows of its own (452-454); `input` where ours
is the input's value too (592-593); `load` refusing a kit that is not
tier D with `compile` (650-654); r/rda_export.R's stop on an unknown class
(74-77: the unit test feeds JSON to `rda.tables`, R never sees a planted
column); the POSIXct refusal below a microsecond (rda.py:101-102); Inf and
-Inf. P9-input (test_reproduce_pharmaverse.py:187-194) holds TRTEMFL to
admiral_adsl's SAFFL, which no one would write; the half of `input` that
matters (ours equals the input too) has no plant at either level.

### N6. The merge with main

origin/main is now `fd9886f`. cli.py and gates.py changed on both sides
near the same lines, and docs/lessons.md rows 116 to 118 are site-1's on
main while real-6 adds 116 to 119: renumber after merging main
(CLAUDE.md; `python -m specfirst.lessons --against origin/main`).

### N7. `bds.unscheduled.use` at d1d565d

The record states `compete`, "for baseline and for analysis visits", and
cites ad_advs.R L134, which gives an unscheduled visit no analysis visit;
ADR-042.md:145-148 calls that half `pv.bds-visits-by-name`, whose target
(bds.window.table) and reason (BACKLOG.yaml:345-347) did not say it. Our
build gives the 10 UNSCHEDULED records no analysis visit either, so no
cell differs on it. `9a44668` widens the record's target and reason and
rewrites decision 5 on this point; read, not reviewed.

### N8. Not verifiable here, and one loose pin

The claim that only four data files changed between pharmaversesdtm
v1.5.0 and v1.6.0 (ADR-042.md:101-105; README.md:7-8) needs `f36cb47`,
which the shallow clone in the cache does not hold; the match of every row
and the equal variables support it indirectly. kit.yaml:69-70 and 107-110
pin `derive-vars-dtm`, which no gold record cites (decision 5 names four
programs): cite it or drop it.

## Verdict

NOT SIGNED. What the kit claims about the data holds: I reproduced every
count of decision 12 on the saved tables, every proof holds, the gold's
and the exceptions' citations stand in the templates, and the pins,
licences, ASCII and data rules are kept. But the check that the gate
stands on can be satisfied without an explanation: a loop of `follows`
explains any two variables that differ together (F1), a relabel does not
hold its map where the cells happen to be equal (F2), and no proof holds
our value in a cell it explains, so regressions of our own build in 67216
explained cells pass (F3). Four checks the ADR names were never made to
fail (F4). F1, F2 and F4 are small code and test changes that the present
data already passes; F3 needs at least the disclosure, better the
two-sided proofs. The N points can follow. The signature, when given,
covers the code, the kit and the ADR; the report's `<<...>>` sections and
the gate's run come in a later pass.

## Pass 2 (eae6ba2)

Reviewer: a fresh-context agent, 2026-12-08. Subject: the answer to pass
1, `git diff d1d565d 27271cc` (14 files, 1316 insertions, 127 deletions;
it takes in `9a44668`, which pass 1 read and did not review); the merge
of origin/main (site-1) in `818bc58`; and `git diff 818bc58 eae6ba2`
(docs only: PLAN.md section 6's heading back to main's text, ADR-042's
status and "For the owner", the report's section "The data"). File and
line numbers are those of `eae6ba2`, the head of `track/pvkit`. The
worktree holds one uncommitted change, the report's section "For the base
session"; I read it, and what of it I could check holds (generic.jsonl
and BACKLOG.yaml unchanged since `9a44668`, the PLAN.md rows, the 23
records), but it is not part of the subject.

### Scope and method

Read in full: pass 1; the three diffs above; in src/specfirst/reproduce.py
every function the diff touches, and `explain`, `_prove`, `_select`,
`_relabel_problems`, `_column_problems`, `_pin`, `_grounded`,
`_ground_problems`, `pinned`, `check`, `run`, `report_data`;
gold/exceptions.yaml; tests/reproduce/test_reproduce_pharmaverse.py; the
diff of tests/unit/test_reproduce.py; ADR-042 decisions 5, 7, 8 and 10 to
12 and "For the owner"; docs/reports/real-6.md as written (its `<<...>>`
sections not judged). Read in part: gates.py (real-6's checks, and the
part of site-1 the merge brought), cli.py (the merged docstring and
`reproduce`), docs/lessons.md rows 116 to 123, third_party/sources.yaml,
r/rda_export.R and rda.py by search, and ad_advs.R L128-L200 and
L246-L262 in the cache. A search for `pinned(` in src/ and tests/ finds it
in tests/unit/test_reproduce.py only (46, 322, 330): neither the gate, the
CLI nor `check` calls it, so no pin is ever made by the check itself.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, tests/reproduce, the clean-clone script (a gate of real-6 was
running in the worktree). My scripts lived in the session's scratch folder
outside the worktree and read the saved Parquet tables of /root/pvkit/dev
with the project's environment; every plant below is a copy changed in
memory. "Pinned" below means the new entry's `ours` set by `rp.pinned` on
the planted tables, as a writer would record it.

```text
$ git log --oneline --first-parent d1d565d..eae6ba2
eae6ba2 real-6: PLAN.md section 6's heading back to its text (...); the report's data section
818bc58 Merge origin/main into track/pvkit: site-1 (conflicts in cli.py and docs/lessons.md ...)
27271cc real-6: the review's pass 1: follows grounded, the relabel on every selected cell, ...
9a44668 real-6: the SME numbers 76 to 78; pv.bds-visits-by-name names bds.unscheduled.use too
$ git diff --stat da974f5 818bc58        (da974f5 = origin/main, the merge's second parent)
24 files changed, 4343 insertions(+), 23 deletions(-)        (real-6's files only)
$ git diff --stat 27271cc 818bc58
site-1's files, and cli.py (docstring), docs/lessons.md (real-6's rows now 119 to 123),
docs/reports/real-6.md (lessons 120 and 121); reproduce.py untouched; gates.py: site-1's
`_progressgate` and gate "site-1" only
$ git diff da974f5 eae6ba2 -- PLAN.md
the row D of 6.1 and three rows of Appendix A; the heading of section 6 as on main
$ git diff --stat da974f5 eae6ba2 -- standard/
standard/BACKLOG.yaml only
$ git diff --stat 9a44668 eae6ba2 -- kits/pharmaverse-generic/gold/decisions/generic.jsonl standard/BACKLOG.yaml
(nothing)
$ each of the 24 files real-6 changes, at eae6ba2: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 24)
$ python -m specfirst.lessons --against origin/main
lessons: 123 rows, numbered 1 to 123, and none of the new ones is on origin/main
$ pytest -q -p no:cacheprovider tests/unit/test_reproduce.py   (WSL, the venv)
38 passed in 12.11s

$ python: compare() and explain(load_exceptions(exceptions.yaml at eae6ba2)), saved tables
entries 240: template_rule 159, catalog_gap 63, not_in_reference 14, form 4; ok True
entries that pin 37, pins written 37; each pin against the digest the tables give: 37 of 37
ADVS matched 31722 = 29643 collected + 2079 LOV; only the reference 33310 = 20060 AVERAGE
  (6835 of them MAP/BMI/BSA) + 12305 MAP/BMI/BSA without DTYPE + 945 their LOV;
  only ours 370 = 326 (ADVS[2], pv.eot-window) + 44 (ADVS[3], pv.bds-visits-by-name)
equal: ADSL 22, ADAE 16, ADVS 9 (ABLFL ATPT BASE SAFFL STUDYID TRTA TRTEDT TRTP TRTSDT)
the 52 screen failures: rows of ADAE and of ADVS, ours and the reference's: 0
backlog.problems []; reproduce.backlog_problems []; 16 records named by entries; 23 pv.*

$ python: the comments' claims about ours, on the shares explain gives
ADAE[0]: ASTDT, ASTDTF, ASTDY missing on 11 of 11; TRTEMFL Y on 11 of 11
ADSL[1]: EOSDT the DS disposition date on 52 of 52; the reference's missing on 52
ADVS: each of our 2449 LOV rows copies AVAL, ADT, ADY, VISIT, VISITNUM, CHG and BASE of
  the record of its VSSEQ (2449 of 2449); each of the reference's 2079 LOV rows of a
  collected parameter copies AVAL, ADT, VISITNUM, CHG and BASE of its own (2079 of 2079)
ADVS[4]: 1931 rows; the record repeated is RETRIEVAL 200, else after the treatment end
  595, else after week 12 1136; AMBUL 0
ADVS[2]: 326 = RETRIEVAL 160 + after the treatment end 166; ADVS[3]: 44, each VISITNUM 6
ADVS[8]: 4310 cells each; ours AVISIT = VISIT, AVISITN = VISITNUM, ANL01FL Y: 4310 of 4310
ADVS[11]: 265 of 265 (missing -> Baseline, missing -> 0); ADVS[12] 3048 and ADVS[13] 1463,
  each missing -> Y; ADVS[13] after TRTEDT: 1463 of 1463
ours CHG = AVAL - BASE on 23764 of 23764 rows with CHG; ASEQ 1..n in 254 of 254 subjects

$ python: plants on the saved tables (the kit's entries unless said)
pass 1, AVAL + 0.123 on the 1931 LOV rows whose VSSEQ differs:
  adam.ADVS[5]: our values in its 1931 cells are not those pinned: sha256:32ab7ad2d4cc2059,
  pinned sha256:7ee0d538247a9405
pass 1, EOSDT + 100 days for the screen failures:
  adam.ADSL[1]: our values in its 52 cells are not those pinned: sha256:5766c13be080fc9e, ...
P12, three WEEK 4 records of ours numbered 4 (01-701-1015, DIABP, ATPTN 815 to 817):
  adam.ADVS[7]: 3 selected cells differ under the map: ...        (the only problem)
P11, ADAE[0] as follows: ASTDT -> TRTEMFL, the others -> ASTDT:
  four problems, each "11 cells follow ... where no entry but a follows explains its cell"
D1, our BASE + 1 on 40 matched collected rows of ADVS:
  the kit's entries: ADVS.BASE: 40 of 31722 cells differ
  plus {variable: BASE, class: template_rule, proof: {kind: follows, cause: ASEQ}}, pinned:
  ok True
D2, our SAFFL flipped for the first 5 subjects of ADSL:
  plus {variable: SAFFL, class: form, proof: {kind: follows, cause: AGEGR1}}, pinned: ok True
E1, P12's plant; the AVISITN relabel with side built, where AVISITN in the map's values,
  the key 2 dropped, and {kind: cells, where: [{column: AVISITN, equals: 2}]}, pinned:
  ok True (and ok True on the unplanted build)
E2, every WEEK 4 record of 01-701-1015 numbered 4; the relabel narrowed by
  {column: USUBJID, matches: "^(?!01-701-1015$)"}, that subject's differing cells as cells:
  ok True
the map on every matched row whose reference value it names, selected or not: broken 0 for
  each of the kit's four relabels (ADSL[0], ADVS[6], ADVS[7], ADVS[15])
the kit's follows: AVAL (where LOV) selects 2079 rows, VSSEQ differs on 1931; CHG selects
  2079, AVAL differs on 1726; each catalog_gap pv.eot-window, as its cause's entry
HEIGHTBL of our ADSL written as text with the same digits: ok True; built_sha256 unchanged
```

What holds, checked against the code and the data. Every count of ADR-042
decision 12, of the report and of docs/state/real.md: 240 entries by class,
29643 + 2079 = 31722, 370 = 326 + 44, 37 pins in 16 entries, the equal
variables it names, and the 52 screen failures with no row of ADAE or ADVS.
The 37 pins are the saved tables' own, and each comment's claim about ours
is true on them. `pinned()` is used by the tests only. The order of checks
in `explain` (a pin is compared only when `_prove` found no problem,
reproduce.py:805-806; grounding after it, 809) opens no hole: an entry with
a problem fails the run whether or not its pin is compared, and report.json
then shows `ours: null` for it, the same on both runs of P1. The digest is
deterministic: keys sorted by `_order`, columns by name, numbers by
`format(.12g)`, and the pins the executor wrote in another process are
the ones I made. The merge `818bc58` took site-1 whole and changed no line
of real-6's code. The report's section "The data" holds: the three commits
are those of third_party/sources.yaml, 15 files, `%a` hexadecimal doubles
and jsonlite in r/rda_export.R, E20 in PLAN.md. ASCII, LF, no data in git,
no frozen version touched, PLAN.md inside the approved rows.

### Findings

#### Pass 1's findings

- F1: closed as pass 1 asked. `_grounded` and `_ground_problems`
  (reproduce.py:680-710) count a cell of a `follows` only where the
  cause's cell on that row is in the share of an entry that is not
  `follows`, directly or through a chain; `seen` stops a loop and still
  takes the other shares of a variable on it. Planted: a two-entry loop and
  a chain whose root misses a row (tests/unit/test_reproduce.py:563-594),
  and P11-loop, which fails for that reason only (its shares and pins are
  unchanged). But see F5.
- F2: closed. The map holds on every selected matched cell
  (reproduce.py:631), one-to-one with the identity on the values it does
  not name, compared with `_plain` (617-630). Planted:
  test_reproduce.py:257-287 and P12-equal, which fails with the one
  message it asserts. See N9 for a selection that leaves rows out.
- F3: closed by pins and the disclosure pass 1 asked for at least
  (ADR-042.md:198-211; real-6.md:150-207 and 250-253). Every cell of ours
  is now equal to the reference's, fixed by it through a map or a blank,
  or pinned (`Entry.pins`, reproduce.py:350-353). Pass 1's three plants
  fail, each by its pin (above; P10-ours on the kit).
- F4: closed: test_reproduce.py:257-260 (the map check) and 393-427
  (answered twice, the SHA-256, no document, no program, the house
  quote), each asserting its message.
- N1 closed (ADVS[3]; ADVS[11] under pv.bds-visits-by-name). N2 a to g
  and i closed; h by putting the heading back (eae6ba2) and listing it for
  the base session (ADR-042.md:370-372), which keeps PLAN.md inside the
  rows approved. N3 closed (`_column_problems`, reproduce.py:641-657;
  `proof.side` at load, 446-450). N4 closed (report.json holds
  `built_sha256` and each entry's `ours`, 1120 and 1126; but see N10).
  N5 in part (N12). N6 closed. N7 closed by `9a44668`
  (BACKLOG.yaml:345-347; ADR-042 decision 5, SME-77; ad_advs.R L185-L195
  is the ABLFL derivation with no visit condition, as cited). N8: the
  pinned derive_vars_dtm.R is now named in exceptions.yaml:65 (`sources`,
  not checked); accepted.

#### F5. A `follows` grounds on any cause that differs on the row: a cause that differs everywhere explains any difference of its dataset

F1's fix asks of a cause only that it differ on the row
(reproduce.py:600-603) and that its cell there be in the share of an
entry that is not `follows` (680-691). ADSL.AGEGR1 differs on 306 of 306
rows and its relabel (exceptions.yaml:119-122) shares them all; ADVS.ASEQ
differs on 31722 of 31722 and its `cells` (315-319) shares them all. So a
`follows` naming either grounds every cell of every variable of its
dataset, and a `follows` without `where` is held to no selection
(reproduce.py:572: only `cells` or a narrowed entry must select every
differing cell). A regression of our build that the kit's entries catch
passes with one line that reads as a reason (D1: our BASE moved on 40
rows, `BASE follows ASEQ`; D2: our safety flag flipped for 5 subjects,
`SAFFL follows AGEGR1`; each ok True). The pin does not help: a new entry
is written with its pin, as any entry is. This is the failure pass 1's F1
named ("any two variables that differ on the same rows can be filed this
way") in another form, and ADR-042.md:185-188 and the report
(real-6.md:245-247) present `follows` as a reason ("consequence",
"cause"), not as co-occurrence.

The kit's own two `follows` are true on the data: every LOV row of either
side copies AVAL and CHG of the record its VSSEQ names (2449 of 2449 ours,
2079 of 2079 the reference's).

Fix, better: give `follows` the relation it claims, for instance
`of: {by: [USUBJID, PARAMCD, ATPTN], where: [{column: DTYPE, missing:
true}]}`: on every cell of the share, on each side, the value is that of
the other row found by `by` and the cause's value among the rows meeting
`where`. The kit's two `follows` hold it (above; CHG can then follow
VSSEQ), their pins become a proof of ours, and ASEQ or AGEGR1 can ground
nothing (the row found is the row itself, or not one). At least: refuse a
cause that differs on every row the entry selects (the kit's causes differ
on 1931 and 1726 of 2079), ground a cell only through an entry of the
same class and backlog as the `follows` (the kit's are), say in ADR-042
decision 7 and in "What the checks do not cover" that a `follows` shows
co-occurrence, not dependence, and plant D1 and D2.

#### N9. A relabel's selection can leave out the rows that break its map

The map is held on the rows the relabel selects (reproduce.py:568, 631),
and a relabel may select by our values (`proof.side: built` is accepted,
446-450). P12's plant passes when the AVISITN relabel selects the rows
where ours is one of the map's values and Week 2 is filed as `cells` (E1),
a split that also passes on the unplanted build; or when it leaves out a
subject by a negative `matches` (E2). The cells left out are equal, so no
difference is explained falsely, and a writer may always drop the claim of
a map; but the relabel is what makes the class `form`, and "a code that
means another visit passes as equal" is pass 1's F2. Fix: hold the map on
every matched row whose reference value it names, selected or not (the
kit's four relabels hold it: 0 broken), and refuse `side: built` for a
relabel, whose map reads the reference's value.

#### N10. The digest is blind to type and fails hard on a type JSON lacks

`_canon` (reproduce.py:163-168) writes a number as its digits in a text,
so 170.2 and "170.2" give one digest, as do NaN and "NaN": our HEIGHTBL
written as text passes its pin, and the dataset's `built_sha256`, which
P1 compares, does not change (above). A variable only we have is held by
nothing else. And `digest` (171-174) raises TypeError on a value
`json.dumps` cannot write (a decimal, a time); `compare` now digests every
build (258), and `run` catches no TypeError (1082), so such a column of
ours would end the run with a traceback, not a refusal. Twelve
significant digits are also coarser than the comparison's 1e-10 for values
above 100 (disclosed in decision 7). Fix: tag each value with its kind in
the canonical form (["n", "170.2"]), and refuse an unknown type by name.

#### N11. The report's evidence for the pins

- real-6.md:206 shows another plant than pass 1's: AVAL + 0.123 on all
  2449 LOV rows, which fails `follows` ("148 cells differ where VSSEQ does
  not") before the pin is compared. Pass 1's plant (the 1931 rows) fails
  by the pin; show that one.
- real-6.md:163-164 and ADR-042.md:205-207: the claims about ours were
  "checked once" by facts.py, a script outside the repository. The check
  that decision 7 rests on cannot be run again from a checkout (rule R8).
  Commit it (a script or a test that reads a build, not data).

#### N12. N5 in part

The plants of r/rda_export.R's stop on an unknown class (74-77), of the
refusal of a POSIXct below a microsecond (rda.py:101-102) and of Inf and
-Inf (rda.py:69-70) are still missing; the report's bullet (real-6.md:137-142)
rightly does not claim them.

#### N13. Words

ADR-042.md:305-306 "the base session numbers them": they are numbered
(SME-76 to SME-78, as decision 5 says).

### Verdict

NOT SIGNED. Pass 1's four findings are closed as asked, each with a plant
that fails for its own reason, and what the kit claims holds on the data:
every count of decision 12, the 37 pins, and every comment's claim about
our values. The merge `818bc58` left real-6 as it was, and eae6ba2 keeps
PLAN.md inside the rows approved. One blocking finding remains: a
`follows` is still satisfied without an explanation, by a cause that
differs on every row (F5); its fix is small, and the kit's own entries
already meet both the better and the lesser form of it. The N points can
follow. The report's `<<...>>` sections and the gate's run come in a later
pass.

## Pass 3 (a69edb1)

Reviewer: a fresh-context agent, 2026-12-08. Subject: the answer to pass
2, `git diff eae6ba2 a69edb1` (10 files, 1027 insertions, 260
deletions). `a69edb1` is the head of `track/pvkit`, and the worktree was
clean at it when I read it. File and line numbers are those of `a69edb1`.
docs/reports/real-6.md is a draft: its `<<...>>` sections wait for the
gate run in progress and are not judged.

### Scope and method

Read in full: passes 1 and 2; the diff; src/specfirst/reproduce.py at
`a69edb1`; gold/exceptions.yaml; the new and changed tests of
tests/unit/test_reproduce.py and tests/reproduce/test_reproduce_pharmaverse.py
(P10 to P13, `our_values` and its test); ADR-042 decisions 7, 8, 11 and
12; docs/reports/real-6.md as written; the diffs of docs/state/real.md and
docs/lessons.md. Read in part: gates.py (`junit_problems`, `_pytest`,
real-6's checks) and scripts/env.sh.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in the session's scratch folder outside the
worktree and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. The cases P10 to P13 and the function `our_values`
were called from the test module on those tables, without a build (its
`Pv` made of the saved tables). Every plant below is a copy changed in
memory.

```text
$ git diff --stat eae6ba2 a69edb1
10 files changed, 1027 insertions(+), 260 deletions(-)
$ git diff --stat eae6ba2 a69edb1 -- PLAN.md standard/ third_party/ env/ \
    kits/pharmaverse-generic/kit.yaml kits/pharmaverse-generic/gold/decisions
(nothing)
$ each of the 10 files at a69edb1: bytes above 0x7F, CR bytes, tabs, last byte
high=0 cr=0 tab=0 last=0a (all 10)
$ python -m specfirst.lessons --against origin/main
lessons: 125 rows, numbered 1 to 125, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py src/specfirst/gates.py <the two test files>
All checks passed!
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py -rs
43 passed in 13.09s                     (none skipped: the R test of N12 ran)

$ python: compare() and explain(load_exceptions(exceptions.yaml)), saved tables
ok True; entries 240: template_rule 159, catalog_gap 63, not_in_reference 14, form 4
proofs: not_built 197, cells 19, not_reference 14, relabel 4, rows 4, follows 2
ADSL matched 306 of 306, equal 22; ADAE matched 1191 of 1191, equal 16
ADVS reference 65032, built 32092, matched 31722, only the reference 33310,
  only ours 370; equal 9 (ABLFL ATPT BASE SAFFL STUDYID TRTA TRTEDT TRTP TRTSDT)
entries that pin 35 (14 entries of the file); each pin against rp.pinned on the
  tables: 35 of 35
built_sha256: ADSL 981f65c0429779fb, ADAE 8af20790f60e3d23, ADVS 32226caea3e7e8cd
follows: ADVS[5] AVAL 1726 cells, ADVS[10] CHG 1726 cells

$ python: P10-ours, P11-loop, P12-equal, P13-follows of the test module, saved tables
the asserts of each hold. P11: exactly four problems, each "cells follow ... where
  no entry of its class and backlog but a follows explains its cell" (VSSEQ 1931,
  ADT 1931, AVAL 1726, CHG 1726); ADT alone made to follow VSSEQ: ok True
$ python: our_values of the test module, saved tables
11 of 11, 52 of 52, 2449 of 2449, 4310 of 4310, 23764 of 23764, 265 of 265,
  4511 of 4511, 32092 of 32092 (the report's lines); each of the 52 screen
  failures has one disposition-event date

$ python: the record each side names, for the kit's two follows
ADVS[5] AVAL, 1726 cells: the same row on both sides 0; the AVAL of the record ours
  names equal on both sides or in a share that is not follows 1726; of the record
  the reference names 1726
ADVS[10] CHG, 1726 cells: 0, 1726, 1726 (ADVS[9], a pinned cells, holds the CHG of
  the ambulatory ECG, retrieval and unscheduled records named)

$ python: plants (the kit's entries unless said)
pass 2's E2: every WEEK 4 record of 01-701-1015 numbered 4 (11), the AVISITN relabel
  narrowed by {USUBJID matches "^(?!01-701-1015$)"}:
  adam.ADVS[7]: 11 cells differ under the map, selected or of a value it names: ...
the report's: AVAL + 0.123 on the 1931 end-of-treatment rows whose VSSEQ differs:
  adam.ADVS[5]: 1931 cells of our build are not the AVAL of the record their VSSEQ
  names: ...
the report's: EOSDT + 100 days for the screen failures:
  adam.ADSL[1]: our values in its 52 cells are not those pinned:
  sha256:745045ccf00cff26, pinned sha256:6f165c85346de92e
N10: HEIGHTBL of our ADSL written as text: adam.ADSL[6].HEIGHTBL: our values in its
  306 cells are not those pinned; built_sha256 of ADSL changes
A: our SAFFL N for 01-706-1041 and 01-706-1049, the two subjects of site 706 in
   the age group 18-<65 (Y in the reference and in the build)
  the kit's entries: ADSL.SAFFL: 2 of 306 cells differ: ...
  plus {variable: SAFFL, class: form, proof: {kind: follows, cause: AGEGR1,
        of: {by: [SITEID], where: []}}}: ok True
B: our ADY + 1 on 63 collected rows of 01-701-1015 (DIABP, SYSBP and PULSE at
   the time points 815 to 817 of visits whose AVISITN the relabel maps; no
   end-of-treatment row repeats them)
  the kit's entries: adam.ADVS[4].ADY: 63 differing cells not selected: ...
  plus three {variable: ADY, class: form, proof: {kind: follows, cause: AVISITN,
        where: [{column: ATPTN, equals: T}, {column: DTYPE, missing: true}],
        of: {by: [USUBJID, PARAMCD], where: [{column: ATPTN, equals: NEXT}]}}},
        T -> NEXT being 815 -> 816, 816 -> 817, 817 -> 815: ok True
```

What holds, checked against the code and the data. Every count of
ADR-042 decision 12, of the report as written and of docs/state/real.md:
240 entries by class, 35 pins in 14 entries (37 less the two `follows`),
22, 16 and 9 equal variables (the age, race and treatment dates among
ADSL's), the three digests the report prints. The 35 pins are the saved
tables' own. P10 to P13 fail on the saved tables with the messages they
assert, P11 for the grounding only, its relations holding. Each claim of
`our_values` is the claim of its entry's comment and holds on every row it
is about. The relabel rule of N9 holds for the kit's four relabels and
stops pass 2's E2 by the value it names (4); `side: built` is refused at
load and in the proof (reproduce.py:421-422, 701-702). The digest change
opens nothing I found: the kind of each value and of the column is in
every pin and in `built_sha256`, and a type JSON lacks is a
ReproduceError, which `run` catches (1179). For the kit, the pin of
`follows` was rightly dropped: the record each of its cells names is
another row on our side than on the reference's, and that record's value
is equal on both sides or held by a pinned `cells` (above). In general it
is not: F6. ASCII, LF, no data in git, PLAN.md, standard/ and the kit's
pins untouched, lessons numbered after main.

### Findings

#### Pass 2's findings

- F5: closed for the two lines of pass 2 and for the forms P13 plants. A
  `follows` now states its relation (`of`), and `_follows_problems`
  (reproduce.py:640-690) holds, on each side, the cell to the value of the
  one other row with the row's values of `by` and of the cause that meets
  `of.where`; the variable may not find itself (652-654); `of` names
  columns of both sides (660-663); the cause's proof must be of the class
  and backlog (772-807). D1 and D2 fail with "no other record" or
  "several". Not closed for the cause: see F6.
- N9: closed. The map holds on every matched row whose reference value it
  names (reproduce.py:719-720); a relabel reads the reference
  (test_reproduce.py:291-303). Pass 2's E1 is refused at load, E2 fails
  (above).
- N10: closed. `_canon` (reproduce.py:171-183) tags each value, the
  digests hold the column's kind (192-205, `built_kinds` 252 and 273-278),
  an unknown type is refused by name (test_reproduce.py:864-882).
- N11: closed in substance. The claims are a test the gate runs
  (test_reproduce_pharmaverse.py:304-369), the comments' own, and they hold.
  The report still shows scripts outside the checkout (N14), and the gate
  does not require the test by name (N15).
- N12: closed (test_reproduce.py:828-861; the R test ran here).
- N13: closed (ADR-042.md:321-323).

#### F6. A `follows` holds where both sides name the same record and its cell is in the entry's own share: a cause that differs everywhere still explains a regression

`_follows_problems` (reproduce.py:664-689) finds, on each side, the one
other row with the row's values of `of.by` and of the cause that meets
`of.where`, and compares the cell with that row's. It never compares the
row found on our side with the one found on the reference's, and never
asks what holds the variable's cell on the row found. Where the cause
differs in form only (AGEGR1 and AVISITN, by a relabel), it groups the
rows alike on both sides, so both sides find the same row; where that row
is in the same share, the two cells copy each other, and a regression that
moves them alike passes. The grounding (772-807) asks of the cause's cell
an entry of the same class and backlog: AGEGR1's and AVISITN's relabels
are `form` without a backlog, so a `form` follows qualifies. And since
`follows` no longer pins (PINNED, reproduce.py:123-125), nothing holds
ours there: once such an entry is written, a later change that keeps the
paired cells alike passes too.

Shown on the saved tables (A and B above, each ok True). A: our safety
flag flipped for the two subjects of site 706 under 65, explained by one
line, `SAFFL follows AGEGR1` by SITEID. B: our study day of one subject
moved a day on 63 records of three parameters, explained by three lines,
`ADY follows AVISITN`, each naming the next time point of the same visit.
In both the record named is the same row on both sides, and its cell is in
the entry's own share. Pass 2's "ASEQ or AGEGR1 can ground nothing (the
row found is the row itself, or not one)" holds only for a `by` that
includes the subject. P13 plants those, and one `by` (SEX) under which
many rows share the row's values; none that pairs the rows
(test_reproduce_pharmaverse.py:265-288). This is F5's failure in a
narrower form: the check accepts a relation that explains nothing, and
the texts say it does not: ADR-042.md:216-217 ("`follows` by the record
its cause names; they take no pin"), real-6.md:156-157 ("A cause unique
to its row finds no other row; a cause many rows share finds several"),
160-161 and 190-192, and the module's docstring (reproduce.py:67-69).

The kit's two `follows` meet the stronger rule: on 1726 of 1726 cells
each, ours names another row than the reference's, and the cell of each
row named is equal on both sides or in a pinned share (above). The fix
costs the kit nothing.

Fix: hold the row named. On each side, the variable's cell on the row
found must be equal on both sides, or in the share of an entry that is
not `follows` (a pin or a map then holds it), or on a row only that side
has under a `rows` entry. Where the cells of both rows named are equal on
both sides, the two rows are then different rows, since the cell they
explain differs: the claim that the cause names another record. Plant A
and B (P13), and say the rule in ADR-042 decision 7 and in "What the
checks do not cover" (real-6.md:331-334).

#### N14. The report's evidence names scripts outside the checkout

real-6.md:196 (`pins.py`), 245 (`facts2.py`) and 265 (`saved_check.py`):
no file of those names is in the worktree. Their output is right on the
saved tables (the 35 pins, the three digests, the lines of `our_values`,
the first lines of the plants I ran), but the commands cannot be run from
a checkout (rule R8), the point of pass 2's N11. Commit them as a script
that reads a build, or show the gate's own commands and output in the
sections still to be written.

#### N15. The gate does not require the test of the comments by name

ADR-042 decision 8 (ADR-042.md:244-245) counts "the statements of the
entries' comments hold on our build" in the gate, but
`test_our_values_are_those_the_comments_state` is not among the ids the
gate requires (gates.py:640-642, 686-687), and `junit_problems` checks
parametrized ids only (113-115): removed or renamed, the gate still
passes. Make it a case of the parametrized test, or check its name.

#### N16. Words and one name

- P13's D1 is filed `catalog_gap` `pv.eot-window`
  (test_reproduce_pharmaverse.py:270-272), not as pass 2's `template_rule`
  without a backlog, the class of ASEQ's entry. It fails on its relation
  before the grounding is asked, so the test shows the relation, not the
  class rule; the unit test does that (test_reproduce.py:647-661).
- ADR-042.md:344 runs to 86 columns, past the wrap of its paragraph.
- `compare` binds `kinds` to the columns' kinds (reproduce.py:273) and
  then, in the loop, to a pair per variable (293). It works, since the
  dict went to `DatasetDiff` first, but one name for two things invites a
  slip.

### Verdict

NOT SIGNED. Pass 2's findings N9 to N13 are closed, and F5 is closed for
the lines it named: a `follows` now states and runs its relation, P13
fails for its reasons, and P11 fails for the grounding alone. What the
kit claims holds on the data: every count of decision 12 and of the
report as written, the 35 pins, and every claim of `our_values`. One
blocking finding remains: a `follows` still holds where both sides name
the same record and that record's cell is in its own share, so a `by`
that pairs the rows of a regression lets a cause that differs everywhere
explain it, and ours is then held by nothing (F6). The fix is small and
the kit's own entries meet it. The N points can follow. The signature,
when given, covers the code, the kit and the ADR; the report's `<<...>>`
sections and the gate's run come in a later pass.

## Pass 4 (510e2ed)

Reviewer: a fresh-context agent, 2026-12-08. Subject: the answer to pass
3, `git diff a69edb1 510e2ed` (8 files, 480 insertions, 135 deletions).
`510e2ed` is the head of `track/pvkit`, and the worktree was clean at it
when I read it and when I wrote this. File and line numbers are those of
`510e2ed`. docs/reports/real-6.md is a draft: its `<<...>>` sections wait
for the gate run in progress and are not judged.

### Scope and method

Read in full: passes 1 to 3; the diff; in src/specfirst/reproduce.py the
module's docstring, `Entry`, `load_exceptions`, `Explained`, `_prove`,
`_follows_problems`, `_relabel_problems`, `_pin`, `_grounded`,
`_copy_problems`, `_ground_problems`, `_shared_problems`, `explain`,
`pinned` and `report_data`; gold/exceptions.yaml (its header and the
entries of ADVS); P10 to P13 and `our_values` of
tests/reproduce/test_reproduce_pharmaverse.py; the new unit test; ADR-042
decisions 7, 8 and 12; docs/reports/real-6.md as written; lesson 126.
Read in part: gates.py (`junit_problems`, `_pytest`, real-6's checks) and
scripts/env.sh. The executor's harness (sim_cases.py in the session's
scratch folder) loads the test module and calls P8 to P13 and
`our_values` with a `Pv` made of the saved tables; it changes nothing,
and I ran it as it is.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory.

```text
$ git diff --stat a69edb1 510e2ed
8 files changed, 480 insertions(+), 135 deletions(-)
$ git diff --stat a69edb1 510e2ed -- PLAN.md standard/ third_party/ env/ kits/
(nothing)
$ each of the 8 files at 510e2ed: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 8)
$ python -m specfirst.lessons --against origin/main
lessons: 126 rows, numbered 1 to 126, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py src/specfirst/gates.py <the two test files>
All checks passed!
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py -rs
44 passed in 16.33s

$ python sim_cases.py <worktree> /root/pvkit/dev        (the executor's harness)
check: ok True; 0 problems; entries 240; pins 35
P8-relabel, P9-input, P10-ours, P11-loop, P12-equal, P13-follows: as asserted
our_values: 11 of 11, 52 of 52, 2449 of 2449, 4310 of 4310, 23764 of 23764,
  265 of 265, 4511 of 4511, 32092 of 32092

$ python: the rows the kit's two follows copy (Explained.named), saved tables
ADVS[5] AVAL, 1726 cells: the reference's 1726 records all matched, AVAL equal
  on 1726; ours 1726 matched, AVAL equal on 1726; the same row on both sides 0
ADVS[10] CHG, 1726 cells: the reference's 1726 matched, CHG equal on 1726; ours
  1726 matched, CHG equal on 1546 and in the share of ADVS[9] on 180; the same
  row on both sides 0
$ python: P13 with reproduce._copy_problems made a no-op
fails its assert at test_reproduce_pharmaverse.py:336 (plant A): no problem
(with the check in place: as asserted)

$ python: plant C, our ABLFL Y on six screening records of 01-701-1015 (PULSE,
  VSSEQ 47 to 49, VISITNUM 2; SYSBP, VSSEQ 86 to 88, VISITNUM 1; ATPTN 815
  to 817; ours ASEQ 50 to 52 and 92 to 94, the reference's 171 to 173 and
  226 to 228)
the kit's entries: ADVS.ABLFL: 6 of 31722 cells differ: ...
plus, loaded from YAML by load_exceptions:
  {variable: ABLFL, class: template_rule, proof: {kind: follows, cause: ASEQ,
   where: [{column: USUBJID, equals: 01-701-1015}],
   of: {by: [PARAMCD], where: [{column: USUBJID, equals: 01-701-1034}]}}}
  ok True; share 6. On our side each cell copies 01-701-1034's baseline
  record of its parameter and time point (ABLFL Y on both sides); on the
  reference's, that subject's Week 2 record (ABLFL missing on both sides)
the same, `where` narrowed to the six (VSSEQ in [47, 48, 49, 86, 87, 88]): ok True
the same, of.by [PARAMCD, ATPTN]: ok True
the same, of.by [USUBJID, PARAMCD], no of.where: "6 cells of the reference
  name no other record by ASEQ and USUBJID, PARAMCD", and of our build
the same, class catalog_gap, backlog pv.eot-window: "6 cells follow ASEQ
  where no entry of its class and backlog but a follows explains its cell"
the relation of the first form on the subject's other matched rows: holds
  on 93, breaks on 11
our_values on the planted build: every claim holds on every row it is about
```

What holds, checked against the code and the data. The kit passes with
its 240 entries and 35 pins, and P8 to P13 and `our_values` hold on the
saved tables as the tests assert. The rows the kit's two `follows` copy
are what ADR-042.md:240-243 and real-6.md:190-192 say: collected records
matched on both sides, never the same row on both, AVAL equal on all, CHG
equal or in the pinned `cells` ADVS[9]. Plant A of P13 fails by the new
check only. Lessons numbered after main, ASCII, LF, no data in git;
PLAN.md, standard/, third_party/, env/ and the kit untouched by the
commit.

### Findings

#### Pass 3's findings

- F6: closed for the case it named. `_copy_problems`
  (reproduce.py:798-821) takes, on each side, the row each cell of a
  `follows` copies (`Explained.named`, filled at 677-688), and fails a
  copy of a row whose cell differs and is in no share but a `follows`'.
  Each row it accepts holds our value: an equal cell is the reference's
  value, a `cells` or `input` share is pinned, a `relabel` or `blank`
  share is fixed by the reference, a row only ours has is pinned whole by
  its `rows` entry (`rows_digest`), and a row only the reference has is
  the reference's own. A chain of copies is refused (the kit has none).
  The order, `_copy_problems` before `_ground_problems` (941-942), is
  right: each adds problems and skips an entry that has one, and any
  problem fails the run, so the order decides only which message an
  entry wrong both ways shows; `_grounded` reads shares whatever their
  problems, which opens nothing for the same reason. P13's planted
  entries are `Entry` objects of a form `load_exceptions` accepts
  (`form`, `template_rule`, `catalog_gap` with its backlog; `of` given),
  and each new plant fails with exactly the problems it asserts: A and B
  by the copy, the AVAL under `template_rule` by the class rule, AVAL +
  0.123 by the relation. The unit test (test_reproduce.py:698-717) fails
  both sides of a ring and accepts the copy of a pinned cell.
  ADR-042.md:190-193, the module's docstring (reproduce.py:49-51), lesson
  126 and real-6.md:186-188 say what the code does. But the row copied
  may still be any record of another subject: F7.
- N14: closed in what is written: no script outside the checkout is
  named; the evidence waits for the gate run (`<<PINS>>`, `<<OURS>>`).
- N15: closed. The test is the parametrized id `ours-stated`
  (test_reproduce_pharmaverse.py:466), which the gate requires
  (gates.py:644, 689) and `junit_problems` checks as `[ours-stated]`
  (113-115); test_reproduce.py:921 holds the tuple.
- N16: closed in part. P13 files the kit's AVAL under `template_rule`
  (test_reproduce_pharmaverse.py:372-379), and `compare` names
  `built_kinds`. The lines: N17.

#### F7. A `follows` whose `of` leaves out the subject copies a record of another subject: ASEQ and a donor named in `of.where` explain a regression

`_follows_problems` (reproduce.py:670-688) finds, on each side, the one
other row with the row's values of `of.by` and of the cause that meets
`of.where`, and `_copy_problems` asks that row's cell to be held. Nothing
asks that row to be a record of the row's own subject. ADVS.ASEQ differs
on all 31722 matched rows, numbers a subject's records 1 to n in ours and
among the template's records in the reference, and is explained by a
`cells` of class `template_rule` without backlog (exceptions.yaml:318-322).
With `of.by` [PARAMCD] and an `of.where` that names another subject, each
side finds the one record of that subject with the row's parameter and
that side's ASEQ: two different records of the donor, each with a cell
equal on both sides. A cell of ours set to the value of the donor's
record on our side, where the reference's value is that of its other
record, is a held copy on each side; the cause differs and is grounded;
the entry passes.

Shown on the saved tables (plant C above): our analysis-baseline flag
set on six screening records of 01-701-1015, a second baseline for each
of their parameters and time points, is caught by the kit's entries and
passes with one entry loaded from YAML. `ours-stated` holds on that
build, so the gate would pass it, and the class it is filed under
(`template_rule`) is chosen by the cause, not by what changed. The
entry's `where` can be narrowed to the six records and still pass, so
holding the copy on every selected row, equal or not, as N9 did for the
relabel, would not close it alone. This is F5's case, a cause that
differs everywhere, in a third form: pass 2's "ASEQ or AGEGR1 can ground
nothing (the row found is the row itself, or not one)" holds only for a
`by` that includes the subject (pass 3), and F6's rule holds the value
copied, not where it is copied from. The texts claim more than the
check: real-6.md:156-157 ("A cause unique to its row finds no other
row": ASEQ, unique within its subject, finds exactly one row of the
donor), and ADR-042.md:227-243 rests `follows` on "one record of its
subject, parameter and time point", which the check does not require.

The kit's two `follows` have `of.by` [USUBJID, PARAMCD, ATPTN]
(exceptions.yaml:235, 275).

Fix: a `follows` copies a record of the row's own subject: `of.by` holds
USUBJID (the first of `KEYS[dataset]`), refused at load and in the
proof. ASEQ then names no other row and AGEGR1 none in ADSL; plant C
with `of.by` [USUBJID, PARAMCD] fails with "no other record" (above), as
pass 3's A and pass 2's D2 would. The kit's entries meet it. Plant C in
P13 and in a unit test, and say the rule in ADR-042 decision 7, the
module's docstring and the report (156-157, 186-192). Within one subject
I looked for a plant on these tables and found none: a cause that
differs on a matched record is ASEQ (one record each), a relabel (the
same grouping of the matched rows on both sides), a `cells` whose
reference value is missing (the reference's row then names nothing), or
a variable of the end-of-treatment records (VSSEQ, ADT, ADY, VISIT,
VISITNUM), which name the record repeated, the kit's own relation.

#### N17. Two lines of ADR-042

ADR-042.md:353 runs to 81 columns (the rewrap of pass 3's N16 moved the
long line down), and 196-198 wrap at 41 columns in the middle of a
sentence; real-6.md:197-198 says the line lengths were fixed.

### Verdict

NOT SIGNED. Pass 3's F6 is closed for the case it named: a `follows`
now copies only a cell that something other than a `follows` holds, so
records that copy each other, all changed, explain nothing, and the
order of the checks is sound; N14 and N15 are closed, N16 in part. What
the kit claims holds on the data: the 240 entries and 35 pins, every
claim of `our_values`, and the rows its two `follows` copy, as ADR-042
and the report now say. One blocking finding remains: with an `of` that
leaves out the subject, a `follows` copies a record of another subject
chosen by `of.where`, and ASEQ, which differs everywhere, lets it explain
a regression of our build (F7, plant C: six screening records flagged as
baseline pass with one line). The fix is one rule the kit's entries
already meet. N17 can follow. The signature, when given, covers the
code, the kit and the ADR; the report's `<<...>>` sections and the gate's
run come in a later pass.

## Pass 5 (1d3dd6f)

Reviewer: a fresh-context agent, 2026-12-08. Subject: the answer to pass
4, `git diff 510e2ed 1d3dd6f` (8 files, 325 insertions, 58 deletions).
`1d3dd6f` is the head of `track/pvkit`, and the worktree was clean at it
when I read it. File and line numbers are those of `1d3dd6f`.
docs/reports/real-6.md is a draft: its `<<...>>` sections wait for the
gate run and are not judged.

### Scope and method

Read in full: passes 1 to 4; the diff; in src/specfirst/reproduce.py the
module's docstring, `KEYS`, `compare`, `Entry`, `load_exceptions`,
`_prove`, `_follows_problems`, `_copy_problems`, `_grounded`,
`_ground_problems`, `_shared_problems`, `explain` and `check`;
gold/exceptions.yaml; P13 and `heads` of
tests/reproduce/test_reproduce_pharmaverse.py; the changed unit test;
ADR-042 decision 7; the changed parts of docs/reports/real-6.md (and its
"What the checks do not cover"), docs/state/real.md and lesson 127. The
executor's harness (sim_cases.py) was read; my scripts load the test
module as it does and call its cases with a `Pv` made of the saved
tables.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory, and
every planted entry was loaded from YAML text by `load_exceptions`.

```text
$ git diff --stat 510e2ed 1d3dd6f
8 files changed, 325 insertions(+), 58 deletions(-)
$ git diff --stat 510e2ed 1d3dd6f -- PLAN.md standard/ third_party/ env/ kits/
(nothing)
$ each of the 8 files at 1d3dd6f: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 8)
$ python -m specfirst.lessons --against origin/main
lessons: 127 rows, numbered 1 to 127, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py src/specfirst/gates.py <the two test files>
All checks passed!
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py -rs
44 passed in 14.07s

$ python: the saved tables, the kit's entries, the cases of the test module
check: ok True; entries 240; pins 35
P8-relabel, P9-input, P10-ours, P11-loop, P12-equal, P13-follows: as asserted
our_values: 11 of 11, 52 of 52, 2449 of 2449, 4310 of 4310, 23764 of 23764,
  265 of 265, 4511 of 4511, 32092 of 32092
P13, the subject rule cut out of _follows_problems: fails at line 325 (by SEX)
P13, _copy_problems a no-op: fails at line 389 (F6, B): no problem

$ python: facts of the saved tables
KEYS[0]: ADSL USUBJID, ADAE USUBJID, ADVS USUBJID (check compares with KEYS)
ASEQ twice within a subject: the reference 0, ours 0
of the differing cells of a possible cause, missing on one side: ADAE ASTDT,
  ASTDTF, ASTDY ours 11 of 11, TRTEMFL the reference's 11 of 11; ADVS
  ANL01FL the reference's 8821 of 8821; ADSL EOSDT the reference's 52 of 52
ADVS.PARAM differs on 8771 cells: every matched PULSE row (the relabel)

$ python: plant D, our ABLFL Y on the PULSE records of weeks 4 to 26 for
  which each side finds one record by the `of` below
the kit's entries: ADVS.ABLFL: 3887 of 31722 cells differ: ...
plus, loaded from YAML:
  {variable: ABLFL, class: form, proof: {kind: follows, cause: PARAM,
   where: [{column: PARAMCD, equals: PULSE}, {column: DTYPE, missing: true},
           {column: AVISIT, in: [Week 4, Week 6, Week 8, Week 12, Week 16,
                                 Week 20, Week 24, Week 26]}],
   of: {by: [USUBJID, PARAMCD, ATPTN],
        where: [{column: AVISIT, in: [Baseline, Week 2]},
                {column: ANL01FL, equals: "Y"}]}}}
  ok True; share 3887 (226 subjects); the record named: the reference's
  Week 2 record (ABLFL missing on both sides) on 3887, ours the baseline
  record (ABLFL Y on both sides) on 3887; the same row on both sides 0
the same, `where` also USUBJID 01-701-1015, six records planted (815 at
  weeks 4 to 20): ok True
controls: of.where AVISIT only: "3863 cells of the reference name several
  records"; ANL01FL only, or none: several on both sides; cause ASEQ:
  "no other record" on both sides
our_values on the planted build: every claim holds on every row it is about

$ python: plant E, our collected PULSE record that the reference's
  end-of-treatment record repeats, where ours repeats another, given the
  ADY and VISIT of our end-of-treatment record (528 records, 176
  subjects; e.g. 01-701-1015, PULSE 815, Week 12: ADY 84 -> 182, VISIT
  WEEK 12 -> WEEK 26; the reference's end-of-treatment record: 84, WEEK 12)
rows matched after the plant 31722 (ADY and VISIT are no part of a key)
the kit's entries: adam.ADVS[4].ADY: 528 differing cells not selected: ...,
  and the same of VISIT
plus, loaded from YAML:
  {variables: [ADY, VISIT], class: form, proof: {kind: follows, cause: PARAM,
   where: [{column: PARAMCD, equals: PULSE}, {column: DTYPE, missing: true}],
   of: {by: [USUBJID, PARAMCD, ATPTN], where: [{column: DTYPE, equals: LOV}]}}}
  ok True; share 528 each; the same row named on both sides on 528

$ python: the rules proposed under F8, in memory (of.by and of.where keys
  only; without the cause, of finds more than one record on each side)
the kit: ok True; its two follows read USUBJID, PARAMCD, ATPTN and DTYPE,
  and without VSSEQ find at least 6 records for each row on each side
plant E plus its entry: "without the cause, 'of' finds at most one record"
  (528 cells, both sides), ADY and VISIT
plant D plus its entry: "'of' reads AVISIT, ANL01FL, not a key"; without
  the cause `of` finds the same one record (PARAM: one value per PARAMCD)

$ python: rows only one side has, as the records copied
the reference: 567 end-of-treatment rows of MAP only it has (and averages,
  MAP, BMI, BSA); ours: 370 end-of-treatment rows only ours has; no
  subject has rows of both kinds: no pair found
```

What holds, checked against the code and the data. The kit passes with
its 240 entries and 35 pins; P8 to P13 and `our_values` hold on the
saved tables as the tests assert, and each of the two rules a pass of
review added is planted: P13 fails without the subject rule and without
the copy check. The first key is USUBJID in all three datasets, and
`check` compares by `KEYS` (reproduce.py:99-103, 1189). ASCII, LF, no
data in git; PLAN.md, standard/, third_party/, env/ and the kit
untouched by the commit; lessons numbered after main.

### Findings

#### Pass 4's findings

- F7: closed for what it named. `_follows_problems` refuses an `of.by`
  without `diff.keys[0]` (reproduce.py:662-665) after the parse, the cause
  and the variable's own columns and before any row is read, and a
  problem fails the entry and makes `_copy_problems` and
  `_ground_problems` skip it (814, 838). A record found shares the row's
  USUBJID on its side, and a matched row's USUBJID is a key, the same on
  both sides, so the record copied is one of the row's own subject. In
  ADSL a `follows` can no longer hold (one row per subject), and on these
  tables none can in ADAE (each possible cause is missing on one side,
  above). ASEQ is unique within a subject on both sides, so plant C with
  the subject finds no other record. P13 plants the donor, SEX and SITEID
  forms and each fails with that one problem; the unit test asserts the
  rule's message. Not refused at load: N18. But the record copied may
  still be one the cause does not pick: F8.
- N17: closed: the long line of decision 12 and the short ones of
  decision 7 are rewrapped (ADR-042.md:187-198, 357-359).

#### F8. The record a `follows` copies need not be the one its cause names: PARAM, which names no record, explains a regression within one subject

`_follows_problems` (reproduce.py:675-693) groups each side's rows by
`of.by` and the cause and filters them by `of.where`, each read on that
side's own values (679-680), and takes the one other row it finds.
Nothing asks that the cause be what picks that row, nor that `of.by` and
`of.where` read the same values on both sides. ADVS.PARAM differs on
every PULSE row (the case of the unit, a relabel of class `form`,
exceptions.yaml:311-314) and has one value per parameter, so as a cause
it adds nothing to an `of.by` that holds PARAMCD: `of` alone names the
record, and F7's rule ties it to the row's subject, not to the cause.
Two ways, each shown on the saved tables with one entry loaded from YAML
(plants D and E above):

- D, conditions on columns that differ between the sides. `of.where`
  [AVISIT in [Baseline, Week 2], ANL01FL equals Y] finds on the
  reference's side its Week 2 record (its baseline has ANL01FL missing,
  and its "Week 2" is our "WEEK 2", exceptions.yaml:238-244) and on ours
  our baseline record (ANL01FL Y, exceptions.yaml:289-294). Our ABLFL set
  to Y on 3887 pulse records of weeks 4 to 26 of 226 subjects, a second
  baseline at every visit, passes as `ABLFL follows PARAM` of class
  `form`; so do six records of one subject. Each record copied is a
  matched row whose ABLFL is equal on both sides, the intended form, and
  `our_values` holds on that build, so the gate would pass it.
- E, conditions on keys only and the same row on both sides. `of.where`
  [DTYPE equals LOV] finds the end-of-treatment record of the row's
  subject, parameter and time point. Where ours repeats another record
  than the reference's, that record's ADY and VISIT differ and are pinned
  by the `cells` entry ADVS[4] (exceptions.yaml:216-230), so the copy
  holds. Our collected pulse record that the reference's
  end-of-treatment record repeats, given the study day and visit of ours
  (528 records of 176 subjects), passes as `[ADY, VISIT] follows PARAM`.
  The copy runs backwards: the end-of-treatment record copies the
  collected one, not the reverse.

In both, the entry's class and its proof claim what is false (a
difference of form; a copy of the record the cause names), and the check
cannot see it. The texts claim the same: ADR-042.md:190 and
reproduce.py:49 ("the record the cause names"), real-6.md:157-158 ("a
cause many rows share finds several": PARAM is shared by every pulse
record of a subject, and `of` narrows them to one), real-6.md:282-284
("that the record ours names is the wrong one is its cause's entry's
claim": PARAM's relabel claims nothing of it). It is F5's cause that
differs everywhere in a fourth form: no relation (F5), a relation among
the changed rows (F6), another subject's record (F7), and now a record
the cause does not pick.

It is a hole to close, not the limit of a copy rule: two rules close
both forms and the kit meets them (in memory, above). (1) The cause
picks the record: for each row of the share, `of.by` and `of.where`
without the cause find more than one record on each side (the kit's
find at least six). A cause with one value per group then finds several,
and conditions that name one record alone are refused (D and E). (2)
`of.by` and the columns of `of.where` are keys of the dataset
(`diff.keys`), which are equal on every matched row, so on matched rows
the two sides choose among the same records and only the cause's value
can name another; without it, a cause that does pick could be joined by
a condition read differently on each side, as D's are. Refuse (2) at
load and both in the proof, plant D and E in P13 and in unit tests, and
say the rules in ADR-042 decision 7, the module's docstring and the report
(157-158, 280-286). What then remains is the limit of any per-row copy
rule, to be said under "What the checks do not cover": where the cause
names another record on each side, the check holds the cell to that
record's value; that the variable is in fact copied from it is the
entry's claim. Rows only one side has may still be copied (the ADR says
the kit's are matched records, ADR-042.md:241-242); on these tables no
pair of them can stand for each other (above), but rule (2) leaves them
open: requiring a matched record would close them too.

#### N18. The subject rule is not refused at load

Pass 4 asked for the rule at load and in the proof; it is in the proof
only (reproduce.py:662-665). An entry without the subject loads and
fails when run, so nothing is opened, but `load_exceptions` knows the
dataset and `KEYS` and could refuse it, with F8's rule (2), before a
build.

#### N19. Words

- The unit test's F7 case (tests/unit/test_reproduce.py:725-731) has one
  subject; its comment speaks of "a donor subject chosen by `of.where`",
  which there picks a time point. It tests the rule's message, which is
  enough; the comment should say so.
- docs/state/real.md:381-385 says the record's cell "must be equal or
  explained by an entry that is not `follows`" and leaves out the row
  only one side has, which the code accepts (reproduce.py:803-826).

### Verdict

NOT SIGNED. Pass 4's F7 is closed: `of.by` must name the subject, so a
`follows` copies a record of the row's own subject, the rule runs before
any row is read, P13 fails without it and a unit test asserts its
message; N17 is closed.
What the kit claims holds on the data: the 240 entries and 35 pins,
every claim of `our_values`, and P8 to P13 as asserted. One blocking
finding remains: the record a `follows` copies need not be the one its
cause names. With PARAM, which differs on every pulse row and has one
value per parameter, `of` alone names the record, either by conditions
that read different values on each side (D: 3887 pulse records flagged
as a second baseline pass as `ABLFL follows PARAM`) or by keys and a
record whose cell is pinned (E: 528 collected records given the day and
visit of our end-of-treatment record pass as `[ADY, VISIT] follows
PARAM`). Two rules close it, and the kit's entries already meet them
(F8). N18 and N19 can follow. The signature, when given, covers the
code, the kit and the ADR; the report's `<<...>>` sections and the
gate's run come in a later pass.

## Pass 6 (b9a644d)

Reviewer: a fresh-context agent, 2026-12-08. Subject: the answer to pass
5, `git diff 1d3dd6f b9a644d` (9 files, 444 insertions, 55 deletions; 247
of the insertions are pass 5's text in this file). `b9a644d` is the head
of `track/pvkit`, and the worktree was clean at it when I read it. File
and line numbers are those of `b9a644d`. docs/reports/real-6.md is a
draft: its `<<...>>` sections wait for the gate run and are not judged.

### Scope and method

Read in full: passes 1 to 5; the diff; in src/specfirst/reproduce.py the
module's docstring, `KEYS`, `rows_of`, `compare`, `Entry`,
`_proof_problem`, `load_exceptions`, `_prove`, `_of_problem`,
`_follows_problems`, `_relabel_problems`, `_copy_problems`, `_grounded`,
`_ground_problems` and `explain`; gold/exceptions.yaml (its header and
the entries of ADVS); P13 of tests/reproduce/test_reproduce_pharmaverse.py;
the changed unit tests; ADR-042 decision 7; the changed parts of
docs/reports/real-6.md and its "What the checks do not cover"; the
changed lines of docs/state/real.md; lesson 128; admiral 1.5.0's
inst/templates/ad_advs.R L125-L290 in the cache. The executor's harness
(sim_cases.py) was read and run as it is; my scripts load the test module
the same way and call its cases with a `Pv` made of the saved tables.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory,
every planted entry was loaded from YAML text by `load_exceptions`, and
"in memory" below means a function of `reproduce` replaced for the run.

```text
$ git diff --stat 1d3dd6f b9a644d
9 files changed, 444 insertions(+), 55 deletions(-)
$ git diff --stat 1d3dd6f b9a644d -- PLAN.md standard/ third_party/ env/ \
    kits/pharmaverse-generic/kit.yaml kits/pharmaverse-generic/gold/decisions
(nothing)
$ git diff da974f5 b9a644d -- PLAN.md      (da974f5: origin/main, the merge base)
the row D of 6.1 and three rows of Appendix A
$ git diff --stat da974f5 b9a644d -- standard/
standard/BACKLOG.yaml only
$ each of the 9 files at b9a644d: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 9); no data file among them
$ python -m specfirst.lessons --against origin/main
lessons: 128 rows, numbered 1 to 128, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py src/specfirst/gates.py <the two test files>
All checks passed!
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py -rs
44 passed in 13.35s

$ python sim_cases.py <worktree> /root/pvkit/dev        (the executor's harness)
check: ok True; 0 problems; entries 240; pins 35
P8-relabel, P9-input, P10-ours, P11-loop, P12-equal, P13-follows: as asserted
our_values: 11 of 11, 52 of 52, 2449 of 2449, 4310 of 4310, 23764 of 23764,
  265 of 265, 4511 of 4511, 32092 of 32092

$ python: P13-follows with each new rule taken out, in memory
the keys rule of _of_problem out: stops at test_reproduce_pharmaverse.py:441
  (plant D): D is refused all the same, "6 cells of the reference find their
  record by 'of' alone, not by PARAM", and of our build
the "by 'of' alone" problems dropped: stops at 322 (pass 4's D2, whose assert
  now names them too)
the same, dropped for plant E's two entries only: stops at 470, no problem
  (plant E passes)

$ python: pass 5's plant E (528 collected PULSE records of 176 subjects that the
  reference's end-of-treatment record repeats, given the ADY and VISIT of ours)
pass 5's entry ([ADY, VISIT] follows PARAM, of.by [USUBJID, PARAMCD, ATPTN],
  of.where DTYPE LOV): "528 cells of the reference find their record by 'of'
  alone, not by PARAM", and of our build, ADY and VISIT
plant E', the same build; the entry with PARAMCD moved out of `of.by`:
  {variables: [ADY, VISIT], class: form, proof: {kind: follows, cause: PARAM,
   where: [{column: PARAMCD, equals: PULSE}, {column: DTYPE, missing: true}],
   of: {by: [USUBJID, ATPTN], where: [{column: DTYPE, equals: LOV}]}}}
  ok True; share 528 each; the same row copied on both sides on 528 of 528
  e.g. 01-701-1015, PULSE 815, VSSEQ 71, ADT 2014-03-26: ours ADY 84 -> 182,
  VISIT WEEK 12 -> WEEK 26 (the reference's 84, WEEK 12; ADT unchanged)
our_values on the E' build: every claim holds on every row it is about
end-of-treatment records of a subject and time point with a pulse one: the
  reference 4 (567 of 567), ours 3 (672 of 672)
rows only the reference has: AVERAGE 20060, ATPTN missing on all; MAP, BMI and
  BSA without DTYPE 12305, their end-of-treatment rows 945

$ python: plant D'', pass 5's plant D (our ABLFL Y on 3887 PULSE records of weeks
  4 to 26, 226 subjects) with PARAMCD moved out of `of.by`:
  {variable: ABLFL, class: form, proof: {kind: follows, cause: PARAM,
   where: [{column: PARAMCD, equals: PULSE}, {column: DTYPE, missing: true},
           {column: AVISIT, in: [Week 4, ..., Week 26]}],
   of: {by: [USUBJID, ATPTN], where: [{column: AVISIT, in: [Baseline, Week 2]},
                                      {column: ANL01FL, equals: "Y"}]}}}
b9a644d: refused at load, "'of' reads AVISIT, ANL01FL, not a key of ADVS"
the keys rule out, in memory: ok True; share 3887; the same row on both sides 0

$ python: the rule proposed under F9, in memory (on every cell of the share, the
  row copied on the reference's side is not the row copied on ours)
the kit: ok True; ADVS[5] AVAL and ADVS[10] CHG: the same row on both sides
  0 of 1726 each
plant E': "528 cells copy the same record on both sides", ADY and VISIT
plant D'' with the keys rule out: ok True (the keys rule is still needed)
the unit test's fixture of a copy of a pinned cell (test_reproduce.py:724-729):
  ok at b9a644d; under the rule, "1 cells copy the same record on both sides"
```

What holds, checked against the code and the data. The kit passes with
its 240 entries and 35 pins; P8 to P13 and `our_values` hold on the
saved tables as the tests assert. `_of_problem` (reproduce.py:652-666)
runs when gold/exceptions.yaml is read (505-510) and again in the proof
(683-685), so D's entry written in the file does not load. The "by
'of' alone" rule (698-709, 719-721) counts, on each side, the records
`of` finds without the cause, rows only that side has included, and
needs two besides the row. The kit's two `follows` meet both rules. The admiral template
justifies them: ad_advs.R L250-L261 (`derive_extreme_records` by
subject, parameter and time point, `filter_add` with `is.na(DTYPE)`)
adds a copy of the last collected record that qualifies and sets only
AVISIT, AVISITN and DTYPE, so its VSSEQ, AVAL and CHG (derived before,
L218-L223) are that record's, and VSSEQ, unique within a subject, names
it; ours holds the same (`ours-stated`, 2449 of 2449). ASCII, LF, no
data in git; PLAN.md changed in the approved rows only, standard/ in
BACKLOG.yaml only, no frozen version touched; lessons numbered after
main.

### Findings

#### Pass 5's findings

- F8: closed for the two forms it named. D is refused at load ("'of'
  reads AVISIT, ANL01FL, not a key of ADVS"), E in the proof ("528 cells
  of the reference find their record by 'of' alone, not by PARAM", and
  of our build). P13 plants both, and E tests its rule: with that rule
  dropped for E's entries, P13 stops at test_reproduce_pharmaverse.py:470
  with no problem. D does not test its rule: with the keys rule out, D
  is still refused, by the other rule, and P13 stops at 441 only on the
  message (N20). Not closed for a cause that stands for a key: F9.
- N18: closed. The rules on `of` run when the file is read, and the unit
  tests assert it (test_reproduce.py:637-641, 736-748). `_RECORD`, a key
  that is no column, passes at load and is refused when run
  (test_reproduce.py:642-644); see N22.
- N19: closed. The unit test's F7 case names no donor, and
  docs/state/real.md:381-386 names the row only one side has.

#### F9. A cause that stands for a key picks what the key would: PARAM by USUBJID and ATPTN explains pass 5's plant E again

The rule of F8 (reproduce.py:698-709) asks that `of`, without the
cause, find two records or more besides the row, and that the cause pick
one. It does not ask that the cause pick by anything a key would not.
PARAM has one value per PARAMCD on each side (it differs from the
reference only by the case of the pulse unit, the relabel at
exceptions.yaml:311-315). So an entry that moves PARAMCD from `of.by`
into the cause meets the rule and copies the record that `of` with
PARAMCD would have found alone. Nothing compares the row copied on the
reference's side with the row copied on ours. Where they are one row,
the cell differs only because that row's cell differs, and
`_copy_problems` (830-853) accepts a copy of a cell that any entry other
than a `follows` explains, a pinned `cells` included.

Shown on the saved tables (plant E' above). Pass 5's plant E gives 528
collected pulse records of 176 subjects, those the reference's
end-of-treatment record repeats, the study day and visit of our
end-of-treatment record. It passes with pass 5's entry once PARAMCD
leaves `of.by`. `of` (USUBJID and ATPTN; DTYPE LOV) finds the
end-of-treatment records of the subject at the time point, one per
parameter (four on the reference's side, with MAP; three on ours), and
PARAM picks the pulse one: the same row on both sides on 528 of 528. That row's ADY and VISIT are pinned by ADVS[4]
(exceptions.yaml:217-231), and PARAM's cell is explained by its relabel
of class `form`, the class of the entry. `ours-stated` holds on that
build, so the gate would pass it.

What the proof claims is false. ADY and VISIT of a collected record are
not copies of the end-of-treatment record: the template copies the other
way (ad_advs.R L250-L261). And `form` calls a change of content (day 84
to 182, WEEK 12 to WEEK 26, the date unchanged) a difference of form.
This is F8's E with the key moved into the cause; pass 5's "a cause with
one value per group then finds several" was meant to refuse that cause.
The texts claim more than the check:

- ADR-042.md:192-193 and 250-254 ("picked by keys and the cause");
- 255-257 ("What remains is a limit of any copy rule");
- reproduce.py:49-51, lesson 128 and real-6.md:224-231.

On the brief's calibration: "a `follows` that copies, by keys and a
cause that picks among several, a record whose value is equal or
otherwise explained" is the intended mechanism. E' meets those words.
But its cause picks nothing a key does not, and both sides copy one
record. A rule on the code closes it at no cost to the kit, so by the
brief's own test I count it blocking.

Fix: the cause names another record. On every cell of the share, the row
copied on the reference's side is not the row copied on ours (rows
compared by their keys). Where both sides copy one record, the cause's
difference changed nothing in which record is copied, so it cannot be
why the cell differs: the cell differs because that record's cell does,
and that is a claim for an entry of the row's own (a pinned `cells`). In
memory (above) the kit passes, its two `follows` copying another row on
each side on 1726 of 1726 cells each, and E' fails. Pass 5's E and pass
3's A and B are same-row cases too. The unit test that accepts a copy of
a pinned cell (test_reproduce.py:724-729) is a same-row case and must
take another form: a copy of another row on each side. Plant E' in P13
and in a unit test, and say the rule in ADR-042 decision 7, the module's
docstring and the report.

With that rule I found no false `follows` on these tables:

- a relabelled cause (AVISIT, AVISITN, PARAM, AGEGR1) groups the matched
  rows alike on both sides, so it copies the same row or none; the
  values ours gives where the reference has none (AMBUL ECG 6,
  RETRIEVAL 201, a screening baseline 0) are no value of a map;
- ASEQ is unique within a subject on both sides;
- a cause whose differing cells are missing on one side (ANL01FL, CHG of
  ADVS[9], the ADAE dates and TRTEMFL, EOSDT) names nothing on that
  side;
- in ADSL a record of the row's subject is the row itself;
- what is left is the end-of-treatment cells: VSSEQ, ADT, ADY, VISIT
  and VISITNUM of ADVS[4], and AVAL and CHG that follow VSSEQ there.
  That is the kit's own relation: each side copies the record it
  repeats, which holds of every variable the template copies and fails
  on the reference's side for one it sets.

What remains after it is the limit ADR-042 now states. The keys rule
stays needed: D'' (above) passes without it, the proposed rule included.

#### N20. P13's plant D does not show that the keys rule is needed

With the keys rule out, D is refused by the "by 'of' alone" rule, and
P13 fails only because the message differs (above). D'' (D with PARAMCD
moved out of `of.by`) is refused by the keys rule alone: it passes with
the rule out, with the rule F9 proposes as well. Plant D'' in P13 (and
keep D, or let it assert both messages), so that the keys rule has a
plant only it catches (rule R5).

#### N21. What a `follows` shows, in the report, the ADR and the module

- real-6.md:304-307, "What the checks do not cover", still says that a
  `follows` "shows that a cell is a copy of the record its cause names".
  That is the opposite of the limit at real-6.md:229-231 and
  ADR-042.md:255-257; pass 5 asked for the limit in this section.
- real-6.md:157-158: "a cause many rows share finds several" (PARAM,
  shared by every pulse record of a subject, finds one in E').
- reproduce.py:46 and ADR-042.md:187 define the proof as "the cell is a
  copy"; with the limit stated, say that the cell is held to the value
  of the record copied.
- ADR-042.md:193 breaks the sentence at 28 columns.

#### N22. The kit's two `follows` carry no source; `_RECORD` at load

- exceptions.yaml:232-236 and 272-276 have no `sources`, and
  ADR-042.md:257 rests the limit on "the entry's comment and its
  source". The comment (212-216) and the source of ADVS[4] (L250-L261)
  justify them (What holds). Give each its own: L250-L261, and L218-L223
  for CHG.
- `_of_problem` takes `KEYS[dataset]`, so `_RECORD`, a key made from
  the row and no column, passes at load and is refused only when run.
  Give `load_exceptions` the keys less `DERIVED`; ADR-042's "keys only"
  means USUBJID, PARAMCD, DTYPE and ATPTN in ADVS.

#### N23. A copy of a row only one side has

`_copy_problems` (reproduce.py:846-848) accepts any copy of a row only
its side has, and the "by 'of' alone" rule counts such rows. The kit's
records copied are matched ones (ADR-042.md:243-244). On these tables I
found no pair to stand for each other: every collected record of a
parameter we build is matched; the reference's averages have no time
point (ATPTN missing on 20060 of 20060) and its rows of MAP, BMI and BSA
are parameters ours lacks; and no subject has end-of-treatment rows only
the reference has and rows only ours has (pass 5). Requiring a matched
record would close it at no cost to the kit (pass 5 said so).

### Verdict

NOT SIGNED. Pass 5's F8 is closed for the two forms it named. `of`
reads keys only (checked at load and in the proof) and must find
several records without the cause (in the proof); plant E fails without
the second, and the kit's entries meet both. N18 and N19 are closed. What the kit
claims holds on the data: the 240 entries and 35 pins, every claim of
`our_values`, P8 to P13 as asserted, and the admiral template's lines for
its two `follows`. One blocking finding remains (F9). A cause that stands
for a key meets the new rule: PARAM, one value per parameter, with
PARAMCD moved out of `of.by`, picks the end-of-treatment record that the
key would, the same row on both sides. So pass 5's plant E (528
collected pulse records given that record's day and visit) passes as
`[ADY, VISIT] follows PARAM` of class `form`. One rule closes it: the
two sides copy different records. The kit's entries meet it (1726 of
1726 each). N20 to N23 can follow. The signature, when given, covers the
code, the kit and the ADR; the report's `<<...>>` sections and the gate's
run come in a later pass.

## Pass 7 (c9a1520)

Reviewer: a fresh-context agent, 2026-12-08. Subject: the answer to pass
6, `git diff b9a644d c9a1520` (10 files, 578 insertions, 678 deletions;
286 of the insertions are pass 6's text in this file). `c9a1520` is the
head of `track/pvkit`, and the worktree was clean at it when I read it.
File and line numbers are those of `c9a1520`. docs/reports/real-6.md is a
draft: its `<<...>>` sections wait for the gate run and are not judged.

### Scope and method

Read in full: passes 1 to 6; the diff; src/specfirst/reproduce.py;
gold/exceptions.yaml; P9, P11-copies, P13-eot and `our_values` of
tests/reproduce/test_reproduce_pharmaverse.py; the new unit test and the
unit test of `input`; ADR-042 decisions 7, 8 and 12; the changed parts
of docs/reports/real-6.md and its "What the checks do not cover"; the
changed lines of docs/state/real.md; lesson 129; kit.yaml's folders;
admiral 1.5.0's inst/templates/ad_advs.R L125-L290 in the cache, and its
ADY line (L79). The executor's harness (sim_cases.py) was read and run
as it is. `b9a644d`'s src/specfirst/reproduce.py and gold/exceptions.yaml,
taken from git into my scratch folder, were loaded beside the worktree's
code, to run entries on the code they were written for.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory, and
every planted entry was loaded from YAML text by `load_exceptions` and
pinned as a writer pins it (its `ours` set to the digest the check
reports on the planted build).

```text
$ git diff --stat b9a644d c9a1520
10 files changed, 578 insertions(+), 678 deletions(-)
$ git diff --stat b9a644d c9a1520 -- PLAN.md standard/ third_party/ env/ \
    kits/pharmaverse-generic/kit.yaml kits/pharmaverse-generic/gold/decisions
(nothing)
$ each of the 10 files at c9a1520: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 10); no data file among them
$ python -m specfirst.lessons --against origin/main
lessons: 129 rows, numbered 1 to 129, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py src/specfirst/gates.py <the two test files>
All checks passed!
$ ruff check --preview --select E225,E303 (not the project's rule set), the same files
reproduce.py:615 too many blank lines (6); reproduce.py:700 (8); test_reproduce.py:387 E225
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py -rs
42 passed in 15.62s
$ search of src/ and tests/ for follows, _copy_problems, _grounded, _of_problem, of.by
the refusal's plants only (test_reproduce_pharmaverse.py:360-369, test_reproduce.py:562-565)

$ python sim_cases.py <worktree> /root/pvkit/dev        (the executor's harness)
check: ok True; 0 problems; entries 240; pins 37
P8-relabel, P9-input, P10-ours, P11-copies, P12-equal, P13-eot: as asserted
P11-copies: BASE 40, SAFFL 5 and 2, ADY 63 (ADVS[4]), ABLFL 6 and 6, ADY and VISIT 528 each
our_values: 11 of 11, 52 of 52, 2449 of 2449 (ours), 2079 of 2079 (the reference's),
  4310 of 4310, 23764 of 23764, 265 of 265, 4511 of 4511, 32092 of 32092

$ python: facts of the saved tables
pins 37 in 16 entries, each the digest the tables give
ADVS[5] AVAL: share 1726 = the differing AVAL cells of the end-of-treatment rows (1726 of
  2079), all inside ADVS[4].VSSEQ's 1931; ADVS[10] CHG 1726, the same; ADVS[9] CHG 4320
end-of-treatment cells not exactly equal: AVAL 1726, CHG 1726; of them within 1e-10: 0;
  NaN 0; missing on one side only 0
matched end-of-treatment rows with VSSEQ equal: 148; AVAL, CHG, ADT, ADY, VISIT and
  VISITNUM differ on none of them
end-of-treatment rows: ours 2449, all with VSSEQ; the reference's 3024, 2079 with VSSEQ
  (all matched), 945 without (MAP 567, BMI 189, BSA 189)
collected records by (USUBJID, PARAMCD, ATPTN, VSSEQ): 29643 distinct of 29643 on each
  side; each end-of-treatment row with VSSEQ names one, a matched one (2449; 2079)

$ python: plants on the AVAL and CHG entries
AVAL + 1 on 5 equal end-of-treatment cells:
  adam.ADVS[5]: our values in its 1731 cells are not those pinned
AVAL of 5 cells of its share set to the reference's: ... its 1721 cells are not those pinned
AVAL of two cells of its share swapped: ... its 1726 cells are not those pinned
AVAL + 1e-12 on 3 equal end-of-treatment cells: adam.ADVS[5]: 3 selected cells are equal
CHG + 1 on 5 equal end-of-treatment cells: adam.ADVS[10]: ... its 1731 cells are not those
  pinned
CHG + 1 on 5 collected cells: ADVS.CHG: 5 differing cells no entry selects

$ python: b9a644d's reproduce.py and exceptions.yaml from git, the same tables
the kit at b9a644d: ok True
pass 6's E' build plus pass 6's E' entry ([ADY, VISIT] follows PARAM): ok True
the same entry at c9a1520: refused, "adam.ADVS[0]: proof.kind must be one of not_built,
  not_reference, rows, cells, blank, relabel, input"

$ python: builds of P11-copies, and one more, each plus `input` entries loaded from YAML
BASE + 1 on 40 records (pass 2's D1): the kit's entries: ADVS.BASE: 40 of 31722 cells differ
  plus {variable: BASE, class: input, proof: {kind: input, from: advs.BASE,
        by: [USUBJID, PARAMCD, DTYPE, ATPTN, VSSEQ, ADT, VISITNUM, AVISIT]}}: ok True; 40
SAFFL flipped for our first 5 subjects, none a screen failure (pass 2's D2):
  the kit's entries: ADSL.SAFFL: 5 of 306 cells differ
  plus {variable: SAFFL, class: input, proof: {kind: input, from: admiral_adsl.SAFFL,
        by: [USUBJID]}}: ok True; 5. The same with from adsl.SAFFL: ok True
E', 528 collected pulse records given the ADY and VISIT of our end-of-treatment record
  (pass 5's E, pass 6's E'): adam.ADVS[4].ADY, .VISIT: 528 differing cells not selected
  plus {variable: VISIT, class: input, proof: {kind: input,
        where: [{column: DTYPE, missing: true}], from: vs.VISIT, by: [USUBJID, VSSEQ]}}
  and the same of ADY from vs.VSDY (the reference's ADY is VSDY on 528 of 528):
  ok True; shares 528 and 528. From advs.ADY and advs.VISIT by the eight columns: ok True
our ADVS.TRTA of 01-701-1015, 163 rows, Placebo -> Xanomeline High Dose (admiral_adsl's
  and our ADSL's TRT01A are both Placebo): ADVS.TRTA: 163 of 31722 cells differ
  plus {variable: TRTA, class: input, proof: {kind: input, from: admiral_adsl.TRT01A,
        by: [USUBJID]}}: ok True; 163
each of the above on b9a644d's code with its entries: the same, ok True
our_values (ours-stated) on each build, its input entries pinned: SAFFL, E' and TRTA 9 of 9
  claims hold; BASE + 1: ADVS[9] "CHG is AVAL - BASE" 23733 of 23764 (31 of the 40 rows
  have CHG), the other 8 hold

$ python: two more
E' plus two cells entries of class form, `where` DTYPE missing, `absent` by
  [USUBJID, PARAMCD, ATPTN, VSSEQ, <the variable>] (where DTYPE missing): ok True; 528, 528
SEX of our ADSL with M and F swapped (306 cells), plus {variable: SEX, class: form,
  proof: {kind: relabel, map: {M: F, F: M}}}: ok True; 306
```

What holds, checked against the code and the data. The kit passes with
its 240 entries and 37 pins in 16 entries (35 in 14 before, and the two
pins of AVAL and CHG); P8 to P13 and `our_values` hold on the saved
tables as the tests assert, and the unit tests pass (42: three tests of
`follows` out, one in). The removal is complete in code and tests: no
function, field, name or message of `follows` is left in src/ or tests/
but the refusal's plants, and the gate requires P11-copies and P13-eot
(gates.py:640-644). ASCII, LF, no data in git; PLAN.md, standard/,
third_party/, env/, kit.yaml and the gold decisions untouched by the
commit, so PLAN.md stays inside the rows approved and no frozen version
moves; lessons numbered after main.

The new entries select what they say, exactly. A matched
end-of-treatment row has one end-of-treatment row of its subject,
parameter and time point on the reference's side (its key), the matched
one, so `absent` by those and the value selects the rows whose value is
not exactly the reference's: AVAL 1726 and CHG 1726 of 2079, each the
set of differing cells there, inside VSSEQ's 1931. The tuple test is
exact where the comparison allows 1e-10; a cell apart by less is
selected and does not differ, and fails as "selected cells are equal"
(planted above): the gap fails closed. Missing values meet as None on
both sides; there is no NaN. The pins hold whatever moves on those rows:
the digest covers the keys of the share as well as the values, so a
value of ours that comes to differ, or comes to equal the reference's,
changes the share and fails the pin; a swap changes the values; a change
off the end-of-treatment rows is selected by no entry (all planted
above). A new version of the data changes the share, and the pin then
fails until the entry is written again, as decision 7 says.

The comment (exceptions.yaml:208-213) and the sources (236, 279) are
true to the template: ad_advs.R L250-L261 (`derive_extreme_records` by
subject, parameter and time point, the last record with 4 < AVISITN <=
13, ANL01FL Y and DTYPE missing) adds a copy of that record and sets
only AVISIT, AVISITN and DTYPE, so its VSSEQ, ADT, ADY (L79), VISIT,
VISITNUM, AVAL and CHG (L218-L223, AVISITN > 0) are the record's. On the
148 matched end-of-treatment rows whose VSSEQ is equal, none of those
differs, as the comment says.

The reference's claim of `ours-stated` is true and not empty: each of
the reference's 2079 end-of-treatment rows of a collected value (its
other 945 are MAP, BMI and BSA, without VSSEQ) names one collected
record by subject, parameter, time point and VSSEQ, a matched one (the
29643 collected records are distinct by those four on each side), and
holds its six values. It is a statement about the pinned reference, so
it moves only with a new reference; with ours it carries the comment's
"on each side". P13-eot plants it: the reference's AVAL + 1 on ten such
rows gives 2069 of 2079. Our side's claim now reads only rows with
VSSEQ; ours has no end-of-treatment row without it, and one would be
pinned (selected by ADVS[4], or a row only ours has).

P11-copies: each build fails on the kit's own entries with the problems
asserted, and the `follows` entry is refused. On `b9a644d`, of
the attacking entries only pass 6's E' still passed (above); the others
were refused there by the rules passes 3 to 6 added (P13-follows
asserted each), and each had passed on the code of the pass that found
it.

### Findings

#### Pass 6's findings

- F9: closed, by taking the proof out. `follows` is no kind of `PROOFS`
  (reproduce.py:111), so an entry of it is refused when the file is read
  ("proof.kind must be one of ...", 441-442); `_follows_problems`,
  `_of_problem`, `_copy_problems`, `_grounded`, `_ground_problems`,
  `Entry.of` and `Explained.named` are gone. Pass 6's E' entry passes at
  `b9a644d` and is refused at `c9a1520`. The kit's two former `follows`
  are `cells` entries, pinned, with their sources; their selection is
  exact and fails closed, and P13-eot plants both pins and the
  reference's claim (What holds). But the build of E' passes again,
  through another proof: F10.
- N20 and N23 were rules of `follows` and go with it, as does the
  second half of N22 (`_RECORD` at load). N22's sources: closed
  (exceptions.yaml:236 and 279: L250-L261, and L218-L223 for CHG). N21:
  closed in ADR-042 decision 7 and the module's docstring
  (reproduce.py:59-61); the report still says it in one place (N24).

#### F10. `input` holds the reference to any table's column, the compared reference included, and ours only to "not that value": one line explains a regression, P11-copies' builds included

`_input_problems` (reproduce.py:726-751) asks, on each cell of the
share, that the reference's value be that of the column `from` joined by
`by`, and that ours not be. The tables `from` may name are all those
`check` hands to `explain` (reproduce.py:1040, `{**sdtm, **reference}`):
the six SDTM tables our build reads, admiral_adsl, and pharmaverseadam's
adsl, adae and advs, the very datasets compared. Nothing asks that
`from` be another table than the reference explained, or an input our
build does not read, or that our cell be the value of our own input. An
`input` entry is not held to "no equal cell selected" either (only
`cells` is, reproduce.py:586-588), so one without `where`, or with a
broad one, takes every differing cell of its variable as its share. It
pins ours (`PINNED`), and the pin is written on the wrong build with the
entry, as pass 2 said of F5.

Shown on the saved tables (above), each with one line per variable,
loaded from YAML and pinned, on `c9a1520` and on `b9a644d` alike:

- `from` the compared reference, keyed by its own keys: the reference's
  value is its own, so the proof holds on every differing cell. BASE +
  1 on 40 records passes as `BASE input advs.BASE`; SAFFL flipped for
  five subjects as `SAFFL input adsl.SAFFL`; E' as `ADY input advs.ADY`
  and `VISIT input advs.VISIT`.
- `from` an input both sides read: the reference's value is the
  input's and ours is not, though the inputs agree and the difference is
  ours alone. E', the build `follows` was taken out for, passes as
  `VISIT input vs.VISIT` and `ADY input vs.VSDY`; our ADVS.TRTA of one
  subject changed on 163 rows passes as `TRTA input admiral_adsl.TRT01A`,
  where admiral_adsl and our ADSL give that subject the same TRT01A; the
  five flipped SAFFL pass by admiral_adsl.SAFFL too.

The check `specfirst reproduce` runs (`explain` with the tables of
reproduce.py:1040) passes each of these builds. `ours-stated` holds on
the SAFFL, E' and TRTA builds (9 of 9 claims), so the gate would pass
them; it catches BASE + 1 only through another claim (CHG = AVAL - BASE,
on the 31 of the 40 rows that have CHG). P9-input does not cover it: its
plant fails on the reference's side ("cells of the reference are not
admiral_adsl.SAFFL", test_reproduce_pharmaverse.py:211-218).

What the texts claim is false there. ADR-042.md:185-187 calls the proof
"the reference's value is that of another input's column joined by
keys, and ours is not": with advs, adsl or adae the "other input" is
the reference itself, and vs is read by both builds. kit.yaml:43-45
says admiral's ADSL is what "the proofs of kind `input` read": they
read any table. The class (exceptions.yaml:21-22) is "the template read
another input than ours (admiral_adsl for ADAE and ADVS)": VS is an
input of both, and admiral_adsl and our ADSL agree where TRTA was
changed. And ADR-042.md:243-244 rests the removal on "the reviews'
planted builds fail on them (P11-copies)": they fail on the kit's
entries, and pass with one or two lines of a proof the ADR presents as
a reason.

This is lesson 124's failure in the proof that is left: "A `follows`
asked of its cause only that it differ on the row"; an `input` asks of
ours only that it not be the input's value. It is not new in `c9a1520`
(the same on `b9a644d`); the passes after the first looked at `follows`.
No entry of the kit is of kind `input` (ADR-042.md:354-358), so a fix
costs the kit nothing. Fix, as lesson 129 itself says of a proof with
few uses: take `input` out of `PROOFS` (P9-input and the unit test of
`input`, test_reproduce.py:390-401, then plant its refusal). Or, at
least: `from` names a table of the reference that is no dataset the kit
compares and that our build does not read (here admiral_adsl alone),
refused at load; and ours is held to our own input, the value of our
built ADSL's column of the same name by the same `by`, with the two
inputs differing on the row, so the relation is two-sided and needs no
pin. Plant the three forms above (BASE from advs, VISIT from vs, TRTA
from admiral_adsl with our ADSL agreeing), and say the rule in ADR-042
decision 7 and the module's docstring.

#### N24. What the removal left

- docs/reports/real-6.md:269-271, section "Our values", in the present:
  "`blank` and `relabel` fix ours by the reference's value, and `follows`
  by the record its cause names". There is no `follows`. (The history of
  passes 1 to 5 cites two unit tests that are gone, at 126 and 194; the
  parenthesis at 118-121 covers that.)
- real-6.md:331 runs to 82 columns; ADR-042.md:212 breaks its paragraph
  at 21 columns ("take no pin. A new").
- P13-eot's description says "CHG + 1 where it differs"
  (test_reproduce_pharmaverse.py:38); the case adds 0.123 (399-402).
- reproduce.py keeps six and eight blank lines where the functions were
  (609-614, 692-699), and tests/unit/test_reproduce.py:387 reads
  `rows ={`. The project's ruff passes; its preview rules E303 and E225
  name the three.

#### N25. What a `cells` entry rests on, and a relabel

- With `absent` by the keys and the variable itself, a `cells` entry
  selects exactly the differing cells of any variable under any `where`:
  the exactness of its selection then binds nothing, and the AVAL and
  CHG entries state no reason (rightly: ADR-042 says no proof does). E'
  passes with two such entries of class `form` (above). The reason is
  the comment, which `ours-stated` holds only where a claim has been
  written into `our_values` by hand: a new pinned entry's comment is held
  by nothing until then. Say it under "What the checks do not cover",
  and consider a check that every pinned entry whose comment states our
  values has its claim in `our_values` (the test knows both).
- A relabel shows a one-to-one recoding, not that the codes keep their
  meaning: our SEX with M and F swapped for all 306 subjects passes as
  `form` with `relabel {M: F, F: M}` (above). No rule on the map tells a
  permutation from a recoding without refusing the kit's AVISITN map,
  whose labels 4 and 12 are values of the reference too, and the map is
  in the entry for a reader to see; but the class `form` ("the same
  content in another form") is the writer's word there. Say it beside
  the class.

#### N26. P11-copies tests the removal by its last assert only

Its seven builds fail on the kit's own entries at `b9a644d` as well
(each pass recorded it), with or without `follows` among the proofs;
only the refusal at load (test_reproduce_pharmaverse.py:360-369) fails
if `follows` comes back. That is enough for rule R5. ADR-042.md:243-244
reads as more than it shows (F10).

### Verdict

NOT SIGNED. Pass 6's F9 is closed by taking the proof out: `follows` is
refused at load, no part of it is left in the code or the tests, and the
kit's AVAL and CHG are pinned `cells` whose selection is exact and fails
closed, whose comment and sources are true to the template, and whose
claim `ours-stated` now holds on both sides, the reference's included
(2079 of 2079; P13-eot plants it). What the kit claims holds on the
data: the 240 entries and 37 pins, every claim of `our_values`, and P8
to P13 as asserted. One blocking finding remains: `input`, the proof
left that presents a reason, asks of ours only that it differ from a
column of any table it is given, the compared reference itself
included, so one line explains a regression, P11-copies' builds among
them (F10: E' as `VISIT input vs.VISIT` and `ADY input vs.VSDY`; SAFFL
flipped for five subjects as `SAFFL input admiral_adsl.SAFFL`, or
`adsl.SAFFL`, the reference itself; TRTA of one subject as `TRTA input
admiral_adsl.TRT01A`; each passes the check and `ours-stated`). No
entry of the kit uses it, so taking it out, or holding it to
admiral_adsl and to our own ADSL, costs the kit nothing. N24 to N26 can
follow. The signature, when given, covers the code, the kit and the
ADR; the report's `<<...>>` sections and the gate's run come in a later
pass.

## Pass 8 (67c3e8d)

Reviewer: a fresh-context agent, 2026-12-09. Subject: the answer to pass
7, `git diff c9a1520 67c3e8d` (9 files, 466 insertions, 136 deletions;
332 of the insertions are pass 7's text in this file, committed as the
reviewer wrote it, no earlier line changed). `67c3e8d` is the head of
`track/pvkit`, and the worktree was clean at it when I read it. File and
line numbers are those of `67c3e8d`. docs/reports/real-6.md is a draft:
its `<<...>>` sections wait for the gate run and are not judged.

### Scope and method

Read in full: passes 1 to 7; the diff; src/specfirst/reproduce.py;
gold/exceptions.yaml; tests/reproduce/test_reproduce_pharmaverse.py (P1
to P13 and `our_values`); the changed unit tests and those of the
relabel; ADR-042 decisions 7, 8 and 12; docs/reports/real-6.md as
written; the kit's README.md and the comments of kit.yaml; lesson 130;
the ids of real-6 in gates.py (640-644); the pvkit section of
docs/state/real.md. The executor's harness (sim_cases.py) was read and
run as it is: it reads the saved tables and writes nothing.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory,
every planted entry was loaded from YAML text by `load_exceptions`, and
"in memory" means a function or constant of `reproduce` replaced for the
run.

```text
$ git diff --stat c9a1520 67c3e8d
9 files changed, 466 insertions(+), 136 deletions(-)
$ git diff --stat c9a1520 67c3e8d -- PLAN.md standard/ third_party/ env/ \
    kits/pharmaverse-generic/gold/decisions
(nothing)
$ git diff --stat da974f5 67c3e8d -- PLAN.md standard/   (da974f5: origin/main, the merge base)
PLAN.md: the row D of 6.1 and three rows of Appendix A; standard/BACKLOG.yaml only
$ each of the 9 files at 67c3e8d: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 9); no data file among them
$ python: kit.tracked_data_problems over asciicheck.maintained_files
1402 maintained files, problems []
$ python -m specfirst.lessons --against origin/main
lessons: 130 rows, numbered 1 to 130, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py src/specfirst/gates.py <the two test files>
All checks passed!
$ ruff check --preview --select E303,E225 --output-format concise (not the project's rule set)
src/specfirst/reproduce.py:607:1: too-many-blank-lines: Too many blank lines (6)
src/specfirst/reproduce.py:692:1: too-many-blank-lines: Too many blank lines (8)
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py -rs
41 passed in 8.94s
$ search of src/, tests/, scripts/ and kits/ for InputTables, _input_problems, inputs=,
  `input` as a proof kind, explain or pinned with a third argument
(nothing); `input` is left in CLASSES (reproduce.py:108) and in the refusal's plants

$ python sim_cases.py <worktree> /root/pvkit/dev        (the executor's harness)
check: ok True; 0 problems; entries 240; pins 37
P8-relabel, P9-input, P10-ours, P11-copies, P12-equal, P13-eot: as asserted
our_values: 11 of 11, 52 of 52, 2449 of 2449 (ours), 2079 of 2079 (the reference's),
  4310 of 4310, 23764 of 23764, 265 of 265, 4511 of 4511, 32092 of 32092
$ python: P9-input with "input" put back into rp.PROOFS, in memory
fails at its refusal: "DID NOT RAISE ReproduceError" (as committed, the refusal holds)

$ python: the relabel's one-to-one test, the saved tables
M1, our SEX F -> M for all 179 subjects whose SEX is F (both sides: F 179, M 127):
  the kit's entries: ADSL.SEX: 179 of 306 cells differ
  plus {variable: SEX, class: form, proof: {kind: relabel,
        where: [{column: SEX, equals: F}], map: {F: M}}}: ok True; share 179
  the same without `where`: "the map gives two values one label: it is not a relabel"
M2, our AVISITN of the 2296 records of the reference's Week 6 set to 8, ours for WEEK 8
  (the reference's AVISITN on matched rows -> ours: 0 -> 0, 2 -> 4, 4 -> 5, 6 -> 7,
  8 -> 8, 12 -> 9, ..., 99 -> 9999; missing -> 0, 3.5, 6, 201 or missing)
  the kit's entries: adam.ADVS[7]: 2296 cells differ under the map, ...
  the kit's entries with its AVISITN relabel mapping 6 to 8 and its `where` AVISITN
  in [2, 4, 6, 12, 16, 20, 24, 26, 99] (0 and 8 left out): ok True; the shares of
  AVISITN 17002, 4310 and 265, as the kit's
  the same map with the kit's `where` (AVISITN present): "two values one label"
M3, the same build; the kit's AVISITN relabel as it is but for 6: 8.00000000001, its
  own `where`: ok True
our_values on the M1 and M2 builds: every claim holds on every row it is about
the one-to-one test in memory over the reference values of every matched row and the
  map's keys, labels compared by `same`: the kit ok True (its four relabels); M1, M2
  and M3 "the map gives two values one label": (F, M), (6, 8), (6, 8)

$ python: what load_exceptions accepts in a proof
loaded: {kind: cells, from: admiral_adsl.SAFFL, by: [USUBJID]}; {kind: cells, cause:
  VSSEQ, of: ...}; {kind: cells, map: ...}; {kind: not_built, where: ...};
  {kind: cells, wher: ...}
pass 7's SAFFL flipped for five subjects (admiral_adsl and the reference Y, ours N),
  plus {variable: SAFFL, class: input, proof: {kind: cells, from: admiral_adsl.SAFFL,
  by: [USUBJID], where: [{column: USUBJID, in: <the five>}]}}, pinned: ok True; 5
our ADAE without the 3 records of 01-701-1015, plus {rows: reference, class:
  template_rule, proof: {kind: rows, where: USUBJID 01-701-1015}}: ADAE[7]'s six pins
  fail ("our values in its 1188 cells are not those pinned"); with every pin of ADAE
  written again (rp.pinned): ok True, 6 pins changed
```

What holds, checked against the code and the data. The removal is
complete in code and tests: `PROOFS`, `SHARED` and `PINNED` no longer
name `input` (reproduce.py:109-114); `_input_problems`, `InputTables`
and the input tables of `_prove`, `explain` and `pinned` are gone;
`check` calls `explain(outcome.diffs, entries)` (999), and no caller in
src/ or tests/ passes a third argument. admiral_adsl is still read with
the reference folder and compared with nothing, as kit.yaml:43-45 now
says. An entry of the proof `input` is refused when gold/exceptions.yaml
is read ("proof.kind must be one of ...", reproduce.py:439-440), and
P9-input fails if `input` comes back (above). Its second half, pass 7's
TRTA build, fails on the kit's own entries with the one problem it
asserts; like P11-copies, it guards the kit, not the removal. The kit
passes with its 240 entries and 37 pins; P8 to P13 and `our_values` hold
on the saved tables as the tests assert, and the unit tests pass (41: the
test of `input` out, its refusal in). Decision 8 and the gate agree:
P1-value to P13-eot and `ours-stated` (gates.py:640-644). Every pinned
entry whose comment states our values has its claim in `our_values`
(ADAE[0], ADSL[1], ADVS[2] to [5] and [10], [8], [9], [11], [12] and
[13], [16]); the not_reference entries state none. "Why no input"
(ADR-042.md:247-253) and lesson 130 say what happened. ASCII, LF, no data
in git; against main PLAN.md changes in the approved rows only and
standard/ in BACKLOG.yaml only, both untouched by the commit, so no
frozen version moves; lessons numbered after main.

### Findings

#### Pass 7's findings

- F10: closed, by taking the proof out (What holds). The class `input`
  stays without a proof of its own: N30.
- N24: closed but for one item. The report's present-tense `follows`
  (real-6.md:284-289), the kit's texts (exceptions.yaml:21-24 and 34-40,
  kit.yaml:43-45), P13-eot's description and `rows ={` are fixed; the two
  runs of blank lines in reproduce.py are not (N27).
- N25: stated in ADR-042 decision 7 ("What a proof does not hold",
  255-263) and in the report (342-348), honestly for a `cells` entry and
  for a relabel that permutes values. But the statement reads as if a
  relabel that merges two values were refused, and it is not: F11. Its
  other parts: N29.
- N26: closed (real-6.md:275-276; ADR-042.md:242-243 now says the builds
  fail "on the kit's entries").

#### F11. A relabel's one-to-one test reads only the values it selects, compared exactly: a relabel that merges two values passes as `form`

`_relabel_problems` (reproduce.py:628-632) builds its labels from the
reference values of the rows the relabel selects and the map's keys, and
groups them by Python equality. ADR-042 decision 7 (180-185), the
module's docstring (39-43) and the function's own (610-613) state more:
"the map, with the values it does not name left as they are, gives no two
values one label", "values compared as the comparison sees them". Two
gaps follow, each shown on the saved tables (M1 to M3 above).

- A value the map leaves as it is counts only where the relabel selects
  it. A relabel whose `where` leaves out the rows of the value its key is
  mapped to merges two values and passes. M1: our SEX set to M for all
  179 female subjects passes as `SEX form relabel {F: M}` with `where` SEX
  equals F. M2: our AVISITN of the 2296 Week 6 records set to 8, the
  number ours gives Week 8, passes once the kit's own AVISITN relabel maps
  6 to 8 and its `where` leaves out the reference's 0 and 8, which ours
  keeps. The unit test's own case (test_reproduce.py:284-288, "A -> B
  beside a cell that keeps B") is the same with no `where`.
- Labels are compared exactly, cells within 1e-10. M3: the same build
  passes with the kit's AVISITN relabel as it is, its `where` included,
  but for the label 6: 8.00000000001. The map holds on the Week 6 cells
  (that label is 8 for the comparison), and the one-to-one test counts it
  apart from the 8 of Week 8.

Each build passes the check and `ours-stated`, so the gate would pass
it. The proof's own claim is false there: the map, with the values it
leaves as they are, gives two reference values (F and M; Week 6 and Week
8) one label, and the check could see it, since every matched reference
value is in the diff. A relabel takes no pin, and its one-to-one test is
what makes the class `form` more than the writer's word. This is pass 1's
F2 ("a code that means another visit passes as equal"), closed then for
the rows of the map's keys (F2, N9) and not for the rows of its labels.
"What a proof does not hold" names a relabel that swaps two values as
the limit (ADR-042.md:259-260; real-6.md:344-345), which implies that
one that merges them is refused.

The kit's four relabels meet the stronger rule, so the fix costs the kit
nothing. Fix: hold the one-to-one test over the reference values of every
matched row, selected or not, together with the map's keys, and compare
labels with `same` (pairwise; the values are few). In memory the kit
passes and M1 to M3 fail (above). Plant M1's form (the unit test's A -> B
with a `where` that leaves the B row out) and M3's label in a unit test,
and M2 on the kit (P12-equal or P8-relabel).

#### N27. N24's blank lines

reproduce.py:601-606 and 685-691 still hold six and eight blank lines
where `_follows_problems` and `_input_problems` were (ruff's preview rule
E303 names 607 and 692), but the report lists them as done
(real-6.md:271-272), as does the commit message.

#### N28. A proof's keys are not checked

`load_exceptions` checks an entry's keys (reproduce.py:432-435), not its
proof's. Keys of the removed proofs load and are ignored: `from` and `by`
of `input`, `cause` and `of` of `follows`; so do a `map` on a `cells`, a
`where` on a `not_built`, and a misspelled `wher` (which fails closed on a
`cells`). A writer who turns an `input` entry into a `cells` and keeps
its `from` has a proof that reads as a checked relation: pass 7's SAFFL
flipped for five subjects passes as `{class: input, proof: {kind: cells,
from: admiral_adsl.SAFFL, by: [USUBJID], where: <the five>}}`, pinned,
though admiral_adsl gives the five Y and ours N. A plain `cells` passes
the same build (the limit decision 7 states), so the harm is the false
appearance. Refuse, at load, keys outside the kind's own (`kind`, `side`,
`where`, `absent`; `map` for a relabel).

#### N29. What decision 7 says an entry does not hold

- "any change of our build can be filed as one" (ADR-042.md:256-258;
  real-6.md:342-344): a record or a variable our build drops is filed
  under `rows` of the reference or `not_built`, and nothing of ours is
  left to pin. A dropped record does meet the pins of the not_reference
  variables, which cover every row we build: our ADAE without the 3
  records of 01-701-1015 fails ADAE[7]'s six pins until they are written
  again (above). Say both.
- "the test `ours-stated` holds the comments that state our values"
  (ADR-042.md:261-262; real-6.md:346-347) holds for the kit's comments as
  they stand. A new pinned entry's comment is held by nothing until a
  claim is written for it, and nothing asks for one (pass 7's N25: the
  test knows both the entries and the claims). Say so, or make
  `ours-stated` fail on an entry that pins and that no claim names, the
  not_reference entries left out.

#### N30. The class `input`, and words

- ADR-042.md:186-187 and 252-253, exceptions.yaml:21-24: "an entry of
  class `input` is a `cells`, pinned". Nothing holds it: an entry of
  class `input` loads with any proof (relabel, blank, rows, not_built).
  Refuse another proof for that class at load, or word it as the
  writer's rule.
- ADR-042.md:191 runs to 98 columns, and 213 breaks its sentence at 19
  ("is written again,"); real-6.md:289 runs to 83 columns. All three are
  new in this commit.
- real-6.md:265-267: pass 6's build needed two lines, `VISIT input
  vs.VISIT` and `ADY input vs.VSDY` (pass 7), not one.
- docs/state/real.md:381-382 says there is no `follows`; it could say the
  same of `input` (nothing there is false).

### Verdict

NOT SIGNED. Pass 7's F10 is closed by taking the proof out: `input` is
no kind of `PROOFS`, no part of it is left in the code or the tests, an
entry of it is refused at load and P9-input fails if it comes back, and
the ADR, the report and the kit's texts say so. N25 and N26 are
answered; N24 is closed but for the blank lines (N27). What the kit
claims holds on the data: the 240 entries and 37 pins, every claim of
`our_values`, P8 to P13 as asserted, and decision 8 and the gate's ids
alike. One blocking finding remains (F11). The relabel's one-to-one test
reads only the reference values of the rows it selects and compares
labels exactly. So a relabel that merges two values passes as `form`:
our SEX set to M for all 179 female subjects, with `where` on F; Week 6
numbered as Week 8 on 2296 records, with the kit's AVISITN map and a
narrowed `where`, or with its own `where` and a label 1e-11 from 8.
ADR-042 decision 7 and the docstrings say that the map gives no two
values one label, values compared as the comparison sees them. The fix
is a few lines, and the kit's four relabels already meet it. N27 to N30
can follow. The signature, when given, covers the code, the kit and the
ADR; the report's `<<...>>` sections and the gate's run come in a later
pass.

## Pass 9 (7d9634b)

Reviewer: a fresh-context agent, 2026-12-09. Subject: the answer to pass
8, `git diff 67c3e8d 7d9634b` (8 files, 419 insertions, 42 deletions;
260 of the insertions are pass 8's text in this file, and no earlier line
of it changed). `7d9634b` is the head of `track/pvkit`, and the worktree
was clean at it when I read it. File and line numbers are those of
`7d9634b`. docs/reports/real-6.md is a draft: its `<<...>>` sections wait
for the gate run and are not judged.

### Scope and method

Read in full: passes 1 to 8; the diff; src/specfirst/reproduce.py;
gold/exceptions.yaml; tests/reproduce/test_reproduce_pharmaverse.py (P1
to P13 and `our_values`); the relabel tests and the two new tests of
tests/unit/test_reproduce.py; ADR-042 decisions 6, 7 and 8; the parts of
docs/reports/real-6.md on pass 8, "Our values" and "What the checks do
not cover"; lessons 131 and 132; the pvkit lines of docs/state/real.md;
the ids of real-6 in gates.py (640-644). The executor's harness
(sim_cases.py) was read (it reads the saved tables and writes nothing)
and run as it is. `67c3e8d`'s reproduce.py and unit tests, taken from git
into my scratch folder, were loaded in memory beside the worktree's code.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory, and
every planted entry was loaded from YAML text by `load_exceptions`
together with the kit's own entries (new ones appended, so that the
indices `our_values` reads do not move). "In memory" means a function or
constant of `reproduce` replaced for the run.

```text
$ git diff --stat 67c3e8d 7d9634b
8 files changed, 419 insertions(+), 42 deletions(-)
$ git diff --stat 67c3e8d 7d9634b -- PLAN.md standard/ third_party/ env/ kits/
(nothing)
$ git diff --stat da974f5 7d9634b -- PLAN.md standard/   (da974f5: origin/main, the merge base)
PLAN.md: the row D of 6.1 and three rows of Appendix A; standard/BACKLOG.yaml only
$ each of the 8 files at 7d9634b: CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 8); no data file among them
$ python -m specfirst.lessons --against origin/main
lessons: 132 rows, numbered 1 to 132, and none of the new ones is on origin/main
$ ruff check src/specfirst/reproduce.py <the two test files>
All checks passed!
$ ruff check --preview --select E303,E301,E302,E305,E225 src/specfirst/reproduce.py
All checks passed!
$ python: a name bound twice (def, class, import, assignment; module and nested scopes)
src/specfirst/reproduce.py: 92 bindings (80 at module level), none twice
tests/reproduce/test_reproduce_pharmaverse.py, tests/unit/test_reproduce.py: none twice
$ ruff, the project's rules, on a copy of reproduce.py with _label_order named _order
no F811 (as lesson 132 says)
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py
46 passed in 22.62s

$ python sim_cases.py <worktree> /root/pvkit/dev        (the executor's harness)
check: ok True; 0 problems; entries 240; pins 37
P8-relabel, P9-input, P10-ours, P11-copies, P12-equal, P13-eot: as asserted
our_values: 11 of 11, 52 of 52, 2449 of 2449, 2079 of 2079, 4310 of 4310,
  23764 of 23764, 265 of 265, 4511 of 4511, 32092 of 32092
$ python: the kit's digests at 67c3e8d and at 7d9634b, on the saved tables
both ok True; the 37 digests of ours equal; built_sha256 of ADSL, ADAE, ADVS equal;
  every pin of exceptions.yaml is the digest at 7d9634b; rp.pinned writes the
  same 37 pins with either code
with `_order` replaced by `_label_order` (lesson 132's shadowing): ok False, the six
  pins of ADAE[7] (TRTP, TRTA, ITTFL, AOCCFL, AOCCSFL, AOCCPFL) and ADAE's
  built_sha256 move; those of ADSL and ADVS do not (their keys sort alike)

$ python: pass 8's builds at 7d9634b
M1 (our SEX M for the 179 female subjects) + {SEX relabel {F: M}, where SEX F}:
  "adam.ADSL[0]: the map gives two values one label: it is not a relabel"
M2 (Week 6 numbered 8 on 2296 records) + the kit's map with 6: 8, where AVISITN
  in [2 ... 99]: "adam.ADVS[7]: the map gives two values one label ..."
M3 (the same build) + the kit's map with 6: 8.00000000001, its where: the same
$ python: rule R5, each part of the fix undone in memory
67c3e8d's reproduce.py: P8-relabel fails at its line 221 (the SEX plant, problems
  []); the new unit test at line 298; the keys test on AttributeError (PROOF_KEYS)
the one-to-one test over the selected rows only: P8 fails at 221, the unit test at 298
over every matched row, labels compared exactly: P8 fails at 234 (Week 6 as
  8.00000000001), the unit test at 307
over every matched row, pairwise by `same` (no sort): all pass, the kit too
PROOF_KEYS taking every key: the four keys tests fail, "DID NOT RAISE" (line 325)
the keys the kit's proofs use: cells and rows {kind, side, where, absent}; relabel
  {kind, where, map}; not_built and not_reference {kind}: all in PROOF_KEYS

$ python: the sort and its adjacent pairs on small maps (_relabel_problems)
two values to None; a value to None beside a kept None; two values to NaN; NaN
  beside a value to NaN; two texts to one; a text to a kept text; labels 8 and
  8.00000000001: "the map gives two values one label" (each)
labels 1.0 and true, a kept 0.0 between them: one to one; nothing between: refused
label false beside a kept 0.0: refused; with a label true between them: one to one
same(True, 1.0) True, same(False, 0.0) True; _label_order(True) (1, 0, 1.0, ''),
  _label_order(1.0) (2, 0, 1.0, '')

$ python: merges by other routes, on the saved tables (ours-stated holds on each)
S1 our SEX U for all 306 subjects
  + {SEX form relabel {F: U}, where SEX F} and {SEX form relabel {M: U}, where SEX M}:
  ok True; shares 179 and 127
  one relabel {F: U, M: U} instead: "the map gives two values one label"
S2 our AVISITN of the reference's Week 2 set to 5, ours for Week 4 (2736 records)
  + the kit's AVISITN relabel without 2: 4, where AVISITN in [0, 4, 6, 8, 12, 16,
  20, 24, 26, 99], and {AVISITN form relabel {2: 5}, where AVISITN 2}:
  ok True; shares 14266 and 2736, the cells entries' 4310 and 265 as the kit's
  the kit's relabel with 2: 5 instead: "the map gives two values one label"
B1 our AVISITN of the reference's Weeks 2 and 4 set to 1 (5231 records)
  + the kit's AVISITN relabel with 2: 1 and 4: true, its own where: ok True
  the same with 4: 1: "the map gives two values one label"
B0 our Week 2 set to 0 (ours for Baseline), the kit's map with 2: false:
  "the map gives two values one label" (false stands beside the kept 0.0)
O1 our AVISITN of the reference's Week 2 set to 201, ours for RETRIEVAL on 360 rows
  ADVS[8] explains + the kit's map with 2: 201, its own where: ok True
AVISITN of the rows the check does not match: the reference's hold the weeks of its
  matched rows, ours 9999 (370 rows); no value is on unmatched rows only
$ python: two fixes in memory
a flag sorted with the numbers (_label_order of a bool as of its number): the kit
  ok True; B1 "the map gives two values one label"
the one-to-one test over the union of the maps of the relabels at a place: the kit
  ok True; S1 and S2 "the map gives two values one label", on each relabel
```

What holds, checked against the code and the data. F11's two routes are
closed. `_relabel_problems` (reproduce.py:650-655) now takes the
reference's values of every matched row (`matched`, all keys of both
sides, 607-608) with the map's keys, sorts the pairs of label and value
by `_label_order` (614-623) and compares adjacent pairs with `same`. For
None, NaN, numbers and texts that is the pairwise test pass 8 asked for:
the sort keeps None first, then numbers in their order with NaN last,
then texts by their text, so labels the comparison sees as one stand side
by side, and a merge among them meets an adjacent pair (the small maps
above). Sorted numbers can hide a merge only in a chain of reference
values each within 1e-10 of the next (the comparison's equality is not
transitive there); the kit's one numeric relabel, AVISITN, holds whole
weeks, and no value of a relabelled variable lies on unmatched rows only.
M1 to M3 fail with the merge; the kit passes with its 240 entries and 37
pins; P8-relabel plants M1 and M3 on the kit and the unit test both on
small tables, and each fails at 67c3e8d and when its own part of the fix
is undone (the selected rows only: the SEX plant; labels compared
exactly: the label 8.00000000001). M2's narrowed `where` is not planted
on the kit as such (P8 shows only that the kit's own relabel refuses
M2's build); its rule is the SEX plant's, which is enough.

N28: `PROOF_KEYS` (119-121) gives not_built and not_reference `kind`
alone; rows, cells and blank `kind`, `side`, `where` and `absent`; and a
relabel those and `map`. `_proof_problem` (400-404) refuses any other key
at load, before the checks of `side` and `absent`; the keys of a
condition and of `absent` were held before (336-347, 407-411). The kit's
proofs use only keys of their kinds, the ADR names no other, and the
test fails when PROOF_KEYS takes every key.

Lesson 132: no name in reproduce.py or in the two test files is bound
twice. `_order` (302) is the row key of `rows_digest`, `cells_digest`,
`compare` and `_keys_text`; `_label_order` (614) is read by
`_relabel_problems` only. On the saved tables the 37 digests and the
three `built_sha256` are those of 67c3e8d, and every pin is its digest.
The shadowing the lesson describes moves the six whole-column pins of
ADAE and ADAE's `built_sha256`, not those of ADSL and ADVS (N32), and
ruff does not flag it.

N27, N29, N30: the blank lines are gone; "What a proof does not hold"
(ADR-042.md:257-270) names a dropped record or variable and the
statements `ours-stated` has; the class `input` is worded as the
writer's rule (253-255); the history of pass 7 says pass 6's build took
two lines (real-6.md:265-268); docs/state/real.md:381-385 names `input`
beside `follows`. Decision 8 and the gate agree (P1-value to P13-eot and
`ours-stated`, gates.py:640-644), and P8-relabel's description matches
its plants. ASCII, LF, no data in git; against main PLAN.md changes in
the approved rows only and standard/ in BACKLOG.yaml only, both untouched
by the commit, so no frozen version moves; lessons 131 and 132 follow
main's.

### Findings

#### Pass 8's findings

- F11: closed for the routes it showed (What holds). Two other routes to
  the same merge remain: F12.
- N27, N28, N29: closed.
- N30: closed, but for two line breaks the fix made (N32).

#### F12. A relabel still merges two values: two relabels at one place, or a flag for a number

F11's fix holds one map one to one over every matched row. Two routes
still give two reference values one label while every relabel passes,
each shown on the saved tables above, with `ours-stated` holding.

- Two relabels at one place. Several entries may share a place
  (ADR-042.md:189-190; reproduce.py:115, 742), and nothing stops two of
  them from being relabels. Each runs its own one-to-one test with the
  values it does not name left as they are, so each map is one to one,
  and their union is not. S1: our SEX U for all 306 subjects passes as
  two `form` relabels, {F: U} where SEX is F and {M: U} where SEX is M.
  S2: the kit's AVISITN relabel split in two, {2: 5} where AVISITN is 2
  and the rest of its map where AVISITN is one of the other weeks,
  explains our Week 2 numbered 5, ours for Week 4, on 2736 records:
  Weeks 2 and 4 merged. One relabel holding the union is refused in
  either case.
- A flag for a number. `same` (157-164) compares a flag and a number with
  Python's `==`, so `same(True, 1.0)` and `same(False, 0.0)` hold, and the
  relabel accepts the label `true` where ours has 1 (656-657).
  `_label_order` (614-623) puts every flag before every number, so a flag
  and the number it equals are adjacent only when no other label falls
  between them. B1: our AVISITN of Weeks 2 and 4 set to 1 on 5231 records
  passes with the kit's AVISITN relabel, its `where` included, but for
  2: 1 and 4: true; the kept 0 (Baseline) sorts between true and 1. The
  same map with 4: 1 is refused. By decision 6 a flag and a number are
  two kinds apart (ADR-042.md:163-164): then the label true does not give
  our 1, and the check holds that it does. By `same` they are one: then
  the map gives Weeks 2 and 4 one label, and the check holds that it does
  not. Either way the proof's own claim (ADR-042.md:180-186;
  reproduce.py:39-44, 629-635) is false on B1, and the check could see it.

Like M1 to M3, each build passes the check and `ours-stated`, and no pin
stands in the way, since a relabel takes none. "What a proof does not
hold" names a relabel that swaps two values as the relabel's limit
(ADR-042.md:261-262; real-6.md:367-368); the report says that a relabel
could merge two values and now cannot (real-6.md:278-287);
docs/state/real.md:383 that a relabel is one to one over every matched
row; lesson 131 that a property of the whole map is checked over every
row of the variable. The documents claim more than the code holds. The
routes are narrow (two relabels where one would do; a flag written in a
map of numbers), as M3's label was, and the check has what it needs to
refuse both.

The kit has one relabel at each of its four places (ADSL.AGEGR1,
ADVS.AVISIT, ADVS.AVISITN, ADVS.PARAM) and no flag in a map, so the fix
costs it nothing. Fix: run the one-to-one test over the union of the maps
of the relabels at a place (in memory: the kit passes, S1 and S2 fail on
each relabel), or allow one relabel per place; and hold a flag apart from
a number in `same`, as decision 6 says, or sort a flag with the numbers
(in memory: the kit passes, B1 fails). Plant S1 or S2 and B1 on the kit
(P8-relabel) and on small tables.

#### N31. A label may be a value ours gives rows another entry explains

O1: our AVISITN of the reference's Week 2 set to 201 passes with the
kit's AVISITN map with 2: 201. Ours numbers RETRIEVAL 201 on 360 rows
that the pinned `cells` entry ADVS[8] explains (the reference has no
AVISITN there), so in ours 201 is both Week 2 and RETRIEVAL. The
relabel's claim is over the reference's values (ADR-042.md:182-184), and
it holds; the merge is in ours, between a relabel and a `cells` entry
whose comment is true. A rule that a label is no value ours has on a
matched row the relabel does not hold passes the kit (ours has 0, 3.5,
6, 201 or none there) but could refuse a true difference elsewhere (a
visit the template leaves out that ours windows into a week the map
names). A sentence in "What a proof does not hold" is the proportionate
answer: a relabel's labels are held apart from the reference's values,
not from ours on rows another entry explains (nor, there are none here,
from values on rows the check does not match).

#### N32. Words

- real-6.md:268 runs to 104 columns, and 313-314 break "every pin is
  that / digest:" over two lines; both are new in this commit.
- Lesson 132 (docs/lessons.md:138) says that every digest of a whole
  column changed. On the saved tables the shadowing moves the six of
  ADAE[7] and ADAE's `built_sha256` only (above): those of ADSL and ADVS
  stay, since their keys sort the same as text. The lesson's check holds.

### Verdict

NOT SIGNED. Pass 8's F11 is closed for the routes it showed: a relabel's
map is held one to one over the reference's values of every matched row,
labels compared by `same` after a sort; M1 to M3 fail; P8-relabel and a
unit test plant both routes and fail when either part of the fix is
undone or at 67c3e8d; and the kit passes with its 240 entries and 37
pins, every digest as at 67c3e8d. N27 to N30 are answered, and no name in
reproduce.py is bound twice. One blocking finding remains (F12): a
relabel still merges two values by two other routes, shown on the saved
tables. Two relabels at one place each hold one to one and together
merge (our SEX U for every subject; Week 2 numbered as Week 4 on 2736
records); and a flag in a map of numbers is one with its number for
`same` and apart from it in the sort (Weeks 2 and 4 numbered 1 with
4: true). The ADR, the report and the state say that a relabel cannot
merge two values. Both fixes are a few lines, and the kit, with one
relabel per place and no flag in a map, already meets them. N31 and N32
can follow. The signature, when given, covers the code, the kit and the
ADR; the report's `<<...>>` sections and the gate's run come in a later
pass.

## Pass 10 (d804a73)

Reviewer: a fresh-context agent, 2026-12-09. Subject: the answer to pass
9, `git diff 7d9634b 917b88e` (8 files, 382 insertions, 24 deletions; 280
of the insertions are pass 9's text in this file, committed as the
reviewer wrote it, no earlier line changed); the merges of origin/main in
`4dceee1` (read-1d) and `65b01da` (`283e431`, the SME list to SME-84);
and `d804a73`, which lists ADR-042 in CHANGELOG.md. `d804a73` is the head
of `track/pvkit`, origin/main is `283e431`, and the worktree was clean at
`d804a73` when I read it and when I wrote this. File and line numbers are
those of `d804a73`. Since the merge, real-6's lessons 119 to 133, as
passes 1 to 9 cite them, are lessons 124 to 138 (n + 5); this pass uses
the new numbers. docs/reports/real-6.md is a draft: its `<<...>>`
sections wait for the gate run, which was running in the worktree while
I worked, and are not judged.

### Scope and method

Read in full: passes 1 to 9; the diff `7d9634b..917b88e`;
src/specfirst/reproduce.py; tests/reproduce/test_reproduce_pharmaverse.py
(P1 to P13, `our_values`, the docstring); the relabel tests of
tests/unit/test_reproduce.py; docs/decisions/ADR-042.md;
docs/reports/real-6.md as written; the pvkit section of
docs/state/real.md; lessons 124 to 138; the header and the four relabels
of gold/exceptions.yaml. For the merges: `git diff 283e431 d804a73` file
by file, and in full its parts of gates.py, cli.py, kit.py,
compile/backlog.py, CHANGELOG.md, docs/lessons.md and
docs/state/real.md. The executor's harness (sim_cases.py) was read (it
reads the saved tables and writes nothing) and run as it is.
`7d9634b`'s reproduce.py, taken from git into my scratch folder, was
loaded beside the worktree's code.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce, the clean-clone script; build/ was not
touched. My scripts lived in a folder of my own in the session's scratch
folder and read the saved Parquet tables of /root/pvkit/dev with the
project's environment. Every plant below is a copy changed in memory, and
every planted entry was loaded from YAML text by `load_exceptions`
together with the kit's own entries (new ones appended), pinned as a
writer pins them where its proof pins. For rule R5, each part of the fix
was undone in a copy of reproduce.py loaded in memory as
`specfirst.reproduce`; the worktree's file was not changed.

```text
$ git log --first-parent --oneline 7d9634b..d804a73
d804a73 real-6: list ADR-042 in the changelog
65b01da Merge origin/main (the SME list to SME-84) into track/pvkit
4dceee1 Merge origin/main (read-1d) into track/pvkit
917b88e real-6: one relabel at a place, a flag apart from a number (the ninth review's F12)
$ git diff --stat 7d9634b 917b88e
8 files changed, 382 insertions(+), 24 deletions(-)
$ git diff --stat 283e431 d804a73
25 files changed, 7100 insertions(+), 22 deletions(-)        (real-6's files only)
$ real-6's patch against its base before the merges (da974f5..917b88e) and after them
  (283e431..65b01da), the changed lines of each file compared
24 files, 7099 insertions and 22 deletions each; equal in 22 files; docs/lessons.md and
  real-6.md differ by lesson numbers only (real-6.md: 120, 121, 132 -> 125, 126, 137)
$ git diff 283e431 d804a73 -- gates.py CHANGELOG.md docs/lessons.md docs/state/real.md
additions only: gates.py real-6's REPRODUCE_DEFECTS, REPRODUCE_TESTS, its four checks
  and the gate "real-6" (main's `_rounds` and gate "read-1d" as on main); CHANGELOG.md
  the line of ADR-042; lessons.md rows 124 to 138; real.md the section pvkit
$ git diff --stat 283e431 d804a73 -- standard/ env/
standard/BACKLOG.yaml only
$ git diff 283e431 d804a73 -- PLAN.md
the row D of 6.1 and three rows of Appendix A
$ python: docs/lessons.md at d804a73 against 283e431 and 917b88e
main's file is the first 129 lines, byte for byte (rows 1 to 123 unchanged); real-6's
  15 rows of 917b88e (119 to 133) are rows 124 to 138, each equal to its old row with
  every number 119 to 133 in it moved by 5 (15 of 15); "lesson 88" in row 127 kept
$ grep -n -i lesson docs/reports/real-6.md docs/state/real.md docs/decisions/ADR-042.md
real-6.md:95 lesson 125 (R integers as int64), :101 lesson 126 (entries that share a
  place), :317 lesson 137 (`_order`); real.md and ADR-042 cite no lesson of real-6
$ python -m specfirst.lessons --against origin/main
lessons: 138 rows, numbered 1 to 138, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision
  records, the engine manifest
$ each of the 25 files at d804a73 (git blobs): CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 25)
$ python: kit.tracked_data_problems over asciicheck.maintained_files
1412 maintained files, problems []
$ ruff check, the project's rules and --preview --select E301,E302,E303,E305,E225,E501:
  reproduce.py, gates.py, the two test files
All checks passed! (both)
$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py
46 passed in 12.64s

$ python sim_cases.py <worktree> /root/pvkit/dev        (the executor's harness)
check: ok True; 0 problems; entries 240; pins 37
P8-relabel, P9-input, P10-ours, P11-copies, P12-equal, P13-eot: as asserted
our_values: 11 of 11, 52 of 52, 2449 of 2449, 2079 of 2079, 4310 of 4310,
  23764 of 23764, 265 of 265, 4511 of 4511, 32092 of 32092
$ python: 7d9634b's reproduce.py and d804a73's, the saved tables
both ok True; every variable's differing keys and the rows only one side has: equal;
  the shares and counts of the 240 entries: equal; each entry's conditions select the
  same rows; the 37 digests of ours equal, every pin of exceptions.yaml is its digest,
  and rp.pinned writes the 37 pins; built_sha256 equal (ADSL 981f65c0429779fb,
  ADAE 8af20790f60e3d23, ADVS 32226caea3e7e8cd)
the kinds of value on the matched cells, both sides: None, float, str; no flag

$ python: pass 9's builds at d804a73 (ours-stated holds on each)
S1 our SEX U for all 306 + {F: U} where SEX F and {M: U} where SEX M:
  "ADSL.SEX: 2 relabels (adam.ADSL[7], adam.ADSL[8]), one map is allowed", alone
S2 Week 2 numbered 5 + the kit's AVISITN relabel split, {2: 5} where AVISITN 2:
  "ADVS.AVISITN: 2 relabels (adam.ADVS[7], adam.ADVS[24]), one map is allowed", alone
B1 Weeks 2 and 4 numbered 1 (5231 records) + the kit's map with 2: 1, 4: true:
  "adam.ADVS[7]: 2495 cells differ under the map ...", alone (the Week 4 records)
B1' the same build with 2: true, 4: 1: 2736 cells differ under the map
B0 Week 2 numbered 0 + 2: false: 2736 cells differ under the map
O1 Week 2 numbered 201 + 2: 201: ok True (N31, stated now)
$ python: the one-relabel rule in other forms
S1 with {M: U} of class template_rule; S1 with no `where` on either; S1 as one entry
  `variables: [SEX, SEX]`; S2 with {2: 5} a list entry of class template_rule:
  each "<dataset>.<variable>: 2 relabels (...), one map is allowed"
$ python: one relabel, other routes (a planted build, or the kit's)
None: Week 2 missing, 2: null                    the map gives two values one label
NaN: Weeks 2 and 4 NaN, 2: .nan, 4: .nan         the map gives two values one label
NaN: Week 2 NaN, 2: .nan                         ok True (no other NaN: no merge)
NaN as a key, .nan: 3                            the map names values no differing cell has
Week 2 numbered 5, 2: 5.00000000001              the map gives two values one label
the key 2.00000000001 for 2                      2736 cells differ under the map; unused
the key '2' for 2; the label '4'; Week 2 numbered 5 with the label '5'
                                                 2736 cells differ under the map (each)
the reference's Week 2 set to 1, true: 4 for 2  2736 cells differ; unused ['True']
  the same with 1: 4                             ok True
S3 our SEX U + {F: U} where SEX F and a `cells` where SEX M, pinned: ok True (shares
  179 and 127); the same build with one `cells`, pinned: ok True
$ python: rule R5, each part of the fix undone in memory
the one-relabel rule out: P8 fails at test_reproduce_pharmaverse.py:242 (problems []),
  the unit test at test_reproduce.py:315
`same` without its flag clause: P8 fails at 250 (problems []), the unit test at 323
`_kinded` returning (False, value): P8, the three relabel unit tests and the kit pass;
  the flag key above (true: 4 for the reference's 1): ok True
```

What holds, checked against the code and the data. `same`
(reproduce.py:157-169) now holds a flag equal to a flag only. That
changes one pair of kinds, a flag beside a number, and nothing else:
`compare` never meets it, since a boolean column beside a number column
differs in kind and every cell then differs before `same` is asked
(294-302), and a column of kind null holds None only; a condition
(330-332) meets it only where its value and the column are a flag and a
number, and the kit's conditions select the same rows as at `7d9634b`;
the digest
tagged a flag apart before (`_canon`, 172-184). On the saved tables the
comparison, the 240 shares, the 37 digests and the three `built_sha256`
are those of `7d9634b`, and no matched cell holds a flag. `_kinded`
(619-622) keys the relabel's map, its values, `held` and `unused` by
flag or not (652-675), so a flag key names no number (the plant above).
The sort of labels (625-634) groups None, flags, numbers and texts, and
`same` now holds only within a group, so labels it sees as one stand side
by side; B1 fails because the label true does not give our 1, which is
what P8 asserts, and decision 6 says. The one-relabel rule (756-759)
counts the relabels of a place whatever their class, `where` or form (a
list entry, the same variable named twice) and fails the run with one
line; S1 and S2 fail with that line alone. The kit, with one relabel at
each of ADSL.AGEGR1, ADVS.AVISIT, ADVS.AVISITN and ADVS.PARAM and no flag
in a map, passes unchanged.

No other route to a merge by one relabel that I tried passes: None, NaN,
a label within the tolerance, a key within it, a key or a label of
another kind than the column (above). By the code, inside a relabel a
date is its ISO text (`_plain`), so a relabel can state that a column
went from date to text; that merges nothing, and such a variable differs
on every cell.
What is left is N31's form: a label that is a value ours gives rows
another entry explains. S3 merges F and M in ours with a relabel and a
pinned `cells`, as O1 merges Week 2 and a retrieval visit; the relabel's
claim over the reference's values holds, the same build passes with one
`cells` (the writer's claim decision 7 states), and ADR-042.md:273-277
now says so.

P1 to P13 and `ours-stated` match decision 8 (ADR-042.md:279-287):
gates.py:640-644 names P1-value to P13-eot and `ours-stated`, and CASES
of the test module holds the same thirteen. P8's description (20-26)
names its new plants. P8 to P13 fail on the saved tables as asserted;
P1 to P7 were not run here and are as at `7d9634b` (the diff of the test
module touches P8 and the docstring only); the gate runs them. Each part
of the fix but `_kinded` fails a plant when undone (N33).

The merges. `git diff 283e431 d804a73` names real-6's 25 files only, and
real-6's patch against main after the merges is, file by file, the patch
it had against its old base, but for the lesson numbers and the line of
CHANGELOG.md: the merges took main whole, lost or altered none of its
content, and changed nothing of real-6's but its numbers. gates.py keeps
read-1d's `_rounds` and gate "read-1d" beside REPRODUCE_DEFECTS and
REPRODUCE_TESTS. docs/lessons.md keeps main's 123 rows byte for byte, and
real-6's rows follow as 124 to 138, their cross-references moved with
them (134: "lessons 129, 131 to 133"; 135: "lesson 134"; 138: "lesson
136"). The report's three lessons point at the right rows; the state and
the ADR cite none. CHANGELOG.md:91 lists ADR-042 with its title, and the
release check of gate repo-1 passes. ASCII, LF, no data in git; against
main PLAN.md changes in the approved rows only and standard/ in
BACKLOG.yaml only, so no frozen version moves; lessons numbered after
main's 123.

### Findings

#### Pass 9's findings

- F12: closed. Two relabels at one place are refused whatever their
  class and `where`, a flag is not a number in `same`, and the map is
  keyed by kind; S1, S2 and B1 fail for the reasons P8 and the unit test
  assert, and each of the first two parts fails a plant when undone. The
  kit's differences, shares, digests and pins do not move. The merge of
  S1 is still possible in N31's form (S3), which decision 7 now states.
- N31: answered in proportion: the sentence pass 9 proposed is in
  "What a proof does not hold" (ADR-042.md:273-277), and the report's
  "What the checks do not cover" points to it (389-390).
- N32: answered: real-6.md:265-271 is wrapped, "every pin is that
  digest:" is one line (332-333), and lesson 137 names the digests that
  moved, as pass 9 measured. The rewrap left a short line (N34).

#### N33. The keying by kind has no plant (rule R5)

`_kinded` (reproduce.py:619-622) keeps a flag key of a relabel's map from
naming a number (652-675); the report counts it in F12's fix
(real-6.md:311-312). With it undone in memory, P8, the three relabel unit
tests and the kit pass; only my plant fails: the reference's Week 2 set
to 1 and the kit's AVISITN map with true: 4 in place of 2: 4 passes,
though decision 6 holds a flag and a number apart. B1 and the unit
test's flag are labels, which `same` refuses on its own. The code as
committed is right, and the route needs a flag written as a key in a map
of numbers; what is missing is the plant. Fix: one case in
`test_a_relabel_is_one_to_one_on_the_rows_it_does_not_select`, e.g. the
reference's VISN [1.0, 4.0, 6.0] against ours [5.0, 4.0, 6.0] with
{true: 5}, asserting "the map names values no differing cell has:
['True']" and the cell that differs under the map.

#### N34. Words

- ADR-042.md:167 (55 columns) and 189 (19 columns, "9, F12). A proof")
  break their paragraphs inside a sentence, and real-6.md:270 (42
  columns) is N32's rewrap; all three are new since `7d9634b`.
- gold/exceptions.yaml:44-45 says that several entries may share a
  place, and not that a place has one relabel; the check says it when it
  refuses. A word there would tell the writer first.

### Verdict

SIGNED. Pass 9's F12 is closed: a place has one relabel, whatever the
class and selection of its entries; `same` holds a flag apart from a
number, which changes no other comparison (on the saved tables the
comparison, the 240 shares, the 37 pins and the three digests of the
build are those of `7d9634b`); and the map is keyed by kind. S1, S2 and
B1 fail for the reasons asserted, and None, NaN, the tolerance and keys
or labels of another kind give no merge; what remains is N31's form,
which ADR-042 decision 7 now states. N31 and N32 are answered in
proportion. The merges of read-1d and of the SME list keep main whole:
the branch adds only real-6's 25 files, gates.py keeps read-1d's checks,
main's lessons stand and real-6's follow as 124 to 138 with their
references, and CHANGELOG.md lists ADR-042 as the release check wants.
What the kit claims holds on the data: the 240 entries and 37 pins, every
claim of `our_values`, P8 to P13 as asserted, and decision 8 and the
gate's ids alike. No blocking finding remains. N33 (a plant for the
keying by kind) and N34 can follow. The signature covers the code, the
kit and ADR-042 as they stand at `d804a73`; the report's `<<...>>`
sections and the gate's run come in a later pass.

## Pass 11 (db2abe0)

Reviewer: a fresh-context agent, 2026-12-09; the closing pass. Subject:
the commits after pass 10's signature, `git diff d804a73 db2abe0` on
real-6's files: `408c674` (N33, N34, the plant of tests/defects),
`e1585df` (A5), the merges `5993a20` (ops, `5b02b63`) and `403896e`
(site-2, `b58f27f`), and `db2abe0`, which fills the report from the
clean-clone gates of `403896e` and adds "Numbers for SME-76 to SME-78";
and docs/reports/real-6.md as it stands at `db2abe0`, held to those
gates' outputs. `db2abe0` is the head of `track/pvkit`, origin/main is
`b58f27f`, and the worktree was clean when I read it. Line numbers are
those of `db2abe0`. real-6's lessons are 131 to 147 now: pass 10's 124 to
138 are n + 7.

### Scope and method

Read: pass 10 in full and the verdicts of passes 1 to 9; the diff of
real-6's files since `d804a73`; docs/reports/real-6.md in full; in
reproduce.py `compare`, `_squeeze`, `_kinded`, `_relabel_problems`,
`_pin` and `explain`; `backlog.problems`; A5-adapted of tests/pilot
(`_code_lines`, `a5_adapted`) and the brief's helper, which uses them;
SME-76 to SME-78 in docs/state/sme-review.md; the catalog@3 entry
bds.unscheduled.use; and, in the fetch cache, read only, the lines the
report cites of admiral 1.5.0's ad_advs.R (L128-L145, L180-L262) and
ad_adae.R (L77-L82). The clean-clone outputs of `403896e` in
build/gates/<wp>/ (clean-clone.log, clone/gate.log, reproduce.xml,
pilot.xml) for real-6, real-2, repo-1 and std-2c1, and the worktree's own
run on `d804a73` (build/gates/real-6/gate.log), were read and not
changed.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest of tests/reproduce or tests/pilot, the clean-clone script;
build/ was not touched. My scripts lived in a folder of my own in the
session's scratch folder. Those on data read the saved Parquet tables of
/root/pvkit/dev with the project's environment and the worktree's code;
their comparison is the gate's (the three built digests below are pass
10's, and the 240 entries hold in the same classes). Every plant is in
memory: `_kinded` undone by a pytest plugin that replaces it in
`specfirst.reproduce`; `d804a73`'s reproduce.py, taken from git, loaded
under another name beside the worktree's.

```text
$ python3 rerun.py <worktree> docs/reports/real-6.md
  (each `$ ` line of the report's code blocks run again under WSL in the worktree after
  `. scripts/env.sh`; a git command in a subshell after `eval "$(python -m specfirst.paths)"`)
21 commands, 0 differ        (every output as the report prints it, line for line)
$ head build/gates/<wp>/clean-clone.log; tail build/gates/<wp>/clone/gate.log
  (real-6, real-2, repo-1, std-2c1)
each: commit 403896e394a8..., git clone --no-local, checkout --detach 403896e, a new
  environment installed and fetched; heavy lock /run/lock/specfirst-heavy.2.lock held by
  the caller; "gate <wp> at commit 403896e... (clean)"; GATE <wp>: PASS
  (real-6 10 checks, real-2 15, repo-1 12, std-2c1 19)
real-2 pilot.xml: tests="6" failures="0" errors="0", test_pilot[A5-adapted] among them
repo-1: "lessons: 147 rows, numbered 1 to 147"; std-2c1: "backlog: 0 problems" (105 records)
$ head -1, tail -14 and grep FAILED of build/gates/real-6/gate.log    (the worktree's run)
gate real-6 at commit d804a73... (clean); FAIL unit tests: 1 failed, 2364 passed;
  test_a_planted_defect_is_named[an issue without a record], KeyError: 'issue'
  (test_versions_checkers.py:190); the nine other checks PASS
$ git diff --stat 403896e db2abe0
docs/reports/real-6.md, docs/state/real.md only

$ . scripts/env.sh; pytest -q -p no:cacheprovider tests/unit/test_reproduce.py \
    tests/defects/test_versions_checkers.py
70 passed in 40.71s            (test_reproduce.py: 46 collected)
$ the same on test_reproduce.py with -p undo_kinded (`_kinded` gives (False, value)), -k relabel
1 failed, 3 passed: test_a_relabel_is_one_to_one_on_the_rows_it_does_not_select,
  assert [] == ["adam.ADSL[0]: 1 cells differ under the map, ...: ('01',)",
               "adam.ADSL[0]: the map names values no differing cell has: ['True']"]
$ python: the plant "an issue without a record", old and new, on a copy of standard/
BACKLOG.yaml: 105 records, 23 without an issue; r["issue"] == 33: KeyError 'issue';
  r.get("issue") == 33 removes i33.labels, i33.time-of-day, i33.compare-check;
  backlog.problems: clean copy [], planted ['issue #33: no record in standard/BACKLOG.yaml']

$ python -I a5.py  (tests/pilot's _code_lines, COMPARED_SOURCES; the cached files' union)
reproduce.py at db2abe0: 1   shutil.rmtree(work,ignore_errors=True)  <- yamaa
reproduce.py at d804a73: 3   the same, ifnamenotinreference.column_names: (p7),
                             return"".join(str(text).split()) (p7)
rda.py 1, tests/unit/test_reproduce.py 1, tests/reproduce/test_reproduce_pharmaverse.py 0;
  no file of src/ or tests/ but the two recorded ones shares more than 2
code points (all 0x110000) where "".join(s.split()) and re.sub(r"\s+", "", s) differ: none
$ python -I shared.py <worktree> <cache> src/specfirst/reproduce.py      (the brief's helper)
yamaa:evaluations/harbor/grade.py: shutil.rmtree(work,ignore_errors=True)
$ python: compare() of d804a73 and of db2abe0 on the saved tables
ADSL, ADAE, ADVS: the rows only one side has, the variables in order, each one's side,
  kinds and differing keys, built_sha256: equal; built_sha256 ADSL 981f65c0429779fb,
  ADAE 8af20790f60e3d23, ADVS 32226caea3e7e8cd; explain: ok True, 240 entries,
  catalog_gap 63, form 4, not_in_reference 14, template_rule 159

$ python sme.py    (the saved tables, the kit's exceptions, the worktree's code)
SME-76: AESTDTC of four digits on 11 records; ADAE differs in ASTDT, ASTDTF, ASTDY and
  TRTEMFL only, 11 cells each, each exactly those 11; ours (None, None, None, 'Y') on all
  11; the reference 1 January of the year (1977 to 2007), ASTDTF M, TRTEMFL missing,
  every date before TRTSDT
ADVS reference: collected 29643 and end of treatment of a collected parameter 2079, all
  matched; only the reference: 20060 AVERAGE, 13250 of MAP, BMI, BSA (12305 collected,
  945 LOV), nothing else
ADVS ours: 29643 collected, 2449 LOV, no other row, no MAP, BMI or BSA; only ours: 370,
  all LOV; our 2449 LOV less the 370 are the reference's 2079, row for row
rows of built: 326 [pv.eot-window] + 44 [pv.bds-visits-by-name] = the 370; the 44 repeat
  AMBUL ECG REMOVAL (44); the 326 RETRIEVAL 160, WEEK 6 122, WEEK 16 22, WEEK 8 11,
  WEEK 24 11
VSSEQ differs on 1931 rows, all matched LOV rows; ADT, ADY, VISIT, VISITNUM: the same 1931;
  AVAL 1726 and CHG [pv.eot-window] 1726, the same rows, within the 1931; on the other 148
  none of VSSEQ, ADT, ADY, VISIT, VISITNUM, AVAL, CHG differs
the 4310: AMBUL ECG PLACEMENT 2060, AMBUL ECG REMOVAL 1890, RETRIEVAL 360; the reference
  AVISIT, AVISITN, ANL01FL missing on all; ours AVISIT = VISIT, AVISITN = VISITNUM,
  ANL01FL Y on all
CHG [pv.bds-visits-by-name] 4320: the 4310 and UNSCHEDULED 3.1 (10); the reference's CHG
  missing on all 4320, ours AVAL - BASE on all
the 265: ours Baseline, 0; the reference SCREENING 1 (264) or 2 (1), ABLFL Y, no AVISIT
$ python: VS of the saved inputs, records and records with VISITDY, by VISIT
UNSCHEDULED 3.1: 10, 0; every other visit (SCREENING 1 and 2, BASELINE, AMBUL ECG
  PLACEMENT and REMOVAL, WEEK 2 to 26, RETRIEVAL): VISITDY on every record

$ git diff --stat b58f27f db2abe0
26 files changed, 7717 insertions(+), 23 deletions(-)   (pass 10's 25 and the plant's file)
$ each of the 26: the changed lines of `git diff 283e431 d804a73` and `git diff b58f27f db2abe0`
equal in 17, CHANGELOG.md, cli.py and gates.py among them (main changed them since 283e431);
  different in the 9 real-6 changed after d804a73 (ADR-042, lessons.md, real-6.md,
  real-6.review.md, real.md, exceptions.yaml, reproduce.py, the two test files), none of
  which main changed
$ python: docs/lessons.md at db2abe0 against b58f27f and d804a73
main's file is a prefix, byte for byte (rows 1 to 130); d804a73's rows 124 to 138 are rows
  131 to 145, each with every number 124 to 138 in it moved by 7 (15 of 15); 146 and 147
  new; numbered 1 to 147 without a gap
$ python -m specfirst.lessons --against origin/main
lessons: 147 rows, numbered 1 to 147, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records,
  the engine manifest
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 31 commits, 161 files, 9486 lines scanned; 0 findings
$ each of the 26 files at db2abe0 (git blobs): CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all 26)
$ python -m specfirst.asciicheck
ASCII check: 1427 files checked, 0 with non-ASCII bytes
$ ruff check, and --preview --select E301,E302,E303,E305,E225,E501:
  reproduce.py and the two test files
All checks passed! (both)
$ ADR-042.md at d804a73 and db2abe0, word by word
the same words
```

What holds, checked against the code, the logs and the data.

The report and the gate. Every command of the report prints, run again,
what the report shows. The logs are those of `403896e` on clean clones:
each clean-clone.log clones the repository afresh, checks out `403896e`,
installs and fetches into a new environment, and each gate.log names
that commit. The gate real-6 and the three touched gates pass, real-2
with A5-adapted among its pilot tests. `403896e` is the last commit with
code: `db2abe0` changes the report and real.md only. The run the report
says failed is the worktree's on `d804a73`: one test of tests/defects,
the nine other checks passed (real-6.md:339-342). The verdict's counts
hold on the data: the reference's 29643 collected records and its 2079
end-of-treatment records of a collected parameter are all matched, the
other 33310 are averages (20060) and records of MAP, BMI and BSA (13250),
and ours has 370 end-of-treatment records more.

The numbers for SME-76 to SME-78. Each count is printed by the command
under it, and each sentence holds on the saved tables. Most of it the
log carries too: an entry alone at its place selects exactly the
differing cells, so ADAE's four entries share one set of 11 and the five
of `[VSSEQ, ADT, ADY, VISIT, VISITNUM]` one set of 1931. SME-76: the 11
are exactly the records whose AESTDTC has four digits, and ADAE differs
nowhere else; ours leaves ASTDT, ASTDTF and ASTDY missing with TRTEMFL Y,
the reference completes to 1 January (M) with no flag. SME-78: the
derivation "2449 - 370 = 2079 are matched" assumes that every row only
ours has is an end-of-treatment record of a collected parameter. It
holds: our ADVS has no average and no MAP, BMI or BSA, the 370 are all
LOV, and our 2449 less the 370 are the reference's 2079 row for row. The
326 and the 44 are the two `rows` shares, and the 44 repeat a record of
AMBUL ECG REMOVAL. VSSEQ, ADT, ADY, VISIT and VISITNUM differ on the
same 1931 rows; AVAL and pv.eot-window's CHG on the same 1726, within
them; on the other 148 nothing of the record differs. SME-77: the 4310
are the AMBUL ECG and RETRIEVAL records, which ours gives their visit and
ANL01FL Y and the reference none; CHG's 4320 are those and the 10 of
UNSCHEDULED 3.1, missing in the reference and AVAL - BASE in ours; the
265 are baselines of a screening visit that ours calls Baseline. What
these counts are counts of is N35.

The other prose. The reworded sentence on the pins (real-6.md:411-414)
is what the code does: `explain` calls `_pin` on each entry that pins
and whose proof holds otherwise (reproduce.py:785-786); `_pin` makes the
digest of our values in its share and adds a problem where it is not
`ours`, or where there is no `ours` (698-717); the report counts an entry
with a problem as a proof failed (1151). So "0 proofs failed" in the
gate's run says each of the 37 pins (16 entries, the command's count) is
its digest. "Planted defects": reproduce.xml holds the fourteen ids,
none failed; the table follows the test module's docstring and, for P1,
P2 and P7, the reports the log prints (P1: TRTEMFL differs on 15 records
where its entry selects 11, the three AOCC pins fail, two record
problems); test_reproduce.py has 46 tests. "The gate" (slot 2, held by
the caller, in each clean-clone.log), "Review" and "For the base
session" (whose git commands print what is shown) are borne out. The
history after pass 10 (328-352) is right where it can be checked (N36).

The commits. `compare` (reproduce.py:283-292) reads the names from
`diff.reference_columns` and `diff.built_columns`, which the constructor
just above sets to `tuple(reference.column_names)` and
`tuple(ours.column_names)` (275-279): the same names in the same order,
so the same variables are compared, in the same order, with the same
sides; on the saved tables `d804a73`'s `compare` and this one give equal
diffs and digests. `_squeeze` (874-879) removes, by `\s+`, what
`str.split()` splits on, for every code point. By A5's own functions
reproduce.py shares 1 line, where it shared 3, and no file that is not
recorded shares more than 2, as real-2's clean clone prints. The plant
of tests/defects (test_versions_checkers.py:188-191) reads
`r.get("issue")`: the old form raises KeyError on the 23 records
`pv.<slug>`, the new one removes the three records of issue 33, and
`backlog.problems` names "issue #33: no record in standard/BACKLOG.yaml",
which the test asserts; backlog.py's own reads of `record['issue']` are
guarded (93, 140).

The merges. `git diff b58f27f db2abe0` names pass 10's 25 files and
test_versions_checkers.py. File by file, real-6's patch against main
after the merges is the one it had at `d804a73` against `283e431`, but
in the nine files real-6 changed after `d804a73`, none of which main
changed; CHANGELOG.md, cli.py and gates.py, which main changed, carry
real-6's patch unchanged on main's text. docs/lessons.md keeps main's
130 rows byte for byte, and real-6's follow as 131 to 147, their
cross-references moved with them (141: "lessons 136, 138 to 140"; 142:
"lesson 141"; 145: "lesson 143's fix"; main's lessons 26 and 88 cited
as they were). The report's lessons point at the right rows (103:
132, R integers as int64; 109: 133, entries that share a place; 325: 144,
`_order`; 619: 146, the plant; 348 and 620: 147, A5); real.md cites 147,
ADR-042 none. The lesson and release checks pass. ASCII, LF, no data and
no user path in a commit (pushcheck, 31 commits); PLAN.md's patch is pass
10's (the approved rows), and against main standard/ changes in
BACKLOG.yaml only, so no frozen version moves.

### Findings

#### Pass 10's findings

- N33: closed. test_reproduce.py:327-335 plants a flag as a key ({true:
  5} against the reference's VISN 1). As committed it passes; with
  `_kinded` undone it fails with no problem where two are asserted, as
  real-6.md:332-335 says.
- N34: closed. ADR-042 decisions 6 and 7 are rewrapped with the same
  words (164-168, 183-198), the paragraph of P9-input in the report too
  (276-279), and gold/exceptions.yaml:44-47 says that a variable has one
  relabel at most.

#### N35. SME-77's numbers are those of its gap, not of unscheduled visits

real-6.md:499-505 gives as SME-77's numbers (`bds.unscheduled.use`)
every entry of the gap pv.bds-visits-by-name: 44 rows, 4310 cells each
of AVISIT, AVISITN and ANL01FL, 4320 of CHG, 265 each of AVISIT and
AVISITN. Each count and each parenthesis holds. But the catalog calls a
visit unscheduled when it has no VISITDY or its name holds UNSCHED (the
fixed rule `unscheduled_visit`,
standard/catalog@3/entries/bds.unscheduled.use.yaml:11-16), and in the
kit's VS that is UNSCHEDULED 3.1 alone: 10 records, none with VISITDY.
AMBUL ECG PLACEMENT, AMBUL ECG REMOVAL, RETRIEVAL and the screening
visits have VISITDY on every record. So of the gap's differences only the
10 CHG cells of UNSCHEDULED 3.1 lie on records of an unscheduled visit.
The 4310 cells, the 265 baselines and the 44 rows are records of
planned visits that the template's rule on names (ad_advs.R L134: no
AVISIT for SCREEN, UNSCHED, RETRIEVAL or AMBUL) leaves without an
analysis visit and our nominal visits keep: the gap's other target,
`bds.window.table`. Likewise 160 of SME-78's 326 rows repeat a RETRIEVAL
record, which that rule would leave out as well as the upper bound: the
split 326 and 44 is the kit's choice of entry, not one cause each. An
SME who reads 4310, 4320 and 265 as the reach of `compete` reads the
reach of the names; that of the unscheduled records is 10 cells of CHG.
On its side, docs/state/sme-review.md:758-760 (the base session's text,
not real-6's) says of SME-77 "Numbers: none on this data", which leaves
out those 10 cells. Not blocking: no count or sentence is wrong. Fix:
one sentence in the SME-77 paragraph that says which cells are of the
unscheduled visit (CHG, 10) and which of the visits the template names
no analysis visit for (the rest), and a word to the base session for its
line of SME-77.

#### N36. Words and smaller points

- real-6.md:482: "ours leaves the three dates missing": ASTDTF is the
  date's imputation flag and ASTDY a day; "the three variables".
- real-6.md:596-597: "std-2c1 (the backlog check on catalog@3)": the
  check (gates.py:309) reads standard/BACKLOG.yaml whatever the catalog,
  and catalog-2a and catalog-2b run the same function (gates.py:275);
  std-2c1 stands for the three, which a word could say.
- real-6.md:344-347: the clean-clone runs of `5993a20` (real-6 passed,
  real-2 failed A5-adapted) have no output in the report or in
  build/gates, where the runs of `403896e` replaced them. The failure is
  borne out by `d804a73`'s reproduce.py, which shares 3 lines (above);
  real-6's pass there is the executor's word. The gates of `403896e`,
  which the report shows, supersede both.
- docs/state/real.md:400-401 says that pass 11 "read the filled report";
  once this pass is in, it can say what the pass signed.

### Verdict

SIGNED `db2abe0`. The report is the gate's: every command it shows, run
again, prints what it prints, and the logs are those of `403896e` on
clean clones, where real-6, real-2, repo-1 and std-2c1 pass. The numbers
for SME-76 to SME-78 are the commands' and hold on the saved tables,
including the derivation "2449 - 370 = 2079", whose assumption (every
row only ours has is an end-of-treatment record of a collected
parameter) is true. The reworded sentence on the pins is what `_pin` and
the count of failed proofs do. The commits after `d804a73` change no
value: `compare` and `_squeeze` behave as before on every input and on
the data, reproduce.py shares 1 line with the cached sources, and the
plant of tests/defects reads a record without an issue and still names
what it plants. N33 and N34 are closed, N33 with a plant that fails with
`_kinded` undone. The merges keep main whole, real-6's lessons follow as
131 to 147 and every reference points at its row; ASCII, LF, no data, no
user path, PLAN.md and standard/ as approved. No blocking finding. N35
(what SME-77's counts are counts of) and N36 (words) can follow; N35
should reach the base session before it cites the numbers.

## Pass 12 (c2f54b6)

Reviewer: a fresh-context agent, 2026-12-09. Subject: the answer to pass
11's findings N35 and N36, `git diff db2abe0 c2f54b6`: `7311398` appends
pass 11, `c2f54b6` changes docs/reports/real-6.md and docs/state/real.md.
`c2f54b6` is the head of `track/pvkit`, origin/main is `b58f27f`, and the
worktree was clean. Line numbers are those of `c2f54b6`.

### Scope and method

Read: pass 11 in full; the diff; in real-6.md the Verdict, the paragraph
on `5993a20` (345-366), "Numbers for SME-76 to SME-78" (485-597), the
touched gates (641-645), "For the base session" and "Review";
docs/state/real.md:398-404; SME-77 in docs/state/sme-review.md on
track/base (739-760; 754-756 at `21dc760`); the catalog@3 entry
bds.unscheduled.use and its template, the template nominal_visit of
bds.window.table, the filter of bds.eot.record's last_analysis_visit,
and in open-default@3's ADVS the working values and variables that read
`_ELIG`, and BASE and CHG; gates.py (std-2c1 and the backlog check),
compile/backlog.py, scripts/clean_clone_gate.sh; in the fetch cache, read
only, admiral 1.5.0's ad_advs.R L126-L145 and L180-L262. Pass 11's
scripts in the scratch folder were read before use: rerun.py I copied to
a folder of my own; for sme.py and visitdy.py I wrote scripts of my own
on the same saved tables of /root/pvkit/dev, with the project's
environment and the worktree's code.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest, the clean-clone script; build/ was read, not changed.
What `excluded` would build (N37) is drawn from the specs and the saved
tables, not from a build. Pass 11's text in `7311398` is the draft its
reviewer left in the scratch folder but for two parentheses of its
command block, shortened with the same facts; I take it as that
reviewer's.

```text
$ python3 rerun.py <worktree> docs/reports/real-6.md
  (each `$ ` line of the report's code blocks run again under WSL in the worktree after
  `. scripts/env.sh`; a git command in a subshell after `eval "$(python -m specfirst.paths)"`)
23 commands, 0 differ        (the two new ones among them: the VS visits read from vs.rda,
                              the grep of the two kept outputs of 5993a20)
$ head, grep and ls -l of /root/pvkit/cc-5993a20-real-6.out and cc-5993a20-real-2.out
each: "clean clone gate <wp>", commit 5993a20..., git clone --no-local, a new environment,
  "gate <wp> at commit 5993a20... (clean)"
real-6: the ten checks PASS, GATE real-6: PASS
real-2: FAIL pilot tests, the 14 other checks PASS; "E AssertionError:
  src/specfirst/reproduce.py: shares 3 lines with cached sources, ... and is not in SOURCES.md"
written 06:46 and 07:22, before the runs of 403896e kept beside them (08:15 to 09:53)
$ sed -n 133p scripts/clean_clone_gate.sh
rm -rf "$here/build/gates/$wp/clone"
$ python sme77.py <worktree> /root/pvkit/dev    (saved tables, the kit's exceptions, our code)
VS unscheduled by the catalog's rule (VISITDY missing, or UNSCHED in VISIT): UNSCHEDULED 3.1 10,
  no other visit
VS named by the template's rule: SCREENING 1 3044, SCREENING 2 2496, AMBUL ECG PLACEMENT 2060,
  AMBUL ECG REMOVAL 1890, RETRIEVAL 360, UNSCHEDULED 3.1 10
the 4310 (one share for AVISIT, AVISITN and ANL01FL): PLACEMENT 2060, REMOVAL 1890,
  RETRIEVAL 360, each with VISITDY; the reference's AVISIT, AVISITN, ANL01FL missing on all;
  ours AVISIT = VISIT and ANL01FL Y on all
the 4320 CHG: the 4310 and the 10 rows of UNSCHEDULED 3.1, exactly; the reference's CHG missing
  on all, ours AVAL - BASE on all
the 265: ours Baseline, 0, ABLFL Y; the reference SCREENING 1 (264) or 2 (1), ABLFL Y, no
  AVISIT; each with VISITDY
the 10 rows of UNSCHEDULED 3.1: one subject, one date, 15 days after TRTSDT; they differ in
  ASEQ (10), PARAM (3) and CHG (10) only; ABLFL, AVISIT, AVISITN, ANL01FL missing on both sides
ours: ABLFL Y on 3048 rows, none of them of an unscheduled visit; 2449 LOV rows, none of them
  repeating one
the 326 [pv.eot-window] by VISIT: RETRIEVAL 160, WEEK 6 122, WEEK 16 22, WEEK 24 11, WEEK 8 11;
  the reference's rows of RETRIEVAL without DTYPE: AVISITN missing on all 468
$ python rows44.py <worktree> /root/pvkit/dev
the 44 [pv.bds-visits-by-name]: AMBUL ECG REMOVAL, VISITNUM 6; none of them has in ours another
  post-baseline record of its parameter and time point, of a visit the rule does not name,
  with AVISITN > 5
$ grep: what reads _ELIG, and where BASE and CHG are derived
catalog@3/templates/bds.unscheduled.use.yaml: _ELIG 'Y' (compete), _SCHED (excluded); nothing else
open-default@3/adam/advs.yaml: _ELIG read at 284 (_BLCAND), 333 (AVISIT), 346 (AVISITN),
  360 (_EOTCAND), 369 (_ANLCAND); BASE 306-313 (MAX(AVAL) where ABLFL = 'Y');
  CHG 315-322 ("_POST = 'Y' AND AVAL IS NOT NULL AND BASE IS NOT NULL" then AVAL - BASE)
catalog@3/templates/bds.eot.record.yaml:59: last_analysis_visit reads _ELIG and _AVISITNPB > after
catalog@3/templates/bds.window.table.yaml:69-92: nominal_visit, _AVISITPB and _AVISITNPB
  only where _SCHED = 'Y'; no template of catalog@3 derives BASE or CHG
admiral ad_advs.R: L134 (no AVISIT for SCREEN|UNSCHED|RETRIEVAL|AMBUL), L138-L142 (AVISITN
  for BASELINE and WEEK n only), L220-L223 (CHG only where AVISITN > 0)
$ python -m specfirst.lessons --against origin/main
lessons: 147 rows, numbered 1 to 147, and none of the new ones is on origin/main
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 33 commits, 164 files, 9881 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1427 files checked, 0 with non-ASCII bytes
$ git diff --stat db2abe0 c2f54b6
docs/reports/real-6.md, docs/reports/real-6.review.md, docs/state/real.md only
$ the three files at c2f54b6 (git blobs): CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (all three)
$ git diff db2abe0 c2f54b6: added lines that name a user folder, an e-mail address or a token
none
```

What holds, checked against the code, the logs and the data.

The new blocks. Both print, run again, what the report shows. The VS
command reads vs.rda of the fetch cache through `specfirst.rda` into a
temporary folder, and its counts are those of the saved input VS. The
two kept outputs are whole runs of the clean-clone script on `5993a20`,
written before the runs of `403896e` beside them: real-6 passed its ten
checks; real-2 failed its pilot tests only, A5-adapted, with reproduce.py
sharing 3 lines, as real-6.md:345-348 says. The script removes
build/gates/<wp>/clone/ when it starts (clean_clone_gate.sh:133), so "a
later run replaces" it is what it does.

SME-77, the counts. The catalog's rule is quoted rightly
(bds.unscheduled.use.yaml:11-16), and on this VS it calls UNSCHEDULED
3.1 alone unscheduled, 10 records. L134 is the template's rule by name.
The screening, ambulatory ECG and retrieval visits have a VISITDY on
every record. 2060 + 1890 + 360 = 4310, and the 4310 cells of AVISIT,
AVISITN and ANL01FL are exactly those records; the 4320 of CHG are those
and the 10 of UNSCHEDULED 3.1, missing in the reference and AVAL - BASE
in ours; the 265 are baselines of SCREENING 1 or 2 that ours calls
Baseline; ABLFL is equal (the gate's line, real-6.md:390);
`bds.window.table` is a target of pv.bds-visits-by-name
(BACKLOG.yaml:345). The 44 hinge on the rule by name: none of them has
another record that could be its end-of-treatment value. What does not
hold is what the paragraph makes of the 10 CHG cells (N37).

SME-78. 160 of the 326 repeat a RETRIEVAL record, and the template's
end-of-treatment filter (4 < AVISITN <= 13, L250-L261) cannot take one:
RETRIEVAL has no AVISITN there. The sentence holds.

The other edits. The Verdict paragraph and "Review" state pass 11 as it
reads: it signed `db2abe0`, ran each command of the report again, and
left N35 and N36 not blocking. The std-2c1 wording is the code: std-2c1
runs `_catalog3()` (gates.py:1629), whose check "backlog" (309) reads
`backlog.FILE`, standard/BACKLOG.yaml (compile/backlog.py:34).
real-6.md:496-497 names the three variables. docs/state/real.md:400-404
names pass 11's verdict. Only docs change; ASCII, LF, no user path, and
the lesson check passes.

### Findings

#### Pass 11's findings

- N35: answered in part. The paragraph now says which cells lie on which
  records, and each of its counts holds (above). Its conclusion about
  the 10 CHG cells, and the word to the base session built on it, do not
  (N37).
- N36: closed. real-6.md:496-497 names ASTDT, ASTDTF and ASTDY;
  real-6.md:644-645 says the backlog check reads standard/BACKLOG.yaml;
  real-6.md:353-366 shows the kept output of both runs on `5993a20`,
  which bears out real-6's pass there; docs/state/real.md:400-404 names
  what pass 11 signed.

#### N37. The 10 CHG cells are not reached by `bds.unscheduled.use` (blocking)

real-6.md:545-546 says "So on this data `bds.unscheduled.use` reaches 10
cells, the CHG of the 10 unscheduled records", and real-6.md:778-780
tells the base session that SME-77's "Numbers: none on this data"
"misses 10 cells: the CHG of the 10 records of UNSCHEDULED 3.1". The code
and the data do not bear this out.

The decision writes one working value, `_ELIG`: 'Y' under compete,
`_SCHED` under excluded (catalog@3/templates/bds.unscheduled.use.yaml).
`_ELIG` is read by the baseline candidates, AVISIT, AVISITN and the
end-of-treatment and analysis candidates (open-default@3/adam/advs.yaml:
284, 333, 346, 360, 369) and by the filter of last_analysis_visit
(bds.eot.record.yaml:59). CHG does not read it: CHG is AVAL - BASE on
every post-baseline record with a BASE (advs.yaml:315-322). On this data
the 10 records are post-baseline (one subject, 15 days after TRTSDT), so
neither alternative makes them baseline candidates; no baseline of ours lies
on an unscheduled record, so no BASE moves; and under nominal_visit
their `_AVISITPB` and `_AVISITNPB` are missing whatever `_ELIG` is
(bds.window.table.yaml:69-92), so AVISIT, AVISITN and ANL01FL stay
missing and no end-of-treatment record can repeat them. With `excluded`
in place of `compete`, our ADVS would be the same on this data: the
decision changes no cell, and the template's "baseline only" would not
either. The base session's line (sme-review.md:758-760 on track/base:
"Numbers: none on this data. ABLFL is equal on both sides, and the 10
records of UNSCHEDULED 3.1 have no analysis visit on either side") is
right, with its reason.

The 10 cells differ because of where CHG is derived: ours on every
post-baseline record, the template only where AVISITN > 0 (ad_advs.R
L220-L223), and AVISITN only for BASELINE and WEEK n (L138-L142). On
these 10 records both sides agree that there is no analysis visit; CHG's
scope alone makes the difference. Pass 11 took the first step (N35:
"that of the unscheduled records is 10 cells of CHG", and the 10 cells
that "Numbers: none on this data" "leaves out"); it was wrong there, and
the answer took it over. Blocking: the base session will cite this
section, and the bullet asks it to give SME-77 ten cells its decision
does not produce.

Fix: say that the 10 CHG cells lie on the records of UNSCHEDULED 3.1 but
come from where CHG is derived (ours: every post-baseline record with a
BASE; the template: AVISITN > 0), which no alternative of
bds.unscheduled.use moves, so that on this data the decision changes no
cell; and turn the word to the base session around: "Numbers: none on
this data" stands. docs/state/real.md:402-403 ("10 CHG cells are
unscheduled records") can say "lie on".

#### N38. Smaller points (not blocking)

- The CHG of the 4310 needs CHG's scope too: ours would keep AVAL - BASE
  on those records if they had no analysis visit, since CHG reads no
  AVISIT; there the template's visit rules and its CHG scope together
  make the difference. "The 4310, the 265 and the 44 come from the
  template's rule by name" (real-6.md:547-549) holds for AVISIT, AVISITN,
  ANL01FL, the 265 and the 44; "the other cells" (real-6.md:780-782)
  takes in the CHG of the 4310 as well. standard/BACKLOG.yaml:347 (not
  in this diff) lists CHG among what nominal_visit keeps; whether CHG's
  scope wants a word there or a record of its own is the track std's.
- real-6.md:20-22 and 825-826 say pass 12 ends the review file; with
  this verdict a further pass will.
- docs/state/real.md:403: "N36 (wording)"; N36 also held the output of
  the runs on `5993a20` and the state, as real-6.md:823-825 says.

### Verdict

NOT SIGNED `c2f54b6`. N36 is closed: the two wordings are right, the
kept output of the runs on `5993a20` is shown and is what the files
hold, and the state names pass 11's verdict. N35's counts hold on the
saved tables and the logs: UNSCHEDULED 3.1 is the one unscheduled visit
by the catalog's rule, 4310 = 2060 + 1890 + 360, the 4320 are those and
its 10, the 265 are screening baselines, ABLFL is equal, and 160 of
SME-78's 326 repeat a RETRIEVAL record. Both new command blocks print
what the report shows; the change is docs only, ASCII and LF, with no
user path, and the lesson check passes. One blocking finding: N37, the
claim that `bds.unscheduled.use` reaches the 10 CHG cells of UNSCHEDULED
3.1 and the word to the base session that its "Numbers: none on this
data" misses them; CHG does not read the decision, and on this data the
decision changes no cell. N38 can follow.

## Pass 13 (789a7af)

Reviewer: a fresh-context agent, 2026-12-09. Subject: the answer to pass
12's findings N37 and N38, `git diff c2f54b6 789a7af`: `822023c` appends
pass 12, `789a7af` changes docs/reports/real-6.md and docs/state/real.md
and adds lesson 148 to docs/lessons.md. `789a7af` is the head of
`track/pvkit`, origin/main is `b58f27f`, and the worktree was clean. Line
numbers are those of `789a7af`.

### Scope and method

Read: passes 11 and 12 in full; the diff; in real-6.md the Verdict, the
paragraph on `5993a20` (345-366), "Numbers for SME-76 to SME-78"
(485-610), "For the base session" and "Review"; docs/state/real.md:398-406;
lesson 148 and the rows before it; SME-77 in docs/state/sme-review.md on
track/base; the catalog@3 entry bds.unscheduled.use and the templates of
bds.unscheduled.use, bds.window.table, bds.baseline.rule,
bds.window.tiebreak and bds.eot.record; open-default@3's adam/advs.yaml
(the VS record, and _SCHED to ANL01FL); the backlog record
pv.bds-visits-by-name and the kit's CHG entries in gold/exceptions.yaml;
in the fetch cache, read only, admiral 1.5.0's ad_advs.R L120-L270. Pass
12's rerun.py was read before use and copied to a folder of my own in the
session's scratch folder; the other scripts are my own, on the saved
tables of /root/pvkit/dev, with the project's environment and the
worktree's code.

Not run, per the brief: the gate, `specfirst reproduce`, `specfirst
build`, pytest, the clean-clone script; build/ was read, not changed. What
`excluded` would give is drawn from the kit's decisions compiled both
ways in memory (specs only, no build) and from the saved tables. Pass 12
in `822023c` is the draft its reviewer left in the scratch folder, line
for line; I take it as that reviewer's.

```text
$ python3 rerun.py <worktree> docs/reports/real-6.md
  (each `$ ` line of the report's code blocks run again under WSL in the worktree after
  `. scripts/env.sh`; a git command in a subshell after `eval "$(python -m specfirst.paths)"`)
23 commands, 0 differ        (the report has 23 `$ ` lines; the diff changes none)
$ python -I compiled.py <worktree>
  (the kit's vector compiled as reproduce compiles it, candidate.Machine with the kit's
  datasets and pair: once with bds.unscheduled.use compete, once with excluded)
27 files each, the same paths; one differs, adam/fragments/advs/bds.unscheduled.use.yaml:
  _ELIG's derivation 'Y' against _SCHED
ADVS output columns: 27, the same both ways, no working value among them
the composed ADVS, 55 columns: _ELIG read directly by AVISIT, AVISITN, _BLCAND, _EOTCAND,
  _ANLCAND and the filter of the eot row ("_POST = 'Y' AND _ELIG = 'Y' AND AVAL IS NOT
  NULL AND _AVISITNPB > 5"); through them by _BLRN, ABLFL, BASE, CHG, _ANLRN, ANL01FL;
  _EOTCAND read by nothing (last_on_treatment_value is not the kit's)
$ python -I data.py <worktree> /root/pvkit/dev    (the saved tables, the kit's exceptions)
VS: 29643 records, (STUDYID, USUBJID, VSSEQ) unique; _SCHED N (advs.yaml:255-264) on
  UNSCHEDULED 3.1 only, 10 records
ours: 10 rows on a record with _SCHED N, all collected, one subject, ADT 15 days after
  TRTSDT (_PRE N, _POST Y); ABLFL, AVISIT, AVISITN, ANL01FL missing; CHG = AVAL - BASE;
  none of our 2449 LOV rows repeats one of them
rows where excluded could give another value: _BLCAND 0; AVISIT and AVISITN 0 (_AVISITPB
  missing on all 10); _ANLCAND 0; end-of-treatment candidates (_AVISITNPB > 5) 0
ours: 21315 collected post-baseline rows with AVAL and BASE, CHG on all 21315, 10 of them
  without AVISIT; no CHG on a row on or before TRTSDT or without BASE
reference: CHG on 33904 rows, none where AVISITN is missing or <= 0; AVISITN missing on
  every collected row of AMBUL ECG PLACEMENT, AMBUL ECG REMOVAL, RETRIEVAL, UNSCHEDULED 3.1
shares of pv.bds-visits-by-name: rows 44; AVISIT and AVISITN 4310 and 265; ANL01FL 4310;
  CHG 4320 = the 4310 and the 10 rows with _SCHED N, exactly; the reference's AVISITN and
  CHG missing on all 4320, our AVISIT missing on the 10 only
$ git show track/base:docs/state/sme-review.md    (SME-77)
"Numbers: none on this data. ABLFL is equal on both sides, and the 10 records of
  UNSCHEDULED 3.1 have no analysis visit on either side. ..."
$ python -m specfirst.lessons --against origin/main
lessons: 148 rows, numbered 1 to 148, and none of the new ones is on origin/main
$ specfirst pushcheck commits origin/main..HEAD
pushcheck: origin/main..HEAD: 35 commits, 168 files, 10162 lines scanned; 0 findings
$ python -m specfirst.asciicheck
ASCII check: 1427 files checked, 0 with non-ASCII bytes
$ git diff --stat 822023c 789a7af
docs/lessons.md, docs/reports/real-6.md, docs/state/real.md only (54 insertions, 31 deletions)
$ the four files at 789a7af (git blobs): CR bytes, bytes above 0x7F, tabs, last byte
cr=0 high=0 tab=0 last=0a (real-6.md, real.md, lessons.md, real-6.review.md)
$ git diff c2f54b6 789a7af: added lines that name a user folder, an e-mail address or a token
none
```

What holds, checked against the specs, the template and the data.

The commands. Every command of the report prints, run again, what the
report shows; the diff adds no command and changes none.

SME-77, the visits (real-6.md:536-540). `nominal_visit` sets `_AVISITPB`
to VISIT and `_AVISITNPB` to VISITNUM where `_SCHED` is Y, and missing
elsewhere (bds.window.table.yaml:69-92); AVISIT and AVISITN take them on
an eligible post-baseline row (advs.yaml:324-348). So every scheduled
post-baseline visit is kept, the ambulatory ECG and retrieval visits
among them. The template's rule by name gives these no AVISIT (L134), no
AVISITN (L138-L142) and so no ANL01FL (L241).

SME-77, CHG (541-547). The template derives CHG under `AVISITN > 0`
(L220-L223): in the reference no CHG lies elsewhere, and AVISITN is
missing on every record of the four visits, so on all 4320. Ours derives
CHG where the row is post-baseline with AVAL and BASE (advs.yaml:315-322),
whatever AVISIT: on the saved tables that is every such row, 10 of them
without an analysis visit, the 10 of UNSCHEDULED 3.1. The kit's CHG entry
already cites L218-L223 and its comment says so (gold/exceptions.yaml:
253-273).

SME-77, the decision (552-564). The template writes `_ELIG` alone, and
the kit compiled with `compete` and with `excluded` differs in that one
derivation. On this data `_ELIG` differs on the 10 rows only, the one
visit with `_SCHED` N, and there no reader gives another value: the rows
are 15 days after TRTSDT, so under the kit's baseline rule (`_PRE`:
ADT <= TRTSDT, bds.baseline.rule.yaml:15-23) they are no baseline
candidate either way, and ABLFL, BASE and CHG stay; their `_AVISITPB` and
`_AVISITNPB` are missing, so AVISIT, AVISITN, `_ANLCAND` and ANL01FL stay,
and the filter of the end-of-treatment row (bds.eot.record.yaml:59) takes
them under neither; `_EOTCAND`, which does differ on them, is read by
nothing in the kit's compile and is not output. So `compete` and
`excluded` give the same ADVS here, as the paragraph says, and ABLFL is
in the equal list (390). The base session's line (track/base, quoted
above) stands with its reason, and the bullet of "For the base session"
(791-796) now says so.

The other edits. The Verdict (19-22) agrees with the review file, where
passes 1 to 9 and 12 did not sign and 10 and 11 signed `d804a73` and
`db2abe0`. "Review" (826-846) states pass 11 and pass 12 as they read;
N38's "two wordings" are its second and third points. The paragraph on
`5993a20` changes in "(148 is pass 12's)": the merges renumbered 131 to
147, and 148 came after them. docs/state/real.md:400-406 names pass 12's
verdict and N36's three points. Lesson 148 is true to passes 11 and 12,
has the four cells of every row, follows 147, and is cited where N37 is
told (842) and where the lesson numbers are (353). The change is docs
only; ASCII, LF, no user path.

### Findings

#### Pass 12's findings

- N37: closed. real-6.md:541-547 and 552-564 say that the 10 CHG cells
  lie on UNSCHEDULED 3.1 and come from where each side derives CHG, that
  the decision writes `_ELIG` alone, and that on this data `compete` and
  `excluded` give the same ADVS, which the compiled specs and the saved
  tables bear out (above); 791-796 tells the base session that "Numbers:
  none on this data" stands; docs/state/real.md:404 says "lie on".
- N38: closed. The CHG of the 4310 is in the same bullet as the 10, with
  both scopes (541-547), and 559-562 names both causes; real-6.md:20-22
  and 845-846 say the last pass ends the review file;
  docs/state/real.md:402-403 names N36's three points. BACKLOG.yaml:347,
  which pass 12 left to the track std, is not in this diff.

#### N39. Lesson 148's check names the direct reads only (not blocking)

docs/lessons.md:154 (lesson 148) and real-6.md:552-554 say that CHG does
not read `_ELIG`. Its own derivation does not (advs.yaml:315-322), but it
reads BASE, BASE reads ABLFL, ABLFL `_BLRN`, and `_BLRN` `_BLCAND`, which
reads `_ELIG` (279-313); the compiled ADVS shows the chain. The report
closes that path in its next sentence (the 10 records come after the
treatment start, so they compete for no baseline), so its conclusion
holds. The lesson's check, "whether the variable that differs reads
them", stops at the direct reads: applied as written, it clears CHG on
data where an unscheduled record is the last before the first dose (as
in the entry's probe `only_unscheduled_predose_value`), where `excluded`
moves the baseline and with it BASE and CHG on every later record of the
parameter. Fix: "reads them, directly or through what it reads (CHG
through BASE and ABLFL)".

#### N40. Smaller points (not blocking)

- real-6.md:555-557: "Under `nominal_visit` an unscheduled record has no
  analysis visit with either alternative" holds for a record after the
  treatment start; under `compete` an unscheduled record that is the
  baseline has AVISIT Baseline (advs.yaml:331-332). "a post-baseline
  unscheduled record".
- docs/state/real.md:401-402: "N35 (SME-77's counts are the template's
  rule by name on planned visits)" drops the "mostly" that `c2f54b6` had;
  pass 11's N35 says most, and 10 CHG cells lie on the unscheduled visit
  (which the same line says for N37).

### Verdict

SIGNED `789a7af`. N37 and N38 are closed. The new SME-77 text holds on
the specs, the template and the saved tables: the template derives CHG
only where AVISITN > 0 and its rule by name leaves all 4320 records
without AVISITN; ours derives CHG on every post-baseline record with a
BASE, the 10 of UNSCHEDULED 3.1 included, which have no analysis visit;
`bds.unscheduled.use` writes `_ELIG` alone, the kit compiled both ways
differs in that one derivation, and on this data no reader of `_ELIG`
gives another value, so `compete` and `excluded` give the same ADVS and
the base session's "Numbers: none on this data" stands. The Verdict, the
Review section, the paragraph on `5993a20` and the state say what the
review file shows. Every command of the report prints what it shows; the
lesson check passes; the change is docs only, ASCII and LF, with no user
path. No blocking finding. N39 (lesson 148's check should name reads
through other variables) and N40 (two wordings) can follow.

### Addendum (07c7ad7)

`07c7ad7` answers N39 and N40 in docs/reports/real-6.md,
docs/state/real.md and lesson 148; `fadb750` before it commits pass 13 as
written, the draft byte for byte. Checked: the diff `fadb750 07c7ad7`;
the kit's compiled ADVS (compete) again, the paths from CHG to `_ELIG`;
every command of the report run again (rerun.py: 23 commands, 0 differ);
the lesson check (148 rows, numbered 1 to 148); the three files at
`07c7ad7` (no CR, no byte above 0x7F, no tab, last byte LF) and the added
lines (no user folder, e-mail address or token).

- N39: closed. CHG reads AVAL, BASE and `_POST`; `_POST` and AVAL do not
  reach `_ELIG`, and the one path is CHG -> BASE -> ABLFL -> `_BLRN` ->
  `_BLCAND` -> `_ELIG`. So "CHG's own derivation does not read it; CHG
  reads it only through BASE, that is through which records compete for
  baseline" (real-6.md:554-556) is true, and so is lesson 148's "directly
  or through what it reads (CHG through BASE and ABLFL)"
  (docs/lessons.md:154).
- N40: closed. real-6.md:557 says "a post-baseline unscheduled record";
  docs/state/real.md:402 says "mostly".
- The Review section (847-851) and docs/state/real.md:406-408 state pass
  13 as it reads: it signed `789a7af` with N39 and N40, which do not
  block. "The reviewer of pass 13 read the answer" is this addendum.

The answer holds: no finding.
