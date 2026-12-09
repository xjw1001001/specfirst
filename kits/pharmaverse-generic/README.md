# pharmaverse-generic: a reproduction kit (tier D)

The machine's step from decisions to ADaM, held to a reference that another
method made from the same public SDTM (real-6, docs/decisions/ADR-042.md).

- Input: pharmaversesdtm v1.6.0, the SDTM the house's ADSL, ADAE and ADVS
  read (DM, EX, DS, SV, VS, AE). Between v1.5.0, which pharmaverseadam
  1.4.0 was built from, and v1.6.0 these six files did not change.
- Reference: pharmaverseadam v1.4.0, ADSL, ADAE and ADVS, made by the
  admiral 1.5.0 templates ad_adsl.R, ad_adae.R and ad_advs.R; and
  admiral's own ADSL (`admiral_adsl`), which the templates of ADAE and
  ADVS read in place of pharmaverseadam's.
- Gold: `gold/decisions/generic.jsonl`, one record per decision of
  catalog@3 and open-default@3 that the build reads. A stated record cites
  the template's lines (`ad-adsl`, anchor `L102`) with a quote that
  stands in them. A decision for which the reference has no variable takes
  the house's default and is not scored; one that does not apply is
  `not_applicable`.
- Exceptions: `gold/exceptions.yaml`, every difference between our build
  and the reference, each with a class and a proof that
  `specfirst reproduce` runs (specfirst.reproduce). A rule of the
  templates that no alternative of the catalog states is a `catalog_gap`
  and names its record `pv.<slug>` in standard/BACKLOG.yaml (ADR-042,
  decisions 10 and 11).

Three records are domain points, taken per recommendation, pending SME
review (ADR-042, decision 5; docs/state/sme-review.md):
`ae.start.imputation` (SME-76), `bds.unscheduled.use` (SME-77) and
`bds.eot.record` (SME-78; `after` 5: WEEK 4 is VISITNUM 5 in this VS).

This folder holds `kit.yaml`, this README and the two files of our own
above. The data and the programs stay in the fetch cache:
`specfirst kit assemble pharmaverse-generic` copies them, each checked
against its SHA-256, into build/kits/pharmaverse-generic/.

    specfirst reproduce pharmaverse-generic

reads every .rda file through base R (r/rda_export.R, specfirst.rda),
compiles the gold vector, builds the three datasets on the kit's SDTM with
the scorer's chain, compares each with the reference by its keys and
explains every difference. The report is
build/reproduce/pharmaverse-generic/report.txt and report.json.

What the kit is not: a source of reading knowledge. No reader task is made
from it and no note of the catalog may cite it (ADR-041, ADR-042): it
checks the machine, the compiler and the house, never the reader.
