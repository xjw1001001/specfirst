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

## Next: point B, the first fetch (waits)

It starts only on the base session's word, once ADR-042's reproduction
tier is on main, as a work package of its own on this branch. Merge main
first. What it must do, from ADR-043 and the review:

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
