# gen-3b Documents of every M1 family, phrasing families: report

Branch: `track/gen3`. Part gen-3b of PLAN.md section 13.5 (gen-3 for every
M1 family). Choices: docs/decisions/ADR-049.md (accepted). The sections on
the build, the model calls, the gate and the review follow once the gates
have run; the section below comes first, because the base session numbers
the SME points from it.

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
