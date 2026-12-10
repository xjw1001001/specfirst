# gen-3b Documents of every M1 family, phrasing families: report

Branch: `track/gen3`. Part gen-3b of PLAN.md section 13.5 (gen-3 for every
M1 family). Choices: docs/decisions/ADR-049.md (accepted by the base
session for the owner, 2026-12-10). Review: docs/reports/gen-3b.review.md.
`main` was `a257938` when the part began and `8ee14f0` when it was merged
in (commit `223bc61`).

## Verdict

(Filled in once the gates have run.)

## What was built

The natural form of the documents of every M1 unit of catalog@3, written
from a store of rewrites of the catalog's statement templates rather than
of the statements of each kit (ADR-049 decision 1), in two open phrasing
families and a test-only stand-in of the held-out one.

| Module | What it does |
| --- | --- |
| `specfirst.gen.natural_families` | the 105 templates of catalog@3 (one per entry and alternative, `{slot}` and `{output}` kept); the families `m1`, `m2` (open) and `h0-test` (the stand-in, test-only); the requests of the writer and of the verifier; the two renderings of a template, probe and edge; read-backs bound to the SHA-256 of the text read; the planted items of every read-back request; the sameness check; the fallback; the stand-in's texts; `readback_problems`, held again by every check; calls voided by a defect (`void_call`, `voided_problems`) |
| `specfirst.gen.documents` | a home for every M1 decision (`home_of`): the SAP section "Analysis visits and baseline values" and a subsection of "Planned outputs" per table family; a kit's paragraphs drawn from the families by its split and seed; `test_only` in the manifest of a kit written in the stand-in |
| `specfirst.gen.decisions`, `.kits` | `HELD_OUT["phrasing"]`; the kit's split passed to the documents; `kits.check` fails a sealed kit with an open family or none of the held-out one, and any other kit with a paragraph of it (three lines agreed with gen-rest) |
| `specfirst.gen.gate3b` | the checks of the gate `gen-3b`, each with its planted defects |
| `specfirst.gen.gate3`, `.natural` | the checks of gen-3a on kits whose paragraphs come from the families; the store's records of a family end with their key (lesson 156) |
| `specfirst.harness.knowledge`, `.runs` | the leak check of the skills reads the families (the literal runs of each template, six words), compared as words, the catalog's phrasings and `CATALOG_RUNS` its own words (lesson 157); the open families' texts are prose a reader may write, the held-out family's are not |
| `specfirst gen natural` | the steps `requests`, `propose`, `stand-in`, `readback-requests`, `readback`, `void`, `status`, now on templates, by family and by part |

`GENERATOR` is `gen-1b.1`, the one bump shared with gen-1b (ADR-048
decision 8, agreed with gen-rest): every kit's documents change, the slice
kits' too.

## How the model was reached, and what it cost

As in gen-3a (ADR-009 decision 1, approved for every M1 family in ADR-049
decision 6): subagents of this Claude Code session on Sonnet 5.5, each in a
fresh context that read one request file and wrote one answer file, with
the rules of the project in its brief. No API key and no money were used.
Every request, answer and final message of a recorded call is in
`src/specfirst/gen/rewrites/calls/`, named by its SHA-256 in `calls.jsonl`.
The token counts are what the Agent tool reported for each subagent.

| Calls | Role | Items | Tokens | Result |
| --- | --- | --- | --- | --- |
| g3b-w-m1-0 to -3 | writer, m1 | 105 templates | 230,807 | 105 of 105 pass the slot check |
| g3b-w-m2-0 to -3 | writer, m2 | 105 templates | 234,441 | 100 pass; 5 refused, the m1 text word for word |
| g3b-w2-m2-0 | writer, m2 again | 5 templates | 53,382 | 5 of 5 pass |
| g3b-r-0 to -11 | verifier, faulty request | 1,030 items, 11 filler | 1,113,577 | voided by `fa0a047` (the defect below): kept, no read-back, no verdict on any rewrite |
| g3b-s-0 to -11 | verifier | 1,047 items, 10 filler | 1,124,167 | 315 of 315 rewrites agree on every rendering; 622 of 622 planted items caught; the filler states nothing |
| in all | | | 2,756,374 | 33 calls, 12 of them voided |

Per verifier call (tokens, tool uses, seconds; planted items): s-0
92,549, 6, 52 (48, and the filler read again with a planted paragraph);
s-1 84,990, 3, 26 (40); s-2 108,420, 3, 49 (70); s-3 93,693, 3, 38 (55);
s-4 88,918, 3, 33 (44); s-5 81,546, 2, 26 (37); s-6 95,723, 3, 39 (51);
s-7 102,707, 3, 49 (60); s-8 101,227, 3, 42 (63); s-9 99,525, 3, 43 (56);
s-10 92,089, 3, 34 (52); s-11 82,780, 2, 22 (46).

The store held 13 calls of earlier parts (729,906 tokens) before this one;
`specfirst gen natural status` now counts 46 calls (12 voided) and
3,486,280 tokens.
The executor's own session is not counted here.

## The loop on the repository's store

```text
$ specfirst gen natural stand-in --templates
f7e6bdb2b827166c tfl.population/randomized h0-test: the phrasing 'brief' is attempt 1
... (105 lines)
$ specfirst gen natural requests --family m1 --part 0/4 --out .../w-m1-0.request.json
.../w-m1-0.request.json: 24 items
... (parts 1 to 3: 31, 26, 24 items; the same for m2)
$ specfirst gen natural propose w-m1-0.answer.json --family m1 --call g3b-w-m1-0 --request w-m1-0.request.json --message w-m1-0.message.txt --tokens 57941 --tool-uses 2 --seconds 18
... (24 lines "slots ok, likeness ...")
$ specfirst gen natural propose w-m2-2.answer.json --family m2 --call g3b-w-m2-2 ...
343f577ba94d4340 ae.teae.end/no_end m2: attempt 1: SAME: the text is the m1 text of the template
8b3652474b14bf53 date.studyday.origin/treatment_start m2: attempt 1: SAME: the text is the m1 text of the template
... (24 lines "slots ok")
$ specfirst gen natural readback-requests --templates --part 0/12 --filler --out .../s-0.request.json
.../s-0.request.json: 79 items, 11 filler
... (parts 1 to 11: 67, 119, 93, 75, 63, 89, 104, 103, 95, 83, 77 items)
$ specfirst gen natural readback s-11.answer.json --templates --call g3b-s-11 --request s-11.request.json --message s-11.message.txt --tokens 82780 --tool-uses 2 --seconds 22
... ("agrees" for a first rendering, "ACCEPTED" when every rendering agrees)
call g3b-s-11: 46 planted items, none missed
$ specfirst gen natural status
(see the section "Numbers for SME-91 and SME-92")
```

What the verifier is shown is what gen-3a showed (the paragraph, the
question of its entry for the output the paragraph names, the alternatives,
under an opaque ID), now with the planted items among the real ones and
nothing to tell them apart: for each attempt, its probe rendering with a
condition added (it must be read as not exact) and another alternative's
statement in the unit of its last rendering (it must be read as that
alternative). A call that misses one records no read-back.

## A defect the planted items found

The first read-back pass (calls `r-0` to `r-11`) asked, for every item,
the question of the template's own output. The edge rendering of a decision
per table family renders in the family with the longest output phrase, so
92 items, real ones and planted ones, showed a paragraph about the adverse
event table by system organ class and preferred term under the question
"(for the demographics table)". The verifier read all 92 as stating no
alternative, which was right. The planted items caught it: each of the
three calls recorded first had missed planted items of that kind, so
nothing of them was recorded but the call. The other nine were held back,
since their answers would have counted right rewrites as failed reads.

ADR-009 decision 1 keeps the request, answer and final message of every
call, so all twelve are now in the record as calls voided by `fa0a047`
(the base session's instruction of 2026-12-10). Each has its request,
answer, final message, tokens, tool uses and seconds, and a mark
`voided: {by: fa0a047, reason}`. None of them holds a read-back:

```text
$ specfirst gen natural void r-2.answer.json --templates --call g3b-r-2 --request r-2.request.json --message r-2.message.txt --tokens 107891 --tool-uses 3 --seconds 48 --voided-by fa0a047 --reason "its request asked each item the question of the template's own output, while the edge rendering of a decision per table family names another output, so the right answer to those items was none"
call g3b-r-2: recorded, voided by fa0a047: its request asked each item ...
$ specfirst gen natural void r-1.answer.json ... --call g3b-r-1 ...
call g3b-r-1: in the store already, now voided by fa0a047: ...
store .../src/specfirst/gen/rewrites: 105 templates of catalog@3; 10 of 10 filler paragraphs accepted; 46 calls (12 voided), 3486280 tokens
```

A call already in the store is marked only when its request and answer
hash as recorded. A read-back of a voided call never counts:
`natural_families.bound` drops it, and the gate's store check reports any
read-back recorded from one. Its plant voids the call behind an accepted
rewrite's read-backs; the check reports the read-back, and the rewrite
loses it. The final message of each call is the subagent's report, word
for word, as this session's transcript holds it. r-0 reported "read 80
items, 11 filler"; its answer holds 79 items and 11 filler.

The fix (`fa0a047`): the question and the alternatives name the unit of
the rendering the paragraph shows. Its test,
`test_a_read_back_asks_for_the_output_its_paragraph_names`, holds every
item of a full request to the output its paragraph names, and fails on the
old call sites:

```text
>           assert asked in item["paragraph"], item
E           assert 'the demographics table' in 'The treatment columns of the adverse event table by system organ class and preferred term are in the order in which the protocol lists the arms.'
```

In the 1,047 items of the second pass no question names another output
than its paragraph. Lesson 155.

## Numbers for SME-91 and SME-92

Both points are choices of wording made per recommendation, pending SME
review (ADR-049 decisions 3 and 5). Each number below comes from the
committed store `src/specfirst/gen/rewrites/` (commit `c51f3b7`) or from
`specfirst.gen.documents`, by the command above it, run under WSL from the
checkout after `. scripts/env.sh`.

### SME-91: the briefs of the phrasing families and their wording style

The brief each rewriter gets, besides the common rules of gen-3a
(`natural_families.FAMILY_RULES`):

- m1: "Reword freely: change the sentence structure and the ordinary
  words; the meaning must stay exactly the same. Use the future or the
  present tense."
- m2: "Move well away from the wording of the template: build the sentence
  another way (start from another part of the rule, turn a clause into a
  sentence of its own, active for passive or passive for active), and
  replace its ordinary words with others of the same meaning. Placeholders
  may stand in another order than in the template where the meaning
  allows. The meaning must stay exactly the same."

What the briefs gave, on the 105 statement templates of catalog@3:

```text
$ specfirst gen natural status
store .../src/specfirst/gen/rewrites: 105 templates of catalog@3; 10 of 10 filler paragraphs accepted; 37 calls, 2622250 tokens
  m1: 105 of 105 accepted (0 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.830
  m2: 105 of 105 accepted (0 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.638
  h0-test (test-only stand-in): 105 of 105 accepted (105 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.826
```

The likeness is the difflib ratio of the rewrite and the statement, both
rendered with probe values (1 is the same text). The command below gives
the spread, how often m2 moved further than m1, and three examples: the m2
text furthest from the standard form, the median one and the closest.

```text
$ python - <<'EOF'
import json, statistics
from pathlib import Path
root = Path("src/specfirst/gen/rewrites/families")
rows = {}
for family in ("m1", "m2"):
    for line in (root / f"{family}.jsonl").read_text().splitlines():
        record = json.loads(line)
        attempt = record["attempts"][record["accepted"] - 1]
        rows.setdefault(record["key"], {"entry": record["entry"], "alternative": record["alternative"],
                                        "statement": record["statement"]})[family] = attempt
for family in ("m1", "m2"):
    ratios = sorted(row[family]["likeness"] for row in rows.values())
    print(family, "accepted", len(ratios), "median", statistics.median(ratios), "min", ratios[0],
          "max", ratios[-1], "attempts > 1:", sum(row[family]["n"] > 1 for row in rows.values()))
closer = sum(row["m2"]["likeness"] < row["m1"]["likeness"] for row in rows.values())
print("m2 further from the standard form than m1:", closer, "of", len(rows))
by_m2 = sorted(rows.items(), key=lambda kv: (kv[1]["m2"]["likeness"], kv[0]))
for key, row in [by_m2[0], by_m2[len(by_m2) // 2], by_m2[-1]]:
    print(f"\n{row['entry']} / {row['alternative']} ({key})")
    print("  standard:", row["statement"])
    for family in ("m1", "m2"):
        print(f"  {family} ({row[family]['likeness']}):", row[family]["text"])
EOF
m1 accepted 105 median 0.8295 min 0.3439 max 0.9737 attempts > 1: 0
m2 accepted 105 median 0.6377 min 0.2421 max 0.943 attempts > 1: 5
m2 further from the standard form than m1: 86 of 105

trt.end.source / last_ex_end_date (9932b7528331a675)
  standard: The treatment end date is the latest end date of an exposure record with a dose.
  m1 (0.8457): The treatment end date will be the latest end date among the exposure records that have a dose.
  m2 (0.2421): Only exposure records with a dose are considered, and the latest of their end dates is the treatment end date.

demo.baseline.record / last_on_or_before_first_dose (cefa9a2be46e4134)
  standard: Baseline weight and height are the last non-missing values on or before the treatment start date.
  m1 (0.9179): Baseline weight and height will be the last non-missing values recorded on or before the treatment start date.
  m2 (0.6377): The latest non-missing values dated on or before the treatment start date serve as baseline weight and height.

tfl.demog.stats / with_quartiles (b7549d28ffda1ab7)
  standard: Continuous rows of the demographics table show n, mean, standard deviation, median, first and third quartile, minimum and maximum.
  m1 (0.9338): The continuous rows of the demographics table will present n, mean, standard deviation, median, first and third quartile, minimum and maximum.
  m2 (0.943): For continuous rows, the demographics table gives n, mean, standard deviation, median, first and third quartile, minimum and maximum.
```

The five m2 texts written twice are the five the sameness check refused on
the first pass: the rewriter gave the m1 text word for word (ADR-049
decision 3). Every m1 and m2 text was accepted on its first read-back: the
verifier, on both renderings, picked its alternative, read its values and
found it exact.

What the SME is asked:

1. Is each brief one a sponsor's writer could follow, and is the future
   tense of m1 ("will be") usual in a SAP or a protocol?
2. Do the three examples state the same rule as the standard form, as a
   statistician would read them? The m2 text furthest from it
   (`trt.end.source`) moves the condition first ("Only exposure records with
   a dose are considered").
3. Is the median of m2 (0.638) far enough from the standard form to test a
   reader that has only learned the standard wording, or should a third
   family move further (a later part)?

### SME-92: the headings of the natural documents

Where each decision of catalog@3 stands in the natural form
(`documents.SECTIONS`, `home_of`); indented headings are subsections:

```text
$ python - <<'EOF'
from specfirst.gen import documents
for doc in ("protocol", "sap"):
    print(doc)
    for key, heading, parent in documents.SECTIONS[doc]:
        homes = sorted(entry for entry, section in {**(documents._PROTOCOL_SECTIONS if doc == "protocol" else documents._SAP_SECTIONS)}.items() if section == key)
        tables = sorted(unit for unit, section in documents._TABLE_SECTIONS.items() if section == key and doc == "sap")
        print(f"  {'  ' if parent else ''}{heading}: {', '.join(homes + [f'tfl.* of {t}' for t in tables]) or '-'}")
    print("  filler:", ", ".join(documents.FILLER[doc]))
EOF
protocol
  Synopsis: -
  Study design: -
  Study treatment: -
  Assessments: -
    Vital signs: -
    Adverse events: ae.related.values
    Disposition: -
  Statistical considerations: -
    Analysis sets: pop.efficacy.rule, pop.randomized.rule, pop.safety.rule
  filler: Background, Ethics, Confidentiality, Monitoring, Publication
sap
  Introduction: -
  Treatment groups: pop.safety.grouping
  Study treatment and study days: date.studyday.origin, trt.actual.source, trt.date.imputation, trt.end.source, trt.planned.source, trt.start.source
  Disposition: disp.status.record
  Adverse events: ae.start.imputation, ae.teae.end, ae.teae.no_start, ae.teae.start
  Baseline characteristics: demo.age.groups, demo.baseline.record, demo.bmi.rule, demo.race.pooling
  Analysis visits and baseline values: bds.baseline.rule, bds.eot.record, bds.timepoint.handling, bds.unscheduled.use, bds.window.table, bds.window.tiebreak
  Planned outputs: tfl.output.include
    Demographic and baseline characteristics: tfl.* of tfl-demographics
    Summary of adverse events: tfl.* of tfl-ae-summary
    Adverse events by system organ class and preferred term: tfl.* of tfl-ae-soc-pt
    Vital signs by visit: tfl.* of tfl-vitals-by-visit
  filler: Data handling, Software, Quality control, Changes to the planned analyses, Interim analyses
```

New in gen-3b (gen-3a had the slice only): the SAP section "Analysis
visits and baseline values" and three subsections of "Planned outputs":
"Demographic and baseline characteristics", "Adverse events by system
organ class and preferred term", "Vital signs by visit". A section without
a decision of the kit is left out of its documents, so a kit of the slice
has the sections it had under gen-3a.

What the SME is asked:

1. Are these the headings a sponsor's SAP and protocol commonly use, and
   would a reader look for each decision under the heading it stands in?
2. Should the analysis windows and visit rules (`bds.*`) stand in a
   section of their own, as here, or under the table of vital signs by
   visit?
3. Should the table decisions of each family stand under its output in
   "Planned outputs", as here, or in the section of their domain (for
   example the columns of the adverse event tables under "Adverse events")?
