# gen-2c Every M1 table family in a generated kit: report

Draft, written as the work goes; the verdict, the gates and the review come
at the end. Branch: `track/gen`. Choices: docs/decisions/ADR-048.md and its
amendment of 2026-12-10 (P3 on the layers of SME-85).

## The slice kits keep their bytes

ADR-048 says a kit of the slice keeps its data (decision 8), and its
amendment says slice kits are not checked by P3 and their bytes do not
change. Base asked that this be shown by a compare of whole kits before the
gates, and that the work stop if a slice kit changed (a change of a kit's
files is a remake of read-2a's kept dry run).

The compare writes the kits 1 to 10 of the seed gen-2a, each by a process of
its own (`kits.generate_apart`, as the gate gen-2a writes them), once with
the code of main and once with the code of the branch, each from a tree of
`git archive`, and compares every file of the two folders by SHA-256. It ran
under `python -m specfirst.resources hold` (slot 3). The scripts are
scratch files of the session: `slicecmp.py` writes the ten kits of one tree,
`slicecmp_diff.py` compares two folders.

### First compare: main 40d4b1d against track/gen a4e8a09 (2026-12-11)

```
$ python slicecmp_diff.py /root/gen-rest/cmp/kits-main /root/gen-rest/cmp/kits-branch
files: 1326 and 1326; only in one: 0; differ: 34
```

The 34 files: kit.yaml, study.json and gold/probes.jsonl of every kit, and
gold/identifiability.json of kits 4, 6, 7 and 9. The other 1292 files were
equal, every SDTM, ADaM, results, grid and document among them. All 34
differences were text, from the checkpoint `f6dc328` of gen-1b:

1. `scope: ae-summary-first` in the manifest of a slice kit (kit.yaml) and
   of its study (study.json); kit.yaml names the hashes of study.json and
   of the log of probes, so it changed with them.
2. The note of the row of `pop.safety.rule` in `probes.REACHES` named the
   efficacy-evaluable set beside the safety set: the field `reaches` of
   the lines of `randomized_never_dosed` and `dosed_but_not_randomized` in
   gold/probes.jsonl.
3. `verify.NO_PROBE` added "and keep the premise its row names": the
   reasons of gold/identifiability.json.

The GENERATOR of the slice stayed `read-2b.1`: files that change under an
unchanged GENERATOR are a defect. The work stopped and base was told.

### The fix (base's choice A, 2026-12-11)

Base chose to put the slice bytes back rather than keep the texts, bump the
GENERATOR of the slice and make read-2a's dry run again. In `1bc14a5`:

- the manifest of a slice kit and of its study names no scope (every reader
  takes a missing scope for the slice: `design.scope`, `kits.check`,
  `gate2`, `gen.version`); a study of m1 names `scope: m1`;
- the slice keeps the texts of gen-2a: `verify.NO_PROBE` and the note of
  `pop.safety.rule` in `probes.REACHES`;
- m1 has its own: `verify.NO_PROBE_M1`, and in `reaches.REACHES_M1` a row
  of `pop.safety.rule` with the condition of the slice and the note that
  names the efficacy-evaluable set;
- a unit test pins the slice texts word for word and the SHA-256 of
  study.json and gold/probes.jsonl of the study of kit 4 of gen-2a as main
  wrote them (tests/unit/test_gen_scopes.py), so an edit of the m1 texts
  cannot reach a slice kit. The earlier pin of that study left study.json
  and the log of probes out, which is how the three changes got through.

### Second compare: main 40d4b1d against track/gen 1bc14a5 (2026-12-11)

The kits of main are those of the first compare; the branch's were written
again from a tree of `1bc14a5` (slot 1).

```
$ python slicecmp_diff.py /root/gen-rest/cmp/kits-main /root/gen-rest/cmp/kits-branch2
files: 1326 and 1326; only in one: 0; differ: 0
```

Every file of the ten slice kits is the same bytes as main's.

### Third compare: after gen-3b is on main

gen-3b lands first, changes the documents of every kit and bumps the
GENERATOR to `gen-1b.1`. Once it is on main and merged here, the compare
runs again against that main; the slice kits of the branch must equal
main's byte for byte, and then no second remake of read-2a's dry run is
needed for gen-1b. (to come)
