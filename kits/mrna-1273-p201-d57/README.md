# mrna-1273-p201-d57: a reproduction kit (tier D)

The machine's step from decisions to ADaM, held to the ADaM a sponsor
submitted for the same SDTM: mRNA-1273-P201, the Day 57 analysis of BLA
125752 S3, as the FDA released it on phmpt.org (phmpt-1,
docs/decisions/ADR-043.md and ADR-047.md).

- Input: DM, DS, EX, SV, VS and AE of the release, as XPT files, the SDTM
  the house's ADSL, ADAE and ADVS read.
- Reference: the sponsor's ADSL, ADAE and ADVS of the release, and the
  sponsor's SAS programs that made them, named in `kit.yaml` as documents
  of kind `sponsor` (the common code of ADSL, the programs of ADSL, ADAE
  and ADVS, and their macros).
- Gold: `gold/decisions/p201.jsonl`, one record per decision of catalog@3
  and open-default@3 that the build reads. A stated record cites the lines
  of a program (`p201-adsl-common`, anchor `L329`) and quotes one to three
  dataset or variable names that stand in them, nothing else of the
  program (ADR-047, decision 6). A decision whose rule no alternative of
  the catalog states, or for which the reference has no variable, takes
  the house's default and is not scored.
- Exceptions: `gold/exceptions.yaml`, every difference between our build
  and the reference, each with a class and a proof that
  `specfirst reproduce` runs. A rule of the programs that no alternative
  of the catalog states is a `catalog_gap` and names its record
  `ph.<slug>` in standard/BACKLOG.yaml.

The domain points are taken per recommendation, pending SME review
(docs/state/sme-review.md).

The kit holds real participants. The report shows a subject by rank,
`S<n>` (`build.mask`), never by its identifier. The exceptions hold
dataset and variable names, controlled terms, parameter codes, visit
names, flags and digests of our values; no condition holds a subject
identifier or a date, and no digest stands for fewer than ten values
(ADR-047, decision 8; specfirst.reproduce). The mask keeps the
identifiers out of the repository and its logs; it does not anonymize:
whoever holds the public release can rank its identifiers and recover
them.

This folder holds `kit.yaml`, this README and the two files of our own
above. The data and the programs stay in the fetch cache: the release has
no licence (`ci_fetchable: false`), so nothing of it is committed or
redistributed. `specfirst fetch` reads, by HTTP range from the S3
objects phmpt.org links and after each zip's size and ETag are found as
pinned, only the zips' directories and the 44 members `kit.yaml` names,
in blocks of 256 KiB (so up to 256 KiB around each), and writes only
those members to the cache; `specfirst kit assemble
mrna-1273-p201-d57` copies them, each checked against its SHA-256, into
build/kits/mrna-1273-p201-d57/.

    specfirst reproduce mrna-1273-p201-d57

reads every XPT file (specfirst.xpt), compiles the gold vector, builds the
three datasets on the kit's SDTM with the scorer's chain, compares each
with the reference by its keys and explains every difference. The report
is build/reproduce/mrna-1273-p201-d57/report.txt and report.json.

What the kit is not: a source of reading knowledge. No reader task is
made from it and no note of the catalog may cite it (ADR-041, ADR-043):
it checks the machine, the compiler and the house, never the reader.
