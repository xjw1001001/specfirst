# accepted@1: the catalogue of accepted text differences

Version 1 of the catalogue of accepted text differences (issue #43, ADR-032).
`accepted.yaml` lists the kinds of part of an output a text belongs to, the
entries, and the vocabularies their rules read (the units of a dose, the
analysis sets with their set words and qualifiers, the methods, the dose
levels and the negation words). A word no vocabulary names is not read: the
header of `accepted.yaml` states that limit. What a footnote or a population
line holds besides the facts the rules read (a mark that may carry a value, a
word of a relation or a number) is compared as it stands, so a form the rules
do not read makes the texts differ. The rule of an entry is code:
`specfirst.machine.accepted`, the function named by the entry's ID. The
loader refuses a catalogue with an entry the code has no rule for, and a code
with a rule the catalogue does not list.

A check that compares a built output with a delivered one gives each text a
verdict: `identical`, `accepted` with the entries it needed, or `differs` with
the fact that differs. Only an entry of this file can be named.

This folder is a version of the standard (ADR-020): once frozen it never
changes. A new entry, unit or wording is `accepted@2`, with a record in
`standard/BACKLOG.yaml` and an ADR.

The vocabularies are per recommendation, pending SME review
(docs/state/sme-review.md, SME-57).
