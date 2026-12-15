# spike-csr: E26 reads its CSR page, with no typed-in CSR values

Track base, 2026-12-14. Branch `track/spike`, from `main` `27b8869`.
Commits:

- `1d682b2`: the change, its tests and the evidence notes.
- `7f0fabc`: the first draft of this report and the two state files.
- `c7c1ebe`: the fixes of review pass 1 (F1 to F6), the code of record.
- The last commit: this report with the two results, the gate log and the
  review.

## Why

`evidence/csr_hylaw_spike.py` (the owner's spike of E26, commit `004c24f`)
held the 51 printed values of CSR Table 14-6.06 (Shifts of Hy's Law Values
During Treatment, page 138 of CSR.pdf in R Consortium Pilot 6) typed in by
hand. Rule 4 of PLAN.md section 2.1 bars committing third-party study data;
the review of base-0 flagged it (finding 11) and docs/state/base.md listed it
under "Open". On 2026-12-14 the owner chose to replace the typed values with
a parse of that page from the fetch cache.

## Which reader reads the page

The repository's CSR reading on `main` is poppler's pdftotext
(`specfirst.machine.csrparse.page_text`) and refcheck's parser
(`csrparse.read_table`). Poppler reads page 138. The parser refuses it:

```text
$ python -c 'from specfirst import paths; from specfirst.machine import csrparse; csrparse.read_table(paths.cache_dir(paths.repo_root()) / "p6/documents/CSR.pdf", 138, "14-6.06")' 2>&1 | tail -1
specfirst.machine.csrparse.CsrError: Table 14-6.06: the line of counts has '<label> (N=<n>)' between two counts
```

(The message quotes the first arm's label and N from the page; they are
replaced by `<label> (N=<n>)` here, so that no page text is committed.)

On this page each arm's label and its N share one line, and each arm has two
sub-columns. real-4's wide reader (`csrparse.read_reference` on
`track/real4`, not on `main`) reads the page with the reading `{stub: 0}`:
the 36 cells and both p-values land in their columns, but the column labels
on this page come out shifted by one (the stub's heading is read as a
spanner, and each sub-column label lands one column to the left of its own).

The base session chose option A (2026-12-14): the spike takes the page text
from `main`'s `csrparse.page_text` and reads the 51 values with a small parse
of its own, fail-closed; csrparse.py does not change, so no kit is re-locked
and the spike does not wait for real-4. Its conditions: the parse refuses any
layout but the expected one and any number of the body not used exactly once,
and says what it found; the PDF comes from the cache through
`paths.cache_dir`, held to its SHA-256 in sources.yaml before it is read;
nothing is written to the cache and no page text to the repository; the tests
use a made-up page, never CSR text or values.

The spike can move to real-4's wide reader once it is on `main`: on this page
it put the 36 cells and both p-values right, with the column labels shifted
by one. (Base passed the shift to real-4 as a finding.)

## What changed

`evidence/csr_hylaw_spike.py`:

- The dictionary `CSR` of the 51 typed values and the list `ARMS` are gone,
  and so is the text "(CSR prints 0.392 and 0.381)" in the output line: it
  now prints the two p-values the parse read from the page.
- `csr_pdf(cache, manifest)`: `<cache>/p6/documents/CSR.pdf`, refused unless
  third_party/sources.yaml pins it and its SHA-256 (`fetch.sha256_of`) is the
  pinned one. The cache is `paths.cache_dir` of the checkout the script lies
  in (`paths.repo_root` from the script's folder), so the command runs from
  any folder. Nothing is written anywhere.
- `read_page(text)`: the parse of the page's text, fail-closed. It refuses:
  - a page without exactly one line `Table 14-6.06`;
  - no arm line; an arm line that is not exactly three groups
    `<label> (N=<n>)`; a line under it that is not exactly three rules; an
    arm that does not stand over its rule;
  - a word of the column header under no arm (an arm's rule, two characters
    either side, decides); an arm without exactly two sub-column headers on a
    line, or without any; a left sub-column header without the word `Normal`
    or a right one without `High`; no p-value header right of the arms; two
    columns whose headers overlap;
  - no line `NOTES:` after the body;
  - in the body, text that is no cell (a count, a count with its percent, a
    p-value), a cell in no column or over two columns (a column is the span
    of its header words), two cells in one column, a missing cell, a percent
    on the row n or a count with decimals, a p-value on another row than n,
    a row n without a p-value;
  - blocks that are not, in order, a parameter label (it may wrap onto the
    lines above) ending in the row `n`, then the rows `Normal` and `High`; a
    line without cells inside a block; a block without a label; a body that
    ends inside a block; a number of blocks other than 2;
  - an n that is not Normal plus High, for each arm and baseline status;
  - and last, `completeness(text, page)`: the numbers of the body, counted
    again from the text alone with the labels included, must be, as a
    multiset, the numbers of the parsed page (its counts, printed percents,
    p-values and the numbers in its block labels). A number lost, added or
    read as another fails it.

  Each refusal says what it found by place and kind: the block, the row, the
  column, the character position, and the text as its shape only. The
  layout's own words (n, Normal, High, NOTES:) are kept, other letters are
  `*` and digits `#`, so a made-up cell `12( 34%)` reads `##( ##%)`. A refusal under the
  gate base-0 reaches its log, and gate logs are committed, so a refusal
  never quotes the page's words or numbers.
- `parameters_of(data, page)`: each block takes the ADaM parameter whose
  PARAM is the block's label (TRANSHY, then HYLAW on this page), or is
  refused. A stray number on a line of label text joins the block's label,
  which no PARAM then has.
- `arms_of(data, page)`: the columns of arms are the arms of the data in the
  order of TRTAN; each column's label must name its arm (each word of the
  label, a final "." left out, starts the word of TRTA at its place) and the
  arm must have the column's N subjects of the safety population in ADLBHY.
  Either refuses. (Arms 2 and 3 print the same N on this page: the label
  check tells them apart.)
- `build` takes the parsed page; the rest of the spike (CMH, the baseline
  rules, the comparison and its counting) is unchanged.
- Usage, the three variants and the expected output in the docstring are
  unchanged.

What the code still names, none of it study data or a printed value:

- ADaM parameter codes and columns the spike reads data by: TRANSHY, HYLAW,
  ALT, AST, BILI, R2A1HI, AVISITN and the others it read before.
- The rules of the variants: 1.5 x ULN, the visits of the treatment period
  (AVISITN 1 to 24), pre-dose (ADY below 1).
- The layout: the table's number, its page (138), the pattern `(N=<n>)`, the
  row labels `n`, `Normal` and `High` (which also head the sub-columns), the
  line `NOTES:` that ends the body, and the counts of arms (3) and blocks (2).
- No arm name: the arm names typed in before (`ARMS`, the TRTA values) are
  replaced by the arms of the data in the order of TRTAN, held to the page's
  labels and N.

The other files: `tests/evidence_cases.py` (E26 needs p6 and pdftotext now,
and is skipped without them outside a gate, as E24, E25 and E27 are; its
module note says why the spike changed); `evidence/README.md`;
`tests/unit/test_csr_hylaw_spike.py` (new); docs/state/base.md and
docs/state/sme-review.md (the open point is closed).

## The run on the reference ADaM of Pilot 7, before and after

Before, on `main` `27b8869`:

```text
$ python evidence/csr_hylaw_spike.py <cache>/p7/cdiscpilot01/data/adam
shift=footnote   baseline=reference    equal 38 of 51  p-values 0.405 and 0.386  (CSR prints 0.392 and 0.381)
shift=worst_case baseline=reference    equal 45 of 51  p-values 0.405 and 0.386  (CSR prints 0.392 and 0.381)
shift=worst_case baseline=last_predose equal 51 of 51  p-values 0.392 and 0.381  (CSR prints 0.392 and 0.381)
exit 0
```

After, on `c7c1ebe`:

```text
$ python evidence/csr_hylaw_spike.py <cache>/p7/cdiscpilot01/data/adam
shift=footnote   baseline=reference    equal 38 of 51  p-values 0.405 and 0.386  (CSR prints 0.392 and 0.381)
shift=worst_case baseline=reference    equal 45 of 51  p-values 0.405 and 0.386  (CSR prints 0.392 and 0.381)
shift=worst_case baseline=last_predose equal 51 of 51  p-values 0.392 and 0.381  (CSR prints 0.392 and 0.381)
exit 0
$ python <scratch>/old_spike.py <cache>/p7/cdiscpilot01/data/adam > before.txt   # the file of 27b8869
$ cmp before.txt after.txt && echo "before and after: identical"
before and after: identical
$ python -c '... from evidence_cases import check_e26; print(check_e26(<after>))'
check_e26: []
```

The same counts and p-values, byte for byte. The two numbers in the
parentheses are the CSR's printed p-values; they are also the spike's own
result for the third variant, which the docstring, PLAN.md section 3.1 and
`E26_EXPECTED` already hold, and base-0.gate.log holds these lines.

Once, outside git, the parsed values were compared with the 51 values the old
file had typed in (the old file from `git show origin/main:...`, into a
scratch folder):

```text
parsed values equal the old typed values: True
printed cells: 51
```

## Tests (rule R5)

`tests/unit/test_csr_hylaw_spike.py`, 72 tests. The page they parse is made
up: its labels, headings, notes and numbers. It takes from the CSR's page only
its geometry (where each text starts on its line) and the words the parse
needs: the table's number, the form `<label> (N=<n>)`, the rows n, Normal and
High (Normal and High also head the sub-columns) and the line NOTES:. No CSR
text or value is a fixture. The tests hold:

- the parse reads every value of the made-up page, and the count of printed
  cells is the counts, the printed percents and the p-values;
- planted, each refused with the words the test names: base's three (a
  missing number; an extra number in the p-value column, between two arms
  and in a row label; a shifted column: block 2, arm 1's column of subjects
  high at baseline moved between two arms), cells packed one blank apart off
  their columns (what pdftotext does on other pages, real-4's note), swapped
  sub-column headers, rows out of order, an n that is not the sum of its
  rows, two arms, a third block, no `NOTES:`, another table's number; and one
  plant for each other refusal of the parse (20 more, one test table);
- a refusal quotes no page text: a word and a number planted on the arm line
  reach the message as `*` and `##` only;
- `completeness` passes on the made-up page and fails when the parsed page
  loses a percent, has a count, a p-value or a label number changed;
- the blocks take the parameter whose label they print, and a label no
  parameter has is refused; the arms follow TRTAN; labels swapped on two
  arms of equal N are refused; an arm whose subjects are not the page's N is
  refused; data with another number of arms are refused; the rule by which a
  label names an arm, on five cases;
- the PDF is read only when its hash is the pinned one (refused: another
  hash, no pin, no file); the script exits 1 with the reason and prints
  nothing when the PDF is not in the cache;
- `typed_values`, a check of the spike's source. In code: no string of
  digits, no tuple or list of three numbers or more, no number outside a
  short list of the spike's rules and layout. In every string, f-string
  text, bytes and comment: no number outside that list. In docstrings: no
  number outside the numbers they hold now (the expected output, taken from
  `E26_EXPECTED`, and its references: rule 4, Pilots 6 and 7, SAP section
  11.5, the date, 252 subjects). It finds each of 15 planted typed values
  (a dictionary, rows in one string and in a multi-line string, a comment,
  numbers in f-string text, a count with its percent, two p-values in one
  string, bytes, a new number in a module or function docstring, and more),
  finds nothing in the spike, and finds the planted dictionary appended to
  the spike and the old output line put back into it;
- known limits of `typed_values` (review pass 2, N2, not blocking): it does
  not see a p-value without its leading 0, numbers in scientific notation
  or in a dotted run, digits glued to a letter or an underscore, or a string
  made only of the small numbers it allows; and the numbers allowed in
  docstrings are allowed in every docstring, not only the module's;
- the CSR's own page from the fetch cache gives 3 arms, 2 blocks, 51 printed
  cells and a complete parse, the blocks TRANSHY and HYLAW and three arms
  (counts only; skipped without p6 and pdftotext).

The first version of the tests (at `1d682b2`) failed first on the spike as it
was on `main`:

```text
$ python -m pytest tests/unit/test_csr_hylaw_spike.py -q
...
E       AttributeError: module 'csr_hylaw_spike' has no attribute 'csr_pdf'
...
FAILED tests/unit/test_csr_hylaw_spike.py::test_the_spike_holds_no_typed_value
FAILED tests/unit/test_csr_hylaw_spike.py::test_the_csrs_page_gives_the_51_cells
23 failed, 6 passed in 6.85s
```

The 6 that passed were the check's own plants and the test that appends the
planted dictionary; that first check found 39 typed values in the old spike,
all on the lines of its dictionary. Review pass 1 (F1) showed it missed
numbers in text: with the dictionary cut out it found nothing, though the old
output line held the two printed p-values. The check of `c7c1ebe`:

```text
$ python -c '... typed_values(<old spike of 27b8869>)'
old spike (27b8869): 50 findings; first: line 47: the string '0.392'
old spike without its dictionary: ['line 148: 2 numbers in a text']
new spike: []
$ python -m pytest tests/unit/test_csr_hylaw_spike.py -q
72 passed in 6.28s
```

## The light set

On `c7c1ebe`:

```text
$ make lint
All checks passed!
$ make ascii
ASCII check: 2083 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons
lessons: 231 rows, numbered 1 to 231
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest -q tests/unit/test_csr_hylaw_spike.py tests/unit/test_evidence_checks.py tests/unit/test_layout.py
161 passed in 37.66s
$ python -m pytest -q -rs tests/unit/test_csr_hylaw_spike.py -k csrs_page
1 passed, 71 deselected in 4.47s
```

`make lint` leaves evidence/ out (pyproject.toml: "they are not maintained
code"). `ruff check --no-force-exclude evidence/csr_hylaw_spike.py` finds 6
things, all on lines of the owner's spike that this change does not touch
(five lines over 100 characters, one `zip` without `strict=`); the new code
has none.

`make test` runs `python -m pytest -m "not evidence" -q`. The check "unit
tests" of the gate base-0 runs the same command, and it ran on `c7c1ebe` in
the clean clone (below), so it stands for `make test` here; a second run on
this busy machine would have taken another 48 minutes:

```text
== [4/7] unit tests: pytest -m "not evidence" -q
4266 passed, 109 deselected in 2899.97s (0:48:19)
-- PASS unit tests (2901.4 s)
```

No lesson is added: nothing failed in a way a later session would meet again
(the layout of this page is real-4's note on pdftotext, written there).

## Gates that run or name the script

```text
$ git grep -n -c csr_hylaw_spike 27b8869
27b8869:PLAN.md:2
27b8869:docs/decisions/ADR-012.md:1
27b8869:docs/decisions/ADR-015.md:1
27b8869:docs/reports/base-0.md:2
27b8869:docs/reports/base-0.review.md:1
27b8869:docs/reports/real-1.md:1
27b8869:docs/state/base.md:1
27b8869:docs/state/sme-review.md:1
27b8869:evidence/README.md:2
27b8869:evidence/csr_hylaw_spike.py:1
27b8869:tests/evidence_cases.py:1
27b8869:tests/unit/test_layout.py:1
```

PLAN.md names the E26 command of section 3.1 (line 242, unchanged usage) and
the spike's CMH statistic as the start of the Python version (line 769);
ADR-012 (real-5b) and ADR-015 (decision 15) name the spike as the start of
`test.cmh`; the reports of base-0 and real-1 hold finding 11 and its history;
the two state files hold the open point, closed here; `tests/evidence_cases.py`
runs E26; `tests/unit/test_layout.py` checks that the seven spikes are kept.

- `specfirst gate base-0` runs `pytest tests/evidence -m evidence` under
  `SPECFIRST_STRICT=1` and needs E26 among its passed cases
  (`gates.BASE0_EVIDENCE`): it must run. `make evidence` runs the same tests.
- real-5b (ADR-012) and ADR-015 name the spike as the start of `test.cmh`;
  no check of their gates runs it, and the CMH function is unchanged. They
  need not run.
- CI runs `pytest -m "not evidence"`: the new unit tests, not E26.

The clean-clone gate base-0 on `c7c1ebe` passed. The log is
docs/reports/spike-csr.base-0.clean-clone.gate.log: a fresh clone, a fresh
install and fetch (every pin verified), then the gate:

```text
$ scripts/clean_clone_gate.sh base-0
...
--- E26: CSR Table 14-6.06 under three pairs of rules: 38, 45 and 51 of 51
shift=footnote   baseline=reference    equal 38 of 51  p-values 0.405 and 0.386  (CSR prints 0.392 and 0.381)
shift=worst_case baseline=reference    equal 45 of 51  p-values 0.405 and 0.386  (CSR prints 0.392 and 0.381)
shift=worst_case baseline=last_predose equal 51 of 51  p-values 0.392 and 0.381  (CSR prints 0.392 and 0.381)
...
8 passed in 280.80s (0:04:40)
-- PASS evidence tests (281.0 s)

PASS  environment          0.7 s
PASS  pins                 2.4 s
PASS  lint                 0.2 s
PASS  unit tests        2901.4 s
PASS  evidence tests     281.0 s
PASS  R packages           1.7 s
PASS  ASCII                0.1 s
GATE base-0: PASS

clean clone gate base-0: PASS (clone: /tmp/specfirst-clean-m26zcH/specfirst)
```

The E26 lines are the same as the before and after runs above. (The log's three
notes on system packages newer than the lock, `ca-certificates`, `git` and
`libssl-dev`, are notes of `specfirst doctor`, not failures.)

## For base

- PLAN.md section 3.1 says "E24, E25: needs pdftotext from poppler"; E26
  needs it now too, and p6 in the cache. PLAN.md is not changed here (it
  changes only through an ADR); its E26 command and expected output still
  hold.
- The spike now imports the `specfirst` package (paths, sources,
  fetch.sha256_of, csrparse), so it runs with the repository's Python
  environment (`. scripts/env.sh`, or the environment's own python, as the
  evidence tests run it). Without it Python stops with an ImportError.
  PLAN.md section 3.1 shows `.venv/bin/python evidence/csr_hylaw_spike.py`,
  which is that environment.
- The spike prints the CSR's two p-values in its output line, as it did
  before; they come from the parse now.
