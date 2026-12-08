# phmpt-assess: the FOIA releases on phmpt.org as a test source

A desk assessment for the owner, 2026-12-08, by the session phmpt (track
phmpt, branch `track/phmpt` cut from `origin/main` c523570). Its proposal
is docs/decisions/ADR-043.md, written as `proposed`; the owner approved
its points A to E as recommended on 2026-12-08, and it is now `accepted`.
The text below is the assessment as it was written before that approval,
with the corrections of the review's pass 1
(docs/reports/phmpt-assess.review.md: F3, F4, N1, N3, N5, N6).

What was done: index pages, listings, licence and notice files, and the
HTTP headers of the 78 zip archives were read. No data file and no
document was downloaded (a HEAD request returns headers only), no account
was made, no terms were accepted, nothing was written into the fetch cache,
and 0 USD was spent. Section 4 shows each command and its output (R8);
section 5 lists every URL.

## Summary

- **Licence: none.** phmpt.org publishes no terms of use (seven usual paths
  answer 404 and its sitemap lists no such page). The files are FDA's
  production under the Freedom of Information Act, made under court order
  and posted by the requester. A FOIA release gives access; it grants no
  licence to reproduce. Sponsor documents and programs keep their authors'
  rights; whether the datasets carry any is not settled by any source
  found. The status for reuse is **unclear**. Fetching into the ignored
  cache, pinning by SHA-256 and never committing (rule 4) fits it; so does
  committing aggregate results only, which is also what Pilot 7 does.
- **Pilot 7's PHMPT work is MIT** (code, yamaa specifications, results,
  pages), with an explicit statement that it holds no PHMPT material. It can
  be reused under R2 with its notice. Its specifications need yamaa 0.9.0;
  specfirst pins 0.7.0.
- **Inventory.** 22 studies released; 4 have ADaM: mRNA-1273-P201,
  mRNA-1273-P301, BNT162-01 and C4591001, in 15 cuts, 166 ADaM datasets and
  7.35 billion ADaM cells. The release is 78 zips, 20.23 GB, on three
  Amazon S3 hosts; the 15 cuts touch 43 of them (12.19 GB). CSRs are
  listed for all four studies; SAPs by name for BNT162-01 and C4591001,
  and for P201 and P301 probably in CSR appendix 16.1.9 (not confirmed).
  Gaps: no WHODrug (C4591001 ADCM), no
  MedDRA file (coded terms are in SDTM), values redacted under FOIA
  exemption (b)(6) (all C4591001 birth dates, some ages, dates and free
  text), 40 input files only as JMP tables (P301 and C4591001), and inputs
  the release lacks (one FACE domain, sponsor files).
- **URLs are not pins.** 45 of the 78 objects were last modified more than
  14 days after their production date and S3 reports no version id. Pins
  must be SHA-256 of each member read, with the zip's size and ETag as the
  drift check.
- **Fit.** First the reproduction tier of ADR-042 (pvkit): SDTM in, the
  sponsor's ADaM as the reference, gold decisions citing the sponsor's
  program lines. For reading, these are Tier C studies (real documents,
  real data): one study should be held out now, before anyone reads it.
- **Recommended first cut: mRNA-1273-P201, Day 57 analysis (BLA 125752
  S3), Pilot 7's `s3-d57`.** Every input of it is released (no absent
  input, no redaction, no JMP), 35 sponsor ADaM programs are released, it is
  small (600 participants, 281,564 ADaM rows), and Pilot 7 reruns it in its
  CI.
  Recommended held-out study: BNT162-01 (no programs, so least useful for
  reproduction; SAP, CSR, ADaM and define released).
- **Disk.** P201 Day 57 by members: about 0.1 GB transferred, about 0.5 GB
  as XPT, no document needed for a reproduction kit; by whole zips 2.62 GB.
  WSL has 999.5 GB free; the cache is 2.86 GB. Members only keeps the clean
  clone near its 5 GB and far from the 8 GB floor of ADR-034; whole zips
  would bring it to about 7.6 GB.

## 1. Terms and licence

### 1.1 phmpt.org

phmpt.org is run by the requester of the FOIA suits, the nonprofit Public
Health and Medical Professionals for Transparency. Its home page says the
nonprofit "exists solely to obtain and disseminate the data relied upon by
the FDA to license COVID-19 vaccines" (https://phmpt.org/, read
2026-12-08).

- No terms of use. The navigation and footer link only a privacy policy.
  `/terms-of-use/`, `/terms/`, `/terms-and-conditions/`,
  `/terms-of-service/`, `/legal/`, `/disclaimer/` and `/about/` answer 404
  (section 4.2). The sitemap (`/sitemap_index.xml`, `/page-sitemap.xml`)
  lists 11 pages and no terms page.
- Footer: "Copyright (c) Public Health and Medical Professionals for
  Transparency 2025." (the sign written as "(c)", R10). It names the site,
  not the records.
- The privacy policy (https://phmpt.org/privacy-policy/, "Last updated
  September 7, 2023") speaks of the visitor's data and cookies; it says
  nothing about reuse of the records.
- `robots.txt` disallows only `/wp-admin/` and `/wp-content/uploads/wpforms/`.
- A scripted client (curl) gets a page "Checking your browser..." instead of
  the listing (section 4.3). A fetch must not script phmpt.org; the zips
  themselves are on S3 and answer directly (section 2.5). The documents are
  also posted one by one under `phmpt.org/wp-content/uploads/`, behind the
  same check; they are inside the zips too.

### 1.2 Legal status of the released records

- The records are FDA's production to the requester in FOIA suits in the
  Northern District of Texas: the Pfizer 16+ case (complaint of 2021-09-16,
  orders of 2022-01-06 and 2022-02-07 among the 20 filings listed on
  https://phmpt.org/pfizer-court-documents/) and the case on the Pfizer
  12-15 and Moderna files, No. 22-0915 (filings on
  https://phmpt.org/pfizer-12-15-and-moderna-court-documents/, not read).
  DOJ's Office of Information Policy summarises the 2023 opinion in No.
  22-0915: the court ordered FDA "to produce all data and information
  relating to the approval of the two vaccines by June 30, 2025". (The
  summary's URL holds a person's name and is left out of this file; it is
  in the shared notes of the session.) The listing shows productions as
  late as 2026-10-01 (Moderna EUA files), so the release may still grow.
- FDA's own rule makes these data public after licensure: 21 CFR 601.51(e),
  "the following data and information in the biological product file are
  immediately available for public disclosure unless extraordinary
  circumstances are shown: (1) All safety and effectiveness data and
  information."
  (https://www.ecfr.gov/current/title-21/chapter-I/subchapter-F/part-601/subpart-F/section-601.51).
  It is a rule of disclosure, not a licence.
- Copyright. DOJ's guidance on copyrighted records under FOIA: "The
  Copyright Act regulates only the reproduction and distribution of
  documents, not access to them", and the release of such records by an
  agency "is a defensible 'fair use.'" (FOIA Update Vol. IV, No. 4, 1983,
  archived:
  https://www.justice.gov/archives/oip/blog/foia-update-oip-guidance-copyrighted-materials-and-foia).
  The guidance speaks to the agency's act of release. It does not give the
  requester or anyone else a right to reproduce. Sponsor documents (SAP,
  CSR, ADRG, the SAS programs) are works of the sponsors and keep their
  rights.
- FDA's public-domain statement covers FDA's own website: "Unless otherwise
  noted, the contents of the FDA website (www.fda.gov) - both text and
  graphics - are not copyrighted."
  (https://www.fda.gov/about-fda/about-website/website-policies). The PHMPT
  files are not on fda.gov and are mostly not FDA's work; the statement
  does not reach them.
- Datasets. Whether the submitted SDTM and ADaM files carry any right of the
  sponsor (as a compilation, or as a database outside the United States) is
  not settled by any source found. **Unclear; not guessed.**
- Personal data. The files are participant-level records from which FDA
  redacted values under exemption (b)(6). Pilot 7 counts 3,298 submitted
  ADaM cells redacted to "(b)(6)", and lists every C4591001 birth date as
  redacted (section 2.4).

### 1.3 Rule 4: fetch, pin, cache, never commit

Rule 4 asks that third-party study data and documents stay in the fetch
cache. Nothing found forbids fetching the files for research into a private
cache, and nothing grants redistribution. The reading that fits both:

- fetch only from the S3 objects phmpt.org links, members by HTTP range
  (Pilot 7's method), into the ignored cache, never into git;
- pin each member by SHA-256 (R3; section 2.5);
- commit only citations (zip URL, member name, size, SHA-256) and aggregate
  results (counts, verdicts, dataset and variable names, classes of
  difference), never a file, a row, a subject identifier, one participant's
  value, a program's text, a define's method text or a document's
  sentences.

This is the class of `p6` in SOURCES.md ("no license file: fetch, never
redistribute"), with the added care for participant-level records.
Pilot 7 holds to the same line: its PHMPT decisions allow committing "the
citations of every input" and "aggregate results (counts, verdicts, column
names)", and never "subject identifiers"
(`phmpt/DECISIONS.md`, "Pilot 7 is the source", commit 99050b9).

### 1.4 Quoting in reports

- Our own aggregate results (counts, verdicts, differences by class): yes.
- A single value of a sponsor's table, a table title or a variable label,
  where a difference must be named: proposed yes, a few words at a time,
  as SOURCES.md already allows for the ARS example. The sponsors' text is
  theirs; there is no licence. DOJ's guidance (1.2) speaks of the
  agency's release; a short quotation by us would rest on a fair use of
  its own, which no source here settles.
  **Unclear; proposed as the owner's point A in ADR-043.**
- Participant-level values and subject identifiers: never.

### 1.5 Pilot 7 and its yamaa specifications (R2)

Repository https://github.com/RConsortium/submissions-pilot7-synthetic-data
at its head on 2026-12-08, commit
99050b9c5123c6aafa24f3947dba8dd652c6fe1d (2026-12-01). The folder
`phmpt/` is not in the commit specfirst pins (213cb6a: the API answers 404
for it); it came in from 2026-11-27.

- `LICENSE`: MIT, "Copyright (c) 2026 R Consortium Pilot 7 contributors",
  with the scope "Original Pilot 7 code and documentation only." The GitHub
  API reports `NOASSERTION` for the repository's licence.
- `LICENSING.md`, section "PHMPT reproduction": `phmpt/` and `docs/phmpt/`
  "hold no PHMPT material"; "The code, specifications and generated pages in
  these folders are original work under the root MIT License", except
  `phmpt/scripts/convert_jmp.py`, a port of the MIT-licensed JMPReader.jl.
  What the scripts fetch "keeps its own rights and is not covered by this
  repository's license." The published specifications keep variable names,
  labels and codelist values and "replace the received defines' method and
  origin texts with a placeholder".
- `phmpt/NOTICE.md`: "This folder holds no PHMPT material"; "Public
  availability alone is not a data license".
- `phmpt/yamaa.lock`: "version: 0.9.0", commit
  d8c6947b412606f989a2dc5cee3b805bf0a940c8. specfirst pins yamaa 0.7.0 on
  main and on every track branch (`env/requirements.lock`, line 509).

Reuse, R2:

- The specs (186 resolved files, 12.8 MB; 606 files in `phmpt/`, 20.5 MB)
  are MIT and can be read and adapted with the notice. They cannot be run
  under our pin: they were made with yamaa 0.9.0. Running them as a
  cross-check needs either a separate environment or a yamaa bump by its
  own ADR. A reproduction kit of ADR-042 does not need them: it compiles
  our catalog's decisions and compares with the sponsor's submitted ADaM.
- Reusable as is, under MIT: `phmpt/inputs/sources.csv` (832 rows: study,
  cut, path, format, zip, member, rows, columns), `programs.csv` (186
  sponsor programs by zip, member and bytes) and `zips.txt` (all 78 zips;
  `sources.csv` cites 43 of them): the map from each cut to its members.
  `results/differences.yaml` and the analysis set: the starting list of a
  kit's exceptions (absent inputs, redactions). The range reader
  `phmpt/scripts/site/httpzip.py` (1.5 KB) and
  `phmpt/scripts/fetch_phmpt.py`: the model for our fetch.
- Pilot 7's fetch needs `zipfile-deflate64` ("several zips use Deflate64",
  `fetch_phmpt.py`; Apache-2.0 on PyPI) and `pyreadstat` (Apache-2.0 on
  PyPI). Neither is in our lock; pandas (in the lock) reads SAS transport
  files. Whether the members of the first cut use Deflate64 is known only
  from the zip's directory, at the first fetch.

## 2. Inventory

### 2.1 The release

- Full Productions (https://phmpt.org/multiple-file-downloads/): 78 zips,
  produced 2021-11-17 to 2026-10-01, 20.23 GB by Content-Length. Prefixes:
  `md` Moderna, `md-eua` Moderna EUA, `pd` Pfizer 16+, `pd-eua` Pfizer EUA,
  `p1215d` Pfizer 12-15, `p1215d-eua` Pfizer 12-15 EUA. Largest:
  `pd-production-100123.zip`, 1.40 GB. The site's listed sizes agree with
  the Content-Length of every zip (section 4.4).
- Document listings: Moderna 2,964 files, Pfizer 16+ 2,369, Pfizer 12-15
  487 (https://phmpt.org/moderna-documents/,
  https://phmpt.org/pfizer-16-plus-documents/,
  https://phmpt.org/pfizer-12-15-documents/).
- Hosts: `mdata0612.s3.us-east-2.amazonaws.com` (Moderna),
  `pdata0916.s3.us-east-2.amazonaws.com` (Pfizer 16+),
  `p1215data0612.s3.us-east-2.amazonaws.com` (Pfizer 12-15, and the Pfizer
  EUA files). Not phmpt.org.
- Studies: 22, of which 18 released documents only (Pilot 7's inventory of
  the 78 zips' directories, collected 2026-11-24:
  https://rconsortium.github.io/submissions-pilot7-synthetic-data/phmpt/analysis-set/).
  Module 5 of the four studies with ADaM holds (same page): P201 30 ADaM,
  107 SDTM, 4 defines, 61 programs, 109 documents; P301 62 ADaM, 160 SDTM,
  6 defines, 100 programs, 2,337 documents; BNT162-01 12 ADaM, 85 SDTM, 4
  defines, 42 documents; C4591001 60 ADaM, 299 SDTM, 14 defines, 25
  programs, 1,753 documents.

### 2.2 The 15 cuts

ADaM datasets: Pilot 7's count per cut (in its analysis set, plus those
outside). Files, rows and cells: from Pilot 7's `inputs/sources.csv`
(rows x columns summed; section 4.5). Zips: those the cut's files and
programs come from, with their Content-Length. "JMP" counts input files
released only as JMP tables.

| Study | Cut (Pilot 7) | Submission | ADaM datasets | SDTM files | ADaM rows | ADaM cells | Define | Sponsor programs | JMP | Zips, GB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mRNA-1273-P201 | s3-d57 | BLA 125752 S3, Day 57 | 15 | 55 | 281,564 | 26.3 M | yes | 35 (394 KB) | 0 | 3, 2.62 |
| mRNA-1273-P201 | s3-add1 | BLA 125752 S3, Addendum 1 | 15 | 54 | 310,180 | 29.8 M | yes | 26 (334 KB) | 0 | 4, 2.90 |
| mRNA-1273-P301 | s3 | BLA 125752 S3, BLA interim | 25 | 54 | 18,405,775 | 2,218 M | yes | 34 | 13 | 11, 5.44 |
| mRNA-1273-P301 | s5 | IND 27073 S5, IA1b | 15 + 4 outside | 49 | 14,832,356 | 1,295 M | yes | 36 | 12 | 8, 1.84 |
| mRNA-1273-P301 | s80 | 19745-83 S80, IA1a | 14 + 4 outside | 49 | 14,363,364 | 1,239 M | yes | 30 | 11 | 8, 1.84 |
| BNT162-01 | 27034 | EUA 27034 S1 (Oct 2020) | 7 | 41 | 88,821 | 9.1 M | yes | 0 | 0 | 1, 1.02 |
| BNT162-01 | 125742 | BLA 125742 S1 (Mar 2021) | 7 | 44 | 137,960 | 14.7 M | yes | 0 | 0 | 10, 1.23 |
| C4591001 | s1 | BLA 125742 S1, safety and efficacy | 11 | 44 | 5,584,080 | 587 M | yes | 25 (1.38 MB) | 0 | 11, 1.73 |
| C4591001 | s211-1mth | BLA 125742 S211, 1-month | 11 | 50 | 5,584,080 | 587 M | yes | 0 (s1's apply) | 0 | 7, 1.09 |
| C4591001 | s135 | EUA 27034 S135, resubmission | 11 | 50 | 5,584,080 | 587 M | yes | 0 | 2 | 2, 0.56 |
| C4591001 | s211-6mth | BLA 125742 S211, 6-month, ages 12-15 | 9 | 43 | 174,496 | 13.1 M | yes | 0 | 0 | 3, 0.29 |
| C4591001 | s1-supp | BLA 125742 S1, supplementary | 4 | 11 | 2,617,728 | 361 M | no | 0 | 0 | 7, 0.80 |
| C4591001 | s6 | BLA 125742 S6, XB | 2 | 3 | 49,237 | 10.8 M | yes | 0 | 0 | 1, 0.26 |
| C4591001 | s1-safety-fa-eff | EUA 27034 S1, safety and final efficacy | 9 | 50 | 3,419,012 | 325 M | yes | 0 | 1 | 2, 1.43 |
| C4591001 | s1-ia | EUA 27034 S1, interim efficacy | 3 | 48 | 723,704 | 46.3 M | no | 0 | 1 | 2, 1.43 |

Totals: 166 ADaM datasets (158 in Pilot 7's analysis set), 7,349 M ADaM
cells (Pilot 7 reports 7.35 B), 186 programs, 40 JMP files, 13 defines.
Two more folders hold SDTM only (P301 s27, 8 files; C4591001
s9-safety-fa-eff, 2 files). Supplement cuts read some domains from an
earlier cut (Pilot 7's `studies.yaml`, `sdtm_from`), so their file counts
are not the whole input.

### 2.3 SAP and CSR, by study

From the document listings, by file name only; no document was opened.

| Study | SAP | CSR | Other |
| --- | --- | --- | --- |
| mRNA-1273-P201 | no file named SAP; CSR appendix 16.1.9 for the main report and for Addendum 1 (5 MB and 2 MB). By ICH E3 numbering 16.1.9 is the documentation of statistical methods, where a SAP usually stands: **not confirmed** | `5351_1273p201 body` (16 MB) and synopsis; Addendum 1 body (10 MB) and synopsis; appendices 16.1.1 to 16.1.13, 16.2.x, 16.3, 16.4. No separate section-14 files | ADRG, cSDRG, annotated CRF and define (PDF) for each cut; 3 key tables per cut released with their programs (Day 57: t14.2.1.1.1, t14.3.1.1.1, t14.3.1.1.2) |
| mRNA-1273-P301 | as P201: 16.1.9 for the main report and Addendum 1 | body (92 MB) and synopsis; Addendum 1 body (15 MB) and synopsis | documents of the EUA cuts (s5, s80) not matched |
| BNT162-01 | `bnt162 01 interim3 sap` (3 MB) | interim 3 report body (42 MB), synopsis, protocol, sample CRF, listings | which cut the interim 3 documents belong to: by date the BLA 125742 S1 cut; not confirmed |
| C4591001 | `fa interim sap`, `interim mth6 sap`, `interim ado sap`, `interim ado mth6 sap` | a report body and synopsis for each of those four | the EUA cuts' documents not matched |

### 2.4 Gaps that limit a kit

From Pilot 7's analysis set page (section 1.5 commit, results of
2026-11-28) and the listings:

- **Licensed dictionaries.** WHODrug (WHODRUG DDE v202003) is not in the
  release: C4591001 ADCM's ATC and drug-name columns are outside, and
  11,940 of 19,925 ADCM rows of the BLA S1 cut. No MedDRA file is
  released; the coded terms stand in SDTM AE, and Pilot 7 lists no ADaM
  column as needing MedDRA. A decision that needs the dictionary itself (an
  SMQ, a version change) cannot be tested.
- **Values FDA redacted.** DM.BRTHDTC for every C4591001 subject (the age
  group columns of ADSL are outside); BNT162-01 ADSL AAGE (144 and 216
  cells); P301 RACESPY and BMIBL; dates in C4591001 ADMH and P301 ADCM;
  free text (DSTERM, SUPPEC, AERELTXT). 3,298 submitted ADaM cells in all.
- **JMP only.** 40 input files: P301 SDTM and ADaM of all three cuts
  (including every ADSL: "no XPT version" of them is in any zip, Pilot 7's
  `DECISIONS.md`), and four C4591001 files (CO, MH). Pilot 7 converts them
  with a port of JMPReader.jl (MIT).
- **Inputs the release lacks.** P301 S5 and S80 have SUPPFACE but no FACE,
  so 8 reactogenicity datasets cannot be built from their own cut; sponsor
  files not submitted (P301 ADSL, ADVS, ADCM); Pfizer's internal site
  registry (C4591001 ADXB STATE); EUA ADaM that read records the released
  EUA SDTM lacks.
- **None of these touches P201 Day 57**: Pilot 7 lists no absent input, no
  redacted cell and no JMP file for it. P201 Addendum 1 has 31 columns
  whose input is not released.
- **Families our catalog lacks.** P201's ADaM are ADSL (600 x 94), ADAE
  (301 x 126), ADVS, ADLB, ADCM, ADMH, ADEX, ADDV, ADSLSF and the vaccine
  datasets ADAR, ADARP7D, ADARSUM (reactogenicity), ADIS (immunogenicity),
  ADMB, ADCOV. catalog@3 has decisions for ADSL, ADAE and the BDS datasets
  (baseline, windows, time points), but the house open-default@3 has
  parent specs for ADSL, ADAE and ADVS only (review F4); the vaccine
  datasets have no decisions. The
  method registry (16 methods) has no geometric mean, exact binomial
  interval or vaccine efficacy estimate, so the immunogenicity and efficacy
  tables of these CSRs are out of reach for now.

### 2.5 URL stability and pins (R3)

HEAD on each of the 78 zips (section 4.4), 2026-12-08:

- All 78 answer 200 with a Content-Length that matches the listed size.
- No `x-amz-version-id` header: S3 versioning is not visible.
- 66 of 78 ETags are multipart (`"...-N"`): not a digest of the content.
- 45 of 78 were last modified more than 14 days after their production
  date (for example all `pd-production` files of 2021-11-17 to 2022-04-01
  carry 2022-05-06; `md-eua-090126.zip` of 2026-09-01 carries 2026-10-08).
  Whether the content changed is not known. An object can be replaced at
  the same URL.
- Pilot 7 records each member's rows and columns, not a hash.

So a URL is no pin. Proposed (ADR-043, decision 3): each member pinned by
SHA-256 at its first fetch; the zip's URL, Content-Length and ETag
recorded as the drift check; the member's CRC-32 from the zip directory
checked before the hash; a changed object fails `specfirst fetch --verify`
and is pinned again only on purpose.

## 3. Fit

### 3.1 The reproduction tier (ADR-042)

pvkit is adding a reproduction tier under ADR-042. On 2026-12-08 the
branch `track/pvkit` has no commit beyond main and `origin/track/pvkit`
does not exist; the session's uncommitted draft (`src/specfirst/reproduce.py`
in its worktree, read only) describes a kit that "holds no document and no
table", whose gold is a decision vector over a frozen catalog and house,
each record citing the line of the public program that built the
reference, and which compares each built dataset with the reference by
keys and explains every difference in `gold/exceptions.yaml`. (The brief
calls the tier D; the draft calls it tier R. Later that day ADR-042 was
committed on track/pvkit, `8afa911`: its text says R, its code D.)

PHMPT fits it closely: the released SDTM is the input, the sponsor's
submitted ADaM is a reference made "by another method" (the sponsor's SAS),
the sponsor's programs are released for three of the four studies, and
Pilot 7's analysis set already says which columns have every input. A
reproduction kit reads no SAP, so it spends nothing of a reading test.

### 3.2 A held-out reading test (ADR-041)

These are real documents and real data: Tier C by PLAN.md 6.1, which today
names one study (CDISCPILOT01). ADR-041 (on `origin/track/exam`) counts a
study of Tier B or C as held out (`{study: ID}` evidence, decision 3) and
refuses a new reading-note item whose only evidence is held out (rule 2).
Two consequences:

- A study used to build reproduction kits will be read by people (its
  programs, defines and, for gold, maybe its SAP). It cannot then serve as
  a first-contact reading test. One study must be reserved now, before
  anyone reads it.
- The PHMPT study IDs must join ADR-041's list of Tier C studies, and PLAN
  6.1 must name them (an owner-approved change; ADR-043 gives the text).

Limits for a reading test: these SAPs and CSRs have been public since 2022
to 2025 and much discussed, and Pilot 7 published specifications that
encode every derivation of all four studies since 2026-11-27. A model may
have seen them. A first-contact score here is weaker evidence than on a
sealed generated kit. And only the demography, disposition and AE tables
are within the method registry.

Which study to hold out: **BNT162-01**. It has no sponsor programs, so it
is the least useful for reproduction kits, whose gold cites program lines;
it has what a reading test needs (SAP, CSR, protocol, define, ADaM: 7
datasets, 14.7 M cells in the BLA cut, 1.23 GB of zips); its only absent
input is AAGE, redacted. The alternative is C4591001's adolescent 6-month
cut (a named SAP, a small download of 0.29 GB), but holding it out removes
the largest study (8 cuts) from reproduction, and its age groups cannot be
derived (birth dates redacted). This session read only Pilot 7's overview
and analysis-set pages about BNT162-01 (counts and the AAGE redaction), not
its study page, documents or specs.

### 3.3 Recommended first cut

**mRNA-1273-P201, Day 57 analysis (BLA 125752 S3; Pilot 7 `s3-d57`), as a
reproduction kit.**

1. Every input is released: Pilot 7 lists no absent input, no redacted cell,
   no carried column and no JMP file for it, so every difference is ours.
2. 35 sponsor ADaM programs are released (394 KB), and 3 key table outputs
   with their programs.
3. Small: a Phase 2a trial of 600 participants in three arms (placebo,
   mRNA-1273 50 or 100 micrograms; Pilot 7's `studies.yaml`); ADaM 281,564
   rows (26.3 M cells), SDTM 988,950 rows (15.3 M cells); the largest ADaM is
   ADAR, 110,009 x 97.
4. Pilot 7 reproduces all 15 datasets and reruns this study's datasets on
   each pull request that changes its reproduction (`ci: true`, and a
   weekly rerun of every cut): a maintained cross-check.
5. ADSL, ADAE and ADVS are the datasets the house open-default@3 has
   parent specs for. The other twelve (ADLB, ADCM, ADMH, ADEX, ADDV,
   ADSLSF and the six vaccine datasets) go to standard/BACKLOG.yaml as
   gaps, not built.
6. Addendum 1 of the same study is a later cut over it (14 of 15 specs are
   layers in Pilot 7): a ready second step.

### 3.4 Disk (ADR-034)

Measured 2026-12-08 (section 4.6): WSL disk 999.5 GB free of 1,081.1 GB;
the cache `/root/.local/share/specfirst/cache` 2.86 GB; drive C (the WSL
disk file) 466.4 GB free; drive D (the checkouts) 947.7 GB free.

| P201 Day 57 | Size | How |
| --- | --- | --- |
| members as released | 70.4 MB | the listing: 49 SDTM and other XPT files 42.2 MB, 6 SDTM zips 6.1 MB, 9 ADaM XPT 14.0 MB, 6 ADaM zips 8.1 MB (zipped ones compressed) |
| transfer, members by range | about 0.1 GB | the compressed members in the production zips |
| as XPT, uncompressed | about 0.5 GB (0.4 to 0.6 GB) | 9 unzipped ADaM files: 1.33 M cells in 14.0 MB, 10.6 bytes a cell; 26.3 M ADaM cells is about 0.28 GB; SDTM 15.3 M cells, at 10 to 20 bytes a cell 0.15 to 0.3 GB |
| documents | 0 for a reproduction kit; about 41 MB for a reading test | body 16, 16.1.1 10, 16.1.9 5, synopsis 3, ADRG 2, cSDRG 1, aCRF 1, define 1, key tables 2 (MB) |
| whole zips instead | 2.62 GB | `md-production-040125`, `-050125`, `-060225` |
| build outputs | under 1 GB | our ADaM and the comparison under build/ |

Floors of ADR-034 (`specfirst.resources.FLOORS`): `build` and `gate` 2 GB
free on each path they write and 2 GB on the host drive; `clean-clone` 8
GB, sized on a clone with its environment, cache and CORE of about 5 GB.
By members the cut adds at most about 0.6 GB to the cache: no floor
moves. By whole zips it adds 2.6 GB, so a clean clone would take about 7.6
GB, inside the 8 GB floor with 0.4 GB to spare: the floor would have to
rise.
Members only is recommended.

For scale: all 15 cuts touch 12.19 GB of zips; their ADaM alone, at 10.6
bytes a cell, would be about 78 GB as XPT. The large cuts (P301 s3, s5,
s80; C4591001 s1, s211-1mth, s135, s1-supp) are tens of GB each
uncompressed, and Pilot 7 splits datasets "too large for one run in 15
GB" (`studies.yaml`, `partitions`); the WSL machine has about 16.6 GB of
memory. They are out of scope until a cut is chosen and its memory planned.

### 3.5 What specfirst lacks for it

- A fetch kind for members of a zip over HTTP (today `specfirst fetch`
  clones git repositories at a commit). R2: Pilot 7's range reader and
  member map, adapted with the MIT notice.
- Perhaps `zipfile-deflate64` (Apache-2.0), if a member is Deflate64: a
  lock change, known at the first fetch.
- A second pin of Pilot 7 for `phmpt/` (commit 99050b9 or the head when
  pinned), as a new source name.
- yamaa 0.9.0, only to run Pilot 7's specs; not needed for a reproduction
  kit.
- Catalog entries and methods for vaccine trials (section 2.4): backlog.

## 4. Evidence (R8)

### 4.1 Pilot 7's licence files and head commit

```
$gh = "$env:LOCALAPPDATA\Programs\gh\bin\gh.exe"
& $gh api repos/RConsortium/submissions-pilot7-synthetic-data --jq ".default_branch, .license.spdx_id, .pushed_at, .size"
& $gh api repos/RConsortium/submissions-pilot7-synthetic-data/commits/main --jq ".sha, .commit.committer.date"
```
```
main
NOASSERTION
2026-12-01T16:13:09Z
48377
99050b9c5123c6aafa24f3947dba8dd652c6fe1d
2026-12-01T16:13:08Z
```
`LICENSE`, `LICENSING.md`, `phmpt/NOTICE.md`, `phmpt/README.md`,
`phmpt/DECISIONS.md`, `phmpt/yamaa.lock` and `phmpt/requirements.txt` were
read at that commit with `gh api .../contents/<path>?ref=99050b9...`; the
quotes in section 1.5 are from them. At 213cb6a (the commit specfirst
pins) `contents/phmpt` answers `gh: Not Found (HTTP 404)`. The tree at
99050b9 holds 606 files under `phmpt/` (20,452,324 bytes), 186 of them
resolved specs (12,820,502 bytes); `git/trees` was not truncated.

### 4.2 phmpt.org has no terms page

In the browser, on https://phmpt.org/privacy-policy/ after the page had
passed the site's browser check, a page script run once by hand (same
origin; no program of specfirst requested phmpt.org):

```
for p in /terms-of-use/ /terms/ /terms-and-conditions/ /terms-of-service/ /legal/ /disclaimer/ /about/ /robots.txt: fetch(p)
```
```
/terms-of-use/ -> 404 | Page Not Found
/terms/ -> 404 | Page Not Found
/terms-and-conditions/ -> 404 | Page Not Found
/terms-of-service/ -> 404 | Page Not Found
/legal/ -> 404 | Page Not Found
/disclaimer/ -> 404 | Page Not Found
/about/ -> 404 | Page Not Found
/robots.txt -> 200  (Disallow: /wp-admin/ ; Disallow: /wp-content/uploads/wpforms/ ; Sitemap: https://phmpt.org/sitemap_index.xml)
```
The sitemap's page list: `/`, `/media-inquiries/`,
`/multiple-file-downloads/`, `/privacy-policy/`, `/pfizer-12-15-documents/`,
`/moderna-documents/`, `/pfizer-16-plus-documents/`,
`/pfizer-court-documents/`, `/pfizer-12-15-and-moderna-court-documents/`,
`/members/`, `/document-search/`.

### 4.3 A scripted client gets a browser check

```
curl -s -A "Mozilla/5.0" -o multiple-file-downloads.html https://phmpt.org/multiple-file-downloads/
```
```
1415 bytes: <title>Just a moment...</title> ... <h1>Checking your browser...</h1>
```
The check was not worked around; the listing was read in the browser.

### 4.4 HEAD of the 78 zips

The 78 rows (name, production date, listed size, link) were read from the
listing's table in the browser and written to a scratch file. Then, for
each:

```
curl -sS -I --max-time 30 "$url"   # status, Content-Length, ETag, Last-Modified, x-amz-version-id
```
Summary (`cutzips.py`, a scratch script outside the repository):
```
all 78 zips: 20.23 GB; largest pd-production-100123.zip 1.4 GB
multipart etags: 66 of 78
re-uploaded more than 14 days after the production date: 45
```
Every zip answered 200; none sent `x-amz-version-id`. The three zips of
the first cut:
```
md-production-060225.zip  1 GB     200  1087853654  "a32770e7e5253fbd5d4300eb46b0397f-64"  Fri, 06 Jun 2025 14:40:52 GMT
md-production-050125.zip  796 MB   200  835113192   "dad719eeeb532a16e5f71a466f5468d8-49"  Thu, 22 May 2025 14:43:18 GMT
md-production-040125.zip  667 MB   200  698950743   "7a19867c785081d4fe530e5e9f444cb6-41"  Wed, 09 Apr 2025 21:43:30 GMT
```

### 4.5 The cuts from Pilot 7's member map

`sources.csv`, `programs.csv` and `zips.txt` of Pilot 7 (MIT, commit
99050b9) were summed by study and cut (`inv.py`, `cutzips.py`, scratch
scripts outside the repository):

```
study,cut,sdtm,adam,define,xpt,jmp,zips,adam_rows,adam_cells,sdtm_rows,sdtm_cells,programs,program_bytes
bnt162-01,125742,44,5,1,49,0,10,137960,14727000,434670,9934546,0,0
bnt162-01,27034,41,7,1,48,0,1,88821,9116819,237294,5033107,0,0
c4591001,s1,44,11,1,55,0,11,5584080,586828917,11906167,229975565,25,1379081
c4591001,s1-ia,48,3,0,50,1,2,723704,46272541,7503968,143845389,0,0
c4591001,s1-safety-fa-eff,50,9,1,58,1,2,3419012,325117623,8302824,157379689,0,0
c4591001,s1-supp,11,4,0,15,0,7,2617728,360903405,7340403,151176107,0,0
c4591001,s135,50,11,1,59,2,2,5584080,586582647,11626250,216669767,0,0
c4591001,s211-1mth,50,11,1,61,0,7,5584080,586976721,11626250,216669767,0,0
c4591001,s211-6mth,43,9,1,52,0,3,174496,13120746,1498470,29251536,0,0
c4591001,s6,3,2,1,5,0,1,49237,10829684,177363,4351748,0,0
c4591001,s9-safety-fa-eff,2,0,0,2,0,1,0,0,128858,2126157,0,0
mrna-1273-p201,s3-add1,54,15,1,69,0,4,310180,29833208,859330,14400544,26,334146
mrna-1273-p201,s3-d57,55,15,1,70,0,3,281564,26328706,988950,15285485,35,394053
mrna-1273-p301,s27,8,0,0,8,0,4,0,0,8068001,204132961,0,0
mrna-1273-p301,s3,54,25,1,66,13,11,18405775,2218492484,20279410,398711509,34,470328
mrna-1273-p301,s5,49,19,1,56,12,8,14832356,1294907149,9242668,169986887,36,373543
mrna-1273-p301,s80,49,18,1,56,11,8,14363364,1239251009,8749228,158682184,30,331742
total rows of manifest: 832 zips: 43
```
(BNT162-01 125742 cites 5 ADaM files of its own; Pilot 7 counts 7 datasets
for the cut.) Zips touched by all cuts: 43, 12.19 GB.

### 4.6 Free disk and the cache

```
wsl -d Ubuntu-24.04 -u root -- bash -c "df -B1 --output=avail,size /root/.local/share/specfirst | tail -1; du -sb /root/.local/share/specfirst/cache | cut -f1"
Get-PSDrive C, D
```
```
999536959488 1081101176832
2863209323
C 466.4
D 947.7
```

### 4.7 Document listings

In the browser, the DataTables rows of
https://phmpt.org/moderna-documents/ (2,964),
https://phmpt.org/pfizer-16-plus-documents/ (2,369) and
https://phmpt.org/pfizer-12-15-documents/ (487) were filtered by file name
(SAP, synopsis, body, protocol, 16.1.9; P201's section 14). The names in
section 2.3 are from that output; sizes are the listing's. P201 Day 57 by
kind: 47 SDTM XPT 37.2 MB, 2 other XPT 5.0 MB, 6 SDTM zips 6.1 MB, 9 ADaM
XPT 14.0 MB, 6 ADaM zips 8.1 MB, 35 program texts 0.4 MB.

## 5. URLs

phmpt.org (read 2026-12-08): https://phmpt.org/,
https://phmpt.org/privacy-policy/, https://phmpt.org/multiple-file-downloads/,
https://phmpt.org/moderna-documents/,
https://phmpt.org/pfizer-16-plus-documents/,
https://phmpt.org/pfizer-12-15-documents/,
https://phmpt.org/pfizer-court-documents/,
https://phmpt.org/pfizer-12-15-and-moderna-court-documents/ (in the
navigation, not read), https://phmpt.org/robots.txt,
https://phmpt.org/sitemap_index.xml, https://phmpt.org/page-sitemap.xml;
404: https://phmpt.org/terms-of-use/, https://phmpt.org/terms/,
https://phmpt.org/terms-and-conditions/,
https://phmpt.org/terms-of-service/, https://phmpt.org/legal/,
https://phmpt.org/disclaimer/, https://phmpt.org/about/.

S3 (HEAD only): https://mdata0612.s3.us-east-2.amazonaws.com/mdocs/multiple/<name>.zip,
https://pdata0916.s3.us-east-2.amazonaws.com/pdocs/multiple/<name>.zip (and
`pdocs/060123/`, `pdocs/080122/`, `pdocs/110123/` for three of them),
https://p1215data0612.s3.us-east-2.amazonaws.com/pdocs/multiple/<name>.zip;
the 78 names are those of the listing and of Pilot 7's
`phmpt/inputs/zips.txt`; the 43 of the 15 cuts are those that
`phmpt/inputs/sources.csv` cites. The first cut's three:
https://mdata0612.s3.us-east-2.amazonaws.com/mdocs/multiple/md-production-040125.zip,
https://mdata0612.s3.us-east-2.amazonaws.com/mdocs/multiple/md-production-050125.zip,
https://mdata0612.s3.us-east-2.amazonaws.com/mdocs/multiple/md-production-060225.zip.

Pilot 7: https://rconsortium.github.io/submissions-pilot7-synthetic-data/phmpt/,
https://rconsortium.github.io/submissions-pilot7-synthetic-data/phmpt/analysis-set/,
https://rconsortium.github.io/submissions-pilot7-synthetic-data/phmpt/methods/,
https://github.com/RConsortium/submissions-pilot7-synthetic-data (commit
99050b9c5123c6aafa24f3947dba8dd652c6fe1d: `LICENSE`, `LICENSING.md`,
`phmpt/NOTICE.md`, `phmpt/README.md`, `phmpt/DECISIONS.md`,
`phmpt/studies.yaml`, `phmpt/yamaa.lock`, `phmpt/requirements.txt`,
`phmpt/inputs/zips.txt`, `phmpt/inputs/sources.csv`,
`phmpt/inputs/programs.csv`, `phmpt/scripts/fetch_phmpt.py`; located only:
`phmpt/scripts/site/httpzip.py`), through
https://api.github.com/repos/RConsortium/submissions-pilot7-synthetic-data.

Law and policy:
https://www.justice.gov/archives/oip/blog/foia-update-oip-guidance-copyrighted-materials-and-foia,
https://www.ecfr.gov/current/title-21/chapter-I/subchapter-F/part-601/subpart-F/section-601.51,
https://www.fda.gov/about-fda/about-website/website-policies. The DOJ OIP
summary of No. 22-0915 (May 9, 2023) is on justice.gov under `/oip/`; its
address holds a person's name and is kept in the session's shared notes.

Packages: https://pypi.org/pypi/zipfile-deflate64/json,
https://pypi.org/pypi/pyreadstat/json.

## 6. Not checked, and open

- No document was opened: that 16.1.9 holds P201's SAP, whether the CSR
  bodies hold the section-14 tables, and which documents go with the EUA
  cuts are not confirmed.
- Whether any member of the first cut is Deflate64.
- Whether the content of the 45 late-modified objects changed.
- The legal points marked unclear in section 1: the owner's check.
- ADR-042 was not yet committed when this was written; section 3.1 rests
  on pvkit's uncommitted draft and on the brief (committed on track/pvkit
  as `8afa911` later that day).
