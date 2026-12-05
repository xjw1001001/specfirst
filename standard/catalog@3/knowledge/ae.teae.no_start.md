# Is an adverse event without an analysis start date treatment-emergent? (`ae.teae.no_start`)

An event whose start date is missing, or too partial for `ae.start.imputation` to complete,
has no analysis start date. Whether it counts as treatment-emergent changes the counts of
every adverse event table that holds such an event.

## Where it is stated

- SAP: adverse event section, with the definition of treatment-emergent, or the section on
  missing dates ("a missing onset date is assumed to be ...").
- Define-XML or a dataset specification: the derivation of ADAE.TRTEMFL.

## Words to look for

- `emergent`: "events with a missing onset date are considered treatment-emergent", "the
  more conservative approach", "a completely missing start date is imputed with the date of
  first dose".
- `not_emergent`: a derivation that flags only when the start date is on or after the
  treatment start ("If ASTDT >= TRTSDT then Y, otherwise N"), with no word on a missing date;
  "events with a missing start date are not treatment-emergent".

## Traps

- Imputing a missing start date as the date of first dose makes the event treatment-emergent:
  that is `emergent`, whatever the imputation of partial dates (`ae.start.imputation`).
- A derivation such as "ASTDT >= TRTSDT" read literally leaves an event without ASTDT
  unflagged (`not_emergent`); where the SAP says otherwise, the two documents conflict.
- The fixed rules of `ae.teae.start` come first: an event of a subject without a treatment
  start date, or one that ends before it, is not treatment-emergent under either alternative.
- Silent documents: use the house default and cite the house standard.
