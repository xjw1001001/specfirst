# import-1: a study's own folder becomes a kit (issue #69)

Track import, branch `track/import` from `main` at `f5ccd41f`, 2026-12-21.
Decisions: ADR-052, approved by the owner on 2026-12-21 (points A to H).

| Asked | Done | Left |
| --- | --- | --- |
| Documents as anchored text, headings found in PDF text | PDF through poppler, `.md` and `.txt`; an anchor for every paragraph; a heading where the table of contents has it; every character outside ASCII written in words or as `<U+XXXX>` | Word files are refused with "save it as PDF"; tables stay short paragraphs in reading order |
| SDTM as the kit's data, each file with its SHA-256 | XPT version 5, sas7bdat, Dataset-JSON 1.1; `imported.sources` of kit.yaml | Split datasets of one domain are refused |
| A draft design, `proposed` until a person confirms it | `design/draft.yaml`: 14 items, each with its source, its basis and what is open | `kit confirm`, after the review log of issue #35 is on `main` |
| (ADR-052) A guard and a way to a table | no reader's task without `--allow-imported`; `build KIT --decisions FILE --into DIR` | one output, the summary of adverse events |

Verdict: signed by a fresh-context reviewer in five passes
(docs/reports/import-1.review.md; the last at `9da1833a`). The gate `import-1`
is PASS on a clean clone of `3945d580`, and CI on it is green ("Gates and
CI"). The code written after the signature is the settling of the conflicts
with read-3d, in five files: the base session read it, the reviewer did not.

## The commands

On an invented study of three arms (tests/unit/import_files.py), outside
every checkout:

```text
$ specfirst kit import study --out kits/demo-01
ae.xpt: AE, 1 rows, 5 variables (xpt)
dm.xpt: DM, 7 rows, 7 variables (xpt)
ex.xpt: EX, 6 rows, 9 variables (xpt)
ta.xpt: TA, 3 rows, 7 variables (xpt)
ts.xpt: TS, 5 rows, 5 variables (xpt)
sap.txt: the sap, 1 pages, 2 paragraphs, 0 repeated ones left out, 0 headings; 0 characters marked, 0 pages without text
open: design.arms (order)
open: design.ascending_dose_cohorts (documents_only)
open: design.collects_vital_signs (no_vs)
open: design.fixed_visits (no_tv)
open: design.has_bds_parameters (documents_only)
open: design.has_efficacy_set (documents_only)
open: design.unscheduled_visits (no_sv)
kit import: <folder>/kits/demo-01 written; read its README.md. The draft design is proposed until a person confirms it
$ specfirst run task kits/demo-01 --tasks tasks
refused: demo-01 is an imported kit. A reader sends its documents to the provider of the model. If you may do that, add --allow-imported (ADR-052)
exit 2
$ specfirst score kit kits/demo-01
refused: demo-01 is an imported kit: it has no gold, so nothing can be scored against it (ADR-052)
exit 2
```

The same folder with a second file of DM and a cut EX:

```text
$ specfirst kit import study --out kits/demo-02
refused: DM2.xpt: its file name and the DOMAIN (or RDOMAIN) of its records are not one domain
refused: ex.xpt: cut short: its length is no whole number of 80-byte records
kit import: 2 problems; nothing was written (a file that is no part of the study's SDTM or documents: take it out of the folder)
exit 1
```

## Tests first (rule R5)

The three unit test files were committed before the code (`5d3eee61`) and
could not be collected then:

```text
E   ImportError: cannot import name 'folder' from 'specfirst.importing' (unknown location)
ERROR tests/unit/test_import_read.py
ERROR tests/unit/test_import_draft.py
ERROR tests/unit/test_import_kit.py
3 errors in 10.32s
```

## Every command of every parser

ADR-052 names the commands that take an imported kit. The rest refuse one,
and the refusal does not depend on a list of them: each argument of each
command refuses an imported kit unless `importing.TAKES` names it. The test
(tests/unit/test_import_commands.py) reads the commands from the parsers,
85 of them, and gives a kit to each argument that takes a free value.

| Command | With an imported kit |
| --- | --- |
| `run check`, `run bind`, `run score` | refused: it has no gold |
| `run pilot --folder KIT` | refused: the pilot's folder would be written there |
| `run validate`, `ask` | take a run's and a task's folder, not a kit |

Without the check in `cli.main` for the commands with a parser of their own
28 of its tests fail, without the check for the others 24 (at `49c2b706`;
the file has 93 tests now):

```text
28 failed, 63 passed in 10.49s
24 failed, 67 passed in 10.41s
91 passed in 25.29s
```

## What the public files showed

`pytest tests/importing/test_import_public.py -s -q`:

```text
P1-pilot: 22 datasets equal to those of kits/cdiscpilot01
P1-pilot: Pbo 0, Xan_Lo 54, Xan_Hi 81 mg; open: design.model (ts_silent); design.arms (dose_levels, order); design.ascending_dose_cohorts (documents_only); design.crossover (no_model); design.has_bds_parameters (documents_only); design.has_efficacy_set (documents_only)
P2-lzzt: 22 datasets, 18 equal in every value
P3-sas: Accenture/dm: 633 rows, 26 variables
P3-sas: Accenture/ds: 2631 rows, 15 variables
P3-sas: Accenture/ex: 19090 rows, 23 variables
P3-sas: FDA/dm: 162 rows, 27 variables
P3-sas: FDA/ds: 636 rows, 15 variables
P3-sas: FDA/ex: 159 rows, 20 variables
P4-text: Lzzt_protocol_redacted.pdf: 97 pages, 947 paragraphs, 65 headings, 0 not found
P4-text: NCT01797120.pdf: 115 pages, 1854 paragraphs, 84 headings, 6 not found
P4-text: SAP_NCT01797120.pdf: 36 pages, 299 paragraphs, 45 headings, 0 not found
P4-text: SAP.pdf: 51 pages, 1175 paragraphs, 56 headings, 2 not found
14 passed in 30.64s
```

- **The pilot.** Its 22 transport files give the tables that
  `kits/cdiscpilot01` pins, value for value. Its TS has no INTMODEL, so the
  model is open and nothing is inferred.
- **LZZT.** 18 of 22 Dataset-JSON files equal the transport file beside
  them in every value. CM, LB and QS differ in the last bits of numbers
  written as decimal text (3 values of QS by more than 1e-12); three texts
  of TS hold the byte 0x92 in the transport file and an apostrophe in the
  JSON. The test names each count, so no other difference can enter.
- **sas7bdat.** The first run refused every file: the code read
  `column_types` of the pandas reader as a list, and it is a method. No
  unit test could show it, since nothing in the lock writes the format.
  The column's own type is read now.
- **Headings.** The prototype of the ADR found 52, 43, 66 and 18; the code
  finds 56 of 58, 65 of 65, 84 of 90 and 45 of 45 numbered entries. The rest
  is listed in the kit's README. As one text without page breaks the four
  give 48, 64, 84 and 45.

## From a folder to a table

`pytest tests/importing/test_import_table.py -s -q`: kits of three train
seeds of this package, each written as a person's folder (transport files,
or Dataset-JSON; the documents without their anchors), imported, and built
with the gold decisions of the generator. No model is called.

```text
G1-tables: 11 datasets equal, from both formats          (a, b, c)
G3-table: Out_AESUM.json: the gold's cells, in ascending dose   (a)
warning: tfl.columns.arms (tfl-ae-summary) asks for the order of the protocol. The SDTM does not state it: the columns stand in ascending dose. Hold them against the protocol
G3-table: Out_AESUM.json: the gold's; 33 results         (b)
G3-table: Out_AESUM.json: the gold's; 52 results         (c)
G5-compile: compiled 62 decisions into 33 files (a, c), 61 into 32 (b)
15 passed
```

In b and c the grid and every result equal the gold's. In a every cell
does, but the protocol lists 20 mg before 10 mg and the decision asks for
that order. The first version built it in ascending dose without a word;
the build now says so on the screen and in `build.json`.

## Review pass 1: what changed

The fresh-context review of `7ecd6593` did not sign. Its findings were
planted as tests first (`5df37400`; 56 of them failed on the code it
reviewed), then answered:

| Finding | Answer |
| --- | --- |
| F1 a last short row with blank texts lost | `specfirst.xpt` counts the rows itself. Of the 682 public transport files in the cache that pandas opens 10 had lost one; no kit of the repository uses them |
| F2 a run prints what the reader quotes | for an imported kit the line and the kind; the text stays in run.json |
| F3 content left out as a page header | only a number written as a page number may differ; the README names each paragraph left out, with its pages, and the screen their count |
| F4 a wrong dose, not open | open with no dose for two treatments, and for an arm with several levels that comes to another arm's dose; `dose_levels`, `same_dose` open beside the value; the build warns |
| F5 a heading in the wrong section | the page of the entry decides; two places as near give none |
| F6 UTF-8 in a transport file | said on the screen and in the README |
| F7 guards without a test | a test for each of the ten; broken again one at a time, with 20 of the new guards: every one is noticed |
| F8 values that change | refused by variable; a fraction in a column of integers is kept, as LZZT has some |
| F9 failures without a file | types held to SDTMIG by file and variable; `run task` and `build` end with a line |
| F10 Markdown | a heading line needs no blank line after it; `#` in a `.txt` is text |
| F11 items that claim more | TA and TV must state it; `same_name`, `negative_dose`, `unit_in_part`; a DM without rows is refused |
| F12 an entry on two lines | read whole, and listed when not found |
| F13 files that are no SDTM | ADaM by its name and a JSON file of another kind are left out by name; the reason names the document that `--doc` gives |
| F14 the marks | five, any one enough |
| F16 repository commands | all refuse (above) |
| F17 mu | `u` before a unit |
| S1 a folder that cannot be read | refused by name |

Not changed: F15 (`kit cut --out` was argparse's short form of `--outputs`;
nothing uses it) and one file named as both documents (F17), which a study
with its plan inside the protocol has. S2 is a record in the backlog.

## Review pass 2: what changed

Pass 2 (`5293198e`) did not sign either: F18 and F19 were left of F2 and F3.
Tests first again (`b151009b`, 19 failed on the code it reviewed), then:

| Finding | Answer |
| --- | --- |
| F18 a run prints a canary, and fails for the README's own words | place and file for an imported kit; what the README repeats of the documents is no canary; the record says `imported`, whichever mark is left |
| F19 a value that equals the number of its page | one paragraph a page at most, from a place the header has on other pages |
| F20 a heading on the page before | the very page of the entry, once; two shifts as common give none |
| F21 a text without page breaks | headings where the number and title stand once |
| F22 entries that vanish | titles over up to eight lines, a leader on its own line; roman pages and second numbers listed |
| F23 a command inside the kit | `compile --adam` and `--sdtm` are paths to write; `.` is named |
| F24 SDTM left out | `ae.json` of another kind refused; for a name with AD the reason says that the name alone decided |
| F25 a right dose dropped | 0 is a level only for at least half of the subjects; treatments without case |
| F26 texts | the ADR, the state file, the backlog, SME-148 and this report |
| F27 guards without a test | tests for all four; 25 of the new guards broken one at a time, every one noticed |
| F30 a sign in kit.yaml | still imported, and named as changed |
| F31 the reader is not told | TASK.md says that a page header stands once |

Not changed: F28 (a file with a whole blank record too many has blank rows,
as with pandas before; no public file does, and the import refuses it by its
DOMAIN) and F29 (a word that names a kit is refused wherever it stands; a
task folder set to the kit by SPECFIRST_TASKS makes it a changed kit, which
every command then refuses).

## Review pass 3: signed, and what changed after it

Pass 3 signed `8ddc2208`. Its minor findings were answered in code all the
same, tests first (`e3cb0735`, eight failed on `8ddc2208`), since one of
them let a wrong dose stand without an open point:

| Finding | Answer |
| --- | --- |
| F32 `build` on a kit.yaml that is not ASCII | refused by name, as the other commands do |
| F33 a placebo arm with the dose of its extension | a blank dose counts as 0 and is open (`dose_in_part`); 0 for half of the subjects is a level |
| F34 entries with a page `IV`, `12-3`, `A-1` | listed; contents without a leader of dots are not read, and the README says so |
| F35 a false sentence for Markdown | printed only where a table of contents was read |
| F38 guards without a test | tests for the mark in the record of `run api`, the section of the README that is allowed, the split alone, an unreadable hit, the places of a header |
| F39 texts | TASK.md and the count of failed tests |
| a file that the reader named after a sentence (suspected) | a hit names only the files that a task asks for |

Not changed: F36 and F37 (below). Pass 4 looked at this change alone and
signed `0d5176c1`; its F40, F43 and F44 are limits below. For F41, a placebo
arm that takes the dose of its extension without a sign, the base session
asked for an open point: `placebo_dose`, planted first (`13f27e7c`, five
failed), with a placebo arm at 0 that stays quiet. Pass 5 looked at that
rule alone and signed `9da1833a`; after it only texts (F46, F47) and tests
(F48) changed.

The rule of `placebo_dose` was broken in twelve ways, one at a time, and the
tests noticed each. The last six were run twice: the first time over plants
that failed on the right code too, which showed nothing (lesson 291).

## Limits a user meets

- A transport file cut at the end of a record and of a row reads as a whole
  one: version 5 states no number of rows. The import prints the rows of
  every file, and the README of the kit says why to look at them.
- The columns of a table stand in ascending dose until `kit confirm` exists.
- An arm without a name or a dose stops the build, with nothing to fill it
  in yet.
- PDF tables lose the relation of row and column.
- A section title repeated above each page of its section makes two places as
  likely, so such a PDF can end without headings; every entry is listed then
  (review, F36). A number alone on a line of the contents, or a numbered line
  of a table with a leader of dots, can give a false line in that list; an
  entry whose page has another form (`3.1`, `a-3`) is missing from it (F37,
  F43).
- A sas7bdat file can hold rows that SAS marked as deleted; whether pandas
  leaves them out is not known (BACKLOG i69.sas7bdat-deleted).
- An arm whose subjects got two treatments with a dose has no dose in the
  draft, so a study of a combination does not build until `kit confirm`. An
  EXTRT that names the strength ("X 5 MG", "X 10 MG") counts as two.
- Two arms of one dose: when at least half of the subjects of one of them
  have a record of 0 or without a dose, that arm has no dose in the draft,
  also when they only missed a day, and the study does not build until
  `kit confirm` (F40).
- An arm has the dose that EX shows. An arm without treatment that EX records
  only from an extension on, or with a dose of 0 for fewer than half of its
  subjects, has the dose of the extension. The dose is open when the name of
  the arm, or the treatment of a dose above 0, says placebo. An arm that says
  it only by its code (ARMCD) or by the treatment of its records of 0, or not
  at all ("Control", "Vehicle", "PBO"), has only the order open: hold the
  doses of design/draft.yaml against the protocol (F41, F46).
- A file that a reader adds to the task folder or to bin/ is named on the
  screen (F44).
- A document whose pages differ in the number of paragraphs by little can
  still lose a cell that equals its page's number, where the page has none of
  its own and the cell stands where the number stands on other pages. The
  README names the page.
- A document whose paragraphs partly have anchors is refused, and so is one
  of specfirst's own standard form (its title block has none).

## Domain points (Recommended, pending SME review)

For docs/state/sme-review.md, which the base session keeps.

#### SME-146 Whether the dose of an arm is that of one administration

- Question: a kit's design states a dose for each arm. The draft of an
  imported study takes it from EX. Is that the recorded dose of one
  administration, or a daily dose?
- Where: src/specfirst/importing/draft.py (`_arms`, `_arm`); ADR-052,
  decision 4.
- Options: A, EX.EXDOSE as recorded, with the values of EXDOSFRQ beside it
  in the note of the item (taken). B, a daily dose, from EXDOSE and
  EXDOSFRQ.
- Recommended: A (Recommended, pending SME review). SDTMIG v3.4 defines
  EXDOSE as the amount of EXTRT when numeric; a daily dose needs a factor
  for each frequency, and none for "as needed".
- Current state: follows A. The dose only orders the columns, so the choice
  matters when two arms have the same dose at different frequencies.
- Numbers: none on the pilot (one application a day in every arm).

#### SME-147 The order in which the arms of an imported study are proposed

- Question: the SDTM does not state the order of the arms in the protocol.
  In which order does the draft propose them?
- Where: src/specfirst/importing/draft.py (`_arms`);
  src/specfirst/importing/build.py (`order_warning`).
- Options: A, ascending dose, always open for a person, with a warning when
  a decision asks for the order of the protocol (taken). B, the order of the
  records of TA. C, no order: a build stops until a person gives one.
- Recommended: A (Recommended, pending SME review). TAETORD orders the
  elements within an arm, not the arms, so B would read a meaning into the
  order of a file.
- Current state: follows A; `kit confirm` (BACKLOG i69.kit-confirm) will let
  a person correct it.
- Numbers: one of the three generated studies of the gate lists 20 mg before
  10 mg; its table has every cell of the gold in another order of columns.

#### SME-148 Which of the recorded doses is the dose of an arm

- Question: subjects of one arm can have several doses in EX (a titration,
  a reduction, an error). Which one does the draft propose for the arm?
- Where: src/specfirst/importing/draft.py (`_arm`).
- Options: A, of each subject treated as planned (ACTARMCD is ARMCD, or
  blank) the highest dose, and of those the most common in the arm (taken).
  B, the highest dose of the arm. C, the first dose. Under A no dose is
  proposed for a tie, for two treatments with a dose in one arm, for units
  that differ, for a negative dose, and for an arm with several levels when
  another arm comes to the same dose (an extension on one dose); several
  levels alone leave the dose open beside its value. A dose of 0 counts as a
  level when at least half of the subjects of the arm have one; a record
  without a dose counts as one of 0 for a subject who also has a dose, and
  the dose is open. So is a dose above 0 of an arm whose name, or whose
  treatment with that dose, says placebo.
- Recommended: A (Recommended, pending SME review). A titration step does
  not set the dose, as under C, and one subject with an overdose does not,
  as under B.
- Current state: follows A.
- Numbers: the pilot gives 0, 54 and 81 mg, the doses its documents state;
  under C the high-dose arm would read 54 mg, its first titration step.

## Found outside this package

The pilot's task text (ADR-016) comes from `pdftotext -enc ASCII7`, which
drops "not equal", "at least" and alpha from the SAP without a word. The
import reads UTF-8 and writes them in words. Whether to remake that text is
the owner's decision, since it changes what past runs read.

## The merge of 9d300b97

The base session asked for it on 2026-12-22, before `main` had it: real-4's
final code (`56a60487`) and ops-3's change of the check "unit tests". One
conflict, standard/BACKLOG.yaml, where both sides added records: every ID of
both sides stands once (217). CHANGELOG.md, PLAN.md, `cli.py` and `gates.py`
merged by themselves; against each side they differ by the lines of the other
and nothing else. The lessons of this package are 288 to 291
(277 to 280 at that merge).

On the merge commit `b30e13b1`, before the push, none skipped:

| Check | Result |
| --- | --- |
| `ruff check .`, `python -m specfirst.asciicheck` | no finding; 2325 files |
| `python -m specfirst.lessons --against origin/main` | 1 to 280, none of the new ones on `main` |
| `python -m specfirst.release check` | holds |
| `specfirst pushcheck commits origin/main..HEAD` | 179 commits, 0 findings |
| `SPECFIRST_STRICT=1 pytest tests/pilot -k A5-adapted -s -q` | 1 passed; an unrecorded file shares 2 lines at most (2 allowed) |
| the four test files of the import, strict | 147 (read, draft), 64 (kit), 93 (commands) passed |
| `tests/importing/`, strict | 14 public files passed; the table of the three studies (`-k test_g1`) 3 passed |
| the gate tests (`test_gates*`, `test_unitparts`, `test_resources`, `test_ops_gate`, `test_gate_progress`, `test_r_guard`, `test_recompute`) | 192 passed |
| 34 test files near the changed modules | 1265 passed |

Not run on the merge here: the long files of the generator and the scorer
(`test_score_kit`, `test_score_hand`, `test_gen_kits`, `test_real4_real-4d`
and others). CI and the gate run them.

CI on `ae2c3f8f`, the merge and its report: 5549 passed, 100 skipped (no
poppler, R, cache or processors there).

`specfirst reproduce` reads its files through `xpt.read_one`, which this
package changed. Both kits, from a clone of `ae2c3f8f`, in a slot:
`pharmaverse-generic` PASS and `mrna-1273-p201-d57` PASS, each with 0
unexplained; the 46 lines of the two summaries stand word for word in the
reports of real-6 and phmpt-1.

## The merges of track/base (read-3d) and of real-5

`54fc87b2` merges track/base at `76f1ae63`, `40056890` real-5's tip
`d4b6d339`; the base session asked for both. In the code both sides had added
something, and both stay:

| File | How it was settled |
| --- | --- |
| `harness/task.py` | `build` takes read-3d's `hold`, then `allow_imported` by its name only, so that no flag given by place lands in `hold` |
| `harness/api.py` | `_task` passes the flag, for `run` and for `preview`; `run` asks the guard before it looks at the kit's files, so an imported kit is refused in the guard's words, a changed one too |
| `harness/runs.py` | a run holds its task folder until its record is written; `_made` takes the flag by its name |
| `harness/command.py` | both sides had written the refusal of a task that cannot be built: one stays |
| `score/rounds.py` | a kit without gold is refused before its manifest is read; the refusal of a test-only kit stays |

Planted for the merged code (`tests/unit/test_import_kit.py`): the API reader
and the preview without the flag, on a whole kit and on one that changed,
send nothing and write no folder; a preview with the flag; the flag by name
only. Five broken forms of the code were noticed, and the tests pass on the
code as it is.

CHANGELOG.md, docs/lessons.md and standard/BACKLOG.yaml (219 records, each
once) have both sides. `gates.py` merged by itself: against each side it
differs by the lines of the other.

| Check | Commit | Result |
| --- | --- | --- |
| harness, strict (`test_harness*`, `test_task_flags`) | `54fc87b2` | 105 passed |
| the API reader, strict | `54fc87b2` | 76 passed |
| the exam, strict (`test_exam*`) | `54fc87b2` | 108 passed |
| `test_gate2b`, `test_versions`, `test_layout`, `test_schemas` | `54fc87b2` | 278 passed |
| the rounds, strict (`test_rounds`, `test_roundledger`) | `40056890` | 71 passed in 18:45, from a clone on the disk of WSL |
| ruff, ASCII (2361 files), lessons (1 to 291), release | `40056890` | hold |
| A5-adapted, strict | `40056890` | 1 passed |
| the import, strict: read and draft, kit, commands, public files | `40056890` | 147, 68, 93 and 14 passed |
| the gate tests | `40056890` | 127 passed |
| 16 test files near the changed modules | `40056890` | 679 passed |

The rounds first ran on `54fc87b2` and ended on my limit of 40 minutes, which
is no pass. The merge does not slow them: one run of arm C on the same kit
takes 52 s of processor time on `9d300b97`, 57 s on `76f1ae63` and 58 s on
`40056890`, nearly all of it in the canary scan.

## Gates and CI

Both on `3945d580`, which holds real-4, ops-3, read-3d and real-5. The commit
after it changes this report and docs/state/import.md only.

```text
$ scripts/clean_clone_gate.sh import-1
heavy lock /run/lock/specfirst-heavy.2.lock: taken after 23 min (slot 2, processors 8-11)
gate import-1 at commit 3945d580953b5c680d7ff19d9e16323db1e06751 (clean)
PASS  environment          1.5 s
PASS  pins                 2.5 s
PASS  lint                 0.3 s
PASS  unit tests        2527.0 s
PASS  plants              39.3 s
PASS  public files        21.3 s
PASS  folder to table    152.2 s
PASS  cache untouched      0.8 s
PASS  ASCII                0.1 s
GATE import-1: PASS
```

| Check | Tests |
| --- | --- |
| unit tests, 24 parts | 5971 passed |
| plants | 308 passed |
| public files | 14 passed |
| folder to table | 15 passed |

No test of the gate was skipped. CI (run 50999276813): `checks` 5807 passed
and 164 skipped (no poppler, R, cache or processors there); `replay` and
`pushcheck` passed.

Not run here: the gates of other packages that read the changed files
(docs/state/import.md names the eight). They run once, on the last tip of the
train.
