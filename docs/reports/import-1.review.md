# Review of import-1 (issue #69, ADR-052)

Fresh-context review under rule R7 of commit 7ecd6593 on track/import, the
change `git diff f5ccd41f..7ecd6593`. The reviewer had no part in the work.
All of it ran on a `git archive` of that commit unpacked under /tmp in WSL
(`specfirst.__file__` checked), not on the working tree, which moved on
during the review. Every input is invented, but for public files of the fetch
cache, of which this report gives counts only.

Points A to H of the ADR are the owner's and were not reopened. Where a
finding touches one, it says so.

## What was run

Python from `. scripts/env.sh`, `PYTHONPATH` on the snapshot.

| What | Result |
| --- | --- |
| `pytest tests/unit/test_import_read.py test_import_draft.py test_import_kit.py` | 101 passed |
| `pytest tests/importing/test_import_public.py -k "p2 or p3 or p4"` | 12 passed, 2 deselected |
| `pytest tests/importing/test_import_table.py -k "[a]"` | 4 passed, 8 deselected |
| own scripts on the readers, the text, the draft, the folder, the build, the commands | below |
| 26 mutants, each in a copy of its own | 16 killed, 10 survive (F7) |
| tasks of one generated kit (C notes, C catalog, T notes) before and after | the same three task IDs |

Not run: the gate, `make test`, the two pilot tests (P1), studies b and c of
the table tests, R, CORE, any live API call. `build` was called with the
heavy lock replaced by a direct call, since the slots were full.

## Findings

### Confirmed by running

**F1 (blocker). A transport file with rows of 80 bytes or fewer loses rows
without a word.** `src/specfirst/xpt.py:119` (`reader.read()`), and
`src/specfirst/importing/tables.py:105-114`, whose length check does not see
it.

- pandas counts every blank 8-byte word of the last 80-byte record as fill,
  also those that belong to the last rows, when a row is 80 bytes or shorter.
- Input: a TV of 6 rows with STUDYID, DOMAIN, VISITNUM, a blank ARMCD (8),
  TVSTRL (16) and a blank TVENRL (16), 58 bytes a row, written with the test
  writer `write_xpt`. `kit import` ends with 0, prints "tv.xpt: TV, 5 rows",
  and the Parquet file has VISITNUM 1 to 5. With 1 to 20 rows the last row was
  lost each time; the file of 1 row was refused ("StopIteration").
- A RELREC of 43 bytes a row with a blank RELTYPE lost its last row for 7 of
  the 40 row counts tried.
- Public files: of 167 transport files looked at in the cache, 6 have such
  short rows and 2 of those lose one: `suppds.xpt` of
  `phuse/data/sdtm/TDF_SDTM_v1.0` and of `phuse/data/sdtm/updated_cdiscpilot`
  hold 3 rows and are read as 2.
- `test_a_whole_transport_file_of_any_row_length_is_not_called_cut` cannot
  see it: its rows have no blank.
- Should: hold the rows read to the rows the length of the file gives (the
  last row that is not all blank), and read or refuse. The README's advice to
  compare the row counts is no substitute, since nothing is cut here. The
  defect in `read_one` is older than this package and reaches its other
  callers.

**F2 (major). `run arm` puts a sentence of a document on the screen.**
`src/specfirst/harness/runs.py:848` prints `rec["problems"]`, which quote
what the reader wrote (`harness/outputs.py`, `_cites` and the schema
messages).

- Input: arm R with `--stub PLAN --allow-imported` on an imported kit; the
  plan has a record whose `value` is a sentence of the SAP and a citation
  whose `anchor` is that sentence.
- Three lines of the screen hold the whole sentence, for example
  "decisions.jsonl:2: citation 1: the document 'sap' has no anchor '...'".
- ADR-052 decision 5: the screen and any log hold names, counts and reasons in
  our own words. A reader that quotes in the wrong field is an ordinary
  failure, not a rare one.
- Should: for an imported kit print the file, the line and the kind of the
  problem, and leave the text in run.json.
- `run api` prints `rec["problems"]` too (`harness/api.py`, `lines`), and
  `harness/answers.py` puts the text of a slot into its messages. That part is
  from reading the code, not from a run.

**F3 (major). Content that is no header is left out, and nobody is told
which.** `src/specfirst/importing/text.py:251-283`.

- Input A: six pages, each "Table <page>", a title, "Population: Safety Set",
  a row. Result: "Table 2" to "Table 6" are gone, and so is the population of
  five of the six tables.
- Input B: six pages, each "Visit <page + 2>", an instruction, "Missing data
  are not imputed." Result: "Visit 4" to "Visit 8" are gone, so five
  instructions belong to no visit.
- The rule "or count the pages" ("Settled while building", not a point of the
  owner) takes any number that rises by one a page. One table shell or one
  visit a page is a common layout of a SAP or a protocol.
- That a recurring paragraph stays once is the approved rule, but its effect
  is hidden: kit.yaml and README.md give a count, never the paragraphs.
- On the four public documents the paragraphs left out come down to 2 to 4
  distinct texts each, so the rule works where it was measured.
- Should: list each distinct paragraph left out, with its pages, in the
  README; and take a counting number only where it is the page's own label or
  the rest of the paragraph is a known footer form.

**F4 (major). An arm gets a wrong dose that is not marked open.**
`src/specfirst/importing/draft.py:213-226`: the highest EXDOSE is taken over
all records of EX, whatever the treatment or the period.

- Input: the small study of the tests; the two LOW subjects also have a
  record of another treatment, 500 mg. Draft: LOW 500 mg, after HIGH 10 mg.
- Input: every subject has a second record of 10 mg (an open-label
  extension). Draft: PBO 10, LOW 10, HIGH 10 mg, in the order HIGH, LOW, PBO,
  so placebo comes last.
- Without TS the only open point in both is `order`, which every study has.
  With TS, `ts_dose` is open, but it does not stop a build. The design check
  notes `dose_levels` in `findings`; the screen does not mention findings.
- SME-148 settles a titration step. It does not cover several treatments or
  periods. "Nothing guessed" (point G) does not hold here.
- Should: open the dose, with no value, when the subjects of an arm have more
  than one EXTRT with a dose; open it when two arms get one dose, or when
  subjects have several dose levels.

**F5 (major). A heading is put in the wrong section.**
`src/specfirst/importing/text.py:310-350`: the first place that carries a
number and title of the contents wins.

- Input: a contents page (1. Objectives, 2. Endpoints, both page 3), a
  synopsis on page 2 that lists "1. Objectives" and "2. Endpoints", the
  sections on page 3. Result: both headings stand in the synopsis, the real
  sections have none, `not_found` is empty.
- ADR-052 decision 3 gives this as the reason for the rule: a false heading
  moves a citation to the wrong section.
- Should: use the page number of the entry, which `ENTRY` matches and drops,
  or give no heading when a number and title stand at more than one place.

**F6 (major). A transport file in UTF-8 is read as garbled text, and the
count that should show it stays 0.** `src/specfirst/importing/tables.py:82`
(`_unprinted`), with the Latin-1 reading of decision 2.

- Input: a text with the micro sign, e-acute and plus-minus in UTF-8. Each
  becomes two characters, and `unprinted` is 0, since the second byte of each
  is above 0x9F. The README then has no line about encodings, and the screen
  never has one.
- The Latin-1 reading is decided and is not questioned. That nothing says so
  is the finding: a unit written with the micro sign changes silently.
- Should: when the non-ASCII texts of a file all decode as UTF-8, say so for
  that file on the screen and in the README, or refuse it.

**F7 (major). Ten of 26 broken guards are not noticed by the tests, two of
them privacy guards.** All ten ran against the three unit files, which are
what the gate's check "plants" runs; the last two rows name the further test
they ran against.

| Broken | Place | Tests |
| --- | --- | --- |
| `build --into` inside a git work tree, inside the kit, or on an existing folder | `importing/build.py`, `wrong_use` | survives |
| a kit counts as imported by the key alone, not by tier or split | `importing/__init__.py`, `is_imported` | survives |
| `build` of a kit with a changed file | `importing/build.py`, `if changed` | survives |
| `run ...` of a kit with a changed file | `importing/__init__.py`, `refused_run` | survives |
| `round record` on an imported kit | `score/rounds.py` | survives |
| `run_round` on an imported kit | `harness/ledger.py` | survives |
| the count of characters 0x80 to 0x9f | `importing/tables.py` | survives |
| TS NARMS against the number of arms | `importing/draft.py` | survives |
| rows of sas7bdat against its header | `importing/tables.py:127` | survives, also the public test of cut files |
| a treatment that two arms share names neither | `importing/build.py:146` | survives, also the table test of study a |

- `test_a_file_changed_after_the_import_stops_every_command` asks only for a
  code that is not 0, with an empty decisions file, which `build` refuses
  anyway. It should look for the name of the file.
- Killed: the guard of `tasks.build`, the cut inside a row, the dose tie, the
  text of an exception, the change check of `compile`, the hash check of a
  task's files, the SDTM left out of the task, `records`, a dropped character,
  `--out` inside DIR, units within an arm, a PDF without text, `keep`; with
  the table test the order warning, the stop without `--allow-proposed` and
  the stop on an arm without a dose or a name.

**F8 (minor). Numbers and times that change without a word.**

- `xpt.py:106`: a TIME value of 90000 s is stored and reads as 01:00, 86400 s
  as 00:00, -60 s as 23:59. Older than this package.
- `importing/tables.py:209`, Dataset-JSON: 1e999 becomes infinity; the
  decimals "NaN", "inf" and "1_000" become NaN, infinity and 1000; the
  integer 9007199254740993 becomes ...992; 3.5 passes as an `integer`.
- `importing/tables.py:192`: a time with a zone loses the zone; a datetime
  with a zone is moved to UTC; a seventh digit of a second is dropped.
- Should: refuse, naming the variable, as the other wrong types are.

**F9 (minor). Failures that name no file, or end in a traceback.** Decision 6:
every refusal is one line, `<file>: <reason>`.

- ARMCD as a number in DM and TA: "stopped by TypeError at kitdesign.py:197".
  The code 0 would also drop out, since `_said` (`draft.py:48`) reads 0 as
  missing.
- VISITNUM 1e999 in SV: "stopped by OverflowError at draft.py:164".
- `build` with a record whose `id` is a list: a traceback from
  `importing/build.py:71`, which stands outside the `try` above it.
- `run task KIT --allow-imported` with `--stage T` or `--inputs person`: a
  traceback of TaskError.
- Nothing was left behind in any of these, and none shows a value.

**F10 (minor). Markdown with the text right under its heading is refused with
"no text".** `importing/text.py:169-172`.

- Input: "# Safety", next line a sentence, a blank line, the same again. The
  same happens to an anchored file with "## 4.1 Safety" right above
  "[4.1/p1] ...".
- Also: a line such as "# subjects dosed is counted once" is taken for a
  heading and gets no anchor, so nothing can cite it.

**F11 (minor). Draft items that claim more than was found, none open.**

- `draft.py:135-141`: TA without ARMCD: `multiple_arms` is true with basis
  `trial design` and source "the number of arms in TA", but counts DM's arms.
- `draft.py:150-156`: TV without VISITNUM: `fixed_visits` is true with the
  source TV.VISITNUM.
- Two arms with one name, a dose of -10, and an arm where only some records
  have a unit all pass with only `order` open. `kitdesign.parse` would refuse
  the first two.
- A DM with no rows is taken; the import refuses only a missing DM.

**F12 (minor). An entry of the contents whose title wraps to a second line
disappears.** `importing/text.py:291-307`. Input: "1. Analysis of the
primary", next line "endpoint ........ 2". It gets no heading and is not in
`not_found`. The ADR says the README lists the entries not found, and the
counts "56 of 58" and the like do not count such entries.

**F13 (minor). Files that are none of the study's SDTM stop the import, with
no option to leave one out.** `package.json` ("not a Dataset-JSON file"), an
ADaM file of version 8, and an ADAE that carries DOMAIN each refuse the whole
folder; decision 1 has `not_taken` for other files. With `--doc sap=plan.txt`
the file `sap.txt` is listed as "neither a dataset nor `protocol` or `sap`",
which is false (`importing/folder.py:195`).

**F14 (note). A kit whose three marks are all edited out is an ordinary
kit.** With key, tier and split changed in kit.yaml and both documents
present, `run task` without the flag writes a task that holds the SDTM. One
or two marks edited still refuse, in every combination tried. The ADR
promises no more than that. `generator: import-1` and `design/draft.yaml` in
`files` would be two more marks at no cost.

**F15 (note). `kit cut KIT --out ID` no longer works.** It was argparse's
abbreviation of `--outputs`; it now ends with 2 and a message that names
`kit import`. No tracked file of the commit uses the short form.

**F16 (note). Commands of repository kits given an imported kit by its
path.** `kit lock` and `gen check` end in a traceback; `check`, `recompute`,
`kit assemble` and `kit cut` print a list of missing keys. None changed the
kit or showed a value. A `score kit` of a kit.yaml with a non-ASCII byte
prints the start of that file as bytes. The track is changing this group.

**F17 (note). Small points of the text.** The Greek letter mu, which many
documents use for micro, gives "5 mug" where the micro sign gives "5 ug". The
same file is taken as protocol and as SAP when `--doc` names it twice.

### Suspected, not confirmed

- **S1.** `importing/folder.py:160` calls `os.walk` without `onerror`, so a
  folder that cannot be read would be skipped and not listed. Not tried: the
  tests run as root.
- **S2.** pandas is not known to skip rows that SAS marked as deleted in a
  sas7bdat file. No public file with such rows was looked for.

## What held

- The import wrote nothing on any refusal or failure tried, and no message of
  `kit import`, `build` or `compile` held a planted value. For `build` the
  values were the arm names, codes and subject IDs of a generated study, over
  16 files of decisions, good and broken.
- `--out` through a relative path and through `..` into the snapshot is
  refused; the unit tests cover links.
- The imported kit's task holds no SDTM and does not promise any.
- `.`, `.A` and `._` read as missing. Upper-case names, one domain twice in
  two folders, split QS and a single SUPPQUAL file behave as the ADR says.
- Unanchored text got unique anchors in every case tried but the one of F10.
- PLAN.md does not have the two approved texts at this commit; the track's
  state file leaves them to the merge.

## Verdict

**not signed.** To be answered before a signature: F1 (blocker), and F2, F3,
F4, F5, F6 and F7 (major). F8 to F13 need a fix or a record in
standard/BACKLOG.yaml. F14 to F17, S1 and S2 are for the track to weigh.
