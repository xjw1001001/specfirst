# exam-1: where each reading rule was learned, and which held-out kits are seen (report)

Part exam-1 of the track exam: issue #37. Choices:
docs/decisions/ADR-041.md (decisions 1 to 9; points A to D approved by the
base session for the owner on 2026-12-08). Code:
`src/specfirst/harness/provenance.py`, `src/specfirst/gen/splits.py`,
`src/specfirst/exam/gate1.py`, and changes of `harness/command.py`,
`harness/knowledge.py`, `gen/command.py`, `score/kit.py`,
`score/report.py`, `score/scorer.py`, `gates.py`. Data:
`standard/provenance/catalog@1.yaml` to `@3.yaml`, `kits/seen.yaml`. Tests:
`tests/unit/test_provenance.py`, `tests/unit/test_seen.py`, a new test in
`tests/unit/test_score_kit.py`. Gate: `specfirst gate exam-1`. No check
calls a model; nothing was spent.

## What was built

| Piece | Where | What it does |
| --- | --- | --- |
| items and anchors | `harness.provenance` (`items_of`, `anchor_of`) | a note is cut into items (its paragraph, each bullet); an item is named by its entry and the first 12 hex digits of the SHA-256 of its text, spaces folded |
| provenance files | `standard/provenance/catalog@<n>.yaml` | per version, outside every version folder and every task folder: per entry and anchor, the first 60 characters of the item and its evidence; `removed` for items the previous version had |
| evidence kinds | `provenance.classify` | a source of the catalog (public, or held out for p6 and p7, the pilot's own documents, and for ars, whose example holds the pilot's displays), the item's own catalog entry (for a new or removed item only when the entry's file changed), a study of tier B or C (held out: the pilot, kn189, kn564, and the four PHMPT studies of ADR-043, of which BNT162-01 is also reserved for its exam), a gate kit by number (its split from the split plan), any other kit by its `seed_sha256` (refused when the seen list gives it another split) |
| the rules | `provenance.check`, `specfirst run provenance [--stub LABEL]` | one record per item; no new item on held-out evidence alone (refused; in catalog@1 to @3, whose provenance was reconstructed, listed to prune); a carried item keeps its evidence; pruning one way |
| leak check | `knowledge.provenance_problems`, `specfirst run skills` | the provenance problems printed with the other problems of the notes |
| seen list | `kits/seen.yaml`, `gen.splits`, `specfirst gen seen [check\|add]` | dev and test kits read beyond their aggregate scores, per unit, by split and `seed_sha256`; the kit's number and ID beside the seed file; a seed file of fewer than 32 characters refused |
| seen counts | `score.kit.case`, `scorer.Case`/`Result`, `score.report` | a score's lines by unit end with `seen`: `1 of 1`, `0 of 1`, `train` or `-`; `splits.seen_count` for a summary over kits |
| gate | `exam.gate1`, `specfirst gate exam-1` | provenance of every version, the issue's example and one plant per rule, the seen list, the seen column |

## The provenance of catalog@1 to @3 (ADR-041, decision 5)

The history of the notes (std-1, catalog-2b, std-2c) gave each item the
entry it annotates. A search then looked for items learned from the pilot,
the study of tier C: an item that names the pilot (or its drug, disease or
scales), or that quotes a phrase of four words or more that stands in the
pilot's SAP or CSR (poppler text of the cached PDFs under /tmp; the cache
read only):

```
$ python pilot_phrases.py <checkout> "$SPECFIRST_CACHE"   (scratch script, not committed)
catalog@1 bds.eot.record 5a196ec26e2a | sap:last observation carried forward; csr:last observation carried forward | "Endpoint" or "last observation carried forward" rows ...
catalog@1 bds.window.tiebreak d79cffaea70e | sap:closest to the target day; csr:closest to the target day | Read the tie rule apart from the main rule. ...
catalog@1 tfl.ae.socpt.counts a5a2e758b2bb | sap:number and percentage of subjects; csr:number and percentage of subjects | SAP: adverse event section ...
catalog@1 tfl.denominator 4d23d60c62c0 | sap:percentages are based on; csr:percentages are based on | SAP: general conventions for tables ...
catalog@1 tfl.output.include 9bc98afba332 | sap:will be summarized by treatment group; csr:will be summarized by treatment group | `included`: ...
catalog@1 trt.end.source 642ac60a8a98 | csr:date of last dose | SAP: general definitions ("date of last dose") ...
catalog@1 trt.end.source e026716653f1 | csr:date of last dose | `last_ex_end_date`: "date of last dose", ...
catalog@1 trt.end.source b0f4083ee3ff | csr:date of last dose | With one record per dose, start and end date agree; ...
catalog@1 trt.start.source 733c86c1bd38 | sap:date of first dose; csr:date of first dose | SAP: general definitions ("date of first dose", ...
catalog@2 bds.window.tiebreak 16abf3a636d8 | sap:closest to the target day; csr:closest to the target day | Read the tie rule apart from the main rule. ...
catalog@2 tfl.percent.format caa8321785e7 | names:pilot | One document may use whole numbers in one table and one decimal in another (the pilot: ...
catalog@2 tfl.population 4c30fcb93dc8 | names:pilot | For the demographics table, the pilot CSR (Table 14-2.01) and ICH E3 section 11.2 ...
catalog@3 pop.efficacy.rule a46c0db46b0c | names:adas-cog,cibic | `post_baseline_records_of_scales`: "subjects with at least one post-baseline measure of both ADAS-Cog and CIBIC+", ...
catalog@3 trt.end.source 04d7083c79e3 | csr:the date of discontinuation | `last_ex_record_end_else_disposition`: "the date of final dose is EX.EXENDTC ...
catalog@3 trt.end.source 8066f61ab796 | names:pilot | `last_ex_record_end_else_disposition` reads one record, the last by sequence, ...
distinct items: 608
```

Each hit was read. The first ten are common SAP language that public
sources state as well (ICH E3, ICH E9, the FDA guide, every SAP of the
kind): they keep `{entry}` alone. The last five name the pilot or quote
its own specification, and get the study.

That first search read the SAP and the CSR only. The review of exam-1
(finding F1, docs/reports/exam-1.review.md) found items learned from the
pilot's specifications and Define-XML, which `p7` holds. Two more passes
followed. The same phrase search over every text file of `p7` (YAML, XML,
text; the cache read only):

```
$ python p7_phrases.py <checkout> "$SPECFIRST_CACHE"   (scratch script, not committed)
texts searched: 363 of which p7 files: 361
catalog@1 bds.eot.record 5a196ec26e2a | codelists.yaml,csr,define-adam.xml,sap:last observation carried forward | "Endpoint" or "last observation carried forward" rows ...
catalog@1 tfl.output.include 15acbffb97bd | GUIDE.md:overview of adverse events | Match by content, not by title. ...
catalog@1 trt.end.source 642ac60a8a98 | adsl.yaml,adsl_v2.yaml,car-t-openclinica.xml,csr,define-adam:date of last dose | SAP: general definitions ("date of last dose") ...
catalog@1 trt.end.source b0f4083ee3ff | adsl.yaml,adsl_v2.yaml,car-t-openclinica.xml,csr,define-adam:date of last dose | With one record per dose, ...
catalog@1 trt.end.source e026716653f1 | adsl.yaml,adsl_v2.yaml,car-t-openclinica.xml,csr,define-adam:date of last dose | `last_ex_end_date`: "date of last dose", ...
catalog@1 trt.start.source 733c86c1bd38 | car-t-openclinica.xml,csr,sap:date of first dose | SAP: general definitions ("date of first dose", ...
catalog@3 bds.timepoint.handling f1bd5864418b | codelists.yaml,define-adam.xml,define-sdtm.xml:after lying down for 5 minutes | A position that comes with the time point ("after lying down for 5 minut ...
catalog@3 trt.end.source 04d7083c79e3 | adsl.yaml,adsl_v2.yaml,csr,define-adam.xml:the date of discontinuation | `last_ex_record_end_else_disposition`: "the date of final dose is EX.EXENDTC ...
catalog@3 trt.end.source 8066f61ab796 | adsl.yaml,adsl_v2.yaml,define-adam.xml:and the subject discontinued after visit 3 | `last_ex_record_end_else_disposition` reads one record, ...
```

One new hit: `bds.timepoint.handling` `f1bd5864418b` quotes the pilot's
own time point (its codelists and Define-XML); the others are the generic
phrases above, a guide's heading, or items already found. And a mechanical
pass: every item that names (as `alt_id`) an alternative of its own entry
whose only sources are `p6`, `p7` or `ars` (the ARS example holds the
pilot's displays and results: finding F3, option a, decided by the base
session for the owner on 2026-12-08), with the heading it stands under and
its evidence after the fix:

```
$ python pilot_names.py <checkout>   (scratch script, not committed)
catalog@2 demo.age.groups c751eb7caf65 Words to look for ['lt65_ge65'] [{entry: demo.age.groups}, {study: cdiscpilot01}] | ...
catalog@2 tfl.ae.socpt.sort 6352f0cb5ff7 Words to look for ['alphabetical'] [{study: cdiscpilot01}] | ...
catalog@2 tfl.ae.socpt.sort db4dd918cf06 Words to look for ['soc_alpha_pt_descending_in_column'] [{study: cdiscpilot01}] | ...
catalog@2 tfl.percent.format 906690bb7dd1 Words to look for ['one_decimal_zero_blank'] [{study: cdiscpilot01}] | ...
catalog@2 tfl.percent.format 376d019956f0 Words to look for ['one_decimal_always'] [{study: cdiscpilot01}] | ...
catalog@3 ae.teae.no_start 6e37299ba6ed Words to look for ['not_emergent'] [{study: cdiscpilot01}] | ...
catalog@3 ae.teae.no_start ef5bd6be8dca Traps ['not_emergent'] [{entry: ae.teae.no_start}, {study: cdiscpilot01}] | ...
catalog@3 demo.age.groups c751eb7caf65 Words to look for ['lt65_ge65'] [{entry: demo.age.groups}, {study: cdiscpilot01}] | ...
catalog@3 demo.bmi.rule 95a2101919fb Words to look for ['derived_rounded'] [{study: cdiscpilot01}] | ...
catalog@3 demo.bmi.rule f6a44e9d9099 Traps ['derived_rounded'] [{entry: demo.bmi.rule}, {study: cdiscpilot01}] | ...
catalog@3 demo.bmi.rule 56491644c326 Traps ['derived_rounded'] [{entry: demo.bmi.rule}, {study: cdiscpilot01}] | ...
catalog@3 pop.efficacy.rule a46c0db46b0c Words to look for ['post_baseline_records_of_scales'] [{study: cdiscpilot01}] | ...
catalog@3 tfl.ae.socpt.sort 6352f0cb5ff7 Words to look for ['alphabetical'] [{study: cdiscpilot01}] | ...
catalog@3 tfl.ae.socpt.sort db4dd918cf06 Words to look for ['soc_alpha_pt_descending_in_column'] [{study: cdiscpilot01}] | ...
catalog@3 tfl.percent.format 906690bb7dd1 Words to look for ['one_decimal_zero_blank'] [{study: cdiscpilot01}] | ...
catalog@3 tfl.percent.format 376d019956f0 Words to look for ['one_decimal_always'] [{study: cdiscpilot01}] | ...
catalog@3 trt.end.source 04d7083c79e3 Words to look for ['last_ex_record_end_else_disposition'] [{study: cdiscpilot01}] | ...
catalog@3 trt.end.source 8066f61ab796 Traps ['last_ex_record_end_else_disposition'] [{entry: trt.end.source}, {study: cdiscpilot01}] | ...
```

The rule (ADR-041, decision 5) follows the two items the first count
decided for `trt.end.source`: under "Words to look for" an item gives the
words of the pilot's documents and gets the study alone; under "Traps" it
gives the alternative as the entry defines it and gets the entry and the
study. Two of the items stand in catalog@1 too, where the alternatives
cite no sources of their own, so that version was read by its entry's
sources: catalog@1 credits `alphabetical` to the pilot's CSR (Table
14-5.01) alone, so `6352f0cb5ff7` has the study alone in all three
versions; nothing of the pilot names `lt65_ge65` there (its ADSL has three
age groups), so `c751eb7caf65` keeps its entry from catalog@1 (rule 3) and
gets the study beside it. Sixteen items now carry the study; nine have it
alone and are listed to prune (point D): `tfl.ae.socpt.sort`
`6352f0cb5ff7` (catalog@1); `tfl.ae.socpt.sort` `db4dd918cf06`,
`tfl.percent.format` `376d019956f0`, `906690bb7dd1` and `caa8321785e7`
(catalog@2); `ae.teae.no_start` `6e37299ba6ed`, `demo.bmi.rule`
`95a2101919fb`, `pop.efficacy.rule` `a46c0db46b0c` and `trt.end.source`
`04d7083c79e3` (catalog@3). The unit test
`test_an_item_that_names_an_alternative_learned_on_a_study_cites_the_study`
holds every version to the mechanical rule. Lesson 124. The searches cannot
see a phrase the notes reword, or a pattern learned by reading the pilot's
data rather than its words (Limits).

## Commands and output

```
$ specfirst run provenance
catalog@1: 479 items, 479 new, 0 removed; items with evidence that is public 478, train 0, held out 1
catalog@2: 494 items, 97 new, 82 removed; items with evidence that is public 489, train 0, held out 7
catalog@3: 522 items, 32 new, 4 removed; items with evidence that is public 513, train 0, held out 16
to prune (items of catalog@1 to catalog@3, whose provenance was reconstructed, with held-out evidence alone): 9
  catalog@1: tfl.ae.socpt.sort 6352f0cb5ff7 (line 14): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`alphabetical`: "system organ classes and preferred terms in"
  catalog@2: tfl.ae.socpt.sort db4dd918cf06 (line 18): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`soc_alpha_pt_descending_in_column`: "organ classes alphabet"
  catalog@2: tfl.percent.format 376d019956f0 (line 19): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`one_decimal_always`: zero cells written "0 (0.0)", or "a pe"
  catalog@2: tfl.percent.format 906690bb7dd1 (line 17): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`one_decimal_zero_blank`: "no percentage is shown for a coun"
  catalog@2: tfl.percent.format caa8321785e7 (line 29): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "One document may use whole numbers in one table and one deci"
  catalog@3: ae.teae.no_start 6e37299ba6ed (line 18): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`not_emergent`: a derivation that flags only when the start "
  catalog@3: demo.bmi.rule 95a2101919fb (line 19): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`derived_rounded`: the formula with a precision of the store"
  catalog@3: pop.efficacy.rule a46c0db46b0c (line 21): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`post_baseline_records_of_scales`: "subjects with at least o"
  catalog@3: trt.end.source 04d7083c79e3 (line 24): a new item whose only evidence is held out (a dev, test or sealed kit, or a study of tier B or C); plant the pattern in a train kit and cite it: "`last_ex_record_end_else_disposition`: "the date of final do"
provenance: ok
(exit 0)

$ specfirst run provenance --stub catalog@3 | head -3
# 0 items of catalog@3 without a record: give each its evidence (a public source, the catalog entry, or a train kit; see specfirst.harness.provenance)

$ specfirst gen seen check
seen list kits/seen.yaml: 0 rows, 0 kits
seen list: ok
(exit 0)
```

The seen list is empty at exam-1. The four dev kits of ADR-016 (kits 5, 6,
7 and 15 of the dev seed of 2026-11-19) are marked seen for the four units
of the slice by the base session after exam-1 is on main (point C,
approved; docs/state/gen.md gives the command); no session of this part
opened, hashed or wrote beside that seed file.

## The gate on clean clones

Four gates ran on clean clones of `3907340`, the last commit that changes
code: exam-1, this part's; read-2a, whose harness holds the provenance
check and `run provenance`; read-1a, whose scorer writes the seen column;
and gen-2a, whose kits `gen.splits` reads. The commits after it,
`2bd611d`, `691f647` and the one that adds this section, change docs
only, so the gates stand for them. Each ran the full unit suite,
`2208 passed, 77 deselected`. Two chains ran on 2026-12-08 and 12-09
(times UTC), each gate under its own hold of one slot of the heavy lock,
one after the other on its slot; a time below includes the wait for the
slot:

```
flock /run/lock/specfirst-heavy.<n>.lock taskset -c <cores> \
  env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.<n>.lock \
  bash scripts/clean_clone_gate.sh <gate> <repo> 3907340
```

| Gate | Slot | Time | Checks | Result | Log |
| --- | --- | --- | --- | --- | --- |
| exam-1 | 2 | 22:52 to 23:37 | 11 | GATE exam-1: PASS | docs/reports/exam-1.gate.log |
| read-2a | 2 | 23:37 to 02:48 | 19 | GATE read-2a: PASS (the kept dry run `R-task-65d0aae26078` checks) | docs/reports/exam-1.read-2a.gate.log |
| read-1a | 1 | 22:52 to 00:45 | 14 | GATE read-1a: PASS | docs/reports/exam-1.read-1a.gate.log |
| gen-2a | 1 | 00:45 to 03:20 | 13 | GATE gen-2a: PASS | docs/reports/exam-1.gen-2a.gate.log |

The gate exam-1:

```
PASS  environment          0.6 s
PASS  pins                 0.5 s
PASS  lint                 0.1 s
PASS  unit tests        1205.8 s
PASS  provenance           1.6 s
PASS  provenance plants     37.3 s
PASS  seen list            0.3 s
PASS  seen column         23.9 s
PASS  scratch removed      0.1 s
PASS  cache untouched      0.4 s
PASS  ASCII                0.1 s
GATE exam-1: PASS
```

An earlier chain on `930c35c` was stopped by the session that started it
when `3907340` superseded that commit; stopping the chain's script hung up
its running gate (lesson 128). No log of that run is kept and no result
of it is claimed.

track/exam then took main `6b83949` (read-1d, the round record of #47, and
site-1, repo-1 and phmpt-assess before it). Its conflict in
src/specfirst/gates.py, the gates of exam-1 and read-1d side by side, is
resolved by keeping both; docs/lessons.md keeps main's rows 110 to 123,
and this part's two lessons are now 124 and 125 (the review names them 110
and 111). A conflict in src/ means the gates above are run again on the
commit that merges into main.

## For the owner

Nothing is spent and no setting is asked. Points A to D and F3 of ADR-041
were decided by the base session for the owner on 2026-12-08 (the owner's
standing answer for this wave): A, the frozen versions' provenance outside
the version folders; B, the PLAN.md text, now in sections 6.7 and 11.4
(commit `6d6f2d8`, docs only); C, the four dev kits of ADR-016 marked seen
by the base session after the merge; D, the items to prune, dropped by
catalog@4 or later or given a train kit: three in the first count; after
the review, a list of ten approved, of which nine are listed, since
`demo.age.groups` `c751eb7caf65` keeps the public entry it had in
catalog@1 (rule 3); F3, the ARS example counts as the pilot (option a of
the review).

## The review (rule R7)

docs/reports/exam-1.review.md. Pass 1, on `6d6f2d8`: not signed; F1
blocking. What was done:

- F1 (blocking), the items learned from the pilot's specifications and
  Define-XML: a search of every file of `p7` and a mechanical pass over
  the alternatives only the pilot supports; sixteen items carry the study,
  nine alone (above); a unit test holds the rule; ADR-041 decision 5 and
  point D, lesson 127 and docs/state/gen.md corrected.
- F2, `{entry}` as evidence any item can give: it counts for the item's
  own entry only, and for a new or removed item only when the entry's file
  changed (`provenance.classify`; the whole history passes); decision 4 and
  the Limits say a record is held to what it declares.
- F3, the ARS example: counts as the pilot (decision 3; `STUDY_EXAMPLES`),
  three more items.
- F4, freezing turns rule 2 into a listing: only catalog@1 to @3
  (`provenance.RECONSTRUCTED`) list; any other version fails, frozen or
  not; "in the next draft" dropped; Consequences and Limits agree.
- F5, an edit drops evidence: stated in decision 1 and the Limits; a
  successor link is left for later.
- F6, the split of a kit by hash taken on trust: stated in decision 3 and
  the Limits.
- F7, the row before the reference: `seen add` writes the reference first
  (test `test_no_row_is_written_when_the_reference_cannot_be`).
- F8, texts: decisions 7 and 8 and lesson 127 reworded.
- F9, a killed run's scratch: `atexit` removes it after an interrupt (not
  after a kill).

Each new rule was planted first (rule R5): the own entry not checked, an
unchanged entry counted, every frozen version taken as reconstructed, an
item of decision 5 without the study, the row before the reference, `ars`
counted public, and an ARS item with its entry beside the study each fail
a unit test; the gate's plants cover the entry rules and the frozen draft.

Pass 2, on `bb9bf49` (`930c35c` and the Limits line): signed. Every
finding of pass 1 fixed, decided by the base session (F3) or stated (F5,
F6). Two new findings, not blocking, recorded in docs only: N1, `{entry}`
counts as changed on any byte change of the entry file (stated in decision
3 and the Limits); N2, the alternatives without sources of their own of
the entries that cite only `ars` and `p6` stay public through the entry
(counted in decision 5 and the Limits: 17 alternatives, 24 items per
version of catalog@2 and @3). Extending the rule to them would be the base
session's choice.

Pass 3, on `3907340` (the four PHMPT studies of ADR-043 in
`provenance.STUDIES`): signed. Two notes, not blocking: N3, ADR-043 stands
on track/phmpt only, and ADR-041 and ADR-043 cite each other, so the two
references hold once both tracks are on main, in either order; N4, when
the PHMPT release or Pilot 7's PHMPT folder becomes a source of the
catalog (ADR-043, points B and decision 8), its source name must join
`provenance.STUDY_SOURCES`, or a `{source}` piece citing it counts as
public. That belongs to the work package that adds the source.

## Limits

- The provenance of catalog@1 to @3 is a reconstruction from the history,
  two phrase searches (the pilot's SAP and CSR; every text file of p7) and
  a mechanical pass over the alternatives that only the pilot's documents
  support. A rule the notes reworded from the pilot, quoted in fewer than
  four words, or learned from its data is not found. From catalog@4 on, an
  item gets its record when it is written.
- The rules hold a record to the kinds of evidence it declares. Where a
  person or the improver really learned an item no check can know: a
  record that misstates it is caught only by the review of the provenance
  diff. `{entry}` counts only for the item's own entry, and for a new or
  removed item only when the entry changed, which narrows the claim but
  does not prove it.
- A kit cited as `{kit: train, sha256}` is taken as train unless the seen
  list has it with another split: the hash of a dev kit not yet on the
  list passes. A list of train kits written from the kit and its seed is
  left for later (ADR-041, decision 3).
- An edited item's record starts afresh: the removal and the new item are
  each held to the rules, but a held-out kit of the old record need not
  stand in the new one (ADR-041, decision 1).
- The listing "to prune" is not enforced: a draft may carry a listed item
  until it is dropped (point D).
- The pilot's scores of the display units (TFL) are not blind to CDISC's
  ARS example "Common Safety Displays", which holds the pilot's displays
  and results: the entries that cite `ars` stay public (the ARS model is
  CDISC's standard), so what those entries took from the example stays in
  the catalog and the notes. Only an alternative whose own sources are the
  example and the pilot's documents, or an item that cites the example as
  its source, counts as learned on the pilot (ADR-041, decision 3). An
  alternative without sources of its own is public through its entry: in
  the nine entries whose top-level sources are only `ars` and `p6`, 17 such
  alternatives are named by 24 items of catalog@2 and of @3 (19 and 35 in
  catalog@1) that cite the entry alone (review pass 2, N2).
- `{entry}` counts as changed on any change of the entry file's bytes, a
  comment line included (review pass 2, N1; ADR-041, decision 3).
- A held-out kit read by a person who does not record it on the seen list
  is reported as blind. The list is a record of what people say they read;
  nothing measures a read.
- A seen kit is named by the SHA-256 of its seed: that is only as safe as
  the seed is hard to guess. `gen seen add` refuses a seed file of fewer
  than 32 characters; it cannot measure randomness (kits/README.md asks for
  128 bits and gives the command).
- The seen column counts on one kit (`1 of 1`); a sum over kits is the
  round record's (#47), which calls `splits.seen_count`.
- catalog@4 is not on main yet (track/catalog4). exam-1 merges after it
  and writes `standard/provenance/catalog@4.yaml` at the merge of main
  (ADR-041, Consequences). catalog@4 is not one of the reconstructed
  versions: a new item of it on held-out evidence alone fails, frozen or
  not, and the base session decides at the merge what happens to such an
  item.
