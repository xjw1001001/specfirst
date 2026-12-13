# Review: docs/state/sme-review.md at `8983e5e`

Reviewer: an agent with a fresh context, which wrote none of the list.
Date: 2026-12-04. Read only: no gate, test, build, network or model call;
no file changed but this one.

Under review: docs/state/sme-review.md on `track/base` at `8983e5e` (740
lines, ASCII, no line over 79). The branch holds `main` at `8cdb852`:
`git diff --stat 8cdb852 8983e5e` shows this one file and nothing else, so
the merge brings the list to `main` for the first time.

## What I checked, and how

1. Facts and citations, all 34 points, not a sample.
   - SME-01 to SME-19: the line, ID, status and class of every record in
     kits/cdiscpilot01/gold/decisions/safety.jsonl (17 `conflict` and 2
     `asked`, each at the line the point gives); every quote a point
     names, against the record's citations; the house defaults the points
     name, against standard/houses/open-default@2/defaults.yaml; the
     summaries against docs/reports/issue-31.md ("The decision records of
     the two tables"), PLAN.md 4.5 and 4.8, ADR-022 decision 7 and the
     answer of 2026-11-22; the layout
     kits/cdiscpilot01/gold/layout/Out14-1-1.yaml; `gates.PILOT_GRIDS`.
   - SME-20 to SME-34: each "Where" and "Source" opened at the section it
     names: efficacy.jsonl; ADR-002, 003, 007, 008, 015, 016, 019, 023;
     the reviews of real-2 (F9), real-5a, real-5b, real-5b-answers, std-1
     (17), gen-1a (F26), catalog-2c (G5) and gen-2b (H2, H8); the reports
     real-2, real-3, real-5a, real-5b, gen-1a, gen-2b, catalog-2c,
     read-1a; the state files; gold/exceptions.yaml (counted: 22 + 1 + 1
     + 1 `results`, 59 + 60 minima and maxima, 4 medians);
     src/specfirst/score/pilot.py (`ROWS`), gen/reference.py,
     gen/probes.py, gen/core_findings.yaml; the catalog@2 entries; the
     mmrm registry entry; the test the point names.
   - The commits cited: `34bbc14`, `78deab1` and `c3676a7` are on the
     first-parent line of `main` at `8cdb852`.
2. Completeness: `git -C D:\trial_work\specfirst grep -n -i "pending SME
   review"`; the same for "per recommendation", for a line that ends in
   "pending SME" (the phrase broken over two lines), and for "SME-NN".
3. Classification, 4. internal consistency, 5. a cold reading: findings
   below.

## Completeness: every "pending SME review" outside the list

| Where | Point |
| --- | --- |
| docs/decisions/ADR-003.md:654-655 | SME-33 |
| docs/decisions/ADR-003.md:678-679 | SME-26 |
| docs/decisions/ADR-007.md:266-267 | SME-34 |
| docs/decisions/ADR-023.md:187-188, 329-330 | SME-34 |
| docs/decisions/ADR-023.md:230-231, 326 | SME-32 |
| docs/reports/gen-2b.md:22-23 | SME-32, SME-34 |
| docs/reports/gen-2b.md:61-62 | SME-32 |
| docs/reports/gen-2b.md:82 | SME-34 |
| docs/reports/gen-2b.review.md:692, 797 | SME-34 |
| docs/reports/gen-2b.review.md:757 | not carried: S1 |
| docs/reports/real-3.md:17, 635 | SME-26, SME-33 |
| docs/reports/real-3.md:205, 593 | SME-33 |
| docs/reports/real-3.md:217, 578, 618 | SME-26 |
| docs/state/gen.md:61-63 | SME-32, SME-34 |
| docs/state/gen.md:455 | SME-32 |
| docs/state/gen.md:177-178, 469-470 | SME-34 |
| docs/state/real.md:131-132 | SME-26, SME-33 |
| docs/state/real.md:296 | SME-26 |
| docs/state/real.md:300-301 | SME-33 |
| kits/cdiscpilot01/gold/exceptions.yaml:305 | SME-33 |
| kits/cdiscpilot01/gold/exceptions.yaml:802-803 | SME-26 |
| src/specfirst/gen/probes.py:137 (no number) | SME-34 |
| src/specfirst/gen/probes.py:558-559 (no number) | SME-32 |
| tests/unit/test_gen_probes.py:531 (no number) | SME-34 |

Every SME number cited outside the list (SME-01, 26, 32, 33, 34) exists in
it. One place does not map in substance: gen-2b.review.md:757 marks a
domain point of its own pending SME review, and SME-34 does not carry it
(S1).

## Findings

### S1 (blocking) SME-34: SDTMIG given as the answer it does not give

SME-34 asks whether a dosed subject can have "a planned arm but no
randomization record" (sme-review.md:629-632) and recommends "no", with
the source "SDTMIG v3.4 DM, a subject not assigned has ARMCD and ARM null
... in a randomized design assignment is randomization" (:641-645). The
records it cites say the randomization record is the DS record RANDOMIZED
and that SDTMIG does not require it:

- docs/decisions/ADR-023.md:179-182: "SDTMIG does not ask for a
  disposition record RANDOMIZED", so the short form means data "whose
  study records one for every subject with an arm".
- docs/state/gen.md:174-177: the same.
- docs/reports/gen-2b.review.md:743-758 (H8, item 1): no rule of SDTMIG
  v3.4 makes RANDOMIZED in DS a required record, "so a dosed subject with
  an arm and no such record need not break SDTMIG"; and, at :757, "(A
  domain point: per recommendation, pending SME review, like the premise
  itself.)"

The premise is a property of the data (every subject with an arm has a DS
record RANDOMIZED: ADR-007.md:265-266; CLAUDE.md:59), which the generator
meets by construction (tests/unit/test_gen_probes.py:529-538), not a rule
of SDTMIG. Read cold, SME-34 tells the SME that SDTMIG settles the
question, and the domain point that H8 marks pending SME review is not in
the list. Besides, the premise in option A stands in quotation marks
(:636-637), but no file of the repository has that text (git grep for
"subject without a randomization" finds only this file); the written
premise is "the study records a randomization for every subject with an
arm".

Fix: ask what the records ask (is it sound to assume that every subject
with a planned arm has a DS record RANDOMIZED, which SDTMIG v3.4 does not
require?), say that SDTMIG does not decide it, cite H8 and ADR-023
decision 4, and quote the premise as written or drop the quotation marks.

### S2 (blocking) SME-13: the gates that count Out14-3-1-1 are out of date

sme-review.md:282-283: "the gates that count it (`gates.PILOT_GRIDS`:
real-3a, real-5a, issue-31) change". Since real-3, in `main` since
`78deab1`, `PILOT_GRIDS` holds the five outputs
(src/specfirst/gates.py:336-338), and the gate real-3 counts them in three
checks: "trace of the grids" (:860-861, its loop over `PILOT_GRIDS` at
:680), "grids" (:863) and "review" (:867; `REAL3_REVIEW_OUTPUTS =
tuple(PILOT_GRIDS)` at :660). ADR-003.md:689-690 says so: the gate real-3
holds the five outputs, "so the gates real-3a, real-5a and issue-31 count
them too". The header says the list is up to date with `main` at
`8cdb852`. Fix: add real-3.

### S3 (blocking) SME-12: B leaves the minimum and maximum of height as is

sme-review.md:267: "the text of the minimum and maximum of age and height
changes". The build already prints the minimum and maximum of height with
one decimal: kits/cdiscpilot01/gold/layout/Out14-1-1.yaml:151-152 (pattern
"XX.X"; the comment at :13-17 says why). Those of age (:59-63) take the
operation's pattern "XX" and print no decimal. Template 3's one decimal
(B) therefore changes the text of age's minimum and maximum only; for
height A and B give the same text. The question (:257-260) reads as if
both rows differed. Fix: say that only age's minimum and maximum change
(whole numbers become "xx.x"); height shows one decimal already.

### S4 (does not block) "per recommendation" where the list says none

:101-103 says that marking SME-01 "per recommendation, pending SME review"
is work for track real; :119-120, :137-138, :358-359 and :376-377 say
"marking it is work for track real" for SME-02, 03, 18 and 19. But :32-36
and :53-58 say that no source names a recommendation for SME-01 to SME-19
and that the base session does not apply the general order, and each of
the five reads "Recommended: none for this record". A record cannot be
marked "per recommendation" when the list says it has none. Say "pending
SME review" alone, or say what marking means.

### S5 (does not block) Wording of the header and the headings

- :14, "SME-26 settled": SME-26 is still one of the 34 points pending SME
  review; what is settled is the owner's answer A of 2026-11-23. "SME-26
  taken (the owner's A; its class per recommendation)" says it.
- :14-15, "SME-32 to SME-34 added", in a sentence dated 2026-12-04: SME-32
  came in `ece35b4` (2026-11-23), SME-33 and SME-34 in `18cfdee`
  (2026-11-27).
- :438, "Results and display (real-2, real-3a)", holds SME-26 and SME-33,
  which are real-3's. "## Track read", "gen" and "std" go straight to
  "####".

### S6 (does not block) Points whose question is mostly the owner's

Each has a domain part, but the question as asked is one that the list's
own last section gives to the owner (scope, a reading of PLAN.md, the
catalog's types). Showing them to the SME is not wrong; each point should
say which part is the SME's.

- SME-21: the SAP's Toeplitz fallback is not in dispute; the question is
  whether to implement it now or before a study needs it, an order of
  work.
- SME-22: how to read the classes of PLAN.md 4.5 and how to score a
  record whose documents contradict; :721-722 gives "readings of PLAN.md"
  to the owner.
- SME-30: list or set is the catalog's slot type and the scorer's
  comparison (ADR-008.md:292-293: "for the catalog to say"); a change is a
  new catalog version with an ADR. The domain content is small.
- SME-24: option B needs an alternative that no catalog entry has; it is
  the question of rule I9 and listed groups, which :734-735 gives to the
  owner "without a domain question". Cross-reference the two.
- SME-13: the reading of SAP 13.1.1 is the SME's; taking Out14-3-1-1 out
  of gold is scope, as :59-61 says. Split the two in the point.
- SME-25: the padding and the place of the sign are our registry's
  display convention; no clinical question is at stake.

Nothing in "Not for the SME" looked like a domain question that belongs
in the list. Two items there are stale after the update to `8cdb852`:
the second pilot task (:705-706) was answered on 2026-11-19, no more runs
(ADR-016.md:143-146); "the rework of the probes before the gate of the
full gen-2" (:716-717) is what gen-2b did (ADR-023.md:1-10).

### S7 (does not block) SME-28 and SME-34 hang together

SME-34's source gives a subject not assigned ARMNRS "NOT ASSIGNED"
(:642-643). SME-28 reports that CDISC CORE rules for SDTMIG v3.4 refuse
that reason beside an actual arm and a reference period, one of them
naming "UNPLANNED TREATMENT" (:580-584; gen-1a.review.md:1049-1053); a
dosed subject who was not randomized has both. An answer B to SME-28
changes the DM record whose shape SME-34's premise describes. Ask the SME
to take the two together.

### S8 (does not block) SME-12 and SME-33: one behaviour, two ways

In the demographics the example also shows the minimum and maximum with
the decimals of the data under the operation's pattern "XX"
(Out14-1-1.yaml:13-17), and the grid follows it ("XX.X"); for temperature
the same behaviour is classed `reference_error` (SME-33). SME-33 says "The
demographics go the other way, because their SAP template shows decimals
(SME-12)" (:542-543), true to real-3.md:202-204, but only the layout file
tells a cold reader that the example's pattern is "XX" in both places.
One sentence would let the SME judge the two alike.

### S9 (does not block) SME-18: the general order and the numbers

"The documents are silent, so the reference decides: A" (:353-354)
presumes the reference holds a partial exposure date to speak through;
the point says the documents do not say whether the pilot has one
(:360-361). If it has none, the order of PLAN.md 4.8 (PLAN.md:377-379)
falls to the house default, `not_completed` (B; defaults.yaml:18). Here
"the reference" is CDISC's example; PLAN.md names the reference ADaM.
And the documents say more than the point gives: the pilot's P4 matrix at
the house vector (issue-31.md:247-248) classes `trt.date.imputation`
`unseparated`, and with two alternatives (catalog@2) that means
`first_day_of_month` changed nothing in the study against
`not_completed`, other decisions at the house's values (ADR-019.md:104).
The same line classes `trt.start.source`, `ae.start.imputation` and
`ae.teae.start` `unseparated`; the "Numbers" of SME-01 to 03 could cite
it, with its limits (another vector; catalog alternatives only, which do
not include their options B).

## What holds

- All 19 records of SME-01 to SME-19 stand at the lines, with the IDs,
  statuses, classes and quotes given; the house defaults named (SME-01,
  02, 05, 06, 08, 10, 18, 19) are those of open-default@2; the five
  points of ADR-022's option B (SME-07, 08, 12, 15, 17) are the five
  conflicts of mask decimals. Apart from S2 (SME-13) and S3 (SME-12),
  their facts hold.
- SME-20 to SME-33 cite sections that exist and say what the points say,
  the counts included (24 + 1 classes, 69 and 68 quartiles, 3,734
  formatted values, 119 = 59 + 60, 63 of 126 cells, 4 medians in 56
  records, the eight rows of `ROWS`).
- Header: 34 points, 27 + 1 + 4 + 2; SME-01 to SME-34 each once; every
  point has its six fields; the cross-references SME-12, SME-13, SME-28
  and line 11 resolve.

Verdict: NOT SIGNED of 8983e5e; blocking: S1, S2, S3

# Pass 2

Same reviewer, same limits: read only, no gate, test, build, network or
model call; no file changed but this one. Date: 2026-12-04.

Under review: docs/state/sme-review.md at `67445fb` on `track/base`, read
as `git diff 8983e5e 67445fb` (`4e64e8f` has the fixes, `67445fb` rewraps
one line). Between `8983e5e` and `67445fb` only this list and this review
file change. The list is ASCII, LF, no line over 79. `git grep -n -i
"pending SME review" 67445fb` finds the same 28 lines outside the list
and this file as in pass 1: no new place to map.

## The findings of pass 1

- S1, settled but for S10. SME-34 (:643-673) now asks whether the premise
  holds, says SDTMIG v3.4 does not require the record RANDOMIZED (H8),
  cites H2, H8, ADR-023 decision 4, docs/state/gen.md and the test, and
  quotes the premise as CLAUDE.md:59 words it ("a randomization recorded
  for every subject with an arm": checked, word for word). Its source now
  says that neither SDTMIG nor the catalog's recipe makes the record
  required. H8's domain point is SME-34's question; no number is needed.
- S2, settled. SME-13 names real-3 among the gates of `gates.PILOT_GRIDS`
  (:290-291), as src/specfirst/gates.py:860-867 has it.
- S3, settled. SME-12 (:267-272): only age's minimum and maximum change
  under B; height prints `XX.X` already (Out14-1-1.yaml:151-152).
- S4, settled. SME-01 (:103-105) says "pending SME review"; for SME-02,
  03, 18 and 19 "marking it" no longer implies a recommendation.
- S5, settled in substance. The header (:13-16) gives the dates and says
  SME-26 is still pending; the heading (:450) names real-3; the sentence
  on the review points to this file. Left: the tracks read, gen and std
  still go from "##" to "####" (style). See S11 for one date.
- S6, stands as the owner's choice: SME-21, 22, 24, 25 and 30 stay in the
  list without a note of which part is the SME's. Not blocking, as in
  pass 1. The two stale owner items are gone, each with a note in
  brackets that is true (ADR-016.md:143-146; ADR-023, gen-2b).
- S7, settled. SME-28 (:605-606) and SME-34 (:672-673) point to each
  other; the CORE rule says what gen-1a.review.md:1052-1053 quotes.
- S8, settled. SME-12 (:273-274) and SME-33 (:559-560) point to each other
  and say which way each goes.
- S9, settled. SME-18 (:364-373) gives the house default as the fallback
  of PLAN.md 4.8 and cites the P4 matrix of issue-31.md:247-248, scoped to
  the house vector, as ADR-019.md:104 allows.

## New findings

### S10 (blocking) SME-34: `pop.safety.rule` is not "never separable"

:645-646: "The decision `pop.safety.rule` stands in `probes.REACHES` as
never separable (kind (a))." Its row of `REACHES`
(src/specfirst/gen/probes.py:131-138; ADR-023.md:148) makes it applicable
in a table on the safety set by actual treatment, from DM.ACTARM or the
first exposure record; gen-2b.md:229-230: "applicable in kits 1 and 10 (by
actual treatment) and read, unseparated on its premise, in kits 4, 6, 7
and 9". Kind (a) is the case of a table by planned treatment
(docs/state/gen.md:165-166). The sentence after it ("Data that break the
premise separate the two rules in a table by planned treatment") narrows
it, but the first sentence states the wrong fact. The text of `8983e5e`
had it too ("kind (a), never separable"); pass 1 missed it. Fix: "never
separable in a table by planned treatment (kind (a))".

### S11 (does not block) The date of SME-26's recommendation

:14-15: "SME-26 has a recommendation since 2026-11-27". The owner picked
A on 2026-11-23 (SME-26 itself, :526-527; ADR-003, point 13), and the
class `rule_choice` was per recommendation, pending SME review, in
exceptions.yaml from `900978e` (2026-11-23). 2026-11-27 is when this list
recorded it (`18cfdee`). Read as the list's own history the sentence
holds; "recorded here on 2026-11-27" would say so.

Verdict: NOT SIGNED (pass 2) of 67445fb; blocking: S10

# Pass 3

Same reviewer, same limits. Date: 2026-12-04.

Under review: docs/state/sme-review.md at `d6ff6aa` on `track/base`, read
as `git diff 67445fb d6ff6aa`: two hunks of the list (the header, SME-34)
and pass 2 of this file, committed as written. The list is ASCII, LF, no
line over 79. `git grep -n -i "pending SME review" d6ff6aa` finds the same
28 lines outside the list and this file: nothing new to map.

## The findings of pass 2

- S10, settled. SME-34 (:646-649) now reads "never separable in a table
  by planned treatment (kind (a)); in a table on the safety set by actual
  treatment it is applicable", and ties the premise to the first. That is
  the row of `REACHES` (src/specfirst/gen/probes.py:105-106, 131-138) and
  ADR-023.md:148 and 174-177. The new Numbers line (:673-676) matches
  docs/reports/gen-2b.md:229-230 (applicable in kits 1 and 10; read,
  unseparated on its premise, in kits 4, 6, 7 and 9). Kits 4, 7 and 9
  have their table on the efficacy-evaluable set, which the generator
  reads by planned treatment (`_READS_PLANNED`, probes.py:107-109;
  gen-2b.review.md, H8 item 2), so "a table by planned treatment" covers
  all four.
- S11, settled. The header (:13-17) gives SME-26's recommendation as the
  owner's answer of 2026-11-23, recorded in the list on 2026-11-27
  (`18cfdee`), still pending SME review; it agrees with SME-26 (:526-527).
- S5's heading levels stay; style, not blocking.

## New

### S12 (does not block) Actual treatment taken to be the planned one

SME-34's "in a table on the safety set by actual treatment it is
applicable" (:647-648) holds when the actual treatment comes from
DM.ACTARM or the first exposure record; with `trt.actual.source` at
`same_as_planned` the row does not apply (probes.py:132-133), and
ADR-023.md:174-175 counts that case with the planned one ("or by actual
treatment taken to be the planned one"). The SME's question, the premise,
does not change. Adding those six words would make the sentence exact.

Nothing else is new: the rewrapped header line (:16, "SME review.
Checked against `main` at") is short, which is style.

Verdict: SIGNED (pass 3) of d6ff6aa

# Pass 4

Reviewer: an agent with a fresh context, which wrote none of the list.
Same limits as passes 1 to 3: read only, no gate, test, build, network or
model call; no file changed but this one. Date: 2026-12-04.

Under review: docs/state/sme-review.md at `09507c2` on `track/base`, read
as `git diff d6ff6aa 09507c2`: five commits of the list (`90930b2` to
`09507c2`) after pass 3 (`70039d5`). The checkout, `d963d97`, is `main`
at `dcc5757` plus the list (`git diff dcc5757 HEAD` shows that one
file). A bare ":N" below is a line of the list at `09507c2`.

## What I checked

1. Every line of safety.jsonl the list cites (SME-01 to SME-19 and
   `demo.age.groups`): ID, unit, status and class on the checkout, and
   the column "Line on `main`" of std-2a.md:463-484 against `8cdb852`.
   efficacy.jsonl, gold/exceptions.yaml, the layouts, ADR-022 and
   docs/state/real.md have not changed since `8cdb852`.
2. The new "Numbers" of SME-01 to 04, 18 and 19 against the smefacts
   output (std-2a.md:237-288), the other values (std-2a.md:201-220), the
   evidence per point (std-2a.md:291-319), the house defaults
   (standard/houses/open-default@2/defaults.yaml:16, 18, 44), and what
   each count counts (src/specfirst/machine/smefacts.py:67-140).
3. SME-35 to SME-42 against their records (safety.jsonl:4, 14, 18, 20, 21
   and 22: statement, status, class, every quote), std-2a.md:320-453,
   ADR-024 decisions 3, 5 and 7, ADR-025 decisions 6 to 8 and point A,
   ADR-022 decision 7 (ADR-022.md:188-203), standard/BACKLOG.yaml, the
   layouts of Out14-3-3-1a and 1b (the 96 of SME-37), Out14-1-1 and
   Out14-3-1-1, and gold/exceptions.yaml at the End of Treatment cells.
   For SME-36 I
   read the pinned define-adam.xml in the WSL cache, by its path, at the
   ItemDefs ADVS.ABLFL and ADVS.BASE.
4. `git grep -n -i "pending SME"` outside the list and this file, against
   the 28 lines of pass 3; the record schema version 0
   (standard/schemas/decision-record.schema.json).
5. Header, counts, the six fields of all 42 points, ASCII, LF, line
   length, and the rest of the list for text the change makes stale.

## Findings

### S13 (blocking) SME-41: the house default `emergent` on the pilot

:883-885 names the house default of ADR-024's new entry `emergent`,
"(admiral's `derive_var_trtemfl`; SAP 11.2)"; :878-879 calls option B
"emergent" too; :886-893 says B "also leaves the 11 events N" and the
SAP's rule for a partial date leaves them N. That holds for SAP 11.2, not
for `emergent`, which is the house's fixed rule of today
(ADR-024.md:135-140): it makes every event without an analysis start
date emergent, a year alone included. std-2a.md:172-175: "only the
house's fixed rule would flag them"; std-2a.md:300-302: "Under the
house's fixed rule they would be emergent unless they ended before the
first dose"; ADR-025.md:146-153. SAP 11.2 backs `emergent` only for a
completely missing date, which the pilot does not have. Read as written,
the SME takes the house default for the SAP's reading and is told it
changes nothing on the pilot; under it up to 11 values of TRTEMFL change
(std-2a did not count how many of the 11 ended before the first dose).
The house default is also a recommendation taken: ADR-024.md:125-126
puts all of decision 7 per recommendation, pending SME review, and
SME-41 does not mark it.

Fix: name the third reading in Options or Numbers: `emergent`, the house
default (admiral's rule), flags the 11 unless they ended before the
first dose (std-2a), while SAP 11.2 imputes only a completely missing
date; and mark the house default per recommendation, pending SME review
(ADR-024).

### S14 (blocking) SME-35: a backlog item that does not exist

:752-753: "Version 3 of the standard takes it up (BACKLOG
`i24.last-record-any-dose`)". standard/BACKLOG.yaml has no such ID; the
item is `i24.last-record-fallback` (BACKLOG.yaml:236-238), as
std-2a.md:55 and 160 and ADR-025.md:233 name it. The review of std-2a had
it renamed because "any dose" named the wrong cause: the dose plays no
part on the pilot, the gap is the fallback condition
(std-2a.review.md:193-213, fixed at std-2a.review.md:459-460). The list
sends the SME to a source that is not there, under the cause the review
dropped. Fix: `i24.last-record-fallback`.

### S15 (does not block) SME-02 and SME-03 are counted under SME-41's A

- SME-02 (:135-139): the 59 cells of `not_completed`, TRTEMFL 6
  included, are counted with Pilot 7's rule for an event without a start
  date, the socket of TRTEMFL carrying `custom:teae-no-start-date`; under
  the house's fixed rule those 15 records would be emergent unless they
  ended before the first dose (std-2a.md:298-302). The list leaves that
  out; "(SME-41)" at :136 points to the 11 only.
- SME-03 (:156-157): "only the 54 AE records ... could B add". smefacts
  counts ASTDT < TRTSDT (smefacts.py:102-104), which leaves out the 11
  records without ASTDT; each starts in a year before its subject's
  treatment start (:888-889), so before the first dose too. The bound
  holds while SME-41 keeps A (std-2a.md:303-305 has the same gap).

Fix: "under SME-41's A" in both, as std-2a says for SME-02.

### S16 (does not block) SME-18: the condition of the general order is met

:379-384 keeps "the reference decides: A" with "If the reference has no
partial exposure date to go by, PLAN.md 4.8 falls to the house default
(B)" (pass 1, S9). The new Numbers (:387-389; std-2a.md:253-254 and
313-315) say the pilot has none. By the list's own reading the general
order is now B: say so, or say what the reference still goes by (the
record cites nothing: safety.jsonl:5). No number changes either way.

### S17 (does not block) SME-37 meets cells of SME-33

Under B the End of Treatment row Min, Max of temperature changes in 2 of
the 6 cells of Out14-3-3-1a (r265) and in r499 and r505 of 1b
(std-2a.md:402, 430, 433). Every End of Treatment minimum and maximum of
temperature is one of SME-33's `formats` entries (11 at
`AnlsGrouping_09_Visit_11`, gold/exceptions.yaml:355-791), recorded as a
difference of pattern only; under B those cells would differ from
CDISC's example in value. All 69 cells per grid would then differ from
the example, which matches A (:792), each an entry `rule_choice` (the
rule of :87-90). "Take with SME-33" and that sentence would show it.
SME-26's End of Treatment median (exceptions.yaml:813-816) is in r503,
which does not change (std-2a.md:442-444).

### S18 (does not block) SME-38: two of its three questions have no options

The question (:804-810) asks three things: is "*100" a slip; does
`SignificantDigits="1"` state a stored rounding; is half away from zero
the rule for a tie. The options (:814-815) answer the first only. The
other side of the second is the house's own: `demo.bmi.rule` of
`catalog@2` keeps BMIBL at full precision and rounds once, at display
(standard/BACKLOG.yaml:107-109, `i12.bmi-unrounded`, done); of the
third, half to even (the same 253 values, std-2a.md:271-273). Naming
them lets the SME answer each part. And "none in a grid of the kit"
(:823) holds while SME-09 keeps A: its B takes the rows of SAP 9.2,
which name BMI (:240-241). "Take with SME-09".

### S19 (does not block) SME-36 and SME-37: what A rests on

SME-37's "Recommended" (:789-791) gives the source of the question and
of B (SAP 11.6), none of A; A's are the reference ADaM, which :792
names, and CDISC's example, whose End of Treatment results A reproduces.
SME-36 (:769-771) is alike. By the general order the list derives for
SME-01 to 19 (:45-56: the documents decide; ADR-015's answer 1, gold
follows the document) both would take B, as SME-04 does (:170-171), and
so would SME-35. The points say that the owner's answer keeps the
build's value, which is true; one clause saying the general order would
give B shows the SME that A rests on that answer and on the reference,
not on a document.

### S20 (does not block) SME-39 and SME-40: the mark and the source

- SME-39 (:841-843) puts both terms "per recommendation, pending SME
  review (ADR-024)". ADR-024.md:98-99 marks "the purpose term" only;
  "HOUSE DEFAULT" (ADR-024.md:90-92) has no mark there. Keeping both
  under review is the safer reading; say that the list adds the reason
  term.
- SME-40 (:859-860) gives the source of B and none of the recommended A;
  ADR-024.md:109-119 gives none either (the refusal is the house's own,
  `i17.positions-refused`). Say so, as SME-20 and SME-22 do ("No source
  in the docs").

### S21 (does not block) ADR-024 decision 7: two items no point carries

ADR-024.md:125-126 marks every item of decision 7 per recommendation,
pending SME review. Three map: `trt.end.source` (SME-35),
`ae.teae.no_start` (SME-41; see S13), `demo.bmi.rule` (SME-38). Two do
not: `bds.eot.record` (ADR-024.md:151-154), SME-37's rule as an
alternative "only if a public source other than the pilot's own build
states it", which SME-37 does not mention; and `pop.efficacy.rule`,
`post_baseline_records_of_scales` (ADR-024.md:141-143, the SAP's section
6). Its pilot record `custom:pop-efficacy-scales` is stated and 0 subjects
differ (std-2a.md:268-270), so it may hold no SME question; then the
list should say so, or ask std-2 to narrow the mark.

### S22 (does not block) SME-19: records added, subjects counted

:413-415: "a list with REMOTE adds its 156 records to the related rows".
The rows of Out14-3-1-1 count subjects (Out14-3-1-1.yaml:30, "Number of
subjects with at least one event"): a related row gains only those of
REMOTE's 72 subjects not already counted under POSSIBLE or PROBABLE.
std-2a counted records (std-2a.md:255-258, 316-319). As it stands the
SME may expect a count 156 higher. Say "156 records of 72 subjects; how
many subjects are new, std-2a does not count".

### S23 (does not block) Text the change leaves stale

- :66-69: "It is std-2's work once std-2 takes the file over
  (ADR-022)"; :91-92 says std-2 holds it since std-2a.
- :113-115, 133-134, 154-155, 385-386, 408-409: marking the record "is
  work for track real". :91-94 moves the work to std-2 and says record
  schema version 0 has no field for the mark (true:
  decision-record.schema.json has `additionalProperties` false, and
  ADR-024's version 1 adds none). "is cited, not marked (above)" agrees.
- :95-97: "std-2a gives the data's evidence for the open "Numbers"
  lines". It does for SME-01 to 04, 18 and 19; SME-06, 09, 11 and 16
  still say the documents give no count, and std-2a.md:310-312 adds
  nothing to SME-05 to 17. The header (:18-20) is exact; say the same.
- "Not for the SME" (:951-953): the amount of the kept dry run made again
  with F7 (ADR-024 decision 8 and point A; docs/state/std.md:166-168) is
  spending money that waits for the owner.

### S24 (does not block) Small things

- SME-35 to SME-42 give no line of safety.jsonl; SME-01 to 19 do, and
  std-2a.md:485-490 has them (SME-35 4, SME-36 20, SME-37 22, SME-38 14,
  SME-41 18, SME-42 21).
- SME-36 (:762-763, 771) names ADVS.ABLFL as a source; its record cites
  ADVS.BASE only (safety.jsonl:20). The text is right: the pinned
  define-adam.xml has ItemDef ADVS.ABLFL with Comment="VS.VSBLFL". The
  record could cite it.
- SME-18 (:389-391): "alternatives" stands alone on a line.

Note, settled and not judged: the owner approved ADR-024's text on
2026-12-04, and its Status line (ADR-024.md:3) still reads "proposed".
SME-39 (:837) says the text is approved; SME-39 and SME-40 (:844, 861)
say "proposed; nothing is built", which matches that line and the fact
that std-2c has not started.

## What holds

- Header and counts: 42 points, 27 + 1 + 4 + 10; SME-01 to SME-42 each
  once, each with its six fields; "Added since" matches the commits
  (`90930b2` to `09507c2`, all 2026-12-04); `dcc5757` is std-2a's merge
  and `main`. ASCII, LF, no line over 79.
- Lines: all 21 cited lines of safety.jsonl hold with ID, unit, status
  and class (the repeated `tfl.*` IDs told apart by unit); the old lines
  in std-2a.md:463-484 are those of `8cdb852`. efficacy.jsonl is
  unchanged, so SME-20 to 22 stand.
- Coverage: the 22 conflicts of safety.jsonl are SME-01 to 17 and SME-35,
  36, 37, 38 and 41; its 2 asked records are SME-18 and 19; SME-42 is the
  one stated on a reading (ADR-025.md:155-163).
- SME-01 to 04, 18 and 19: 254 subjects and 0 differ; 1,165, 11 and 15,
  6 of the 15 emergent; 59 = 3 x 15 + 6 + 5 + 3; 54 of 28; 591 complete,
  585 and 6 missing; the AEREL counts; the house defaults
  `first_ex_with_dose`, `first_of_month_not_before_first_dose` and
  `not_completed`; the failing values for want of TRTSDTM and TRTSTMF.
- SME-35 to 42: every quote stands in its record's citations
  (safety.jsonl:4, 14, 18, 21, 22) or in ADR-024 (SME-39); the numbers
  match smefacts and std-2a.md:324-453 (6 subjects, VISITNUM 4 to 12, 4
  with an earlier end, 0 of 254; 2,783; 2,496 and 1,220; 253, none on a
  half; 1,165, 15 and 11; 2,060 and 360; 300 of 30, 60 of 6). "69 of the
  96 cells" holds: 4 statistic rows x 4 parameters x 6 cells in 1a (3
  arms, observed and change: Out14-3-3-1a.yaml:30-33), 8 x 4 x 3 in 1b;
  the counts per row at std-2a.md:386-433 sum to 69 in each grid. 10^8
  holds. The statuses follow ADR-022 decision 7, and the options state
  both sides, but for S13 and S18.
- The mark: "per recommendation, pending SME review" stands at each of
  SME-35 to 42; SME-01 to 19 still read "Recommended: none". Of the 9
  lines `git grep` finds outside the list since pass 3 (ADR-024:98, 126;
  ADR-025:197; std-2a.md:584; std-2a.review.md:101, 258, 520;
  std.md:177; test_safety_records.py:54), each maps to SME-35 to 42 but
  ADR-024:126 in part (S21).

Verdict: NOT SIGNED (pass 4) of 09507c2; blocking: S13, S14

# Pass 5

Reviewer: as in pass 4, an agent with a fresh context, which wrote none
of the list; same limits. Date: 2026-12-04.

Under review: docs/state/sme-review.md at `fd00542` on `track/base`.
`4a1ece0` answers pass 4 (`git diff 09507c2 4a1ece0`) and commits pass 4
as written (this file at `fd00542` holds it unchanged). `fd00542` merges
`main` at `45c48db`: ADR-024 (Status: accepted on 2026-12-04; "The
owner's answers") and docs/state/std.md change, the list does not (the
same at `4a1ece0` and `fd00542`). kits/, standard/, src/, std-2a.md and
ADR-025 are unchanged since `d963d97`, so the sources of pass 4 stand.
The list is ASCII, LF, no line over 79. `git grep -n -i "pending SME"`
outside the list and this file finds 41 lines at `d963d97` and at
`fd00542`: no new place. A bare ":N" is a line of the list at `fd00542`.

## The findings of pass 4

- S13, settled. SME-41 (:914-938) has three options: A, not emergent; B,
  SAP 11.2; C, `emergent`, admiral's rule: every event without an
  analysis start date is emergent unless it ended before the first dose,
  a year alone included (std-2a.md:172-175, 300-302), with "ADR-024 cites
  SAP 11.2 for C too; SAP 11.2 imputes only a completely missing date"
  (ADR-024.md:138-143; safety.jsonl:18). The house default is marked per
  recommendation, pending SME review (ADR-024, decision 7) at :924-925.
  Numbers: none between A and B; under C up to 11 values of TRTEMFL,
  uncounted.
- S14, settled. :767: `i24.last-record-fallback` (BACKLOG.yaml:236-238).
- S15, settled. SME-02 (:138-141) counts under SME-41's A and gives C's
  case (std-2a.md:298-302); SME-03 (:160-161) bounds the 54 by SME-41's A.
- S16, settled. SME-18 (:386-388): the general order is now B, no number
  changes.
- S17, settled but for S25. SME-37 (:822-827) is taken with SME-33, with
  2 and 2 changed cells (std-2a.md:402, 430, 433) and the 69 entries
  `rule_choice` per grid under the rule of :87-90.
- S18, settled. SME-38 (:841-846) gives both sides of all three parts:
  storage B as `demo.bmi.rule` of catalog@2 (BACKLOG.yaml:107-109); half
  to even gives the same 253 values (std-2a.md:271-273); :854 and
  :860-861 tie the grid to SME-09.
- S19, settled. SME-35 (:761-763), SME-36 (:785-787) and SME-37
  (:807-809) say A rests on the reference and the general order would
  take B. See S27 for SME-35's source.
- S20, settled. SME-39 (:875-876) says ADR-024 marks the purpose term
  only (ADR-024.md:101-102); SME-40 (:894-896) gives no source for A.
- S21, settled. :738-744 maps decision 7; the fifth item holds no
  question: the SAP states it (ADR-024.md:144-146) and 0 subjects differ
  (std-2a.md:268-270: 234 and 234, of the 254 of ADSL). SME-37
  (:809-812) names `bds.eot.record` as ADR-024.md:154-157 has it.
- S22, settled. :418-420: the rows count subjects; std-2a gives no count.
- S23, settled. :68-69; "cited, not marked (above)" at :115, 134, 157,
  391-392 and 412-413; :95-98 as exact as the header; :996-999 adds the
  amount of the dry run (ADR-024.md:215-216; docs/state/std.md). On the
  coordinator's check 3: SME-20 (:438) keeps "marking it is work for
  track real", and the track is right: ADR-022 decision 7 hands only
  safety.jsonl to std-2 (ADR-022.md:159-162, 221-222), and std-2a does
  not change efficacy.jsonl (std-2a.md:460). See S28.
- S24, settled. "Where" gives lines 4, 20, 22, 14, 18 and 21 for SME-35
  to 38, 41 and 42 (:754, 779, 800, 838, 911, 953), as safety.jsonl has
  them; SME-18's wrap is mended (:393-397). Citing ADVS.ABLFL is for the
  record, which is std-2's, not for the list.
- The note on ADR-024's Status: resolved by the merge (ADR-024.md:3-11);
  SME-39 and SME-40 (:879, 897) read "accepted".

## New

### S25 (does not block) SME-37: 11 of 12, not every

:822-823: "every End of Treatment minimum and maximum of temperature is
one of SME-33's `formats` entries". gold/exceptions.yaml has 11 of the 12
at `AnlsGrouping_09_Visit_11` for temperature: the minimum of the change
in `AnlsGrouping_01_Trt_3` has none (its entries for that arm are the
observed minimum and maximum and the change's maximum: :443, 575, 791).
The error is pass 4's own (S17 said "Every ..."). The rest holds: a cell
shows the minimum and the maximum, so each changed cell holds at least
one of SME-33's entries. Fix: "11 of the 12 End of Treatment minima and
maxima of temperature".

### S26 (does not block) ADR-019 items 2 and 3 are answered

"Not for the SME" lists "ADR-019, item 3 (std-2's matrix of the pilot)"
(:1009) and "separated" read at the printed outputs or at the ARD
(ADR-019, item 2; :1015-1016) as open. The owner answered both on
2026-12-04: question 3, A, "ADR-019's four classes, "separated" read at
the printed outputs" (ADR-025.md:8-9; std-2a.md:198-199). The change
notes that ADR-024 settles item 1 (:1026-1028) and keeps these two.
Stale since `dcc5757`; pass 4 missed it. Besides, :1007-1009 ("2 to 4;
ADR-009,") and :1014-1016 ("\"separated\" read at the") are ragged
wraps.

### S27 (does not block) SME-35: A has a public source

:761-763: "A rests on the reference ADaM, whose rule it is, not on a
document". ADR-024 decision 7, as accepted, gives its source as Pilot 7's
specification of ADSL.TRTEDT, in the public pilot repository, and the
reference ADaM it builds (ADR-024.md:130-137); the owner's condition on
the approval was that it rest on that specification (ADR-024.md:
204-206). Naming the specification and saying "not on a document of the
kit" would agree with it and with SME-38 (:850-851).

### S28 (does not block) "a point below" reaches SME-20

:91-92: "where a point below says a change is work for track real, it is
now std-2's". It stands in the section of safety.jsonl, but "below" also
reaches SME-20 (:438), whose record stays with track real. "a point of
this section" keeps SME-20 out. Record schema version 0 has no field for
the mark in efficacy.jsonl either, so "marking" there can only mean
citing, as :93-94 says for safety.jsonl.

## What holds

- Every number and quote of the changed text: C against
  std-2a.md:300-302 and ADR-024.md:138-143; the 0 of 254 of EFFFL; the
  253 values under half to even; the 2 and 2 cells of SME-37; the 72
  subjects of REMOTE; the backlog IDs `i24.last-record-fallback` and
  `i12.bmi-unrounded`. The six new line numbers match safety.jsonl,
  unchanged since `d963d97`.
- The marks: "per recommendation, pending SME review" stands at each of
  SME-35 to 42, at SME-41 for the pilot's A and for the house default C,
  and at the paragraph on decision 7 (:738-739); SME-01 to 19 still read
  "Recommended: none". No point takes a recommendation without the mark.
- Header and counts are unchanged and right: 42 points, 27 + 1 + 4 + 10.
- The two new notes of "Not for the SME" hold: ADR-024 decision 2g gives
  the record ADR-019's class (`separation`, ADR-024.md:80-83) and
  decision 4 the layout templates (ADR-024.md:104-110), both std-2c's;
  the amount of the dry run waits for the owner (ADR-024.md:215-216).
- The new text is wrapped within 79; the only ragged lines are S26's.

Verdict: SIGNED (pass 5) of fd00542

# Pass 6

Same reviewer as pass 5, same limits. Date: 2026-12-04. Under review:
`git diff fd00542 271391d -- docs/state/sme-review.md` (`271391d`, the
tip of `track/base`, also commits pass 5 unchanged). A bare ":N" is a
line of the list at `271391d`. The list is ASCII, LF, no line over 79.

## The findings of pass 5

- S25, fixed. :825-826: "11 of the 12 End of Treatment minima and maxima
  of temperature are SME-33's `formats` entries", as
  gold/exceptions.yaml has them at `AnlsGrouping_09_Visit_11`.
- S26, fixed. ADR-019's items 2 and 3 have left "Not for the SME";
  :1028-1031 says the owner's answer to std-2's third question settles
  them, as ADR-025.md:8-9 records. The two ragged wraps are mended
  (:1008-1017).
- S27, fixed. SME-35 (:762-766) names Pilot 7's specification of
  ADSL.TRTEDT and the reference ADaM it builds as the source of A, as
  ADR-024.md:133-135 does, and says no document of the kit states it.
- S28, fixed. :91-93: "a point of this section".

## New

Nothing that blocks. One wrap: :93 holds "std-2's." alone; the sentence
after it could join it (style).

Verdict: SIGNED (pass 6) of 271391d

# Pass 7

Reviewer: an agent with a fresh context, which wrote none of the list
and none of passes 1 to 6; same limits. Date: 2026-12-06.

Under review: `git diff e1f4a37 07ef982 -- docs/state/sme-review.md`.
`07ef982`, the tip of `track/base`, merges `main` at `99b0584`
(`ad83e10`; std-2c1 merged as `4d539f6`, the freeze as `130df0d`,
std-2c2 as `8a69dda`) and then changes this one file (`git diff --stat
ad83e10 07ef982`). A bare ":N" is a line of the list at `07ef982` (1,206
lines; ASCII, LF, no line over 79).

## What I checked

1. Every changed or added statement against its source at `07ef982`:
   docs/reports/std-2c2.md (steps 4, 9, 10, 11, "Choices per
   recommendation, pending SME review", "What it does not do", F2) and
   std-2c2.review.md (F2, F7, F9, F10); safety.jsonl and efficacy.jsonl
   line by line (ID, status, source, scoring, citations, evidence), and
   safety.jsonl at `130df0d` for "on the same lines"; record schema
   version 1; open-default@3/defaults.yaml against @2; the catalog@3
   entries the points name; standard/BACKLOG.yaml; ADR-024; ADR-025 and
   its amendment of std-2c2; arstext.py; the code the new points name;
   the std-2a gate logs of std-2c2.
2. SME-45's map of lines to points against the "Where" of SME-05, 07,
   08, 10, 11, 12, 14, 15, 17, 18, 19, 36 and 37.
3. Counts, the six fields of SME-43 to 48, and text outside the diff
   that std-2c1 or std-2c2 left stale.
4. `git grep -n -i "pending SME"` outside the list and this file: 41
   lines at `271391d`, 69 at `07ef982`; each new place against a point.

## The note of pass 6

:101 still holds "std-2's." alone (style).

## Findings

### S29 (blocking) std-2c1's choices pending SME review are not here

Where: docs/reports/std-2c1.md:375-390 ("Choices per recommendation,
pending SME review"), 359-361 and 437-439; ADR-003.md:732-733 (its
amendment of std-2c, point 9); src/specfirst/compile/arstext.py:39-41;
standard/BACKLOG.yaml:159-160. In `main` since `4d539f6`, which
`ad83e10` brings to `track/base`.

What: std-2c1 took, per recommendation, pending SME review: the sponsor
term STUDY INPUT, a third reason term beside SME-39's two; the slot of
`bds.eot.record/last_analysis_visit` as a visit number (`after: 2`) and
its order of visits (number, date, VSSEQ); the labels and cell
templates of the four house layout templates ("Mean (SD)" as
`{mean} ({sd})`, the stacked vital signs headings, the p-value in the
first row); the line of the Title section that names the population;
and the reading that neither public source backs the catalog on the
visit subset, the visit's name and number, or the end-of-treatment
number. No point carries them. SME-37 (:831-834) still says ADR-024
makes A a catalog alternative "only if a public source other than the
pilot's own build states it; otherwise the record stays custom";
catalog@3 has `last_analysis_visit`, citing admiral's ADVS template,
and the record stays custom for other reasons (AVISITN 99 against 9999,
no upper bound, the order; BACKLOG `i17.eot-visit-number`).

Why: the list is the one list an SME goes through (:7-8), and its
header (:21-28) says it was checked at `99b0584`, which holds std-2c1.

Fix: add these choices as points (or under SME-39 and SME-37), each
citing std-2c1.md; update SME-37's sentence on decision 7.

### S30 (blocking) SME-40: A refuses the pilot's ADVS

Where: :932-934, "Numbers: none on the pilot."

What: std-2c2's check by result swaps in the house default on the
pilot: "other value bds.timepoint.handling = {"rule": "one_per_visit"}:
fails: ADVS: ... column _NPOSVIS holds a value outside its range in
26650 of the rows" (docs/reports/std-2c2.std-2a.0529164.gate.log:147;
the same at std-2c2.std-2a.gate.log:147). The pilot's B (line 56)
passes.

Why: the SME is asked whether the default should refuse an SDTM with
several time points in one visit, and is told nothing changes on the
pilot; the one real study of the repository is such an SDTM, and A
refuses it.

Fix: "Under A the pilot's ADVS is refused: the check of positions per
visit fails in 26,650 rows (std-2c2's check by result); B, its line 56,
passes."

### S31 (does not block) SME-40: the pilot's own choice has no question

Where: :912-921 and 927-931; safety.jsonl:56; std-2c2.md:310-312.

What: the question and the options are about the house default. The
pilot's record, which std-2c2 lists as a choice of its own, stands in
Current state only: `stated`, `document_rule`, on one quote, the
comment "VS.VSTPT" of ADVS.ATPT.

Why: whether that comment states `per_timepoint` is what the SME is to
confirm, and nothing asks it.

Fix: ask it: does the Define-XML's ADVS.ATPT state `per_timepoint` for
the pilot (A, stated by it, as built; B, it does not).

### S32 (does not block) SME-41: the count under C is now known

Where: :953-954 and 972-974.

What: the same log, :146: "other value ae.teae.no_start = {"rule":
"emergent"}: 27 cells changed: ADAE AOCCFL 1, AOCCPFL 8, AOCCSFL 7,
TRTEMFL 11"; SME-47 (:1119-1120) gives the 27. SME-41 still says "up
to 11 values of TRTEMFL change" and that std-2a does not count. Its
option C also calls `emergent` "the house's fixed rule today"; since
std-2c2 the house reads the entry `ae.teae.no_start` in place of
version 2's fixed rule (std-2c2.md:88-92).

Fix: "under C all 11 are emergent: 27 cells of ADAE change (TRTEMFL 11,
AOCCFL 1, AOCCPFL 8, AOCCSFL 7)"; "version 2's fixed rule".

### S33 (does not block) SME-38: storage B moves a BMI group

Where: :881-883.

What: the same log, :137: "other value demo.bmi.rule = {"rule":
"derived"}: 254 cells changed: ADSL BMIBL 253, BMIBLGR1 1". The list
says only that ADSL holds the unrounded value; SAP 9.2 names the BMI
categories (:873-874).

Fix: add "and one subject's BMIBLGR1 changes (std-2c2's check by
result)".

### S34 (does not block) Old record IDs

Where: :762, 851 and 936 (the headings); :784-786.

What: the headings of SME-35, 38 and 41 name
`custom:trt-end-last-record`, `custom:demog-bmi-rounded` and
`custom:teae-no-start-date`, which no line of safety.jsonl holds since
std-2c2. SME-35's Current state says "The record replaces the record of
`trt.end.source`"; line 4 is now that record. The "Where" lines explain
the move, so a careful reader finds the line.

Fix: head each point with the catalog ID ("`trt.end.source` (was
`custom:trt-end-last-record`)"); "std-2a's record replaced".

### S35 (does not block) Fields of record schema version 1

Where: :389, 414, 928-929, 990-991.

What: SME-40 gives line 56 "class `document_rule`", and SME-42 line 21
the same; records of version 1 have `source` (safety.jsonl:21, 56).
SME-18 and 19 give lines 5 and 19 "class `gold_quirk`"; the records hold
`source` none and `scoring` `rule_choice` (std-2c2.md:164-167), from
which `records.class_of` reads `gold_quirk` (compile/records.py:55-73).

Fix: "source `document_rule`"; "scoring `rule_choice`, a gold quirk".

### S36 (does not block) The source of A in SME-43, 47 and 48

Where: :1029-1031, 1117-1118, 1133-1134.

What: SME-43 names the CSR, Table 14-2.01, as "Source of the rule": the
source of `relative_to_data`, not of A, and that table goes against A
for height (F9; :1035-1039). SME-47 and SME-48 name no source and do not
say none is named; SME-44 and 46 do.

Fix: SME-43: "No public source is named for A; the CSR the catalog
cites prints height with 1 decimal (F9)". SME-47: "No source is
named". SME-48: "No source is named; CORE-000701 flags B (`0d4fa12`)".

### S37 (does not block) Small things

- :1037-1039: "162.571 (11.5231)" is placebo's; the CSR's 163.4 and
  165.8 are low and high dose (gold/exceptions.yaml:248), where the
  build gives 163.425 and 165.819 (std-2c2.review.md:337-339). Name the
  arms.
- :1033-1034 "unit tests do": tests/unit/test_layout_std2c.py builds a
  derived value and a row grouping on toy data (AGE by arm and sex),
  not the vital signs output.
- :758-760 "stay custom until version 4": BACKLOG.yaml:161-166 has
  `i17.eot-visit-number` and `i17.visit-subset` open, "a candidate for
  catalog@4", and "whether a sockets amendment (ADR-025) or a version 4
  takes them is not settled". "Stay custom over version 3" is exact.
- :26-28 and :1008-1010: SME-43 to 48 are six of std-2c2's seven
  choices; the seventh, the pilot's `per_timepoint`, is in SME-40
  (:927-931). Say so.
- :1193 "added `ars` to `evidence.in` alone": the approval also took
  the anchor's description (std-2c2.md:27-30, 142-143).
- :1086-1087 "no script checks the anchors": "no script of the
  repository".
- :14-15: "SME-48 (2026-12-06); SME-26's" is a ragged wrap.

## What holds

- Counts: 48 headings, each once; 27 + 1 + 4 + 16; SME-43 to 48 each
  with the six fields.
- Lines: safety.jsonl at `07ef982` has 56 lines; lines 1 to 55 hold the
  IDs of `130df0d` but 4, 11, 14 and 18, now `trt.end.source`
  (conflict), `pop.efficacy.rule` (stated), `demo.bmi.rule` (conflict,
  `derived_rounded`, 1) and `ae.teae.no_start` (conflict, `not_emergent`,
  cited to ADAE.TRTEMFL and SAP 11.2); line 56 is
  `bds.timepoint.handling: per_timepoint`, stated, `document_rule`,
  Comment="VS.VSTPT". 20 stated, 12 default, 22 conflict, 2 asked, 8
  custom, as std-2c2.md:175-176. efficacy.jsonl keeps the IDs and
  statuses SME-20 to 22 give.
- SME-45: the 13 records with `evidence` are lines 24, 28, 31, 33, 41,
  46, 51, 53, 55 and 19 (`ars`) and 20, 22 and 5 (`adam`); each
  conflict among them has one citation; each SME number matches that
  point's "Where".
- Schema version 1 has no field for the mark (:102-104); `evidence` is
  "Not a reader's input"; allOf 5 and 7 as SME-45 says; the
  record-level description names the CSR and the reference ADaM only
  (:1190-1193).
- open-default@3: `derived`, `one_per_visit`, `emergent`,
  `relative_to_data` for tfl-demographics and tfl-vitals-by-visit,
  `side_by_side`. Its diff with @2 adds `ae.teae.no_start` and
  `bds.timepoint.handling` only, so the house defaults SME-01, 02, 05,
  06, 08, 10 and 18 name still hold. catalog@3: the rule SME-43 and 44
  quote and its CSR source; the alternatives the points name;
  `ae.related.values` still a list (SME-30 stands).
- BACKLOG: `i24.last-record-fallback`, `i17.positions-refused` and
  `i23.relative-decimals` done. The code the new points name exists
  (ard.py:82-89, 419; grid.py:510; probes.py:1108; sockets.yaml, TRTEMFL
  `house: true`, `missing: "'N'"`). ADR-025's amendment, items 2 and 3,
  says what SME-47 says. `8a69dda` is std-2c2's merge, `99b0584` the
  docs merge after it, `135163d` the cap of USD 5.
- Every choice of std-2c2.md:305-337, and F2's reading of a derived
  value (std-2c2.md:520-522), is in the list: SME-45, SME-40, SME-46,
  SME-47, SME-48, SME-43, SME-44. The new "pending SME" places of
  std-2c2 (its report and review, std.md:135 and 170, probes.py:1105,
  ard.py:80) map to them; those of std-2c1 do not (S29).
- Numbers quoted: 162.571 (11.5231), 75.2 ( 8.59), 137.16 and 185.42,
  98.6 - 97.9, 9 decimals, 10 and 11 decimals, 27 cells.

Verdict: NOT SIGNED (pass 7) of 07ef982; blocking: S29, S30

# Pass 8

Reviewer: as in pass 7, an agent with a fresh context, which wrote none
of the list; same limits. Date: 2026-12-06.

Under review: `git diff 07ef982 fc6b988 -- docs/state/sme-review.md`.
`fc6b988`, the tip of `track/base`, also commits pass 7 as written (this
file gains its lines 770 to 1003, nothing else); no other file changes,
so the sources of pass 7 stand. A bare ":N" is a line of the list at
`fc6b988` (1,342 lines; ASCII, LF, no line over 79).

## The findings of pass 7 and the note of pass 6

- S29, settled but for S38. SME-49 to 53 (:1169-1271) carry std-2c1's
  choices: STUDY INPUT (std-2c1.md:377-380; arstext.py, the reasons);
  the slot, order, bound and number of `last_analysis_visit`
  (std-2c1.md:351-361, 381-384; catalog@3 bds.eot.record.yaml; BACKLOG
  `i17.eot-visit-number`); the visit subset and naming (BACKLOG
  `i17.visit-subset`); the labels and cells (std-2c1.md:385-390;
  ADR-003's amendment of std-2c, point 9, which says the same); the
  purpose and the population line (arstext.py:39-41). The other new
  pending places (std-2c1.md:437-439, std-2c1.review.md:450,
  BACKLOG.yaml:159-160) map to SME-50 and 51. SME-37 (:838-843) now says
  catalog@3 has the alternative, citing admiral, and the record stays
  custom (see S41).
- S30, fixed. :951-957: under A the pilot's ADVS is refused, 26,650 rows
  (std-2c2.std-2a.0529164.gate.log:147); line 56 passes.
- S31, fixed. :931-932, 936-938 and 942-943 ask whether ADVS.ATPT states
  `per_timepoint` for the pilot, with options and the mark (std-2c2);
  see S40.
- S32, fixed. :995-998 as log:146; :976-977 "version 2's fixed rule"
  (std-2c2.md:88-92).
- S33, fixed. :892-897 as log:137.
- S34, fixed. The headings (:768, 860, 959) give the catalog IDs; the
  "Where" lines keep std-2a's custom IDs; :790-791 "std-2a's custom
  record replaced".
- S35, fixed. :389-390, 415-416, 443-445 (efficacy.jsonl:7 is asked,
  source none, scoring scored), 948, 1014.
- S36, fixed. :1054-1057, 1148, 1164-1165.
- S37, fixed: the three arms (:1065-1069, as std-2c2.review.md:337-339);
  the unit tests (:1059-1062); "over version 3" and "not settled"
  (:763-766, as BACKLOG.yaml:166); six of seven (:26-28, 1032-1035); the
  anchor's description (:1328); "no script of the repository" (:1117).
  The wrap of :14-15 is mended, but :17 and :27 are new short lines
  (style).
- Pass 6's note: fixed; :101 is 79 characters.
- "Not for the SME" (:1325-1330): the line says the record-level
  description "names the CSR and the reference ADaM only" and that the
  owner approved its new text, "which std-2 makes". It does not claim
  the change is made, and the schema at `fc6b988` still has the old
  text. "is to make" would read plainer (style).

## Findings

### S38 (blocking) SME-53: the population line already follows the record

Where: :1259-1266.

What: SME-53 says the purpose and the Title line "depend on values only:
the house's templates hold them, and no decision record binds them",
and offers as B a line "bound to the record of the population, so that
a change of that record changes the line". The line is that already:
ADR-024, decision 3, gives "the population line in the Title section,
from `tfl.population`", and each house ARS template defines it as the
analysis set of `tfl.population`, written "Safety Population",
"Intent-to-Treat Population" or "Efficacy Population"
(open-default@3/ars/demographics.yaml:5-9; the same in ae-summary,
ae-soc-pt and vitals-by-visit). arstext.py:39-41 says the two
"depend on values only" as against the reason, the references and the
descriptions, which take text of the records (arstext.py:11-26).
"No decision record binds them" is not in the source.

Why: the SME is asked a question on a premise the code and ADR-024
contradict, and B is what A already does.

Fix: say what A is: the purpose and the population line come from the
values of the decisions through the house's templates (the line from
`tfl.population`'s analysis set, in the house's fixed words), and take
no text of the records or the study's documents. Give a B that differs,
for instance the set's name as the study's documents write it (an
option this list states), and cite ADR-024, decision 3.

### S39 (does not block) SME-51: "Source" names B's sources

Where: :1230-1233.

What: "Recommended: A ... Source: admiral's ADVS template; Pilot 7's
ADVS." Both leave out the retrieval and ambulatory ECG visits and name
the visit in title case (BACKLOG.yaml:164-166), so they back B, as the
point's own question says; std-2c1 reads that neither backs the catalog
there (std-2c1.md:358-361). catalog@3 cites Pilot 7's ADVS for
`nominal_visit` only for the collected visit (bds.window.table.yaml),
and admiral not at all. SME-50 (:1211-1212) says "Source of the
alternative", which is exact.

Fix: "No public source is named for A; source of B: admiral's ADVS
template and Pilot 7's ADVS (BACKLOG `i17.visit-subset`)".

### S40 (does not block) SME-40: "The pilot takes B" now has two Bs

Where: :946.

What: since S31's fix the point has two sets of options. For the house
default B is `per_timepoint`; for the pilot's record A is
`per_timepoint` stated by ADVS.ATPT. "The pilot takes B" means the
first.

Fix: "The pilot takes `per_timepoint` (B of the house default; A of
its own record)".

### S41 (does not block) SME-37: why the record stays custom

Where: :840-843.

What: "The pilot's record stays custom over version 3: the pilot and
admiral number the record AVISITN 99 where the catalog numbers it 9999,
and admiral bounds the visits above and picks the record by date
first." The second clause tells how admiral differs from the catalog,
not why the pilot's record stays custom: the pilot's own rule takes
Week 26 and has no upper bound (:826-827). std-2c1 gives two reasons:
the fragments read the house's BDS chain, which Pilot 7's advs.yaml
does not hold, and the number 99 (std-2c1.md:338-350); BACKLOG.yaml:163
leaves form or rule unsettled.

Fix: end the reason at 9999 and move admiral's bound and order to
SME-50, which has them.

## What holds

- Counts: 53 headings, each once; 27 + 1 + 4 + 21; SME-49 to 53 each
  with the six fields; the header (:14-15, 26-28) and the opening of
  SME-49 to 53 (:1169-1173) name their sources.
- SME-49: arstext.py gives STUDY INPUT to a stated record that cites
  the answers and neither the protocol nor the SAP; ADR-024 names only
  the protocol, the SAP and the house default (std-2c1.md:377-380).
- SME-50: catalog@3's `last_analysis_visit` (AVISITN greater than
  `after`, no upper bound, AVISITN 9999) and its admiral source (4 <
  AVISITN <= 13, by ADT, AVISITN and AVAL, AVISITN 99, read at
  `1a14e9e`); the order by number, date and VSSEQ (std-2c1.md:384);
  BACKLOG `i17.eot-visit-number` open, a candidate for catalog@4.
- SME-52: the labels and cells as std-2c1.md:385-390 and ADR-003's
  amendment, point 9; each new key optional, the pilot's grids unchanged
  (ADR-003).
- SME-38, 40 and 41: the counts as the std-2a gate log of `0529164`
  has them (:137, 146, 147).
- Every "pending SME" place of std-2c1 and std-2c2 maps to a point.

Verdict: NOT SIGNED (pass 8) of fc6b988; blocking: S38

# Pass 9

Reviewer: as in passes 7 and 8; same limits. Date: 2026-12-06.

Under review: `git diff fc6b988 4e799e3 -- docs/state/sme-review.md`.
`4e799e3`, the tip of `track/base`, also commits pass 8 as written (this
file gains its lines 1004 to 1152, nothing removed); no other file
changes, so the sources of passes 7 and 8 stand. A bare ":N" is a line
of the list at `4e799e3` (1,350 lines; ASCII, LF, no line over 79; 53
headings).

## The findings of pass 8

- S38, fixed. SME-53 (:1259-1279) now says what is built: the purpose
  and the population line come from the values of the decisions through
  the house's templates, the line from `tfl.population`'s analysis set
  in the house's fixed words, as ADR-024, decision 3, and
  open-default@3/ars/demographics.yaml:5-9 have it; they take no text of
  the records, as arstext.py:1-26 and 39-41 say. B now differs from A
  and is marked as the list's own option. The Where cites ADR-024.
- S39, fixed. :1232-1235: no public source for A; admiral's template and
  Pilot 7's ADVS as the source of B, as BACKLOG.yaml:164-166 has them.
- S40, fixed. :946-947: "`per_timepoint` (B of the house default; A of
  its own record)".
- S41, fixed. :838-843: the record stays custom for the number 99 and the
  house's BDS chain the fragments read (std-2c1.md:338-350), form or
  rule unsettled (BACKLOG.yaml:163); admiral's differences go to SME-50.
- Style notes: :1338 "is to make"; the header paragraph (:10-27) is
  reflowed, and its words are those of `fc6b988`, word for word (194
  words, compared by script); no short line is left.

## New

Nothing. The diff changes no other line.

Verdict: SIGNED (pass 9) of 4e799e3

# Pass 10

Reviewer: as in passes 7 to 9, an agent with a fresh context, which wrote
none of the list; same limits. Date: 2026-12-08.

Under review: `git diff 4e799e3 d5627f9 -- docs/state/sme-review.md` (369
lines added, 5 removed: the header and SME-54 to SME-74), and, for facts
only, the section "Parallel sessions (2026-12-07)" of docs/state/base.md
(`git diff origin/main d5627f9`, 36 lines added). `4e799e3` equals the
list on `origin/main` (`e432f91`); the working tree equals `d5627f9`. A
bare ":N" is a line of the list at `d5627f9` (1,714 lines). The sources
are read at the commits named: `track/score` at `7a5a9ce`, `track/real`
at `52548be`, `track/catalog4` at `e26bf70`; each is still the tip of its
branch.

## What I checked, and how

1. Facts and citations, all 21 new points, each "Where" and "Source"
   opened at its commit with `git show`:
   - score: ADR-033; kits/cdiscpilot01/kit.yaml; src/specfirst/outputid.py
     and score/build.py; read-1b.md, read-1b.review.md (F9), read-1c.md,
     read.md.
   - real: ADR-032; standard/accepted@1/accepted.yaml and README.md;
     PLAN.md against `ba9e1bb`; issue-43.md; real.md; gold/exceptions.yaml
     (`texts`); the diff of gold/events/efficacy-adas.json.
   - catalog4: ADR-029, ADR-030, ADR-003's amendment of catalog-4;
     catalog@4 (catalog.yaml, sources.yaml, migration.yaml; the entries
     pop.adsl.subjects, pop.randomized.rule, tfl.ae.socpt.threshold,
     tfl.columns.arms, trt.start.source; templates/pop.adsl.subjects.yaml);
     open-default@4 (defaults.yaml, house.yaml, STANDARD.md, adam/adsl.yaml,
     adsl-without-armnrs.yaml, adae.yaml, advs.yaml); standard/BACKLOG.yaml;
     catalog-4a.md; std.md; src/specfirst/compile/reviewlist.py.
   ICH, SDTMIG, ADaMIG and EMA texts were not opened (no network).
2. The six fields and the mark of SME-54 to 74, by script.
3. Completeness: on each of the three commits, every line added since its
   fork point (`ba9e1bb` for score and real; `e432f91` for catalog4, which
   merged main) that holds "pending SME", "per recommendation", "SME-<n>"
   or ends in "pending"; every `point:` of open-default@4; and
   `reviewlist.problems`, which holds a point to a heading that names the
   decision in backticks.
4. Headings, numbering and the header's counts, by script.
5. A cold reading of each point.
6. ASCII, LF, line length, by script; the added lines searched for e-mail
   addresses, user paths and company names.
7. base.md: `git branch --list 'track/*'`; the parent of each branch's
   first own commit; docs/decisions/ of each branch; the state files each
   changes; ADR-031 (point D), ADR-033 (Consequences), ADR-037; the
   branches that change ci.yml.

## Findings

### S42 (blocking) SME-57: the widened vocabularies stand in no source

Where: :1353-1373.

What: "Widened before the freeze, after the review of #43: about 35 more
method terms (...), the set 'treated', the dose levels (...) and the
negation words". At `52548be`, the tip of track/real (its only commits
since `ba9e1bb` are `34eda90` and `52548be`, "before the review"),
accepted.yaml holds 8 analysis sets and 18 methods (accepted.yaml:76-178;
issue-43.md:23-24): no t-test, Kruskal-Wallis or Clopper-Pearson, no
"treated", no dose levels, no negation words. No ref of the repository
holds "Kruskal" or "Clopper" but this list. The sources named for the
widening, "the EMA guidelines" and "ICH E4 and E10" (:1366-1367), stand
nowhere on track/real; accepted.yaml cites ADaMIG v1.3, section 3.2.4,
for most sets, which the point does not name. "A word outside the
vocabularies is not read (PLAN.md section 4.8, as amended)" (:1360-1361):
the amendment (`git diff ba9e1bb 52548be -- PLAN.md`) says that another
analysis set, method or number is never accepted, and nothing of words
outside. So "Current state: follows A in accepted@1" (:1368) is not true
of A as written. Minor: the vocabularies also give the one text that
differs, by its method (issue-43.md:79), so they decide 16 verdicts, not
15 (:1370).

Fix: describe A as accepted@1 is at the commit cited, with the sources it
names (ADaMIG v1.3; ICH E9, 5.2 and 5.6; ICH E3, 11.1; SAS/STAT FREQ;
the registry; the pilot's Define-XML and SAP), and the widening as planned
and not yet made; or commit the widening on track/real first and cite
that commit. Cite the sentence on unread words where a file says it, or
drop it.

### S43 (blocking) SME-60 and SME-61: the RANDFL finding is fixed in version 4

Where: :1445-1447, 1463-1467.

What: SME-61 calls `i36.randfl-case` "open" and says the house's fixed
rule "compares SCRNFAIL in capitals only"; SME-60 gives 306 under
randomized_or_dosed, "254 once SME-61's finding is fixed". At `e26bf70`
the record is `status: accepted, version: catalog@4`, approved 2026-12-07
(BACKLOG.yaml:323-325; ADR-029:173-179). catalog.yaml:35,
pop.randomized.rule.yaml:26-28 and open-default@4 adam/adsl.yaml:146 read
SCRNFAIL and NOTASSGN in three spellings; migration.yaml:28-31 has the
lines. Only version 3 reads capitals only, and pop.adsl.subjects exists
only in catalog@4, whose template reads that RANDFL
(templates/pop.adsl.subjects.yaml:13, 111). Under catalog@4 the four
rules give 306 / 254 / 306 / 254.

Fix: SME-60, "306 / 254 / 306 / 254"; SME-61, the finding as fixed in
version 4 (`i36.randfl-case`, accepted); version 3 stays frozen, so the
pilot, on version 3 until catalog-4d, still counts its 52 screen failures
as randomized (catalog-4a.md:274-277).

### S44 (blocking) SME-74: "Where" names a decision that does not decide it

Where: :1629-1630.

What: "Where: ADR-030, decision 1". That decision says what a build does
with an unconfirmed decision. Which defaults are provisional and which
role decides each is ADR-029, decision 3 (ADR-029:101-121), sent to this
list in its "Domain points".

Fix: "ADR-029, decision 3; ADR-030, decision 1 (what a build does with
them)".

### S45 (does not block) The pilot's numbers of SME-60 to 65 have no record

Where: :1424-1427, 1445-1447, 1463, 1480, 1492, 1519-1520.

What: DM 306, Scrnfail 52, DS SCREEN FAILURE 52, an event for all 306,
254 with EX, 0 of 1191 AE and 0 of 29643 VS records. No file at `e26bf70`
or `d5627f9` states them but 1191 (the ADAE rows of
base-0.gate.log:100). catalog-4a.md:145-153 holds the placeholders
"FACTS" and "SCRIPT" where the scratch script and its output are to stand
(rule R8). I could not read the SDTM (no build).

Fix: cite catalog-4a.md once that block is filled; the next pass holds the
numbers to it.

### S46 (does not block) Five points give no source and do not say so

Where: SME-63 (:1484-1492), SME-68 (:1553-1563), SME-72 (:1602-1613),
SME-73 (:1614-1624), SME-74 (:1625-1644).

What: the header promises each point "the recommended option with its
public source" (:40-41); earlier points say "No source is named" where
there is none. These five do neither. The repository has some: for
SME-74, the defaults' own (fda-stf, section 2.1.1, "one reading of an
ambiguous sentence"; ich-e9, section 6.3: defaults.yaml:39-47); for
SME-72, the entry's sources back the order of the arms (the ARS grouping,
the CSR's column order), not planned arms with N = 0.

Fix: name the source, or "No public source is named".

### S47 (does not block) Sources this list adds, and their marks

- SME-59 (:1412, ICH E3, 11.4.2), SME-62 (:1478, SDTMIG, DS, DSCAT),
  SME-69 (:1573, ICH E3, 9.1), SME-70 (:1586, ICH E9, 2.2.2) and SME-71
  (:1598, ICH E4) are named neither by ADR-032 or ADR-029 nor by
  catalog@4, whose design features and `design_rule` carry no source.
  SME-53 marks its own option "an option this list states; the source
  names none" (:1274-1275); these sources carry no such mark.
- SME-54 (:1292) and SME-56 (:1333) cite issues #38 and #50, this
  project's own requests; ARS v1 has outputs, not the five axes. Say that
  no outside source states the axes or the row rule.
- SME-60 (:1439-1440): catalog@4 sources.yaml has ICH E9 "read 2026-11-11
  (sections 5.2.1 to 5.2.3 and 6.3 ...)", not "cited"; the marks of
  :1422-1423 know "read" on 2026-12-07 only.
- SME-66 (:1532-1533) backs "per comparison" with has_fractions_difference.
  The entry names has_fraction_in_cols first, "by the fraction of the
  named columns", and has_fractions_difference "by the difference of two
  columns" (tfl.ae.socpt.threshold.yaml:73-74); a difference of two
  columns is not the reading "the percentage of one of its two arms
  reaches the threshold". Name both, as the entry does.

### S48 (does not block) Two "Where" lines are imprecise

- SME-54 (:1288): "`specfirst.score` (output identity)"; the module is
  `specfirst.outputid` (ADR-033, decision 1).
- SME-69 (:1568): the rule is ADR-029, decision 7; ADR-030, decision 5,
  has the kit's record and the check that only warns. Name both.

### S49 (does not block) SME-63: the catalog already defines a dose

Where: :1488-1489.

What: B is "only a dose above 0 (this drops the placebo subjects)".
catalog@4 trt.start.source counts a record with a dose: EXDOSE above 0,
or 0 with PLACEBO in EXTRT (trt.start.source.yaml:10, 24; admiral's ADSL
vignette). Under A a subject whose EX records all have dose 0 and no
placebo is in ADSL with no treatment start date. The SME should see that
third reading.

Fix: add C, a record with a dose as trt.start.source says, with its
source.

### S50 (does not block) Where the points stand, and on which branch

SME-54 to 59 stand under "## Track std" (:720), after SME-53, while the
header counts them under real and read (:36-38); SME-54 to 56 come from
track/score, whose state file is read.md. The header calls SME-60 to 74
"std", their subsection "track catalog4" (:1419). SME-58 and 59 (:1390,
1414) say "follows A" without "on track/real (not yet on `main`)", as
SME-54 to 56 do.

Fix: subsections for score-parts and refcheck under their tracks, or one
line in the header on where they stand; the branch in SME-58 and 59.

### S51 (does not block) A cold reading

- SME-56 (:1321-1323): "pair by position" reads as row i with row i;
  ADR-033, decision 5, pairs in order, the longest pairing in which no two
  pairs cross. "label differs" is no verdict: the part `row_labels`
  differs and the cells count right.
- SME-61 (:1451-1460): "the third signal" and "then randomized" come
  before the options that explain them, and "Recommended: any of the
  three" means that a subject is a screen failure when any of them holds.
  Say so, and name the case: a subject who failed screening and was
  randomized later.
- SME-62 (:1480-1482): "the test subject S10" is this project's tiny
  study; "a randomized subject, not yet dosed, without a disposition
  event" says it.

### S52 (does not block) Long headings

:1507 (SME-65, 87 characters), :1522 (SME-66, 85), :1564 (SME-69, 111)
and :1625 (SME-74, 115) are over 79. SME-74 must keep its three IDs
(`reviewlist.problems` holds three `point: SME-74` to them) and SME-66 its
entry ID; SME-65 names no ID, and `design_rule` of SME-69 is none the
check reads: both can be shorter. :17 is a short line of the header.

### S53 (does not block this pass) A pending place on track/read

Where: track/read at `f44c176`: ADR-031, decision 6 (:193) and the
owner's answer A (:344); read-2b.md:100.

What: the three questions of a person's start.yaml (comparator, analysis
sets, data cut), "per recommendation, pending SME review". The list has no
point for them. The brief of this pass held completeness to the three
branches above, so it does not block here.

Fix: a point for them (track read), or a line in the list on why not.

### S54 (does not block) Examples that name SME-54

Where: track/catalog4 at `e26bf70`:
standard/schemas/examples/decision-record.v2.examples.json:32 and
house-defaults.v1.examples.json:21.

What: they give `point: SME-54` to `pop.safety.rule` and
`pop.adsl.subjects`. In this list SME-54 is the axes of a variant; the two
decisions are SME-74 and SME-64. The check reads no example, so nothing
fails, but a reader of the schema is sent to the wrong point. (PLAN.md
4.3's example gives SME-35, `trt.end.source`, to a record of
`ae.teae.end`.)

Fix (track catalog4): SME-74 and SME-64 in the examples.

## What holds

- Counts: 74 headings, each once, SME-01 to SME-74 without a gap;
  30 + 4 + 4 + 36 as the header says (:36-38); each of SME-54 to 74 has
  the six fields and the mark.
- `point:`: open-default@4 at `e26bf70` has none yet (defaults.yaml:10-13
  describes the field). The planned ones (catalog-4a.md:281-284;
  std.md:441-443) are SME-64 and SME-74, whose headings (:1494, :1625)
  hold `pop.adsl.subjects`, and `pop.safety.rule`,
  `tfl.ae.summary.rows` and `adae.population-flags`, in backticks, as
  `reviewlist.problems` asks (reviewlist.py:203-221); the IDs are those of
  defaults.yaml and house.yaml.
- Completeness on the three branches: track/score (ADR-033:69-70, 101,
  335-348; read-1b.md, read-1c.md, read.md; kit.yaml:120; outputid.py:15-16;
  score/build.py:36-37; read-1b.review.md, F9) maps to SME-54 to 56;
  track/real (ADR-032:138-140, 276-281, 318-320; issue-43.md:9-11; real.md;
  exceptions.yaml:1128-1130; accepted@1/README.md:15-16) to SME-57 to 59;
  track/catalog4 (ADR-029, decisions 3, 5, 6 and 7 and "Domain points";
  BACKLOG `i35.first-marks`, `i36.adsl-subjects`, `i36.later-datasets`,
  `i34.threshold-wording`, `i42.design-definitions`; the entries
  pop.adsl.subjects and tfl.ae.socpt.threshold) to SME-60 to 74. The other
  hits are copies of version 3 (ars/common.yaml:22; SME-35, 38 and 41 in
  entries of catalog@4), examples (S54) or tests.
- SME-54 to 56 as ADR-033 has them: the five axes in order (:51-70); the
  ten outputs and their variants (:84-101; kit.yaml:116-184); `component`
  as the layouts of one table (:338-346, the review's F9); the second pass
  with limits b and d (:184-216); item 3 of #50 (read-1c.md:26).
- SME-57's sets, qualifiers and methods before "Widened"
  (accepted.yaml:76-178) and its 10 + 5 accepted texts
  (issue-43.md:27-28); SME-58 as ADR-032:134-140, exceptions.yaml:1123-1137
  and issue-43.md:106-114 (3 p-values, 4 decimals); SME-59's three IDs,
  what the old wording added (the diff of efficacy-adas.json), and 7
  places on 4 outputs.
- SME-60 to 74 otherwise as their sources: the four alternatives with
  their sources and marks (pop.adsl.subjects.yaml; sources.yaml: admiral's
  ad_adsl.R and tern read 2026-12-07); the three signals and the layer;
  DISPOSITION EVENT and S10 (catalog-4a.md:132-135); the provisional
  defaults, roles and reasons (defaults.yaml:24-47, 133-137;
  house.yaml:107-111); the row templates of ADAE and ADVS and the
  conformance line (house.yaml:101); the readings, `settled_by` and the
  pooled threshold (the entry; ADR-003's amendment of catalog-4);
  `design_rule` and STANDARD.md:14; the two definitions word for word
  (catalog.yaml:111-117); the planned arms (tfl.columns.arms.yaml;
  migration.yaml:25-27); the five roles (catalog.yaml:16-21).
- ASCII, LF, a final newline; no e-mail address, user path, company,
  compound, study ID of a company or person in the added lines.
- base.md: each of the eight branches starts from `ba9e1bb` (the parent
  of its first own commit); ADR-028 to ADR-037 and the issues as the ADRs'
  titles and status lines give them; the state files the branches change
  (track/repo changes none yet: base.md is its assignment); #47 as
  ADR-031, point D, Q3; `part_counts`, `verdicts` and `planning` (ADR-033,
  Consequences); ci.yml changed by ops and repo only (ADR-037:7 leaves it).
  The dependencies of the later issues stand in no file I may read: they
  are the base session's plan. The table rows run over 79 (a table).

Verdict: NOT SIGNED (pass 10) of d5627f9; blocking: S42, S43, S44

# Pass 11

Reviewer: as in passes 7 to 10, an agent with a fresh context, which
wrote none of the list; same limits. Date: 2026-12-08.

Under review: `git diff d5627f9 1c3698b -- docs/state/sme-review.md`.
`1c3698b`, the tip of `track/base`, also commits pass 10 as written (this
file gains its lines 1190 to 1493, nothing removed: compared with the
text I appended); the working tree equals `1c3698b`. A bare ":N" is a
line of the list at `1c3698b` (1,782 lines; ASCII, LF, a final newline).
The sources are read at the commits of pass 10, and `track/read` at
`f44c176` for SME-75; no branch has moved.

How: each fix held to its source with `git show`; each point extracted
by script at `d5627f9` and `1c3698b` and compared word by word, so that
a point that moved and was not meant to change is the same text; the
header and the subsection of catalog@4 compared the same way; headings,
counts, the six fields and the mark, widths and bytes by script.

## The findings of pass 10

- S42, fixed. SME-57 (:608-645): A is accepted@1 as committed at
  `52548be`: 8 sets with the six qualifiers, 18 methods and terms of use
  (accepted.yaml:76-178); the sources are those accepted.yaml names
  (ADaMIG v1.3, 3.2.4; ICH E9, 5.2 and 5.6; ICH E3, 11.1 and 14; the
  registry; SAS/STAT FREQ; the pilot's Define-XML and SAP); the widening
  and the sentence of PLAN.md 4.8 are planned, "not committed at
  `52548be`" (:634-641); 16 verdicts, the one that differs included
  (issue-43.md:27-30, 79). See S56.
- S43, fixed. SME-60 (:1492-1494): 306 / 254 / 306 / 254 under catalog@4,
  in the order of the alternatives. SME-61 (:1512-1519): version 3 reads
  capitals only; catalog@4 three spellings, `i36.randfl-case` accepted
  (BACKLOG.yaml:323-325); the pilot on version 3 until catalog-4d
  (catalog-4a.md:274-277).
- S44, fixed. SME-74 (:1694-1695): ADR-029, decision 3, then ADR-030,
  decision 1.
- S45, open; does not block. The intro (:1469-1473) now says that the
  report of catalog-4a is to hold the pilot's numbers with the script;
  at `e26bf70` it holds the placeholder. The next pass holds them to it.
- S46, fixed. "No public source is named" in SME-63, 68, 72 (for N = 0;
  the order's sources named) and 73 (:1545-1546, 1617-1618, 1672-1674,
  1685-1686); SME-74 names defaults.yaml's sources for `pop.safety.rule`
  (:1705-1707; defaults.yaml:41, 47) and none for the other two.
- S47, fixed. SME-59, 62, 69, 70 and 71 mark their sources "named by this
  list" (:687, 1530, 1632-1633, 1646-1647, 1659-1660); SME-54 and 56 say
  no outside source states the axes or the rule (:727-730, 772-774);
  SME-60, ICH E9 "read" (:1486-1487), and the intro's "read" follows
  sources.yaml (:1467-1468); SME-66 names both tern functions as the
  entry does (:1588-1590; tfl.ae.socpt.threshold.yaml:73-74).
- S48, fixed. SME-54, `specfirst.outputid` (:723-724); SME-69, ADR-029,
  decision 7, and ADR-030, decision 5 (:1626-1628).
- S49, fixed, with S55. SME-63 has C (:1540-1544).
- S50, fixed. SME-57 to 59 stand under "## Track real" (:606), SME-54 to
  56 under "## Track read" (:715), each subsection with its track, ADR
  and commit; the catalog@4 intro names `e26bf70` (:1466); the header
  says which branches are not on `main` (:39-41); SME-58 and 59 say
  track/real (:663, 688).
- S51, fixed. SME-56 pairs "in order", the longest pairing without a
  crossing, and names the part `row_labels` (:760-763); SME-61's question
  states the rule and the exception (:1498-1501); SME-62 has no S10.
- S52, fixed. SME-65 and 69 are under 79; SME-66 (:1578) and SME-74
  (:1690) keep their IDs and run over, as they must.
- S53, fixed: SME-75, below.
- S54: for track catalog4, not this list.
- The move: SME-54 to 59 at `1c3698b` differ from their text at
  `d5627f9` only by the fixes above (SME-55 not at all); SME-01 to 53,
  64 and 67 are unchanged; the header differs by ", SME-75 (2026-12-08)"
  and the new sentence of :39-41, the catalog@4 intro by the commit, the
  mark of "read" and the sentence on the report. "below" in SME-58 still
  points to the owner's answers; no other text refers to a place.

## New

- SME-75 (:783-803), checked in full against track/read at `f44c176`:
  the three questions, their closed answers, from the design and never
  from data (ADR-031, decision 6, :196-237, and the owner's answer A,
  :415-419); the mark, and "the owner's scope choice" (:237-239); the
  sources as ADR-031 names them (:233-235 and 477-478);
  `specfirst.gen.person` is src/specfirst/gen/person.py; every generated
  kit holds the file (:229-231). The pending places of track/read
  (ADR-031:237, 415-419; read-2b.md:109-110) map to it. Six fields, the
  mark, a source.
- Counts: 75 headings, each once, no gap; real 30, read 5, gen 4, std 36
  (:36-41).

### S55 (does not block) SME-63, C: the rule is an alternative's

Where: :1540-1544.

What: "a record with a dose as the entry `trt.start.source` reads it":
the definition belongs to its alternative `first_ex_with_dose`, the
house default; `first_ex_record` takes any EX record
(trt.start.source.yaml:6-12). So "no treatment start date" under A holds
with the house default only. The wording comes from pass 10's S49.

Fix: "as `trt.start.source`'s `first_ex_with_dose`, the house default,
reads it".

### S56 (does not block) SME-57: the approval of the plan is recorded here only

Where: :635-641.

What: "Planned before the freeze, approved on 2026-12-07 through the base
session". No committed file at `52548be` or `1c3698b` but this list
records that approval or the plan (ADR-032 and real.md say nothing of
it). It is the owner's matter, not a domain point.

Fix: none needed here; the commit that widens accepted@1 should record
the approval in ADR-032 or real.md, and this point then cites it.

Style: :766 is a short line inside SME-56's question; :22 of the header
is short.

## Corrections to pass 10

Some line numbers of pass 10 came from a script that skipped blank lines;
the places are right, the numbers were not: ADR-031, decision 6, is :237
and the answer A :415-419, not :193 and :344; read-2b.md:109-110, not
:100; outputid.py:18-19, not 15-16; accepted@1/README.md:19-20, not
15-16; std.md (catalog4):444-446, not 441-443. The others were read with
line numbers and stand.

Verdict: SIGNED (pass 11) of 1c3698b

# Pass 12

Reviewer: as in passes 7 to 11; same limits. Date: 2026-12-08.

Under review: `git diff bda8b88 8e731bd -- docs/state/sme-review.md`.
`bda8b88` is `main`, and its list is the list of `1c3698b`, signed in
pass 11 (compared byte for byte). `8e731bd`, the tip of `track/base`,
changes this one file in three places; the working tree equals it. A bare
":N" is a line of the list at `8e731bd` (1,788 lines; ASCII, LF, a final
newline; 75 headings). `track/catalog4` has moved from `e26bf70` to
`b2bff06`; the three changes are held to `b2bff06`.

## The changes

- SME-70 (:1647-1651): "ICH E9, section 3.1.2, Crossover Design (each
  subject is randomised to a sequence of two or more treatments)", as
  catalog.yaml of catalog@4 cites it at `b2bff06` (catalog.yaml:101-102;
  also catalog-4a.md:199-202). The section number and the words in
  brackets are catalog.yaml's; the heading "Crossover Design", and that
  2.2.2 is "Primary and Secondary Variables", rest on track catalog4's
  reading of ICH E9 (no committed file names the heading of 2.2.2). I
  could not open the guideline (no network). The definition the point
  asks about is unchanged (catalog.yaml:116-119).
- SME-71 (:1663-1666): no public source is named, as catalog.yaml says
  (:102-104); the reason given for dropping ICH E4 is catalog.yaml's
  words, again catalog4's reading. The definition is unchanged
  (:120-122).
- SME-63, C (:1540-1545): the definition is that of the alternative
  `first_ex_with_dose` of `trt.start.source`
  (trt.start.source.yaml:6-10 at `b2bff06`, unchanged since `e26bf70`),
  the house default (open-default@4 defaults.yaml:22). S55 is fixed.
- Nothing else changed: the diff has these three hunks only. No new line
  over 79; the two long headings of pass 11 (:1579, :1696) remain, as
  they must.

## New

### S57 (does not block) The other points of catalog@4 at `b2bff06`

Where: :1466, 1507, 1560-1561, 1714-1715.

What: the subsection still says "checked on track/catalog4 at
`e26bf70`", while SME-70 and 71 now cite `b2bff06`. At `b2bff06`
signal (c) of pop.adsl.subjects reads a disposition event (category
DISPOSITION EVENT) SCREEN FAILURE, where SME-61 (:1507) says "a DS
record SCREEN FAILURE", the wording of `e26bf70`; and open-default@4 now
holds the points SME-64 (defaults.yaml:31) and SME-74 (:42, 50, 143;
house.yaml:112), each naming a heading that names its decision, while
SME-64 and SME-74 say the house names them "once this heading is on
`main`" (:1560-1561, 1714-1715). The schema examples of S54 now name
SME-74 and SME-64.

Fix: when the subsection is next brought to `b2bff06` or later: the
commit, SME-61's (c), and the current state of SME-64 and SME-74.

Verdict: SIGNED (pass 12) of 8e731bd

# Pass 13

Reviewer: as in passes 7 to 12, an agent with a fresh context, which
wrote none of the list; same limits: nothing read outside the checkout,
other branches through git only. Date: 2026-12-09.

Under review: `git diff origin/main 9af9d6a`, `origin/main` being
`93d04eb`: CHANGELOG.md, two lines added (ADR-039, ADR-043), and
docs/state/sme-review.md in three places: the dates of the header
(:15-16), the count paragraph (:37-43) and the subsection of SME-76 to
SME-78 (:696-781). The list on `main` is the list of `8e731bd`, signed in
pass 12 (`git diff 8e731bd origin/main -- docs/state/sme-review.md` is
empty); the working tree equals `9af9d6a` for both files. A bare ":N" is
a line of the list at `9af9d6a` (1,877 lines). S56 and S57 are taken
(passes 11 and 12): the findings of this pass start at S58.

Sources: `origin/track/pvkit` at `9a44668`, the commit the subsection
names. The branch has moved on to `7d9634b`, eight commits that answer
real-6's review passes 1 to 8; I read them for what the points state
beyond their commit. generic.jsonl, BACKLOG.yaml, the kit's README and
PLAN.md are the same at both; gold/exceptions.yaml and ADR-042 (decisions
7, 10, 11 and 12; not 5) changed. catalog@3 on `origin/main`: the entries
ae.start.imputation, bds.unscheduled.use, bds.eot.record and
bds.window.table, the same at `9a44668`. The admiral templates are in the
fetch cache, outside the checkout, and were not opened: their line
numbers are held to the kit's files at `9a44668` and to real-6's review,
pass 1 (docs/reports/real-6.review.md at `7d9634b`), which read them in
the cache and found every line citation of the gold records, the
exceptions and the backlog reasons right (:119-125 there). Line numbers
of the pvkit files below are those of `9a44668` unless `7d9634b` is
named.

## What I checked, and how

Windows git in the checkout; my scripts (counts.py, adrs.py and the byte
check) lived in a scratch folder outside it; the release check ran under
WSL, reading the checkout.

1. The facts of SME-76 to 78, each opened with `git show` at `9a44668`:
   ADR-042 (decisions 4, 5, 7, 10 to 12); generic.jsonl; gold/
   exceptions.yaml; the 23 `pv.*` records of standard/BACKLOG.yaml
   (:296-367); the kit's README.md and kit.yaml (tier, pins, standard);
   PLAN.md 6.1 (the row D); `reproduce.record_problems` and
   `machine.decisions.catalog_problems` (the statement is held with
   `!=`: word for word). On `origin/main`: the four catalog@3 entries and
   their knowledge files; open-default@3 adam/advs.yaml (ABLFL, CHG,
   AVISIT). At `7d9634b`: ADR-042, exceptions.yaml, real-6.review.md.

       $ git diff --stat origin/main HEAD          (the bars cut short)
        CHANGELOG.md             |   2 +
        docs/state/sme-review.md | 103 +++...+++----
        2 files changed, 98 insertions(+), 7 deletions(-)
       $ git log --oneline 9a44668..origin/track/pvkit | wc -l
       8
       $ git diff --stat 9a44668 origin/track/pvkit -- \
           kits/pharmaverse-generic/gold/decisions/generic.jsonl \
           standard/BACKLOG.yaml kits/pharmaverse-generic/README.md PLAN.md
       (nothing)
       $ git diff --stat 9a44668 origin/main -- <the four catalog@3 entries>
       (nothing)
       $ python -I: the records of generic.jsonl at 9a44668 (abridged)
       ae.start.imputation {"rule": "first_of_month_not_before_first_dose"}
         stated; ad-adae L77-L82: 'highest_imputation = "M",',
         'min_dates = exprs(TRTSDT)'
       bds.window.table {"rule": "nominal_visit"} stated
       bds.unscheduled.use {"rule": "compete"} stated; ad-advs L130-L143:
         'str_detect(VISIT, "SCREEN|UNSCHED|RETRIEVAL|AMBUL") ~
         NA_character_,'; L185-L195: 'filter = (!is.na(AVAL) & ADT <=
         TRTSDT & !is.na(BASETYPE) & is.na(DTYPE))'
       bds.eot.record {"rule": "last_analysis_visit", "after": 5} stated;
         ad-advs L250-L261: 'filter_add = (4 < AVISITN & AVISITN <= 13 &
         ANL01FL == "Y" & is.na(DTYPE)),', 'DTYPE = "LOV"'
       $ git grep -n -E "1977|2007|UNSCHEDULED 3.1|2079|1931|\b370\b" \
           9a44668 -- kits/pharmaverse-generic docs/decisions/ADR-042.md \
           standard/BACKLOG.yaml src/specfirst/reproduce.py \
           tests/reproduce tests/unit/test_reproduce.py
       (nothing)
       $ the same at origin/track/pvkit, docs/reports/real-6*.md and the
         kit (abridged)
       real-6.review.md:69  ADVS ref 65032 built 32092 matched 31722
                            only_ref 33310 only_built 370; equal 9
       real-6.review.md:70  differ {ASEQ: 31722,
                            ADT/ADY/VSSEQ/VISIT/VISITNUM: 1931 each, ...
       real-6.review.md:82  ours: collected 29643, LOV 2449 (2079
                            matched, 370 only ours)
       real-6.review.md:90  year-only AE starts: 11, years 1977 to 2007,
                            each before the TRTSDT year;
       real-6.review.md:96  our end-of-treatment rows that differ (1931
                            matched) or are ours only (370),
       real-6.review.md:334 build gives the 10 UNSCHEDULED records no
                            analysis visit either, so no
       exceptions.yaml:52   years (1977 to 2007) are each before the
                            treatment start, so ASTDT is
       ADR-042.md:365       (12305) with their end-of-treatment records
                            (945). Ours has 370
       $ git grep -n "UNSCHEDULED 3.1" 9a44668 -- docs/reports/std-2a.md
       docs/reports/std-2a.md:279:  BASELINE (3) -> Baseline (0) 2783;
         UNSCHEDULED 3.1 (3.1) -> (none) ()        (the pilot's ADVS)

2. The header and the count paragraph, by script: the paragraph's ranges
   per track against the `#### SME-<n>` headings under each `## Track`;
   then where each commit the sections name stands.

       $ python -I counts.py docs/state/sme-review.md
       total claimed 78 = sum of counts 78 = headings 78
       real count 33 ranges give 33 headings under it 33 same set True
       read count 5 ranges give 5 headings under it 5 same set True
       gen count 4 ranges give 4 headings under it 4 same set True
       std count 36 ranges give 36 headings under it 36 same set True
       numbers 1..78 each once: True
       $ python -I: the fields of SME-76, 77 and 78
       each: Question, Where, Options, Recommended, Current state,
         Numbers; the mark "per recommendation, pending SME review"
       $ git merge-base --is-ancestor <c> origin/main, for each commit
       52548be no; 7a5a9ce no; f44c176 yes; e26bf70 no; b2bff06 no;
       9a44668 no
       $ git merge-base --is-ancestor origin/track/read origin/main
       yes (c523570)
       $ git log -1 --format='%h %ad %s' --date=iso bad3089
       bad3089 2026-12-08 14:01:27 -0500 Merge track/read: read-2b, unit
         hashes, input sets, leak proofs (issues #46, #51 and #44,
         ADR-031; review signed)
       $ git log --format='%h %ad %s' --date=iso origin/main..HEAD -- \
           docs/state/sme-review.md
       21dc760 2026-12-08 19:12:34 -0500 sme-review: SME-76 to SME-78,
         the choices of real-6 (track pvkit, at 9a44668)

3. CHANGELOG, by script: each `- ADR-nnn: title` line against the first
   line of `origin/main:docs/decisions/ADR-nnn.md`; then the release
   check under WSL.

       $ python -I adrs.py CHANGELOG.md
       items 36 first line 56 last line 91
       ascending, no repeat: True
       DIFFERS 89 '# ADR-039: The round record: counts only, written
         once (read-1d)' '# ADR-039: The round record: counts only,
         written once (read-1d, issue #47)'
       mismatches 1
       on main, not listed: []
       listed, not on main: []
       $ python -m specfirst.release check; python -m specfirst.release adrs
       release: the checkout holds: one version (0.0.0), the changelog
         and its decision records, the engine manifest
       - ADR-039: The round record: counts only, written once (read-1d)
       - ADR-040: A progress page built from git only, on GitHub Pages
         (issue #48)
       - ADR-043: The FOIA releases on phmpt.org as a test source
         (phmpt-assess)

4. Bytes, by script (`python -I`, reading the blobs at HEAD and the
   files in the working tree; the same for both):

       CHANGELOG.md: bytes=6616 lines=124 high=0 cr=0 tab=0
         other_ctrl=0 last=0a
       docs/state/sme-review.md: bytes=103439 lines=1877 high=0 cr=0
         tab=0 other_ctrl=0 last=0a; over 79 columns: :696, 1668, 1785

## What holds

- The intro (:698-707): tier D and "never a reading input" (PLAN.md 6.1,
  the row D, on track/pvkit only); the three pins (kit.yaml:31-33;
  ADR-042, decision 4); the nearest alternative, an exception for each
  difference and a record `pv.<slug>` per gap (ADR-042, decision 5);
  `9a44668` is on `origin/track/pvkit` only. See S60.
- SME-76 (:709-733): each place of "Where" (ADR-042:112-144;
  generic.jsonl:16; exceptions.yaml:42-50, the first entry of ADAE;
  BACKLOG.yaml:321-323); A, B and C as the entry (entries/
  ae.start.imputation.yaml:5-13, with "A date with an unknown month is
  not completed"); D as the backlog reason, with the record's two quotes;
  A the nearest, since `min_dates = exprs(TRTSDT)` is A's treatment
  start; L77-L82 as the record, the exception and the backlog; 11 records
  and the four variables (exceptions.yaml:42-49; ADR-042:143, 253;
  real-6.review.md:68). See S61.
- SME-77 (:735-756): "Where", and the backlog's target "bds.window.table
  and bds.unscheduled.use" (BACKLOG.yaml:345-347, so since `9a44668`); A
  and B as the entry (bds.unscheduled.use.yaml:5-9); C as the record's two
  quotes; the statement held word for word; L133-L137 as ADR-042:145-151
  and the AVISIT entry (exceptions.yaml:185), inside the record's
  L130-L143; L185-L195; ABLFL equal (ADR-042:288-290). See S61, S62.
- SME-78 (:758-781): A as the entry (bds.eot.record.yaml:13-21: greater
  than `after`, "whatever its date: the treatment end date is not read");
  5 fits the slot (int, min 0); D as the record's quote and
  BACKLOG.yaml:351-353; AVISITN is VISITNUM under `nominal_visit`
  (generic.jsonl:23; catalog@3 bds.window.table.yaml:38-42) and WEEK 4 is
  VISITNUM 5 (README.md:29; ADR-042:155; the relabel 4: 5 of
  exceptions.yaml:189); no slot for the upper bound or the treatment end
  (BACKLOG.yaml:353); L250-L261 and L138-L142 as the exceptions (:161,
  :190). The numbers agree: 1931 = 1484 + 247 + 200 and 370 = 33 + 133 +
  160 + 44 (real-6.review.md:96-98). See S61, S63, S64.
- Header and counts: 78 = 33 + 5 + 4 + 36; each number from 1 to 78 is
  one heading, under the track that counts it; SME-76 to 78 were added on
  2026-12-08 (`21dc760`). See S59.
- CHANGELOG: ADR-039 and ADR-043 are on `main`; the list is in number
  order and lists every decision record on `main`. See S58.
- Both files: ASCII, LF, a final newline.

## Findings

### S58 (blocking) CHANGELOG: the line of ADR-039 is not its title

Where: CHANGELOG.md:89.

What: "- ADR-039: The round record: counts only, written once (read-1d,
issue #47)". The first line of docs/decisions/ADR-039.md on `main` is
"# ADR-039: The round record: counts only, written once (read-1d)", and
`python -m specfirst.release adrs` prints it so. ADR-036, decision 1
(:35-36), makes the part "a list of `- ADR-nnn: title`"; the other 35
lines are their titles to the character (ADR-040's "(issue #48)" is in
its title). The release check passes because it holds the numbers only.
That ADR-039 is issue #47's is true (its status line), but not its title.

Fix: "- ADR-039: The round record: counts only, written once (read-1d)".

### S59 (blocking) The count paragraph: track/read is on `main`

Where: :40-42; SME-75 (:890), outside the diff, says the same.

What: "SME-54 to SME-78 come from branches not yet on `main`
(track/score, track/real, track/catalog4, track/read, track/pvkit)".
SME-75's commit `f44c176` is on `main` since `bad3089` (Merge track/read:
read-2b, 2026-12-08 14:01 -0500), and `origin/track/read` is an ancestor
of `origin/main` (src/specfirst/gen/person.py, which SME-75 names, is on
`main`). `21dc760` rewrote the paragraph five hours later and kept
track/read. SME-75 still says "follows A on track/read (not yet on
`main`)". The other commits the sections name (`7a5a9ce`, `52548be`,
`e26bf70`, `b2bff06`, `9a44668`) are not on `main`.

Fix: "SME-54 to SME-74 and SME-76 to SME-78 come from branches not yet
on `main` (track/score, track/real, track/catalog4, track/pvkit); read-2b
(SME-75) is on `main` since `bad3089`"; and in SME-75, "follows A on
`main` (read-2b, merged in `bad3089`)".

### S60 (does not block) The intro: what the reference was built from

Where: :700-703.

What: "the public admiral templates that built its reference ADaM:
admiral v1.5.0 at `3d82115b`, on pharmaversesdtm 1.6.0 (`0357d9c`) and
pharmaverseadam 1.4.0 (`c7d3881`)". Read as written, the templates built
the reference on pharmaversesdtm 1.6.0. They built it from 1.5.0
(ADR-042:32-35, from pharmaverseadam's NEWS.md); 1.6.0 is the kit's
input, pinned because the six files it reads did not change (ADR-042:
101-105; README.md:6-8; real-6's review could not check that claim,
real-6.review.md N8).

Fix: "the admiral v1.5.0 templates (`3d82115b`) that built its
reference, pharmaverseadam 1.4.0 (`c7d3881`), from pharmaversesdtm 1.5.0;
the kit reads pharmaversesdtm 1.6.0 (`0357d9c`), whose six files it reads
did not change (ADR-042, decision 4)".

### S61 (does not block) Numbers that no file at `9a44668` holds

Where: SME-76 :729-730 (1977 to 2007); SME-77 :754-755 (the 10 records
of UNSCHEDULED 3.1); SME-78 :777-779 (2079, 1931, 370).

What: none of these stands in a file of `9a44668` (the git grep above).
They come from real-6's review, pass 1 (real-6.review.md:69-98 and :334
on track/pvkit), run on a build of the `d1d565d` vector; `9a44668`
changed docs only (ADR-042, real.md, README.md, a backlog reason), so the
build is the same. At `7d9634b` the kit holds 1977 to 2007
(exceptions.yaml:50-55) and 2079 and 370 (ADR-042:359-367); 1931 is in
the review only. The visit name UNSCHEDULED 3.1 is recorded for the
pilot's ADVS (std-2a.md:279-280, 10 records), not for this kit; the
review says "the 10 UNSCHEDULED records". As S45 for the pilot's numbers
of catalog@4.

Fix: name the source in "Numbers" (real-6's review, pass 1; at
`7d9634b` also exceptions.yaml and ADR-042, decision 12), and drop "3.1"
or cite std-2a.md for it.

### S62 (does not block) SME-77: why A, and the CHG of the unscheduled records

Where: :747-751 and :754-755.

What: (a) "Recommended" gives no reason for A over B, where SME-76 and
SME-78 do. The reason is in catalog@3: under `nominal_visit` "A record of
an unscheduled visit has no analysis visit" (bds.window.table.yaml:
41-42; knowledge/bds.unscheduled.use.md:30-32), so on this kit A gives
C's result and B would keep these records from baseline. (b) "the 10
records ... have no analysis visit on either side" is true, but their
CHG differs: ours is AVAL - BASE, the reference has none. The entry CHG
with VISIT `^(AMBUL ECG|RETRIEVAL|UNSCHED)` (exceptions.yaml:199-204,
`cells`: it selects no equal cell) explains it under
`pv.bds-visits-by-name`, the record of C; the comment at `7d9634b` says
so ("and on the unscheduled visits", exceptions.yaml:252-255). The
house's CHG reads no `_ELIG` (open-default@3 adam/advs.yaml:315-322), so
the choice of A or B does not move it: "none on this data" holds for the
choice, not for the records.

Fix: (a) "the nearest: with `nominal_visit` an unscheduled record has no
analysis visit whatever is chosen, so A gives the template's result on
this kit"; (b) add "their CHG differs (ours AVAL - BASE, the reference
none), whatever is chosen here, filed under `pv.bds-visits-by-name`".

### S63 (does not block) SME-78: B by its id only

Where: :765.

What: the point asks whether an end-of-treatment record "should read the
treatment end date" (:780-781), and B, `last_on_treatment_value`, is the
catalog's alternative that does: "the last non-missing post-baseline
value on or before the treatment end date", with no lower bound
(bds.eot.record.yaml:6-12). A and D are stated; B is not.

Fix: state B as A is stated.

### S64 (does not block) SME-78 beyond `9a44668`: 44 of the 370, and `follows`

Where: :777-779.

What: at `9a44668` one `rows` entry files all 370 rows only ours has
under `pv.eot-window` (exceptions.yaml:150-161), and AVAL and CHG of the
1931 rows are explained by `follows` (:173-176, 205-208). real-6's
review found that 44 of the 370 repeat an AMBUL ECG REMOVAL record
(VISITNUM 6), which the template leaves out because that visit has no
analysis visit, not by its window (N1b, real-6.review.md:254-261); D as
:766-768 states it, read on the kit's AVISITN, would keep them. At
`7d9634b` they are a second entry under `pv.bds-visits-by-name`
(exceptions.yaml:198-208; ADR-042:365-367: 326 and 44), and `follows` is
gone (ADR-042:235, "Why no `follows`"): AVAL and CHG are `cells`
entries, pinned (:230-237, 273-280). The point's text holds at its
commit; it is what the next update must change.

Fix: when the subsection is brought to `7d9634b` or later: "370 are the
kit's only: 326 by the window, and 44 that repeat an ambulatory ECG
record, which the template gives no analysis visit (SME-77's C)".

Style: :696 is 89 columns, the only new line over 79 (a subsection
heading, which need not keep an ID: "### pharmaverse-generic (track
pvkit, real-6, ADR-042; at `9a44668`)" fits); :16 is a short line.

Verdict: NOT SIGNED (pass 13) of 9af9d6a; blocking: S58, S59

# Pass 14

Reviewer: as in passes 7 to 13; same limits. Date: 2026-12-09.

Under review: `git diff 9af9d6a 1b05eef -- CHANGELOG.md
docs/state/sme-review.md`, the answer to pass 13. `1b05eef`, the tip of
`track/base`, also commits pass 13 as written (this file at `1b05eef` is
the file at `9af9d6a` with my text of pass 13 appended, compared byte for
byte); the working tree equals `1b05eef`. A bare ":N" is a line of the
list at `1b05eef` (1,882 lines). Refs as read: `origin/main` `93d04eb`,
`origin/track/pvkit` `7d9634b`; the sources are those of pass 13.

## What I checked, and how

The diff, read in full (one hunk of CHANGELOG.md, four of the list); then
the scripts of pass 13 again on the blobs at `1b05eef`, and each new
statement against its source with `git show`.

    $ git diff --stat 9af9d6a 1b05eef
     CHANGELOG.md                      |   2 +-
     docs/reports/sme-review.review.md | 333 +++...+++
     docs/state/sme-review.md          |  33 ++--
     3 files changed, 353 insertions(+), 15 deletions(-)
    $ python -I adrs.py CHANGELOG.md (at 1b05eef)
    items 36 first line 56 last line 91
    ascending, no repeat: True
    89 - ADR-039: The round record: counts only, written once (read-1d)
        # ADR-039: The round record: counts only, written once (read-1d)
    mismatches 0
    on main, not listed: []
    listed, not on main: []
    $ python -I counts.py docs/state/sme-review.md (at 1b05eef)
    total claimed 78 = sum of counts 78 = headings 78
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 4 ranges give 4 headings under it 4 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    numbers 1..78 each once: True
    $ python -I: the fields of SME-75 to 78
    each: Question, Where, Options, Recommended, Current state, Numbers;
      the mark "per recommendation, pending SME review"
    $ grep -n -E "not yet|track/read|bad3089" docs/state/sme-review.md
      (abridged)
    40-42  ... (track/score, track/real, track/catalog4, track/pvkit),
           except SME-75 (track/read, on `main` since `bad3089`) ...
    710    are on track/pvkit, not yet on `main`.
    875    ### read-2b (track read, ADR-031; at `f44c176`)
    895    - Current state: follows A on `main` (track/read, merged in
           `bad3089`):
    (the other "not yet on `main`" lines: track/real :636, 665, 690;
    track/score :825, 847, 869; track/catalog4 :1560)
    $ bytes (python -I), at 1b05eef
    CHANGELOG.md: bytes=6605 lines=124 high=0 cr=0 tab=0 last=0a
    docs/state/sme-review.md: bytes=103711 lines=1882 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1673, 1790 (the two SME headings of
      pass 11)
    docs/reports/sme-review.review.md: bytes=103387 lines=2007 high=0
      cr=0 tab=0 last=0a; over 79 columns: none

## The findings of pass 13

- S58, fixed. CHANGELOG.md:89 is ADR-039's title to the character; all
  36 lines equal the first lines of their records on `main`, in number
  order.
- S59, fixed. :40-42 name track/score, track/real, track/catalog4 and
  track/pvkit, "except SME-75 (track/read, on `main` since `bad3089`)";
  SME-75 (:895-896) follows A "on `main` (track/read, merged in
  `bad3089`)". Both hold: `f44c176` and `origin/track/read` are
  ancestors of `origin/main`, merged in `bad3089`; the other commits the
  sections name are not on `main`, and every other "not yet on `main`"
  of the list names one of them.
- S60, fixed. :702-706: the templates, admiral v1.5.0 at `3d82115b`,
  built pharmaverseadam 1.4.0 (`c7d3881`) on pharmaversesdtm 1.5.0
  (ADR-042:32-35 at `9a44668`); the kit reads 1.6.0 (`0357d9c`;
  kit.yaml:31), whose data it reads are those of 1.5.0 (ADR-042:101-105;
  README.md:6-8). See S65 (a) for the citation.
- S61, open; does not block, as S45. The answer says the points cite
  real-6's review pass 1 for these numbers; they do not: SME-76 to 78
  (:712-784) name no review, only "exceptions". The numbers hold in that
  review (pass 13), which a later update can name.
- S62 and S64, open; do not block. Deferred to the update at pvkit's
  signed commit; real-6 is not signed yet (its review's last verdict,
  pass 8 of `67c3e8d`, is NOT SIGNED; real-6.review.md:2187 at
  `7d9634b`). The points hold at `9a44668`.
- S63, fixed. :768-770: B, `last_on_treatment_value`, "the last
  post-baseline value on or before the date of last dose (it reads the
  treatment end date)". See S65 (b).
- Style, fixed. :696 is 69 columns, and the commit stands on :698,
  "Checked at `9a44668` of track/pvkit.", so the header's "each section
  says which, and at which commit" still holds.
- Nothing else changed: the diff of the list has these four hunks only;
  SME-76, 77 and the rest of SME-78 are the text pass 13 reviewed.

## New

### S65 (does not block) Two words of the fixes

Where: :706 and :769.

What: (a) "(ADR-042, sources)": ADR-042 has no part of that name (its
parts are Context, Decisions, Consequences, Public references and For
the owner). The statement is decision 4, "The pins" (:101-105 at
`9a44668`), which the kit's README repeats (:6-8); real-6's review could
not check it (N8: the shallow clone in the cache lacks `f36cb47`).
(b) "the date of last dose" is the wording the catalog lists as words to
look for
(knowledge/bds.eot.record.md:15-16), not B's statement, "the last
non-missing post-baseline value on or before the treatment end date"
(entries/bds.eot.record.yaml:7). In this kit the treatment end date is
the latest end date of an exposure record with a dose (generic.jsonl:4,
`trt.end.source` `last_ex_end_date`), so the words hold here.

Fix: (a) "(ADR-042, decision 4)"; (b) none needed; the statement's words
would be closer to the catalog. Style: :770 is a short line ("treatment
end date). C,").

Verdict: SIGNED (pass 14) of 1b05eef

# Pass 15

Reviewer: as in passes 7 to 14; same limits; no web. Date: 2026-12-09.

Under review: `git diff 9e89942 d1e2167 -- docs/state/sme-review.md`, the
commits `91862d1` and `d1e2167`: the dates of the header (:16), the count
paragraph (:37-44) and the section "Track methods" with SME-79 to SME-84
(:1813-1957). `9e89942` is `origin/main`, which merged track/base after
pass 14; its list is the list of `1b05eef`, signed in pass 14, with
`8f1e55c`'s fix of S65 (a), "(ADR-042, decision 4)", and a reflow of
SME-78's options, the words unchanged (`git diff 1b05eef 9e89942`). Pass
14 is in this file as written (`8f1e55c` adds its 118 lines). The working
tree equals `d1e2167`. A bare ":N" is a line of the list at `d1e2167`
(2,027 lines).

Sources, through `git show` only: `origin/track/methods` at `e5eaa43`,
which issue-32's review signed in pass 3, and at its tip `b39a0f9`, two
commits later. At `e5eaa43`: ADR-045; standard/methods/model.cox_ph.yaml,
estimate.km_product_limit.yaml, test.logrank.yaml and README.md (I20 to
I23); the vectors tests/methods/estimate_km_product_limit.json and
model_cox_ph.json; tests/survival/test_survival_pilot.py;
src/specfirst/recompute/rwrite.py (the survival templates). At `b39a0f9`:
docs/reports/issue-32.md (:91-151 and 152-327), issue-32.review.md
(passes 1 and 3) and issue-32.e5eaa43.clean-clone.gate.log. CAMIS and the
papers were not opened: each citation is held to the way ADR-045, the
registry or the report cites it.

## What I checked, and how

Windows git in the checkout; my scripts (counts2.py and the byte check)
lived in a scratch folder outside it. Line numbers of the methods files
are those of `e5eaa43`, of the reports those of `b39a0f9`.

    $ git log --oneline e5eaa43..origin/track/methods
    b39a0f9 issue-32: the report's numbers for SME-79 to SME-84, with
      their commands (docs only)
    350f504 issue-32: the clean-clone gate of e5eaa43 passed; review pass
      3 signed (docs only)
    $ git diff --stat e5eaa43 b39a0f9          (the bars cut short)
     CHANGELOG.md                                       |   1 +
     docs/reports/issue-32.e5eaa43.clean-clone.gate.log | 331 +++
     docs/reports/issue-32.md                           | 261 +++-
     docs/reports/issue-32.review.md                    |  43 +++
     docs/state/methods.md                              |   8 +-
     5 files changed, 641 insertions(+), 3 deletions(-)
    $ git diff e5eaa43 b39a0f9 -- CHANGELOG.md
    +- methods: `issue-32`                       (in "Gates passed")
    $ git merge-base --is-ancestor <c> origin/main, for each commit named
    e5eaa43 no; 9a44668 no; 7a5a9ce no; 52548be no; e26bf70 no;
    b2bff06 no; f44c176 yes
    $ the gate log at b39a0f9 (grep, abridged)
    :7       commit:     e5eaa4328af220085cebac0ce9ad283b009a95a3
    :69-312  == [1/11] environment ... == [11/11] ASCII, each step
             followed by "-- PASS"
    last     clean clone gate issue-32: PASS
    $ issue-32.review.md at b39a0f9, :512-514
    ## Verdict, pass 3
    signed for `e5eaa43`: no finding open in the branch.
    $ the log's lines 239-250, 259-260 and 263-268 against
      issue-32.md:174-193: the same text (abridged)
    ard:A_KM/M_KM_3/Trt_Low: Python 33.0, R 33   (M_KM_4 27, M_KM_5 48)
    ard:A_KM/M_KM_3/Trt_High: Python 36.0, R 36  (M_KM_4 23, M_KM_5 46)
    ard:A_KM/M_KM_3/Trt_Pbo: Python None, R None
    ard:A_LR/M_LR_1/*: Python 8.177716313863596e-14, R 8.1777163138...
    ard:A_LR_SEX/M_LR_1/*: Python 1.3570223674055626e-13, R 1.35702...
    S1: 17 rows in both engines, ...; 152 events, 102 censored records
    S3: Xanomeline Low Dose against placebo, hazard ratio: breslow
      4.119087453499084, efron 4.147704103359186, discrete
      4.175720755029593
    S3: Xanomeline High Dose against placebo, hazard ratio: breslow
      4.9833819795566425, efron 5.025970043532146, discrete
      5.073624557103616
    S4: A_LR: reproduced, 1 rows, largest relative difference 3.2e-14
    S4: A_LR_SEX: reproduced, 1 rows, largest relative difference 3.5e-15
    $ issue-32.md:257-271 (abridged)
    ours Xanomeline Low Dose log_log 33.0 27.0 48.0 / log 33.0 28.0
      51.0 / linear 33.0 27.0 48.0
    ours Xanomeline High Dose log_log 36.0 23.0 46.0 / log 36.0 25.0
      47.0 / linear 36.0 24.0 46.0
    ours Placebo: None under each; survfit the same (log-log, log, plain)
    $ issue-32.md:301-302
    warning: Ran out of iterations and did not converge
    coxph groupB: coef -21.45 se 28760 hazard ratio 4.835e-10
    $ python -I: the two vectors at e5eaa43
    "the curve ends at 1/2: the median is halfway to the last time":
      time [1, 2, 3, 4], censor [0, 0, 1, 1]; median 3.0
    "a group without an event: every result missing": time 1 to 6,
      censor [0, 0, 1, 1, 1, 1], groups A A A B B B; every result null
    $ git grep -n -i -E "likelihood.ratio|score test|COVS|sandwich" \
        e5eaa43 -- docs/decisions/ADR-045.md standard/methods \
        docs/reports/issue-32.md src/specfirst/recompute/rwrite.py \
        src/specfirst/machine
    docs/decisions/ADR-045.md:175:- A robust (sandwich) variance, ...
    $ git grep -n -i "R vs SAS" b39a0f9 -- .
    (nothing)
    $ git show e5eaa43:src/specfirst/recompute/rwrite.py (grep, abridged)
    :37      KM_CONF_TYPE = {"log_log": "log-log", "log": "log",
             "linear": "plain"}
    :632-633 survival::survdiff (rho 0), the log-rank test with the
             hypergeometric variance
    :709-718 se from stats::vcov(fit); Wald limits from stats::qnorm
    $ python -I counts2.py docs/state/sme-review.md (at d1e2167)
    paragraph lines 37 to 44
    total claimed 84 = sum of counts 84 = headings 84
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 4 ranges give 4 headings under it 4 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    numbers 1..84 each once: True
    $ python -I: the fields of SME-79 to 84
    each: Question, Where, Options, Recommended, Current state, Numbers;
      the mark "per recommendation, pending SME review"
    $ git log --format='%h %ad' --date=iso 9e89942..d1e2167
    d1e2167 2026-12-09 02:32:49 -0500
    91862d1 2026-12-09 02:29:19 -0500
    $ bytes (python -I), at d1e2167
    docs/state/sme-review.md: bytes=111665 lines=2027 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1673, 1790 (the two SME headings of
      pass 11), no new one

## What holds

- The intro (:1815-1829): `e5eaa43` signed by issue-32's review, pass 3
  (issue-32.review.md:512-516); the clean-clone gate, 11 steps passed on
  `e5eaa43`; not on `main`. The R side cites survival's documentation,
  the SAS side is secondary through CAMIS and the SAS pages were not
  read (ADR-045:202-216, "not reachable from this session"); the page
  was read on 2026-12-09 (the review of that date, :24-26). The numbers
  stand at issue-32.md:152-327, with their commands. See S67, S68.
- SME-79 (:1831-1853): the three likelihoods, statement 3
  (model.cox_ph.yaml:47-58); breslow and efron the defaults of PHREG and
  coxph, discrete TIES=DISCRETE and ties "exact", TIES=EXACT not a value
  (statement 4, :59-63; ADR-045, decisions 2 and 3 and "Not decided
  here"); the option and its default (:102-104); "without ties they
  agree" (statement 3); the six hazard ratios to four places and 0.7 to
  1.8 per cent (issue-32.md:186-187, 196-200). See S68.
- SME-80 (:1854-1873): statement 6, its three transforms and the two
  defaults (estimate.km_product_limit.yaml:57-65); the options
  (:103-108); log_log as PHREG's and LIFETEST's CAMIS citations
  (ADR-045:209-214), log as survfit's documentation (:205); linear is
  survfit's "plain" (rwrite.py:37; the report's run); Brookmeyer and
  Crowley, statement 8; every median and limit, and Placebo's none
  (issue-32.md:201-203, 254-278). The log_log limits lie in (0, 1) by
  their form, exp(-exp(x)). See S68.
- SME-81 (:1874-1895): ADR-045, decision 3 and "Not decided here"
  (:94-102, 172-174); B as ADR-045's Context cites CAMIS, Reason 1
  (:34-37); the vector and its 3, and no arm of the pilot at 1/2
  (issue-32.md:280-285). See S66.
- SME-82 (:1896-1919): the Wald limits and test, statement 7
  (:74-79); every result missing, statement 8 (:80-85), and on a warning
  of coxph, ADR-045, decision 3 (:101-102); robust variance and Firth in
  "Not decided here" (:175); -21.45, 28760 and every result missing
  (issue-32.md:287-327); none missing on the pilot (:326-327). See S68,
  S69.
- SME-83 (:1920-1938): the hypergeometric variance (statement 2,
  test.logrank.yaml:21-30, Mantel 1966, Peto and Peto 1972), U and V
  summed over the strata (statement 3), the Moore-Penrose inverse and the
  rank as test.cmh (statement 4); survdiff with rho 0 (rwrite.py:632-633);
  the weighted tests in "Not decided here" (:175-177); the p-values and
  their agreement with survdiff (issue-32.md:183-184, 189-190, 204-205).
- SME-84 (:1939-1957): the event as test_survival_pilot.py builds it
  (SAFFL Y :100; PARAMCD TTDE :101-102; TRTA :105-106; A_LR_SEX :114;
  A_COX_* against Trt_Pbo under each ties :115-116); no CSR time-to-event
  table and Figure 14-1 not built (ADR-045:166-168); 152 events and 102
  censored records (S1; ADR-045:40-41: 254 records, 152 events). See
  S68.
- Header and counts: SME-79 to 84 dated 2026-12-09 (`91862d1`); 84 = 33 +
  5 + 4 + 36 + 6, each number from 1 to 84 one heading, under the track
  that counts it; of the commits the sections name only `f44c176` is on
  `main`, as the paragraph says.
- Bytes: ASCII, LF, a final newline; no new line over 79 columns.

## Findings

### S66 (blocking) SME-81: quantile.survfit's documentation is silent here

Where: :1879-1880, 1882-1884 and 1888-1890.

What: the point asks about a curve that stays at exactly 1/2 to the last
time. It calls statement 7 "R's documented rule of quantile.survfit",
cites R's answer for that case, the midpoint of the last part, to
"quantile.survfit's documentation; CAMIS, Reason 1", and recommends A
because "it is documented with its tolerance". Statement 7 says the
opposite for this very case: "The documentation does not cover a curve
that rises or has missing values, nor a part at 1/2 that reaches the last
time: those rules are stated as version 3.8-12 gives its results, and the
recomputation scripts check them against it"
(estimate.km_product_limit.yaml:86-89). ADR-045, decision 1 (:80-83),
and the report's licence section (issue-32.md:96-100) say the same. What
supports A here is survival 3.8-12's result, checked by the scripts, and
CAMIS's Reason 1, which describes R so (ADR-045:34-37; secondary). An SME
weighing A against B should know that at this case A is one version's
observed behaviour, not R's documented rule.

Fix: Where: "statement 7 (R's rule in the project's own words: the
documentation of quantile.survfit and, where it is silent, this case
among them, the results of survival 3.8-12)". A: "... the midpoint of a
flat part at 1/2 (quantile.survfit's documentation); where the curve
stays at exactly 1/2 to the last time, the midpoint of that last part,
which the documentation does not cover: survival 3.8-12's result
(statement 7), as CAMIS, Reason 1, describes R (secondary)".
Recommended: "documented, with its tolerance, where the curve meets or
lies at 1/2; at a last part at 1/2, survival 3.8-12's result, which the
recomputation scripts check against survival itself".

### S67 (does not block) "docs only after `e5eaa43`": one line outside docs/

Where: :1828.

What: besides four files under docs/, `b39a0f9` changes CHANGELOG.md at
the root: one line, "- methods: `issue-32`", under "Gates passed". No
code, test, registry or data file changes, so the numbers of issue-32.md
are those of `e5eaa43`'s code, as its :157-158 says; "docs only" holds
for documents, not for the folder docs/.

Fix: "(documents only after `e5eaa43`: docs/ and one line of
CHANGELOG.md)", or keep "docs only" meaning documents.

### S68 (does not block) Claims that no source of the commit makes

- SME-79 (:1844-1846): "the SAS procedure most CSRs were programmed
  with". ADR-045, decision 3, gives "SAS PROC PHREG's default" only; no
  committed file says that most CSRs were programmed with SAS.
- SME-79 (:1840-1841): "per CAMIS" for TIES=DISCRETE as ties "exact".
  ADR-045 (decision 2, :89-90) and statement 4 state it without a
  citation and cite CAMIS for the two defaults and the median only
  (:209-214); issue-32's review, which read the page, says it
  (issue-32.review.md:257-259). It holds, through the review.
- SME-80 (:1863): "SAS LINEAR": no committed file names CONFTYPE=LINEAR.
  R's "plain" holds (rwrite.py:37; the report's run).
- SME-82 (:1902-1903): "as coxph's summary prints by default (its
  documentation; Cox 1972; Kalbfleisch and Prentice 2002)". ADR-045
  cites the coxph documentation for ties "exact" only (:203-204),
  Kalbfleisch and Prentice for TIES=EXACT only (decision 2), and the Wald
  limits to Cox (1972) with the observed information (decision 1,
  :75-76); the recomputation script computes the limits itself from
  `stats::vcov(fit)` (rwrite.py:709-718), not from summary.
- SME-82 (:1904-1906): "coxph robust = TRUE, PHREG COVS" and
  "likelihood-ratio or score tests" are cited to "Not decided here",
  which lists the robust variance and Firth's likelihood (:175) and no
  likelihood-ratio or score test; the two option names stand in no
  committed file.
- The intro (:1824): the title "R vs SAS survival" stands in no
  committed file; ADR-045 calls the page "the PHUSE CAMIS project's
  comparison of R and SAS for survival analysis" (:210-211).
- SME-84 (:1954-1957): "None of the other options changes what the gate
  checks" is a forecast; no run with TRTP, another set or other strata
  is recorded.

Fix: name the source or drop the words: "the default of SAS PROC PHREG
(ADR-045, decision 3)"; "per issue-32's review (answer 2) and the coxph
documentation"; drop "SAS LINEAR" or mark it unchecked; "Wald limits and
test from the observed information (Cox 1972; ADR-045, decision 1)",
with "not offered, and not in ADR-045: likelihood-ratio and score
tests"; the ADR's name of the page; for SME-84, "would change nothing
the gate checks; not run".

### S69 (does not block) Two "Where" lines

- SME-82 (:1900): option A is the model-based variance, statement 5
  (model.cox_ph.yaml:64-68: "the observed information, not a robust
  variance"); statements 6 to 8 are the reference, the Wald limits and
  test, and the missing results. Fix: "statements 5 to 8".
- SME-79, 80, 82, 83 and 84 name "ADR-045" with no decision, where the
  other points of the list name one: the ties, decisions 2 and 3; the
  limits, decisions 1 and 3; the Cox variance and the missing results,
  decision 3; the log-rank test, decision 1; the gate's event, decision
  8.

Verdict: NOT SIGNED (pass 15) of d1e2167; blocking: S66

# Pass 16

Reviewer: as in passes 7 to 15; same limits; no web. Date: 2026-12-09.

Under review: `git diff d1e2167 a4697df -- docs/state/sme-review.md`, the
answer to pass 15: seven hunks, the intro of "Track methods" and SME-79 to
SME-84. `a4697df`, the tip of `track/base`, also commits pass 15 as
written (this file at `a4697df` is the file at `d1e2167` with my text of
pass 15 appended, compared byte for byte); the working tree equals
`a4697df`. A bare ":N" is a line of the list at `a4697df` (2,035 lines).
The sources are those of pass 15, at the same commits (`e5eaa43`,
`b39a0f9`); `origin/track/methods` is still `b39a0f9`.

## What I checked, and how

The diff read in full; each new citation and decision number held to
ADR-045 at `e5eaa43` (decision 1 :57-87, 2 :88-93, 3 :94-102, 8 :139-147;
"Not decided here" :170-180; "Public references" :182-216), to the
registry entries and to issue-32's review at `b39a0f9`; then the scripts
of pass 15 again.

    $ python -I: review file at a4697df == at d1e2167 + my pass 15
    True
    $ git diff d1e2167 a4697df -- docs/state/sme-review.md | grep -c "^@@"
    7
    $ python -I counts2.py docs/state/sme-review.md (at a4697df)
    paragraph lines 37 to 44
    total claimed 84 = sum of counts 84 = headings 84
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 4 ranges give 4 headings under it 4 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    numbers 1..84 each once: True
    $ python -I: the fields of SME-79 to 84, and each "Where"
    each: the six fields and the mark
    79 :1837 ADR-045, decisions 2 and 3     80 :1860 decisions 1 and 3
    81 :1881 decision 3, "Not decided here" 82 :1909 decisions 1 and 3
    83 :1932 decision 1                     84 :1951 decision 8
    $ bytes (python -I), at a4697df
    docs/state/sme-review.md: bytes=112217 lines=2035 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1673, 1790 (the two SME headings of
      pass 11), no new one

## The findings of pass 15

- S66, fixed. SME-81: "Where" (:1881-1885) calls statement 7 R's rule
  in the project's own words, from the documentation and, where it is
  silent, this case among them, from survival 3.8-12's results, as
  statement 7 says (estimate.km_product_limit.yaml:86-89); A (:1886-1891)
  cites the documentation for the line at 1/2 and a flat part, and for a
  last part at 1/2 survival 3.8-12's result, with CAMIS, Reason 1, as
  ADR-045's Context does (:34-37; secondary); "Recommended" (:1894-1899)
  says the same, and that in this case A is one version's observed
  behaviour, which ADR-045, decision 1 (:80-83), bears out.
- S67, fixed. :1829-1830: "documents only after `e5eaa43`: docs/ and one
  line of CHANGELOG.md", as `git diff --stat e5eaa43 b39a0f9` shows.
- S68, fixed, each item:
  - SME-79 (:1846-1849): PHREG's default, ADR-045, decision 3 (:94-95);
    see S70 for one word. (:1842-1843): discrete as ties "exact", per
    issue-32's review (issue-32.review.md:257-259) and the coxph
    documentation (ADR-045:203-204). TIES=EXACT not offered: decision 2
    (:90-93) and "Not decided here" (:172-174).
  - SME-80 (:1866): "R "plain"; the SAS name was not checked".
  - SME-82 (:1910-1915): the Wald limits and test from the observed
    information, Cox (1972) and ADR-045, decision 1 (:75-76); the robust
    variance and Firth's likelihood in "Not decided here" (:175); the
    likelihood-ratio and score tests "not offered, and not in ADR-045",
    which a search of ADR-045 for them confirms (pass 15).
  - The intro (:1824-1825): the page as ADR-045 names it (:210-211).
  - SME-84 (:1962-1964): the other options "would change nothing the
    gate checks ...; they were not run".
- S69, fixed. SME-82 (:1909) names statements 5 to 8 (the variance is
  statement 5, model.cox_ph.yaml:64-68). The decisions are the right ones
  at `e5eaa43`: ties, decision 2 (the numbered option and its values) and
  3 (its default); the limits, decision 1 (the options `ci_transform`
  and `confidence_level` with their values) and 3 (the defaults); the Cox
  limits, decision 1 (Wald, observed information) and 3 (model-based, not
  robust; every result missing); the log-rank test, decision 1 (the
  hypergeometric variance, the strata, the Moore-Penrose inverse); the
  gate's event, decision 8 (the reporting event on the pilot's ADTTE).
- Nothing else changed: the seven hunks are these; the numbers, the
  options' values and the counts are as pass 15 checked them.

## New

### S70 (does not block) SME-79: "the likelihood it used"

Where: :1847-1849.

What: "so a reproduction of a CSR hazard ratio programmed with that
procedure starts from the likelihood it used". That holds for a CSR that
kept PHREG's default; one that set TIES=EFRON or TIES=DISCRETE used
another likelihood, which is the case the option exists for.

Fix: "programmed with that procedure and its default".

Verdict: SIGNED (pass 16) of a4697df

# Pass 17

Reviewer: as in passes 7 to 16; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-09.

Under review: `git diff 37d4aeb 2530cf6 -- docs/state/sme-review.md`, the
pvkit subsection brought to real-6's merge: the count paragraph, the
subsection's "Checked at" line and its three "Current state" lines, the
Numbers of SME-76 to SME-78, a reason in SME-77's Recommended, and
SME-51's Where and Numbers. `2530cf6` changes that file only. Pass 16 is
committed in `09de496` as I wrote it (the 99 lines it appends are my text
line for line, and no other line of this file changed), and this file is
the same at `2530cf6`. A bare ":N" is a line of the list at `2530cf6`
(2,067 lines). The sources are read at `d8684a4`, the tip of
`origin/track/pvkit` and the second parent of `37d4aeb`; `main` took them
unchanged.

## What I checked, and how

The diff read in full; each number and each claim held to real-6.md
("Numbers for SME-76 to SME-78" :485-612, "For the base session"
:788-824), gold/exceptions.yaml, standard/BACKLOG.yaml, the catalog@3
entries `bds.unscheduled.use` and `bds.window.table`, the house's ADVS and
real-6's review (passes 1, 11 to 13), all at `d8684a4`; then the scripts
of the earlier passes.

    $ git diff --name-only 37d4aeb 2530cf6
    docs/state/sme-review.md
    $ git diff --shortstat 37d4aeb 2530cf6
     1 file changed, 56 insertions(+), 24 deletions(-)
    $ git log -1 --format=%p 37d4aeb
    b58f27f d8684a4
    $ for b in score real catalog4 methods read pvkit; do
        git merge-base --is-ancestor origin/track/$b origin/main &&
        echo "track/$b: on main" || echo "track/$b: not on main"; done
    track/score: not on main
    track/real: not on main
    track/catalog4: not on main
    track/methods: not on main
    track/read: on main
    track/pvkit: on main
    $ git diff --stat d8684a4 37d4aeb -- kits/pharmaverse-generic \
        standard/BACKLOG.yaml standard/catalog@3 \
        standard/houses/open-default@3 docs/decisions/ADR-042.md \
        docs/reports/real-6.md docs/reports/real-6.review.md; echo "exit $?"
    exit 0
    $ git diff --shortstat a4697df 09de496 -- docs/reports/sme-review.review.md
     1 file changed, 99 insertions(+)
    $ git diff --quiet 09de496 2530cf6 -- docs/reports/sme-review.review.md
    $ echo $?
    0
    $ python -I counts2.py docs/state/sme-review.md (at 2530cf6)
    paragraph lines 37 to 45
    total claimed 84 = sum of counts 84 = headings 84
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 4 ranges give 4 headings under it 4 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    numbers 1..84 each once: True
    $ bytes (python -I), at 2530cf6 and in the working tree
    docs/state/sme-review.md: bytes=114450 lines=2067 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1705, 1822 (the two headings of pass 16's
      :1673 and :1790, 32 lines down)

The sources the findings rest on (at `d8684a4`):

    $ git show d8684a4:docs/reports/real-6.md | sed -n '541,547p;561,564p'
    - CHG in 4320 cells: those 4310 and the 10 records of UNSCHEDULED 3.1.
      The template derives CHG only where AVISITN > 0 (ad_advs.R L220-L223),
      and its rule by name leaves all 4320 without AVISITN (L138-L142). Ours
      derives CHG = AVAL - BASE on every post-baseline record with a BASE,
      whatever its analysis visit (CHG in
      standard/houses/open-default@3/adam/advs.yaml). The 10 of UNSCHEDULED
      3.1 have no analysis visit in ours either.
    "The differences"). The cells come from the template's rule by name on
    planned visits, which is the backlog record's other target,
    `bds.window.table` (standard/BACKLOG.yaml), and from where each side
    derives CHG. The reviews' passes 11 and 12 matched the 4310 and the 10 to
    $ git show d8684a4:docs/reports/real-6.md | sed -n 795,798p
      cells of `pv.bds-visits-by-name` come from the template's rule by name
      on planned visits (`bds.window.table`) and from where each side
      derives CHG; 10 of its CHG cells lie on the one unscheduled visit,
      UNSCHEDULED 3.1, without being the decision's. Since `d804a73` the kit
    $ git show d8684a4:standard/houses/open-default@3/adam/advs.yaml |
        sed -n 315,322p
      - name: CHG
        type: float
        label: Change from Baseline
        derivation:
          case:
            - when: "_POST = 'Y' AND AVAL IS NOT NULL AND BASE IS NOT NULL"
              then: "AVAL - BASE"
            - otherwise: null
    $ git show d8684a4:standard/catalog@3/entries/bds.window.table.yaml |
        sed -n 41,42p
          The target day of the visit is its planned study day (VISITDY). A
          record of an unscheduled visit has no analysis visit.
    $ git show d8684a4:docs/reports/real-6.review.md | sed -n 3254,3256p
    - The CHG of the 4310 needs CHG's scope too: ours would keep AVAL - BASE
      on those records if they had no analysis visit, since CHG reads no
      AVISIT; there the template's visit rules and its CHG scope together

## What holds

- The count paragraph (:37-45): track/pvkit is on `main` (`37d4aeb`,
  whose second parent is `d8684a4`), track/read since `bad3089`; score,
  real, catalog4 and methods are not. 84 points, each once, each under
  the track the paragraph gives it.
- The subsection (:700-702, :713-714): the counts are those of the gate's
  run on the clean clone of `403896e` (real-6.md:487-490), and the three
  records are on `main`; the "Current state" lines (:734, :765, :793)
  agree with generic.jsonl (A in each; unchanged since `9a44668`,
  real-6.md:813-814). The three backlog records (:735, :766, :794) are
  BACKLOG.yaml:321, 345 and 351.
- SME-76 (:736-744): 11 of 1191 ADAE records (real-6.md:501), the four
  fields and no other record (:492-494, 502-505), the years 1977 to 2007,
  each before the treatment start (exceptions.yaml:51-54, entry 0), the
  proof on 11 of 11 (real-6.md:510-511). The reading "count as
  treatment-emergent in ours and not in the reference" holds: the
  template completes the year to a date before the treatment start, "so
  ... the event is not treatment-emergent" (exceptions.yaml:51-54); ours
  has no start date, and an event without one is emergent
  (ae.teae.no_start, :55-56); real-6's review read TRTEMFL missing in the
  reference and Y in ours on all 11 (real-6.review.md:90-91, 2835-2838).
  "years before": S72.
- SME-77, Recommended (:760-762): "like it, A lets unscheduled records
  compete for baseline" holds (compete, bds.unscheduled.use.yaml:7; the
  template's baseline reads every record on or before the treatment
  start, real-6.md:472-474, BACKLOG.yaml:347). The reading "B leaves them
  out of baseline too" holds: excluded's statement is "Records of
  unscheduled visits are not used for baseline or for analysis visits"
  (:9); "too", beside the analysis visits, which the template also
  leaves them out of. See S73 for what the reason leaves out.
- SME-77, Numbers (:767-770): the same ADVS with either alternative
  (real-6.md:559-560 and 793-794; real-6's review, pass 13,
  real-6.review.md:3459-3466); UNSCHEDULED 3.1, 10 records, the one
  unscheduled visit by the rule `unscheduled_visit`
  (bds.unscheduled.use.yaml:11-16; real-6.md:514-517, 526-531); after the
  treatment start (real-6.md:555-556; one subject, 15 days after TRTSDT,
  real-6.review.md:3220); no analysis visit with either alternative
  (real-6.md:557-559); ABLFL equal (real-6.md:560). "not this decision's"
  (:772) is real-6.md:552. Nothing in SME-77 credits the decision with a
  cell of `pv.bds-visits-by-name`; what it credits SME-51 with is S71.
- SME-78, Numbers (:795-806): 2449 and 2079 (real-6.md:583-584); 370 =
  326 `pv.eot-window` + 44 `pv.bds-visits-by-name` (:584-588, 600-601);
  160 of the 326 on the retrieval visit (:588-590); the 2079 every one of
  the reference's (:590-591); 1931 with VSSEQ, ADT, ADY, VISIT and
  VISITNUM, AVAL and CHG on 1726 each (:591-594, 602-608); 2449 of 2449
  and 2079 of 2079 hold their VSSEQ's record (:594-595, 610-611). The
  wording "explained by an exact proof" is gone with `follows`.
- SME-51 (:1523-1525, :1535-1547): the backlog record exists
  (BACKLOG.yaml:345); 4310 = 2060 + 1890 + 360 (real-6.md:526-531,
  536-540); AVISIT, AVISITN and ANL01FL in 4310 cells each, CHG in 4320,
  AVISIT and AVISITN in 265 each, 44 rows (real-6.md:534-550, 570-576).
  Each count is right; the reach of CHG is S71.
- Pass 13 to 16's open points: S61 closed (the subsection names its
  source, :700-702, and every number of SME-76 to SME-78 is in real-6.md
  or exceptions.yaml at `d8684a4`, UNSCHEDULED 3.1 at real-6.md:517 and
  531). S62 closed in its own terms: (a) a reason is given, see S73; (b)
  SME-77 now sends the gap's cells away from the decision and SME-51
  counts the CHG of the 10, see S71. S64 closed (:795-800: 326 and 44
  with their causes; no `follows`). S70 closed by `09de496` (:1879-1880,
  "with that procedure and its default").

## New

### S71 (blocking) SME-77: the gap's CHG cells are not SME-51's

Where: :770-772; SME-51 :1542-1543.

What: "The cells of the gap `pv.bds-visits-by-name` are SME-51's (the
visits `nominal_visit` keeps), not this decision's." Among those cells
are 4320 of CHG (real-6.md:541, 574). 10 of them lie on UNSCHEDULED 3.1,
which `nominal_visit` gives no analysis visit (bds.window.table.yaml:
41-42; :768-770 says so one sentence earlier), so they are not on a visit
`nominal_visit` keeps. They differ because of where each side derives
CHG: ours on every post-baseline record with a BASE, whatever its
analysis visit (advs.yaml:315-322; real-6.md:544-546), the template only
where AVISITN > 0 (real-6.md:542-543). The CHG of the 4310 has that cause
too: ours would keep it if those visits had no analysis visit, since CHG
reads no AVISIT (real-6's review, N38, real-6.review.md:3254-3257). So no
option of SME-51 moves the 4320 CHG cells: its B, a slot that left those
visits without an analysis visit, would move AVISIT, AVISITN and ANL01FL
of the 4310, the 265 and the 44, not CHG. real-6.md gives both causes
(:561-564) and says so to the base session (:795-798); the list keeps
one. Pass 12 of real-6's review blocked on these 10 cells credited to
this decision (N37); credited to SME-51, they mislead the same way: an
SME who takes B at SME-51 would expect them to go. BACKLOG.yaml:347 lists
CHG among what `nominal_visit` keeps on the ambulatory ECG and retrieval
visits, a line N38 left to the track std; it does not reach the 10.
SME-51's :1542-1543 ("ours derives CHG on them and on the 10 unscheduled
records, the template does not (4320 cells)") is true and names the
cause, but under SME-51's Numbers it reads as SME-51's reach.

Fix: :770-772: "The cells of the gap `pv.bds-visits-by-name` are not this
decision's: AVISIT, AVISITN and ANL01FL of the 4310, the 265 baselines
and the 44 end-of-treatment records come from the template's rule by
name on planned visits (`bds.window.table`, SME-51); the 4320 CHG cells,
10 of them on UNSCHEDULED 3.1, come from where each side derives CHG
(ours on every post-baseline record with a BASE, the template only where
AVISITN > 0), which neither SME-51 nor this decision moves." In SME-51,
after "(4320 cells)": ", from where each side derives CHG, which neither
option here moves (ours derives it whatever the analysis visit)".

### S72 (does not block) SME-76: "years before treatment", "three dates"

Where: :740-742.

What: (a) "11 events that began years before treatment": the sources
say each start year is before the year of the treatment start
(exceptions.yaml:52-54; real-6.review.md:90, 287-288, 2838: "every date
before TRTSDT"); none says by how much. A start "2007" before a treatment
start early in 2008 may be weeks before it. It is likely true on this
data, but no file at `d8684a4` holds the treatment start years. (b) "ours
leaves the three dates missing": ASTDTF is the date's imputation flag and
ASTDY a day; real-6's review found these words in real-6.md (N36,
real-6.review.md:3022-3023), which now names the three (real-6.md:496).

Fix: (a) "11 events that began in a year before the treatment start", or
a source for the gap; (b) "ours leaves ASTDT, ASTDTF and ASTDY missing".

### S73 (does not block) SME-77: the reason for A compares baseline only

Where: :760-762.

What: on analysis visits A differs from the template (A: "compete for
baseline and for analysis visits", bds.unscheduled.use.yaml:7; the
template gives an unscheduled visit none, ad_advs.R L133-L137) and B
agrees with it; the reason weighs baseline only. What makes A the nearer
on this kit is `nominal_visit`: a post-baseline unscheduled record gets
no analysis visit whatever is chosen (bds.window.table.yaml:41-42;
knowledge/bds.unscheduled.use.md:30-32; real-6.md:557-559), so there A
gives the template's result, and A and B differ on baseline alone. This
was S62 (a)'s fix.

Fix: "A is the alternative nearest the template: like it, A lets
unscheduled records compete for baseline, and under `nominal_visit`
(SME-51) a post-baseline unscheduled record gets no analysis visit with
either; B leaves them out of baseline too."

Not in this pass: real-6.md:816-820 leaves the heading of PLAN.md section
6 ("three tiers") to the base session; that is PLAN.md's, not the list's.

Verdict: NOT SIGNED (pass 17) of 2530cf6; blocking: S71

# Pass 18

Reviewer: as in passes 7 to 17; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-09.

Under review: `git diff 7646d2c 6f9601c -- docs/state/sme-review.md`, the
answer to pass 17: four hunks, in SME-76's Numbers, SME-77's Recommended
and Numbers, and SME-51's Numbers. `6f9601c` changes that file only, and
this file is at `6f9601c` as pass 17 committed it (`7646d2c`). A bare ":N"
is a line of the list at `6f9601c` (2,076 lines). The sources are those of
pass 17, at `d8684a4`, which `main` took unchanged.

## What I checked, and how

The diff read in full; each new sentence held to the lines pass 17 cited
for it (real-6.md:541-547, 557-564, 795-798; advs.yaml:315-322;
bds.window.table.yaml:41-42; knowledge/bds.unscheduled.use.md:30-32;
exceptions.yaml:51-56; real-6.review.md:3254-3257, N38); then the scripts.

    $ git diff --name-only 7646d2c 6f9601c
    docs/state/sme-review.md
    $ git diff 7646d2c 6f9601c -- docs/state/sme-review.md | grep -c "^@@"
    4
    $ git diff --quiet 7646d2c 6f9601c -- docs/reports/sme-review.review.md
    $ echo $?
    0
    $ python -I counts2.py docs/state/sme-review.md (at 6f9601c)
    paragraph lines 37 to 45
    total claimed 84 = sum of counts 84 = headings 84
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 4 ranges give 4 headings under it 4 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    numbers 1..84 each once: True
    $ bytes (python -I), at 6f9601c and in the working tree
    docs/state/sme-review.md: bytes=115067 lines=2076 high=0 cr=0 tab=0
      last=0a; over 79 columns: :743 (90), :1714, :1831 (the two old
      headings, 9 lines down)

## Pass 17's findings

- S71: closed. SME-77 (:773-779) no longer gives the gap's cells to
  SME-51 alone: AVISIT, AVISITN and ANL01FL of the 4310, the 265 and the
  44 to the template's rule by name on planned visits (real-6.md:561-563;
  N38 says that much holds for those, real-6.review.md:3257-3260), the
  4320 CHG cells, 10 on UNSCHEDULED 3.1, to where each side derives CHG
  (real-6.md:541-547, 563-564, 795-798). "which neither SME-51 nor this
  decision moves" holds: ours derives CHG whatever the analysis visit
  (advs.yaml:315-322), so no subset of visits moves it, and on this data
  `compete` and `excluded` give the same ADVS (real-6.md:559-560).
  SME-51 (:1549-1552), the sentence asked about: ", from where each side
  derives CHG, which neither option here moves (ours derives it whatever
  the analysis visit)" is true for both options: B (slots for the subset
  of visits and the analysis visit's name and number, :1533-1534) changes
  which records have an analysis visit, and CHG reads none (N38). It is
  my wording of pass 17, and it reads twice: see S74 (c).
- S72: closed. :740: "ours leaves ASTDT, ASTDTF and ASTDY missing"
  (exceptions.yaml:54-55; real-6.md:496); :741-742: "began in a year
  before the treatment start", what exceptions.yaml:52-54 and
  real-6.review.md:90 say.
- S73: closed. :761-763: "under `nominal_visit` (SME-51) a post-baseline
  unscheduled record gets no analysis visit with either" is
  bds.window.table.yaml:41-42, knowledge/bds.unscheduled.use.md:30-32 and
  real-6.md:557-559; "B leaves them out of baseline too" still holds
  (bds.unscheduled.use.yaml:9).

Nothing else changed: the four hunks are these lines; the counts, the
other points and the rest of the subsection are as pass 17 read them.

## New

### S74 (does not block) Wrapping and two words

Where: :743; :763-764; :774; :1549-1552.

What: (a) :743 is 90 columns, the one line over 79 that is not a heading;
:764 ("too. Source: admiral v1.5.0,") and :1552 are short lines. (b)
SME-77 (:774), my wording of pass 17: "the 4310" and "the 265 baselines"
have no antecedent in SME-77; they are SME-51's (:1545-1553). (c) SME-51
(:1549-1552), my wording too: "ours derives CHG on them and on the 10
unscheduled records, the template does not (4320 cells), from where each
side derives CHG" says the cause twice.

Fix: (a) wrap :743-744 and :763-766 and :1549-1553 again. (b) "AVISIT,
AVISITN and ANL01FL of the 4310 records of the ambulatory ECG and
retrieval visits, the 265 baselines from a screening visit and the 44
end-of-treatment records". (c) "ours derives CHG on them and on the 10
unscheduled records, the template does not (4320 cells), and neither
option here moves that: ours derives CHG whatever the analysis visit".

Verdict: SIGNED (pass 18) of 6f9601c

# Pass 19

Reviewer: as in passes 7 to 18; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-09.

Under review: the uncommitted change of docs/state/sme-review.md on
`4c86b7c` (HEAD, = `origin/main`), `git diff -- docs/state/sme-review.md`:
eight hunks, 16 lines in and 11 out, from blob `b35b839` to `c3b4f72`. It
moves SME-79 to SME-84 (track methods, issue #32) to `main`: the count
paragraph, the "Checked at" paragraph of "Survival methods" and the six
"Current state" lines. A bare ":N" is a line of the list in the working
tree (2,080 lines). docs/state/base.md is also changed in the working
tree; it is not under review. This file is at HEAD as pass 18 committed
it (`eba8d72`, an ancestor of HEAD).

## What I checked, and how

The squash, against git:

    $ git cat-file -p 8ee14f0 | grep ^parent
    parent a257938431be58979ab86866bf00f9bc30b7de7f
    $ git rev-parse 8ee14f0^{tree} b1f9dc8^{tree}
    1da92c8c59a6a2e2cb5583be48228e3badfdceff
    1da92c8c59a6a2e2cb5583be48228e3badfdceff
    $ git diff --name-only 8ee14f0 4c86b7c
    docs/reports/issue-32.md
    docs/state/methods.md

What track methods did after `e5eaa43`, commit by commit on its first
parent, and the merges of `main` it took:

    $ git log --first-parent --no-merges --format=%h e5eaa43..b1f9dc8 |
        while read c; do f=$(git diff --name-only $c^ $c | grep -v ^docs/)
        echo "$c ${f:-(docs/ only)}"; done
    b1f9dc8 (docs/ only)
    8deb487 (docs/ only)
    046c05a (docs/ only)
    8e694b0 (docs/ only)
    13c33db (docs/ only)
    0a50e75 (docs/ only)
    e9a63b1 tests/unit/test_recompute_survival.py
    b39a0f9 (docs/ only)
    350f504 CHANGELOG.md
    $ git log --first-parent --merges --format='%h %p' e5eaa43..b1f9dc8
    cb7f079 954122e a257938
    954122e 8e694b0 37d4aeb
    9d779d1 13c33db b58f27f
    74022ac e9a63b1 5b02b63

(each second parent is on `main`.) Whether a merge changed methods' own
files: for each of the 44 files of `git diff --name-only a257938
8ee14f0`, the track's own patch at `e5eaa43` (against its merge base with
`main`, `6b83949`) and at `b1f9dc8` (against `a257938`), by `git
patch-id --stable`:

    same: 35
    differ: CHANGELOG.md docs/lessons.md
    docs/reports/issue-32.0a50e75.issue-29.gate.log
    docs/reports/issue-32.74022ac.real-5b.gate.log
    docs/reports/issue-32.e5eaa43.clean-clone.gate.log
    docs/reports/issue-32.md docs/reports/issue-32.review.md
    docs/state/methods.md tests/unit/test_recompute_survival.py

and what a point cites, on `main`:

    $ git diff --stat e5eaa43 4c86b7c -- standard/methods/model.cox_ph.yaml \
        standard/methods/estimate.km_product_limit.yaml \
        standard/methods/test.logrank.yaml standard/methods/registry.json \
        tests/survival/test_survival_pilot.py docs/decisions/ADR-045.md \
        env/system.lock; echo "exit $?"
    exit 0
    $ (python) docs/reports/issue-32.md, "Numbers for the SME points"
    b39a0f9: lines 152 to 328; main (4c86b7c = b1f9dc8 there): 169 to 346
    the same text but its first paragraph (b39a0f9 :157-159, main
      :174-177: "The code is that of `e5eaa43`; the commits after it
      change docs only" became "The commands printed these outputs on
      `e5eaa43`; on the merged tip `74022ac` they print the same")
    SME-82's lines 287 to 327 at b39a0f9 = lines 305 to 345 on main

Then the scripts:

    $ for b in score real catalog4 methods read pvkit; do ...
    track/score: not on main
    track/real: not on main
    track/catalog4: not on main
    track/methods: not on main
    track/read: on main
    track/pvkit: on main
    $ python -I counts2.py docs/state/sme-review.md (working tree)
    paragraph lines 37 to 46
    total claimed 84 = sum of counts 84 = headings 84
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 4 ranges give 4 headings under it 4 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    numbers 1..84 each once: True
    $ bytes (python -I), working tree
    docs/state/sme-review.md: bytes=115435 lines=2080 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1714, 1831 (the two old headings)

## What holds

- The squash: `8ee14f0` has one parent, `a257938`, and the tree of
  `b1f9dc8`, so `main` holds track methods at `b1f9dc8` byte for byte;
  `4c86b7c` after it changes issue-32.md and methods.md only. Review
  pass 7 signed `046c05a` (issue-32.review.md:971-978 at `b1f9dc8`); the
  two commits after it change docs/ only, so "(review pass 7)" (:1860)
  holds.
- The six "Current state" lines (:1895, 1916, 1945, 1967, 1987, 2005)
  name `main` and `8ee14f0`. On `main` the three entries, ADR-045 and
  the pilot test are those of `e5eaa43` (the empty stat above), so A
  (and A at 95) is what `main` follows.
- The count paragraph (:37-46): score, real and catalog4 are not on
  `main`, and their sections say so (:639, 668, 693, 853, 875, 897,
  1601); read and pvkit are, since `bad3089` and `37d4aeb`; methods is on
  `main` as a squash, not as an ancestor (`origin/track/methods` is not
  an ancestor of `main`), which the paragraph says. 84 points, each once.
- The claim "nothing a point below cites changed after `e5eaa43`", for
  what the points cite as code, entries, test and ADR: holds. The track's
  own commits after `e5eaa43` touch docs/ only, but for CHANGELOG.md
  (`350f504`) and tests/unit/test_recompute_survival.py (`e9a63b1`); its
  four merges take `main` (each second parent is on `main`), and the
  track's own patch of every code, entry and test file is the same at
  `e5eaa43` and at `b1f9dc8` (35 of 44; the other 9 are those two files
  and seven under docs/). So your reading is confirmed, with one word on
  the test (S75 b), and one on the report the points cite (S75 a, S76).
  survival is 3.8-12 at both ends (env/system.lock:33).
- S74 (pass 18): closed in `148c06b`, as proposed.

## New

### S75 (does not block) "nothing a point below cites changed"

Where: :1861-1863.

What: (a) the points cite docs/reports/issue-32.md for every pilot number
(:1872-1876; SME-82 :1971), and it changed after `e5eaa43`: its "Numbers
for the SME points" were written in `b39a0f9`, and on `main` the section
stands 17 lines lower with a new first paragraph (above). The numbers
themselves are the same, and the paragraph's own parenthesis says
documents changed, so the sentence means the code; read literally it is
false for the one document the points cite. (b) "the variable names of
one test": `e9a63b1` also takes ROOT from `specfirst.paths.repo_root()`
(a new import) in place of `Path(__file__).resolve().parents[2]`; no
point cites that test.

Fix: "no entry, test, engine or ADR a point below cites changed after
`e5eaa43` (the track's commits since then are merges of `main`,
documents, and one unit test's names and root, `e9a63b1`); the numbers
stand unchanged in docs/reports/issue-32.md on `main`".

### S76 (does not block) The lines of issue-32.md on `main`

Where: :1874-1876 ("at `b39a0f9` ... lines 152 to 327"); SME-82 :1971
("lines 287 to 327").

What: both hold at `b39a0f9`, which the paragraph names; but `b39a0f9`
is on track/methods only (a squash keeps no ancestor), and on `main` the
same text is at lines 169 to 346 and 305 to 345. A reader of `main`
following the numbers starts in "Choices per recommendation" (:147-168
there), and for SME-82 in the block of SME-80 and SME-81 (:226-304),
missing the last 18 lines of SME-82's.

Fix: cite issue-32.md at `8ee14f0` (or `main`), "Numbers for the SME
points", lines 169 to 346, and in SME-82 lines 305 to 345; or keep
`b39a0f9` and say it is on track/methods only.

Verdict: SIGNED (pass 19) of blob c3b4f72 on 4c86b7c; S75, S76 do not block

# Pass 20

Reviewer: as in passes 7 to 19; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-09.

Under review: the uncommitted change on `2ef068f` (HEAD, = `origin/main`),
`git diff -- docs/state/sme-review.md docs/state/base.md`: in the list
(blob `77a90bd` to `ea08837`, three hunks) the "Added since" line, the
count paragraph and a new section "Phrasing families and documents" under
"## Track gen" with SME-91 and SME-92; in base.md (blob `31632a0` to
`a1d8152`) one date. A bare ":N" is a line of the list in the working tree
(2,158 lines). Pass 19 is at HEAD as I wrote it (committed in `1bac2cf`),
and S75 and S76 are applied as proposed (:1936-1954, :2049).

## What I checked, and how

The diff read in full; each statement of SME-91 and SME-92 held to its
sources at `3d92210`: docs/reports/gen-3b.md :9-169 ("Numbers for SME-91
and SME-92"), docs/decisions/ADR-049.md decisions 2, 3, 4 and 5
(:65-128, 130-152, 167-177), src/specfirst/gen/natural_families.py
(`FAMILY_RULES` :85-92, `MAX_LIKENESS_MEDIAN` :63) and
src/specfirst/gen/documents.py (`_PROTOCOL_SECTIONS`, `_SAP_SECTIONS`,
`_TABLE_SECTIONS`, `SECTIONS` :74-114, `home_of` :123-135); the numbers
recomputed from the store; then the counts and the dates.

    $ git merge-base --is-ancestor 3d92210 origin/track/gen3; echo $?
    0
    $ git merge-base --is-ancestor origin/track/gen3 origin/main; echo $?
    1
    $ git diff --stat c51f3b7 3d92210
     docs/reports/gen-3b.md | 169 +++++++++++++++++++++++++++++++++++++++++
     1 file changed, 169 insertions(+)
    $ git diff --stat 3d92210 2782713 -- src/specfirst/gen/rewrites \
        src/specfirst/gen/natural_families.py src/specfirst/gen/documents.py \
        docs/decisions/ADR-049.md; echo "exit $?"
    exit 0
    $ diff <(git show 3d92210:docs/reports/gen-3b.md | sed -n 9,169p) \
        <(git show 2782713:docs/reports/gen-3b.md | sed -n 126,286p); echo $?
    0

Between `3d92210` and `2782713` the branch merged `main` (`8ee14f0`), set
GENERATOR to gen-1b.1 (src/specfirst/gen/__init__.py), changed one unit
test (test_gen_families.py) and the gate's descriptions, and filled the
report around the section, which moved to :126-286 unchanged; nothing the
two points cite changed. At `2782713` the report's Verdict is "(Filled in
once the gates have run.)" and no gen-3b.review.md exists, so "the review
and the gate gen-3b are still to come" (:1029-1030) holds.

The numbers, from the store at `3d92210` (the report's script, run with
Windows Python on `git show` copies of families/m1.jsonl and m2.jsonl):

    m1 105 median 0.8295 min 0.3439 max 0.9737 accepted attempt > 1: 0
    m2 105 median 0.6377 min 0.2421 max 0.943 accepted attempt > 1: 5
    m2 < m1: 86 of 105
    trt.end.source last_ex_end_date
     std: The treatment end date is the latest end date of an exposure
      record with a dose.
     m2: Only exposure records with a dose are considered, and the latest
      of their end dates is the treatment end date.
    (the five m2 records of two attempts, ae.teae.end, tfl.output.include,
    tfl.population, date.studyday.origin, bds.eot.record: the first
    attempt's text equals the m1 text, blanks and case aside, and has no
    read-back; every accepted attempt of m1 and m2 holds one read-back)

The counts and the bytes:

    $ python -I counts2.py docs/state/sme-review.md (working tree)
    paragraph lines 37 to 49
    total claimed 86 = sum of counts 86 = headings 86
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 6 ranges give 6 headings under it 6 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    numbers 1..92 each once: False
    $ python -I: the headings "#### SME-n"
    headings 86 dupes []
    missing in 1..92: [85, 86, 87, 88, 89, 90]
    SME-91 :1034 and SME-92 :1073, both under "## Track gen"
    SME-85 to SME-90 named only at :41-42
    $ bytes (python -I), working tree
    docs/state/sme-review.md: bytes=120237 lines=2158 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1792, 1909 (the two old headings)
    docs/state/base.md: high=0 cr=0 tab=0 last=0a; the same lines over 79
      as at HEAD (:11, 200-206, a table); the changed line is 72

The refs SME-85 to SME-90 could come from:

    $ git rev-parse --short origin/track/rounds origin/track/phmpt
    1d85b91
    b623b6d
    $ git grep -n -E "SME-(8[5-9]|90)" origin/track/rounds -- docs
    origin/track/rounds:docs/decisions/ADR-046.md:12:review (the owner's
      standing rule of 2026-11-23; SME-85 in
    $ (every local and origin branch) git grep -l -E "SME-8[6-9]|SME-90"
    (nothing)

The dates:

    $ git log -1 --format=%cd --date=iso 8ee14f0
    2026-12-09 22:48:34 -0500
    $ TZ=UTC git log -1 --format=%cd --date=iso-local 8ee14f0
    2026-12-10 03:48:34 +0000

## What holds

- SME-91. The m1 brief is FAMILY_RULES["m1"] word for word
  (natural_families.py:86-87; gen-3b.md:22-24); the m2 brief is a fair
  summary of :88-92, in the words of ADR-049:118-120. Option A's gate
  (m2's median below m1's and at most 0.75) is ADR-049:125-127 and
  `MAX_LIKENESS_MEDIAN`. C is the report's question 3 (:106-108); B is
  the base session's, from question 1 (:100-101). Every number holds:
  105 and 105 accepted (gen-3b.md:37-38); the likeness as defined
  (:42-43); 0.830 (0.344 to 0.974) and 0.638 (0.242 to 0.943), rounded
  from :72-73; 86 of 105 (:74); five m2 texts written twice, the first
  the m1 text refused by the sameness check (:73, 92-94; ADR-049:121-124);
  every accepted text accepted on its first read-back (:94-96); the
  furthest m2 text and its standard form word for word (:77, 79).
- SME-92. The protocol and SAP headings of option A are `SECTIONS`
  (documents.py:96-114) as gen-3b.md:126-150 prints them, the four
  subsections of "Planned outputs" being the four table families of
  `_TABLE_SECTIONS`. The six `bds.*` decisions of the new section
  (gen-3b.md:144), the three new subsections and the sections left out
  (:153-158), and "The protocol keeps the analysis sets and the causality
  values that count as related" (ADR-049:167-169) hold; B and C are the
  report's questions 2 and 3 (:164-169).
- Which decisions stand where: decision 3 for the briefs and decision 5
  for the headings, each saying "per recommendation, pending SME review"
  with its number (ADR-049:127-128, 177).
- The count paragraph: 86 = 33 + 5 + 6 + 36 + 6, each heading under the
  track it is counted in, each number once; 85 to 90 are the only
  numbers missing and are named as held. track/gen3 is not on `main`;
  score, real and catalog4 are not either (pass 19).
- "Added since": SME-91 and SME-92 with 2026-12-09, the date of
  `3d92210` (2026-12-09 23:03:12 -0500).
- base.md: "Merged on 2026-12-09" is the committer date of `8ee14f0` in
  its own zone, -0500; see S79 for UTC.

## New

### S77 (does not block) SME-91: which kits, and what the read-back holds

Where: :1036-1037; :1056-1059.

What: (a) "a generated kit states each decision in one of two phrasing
families, drawn by its seed": a kit of split train, dev or test draws
each statement's family among m1 and m2 (ADR-049:120-121); a sealed kit
takes every paragraph from the held-out family, now the stand-in
`h0-test` (:146-152). (b) "read back by a second model on two
renderings": a template without a slot whose output has one phrase
renders the same both ways and is read once, 68 of the 105 (:80-81). (c)
"so a text that states another rule is refused whatever its wording":
the verifier is a model that judges whether the text states the rule
exactly (:83-89), held to planted items in each call (:98-107); it
refuses what it reads as another rule. That is the SME's own question 2,
which the reason should not answer in advance.

Fix: (a) "a kit of split train, dev or test states each decision in one
of two phrasing families, drawn by its seed (a sealed kit in the
held-out family)"; (b, c) "Every text is read back by a second model,
which gets the entry's question and alternatives, never the template,
and must pick the alternative, read its values and judge the text exact,
nothing added or left out; each call holds planted items it must catch
(ADR-049, decision 2). A text the verifier reads as another rule is
refused."

### S78 (does not block) The count paragraph: SME-85 to SME-90

Where: :41-45.

What: (a) "come into the list once their branches are public": both
branches are on `origin` already, track/rounds at `1d85b91` and
track/phmpt at `b623b6d`; track/rounds' ADR-046:10-13 already names
SME-85 (decision 1, the rule that sorts a column into a layer, per
recommendation). No branch, local or on `origin`, holds SME-86 to
SME-90, and base.md:224 names only "SME-91 and SME-92 are gen-docs',
gen-rest's start at SME-93", so the holding of 86 to 90 for phmpt stands
on no committed file. (b) "SME-54 to SME-92 come from branches not yet
on `main` (track/score, track/real, track/catalog4, track/gen3)": the
range takes in 85 to 90, which are none of those. (c) :45 is a short
line.

Fix: (a) "come into the list once each track sends its points to the
base session (SME-85 is named in ADR-046 on track/rounds)", and a line in
base.md that holds 86 to 90 for phmpt; (b) "SME-54 to SME-84, SME-91 and
SME-92 come from"; (c) wrap :44-49 again.

### S79 (does not block) Dates in two zones

Where: base.md:157; :16; :1055, :1092.

What: `8ee14f0` was committed at 2026-12-09 22:48:34 -0500, that is
2026-12-10 03:48:34 UTC. base.md:360 dates another merge in UTC
("`fd9886f` (2026-12-09 UTC)", 2026-12-08 19:12 -0500), and
docs/state/methods.md:28 on `main` says "Merged to main as `8ee14f0`
(2026-12-10)"; the change makes base.md and methods.md disagree. Likewise
SME-91 and SME-92 give their recommendation as 2026-12-09, and ADR-049:5
records the answers to Q1 to Q8 on 2026-12-10, for the commit `7c9899e`
of 2026-12-09 22:44 -0500. Each date is true in one zone.

Fix: name the zone where a date falls between them, as base.md:360 does:
"Merged on 2026-12-09 (-0500; 2026-12-10 UTC)".

Verdict: SIGNED (pass 20) of blobs ea08837, a1d8152 on 2ef068f; S77-S79 minor

# Pass 21

Reviewer: as in passes 7 to 20; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-09.

Under review: the uncommitted change of docs/state/sme-review.md on
`44a2b0c` (HEAD, = `origin/main`), `git diff -- docs/state/sme-review.md`:
four hunks, blob `f007e83` to `18e36fb`. It adds SME-85 in a new section
"## Track rounds" (:2092-2140), checked at `1d85b91` of track/rounds, and
changes the count paragraph and the "Added since" line. A bare ":N" is a
line of the list in the working tree (2,211 lines). docs/state/base.md
changed in the working tree while this pass ran (SME-93 to SME-99 held
for gen-rest); it is not under review. Pass 20 is at HEAD as I wrote it
(`c1432c8`), and S77 to S79 are applied (:1036, 1057-1061, 1095).

## What I checked, and how

The diff read in full; each statement of SME-85 held to its sources at
`1d85b91`: docs/decisions/ADR-046.md (status :3-15, decision 1 :49-76,
decisions 3 to 6 :88-127, "Consequences" :227-236, "For the owner"
:238-245, "Sources" :247-255), src/specfirst/score/layers.py (`mark`
:84-108, `score` :148-172), tests/unit/test_layers.py (the fixtures
:36-85, the two tests :145-162); PLAN.md section 9.3 on `main` (:842-848).

    $ git merge-base --is-ancestor 8f5bf40 1d85b91; echo $?
    0
    $ git merge-base --is-ancestor 06a2ff6 1d85b91; echo $?
    0
    $ git log --format=%h 1d85b91 -- src/specfirst/score/layers.py \
        tests/unit/test_layers.py
    8f5bf40
    $ git log --format=%h -S SME-85 1d85b91 -- docs/decisions/ADR-046.md
    06a2ff6
    $ git diff 8f5bf40 1d85b91 -- docs/decisions/ADR-046.md | grep ^@@
    @@ -1,15 +1,18 @@
    @@ -116,7 +119,7 @@ What there is to build on:
    @@ -136,6 +139,91 @@ What there is to build on:

(the status lines, decision 6's `kit_sets` and the new decisions 8 and
9: decisions 1 to 4 are as drafted with the code.) Who calls the rule:

    $ git grep -n -E "import.*\blayers\b|layers\.(mark|score|values)" \
        1d85b91 -- src scripts tests | cut -d: -f2 | sort | uniq -c
          8 tests/unit/test_layers.py
    $ git show 1d85b91:src/specfirst/score/layers.py | grep -n "mark("
    84:def mark(gold: Build, binds: dict[Key, list[str]]) -> dict[str, str]:
    151:    marked = mark(gold, binds)

So `mark` is called by `score` in its own module and by the tests;
nothing in src/ or scripts/ imports `specfirst.score.layers` (gates.py,
the command line and `specfirst.score.kit` included).

The counts (counts2.py with "rounds" added to its track names) and the
bytes:

    $ python -I counts3.py docs/state/sme-review.md (working tree)
    paragraph lines 37 to 49
    total claimed 87 = sum of counts 87 = headings 87
    real count 33 ranges give 33 headings under it 33 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 6 ranges give 6 headings under it 6 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    rounds count 1 ranges give 1 headings under it 1 same set True
    numbers 1..92 each once: False
    $ python -I: the headings "#### SME-n"
    headings 87 dupes [] missing in 1..92: [86, 87, 88, 89, 90]
    SME-85 :2101, under "## Track rounds"
    $ for b in score real catalog4 rounds gen3 phmpt; do ...
    track/score: not on main
    track/real: not on main
    track/catalog4: not on main
    track/rounds: not on main
    track/gen3: not on main
    track/phmpt: not on main
    $ bytes (python -I), working tree
    docs/state/sme-review.md: bytes=123434 lines=2211 high=0 cr=0 tab=0
      last=0a; over 79 columns: :1795, 1912 (the two old headings)

## What holds

- The section's head (:2096-2099): track/rounds is on `origin` and not on
  `main`; decisions 5 and 6 "are written only once" score-parts is on
  `main` (ADR-046:13-15); `8f5bf40` adds layers.py and test_layers.py,
  unchanged since, and `06a2ff6` is the first commit whose ADR-046 holds
  "SME-85" (:11-13).
- Question (:2103-2109): PLAN.md section 9.3's bullet (:846-848), in
  columns for variables; the two cases and the issue's example are
  ADR-046:72-76 almost word for word ("decided by" for "set by").
- Where (:2110-2111): decision 1, and "For the owner" names its rule as
  per recommendation (:240-242); `mark`; the test file.
- Option A (:2112-2118) is decision 1 (:53-64) and `mark` (:93-108):
  printed is the closure of what the analyses behind printed cells read;
  used is what any analysis reads or what a decision reaches through the
  column, a working column of it (`through`) or a column it derives from,
  closed over `derives_from`; conformance is the rest. In the tests
  WEIGHTBL (set by a decision) is used and STUDYID and SITEID (copied from
  SDTM, read by nothing; SITEID's edge goes to `sdtm:DM.SITEID`) are
  conformance (test_layers.py:38-46, 60-71).
- Option B is fair: what an analysis reads, and nothing a decision only
  reaches; the conformance share is reported apart, never in a headline,
  and no decision is named for it (decision 3, :88-90), so "credited to no
  one" is PLAN 9.3's own words for that layer. Option C is a fair
  opposite: it moves the first of decision 1's three kinds of
  conformance column ("a variable copied from SDTM, a constant, an
  identifier", :63) to used; see S82 for its edge.
- Recommended (:2123-2128): the date is that of `06a2ff6` (2026-12-09
  01:45 -0500, the same day in UTC); the sources are ADR-046's
  (:249-252). The reason holds but for one reading, S80.
- Current state (:2129-2134): the two tests exist under those names and
  pin the two cases: the first with WEIGHTBL, RACEFL, BMIBL and HEIGHTBL
  used, and conformance when no decision sets them (the plant,
  :152-155); the second with the exact sets of each layer, STUDYID and
  SITEID among the conformance columns. "Nothing calls it yet" and "no
  output prints a layer share" hold: no command, gate or score imports
  the module (above). The path to `score kit`: S81.
- Numbers (:2135-2140): decision 4 (:95-97) says attribution is unchanged
  and only printed columns lie on a path, so under A, B and C the printed
  layer, the ARD rows, the cells and their owners are the same; B and C
  move columns only between used and conformance.
- The count paragraph (:37-49): 87 = 33 + 5 + 6 + 36 + 6 + 1, each
  heading under the track it is counted in, each number once; SME-86 to
  SME-90 are the only numbers missing below 93 and are held for phmpt,
  which base.md:224-227 now records (P1 to P5; pass 20's S78 a). Every
  branch the paragraph names as not on `main` is not.
- "Added since" (:16): SME-85 joins SME-79 to SME-84, SME-91 and SME-92
  on 2026-12-09, -0500.

## New

### S80 (does not block) SME-85: what ADaMIG asks, in the reason

Where: :2125-2126.

What: "ADaMIG v1.3 (section 2) asks for it for traceability, not for
analysis". ADR-046 says the house carries such a column "as ADaMIG v1.3
asks of the dataset" (:63-64) and cites section 2 for "traceability;
analysis ready data" (:250-251). "not for analysis" is the list's
reading; ADaMIG is not in this checkout and was not read here.

Fix: "a plain SDTM copy carries no choice; the house carries it as
ADaMIG v1.3 asks of an ADaM dataset (section 2, traceability; ADR-046,
decision 1)".

### S81 (does not block) SME-85: how the shares reach `score kit`

Where: :2132-2134.

What: (a) "the shares reach `specfirst score kit` and the round lines
through ADR-046 decisions 5 and 6, after score-parts is on `main`":
decisions 5 and 6 are the round line and its schema (:99-127), and they
are what waits for score-parts (:13-15); that `score kit` prints the
shares is in "Consequences" (:229-231), with no tie to score-parts. (b)
"Nothing calls it yet": `layers.score` calls `mark` (layers.py:151);
nothing outside the module and its tests calls either.

Fix: "Nothing outside the module and its tests calls it yet: `specfirst
score kit` is to print the shares (ADR-046, "Consequences"), and the
round lines carry them through decisions 5 and 6, after score-parts is on
`main`."

### S82 (does not block) SME-85: option C and an identifier copied from SDTM

Where: :2120-2122.

What: "every column carried from SDTM is used ...; conformance keeps only
constants and identifiers". An identifier copied from SDTM (STUDYID,
SITEID, the tests' conformance columns, test_layers.py:38-39, 62) is
both; C does not say which it is.

Fix: "C: as A, but every column carried from SDTM other than an
identifier or a constant is used (traceability as use)".

Verdict: SIGNED (pass 21) of blob 18e36fb on 44a2b0c; S80-S82 do not block

# Pass 22

Reviewer: as in passes 7 to 21; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-11.

Under review: the uncommitted change of docs/state/sme-review.md on
`14c3a6d` (HEAD, = `origin/main`), `git diff -- docs/state/sme-review.md`:
three hunks, blob `4d7e66f` to `3938012`. It adds SME-86 to SME-90 under
"## Track real" in a new section "### The kit mrna-1273-p201-d57
(phmpt-1, ADR-047; at `1fa0db4`)" (:820-959), and changes the "Added
since" line (:16-17) and the count paragraph (:38-50). A bare ":N" is a
line of the list in the working tree (2,355 lines); "the report" is
docs/reports/phmpt-1.md at `1fa0db4` (743 lines). The sponsor's programs
were not opened: their citations are held by file name and line range to
the report, the backlog records and gold/exceptions.yaml only. Pass 21
is at HEAD as I wrote it (`604425f` adds its 175 lines and removes
none), and S80 to S82 are applied (SME-85, :2242-2284).

## What I checked, and how

The diff read in full. The branch and the run the counts come from:

    $ git rev-parse --short origin/track/phmpt
    1fa0db4
    $ git merge-base --is-ancestor 1fa0db4 origin/main; echo $?
    1
    $ git merge-base --is-ancestor 4bff4f2 1fa0db4; echo $?
    0
    $ git diff --name-only 4bff4f2 1fa0db4 -- kits tests/phmpt | wc -l
    0

After `4bff4f2` the track's own commits change CHANGELOG.md, ADR-047.md,
the report, docs/state/phmpt.md and tests/unit/test_reproduce_mask.py;
`308f777`, `a365922` and `d80fdf8` merge `main` (issue #32's code, then
docs only). The five points against the report (:260-379):

    $ git show 1fa0db4:docs/reports/phmpt-1.md > ph1.md
    $ sed -n 260,379p ph1.md > rep.md
    $ sed -n 840,959p docs/state/sme-review.md \
        | sed 's/^#### /### /' > lst.md
    $ diff rep.md lst.md | cut -c1-70
    1c1
    < ### SME-86 `bds.timepoint.handling`: one baseline by parameter, anal
    ---
    > ### SME-86 `bds.timepoint.handling`: one baseline by parameter

Every number of the five "Numbers" fields against the report's section
"Numbers for SME-86 to SME-90" (:380-510), by a script (nums22.py) that
looks for each in that section:

    $ python -I nums22.py docs/state/sme-review.md ph1.md | wc -l
    35
    $ python -I nums22.py docs/state/sme-review.md ph1.md \
        | grep -c "NOT FOUND"
    0

How the counts are taken (`sme_numbers`, the test that prints them):

    $ git show 1fa0db4:tests/phmpt/test_reproduce_phmpt.py \
        | grep -n "both = \|for r in ours.values()" | cut -c1-72
    343:    both = sorted(set(ours) & set(theirs))
    380:                     for r in ours.values() if r["AVISIT"] is not No

The backlog records, the catalog's alternatives and the entries:

    $ p='id: ph\.(bds-baseline-across|bds-unsch|bds-sched|trt-end|trta)'
    $ git show 1fa0db4:standard/BACKLOG.yaml \
        | grep -oE "$p[^,]*, layer: [a-z]+, target: [^,]+" \
        | cut -d' ' -f2,4,6-
    ph.trt-end-rfxendtc, catalog, trt.end.source
    ph.trta-by-dose, catalog, "TRTA of an occurrence or a BDS record"
    ph.bds-baseline-across-timepoints, catalog, bds.timepoint.handling
    ph.bds-unscheduled-windows, catalog, bds.window.table
    ph.bds-scheduled-then-earliest, catalog, bds.window.tiebreak
    $ for e in bds.timepoint.handling bds.window.table \
        bds.unscheduled.use bds.window.tiebreak trt.end.source; do \
        echo $e: $(git show 1fa0db4:standard/catalog@3/entries/$e.yaml \
        | sed -n 's/^  - id: //p'); done | fold -s -w 74
    bds.timepoint.handling: one_per_visit per_timepoint
    bds.window.table: protocol_windows midpoint_windows nominal_visit
    bds.unscheduled.use: compete excluded unscheduled_visit
    bds.window.tiebreak: closest_then_earlier closest_then_later last_record
    trt.end.source: last_ex_end_date last_ex_start_date
    ds_date_when_ex_missing last_ex_record_end
    last_ex_record_end_else_disposition
    $ git show 1fa0db4:kits/mrna-1273-p201-d57/gold/exceptions.yaml \
        > exc.yaml
    $ python -I excidx2.py exc.yaml
    ADAE[1] :75 TRTA ph.trta-by-dose
    ADVS[4] :301 TRTA ph.trta-by-dose
    ADVS[5] :307 TRTA ph.trta-by-dose
    ADVS[7] :329 ABLFL,AVISIT,AVISITN,ANL01FL ph.bds-baseline-across-timepoints
    ADVS[9] :351 AVISIT,AVISITN ph.bds-unscheduled-windows
    ADVS[10] :360 ANL01FL ph.bds-unscheduled-windows
    ADVS[14] :391 BASE,CHG ph.bds-baseline-across-timepoints
    ADVS[15] :403 BASE ph.bds-baseline-across-timepoints
    ADVS[16] :410 CHG ph.bds-baseline-across-timepoints
    ADVS[22] :453 AWRANGE,AWTARGET,AWTDIFF ph.bds-unscheduled-windows
    ADAE 13 ADSL 13 ADVS 25

(excidx2.py counts the entries of each dataset from 0 and prints the
ones the list cites, with their variables and backlog record.) Also read
at `1fa0db4`: ADR-047 (decision 6 :128-144, decision 8 :157-203, "For
the owner" :222-246), the five catalog entries in full where the options
quote them, open-default@3/defaults.yaml (:17, 56, 61-63, 66), the five
records of gold/decisions/p201.jsonl, kit.yaml (:49-73, 142-164) and
PLAN.md section 6.1 (:500-507). Who names P1 to P5:

    $ git show 1fa0db4:docs/decisions/ADR-047.md | grep -cwE "P[1-5]"
    0
    $ git show 1fa0db4:docs/reports/phmpt-1.md | grep -nwE "P1 to P5"
    246:Points P1 to P5 of phmpt-1, numbered SME-86 to SME-90 by the base

The count paragraph, the headings and the bytes (scripts of passes 20
and 21):

    $ python -I counts3.py docs/state/sme-review.md
    paragraph lines 38 to 50
    total claimed 92 = sum of counts 92 = headings 92
    real count 38 ranges give 38 headings under it 38 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 6 ranges give 6 headings under it 6 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    rounds count 1 ranges give 1 headings under it 1 same set True
    numbers 1..92 each once: True
    $ for b in score real catalog4 rounds phmpt gen3; do \
        git merge-base --is-ancestor origin/track/$b origin/main \
        && echo $b on main || echo $b not on main; done
    score not on main
    real not on main
    catalog4 not on main
    rounds not on main
    phmpt not on main
    gen3 not on main

bytes.py: ASCII only, LF only, no tab; the two lines over 79 columns are
the two of HEAD (:1795 and 1912 there, :1936 and 2053 now), none new.

## What holds

- 1fa0db4 is origin/track/phmpt's tip and is not on `main`; 4bff4f2 is
  its ancestor, and the kit's folder and tests/phmpt are the same at both,
  so the counts of `4bff4f2` are those of the kit at `1fa0db4`. What
  `main`'s code (merged in `308f777`) does to them is the pending gate on
  the merge, which the section says is still to come.
- The five points are the report's :260-379 word for word, but for the
  heading level and SME-86's heading, which drops ", analysis by time
  point"; option C keeps it ("and the analysis records by time point").
- Every count of the five is printed in the report's section "Numbers"
  (the lines `SME-<n>:` and the gate's `exception` and `differ` lines,
  :399-509), and the sums hold: 607 + 4193 = 4800, 4755 + 45 = 4800,
  8281 + 7 = 8288, 4800 + 45 + 4193 = 9038. "The same 4193" and "4193 of
  which the program does not flag" hold together: ADVS entry 7 explains
  4193 of 4193 cells of our ABLFL Y where the program's is not, each a
  screening record of no time point (report :412, 421).
- ADR-047, decision 8 (:185-203) names each of SME-86 to SME-90 with the
  alternative the gold takes and its backlog record, as the points do;
  "For the owner" (:245-246) names the five as "SME-86 to SME-90 in
  docs/state/sme-review.md". Decision 6 is "names only" (:130).
- The five backlog records exist at `1fa0db4` (standard/BACKLOG.yaml
  :416, 431, 449, 452, 455), layer catalog, ADR-047; four add an
  alternative to the decision the point names, `ph.trta-by-dose` adds an
  entry, as SME-90 says no decision holds TRTA. Their reasons cite the
  members and lines the points' "Source" lines give (SME-86's L343-L349,
  for CHG, is cited by ADVS entries 14 and 16).
- Every alternative the points name is in catalog@3, and trt.end.source
  has exactly those five, so "B to E, the catalog's other alternatives"
  holds. The house's defaults are as the points say: `one_per_visit`
  ("refused, not reduced"), `nominal_visit`, `last_record`, `compete`,
  `last_ex_end_date`. `one_per_visit` refuses records of two time points
  of one parameter in one visit; `nominal_visit` gives an unscheduled
  record no analysis visit; the two window alternatives take every
  post-baseline record by windows of the study day.
- gold/decisions/p201.jsonl holds 30 records; `bds.window.tiebreak` and
  `trt.end.source` are `default`, `house_default`, scoring `excluded`
  ("not scored"); `bds.timepoint.handling`, `bds.window.table` and
  `bds.unscheduled.use` are `stated` and scored, as pvkit's SME-76 to
  SME-78 records are on `main` (kits/pharmaverse-generic/gold/decisions/
  generic.jsonl): the same practice, not a question for this list.
- The entries the points cite, counted from 0, are the ones the gate
  prints (ADVS[7], [9], [10], [14], [15], [16], report :420-451) and carry the
  backlog record the point names. No entry of gold/exceptions.yaml cites
  `ph.bds-scheduled-then-earliest` (p201.jsonl names it once, in the
  record of `bds.window.tiebreak`), as SME-88 says.
- The three program members cited are documents of kind `sponsor` in
  kit.yaml (:56-73). PLAN.md 6.1, tier D (:507): "never a reading input".
- The intro's "Not yet on `main`: the gate phmpt-1 on the merge, the
  review and the verdict are still to come" is true: the report's
  verdict is "Not yet given" (:12), the gate on a clean clone of the
  merge is pending (:22-25), and "The review has not run yet" (:29,
  742-743). The counts come from the clean clone of `4bff4f2` (:382-383),
  each with its command.
- The count paragraph: 92 = 38 + 5 + 6 + 36 + 6 + 1; real 38 = 26 + 1 +
  3 + 3 + 5; each heading is under the track it is counted in and each
  number from 1 to 92 is used once. SME-93 to SME-99 for gen-rest and
  real4 from SME-100 are base.md:227-229 at HEAD. Every branch named as
  not on `main` is not.
- Counting phmpt under real is consistent with pvkit: both are tier D
  reproduction kits (PLAN.md 6.1 names pharmaverse-generic and the
  phmpt.org trials in one row), compared by `specfirst.reproduce` "as in
  ADR-042", with backlog records `ph.<slug>` "held like ADR-042's
  `pv.<slug>`" (ADR-047, decision 8); the paragraph names track/phmpt as
  it names track/pvkit. pvkit's package is real-6, phmpt's is phmpt-1, so
  the grouping is by kind of work, not by package name; the list already
  groups that way in places (gen-3b of track/gen3 under gen, read-1b and
  read-1c of track/score under read), though read-1e of track/rounds
  has a section of its own.
- No subject is named. The 142 added lines hold counts, dataset and
  variable names, visit names (Screening, Screening Unscheduled 1, Visit
  1 Day 1) and time points (PRE-DOSE, POST-DOSE), the members' document
  numbers and lines, commits and the list's own dates. USUBJID is only a
  key's name; no identifier, date or value of a participant ("the 2
  events that start before the dose on day 1" is a count). Visit names
  and controlled terms are what ADR-047, decision 8 lets
  gold/exceptions.yaml hold (:174-176).
- "Added since" (:16-17): SME-86 to SME-90 on 2026-12-11, -0500; the
  points came into ADR-047 and the report in `a2e0e82`, 2026-12-11
  00:46:11 -0500.

## New

### S83 (does not block) The intro: not every count is on the shared rows

Where: :835-836.

What: "The counts are on the rows both sides hold (ADVS by USUBJID,
PARAMCD and VSSEQ, 38439 records)". SME-88's 38280 groups are not: they
"take every record of ours with an analysis visit and a value, those only
ours has included, not only the rows both sides hold" (report :469-470),
and `sme_numbers` builds them from `ours.values()`, not from `both`
(test_reproduce_phmpt.py:343, 380). And SME-89's 600 are subjects of
ADSL, SME-90's 2 are rows of ADAE: the parenthesis names ADVS only. It does
not block: 38280 is the number the report prints, and SME-88's finding
(no group holds two records) holds over all of ours, so over the shared
rows too. The report says the same at :256-257; track phmpt may want it
too.

Fix: "The counts are on the rows both sides hold (ADSL 600, ADAE 301,
ADVS by USUBJID, PARAMCD and VSSEQ, 38439), except SME-88's groups, which
take every record of ours with an analysis visit and a value; they name
no subject."

### S84 (does not block) The intro: whose names P1 to P5 are

Where: :829.

What: "(points P1 to P5 of ADR-047, decision 8)". ADR-047 has no P1 to
P5 (grep above); decision 8 lists the five by their SME numbers. The
names are the report's (:246, "Points P1 to P5 of phmpt-1") and
base.md's (:225).

Fix: "(points P1 to P5 of phmpt-1; ADR-047, decision 8)".

### S85 (does not block) base.md still holds SME-86 to SME-90

Where: docs/state/base.md:225-227 at HEAD, outside the diff.

What: "SME-86 to SME-90 are held for phmpt's points P1 to P5 (...)". With
this change they are in the list.

Fix: with the same commit, base.md to say they are in the list, checked
at `1fa0db4` of track/phmpt.

Verdict: SIGNED (pass 22) of blob 3938012 on 14c3a6d; S83-S85 do not block

# Pass 23

Reviewer: as in passes 7 to 22; same limits (this checkout only, other
branches through git, no web). Date: 2026-12-11.

Under review: the uncommitted change of docs/state/sme-review.md on
`a9f80b1` (HEAD, = `origin/main`, the merge of track/catalog4),
`git diff -- docs/state/sme-review.md`: six hunks, blob `718b99a` to
`ddbdda9`. It moves SME-60 to SME-74 to `main` in the count paragraph
(:45-51), rewrites the intro of "### catalog@4" (:1825-1837), SME-61's
option (c) (:1866-1871), and the current state of SME-64 (:1923-1924),
SME-73 (:2056-2057) and SME-74 (:2078-2080). A bare ":N" is a line of the
list in the working tree (2,363 lines). Pass 22 is at HEAD as I wrote it
(its text at HEAD equals my draft, byte for byte), and S83 to S85 are
applied (:836-838, 829; base.md:267).

## What I checked, and how

The diff read in full; then the sources at `a9f80b1` against the list:

    $ git log -1 --format='%h %p' a9f80b1
    a9f80b1 8facc96 ffd53e0
    $ git merge-base --is-ancestor e26bf70 ffd53e0; echo $?
    0
    $ git log --format=%h e26bf70..a9f80b1 -- docs/decisions/ADR-029.md \
        'standard/catalog@4' 'standard/houses/open-default@4'
    abc6ec3
    b2bff06

`ffd53e0` is the tip of origin/track/catalog4. After `e26bf70` two
commits of the track, both of 2026-12-08, change what the points cite:
`b2bff06` (catalog.yaml's comment on the design features, the entry,
template and reading note of `pop.adsl.subjects`, probes.yaml, the note
of `tfl.columns.arms`, defaults.yaml, house.yaml, ADR-029) and `abc6ec3`
(ADR-029's status, two reading notes). The diff the base session named
(`git diff e26bf70 a9f80b1 -- docs/decisions/ADR-029.md
'standard/catalog@4' 'standard/houses/open-default@4'
docs/reports/catalog-4a.md`) read in full but for the report, which I
read where the points cite it (:109-266 there). The rest the points cite
did not change:

    $ git diff --stat e26bf70 a9f80b1 -- docs/decisions/ADR-003.md \
        docs/decisions/ADR-030.md 'standard/catalog@4/sources.yaml' \
        'standard/catalog@4/migration.yaml' \
        'standard/catalog@4/entries/tfl.ae.socpt.threshold.yaml' \
        'standard/catalog@4/entries/tfl.columns.arms.yaml'
    $

Who names the points, and the versions:

    $ git grep -c "SME-6[0-9]\|SME-7[0-4]" a9f80b1 -- standard \
        | cut -d: -f2-
    standard/catalog@4/catalog.yaml:2
    standard/catalog@4/knowledge/tfl.columns.arms.md:1
    standard/houses/open-default@4/defaults.yaml:6
    standard/houses/open-default@4/house.yaml:1
    standard/schemas/examples/decision-record.v2.examples.json:1
    standard/schemas/examples/house-defaults.v1.examples.json:1
    $ git show a9f80b1:standard/versions.yaml | sed -n '32,33p;55,56p'
      catalog@4:
        status: draft
      open-default@4:
        status: draft

(at `e26bf70` no file of standard/ named any of them.) The numbers, from
the report's section "Which subjects ADSL holds":

    $ git show a9f80b1:docs/reports/catalog-4a.md | sed -n 177,189p \
        | grep -E "^(DM 306|all_dm|exclude|dispos|randomized_or|AE rec)" \
        | cut -c1-74
    DM 306; screen failure by arm code 52, by DS 52; randomized 254 (by DS rec
    all_dm: 306 subjects
    exclude_screen_failures: 254 subjects
    disposition_or_dosed: 306 subjects
    randomized_or_dosed: 254 subjects
    AE records 1191, of screen failures 0; VS records 29643, of screen failure

The count paragraph and the bytes (the scripts of passes 21 and 22):

    $ python -I counts3.py docs/state/sme-review.md
    paragraph lines 38 to 51
    total claimed 92 = sum of counts 92 = headings 92
    real count 38 ranges give 38 headings under it 38 same set True
    read count 5 ranges give 5 headings under it 5 same set True
    gen count 6 ranges give 6 headings under it 6 same set True
    std count 36 ranges give 36 headings under it 36 same set True
    methods count 6 ranges give 6 headings under it 6 same set True
    rounds count 1 ranges give 1 headings under it 1 same set True
    numbers 1..92 each once: True
    $ for b in score real rounds phmpt gen3 catalog4; do \
        git merge-base --is-ancestor origin/track/$b a9f80b1 \
        && echo $b in || echo $b not in; done
    score not in
    real not in
    rounds not in
    phmpt not in
    gen3 not in
    catalog4 in

bytes.py: ASCII only, LF only, no tab; the two lines over 79 columns are
the two headings of HEAD (SME-66 and SME-74, now :1942 and 2060), none
new.

## What holds

- The count paragraph (:45-51): track/catalog4 is in `a9f80b1` (its
  second parent), the other five branches named are not; SME-60 to
  SME-74 are all of the section "### catalog@4" and no other point comes
  from that branch. 92 points, each number once, as before.
- The intro (:1825-1837): `a9f80b1` is of 2026-12-11 06:24 -0500;
  catalog@4 and open-default@4 are `draft` in standard/versions.yaml;
  the report holds the pilot's numbers and the script that counts them in
  its section "Which subjects ADSL holds" (catalog-4a.md:109, the output
  :170-191, the script :207-266). Each number of the intro and of SME-60,
  SME-61, SME-62, SME-63 and SME-65 is printed there: 306, 52 by arm code
  and 52 by DS, 306 with a disposition event, 254 dosed (a subject with
  any EX record, :234), no ARMNRS, no RANDOMIZED record, 306 / 254 / 306 /
  254 under the four rules, 1191 AE and 29643 VS records, none of a
  screen failure. No kit names catalog@4 (`git grep` of kits/: none).
- SME-61, option (c) (:1866-1871): the entry's definition since
  `b2bff06` (pop.adsl.subjects.yaml:21-26) in shorter words; the
  template filters on DSCAT = 'DISPOSITION EVENT' and DSDECOD = 'SCREEN
  FAILURE', and the report's count of 52 by DS takes that category
  (:230-231), so the number still holds.
- SME-64 (:1923-1924): defaults.yaml:31, `point: SME-64`, on
  `pop.adsl.subjects`.
- SME-73 (:2056-2057): defaults.yaml:13-15, "Which defaults are
  provisional and which role decides each are per recommendation,
  pending SME review (SME-73, SME-74)". The roles of catalog.yaml are the
  five SME-73 lists.
- SME-74 (:2078-2080): `point: SME-74` on the two cases of
  `pop.safety.rule` (defaults.yaml:42, 50) and on `tfl.ae.summary.rows`
  (:143): three records; and on the rule `adae.population-flags`
  (house.yaml:112). The reasons, roles and the fatal row are as SME-74's
  options say.
- Nothing else the points cite changed after `e26bf70` in a way the list
  no longer matches, but for S86 to S89 below: the comment of catalog.yaml
  on the design features (SME-70, SME-71) is the one the list has cited
  since `b2bff06`; the reading note of `tfl.columns.arms` says what SME-72
  says (no public source for an arm with N = 0); the probe change of
  `tfl.ae.socpt.threshold` (pairs instead of `all`) is cited by no point;
  ADR-029 decision 2 now has the schema hold `point`, which no point
  cites; the backlog records the points name (`i36.randfl-case`,
  `i36.later-datasets`, `i42.planned-arms`) are as they were, the last
  one with "per recommendation, pending SME review" added.

## New

### S86 (does not block) The intro: at which commit the points were checked

Where: :1826.

What: "checked on track/catalog4 at `e26bf70`". The points now match
`a9f80b1`: SME-61, SME-64, SME-73 and SME-74 follow `b2bff06`, as SME-70
and SME-71 have since pass 12; `e26bf70` is older than both commits that
changed what they cite.

Fix: "checked on track/catalog4 at `e26bf70`, and again on `main` at
`a9f80b1` (the changes of `b2bff06` and `abc6ec3`)".

### S87 (does not block) SME-70 to SME-72: the files that name them

Where: :2015, 2030, 2044.

What: SME-64, SME-73 and SME-74 now say which file names them; SME-70
and SME-71 are named by catalog.yaml:99-101 ("their definitions are per
recommendation, pending SME review (SME-70, SME-71)") and SME-72 by the
reading note of `tfl.columns.arms` (knowledge/tfl.columns.arms.md:31-32),
and the list does not say so.

Fix: SME-70 and SME-71: "catalog@4 (draft): catalog.yaml names this
point; no entry names the feature yet." SME-72: "catalog@4 (draft); the
entry's reading note names this point."

### S88 (does not block) SME-61: the question and option (c)

Where: :1862.

What: the question still asks about "a subject with a DS record SCREEN
FAILURE who was randomized later", while (c) now takes only a disposition
event; a SCREEN FAILURE record of another category is no screen failure
(catalog-4a.md:159-160).

Fix: "a subject with a disposition event SCREEN FAILURE who was
randomized later".

### S89 (does not block) SME-65: where ADR-029 holds the rule

Where: :1931.

What: "ADR-029 (its fourth addition, with the report of catalog-4a)".
Since `abc6ec3` ADR-029's status says the restriction was approved as a
text of decision 5 on 2026-12-08 (:8-14 there), and decision 5 holds it
(:175-178); "the fourth addition" is the report's name for it
(catalog-4a.md:127-128).

Fix: "ADR-029, decision 5 (the fourth addition of catalog-4a, approved
as text on 2026-12-08)".

### S90 (does not block) SME-74: the sources of `pop.safety.rule`

Where: :2075-2077.

What: "Sources, as defaults.yaml names them for `pop.safety.rule`: FDA
... and ICH E9, section 6.3". defaults.yaml names a third (:44): CDISC
Pilot 7's ADSL spec, SAFFL "randomized and dosed". It was so at
`e26bf70` too.

Fix: "...section 2.1.1 (one reading of an ambiguous sentence), ICH E9,
section 6.3, and CDISC Pilot 7's ADSL (SAFFL: randomized and dosed);
none for the other two."

Verdict: SIGNED (pass 23) of blob ddbdda9 on a9f80b1; S86-S90 do not block
