# Third-party sources

Rule 1 of PLAN.md section 2.1: public sources only, and every imported file
is recorded here with URL, commit and license.

## Imported files

No third-party study data or document is committed to this repository. The
sources below are fetched by `specfirst fetch` into an ignored cache and are
read there (rule 4, E20).

Code adapted from a source, with its license:

| File here | Adapted from | Commit | License | What changed |
| --- | --- | --- | --- | --- |
| `src/specfirst/machine/lineage.py` | https://github.com/RConsortium/submissions-pilot7-synthetic-data `.github/scripts/study_dashboard/references.py` and `.github/scripts/study_dashboard/lineage.py` | 213cb6ab3adc51abe4295cbbc546c0e6d46c3df8 | MIT (Pilot 7 `LICENSE`: original Pilot 7 code). Copyright notice and license text: `third_party/licenses/PILOT7-MIT.txt` | The rules that decide what an expression reads are unchanged. Added: the place of every read as a JSON pointer, unknown bare names, datasets read as a whole. Removed: source spans computed from YAML text. ADR-001, item 7. |
| `src/specfirst/machine/runner.py` | https://github.com/RConsortium/submissions-pilot7-synthetic-data `.github/scripts/resolved_specs.py`, the function `relocate` | 213cb6ab3adc51abe4295cbbc546c0e6d46c3df8 | MIT. Copyright notice and license text: `third_party/licenses/PILOT7-MIT.txt` | The function `_relocate` walks the same fields of a resolution. One direction only (absolute to relative); each distinct file is resolved once. The rest of the file is ours. |

Specifications and templates written for this repository that take over
idioms of a source. No file and no passage was copied; the table records
where a way of writing a rule comes from.

| Files here | Idiom taken from | Commit | License |
| --- | --- | --- | --- |
| `standard/houses/open-default@<n>/adam/*.yaml`, `standard/catalog@<n>/templates/*.yaml` (yamaa parent specs and fragments; version 2 is a copy of version 1 with changes of our own, ADR-020) | Pilot 7 `spec/yamaa/pilot-program/adsl_v1.yaml` and `adae_v1.yaml` (first-occurrence flags by a filtered row number; the earliest exposure date as the minimum of the date text; lookups that keep the first or last record) and `cdiscpilot01/spec/yamaa/advs.yaml` (the end-of-treatment record as a second row template that repeats one collected record) | 213cb6ab3adc51abe4295cbbc546c0e6d46c3df8 | MIT (Pilot 7 `LICENSE`); text in `third_party/licenses/PILOT7-MIT.txt` |
| the same files | yamaa `benchmarks/adam-adae-partial-dates` (a completed date not before the treatment start), `adam-adae-onset-emergence` (a window after last exposure), `adam-adlb-closest-visit` (rank by distance from the target day), `adam-adae-post-dose-window` (a range lookup with `between`) | 93a6757594988fddc9b05d220d5f53deb5085d50 | MIT (yamaa `LICENSE`) |
| `standard/houses/open-default@<n>/ars/*.yaml` (ARS templates; version 2 is a copy of version 1 with changes of our own, ADR-020) | CDISC ARS `workfiles/examples/ARS v1/Common Safety Displays.json`: the way analysis sets, groupings, data subsets, methods, analyses and the list of contents are laid out and named. IDs and texts are ours; no result value is taken | 2c9b4b68724386e8f91dc576724855af7fafac65 | MIT for code, CC BY 4.0 for content (as PLAN.md appendix A records it) |

`tests/pilot` (A5-adapted) compares our Python files with the Python files
of the cached sources line by line and fails when a file that is not in
this table shares more than a few lines with one of them: a row that is
missing cannot be found by reading the table.

## Pinned sources

`sources.yaml` is the machine-readable form; a test keeps it, this file and
appendix A of PLAN.md in agreement. "Confirmed" is what base-0 found in each
repository at the pinned commit on 2026-11-11.

| Name | Repository | Commit | License in the plan | Confirmed in base-0 |
| --- | --- | --- | --- | --- |
| p7 | https://github.com/RConsortium/submissions-pilot7-synthetic-data | 213cb6ab3adc51abe4295cbbc546c0e6d46c3df8 | MIT for code; study data excluded | `LICENSE` is MIT with the scope "original Pilot 7 code and documentation only". `LICENSING.md` excludes all study data and imported documents; CDISC pilot material stays under CDISC terms (`LICENSE-CDISC.txt`). |
| yamaa | https://github.com/elong0527/yamaa | 93a6757594988fddc9b05d220d5f53deb5085d50 | MIT | `LICENSE` is MIT (yamaa contributors). |
| ars | https://github.com/cdisc-org/analysis-results-standard | 2c9b4b68724386e8f91dc576724855af7fafac65 | MIT for code, CC BY 4.0 for content | `LICENSE` is MIT. No CC BY 4.0 statement was found in the repository's text files; see the note below. |
| p6 | https://github.com/RConsortium/submissions-pilot6-adams-tlfs | a4f85c95cfef1f6aa27795362630f8ae43210185 | no license file: fetch, never redistribute | No license file at any depth. Its data folders hold DVC pointers only; `documents/CSR.pdf` and `documents/SAP.pdf` are real files. |
| atorus | https://github.com/atorus-research/CDISC_pilot_replication | fc8d658d7709aac0cccd753d0ca9ae6726090a61 | MIT | `LICENSE` is MIT (Atorus Research). |
| phuse | https://github.com/phuse-org/phuse-scripts | 398a6d33ced9359ffb58c46650a6d488811176b1 | MIT-style for code; pilot data under CDISC terms | `LICENSE.md` is the MIT permission text without the "MIT License" title. It says nothing about the pilot data. |
| c360i | https://github.com/cdisc-org/360i | 24bd98bdcea3db3046436e6a749bbbc92196fe12 | MIT for code, CC BY 4.0 for content | `LICENSE` is MIT. No CC BY 4.0 statement was found in the repository's text files; see the note below. |
| acdc | https://github.com/cdisc-org/analysis-concepts | 739344ca31203bb502efeee2b855286e17977be6 | MIT | `LICENSE` is MIT. |
| siera | https://github.com/clymbclinical/siera | 9208a9b6a00876f13d2b17f01aa318290c066674 | MIT | `DESCRIPTION` says "MIT + file LICENSE"; `LICENSE.md` is MIT (siera authors). |
| cardinal | https://github.com/pharmaverse/cardinal | b1fe03a760a1ca3b4610830ba64be5bd3e6ff4a5 | Apache-2.0 | `LICENSE.md` is Apache License 2.0; `DESCRIPTION` says "Apache License (>= 2)". |
| pharma-skills | https://github.com/RConsortium/pharma-skills | e5db96d54ef5a79cbfd06e2339a3351e4583f8da | MIT per skill folder | No license file at the root. Each of the 15 skill and automation folders has its own `LICENSE`; all 15 are MIT. |
| pharmaverseraw | https://github.com/pharmaverse/pharmaverseraw | e0771afea8bead7e64bc7cf2ff53ef8b638c6c1b | Apache-2.0 | `LICENSE.md` is Apache License 2.0; `DESCRIPTION` says "Apache License (>= 2.0)". |
| c360i-pocs | https://github.com/lexjansen/cdisc360i-pocs | 9f6de449cbff0c3f16fb10a93e4e79c7cd6ad43e | MIT | `LICENSE` is MIT (Lex Jansen). |
| pharmaversesdtm | https://github.com/pharmaverse/pharmaversesdtm | 0357d9c44f22d2665db2c746fc7aa13b01be736b | Apache-2.0; CDISC pilot sets under CDISC terms | Tag v1.6.0. API: `Apache-2.0` (`LICENSE.md`). `DESCRIPTION`: "License: Apache License (>= 2.0)". `README.md`: "Some test datasets have been sourced from the CDISC pilot project" and "other datasets have been constructed ad-hoc by the {admiral} team". |
| pharmaverseadam | https://github.com/pharmaverse/pharmaverseadam | c7d3881173b01504286cf6784622420401ddaa41 | Apache-2.0 | Tag v1.4.0. API: `Apache-2.0` (`LICENSE.md`). `DESCRIPTION`: "License: Apache License (>= 2)". `README.md`: the ADaM "is populated by an script that executes the `{admiral}`" templates and those of six extension packages. |
| admiral | https://github.com/pharmaverse/admiral | 3d82115b59ffc8ed1b1e15a39f0a96021ec85f4a | Apache-2.0 | Tag v1.5.0. `LICENSE.md` is Apache License 2.0; `DESCRIPTION`: "License: Apache License (>= 2)". `R/data.R` on `admiral_adsl`: "Derived from the `dm` and `ds` datasets using `{admiral}`". |
| phmpt-p201 | https://mdata0612.s3.us-east-2.amazonaws.com/mdocs/multiple/ | zips md-production-040125.zip (698950743 bytes, ETag 7a19867c785081d4fe530e5e9f444cb6-41) and md-production-050125.zip (835113192 bytes, ETag dad719eeeb532a16e5f71a466f5468d8-49); the kits pin it as b12f95f73b3920fb860df93296ffea68d8f630e7bdf23c07e01a33202068b428 (`zips_pin`) | no licence found: fetch, never redistribute (ADR-043) | The evidence of the candidate row "PHMPT Full Productions" below, read 2026-12-08: no terms of use, no licence for the sponsors' documents, programs or datasets. Both objects answered 200 with these sizes and ETags on 2026-12-08 and 2026-12-09. |

The last three rows were the candidates pharmaversesdtm and pharmaverseadam
of issue #55 and a third source added with them; real-6 pinned them for
the reproduction kit `pharmaverse-generic` (ADR-042) on 2026-12-08, with
the base session's approval for the owner under the owner's standing
answer for that wave. Their "Confirmed" cell is what was read at the
pinned commit on 2026-12-08, not in base-0. The sets of pharmaversesdtm
taken from the CDISC pilot, and what pharmaverseadam and `admiral_adsl`
derive from them, stay under CDISC's terms for the pilot data whatever the
packages' license says, as for p7 and phuse: fetched, never committed. The
kit pins 15 of their files by SHA-256 (`kits/pharmaverse-generic/kit.yaml`):
six SDTM sets, three ADaM sets, `admiral_adsl`, three templates and two
functions of admiral.

The row `phmpt-p201` is the candidate "PHMPT Full Productions" below,
pinned by phmpt-1 (ADR-047) on 2026-12-09 with the base session's approval
for the owner. It is a source of zips, not a repository: `specfirst fetch`
reads only the members the kit `mrna-1273-p201-d57` names, by HTTP range
from the S3 objects phmpt.org links (never from phmpt.org), after each
zip's size and ETag are found as pinned; each member is pinned by SHA-256 in
`kits/mrna-1273-p201-d57/kit.yaml`. Nothing of it is committed, and no
report quotes more of it than ADR-043's decision 1 allows. Its
`ci_fetchable` is false: its terms for reuse are unclear.

Note on ars and c360i. The plan lists "CC BY 4.0 for content" for the two
CDISC repositories. At the pinned commits only the MIT `LICENSE` file states
a license; a search of their Markdown, text, YAML and HTML files for
"CC BY" and "Creative Commons" found nothing. No file of either repository
is committed or redistributed. Single values of the ARS example are quoted
where a difference has to be named: the 25 embedded values of
`kits/cdiscpilot01/gold/exceptions.yaml`, the same values in the issue
draft `docs/upstream/`, three embedded values in
`tests/unit/test_results.py` (one of them also in a vector of the display
rule), and the formatted values named in the reports. The IDs of its
analyses, operations and groups are used as names throughout. Importing
content from them beyond that needs the terms confirmed with CDISC first.

## Pinned files

| Source | Path | SHA-256 | Used for |
| --- | --- | --- | --- |
| ars | `workfiles/examples/ARS v1/Common Safety Displays.json` | 90358dd60d687332f2138aa50435b4050fa91be3f52958169229daa269fe31b3 | the ARS v1 example of E2 to E5; the hash is the one in appendix A |
| p6 | `documents/CSR.pdf` | 0cab016c76abb3dcaef31110611c95dbd9cd00df083b35e6d28fd69fca0d842d | the CSR of CDISCPILOT01 (492 pages); recorded in base-0 |
| p6 | `documents/SAP.pdf` | 210b7f1fdb0fd95e1b00b64fe1c7527d0000bd4e66b6ae31fdc08e2741af1bc7 | the SAP of CDISCPILOT01; recorded in base-0 |

A kit manifest pins more files of these sources, each by SHA-256
(`kits/<kit>/kit.yaml`). The kit `cdiscpilot01` pins 64 files of p7 and two
of ars: the example above and `project/jsonschema/ars_ldm.schema.json`, the
JSON Schema generated from the ARS model. They are assembled into the
ignored `build/` folder and never committed. The ARS file with our own
results in place of the embedded ones (`gold/ars/` of a build) is derived
from the example and stays in `build/` as well.

## Candidate sources (issue #55): not pinned

None of the sources below is in `sources.yaml`, none is fetched, and no kit
names one. Each row waits for the owner's check of its terms (ADR-035);
only then is a source pinned, by a commit, with a row under "Pinned
sources". The evidence is quoted as it was read on 2026-12-07: the GitHub
REST API (`repos/<owner>/<name>`, the field `license.spdx_id`), the files
named, and the sources' own public pages. Nothing was downloaded, no
account was made and no terms were accepted to read it. The first two
candidates of this table, pharmaversesdtm 1.6.0 and pharmaverseadam 1.4.0,
are pinned since real-6 (2026-12-08) and have their rows under "Pinned
sources", with the evidence quoted here. The rows of the PHMPT releases and
of Pilot 7's PHMPT reproduction are those of ADR-043, read on 2026-12-08,
written here by phmpt-1 before its pin (ADR-047). The first is pinned since
phmpt-1 as `phmpt-p201`, with its row under "Pinned sources"; the second is
not pinned (ADR-047, decision 4).

The rules for every new source (ADR-035):

1. A row here with the evidence of its terms, quoted, before a pin.
2. `ci_fetchable` in `sources.yaml`: `false` for a source behind terms, a
   login or a registration, or one whose terms for reuse are unclear
   (ADR-043, ADR-047). `specfirst fetch` skips such a source in CI
   and names it; on the owner's machine it is held to its pin like any
   other.
3. Nothing is redistributed from a source without an open license, and no
   study data or document of any source is committed (rule 4).
4. A study is named in the repository only by the ID its public source
   gives it, as the pilot is.

| Candidate | Where | Seen at | License evidence, quoted | `ci_fetchable` | Proposed use and limits |
| --- | --- | --- | --- | --- | --- |
| R Consortium submission pilot 1 | https://github.com/RConsortium/submissions-pilot1 and https://github.com/RConsortium/submissions-pilot1-to-fda | commits ba1d3e7af60e281def02df11c76c64f8352526f4 and dc0d2430e4b8062c29fdff60477da5e6e900e60d | First repository: API `GPL-3.0` (`LICENSE.md`); `DESCRIPTION`: "License: GPL (>= 3)"; `README.md`: "The source dataset is in the `adam/` folder. The original data is from the PHUSE Github repository". Second repository (the package as submitted): the API reports no license. | true | More references for the same study (ADaM, tables, ADRG), not a new study: a cross-check of the pilot kit. GPL code is fetched and may be run; none of it is copied or adapted into this MIT repository. The repository without a license: fetch, never redistribute, as p6. |
| R Consortium submission pilot 3 | https://github.com/RConsortium/submissions-pilot3-adam and https://github.com/RConsortium/submissions-pilot3-adam-to-fda | commits 780d49574129e5522925d7109db5b1175a85e71c and 1af41d82f17ee00c62930137e33cebed4e59e25c | First repository: API `GPL-3.0`; `DESCRIPTION`: "License: GPL (>= 3)". Second repository: the API reports no license. | true | As pilot 1: ADaM built with R from the pilot's SDTM. The same limits. |
| R Consortium submission pilots 4 and 5 | https://github.com/RConsortium/submissions-pilot4-container, https://github.com/RConsortium/submissions-pilot4-webR, https://github.com/RConsortium/submissions-pilot5-datasetjson, https://github.com/RConsortium/submissions-pilot5-datasetjson-to-fda | commits 42fc532c79fde6678b1311608b2cc4cf6218102b, a039c58ba5041267bbe7ec059c0a8b004cce1326, 5b63261496f504b4d7fb8baa5155367881451393, 0801a04c25ed7eb6ab3b324153321b906b77d76b | The API reports no license for the first three and `GPL-3.0` (`LICENSE`) for the fourth. | true | Checks of form (Dataset-JSON, the packaging) on the same study. Without a license: fetch, never redistribute. |
| PHUSE Test Data Factory | https://github.com/phuse-org/TestDataFactory | commit 0557319912669dd7ee0fd3b9cf020e187166c844 (last push 2021-12-07) | The API reports no license and the root holds no license file. `README.md`: "We will use this repository to share the source datasets and also to upload the modified / updated datasets". No statement of terms for the data was found. | true, once the owner has found the terms | The pilot's SDTM and ADaM brought up to date, not new studies; pilot 1 above reads the copy in the pinned source phuse (`data/adam/TDF_ADaM_v1.0.zip`). Fetch only, never redistribute. |
| NIDA Data Share (NIDA CTN) | https://datashare.nida.nih.gov/ | pages `/`, `/content/registration-agreement` and `/content/data-share-policy` | "Prior to downloading any study data, the user will be prompted to complete a registration agreement for data use." The agreement asks the user "not to transfer any portion of the received data, with or without charge, to any other entity or individual". No license is named. On the day it was read the site said that access to the data was paused. | false | Real protocols and data: the transfer test of Tier B. On the owner's machine only, after the owner has registered and accepted the agreement; nothing of the data or derived from single records is committed; scores only, as ADR-016. |
| Project Data Sphere | https://data.projectdatasphere.org/ | pages `/projectdatasphere/html/home` and `/projectdatasphere/html/terms` | Home: "Register now for full access to our datasets". Terms of Use: "No part of any content or software that is intended for access only by registered users may be accessed, used, copied, downloaded or stored in a retrieval system by anyone who is not a registered user." The privacy text names an "Online Services User Agreement" with "contractual obligations and restrictions"; it is shown at registration and was not read. | false | Mostly comparator arms of oncology trials, few documents. Last; on the owner's machine only, after the owner has read and accepted that agreement; nothing derived is committed. |
| PHMPT Full Productions (FOIA releases of COVID-19 vaccine submissions) | https://phmpt.org/multiple-file-downloads/; the 78 zips on `mdata0612`, `pdata0916` and `p1215data0612` `.s3.us-east-2.amazonaws.com` | listing, privacy policy, sitemap and the HEAD of every zip, 2026-12-08 | No terms of use: seven usual paths answer 404 and the sitemap lists none. Footer: "Copyright (c) Public Health and Medical Professionals for Transparency 2025." The records are FDA's FOIA production; 21 CFR 601.51(e) makes such data "immediately available for public disclosure", a rule of disclosure, not a licence. DOJ OIP (FOIA Update Vol. IV, No. 4): "The Copyright Act regulates only the reproduction and distribution of documents, not access to them". No licence found for the sponsors' documents, programs or datasets. | false (point E) | Reproduction kits (ADR-042), first mRNA-1273-P201 Day 57; BNT162-01 held out for reading. Members by range from S3, pinned by SHA-256; never committed; aggregate results only; no participant-level value or subject identifier; phmpt.org itself is never scripted. |
| Pilot 7 PHMPT reproduction | https://github.com/RConsortium/submissions-pilot7-synthetic-data, folders `phmpt/` and `docs/phmpt/` | commit 99050b9c5123c6aafa24f3947dba8dd652c6fe1d | `LICENSE`: MIT, scope "Original Pilot 7 code and documentation only." `LICENSING.md`: "The code, specifications and generated pages in these folders are original work under the root MIT License", except `phmpt/scripts/convert_jmp.py`, a port of the MIT-licensed JMPReader.jl. `phmpt/NOTICE.md`: "This folder holds no PHMPT material". API: `NOASSERTION`. | true | Member map, analysis set and differences as the starting exceptions; not its range reader (ADR-047, decision 4: the range reader is ours; said after phmpt-1's review, pass 1, F13). Specs read, not run (yamaa 0.9.0). |

What the table does not settle, for the owner's check: whether the terms
of the CDISC pilot data allow each use above (the repository
`cdisc-org/sdtm-adam-pilot-project` reports no license through the API and
holds a disclaimer as a PDF at its root, which was not read here); the
terms of the PHUSE data; and the two agreements behind a registration.

## Engines and libraries

Python and R packages are dependencies, not imported files. Their exact
versions are in `env/requirements.lock` and `env/r-packages.lock`. The
engine PLAN.md pins is yamaa 0.7.0 from PyPI (MIT).

`env/engines.json` is the engine manifest (ADR-036): each engine file with
its version, SHA-256, source and license. All but one are files of this
repository. The one is the yamaa wheel, named in `env/engine-files.txt` by
its URL on PyPI and by a SHA-256 that `env/requirements.lock` holds; a
release carries a copy of it as an asset, under yamaa's MIT license: the
wheel holds that text and the notices of its components
(`yamaa-0.7.0.dist-info/licenses/`). It is fetched, never committed.

The R result engine in `r/specfirstr/` (ADR-002) uses base R and jsonlite
(MIT). siera (MIT), cards and cardx (Apache-2.0) are in the lock and were
tried for ADR-002 (`evidence/adr002_siera_trial.sh`); the engine does not
load them, and no code or template of theirs is copied into this
repository. The trial runs scripts that siera generates in a scratch
folder; they are not kept.

## CDISC CORE and the standards of generated data (gen-1a)

CDISC CORE checks the SDTM that the generator writes. It is an engine, not
an imported file: `env/core-source.txt` pins the repository
https://github.com/cdisc-org/cdisc-rules-engine at the tag `v1.0.0`, commit
`f3282a0d870bbdf57e326e9992cceea3ed0d9af5` (MIT, `LICENSE`: "Copyright (c)
2022 cdisc"), and `env/core-requirements.lock` pins the Python packages it
runs with. Both are installed outside the repository; nothing of CORE is
committed (docs/decisions/ADR-006.md). The cache that the repository ships
at that commit holds the conformance rules, CDISC Controlled Terminology and
the library metadata of the implementation guides.

Facts of public standards that the generator writes into every dataset. No
file was copied; the table records where each fact was read.

| Files here | Fact | Read from |
| --- | --- | --- |
| `src/specfirst/gen/sdtm.py` | names, labels, order and core status of the SDTM variables of eleven domains, the dataset labels and structures: SDTMIG v3.4 (SDTM v2.0), CDISC | the library metadata in CORE's cache (`resources/cache/standards_details.pkl`, key `standards/sdtmig/3-4`), commit above; CORE checks the datasets against the same metadata |
| `src/specfirst/gen/terms.py` (`CT`, `TS_PARAMETERS`) | submission values and NCI codes of the controlled terms the generator writes: CDISC Controlled Terminology for SDTM, package 2025-09-26, published by NCI EVS | CORE's cache (`resources/cache/sdtmct-2025-09-26.pkl`), commit above |
| `src/specfirst/gen/sdtm.py` (`_ts`, `study_codelists`) | the NCI codes of the values of the trial summary parameters (TSVALCD, for example C49487 for N, C82639 for PARALLEL, C15601 for PHASE II TRIAL) and of the codelists TSPARMCD (C66738) and TSPARM (C67152): the same package | the same file of CORE's cache; the gate looks every code up in it (`specfirst.gen.gate.term_problems`) |
| `src/specfirst/gen/datasetjson.py` | the attributes of a Dataset-JSON v1.1 file (CDISC) | the SDTM files of the CDISC pilot study as Dataset-JSON in the pinned source `c360i` (`data/source/LZZT/sdtm/*.json`), commit 24bd98bdcea3db3046436e6a749bbbc92196fe12, read only |
| `src/specfirst/gen/define.py` | the elements and attributes of Define-XML v2.1 (CDISC) | the published specification; CORE reads the result as Define-XML 2.1.0 |
| `src/specfirst/gen/design.py`, `pgfix.py` | class and attribute names of USDM v4 (CDISC DDF): StudyArm, StudyEpoch, StudyElement, Encounter, StudyIntervention, AnalysisPopulation | `data/protocol/LZZT/usdm/CDISC_Pilot_Study_v4.json` of the pinned source `c360i`, same commit, read only |

Everything else in generated studies is invented by the generator: the
study, the drug, the subjects, the sites and every value. The adverse event
dictionary (`src/specfirst/gen/terms.py`) is the generator's own: common
event names in five levels with made-up codes. It is not MedDRA, which
needs a license; Define-XML names it "SPECFIRST EVENT TERMS". No data of
a real study enters a generated study: the pilot files named above were
read for the form of a file, never for a value.

The gate gen-1a was first tried on copies of the pilot's Dataset-JSON
files, outside the cache, to learn the form of a CORE report and to tell
what CORE reports for any data. The copies were scratch files and are gone.

## Other public documents

Listed in appendix A of PLAN.md: the FDA Standard Safety Tables and Figures
Integrated Guide and MAPP 6025.9, the 360i roadmap posts, and the Claude
Code documentation. None is fetched or committed.

Read for gen-1a and not fetched or committed: the documentation of CDISC
CORE at the pinned commit (`docs/quick-start.md`, `docs/cli-reference.md`,
`docs/PYPI.md`, `pyproject.toml`) and the page of its release v1.0.0.
