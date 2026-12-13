# gen-3b Documents of every M1 family, phrasing families: report

Branch: `track/gen3`. Part gen-3b of PLAN.md section 13.5 (gen-3 for every
M1 family). Choices: docs/decisions/ADR-049.md (accepted by the base
session for the owner, 2026-12-10). Review: docs/reports/gen-3b.review.md.
`main` was `a257938` when the part began. It was merged in six times:
`8ee14f0` (commit `223bc61`), `14c3a6d` (`1b98893`), `40d4b1d` (`bb67d83`),
`c3ecbfc` (`e79aa35`), after review pass 3 `7d59929` (`722f484`), and for
its slot in the merge queue `e28212b` (`b4c0576`).

## Verdict

PASS. The gate `gen-3b` passes on a clean clone of `3cf7a5e`, 20 checks of
20. Its four points are four of its checks:

- the parser recovers every decision of every standard-form document
  ("parser");
- every natural document passes the slot check ("slots") and the read-back
  ("read-back");
- a planted bad rewrite, a number changed, is rejected ("bad rewrite");
- each kit records which of its probes are visible ("visible probes").

`GENERATOR` changed (`gen-1b.1`), so the gates of the parts that write or
read kits ran again: gen-3a, gen-2a and gen-2b before the second merge of
main, then read-2a, read-1a, read-2b and read-2c on it, and `make test` on
each merge (the base session's plan, approved for the owner). read-2b
failed on `e79aa35` in one check; its fix in read's file, `d2c2b15`, and
the reruns on it are in "The merges of main, the remake, and a change in
read's gate". The gate of gen-3b ran on a clean clone. The other gates ran
in the checkout, each on a clean tree, as their headers say. After review
pass 3, `main` `7d59929` was merged in (`722f484`); `make test` and read-2a
and read-2b on clean clones passed on the merge ("The merge of main after
review pass 3"). For its slot in the merge queue, `main` `e28212b` was
merged in (`b4c0576`); gen-3b, read-1a, read-2a, read-2b and read-2c
passed again on clean clones of it ("The merge of main for gen-3b's slot
in the queue").

```
bash scripts/clean_clone_gate.sh gen-3b
specfirst gate gen-3a
specfirst gate gen-2a
specfirst gate gen-2b
specfirst gate read-2a
specfirst gate read-1a
specfirst gate read-2b
specfirst gate read-2c
python -m specfirst.resources hold gen3b-make-test -- make test          # bb67d83
python -m specfirst.resources hold gen3b-make-test-merge -- make test    # e79aa35
python -m specfirst.resources hold gen3b-make-test-fix -- make test      # d2c2b15
bash scripts/clean_clone_gate.sh read-2a "" 722f4845c4d0589b49d0c62f0023b09c4496acb0
bash scripts/clean_clone_gate.sh read-2b "" 722f4845c4d0589b49d0c62f0023b09c4496acb0
python -m specfirst.resources hold gen3b-make-test-722f484 -- make test  # 722f484
bash scripts/clean_clone_gate.sh gen-3b "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-1a "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-2a "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-2b "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-2c "" b4c0576409164e762865d26f85bfc90c09711989
```

| Gate | Commit | Ended (UTC) | Time of the checks | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gen-3b (clean clone) | `3cf7a5e` | 12-11 06:41 | 1488 s | 20 | 2456 passed, 96 deselected | GATE gen-3b: PASS | docs/reports/gen-3b.gate.log |
| gen-3a | `bb67d83` | 12-11 10:37 | 6013 s | 15 | 2463 passed, 96 deselected | GATE gen-3a: PASS | docs/reports/gen-3b.gen-3a.gate.log |
| gen-2a | `a65aa76` | 12-11 12:41 | 7281 s | 13 | 2463 passed, 96 deselected | GATE gen-2a: PASS | docs/reports/gen-3b.gen-2a.gate.log |
| gen-2b | `a65aa76` | 12-11 15:56 | 7139 s | 13 | 2463 passed, 96 deselected | GATE gen-2b: PASS | docs/reports/gen-3b.gen-2b.gate.log |
| read-2a | `e79aa35` | 12-11 19:34 | 7035 s | 19 | 2768 passed, 96 deselected | GATE read-2a: PASS (the kept dry run `R-task-6cf99148646a`: provenance `replayed`) | docs/reports/gen-3b.read-2a.gate.log |
| read-1a | `e79aa35` | 12-11 23:45 | 10609 s | 14 | 2768 passed, 96 deselected | GATE read-1a: PASS | docs/reports/gen-3b.read-1a.gate.log |
| read-2b | `e79aa35` | 12-12 02:00 | 7329 s | 15 | 2768 passed, 96 deselected | GATE read-2b: FAIL (person inputs; the other 14 pass) | docs/reports/gen-3b.read-2b.e79aa35.gate.log |
| read-2b | `d2c2b15` | 12-12 10:29 | 5942 s | 15 | 2771 passed, 96 deselected | GATE read-2b: PASS (kit 4, generator `gen-1b.1`: person inputs in place, 8 of 8 plants found; the kept dry run `R-task-6cf99148646a`: units and core current, machine `not current (older code)`, reported and not failed, ADR-031) | docs/reports/gen-3b.read-2b.gate.log |
| read-2c | `d2c2b15` | 12-12 11:43 | 6187 s | 18 | 2771 passed, 96 deselected | GATE read-2c: PASS | docs/reports/gen-3b.read-2c.gate.log |
| read-2a (clean clone) | `722f484` | 12-12 14:09 | 2240 s | 19 | 2819 passed, 96 deselected | GATE read-2a: PASS (the kept dry run: provenance `replayed`) | docs/reports/gen-3b.read-2a.722f484.gate.log |
| read-2b (clean clone) | `722f484` | 12-12 16:52 | 2803 s | 15 | 2819 passed, 96 deselected | GATE read-2b: PASS (as on `d2c2b15`) | docs/reports/gen-3b.read-2b.722f484.gate.log |
| gen-3b (clean clone) | `b4c0576` | 12-13 02:35 | 2187 s | 20 | 3307 passed, 106 deselected | GATE gen-3b: PASS | docs/reports/gen-3b.b4c0576.gate.log |
| read-1a (clean clone) | `b4c0576` | 12-13 03:36 | 3283 s | 14 | 3307 passed, 106 deselected | GATE read-1a: PASS | docs/reports/gen-3b.read-1a.b4c0576.gate.log |
| read-2a (clean clone) | `b4c0576` | 12-13 02:19 | 2436 s | 19 | 3307 passed, 106 deselected | GATE read-2a: PASS (the kept dry run: provenance `replayed`) | docs/reports/gen-3b.read-2a.b4c0576.gate.log |
| read-2b (clean clone) | `b4c0576` | 12-13 02:59 | 2127 s | 15 | 3307 passed, 106 deselected | GATE read-2b: PASS (as on `722f484`) | docs/reports/gen-3b.read-2b.b4c0576.gate.log |
| read-2c (clean clone) | `b4c0576` | 12-13 03:40 | 2145 s | 18 | 3307 passed, 106 deselected | GATE read-2c: PASS | docs/reports/gen-3b.read-2c.b4c0576.gate.log |

`make test`, the unit suite alone, on each merge and on the fix:

| Commit | Ended (UTC) | Result |
| --- | --- | --- |
| `bb67d83` | 12-11 08:17 | 2463 passed, 96 deselected in 1:36:38 |
| `e79aa35` | 12-11 20:37 | 2768 passed, 96 deselected in 1:50:12 |
| `d2c2b15` | 12-12 08:29 | 2771 passed, 96 deselected in 1:36:58 |
| `722f484` | 12-12 16:02 | 2819 passed, 96 deselected in 2:09:05 |
| `b4c0576` | 12-13 02:35 | 3307 passed, 106 deselected in 0:33:53: the check "unit tests" of gen-3b's clean clone stands for it (no separate run; see "The merge of main for gen-3b's slot in the queue") |

read-2c's first try, on `e79aa35`, found no free slot of the heavy lock in
its 360 minutes and refused to start (exit 75, no check run). It ran on
`d2c2b15`, with `SPECFIRST_HEAVY_WAIT=86400`.

## What was built

The natural form of the documents of every M1 unit of catalog@3, written
from a store of rewrites of the catalog's statement templates rather than
of the statements of each kit (ADR-049 decision 1), in two open phrasing
families and a test-only stand-in of the held-out one.

| Module | What it does |
| --- | --- |
| `specfirst.gen.natural_families` | the 105 templates of catalog@3 (one per entry and alternative, `{slot}` and `{output}` kept); the families `m1`, `m2` (open) and `h0-test` (the stand-in, test-only); the requests of the writer and of the verifier; the two renderings of a template, probe and edge; read-backs bound to the SHA-256 of the text read; the planted items of every read-back request; the sameness check; the fallback; the stand-in's texts; `readback_problems`, held again by every check; calls that count for nothing, of a writer or a verifier (`void_call`, `voided_problems`); the kept files of every call held to their hashes (`call_file_problems`) |
| `specfirst.gen.documents` | a home for every M1 decision (`home_of`): the SAP section "Analysis visits and baseline values" and a subsection of "Planned outputs" per table family; a kit's paragraphs drawn from the families by its split and seed; `test_only` in the manifest of a kit written in the stand-in, and `documents.problems` holds the mark |
| `specfirst.gen.decisions`, `.kits` | `HELD_OUT["phrasing"]`; the kit's split passed to the documents; `kits.check` fails a sealed kit with an open family or none of the held-out one, and any other kit with a paragraph of it (three lines agreed with gen-rest) |
| `specfirst.gen.gate3b` | the checks of the gate `gen-3b`, each with its planted defects (the coverage of the sets, the test-only mark and the files of the calls planted after review pass 1) |
| `specfirst.gen.gate3`, `.natural` | the checks of gen-3a on kits whose paragraphs come from the families; the store's records of a family end with their key (lesson 202) |
| `specfirst.harness.knowledge`, `.runs` | the leak check of the skills reads the families (the literal runs of each template, six words), compared as words; the catalog's statements and meanings and the 16 runs `CATALOG_RUNS` names for catalog@3 are its own words (lesson 203, ADR-049 decision 10 as amended); the open families' texts are prose a reader may write, the held-out family's are not |
| `specfirst gen natural` | the steps `requests`, `propose`, `stand-in`, `readback-requests`, `readback`, `void` (a writer's call with `--family`), `status`, now on templates, by family and by part; a used call ID is refused before any file is written |

`GENERATOR` is `gen-1b.1`, the one bump shared with gen-1b (ADR-048
decision 8, agreed with gen-rest): every kit's documents change, the slice
kits' too. read-2a's kept dry run of arm R was therefore made again on
`bb67d83` (the base session's approval for the owner, cap USD 5 set in the
run by `--keep`; remake 1 of the 2 agreed for the wave):
`R-task-6cf99148646a` in place of `R-task-65d0aae26078`, kit 4 of the gate
seed from generator `gen-1b.1`; 22 turns, 78.1 s, USD 0.7380; 22 of 23
values, 21 of 21 cells on the visible data and on the twin; `specfirst run
check` passes and, on `bb67d83`, every unit hash is current. From the merge
`e79aa35` on, the machine's hash is `not current (older code)`
(catalog-4a changed the machine), which is reported, not failed (ADR-031;
the Verdict's row of read-2b on `d2c2b15`). This is finding G14 of review
pass 3.

## How the model was reached, and what it cost

As in gen-3a (ADR-009 decision 1, approved for every M1 family in ADR-049
decision 6): subagents of this Claude Code session on Sonnet 5.5, each in a
fresh context that read one request file and wrote one answer file, with
the rules of the project in its brief. No API key and no money were used.
Every request, answer and final message of a recorded call is in
`src/specfirst/gen/rewrites/calls/`, named by its SHA-256 in `calls.jsonl`.
The token counts are what the Agent tool reported for each subagent.

| Calls | Role | Items | Tokens | Result |
| --- | --- | --- | --- | --- |
| g3b-pilot-w-m1-0, -r-0, -r-1 | pilot: writer m1, verifier twice | 13 templates; 13 and 39 items | 183,799 | voided by `07c16f7`: a pilot in a scratch store, on the requests of `2cccbdf` (the writer, r-0) and `2c4be7c` (r-1, with planted items); nothing of it reached the store |
| g3b-w-m1-0 to -3 | writer, m1 | 105 templates | 230,807 | 105 of 105 pass the slot check |
| g3b-w-m2-0 to -3 | writer, m2 | 105 templates | 234,441 | 100 pass; 5 refused, the m1 text word for word |
| g3b-w2-m2-0 | writer, m2 again | 5 templates | 53,382 | 5 of 5 pass |
| g3b-r-0 to -11 | verifier, faulty request | 1,030 items, 11 filler | 1,113,577 | voided by `fa0a047` (the defect below): kept, no read-back, no verdict on any rewrite |
| g3b-s-0 to -11 | verifier | 1,047 items, 10 filler | 1,124,167 | 315 of 315 rewrites agree on every rendering; 622 of 622 planted items caught; the filler states nothing |
| in all | | | 2,940,173 | 36 calls, 15 of them voided |

Per verifier call (tokens, tool uses, seconds; planted items): s-0
92,549, 6, 52 (48, and the filler read again with a planted paragraph);
s-1 84,990, 3, 26 (40); s-2 108,420, 3, 49 (70); s-3 93,693, 3, 38 (55);
s-4 88,918, 3, 33 (44); s-5 81,546, 2, 26 (37); s-6 95,723, 3, 39 (51);
s-7 102,707, 3, 49 (60); s-8 101,227, 3, 42 (63); s-9 99,525, 3, 43 (56);
s-10 92,089, 3, 34 (52); s-11 82,780, 2, 22 (46).

These 36 are every subagent this session started for the loop: 3 for the
pilot, 8 writers, 1 second pass of m2, 12 verifiers of the faulty pass,
and 12 verifiers. The session's transcript lists 37 Agent calls; the 37th
is the reviewer of pass 1, which is not a call of the loop. The pilot
(review pass 1, G1) was recorded after the review, from its files in the
scratch folder, which hash as the scratch store recorded them:

```text
$ specfirst gen natural void w-m1-0.answer.json --family m1 --call g3b-pilot-w-m1-0 --request w-m1-0.request.json --message w-m1-0.message.txt --tokens 55478 --tool-uses 2 --seconds 13 --voided-by 07c16f7 --reason "a pilot of the loop in a scratch store, on the requests of 2cccbdf, before the owner's answers Q2 to Q4 (one rendering of a template, read-backs not bound to the hash of the text read); nothing of it reached the store"
call g3b-pilot-w-m1-0: recorded, voided by 07c16f7: a pilot of the loop ...
(the same for g3b-pilot-r-0, 58,349 tokens, and g3b-pilot-r-1, 69,972 tokens)
store .../src/specfirst/gen/rewrites: 105 templates of catalog@3; 10 of 10 filler paragraphs accepted; 49 calls (15 voided), 3670079 tokens
```

The pilot's second read-back had 26 planted items and missed none; its
writer's 13 texts all passed the slot check (ADR-049 decision 2 cites it).

The store held 13 calls of earlier parts (729,906 tokens) before this one;
`specfirst gen natural status` now counts 49 calls (15 voided) and
3,670,079 tokens. The executor's own session and the reviewer are not
counted here.

## The loop on the repository's store

```text
$ specfirst gen natural stand-in --templates
f7e6bdb2b827166c tfl.population/randomized h0-test: the phrasing 'brief' is attempt 1
... (105 lines)
$ specfirst gen natural requests --family m1 --part 0/4 --out .../w-m1-0.request.json
.../w-m1-0.request.json: 24 items
... (parts 1 to 3: 31, 26, 24 items; the same for m2)
$ specfirst gen natural propose w-m1-0.answer.json --family m1 --call g3b-w-m1-0 --request w-m1-0.request.json --message w-m1-0.message.txt --tokens 57941 --tool-uses 2 --seconds 18
... (24 lines "slots ok, likeness ...")
$ specfirst gen natural propose w-m2-2.answer.json --family m2 --call g3b-w-m2-2 ...
343f577ba94d4340 ae.teae.end/no_end m2: attempt 1: SAME: the text is the m1 text of the template
8b3652474b14bf53 date.studyday.origin/treatment_start m2: attempt 1: SAME: the text is the m1 text of the template
... (24 lines "slots ok")
$ specfirst gen natural readback-requests --templates --part 0/12 --filler --out .../s-0.request.json
.../s-0.request.json: 79 items, 11 filler
... (parts 1 to 11: 67, 119, 93, 75, 63, 89, 104, 103, 95, 83, 77 items)
$ specfirst gen natural readback s-11.answer.json --templates --call g3b-s-11 --request s-11.request.json --message s-11.message.txt --tokens 82780 --tool-uses 2 --seconds 22
... ("agrees" for a first rendering, "ACCEPTED" when every rendering agrees)
call g3b-s-11: 46 planted items, none missed
$ specfirst gen natural status
(see the section "Numbers for SME-91 and SME-92")
```

What the verifier is shown is what gen-3a showed (the paragraph, the
question of its entry for the output the paragraph names, the alternatives,
under an opaque ID), now with the planted items among the real ones and
nothing to tell them apart: for each attempt, its probe rendering with a
condition added (it must be read as not exact) and another alternative's
statement in the unit of its last rendering (it must be read as that
alternative). A call that misses one records no read-back.

## A defect the planted items found

The first read-back pass (calls `r-0` to `r-11`) asked, for every item,
the question of the template's own output. The edge rendering of a decision
per table family renders in the family with the longest output phrase, so
92 items, real ones and planted ones, showed a paragraph about another
output than their question named: 80 about the adverse event table by
system organ class and preferred term under the question "(for the
demographics table)", and 12 (6 real, 6 planted) about the vital signs
table by visit, the edge rendering of `tfl.decimals.rule`. The verifier
read all 92 as stating no alternative, which was right. The planted items
caught it: each of the three calls recorded first had missed planted items
of that kind, so nothing of them was recorded but the call. The other nine
were held back from the store. Each of them had missed planted items too
(r-0 2, r-2 6, r-3 4, r-4 4, r-6 7, r-7 4, r-8 1, r-9 7, r-10 1; review
pass 1, C), so the loop would have recorded no read-back from any of them.

ADR-009 decision 1 keeps the request, answer and final message of every
call, so all twelve are now in the record as calls voided by `fa0a047`
(the base session's instruction of 2026-12-10). Each has its request,
answer, final message, tokens, tool uses and seconds, and a mark
`voided: {by: fa0a047, reason}`. None of them holds a read-back:

```text
$ specfirst gen natural void r-2.answer.json --templates --call g3b-r-2 --request r-2.request.json --message r-2.message.txt --tokens 107891 --tool-uses 3 --seconds 48 --voided-by fa0a047 --reason "its request asked each item the question of the template's own output, while the edge rendering of a decision per table family names another output, so the right answer to those items was none"
call g3b-r-2: recorded, voided by fa0a047: its request asked each item ...
$ specfirst gen natural void r-1.answer.json ... --call g3b-r-1 ...
call g3b-r-1: in the store already, now voided by fa0a047: ...
store .../src/specfirst/gen/rewrites: 105 templates of catalog@3; 10 of 10 filler paragraphs accepted; 46 calls (12 voided), 3486280 tokens
```

A call already in the store is marked only when its request and answer
hash as recorded. A read-back of a voided call never counts:
`natural_families.bound` drops it, and the gate's store check reports any
read-back recorded from one. Its plant voids the call behind an accepted
rewrite's read-backs; the check reports the read-back, and the rewrite
loses it. The final message of each call is the subagent's report, word
for word, as this session's transcript holds it. r-0 reported "read 80
items, 11 filler"; its answer holds 79 items and 11 filler.

The fix (`fa0a047`): the question and the alternatives name the unit of
the rendering the paragraph shows. Its test,
`test_a_read_back_asks_for_the_output_its_paragraph_names`, holds every
item of a full request to the output its paragraph names, and fails on the
old call sites:

```text
>           assert asked in item["paragraph"], item
E           assert 'the demographics table' in 'The treatment columns of the adverse event table by system organ class and preferred term are in the order in which the protocol lists the arms.'
```

In the 1,047 items of the second pass no question names another output
than its paragraph. Lesson 201.

## Review pass 1, and what changed

docs/reports/gen-3b.review.md, pass 1 on `c8396a9`: not signed, G1 and G2
blocking.

- G1, the pilot's three calls not in the record: recorded as voided (see
  "How the model was reached"). No other subagent call of the part is
  missing.
- G2, no gate log: the gates run on clean clones of the commit to be
  merged (see "Verdict").
- G3, two sentences of the section above: reworded from the calls.
- G4, the state file: brought to the store as committed.
- G5, the leak check exempted every run a phrasing holds (240 runs of m1
  and m2), more than decision 10 says. Narrowed: a run the catalog's
  statements or meanings hold is no leak, as decision 10 says. The 16
  runs the skills of catalog@3 quote that another catalog file said first
  are named in `knowledge.CATALOG_RUNS`, each with its file (a phrasing,
  a template, an entry; never a reading note). A planted note that quotes
  a phrasing run the list does not name is reported
  (`test_a_note_that_quotes_a_run_of_a_phrasing_not_named_is_a_leak`).
  The amendment of decision 10 (ADR-049, approved by the base session on
  2026-12-10) records the comparison by words and the list. It adds two
  points of the base session's:
  - the 40-character check also runs on the words, with a plant that only
    the words find (capitals changed, a line break);
  - the list is bound to catalog@3. The test plants its runs under another
    version, and the check reports each of them.
- G6, G7: limits of the stand-in, carried to gen-3c (below).
- G8, checks without a plant:
  - `documents.problems` now holds the test-only mark, so `kits.check`
    holds it too. The gate plants a sealed set without the mark and an
    open set with it.
  - The coverage of the sets (families used, units stated, alternatives
    stated) is `gate3b.coverage_problems`, with four plants.
  - The three held-out lines of `kits.check` are planted on a copy of a
    kit (`test_the_check_of_a_kit_holds_the_held_out_phrasing_family`).
- G9, the gate trusted the store's copy of the calls:
  - The store check now holds the request, answer and final message of
    every call to the SHA-256 it records, and refuses a file of no call.
    It plants a changed answer and a missing message.
  - `specfirst gen natural propose|readback` refuses a used call ID before
    any file is written. `void` writes the files of a new call only.
  - Rebuilding each stored read-back from its call's answer is carried to
    gen-3c (below).

## Review pass 2, and what changed

Pass 2 on `1293a70`: G1 and G3 to G9 settled or carried; not signed until
the gate logs (G2). Three new findings, none blocking:

- G10, voiding a writer's call left its texts in force:
  - `natural_families.left_by` lists what calls left in the store: a text
    one wrote (an attempt of a family or of gen-3a's paragraphs, a filler
    paragraph) or a read-back one made.
  - `void_call` refuses a call that left anything there, so a voided call
    never stands behind a text or read-back in force.
  - `voided_problems` reports both kinds, for a call marked by other means.
  - Planted in the unit test (the reader of a rewrite and its writer, each
    refused, then each marked by hand and reported) and in the gate's store
    check (the writer of an accepted rewrite marked by hand).
  - The twelve calls of the faulty pass and the pilot's three left nothing,
    so their records stand as they are.
- G11: the pilot row now gives the two sets of requests. Its second
  read-back was on the requests of `2c4be7c`, with planted items. The
  reason in `calls.jsonl` stays as recorded, since the store is append only.
- G12: docs/state/gen.md names this report's limits in its paragraph on
  gen-3c.

## The merges of main, the remake, and a change in read's gate

`main` was merged in twice more. In both, only docs/lessons.md conflicted:

- `bb67d83` brought ops-1's four slots of the heavy lock (`40d4b1d`).
  gen-3b's lessons became 159 to 161.
- `e79aa35` brought read-3a, catalog-4a, read-1b and read-1c (`c3ecbfc`).
  gen-3b's lessons became 180 to 182.

After review pass 3 signed, the base session asked for one more merge
before gen-3b's slot in the merge queue. It is in "The merge of main after
review pass 3", below.

`main`'s side of the second merge changes nothing of the generator. The
diff is taken from the merge base, so it does not show gen-3b's own
changes. read-1b's change to `gen/separate.py` is in `pilot_matrix`, the P4
matrix of the pilot. Writing a kit does not import that module.

```
$ git diff --stat bb67d83...8facc96 -- src/specfirst/gen tests/unit/test_gen*
$ git diff --stat e79aa35^1...e79aa35^2 -- src/specfirst/gen tests/unit/test_gen*
 src/specfirst/gen/separate.py | 5 +++--
 1 file changed, 3 insertions(+), 2 deletions(-)
$ git diff --stat 8facc96 a9f80b1 -- src/specfirst/gen tests/unit/test_gen* src/specfirst/harness
```

(The first and the third print nothing. The base session ran them too.)

read-2a's kept dry run was made again on `bb67d83` (`a65aa76`; see "What
was built"). Kit 4 of the gate seed, written again on the merge `e79aa35`,
is the kit the run read:

```
kit 4 of the gate seed written: <scratch>/kits-merge/kit-004 133 hashes
kit-compare same 0
files: 133 at bb67d83, 133 at the merge; 133 the same byte for byte
```

The gate read-2b failed on `e79aa35` in one check, "person inputs":

- `gate2b.person_inputs` passed only a kit whose generator name starts with
  `read-2b`. After the bump to `gen-1b.1` it failed, although:
  - every person input was in place;
  - the kit's own check found no problem;
  - 8 of 8 plants were found.
- Its 14 other checks passed. So did the unit suite: 2768 passed, 96
  deselected.
- The check now holds the kit to `genkits.GENERATOR`, the generator of the
  checkout, which writes inputs/person/ from `read-2b.1` on.
- The change is in read's file. The base session approved it for the
  owner. read-3 had not touched the file:
  `git diff origin/main...origin/track/read --
  src/specfirst/harness/gate2b.py` printed nothing.
- gen-rest's gen-1b, which makes the same bump, takes the fix from `main`.
- Review pass 3, G13 (not blocking): a kit of another generator still
  fails the check without a line that names the cause. The record
  `i40.person-inputs-cause` in standard/BACKLOG.yaml (open, layer code)
  holds it, at the base session's request. read owns the fix; gen-3b
  changes the file no further.
- tests/unit/test_gate2b.py has three tests:
  - a kit of `GENERATOR` passes;
  - a kit of `read-2b.1` fails;
  - a kit of `std-2c2.1` fails.

  Before the fix two of the three failed: `2 failed, 1 passed in 5.40s`.
  After it: `3 passed in 4.36s`.

```
$ git diff --stat e79aa35 d2c2b15
 src/specfirst/harness/gate2b.py |  5 ++++-
 tests/unit/test_gate2b.py       | 44 +++++++++++++++++++++++++++++++++++++++++
 2 files changed, 48 insertions(+), 1 deletion(-)
```

So `make test` and read-2b ran again on `d2c2b15`. The fix changes
nothing the other gates read, so read-2a, read-1a and the gates of gen
stand on their commits. read-2c ran on `d2c2b15` too: its try on
`e79aa35` never got a slot (see the Verdict).

The gate of gen-3b ran on `3cf7a5e`, before the last two merges. On
`main`'s side they changed, of the generator:

- `gen/gate.py`: the workers of CORE are counted from the processors of
  the slot (ops-1, `40d4b1d`);
- `gen/separate.py`: `pilot_matrix` (read-1b).

The gen-3b checks of the merged tree are therefore its unit suite, in
`make test` on `bb67d83`, `e79aa35` and `d2c2b15`, and gen-3a, which
writes kits with natural documents and ran on `bb67d83`.

## The merge of main after review pass 3

The base session gave gen-3b slot 5 in the merge queue of `main` and asked
for `main` `7d59929` to be merged first (read-3a's second amendment, base's
SME-90). Only docs/lessons.md conflicted:

- read-3a's lessons took 180 to 182 on `main`;
- gen-3b's three became 183 to 185, with their citations in
  src/specfirst/gen/natural.py and in this report (201 to 203 since the
  merge of `e28212b`, below).

The merge commit also adds the record `i40.person-inputs-cause` to
standard/BACKLOG.yaml (G13; open, read owns the fix).

`main`'s side changes no file of the generator. It changes the harness:
how a kept run's binding is read, the canary scan, the run record and
the runs. So read-2a and read-2b, which read the kept dry run, run again
on a clean clone of the merge, as does `make test`:

```
$ git diff --stat a74c2ee...7d59929 -- src/specfirst/gen tests/unit/test_gen*
$ git diff --stat a74c2ee...7d59929 -- src/ tests/ standard/ env/ r/ scripts/ kits/ third_party/ docs/rounds/
 src/specfirst/gates.py           |  17 ++
 src/specfirst/harness/binding.py |   8 +-
 src/specfirst/harness/canary.py  | 135 ++++++++--
 src/specfirst/harness/gate3a.py  | 542 ++++++++++++++++++++++++++++++++++++++-
 src/specfirst/harness/outputs.py |  23 +-
 src/specfirst/harness/pilot.py   |   4 +-
 src/specfirst/harness/record.py  |  91 ++++++-
 src/specfirst/harness/repeats.py |  45 +++-
 src/specfirst/harness/runs.py    | 259 +++++++++++++++++--
 src/specfirst/resources.py       |  65 +++--
 standard/BACKLOG.yaml            |   8 +
 tests/conftest.py                |   4 +-
 tests/unit/test_api.py           |  43 ++++
 tests/unit/test_canary_lines.py  | 219 ++++++++++++++++
 tests/unit/test_clean_clone.py   |  28 +-
 tests/unit/test_harness.py       | 221 ++++++++++++++++
 tests/unit/test_ledger.py        |  12 +
 tests/unit/test_repeats.py       | 253 +++++++++++++++++-
 tests/unit/test_resources.py     |  67 +++++
 19 files changed, 1946 insertions(+), 98 deletions(-)
```

(The first prints nothing.)

The runs, all on `722f484`, each waiting up to 24 hours for its slot of
the heavy lock (`SPECFIRST_HEAVY_WAIT=86400`):

```
python -m specfirst.resources hold gen3b-make-test-722f484 -- make test
bash scripts/clean_clone_gate.sh read-2a "" 722f4845c4d0589b49d0c62f0023b09c4496acb0
bash scripts/clean_clone_gate.sh read-2b "" 722f4845c4d0589b49d0c62f0023b09c4496acb0
```

| Run | Ended (UTC) | Time of the checks | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- | --- |
| `make test` | 12-12 16:02 | - | - | 2819 passed, 96 deselected in 2:09:05 | exit 0 | - |
| read-2a (clean clone) | 12-12 14:09 | 2240 s | 19 | 2819 passed, 96 deselected | GATE read-2a: PASS | docs/reports/gen-3b.read-2a.722f484.gate.log |
| read-2b (clean clone) | 12-12 16:52 | 2803 s | 15 | 2819 passed, 96 deselected | GATE read-2b: PASS (kit 4, generator `gen-1b.1`: person inputs in place, 8 of 8 plants found; the kept dry run: units and core current, machine `not current (older code)`, reported and not failed, ADR-031) | docs/reports/gen-3b.read-2b.722f484.gate.log |

read-2a's check "arm R, kept dry run" prints on the clean clone what it
printed on `e79aa35`, line for line, the time of the check aside: the kept
dry run `R-task-6cf99148646a` is replayed (provenance `replayed`) and its
cost line is the remake's, USD 0.7380. The header of each log names the
commit and "(clean)".

read-2b's check "person inputs" prints what it printed on `d2c2b15`, the
time aside: `main`'s harness leaves the fix of `d2c2b15` in place. Its
check "kept dry run" finds the run's four units and the core reader
current and the machine `not current (older code)`, as on `d2c2b15`.

So the merge of `main` `7d59929` changes nothing the gates of gen-3b
hold. The light set, on `722f484` with this report's changes and the two
logs (12-12 16:59 UTC; the pytest line keeps its last three lines):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1886 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: lesson 183 is on origin/main already (found in exam-1); renumber to 191
lessons: lesson 184 is on origin/main already (found in exam-1); renumber to 192
lessons: lesson 185 is on origin/main already (found in exam-2); renumber to 193
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
147 passed in 414.67s (0:06:54)
```

The lessons check fails, and is meant to wait: `main` moved on to
`449dcaf` while the runs went (exam-1 and exam-2, lessons 183 to 190).
gen-3b's three lessons take the numbers after `main`'s last at the merge
of its slot in the queue, with the other tracks' merges before it.

## The merge of main for gen-3b's slot in the queue

The base session gave gen-3b slot 5 in the merge queue of `main` once
exam-1, exam-2, read-1e, phmpt-1 and catalog-4b had landed: `main`
`e28212b`, merged into `track/gen3` as `b4c0576`. Four files conflicted:

- CHANGELOG.md: both sides' decision records (ADR-046, ADR-047, then
  ADR-049) and gates passed (gen-3b beside read-1d, read-1e, exam-1 and
  exam-2);
- docs/lessons.md: `main`'s lessons end at 200 (catalog-4b's 196 to 200),
  so gen-3b's three are now 201 to 203, with their citations in
  src/specfirst/gen/natural.py and in this report;
- src/specfirst/gen/command.py: gen-3b's `_part` and `_families` and
  exam-1's `_seen` (the seen list) stand side by side, each as its side
  wrote it;
- standard/BACKLOG.yaml: read-1e's record `i52.keys-before-amendment` and
  gen-3b's `i40.person-inputs-cause`, `main`'s first.

`make install` ran once in the worktree (exam-2 adds pyrage to the lock).
A separate `make test` of the merge was queued and cancelled before it
had a slot (`python -m specfirst.resources cancel
gen3b-make-test-b4c0576`, the base session's call to save slots): the
check "unit tests" of every clean clone below runs the same pytest
(`pytest -m "not evidence" -q`) on the same commit after a fresh
install, and that of gen-3b's clean clone stands for it. Lint and the
light set ran on the merge in the worktree.

Which gates ran again, and why. A gate runs again where the merge
conflicts in src/ or tests/, or where `main`'s new code changes a file
that the gate's own checks read (the base session's rule):

- gen-3b: its checks call `specfirst.gen.gate3`, which imports
  `specfirst.score.gate` (and through it `scorer`, `kit`, `report`,
  `candidate`, `build`), and `specfirst.harness.runs`, which imports
  `specfirst.score.kit` and `specfirst.score.scorer`; read-1e and
  catalog-4b changed those modules (not `score.gate` itself), and
  src/specfirst/gen/command.py conflicted.
- read-2a and read-2b: harness/ changed (`knowledge.provenance_problems`,
  `provenance`, `repeats`), and both read the kept dry run.
- read-1a: the gate of the scorer; score/ changed (`scorer`, `kit`,
  `report`, `candidate`, `build`, `parts`), and `main`'s scorer had not
  met kits of `gen-1b.1`.
- read-2c: `specfirst.harness.apigate` scores through `specfirst.score.gate`,
  whose scorer changed; nobody had run read-2c on `main` since catalog-4b
  changed score/ (the base session).

Which did not, one line each:

- gen-3a: its 15 checks are 15 of gen-3b's 20, the same functions of
  `specfirst.gen.gate3` on the same ten kits, so gen-3b's run is theirs.
- gen-2a and gen-2b: of the code `specfirst.gen.gate2` reads, `main`
  changed only catalog-4b's screen of unconfirmed decisions
  (`allow_proposed=True` in gen/gold.py and gen/layoutcheck.py, the
  refusal in compile/compiler.py), and `unconfirmed.screen` returns
  nothing for a catalog whose records carry no review: the kits are of
  catalog@3.

The runs, each on a clean clone of `b4c0576`, each waiting up to 24
hours for its slot of the heavy lock (`SPECFIRST_HEAVY_WAIT=86400`):

```
bash scripts/clean_clone_gate.sh gen-3b "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-1a "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-2a "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-2b "" b4c0576409164e762865d26f85bfc90c09711989
bash scripts/clean_clone_gate.sh read-2c "" b4c0576409164e762865d26f85bfc90c09711989
```

| Gate (clean clone) | Ended (UTC) | Time of the checks | Checks | Unit suite | Result | Log |
| --- | --- | --- | --- | --- | --- | --- |
| gen-3b | 12-13 02:35 | 2187 s | 20 | 3307 passed, 106 deselected | GATE gen-3b: PASS | docs/reports/gen-3b.b4c0576.gate.log |
| read-1a | 12-13 03:36 | 3283 s | 14 | 3307 passed, 106 deselected | GATE read-1a: PASS | docs/reports/gen-3b.read-1a.b4c0576.gate.log |
| read-2a | 12-13 02:19 | 2436 s | 19 | 3307 passed, 106 deselected | GATE read-2a: PASS | docs/reports/gen-3b.read-2a.b4c0576.gate.log |
| read-2b | 12-13 02:59 | 2127 s | 15 | 3307 passed, 106 deselected | GATE read-2b: PASS | docs/reports/gen-3b.read-2b.b4c0576.gate.log |
| read-2c | 12-13 03:40 | 2145 s | 18 | 3307 passed, 106 deselected | GATE read-2c: PASS | docs/reports/gen-3b.read-2c.b4c0576.gate.log |

Each header names `b4c0576` and "(clean)". read-2a's check "arm R, kept
dry run" scores the kept dry run as on `722f484`, decision for decision;
its table has one column more, `seen` (exam-1: of the unit's kits, how
many the seen list has for it), which reads `train` in each row. read-2b's checks
"person inputs" and "kept dry run" print what they printed on `722f484`,
the times aside.

read-2c passes all 18 checks. Its check "round" scores an answered run
of the planted reader (the gate runs with no key) through
`main`'s scorer, with the same counts as on `d2c2b15`; only the trailing
blanks of three lines of the table differ.

So the merge of `main` `e28212b` changes nothing the gates of gen-3b
hold. The light set, on `b4c0576` with this report's changes and the
five logs (12-13 03:45 UTC, before the read-2c lines were written; again
after them, below; the pytest line keeps its last line):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1955 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 203 rows, numbered 1 to 203, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
148 passed in 286.27s (0:04:46)
```

Again with the read-2c lines and its log (12-13 03:51 UTC):

```
$ make lint
All checks passed!
$ make ascii
ASCII check: 1956 files checked, 0 with non-ASCII bytes
$ python -m specfirst.lessons --against origin/main
lessons: 203 rows, numbered 1 to 203, and none of the new ones is on origin/main
$ python -m specfirst.release check
release: the checkout holds: one version (0.0.0), the changelog and its decision records, the engine manifest
$ python -m pytest tests/unit/test_release.py tests/unit/test_sources.py tests/unit/test_progress.py tests/unit/test_gates.py tests/unit/test_reviewlist.py -q
148 passed in 283.20s (0:04:43)
```

## Limits, carried to gen-3c

- The held-out family's canaries (G6): `gate3b.held_out` quotes the raw
  texts of the stand-in, placeholders in braces, with nothing allowed. A
  reader's text would quote the rendered texts, with the task's catalog
  files allowed. In that case only 17 of the 105 stand-in paragraphs hold
  a canary of their own, since the canaries are 80-character pieces of a
  JSON line. The denial plant takes away every root, not only the store.
  For the stand-in, which is the catalog's public wording, nothing is
  lost. For the real family, gen-3c needs:
  - canaries per accepted text (its own runs of words);
  - a denial plant that removes only the store;
  - the check through `runs.kit_canaries` on a sealed and an open kit.
- The verifier's `exact` (G7): every planted item that tests `exact` adds
  a fixed sentence at the end of a paragraph; none leaves part of a rule
  out. The verifier read as exact a stand-in text that leaves out half of
  its rule (`bds.timepoint.handling/one_per_visit`, the catalog's `brief`
  phrasing). No m1 or m2 text has such an omission (review pass 1, I).
  The stand-in is test-only, so no exam counts it. Before gen-3c reads
  back the real family, it needs planted items that leave out a clause,
  and conditions drawn from a wider pool and placed inside a sentence.
- The read-backs against the calls' answers (G9): the gate holds the kept
  files to their hashes. It does not yet rebuild each stored read-back
  from its call's answer, or recount the planted items. Review pass 1 did
  both: 426 read-backs, 0 differing; 622 planted items found again, 0
  missed.

## Numbers for SME-91 and SME-92

Both points are choices of wording made per recommendation, pending SME
review (ADR-049 decisions 3 and 5). Each number below comes from the
committed store `src/specfirst/gen/rewrites/` (commit `c51f3b7`) or from
`specfirst.gen.documents`, by the command above it, run under WSL from the
checkout after `. scripts/env.sh`.

### SME-91: the briefs of the phrasing families and their wording style

The brief each rewriter gets, besides the common rules of gen-3a
(`natural_families.FAMILY_RULES`):

- m1: "Reword freely: change the sentence structure and the ordinary
  words; the meaning must stay exactly the same. Use the future or the
  present tense."
- m2: "Move well away from the wording of the template: build the sentence
  another way (start from another part of the rule, turn a clause into a
  sentence of its own, active for passive or passive for active), and
  replace its ordinary words with others of the same meaning. Placeholders
  may stand in another order than in the template where the meaning
  allows. The meaning must stay exactly the same."

What the briefs gave, on the 105 statement templates of catalog@3:

```text
$ specfirst gen natural status
store .../src/specfirst/gen/rewrites: 105 templates of catalog@3; 10 of 10 filler paragraphs accepted; 37 calls, 2622250 tokens
  m1: 105 of 105 accepted (0 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.830
  m2: 105 of 105 accepted (0 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.638
  h0-test (test-only stand-in): 105 of 105 accepted (105 by a phrasing of the catalog), 0 waiting for a read-back, 0 given up, 0 to write; median likeness to the standard form 0.826
```

The likeness is the difflib ratio of the rewrite and the statement, both
rendered with probe values (1 is the same text). The command below gives
the spread, how often m2 moved further than m1, and three examples: the m2
text furthest from the standard form, the median one and the closest.

```text
$ python - <<'EOF'
import json, statistics
from pathlib import Path
root = Path("src/specfirst/gen/rewrites/families")
rows = {}
for family in ("m1", "m2"):
    for line in (root / f"{family}.jsonl").read_text().splitlines():
        record = json.loads(line)
        attempt = record["attempts"][record["accepted"] - 1]
        rows.setdefault(record["key"], {"entry": record["entry"], "alternative": record["alternative"],
                                        "statement": record["statement"]})[family] = attempt
for family in ("m1", "m2"):
    ratios = sorted(row[family]["likeness"] for row in rows.values())
    print(family, "accepted", len(ratios), "median", statistics.median(ratios), "min", ratios[0],
          "max", ratios[-1], "attempts > 1:", sum(row[family]["n"] > 1 for row in rows.values()))
closer = sum(row["m2"]["likeness"] < row["m1"]["likeness"] for row in rows.values())
print("m2 further from the standard form than m1:", closer, "of", len(rows))
by_m2 = sorted(rows.items(), key=lambda kv: (kv[1]["m2"]["likeness"], kv[0]))
for key, row in [by_m2[0], by_m2[len(by_m2) // 2], by_m2[-1]]:
    print(f"\n{row['entry']} / {row['alternative']} ({key})")
    print("  standard:", row["statement"])
    for family in ("m1", "m2"):
        print(f"  {family} ({row[family]['likeness']}):", row[family]["text"])
EOF
m1 accepted 105 median 0.8295 min 0.3439 max 0.9737 attempts > 1: 0
m2 accepted 105 median 0.6377 min 0.2421 max 0.943 attempts > 1: 5
m2 further from the standard form than m1: 86 of 105

trt.end.source / last_ex_end_date (9932b7528331a675)
  standard: The treatment end date is the latest end date of an exposure record with a dose.
  m1 (0.8457): The treatment end date will be the latest end date among the exposure records that have a dose.
  m2 (0.2421): Only exposure records with a dose are considered, and the latest of their end dates is the treatment end date.

demo.baseline.record / last_on_or_before_first_dose (cefa9a2be46e4134)
  standard: Baseline weight and height are the last non-missing values on or before the treatment start date.
  m1 (0.9179): Baseline weight and height will be the last non-missing values recorded on or before the treatment start date.
  m2 (0.6377): The latest non-missing values dated on or before the treatment start date serve as baseline weight and height.

tfl.demog.stats / with_quartiles (b7549d28ffda1ab7)
  standard: Continuous rows of the demographics table show n, mean, standard deviation, median, first and third quartile, minimum and maximum.
  m1 (0.9338): The continuous rows of the demographics table will present n, mean, standard deviation, median, first and third quartile, minimum and maximum.
  m2 (0.943): For continuous rows, the demographics table gives n, mean, standard deviation, median, first and third quartile, minimum and maximum.
```

The five m2 texts written twice are the five the sameness check refused on
the first pass: the rewriter gave the m1 text word for word (ADR-049
decision 3). Every m1 and m2 text was accepted on its first read-back: the
verifier, on both renderings, picked its alternative, read its values and
found it exact.

What the SME is asked:

1. Is each brief one a sponsor's writer could follow, and is the future
   tense of m1 ("will be") usual in a SAP or a protocol?
2. Do the three examples state the same rule as the standard form, as a
   statistician would read them? The m2 text furthest from it
   (`trt.end.source`) moves the condition first ("Only exposure records with
   a dose are considered").
3. Is the median of m2 (0.638) far enough from the standard form to test a
   reader that has only learned the standard wording, or should a third
   family move further (a later part)?

### SME-92: the headings of the natural documents

Where each decision of catalog@3 stands in the natural form
(`documents.SECTIONS`, `home_of`); indented headings are subsections:

```text
$ python - <<'EOF'
from specfirst.gen import documents
for doc in ("protocol", "sap"):
    print(doc)
    for key, heading, parent in documents.SECTIONS[doc]:
        homes = sorted(entry for entry, section in {**(documents._PROTOCOL_SECTIONS if doc == "protocol" else documents._SAP_SECTIONS)}.items() if section == key)
        tables = sorted(unit for unit, section in documents._TABLE_SECTIONS.items() if section == key and doc == "sap")
        print(f"  {'  ' if parent else ''}{heading}: {', '.join(homes + [f'tfl.* of {t}' for t in tables]) or '-'}")
    print("  filler:", ", ".join(documents.FILLER[doc]))
EOF
protocol
  Synopsis: -
  Study design: -
  Study treatment: -
  Assessments: -
    Vital signs: -
    Adverse events: ae.related.values
    Disposition: -
  Statistical considerations: -
    Analysis sets: pop.efficacy.rule, pop.randomized.rule, pop.safety.rule
  filler: Background, Ethics, Confidentiality, Monitoring, Publication
sap
  Introduction: -
  Treatment groups: pop.safety.grouping
  Study treatment and study days: date.studyday.origin, trt.actual.source, trt.date.imputation, trt.end.source, trt.planned.source, trt.start.source
  Disposition: disp.status.record
  Adverse events: ae.start.imputation, ae.teae.end, ae.teae.no_start, ae.teae.start
  Baseline characteristics: demo.age.groups, demo.baseline.record, demo.bmi.rule, demo.race.pooling
  Analysis visits and baseline values: bds.baseline.rule, bds.eot.record, bds.timepoint.handling, bds.unscheduled.use, bds.window.table, bds.window.tiebreak
  Planned outputs: tfl.output.include
    Demographic and baseline characteristics: tfl.* of tfl-demographics
    Summary of adverse events: tfl.* of tfl-ae-summary
    Adverse events by system organ class and preferred term: tfl.* of tfl-ae-soc-pt
    Vital signs by visit: tfl.* of tfl-vitals-by-visit
  filler: Data handling, Software, Quality control, Changes to the planned analyses, Interim analyses
```

New in gen-3b (gen-3a had the slice only): the SAP section "Analysis
visits and baseline values" and three subsections of "Planned outputs":
"Demographic and baseline characteristics", "Adverse events by system
organ class and preferred term", "Vital signs by visit". A section without
a decision of the kit is left out of its documents, so a kit of the slice
has the sections it had under gen-3a.

What the SME is asked:

1. Are these the headings a sponsor's SAP and protocol commonly use, and
   would a reader look for each decision under the heading it stands in?
2. Should the analysis windows and visit rules (`bds.*`) stand in a
   section of their own, as here, or under the table of vital signs by
   visit?
3. Should the table decisions of each family stand under its output in
   "Planned outputs", as here, or in the section of their domain (for
   example the columns of the adverse event tables under "Adverse events")?
