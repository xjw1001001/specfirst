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
