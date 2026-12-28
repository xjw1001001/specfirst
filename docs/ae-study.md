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

Run the invented examples and failure cases with the following command.

```bash
python -m pytest -q tests/test_ae_study.py tests/test_ae_view.py tests/test_ae_display.py
```
