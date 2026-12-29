# AE tables from supplied ADaM

Use the optional Python entry point for a single safety population and
event window. Pass the repository root (including standard/), pandas
DataFrames, and a JSON-compatible dictionary. Each call has its own view.
Here is a complete example with invented data.

```python
from pathlib import Path
import pandas as pd
from specfirst.ae import run

sl = pd.DataFrame(dict(STUDYID="X", USUBJID=["a", "b", "c"],
                       ARM=[7, 7, 3], SAFE=[1, 1, 1]))
ae = pd.DataFrame(dict(STUDYID="X", USUBJID=["a", "a"], AESEQ=[1, 2],
                       START=[3, 4], END=[4, 4], SER=["Y", "N"], G=[1, 2],
                       AESOC=["Class", "Class"], AEDECOD=["One", "Two"]))
spec = {
    "view": {
        "population": {"column": "SAFE", "op": "eq", "value": 1},
        "treatment": "ARM",
        "arms": [{"value": 7, "label": "Active"}, {"value": 3, "label": "Control"}],
        "window": {"column": "START", "op": "le", "other": "END"},
        "aliases": {"AESER": "SER"},
        "worst": {"column": "G", "levels": [1, 2], "flag": "PEAK"},
    },
    "summary": [
        {"id": "any", "native": "ANY"},
        {"id": "serious", "native": "SERIOUS"},
        {"id": "both", "where": {"all": [
            {"column": "AESER", "op": "eq", "value": "Y"},
            {"column": "G", "op": "eq", "value": 2}]}},
        {"id": "highest", "where": {"column": "PEAK", "op": "eq", "value": "Y"}},
        {"id": "events", "measure": "events"},
    ],
    "soc_pt": {"confidence": 0.95, "pooled_pt": True, "tie_break": "raw"},
}
report = run(Path.cwd(), sl, ae, spec, version=4)
assert not report.blocked
rows = report.grids["summary"]["rows"]
assert [report.build.ard[r["cells"][0]["ard"][0]]["raw_value"]
        for r in rows] == [2, 1, 1, 0, 1, 2]
```

The first arm has two subjects. One had two events. Neither event met
both conditions. The second arm has a denominator even with no events.

## Binding and selection

1. Supply a single study. ADSL keys are STUDYID and USUBJID. ADAE adds
   AESEQ. Use decoded text IDs and comparable types for both operands.
   Duplicates, missing keys and orphan events fail before filtering.
2. Select ADSL using population. Map its actual treatment values to unique
   labels in display order. Each selected subject belongs to exactly one
   arm. Optionally set view.match_treatment to an ADAE column to require
   agreement with the subject's treatment. Nonmatching events are excluded.
3. Evaluate window on the original ADAE. Use all/any with nonempty lists.
   Leaves have column and op. Use eq, ne, lt, le, gt, ge with value or
   other (a column in the same frame), in with a list of values, or
   missing/present with neither. Blanks count as missing. Every comparison,
   including ne, is false on a missing operand. Specify inclusion explicitly.
   Resolve visit dates, partial dates and cross-dataset joins upstream.
4. After selection, aliases map local names to original event fields
   simultaneously. The optional worst flag marks every tied maximum per
   subject in the selected window. Levels are in increasing order. Missing
   or unmapped grades fail. The local view binds SAFFL, TRT01A and TRTEMFL
   for the house. Include any source treatment-emergence requirement in
   window or alias the original flag before using it in a row.
5. Request summary, soc_pt, or both. A summary row has a unique id and
   optional label. Use a native house code once, or a where predicate
   (default all selected events) with measure subjects (default) or events.
   Predicates apply to each event before counting distinct subjects.
   Rows cannot read other rows' generated flags. Optional top-level total
   accepts {"rule":"all_arms"} or {"rule":"active_arms","control":"Control"}
   with a declared control label. The default omits the total.
   One optional row with measure population repeats each ADSL header
   count as an integer. It has no native code or event predicate.

## Outputs and checks

Check report.blocked before accepting a result. Missing row dependencies
block just those rows. Missing SOC/PT fields block that family. A missing
common input, an invalid binding or an empty population raises ViewError.
A valid empty event window can yield real zeros. Check report.rows against
the requested summary IDs. Preserve report.spec and report.flags alongside
report.build for the binding, compiled ARS, layouts, ARD and original grids.

The optional SOC/PT view uses equal-tailed Clopper-Pearson intervals per arm.
Each interval holds lower and upper proportions, display text in percent
and both ARD IDs. N=0 yields None. Pooled ordering sums distinct-subject
counts over mutually exclusive arms including control. It requires no visible
total. SOCs are alphabetical, PTs sort by decreasing pooled count within SOC,
then by casefold (default) or raw text. The pooled field records the source
ARD IDs. In specfirst/ae-view@0, IDs refer to canonical cells, even after
reordering. Use report.grids for this display and report.build.grids for
the unchanged canonical grid schema.

This adapter supports catalog and open-default pairs 4 and 5. It compiles
reporting decisions only, checks final ARS reads on supplied ADaM and uses
existing counting methods. The display additions are outside the frozen
methods and layouts. Standard CLI behavior, catalog versions and registry
entries stay unchanged. Stock family titles require study review. This
interface does not derive ADaM, infer a protocol, paginate a report, or
certify the supplied data.

## Comparing risks and selecting PTs

To extend the example above, replace its display settings and run again.
The ordering dictionary and contrast direction come from the study.

```python
spec["summary"][0]["section_label"] = "Overview"
spec["percent_floor"] = 0.1
spec["total"] = {"rule": "all_arms"}
spec["soc_pt"] = {
    "any_label": "Subjects with events", "event_row": "events",
    "soc_order": ["Class"], "pt_by": "Active", "tie_break": "raw",
    "risk_ratio": {"numerator": "Active", "reference": "Control",
                   "min_count": 1, "confidence": 0.95, "decimals": 2,
                   "zero_policy": "limits", "label": "Risk ratio (95% CI)"},
    "selection": {"min_percent": 5, "precision": "raw", "ci_excludes_one": True},
}
report = run(Path.cwd(), sl, ae, spec)
assert not report.blocked
grid = report.grids["soc_pt"]
assert [c["label"] for c in grid["columns"]] == [
    "Active", "Control", "Risk ratio (95% CI)", "Total"]
assert len(grid["decisions"]) == 2
```

1. A positive percent_floor in percentage points affects only positive
   subject percentages strictly below it, before rounding. For example,
   1 of 2000 becomes `1 (<0.1)` with this floor. Zero stays `0`. Counts of
   events and arm intervals keep their formats. A summary section_label
   starts a group at its first available row. Always check report.blocked.
   any_label renames the overall SOC/PT row. event_row inserts a copy of
   an unfiltered summary events row immediately after that overall row.
2. risk_ratio adds one PT comparison after the declared arms, ahead of
   any total. Its numerator and reference are distinct declared labels.
   For each PT use subject counts and the two header populations. Divide
   n1/N1 by n0/N0. Invert the two-sided Miettinen-Nurminen score test
   under p1 = R * p0, using the constrained likelihood maximum and the
   variance correction M/(M-1) for M = N1 + N0. This estimates a ratio
   of independent risks. Exposure times and paired samples are out of
   scope. See [Miettinen and Nurminen](https://doi.org/10.1002/sim.4780040211)
   and [PROC FREQ, score limits](https://support.sas.com/documentation/onlinedoc/stat/143/freq.pdf#page=137).
3. By default the label is Risk ratio, confidence is 0.95, decimals is 2
   (0 to 15), min_count is 0 and zero_policy is omit. The larger of the
   two event-subject counts must meet min_count. Empty populations and
   two zero counts always suppress the contrast. With one zero count,
   limits permits a boundary estimate and interval. The view encodes
   positive infinity as the string Inf. Direct Python calls to
   `specfirst.ae.ratio.risk_ratio(n1, N1, n0, N0, confidence)` return a tuple
   of three numbers with float infinity as needed. Undefined ratios raise
   ValueError. The soc_pt.confidence option controls separate per-arm
   intervals. The two confidence settings are independent.
4. Without selection all rows survive. Within selection, min_percent
   keeps a PT if any individual arm reaches the threshold. Choose raw
   (default) or one_decimal (half up) for precision. The display floor
   never enters that calculation. Alternatively or additionally, use
   ci_excludes_one to keep PTs whose eligible, unrounded interval lies
   strictly on one side of 1. Either condition suffices. A suppressed
   contrast cannot pass the interval condition. Totals do not enter
   either check. Drop empty parents only when selection is in use.
   Retain the original counts for every SOC, overall row and event row.
5. soc_order lists unique labels and must cover every observed SOC before
   selection. Unobserved entries are allowed. Otherwise keep the house
   SOC order. pt_by chooses a declared arm for descending subject counts
   within each SOC. It is mutually exclusive with pooled_pt. Break ties
   by label using tie_break (casefold or raw). For an unranked PT list
   labels determine the order.
6. Use the returned row array for display order. The opt-in view uses
   `specfirst/ae-view@1`. For each PT, decisions records the row key,
   source references, qualifying arms, CI decision and final inclusion,
   including excluded terms. A computed comparison carries its unrounded
   values and four ARD references in n1, N1, n0, N0 order. Ineligible PTs
   carry a suppression reason. Non-PT comparison cells are blank. The
   event row keeps the source summary cell IDs. Keep report.spec and
   report.build.ard alongside the grid to reproduce decisions. The
   canonical grids and frozen house definitions remain unchanged.

## Frequency ordering by a visible column

Reuse the first example's view and frames. The first subject reports
two terms in the same class. The total for that class counts one person.

```python
ranked = {
    "view": spec["view"],
    "total": {"rule": "all_arms"},
    "summary": [{"id": "pop", "measure": "population", "label": "Eligible"},
                {"id": "any", "native": "ANY"}],
    "soc_pt": {"rank_by": {"soc": "Total", "pt": "Total"}, "show_any": False},
    "format": {"percent_sign": True, "zero": "percent", "header": "plain"},
    "captions": {"soc_pt": {"titles": ["Events by class and term"],
                           "stub": "Class / term", "footnotes": ["Count each person once per row."]}},
}
out = run(Path.cwd(), sl, ae, ranked)
assert not out.blocked
assert out.grids["summary"]["rows"][1]["cells"][-1]["text"] == "3"
head, parent, first, second = out.grids["soc_pt"]["rows"]
assert head["cells"][-1]["text"] == "N=3"
assert parent["cells"][-1]["text"] == "1 (33.3%)"
assert [first["label"], second["label"]] == ["One", "Two"]
ref, = parent["rank_source"]["ard"]
assert out.build.ard[ref]["raw_value"] == 1
```

- Give rank_by one or both levels. Each value names a unique displayed
  subject column, including a generated Total when present. Each SOC
  moves with its terms. PTs compete only within the same SOC. The
  larger distinct subject count comes first. Equal counts follow the
  house alphabetical key, or use tie_break raw for exact text ordering.
  Set the levels independently, e.g. {"soc":"Total","pt":"Active"}.
  An active-only total excludes control. A selected SOC keeps its own
  original count even when some PTs have been removed.
- Use one order per level. A SOC rank conflicts with soc_order. A PT
  rank conflicts with pt_by and pooled_pt. The older pooled_pt rule
  still requires disjoint arms without a displayed total. Selection
  occurs before ranking and comparison columns cannot supply a rank.
  Each ranked row carries rank_source with column ID, n and numerator
  ARD ID. Hiding the overall row leaves event rows and denominators
  intact. Omit any_label when show_any is false.
- Both entry points accept rank_by, show_any and format. Panel ranks
  also use visible labels. For panel levels_from, use a column ID.
  A panel hierarchy can map AESOC and AEDECOD in sources.ADAE.aliases.
  Ranking reads the chosen column directly even for overlapping totals.
- In run, omitting format preserves the original house layout. Set
  digits (0 to 3, default 1), zero (count or percent) or percent_sign
  to format subject percentages from n and N. Rounding is half up.
  A zero denominator yields just the count. The sign also applies to
  a positive percent_floor, e.g. `1 (<0.1%)`. An isolated header setting
  changes only the header. Choose plain or parentheses.
- In run, captions are optional per requested output. Provide titles
  and footnotes as lists of lines and stub as a string. Supplying
  footnotes retains the original warnings in grid["notices"]. Check
  those warnings and the canonical build before using any display.
  The adapter returns logical grids. File serialization is separate.

See [test evidence](reports/ae-frequency.md).

## Incidence, exposure and category rows

These optional rules extend the study and panel adapters. They use
the existing house operations for counts. Reuse the first example's
frames and spec in the following examples.

### Largest incidence across selected columns

```python
by_rate = {"view": spec["view"],
           "summary": [{"id": "episodes", "measure": "events"}],
           "soc_pt": {"rank_by": {"pt": {"max_percent": ["Active", "Control"]}}},
           "format": {"thousands": True},
           "exposure": {"column": "DAYS", "events": "episodes",
                        "days_per_year": 360, "per": 100, "digits": 1}}
out = run(Path.cwd(), sl.assign(DAYS=[120, 60, 90]), ae, by_rate)
assert not out.blocked
summary = out.grids["summary"]
assert [r["cells"][0]["text"] for r in summary["rows"][1:]] == [
    "0.5", "2", "400.0"]
rate = summary["derived"][summary["rows"][-1]["cells"][0]["derived"]]
assert summary["derived"][rate["exposure"]]["days"] == "180"
assert out.grids["soc_pt"]["rows"][-1]["rank_source"]["winning_columns"]
```

- For either level in rank_by, supply distinct visible labels in
  max_percent. The sort key is the largest exact n/N among them.
  Ties use the existing alphabetical rule. Empty columns contribute
  no rate. When all are empty the rows tie with no winner. Each
  rank_source records the comparisons, numerator and denominator
  references, winners and zero denominators. The same rule works in
  run_panel. A string still selects the count in a single column.
- In run, exposure.events identifies one summary event count after
  its window and filters. Include every selected subject's supplied
  ADSL days once, even those with no events. Check the duration and
  event window upstream. No implicit censoring or time-at-risk
  derivation occurs. Missing, negative and nonfinite durations fail.
  A blocked numerator stays in Report.blocked and neither derived
  row is displayed. An active-only total excludes the control.
- Divide summed days by days_per_year (default 365.25), then divide
  the event count times per (default 100) by those exact years.
  Keep rational values as strings in grid["derived"]. Each display
  cell references its derived record and canonical count evidence.
  Person-years and rates flank the event row. Report.rows and the
  canonical output still describe the original analyses. Use
  exposure_label and rate_label for custom labels. Round once, half
  up, with digits from 0 to 3 (default 1). Zero years give a blank
  rate or "-" with zero_policy set to dash.
- format.thousands enables comma grouping in number cells and
  denominator headers in both adapters. It leaves ARD unchanged.

### Dynamic categories and a signed calendar window

```python
from specfirst.ae import run_panel

groups = [{"id": "a", "label": "Group",
           "where": {"column": "ARM", "op": "eq", "value": 7}}]
base = {"population": spec["view"]["population"], "groups": groups, "columns": ["a"]}
code = pd.DataFrame({"TERM": ["ONE", "TWO", "TWO"], "TYPE": ["B", "A", "B"],
                     "NOTE": ["high", "", ""]})
mapping = {"dataset": "CODE", "column": "AEDECOD", "key": "TERM",
           "category": "TYPE", "normalize": "strip_upper",
           "rules": [{"column": "NOTE", "contains": "high",
                      "where": {"column": "G", "op": "ge", "value": 2}}]}
request = {**base, "categories": {"dictionary": mapping, "order": "frequency",
                                 "any_label": "At least one"},
           "captions": {"population": "Eligible (N={N})",
                        "footnotes": ["{terms} terms in {categories} classes"]}}
panel = run_panel(Path.cwd(), sl, {"ADAE": ae, "CODE": code}, request)
assert [r["label"] for r in panel.grid["rows"][1:]] == ["At least one", "A", "B"]
assert panel.grid["category_audit"]["excluded"] == 1
assert panel.grid["population"] == "Eligible (N=2)"

why = sl.iloc[:2].assign(SEQ=1, REASON=["Move", "End"], START="2024-02-28",
                         STOP=["2024-03-01", "2024-03-02"])
window = {"column": "STOP", "days_since": "START", "op": "le", "value": 2}
request = {**base, "sources": {"WHY": {"sequence": "SEQ"}},
           "summary": [{"id": "early", "source": "WHY", "where": window}],
           "categories": {"source": "WHY", "column": "REASON",
                          "require_one": True, "heading": "Reasons"}}
panel = run_panel(Path.cwd(), sl, {"WHY": why}, request)
assert panel.grid["rows"][1]["cells"][0]["n"] == 1
assert [r["label"] for r in panel.grid["rows"][2:]] == ["Reasons", "End", "Move"]
```

- days_since compares column minus the named start date, in signed
  calendar days, to an integer using eq, ne, lt, le, gt or ge.
  Supply complete YYYY-MM-DD dates, date objects or timezone-free
  midnight timestamps. Missing pairs never match. Add a separate
  lower bound when needed. Reconcile missing dates before treating
  two windows as a partition.
- In run_panel, categories can stand alone or follow summary rows.
  Source defaults to ADAE. Supply a source sequence for other
  datasets. All source keys must remain valid. The source window,
  population, visible group union and optional category subject_where
  limit the records. Each column retains its original denominator.
  With require_one, each selected subject must have exactly one
  qualifying source record and one category. Direct column labels
  must be nonblank. Use heading for a divider and any_label for a
  distinct count over the union of matches.
- Alternatively, supply a dictionary as a separate DataFrame.
  Match the source column to key with exact text or strip_upper.
  A term can map to many categories. Duplicate memberships collapse.
  For each dictionary row, the first literal, case-sensitive contains
  match on its named column selects an event predicate. No match
  means unrestricted. Optional uppercase names event columns used by
  that predicate. Conflicting rules for a key/category pair fail.
- Inspect category_audit for raw levels, visible union counts and
  suppressed empty categories. Dictionary audits separate unmatched
  events from rule exclusions. The default order is alphabetical.
  frequency ranks by descending distinct subjects across the visible
  union with alphabetical ties. label_case defaults to raw. Use title
  for Python title casing. Colliding display labels fail.
- A panel accepts one captions object. In run, use one per family.
  Both accept subtitle, draft and population strings. The {N} token
  in population counts eligible subjects once, restricted to the
  visible union for panels. Dictionary panel footnotes can also use
  {terms} and {categories} for distinct full dictionary counts.
  These tokens always use ungrouped integers.

See [adapter checks](reports/ae-extensions.md).

## One table and a fixed-width page

Use the first example's data. Add an optional table to a study run
to show summary rows and dynamic SOC/PT blocks with one header.
Choose a display ID distinct from the original output IDs. Use a
different ID for each report that will appear in the same collection.

```python
page_spec = {
    "view": spec["view"],
    "summary": [{"id": "overall", "native": "ANY", "label": "Any event"},
                {"id": "high", "where": {"column": "G", "op": "ge", "value": 2},
                 "label": "  High grade"}],
    "soc_pt": {"show_any": False},
    "format": {"zero": "percent", "percent_sign": True},
    "table": {
        "id": "A-3",
        "captions": {"titles": ["Event counts"], "stub": "Type",
                     "population": "Eligible (N={N})", "footnotes": ["Count once per row."]},
        "label_limits": {"soc": 15, "pt": 12},
        "fixed": {"widths": [16, 15, 15], "margin": 1, "indent": 2,
                  "header": ["Safety review"], "header_rule": "=",
                  "heading": "Table", "rule": "-", "statistic": "n (%)",
                  "gap_between_blocks": True, "gap_after_soc": True,
                  "footer": ["Source: subject and event data"]},
    },
}
report = run(Path.cwd(), sl, ae, page_spec)
assert not report.blocked
page = report.table
assert [row["label"] for row in page["rows"]] == [
    "", "Any event", "  High grade", "Class", "One", "Two"]
assert len(page["rows"][0]["cells"][0]["ard"]) == 2
assert page["text"].endswith(" Source: subject and event data\n")
assert "  High grade" in page["text"].splitlines()[page["rows"][2]["line"] - 1]
```

### Composition and evidence

- Supply table.id using ASCII letters, digits, underscores, periods
  or dashes. Begin with a letter or digit. Provide optional table.captions
  once for this display. The keys are the same as for a family caption.
  Per-family captions still apply only to the family's grid.
- Summary rows precede hierarchy rows. Either block can be used
  alone. Set show_any to false if the summary supplies the overall
  row. The adapter checks column IDs, labels, arm assignments,
  raw denominator counts and printed headers before sharing a header.
  Totals use the same study rule across both source families.
  A blocked analysis suppresses the composed table. See Report.blocked
  and the remaining source grids. Omitting table gives Report.table
  equal to None. run_panel has its own separate display contract.
- The page is a display copy. Original grids, including source row IDs,
  hierarchy decisions and canonical analyses, are unchanged. The header
  retains all source_ids and denominator ARD references. Body rows
  record family, source_id and source_label. Summary request IDs are
  in request. A PT points to its parent display row by ID. Each body
  cell has a new display ID and a source_id in its original grid.
  Resolve ard and format_ard in this report's build. Keep the table
  ID and build with every lookup because ARD IDs are local to a build.
  Preserve each source's warnings in table["notices"]. Review them
  alongside the canonical build before using the text.
- label_limits are positive character budgets applied after selection
  and ordering, excluding indentation. Set either soc or pt or both.
  Ambiguous sibling prefixes, including labels differing only in
  trailing padding, fail. Distinct parents may share a PT label.
  Source strings remain intact. A separate event_row or risk_ratio
  is incompatible with this subject-column layout.

### Fixed text

Omit fixed for a logical table alone. Otherwise write
`page["text"].encode("utf-8")` as bytes to preserve LF endings,
trailing spaces and the final newline. Row line numbers are one-based.
The text describes one page. Automatic wrapping, pagination and
terminal glyph width calculations are outside the contract.

- widths lists the stub and then one positive integer per visible
  column including a total. Fields are left aligned for the stub
  and centered for data columns. The margin defaults to zero. PT
  indent defaults to two. Lengths count Unicode code points. Values
  that do not fit and control characters fail. Separate confidence
  intervals require the logical view instead of fixed text.
- header and footer are optional lists of single lines. header_rule
  draws a border around header. rule defaults to a dash. rule_width
  defaults to the sum of the field widths. heading precedes the ID.
  statistic repeats across the stub and data columns beneath the
  denominators. Titles, subtitle and population precede the grid.
  Footnotes, footer and draft follow it. Operational notices remain
  in the metadata and are not injected into authored text.
- gap_before takes summary request IDs. gap_between_blocks adds a
  separator between nonempty blocks. gap_after_soc adds one after
  each SOC and its terms, including the last. Set pad_gaps to true
  for full-width separators. Otherwise only the margin is emitted.

### Input diagnostics

The study and panel adapters check keys on the unfiltered source.
Missing columns and blank key cells have separate messages. Counts
of blanks are per column, including null and whitespace-only values.
The duplicate check counts every row in a repeated complete key and
reports the number of such groups. A panel names the original source
and sequence column. Link checks flag a study mismatch or orphan
subjects. Diagnostics report counts without printing key values.
No input is repaired or assigned an inferred identifier.

See [tests and negative controls](reports/ae-composed.md) and
[independent automated review](reports/ae-composed.review.md).

## Ordered panels with nested totals

Use `run_panel` for a single display table with overlapping populations or
multiple event sources. Its input and result are private to this opt-in
Python adapter. Existing `run` calls and frozen house versions are unchanged.
Continue with the invented sl and ae frames above.

```python
from specfirst.ae import run_panel

panel_spec = {
    "population": {"column": "SAFE", "op": "eq", "value": 1},
    "groups": [
        {"id": "a", "label": "First",
         "where": {"column": "ARM", "op": "eq", "value": 7}},
        {"id": "b", "label": "Second",
         "where": {"column": "ARM", "op": "eq", "value": 3}},
        {"id": "pool", "label": "Pooled", "members": ["a", "b"]},
    ],
    "columns": ["a", "b", "pool"],
    "format": {"digits": 0, "zero": "percent"},
    "sources": {"ADAE": {"window": {"column": "START", "op": "le", "other": "END"}}},
    "summary": [
        {"id": "both", "label": "Participants and episodes", "measure": "subjects_events"},
        {"id": "flag", "label": "Flagged",
         "where": {"column": "SER", "op": "eq", "value": "Y"}},
    ],
}
panel = run_panel(Path.cwd(), sl, {"ADAE": ae}, panel_spec, version=5)
assert [c["text"] for c in panel.grid["rows"][1]["cells"]] == [
    "1 (50) 2", "0 (0) 0", "1 (33) 2"]

del panel_spec["summary"]
panel_spec["soc_pt"] = {"levels_from": "a", "show_any": False}
hierarchy = run_panel(Path.cwd(), sl, {"ADAE": ae}, panel_spec)
assert [r["label"] for r in hierarchy.grid["rows"][1:]] == ["Class", "One", "Two"]
```

- Each group requires a unique id, a label and either an ADSL predicate
  or a nonempty list of group IDs. Members form a set union and may
  themselves be unions. Cycles and unknown groups are errors. Columns
  choose visible groups in order with unique labels. Unlisted groups
  can contribute to totals. Include every intended member explicitly.
  A participant in multiple branches contributes only once to a union
  and each eligible event contributes once. A zero-size column remains
  visible. An empty common population is an error.
- A summary row has an id, optional label, section_label, source
  (default ADAE), where, subject_where and measure. The source window,
  event predicate and ADSL predicate intersect. Missing predicates
  impose no restriction. In particular, state any required treatment
  emergence and timing rules. Each predicate reads original fields.
  Participants without events remain in the denominator.
- Other event frames use the same study and subject keys. Declare
  `"sources": {"OTHER": {"sequence": "SEQ"}}` and
  `"source": "OTHER"` on the relevant rows. Supply the frame under
  OTHER in the datasets argument. Each source must have a nonmissing
  unique sequence per participant (default AESEQ for ADAE). All
  specified sources must be used. Missing inputs and invalid keys
  fail the whole panel. Rows from different sources share one ADSL.
- The default measure subjects gives n (%). Use subjects_events for
  n (%) E with distinct participants and qualifying records on the
  same predicate. The percentage rounds half up once from n/N, with
  digits 0 through 3 (default 1). For n = 0 use zero set to count
  (default) or percent. With N = 0 the percentage is undefined and
  omitted. The event suffix remains visible when requested.
- For a hierarchy supply soc_pt in place of summary. It uses AESOC
  and AEDECOD on ADAE in catalog order. By default retain levels
  observed in any visible group. A visible levels_from group scopes
  the row list while all columns keep their own counts. The overall
  row defaults to Any event. Set any_label to rename it or show_any
  to false to hide it. Other single-view options such as comparisons
  and PT ranking remain available separately via `run`.
- Disjoint sets share a build. A residual arm retains all other
  eligible participants so every build sees the same levels.
  For each display cell follow its ard IDs through panel.ard to
  `panel.reports[record["build_id"]].build.ard[record["source_id"]]`.
  The projected view retains n, N and any event count. Header cells
  link all source denominators. Use grid["sources"] for the mapping
  from builds to datasets, ordered groups and summary row IDs.
  Keep panel.spec and the source reports with the grid. The excluded
  array retains out-of-scope hierarchy levels with their counts.
  Physical pagination and file rendering are separate.

Run the invented examples and failure cases with the following command.

```bash
python -m pytest -q tests/test_ae_*.py
```

## Two-way event frequencies

Use the Python adapter to build ordered blocks with separate analysis
sets. The treatment arms define rows. The declared levels define columns.

```python
import pandas as pd
from specfirst.ae import run_frequency, render_frequency

sl = pd.DataFrame(dict(STUDYID="X", USUBJID=list("abcdef"),
                       OK=[1, 1, 1, 1, 1, 0], T=list("AAABBB")))
ae = pd.DataFrame(dict(STUDYID="X", USUBJID=list("aabdddf"),
                       AESEQ=[3, 1, 1, 1, 2, 3, 1], DAY=[4, 2, 5, 2, 1, 7, 0],
                       G=list("HLHLHLH")))
levels = [{"label": g, "where": {"column": "G", "op": "eq", "value": g}}
          for g in ["L", "H"]]
spec = {
    "id": "Summary", "population": {"column": "OK", "op": "eq", "value": 1},
    "treatment": "T", "arms": [{"value": t, "label": t} for t in ["A", "B"]],
    "blocks": [
        {"id": "any", "mode": "presence", "levels": ["No", "Yes"], "tests": "exact"},
        {"id": "initial", "mode": "first", "order_by": ["DAY"], "levels": levels},
        {"id": "each", "mode": "events", "levels": levels},
    ],
}
result = run_frequency(sl, {"ADAE": ae}, spec)
assert [v["analyzed"] for v in result.audit.values()] == [5, 3, 6]
assert [c["text"] for c in result.grid["blocks"][0]["rows"][0]["cells"]] == ["1", "2", "3"]
html = render_frequency(result.grid)
assert 'data-block="initial"' in html
```

The example counts five people, three people with an eligible event,
then six records. Set an optional block `where` to filter events before
any of these operations.

- `presence` partitions the selected ADSL population. Its two labels
  mean absent and present, in that order. Subjects with no qualifying
  records contribute to the absent cell.
- `first` selects one qualifying record per subject in ascending
  lexicographic `order_by` order. Supply comparable, complete fields.
  An unresolved tie at the minimum fails. An optional `after` predicate
  can exclude the selected observation without promoting a later one.
- `events` counts all qualifying records. Both `first` and `events`
  require each selected record to match exactly one level predicate.

ADSL and ADAE keys and links are checked before filtering. ADAE always
requires STUDYID, USUBJID and AESEQ. For an independently derived event
dataset, use its own name in `source` and supply the additional natural
key fields as `record_key`. Provide the frame under that name in the
second argument. The caller must establish its provenance and observation
unit. The adapter checks the declared key and links. It never creates a
key, chooses a different source on error or validates the clinical meaning
of the population rule.

Cells report counts, percent of block, percent within row and percent
within column. Empty denominators yield blank percentages. A percentage
in `result.ard` points to its numerator and denominator. Statistics
reference all interior counts. Use `result.audit` to check source, key,
unit and population changes. HTML retains cell and ARD identifiers and
requests a print break between blocks. Use top-level `labels`, `stub`,
`procedure` and `format` (pct_digits and test_digits) for presentation.
Each block accepts title, stamp, heading, axis and stats_heading.

### Association options

Tests default to `none`. Use `chisq` for Pearson, likelihood ratio,
continuity adjustment (2 x 2), linear trend with equally spaced ranks
in declared order, phi, contingency coefficient and Cramer's V. Both
phi and V use the determinant sign in 2 x 2. Check that the ranking
and observation independence assumptions are appropriate. In particular,
a record-level result can include multiple observations from one person.
This adapter makes no cluster adjustment.

`exact` also computes the observed probability and a two-sided Fisher
test conditional on both margins. A 2 x 2 table adds inclusive left
and right tails for the first cell. Integer weights preserve rounding
at decimal midpoints. The two-sided sum uses the method registry's
relative probability tolerance. Tests require positive margins. Exact
enumeration requires 2 x K or K x 2, K <= 64, N <= 10000, the registry's
table budget and a representable normal table probability. Requests
outside these limits fail without approximation.

This is a separate AE adapter. It leaves the catalog, compiler, registry,
CLI and existing study and panel calls unchanged. See the
[validation report](reports/ae-contingency.md) and
[independent review](reports/ae-contingency.review.md).
