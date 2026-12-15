# catalog-4d: the texts held from catalog-4c (draft, not in force)

Written in catalog-4c and held for catalog-4d; nothing reads this file. It
is committed as the first commit of catalog-4d so that it outlives the
session's scratchpad (the base session's answer of 2026-12-14). The report
of catalog-4d names it; the texts go into force there, with read-2a's
kept dry run made again once, since that run binds the skill files by
their bytes (docs/state/std.md, "For catalog-4d, from catalog-4c").

## 1. The reader's rules: skills/core-reader/SKILL.md, sections 4 and 5

ADR-030, decision 4 (issue #34, items 3, 4, 6 and 7): a sentence in a
wording the catalog entry lists under `ambiguous` is not silence, so the
house default does not apply, and the reader asks unless something else
in the documents settles the reading; two documents that state two
different alternatives are a conflict the reader does not settle; an
answer keeps the paragraphs asked about as citations; a value given
without the ask is wrong. The patch against main's file (blob `b608094`,
unchanged since std-2c2; `git apply --check` passes on main `57442fe`):

```diff
diff --git a/skills/core-reader/SKILL.md b/skills/core-reader/SKILL.md
index b608094..2f7d0c5 100644
--- a/skills/core-reader/SKILL.md
+++ b/skills/core-reader/SKILL.md
@@ -1,6 +1,6 @@
 ---
 name: core-reader
-description: The shared procedure of the reader agent. How to read a protocol and a statistical analysis plan against the decision catalog, find where each decision is stated, quote it, record it as a decision record, apply the silence rule (the house default), ask what nobody states, list what the catalog lacks, and check the output files. Read it before the reading notes of any unit.
+description: The shared procedure of the reader agent. How to read a protocol and a statistical analysis plan against the decision catalog, find where each decision is stated, quote it, record it as a decision record, apply the silence rule (the house default), ask what nobody states, what a known ambiguous wording leaves open and where two documents disagree, list what the catalog lacks, and check the output files. Read it before the reading notes of any unit.
 ---
 
 # The reader's procedure (core-reader)
@@ -69,6 +69,8 @@ Write one JSON object per line in `out/decisions.jsonl`.
   | state it | (any) | `stated` | `document_rule` | the paragraph |
   | are silent | has a default | `default` | `house_default` | the house statement |
   | are silent | has no default | as section 5 says | `study_input` | as section 5 says |
+  | state it in a wording the entry lists as ambiguous | (any) | as section 5 says | `study_input` | as section 5 says |
+  | state two different alternatives | (any) | `conflict` | no `class`; `source` `none` | both paragraphs |
 
 - `citations`: a list of `{"doc", "anchor", "quote"}`. A stated decision
   cites the paragraph that states it; a default cites the statement of the
@@ -89,24 +91,48 @@ states the decision in other words; read again before you conclude that
 the documents are silent. A statement in one document is not cancelled by
 the other document's silence.
 
-If the two documents state two different alternatives, record what the
-statistical analysis plan states, and say so in `out/unmapped.jsonl` with
-both anchors.
+A sentence that states the decision in a wording the catalog entry has
+listed under `ambiguous` is not silence either: the default does not apply.
+Section 5 says when to ask about it.
+
+If the two documents state two different alternatives, do not choose.
+Record the decision with the status `conflict`, no value (`null`) and both
+paragraphs as citations (under the schema `decision-record` it has no
+`class`; under `decision-record.v1` its `source` is `none`), and ask one
+question that quotes both (section 5). An answer takes the place of the
+conflict; without one, the conflict stands.
 
 ## 5. Ask
 
-When the documents are silent and the house standard has no default, the
-study must say. Ask once per decision:
+Ask once per decision with
 
     bin/ask "<one plain question>" --decision <entry> --unit <unit>
 
+and only in three cases:
+
+- The documents are silent and the house standard has no default: the
+  study must say.
+- A sentence states the decision in a wording the catalog entry lists under
+  `ambiguous`, and nothing else in the documents settles which reading
+  holds (a table shell's title, a worked example): name the entry, quote
+  the sentence and list the readings.
+- The two documents state two different alternatives (section 4): quote
+  both.
+
 Then record the answer as the value, `study_input`. Under the schema
-`decision-record` the status is `asked`, with no citation. Under
-`decision-record.v1` the status is `stated`, and the record cites the
-answer: `doc` `answers`, the anchor the answer names (`ask-<n>`), and the
-answer as the quote. Do not ask about a decision that a document states or
+`decision-record` the status is `asked`. Under `decision-record.v1` the
+status is `stated`, and the record cites the answer: `doc` `answers`, the
+anchor the answer names (`ask-<n>`), and the answer as the quote. After an
+ask about an ambiguous sentence or a conflict, keep the paragraphs you asked
+about as citations; after an ask about silence there is no paragraph to
+cite. Do not ask about a decision that a document states in one reading or
 that has a default: every question is counted, and a question that was not
-needed counts against you. Do not guess a value you could have asked for.
+needed counts against you. Do not guess a value you could have asked for:
+for a decision of these three cases a value given without the ask is wrong,
+also when it is the right one. When the person gives no answer, the record
+of an ambiguous sentence or of silence has the status `asked` and no value
+(`null`), its `class` `study_input` or its `source` `none`, and it cites the
+sentence when there is one.
 
 ## 6. List what is unmapped
```

TASK.md's sentence on when to ask (`harness.task`) is not written yet; it
follows the same three cases in catalog-4d.

## 2. Its tests: tests/unit/test_core_reader.py

Five tests of the text, each failing on main's file today:

```python
"""The reader's procedure on version 4 (ADR-030, decision 4; issue #34, items 3, 4, 6 and
7): skills/core-reader/SKILL.md, sections 4 and 5.

A sentence in a wording the catalog entry lists under `ambiguous` is not silence, so the
house default does not apply, and the reader asks unless something else in the documents
settles the reading. Two documents that state two different alternatives are not settled
by the reader: the record is a conflict that cites both, and one question quotes both.
An answer is recorded as before, keeping the paragraphs asked about as citations.
"""

from __future__ import annotations

from specfirst.paths import repo_root

SKILL = repo_root() / "skills" / "core-reader" / "SKILL.md"


def sections() -> dict[str, str]:
    """The text of each numbered section, its blanks and line ends folded."""
    text = SKILL.read_text(encoding="ascii")
    found = {}
    for part in text.split("\n## ")[1:]:
        head, _, body = part.partition("\n")
        found[head.split(".")[0]] = " ".join(body.split())
    return found


def test_a_wording_the_entry_lists_as_ambiguous_is_not_silence():
    silence = sections()["4"]
    assert "listed under `ambiguous`" in silence
    assert "is not silence either: the default does not apply" in silence


def test_two_documents_that_disagree_are_a_conflict_the_reader_does_not_settle():
    silence = sections()["4"]
    assert "record what the statistical analysis plan states" not in silence
    assert "do not choose" in silence
    assert "the status `conflict`" in silence
    assert "both paragraphs" in silence and "one question that quotes both" in silence


def test_the_reader_asks_about_an_ambiguous_wording_nothing_else_settles():
    ask = sections()["5"]
    assert "nothing else in the documents settles which reading holds" in ask
    assert "a table shell's title, a worked example" in ask
    assert "name the entry, quote the sentence and list the readings" in ask
    assert "quote both" in ask


def test_an_answer_keeps_the_paragraphs_asked_about_as_citations():
    ask = sections()["5"]
    assert "keep the paragraphs you asked about as citations" in ask


def test_a_value_given_without_the_ask_is_wrong_even_when_it_is_right():
    ask = sections()["5"]
    assert "a value given without the ask is wrong, also when it is the right one" in ask
```

## 3. BACKLOG `i43.arm-map`: the proposed text, for the base session

Now (main `57442fe`):

```yaml
  - {id: i43.arm-map, issue: 43, layer: code, target: the arm map of arm_code_vs_name,
     kind: read the stated design, status: waits, for: "catalog-4: the design record of kit.yaml (ADR-030)", adr: ADR-032,
     reason: "a kit check gives the entry no arm map until kit.yaml states the planned arms; the entry then accepts nothing there"}
```

Proposed, in catalog-4d's first commit of code once the base session
approves or edits it:

```yaml
  - {id: i43.arm-map, issue: 43, layer: code, target: the arm map of arm_code_vs_name,
     kind: read the stated design, status: waits, for: "catalog-4d: machine.build.csr_against passes csr.compare the kit's arm map", adr: ADR-032,
     reason: "the record design of kit.yaml states the planned arms from catalog-4c (Kit.design.arms gives the map); passing it changes how the pilot's texts compare, so the gates that compare the pilot's outputs with its CSR run again with it"}
```
