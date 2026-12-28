# Independent correctness review of AE panels

I reviewed the AE panel, groups, formatting, exports and tests against
20c8b102 under PLAN.md R7. I am an independent automated reviewer and
did not write the implementation or tests. This report carries no human
signature or DCO certification.

## Findings and rechecks

- A source without a window includes all records in the population.
  The panel inherited a treatment-emergent label that implied a filter.
  I reproduced this with an unfiltered source. The default now reads
  "Any event". A custom label changes only the panel projection.
- A duplicate key in an alternate event source was reported as a key
  failure in the internal ADAE view. The diagnostic now identifies the
  actual source and its declared sequence before the internal message.
  I rechecked the failure with a valid primary source.

## Other checks

I used invented records only. I checked overlapping sets and nested
unions against direct subject sets and event counts on both house
versions. Repeated events changed the event count independently of the
subject count. Denominators followed the population and group membership.
The renderer rounds the original fraction once, treats an empty
population separately and keeps a positive count even if its percentage
rounds to zero.

I probed empty event frames, repeated input indices, orphan subjects,
interleaved sources with duplicate row labels and a repeated term under
different parents. The hierarchy retains matching terms within each
parent. The level restriction does not truncate counts in broader
columns. I followed cell references through the scoped ARD index to
the original builds. I found no study-specific rule or remaining
correctness blocker in the reviewed changes.

## Evidence

I used the checkout's src directory on PYTHONPATH. Both git checks
produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_view.py tests/test_ae_study.py tests/test_ae_display.py tests/test_ae_ratio.py tests/test_ae_presentation.py tests/test_ae_panels.py tests/test_ae_groups.py tests/test_ae_formatting.py
........................................................................ [ 36%]
........................................................................ [ 72%]
.......................................................                  [100%]
199 passed in 9.91s
```

The review covers the optional adapter and targeted tests. Upstream
derivations, external reference data, independent statistical validation,
physical page layout and the clean-clone gate are outside its scope.
