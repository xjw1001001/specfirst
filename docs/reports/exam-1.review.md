# exam-1 review (rule R7)

Reviewer: an independent agent with a fresh context, which wrote none of the
work package. Date: 2026-12-08. Commits reviewed: `c523570..6d6f2d8` on
branch `track/exam` (base `c523570`, main): `d71c64e` (the work), `17962f5`
(a seed file of fewer than 32 characters refused by `gen seen add`),
`6d6f2d8` (PLAN.md 6.7 and 11.4, docs only). 23 files, 8541 lines added.

While this review ran, the worktree held uncommitted changes of another part
(`env/requirements.in`, `env/requirements.lock`, `src/specfirst/cli.py`,
`src/specfirst/gen/command.py`, `src/specfirst/kit.py`) and untracked files
(among them `docs/reports/exam-1.md`, the draft report). They are not part
of the commits and are not reviewed, but for the draft report. Every test
and script was run from an export of the commit (`git archive 6d6f2d8`) in a
scratch folder outside every checkout, never from the worktree.

## Files read, SHA-256 at 6d6f2d8

    11915802312c055fcfc1c9a3d6a3ef0d66f039d48b2b59125ac3db591c60bb98  CLAUDE.md
    2d4c6573bbd3439040f5b59adbe2c99a4ea8a5bef49445f6ba26c9642b1f70f4  docs/decisions/ADR-041.md
    f18d8779641abcdfb3d2edb2c5c24d1ceaaa406f7b5b06064d2ae8faf61cc826  src/specfirst/harness/provenance.py
    ec9f0a541340df12f5ffe335130d29fea77765fd15a58edcd678c1f884b203fb  src/specfirst/gen/splits.py
    48141f0e3d96fae263c023890d1278fdc6344d3c68ef398304eaf1c8403b5e40  src/specfirst/exam/gate1.py
    2107ba3ea29edd2c5a122b3633e4e35c8973d8b71125829c3ffdf477bffe1d58  src/specfirst/exam/__init__.py
    110a15e6951f974a331f072d2df4c57d79099cfe08f14dd68490cbf9b6912078  src/specfirst/gates.py (exam-1, run_gate)
    7772c22cb2b164fe7f85296ab3b9300fd8c6f7c2c7690f7d098e3f1d7bbd4f23  src/specfirst/gen/command.py (seen, read_seed)
    981f07368687b9d5f7a4d636ffde278c0f32b1d418711f5f86c4c85e3d2ef8ed  src/specfirst/harness/command.py
    595b388793437fb9cd52f09dbeab29d011aa3c521dc8aa858ab465a8c2f2144a  src/specfirst/harness/knowledge.py
    bbfa69eed92ef3f4f7887919b231f28322edf60000b94ce5b48ba5c3c8b6314c  src/specfirst/score/kit.py
    8e62e87074589ef395e2a0720e6d94d99e486d74d1d3cd3df10582d3c30bccd2  src/specfirst/score/report.py
    645070b5622094766ad2f61ea89c00b645fac06667095a9da80f7b86ee712379  src/specfirst/score/scorer.py
    2a2b28c4ecfc16fa65ccb526f45495f7e4f3b8334fc28d6a00ae62cbce177e41  standard/provenance/catalog@1.yaml
    96146670b67f269a11aec4e2b75e4dde7b4dde0bb1342194ab2a4147553244bf  standard/provenance/catalog@2.yaml
    fbccfafc7cb7afa982aec1ffb9f1562024f620425486af7cccaaa54733aa0214  standard/provenance/catalog@3.yaml
    2770e9a194dc6e42e53ec47fdb8c44c4dfe6cf5bd61375a2a671e8693e6d1419  kits/seen.yaml
    df9c5116aa1c1e27b02112367b4514ba6055991b1c3997502319b8a55b535ce8  kits/README.md
    5ac2bea5a04d5d8feec4446bc480755d617d85760a0bfb7b46a3796fb2104134  docs/state/gen.md
    7cb5e13906a0af66403bf730f6bc1e0b6c5e33ba1edad1a97036120dd80c4389  docs/lessons.md
    1faf9320d943184a8b9153b05a6a51c842fc675633f54bf41d0c104abf687175  PLAN.md (6.1, 6.7, 11.4)
    63499facdf948ddbfb94edc167895063c7fe542a7dec41007f61f58c6359f0e9  tests/unit/test_provenance.py
    2023a63b5d2eee94edc71539b295dbe01098e533f64e748c8cac66fbf344a40e  tests/unit/test_seen.py
    4ba1b3af6273c1efb1a961da0b854793f8301c9d29f3212d88b5d80994b65643  tests/unit/test_score_kit.py
    87a226aeeee4543d2b9f7df21cf62638facaf946c4d59097d538c5cce7972365  docs/reports/exam-1.md (untracked draft)

Also read: issue #37 (`gh issue view 37`); `third_party/sources.yaml` and the
note on ars of `third_party/SOURCES.md`; `sources.yaml` of catalog@1 to @3;
the entries and notes of `ae.teae.no_start`, `demo.bmi.rule`,
`tfl.ae.socpt.sort`, `tfl.percent.format`, `tfl.denominator`,
`tfl.ae.socpt.counts`, `tfl.ae.socpt.threshold`; the header of
`src/specfirst/harness/units.py`; the docstring of `src/specfirst/score/pilot.py`;
`score/hand.py` (`case`); the temporary folders of `gen/kits.py` and
`score/candidate.py`. No folder named reference, no seed file, no model API.

## What was run (under WSL, from the export of the commit)

Each script sourced `scripts/env.sh` in the worktree, then put the export
first on PYTHONPATH and in SPECFIRST_ROOT (`specfirst.__file__` and
`repo_root()` were checked to be the export's).

1. `pytest -q -p no:cacheprovider tests/unit/test_provenance.py tests/unit/test_seen.py`:
   `53 passed in 8.76s`. `tests/unit/test_score_kit.py -k seen`:
   `1 passed, 19 deselected in 80.42s`.
2. Plants (rule R5), one at a time in the export, the file restored after each
   (hashes checked equal to the commit's afterwards):

       rule 2 off                                 10 failed (test_a_new_item_of_a_draft_learned_only_from_held_out_fails[...])
       rule 3 off                                 1 failed  (test_a_carried_item_keeps_its_evidence)
       rule 4: removal without a record allowed   1 failed  (test_pruning_is_one_way)
       rule 4: removal on held-out evidence       1 failed  (test_pruning_is_one_way)
       p6/p7 counted public                       1 failed  ([study-source])
       {entry} always public                      1 failed  ([study-entry])
       seen-list split not checked                1 failed  (test_a_train_kit_that_the_seen_list_has_as_held_out_fails)
       gate split not checked                     1 failed  ([gate-split-lie])
       every version treated as frozen            9 failed
       a record of no item allowed                1 failed
       no 32-character floor                      1 failed  (test_what_add_refuses)
       train kit marked seen                      2 failed
       wrong seed accepted                        1 failed  (test_what_add_refuses)
       seen cell always "0 of 1"                  1 failed  (test_a_score_line_of_a_unit_says_whether_its_kit_is_seen)

3. Probes: a test file of the reviewer's, outside the checkout, on made-up
   standards in tmp_path built as test_provenance.py builds them. Each probe
   asserts what the code does; all 8 passed, so each gap below is real:

       g1  a new draft item with [{kit: dev, sha256: D}, {entry: e.one}]: no problem
       g2  an item of note e.pilot citing {entry: e.one}: no problem, counted public
       g3  a new draft item with [{source: ars, where: ...}]: no problem
       g4  a new draft item with [{kit: train, sha256: D}], D not on the seen list: train
       g5  a draft with a new held-out-only item, then marked frozen: no problem, 1 to prune
       g6  a public item removed with the record [{kit: dev, sha256: D}, {entry: e.one}]: no problem
       g7  an item with [{entry}, {kit: train, seed: gate, number: 1}] edited; the new
           item and the removal record cite {entry} alone: no problem
       g8  a draft carrying a frozen item whose only evidence is {study}: no problem

4. Analysis scripts (read only) on the export: `provenance.check` (the same
   output as the report's `specfirst run provenance`: 479/494/522 items,
   3 to prune, `provenance: ok`); every record whose evidence is not
   `[{entry: <its own entry>}]` (only the five of decision 5); every entry
   whose top-level sources are only p6, p7 or ars; every item whose leading
   alternative (the item starts with `` `alt_id` ``) cites only p6 or p7;
   every new and removed item of catalog@2 and @3 against a change of its
   entry's file.
5. Scans of `git diff c523570..6d6f2d8`: 0 lines with a byte outside
   printable ASCII and tab, 0 carriage returns, no home folder, e-mail
   address or key. `git diff --stat c523570..6d6f2d8 -- 'standard/catalog@*'
   standard/houses standard/versions.yaml standard/schemas skills
   src/specfirst/compile src/specfirst/machine src/specfirst/harness/kept
   src/specfirst/harness/task.py .github`: empty.

Not run: the gate exam-1 or any of its check functions (the brief forbids
running a gate; they are judged from the code and the unit tests), the
whole suite, `make test`.

## Answers to the questions of the brief

1. Acceptance points of #37. (1) A provenance file per version outside every
   version and task folder: yes (`provenance.FOLDER`, the test
   `test_the_provenance_file_lies_outside_every_version_folder_and_task`);
   the anchor is the hash of the text, so an edit is a new item (F5); a
   held-out kit only by split and hash: yes. (2) A new draft item on
   held-out evidence alone fails: yes (rule 2, provenance.py 371-377), within
   F2, F4 and F6. (3) Pruning one way: yes as decision 4 reads it, against a
   record that names held-out evidence alone (F2). (4) Seen kits:
   `kits/seen.yaml`, `gen.splits`, `gen seen add`: yes. (5) A score line of a
   unit says how many of its kits are seen: yes, `1 of 1` / `0 of 1` per kit;
   sums over kits are left to #47 (`splits.seen_count`). Rule R5: all 14 code
   plants above fail a unit test; each plant of the gate asserts a named
   problem (`_holds`) and each group has a passing case.
2. Held-out-only evidence under another kind: `{entry: X}` is public for any
   X whose top-level sources include one outside p6/p7, whatever the item
   (F2, g1, g2); `{source: ars, ...}` is public although the ARS example is
   the pilot's own displays (F3, g3); a dev kit by hash is train when the
   seen list does not have it (F6, g4); marking a draft frozen turns the
   refusal into a listing (F4, g5).
3. Pruning is one way only against a record that admits held-out evidence
   alone: adding `{entry}` to the removal record passes (F2, g6). An edit
   drops the old item's evidence (F5, g7); it cannot launder a
   held-out-only item, since the new item is held to rule 2.
4. The frozen folders and the unit hashes do not change: the diff touches no
   path under `standard/catalog@*`, `standard/houses`, `skills/`,
   `src/specfirst/compile`, `src/specfirst/machine` (what `units.py` hashes).
   Every record is `[{entry: own}]` but the five of decision 5, and those five
   are as decision 5 says. The ten "generic" hits keep `{entry}` alone; two
   of them (tfl.ae.socpt.counts a5a2e758b2bb, tfl.denominator 4d23d60c62c0)
   are public only through ars (F3). But the backfill misses items learned
   from the pilot's own specification and Define-XML (F1, blocking).
5. The repository receives the row only: six keys, the kit a hash that
   `_number_of` has matched to the seed, unit, by and read from fixed sets,
   a checked date: no kit ID, number, seed or kit.yaml SHA-256. The
   reference goes beside the resolved seed file, which `read_seed` refuses
   inside any checkout. The floor (splits.py 214) comes before any write
   (230). The gate writes into its scratch folder only; its log names the
   made-up ID of the throwaway kit and kit 6 of the public gate seed. F7.
6. No score changes: `split` and `seen` ride on `Case` and `Result` and are
   read only by `report.reading_lines`. Rows are now right-stripped (the
   trailing blanks of the class rows go too); no stored text is compared
   with them ("by unit:" stands in src only in gate1, else in gate logs).
   HAND01 gives `-` (`hand.case` sets no split), a train kit `train`, a dev or
   test kit `1 of 1` or `0 of 1` (test and plant above). The pilot's report
   has no lines by unit at all, and a sealed kit gives `0 of 1` (F8).
7. The scratch is removed by the check `done`, which `run_gate` reaches after
   failing or crashing checks; kit generation and scoring remove their own
   temporary folders in `finally`. A killed run leaves the scratch (F9).
8. No: see run 5. `provenance.write` and `splits.write` write ASCII with LF;
   the reference file lies outside the checkout.
9. Yes: F1 (five items; lesson 110), F2 (decision 4: a held-out kit "cannot
   remove a bullet that a train kit or a public source made"), F4
   (Consequences against the report's Limits on catalog@4), F8.

## Findings

### F1. The backfill misses items learned from the pilot's own specification and Define-XML (blocking)

Decision 5 gives the study to items that "name the pilot or quote its
documents" and counts five; the report's search (exam-1.md, lines 30-35)
looked for names and for phrases of the pilot's SAP and CSR only. Decision 3
counts p7, the pilot's specifications and Define-XML, among its documents,
and decision 5 itself gives trt.end.source 04d7083c79e3 the study alone for
quoting "the pilot's specification of the date of final dose". Items of the
same kind got `{entry}` alone:

- catalog@3 `ae.teae.no_start` 6e37299ba6ed: "`not_emergent`: a derivation
  that flags only when the start date is on or after the treatment start
  ("If ASTDT >= TRTSDT then Y, otherwise N") ...". The alternative
  `not_emergent` is new in catalog@3 and cites only p7: Pilot 7's ADAE
  specification and "ItemDef ADAE.TRTEMFL of the pilot's Define-XML: Y if
  ASTDT >= TRTSDT, otherwise N (SME-41)" (entries/ae.teae.no_start.yaml,
  lines 20-35). Evidence: `[{entry: ae.teae.no_start}]`.
- catalog@3 `demo.bmi.rule` 95a2101919fb: "`derived_rounded`: ... "BMIBL
  rounded to one decimal", a Define-XML item with `SignificantDigits="1"`".
  The alternative is new in catalog@3 and cites only p7: "ItemDef ADSL.BMIBL
  of the pilot's Define-XML ... SignificantDigits="1" (SME-38)". Evidence:
  `[{entry: demo.bmi.rule}]`, public only through `admiral`, which the entry
  cites for the other alternative `derived`.
- catalog@3 `demo.bmi.rule` 56491644c326: "`derived_rounded` rounds a tie away
  from zero ...", whose source the entry calls "the only source of the tie
  rule": Pilot 7's ADSL specification (p7). Evidence: `{entry}` alone.
- catalog@2 (carried into @3) `tfl.ae.socpt.sort` db4dd918cf06 ("preferred
  terms by decreasing frequency in the high dose group") and
  `tfl.percent.format` 906690bb7dd1 lead with alternatives whose only source
  is the pilot's CSR, Table 14-5.01 (p6). Evidence: `{entry}` alone.

Mechanically (run 4): in catalog@3, 8 items lead with an alternative whose
only sources are p6 or p7; 3 of them carry the study (a46c0db46b0c,
04d7083c79e3, 8066f61ab796), 5 do not. The report's Limits name reworded
rules and the pilot's data as blind spots of the search, not the pilot's
specifications and Define-XML, which were not searched. Lesson 110 says the
five bullets were "written from the pilot's own SAP and CSR", but two of
them came from the specification and the Define-XML. So the record calls
public what was learned on Tier C (PLAN.md 6.1), and point D (three items to
prune) was approved on an incomplete list.

Proposed fix: search the pilot's specifications and Define-XML in p7 as the
SAP and CSR were searched, and take every item whose leading alternative
cites only p6 or p7; read each hit. Give each item found
`{study: cdiscpilot01}` in every version that has it (rule 3: catalog@2 and
@3 for the two carried items), alone or with `{entry}` by the rule decision
5 applied to 04d7083c79e3 (study alone) and 8066f61ab796 (entry and study).
Then correct decision 5 and point D of ADR-041, the report (search, counts,
Limits), lesson 110 and docs/state/gen.md ("three today"), and take the new
list to prune to the base session. A unit test can hold the mechanical
criterion: an item whose leading alternative cites only STUDY_SOURCES has a
`{study}` piece.

### F2. `{entry}` is evidence any item can give, so rules 2 and 4 catch only a record that admits held-out evidence alone (not blocking)

`classify` (provenance.py 265-273) counts `{entry: X}` as public when X's
top-level sources include one outside p6/p7. X need not be the item's own
entry (g2), the entry need not have changed, and a source cited for another
alternative suffices (demo.bmi.rule, F1). So a new item drafted from a dev
kit passes with `{entry}` added (g1), and an item with public evidence is
removed when a dev kit shows it, if the removal record adds `{entry}` (g6).
Decision 4 says a held-out kit "cannot remove a bullet that a train kit or a
public source made", and the PLAN.md text says such an item "is removed only
on train or public evidence"; the code holds a record to what it declares,
not more. No check can know where a person or the improver learned a bullet;
but `{entry}` costs nothing, and the improver of 11.4 is an agent (rule R1).

Proposed fix: (a) count `{entry: X}` only when X is the item's own entry and,
for a new item or a removal, only when X's file differs from the previous
version's (the item follows a change of the entry, which is what decision 5
says the history did). Checked against the whole history (run 4): all 97 new
and 82 removed items of catalog@2 and all 32 new and 4 removed of catalog@3
belong to an entry whose file changed, so nothing committed fails. (b) Say
in decision 4 and in the report's Limits that the rules hold a record to the
kinds it declares, and that a record that misstates where an item was
learned is caught only by the review of the provenance diff.

### F3. The ARS example counts as public, but it is the pilot's displays (not blocking; a decision for the base session)

`STUDY_SOURCES` (provenance.py 71) holds p6 and p7. The source `ars` is
cited by its example "Common Safety Displays.json", which embeds the results
of CDISCPILOT01: `score/pilot.py` holds the pilot against "the results that
CDISC's ARS example "Common Safety Displays" embeds", and the note on ars of
SOURCES.md names 25 embedded values compared in
`kits/cdiscpilot01/gold/exceptions.yaml`. Nine entries of each of catalog@1
to @3 cite only ars and p6 (tfl.ae.socpt.counts, tfl.columns.arms,
tfl.decimals.rule, tfl.demog.stats, tfl.denominator with ars alone,
tfl.percent.format, tfl.pvalue.format, tfl.tests.include, tfl.vs.layout);
their `{entry}` is public only through ars, and `{source: ars, where: ...}`
passes rule 2 (g3). Two of the report's ten "generic" hits are of these
entries.

Proposed fix: the base session decides, and decision 3 says it: either a
citation of the ARS example counts as the pilot (by source and path, or a
source ID of its own for the example), with the longer list to prune that
follows, or decision 3 states why CDISC's example of the pilot's displays is
public evidence for a reading note.

### F4. Freezing a version turns rule 2 into a listing, and nothing prunes the listed items (not blocking)

Rule 2's result goes to `to_prune` whenever the version's status is
`frozen` (provenance.py 377), not only for the reconstructed versions: a
draft marked frozen in the same commit as its held-out-only items passes
(g5). A draft may carry such an item without a problem (g8; rule 2 covers
new items only), so "to prune in the next draft" is a listing that no check
enforces (point D says "catalog@4 or later"). ADR-041's Consequences say
catalog@4's "new items are judged by rule 2"; the report's Limits say that,
if catalog@4 is frozen at its merge, they "are listed to prune, not
refused". The code does the latter.

Proposed fix: exempt from rule 2 an explicit list of versions whose
provenance was reconstructed (catalog@1 to @3, and catalog@4 if the base
session so decides at the merge), not every frozen version; make the
Consequences and the Limits say the same; drop "in the next draft" from the
listing, or fail a draft above a stated version that carries a
held-out-only item.

### F5. An edit of an item's text drops its evidence (not blocking)

Rule 3 holds for the same anchor only (provenance.py 378-383); decision 1
makes an edit a removal and an addition. In g7 an item with `{entry}` and a
train kit is edited by three words; the new item cites `{entry}` alone and
the removal record `{entry}`: no problem. The held-out kits of an item's
record are lost the same way, which is what rule 3 exists to prevent. An
edit cannot launder a held-out-only item (the new item is held to rule 2).

Proposed fix: let a removal record name its successor (`replaced_by:
ANCHOR`) and hold rule 3 across it; or say in decision 1 that an edit's
record starts fresh and require the successor to keep every held-out piece
of the removed item.

### F6. The split of a kit named by hash is taken on trust (not blocking)

`{kit: train, sha256: HEX}` is train unless the seen list has the hash with
another split (provenance.py 293-299). The hash of a dev kit that is not on
the seen list is accepted as train (g4): an item drafted from a dev kit
before the kit is marked seen passes. Decision 3 says what the code does
("a kit the seen list has as dev or test cannot be cited as train"), but
neither it nor the report's Limits say that the split is otherwise not
checked.

Proposed fix: say it in decision 3 and the Limits; later, a list of train
kits written by a command that reads the kit and its seed, as `seen add`
does, and `{kit: train, sha256}` accepted only from it.

### F7. `gen seen add` writes the row before the kit's reference (not blocking)

`splits.add` writes the row into kits/seen.yaml (splits.py 230) and then the
reference beside the seed file (231-238). If the reference cannot be written
(a read-only folder of the seed file), `_seen` prints "cannot mark the kit
seen" and returns 1 while the row stays; a second `add` is refused as
"already seen", and the kit's number and ID are never written.

Proposed fix: write the reference first (it lies outside every checkout),
then the row; or check that the seed file's folder is writable before
writing either.

### F8. Texts that differ from the code (not blocking)

- Decision 7 ends: the gate seed's "dev and test kits are no held-out kits";
  decision 3, `classify` (provenance.py 292) and the gate's plant (D2 = kit 6
  of the gate seed, refused as held out) treat them as held out.
- Decision 7: "no kit of its set, numbers 1 to 1000"; `_number_of`
  (splits.py 185) also tries the seed itself (a kit of `gen kit`), and the
  reference file holds the split as well as the number and ID.
- Decision 8: `-` "for a case that is no generated kit (HAND01, the pilot)":
  the pilot's report (`score.pilot.lines`) has no lines by unit; a sealed kit
  shows `0 of 1`, which no text says.
- Lesson 110: "written from the pilot's own SAP and CSR" (see F1).

Proposed fix: reword these four places.

### F9. A killed gate run leaves its scratch folder (not blocking)

The scratch is made by `tempfile.mkdtemp` (gate1.py 58-61) and removed only
by the check `done` (71-75). `run_gate` reaches it after failing or crashing
checks, but a run stopped by a signal or by KeyboardInterrupt does not, and
`/tmp/specfirst-exam1-*` (copies of the standard, a kit, throwaway seeds)
stays.

Proposed fix: `atexit.register(cleanup)` when `_scratch` makes the folder.

## Verdict

not signed

F1 is blocking: the provenance of catalog@2 and @3 calls public at least
three items that, by ADR-041's own criterion, were learned from the pilot's
specification and Define-XML, and the list to prune of point D rests on
that. Signing needs F1 fixed (data, ADR-041 decision 5 and point D, the
report, lesson 110, docs/state/gen.md) and the base session's answer on the
new list to prune. F2 to F9 may be fixed with it or recorded for a later
part; F3 needs the base session's decision either way.

## Pass 2

Reviewer: the same agent as pass 1, asked again by the base session.
Date: 2026-12-08. Commits reviewed: `6d6f2d8..bb9bf49` on `track/exam`:
`930c35c` ("the review's findings: the pilot's items, the entry rule, the
ARS example"; 13 files) and `bb9bf49` (one Limits bullet of
docs/reports/exam-1.md, docs only). The code at `bb9bf49` is that of
`930c35c`. The worktree still held the other part's uncommitted and
untracked files; they are not reviewed. Everything was run from an export
of `bb9bf49` (`git archive bb9bf49`) in a scratch folder outside every
checkout, as in pass 1.

### Files read, SHA-256 at bb9bf49

    02bdb0ec53340633edb8b344a85828f810802300efa6bbabe2ba9989802d7e5c  docs/decisions/ADR-041.md
    e20b953dc168b87d4ab1365291a78ed29bd258c44ccb118274bd7059c381ca7a  docs/reports/exam-1.md
    16146bc853d2147a828aca85ac8d8fc4238bcefaad85f836ee6b97f20afe01d2  docs/lessons.md
    876479a2cff32c123fb727d5df764d77431a21b446a0fb21500c9c1bfa5d39fd  docs/state/gen.md
    b96701eedaa9d8f31e1c1c063d1b2d7459cd1a123b2214f55ab718441d63d378  src/specfirst/harness/provenance.py
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py
    96778b922f9e67b48abd837f3a71347da885f60fa211d214ebf07b85fa4a74cc  src/specfirst/exam/gate1.py
    2e96b5c50a0ba1506b51714baee1a6c8a6df7b15f24dd69b5817b00ea18e828b  standard/provenance/catalog@1.yaml
    ef4e931eb625ca9affb3beb0782b3716c37a8ddfffa600db6f060db762658e50  standard/provenance/catalog@2.yaml
    a8a33581b4160927d3ddcf8a4ba8ccf166176df7be8268d6b1ea7e533e432545  standard/provenance/catalog@3.yaml
    fde5321eaa1b3d7cba8bae409312fceda733601cc893937e7154d5036ae72ac9  tests/unit/test_provenance.py
    f67adf95b8ea98c86e1287be8d9296398a35cb3d1c245c95e7b857491631d502  tests/unit/test_seen.py

Also read: the whole diff `6d6f2d8..bb9bf49`; the catalog@1 and @3 entries
of `tfl.population` and `tfl.ae.socpt.counts`.

### What was run (under WSL, from the export of bb9bf49)

1. `pytest -q -p no:cacheprovider tests/unit/test_provenance.py
   tests/unit/test_seen.py`: `58 passed in 16.59s`.
2. Plants of the new rules (rule R5), one at a time, each file restored:

       own entry not checked                       1 failed (test_an_entry_counts_for_its_own_items_and_for_a_new_one_only_when_it_changed)
       unchanged entry counted                     2 failed (the same; test_a_removal_on_an_unchanged_entry_and_a_dev_kit_fails)
       every frozen version taken as reconstructed 2 failed (test_a_reconstructed_version_lists_..., test_any_other_version_fails_on_them_frozen_or_not)
       ars counted public                          1 failed ([study-example])
       removal on an unchanged entry allowed       1 failed (test_a_removal_on_an_unchanged_entry_and_a_dev_kit_fails)
       row written before the reference            1 failed (test_no_row_is_written_when_the_reference_cannot_be)
       data: 6e37299ba6ed without the study        1 failed (test_an_item_that_names_an_alternative_learned_on_a_study_cites_the_study)
       data: 95a2101919fb with its entry beside    1 failed (the same)

3. The probes g1 to g8 of pass 1 again, with a ninth (a probe file of the
   reviewer's outside the checkout; made-up standards in tmp_path whose
   entries keep their bytes from version to version unless a probe changes
   one; `check(..., reconstructed=())` where the made-up labels would
   otherwise be taken for catalog@1 to @3). 9 passed:

       g1  dev kit plus an unchanged own entry, new item      refused ("did not change since")   closed
       g2  another note's entry                               refused ("not the item's own entry") closed
       g3  {source: ars}                                      held out, refused                    closed
       g4  a dev kit's hash called train                      passes                               stated (decision 3, Limits)
       g5  a draft marked frozen with a held-out-only item    refused, nothing listed              closed
       g6  public item removed on dev kit plus unchanged entry refused                             closed
       g7  an edit drops train evidence (entry changed)       passes                               stated (decision 1, Limits)
       g8  a draft carries a listed item                      passes                               stated (decision 4, Limits)
       g9  dev kit plus own entry, entry changed by a comment passes                               new: N1

4. Read-only scripts: `provenance.check` gives the report's output
   (479/494/522 items; public 478/489/513, held out 1/7/16; 9 to prune;
   `provenance: ok`); every item that names (in backquotes) an alternative
   whose own sources are only p6, p7 or ars: 5 in catalog@2 and 13 in
   catalog@3, each with the study; records with the study: 1, 7 and 16
   (sixteen items, as decision 5 says); the five items of pass-1 F1 each
   carry the study; no YAML anchor or alias left in the three files; in
   catalog@1, every alternative whose naming sources are only p6, p7 or ars
   (a heuristic over `where` and `find`).
5. Scans of `git diff 6d6f2d8..bb9bf49`: no byte outside printable ASCII and
   tab, no carriage return, no home folder, user path or key. The diff
   touches no path under `standard/catalog@*`, `standard/houses`,
   `standard/versions.yaml`, `standard/schemas`, `skills`,
   `src/specfirst/compile`, `src/specfirst/machine` or `.github`.

Not run: the gate exam-1 or any of its check functions, the whole suite.
The report's gate section still reads GATES-PENDING; the clean-clone gates
were running on `930c35c` and their logs are not reviewed here.

### Verdict per finding of pass 1

- F1 (was blocking): resolved. Decision 5 now has a rule (an item naming an
  alternative whose only sources are p6, p7 or ars gets the study: alone
  under "Words to look for", with the entry elsewhere; rule 3 for an item
  carried from a version where the alternative had other support), a
  phrase search of every file of p7, and a unit test that holds every
  version to the rule (it fails on both data plants above). Sixteen items
  carry the study; nine are listed to prune, the same nine in ADR-041
  point D, docs/state/gen.md and the report. Lesson 110 is corrected.
- F2: resolved. `{entry}` must be the item's own entry, and for a new item
  or a removal it counts only when the entry's file differs
  (provenance.py, `classify`, kind UNCHANGED); g1, g2 and g6 are closed and
  both plants are caught. Decision 4 and the Limits say a record is held to
  what it declares. Residual: N1.
- F3: decided by the base session (option a, with entries that cite ars
  staying public): `{source: ars}` is held out (g3; plant caught); items on
  alternatives whose own sources are only ars carry the study; `bb9bf49`
  states in the Limits that the pilot's TFL scores are not blind to the
  example. Residual: N2.
- F4: resolved. Only `provenance.RECONSTRUCTED` (catalog@1 to @3) lists;
  any other version fails, frozen or not (g5; plant caught). The
  Consequences and the Limits now agree on catalog@4. That the listing is
  not enforced (g8) is stated in decision 4 and the Limits.
- F5: resolved as documentation: decision 1 and the Limits say an edited
  item's record starts afresh (g7); the successor link is left for later.
- F6: resolved as documentation: decision 3 and the Limits say the split
  of a kit by hash is taken as written unless the seen list has it (g4).
- F7: resolved. The reference is written before the row (splits.py); the
  new test fails when the order is reversed.
- F8: resolved. Decision 7 (the gate seed's dev and test kits count as held
  out; the seed itself is tried; the reference holds the split), decision
  8 (the pilot has no lines by unit; a sealed kit shows `0 of 1`) and
  lesson 110 now say what the code does.
- F9: resolved for an interrupted run (`atexit.register(cleanup)` in
  gate1's `_scratch`); a killed run still leaves the folder, and decision 9
  says so.

### New findings

#### N1. Any byte of an entry's file counts as a change, a comment line included (not blocking)

`classify` compares the bytes of the entry's file in the two versions
(`Context.entry_bytes`). A comment line added to the entry makes `{entry}`
count for any new item of its note, beside a dev kit (probe g9). The gate's
own plant "bullet B on its entry once the entry changed" changes the entry
by a comment line (gate1.py, `Copy.change_entry`). Such an edit does show
in the diff and changes the unit's hash, so the review of the provenance
diff (decision 4) can see it.

Proposed fix: compare the parsed entries (`yaml.safe_load` of both files),
so that a comment or a change of layout is no change, and let the gate's
plant change a statement or a source; or say in decision 3 that a change of
the file's bytes is what counts.

#### N2. The ARS carve-out covers more than "the example alone" (not blocking)

The mechanical rule and its test read an alternative's own `sources` only;
an alternative without sources of its own is judged by its entry, and an
entry that cites ars is public (the base session's F3 decision). In
catalog@2 and @3, eight of the nine entries whose sources are only ars, or
ars and p6, have 17 alternatives without sources of their own, and 24 items in each
version name them with `{entry}` alone: for example
`tfl.tests.include` `anova_chisq` and `anova_fisher`,
`tfl.pvalue.format` `three_decimals` and `four_decimals`,
`tfl.ae.socpt.counts` `subjects` and `subjects_and_events`. Nothing but the
pilot's CSR and the ARS example of its displays supports them. In
catalog@1, where decision 5 read the entry's sources that name each
alternative, `tfl.ae.socpt.sort` `alphabetical` (named by p6 alone) got
the study but `tfl.ae.socpt.counts` `subjects` (named by p6 and ars only)
did not. The Limits bullet of `bb9bf49` states the residual in kind ("only
an alternative, or an item, that rests on the example alone counts as
learned on the pilot"), but not that it reaches alternatives that rest on
the pilot's CSR and the example together, nor how many.

Proposed fix: make the Limits bullet and decision 5 exact (an alternative
without sources of its own, of an entry whose sources are only p6, p7 and
ars, counts as public through the entry: 17 alternatives, 24 items per
version), so that the base session's decision on F3 stands on the real
number; or extend the rule to such alternatives, with the longer list to
prune that follows. Either is the base session's to choose.

### What the signature covers

- `930c35c` and `bb9bf49`, with `d71c64e`, `17962f5` and `6d6f2d8` of pass 1,
  as code, data and text.
- It does not cover the clean-clone gate logs (GATES-PENDING), catalog@4
  and its provenance file at the merge of main, or N1 and N2, which may be
  fixed or recorded later.

Verdict (pass 2): signed

## Pass 3

Reviewer: the same agent as passes 1 and 2, asked again by the base
session. Date: 2026-12-08. Commit reviewed: `3907340` ("exam-1: the four
PHMPT studies of ADR-043 are of tier C; BNT162-01 reserved"), range
`042b944..3907340` on `track/exam`, 5 files. `042b944` (docs only, with
the text of pass 2) is outside the range. Everything was run from an
export of `3907340` (`git archive 3907340`) in a scratch folder outside
every checkout; no gate was run, no seed file was opened, no model was
called. The other part's uncommitted and untracked files in the worktree
are not reviewed.

### Files read, SHA-256 at 3907340

    928b3961a1115cfa636ec6fa6cf02620b5df4fae0342063dd1d40441bbfac3e4  docs/decisions/ADR-041.md
    ddd03a4a8652acafe01e3c6df7052ee13e7ed909aa5234066f7ca947bfefe2cf  docs/reports/exam-1.md
    1bda6edda7b2ad5c3643dc270c561f2d5f7d871909416bf90682d5bc212c14e6  docs/state/gen.md
    c07326781f616fafd7623391edd14add21a2a8e9239dc900c08d03f83b2d50b0  src/specfirst/harness/provenance.py
    7e645a68890bd84cd14fa580ec9d77c0f9433f1767de76bac4c5babc76db4e9f  tests/unit/test_provenance.py

Also read: the whole diff `042b944..3907340`, and decisions 6 and 7 of
ADR-043 as committed on `track/phmpt` (`828b474`, status accepted
2026-12-08), with `git show`, since ADR-043 is not on `track/exam`.

### What was run (under WSL, from the export of 3907340)

1. `pytest -q -p no:cacheprovider tests/unit/test_provenance.py
   tests/unit/test_seen.py`: `62 passed in 16.69s`.
2. Plant (rule R5): the four IDs removed from `STUDIES`, the file restored
   after the run. `test_provenance.py`: `5 failed, 42 passed`; the failures
   are the four new cases (`phmpt-p201`, `phmpt-p301`, `phmpt-bnt162-01`,
   `phmpt-c4591001`) of
   `test_a_new_item_of_a_draft_learned_only_from_held_out_fails` and
   `test_evidence_that_names_nothing_known_fails[study]`, whose message
   lists the sorted IDs.
3. `provenance.check` on the export: `provenance: ok`; catalog@1 to @3
   give 479, 494 and 522 items and 9 items to prune, as in pass 2. No
   provenance file names a PHMPT study.
4. The five files at `3907340`: ASCII only, LF, no user path, no key.

### Checks

- The four IDs are those of ADR-043 decision 7, spelled the same way, all
  of tier C. `STUDIES` is read only by `classify`, by its keys (the tier
  letter is not used), so a new item learned on any of them alone is
  refused like one learned on the pilot; an ID spelled otherwise (for
  example in capitals) is refused as unknown, never taken as public.
- ADR-041 decision 3, docs/reports/exam-1.md and docs/state/gen.md say
  what the code does and agree with ADR-043 decisions 6 and 7 (BNT162-01
  reserved: not read before its exam, for a note or for anything else).

### Notes (not blocking)

- N3. ADR-043 is on `track/phmpt` only, not on `track/exam` or main;
  ADR-041 and `provenance.py` cite it, and ADR-043 in turn cites ADR-041
  as "track exam, not on main". Each citation holds once both tracks are
  merged, in either order; until then each points to a file the other
  branch lacks. Proposed: name the pair in the merge notes of both tracks.
- N4. Only `{study: ID}` covers PHMPT. No PHMPT source is in
  `third_party/sources.yaml` yet; when the work package of ADR-043 point B
  adds the release, and decision 8 adds Pilot 7's `phmpt/` pin under a new
  source name, those names must join `STUDY_SOURCES` (its keys are what
  count), or a `{source, where}` citing them counts as public. Not a
  defect of this commit; for that work package.

### What the signature covers

- `3907340` as code, tests and text. The pass-2 signature and what it
  excludes are otherwise unchanged.

Verdict (pass 3): signed

## Pass 4 (the merge of main a9f80b1 and the provenance of catalog@4)

Reviewer: a fresh context (rule R7), asked by the base session; it has
not read passes 1 to 3 beyond their verdicts and notes. Date:
2026-12-11. Commits reviewed, on `track/exam` at `261c553`: the merge
`25bcb8f` (parents `7d95e11`, the branch, and `a9f80b1`, main: catalog-4a,
methods #32, ops' four slots, read-3a; merge base `a257938`) and `261c553`
("exam-1: standard/provenance/catalog@4.yaml ..."). Read in the worktree;
nothing written into it but this section and pass 10 of
docs/reports/exam-2.review.md. No `specfirst gate`, no clean clone, no
model, no spend; no seed file opened; nothing committed. The pilot's own
documents (sources `p6` and `p7`, and the ARS example) were read in the
fetch cache, read only, by two scratch scripts that enter no folder named
`reference` or `.git`. The scripts lay in a scratch folder of the
session, outside every checkout; what they wrote went to /tmp and was
removed. Two probes took a slot of the heavy lock through `python -m
specfirst.resources hold` (run 6 here, run 3 of pass 10).

### Files read, SHA-256 at 261c553

    b44ca20e5772258f3da877572d35928a440dfbf11069714d445740074a9ed69d  standard/provenance/catalog@4.yaml
    a8a33581b4160927d3ddcf8a4ba8ccf166176df7be8268d6b1ea7e533e432545  standard/provenance/catalog@3.yaml
    c07326781f616fafd7623391edd14add21a2a8e9239dc900c08d03f83b2d50b0  src/specfirst/harness/provenance.py
    7e645a68890bd84cd14fa580ec9d77c0f9433f1767de76bac4c5babc76db4e9f  tests/unit/test_provenance.py
    96778b922f9e67b48abd837f3a71347da885f60fa211d214ebf07b85fa4a74cc  src/specfirst/exam/gate1.py
    a9437f454d7aef500a77355bcb042e2c07436f16ded3b31d86856120db53514f  docs/decisions/ADR-041.md
    b357a4bf3d1c339efcda8e225d26f86b70782daf8481b531100194a2766d665a  docs/decisions/ADR-029.md
    70e8ebb715b49dc6a3608a75cff7044ffeb1c0dc3d97116867ce698fce52f8fe  docs/decisions/ADR-030.md
    224ad235f4033e33220db17121fa134f825587061e9afbc0d9bb2cc4240e6560  docs/reports/catalog-4a.md
    2deb27594f2ad4a0505f97d61c47c4a65e06a181f490e2efa350cc97ff391c93  standard/catalog@4/knowledge/pop.adsl.subjects.md
    1c3ed014ab5bed7748bba791160b615e40b9cd51f774a7cf177d32527fd3ae8e  standard/catalog@4/knowledge/tfl.ae.socpt.threshold.md
    b3a8738bf1ec212bc10e600f43e8cf9af1616b46dd0dac1236094311cb5e7676  standard/catalog@4/knowledge/tfl.columns.arms.md
    79861fffbafc1d6d2da578aad5a66997b53930e0233133ea7e1b977c10c8fd31  standard/catalog@4/entries/pop.adsl.subjects.yaml
    38f49917d3f71ba62090831d549716cb5df05b546fc130617390c34ed2639df8  standard/catalog@4/entries/tfl.ae.socpt.threshold.yaml
    3bfe7a73e1d95cc0350644a23e777fd6ada895ceac9524295fcd3a137a0f6f62  standard/catalog@4/entries/tfl.columns.arms.yaml
    24eabfbb3a3ad66ac455fe0352ecb40046ffd842b4866ad1c484da2d1e2f806b  standard/catalog@4/sources.yaml
    e8cc50ab0483255b6ce1bb21b211b31f9ccca525845b7f48fa093495496cce42  src/specfirst/gates.py
    f073c49be624a7d0a186e9033145aab79661f9546e621814c957eac0c0b814d2  src/specfirst/score/report.py
    bbfa69eed92ef3f4f7887919b231f28322edf60000b94ce5b48ba5c3c8b6314c  src/specfirst/score/kit.py
    315e48edf2ac8388cc68051d182e984c3f09210eae60592167a7d609d47ddeea  src/specfirst/harness/repeats.py
    4b1b73e080b2c9c69db73ef1b03afbeeb923b1abe4efc705a406f1457324cbe8  src/specfirst/harness/runs.py
    6457eb57fc0f9a8a73cdc866b44e5ca916bff24ba757c7e62e2559a3bc1012fc  src/specfirst/harness/command.py
    c99e59913eedb8a7854e76b41743b3389dca2b57a31836eaecf8b03fb4b0c205  src/specfirst/cli.py
    edbe441e2e4c2a9dd4ca9c9a65b6d49b3a3dc650d5986a8d5c9c36986400f98b  CLAUDE.md
    ba8f8efdb74ae3520583639c3fc9b0b51a2beccd703a74ac626a1102c8fe2fa3  CHANGELOG.md
    81fdfad9b49c44809776c68b8cb118bb2fd3d845715990a90724c3251e544719  docs/lessons.md
    2a9ae50483b8bed79860b7178097d0ed6aa3b1f81ea54eafea4c3faca236599d  env/engines.json
    96d1cf3b7a81581cd984400b2226fbc7f3d517a6db332e61e8fae238ad3eaae8  docs/reports/exam-1.md
    1e18f4aff4cc49792df204b20c1d4ff878d1f36fdfb535de4f119339f105fc48  PLAN.md (6.7)
    5ba6208ba1ce3c298ede843cec59aa9c2dae9d6337e3317c47d3d8e856d7447d  docs/reports/exam-1.review.md (before this section)

Also read: `git show --cc 25bcb8f` for gates.py, report.py and
CHANGELOG.md, the diffs `7d95e11..25bcb8f` of score/rounds.py,
tests/unit/test_rounds.py, cli.py and harness/command.py, and catalog@3's
notes and provenance of the three changed entries.

### What was run (WSL, in the worktree; scratch outside it)

1. `specfirst run provenance` (exit 0):

        catalog@1: 479 items, 479 new, 0 removed; items with evidence that is public 478, train 0, held out 1
        catalog@2: 494 items, 97 new, 82 removed; items with evidence that is public 489, train 0, held out 7
        catalog@3: 522 items, 32 new, 4 removed; items with evidence that is public 513, train 0, held out 16
        catalog@4: 542 items, 25 new, 5 removed; items with evidence that is public 533, train 0, held out 18
        to prune (...): 9    (the nine of catalog@1 to @3, as in passes 2 and 3; none of catalog@4)
        provenance: ok

2. A probe over `provenance.load` and `classify` of catalog@3 and @4: 25
   new items (pop.adsl.subjects 14, tfl.ae.socpt.threshold 10,
   tfl.columns.arms 1), 5 removed (all tfl.ae.socpt.threshold, each
   `{entry}` in catalog@3 and under `removed`), 517 carried with the same
   evidence and `text`. Every `{entry}` of a new or removed item
   classifies as public, none as "an unchanged entry". Top-level sources:
   pop.adsl.subjects `adamig`, `p7`; tfl.ae.socpt.threshold `fda-stf`,
   `p6`; tfl.columns.arms `ars`, `p6`. The notes that differ from
   catalog@3 are exactly those three; the entry files that differ are
   those three and pop.randomized.rule (its note is unchanged).
   sources.yaml adds `cardinal` (pinned) and `tern` (document).
3. A phrase search, as exam-1's `p7_phrases.py` did for catalog@1 to @3:
   the longest runs of four words or more of each of the 25 new items
   that stand in the pilot's SAP and CSR (poppler text in /tmp), in the
   819 text files of `p7`, or in the ARS example "Common Safety
   Displays". Hits, each read in context:

        pop.adsl.subjects 0eb37c6bb03f  "screen failures are excluded": p7 submission-pilot3 and -pilot5,
                                        spec/yamaa/adsl.yaml and define-adam.xml (ADSL structure
                                        "one record per subject. Screen Failures are excluded."),
                                        and three review files of p7 that quote it
        pop.adsl.subjects 23f2ee80c1e8  "all randomized subjects and": p7 adsl-claims.json (it quotes
                                        the pilot SAP's safety population; common ICH E9 wording)
        tfl.ae.socpt.threshold 035646bdf459  "in any treatment group": CSR section 12.2.2 and Table 12-1
        tfl.ae.socpt.threshold 3fd222eca804, 4b1a255d2a14  "5% of subjects in": CSR 12.2.2
        others: generic runs ("one record per subject", "this is not a", "by system organ
                class and preferred term", "does not apply to", "are not included in")

   No new item names the pilot, its drug, its disease or its scales; the
   one that names `Scrnfail` (53b745457f5b) and the titrated subject
   (f1e818a8aeb4) carry the study.
4. `ruff check .`: all checks passed. `pytest -q tests/unit/test_provenance.py
   tests/unit/test_gates.py tests/unit/test_release.py
   tests/unit/test_exam_job.py`: `117 passed in 28.92s`.
   `python -m specfirst.release check`: holds. `python -m specfirst.lessons`
   and `--against a9f80b1`: 179 rows, 1 to 179, none of the new ones on
   a9f80b1. `specfirst engines manifest --check`: the manifest of the
   checkout. `python -m specfirst.asciicheck`: exit 0.
5. A three-way probe per conflicted file (base `a257938`, main, branch,
   merge): every line either side added stands in the merge, no line
   either side removed came back. gates.py: main +127/-1, exam +64, all
   kept, no line of neither side. report.py: main +9/-3, exam +20/-6, all
   kept. CHANGELOG.md: main +29/-9, exam +7, all kept. CLAUDE.md: the one
   line both changed is base + main's insertion (the API run record,
   provenance and `run repeats`) + exam's insertion (`seen`, `run
   provenance`, `gen seen`, `exam ...`), character for character.
   docs/lessons.md: main's 25 rows kept; exam's six rows are 174 to 179,
   byte-equal to 149 to 154 after the number. env/engines.json: main's
   superseded registry.json kept, one superseded entry added
   (env/requirements.lock 595a534d... `by` e1c6d24d..., the checkout's
   lock).
6. Under `python -m specfirst.resources hold review-m4-plants`: the gate
   exam-1's checks `provenance_check`, `plants` and `done`, called by a
   probe (the draft of the plants is now catalog@5, after catalog@4);
   waited 28 min for a slot, ran about 2 min:

        == provenance_check   (the counts of run 1, 9 to prune, "provenance: ok")
        -- PASS provenance_check
        == plants
        the example of issue #37 on a draft after the last catalog version; D2 = kit 6 of the
          gate seed (dev, ...), T7 = kit 4 (train)
          the copy with an unchanged draft catalog@5: passes
          planted, bullet B with no record: refused (...)
          ... (20 lines in all: 14 plants refused, each with its reason, and 5 allowed
          changes pass; "listed to prune: 9, none of catalog@5")
        -- PASS plants
        == done
        -- PASS done
        all: PASS      (exit 0)

### Checks: the provenance of catalog@4

Each new item against where ADR-029, ADR-030 and docs/reports/catalog-4a.md
say its entry's change was learned:

- `tfl.ae.socpt.threshold` (#34; ADR-029, Context and decision 6): the
  readings come from cardinal's `inst/templates/fda-table_15.R`, tern's
  `R/prune_occurrences.R` and the FDA guide's Table 15, all public. The
  ten new items cite `{entry}`, the entry changed and cites `fda-stf`:
  public. The five removed items had `{entry}` alone in catalog@3 and are
  removed with `{entry}` (rule 4 holds). True to the documents; see N2
  for the pilot's CSR.
- `tfl.columns.arms` (#42; ADR-029, Context and decision 7; ADR-030,
  decision 5): `f1e818a8aeb4` holds two things. A planned arm with no
  subject is a column with N = 0: from the data-driven grouping of
  ADR-007 and ADR-011 that ADR-030's Context names, per recommendation
  (SME-72), no held-out evidence. A titrated subject makes no column: the
  pilot's high dose arm (ADR-029's Context, lesson 71). `{entry}` and
  `{study: cdiscpilot01}`: right. See N1.
- `pop.adsl.subjects` (#36; ADR-029, Context and decision 5; the report's
  section on it): a new entry, so its whole note is new; `{entry}` is
  public through `adamig`. The entry was prompted by Pilot 7's ADSL
  specification (`spec/yamaa/pilot-program/adsl_v1.yaml`, the filter
  `DM.ACTARM <> 'Screen Failure'`), and the rule of `exclude_screen_failures`
  rests on it alone: the alternative's other source, SDTMIG, supports the
  definition of a screen failure (ARMNRS, SCRNFAIL), not that ADSL leaves
  them out. `53b745457f5b` (the pilot's spelling `Scrnfail`, with
  SDTMIG's ARMNRS and SCRNFAIL and the disposition rule) has `{entry}` and
  the study: right. `7b6f547ac942` ("two rules can give the same count
  with other subjects") comes from the probes of decision 5 and the tiny
  study (8 and 8 subjects, not the same 8); on the pilot the equal counts
  are equal sets, so it was not learned there. The items of `all_dm`,
  `disposition_or_dosed`, `randomized_or_dosed` (admiral, ICH E3, ICH E9),
  the traps on population flags and "enrolled", and the provisional
  default (ADR-029, decision 3) are public. `0eb37c6bb03f` is not: P4-F1.
- No new item is learned from a dev, test or sealed kit or from a study
  of tier B: none of the three documents names a generated kit of a seed,
  kn189, kn564 or a PHMPT study; the facts of the report are the tiny
  study of the tests and the pilot.
- `{entry}` is public by the module's rule for each of the three
  entries: `adamig`; `fda-stf`; `ars` (an entry that cites `ars` stays
  public, ADR-041 decision 3, F3), and each entry's file changed since
  catalog@3, so none is "an unchanged entry".
- Rule 3: the 517 carried items keep catalog@3's evidence, the 16
  held-out ones among them. Counts: public 533 = 513 + 25 - 5; held out
  18 = 16 + 2.

### Checks: the merge, for exam-1

- The six conflicted files kept both sides (run 5). gates.py has the
  gates read-3a, exam-1 and exam-2 and the functions `_read3a`, `_exam1`,
  `_exam2`; report.py prints main's provenance on the first and last line
  of a score and exam-1's `seen` column; CLAUDE.md, CHANGELOG.md,
  docs/lessons.md and env/engines.json are as the merge's message says
  (lesson 151 of main: one superseded entry, `by` the checkout's lock).
- Merged without a conflict: `score.report.lines(result, provenance)`;
  exam-1's callers (gate1's seen column, `score.kit`, `score.gate`) pass
  the result alone and get the line without provenance, and `runs.score`
  passes it, with the seen column through `kits.case`. cli.py and
  harness/command.py keep `run provenance`, `gen seen` and `exam`.
  score/rounds.py keeps the record's `seen`; test_rounds.py keeps exam-1's
  assertion beside main's provenance `none`. gate1's plants take the last
  catalog of standard/versions.yaml, now catalog@4, so their draft is
  catalog@5; bullet A stands unchanged in catalog@4's note (run 6).
- New on the branch with the merge: read-3a's `specfirst run repeats`
  (harness/repeats.py), a score by unit over a set of kits: P4-F3.

### Findings (must change)

#### P4-F1. A new item learned from the pilot's specification has `{entry}` alone

`pop.adsl.subjects` `0eb37c6bb03f`, under "Words to look for":
`exclude_screen_failures`: "screen failures are excluded from ADSL", "all
subjects except screen failures", "screen failure data are listed only
and are not part of the analysis datasets". Its record is `{entry}`. Its
first phrase is the ADSL structure of the pilot's Define-XML and yamaa
specification in `p7` ("one record per subject. Screen Failures are
excluded.", submission-pilot3 and -pilot5, spec/yamaa/adsl.yaml and
spec/define/define-adam.xml), a run of four words, the measure decision 5
of ADR-041 set for catalog@1 to @3; its third phrase restates the pilot
SAP's sentence on screen failures ("Demographic data for screen failures
will be included in the data tabulation datasets, but not in the analysis
datasets"). The alternative it names rests, for its rule, on the pilot's
specification alone (above), and the catalog-4a session read the pilot's
specification and SDTM for this entry. Decision 5 read each such hit and
gave the study to the ones that quote the pilot's own specification,
keeping `{entry}` alone only for common SAP language ("date of first
dose"); this one says exactly the decision the pilot's specification
makes. `66155fba0f6b` ("SAP: ... 'screen failures are not included in
the analysis datasets'") restates the same SAP sentence in other words
(the shared run is only "in the analysis datasets"), which a phrase
search cannot see.

Fix: add `{study: cdiscpilot01}` to `0eb37c6bb03f` beside `{entry}` (rule 2
still holds through the changed entry, so the item is not listed to
prune; "held out 18" becomes 19), and decide `66155fba0f6b` the same way;
or reword the item so that it no longer quotes the pilot; or, if the author holds the
phrase common define language, show the search and its hits for
catalog@4 in docs/reports/exam-1.md, as decision 5 does for catalog@1 to
@3. Either way the report should say how catalog@4's records were made
(N4): the commit names ADR-029 as its only ground.

#### P4-F2. The report cites lessons by the numbers they had before the merge

The merge renumbered exam's lessons 149 to 154 to 174 to 179, as
CLAUDE.md asks, but the texts that cite them were not changed. In
docs/reports/exam-1.md, "lesson 150" (line 215; now 175) and "lesson
149" (lines 249 and 265; now 174) now name issue-32's lessons on
survival::coxph's control and on `cd` in the Bash tool. Fix: 149 -> 174,
150 -> 175 there (docs/state/gen.md and docs/reports/exam-2.md: pass 10,
P10-F2).

#### P4-F3. `run repeats` scores units over kits and says nothing of seen kits

PLAN.md section 6.7, in the text exam-1 adopted, says that "each score
line of a unit says how many of its kits are seen"; ADR-041, decision 8,
gives the column to a score's lines by unit and the count
(`splits.seen_count`) to a summary over kits, as the round record has it.
read-3a's `specfirst run repeats --runs DIR... --kits DIR`, merged here,
writes per condition the mean and range of the reading score "by unit"
over a set of kits (`repeats.summary`, `repeats.lines`: "<condition>:
value, unit <u>: ..."), and the decisions that change "by unit", with no
seen count. The kits of the gate seed are never seen (decision 7), but
`--kits DIR` takes any folder, a private dev seed's included, and PLAN
11.1 makes that spread what a claim between conditions reads. Neither
side was wrong alone; the branch that holds both now breaks exam-1's
rule, and main will once it is merged.

Fix: give the lines by unit of `run repeats` the seen count over the
kits of the set (`splits.seen_count`, against the checkout's list), with
a test; or, if the base session leaves it for later, state the gap in
ADR-041 decision 8, the report's Limits and docs/state/gen.md, with the
work package that closes it.

### Notes (not blocking)

- **P4-N1.** `tfl.columns.arms` cites only `ars` and `p6`, so its
  `{entry}` is public through the ARS example alone (pass 2, N2; the
  base session's F3). `f1e818a8aeb4`'s only evidence that is not held out
  is that entry, and the item says itself that no public source is named
  yet for an arm with no subject. Consistent with F3; it is one more
  item of the kind N2 counted.
- **P4-N2.** The pilot's CSR writes the wording `threshold_without_arm`
  lists: "those reported in >= 5% of subjects in any treatment group"
  (section 12.2.2) and Table 12-1, "Most Common AE's (>=5% Subjects in any
  Treatment Group)". The documents credit the readings to tern, cardinal
  and the FDA guide, so `035646bdf459` keeps `{entry}`. The item it
  replaces, `55886b776397` of catalog@1 to @3 ("preferred terms reported
  by at least 5% of subjects in any treatment group"), is close to the
  CSR's "reported by >= 5% of subjects in any treatment group" and has
  `{entry}` alone in all three; exam-1's searches did not list it (a
  ">=" against "at least" may have cut the run). Outside these two
  commits: whether catalog@1 to @3 add the study to it (rule 3 allows
  adding) is the base session's call.
- **P4-N3.** For the catalog track: `tfl.ae.socpt.threshold`
  `d467c9ed428c` says "a term that 6% of one arm and 3% of the two others
  have (13 of 300, 4.3%)"; 6 + 3 + 3 of three arms of 100 is 12 of 300,
  4.0%. The probe of the report plants 6, 4 and 3 (13 of 300). A fix is a
  new item of a draft whose entry changed: `{entry}` again, and the
  provenance file follows.
- **P4-N4.** docs/reports/exam-1.md's Limits say "From catalog@4 on, an
  item gets its record when it is written". catalog@4's notes were
  written on `track/catalog4` without records, and `261c553` wrote them
  afterwards in another session from ADR-029 and the report: a
  reconstruction too, held (rightly) to rule 2 in full, as catalog@4 is
  not in `RECONSTRUCTED`. The Limits could say so, and that from
  catalog-4b on the part that writes a note writes its record.
- **P4-N5.** "Provenance" now names two things on one branch: where a
  run's answers came from (read-3a: `fresh`, `stored`, `replayed`,
  `none`; the gate read-3a's check "provenance") and where a note's item
  was learned (`specfirst run provenance`, standard/provenance/; the gate
  exam-1's check "provenance"). CLAUDE.md puts them three sentences apart.
  "The notes' provenance" in the help of `run provenance` and in
  CLAUDE.md would keep them apart.

### What the signature would cover

`25bcb8f` (the merge, for exam-1's files and what they do) and `261c553`
(standard/provenance/catalog@4.yaml) as code, data and text. Not the
clean-clone gates of `261c553`, the author's `make test` (queued), or
catalog@4's own content beyond its provenance (catalog-4a's review).

Verdict (pass 4): not signed

## Pass 5 (the answers to pass 4)

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work package and none of passes 1 to 4, and read those passes
for their findings, notes and verdicts only. Date: 2026-12-11. Commits
reviewed on `track/exam`: `7549560` (ADR-041, the amendment of exam-2,
text only; no file of exam-1) and `57d2cd0` ("exam-1, exam-2: review
passes 4 and 10 answered; sealed exams held to the code of their freeze
(N9)"). Between `261c553` (pass 4) and them lies `c1216c9`, the merge of
main `8f37da8` (docs and four records of standard/BACKLOG.yaml, no
conflict). exam-1's share of `57d2cd0`: standard/provenance/catalog@4.yaml
(two lines), src/specfirst/harness/repeats.py, harness/command.py and
harness/gate3a.py (the seen count of `run repeats`),
tests/unit/test_repeats.py, docs/reports/exam-1.md, and a clause each of
CLAUDE.md, CHANGELOG.md and docs/state/exam.md. The rest of `57d2cd0` is
exam-2's (pass 11 of docs/reports/exam-2.review.md). The worktree was
clean at `57d2cd0` (Windows git). The light checks ran under WSL in the
worktree with PYTHONDONTWRITEBYTECODE=1 and `ruff --no-cache`; the scripts
lay in a scratch folder of the session, outside every checkout, and their
scratch output went to /tmp and was removed. Nothing was written into the
worktree but this section and pass 11; nothing committed, pushed or
posted. No gate, no clean clone, no model, no spend; no seed file opened,
no key handled.

### Files read, SHA-256 at 57d2cd0

    74bd3beb5300792ca9013c133081c89d485cd92ef7fea4fe5f82b4474e8ceed6  standard/provenance/catalog@4.yaml
    92210b2d08d0a198ffd2fb04474895ce947e24909d4af741bdb4672c9394424a  src/specfirst/harness/repeats.py
    90d42823be67f9569f295b8876a8356d4912448bb021206b8c042b171c889493  src/specfirst/harness/command.py
    f37cd4eb4d9d27c8b5b2f060b580043e2a3379d06d2b034239a1b00cb8bfdad6  src/specfirst/harness/gate3a.py
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py
    0005db04a1cf4b5f3ac9309b9cc48bd6d327295cb980987df0391fd7fc0462b8  tests/unit/test_repeats.py
    642b6bcab7f7df21a1b1884e303578f448858fe8a14514714e405c2342fff014  docs/reports/exam-1.md
    d50028e063e9b1a525f9761ee360e6c7d80a1f2b8de75ee6f886569d0d2f7da2  docs/state/exam.md
    6956c338da6413b7567fe0b92976ef5cf110f92869a673b9ef2da6aff97012c8  docs/lessons.md (rows 173 to 180)
    25777155fd0ff68d04bd5e9a1dc57f74362b8841aa2e27fcfce5e9585c2b49ba  CHANGELOG.md
    86e8e21bd0e1106da0246a4d612de0449b9258076e55890ee059cf8eb13076b3  CLAUDE.md
    a5fa3e2c6d1070e977e701312152fbeedcd7c0dab38fefc52e36a2c0b71ffc48  docs/decisions/ADR-041.md
    d96a31862e5221ff8bcbad34775d30d07464c7469ad77d4de671fa7e345c3aa4  docs/reports/exam-1.review.md (before this section)

Also read: `git diff 261c553 57d2cd0` and `git diff c1216c9 57d2cd0` of
these files (Windows git), `git log 8f37da8..origin/main` and its
`--stat` for src/, standard/ and docs/lessons.md.

### What was run

1. Light checks (WSL, 15:23 to 15:25 UTC), each in the worktree:

       $ ruff check --no-cache .
       All checks passed!
       $ specfirst run provenance
       catalog@1: 479 items, 479 new, 0 removed; ... held out 1
       catalog@2: 494 items, 97 new, 82 removed; ... held out 7
       catalog@3: 522 items, 32 new, 4 removed; ... held out 16
       catalog@4: 542 items, 25 new, 5 removed; items with evidence that is public 533, train 0, held out 20
       to prune (items of catalog@1 to catalog@3, ...): 9    (the nine of passes 2 to 4)
       provenance: ok                                         (exit 0)
       $ python -m specfirst.release check
       release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
       $ python -m specfirst.asciicheck
       ASCII check: 1751 files checked, 0 with non-ASCII bytes
       $ pytest -q -p no:cacheprovider tests/unit/test_exam_job.py tests/unit/test_repeats.py tests/unit/test_gates.py
       91 passed in 7.73s
       $ python -m specfirst.lessons --against origin/main     (exit 1)
       lessons: lesson 174 is on origin/main already (found in read-1c); renumber to 180
       ... (175 to 179 likewise, to 181 to 185)
       lessons: lesson 180 then follows as 186

   origin/main, the local ref, is `c3ecbfc`, which `57d2cd0` does not
   hold (`git merge-base --is-ancestor origin/main 57d2cd0`: exit 1):
   P5-N1.
2. The records of the four items of catalog@4 that carry the pilot
   (standard/provenance/catalog@4.yaml): `0eb37c6bb03f` (lines 830 to
   834), `53b745457f5b`, `66155fba0f6b` (lines 852 to 856) and
   `f1e818a8aeb4`: each `{entry}` and `{study: cdiscpilot01}`.
3. Rule R5 of P4-F3: src/, tests/ and pyproject.toml of `c1216c9`
   exported (Windows `git archive`) into /tmp, test_repeats.py of
   `57d2cd0` copied over it, `pytest -q -p no:cacheprovider
   tests/unit/test_repeats.py -k seen` there (pyproject.toml's `pythonpath
   = ["src", "tests"]` imports the export's modules; the TypeError shows
   it), run twice with the same result (the second at 15:49 UTC):

       E   TypeError: summary() takes 1 positional argument but 2 were given   (test_repeats.py:254)
       E   AttributeError: 'Draw' object has no attribute 'seed'               (test_repeats.py:283)
       2 failed, 31 deselected in 0.70s

   On `57d2cd0` both pass (run 1). The export was removed.

### The findings and notes of pass 4, judged on 57d2cd0

- **P4-F1 answered.** `0eb37c6bb03f` and `66155fba0f6b` carry
  `{study: cdiscpilot01}` beside `{entry}`; held out goes from 18 to 20,
  neither item is listed to prune (rule 2 holds through the changed
  entry), and `provenance: ok` (runs 1 and 2). The report's new section
  "The provenance of catalog@4" says how the records were made (rule 3
  for the 517 kept items, `{entry}` for a new item of a changed entry,
  the study where ADR-029 or the review says the pilot prompted an item,
  `{entry}` for the five removed), which was the rest of the fix and N4.
- **P4-F2 answered.** exam-1.md cites lesson 175 (line 215) and 174
  (lines 323 and 339); rows 174 and 175 of docs/lessons.md are exam-1's
  (149 and 150 before the merge). docs/state/exam.md says once that
  exam's 149 to 154 are 174 to 179 from `25bcb8f` on, for gen.md and the
  review passes, which keep their numbers. The numbers move again with
  the next merge of main (P5-N1).
- **P4-F3 answered.** `repeats.collect` keeps the seed_sha256 of each
  run's kit on its Draw; `summary(draws, rows)` counts, per unit of a
  line, the kits of the set that the seen list marks for that unit
  (`splits.seen_count`, "of" the size of the set); `lines` ends each
  spread line and each difference line of a unit with "seen k of n kits".
  `specfirst run repeats` and the gate read-3a pass `splits.load(root)`,
  the checkout's kits/seen.yaml, so a private dev seed's kits are held to
  the same list as the round record's. A kit outside the set, or seen
  for another unit, does not count (the test). Planted first (run 3).
  The line of the decisions that change "by unit" carries no count; it is
  no score line, and PLAN.md 6.7 asks the count of score lines.
- **P4-N1.** The section on catalog@4 names `f1e818a8aeb4` with the
  study; see P5-N2 for the Limits.
- **P4-N2, P4-N3, P4-N5.** Passed to the base session and listed among
  docs/state/exam.md's follow-ups: the right place, as they concern
  catalog@1 to @3, the catalog track and a word of two tracks.
- **P4-N4 answered.** The Limits say that catalog@4's records too were
  written after its notes, held to rule 2 in full (catalog@4 is not
  reconstructed), and that from catalog-4b on the part that writes a
  note writes its record.

### New findings (must change)

None.

### Notes

- **P5-N1. Main moved.** origin/main (the local ref) is `c3ecbfc`: it
  merges read-1b and read-1c (`377713d`) and the base session's
  `797bc48`, all before `57d2cd0` was committed. Its six new lessons are
  174 to 179, so the lessons check against it fails (run 1), and the next
  merge of main renumbers exam's 174 to 180 as 180 to 186: the citations
  that P4-F2 and P10-F2 fixed (exam-1.md lines 215, 323, 339; exam-2.md)
  and the sentence of docs/state/exam.md change again. The same merge
  changes 18 files of src/ and standard/ (`git diff --name-only 8f37da8
  origin/main -- src standard`), among them nine of src/specfirst/score/
  (scorer.py, kit.py, build.py among them), which exam-1's seen column
  and exam-2's records call: a pass like pass 4 at that merge.
  docs/state/exam.md still says main is merged up to `8f37da8` and plans
  the clean-clone gates of the final commit before "ready"; with main at
  `c3ecbfc`, the merge of main comes first, or the gates run on a commit
  the merge then changes.
- **P5-N2. Three sentences of the report say a little more than what
  happened.** "The review's phrase search ... found those two": pass 4's
  search found `0eb37c6bb03f`; `66155fba0f6b` was read, and pass 4 says
  a phrase search cannot see it. "failed on the code before the change
  (`AttributeError ...`, 2 failed)": one of the two fails with a
  TypeError (run 3). P4-N1 "stated above and in the Limits": the Limits
  still count the items public through `ars` alone for catalog@2 and @3
  (24 items per version), without catalog@4's `f1e818a8aeb4`. None
  changes what was done.

### What the signature covers

exam-1's share of `57d2cd0` (above), with `7549560` (no file of exam-1),
as code, data and text. Not the clean-clone gates of the final commit,
the author's `make test` on `57d2cd0` (queued), or the next merge of
main (P5-N1).

Verdict (pass 5): signed

## Pass 6 (the merge of main c3ecbfc)

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work package and none of passes 1 to 5, and read those passes
for their findings, notes and verdicts only. Date: 2026-12-11. Commits
reviewed on `track/exam`: `f7d971a` ("exam-2: review pass 11 answered:
...", exam-1's share: docs/reports/exam-1.md, the answers to pass 5) and
`9821779`, the merge of main `c3ecbfc` (read-1b, read-1c, ADR-033 and the
base session's `797bc48`), parents `f7d971a` and `c3ecbfc`. No code of
exam-1 changed after `57d2cd0` (pass 5): repeats.py, harness/command.py,
harness/gate3a.py, gen/splits.py, test_repeats.py and
standard/provenance/catalog@4.yaml hash as pass 5 lists them. The rest of
the two commits is exam-2's (pass 12 of docs/reports/exam-2.review.md,
written by the same reviewer). The worktree was clean at `9821779`
(Windows git). The checks ran under WSL in the worktree with
PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache` and `pytest -p
no:cacheprovider`; the scripts lay in a scratch folder of the session,
outside every checkout; scratch output went to /tmp and was removed.
Nothing was written into the worktree but this section and pass 12;
nothing committed, pushed or posted. No `specfirst gate`, no clean clone,
no model, no spend; no seed file opened.

### Files read, SHA-256 at 9821779

    92210b2d08d0a198ffd2fb04474895ce947e24909d4af741bdb4672c9394424a  src/specfirst/harness/repeats.py
    90d42823be67f9569f295b8876a8356d4912448bb021206b8c042b171c889493  src/specfirst/harness/command.py
    f37cd4eb4d9d27c8b5b2f060b580043e2a3379d06d2b034239a1b00cb8bfdad6  src/specfirst/harness/gate3a.py
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py
    74bd3beb5300792ca9013c133081c89d485cd92ef7fea4fe5f82b4474e8ceed6  standard/provenance/catalog@4.yaml
    0005db04a1cf4b5f3ac9309b9cc48bd6d327295cb980987df0391fd7fc0462b8  tests/unit/test_repeats.py
    46a27525d1517da180ed8e77c3ee68bb1b7d5a17fd2c583680f2ebc47a458e9d  src/specfirst/score/scorer.py
    da50acbd4d2bc05dd3662497fd7c39007f184a5edc99194d51b8f53116964d1d  src/specfirst/score/kit.py
    f073c49be624a7d0a186e9033145aab79661f9546e621814c957eac0c0b814d2  src/specfirst/score/report.py
    075ead27b4915423213f1dece37bf20e9e239e9a0b2f25a6d13c7d730f179c7d  src/specfirst/score/rounds.py
    cae7e82c525942b3869539249de90c7eac79eec995f4ad30696677faeb460c95  src/specfirst/score/pilot.py
    2d22b869f49bef4b5ec81514bc1a33b83600b41b4c3e366885f84c41f6e00858  docs/reports/exam-1.md
    49c95dfe5ada2dcf063a9e9cda1cc8d5283f783c58b5ef07a019bbe28fe8e4e6  docs/state/exam.md
    ee3cac10accb2c01c7ec5c0c3831f6ef6d98e71a91e5defe402031ec06d2a653  docs/lessons.md
    36e769c094192bd5e0fe9eafc89936d2d0a75f29cb2d86f128fcc4d6b2972642  CHANGELOG.md
    78ba26d68a3824bb9274131d5339bc145e4a0e9a35702fcfb26d0381e471e1fe  CLAUDE.md
    824da278b96bbe09f4d0eb589884ffe87dcf7aad9db1b0d3d7ed278638d9acc3  docs/decisions/ADR-041.md
    0121af39076f26a554e38743e01235687f8496ec78bbcf6e21aae4c9b01421c7  docs/reports/exam-1.review.md (before this section)

Also read (Windows git): `git show 9821779` (message and `--stat`), `git
diff c3ecbfc 9821779` of src/specfirst/score/, src/specfirst/kit.py,
CLAUDE.md and CHANGELOG.md (what the branch adds to main), `git diff
f7d971a 9821779` of exam's reports and state file, `git diff 57d2cd0
f7d971a -- docs/reports/exam-1.md`, and main's change of
src/specfirst/score/build.py (`git diff f7d971a 9821779`) for what reaches
the four scores.

### What was run

1. Light checks (WSL, 17:08 to 17:10 UTC), each in the worktree:

       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst.release check
       release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
       $ python -m specfirst.asciicheck
       ASCII check: 1778 files checked, 0 with non-ASCII bytes
       $ specfirst run provenance          (exit 0; the nine items to prune as before)
       provenance: ok
       $ python -m specfirst.lessons --against origin/main
       lessons: 186 rows, numbered 1 to 186, and none of the new ones is on origin/main
       origin/main c3ecbfc; git merge-base --is-ancestor origin/main HEAD: exit 0

2. The merge's lessons and CLAUDE.md (each side read with `git show
   <rev>:<file>` into /tmp and compared by a script):

       main's rows 1 to 179 kept unchanged: True
       the branch's rows 174 to 180 are the merge's 180 to 186, texts unchanged: True
       the merge holds nothing else: True
       CLAUDE.md lines: 59 at f7d971a, 59 at c3ecbfc, 59 at 9821779

3. `pytest -q -p no:cacheprovider tests/unit/test_exam_job.py
   tests/unit/test_repeats.py tests/unit/test_gates.py
   tests/unit/test_exam_workflow.py`: `150 passed in 11.64s`; and main's
   new light tests beside exam-1's, `tests/unit/test_score_parts.py
   test_outputid.py test_seen.py test_provenance.py`: `117 passed in
   17.64s`.

### The notes of pass 5, judged on f7d971a and 9821779

- **P5-N1 answered.** Main `c3ecbfc` is merged (`9821779`): the lessons
  check against it passes (run 1), exam's seven rows moved from 174 to 180
  to 180 to 186 with their texts unchanged (run 2), and exam-1.md cites
  181 (line 215) and 180 (lines 327, 343), each the row it meant; the
  sentence of the merge of catalog@4 says the rows moved again, and
  docs/state/exam.md says it once, with main merged up to `c3ecbfc`. The
  full `make test` on the merge and the clean-clone gates are the
  author's and queued (docs/state/exam.md, Next).
- **P5-N2 answered.** The three sentences now say what happened: the
  phrase search found `0eb37c6bb03f` and `66155fba0f6b` was found by
  reading; one planted test failed with an AttributeError, the other with
  a TypeError; the Limits name `f1e818a8aeb4`, the new item of
  tfl.columns.arms, with the pilot beside `{entry}` (catalog@4.yaml
  lines 1334 to 1338). The report's pass 5 paragraph states both notes
  correctly.

### The merge 9821779, for exam-1

- **The conflicts kept both sides.** scorer.py's `Case` holds exam-1's
  `split` and `seen` after `features` and main's `outputs` and `accept`
  after them, every field with a default, so no caller's positional
  arguments move (the two constructors, score/kit.py and score/hand.py,
  pass keywords); `Result` keeps `split` and `seen` after `pending`, and
  `run` passes them by keyword. score/kit.py's `case` passes exam-1's
  `split=split, seen=seen` and main's `outputs=outputs_of(kit.manifest)`
  (main passes no `accept` there either). docs/lessons.md: run 2.
  CLAUDE.md: main's line 14 on the parts of an output and the plan as a
  score, with exam's clauses on `run repeats`, the round record's `seen`,
  provenance and the exam appended; 59 lines.
- **Nothing of read-1b or read-1c changes what exam-1 does.** The column
  `seen` is a cell of the reading table's unit rows (`report.reading_lines`);
  read-1b and read-1c change the build score's lines (`BuildScore.lines`,
  parts and plan), which the column does not touch. In
  `rounds.make` (unchanged by the merge) a line's counts come from
  `build_counts`, which reads `strict`, `lenient`, `correct` and the cell
  counts; main's build.py says that the four scores do not read the parts
  (a verdict is an output's own field), so a round record's counts and its
  `seen` per line mean what they meant. `run repeats` and the gate read-3a
  (`splits.seen_count`) are untouched. The reverse: exam-1's additions are
  keyword fields with defaults and that one column, which prints "-" for a
  case of no split (the pilot, HAND01). score/pilot.py now reads the pilot's
  design features from kits/cdiscpilot01/kit.yaml, but only the pilot's
  paths call it (score/pilot.py, harness/pilot.py, score/gate.py, the edit
  loop and its rebuild, gen/separate.py), none of exam-1's.

### New findings (must change)

None.

### Notes

- **P6-N1. The merge of `c3ecbfc` is told in exam-1's report only as
  coming.** Its one code conflict is exam-1's (`scorer.Case`: `split` and
  `seen` beside main's `outputs` and `accept`); the merge message and
  docs/state/exam.md say how it was resolved, while exam-1.md, which has
  a section for the merge of `a9f80b1` ("The merge of catalog@4"), gives
  the new lesson numbers there and says in its pass 5 paragraph that the
  merge comes next. A sentence that `9821779` made it and how `Case` was
  resolved, with the `make test` of the merge once it has run (R8), would
  complete it.
- **P6-N2. Gates on the final commit.** The author's `make test` on
  `9821779` and the clean-clone gates (exam-2, exam-1, read-3a, read-1d,
  read-1a, read-1b, read-1c, gen-2a, repo-1, read-2a) are queued; their
  output belongs in the reports.

### What the signature covers

exam-1's share of `f7d971a` and of the merge `9821779` (above), as code,
data and text. Not the author's `make test` on `9821779`, the clean-clone
gates of the final commit, or a later merge of main.

Verdict (pass 6): signed

## Pass 7 (the merges of main 6a68fdf and 7d59929)

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work package and none of passes 1 to 6, read those passes for
their findings, notes and verdicts only, and writes pass 13 of
docs/reports/exam-2.review.md on the same commits. Date: 2026-12-12.
Commits reviewed on `track/exam`: `a4951d0`, the merge of main `6a68fdf`
(read-3a's amendment K11 to K14, ops-1 K2, the base session's SME-90),
parents `ebac2bc` and `6a68fdf`, no conflict; and `3fc0610`, the merge of
main `7d59929` (read-3a's second amendment, K17 to K27 and item 4),
parents `0bb108d` and `7d59929`, two conflicts (src/specfirst/harness/
repeats.py and docs/lessons.md). `0bb108d` between them changes docs only.
The worktree was clean at `3fc0610` (Windows git). The checks ran under
WSL in the worktree with PYTHONDONTWRITEBYTECODE=1, `ruff --no-cache` and
`pytest -p no:cacheprovider`; the scripts, the probe and the plant plugin
lay in a scratch folder of the session, outside every checkout; scratch
output went to /tmp and was removed. Nothing was written into the
worktree but this section and pass 13; nothing committed, pushed or
posted. No `specfirst gate`, no clean clone, no heavy job (every slot was
held by the author's `make test` and gates), no model, no spend; no seed
file opened.

### Files read, SHA-256 at 3fc0610

    74fa56b3db0de13717cd5cf68dc54db5e6664fac0e1b7f555fdc3968b8c2f53a  src/specfirst/harness/repeats.py
    71d55ce1d6b397137f92c431bf9589caf6ff1da53f6e21c1c28f4bd6d8dd1d3d  src/specfirst/harness/gate3a.py
    90d42823be67f9569f295b8876a8356d4912448bb021206b8c042b171c889493  src/specfirst/harness/command.py
    9b69f74c0cf61a41fed9dd06b5c6cb7e6dae48b29110fabd644ef1a9b4f7b867  src/specfirst/harness/runs.py
    deb993f30b41a95d9c4cf290358315a904719d658a8c4a9ece4aea545a10ab51  src/specfirst/harness/record.py
    ea2773f5d426f23485c889524bba1ed5c44e290d948ab43f41758be2bf46e25a  src/specfirst/gates.py
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py
    a15460cc883865a9186ae83e9fe1910deda133f66a712d8698fe7719327bf342  tests/unit/test_repeats.py
    db32d633581aab38cc8eefc2d5752c0b5d2e78e8d0a1221d474312a6829ffa12  docs/lessons.md
    40540ddadf231d33c420cebc4604d54b8aa4748beae0db9fae31fdf57e902040  docs/reports/exam-1.md
    fd89bc713b643c5cfa4cdb1cafc8f54fb14f52fe781ac312457dde8d16226467  docs/reports/exam-2.md
    7f42b3d5dfcc8814ae4f270bb2fc1367f981c593fb9711b15db470d9bed030c2  docs/state/exam.md
    1778d37a384d838de724d13a27c1b8109746cefb078adaae5c6500e4dcf3e493  CHANGELOG.md
    78ba26d68a3824bb9274131d5339bc145e4a0e9a35702fcfb26d0381e471e1fe  CLAUDE.md
    d3d8af3f2152765646a0c806e2bbd8b82db983af15a842578eccf9685fdefb63  docs/reports/exam-1.review.md (before this section)

splits.py and command.py hash as in pass 6. Also read (Windows git):
`git show a4951d0` and `git show 3fc0610` (messages and `--stat`); `git
diff 7d59929 3fc0610 -- src tests` (what the branch adds to main: in full
for repeats.py, gate3a.py, command.py, gates.py and test_repeats.py); `git
diff 0bb108d 3fc0610` of repeats.py, record.py, gates.py, CHANGELOG.md,
docs/lessons.md and exam's three texts (what main brought); `git diff
ebac2bc a4951d0` of record.py, test_repeats.py and CHANGELOG.md; and `git
diff 9821779 3fc0610` of runs.py (the hunks), outputs.py and canary.py.

### What was run

1. Light checks (WSL, 09:21 to 09:22 UTC), each in the worktree:

       $ ruff check --no-cache .
       All checks passed!
       $ python -m specfirst.lessons --against origin/main
       lessons: 190 rows, numbered 1 to 190, and none of the new ones is on origin/main
       origin/main 7d59929; git merge-base --is-ancestor origin/main HEAD: exit 0
       $ python -m specfirst.release check
       release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
       $ python -m specfirst.asciicheck
       ASCII check: 1793 files checked, 0 with non-ASCII bytes
       $ specfirst run provenance          (exit 0; the items to prune listed as before)
       provenance: ok

2. Each side against each merge, src/ and tests/ (Windows git; `git diff
   --numstat`, and the changed lines of `git diff -U0`): what a side
   changed over the merge base is exactly what the merge changed over the
   other parent.

       a4951d0 (base c3ecbfc): branch side == 6a68fdf..a4951d0: True; main side == ebac2bc..a4951d0: True
       3fc0610 (base 6a68fdf): branch side == 7d59929..3fc0610: True; main side == 0bb108d..3fc0610: True
       test functions in test_repeats.py: ebac2bc 18, 6a68fdf 19, a4951d0 21;
         0bb108d 21, 7d59929 26, 3fc0610 28; each merge the union of its parents, none lost,
         none twice; lines removed from the branch's file by either merge: one, main's own
         change of the helper `made` (6a68fdf adds `outputs` to the planted record)

3. docs/lessons.md (each revision's file by `git show`, compared by a
   script):

       3fc0610: 190 rows, numbered 1..190 in order: True (the worktree's file is the blob)
       3fc0610: rows 1..182 == main 7d59929 rows 1..182: True; non-row lines == 7d59929's: True
       0bb108d exam rows: [180, 181, 182, 183, 184, 185, 186, 187]
       3fc0610 rows 183..190 == 0bb108d exam rows +3, texts and tracks unchanged: True
       3fc0610 rows 180..182: read-3a; 183, 184: exam-1; 185..190: exam-2
       a4951d0: rows 1..179 == main 6a68fdf rows 1..179: True (main changed row 158 only)
       a4951d0: rows 180..187 == ebac2bc rows 180..187: True

4. `pytest -q -p no:cacheprovider tests/unit/test_repeats.py` (09:24
   UTC): `54 passed in 3.85s`, the 28 functions with their parametrized
   cases, among them exam-1's two and main's tests of K17 to K27 (the
   reasons `unpriced` and `keys`, `no_record`, a mark cut short, the
   charges of a cap). Beside them (09:50 UTC): `pytest -q -p
   no:cacheprovider tests/unit/test_seen.py test_canary_lines.py
   test_gates.py test_exam_job.py test_exam_workflow.py
   test_provenance.py`: `191 passed in 20.07s`. A first run of that set
   with test_rounds.py and test_score_kit.py added was stopped by the
   reviewer at 09:49 UTC (its own process, checked by its command, parent
   and cwd; it held no lock): test_rounds.py's module fixture generates a
   kit, a heavy step outside this pass; 158 tests had passed and none had
   failed; its pytest folder was removed.

5. Probe of `no_record` and the seen count (a script in the scratch folder,
   on folders under /tmp; `runs.machine_for` replaced so no kit is built):

       collect: [('R-a', 'kit-0', 'no_gold', 'aaaa'), ('R-c', 'kit-1', 'no_gold', 'bbbb'),
                 ('R-y', 'None', 'no_record', '""'), ('R-z', 'None', 'no_record', '""')]
       no_record draws: seeds ['', ''] kits ['None', 'None'] own line: True
       summary per line: (runs, counted, set, seen) = [(2, 0, [], {}), (1, 0, [], {}), (1, 0, [], {})]
       four kits, two seen for adsl: set ['k0', 'k1', 'k2', 'k3'] seen {'adsl': {'seen': 2, 'of': 4}}
       no_record forced onto that line, seed "": set unchanged, kits ['None', 'k0', ...],
         seen {'adsl': {'seen': 2, 'of': 4}}, left_out {'no_record': 1}, same seen as without: True
       the same with the seed of a seen kit (as if the seed were set after main's line): same: True
       specfirst run repeats on the folder (exit 0): the line of the two runs and one line per
         marked folder, each "left out: no_record 1", "no kit has 3 fresh runs counted ...";
         no line says "seen"

6. Plants (rule R5): a pytest plugin, loaded with `-p`, rebuilds
   `repeats.collect` without one line, as a resolution that took one side
   of the conflict would; nothing on disk changes.

       seed-dropped       without `found[-1].seed = seeds.get(str(kit_id), "")` (main's side)
                          1 failed, 53 passed: test_run_repeats_reads_the_kit_seed_and_the_checkouts_seen_list
       no-record-dropped  without `found += [no_record(folder) ...]` (exam's side)
                          2 failed, 52 passed: test_a_folder_with_a_mark_and_no_record_is_listed_as_left_out,
                          test_a_mark_cut_short_is_still_listed_as_no_record

### Answers to the questions of the brief

1. **Both sides kept, nothing lost.** Run 2 holds for every file of src/
   and tests/ of both merges. In `collect`, the seed of a run's kit is set
   inside the loop over run records (`found[-1].seed`), before main's
   `found += [no_record(...)]`; a `no_record` draw is made after the loop
   and keeps the default seed "" and the kit "None" (the mark names no
   kit). It cannot add a kit to the seen count: `summary` maps only draws
   with a seed (`if item.seed`) and only kits of the set, and a draw with
   no counted run is never in the set (kit "None" is short under every
   condition); it stands on a line of its own (its line has no stage, core
   or machine), whose set is empty, so its line prints no seen count (run
   5). Even a seed set on it by mistake would change nothing (run 5, last
   case). Main's new code changes no line of `summary`, `lines`, `_seen` or
   the seed: its reasons `unpriced`, `keys` and `not_read_back` (record.py,
   runs.py) only decide which runs are counted, so a kit may leave the set,
   and "of n kits" is the set as before. In gate3a.py's `repeats_check`
   exam-1's seen list goes to the live round's summary; main's replay
   summary takes none and has an empty set (the merge message says so).
   command.py's `run repeats` is exam-1's, unchanged since pass 6. What
   the exam's job and its round records do is answered in pass 13 of
   exam-2 (no file of its path changed).
2. **The tests.** test_repeats.py at `3fc0610` is the union of its parents
   (run 2); exam-1's two tests of the seen count and main's tests of K17
   to K27 run and pass (run 4); each side of the conflict in `collect` is
   held by a test (run 6). No exam-1 test was lost in either auto-merge.
3. **The lessons.** 190 rows in order; main's rows unchanged; exam's
   eight are 183 to 190 with their texts (run 3). Citations in exam-1.md,
   each read against its row: 184 (line 215, the chain stopped: row 184),
   183 (lines 416 and 432, the pilot's bullets: row 183), "183 and 184
   (174 and 175 before ..., 180 and 181 before ...)" (lines 467 to 469),
   the renumbering sentences (lines 316 to 318, 325 to 327) and lesson 71
   (line 346, the titrated arm: row 71) point where they mean. Line 131
   does not (P7-F1); line 222 tells the merge of `6b83949` in the present
   tense (P7-N1). The citations of exam-2.md and docs/state/exam.md are
   checked in pass 13: all correct.

### Findings (must change)

- **P7-F1. exam-1.md line 131 cites "Lesson 124", which is ops-1's row.**
  The sentence after the unit test of the mechanical rule meant exam-1's
  lesson of the pilot's sixteen bullets: lesson 110 when written
  (`930c35c`), 124 after the merge of main `6b83949`, and 183 at
  `3fc0610`. No renumbering since `6b83949` changed it, and P4-F2's
  answer (lines 467 to 469) says the report cites 183 and 184 only. Row
  124 at `3fc0610` is "ops-1 amendment" (the heavy lock's sampler
  printing GB). Write "Lesson 183."

### Notes

- **P7-N1. exam-1.md line 222 says "are now 124 and 125".** It tells the
  merge of `6b83949`, when that was true; rows 124 and 125 are ops-1's
  now. "were then 124 and 125 (183 and 184 at `3fc0610`)" would keep the
  history and the pointer right.
- **P7-N2. The merge of `7d59929` is not in exam-1's report or the state
  file yet.** Its code conflict is exam-1's (`collect`); exam-1.md has a
  section for `a4951d0` and names `7d59929` only in the renumbering
  parentheses, and docs/state/exam.md's status still says "main merged up
  to c3ecbfc" and has no bullet for `3fc0610`. A sentence on how the
  conflict was resolved, with the author's `make test` and the clean-clone
  gates read-3a, exam-2 and exam-1 of `3fc0610` once they have run (R8),
  completes it.

### What the signature would cover

exam-1's share of the merges `a4951d0` and `3fc0610` (above), as code,
tests and text. Not the author's `make test` on `3fc0610`, its clean-clone
gates, or a later merge of main.

Verdict (pass 7): not signed

## Pass 8 (the answers to pass 7)

Reviewer: the reviewer of pass 7, at the base session's ask. Date:
2026-12-12. Commit reviewed on `track/exam`: `ee5b7da` ("exam-1, exam-2:
review passes 7 and 13 of the merges; P7-F1 fixed (docs only)"), parent
`3fc0610`. It changes docs/reports/exam-1.md, docs/reports/exam-2.md and
docs/state/exam.md, and commits passes 7 and 13 as written (0 lines of
the review files removed, 198 and 144 added). The worktree was clean at
`ee5b7da`. Nothing was written but this section; nothing committed; no
heavy job, no gate, no model, no spend.

### Files read, SHA-256 at ee5b7da

    a9cb95da8828ec8607e5c093e780a133d656c4119134a5ba2d3db87b3f35a443  docs/reports/exam-1.md
    74b5474d4f8f2daf1f8151122e77eabceed44d2c249a8d6bdb9729834f1dfe9f  docs/reports/exam-2.md
    e9fc0619e2c649c1bc5f3ded7fb819596ef6280f9924f0c0c324e65cc04daf2d  docs/state/exam.md
    db32d633581aab38cc8eefc2d5752c0b5d2e78e8d0a1221d474312a6829ffa12  docs/lessons.md
    e8e97ba4496a7b70ea280b267202a165c15e182375339ca1f00726299217a523  docs/reports/exam-1.review.md (before this section)

Also read: `git show ee5b7da` (message, `--stat`, the diff of the three
texts); `git show 930c35c:docs/lessons.md` (row 110 its last, exam-1's
lesson of the pilot's bullets).

### What was run (WSL, 09:54 to 09:56 UTC)

    $ python -m specfirst.lessons --against origin/main
    lessons: 190 rows, numbered 1 to 190, and none of the new ones is on origin/main
    $ python -m specfirst.release check
    release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
    $ python -m specfirst.asciicheck
    ASCII check: 1793 files checked, 0 with non-ASCII bytes
    $ pytest -q -p no:cacheprovider tests/unit/test_repeats.py tests/unit/test_gates.py
    83 passed in 6.96s        (the count the new section of the merge states)

and every "lesson N" of exam-1.md, exam-2.md and docs/state/exam.md
listed and read against its row.

### The findings and notes of pass 7, judged on ee5b7da

- **P7-F1 answered.** Line 131 says "Lesson 183.", exam-1's row of the
  pilot's sixteen bullets. The only "Lesson 124" left (line 325) quotes
  the old text in the account of pass 7. Every other citation of the
  three texts points where it means (exam-1.md 184, 183 three times, 71;
  exam-2.md 185 to 190 and its chains; the state file's 183 to 188, 189
  and 190), unchanged since pass 7 and pass 13.
- **P7-N1 answered.** Line 222 says the two lessons "became 124 and 125
  ... they are 183 and 184 from the merge of main `7d59929`": the two are
  110 (the pilot's bullets) and 111 (the chain stopped, added after
  `930c35c`), now rows 183 and 184.
- **P7-N2 (and P13-N1) answered.** exam-1.md and exam-2.md have a section
  "The merge of main `7d59929`": both conflicts and how each was kept,
  what git merged, the light checks before the commit with the count of
  test_repeats.py and test_gates.py (83, as run above), and the account
  of passes 7 and 13. Its sentence on a draw with no record ("no kit and
  no seed ... a line of its own, so it never enters a seen count") is
  what pass 7 found (run 5). docs/state/exam.md now says main is merged up
  to 7d59929 and has a bullet for `3fc0610`. P13-N2 (the `make test` and
  gates of `3fc0610`) stays open by its nature: "below, once run".

### Findings (must change)

None.

### Notes

- **P8-N1.** exam-1.md line 223 runs to about 130 characters, where the
  report wraps near 72; cosmetic.

### What the signature covers

exam-1's share of the merges `a4951d0` and `3fc0610` (pass 7) with the
texts of `ee5b7da`. Not the author's `make test` on `3fc0610`, its
clean-clone gates, or a later merge of main.

Verdict (pass 8): signed

## Pass 9 (on `355c8cf`): read-1e's P3-N2 and the docstring of `write_kits`, with the merge of main `b9ff762`

Reviewer: a fresh context (rule R7), asked by the base session; it wrote
none of the work and none of passes 1 to 8, and read the earlier passes
for their style only. Date: 2026-12-12. Commits reviewed on `track/exam`
(HEAD `355c8cf`) against main `b9ff762`: `b922978` (the docstring of
`job.write_kits`, review P12-N4 of exam-2); `6b027e5`, the merge of main
`b9ff762` (read-1e), parents `310393a` and `b9ff762`, one conflict
(docs/state/exam.md); and P3-N2 in three commits, `55b267c` (ADR-041's
amendment of 2026-12-12, its Status paragraph, the description of a
line's `seen` in standard/schemas/round.schema.json, CHANGELOG.md),
`71f6338` (the plant, tests/unit/test_rounds.py only) and `355c8cf`
(`roundcheck.seen_problems`, the docstrings of roundcheck and rounds;
src/ only). The worktree was clean at `355c8cf` (Windows git; every file
below hashes as its blob). Nothing was written into the worktree; the
scripts lay in a scratch folder of the session, outside every checkout.
Under WSL: PYTHONDONTWRITEBYTECODE=1, `pytest -p no:cacheprovider`, `ruff
--no-cache`. One test was run, the one the brief allows (it needs no
kit); no `make test`, no gate, no clean clone, no kit generated, no model,
no spend; nothing committed, pushed or posted.

### Files read, SHA-256 at 355c8cf

    aa85edaf495f660470b2449b30558387db325c978dc1e1bfd4456d84943d5622  src/specfirst/score/roundcheck.py
    a3b0780552cad03d66a8691e03915165c4bd6f742066d97488ea88062682f5b9  src/specfirst/score/rounds.py
    48947ca27fb14ab4fc333e9c2746155c2f3241adde81ac320c93a09709f308f3  src/specfirst/gen/splits.py
    c6a82091243f933c6cb9b69a19738047f89c0bc5b39d705faebad9311b0d5cb8  src/specfirst/exam/job.py
    25591c93bad7a42a72df67c68e9081f40102fa6cf7ba304ffd81f24be7426e5e  src/specfirst/exam/freeze.py
    3c686960bc906346cbadb0c9b785e8b9ab8f96ebaaa754ead8ea86c659b136b7  src/specfirst/harness/units.py
    6525923419e828f7bfe6598849470181ded76cfb5ebfcea1abce1eeabe2aadb0  standard/schemas/round.schema.json
    0163fe5b79f2a0ee81c379fac1fc7cea1c6bff35c7cc61d4944deebbe477eb52  standard/schemas/examples/round.examples.json
    ef99aa6d9f4f77aa90905bd784e9b7bcfe5fa2bd07732d1a9f4eb9f6149b9bcc  tests/unit/test_rounds.py
    1cfbd98f478e289e5d0a8fc2461779ac789706cd30cfcd29d7bc9780108c6420  tests/unit/test_schemas.py
    c667f73819a9c1ef3ce9cf64b048aeca1f76587456dc2f49766420d5949d8aa2  docs/decisions/ADR-041.md
    9859255badd1aef03db894716ef4ccd6e29098b97479415874a16ae73463f288  docs/state/exam.md
    b413f633749ad86adb4f5739ac46134ad89ee01c0ae6ff499726a061219d9902  docs/reports/read-1e.review.md
    b4fbb5dfd294bf869943637973159c120ab218a3bb2dec77c353b9b4f30712ac  CHANGELOG.md
    160788233fa2b447a769b736b7dcd2eeaf916e6e922097bb2510f2328c05e0b9  docs/reports/exam-1.review.md

splits.py hashes as in pass 7. Also read (Windows git): `git diff b9ff762
355c8cf` (in full for src/, standard/, tests/, CHANGELOG.md and ADR-041);
`git show --remerge-diff 6b027e5`; the messages of `6b027e5`, `55b267c`,
`71f6338` and `355c8cf`; `git
show 71f6338:src/specfirst/score/roundcheck.py`; `git log -S` of
`found["seen"]` and `seen_count` in rounds.py; the catalog.yaml of
catalog@1 to @4 for `units.<unit>.code`; read-1e.review.md lines 790 to
830 (P3-N2); docs/state/exam.md lines 60 to 170 (the approved text).

### What was run

1. The test of the plant and ruff (WSL, in the worktree, ended 17:38
   UTC; Python 3.12.3):

       $ python -m pytest -q -p no:cacheprovider "tests/unit/test_rounds.py::test_a_lines_seen_counts_no_more_kits_than_it_counted"
       .                                                                        [100%]
       1 passed in 298.43s (0:04:58)
       $ python -m ruff check --no-cache src/specfirst/score/roundcheck.py tests/unit/test_rounds.py
       All checks passed!

   `git status --short --untracked-files=all` before and after: empty.

2. The schema, `b9ff762` against `355c8cf` (Windows Python 3.13, `-I
   -B`, both blobs by `git show`):

       shape equal without descriptions: True
       $defs/line/properties/seen equals approved: True
       differing leaves: ['$defs/line/properties/seen/description']

3. A probe of `seen_problems` (Windows Python, `-I -B`): the function's
   source read by `ast` from `git show HEAD:src/specfirst/score/
   roundcheck.py` and run alone (it imports nothing), on the dev example
   `valid[0]` of round.examples.json as the test plants it. The test's
   assertions, replayed on the function's own lines (the only lines that
   start with `lines/1/seen: ` in those records), and on mutants:

       real function: pass
       dev line 1: runs 5 kits 5 spread.kits 5
       mutant 'no seen>of check': test replay -> above_of
       mutant 'no of>kits check': test replay -> above_kits
       mutant 'seen>=of': test replay -> valid case refused: {'seen': 0, 'of': 0}
       mutant 'of>=kits': test replay -> valid case refused: {'seen': 0, 'of': 5}
       mutant 'seen>of+1': test replay -> above_of
       mutant 'of>kits+1': test replay -> above_kits
       mutant 'kits read from runs': test replay -> pass
       mutant 'isinstance not type': test replay -> other type
       mutant "of==kits (read-1e's words)": test replay -> valid case refused: {'seen': 0, 'of': 0}

   Values of other types and odd shapes, on the real function:

       seen null: []            seen 0 of 0: []          bool seen: []
       bool of: []              float: []                string: []
       list: []                 missing of: []
       negative: ['lines/1/seen: -1 seen of -5: `seen` is at most `of` (ADR-041, ...)']
       of above kits: ["lines/1/seen: of 6, above the line's 5 kits: `of` is at most `kits` (...)"]
       lines not list (str): []   lines with non-dicts: []   line kits bool: []   no lines: []
       lines an int: TypeError (the caller, roundcheck.problems, catches TypeError)
       huge int: ValueError (caught by the caller's except): Exceeds the limit (4300 digits) ...
       json.loads of a 5000-digit int: ValueError: Exceeds the limit (4300 digits) ...
       valid[0]: []   valid[1]: []   valid[2]: []   (valid[2], train: 0 seen of 1 on 1 kit)

   (A negative is refused by the schema too, `count` is `minimum: 0`;
   the line prints integers only.)

4. The merge (Windows git): `git show --remerge-diff 6b027e5` (one hunk,
   docs/state/exam.md); for job.py, docs/reports/exam-2.md and
   exam-2.review.md the changed lines of `git diff -U0 17bc6c3 310393a`
   (exam's side) equal those of `git diff -U0 b9ff762 6b027e5`: "same
   changed lines" for all three; `git diff 17bc6c3 b9ff762 --
   src/specfirst/exam/` is read-1e's `kit_sets="seeds"` alone.

5. ASCII: every changed file at `355c8cf` (CHANGELOG.md, ADR-041,
   job.py, roundcheck.py, rounds.py, round.schema.json, test_rounds.py,
   exam.md, exam-2.md, exam-2.review.md): 0 lines with a byte outside
   printable ASCII and tab.

### Answers to the questions of the brief

1. **What `seen_problems` refuses, on both paths.** It refuses a line
   whose `seen` is an object with integer `seen` above integer `of`, and
   one with integer `of` above the line's integer `kits` (roundcheck.py,
   `seen_problems`; `type(x) is int`, so a boolean is no integer), and
   nothing else (run 3: every valid example, and the five values within
   the bound, give no line of it). It is called last in
   `_place_problems`, which `roundcheck.problems` calls for both kinds of
   record: `strict=False` for a committed record (`rounds.content_problems`,
   which the exam job also runs after `write`; `round show` and
   `committed_problems` call `problems(..., strict=False)` themselves),
   and `strict=True` in `rounds.write` (`roundcheck.problems(root,
   record, secrets)`, before the file is opened). The test plants
   each refusal on both paths (`for strict in (False, True)`).
   `rounds.make` cannot write a line it refuses: `_line` writes `kits =
   len(kits_of)` and `seen = seen_of(seen_rows, unit, [kit_seeds[ident]
   for ident in per_kit.get(key, {})])` over the same dict, one
   `seed_sha256` per kit ID (`kit_seeds` is keyed by kit ID);
   `splits.seen_count` gives `of = len(set(kit_sha256s))`, at most that
   list's length, and `seen` counts members of that set, at most `of`. A
   line with failed runs only has no entry in `per_kit`: 0 seen of 0, 0
   kits. **"At most" is right, and "is the line's `kits`" would not be:**
   `of` counts distinct `seed_sha256` strings, not kit IDs; two kit IDs
   with one string (a kit with no `seed_sha256` gives `str(None)`, as the
   real kits of kits/ would) give `of` below `kits`. For generated kits
   the two agree in practice (the ID comes from the design the seed
   draws), but nothing in `make` guarantees it, and the content check
   holds what `make` guarantees. The test pins "at most" against
   equality: it accepts 0 of 0 on a line of 5 kits (run 3, mutant `of !=
   kits` fails it). The price is that a record that understates `of` (0
   of 0 on 5 kits) passes; a committed record is checked with no kit, so
   no check could know its true seen count anyway.
2. **No problem repeats what it refuses; other types raise nothing.** The
   two messages interpolate only the line's index and the integers
   `seen`, `of` and `kits`, each only once `type(...) is int` holds; no
   string of the record enters them. A string, float, boolean, list or
   missing field is skipped (run 3) and left to the schema and the string
   walker (the test checks `schema: lines/1/seen` for `"3"`). A line that
   is no object, or `lines` that is no list, never reaches the function
   without the earlier loop of `_place_problems` raising first, and
   `problems` catches AttributeError, KeyError, TypeError and ValueError
   into one plain line. Even an integer of more than 4300 digits (its
   f-string raises ValueError) is caught there, and `json.loads` refuses
   one before (run 3).
3. **The plant came first and is a real plant of the bound.** `71f6338`
   changes only tests/unit/test_rounds.py, and `355c8cf` changes no test
   (the file hashes alike at both, `ef99aa6d...`). At `71f6338`
   roundcheck.py holds no `seen` at all, and nothing else can give a line
   that starts with `lines/1/seen: ` for the planted integers (schema
   lines start with `schema: `, the string walker reports no integer,
   and its line for a string value is `lines/1/seen/seen (value): ...`).
   So every value within the bound gives `[]`, and the first assertion
   that fails is the one of 3 seen of 2: `assert [] == [above_of]`, the
   failure the author reports. The narrowing of the filter to
   `lines/1/seen: ` does not weaken the plant: it keeps exactly the
   function's lines and drops the walker's line for `"3"`, which the
   wider filter caught. Run 3 replays the test's assertions on mutants of
   the function: dropping either refusal, `>=` for `>`, `of + 1` and
   `kits + 1`, `isinstance` for `type(...) is int`, and equality for "at
   most" each fail it. One mutant passes: reading the line's `runs` for
   its `kits` (P9-N1). The three commits carry one author and committer
   second (12:26:26 -0500), so git does not show when each test run was
   made; the trees show that the committed test fails on its parent's
   code, which is what R5 asks of it.
4. **The schema changes only text; no hash reads it or score/.** The JSON
   of round.schema.json at `b9ff762` and `355c8cf`, without its
   descriptions, is equal, and the one leaf that differs is
   `$defs/line/properties/seen/description`, which equals the approved
   text byte for byte (run 2). units.py hashes a unit's entries, notes,
   phrasings, compile templates, probes, house defaults and templates,
   `skills/<unit>/` and the paths of `units.<unit>.code`, which no
   catalog.yaml of catalog@1 to @4 names; `SHARED` is `core`
   (skills/core-reader) and `machine` (src/specfirst/compile,
   src/specfirst/machine). Neither standard/schemas/ nor
   src/specfirst/score/ is among them, and nothing in skills/ or those
   two folders names the round schema or the old text. A task folder
   copies only the decision-record schemas (harness/task.py,
   `RECORD_SCHEMAS`). So no unit, core or machine hash, no kit's
   `registry_sha256`, `GENERATOR` or the kept dry run's binding moves. A
   freeze of a sealed exam holds src/ and standard/ (exam/freeze.py,
   `NAMED`), as it holds every code change; no freeze tag exists (`git
   tag`: catalog and house labels only).
5. **The ADR text, the merge, the docstring.** The amendment's title,
   point 1 (the description quoted whole, "The shape does not change")
   and its Consequences match the approved text of docs/state/exam.md,
   with the base session's two edits (the gates read-1d, read-1e and
   exam-2 "on a clean clone of the commit"; the sentence on round@0,
   quoted). Point 2 says more than the approved text, not otherwise: the
   writer's check beside `rounds.content_problems`, the function's name,
   the reason, "planted first (R5)". The claims of the Consequences hold:
   CHANGELOG's only section is `[Unreleased]` ("No version has been
   released yet"), and docs/rounds/ holds README.md only. In `6b027e5`
   the conflict keeps read-1e's account of the kit_sets follow-up (main's
   wording, the more exact one) and exam's approved text of P3-N2, and
   drops main's older P3-N2 bullet ("the proposed text goes to the base
   session first"), which the approval supersedes (remerge-diff). For
   job.py, docs/reports/exam-2.md and exam-2.review.md, the lines exam's
   side changed over the merge base `17bc6c3` equal what the merge changed
   over main (run 4), so each is main's file plus exam's change: job.py
   holds read-1e's `kit_sets="seeds"` (line 503) and `b922978`'s
   docstring. That docstring is right in the merged code: `repo` goes
   only to `freezes.kits_problems(root, root if repo is None else repo,
   freeze)`, which finds the tag's commit in it (`commit_of(repo, tag)`)
   and hashes the tree there (`hashes_of(repo, tag, ...)`); its default
   is `root`, the checkout. The rest of the docstring (`state`, `mask`)
   is unchanged by `b922978` and by the merge.
6. **What of P3-N2 is left.** Its check and its schema text are done.
   Its third clause rests on a premise that does not hold:
   round.examples.json has held a `seen` that is not null since read-1d
   (`123d7de`), the train example `valid[2]` with 0 seen of 1, at
   read-1e's `9fc57fd` as now, and it passes the new check (run 3). What
   it lacks is a `seen` above 0, and an
   invalid example of the bound cannot be written there:
   test_schemas.py's `test_planted_defect_is_rejected` asks the schema to
   refuse every invalid example, and the schema cannot compare two
   fields. The plants of the bound are in test_rounds.py instead. Leaving
   the examples file unchanged is right, and it is the approved text's
   scope: standard/schemas/ changes only through the ADR (P9-N2).

### Findings (must change)

None.

### Notes

- **P9-N1. The plant does not tell the line's `kits` from its `runs`.**
  In the dev example's line 1, `runs`, `kits` and `spread.kits` are all
  5, so a `seen_problems` that read `line.get("runs")` passes the test
  (run 3; the code reads `kits`, as the amendment says). Setting the
  planted line's `runs` to another number (say `kits + 3`) in `found`
  would bind the field. The values within the bound are asserted on the
  function's lines only; that the whole record passes is shown by the
  existing test of the valid examples (`content_problems` of each is
  `[]`), not by this one.
- **P9-N2. read-1e's third clause is half true.** The account of P3-N2 in
  the report could say that `valid[2]` already holds 0 seen of 1, that
  no example holds a `seen` above 0, and that an invalid example of the
  bound cannot exist in round.examples.json (the schema accepts it),
  rather than only "the approved text does not cover it".
- **P9-N3. Two phrases of the approved text are loose; no change asked.**
  "`rounds.make` writes it on every line from exam-1 on" (now in the
  schema and the ADR): the code that writes it is exam-2's `433fb1d`
  (read-1d's `make` wrote null); exam-1 and exam-2 reached main together
  in `b3e7a87`, so it holds of main. "One sentence of a schema's
  description" and "in place of 'Null until that is on main'": the whole
  description was replaced, its first sentence too ("(ADR-041)",
  "(kits/seen.yaml)", ", by seed_sha256"), as point 1 quotes it whole.
  The committed text matches what the base session approved, which is
  what the brief asks; a later amendment may tighten them.
- **P9-N4. ADR-041's Status paragraph still says "`standard/schemas/`
  ... are not changed"** (exam-1's sentence), three sentences before the
  new one that says the amendment of 2026-12-12 changes
  standard/schemas/round.schema.json. Read in order it is history, but a
  reader who stops early is told the wrong thing; "were not changed by
  decisions 1 to 16" would end the tension.
- **P9-N5. The account of `55b267c` to `355c8cf` is not written yet.**
  docs/state/exam.md still gives the amendment as "Next", and no report
  shows the run of the plant on `71f6338`'s code (R8), `make test` of
  `355c8cf`, or the clean-clone gates read-1d, read-1e and exam-2 the
  amendment's Consequences name. Expected at this point; they come before
  "ready".

### What the signature covers

`b922978`'s docstring of `write_kits` in the merged code; exam's share of
the merge `6b027e5` (its conflict in docs/state/exam.md and job.py, which
holds both changes); P3-N2 as code, tests and text: `seen_problems` and
its call, the plant of `71f6338` and its order, the description of `seen`
(text only, the approved words), ADR-041's amendment and Status paragraph
against the approved text, CHANGELOG.md, and the docstrings of roundcheck
and rounds. Not the author's `make test` on `355c8cf`, the clean-clone
gates read-1d, read-1e and exam-2, the rest of test_rounds.py (not run:
its module fixtures generate a kit), the report's account of this work,
or a later merge of main.

Verdict (pass 9): signed

### Addendum (on `8696f1a`): P9-N1

`8696f1a` (parent `355c8cf`) changes tests/unit/test_rounds.py only, by
two lines inside `found()`: a comment, and `planted["lines"][1]["runs"] =
kits + 7` before `seen` is planted (`git show 8696f1a`; `git diff --stat
355c8cf 8696f1a`: 1 file, 2 insertions). Every plant of the bound goes
through `found()` and so carries `runs` 12 against `kits` 5. The last
plant (the schema's refusal of `"3"`) builds its own record and does not
need it. 12 is a valid `count`, and no place check reads `runs`, so
nothing else in the planted record changes; the filter is unchanged.
roundcheck.py is the same at `355c8cf`, at `8696f1a` and in the worktree
(`aa85edaf...` all three), so the author's restored copy is the
committed one. The worktree was clean (`git status`, no lines). The new
line is 89 characters (line-length 100) and ASCII. No test was run here
(the author's `make test` holds the worktree). Instead, the probe of run 3
was replayed with the commit's `found()` on `seen_problems` of
`8696f1a`:

    test sets runs = kits + 7: True
    real function: pass
    mutant 'kits read from runs': test replay -> above_kits
    mutant 'kits read from spread.kits': test replay -> pass
    (the other eight mutants of run 3 fail it as before)

`above_kits` is the assertion the author's failing run names (`assert []
== ["lines/1/see...ine's 5 kits"]`). P9-N1 is answered. One mutant still
passes, reading `spread.kits`. `_line` writes `spread.kits` as
`len(kits_of)`, the same number as `kits`, or a null `spread`, so that
mutant could only miss a line whose `spread` is null. No note follows from it.

Verdict (pass 9, with 8696f1a): signed
