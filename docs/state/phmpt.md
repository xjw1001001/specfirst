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

## In progress: phmpt-1, point B (from 2026-12-09)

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

- The gate phmpt-1 passed on a clean clone of `4bff4f2`. main at
  `4c86b7c` (issue #32) merged in as `308f777`, without a conflict in src/
  or tests/, and at `2ef068f` and `14c3a6d` (docs only) as `a365922` and
  `d80fdf8`. On the merge `make lint`, `make ascii`, the base session's
  other checks before a push and the checks of repo-1, std-2c1 and real-2
  the change touches pass. The report: docs/reports/phmpt-1.md, with
  SME-86 to SME-90 and the section "Numbers for SME-86 to SME-90" the
  base session asked for.

Next: on slot 2 of the heavy lock, once the base session says catalog4's
chain is done: `make test` on the merge, the gate phmpt-1 on a clean
clone, real-6's checks and the kit's report; then the review
(docs/reports/phmpt-1.review.md), whose signed SHA goes to the base
session, which is told before main is pushed.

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
8. A member compressed with Deflate64 needs `zipfile-deflate64`
   (Apache-2.0); a lock change for it belongs to that work package. Never
   install an R package.

## Open with the owner

- PLAN.md 6.1 (review N4): the row of tier C still names one study, and
  "SAPs" in the paragraph of point C holds by name for two of the four
  trials. Both are owner-approved text; an amendment is the owner's.
