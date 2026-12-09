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
