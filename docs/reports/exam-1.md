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
holds every version to the mechanical rule. Lesson 183. The searches cannot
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
| exam-1 | 2 | 22:52 to 23:37 | 11 | GATE exam-1: PASS | docs/reports/exam-1.gate.log at `00f5531` |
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
its running gate (lesson 184). No log of that run is kept and no result
of it is claimed.

track/exam then took main `6b83949` (read-1d, the round record of #47, and
site-1, repo-1 and phmpt-assess before it). Its conflict in
src/specfirst/gates.py, the gates of exam-1 and read-1d side by side, is
resolved by keeping both; docs/lessons.md keeps main's rows 110 to 123,
and this part's two lessons became 124 and 125 (the review names them 110
and 111; they are 183 and 184 from the merge of main `7d59929`). A
conflict in src/ means the gates above are run again on the commit that
merges into main.

### The gates of `9821779` (review P6-N2)

Ten gates ran on clean clones of `9821779` (the answers to pass 11 and
the merge of main `c3ecbfc`), one after another, each run of
`scripts/clean_clone_gate.sh <gate> <repo> 9821779` taking a slot of the
heavy lock itself (a time includes the wait for a slot; every slot was
held by other sessions' jobs when the chain started). Each ran the full
unit suite, `2976 passed, 96 deselected`. The commits after it change
docs only, so the gates stand for them.

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| exam-2 | 12-11 16:59 to 19:20 | 12 | 1779 s | GATE exam-2: PASS |
| exam-1 | 19:20 to 19:53 | 11 | 1704 s | GATE exam-1: PASS |
| read-3a | 19:53 to 20:29 | 14 | 1785 s | GATE read-3a: PASS |
| read-1d | 20:29 to 22:11 | 10 | 2026 s | GATE read-1d: PASS |
| read-1a | 22:11 to 23:10 | 14 | 1641 s | GATE read-1a: PASS |
| read-1b | 23:10 to 23:42 | 10 | 1628 s | GATE read-1b: PASS |
| read-1c | 23:42 to 12-12 00:19 | 12 | 1733 s | GATE read-1c: PASS |
| gen-2a | 00:19 to 01:03 | 13 | 1745 s | GATE gen-2a: PASS |
| repo-1 | 01:03 to 02:44 | 12 | 2292 s | GATE repo-1: PASS |
| read-2a | 02:44 to 04:21 | 19 | 2119 s | GATE read-2a: PASS |

`make test` on the worktree at `2031844` (docs only after `9821779`),
through `python -m specfirst.resources hold`, after 200 minutes' wait for
slot 2:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
2976 passed, 96 deselected in 7555.79s (2:05:55)
```

`make lint` (ruff) on `9821779`: `All checks passed!`. The FAIL line in
repo-1's output is its planted defect (another SHA-256 of
standard/methods/registry.json in the fetch folder: seen, refused).

The gate exam-1 (its log of `9821779` is docs/reports/exam-1.gate.log at
`ebac2bc`; that of `3907340` stays in git at `00f5531`):

```text
PASS  environment          0.6 s
PASS  pins                 1.3 s
PASS  lint                 0.1 s
PASS  unit tests        1704.3 s
PASS  provenance           1.1 s
PASS  provenance plants     28.4 s
PASS  seen list            0.2 s
PASS  seen column         15.5 s
PASS  scratch removed      0.0 s
PASS  cache untouched      0.1 s
PASS  ASCII                0.0 s
GATE exam-1: PASS
```


### The merge of main `6a68fdf` and its gates

`a4951d0` merges main `6a68fdf` (read-3a's amendment K11 to K14, ops-1
K2, the base session's SME-90) without a conflict. Where both sides
changed code git merged them: src/specfirst/gates.py, the check of
repeats in src/specfirst/harness/gate3a.py (exam-1's seen count beside
read-3a's new replay check, which counts no run and so passes no seen
list) and tests/unit/test_repeats.py. `make lint` passes; `make test`,
through a hold, after 147 minutes' wait for slot 1:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
2998 passed, 96 deselected in 6220.06s (1:43:40)
```

The three gates whose code both sides changed ran again on clean clones
of `a4951d0`, one after another (2026-12-12, UTC; a time includes the
wait for a slot), each with `2998 passed, 96 deselected`:

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| read-3a | 04:27 to 05:38 | 18 | 1591 s | GATE read-3a: PASS |
| exam-2 | 05:38 to 07:20 | 12 | 1563 s | GATE exam-2: PASS |
| exam-1 | 07:20 to 09:12 | 11 | 1558 s | GATE exam-1: PASS |

Its gate exam-1's log: docs/reports/exam-1.gate.log.

### The merge of main `7d59929` (review P7-N2, P13-N1)

`3fc0610` merges main `7d59929` (read-3a's second amendment, K17 to K27
and item 4 of ADR-038), keeping both sides of its two conflicts:
src/specfirst/harness/repeats.py, where `collect` sets each draw's kit
seed for the seen list (exam-1) and then adds main's draws of the run
folders with a mark and no record (K24; such a draw has no kit and no
seed and stands on a line of its own, so it never enters a seen count),
and docs/lessons.md (main's rows 180 to 182, then this track's eight rows
as 183 to 190, texts unchanged). git merged src/specfirst/gates.py,
src/specfirst/harness/gate3a.py, tests/unit/test_repeats.py and
CHANGELOG.md. Light checks before the commit: ruff, ASCII, the lessons
against origin/main, the engine manifest, test_repeats.py and
test_gates.py (`83 passed`); the release check after it. Review pass 7
of exam-1 and pass 13 of exam-2 read both merges (their sections in the
review files).

Pass 7, on `3fc0610`: not signed, one finding. P7-F1, "Lesson 124" in
the section on the provenance of catalog@1 to @3 had kept its number
through every renumbering since the merge of `6b83949`; row 124 is now
ops-1's: it says "Lesson 183" (the pilot's sixteen bullets). P7-N1, "are
now 124 and 125" read as current: it says what they became and are.
P7-N2, the merge of `7d59929`: written up above and in
docs/state/exam.md.

Pass 8, on `ee5b7da` (the same reviewer, P7-F1, P7-N1 and P7-N2
answered): signed. P8-N1, a line of about 130 characters in the section
on the gates: wrapped.

### The gates of `3fc0610`

`make lint` passes; `make test` on `3fc0610`, through a hold, after 124
minutes' wait for slot 2:

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
3024 passed, 96 deselected in 6630.48s (1:50:30)
```

The gates read-3a, exam-2 and exam-1 ran on clean clones of `3fc0610`,
one after another (2026-12-12, UTC; a time includes the wait for a
slot), each with `3024 passed, 96 deselected`:

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| read-3a | 09:16 to 11:37 | 18 | 1665 s | GATE read-3a: PASS |
| exam-2 | 11:37 to 12:51 | 12 | 1693 s | GATE exam-2: PASS |
| exam-1 | 12:51 to 13:26 | 11 | 1748 s | GATE exam-1: PASS |

Its gate exam-1's log: docs/reports/exam-1.gate.log (that of `a4951d0`
is at `0bb108d`).

## The merge of catalog@4 (main a9f80b1 and 8f37da8, 2026-12-11)

`25bcb8f` merges main `a9f80b1` (catalog-4a, methods #32, ops' four
slots of the heavy lock, read-3a) into track/exam; `c1216c9` merges main
`8f37da8` (the base session's docs and four records in
standard/BACKLOG.yaml) on top, without a conflict; `9821779` merges main
`c3ecbfc` (read-1b and read-1c, ADR-033) after review pass 5, keeping both
sides of its three conflicts: CLAUDE.md (main's parts of an output and
plan, exam's lines; 59 lines), docs/lessons.md (main's 174 to 179, then
this track's rows as 180 to 186, 183 to 190 from the merge of main
`7d59929`) and the `Case` of
src/specfirst/score/scorer.py (exam-1's `split` and `seen`, main's
`outputs` and `accept`). The conflicts of
`25bcb8f` kept both sides: CLAUDE.md (main's text, then exam's commands;
59 lines), CHANGELOG.md, src/specfirst/gates.py (the gates read-3a,
exam-1 and exam-2 side by side), src/specfirst/score/report.py (main's
provenance on a score's lines, exam-1's `seen` column) and
docs/lessons.md (main's rows 149 to 173, then this track's six, renumbered
149 to 154 -> 174 to 179, and 180 to 185 after the merge of main
`c3ecbfc`, 183 to 188 after that of `7d59929`). env/engines.json was taken from main and
written again with `specfirst engines manifest --write` ("10 entries
written; 1 moved to superseded": env/requirements.lock, `by` the
checkout's lock with pyrage).

### The provenance of catalog@4

`261c553` writes standard/provenance/catalog@4.yaml with
`provenance.write`, from a script outside the checkout, after catalog-4a
wrote the notes on track/catalog4 without records (review pass 4, N4):

- an item catalog@4 keeps from catalog@3 keeps catalog@3's evidence (rule
  3): 517 items;
- a new item follows its entry's change: `{entry}`; the three entries whose
  notes changed (pop.adsl.subjects 14 items, tfl.ae.socpt.threshold 10,
  tfl.columns.arms 1) changed their files too, so `{entry}` counts;
- where ADR-029 or the review says the pilot prompted an item, `{study:
  cdiscpilot01}` beside it (held out: it may show, never make, a rule):
  pop.adsl.subjects `53b745457f5b` (the pilot's spelling `Scrnfail`),
  tfl.columns.arms `f1e818a8aeb4` (the titrated subject, lesson 71), and,
  after review pass 4 (P4-F1), pop.adsl.subjects `0eb37c6bb03f` (it quotes
  the ADSL structure of the pilot's Define-XML and specification, "Screen
  Failures are excluded") and `66155fba0f6b` (it restates the pilot SAP's
  sentence on screen failures and the analysis datasets);
- the five items of tfl.ae.socpt.threshold that catalog@4 drops are
  removed with `{entry}` (rule 4).

The review's phrase search (pass 4, run 3: four words or more of each new
item in the pilot's SAP and CSR, the 819 text files of `p7` and the ARS
example) found `0eb37c6bb03f`; `66155fba0f6b` restates a sentence of the
SAP in other words, which a phrase search cannot see, and was found by
reading. Otherwise it found common wording: "all randomized
subjects and" (ICH E9), "in any treatment group" and "5% of subjects in"
(the CSR's section 12.2.2; the readings come from tern, cardinal and the
FDA guide, ADR-029), "by system organ class and preferred term". Those
items keep `{entry}` alone.

```
$ specfirst run provenance
...
catalog@4: 542 items, 25 new, 5 removed; items with evidence that is public 533, train 0, held out 20
to prune (items of catalog@1 to catalog@3, whose provenance was reconstructed, with held-out evidence alone): 9
...
provenance: ok
(exit 0)
```

The nine to prune are those of catalog@1 to @3 above; none is of
catalog@4. Before the file, the same command listed 548 problems (every
item of catalog@4 without a record).

### The seen count of `run repeats` (review pass 4, P4-F3)

read-3a's `specfirst run repeats` scores units over a set of kits; with
the merge, its lines by unit did not say how many of those kits are seen
(PLAN.md 6.7, ADR-041 decision 8). Each run now carries the `seed_sha256`
of its kit, `repeats.summary` takes the seen list (`run repeats` and the
gate read-3a pass the checkout's kits/seen.yaml), and every line of a unit
(its spread and each difference between conditions) ends "seen k of n
kits", counted over the set by `splits.seen_count`. Planted first: the
tests `test_a_line_of_a_unit_says_how_many_of_the_set_are_seen` and
`test_run_repeats_reads_the_kit_seed_and_the_checkouts_seen_list` failed
on the code before the change (2 failed: one with `AttributeError: 'Draw'
object has no attribute 'seed'`, the other with a `TypeError`, since
`repeats.summary` took no seen list; review pass 5 ran them again).

## The `seen` of a round line (read-1e's review, P3-N2)

Review pass 3 of read-1e (its note P3-N2) found that the content check of
a round record accepted a line whose `seen` counts more kits than its
`of`, and that the description of `seen` in
standard/schemas/round.schema.json still said "Null until that is on
main". ADR-041's amendment of 2026-12-12, approved by the base session
for the owner with two edits (the gates; the sentence on round@0),
changes that description and adds the bound to the content check. It
lands with `b922978` (exam-2's docstring of `job.write_kits`) as one code
merge (the base session, 2026-12-12). The commits on track/exam:

- `6b027e5` merges main `b9ff762` (read-1e, issue #52). One conflict,
  docs/state/exam.md: main's account of the kit_sets follow-up, then this
  track's approved text of P3-N2; main's older P3-N2 bullet, which the
  approval supersedes, is dropped. git merged src/specfirst/exam/job.py
  (read-1e's `kit_sets="seeds"` and `b922978`'s docstring). Light checks:
  ASCII (1801 files), the lessons (195 rows), the release check, the
  pushcheck of the tree.
- `55b267c`: the amendment, ADR-041's Status paragraph, the description
  of `seen` (text only: the schema's shape does not change) and
  CHANGELOG.md.
- `71f6338`, tests/unit/test_rounds.py only: the plant
  `test_a_lines_seen_counts_no_more_kits_than_it_counted`. On line 1 of
  the dev example of round.examples.json (5 kits) it plants `seen` above
  `of`, `of` above the line's `kits`, and both, each through
  `rounds.content_problems` and through the writer's strict check; null
  and four values within the bound give no problem; a string and a
  boolean give no problem of the bound (they are the schema's to refuse).
- `355c8cf`: `roundcheck.seen_problems`, called by `_place_problems`, and
  the docstrings of roundcheck and rounds.
- `8696f1a`, tests only: the plant sets the line's `runs` apart from its
  `kits` (review pass 9 of exam-1, P9-N1, below).

Planted first (R5). On the code of `71f6338` the test failed at its first
refusal. That run was made with the filter `lines/1/seen`; the committed
test narrows it to `lines/1/seen: `, which drops only the string walker's
line for the string `"3"`, a later plant, so the first assertion fails
alike under both (review pass 9, answer 3):

```text
$ python -m pytest -q -p no:cacheprovider \
    "tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted"
E           assert [] == ['lines/1/see...at most `of`']
E             Right contains one more item: 'lines/1/seen: 3 seen of 2: `seen` is at most `of`'
FAILED tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted
1 failed in 165.59s (0:02:45)
```

After the change `make lint` passes ("All checks passed!"), and the plant
passes with the tests of test_rounds.py that need no kit and the schema
tests:

```text
$ python -m pytest -q -p no:cacheprovider \
    "tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted" \
    "tests/unit/test_rounds.py::test_no_problem_of_a_committed_record_repeats_what_it_refuses" \
    "tests/unit/test_rounds.py::test_a_record_of_another_shape_gives_problems_not_an_error" \
    "tests/unit/test_rounds.py::test_the_checkout_holds_no_round_file_that_fails" \
    tests/unit/test_schemas.py
203 passed in 312.04s (0:05:12)
```

Review P9-N1: in the dev example's line 1, `runs`, `kits` and
`spread.kits` were all 5, so a check that read the line's `runs` for its
`kits` passed the plant. `8696f1a` sets the planted line's `runs` to
`kits + 7`. The plant on the real check, then on that mutant
(roundcheck.py copied aside, `line.get("kits")` replaced by
`line.get("runs")`, then restored from the copy and compared with `cmp`;
`git status` showed only the test):

```text
$ python -m pytest -q -p no:cacheprovider \
    "tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted"
1 passed in 296.00s (0:04:56)
$ sed -i 's/line.get("kits")$/line.get("runs")/' src/specfirst/score/roundcheck.py
$ python -m pytest -q -p no:cacheprovider \
    "tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted"
E           assert [] == ["lines/1/see...ine's 5 kits"]
E             Right contains one more item: "lines/1/seen: of 6, above the line's 5 kits"
FAILED tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted
1 failed in 158.70s (0:02:38)
```

`make test` on `8696f1a`, through a hold, after 4 minutes' wait for slot
2 (more tests than at `3fc0610`: read-1e's came with the merge):

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
3116 passed, 96 deselected in 9244.06s (2:34:04)
```

The gates read-1d, read-1e and exam-2 (those the amendment's
Consequences name), then site-1 and site-2, ran on clean clones of
`8696f1a`, one after another (2026-12-12, UTC; a time includes the wait
for a slot), each with `3116 passed, 96 deselected`. site-1 and site-2
were run too because their check of the round files calls
`rounds.content_problems` (`roundfiles.content_check`), the check this
change extends:

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| read-1d | 17:50 to 19:04 | 10 | 2400 s | GATE read-1d: PASS |
| read-1e | 19:04 to 20:04 | 12 | 2011 s | GATE read-1e: PASS |
| exam-2 | 20:04 to 20:57 | 12 | 2253 s | GATE exam-2: PASS |
| site-1 | 20:57 to 22:23 | 8 | 2118 s | GATE site-1: PASS |
| site-2 | 22:23 to 23:04 | 11 | 2140 s | GATE site-2: PASS |

The gate exam-2's log of `8696f1a`: docs/reports/exam-2.gate.log.

Review pass 9 of exam-1 (a fresh reviewer; docs/reports/exam-1.review.md),
on `355c8cf`: signed, no finding. It covers `b922978`'s docstring in the
merged code, exam's share of the merge `6b027e5`, and P3-N2 as code,
tests and text. Its notes:

- P9-N1, the plant did not tell `kits` from `runs`: `8696f1a` (above).
  The reviewer's addendum on `8696f1a`: signed. One mutant still passes,
  one that reads `spread.kits`, which `rounds.make` writes as the same
  number as `kits` or leaves null; no note follows from it.
- P9-N2, the examples file: round.examples.json has held a `seen` that is
  not null since read-1d (`123d7de`): the train example `valid[2]`, 0
  seen of 1 kit, which passes the new check. No example holds a `seen`
  above 0, and an invalid example of the bound cannot stand there, since
  test_schemas.py asks the schema to refuse every invalid example and the
  schema cannot compare two fields. The plants of the bound are in
  test_rounds.py instead, and the examples file is not changed:
  standard/schemas/ changes only through the ADR, and the approved text
  does not name it. An example with a `seen` above 0 would need an ADR
  text first.
- P9-N3, two phrases of the approved text are loose: "`rounds.make`
  writes it on every line from exam-1 on" (the code that writes it is
  exam-2's `433fb1d`; exam-1 and exam-2 reached main together in
  `b3e7a87`, so it holds of main), and "one sentence of a schema's
  description" (the whole description was replaced, as point 1 quotes
  it). The committed text is the approved text; no change was asked.
- P9-N4, ADR-041's Status paragraph said "`standard/schemas/` ... are not
  changed" before the sentence on the amendment: it now says decisions 1
  to 16 change none of those, and that the amendment of 2026-12-12
  changes one description in standard/schemas/.
- P9-N5, this account: this section.

## The merges of main `151a4ac` and `f4086c6` (slot 7, 2026-12-13)

`ab1acdb` merges main `151a4ac` (phmpt-1) without a conflict. Its `make
test` and gates were stopped at the base session's ask before they began
(this checkout's two waiting jobs cancelled, no clone made), since each
slot before exam's moved main again. At slot 7 `e868083` merges main
`f4086c6` (catalog-4b, gen-3b, refcheck) without a conflict (git merged
CHANGELOG.md itself). Neither merge changes env/, r/, scripts/ or
.github/, so no lock changed and `make install` was not run. No exam
file in src/ or tests/ changed after review pass 9's addendum, so there
is no new review pass (the base session agreed).

Lint and the quick checks on `e868083`, with this account staged (the
light set's pytest files ran in the clean clones' pytest, below):

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 1977 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 220 rows, numbered 1 to 220, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
```

Main's code since `8696f1a`'s merge of `b9ff762` reaches every gate of
this change's account, so all of them ran again on clean clones of
`e868083`, and exam-1's own gate too (the base session agreed on the six):

- every clean clone: phmpt-1's fetch.py and sources.py (a fresh fetch),
  kit.py and gates.py;
- exam-2: its check "the job" writes five dev and five sealed kits
  through gen (gen-3b's documents.py, natural.py, natural_families.py,
  kits.py, decisions.py, gold.py and the rewrites), runs the reader on a
  planted API (harness runs.py and knowledge.py) and scores (score
  build.py, candidate.py, parts.py, scorer.py);
- read-1d: round records from generated kits and their scores (gen-3b,
  score/);
- read-1e: built kits (refcheck's machine/build.py), generated kits
  (gen-3b) and the parts of an output (score/parts.py);
- exam-1: the check "seen column" writes kit 6 and scores it (gen,
  score/), and the provenance check reads compile/versions.py
  (catalog-4b);
- site-1 and site-2: the progress gate imports compile/house.py and
  compile/versions.py (catalog-4b); their round-file check calls
  `rounds.content_problems`, which P3-N2 extends.

The gates ran two or three at once, as the slots freed (2026-12-13, UTC;
a time includes the wait for a slot; read-1e waited 57 minutes for
one), each with `3661 passed, 109 deselected`. exam-2's pytest stands in
for `make test` (the base session):

```text
. scripts/env.sh && python -m pytest -m "not evidence" -q
3661 passed, 109 deselected in 2556.20s (0:42:36)
```

| Gate | Time (UTC) | Checks | Unit tests | Result |
| --- | --- | --- | --- | --- |
| exam-2 | 14:29 to 15:26 | 12 | 2558 s | GATE exam-2: PASS |
| read-1d | 14:31 to 15:44 | 10 | 2688 s | GATE read-1d: PASS |
| read-1e | 14:31 to 16:40 | 12 | 2437 s | GATE read-1e: PASS |
| exam-1 | 15:44 to 16:34 | 11 | 2655 s | GATE exam-1: PASS |
| site-2 | 16:34 to 17:24 | 11 | 2681 s | GATE site-2: PASS |
| site-1 | 16:40 to 17:29 | 8 | 2641 s | GATE site-1: PASS |

The logs, each of `e868083` (clean): docs/reports/exam-2.gate.log (that
of `8696f1a` is at `79f4af1`), docs/reports/exam-1.gate.log (that of
`3fc0610` is at `25b144c`), and docs/reports/exam-1.read-1d.e868083,
exam-1.read-1e.e868083, exam-1.site-1.e868083 and
exam-1.site-2.e868083 (each `.gate.log`).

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
  point D, lesson 183 and docs/state/gen.md corrected.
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
- F8, texts: decisions 7 and 8 and lesson 183 reworded.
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

Pass 4, on `261c553` (the merge of main `a9f80b1` and the provenance of
catalog@4): not signed. What was done, in the next commit:

- P4-F1, two items of pop.adsl.subjects that restate the pilot's ADSL
  wording without the study: `0eb37c6bb03f` and `66155fba0f6b` carry
  `{study: cdiscpilot01}` beside `{entry}` (above; held out 20).
- P4-F2, lessons cited by their numbers before the merge: this report cites
  183 and 184 (174 and 175 before the merge of main `c3ecbfc`, 180 and
  181 before that of `7d59929`); the
  review passes and docs/state/gen.md keep the old
  numbers as written.
- P4-F3, `run repeats` without a seen count: each line of a unit says
  "seen k of n kits" (above), planted first.
- P4-N1 (arms public through `ars`) and P4-N4 (catalog@4's records written
  after the notes): stated above and in the Limits; from catalog-4b on,
  the part that writes a note writes its record.
- P4-N2 (catalog@1 to @3's `55886b776397` is close to the pilot CSR's
  wording: the study may be added by rule 3), P4-N3 (a count in a note of
  tfl.ae.socpt.threshold, `d467c9ed428c`: 13 of 300, 4.3%, where 6 + 3 + 3
  is 12, 4.0%) and P4-N5 ("provenance" names a run's answers and a note's
  items): passed to the base session for the catalog track; no change
  here.

Pass 5, on `57d2cd0`: signed, no finding. P5-N1, main moved to `c3ecbfc`
(read-1b and read-1c, 18 files of src/ and standard/): merged next, with
the lessons renumbered, the full `make test` and a fresh review of the
merge. P5-N2, three sentences said a little more than what happened (the
phrase search, the error of one planted test, `f1e818a8aeb4` in the
Limits): corrected.

Pass 6, on `9821779` (the merge of main `c3ecbfc`): signed, no finding.
P6-N1, this report did not yet say that `9821779` made the merge or how
the `Case` conflict was resolved: said above. P6-N2, `make test` and the
clean-clone gates of the final commit belong here: section "The gates
of `9821779`", ten gates and `make test` pass.

## Limits

- The provenance of catalog@1 to @3 is a reconstruction from the history,
  two phrase searches (the pilot's SAP and CSR; every text file of p7) and
  a mechanical pass over the alternatives that only the pilot's documents
  support. A rule the notes reworded from the pilot, quoted in fewer than
  four words, or learned from its data is not found. catalog@4's records
  too were written after its notes, at the merge of main (`261c553`, from
  ADR-029, the catalog-4a report and the review's phrase search), but held
  to rule 2 in full: catalog@4 is not reconstructed. From catalog-4b on,
  the part that writes a note writes its record (review pass 4, N4).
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
  catalog@1) that cite the entry alone (review pass 2, N2). In catalog@4,
  the new item of tfl.columns.arms, `f1e818a8aeb4`, cites the pilot beside
  `{entry}`, so it counts held out (review pass 4, N1).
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
- catalog@4 is not one of the reconstructed versions: a new item of it on
  held-out evidence alone fails, frozen or not. None does: each of its 25
  new items cites its changed entry, four of them the pilot beside it.
