# Kit cdiscpilot01

CDISCPILOT01, the CDISC SDTM/ADaM pilot study, as Pilot 7 stages it: the
tier C kit of PLAN.md section 6.1, the reproduction anchor of D1 and D2.

This folder holds `kit.yaml`, this file and the files of our own that the
manifest names: `gold/exceptions.yaml` and one exceptions file per part of
real-4 in `gold/exceptions/` (ADR-044, decision 6), one layout per output in
`gold/layout/`, the reporting events of the efficacy tables in
`gold/events/` and their decision records in `gold/decisions/` (real-5a,
ADR-015; real-5b, its amendment), and the sign-offs and the change log of
the reference records, `gold/signoffs.jsonl` and `gold/references.log.jsonl`
(issue #39, ADR-032), and, once a part of real-4 names `build.own_project`,
a yamaa project of our own and its specifications in `gold/adam/` (ADR-044,
decision 5). It holds nothing else. The study data and documents are not
ours to redistribute
(rule 4 of PLAN.md section 2.1, E20). They are fetched at pinned commits and
assembled on demand:

```bash
specfirst fetch                      # Pilot 7, Pilot 6 and the ARS repository, into the cache
specfirst kit assemble cdiscpilot01  # copy 70 files, checking the SHA-256 of each
specfirst build cdiscpilot01         # resolved specs, ADaM, results (needs R), grids, graph
specfirst check cdiscpilot01         # P2 for ADaM, the trace, P2 for results, the engines, the grids
specfirst check cdiscpilot01 --twice # first two fresh builds, each in its own folder (P1)
```

## Layout of the assembled kit (build/kits/cdiscpilot01/)

```text
kit.yaml                 a copy of the manifest
inputs/                  everything an agent may read
  docs/sap.pdf           the statistical analysis plan (the same file as Pilot 6's)
  docs/dataguide.pdf     the analysis data reviewer's guide
  docs/define-adam.xml   the published ADaM Define-XML
  data/sdtm/             22 SDTM datasets (Parquet) and their Define-XML, define.xml
gold/                    never placed in an agent's workspace
  spec/                  Pilot 7's yamaa specifications, at their paths in Pilot 7:
    cdiscpilot01/spec/yamaa/   project.yaml, codelists.yaml and the 10 specifications
    spec/yamaa/pilot-program/  the parent specifications they inherit from
  spec/ars/              CDISC's ARS v1 example "Common Safety Displays" (5 outputs, 31
                         analyses, 3,735 embedded results) and the JSON Schema generated
                         from the ARS model
  reference/adam/        the 10 reference ADaM datasets: what P2 compares with
  reference/csr/CSR.pdf  the CSR (Pilot 6): its Tables 14-3.01, 14-3.03, 14-3.05, 14-3.11 and 14-3.13 are the
                         references of the efficacy grids, parsed from their pages on
                         every check into build/csr/cdiscpilot01/ (never into git)
  claims/                Pilot 7's reviewed claims, one file per dataset
  exceptions.yaml        a copy of ours: the classified differences from the references
  exceptions/            a copy of ours: the same, one file per part of real-4
  adam/                  a copy of ours, once kit.yaml names build.own_project: the
                         project of our own and its specifications (ADR-044, decision 5)
  layout/                a copy of ours: one layout per output that is built as a grid
  events/                a copy of ours: the reporting events of the efficacy tables
  decisions/             a copy of ours: the decision records of the efficacy tables
  resolved/              built: each specification as yamaa composes it, with the file
                         and line of every element
  data/adam/             built: the 10 ADaM datasets, as canonical Parquet
  graph/                 built: nodes.jsonl, edges.jsonl, coverage.json
  ard/                   built: the results of the analyses of each reporting event, one row
                         per value; <id>.jsonl the gold ARD (the Python engine's rows, and
                         the R engine's rows of the model-based methods, which only R
                         implements), <id>.r.jsonl from the R engine
  ars/                   built: each reporting event with our results as raw values
  grid/                  built: per output <id>.json, the display grid, and
                         <id>.shell.json, its mock shell (masks in place of numbers)
  out/                   built: a page for each of the two, <id>.html and <id>.shell.html
  build.json             built: the SHA-256 of every built file
work/                    what a build hands to the R engine; not part of what was built
```

The specifications keep their paths because a child names its parent by a
relative path. They are not edited. The runner hands every input over in
memory (ADR-001), so the data paths written in them do not have to exist.

`gold/reference/`, `gold/claims/`, `gold/resolved/`, `gold/build.json`,
`gold/ars/` and the two files per reporting event in `gold/ard/` are not in
the layout of PLAN.md section 8. ADR-001 and ADR-002 give the reasons.
`gold/layout/` is not in it either: section 8 puts layout files under
`gold/spec/`, which in this kit only the manifest may fill, from the fetch
cache. ADR-003 gives the reason; the shells are in `gold/grid/`.

## Displays (real-3a)

`kit.yaml` lists the outputs that are built as grids, each with its layout.
So far that is one: `Out14-3-1-1`, the overall summary of adverse events
(ADR-005). The grid is built from the layout and the ARD of the Python
engine. Every cell text is compared with the `formattedValue`s the example
embeds: 27 cells show 51 results, and all 27 are equal. The graph leads
from each cell to its ARD rows, their analyses, the ADaM columns the
analyses read, and on to SDTM columns.

## Results (real-2)

`kit.yaml` names one reporting event, `common-safety-displays`. The result
engines read its analyses and the ADaM datasets of the build, never the
reference ADaM and never the fetch cache. The results the example embeds
are a reference: both engines reproduce 3,711 of 3,735 as printed, and
`gold/exceptions.yaml` gives a class and a proof to the 25 that differ (the
24 of evidence E3 and one first quartile; ADR-002).

## The CSR references: texts, records and sign-offs (issues #43 and #39, ADR-032)

Five outputs have a CSR table as their reference (`reference` in
`kit.yaml`, with `produced_by`, the engine the page's source line names).
`specfirst check` compares the whole output with it:

- every cell (real-5a, real-5b), and every text: the titles, the column
  labels, the population line and the footnotes. A text is the CSR's
  without its blanks, or differs from it by entries of the catalogue of
  accepted differences that `standard.accepted` names
  (`standard/accepted@1/`), or needs one entry in the `texts` section of
  `gold/exceptions.yaml`. Another arm, dose, N or number, another
  analysis set or method of the catalogue's vocabularies, and a negation
  more or less, are never accepted; a word outside the vocabularies is not
  read (the catalogue says so). Our footnotes are in our own words; the CSR's
  are not in git, and an entry names one by its SHA-256;
- the parsed grid against its page: every word of the page stands in
  exactly one field of the grid, or the parse fails.

`kit.yaml` holds one reference record per output, before `files:` (which
stays the last key), hashes only: the
source pin, the parser that read the page (its file's SHA-256 and poppler's
version) and the SHA-256 of the parsed grid. The check fails when a parse
made now gives another hash. After a change made on purpose:

```bash
specfirst kit lock cdiscpilot01 --references --reason "why the record moves"
```

That rewrites the block and appends one line per changed record to
`gold/references.log.jsonl`. A record whose grid changed then needs a new
line in `gold/signoffs.jsonl`: `{"reference": <output>, "grid": <the
record's grid>, "role": owner | clinical-sme | reviewer, "compared": <what with
what>}`. A role, never a person's name. A cell of the class
`method_not_in_registry` (the pilot has none) needs a line there too, by
the owner or a clinical SME only: `{"cell": <cell>, "class":
"method_not_in_registry", "csr_sha256": <the SHA-256 of the CSR's text of
the cell without its blanks, which the check's message gives>, "role": owner |
clinical-sme, "stated": <what was read>}`. Both files are append-only: no
earlier line changes, goes or moves (a new line may stand anywhere, as a
merge puts it), and neither file moves to another name; the check holds
every earlier version in git history against the file.

## What is not here yet

- The protocol. The pilot's protocol is in the CDISC 360i repository; no
  work package has needed it so far.
- `gold/decisions.jsonl`, the grids of the other four outputs of the
  example, and the ARS files of the CSR tables: real-3 to real-5 and std-2.
- Two datasets the CSR tables need and the reference ADaM lacks (E28):
  real-4.
