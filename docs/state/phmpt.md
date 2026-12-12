# Track phmpt

Result: the FOIA releases on phmpt.org as a test source of specfirst
(docs/decisions/ADR-043.md).

## Passed

- phmpt-assess (2026-12-08): a desk assessment, docs only; nothing was
  fetched, no account was made, no terms were accepted, 0 USD. Evidence:
  docs/reports/phmpt-assess.md. Review: docs/reports/phmpt-assess.review.md.
  Decision: ADR-043, accepted: the owner approved points A to E as
  recommended on 2026-12-08. PLAN.md 6.1 takes the paragraph of point C.
  ADR-041 (track exam) takes the four PHMPT study IDs in its list of tier
  B and C studies (its decision 3) and in `provenance.STUDIES`; that is
  exam's change, not this track's.

## Held out

- BNT162-01, from 2026-12-08 (ADR-043, decision 6): nobody reads its
  documents, defines, data, or Pilot 7's specs or study page for it, for
  any purpose, until its exam. What this track read of it before then
  (docs/reports/phmpt-assess.md, 2.1 to 2.4 and 3.2): the file list (member
  names and sizes), the document listings by file name, and Pilot 7's
  overview and analysis-set pages for its counts and the AAGE redaction.
  Not read: its study page, documents, defines, data or specs.

## On main: phmpt-1, point B (2026-12-09 to 2026-12-12)

- phmpt-1 is on main: `5d3a10f` merges track/phmpt at `0135c58` into
  main `2dc1291` (2026-12-12, slot 3 of the base session's merge
  queue), its tree the track's; the base session verified it and
  watches main's CI. Evidence: docs/reports/phmpt-1.md. Review:
  docs/reports/phmpt-1.review.md, passes 1 to 2d signed.

Started on the base session's word of 2026-12-09: ADR-042 is on main
(37d4aeb), merged into this branch. Decision record: ADR-047, accepted:
its points A to E approved by the base session for the owner on
2026-12-09, as recommended. Spend: 0 USD.

Done:

- The source of zips `phmpt-p201` in `third_party/sources.yaml` (two
  zips, URL, size and ETag; `ci_fetchable: false`), its header, its row
  in PLAN.md appendix A and in `third_party/SOURCES.md`; a changed zip
  fails `fetch` with the words the base gave (who pins it again).
- The fetch by member: 44 members of the two zips, read by range from the
  S3 objects only, pinned by SHA-256 in the kit (`specfirst kit lock`);
  `fetch --verify` holds them. BNT162-01: nothing fetched, listed or read.
- The kit `kits/mrna-1273-p201-d57` (tier D): DM, DS, EX, SV, VS and AE
  in; the sponsor's ADSL, ADAE and ADVS and 35 of its programs as the
  reference; 30 decision records quoting the programs by names only
  (decision 6, held by the record check with a plant); keys masked as
  `S<n>`; `build.keys` (ADVS by USUBJID, PARAMCD, VSSEQ: the sponsor's has
  no DTYPE or ATPTN).
- gold/exceptions.yaml: every difference explained (51 entries, 311 by
  variable, 45 pins). The exceptions name no participant: no condition on
  an identifying column or with a date, no pin of fewer than ten values;
  `pin: column` for a share smaller than that (the TRTA of two events of
  ADAE), added to ADR-047, decision 8. Decision 8 says how a key is
  masked: the identifier's rank among both sides (corrected to the code,
  approved by the base session for the owner on 2026-12-09);
  tests/unit/test_reproduce_mask.py holds the mask to it.
- standard/BACKLOG.yaml: the twelve datasets the kit does not build and
  17 gaps of the catalog (`ph.<slug>`).
- The gate phmpt-1 and tests/phmpt (H1 to H9, `ours-stated`); H9-column is
  the plant of `pin: column`, which the base session approved for the owner
  on 2026-12-09.

- main merged in eleven times: `4c86b7c` (issue #32) as `308f777`, with
  one conflict, CHANGELOG.md; `2ef068f` and `14c3a6d` (docs only) as
  `a365922` and `d80fdf8`; `40d4b1d` (ops-1's four slots) as `ba7fa23`;
  `8f37da8` (catalog-4a, read-3a) as `e24497f`, git's own merge;
  `cf80a27` (read-1b and read-1c, ops-1's K2) as `faff084`, with one
  conflict, src/specfirst/kit.py (both sides' fields of the `Kit` kept);
  `c1ee7b5` (read-3a's amendment, ADR-038) as `b69b373`, git's own
  merge. On `b69b373` `make test` (2863 passed), the kit's report (the
  same byte for byte), the base session's checks before a push, the mask
  test, A5-adapted and the checks of repo-1 and std-2c1 passed; the
  gates stand, as nothing of the branch's in src/ or tests/ conflicts.
  `6a68fdf` (SME-90's option B corrected, docs only) as `e8acfe3`,
  git's own merge; the checks before a push passed on it.
  `7d59929` (read-3a's second amendment, ADR-038) as `158d4ef`, with
  one conflict, standard/BACKLOG.yaml, where both sides appended
  records at the end (the branch's `ph.` block and main's two `i40.`
  records, both kept whole, the branch's first). On `158d4ef` `make
  test` (2889 passed), the kit's report (the same byte for byte),
  real-6's reproduce, the checks before a push, the mask test,
  A5-adapted, the checks of repo-1 and std-2c1 and the unit tests that
  read the backlog passed.
  At slot 3 of the base session's merge queue (2026-12-12): `b9ff762`
  (exam-1, exam-2, read-1e) as `7d66c71`, with one conflict,
  CHANGELOG.md's list of decision records (ADR-046, then ADR-047);
  `adec999` puts SME-86 to SME-90 on main in docs/state/sme-review.md;
  `2dc1291` (docs only) as `d9c2b0f`, git's own merge. exam changed
  src/specfirst/kit.py, which the gate's check "kit" calls: the gate
  phmpt-1 passed again on a clean clone of `adec999` (3213 unit tests;
  the kit's report and the plants the same as before); on the checkout
  at `adec999`, after `make install` (pyrage), real-6's reproduce, the
  checks before a push, the mask test, A5-adapted, the checks of repo-1
  and std-2c1 and the unit tests that read the backlog passed.
- The gate phmpt-1 passed on a clean clone of `d5973e9` (the fix commit
  of the review's pass 1, on the merge `faff084`); on the checkout at
  `d5973e9` `make test` (2845 passed), real-6's reproduce and plants and
  the kit's report passed, the report the gate's line for line and the
  same byte for byte as on `ba7fa23` and `e24497f`, where the same runs
  passed before; the base session's checks before a push and the checks of
  repo-1, std-2c1 and real-2 the change touches pass. The report:
  docs/reports/phmpt-1.md, with SME-86 to SME-90 and the section
  "Numbers for SME-86 to SME-90" the base session asked for.

- The review, pass 1, signed at `faff084`, 13 findings, none blocking
  (docs/reports/phmpt-1.review.md). By the base session's word for the
  owner (2026-12-11, option A): every finding of text fixed in the fix
  commit `d5973e9` (F1 ADAE's TRTA by the dose AEREFID names, in the exceptions,
  `ph.trta-by-dose`, `ph.dose-reference` and ADR-047's SME-90; F2, F4,
  F6, F7, F8, F12, F13a and b; F11, the report's blocks, in `71b7efa`);
  the findings of code wait for
  phmpt-2 as `ph.participant-checks`, `ph.gold-citations`,
  `ph.fetch-web-tests`, `ph.plant-dates`, `ph.quote-keywords`, and
  `ph.input-members` (the release holds SUPPAE, SUPPVS and the macro
  revsupp as a PDF; the kit does not).
- The kit's gold/reference/ is the project's kit layout and holds only
  the public release, not the employer folder of CLAUDE.md rule 2 (the
  base session's word of 2026-12-11; a rename was weighed and withdrawn:
  every kit, the generator and the kept dry runs use it).

- The review, pass 2, signed at `71b7efa`, six findings, none blocking:
  five of text (P2-1 to P2-5), fixed in the commit after the merge
  `b69b373`, in `bac37b5`; P2-6, SME-90's option B in
  docs/state/sme-review.md, corrected by the base session on main
  (`c2de71d`, merged in as `e8acfe3`, docs only). Pass 2b signed
  `bac37b5` (the merge and those fixes), two findings of text, none
  blocking, fixed in `2abd454`. Pass 2c signed `22a216b` (those fixes
  and the merge `e8acfe3`), two findings of text, none blocking, fixed
  in `2936ea0`. Pass 2d signed `75a782f` (the merge `158d4ef` and its
  section in the report), one finding of layout, none blocking, fixed
  in the commit after it. The sections of the report on the slot's
  merges came after pass 2d; the base session's steps for the slot name
  no review pass.

Next: phmpt-2: the six records `ph.<slug>` of the review, the datasets
the kit does not build, Pilot 7's second pin,
`provenance.STUDY_SOURCES` (exam-1 is on main now).

What point B must do, from ADR-043 and the review (the list it started
from):

1. Fetch mRNA-1273-P201 Day 57 (Pilot 7's `s3-d57`) by member, with range
   reads from the S3 objects only (never a request to phmpt.org); pin each
   member by SHA-256, its CRC-32 from the zip directory checked first, each
   zip by URL, Content-Length and ETag as the check for drift;
   `ci_fetchable: false` (decisions 2 to 4).
2. Before it pins, propose to the owner: the rows of PLAN.md appendix A
   for the new pins (tests/unit/test_sources.py holds `sources.yaml` equal
   to that appendix); an entry of `sources.yaml` for a source that is not
   a git repository (the zips); the form in which a gold record cites a
   sponsor program (decision-record.v1 needs a `quote`, decision 1 forbids
   a sponsor program's text; decision 5); the header of `sources.yaml`
   widened so that `false` covers a source whose terms for reuse are
   unclear (decision 4).
3. Write the two candidate rows of ADR-043 into third_party/SOURCES.md
   before the pin (ADR-035, rule 1).
4. Provenance (from exam-1's review, N4): once exam-1 is on main, add each
   new source name (the PHMPT release; the second pin of Pilot 7) to
   `provenance.STUDY_SOURCES`, mapped to its study, with a test. Without
   it a `{source: X}` citation counts as public.
5. The second pin of Pilot 7 (decision 8): fetch it without BNT162-01's
   specs and study page (a sparse checkout or a filter), or tell every
   session before the clone is in the cache.
6. The kit: build ADSL, ADAE and ADVS; BACKLOG records for the twelve
   datasets it does not build (decision 5); mask row keys (USUBJID) in
   its gate output; say, citing decision 1, which values of the reference
   `gold/exceptions.yaml` may hold.
7. Heavy runs on slot 1, in exactly this form, or under the lock rule of
   ops if that is on main by then:
   `flock /run/lock/specfirst-heavy.1.lock taskset -c 4-7 env SPECFIRST_HEAVY_LOCK=/run/lock/specfirst-heavy.1.lock <command>`.
   ops' rule is on main from `40d4b1d` and merged in: `python -m
   specfirst.resources hold JOB -- CMD`, no `flock` or `taskset` by hand;
   the gate and the clean-clone script take a slot themselves.
8. A member compressed with Deflate64 needs `zipfile-deflate64`
   (Apache-2.0); a lock change for it belongs to that work package. Never
   install an R package.

## Open with the owner

- PLAN.md 6.1 (review N4): the row of tier C still names one study, and
  "SAPs" in the paragraph of point C holds by name for two of the four
  trials. Both are owner-approved text; an amendment is the owner's.
