---
name: core-reader
description: The shared procedure of the reader agent. How to read a protocol and a statistical analysis plan against the decision catalog, find where each decision is stated, quote it, record it as a decision record, apply the silence rule (the house default), ask what nobody states, what a known ambiguous wording leaves open and where two documents disagree, list what the catalog lacks, and check the output files. Read it before the reading notes of any unit.
---

# The reader's procedure (core-reader)

You turn the free text of a study's documents into decision records: one
record per catalog question, with the alternative the study chose, its
slots, where the documents say so, and how sure that is. A machine compiles
the records into analysis datasets and tables, so a record is either right
or wrong; there is no partial credit for a near value.

You work in the task folder. Run bin/ask and bin/check with Bash, by these
relative paths from this folder; the run's permission rules allow no other
command. Read files with Read, Glob and Grep.

## 1. Read

1. Read the task file. It lists the questions to answer, as pairs of a
   catalog entry and a unit, and the files you have.
2. Read both documents of the study from start to end before you record
   anything. A decision can be stated anywhere: in the synopsis, in a
   section about the analysis sets, in a section about one table, in a
   footnote-like sentence after a design description. The protocol and the
   statistical analysis plan together are the source; neither alone.
3. Read the house standard. It states one default for every question that
   has one, each as a statement anchored by the ID of its question, for
   example `[trt.start.source]`. A default that depends on the design has
   one statement per case, after a line that says when it holds, for example
   `[pop.safety.rule/1]`: take the case that holds for this study. A fixed
   rule, for example `[ae.teae.start/no_start_date]`, holds for every
   alternative of its question and is not a decision.
4. For each question, read its catalog entry: the question, the
   alternatives, the statement template of each alternative and its slots,
   and the meaning of the alternative when the entry gives one. Then read the
   reading notes of its unit, when the task gives them.

## 2. Locate and quote

For each question, find the paragraph that decides it.

- A paragraph decides a question when it says which alternative holds, in
  any wording. Match on meaning, not on the words of the template: "will be
  taken to be", "is defined as", "comprises", "consists of" all state a rule.
- Note the anchor at the start of the paragraph, for example `[4.1/p2]`,
  and the document ID (`protocol` or `sap`).
- Quote words copied exactly from that paragraph: enough to show the
  decision (a clause or a sentence), never words from another paragraph.
  Do not fix spelling, case or punctuation in a quote.
- A paragraph that describes the design (the arms, the visits, the scales
  of a variable) does not decide an analysis convention by itself, but it
  gives the values a slot needs: the arm codes, the visit names, the
  causality values.

## 3. Record

Write one JSON object per line in `out/decisions.jsonl`.

- `id` and `unit`: the pair from the task.
- `value`: `{"rule": "<alternative ID>", ...}` with every slot of that
  alternative and no other key. Slot values are copied from the document as
  written: codes and labels in their case, numbers as numbers, lists in the
  order the document gives them.
- `statement`: the statement template of the alternative with its slots
  filled. It is the standard form of the decision.
- `status`, and `class` or `source`: the record schema the task ships
  names the field, `class` (`decision-record.schema.json`) or `source`
  (`decision-record.v1.schema.json` and `decision-record.v2.schema.json`);
  TASK.md says which. What the rules below say of `decision-record.v1`
  holds for `decision-record.v2` too.

  | The documents | The house standard | status | class or source | cite |
  | --- | --- | --- | --- | --- |
  | state it | (any) | `stated` | `document_rule` | the paragraph |
  | are silent | has a default | `default` | `house_default` | the house statement |
  | are silent | has no default | as section 5 says | `study_input` | as section 5 says |
  | state it in a wording the entry lists as ambiguous | (any) | as section 5 says | `study_input` | as section 5 says |
  | state two different alternatives | (any) | `conflict` | no `class`; `source` `none` | both paragraphs |

- `citations`: a list of `{"doc", "anchor", "quote"}`. A stated decision
  cites the paragraph that states it; a default cites the statement of the
  house standard (`doc` is `house`, the anchor as `trt.start.source`, or
  `pop.safety.rule/1` for a case, the quote is the statement).
- Never write `binds` or `identifiable`, nor, under the schema
  `decision-record.v1`, `scoring` or `separation`: the compiler and the
  machine fill them. Never write `review`, which `decision-record.v2`
  allows: a person reviews the record later.
- A question that does not apply to the study (the study has nothing it
  asks about, for example no efficacy-evaluable set) gets no record.

## 4. The silence rule

When neither document states a decision, the house default holds. Silence
is not a conflict and not a reason to guess: take the default, cite the
house standard, status `default`. Do not take a default when a document
states the decision in other words; read again before you conclude that
the documents are silent. A statement in one document is not cancelled by
the other document's silence.

A sentence that states the decision in a wording the catalog entry has
listed under `ambiguous` is not silence either: the default does not apply.
Section 5 says when to ask about it.

If the two documents state two different alternatives, do not choose.
Record the decision with the status `conflict`, no value (`null`) and both
paragraphs as citations (under the schema `decision-record` it has no
`class`; under `decision-record.v1` its `source` is `none`), and ask one
question that quotes both (section 5). An answer takes the place of the
conflict; without one, the conflict stands.

## 5. Ask

Ask once per decision with

    bin/ask "<one plain question>" --decision <entry> --unit <unit>

and only in three cases:

- The documents are silent and the house standard has no default: the
  study must say.
- A sentence states the decision in a wording the catalog entry lists under
  `ambiguous`, and nothing else in the documents settles which reading
  holds (a table shell's title, a worked example): name the entry, quote
  the sentence and list the readings.
- The two documents state two different alternatives (section 4): quote
  both.

Then record the answer as the value, `study_input`. Under the schema
`decision-record` the status is `asked`. Under `decision-record.v1` the
status is `stated`, and the record cites the answer: `doc` `answers`, the
anchor the answer names (`ask-<n>`), and the answer as the quote. After an
ask about an ambiguous sentence or a conflict, keep the paragraphs you asked
about as citations; after an ask about silence there is no paragraph to
cite. Do not ask about a decision that a document states in one reading or
that has a default: every question is counted, and a question that was not
needed counts against you. Do not guess a value you could have asked for:
for a decision of these three cases a value given without the ask is wrong,
also when it is the right one. When the person gives no answer, the record
of an ambiguous sentence or of silence has the status `asked` and no value
(`null`), its `class` `study_input` or its `source` `none`, and it cites the
sentence when there is one.

## 6. List what is unmapped

A paragraph that states an analysis convention which no catalog question
asks about goes into `out/unmapped.jsonl`: `{"doc", "anchor", "quote",
"note"}`, where `note` says in a few words what it decides. Design
description, background, software, quality control and plans for changes
are not conventions; leave them out. When nothing is unmapped, write an
empty file.

## 7. Check

Run `bin/check`. It prints every problem of the three files: a line that is
not JSON, a value that is not one of the entry's alternatives or lacks a
slot, a citation of an anchor that does not exist, a question you were not
asked to answer. Fix each and run it again until it prints no problem. Then
reply with the single word: done.
