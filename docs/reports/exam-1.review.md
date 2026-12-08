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
