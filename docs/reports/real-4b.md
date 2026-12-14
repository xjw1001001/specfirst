# real-4b Tables by class and term (14-5.01, 14-5.02, 14-7.04): report

Date: 2026-12-14. Branch: `track/real4b`, cut from `track/real4` `95aebf5`,
with `origin/track/real4` `e876823` merged (a fast-forward). Part real-4b of
work package real-4 (ADR-044; docs/reports/real-4.md, "Plan: the fan-out").

## Status

- Built: ADCM, a dataset of our own (gold/adam/adcm.yaml); the reporting
  event gold/events/csr-real-4b.json (22 analyses); the layouts
  gold/layout/Out14-5-01.yaml, Out14-5-02.yaml, Out14-7-04.yaml; 11
  decision records (gold/decisions/csr-real-4b.jsonl); the entry
  `csr-real-4b` of kit.yaml, with the decision file and the project of our
  own under `build`; tests/unit/test_real4_real-4b.py (21 tests, each check
  with plants).
- Open: the comparison with the CSR and the exceptions (they wait for real-4's
  shared pieces S1 to S3, below); the review.

## What was read

CLAUDE.md; docs/state/real4.md; docs/reports/real-4.md whole; ADR-044 with
its amendments (refcheck, the wide reader); ADR-032 decisions 2, 3, 7 and 8
and its note on footnotes; PLAN.md sections 4.5 and 4.8; kit.yaml; the layout
spec v0 (specfirst.machine.layout) and the example's layout Out14-3-2-1;
gold/exceptions.yaml; the catalog@3 entries tfl.ae.socpt.sort,
tfl.ae.socpt.counts, tfl.percent.format, tfl.pvalue.format and the house
defaults of open-default@3; the pilot's records of gold/decisions/safety.jsonl
and efficacy.jsonl. The SAP was read in poppler's text (sections 6, 11.2,
11.6, templates 13, 14 and 24); the CSR's pages 63 to 79, 149 and 150 through
the wide reader, into a scratch folder outside every checkout. No CSR text is
in git.

Not read: the folder reference/ of the parent folder of the checkouts. No
listing or search went above this checkout.
