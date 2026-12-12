# phmpt-1 A reproduction kit on mRNA-1273-P201 Day 57: independent review, pass 1

- Reviewer: an independent agent with a fresh context (rule R7). I wrote
  none of phmpt-1 and took no part in its sessions.
- Date: 2026-12-11.
- Commit reviewed: `faff084` on track/phmpt (the checkout at it, clean).
  The change is `git diff cf80a27...faff084` and
  `git log --no-merges 37d4aeb..faff084`, with the six merges of main
  (`308f777`, `a365922`, `d80fdf8`, `ba7fa23`, `e24497f`, `faff084`).
- The report reviewed: the draft of the report (the text to be
  committed); `docs/reports/phmpt-1.md` at `faff084` was read as the
  older text. The gate's outputs: the kept log of ba7fa23 (its
  `clone/gate.log`, `clone/phmpt.xml` and `clean-clone.log`);
  `build/gates/phmpt-1/` of the checkout was still that run, byte for
  byte, when read.

## Files read

- CLAUDE.md; docs/decisions/ADR-042.md (decisions 5 to 12), ADR-043.md,
  ADR-047.md (whole); docs/state/phmpt.md; docs/reports/phmpt-1.md; the
  draft of the report; docs/reports/real-6.review.md (for the form).
- src/specfirst/reproduce.py (whole); fetch.py (the source of zips,
  L1-L448); kit.py (the diff, parse_kit, pin_problems, lock,
  tracked_data_problems); xpt.py (whole); the diffs of sources.py,
  gates.py and compile/backlog.py; score/candidate.py L210-L240 and
  L470-L512 (the failure messages).
- kits/mrna-1273-p201-d57/kit.yaml, README.md, gold/decisions/p201.jsonl
  (all 30 records), gold/exceptions.yaml (all 51 entries);
  standard/BACKLOG.yaml (the 17 records `ph.*` and the 12 dataset
  records); the catalog@3 entries the gold names (ae.teae.no_start,
  bds.baseline.rule, demo.baseline.record, demo.age.groups,
  bds.timepoint.handling, bds.unscheduled.use, bds.window.table,
  bds.window.tiebreak, trt.end.source).
- third_party/sources.yaml, third_party/SOURCES.md, PLAN.md appendix A,
  CHANGELOG.md (the diffs).
- tests/phmpt/test_reproduce_phmpt.py (whole); the changed parts of
  tests/unit/test_reproduce_mask.py, test_reproduce_participants.py,
  test_fetch_zips.py, test_fetch.py, test_xpt.py, test_sources.py and
  test_reproduce.py.
- The sponsor programs the kit names as documents of kind `sponsor`
  (3819344-3819357-ad.txt, 3819212-3819221-a10.txt,
  3819222-3819230-a20.txt, 3819306-3819316-a20.txt,
  3819489-3819494-mad.txt) and the macro file 3819327-3819335-ada.txt:
  the lines each gold record and each exception cites, and the lines
  around them. Below, "ad", "mad" and "ada" are the files of those
  endings, "ADAE" and "ADVS" with a line number are the programs
  3819222-3819230-a20.txt and 3819306-3819316-a20.txt, and a bare line
  number in an ADVS entry is of the ADVS program.
- The kit's XPT tables (DM, DS, EX, SV, VS, AE; the sponsor's ADSL, ADAE
  and ADVS) and our build's tables, by script only, printing counts.
- build/reproduce/mrna-1273-p201-d57/report.txt and report.json.

## Method

- Git: Windows git on the checkout, read only. Python: only under WSL,
  from scripts kept outside the checkout whose first line enters the
  checkout and sources scripts/env.sh, niced; no package installed.
- The programs and the tables were read by script from the fetch cache
  (read only; the same bytes as the assembled kit, each member pinned by
  SHA-256 in kit.yaml); the identifier scan of question 4 read DM and the
  sponsor's ADSL of the assembled kit. Every script printed counts,
  masked keys or program lines. Before printing program lines I checked
  that the five cited programs hold none of DM's subject identifiers or
  sites (0 hits).
- Run: single files of tests/unit only (question 9). Not run: a gate,
  `make test`, `specfirst reproduce`, tests/phmpt, tests/reproduce,
  tests/pilot. Nothing was fetched; no web request was made.
- Not reviewed in this pass: the markers `@@VERDICT`, `@@REVIEW`,
  `@@GATEF`, `@@RUNSF`, `@@LIGHTF`, `@@TOUCHEDF`, `@@A5F` and
  `@@NLESSONS` of the draft of the report and the runs on `faff084`
  they stand for (F11).

## The merges

- For every file only one side changed, each merge's result equals that
  side. `a365922`, `d80fdf8`, `ba7fa23` and `e24497f` equal git's own
  `git merge-tree --write-tree` of their parents.
- `308f777` differs from merge-tree only in CHANGELOG.md, where both
  sides' lines are kept, ADR-045 then ADR-047 (CHANGELOG.md:117-118).
  Right.
- `faff084` differs from merge-tree only by the four conflict-marker
  lines in src/specfirst/kit.py:

      $ git merge-tree --write-tree --name-only e24497f cf80a27 | head -2
      a06676825f92ce31b625d3fb6bad979ccae2c4ac
      src/specfirst/kit.py
      $ git diff a06676825f92ce31b625d3fb6bad979ccae2c4ac faff084 --stat
       src/specfirst/kit.py | 4 ----
       1 file changed, 4 deletions(-)

  The call that makes the `Kit` (kit.py:500-511) passes read-1b's
  `features` and phmpt-1's `mask` and `keys`, all by keyword, and each
  field has a default (kit.py:146-162); there is
  no positional `Kit(` call. Parsed after the merge: cdiscpilot01 has
  its 10 features and 10 variants, mrna-1273-p201-d57 its mask
  `[USUBJID]` and the keys of ADVS, pharmaverse-generic neither.
  `tests/unit/test_kit.py` 42 passed, `tests/unit/test_outputid.py` 31
  passed. In gates.py the key of `ctx.made` became `reproduce <kit>`,
  which nothing else reads. `read_folder` now skips nested paths; no
  file of pharmaverse-generic is nested, so real-6's kit reads the same.
  Nothing of read-1b or of phmpt-1 behaves differently than on either
  side. The resolution is right (one tree id in the report is not
  reproducible: F6).

## Answers to the questions

1. Exceptions. I read the cited lines of every entry against the
   program; class, cause and backlog record agree except ADAE's TRTA
   (F1).
   - `input`, ADAE[0] (exceptions.yaml:60-69): the 84 rows only ours
     has are of 44 subjects, all in the sponsor's ADSL, all of AECAT
     REACTOGENICITY (AE holds 153 such records, the reference keeps 69),
     none with a missing AETERM. The program's filters of AE rows are
     ADAE L107 (a missing AETERM, or REMOVEFL Y, which comes from SUPPAE
     by the macro `%revsupp`, L64-L72), `%mergeadsl` (mad L74-L78,
     `if a & b`, ADSL subjects: all 44 are) and `%trta` (mad L209-L211,
     `if a`). So the only released line that can drop them is REMOVEFL
     of SUPPAE, which the kit does not hold: the class as the file
     defines it (exceptions.yaml:32-33, "the program read an input the
     kit does not hold") is right, and the comment says what the kit can
     show. The draft says more (F2).
   - `input`, ADVS[3] (exceptions.yaml:288-296): 96 rows of 12 subjects
     in ADSL (ours has 128 rows of the visit; the other 32, of 4
     subjects outside ADSL, fall under ADVS[0]); VSCAT and VSSTAT are
     blank; all 96 are dated before the subject's informed consent, and
     they are the only VS records of the kinds the program keeps, of
     ADSL subjects, dated before it; the sponsor's ADVS has 0 records of
     the visit. No released line drops them: ADVS L133-L134 drop
     only REACTOGENICITY and NOT DONE; L139-L141 keep ADSL subjects;
     `%mergeadsl` `if a & b`; `%trta` `if a`; `%ADaM_Dataset_Update`
     (ada L196-L198) `if a`. The program reads its VS and SUPPVS through
     `%revsupp` (ADVS L121-L128), a macro that is not among the
     released programs; the comment's "no line of the program" holds for
     the released lines only (F2).
   - Other classes (sample of each, and most entries): ADSL[0]
     enrolled subjects (ad L332-L333) catalog_gap; ADVS[1], [2]
     (L130-L135, `ph.vs-records-left-out`); ADVS[6] AVISIT form; ADVS[8]
     AVISITN relabel {1: 0} (L26-L38, L309, L322); ADVS[9], [10]
     unscheduled (L312-L341, L366-L379); ADVS[14] to [16] BASE and
     CHG; ADAE[9], ADSL[12], ADVS[24] not_in_reference: each cause is
     the program's, each class fits, each backlog reason says the rule
     of the cited lines. The ADAE[1] cause does not (F1).
2. Gold records. Each of the 30 records' quotes is one to three names
   that stand in the cited lines (read line by line; the record check
   also holds it). Default evidence holds: EXSTDTC and EXENDTC are of
   length 16 on all 1187 records each, so nothing is completed; the last
   EXENDTC date equals RFXENDTC for 600 of 600 subjects with an end;
   RACEGR1 is not in the reference (demo.race.pooling);
   bds.window.tiebreak matches L371-L379. Three stated records rest on
   lines that state only part of the program's rule (F5).
3. Can the check be satisfied without an explanation? Not by phmpt-1's
   changes: `pin: column` pins more than the share, never less; it is
   accepted only for `cells` or a `rows` entry of rows built; H6 and H9
   hold both directions. The proofs are those real-6's review signed.
   The participant checks have gaps the draft half states (F3).
4. Participants. The mask is the rank among the sorted union of the
   column's values over all six tables (reproduce.py:538-544, called
   with both sides at reproduce.py:1142); test_reproduce_mask.py holds
   it (16 passed). The scan read DM's and ADSL's identifiers (distinct:
   USUBJID 1090, SUBJID 1090, SITEID 8, INVNAM 6, RANDNUM 600) and
   counted hits per file in build/gates/phmpt-1/ and its clone/, the
   kept log of ba7fa23, build/reproduce/mrna-1273-p201-d57/, the old
   report, the draft of the report, the draft of the state and the 27
   changed files: USUBJID, SUBJID, SITEID and INVNAM 0 hits in every
   file; the RANDNUM hits are 4-digit numbers of other meaning (line
   numbers, counts, hex digests). No ISO date in a log or report equals
   a date of DM or ADSL; the only such dates are two planted test lines
   (F10). report.json holds names, counts and digests only. The only
   lines naming rows by key are H1's two masked keys (F12). Every
   pinned share spans at least 12 subjects (F3).
5. Plants. H1 to H9 each assert the problem they claim
   (test_reproduce_phmpt.py:137-251): H6 refuses a share pin of 2
   values; H9 changes ours in one of the two cells of ADAE's TRTA and
   asserts "our values in its 385 cells are not those pinned"
   (L199-L213), as the base session asked. `ours-stated` holds 16
   statements (L282-L336) but not the comments of four pinned entries
   (F4).
6. The fetch. Each zip is checked by a HEAD for status 200, size and
   ETag before any range (fetch.py:313-326, 390-393); each range is
   asked with If-Match, and 412 fails (fetch.py:245-273); each member is
   read to its end through zipfile, which checks its CRC-32
   (fetch.py:334-351), written as `.part` then renamed, then held to its
   SHA-256 (fetch.py:400-405); `--verify` asks nothing of the web and
   refuses a file no kit names (fetch.py:367-381). A changed object
   fails with the base's words (fetch.py:309-310) but the words miss a
   step (F7). All 44 `from:` names of kit.yaml name a member of
   mRNA-1273-P201 Day 57 (6 in md-production-040125.zip, 38 in
   md-production-050125.zip); nothing of BNT162-01 or another trial is
   written to the cache. The reader reads more bytes than the members
   (F8). The zips' pin recomputed equals kit.yaml and SOURCES.md.
   test_fetch_zips.py 37 passed, test_sources.py 20, test_fetch.py 14.
   No unit test runs `UrlHttp` (F9).
7. Domain points SME-86 to SME-90. Each option is an alternative of the
   catalog entry it names, or the backlog record; each recommendation is
   the stated or default record; the sources stand in the cited lines.
   The counts agree with each other and with the report: SME-86
   4800 - 607 = 4193 baselines of Visit 1 Day 1 PRE-DOSE, ours equal to
   the sponsor's; SME-87 "none of the 109" holds by `ours-stated` and
   the cells proof; SME-88's groups include rows only ours has, as the
   draft says; SME-89 600/600/600; SME-90 9038 = 4800 + 45 + 4193 in
   ADVS and 2 in ADAE. `sme_numbers` counts what its labels say
   (test_reproduce_phmpt.py:338-400); it prints and asserts nothing,
   which the draft does not claim otherwise. SME-90's option B
   misstates ADAE's rule (F1); SME-86's prose claims a little more than
   its count (F13).
8. Tracked files. The 27 changed files and the draft of the report hold
   no non-ASCII byte, no CR, no Windows user path, no e-mail address,
   no key or token; the commit messages are clean. kit.py's
   `tracked_data_problems` refuses a committed `.xpt`; the kit folder
   holds only kit.yaml, README.md and its two gold files. Claims the
   code or outputs do not show: F2, F4, F6, F7, F8, F11.
9. Reruns. Of docs/reports/phmpt-1.md, commands 01, 03 to 15, 02 (the
   `python -c` on gold/exceptions.yaml: 51 entries, 19 with `pin`, 45
   digests), 19 to 21 and 27 give the output shown; 16, 17, 18 and 30
   differ only as expected for the older text (timings, commit, clone
   name, 2502/101 against 2536/106 tests). Of the draft of the report,
   every read-only command gives the output shown except the merge-tree
   (F6); its grep of the planted defects equals the kept log of
   ba7fa23. Unit tests, niced, one file each:

       tests/unit/test_reproduce_mask.py          16 passed in 2.71s
       tests/unit/test_reproduce_participants.py  26 passed in 5.37s
       tests/unit/test_kit.py 42 passed; test_outputid.py 31 passed
       tests/unit/test_fetch_zips.py 37 passed; test_sources.py 20
       passed; test_fetch.py 14 passed

## Findings

### F1. ADAE's TRTA: the program's rule is the dose the event refers to, not the dose it follows (not blocking)

Evidence: `%trta` takes the dose from a variable MDOSREF where the
dataset has one (mad L196-L204, L217-L219); only without one does it
compare the analysis datetime with the doses (mad L220ff). ADAE sets
MDOSREF from AEREFID, the dose an event is recorded against (ADAE
L172-L173), then calls `%trta` (ADAE L336). In the reference, AEREFID
names a dose on 299 of 301 records; MDOSREF and TRTA are blank on the
same 2 records, which are the 2 records of TRTEMFL blank. The cells and
the class are right on this data, but the text is not the program's
rule for ADAE: exceptions.yaml:70-74 ("the dose an event follows ...
(the macro trta)"), standard/BACKLOG.yaml:527 (`ph.trta-by-dose`, "the
dose a record follows") and 531 (`ph.dose-reference`), ADR-047.md:200-203
(SME-90) and the draft of the report, SME-90 option B (L365-L366). For
ADVS the text is right: ADVS sets MDOSREF by time (ADVS L191-L202).
Fix: say in the ADAE entry and in both backlog records that ADAE's TRTA
is the treatment of the dose AEREFID names (missing where it names
none), ADVS's that of the dose a record follows; give SME-90 the same
two rules and the source 3819222-3819230-a20.txt L172-L173, and tell
the base session so docs/state/sme-review.md carries the corrected
option B.

### F2. The class `input`: the draft says more than the kit shows (not blocking)

Evidence: the draft of the report, L153-L155: ours holds 84 records
"every one of category REACTOGENICITY with SUPPAE REMOVEFL"; the kit
holds no SUPPAE, so REMOVEFL Y on these 84 is an inference from ADAE
L107, not a fact the kit shows (exceptions.yaml:60-64 says it rightly).
The draft's "What the checks do not cover" (L694-L697) says `input`
means the reference "was made from other input than the release's
SDTM"; exceptions.yaml:32-33 defines it as an input the kit does not
hold, and whether SUPPAE and SUPPVS are members of the release is not
stated anywhere (ADR-047 does not name them). For ADVS[3] the drop must
be inside `%revsupp` (ADVS L121-L128) or in the program's own VS; that
macro is not released.
Fix: in the draft, "84 records more, of category REACTOGENICITY, that
the program drops by REMOVEFL of SUPPAE (3819222-3819230-a20.txt
L64-L72, L107), which the kit does not hold"; define `input` in "What the checks do not cover" as
exceptions.yaml does, and say whether SUPPAE and SUPPVS are in the
release (if they are, a later kit can fetch them). In ADVS[3]'s
comment, "no released line ... (it reads VS and SUPPVS by the macro
`%revsupp`, L121-L128, which is not released)".

### F3. The participant checks have gaps beyond the one the draft states (not blocking)

Evidence: `participant_problems` (reproduce.py:861-886) tests the
conditions and `absent`, and pins of fewer than 10 values. It does not
read a relabel's `map`: a date or an identifier as a map key passes.
Its date test (`_DATE`, reproduce.py:858) looks for `NNNN-NN` in a str
value; a `matches` with another separator (a dot for the hyphen) holds a
date and passes. FEWEST_PINNED counts values (cells or rows), not
participants: ten rows of one subject pass. A build failure is raised
unmasked (reproduce.py:1065; its messages, score/candidate.py, hold no
value, so nothing leaks today). The draft (L700-L703) states only that
a controlled term one participant holds passes, and that the review
reads the exceptions for it. I did: one of the two values of ADSL's
DCSREAS map (exceptions.yaml:189-194) is held by a single subject of
600; it is a controlled term with no key, date or count, and singles
out no one. Every pinned share spans at least 12 subjects (ADAE[0] 84
rows of 44; ADVS[3] 96 of 12; VSALL 51 of 32; unscheduled ANL01FL 60 of
12, AVISIT 109 of 22; ITTFL N 1615 of 211; Screening 4845 of 600; Visit
1 Day 1 PRE-DOSE 4193 of 599).
Fix: test a relabel's map keys and values like a condition's values;
refuse a `matches` pattern that could match a date (a year 19NN or
20NN, or digit groups of 4-2-2 with any separator); count the distinct
masked subjects of a pinned share as well as its values; mask the text
of a build failure. Each with a plant in
tests/unit/test_reproduce_participants.py. The draft's sentence at
L700-L703 then names what remains (a value one participant holds,
read by the review).

### F4. `ours-stated` does not hold every pinned entry's comment; the draft says it does (not blocking)

Evidence: the claims of test_reproduce_phmpt.py:282-336 cover ADAE[0],
[1], ADSL[0], [1], [3], ADVS[1] to [7], [9], [10], [14] to [16], [24].
They do not hold the comments of the pinned entries ADSL[12] (the race
group not pooled, TRTEDT from the last end of exposure, ARMCD and
RFSTDTC from DM), ADAE[9], ADVS[0] (ITTFL N: the subjects ADSL leaves
out) and of ADVS[24] beyond DTYPE. The draft says "a test holds what
the entries' comments say they are" (L41-L42) and "the test
`ours-stated` holds each statement on the rows it names" (L210-L212).
Fix: add the four claims (ADVS[0]: ITTFL N exactly where the subject is
not in the sponsor's ADSL; ADSL[12]: RACEGR1 equal to RACE, TRTEDT the
last EXENDTC date, ARMCD and RFSTDTC equal to DM's; ADAE[9] and ADVS[24]
what their comments state), or write "holds the comments that state our
values, except ..." in both places.

### F5. Three stated gold records rest on lines that state only part of the program's rule (not blocking)

Evidence: p201.jsonl:12, demo.age.groups `stated_cuts` [18, 55] with
the statement "with one more group below the first", cites ad
L307-L315, where AGEGR1 is set by COHORT, two groups, not by age; equal
on all 600 subjects, filed as a `form` relabel with no backlog record.
p201.jsonl:14, demo.baseline.record, cites ad L506-L516, but the record
is chosen by SDTM VSBLFL at ad L233-L238; equal on the data.
p201.jsonl:21, bds.timepoint.handling `per_timepoint`, cites ADVS
L378-L379 only, not L286-L287, where baseline crosses time points (that
gap is the entry of ADVS's baseline cells,
`ph.bds-baseline-across-timepoints`). bds.baseline.rule (ADVS L270-L273, time or date, and
PRE-DOSE) and ae.teae.no_start (emergent unless the end precedes the
dose, ADAE L206-L210) are the nearest alternatives, and fair.
Fix: cite the selecting lines too (ad L233-L238; ADVS L286-L287), and
for demo.age.groups either a backlog record (`ph.age-group-by-cohort`)
or one sentence in the entry that the cohorts coincide with the cuts on
this cut; mark these records as the nearest alternative, pending SME
review, like the domain points.

### F6. The draft of the report quotes a tree id that the command does not print (not blocking)

Evidence: the draft, L567-L571: `git merge-tree --write-tree --name-only
e24497f cf80a27 | head -2` shows 809637861017919c6f8a8162e1894d9b9367053a;
run on the checkout it prints a06676825f92ce31b625d3fb6bad979ccae2c4ac
(above). The quoted tree was made with other conflict labels (HEAD);
it differs only in one marker line of kit.py. The diff --stat claim
holds for both.
Fix: replace the id with a06676825f92ce31b625d3fb6bad979ccae2c4ac in
both lines.

### F7. The words of a changed object miss the hand edit of the kit's pin (not blocking)

Evidence: REPIN (fetch.py:309-310; ADR-047.md:228) says "sources.yaml,
then `specfirst kit lock`". `kit.lock` rewrites only the `files:` block
of kit.yaml (kit.py:747-774); `pins.sources.phmpt-p201` keeps the old
`zips_pin` until edited by hand, and pin_problems (kit.py:554-565) then
names the new value.
Fix: "sources.yaml, the kit's `pins.sources` (the value `specfirst kit
assemble` names, kit.py:599), then `specfirst kit lock`", in fetch.py
and ADR-047.

### F8. "Only the two zips' directories and the 44 members were read" overclaims (not blocking)

Evidence: the draft, L73, and docs/reports/phmpt-1.md:77. The reader
wraps the range file in a buffer of RANGE_BLOCK, 256 KiB (fetch.py:42,
394), and its comment says a member is read in blocks of that size
(fetch.py:40-41): each request reads up to 256 KiB, so the bytes after
a member's end (and the directory's surroundings) are read too.
test_fetch_zips.py:164 bounds the bytes read only below the size of the
whole test zip plus one block. Only named members reach the cache.
Fix: "only the directories and the byte ranges of the 44 members, each
read in blocks of 256 KiB, so up to 256 KiB around each; only the 44
members are written".

### F9. The web side of the fetch has no unit test (not blocking, rule R5)

Evidence: `UrlHttp` (fetch.py:227-273) is replaced by a fake in every
test; its 206 check, Content-Range check, length check and 412 are
never made to fail. urllib follows a redirect, and a redirected request
keeps its Range and If-Match headers; a HEAD answered 301 is followed
as a GET. An exception of zlib or EOFError from a damaged member is
not in the tuple at fetch.py:398 and ends in a traceback (the `.part`
is removed).
Fix: a test with a stub opener for each check of `UrlHttp`; refuse a
redirect in `UrlHttp` (a handler that raises), as the row names one
bucket; add `zlib.error` and `EOFError` to the tuple at fetch.py:398.

### F10. Two plants use a date that participants hold (not blocking)

Evidence: the planted date of tests/phmpt/test_reproduce_phmpt.py:222
and tests/unit/test_reproduce_participants.py:177 is held in DM by many
subjects (RFSTDTC 22, RFENDTC 42, RFICDTC 18, RFPENDTC 5). It names no
one and is a test value, but it is the one date of the study in the
tracked files.
Fix: a date outside the study, such as 1999-01-01, in both.

### F11. The draft of the report: blocks to refill and markers to check (not blocking now; pass 2)

Evidence: the gate blocks of the draft outside the markers (the
`ours-stated`, SME and planted-defect greps, L214-L232, L399-L509,
L656-L675) equal the kept log of ba7fa23, including "10 passed in
201.24s (0:03:21)" (L674), but are introduced as the run on the clean
clone of `faff084` (L380-L381). L590 names the kept files `$KEPT`.
Fix: refill every such block from the run on `faff084`; fill `$KEPT`
with a name inside the checkout or with words ("kept outside the
checkout"), never a path outside it; then pass 2 checks the filled
markers and blocks.

### F12. The masked key is a pseudonym anyone with the release can reverse (not blocking)

Evidence: S<n> is the rank of the identifier among the sorted
identifiers of both sides (reproduce.py:538-544), so whoever holds the
public release recovers the identifier from it. Decision 8 is kept: no
identifier stands in the repository. H1's two masked keys are repeated
in the draft's prose (L678) and in the logs.
Fix: one sentence in ADR-047, decision 8 and in the kit's README that
the mask keeps identifiers out of the repository and its logs but does
not anonymize; drop the two keys from the prose at L678 (the log may
keep them).

### F13. Small points (not blocking)

- third_party/SOURCES.md:151, the candidate row of Pilot 7 still names
  "the range reader as the model of the fetch (R2, MIT notice kept)",
  which decision 3 no longer takes. Fix: drop or date the clause.
- The draft, L283: SME-86 says ours has no BASE and no CHG "and have
  them in the program's"; the count (test_reproduce_phmpt.py:363-365)
  tests only the sponsor's BASE; CHG is held by the cells proof of
  ADVS[14]. Fix: "where the program's BASE is set".
- `sponsor_quote_problem` holds a quote to one to three names that
  stand in the lines; a SAS keyword (`if`, `merge`) passes as a name.
  The quotes of p201.jsonl are all dataset or variable names. Fix,
  optional: refuse the SAS keywords.

## Verdict

SIGNED. No finding is blocking. The merges are right, including both
conflicts; the check is not weakened by `pin: column`, the mask or the
participant checks; every exception's proof, class and citation stands
against the programs except the text of ADAE's TRTA (F1); the class
`input` holds: the 84 events are dropped by REMOVEFL of SUPPAE, which
the kit does not hold, and no released line drops the 96 records (F2
names the one unreleased macro); the gold quotes are names in their
lines; the fetch is pinned by size, ETag, CRC-32 and SHA-256 and writes
nothing of other trials; no subject identifier or site stands in any
log, report or tracked file, and no participant's date except the
planted test date of F10, which names no one. F1,
F2 and F4 are text fixes that should go in before the merge to main,
F1 to the base session for SME-90. The signature covers the code, the
kit, the ADR and the draft of the report except its markers and the
gate blocks of F11, which pass 2 reads once the runs on `faff084` are
in.

## Pass 2

- Reviewer: the same independent agent as pass 1 (not a new context),
  checking the fixes of pass 1 and the filled report.
- Date: 2026-12-11.
- Commit read: `71b7efa` (the fix commit `d5973e9`, then the report and
  the state filled from the run on it). The checkout stood at `b69b373`,
  whose merge of main `c1ee7b5` changes none of the files read here
  (`git diff --name-only 71b7efa b69b373`: read-3a's docs, harness,
  gates.py and their tests); that delta is for pass 2b.
- Read: `git diff faff084 d5973e9` (8 files), `git diff d5973e9 71b7efa`
  (the report and the state), docs/reports/phmpt-1.md (whole), the new
  gate log build/gates/phmpt-1/clone/gate.log (clean clone of
  `d5973e9`) and clean-clone.log, build/reproduce/mrna-1273-p201-d57/
  report.txt and report.json, the six new records of
  standard/BACKLOG.yaml, and from the fetch cache by member path ADAE
  L62-L73, L105-L108, L165-L178, ADVS L119-L130, L186-L204, mad
  L190-L263 (ADAE, ADVS, mad as in pass 1).
- Run (niced, one file each): tests/unit/test_reproduce_mask.py 16
  passed, tests/unit/test_fetch_zips.py 37 passed,
  tests/unit/test_reproduce_participants.py 26 passed; the backlog check
  (`specfirst.compile.backlog.problems`): 0 problems. Scripts that print
  counts only, outside the checkout. No gate, `make`, `specfirst
  reproduce`, tests/phmpt, tests/reproduce or tests/pilot; no web
  request; nothing written outside this section.

### 1. The findings of text against their fixes

- F1 fixed. exceptions.yaml:71-76 (ADAE's TRTA), :302-305 (ADVS's),
  BACKLOG.yaml:527 (`ph.trta-by-dose`) and :531-533
  (`ph.dose-reference`), ADR-047.md:202-208 (SME-90) and the report
  L376-L387 and L392-L393 now say: the treatment of the dose MDOSREF
  names; in ADAE the dose AEREFID names, missing where it names none; in
  ADVS the dose a record follows, missing before the first. The program
  says so: ADAE sets MDOSREF only at L172-L173, from AEREFID (L171 is the
  comment; L238, L242 and L297-L298 read it); the macro trta takes a
  column named MDOSREF or ATPTREF where the dataset has one (mad
  L196-L204) and sets `_DOSE` from it (L217-L219), compares dates only
  without one (L220-L234), and gives TRTA the treatment of dose 1 or 2
  from EX (L236-L252); ADVS sets MDOSREF by time (L190-L202). On the two
  events MDOSREF is blank (pass 1's count). Still open, for the base
  session: docs/state/sme-review.md:951-952 carries the old option B
  (P2-6).
- F2 fixed. exceptions.yaml:32-34 defines `input` as the program reading
  an input the kit does not hold (SUPPAE and SUPPVS, through revsupp),
  ADVS[3]'s comment (:290-294) names the macro and says "no line of the
  programs the kit holds", and the report (L161-L163, L811-L817) says
  the same. The calls resolve: ADAE L64-L71 (`ds=AE`, `supp=SUPPAE`),
  ADVS L121-L128 (`ds=VS`, `supp=SUPPVS`). What the release holds rests
  on the report's listing (L849-L899; a note below).
- F4 fixed in the text (report L47-L49, L221-L224, L804-L806), but the
  index ADAE[9] is wrong, and it is pass 1's (P2-1).
- F6 fixed: the report's merge-tree prints
  a06676825f92ce31b625d3fb6bad979ccae2c4ac on the checkout, as shown.
- F7 fixed: fetch.py:309-310, its test (test_fetch_zips.py:201-203, 37
  passed) and ADR-047.md:233-235 name the kit's pins.sources.
- F8 fixed: ADR-047.md:239-242, the kit's README:42-47 and the report
  L81 say the byte ranges are read in blocks of 256 KiB and only the
  members are written; `git grep` finds no other text that says only the
  members were read.
- F12 fixed: ADR-047.md:173-175 and the README:35-38 say the mask does
  not anonymize; the report's prose says "two masked keys" (L792-L793)
  and the keys stand only in the quoted log block (L776).
- F13a fixed: third_party/SOURCES.md:151 cites ADR-047, decision 4, which
  says the range reader is ours (ADR-047.md:103-105).
- F13b fixed: the report L294-L295 says "where the program's BASE is
  set", which is what the count tests.

### 2. The six records for phmpt-2

All six are in standard/BACKLOG.yaml, `layer` code or docs, `status:
waits`, `for: phmpt-2`; the backlog check finds 0 problems. Their
citations resolve: the review's lines L251, L272, L316, L371, L384 and
L417 are the headings of F2, F3, F5, F9, F10 and F13; reproduce.py:861 is
`participant_problems`, :966 `sponsor_quote_problem`; fetch.py:227 is
`UrlHttp`; test_reproduce_participants.py:177 is the planted date;
p201.jsonl:12 is demo.age.groups; ADVS L121-L128 and ADAE L64-L71 are
the calls of revsupp. Each says what its finding says
(`ph.participant-checks` F3, `ph.gold-citations` F5,
`ph.fetch-web-tests` F9, `ph.plant-dates` F10, `ph.quote-keywords` F13c,
`ph.input-members` F2), with two additions proposed below (P2-2, P2-4).

F3's statement that nothing leaks in this kit holds, and pass 2 checked
all of it by script (P2-2 says what pass 1 had covered):

- Every condition of the 51 entries with a value (`equals`, `in`,
  `matches`) selects 10 subjects or more on the side that holds the
  column, except ADAE[1]'s TRTEMFL equal to the empty text: its 2 events
  of 2 subjects. That value is a form, not a value of the subjects, and
  the entry pins the whole column.
- The maps: AGEGR1 300 and 300 subjects, AVISITN 600; DCSREAS 9 and 1.
  The value one subject holds is a controlled term with no key, date or
  count (as pass 1 said).
- Every pinned share spans 12 subjects or more. Exact counts for the
  shares up to 1615 rows (pass 1's list). ADVS[1] has 9562 rows of 600
  subjects and ADVS[6] 29287 rows of 600, counted. ADVS[7], [14], [15]
  and [16] have at least 46, 91, 179 and 144 subjects: their rows (4193,
  8288, 16395, 13241) divided by 92, the most VS records of one subject.
  ADAE[1], ADAE[12], ADSL[12] and ADVS[24] pin whole columns, and
  ADSL[0] has 490 subjects.
- The identifier scan, run again with DM and the sponsor's ADSL read
  from the fetch cache, covered build/gates/phmpt-1/ and its clone/,
  build/reproduce/mrna-1273-p201-d57/, the report, this file, the state
  and the 48 files changed since `cf80a27`. It found USUBJID, SUBJID,
  SITEID and INVNAM 0 times in every file. No date of DM or ADSL appears
  anywhere except in the two planted test lines (F10).

### 3. F11: the filled report

- The report's code blocks hold 40 commands. Of these, 24 only read files
  (grep, sed, head, tail, git). I ran each again on the checkout, and
  every one printed the output shown, line for line. The `python -c` on
  gold/exceptions.yaml prints the two lines shown (51 entries; 19 pin
  ours with 45 digests).
- Not rerun, by rule: the 16 commands that run tests, a gate, `make`,
  `specfirst reproduce`, the `python -c` of repo-1 and std-2c1, the
  listing of the zips (it reads the web), and the two `cmp` with
  `$KEPT`. For those two `cmp`, I compared report.json and report.txt
  with the kept copies of ba7fa23's report: both are the same byte for
  byte. The check "reproduce" in the kept log of ba7fa23 equals
  report.txt (333 lines).
- No `@@` marker is left in the report, the state, ADR-047 or the
  README.
- `$KEPT` is described in words only ("kept in a folder outside the
  checkout", L641-L643); no path is given.
- The gate log is the clean clone of `d5973e9`
  (d5973e98667c51c87d337e845d4819b7dc112122): 10 checks PASS, 2845 unit
  tests passed, 10 plants and `ours-stated` passed in 225.69s.
- The section "Review, pass 1" (L825-L906) is accurate for each finding,
  with three exceptions: P2-1 (the wrong index), P2-3 (the sentence on
  gold/reference) and P2-5 (which commit holds the fixes).

### 4. Findings of pass 2

#### P2-1. ADAE[9] is ADAE[12]: an error of pass 1, copied into the report (not blocking)

Evidence: the pinned `not_in_reference` entry of ADAE is entry 12,
counted from 0 (exceptions.yaml:92-95, `[TRTP, ITTFL, TRTSDT, TRTEDT, AENDY,
AOCCFL, AOCCSFL, AOCCPFL]`, with `ours`). Entry 9 is `[ASTAGE, ASTAGEN,
MDOSREF, MRDSTDY, MRDENDY, D28FL]`, a `catalog_gap` of kind `not_built`,
with no pin. Pass 1 wrote ADAE[9] in its answer 1 and in F4 (L140, L306,
L312 above), and the report has it at L48, L223 and L805.
Fix: ADAE[12] in those three lines of the report. This entry stands as
the correction of pass 1's three lines.

#### P2-2. `ph.participant-checks` says the review checked all by script; pass 1 checked part (not blocking)

Evidence: the record says the review read "every condition, map and pin
... against the kit's data by script". Pass 1 read every entry by eye
and counted by script only the smallest pinned shares and the maps of
DCSREAS and AGEGR1. Pass 2 counted the rest (section 2 above), so the
statement holds now. The record does not name the one condition that
selects fewer than ten subjects (ADAE[1], TRTEMFL the empty text, 2
subjects, whose entry pins the column).
Fix: "the review (passes 1 and 2) read ... by script", and one clause on
ADAE[1]'s condition. phmpt-2 may make it.

#### P2-3. The sentence on gold/reference says how pass 1 read it, and is half right (not blocking)

Evidence: report L903-L906: "the reviewer of pass 1 read (the programs
by hand, the ADaM by script)" the kit's gold/reference/. Pass 1 read the
programs by script from the fetch cache by member path, never from
gold/reference/. Only its identifier scan read the sponsor's ADSL there,
by script (section "Method" above). CLAUDE.md rule 2 still says, word
for word, "Never read a folder named reference/", so the next reviewer
meets the same conflict.
Fix: "the reviewer of pass 1 read the sponsor's ADSL there by script,
and the programs from the fetch cache". The base session may ask the
owner to word rule 2 as the base reads it (the employer's folder, not a
kit's gold/reference/).

#### P2-4. `ph.input-members`: the macro also reads a mapping spec (not blocking)

Evidence: both calls of revsupp pass `mapspec=...mapping_spec.xlsx` from
the sponsor's project folders as well as `supp=` (ADAE L69-L70, ADVS
L126-L127). The PDF of the macro and SUPPAE and SUPPVS may not show what
drops the 84 events and the 96 records, if the mapping spec decides it.
Fix: add to the record "and the mapping spec it reads (`mapspec`), if
the release holds it".

#### P2-5. Which commit holds the fixes (not blocking)

Evidence: the report L829-L830 says each finding of text "is fixed in
this commit", but the report is committed in `71b7efa` and the fixes are
in `d5973e9`. docs/state/phmpt.md:82-84 counts F11 among the fixes of
`d5973e9`, while the blocks of F11 were filled in `71b7efa`.
Fix: "in `d5973e9`" in the report; "F11 in `71b7efa`" in the state.

#### P2-6. SME-90 in the SME list still has the old option B (not blocking; base session)

Evidence: docs/state/sme-review.md:951-952 (the base session's file):
"the treatment of the dose a record follows, missing before the first".
The report (L835, L922-L925) and the state (L96-L97) say the base
session corrects it.
Fix: the base session copies option B from ADR-047.md:202-208.

#### Note: the listing of the zips after the review

The report L849-L899 shows a new read of the two zips' directories, by
range, after a HEAD check of size and ETag. It printed only the names of
P201 Day 57's members with "supp" in them. I could not run it again: it
reads the web, which this review may not do. Its block is the same, line
for line, as the kept output of that run. It names 21 members of P201
Day 57 and none of BNT162-01 or of another trial. The names are of
files, not of participants.

### Verdict of pass 2

SIGNED at `71b7efa`. No finding is blocking. Every finding of text in
pass 1 is fixed, as proposed or by one of the options it gave (F4: the
text names the comments the test does not hold). The fix of F1 matches the program lines
(ADAE L171-L173; mad L196-L219). The six records for phmpt-2 say what
the findings say, and their citations resolve. F3's statement that
nothing leaks holds and is now checked in full. Every read-only command
of the filled report prints what the report shows, and no marker is
left. P2-1 (pass 1's wrong index, copied into the report), P2-3 and
P2-5 are one-line text fixes that can go in before the merge to main.
P2-2 and P2-4 can go into their records for phmpt-2. P2-6 is the base
session's. The merge `b69b373` and its runs are for pass 2b.

## Pass 2b

- Reviewer: the same independent agent as passes 1 and 2 (not a new
  context), reading the delta `71b7efa..bac37b5`.
- Date: 2026-12-12.
- Commit read: `bac37b5` (the merge `b69b373` of main `c1ee7b5`, then
  the fixes of pass 2 and the report's section on the merge). The
  checkout stood at `bac37b5`, clean.
- Read: `git diff 71b7efa b69b373` (the names; src/specfirst/gates.py in
  full), `git diff b69b373 bac37b5` (the report, the state,
  standard/BACKLOG.yaml, and this file's pass 2, added unchanged),
  src/specfirst/reproduce.py L1106-L1115, `load` of
  src/specfirst/compile/backlog.py, ADAE L64-L71 and ADVS L121-L128 from
  the fetch cache by member path, and the two run logs behind the
  report's new blocks (the chain on `b69b373`; the checks on the final
  tree before the commit), kept outside the checkout.
- Run: Windows git, read only; every read-only command of the report
  again, by a script that compares each output with the report's block;
  `pytest --collect-only` on main's four changed test files as they are
  and as they were at `cf80a27` (the old files copied outside the
  checkout). No gate, `make`, `specfirst reproduce`, tests/pilot or
  tests/reproduce; no web request; the kit's gold/reference/ not opened;
  nothing written outside this section.

### 1. The merge `b69b373`

- `git merge-tree --write-tree --name-only 71b7efa c1ee7b5` exits 0,
  names no conflicted file and prints
  `37ffc38c6c410cfd05e58aa41c02ce0ae98b5126`, which is also what
  `git rev-parse b69b373^{tree}` prints: git's own merge, parents
  `71b7efa` and `c1ee7b5`.
- main's side, from the merge base `cf80a27`: 22 files (CHANGELOG.md,
  ADR-038, docs/reader-api.md, the seven gate logs
  docs/reports/read-3a.amend*.gate.log, read-3a's report, review and
  state, src/specfirst/gates.py, harness/gate3a.py, outputs.py,
  record.py, runs.py, tests/unit/test_api.py, test_harness.py,
  test_ledger.py, test_repeats.py). Only CHANGELOG.md and gates.py are
  changed on both sides. In gates.py main adds one hunk, four checks in
  read-3a's gate; the branch's hunks are elsewhere (the kit's check
  `_kit_assembles` and the gate phmpt-1). main's changes of the harness
  and the tests name no reproduce, phmpt or kit code (0 hits). Nothing
  of phmpt's in src/ or tests/ is touched.
- `git rev-list --merges --first-parent 4bff4f2..bac37b5` counts seven
  merges; the second parent of each is the main commit that the report,
  "For the base session" and the state name. The loop over env/, r/,
  scripts/, third_party/ and Makefile prints nothing for `b69b373`.

### 2. The fixes of pass 2

- P2-1: ADAE[12] at report L54, L229 and L938; ADAE[9] is left only as
  the quote in the P2 table. Fixed.
- P2-2: `ph.participant-checks` says "passes 1 and 2" and names
  ADAE[1]'s condition (TRTEMFL the empty text, 2 events, a form, the
  column pinned), as section 2 of pass 2 counted it. Fixed.
- P2-3: report L1037-L1043 now says that pass 1 read the programs from
  the fetch cache, and quotes rule 2 for the base session to put to the
  owner. Fixed, with one word too wide (P2b-1).
- P2-4: `ph.input-members` names the mapping spec. The program lines
  agree: `mapspec=` is ADAE L70 and ADVS L127, beside `maploc=` (the
  sponsor's project folder) at L69 and L126. Fixed.
- P2-5: report L963-L964 "fixed in `d5973e9` (the blocks of F11 filled
  in the commit after it)", and the state "F11, the report's blocks, in
  `71b7efa`". Fixed.
- The P2 table in section "Review" has one row per finding of pass 2,
  and each row says what was done; its closing sentence says what pass 2
  ran and found. Both hold, but for P2b-2.

### 3. The report's new text, rerun

All 25 read-only commands of the report print what it shows, among them
the history `4bff4f2..b69b373`, both merge-tree lines and the loop with
`b69b373` (35 other commands skipped: make, pytest, python, cmp and the
holds). The Verdict's sentence on `b69b373`, the bullet on it (its list
of files is main's side above), the subsection "The merge `b69b373`",
"For the base session" (seven merges) and the state's new bullets say
the same as the logs and git.

### 4. The two new blocks against their logs

- The block on `b69b373`: every output line is in the chain's log under
  its own command, and every step there exits 0: `make test` 2863
  passed, 106 deselected in 6018.30s after a wait of 82 minutes for
  slot 2; the reproduce's class counts and PASS line; both `cmp` exit 0
  without output (against the kept report of `ba7fa23`); lint, ASCII
  (1764 files), lessons, release and the five unit files (147 passed in
  258.04s); the mask test (16 passed in 2.18s); A5-adapted (1 passed, 5
  deselected in 9.62s). The call of repo-1's and std-2c1's checks is the
  log's call byte for byte, and the report's twelve lines are what its
  grep keeps of the log's unfiltered output, line for line.
- The block on the final tree: its 32 output lines are the run's output
  line for line; the run adds only its exit lines (all 0) and a count of
  6 checks True. The run's call of repo-1's and std-2c1's checks is the
  first block's call byte for byte. The log names HEAD `b69b373` with
  the four files of `bac37b5` modified; that the report then held a
  placeholder where these outputs stand I take from the base session.

### 5. The deductions

- 18 tests: collected under `-m "not evidence"`, test_api 73 (71 at
  `cf80a27`), test_harness 53 (48), test_ledger 77 (76), test_repeats 41
  (31): 18 more, and 2845 + 18 = 2863. `71b7efa` changes only
  docs/reports/phmpt-1.md and docs/state/phmpt.md. Holds.
- Seven files: main adds exactly the seven gate logs and deletes none;
  nothing else from `d5973e9` to `bac37b5` adds or deletes a file: 1757
  + 7 = 1764 in both counts. Holds.
- `reproduce.backlog_problems` (L1106-L1115) loads the file with
  `backlog.load` (a YAML parse, the records that are mappings) and keeps
  `record.get("id")` alone; an unreadable file is its only other
  outcome. The two reasons changed are quoted strings, and the second
  block's backlog check finds 0 problems. Holds.

### 6. Markers, bytes, paths, names

No non-ASCII byte and no CR in the report, the state, this file or
standard/BACKLOG.yaml, in `bac37b5` and in the worktree. The only `@@`
in `git show bac37b5` is pass 2's sentence that no marker is left. No
home folder, Windows user path, e-mail address, personal name or the
folder of the run logs in those files, in the diffs of `b69b373` and
`bac37b5` or in their messages (git's author field aside); the report
calls the folder of the kept copies `$KEPT`.

### 7. Findings of pass 2b

#### P2b-1. "the ADaM there": pass 1 read only the sponsor's ADSL in gold/reference/ (not blocking)

Evidence: report L1040-L1042: "the reviewer of pass 1 read the ADaM
there by script, printing counts only, and the programs from the fetch
cache". Pass 1 read in the assembled kit's gold/reference/ only the
sponsor's ADSL, for its identifier scan (DM came from the kit's
inputs/), and every program and every other table from the fetch cache
(section "Method"; P2-3 proposed "the sponsor's ADSL").
Fix: "the reviewer of pass 1 read the sponsor's ADSL there by script
(its identifier scan), printing counts only, and the programs and the
other tables from the fetch cache".

#### P2b-2. The P2 table names a section "In short" (nit, not blocking)

Evidence: report L1084: "fixed in sections "In short", ...". "In short"
is the list at L39 in section "Verdict"; no heading has that name.
Fix: "fixed in section "Verdict" (its list "In short"), ...".

Notes, no finding:

- The chain on `b69b373` ran in this worktree from 02:53Z to 06:17Z, the
  hours in which pass 2 wrote its section into this file, uncommitted.
  "The checkout at `b69b373`" therefore held uncommitted text of docs
  (ASCII, counts only); the light checks ran again on the final tree.
- The first block shows the commands in another order than they ran
  (the log: the checks before a push, repo-1's and std-2c1's call,
  A5-adapted, the mask test); each output stands alone. Like the block
  on `d5973e9`, it leaves out the empty line pytest prints before
  "--- A5-adapted".
- The rule that the gates stand when nothing of the branch's in src/ or
  tests/ conflicts, with the full `make test` on the last merge, is the
  base session's word; no file of the repository states it.

### Verdict of pass 2b

SIGNED at `bac37b5`. No finding is blocking. The merge `b69b373` is
git's own and touches nothing of phmpt's in src/ or tests/; its runs
are in the logs as the report shows them, and the deductions on 18
tests, seven files and the kit's backlog check hold. P2-1 to P2-5 are
fixed. P2b-1 and P2b-2 are one-line text fixes that can go in before
the merge to main or with phmpt-2.

## Pass 2c

- Reviewer: the same independent agent as passes 1, 2 and 2b (not a new
  context), reading the delta `bac37b5..22a216b`: `2abd454` (the fixes
  of pass 2b), the merge `e8acfe3` of main `6a68fdf`, and `22a216b` (the
  report and the state for that merge).
- Date: 2026-12-12.
- Commit read: `22a216b`; the checkout stood there, clean. Pass 2b's
  section went into `2abd454` as written (165 lines added, none
  removed).
- Read: `git diff bac37b5 22a216b` (the report, the state, this file),
  `git diff c1ee7b5 6a68fdf` (docs/state/sme-review.md), ADR-047's
  SME-90, the report's SME-90 and F1 row, ADAE L171-L173 and L334-L337,
  ADVS L190-L202 and L440-L441 and mad L143-L145 and L196-L200 from the
  fetch cache by member path, and the two run logs behind the blocks
  checked here (the chain on `b69b373`; the checks on `e8acfe3`), kept
  outside the checkout.
- Run: Windows git, read only; every read-only command of the report
  again, by the script of pass 2b. No gate, `make`, pytest or `specfirst
  reproduce`; no web request; the kit's gold/reference/ not opened;
  nothing written outside this section.

### 1. Pass 2b's findings

- P2b-1: report L1090-L1092 now says the reviewer of pass 1 read "the
  sponsor's ADSL there by script (its identifier scan), printing counts
  only, and the programs and the other tables from the fetch cache", as
  proposed. Fixed.
- P2b-2: the P2 table's row P2-1 says 'section "Verdict" (its list "In
  short")'. Fixed.
- The block on `b69b373` now runs in the log's order (the checks before
  a push, repo-1's and std-2c1's call, A5-adapted, the mask test): its
  34 output lines occur in the chain's log in the same order. The new
  sentence on the working tree (L839-L842) says what pass 2b's note
  asked for.

### 2. The merge `e8acfe3`

- `git merge-tree --write-tree --name-only 2abd454 6a68fdf` exits 0,
  names no conflicted file and prints
  `d6af90bbb717c579c18f9b4dfb5a1f483f578b81`, which is also
  `e8acfe3^{tree}`: git's own merge, parents `2abd454` and `6a68fdf`.
- From the merge base `c1ee7b5`, main's side is `c2de71d` (merged into
  main as `6a68fdf`) and changes docs/state/sme-review.md only. `git diff
  --stat b69b373 e8acfe3 -- src tests` prints nothing.
- `git rev-list --merges --first-parent 4bff4f2..22a216b` counts eight
  merges, and the second parent of `e8acfe3` is `6a68fdf`, as the
  report, "For the base session" and the state say.
- The block of the checks before a push on `e8acfe3` is its log line
  for line, but for the log's exit lines (all 0) and its line naming
  the commit `e8acfe3`. That the report and the state were then changed
  in the working tree, without these outputs, is the base session's word.

### 3. SME-90 on main

docs/state/sme-review.md (SME-90, L942-L969) on main now gives option
B as the treatment of the dose MDOSREF names: in ADAE the dose AEREFID
names, missing where it names none, and in ADVS the dose a record
follows, missing before the first. That agrees with ADR-047's sentence
and with what the F1 row says was done, and it is the report's SME-90
word for word but for the note in parentheses (main's names the commit
`d5973e9`). Its citations resolve: ADAE L171-L173 set
MDOSREF from AEREFID and L336 calls `%trta`; ADVS L190-L202 set it by
time and L441 calls `%trta`; mad L143 opens the macro and L196-L200
looks up a column named MDOSREF (or ATPTREF). The Verdict, the F1 row,
"For the base session", the P2 table and the state mark P2-6 as done
by `c2de71d`, merged in as `e8acfe3`.

### 4. Reruns and scans

- All 27 read-only commands of the report print what it shows, among
  them the history `4bff4f2..e8acfe3`, both new merge-tree lines, the
  loop with `e8acfe3` (it prints nothing for it) and the `--stat` on
  src and tests.
- No non-ASCII byte and no CR in the report, the state, this file or
  docs/state/sme-review.md at `22a216b`, and none in the five commit
  messages. The only `@@` in the diffs is pass 2b's sentence on
  markers. No home folder, Windows user path, personal name, e-mail
  address (other than the generic co-author line of the messages) or the
  folder of the run logs in the files, the diffs or the messages.

### 5. Findings of pass 2c

#### P2c-1. The Review section says pass 2b noted the fixes in the working tree (nit, not blocking)

Evidence: report L1151-L1153: pass 2b "also noted that the runs on
`b69b373` had the fixes of pass 2 in the working tree, uncommitted".
Pass 2b noted pass 2's own section in this file; it did not know about
the fixes. That the fixes were there too comes from the base session,
and section "The merge `b69b373`" says it in its own words.
Fix: "It also noted that pass 2's text was in the working tree,
uncommitted, during the runs on `b69b373`; with the fixes of pass 2,
which were there too, section "The merge `b69b373`" now says so".

#### P2c-2. Two points of layout (nit, not blocking)

Evidence: report L842 is one line of 121 characters in wrapped prose.
L928-L929 are two empty lines before "## Planted defects".
Fix: wrap L842; drop one empty line.

### Verdict of pass 2c

SIGNED at `22a216b`. No finding is blocking. Pass 2b's two findings are
fixed, and the block on `b69b373` now follows the log's order. The
merge `e8acfe3` is git's own and brings only docs/state/sme-review.md.
Its src/ and tests/ are those of `b69b373`, and the checks before a push
on it are as the report shows. SME-90's option B on main agrees with
ADR-047, the report and the program lines. P2c-1 and P2c-2 are
one-line text fixes.

## Pass 2d

- Reviewer: the same independent agent as passes 1 to 2c (not a new
  context), reading the delta `2936ea0..75a782f`: the merge `158d4ef`
  of main `7d59929` (read-3a's second amendment) and `75a782f` (the
  report and the state for it).
- Date: 2026-12-12.
- Commit read: `75a782f`; the checkout stood there, clean. `2936ea0`
  holds pass 2c as written, and fixes its two nits (the Review's
  sentence on pass 2b; the long line wrapped, the empty line dropped).
- Read: `git diff 6a68fdf 7d59929` (main's side: the names, and
  src/specfirst/gates.py, CHANGELOG.md and standard/BACKLOG.yaml in
  full), the conflict as `git merge-tree` writes it, `git diff 158d4ef
  75a782f`, `migration_check` and `backlog_check` in
  src/specfirst/compile/gate.py, the imports of
  tests/reproduce/test_reproduce_pharmaverse.py and its plant that names
  a record, and the chain's log on `158d4ef`, kept outside the checkout.
- Run: Windows git, read only; every read-only command of the report
  again, by the script of pass 2b. Python did not run. WSL did not
  answer (Wsl/Service 0x8007274c, twice), and I did not shut it down or
  restart it. So the parse of the backlog and the count of tests below
  rest on git, the text and the log, not on Python. No gate, `make`,
  pytest or `specfirst reproduce`; no web request; the kit's
  gold/reference/ not opened; nothing written outside this section.

### 1. The conflict in `158d4ef`

- `git merge-tree --write-tree --name-only 2936ea0 7d59929` exits 1,
  writes `a93e1bf73b60ac70e20367d15585b8690b02ec02` and names one
  conflicted file, standard/BACKLOG.yaml; CHANGELOG.md and gates.py
  merge on their own. `git diff a93e1bf 158d4ef` removes only the three
  marker lines (`<<<<<<< 2936ea0`, `=======`, `>>>>>>> 7d59929`).
- No record is lost, changed or duplicated. From the merge base
  `6a68fdf`, main adds 8 lines to standard/BACKLOG.yaml (two records
  and their comments, after `pv.bds-percent-change`) and removes none;
  the branch adds 116 lines and removes none. The merge adds to main's
  file exactly the branch's 116 lines (the same lines as the branch's
  own diff) and to the branch's file exactly main's 8. Records (lines
  `  - {id: `): 133 at the base, 168 on the branch, 135 on main, 170 in
  the merge; no ID twice in any of them. The branch's `ph.` block comes
  first, then main's two `i40.` records.
- The file parses, by the log: the backlog check on `158d4ef` loads it
  (170 records for 34 issues, 0 problems), and both reproduce runs read
  it. By the text: both sides' items stand at the same indentation under
  `records:`, no marker is left, and the file ends in a newline.
- main's side touches none of the branch's files. Of its 25 files only
  CHANGELOG.md, src/specfirst/gates.py and standard/BACKLOG.yaml are
  changed on both sides, and none lies under kits/mrna-1273-p201-d57,
  src/specfirst/reproduce*, fetch, kit.py, the tests of phmpt or
  ADR-047. In gates.py main changes one hunk, the texts of the checks
  read back, cap and unpriced of read-3a's gate; the branch's hunks are
  elsewhere. main changes nothing that reproduce.py, fetch.py, kit.py or
  tests/reproduce import.
- Nine first-parent merges; the second parent of `158d4ef` is
  `7d59929`; the loop over env/, r/, scripts/, third_party/ and Makefile
  prints nothing for it.

### 2. The gates the conflict touches

These read standard/BACKLOG.yaml:
- the kits' reproduce checks (record IDs, `reproduce.backlog_problems`);
- `compile.gate.backlog_check` (the check "backlog" of std-2c1, the same
  function in catalog-2a and catalog-4a);
- `compile.gate.migration_check` (the records accepted or done for a
  version);
- `specfirst.progress`;
- the unit tests that read the file.

The reruns cover them: both kits' reproduce, the backlog check,
test_progress among the checks before a push, and the six files that
read the backlog (test_versions and test_catalog4 hold the migration
checks). The migration checks see the same input, as main's two records
are `open` with no version.

Not rerunning real-6's plants is no gap in substance. They live in
tests/reproduce (marker `evidence`, outside `make test`) and import only
specfirst.kit, specfirst.reproduce and specfirst.paths, which main does
not change. They read the backlog only through the reproduce check's
record IDs. The one plant that names a record names `pv.eot-window`,
unchanged in the merge, and it fails in `load_exceptions`, before the
backlog is read. If the base session means whole gates by "the gates it
touches", then std-2c1, catalog-2a, catalog-4a, real-6 and phmpt-1 were
not run whole; only their checks that read the file were. That reading
is the base session's call.

### 3. The new text against its log

- The block on `158d4ef` (L984-L1037). Each of its 40 output lines is
  in the chain's log under its own command, in the same order, and the
  commands follow the log's order: `make test`, the two reproduce runs,
  both `cmp`, the checks before a push, repo-1's and std-2c1's call,
  A5-adapted, the mask test, the six files that read the backlog.
  Every step exits 0:
  - `make test`: 2889 passed, 106 deselected in 5806.74s, after 125
    minutes of waiting;
  - both reproduce runs: PASS, with their class counts (real-6's as in
    docs/reports/real-6.md L403);
  - both `cmp`: exit 0, no output, against the kept report of `ba7fa23`;
  - the checks before a push: 1770 files, lessons 182, 147 passed in
    263.74s;
  - A5-adapted: 289 Python files, 1 passed in 8.44s;
  - the mask test: 16 passed;
  - the six files: 187 passed in 158.69s.
  The call of repo-1's and std-2c1's checks is the log's byte for byte,
  and the twelve lines shown are what the report's grep keeps of its
  unfiltered output. The log runs from 06:55:33Z to 11:07:33Z: after
  `2936ea0` (06:53:26Z) and `158d4ef` (06:55:11Z), before `75a782f`
  (11:10:32Z).
- The counts in the paragraph after the block hold:
  - 26 tests. main's three changed test files gain 12 test functions
    (test_canary_lines.py, new), 3 (test_harness.py), and 7 plus 4
    cases of the parametrized list (test_repeats.py): 26, and 2863 + 26
    = 2889. I counted them in the text, not by collection. After
    `b69b373` the branch changes nothing in src/, tests/ or kits/.
  - 1 Python file. main adds one, tests/unit/test_canary_lines.py, and
    nothing else adds or deletes a .py file: 288 + 1 = 289.
  - 6 files. main adds exactly that test and the five gate logs
    docs/reports/read-3a.amend2*.gate.log, and deletes none. The branch
    adds and deletes no file after `b69b373`: 1764 + 6 = 1770.
  - Lessons 182. docs/lessons.md has 179 rows at the base and 182 on
    main and in the merge; the branch does not change it.
  - 2 records. 168 + 2 = 170. Both `i40.` records are `open` (58 + 2 =
    60), and issue 40 is new to the file (33 + 1 = 34 issues).
- All 31 read-only commands of the report print what it shows. Among
  them: the history `4bff4f2..158d4ef`; the merge-tree line and the diff
  for `158d4ef`; both `--stat` lines on its sides; the loop with
  `158d4ef`; and `git diff --stat b69b373 2936ea0 -- src tests kits`,
  which prints nothing.
- These parts agree with git and the log:
  - the Verdict;
  - the bullet on `158d4ef` (its list of main's files is main's side
    above);
  - the subsection "The merge `158d4ef`";
  - "For the base session" (nine merges);
  - the state.
  The state's "Next" (exam's merge first, then main merged in once
  more) is the base session's plan; I did not check it.

### 4. Leaks

No non-ASCII byte and no CR in the report, the state, this file or
standard/BACKLOG.yaml at `75a782f`. The 144 lines `75a782f` adds hold
no Windows user path, e-mail address, personal name, subject
identifier, site or date. main's new lines in standard/BACKLOG.yaml
hold one date, 2026-12-12, the day of the base session's word. The
delta has no `@@` and no marker line. The messages of `158d4ef`,
`75a782f` and `7d59929` hold no path or address, apart from the
generic co-author line.

### 5. Findings of pass 2d

#### P2d-1. Two unwrapped lines (nit, not blocking)

Evidence: report L32 (95 characters) and docs/state/phmpt.md L122 (84
characters) are each one line in wrapped prose, as P2c-2's L842 was.
Fix: wrap both.

Notes, no finding:

- Python under WSL did not answer during this pass. The parse of
  standard/BACKLOG.yaml and the 26 tests rest on the log and the text,
  as said above. `pytest --collect-only` on the three test files, as in
  pass 2b, can confirm the 26 once WSL answers.
- real-6's plants and the reading of "the gates it touches": section 2.

### Verdict of pass 2d

SIGNED at `75a782f`. No finding is blocking. The one conflict of
`158d4ef`, in standard/BACKLOG.yaml, is resolved as a union: no record
lost, changed or duplicated, and the tree is the one git writes but for
the three marker lines. main's side touches nothing of the branch's. The
reruns cover every check that reads the file, and not rerunning real-6's
plants is no gap. The new block matches the log line for line and in
order, and the counts after it hold. P2d-1 is a nit of layout.
