# phmpt-assess: review (rule R7), pass 1

Reviewer: a fresh-context agent, 2026-12-08. Subject: `git diff e0ff2ab
828b474` on `track/phmpt` (commits `e4a1122`, `e9ca1b1`, the merge of
main, and `828b474`): docs/decisions/ADR-043.md (new),
docs/reports/phmpt-assess.md (new) and one paragraph of PLAN.md 6.1. File
and line numbers are those of `828b474`.

## Scope and method

Read in full: the three files of the diff; CLAUDE.md; PLAN.md sections
2.1 to 2.4, 6.1, 6.7 and appendix A; ADR-034; ADR-035;
third_party/SOURCES.md; ADR-041 as it stands on `origin/track/exam`
(`3907340`); ADR-042 as it stands on `track/pvkit` (`f4d0d4b`, the record
from `8afa911`). Read in part: the form of docs/reports/repo-1.review.md;
the header and first entries of third_party/sources.yaml;
tests/unit/test_sources.py; the citation and source definitions of
standard/schemas/decision-record.v1.schema.json and
catalog-entry.v1.schema.json; the units of standard/catalog@3/catalog.yaml,
the file names of catalog@3/templates/ and houses/open-default@3/adam/;
the method names of standard/methods/registry.json; the cache lines of
scripts/clean_clone_gate.sh; the first record of
kits/cdiscpilot01/gold/decisions/efficacy.jsonl; on `track/pvkit`, the
first records of kits/pharmaverse-generic/gold/decisions/generic.jsonl,
the record check and proofs of src/specfirst/reproduce.py and `TIERS` of
src/specfirst/kit.py.

The held-out study: nothing of BNT162-01 was opened beyond names and
sizes. Its 99 rows of Pilot 7's sources.csv were counted, and its two cuts
were summed by script against the report and printed as "match" only; its
block of Pilot 7's studies.yaml was filtered out; no Pilot 7 page was
opened. phmpt.org was not requested. No data file and no document was
downloaded: S3 objects by HEAD only. Nothing was spent.

Commands (Windows git, reading only; curl and Windows Python; scratch
files outside the checkout):

```text
$ git diff --stat e0ff2ab 828b474
3 files changed, 843 insertions(+)
(PLAN.md 6, ADR-043.md 188, phmpt-assess.md 649)
$ each blob at 828b474: CR bytes, bytes above 0x7F, tabs, last byte
cr 0, high 0, tabs 0, ends with LF (all three)
$ python: specfirst.asciicheck main() in the checkout
ASCII check: 1372 files checked, 0 with non-ASCII bytes
$ the added lines against a pattern of an address, a user path, a UNC path
no match
$ PLAN.md:513-517 against ADR-043.md:170-174 ("> " dropped), blanks collapsed
identical
$ git show <each remote branch>:env/requirements.lock | grep -n ^yamaa==
509:yamaa==0.7.0 on origin/main and on all 15 track branches
$ curl api.github.com/repos/RConsortium/submissions-pilot7-synthetic-data
main NOASSERTION 2026-12-01T16:13:09Z 48377
$ curl .../commits/main
99050b9c5123c6aafa24f3947dba8dd652c6fe1d 2026-12-01T16:13:08Z
$ curl .../contents/phmpt?ref=213cb6ab3adc51abe4295cbbc546c0e6d46c3df8
404
$ curl .../git/trees/99050b9...?recursive=1      truncated: false
phmpt/: 606 files, 20452324 bytes; resolved YAML specs 186, 12820502 bytes;
phmpt/scripts/site/httpzip.py 1535 bytes
$ raw LICENSE, LICENSING.md, phmpt/NOTICE.md, phmpt/yamaa.lock at 99050b9
every quote of report 1.5 and of the Pilot 7 candidate row found word
for word; yamaa.lock: version 0.9.0, commit d8c6947b...; LICENSING.md names
JMPReader.jl as the source of convert_jmp.py
$ phmpt/DECISIONS.md at 99050b9: searched for the quoted phrases only
"the citations of every input", "aggregate results (counts, verdicts,
column names)", "subject identifiers", "no XPT version": each found
$ phmpt/scripts/fetch_phmpt.py:31, phmpt/requirements.txt
"Needs pyreadstat and zipfile-deflate64 (several zips use Deflate64)."
$ pypi.org/pypi/<name>/json
zipfile-deflate64 0.2.0 "Apache 2.0"; pyreadstat 1.3.8 "Apache-2.0"
$ phmpt/inputs/zips.txt at 99050b9
78 lines, 78 distinct URLs: mdata0612 37, pdata0916 29, p1215data0612 12
$ phmpt/inputs/sources.csv, programs.csv at 99050b9: rows by study
sources 832 (bnt162-01 99, c4591001 367, mrna-1273-p201 141,
mrna-1273-p301 225); programs 186 (c4591001 25, mrna-1273-p201 61,
mrna-1273-p301 100); distinct zips cited: 43 (programs.csv adds none)
$ the 17 rows of report 4.5 recomputed (path /adam/ or /sdtm/, format,
  rows x columns, zips, programs and bytes)
17 of 17 match in every column; ADaM cells 7349288659 in 15 cuts
$ mrna-1273-p201 s3-d57 in sources.csv and studies.yaml (its block only)
55 SDTM and 15 ADaM members, 1 define; ADSL 600 x 94, ADAE 301 x 126,
largest ADAR 110009 x 97; 3 zips; 35 programs; 600 participants, placebo
or 50 or 100 micrograms; ci: true
$ curl -sI on each of the 78 URLs of zips.txt
78 x 200, none with x-amz-version-id; 20.23 GB; 66 multipart ETags;
largest pd-production-100123.zip 1.40 GB; the three zips of s3-d57 as in
report 4.4 (length, ETag, Last-Modified); the 43 cited zips 12.19 GB;
zips by cut equal to the last column of the 2.2 table in all 17 folders
(C4591001 s6 0.26, s211-6mth 0.29); Last-Modified more than 14 days after
the MMDDYY date in the name: 45; md-eua-090126.zip 2026-10-08; the ten
pd-production zips 111721 to 040122 all 2022-05-06
$ eCFR versioner API, 21 CFR 601.51(e)
"... the following data and information in the biological product file
are immediately available for public disclosure unless extraordinary
circumstances are shown: (1) All safety and effectiveness data and
information." as the report quotes it
$ justice.gov, the FOIA Update page (curl, then a web fetch)
an interstitial bot check both times; not worked around
$ a web search for the quoted sentence
hits the same page and justice.gov/oip/foia_updates/Vol_IV_4/page3.htm;
the search's summary gives both quoted sentences
$ fda.gov website policies (a web fetch)
the sentence of report 1.2 is there, with dashes where the report has " - "
```

Not checked: phmpt.org itself (the 404s, the sitemap, the footer, the
privacy policy, the listings, their document counts and listed sizes, the
court filings); DOJ's summary of No. 22-0915; the FOIA Update page itself
(only through a search engine's summary); Pilot 7's pages (22 studies,
158 of 166, 3,298 redacted cells, the module 5 counts other than the
programs); the document names and sizes of 2.3, 3.4 and 4.7; the disk
and cache figures of 4.6; the 10.6 bytes a cell. No gate, test or WSL
command was run: the change is docs only.

## Findings

### F1. Decision 1 forbids what the gold of decision 5 must hold

docs/decisions/ADR-043.md:53-56 and 88-90. Decision 1 never commits "a
sponsor program's text"; decision 5 has gold decisions "citing the
sponsor's programs by member and line (the text stays in the cache)". A
gold record cannot do that under the schema it is written in:
standard/schemas/decision-record.v1.schema.json:110-114 makes a `stated`
or `default` record cite at least one place, and :151-158 makes every
citation carry `quote`, a string of at least one character. ADR-042's
draft says the same for its tier (decision 5: a stated record cites a
program's lines "and a quote that stands in those lines"), and its record
check fails a quote it does not find there (`reproduce.record_problems`;
the first record of kits/pharmaverse-generic quotes `TRT01P = ARM`). So
each stated record of the P201 kit would commit a few words of a sponsor
program, which decision 1 forbids, and ADR-043 changes no schema
(line 17). The pilot's kit already commits short quotes of the pilot's
SAP, a source without a licence (kits/cdiscpilot01/gold/decisions/
efficacy.jsonl, line 1): a precedent for either answer, but the ADR must
not promise both.

Fix: either (a) decision 1 allows, in a gold citation, the few words of a
program line that `quote` needs, as the pilot's kit does with its SAP,
and the candidate row's last column says so; or (b) decision 5 says that
its stated records need a quote that decision 1 forbids and leaves the
form (a schema change by an ADR the owner approves, or (a)) to the work
package of point B, before any record is written. (a) changes point A,
which the owner approved: it goes back to the owner, or to the base
session under the wave's delegation.

### F2. The pins need PLAN.md appendix A, and the ADR does not say so

ADR-043.md:14-17, 75-79, 121-123 and 136-137. Decisions 3 and 8 add two
sources to third_party/sources.yaml: the zips (by URL, Content-Length and
ETag) and a second pin of Pilot 7 at another commit.
tests/unit/test_sources.py:26-29 holds the (repository, commit) pairs of
sources.yaml equal to the rows of PLAN.md appendix A (13 asserted), and an
entry of sources.yaml is a git repository at a commit (its header: "clones
each source at exactly its commit"); the table "Pinned sources" of
SOURCES.md has the same columns. Point B cannot pin without a change of
PLAN.md (appendix A) and a new kind of entry, while the status names 6.1
as the only change of PLAN.md. ADR-042's draft puts its rows of appendix A
before the owner (its decision 4 and "For the owner").

Fix: one sentence in the status and one under Consequences: the pins of
decisions 3 and 8 need rows in PLAN.md appendix A and an entry shape for
a source that is not a git repository; the work package of point B
proposes both to the owner before it pins.

### F3. Three statements that the sources or the report's own tables contradict

a. docs/reports/phmpt-assess.md:202, "`zips.txt` (43 zips)", and
   :612-613, "the 43 of the 15 cuts are in Pilot 7's
   `phmpt/inputs/zips.txt`". At 99050b9 zips.txt holds 78 URLs, every zip
   of the release; the 43 are the zips sources.csv cites. Fix:
   "`zips.txt` (all 78 zips; sources.csv cites 43 of them)", and in
   section 5 "the 43 are those that `sources.csv` cites".
b. ADR-043.md:177, "(smallest download, named SAP)", and
   phmpt-assess.md:387, "(named SAP, smallest download, 0.29 GB)". The
   report's own table (line 262) gives C4591001 s6 at 0.26 GB in one zip,
   and HEAD confirms 0.26 against 0.29. Fix: "a small download (0.29
   GB)", or "the smallest download of the cuts with a named SAP" if that
   was meant (2.3 does not match s6's documents, so say that too).
c. phmpt-assess.md:34-35, "SAPs and CSRs are listed for all four
   studies". Section 2.3 (lines 279-280) says P201 and P301 have "no file
   named SAP" and that 16.1.9 holds one is "not confirmed", and so does
   section 6 (lines 642-644). Fix: "CSRs are listed for all four studies;
   SAPs by name for BNT162-01 and C4591001, and for P201 and P301
   probably in appendix 16.1.9 (not confirmed)".

### F4. Decision 5 builds ADLB, which the standard cannot build, and leaves five datasets out

ADR-043.md:90-93; phmpt-assess.md:409-410 and 311-314. "Built: the
datasets whose families the catalog has (ADSL, ADAE, ADVS, ADLB, more as
the catalog grows)." The house open-default@3 has ADaM parent specs for
ADSL, ADAE and ADVS only (houses/open-default@3/adam/: adae, adsl, advs,
advs-without-visitdy); no entry or template of catalog@3 is about
laboratory data (its BDS entries cite yamaa's ADLB benchmarks as
sources, nothing more); ADR-042's draft builds ADSL, ADAE and ADVS and
lists ADLB among what "no entry covers" (its decision 10, row "Generic,
other"). And five datasets of the cut, ADCM, ADMH, ADEX, ADDV and
ADSLSF, are in neither list of decision 5, so nothing records them as
gaps.

Fix: "Built: ADSL, ADAE and ADVS, the datasets the house has parent specs
for, more as the standard grows. Not built, recorded as gaps in
standard/BACKLOG.yaml: ADLB, ADCM, ADMH, ADEX, ADDV, ADSLSF, ADAR,
ADARP7D, ADARSUM, ADIS, ADMB, ADCOV." The same in report 3.3, item 5,
and 2.4.

### F5. Who may not read BNT162-01: decision 6 is narrower than PLAN.md 6.1 and ADR-041

ADR-043.md:107-109, "Nobody working on the reader, the catalog or the
notes reads its documents, defines, Pilot 7's BNT162-01 specs or study
page, until its exam." PLAN.md:516-517, point C's text: "nobody reads it
before its exam"; ADR-041 decision 3 on track/exam: nobody reads its
documents before then, "for a note or for anything else". Under decision
6 a person outside those three groups may read the SAP before the exam,
for example to make the exam's gold; under PLAN.md and ADR-041 nobody
may. The decision does not say when or by whom the gold of the reading
test is made, which is the case that tells the two readings apart.

Fix: decision 6 says "Nobody reads ..., for any purpose, until its exam
(PLAN.md 6.1; ADR-041, decision 3)" and adds one sentence on the exam's
gold: made at the exam, after the reader's first run, or left to the
exam's work package to propose to the owner.

### N1. The disk estimate of 3.4 gives two upper bounds

phmpt-assess.md:424, "about 0.5 GB (0.3 to 1 GB)". Its own reasoning
gives 0.28 GB of ADaM and 0.15 to 0.3 GB of SDTM, 0.43 to 0.59 GB, and
line 432 says "at most about 0.6 GB". Fix: "(0.4 to 0.6 GB)", or say
where 1 GB comes from. Line 434 and ADR-043.md:99, "with no margin":
7.6 GB against 8 GB leaves 0.4 GB; "with 0.4 GB to spare" says it. The
rest of the arithmetic holds: 42.2 + 6.1 + 14.0 + 8.1 = 70.4 MB; 41 MB of
documents; 5 + 2.62 = 7.6 GB; 7,349 M cells x 10.6 bytes = 78 GB;
14.0 MB / 1.33 M cells = 10.5 bytes (10.6 if the inputs were rounded).

### N2. `ci_fetchable: false` and what the flag means

third_party/sources.yaml (header): the flag is "true for a source that
anyone can fetch without accepting terms, logging in or registering;
false otherwise". PHMPT is such a source, as ADR-043.md:81-82 says, so
`false` departs from the file's definition. Of the two reasons, the
second (a cut's zips are gigabytes) is weak under decision 2 (members by
range, about 0.1 GB), and the condition of line 84, "until the owner has
looked at decision 1", was met when point A was approved. Fix: keep the
reason that stands (the status for reuse), say what turns the flag
`true` (a later decision of the owner), and let point B's work package
widen the header of sources.yaml so that `false` also covers unclear
terms.

### N3. Cross-references that moved during the day

- ADR-043.md:11-13: ADR-041 on track/exam (`3907340`) now names all four
  IDs and cites ADR-043; "decision 7 below names the other three IDs" is
  history.
- ADR-042 is committed on track/pvkit (`8afa911`). The report's "no
  commit beyond main" (line 345) and "ADR-042 is not yet committed" (line
  648) describe the time of writing, which the report's preface admits.
  The tier's letter is not settled there: its ADR says R, its code says D
  (`kit.TIERS` is A, B, C, D; reproduce.py line 4, "A kit of tier D").
  ADR-043 rightly names no letter; the report's line 352 can go.
- PLAN.md:516 cites ADR-042, which is not on main. If phmpt merges before
  pvkit, main's PLAN.md and ADR-043 cite a record main does not hold:
  merge after pvkit, or the base session accepts the forward reference.

### N4. PLAN.md 6.1: the row of tier C and the word "SAPs"

PLAN.md:506 still gives tier C as CDISCPILOT01, "one study"; beside the
new paragraph the row reads stale. The paragraph's "SAPs" (line 514)
holds by name for two of the four trials (F3c). Both are owner-approved
text; an amendment is the owner's, and the merge does not need one.

### N5. Report 1.4 reads more into DOJ's guidance than 1.2 does

phmpt-assess.md:161-163: "short quotation for comment and research is
the case DOJ's guidance calls fair use for an agency". As 1.2 quotes it
(and as the search summary gives it), the guidance calls the agency's
release under the FOIA a defensible fair use; it says nothing of short
quotation. Fix: "DOJ's guidance speaks of the agency's release; a short
quotation by us would rest on a fair use of its own, which no source here
settles."

### N6. A script in a browser page on phmpt.org

Section 4.2 (line 487) shows a loop of `fetch(p)` over eight paths, run
in the browser on phmpt.org in a page that had passed the check; 4.4 and
4.7 do not say how the listing tables were read. Decision 2
(ADR-043.md:62-64) says "no script reads phmpt.org". Same-origin requests
from a page that passed the check do not get around it, but the sentence
reads as if they were excluded too. Fix: decision 2 says it binds our
clients (the fetch never requests phmpt.org), and 4.2 says that the eight
requests came from a page script, run once by hand.

### N7. Decision 1 and what a reproduction kit writes besides its records

Under ADR-042's draft, gold/exceptions.yaml holds row conditions and
`relabel` maps of the reference's values, and the comparison's problem
lines print up to three row keys (`_keys_text` in
src/specfirst/reproduce.py on track/pvkit; for ADSL the key is USUBJID)
into the gate log, which is committed. Decision 1 forbids subject
identifiers and lists what may be committed without naming exceptions
or logs. No fix here: the kit's work package masks keys in its output
and says, citing decision 1, which values of the reference its exceptions
may hold.

### N8. The second pin of Pilot 7 brings BNT162-01's specs into the cache

Decision 8 pins Pilot 7 at 99050b9 for `phmpt/`; a clone at that commit
holds BNT162-01's specs and study page (`phmpt/` and `docs/phmpt/`),
which decision 6 forbids reading, and any search over the cache reaches
them. Fix: decision 8 says the fetch leaves BNT162-01's files out (a
sparse checkout or a filter), or that sessions are told; the work package
of point B decides.

## Verdict

not signed: fix F1 to F5. What could be checked without phmpt.org holds:
the 78 objects and their headers, the 43 zips and their sums by cut, every
column of the output in 4.5 and the columns of the 2.2 table taken from
it, the Pilot 7 licence and notice quotes and tree counts, the eCFR quote,
and the PLAN.md paragraph is point C word for word. But two decisions
cannot be carried out as written (F1, F2), one contradicts the house and
ADR-042 (F4), one is narrower than the PLAN.md text it brings (F5), and
three facts are wrong (F3). The signature, when given, covers the text of
the three files, not a gate: the change is docs only.

## Pass 2 (849b180)

Reviewer: the reviewer of pass 1, continued, 2026-12-08. Subject: `git
diff 828b474 849b180` on `track/phmpt` (one commit; 4 files, 489
insertions, 50 deletions: ADR-043.md, phmpt-assess.md, this file as pass
1 left it, and the new docs/state/phmpt.md). PLAN.md is not changed. File
and line numbers in this section are those of `849b180`. Pass 1 above is
as it was written.

### What I checked

Read: the diff in full; ADR-043.md in full again; docs/state/phmpt.md in
full; each changed passage of the report with its context; on
`origin/track/exam` (now `2bd611d`), ADR-041's list of studies, N4 of
docs/reports/exam-1.review.md and the names `STUDIES` and
`STUDY_SOURCES` of src/specfirst/harness/provenance.py; the heavy-lock
slots on `origin/track/ops`. Nothing was requested from the network in
this pass, and nothing of BNT162-01 was opened.

```text
$ git rev-parse --short HEAD; git status --short
849b180; clean before this section was added
$ git diff --stat 828b474 849b180
4 files changed, 489 insertions(+), 50 deletions(-); PLAN.md not among them
$ each of the 4 blobs at 849b180: CR bytes, bytes above 0x7F, last byte
cr 0, high 0, ends with LF (all four)
$ the added lines against a pattern of an address or a user path
no match
$ git show 849b180:docs/reports/phmpt-assess.review.md | cmp - <pass 1 file>
identical
$ PLAN.md:513-517 against ADR-043.md:206-210 ("> " dropped), blanks collapsed
identical; PLAN.md unchanged since 828b474
$ git show origin/track/exam:docs/decisions/ADR-041.md | grep -n -i "phmpt|bnt162"
107-112: the four IDs, tier C, ADR-043; bnt162-01 reserved for its exam
$ git show origin/track/exam:src/specfirst/harness/provenance.py | grep -n STUDY_SOURCES
84:STUDY_SOURCES = {"p6": "cdiscpilot01", "p7": "cdiscpilot01"}
$ git grep -n heavy.1.lock <branch> -- CLAUDE.md docs
origin/track/ops: CLAUDE.md, docs/decisions/ADR-034.md:250,
docs/state/base.md:87; origin/main: none
```

### The points of pass 1

- F1: fixed, by option (b). ADR-043.md:102-107 names the conflict
  (`quote` of decision-record.v1 against decision 1) and leaves the form
  to point B's work package, which proposes it to the owner before it
  writes a record; the status (lines 15-19), the Consequences (lines
  159-164) and docs/state/phmpt.md, item 2, say the same. Decision 1 and
  point A are unchanged, as option (b) allows.
- F2: fixed. The status (lines 15-19), the Consequences (lines 159-164)
  and the state file (item 2) name the rows of PLAN.md appendix A, the
  test that holds sources.yaml to them, and an entry for a source that
  is not a git repository, all proposed to the owner before the pin.
- F3: fixed. (a) phmpt-assess.md:205-206 and 623-625 give zips.txt all
  78 and the 43 as those sources.csv cites, which is what pass 1 counted.
  (b) ADR-043.md:213-214 and phmpt-assess.md:393, "a small download of
  0.29 GB". (c) phmpt-assess.md:34-36 and ADR-043.md:35-37: CSRs for all
  four, SAPs by name for two, 16.1.9 not confirmed for the other two.
- F4: fixed. ADR-043.md:107-111 builds ADSL, ADAE and ADVS and records
  the twelve others (counted: 3 + 12 = 15, the cut's datasets); the
  Consequences (line 157) and phmpt-assess.md:318-320 and 415-418 agree.
- F5: fixed. ADR-043.md:124-128: "for any purpose", with PLAN.md 6.1 and
  ADR-041 decision 3 cited, and the exam's gold made at the exam, its how
  and by whom left to the exam's work package and the owner. The state
  file's "Held out" agrees.
- N1, N2, N5, N7 and N8: taken as proposed (phmpt-assess.md:432 and 442,
  ADR-043.md:117; ADR-043.md:90-96; phmpt-assess.md:163-166;
  ADR-043.md:165-170; ADR-043.md:147-151).
- N3: the status now says ADR-041 takes the four IDs (verified on
  `2bd611d`, lines 107-112); the report's 3.1 and section 6 date the
  ADR-042 statements. PLAN.md:516 still cites ADR-042, which is not on
  main: the merge order is the base session's, as pass 1 said.
- N4: left to the owner through docs/state/phmpt.md ("Open with the
  owner"), as pass 1 allowed.
- N6: decision 2 now binds our clients (ADR-043.md:70-73); 4.2 names the
  page script. The fix added a clause that is not true (F6b below).

### New in this commit

#### F6. Three statements the fixes made untrue

a. phmpt-assess.md:7, "The text below is the assessment as it was
   written before that approval." Since `849b180` it is not: sections 1.4,
   1.5, 2.4, 3.1, 3.2, 3.3, 3.4, 4.2, 5 and 6 and the summary were
   changed after the approval, by this review. ADR-043's status (lines
   20-22) says so for the ADR; the report does not. Fix: "... before that
   approval, with the corrections of the review's pass 1
   (docs/reports/phmpt-assess.review.md, F3, F4, N1, N3, N5, N6)."
b. phmpt-assess.md:493-495: "a page script run once by hand (same origin;
   no client of ours requested phmpt.org)". The same sentence says that
   a script, run by this session in its browser, requested eight paths of
   phmpt.org; on a plain reading the clause denies what the sentence
   reports. Fix: drop "; no client of ours requested phmpt.org", or write
   "no program of specfirst requested phmpt.org".
c. docs/state/phmpt.md:21-22: "What this track has read of it: the file
   list (member names and sizes) only." The report says more was read
   about BNT162-01: Pilot 7's overview and analysis-set pages, for its
   counts and the AAGE redaction (phmpt-assess.md:395-397, and the
   numbers at 239-240 and 299-300), and the document listings by file
   name (284). A held-out study's record of what was read must be
   complete. Fix: "the file list (member and document names and sizes),
   and Pilot 7's overview and analysis-set pages for its counts and the
   AAGE redaction (report 3.2); not its study page, documents, defines or
   specs".

#### N9. Two small points of form

- phmpt-assess.md:206 is now 110 characters long; the paragraph was not
  wrapped again.
- docs/state/phmpt.md lists phmpt-assess under "Passed" with this review
  named; that holds once the review is signed.

### Verdict

not signed: fix F6. F1 to F5 are closed, and what pass 1 noted is taken
or left to its owner. The commit adds three statements that the
repository itself contradicts: the report's preface, a clause of its 4.2
and the state file's account of what was read of the held-out study.
Each fix is a few words. The signature, when given, covers the text of
the four files, not a gate: the change is docs only.

## Pass 3 (ceb0901)

Reviewer: the reviewer of passes 1 and 2, continued, 2026-12-08.
Subject: `git diff 849b180 ceb0901` on `track/phmpt` (one commit; 3
files: phmpt-assess.md, docs/state/phmpt.md, and this file with pass 2 as
written). PLAN.md and docs/decisions/ are not changed. File and line
numbers in this section are those of `ceb0901`. Passes 1 and 2 above are
as they were written.

### What I checked

Read: the diff in full, and the changed passages with their context.
Nothing was requested from the network, and nothing of BNT162-01 was
opened.

```text
$ git rev-parse --short HEAD; git status --short
ceb0901; clean before this section was added
$ git diff --stat 849b180 ceb0901
3 files changed, 134 insertions(+), 7 deletions(-)
$ git diff --quiet 849b180 ceb0901 -- PLAN.md docs/decisions
no change
$ each of the 3 blobs at ceb0901: CR bytes, bytes above 0x7F, last byte
cr 0, high 0, ends with LF (all three)
$ the added lines: an address or a user path; lines over 80 characters
none; none
$ git show ceb0901:docs/reports/phmpt-assess.review.md | cmp - <pass 2 file>
identical
```

### The points of pass 2

- F6a: fixed. phmpt-assess.md:7-9 now says the text is as written before
  the approval "with the corrections of the review's pass 1" and names
  F3, F4, N1, N3, N5 and N6, which are the findings whose fixes changed
  the report (the summary, 1.4, 1.5, 2.4, 3.1 to 3.4, 4.2, 5 and 6). The
  later edits of pass 2 (F6b, N9) only reword the corrections of N6 and
  F3a.
- F6b: fixed. phmpt-assess.md:497-498, "no program of specfirst requested
  phmpt.org", no longer denies the page script the sentence reports.
- F6c: fixed. docs/state/phmpt.md:21-25 lists what was read of BNT162-01
  (the file list, the document listings by name, Pilot 7's overview and
  analysis-set pages for its counts and the AAGE redaction) and what was
  not (its study page, documents, defines, data and specs), in agreement
  with the report.
- N9: the bullet of phmpt-assess.md:205-212 is wrapped again. The state
  file keeps phmpt-assess under "Passed" until the merge, which follows
  this signature: that holds.

### Still open

Nothing that must be fixed before the merge. One note:

#### N10. The state file's section numbers

docs/state/phmpt.md:22 cites the report's 2.2, 2.3 and 3.2 for what was
read of BNT162-01; its module 5 counts stand in 2.1 (line 242) and the
AAGE cells in 2.4 (line 302) as well. The list of what was read is
complete; only the pointer is short. "2.1 to 2.4 and 3.2" would say it.

### Verdict

signed. F1 to F6 are fixed; the PLAN.md paragraph is still point C of
ADR-043 word for word; what is left (N3's merge order, N4 with the owner,
N10) needs no change before the merge. The signature covers the text of
ADR-043.md, phmpt-assess.md, docs/state/phmpt.md and the PLAN.md
paragraph at `ceb0901`, not a gate: the change is docs only.
