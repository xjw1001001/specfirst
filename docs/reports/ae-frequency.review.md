# Independent correctness review of AE frequency ordering

I reviewed the optional AE study and panel adapters against 691eb37a
under PLAN.md R7. The review includes the new ranking helper and the
new tests. I am an independent automated reviewer. I did not write
the implementation or tests. This record carries no human signature
or DCO certification.

## Findings and rechecks

- A missing hierarchy field could block the output and mask a misspelled
  rank column. I reproduced the missed diagnostic. The study adapter
  now checks the requested labels before planning. I verified rejection
  of both an unknown label on a blocked hierarchy and a declared arm
  label that collides with a generated total.
- A second population row reached layout validation and failed there
  as a repeated analysis. The study adapter now rejects that request
  directly. I verified the diagnostic with other rows between the two
  population requests.

I found no remaining correctness blocker in the reviewed changes.

## Independent checks

I used invented records only. On both supported house versions I formed
sets of eligible subjects separately for each SOC and each SOC/PT pair.
I compared the displayed order with descending set sizes in the selected
column, using both catalog and raw alphabetical ties. I checked all-arm
and active-only totals, repeated events, mixed case, shared terms, an
eligible subject without events and shuffled inputs. I also checked
that ranking alone preserves the original cells by row ID.

The population row reused the header's ADSL count references. For the
formatted hierarchy I checked the numerator and denominator references
and compared the text with decimal half-up rounding. Hiding the overall
row retained the hierarchy. I followed panel rank references through
the scoped index to the original SOC and PT counts. An empty ranking
column produced tied counts. Using that column to restrict the levels
instead left only the header visible and retained the excluded rows.

## Evidence

I used the checkout's src directory on PYTHONPATH. Both git checks
produced no output.

```text
$ git diff --name-only HEAD -- standard PLAN.md
$ git ls-files --others --exclude-standard -- standard
$ python -B -m pytest -p no:cacheprovider -q tests/test_ae_display.py tests/test_ae_formatting.py tests/test_ae_groups.py tests/test_ae_panel_order.py tests/test_ae_panels.py tests/test_ae_presentation.py tests/test_ae_ranked.py tests/test_ae_ratio.py tests/test_ae_study.py tests/test_ae_view.py
........................................................................ [ 29%]
........................................................................ [ 58%]
........................................................................ [ 87%]
...............................                                          [100%]
247 passed in 14.36s
```

The review covers the adapter and its logical grids. It does not
establish upstream derivation correctness, external table agreement,
performance on unseen studies, physical pagination or passage of a
clean-clone gate.
