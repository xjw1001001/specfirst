# gen-3b Documents of every M1 family, phrasing families: independent review

Rule R7 of PLAN.md. Reviewer: an agent with a fresh context that did not
write the work. Date: 2026-12-10. Correctness only, no style.

Reviewed: branch `track/gen3`, commit `c8396a9`, base `14c3a6d` (`git
merge-base origin/main HEAD`, which is `origin/main`). `git diff 14c3a6d
c8396a9` is 124 files, 53,629 lines in, 125 out; 99 of the files are the
kept model calls under `src/specfirst/gen/rewrites/calls/` (checked by
script, below), the other 25 files are 4,158 lines in. This is pass 1: the
clean-clone gate gen-3b has not run (`build/gates/gen-3b/clean-clone.log`
says it waits for a heavy slot), so `build/gates/gen-3b/clone/gate.log`
does not exist.

Result of pass 1: NOT SIGNED. Two findings block: G1 (the model calls of
the pilot of the loop are not in the record that ADR-009 decision 1 asks
for) and G2 (no gate log yet). Seven do not block (G3 to G9). The code does
what ADR-049 says; the store holds an accepted text of every one of the 105
templates in m1, m2 and h0-test, which passes the gate's store check and my
own checks against the call files; each of the 210 m1 and m2 texts states
its alternative, with every slot, and nothing else; every number of the
report that I recomputed is right, and two sentences of it are not (G3).

## How the review was done

- Windows git for the diff and the history of the worktree. Nothing was
  read, listed or searched outside the worktree and my scratch folder;
  `reference/` was not touched.
- No heavy command: no test suite, no gate, no kit, no build, no CORE.
  Every probe calls pure functions of the commit, under WSL after
  `scripts/env.sh`, one process each: the parsers and checks of
  `natural_families`, `knowledge`, `canary`, and four checks of the gate
  (`gate3b.store`, `loop`, `likeness`, `held_out`), which plant their
  defects in copies of the store held in memory and write nothing (about
  ten seconds in all). Not run: the unit tests,
  `gate3b.documents_all_units` (it writes 26 document sets), the ten kits
  of `gate3`. They wait for G2.
- No file of the repository was changed but this one. Nothing committed.
  My scripts (`p1.py` to `p9.py`) are in my scratch folder (`<user>`'s
  temporary folder) and are not kept; each is described where its output
  is quoted.

## What I read

- `CLAUDE.md`; `PLAN.md` sections 6.6, 6.7, 11 and 13.5; ADR-049 (all);
  ADR-009 decision 1; `docs/reports/gen-3b.md`; `docs/reports/gen-3a.review.md`
  (its form, D5, D13 to D15); the diff of `docs/state/gen.md`; lessons 155
  to 157.
- In full: `src/specfirst/gen/natural_families.py`, `gate3b.py`. The diffs
  of `documents.py`, `natural.py`, `gate3.py`, `kits.py`, `decisions.py`,
  `gates.py`, `command.py` (`_families`), `harness/knowledge.py`,
  `harness/runs.py`, `tests/unit/test_gen_kits.py`,
  `tests/unit/test_gen_natural.py`; of `tests/unit/test_gen_families.py`
  the loop, the split, the held-out notes and the abstention tests;
  `harness/canary.py`; `runs.required_roots`, `kit_canaries`,
  `store_prose`; the docstring of `harness/task.py` (what a task ships).
- The store: `calls.jsonl` (46 lines); the 33 message files of gen-3b; all
  99 call files of gen-3b by script (hashed, every request and answer read
  by p2); the three family files by script; every accepted text of m1, m2
  and h0-test by eye beside its statement and meaning (p3).

## What I ran, with the key output

A. Scope and form.

```text
$ git diff --stat 14c3a6d c8396a9 -- PLAN.md standard/ env/ third_party/ CLAUDE.md
(no output: nothing changed there)
```

Every changed file is ASCII and LF (a byte scan of each), and none names a
user folder.

B. `p1.py`: the store, by `gate3b.store_problems` and the call records.

```text
templates 105 with output 16 with edge 37
m1 problems 0 [] / m2 problems 0 [] / h0-test problems 0 []
filler problems [] ; voided problems []
medians {'m1': 0.8295, 'm2': 0.6377, 'h0-test': 0.8258}
m1 records 105 extra 0 accepted 105 by template 0 attempts 105 accepted at n>1 0 test_only 0
m2 records 105 extra 0 accepted 105 by template 0 attempts 110 accepted at n>1 5 test_only 0
h0-test records 105 extra 0 accepted 105 by template 105 attempts 105 accepted at n>1 0 test_only 105
calls 46 voided 12 tokens 3486280
g3b calls 33 tokens 2756374
g3b-w-m1 4 tokens 230807 ; g3b-w-m2 4 tokens 234441 ; g3b-w2-m2 1 tokens 53382
g3b-r- 12 tokens 1113577 voided 12 planted 123 missed 10
g3b-s- 12 tokens 1124167 voided 0 planted 622 missed 0
```

The twelve lines of `g3b-s-0` to `-11` (tokens, tool uses, seconds,
planted, items) are those of the report, item for item.

C. `p2.py`: the calls against the store, from the call files.

```text
hash mismatches 0          (request, answer, message of the 33 calls of gen-3b vs calls.jsonl)
g3b-w-m1-0 m1 request items 24 answer items 24 stored attempts 24 mismatch 0 ... refused 0
g3b-w-m1-1 m1 request items 31 ... ; g3b-w-m1-2 26 ... ; g3b-w-m1-3 24 ...
g3b-w-m2-2 m2 request items 26 answer items 26 stored attempts 26 mismatch 0 ... refused 2
g3b-w-m2-3 m2 request items 24 answer items 24 stored attempts 24 mismatch 0 ... refused 3
g3b-w2-m2-0 m2 request items 5 answer items 5 stored attempts 5 mismatch 0 ... refused 0
stored read-backs 426 differing from their call 0 []
real items 426 decoys 621 {'added': 315, 'other': 306}
g3b-r-0 request items 79 real 32 decoys in request 47 of 47 ... planted 48 missed 2 recorded None
g3b-r-1 request items 67 real 27 ... planted 40 missed 4 recorded {'missed': 4, 'planted': 40}
  (r-2 6 missed, r-3 4, r-4 4, r-5 2 recorded, r-6 7, r-7 4, r-8 1, r-9 7, r-10 1, r-11 4 recorded)
g3b-s-0 request items 79 real 32 ... filler 11 planted 48 missed 0 recorded {'missed': 0, 'planted': 48}
  (s-1 to s-11: missed 0, planted equal to the recorded count)
planted in s calls 622
```

A stored read-back is compared with the answer of its call for the item ID
of its rendering (pick, values, exact), and the request's paragraph and
question with `paragraph_of` and `readback_question` for the unit of the
rendering. The planted items are found again without the store's counts:
each decoy ID is rebuilt from a copy of the store with every read-back
taken away, and the answers are judged as `check_decoys` judges them.

D. `p8.py`, `p9.py`: the question of each item against the output its
paragraph names (unit phrases, case aside).

```text
voided pass r-0 to r-11:
items whose question names another output than the paragraph: 92 picks {'(none)': 92}
missed planted items by kind: 46
  40 other read as (none); paragraph names ['tfl-ae-soc-pt']
  6 other read as (none); paragraph names ['tfl-vitals-by-visit']
second pass s-0 to s-11:
second pass items 1047 whose question names another output 0
```

E. `p6.py`: four checks of the gate on the commit's store (lines cut).

```text
== store: PASS (4 s)
  planted defect in a copy of the store: an accepted rewrite of m1 taken back: the check reports it: ... the template has no accepted rewrite
  planted defect ...: a number of an accepted rewrite changed: the check reports it: demo.age.groups/lt65_ge65 ...: the number 70 is not in the statement
  ... picks another alternative / gives another slot value / finds the rule not exact: reports it: no agreeing read-back ...
  ... the record's probe value is not the template's: reports it
  ... the read-back came from a call without planted items: reports it
  ... the accepted text edited after its read-back: reports it: no read-back of the accepted rewrite for the hash of its text
  ... the read-back of the edge rendering taken away: reports it: ..., edge rendering
  ... an accepted text of m2 that is the m1 text: reports it: sameness: the text is the m1 text of the template
  ... the stand-in's records not marked test-only: reports it
  ... no filler paragraph read again by a calibrated call: reports it
  ... the call behind an accepted rewrite's read-back voided: reports it: h0-test 26a9e8059a839e57 attempt 1: a read-back of the voided call g3b-s-8
  ... the same: the rewrite loses its read-back: reports it
  m1: 105 of 105 templates accepted, 0 of them a phrasing of the catalog after three failed rewrites; 105 attempts; 0 problems
  m2: 105 of 105 ...; 110 attempts; 0 problems
  h0-test (test-only stand-in): 105 of 105 templates accepted, 105 of them a phrasing of the catalog; 105 attempts; 0 problems
  filler: 10 paragraphs read back as stating nothing; 0 problems
  46 model calls in the store; 12 read-backs of templates that count, 622 planted items in them, 0 missed ...; 12 voided
  voided calls: 0 read-backs recorded from them
== loop: PASS (2 s)
  planted bad rewrite of date.studyday.origin/dm_rfstdtc proposed to the loop of m1: ... SLOTS: the number 6 is not in the statement; '1' is not in the paragraph; not accepted and not sent to the verifier: yes
  planted bad rewrite of demo.age.groups/lt65_65to80_gt80 proposed to the loop of m2: ... SLOTS: the number 70 is not in the statement; ...: yes
  a request of a model for the stand-in h0-test: refused
== likeness: PASS (1 s)
  planted defect ...: every rewrite of m2 is the template itself: the check reports it: m2: median likeness 1.0, not below m1's 0.8295
  median likeness ...: m1 0.8295, m2 0.6377, h0-test 0.8258; bound for m2 0.75
== held_out: PASS (3 s)
  planted defect: settings that deny 0 folders but not the store: the check reports it
  the reader is denied families/h0-test.jsonl (2 folders denied in every run)
  planted defect: a reader's text that quotes every paragraph of h0-test: 22 canaries found
  a reader's text that quotes every paragraph of m1: 0 canaries found (its prose a reader may write)
  planted defect: a reading note that quotes 'as set out here actual treatment': the check reports it
  131 reading notes of 3 catalog versions against 210 runs of six words of h0-test; 0 quoted
```

F. `p9.py`: the likeness numbers of the report, from the stored values
and computed again from the texts.

```text
m1 median 0.8295 min 0.3439 max 0.9737 recomputed equal True accepted at n>1 0
m2 median 0.6377 min 0.2421 max 0.943 recomputed equal True accepted at n>1 5
m2 below m1 86 of 105
```

G. `p5.py`, `p7.py`: the leak check of the skills and the canaries. "Old"
is the filter and `leaks` of `14c3a6d`, written out in the probe.

```text
store paragraphs 3631
gen-3a paragraphs and filler 109 kept before, dropped now 1
  DROPPED: The adverse event summary table has these rows: any event, related events, serious events, serious related events, fatal events, and events leading to discontinuation of study treatment.
old leaks on a note of every gen-3a text 109 new 109
knowledge.problems of the checkout: []
family lines not ending with their key 0
m1 distinct runs 1117 exempt as statements/meanings 201 exempt with phrasings 334 phrasings alone 133
m2 distinct runs 1138 exempt as statements/meanings 116 exempt with phrasings 223 phrasings alone 107
h0-test distinct runs 803 exempt as statements/meanings 206 exempt with phrasings 593 phrasings alone 387
h0-test canaries in a run with the catalog allowed 1193 found in a quote of all 105 rendered paragraphs 16
rendered h0-test paragraphs that hold at least one canary 17 of 105
the gate's quote (raw texts) with allowed=[]: 22
```

The dropped paragraph is word for word the `plain` phrasing of
`tfl.ae.summary.rows/standard_rows`, in the catalog since `9a4b09f`
(std-1). The run of `CATALOG_RUNS`, "only exposure records with a dose",
stands in a comment of `standard/catalog@3/templates/trt.end.source.yaml`
since `44e076a` (and of catalog@2 since `3405070`), before the m2 rewrite
that has it (`c51f3b7`). In p7 a run is modelled as `kit_canaries` builds
it: the family file the only source, the catalog's `catalog.yaml` and
`entries/*.yaml` allowed (what a task ships), `runs.store_prose` as atoms.

H. `p4.py`: homes, probe and edge values.

```text
entry-unit pairs 63 without home []
max alternatives 5
entries with one alternative ['ae.related.values', 'tfl.demog.rows', 'tfl.vs.scope']
tfl.decimals.rule/stated_decimals: unit tfl-demographics probe {... 'mean': 1, 'sd': 2, 'median': 0, 'range': 3} | edge {'unit': 'tfl-vitals-by-visit', ...}
tfl.output.include/included: unit tfl-demographics probe {'rule': 'included'} | edge {'unit': 'tfl-ae-soc-pt', ...}
```

With five alternatives at most, the ten vectors of the gate state every
alternative; the three entries of one alternative explain the 9 attempts
without an "other" planted item (315 - 306).

I. The texts. I read every accepted m1 and m2 text of the 105 templates
beside its statement, its meaning and the other alternatives of its entry
(210 texts, more than the 15 and 15 asked). Each states the rule of its
alternative with every slot once, adds no condition, value or exception
and leaves nothing out. The closest calls, which I read as faithful:
`ae.teae.end/no_end` m2 ("..., so it never stops"),
`bds.unscheduled.use/compete` m2 ("competitors like any other"),
`trt.end.source/last_ex_record_end` m2 ("Any exposure record is
considered"). The m1 text of `tfl.ae.summary.rows/standard_rows` is word
for word the catalog's `plain` phrasing; the sameness check does not look
at phrasings and ADR-049 does not ask it to. Of the 105 stand-in texts,
one leaves out half of its rule (G7).

## The brief, point by point

1. Gate text. `gate3b` holds it on 26 document sets over all nine units of
   catalog@3 and open-default@3 (parser 100%, slot check, read-back, family
   of the split), the store at the level of a template, the loop, the
   likeness and the held-out family, then `gate3`'s checks on the ten
   kits of the gate seed (tiers, anchors, visible probes, summaries; slice
   kits, as ADR-049 decision 8 sets; kits of every family are gen-3c's).
   The store, loop, likeness and held-out checks fail on their plants (E);
   the plants of the document sets I read (each changes a copy of a set
   and runs `documents.problems`, the check itself) and their output waits
   for G2. The plants are the real checks, except the denial plant (G6)
   and a few small checks without one (G8).
2. ADR-049 in code: two renderings with read-backs bound to the SHA-256 of
   the text (`bound`, `readback_problems`); planted items in every request,
   and a call that misses one records nothing (`readback` returns before
   it records; C shows every r call missed some and none recorded); the
   sameness check (`same_problems`, in the loop and again in the gate); the
   fallback after three failures (`_fall_back`, tested in
   `test_the_loop_reads_back_the_alternative_the_values_and_exactness`);
   the medians (F); the stand-in only in sealed kits (`families_of`,
   `documents.problems`, `kits.check`), denied, a canary source, left out
   of `store_prose`, quoted by no note; a kit in it marked `test_only`.
   Limits: G6, G7, G8.
3. The store: every template has an accepted text in each family, held
   again against gold (B, E); the texts read right (I).
4. The voided calls: kept with request, answer and message, hashes equal
   (C); no read-back recorded from any (`voided_problems` empty); `bound`
   drops one, and the gate's plant shows it (E).
5. `knowledge.py` and the record order: `leaks` is stronger than before
   (it compares words and counts six words as long enough); the filter in
   front of it is looser than ADR-049 decision 10 says (G5), and drops one
   gen-3a paragraph, which is the catalog's own phrasing (G). The canary
   scan is built as before; the new atoms are the open families' texts,
   prose of the kind a reader's documents hold, so they can only drop a
   candidate made mostly of such prose; the record order changes only the
   pieces of the new family files (and leaves the bytes of the older
   files as they were: `_ordered` sorts as `sort_keys` did). As strict as
   before for what was checked before; the protection of the held-out
   family is weaker than the gate's check suggests (G6).
6. `documents.py`: a home for every one of the 63 decisions (H, and a unit
   test); families drawn by `families.choose` from the kit's stream by
   split; `kits.check`'s three lines as ADR-049 decision 4 gives them
   (G8).
7. The report: the numbers follow from the store and the calls (B, C, F),
   except two sentences (G3); the commands are shown with their output,
   some cut with "...". The Verdict waits for the gates.

## Findings

### G1. Model calls of the pilot of the loop are not in the record (blocks)

What is wrong: ADR-049 decision 2 says "The pilot call (m1, part 0 of 8,
13 templates) caught 26 of 26", and the state text of `2c4be7c` says "a
pilot of m1 (part 0/8, 13 templates) ran in a scratch store; all 13
passed the slot check". So at least two Sonnet subagent calls ran, a
writer and a verifier. Neither is in the store: `calls.jsonl` holds 46
calls, 13 of earlier parts (rewrite-1 to std-2c2-readback-2) and the 33
named `g3b-*`, whose writer calls are parts of 4 and read-back calls parts
of 12. ADR-009 decision 1, approved for every M1 family by ADR-049
decision 6: "The cost of every call ... is logged in
`src/specfirst/gen/rewrites/calls.jsonl` and summed in the report. Every
call keeps its request, the answer file the subagent wrote and the
subagent's final message". The base session's instruction that put
`g3b-r-0` to `-11` in the record rests on that sentence. The report's
table ends "in all ... 2,756,374 ... 33 calls", so its sum leaves the
pilot out, and the ADR cites a result of a call whose request and answer
no one can read.

Evidence: every file ever committed under `rewrites/calls/` on the
branch is one of the 99 of the 33 `g3b-*` calls (`git log --name-only
14c3a6d..c8396a9 -- src/specfirst/gen/rewrites/calls`), and every line
ever added to `calls.jsonl` on the branch names one of them (`git log -p`);
the list of calls in B; the hunk of `docs/state/gen.md` in `git show
2c4be7c`.

What would settle it: the pilot calls recorded as calls that count for
nothing (request, answer, final message, tokens, tool uses, seconds; as
`void` does for a read-back; a writer call needs the same), added to the
report's table; or, if their files are gone, a line of the report per
pilot call with what is known (role, items, tokens if known) and the base
session's word that they need not be kept. In either case the report says
whether any other subagent call of the part is not in `calls.jsonl`.

### G2. No gate log (blocks until it is there)

What is wrong: nothing of the gate has run on a clean clone. What I did not
run and the log must show: the unit tests (among them
`test_gen_kits.py` on a copy of the repository's store, and
`test_gen_families.py`), lint, the documents check on the 26 sets with
each of its seven plants reported, and `gate3`'s checks on the ten kits
written from the families with their plants (the read-back plants now
"no agreeing read-back" and "has no accepted rewrite of the template",
the bad rewrite through `_bad_template`).

The GENERATOR bump (`gen-1b.1`) changes every kit's documents: read-2a's
kept dry run still says `"generator": "read-2b.1"` in its binding.json,
and CLAUDE.md asks that a change of GENERATOR has the dry run made again
(the state lists it as open). The gates that write or score generated
kits (at least gen-3a, read-1a, read-2a, read-2b) must still pass on the
new value.

What would settle it: `build/gates/gen-3b/clone/gate.log` with
`GATE gen-3b: PASS` on the commit to be merged, every plant line
"reports"; the dry run made again; and the logs of the other gates named
in the report's Verdict.

### G3. Two sentences of the report do not follow from the calls (does not block)

What is wrong: section "A defect the planted items found":

- "The other nine were held back, since their answers would have counted
  right rewrites as failed reads." Each of the nine missed planted items
  as well (C: r-0 2, r-2 6, r-3 4, r-4 4, r-6 7, r-7 4, r-8 1, r-9 7,
  r-10 1), so `readback` would have recorded nothing from any of them.
- "92 items ... showed a paragraph about the adverse event table by
  system organ class and preferred term". 80 did; 12 (6 real, 6 planted)
  named the vital signs table by visit, the edge rendering of
  `tfl.decimals.rule` (D).

What would settle it: the two sentences reworded.

### G4. The state file gives the store of `c51f3b7` (does not block)

What is wrong: `docs/state/gen.md` says "24 calls of Sonnet subagents
recorded (1,892,344 tokens)". At `c8396a9` the store holds 33 calls of
gen-3b, 12 of them voided, 2,756,374 tokens (46 calls, 3,486,280 tokens in
all, B), and the twelve voided calls are not mentioned there.

What would settle it: the paragraph brought to the commit to be merged.

### G5. The leak check exempts more than ADR-049 decision 10 says (does not block)

What is wrong: decision 10: "A run the catalog's statements or meanings
hold is no leak, as before." `knowledge.catalog_text` now adds the
catalog's phrasings, and `knowledge.problems` the run of `CATALOG_RUNS`
(lesson 157). A task ships `standard/catalog/catalog.yaml` and
`entries/` only (`harness/task.py`), not the phrasings, so a reader learns
a phrasing only from a document or a note. 133 distinct six-word runs of
m1 and 107 of m2 are exempt only because a phrasing holds them (G); a
reading note may quote them. Against what was checked before, nothing is
lost: `leaks` finds all 109 gen-3a texts as before, and the one gen-3a
paragraph the new filter drops is the catalog's own phrasing (G). The
reason given (the catalog said those words first) is sound for the runs I
looked at, and `CATALOG_RUNS` names a run that the catalog's file held
first (G).

What would settle it: the rule as built written into ADR-049 (decision 10
amended, or a note of the base session), and read-3 and rounds told, as
decision 10 says they were told the lines.

### G6. The held-out family's canary and denial checks prove less than they say (does not block)

What is wrong: `gate3b.reader_held` checks "a reader's text that quotes
it holds canaries" by quoting every raw template text (placeholders in
braces) with nothing allowed. In a run the task's catalog files are
allowed and a reader would write the rendered text: then a quote of all
105 rendered stand-in paragraphs holds 16 canaries, and only 17 of the 105
paragraphs hold one on their own (G). The canaries are 80-character
pieces of JSON lines, and few of them lie inside one text. The denial
plant ("settings that deny 0 folders but not the store") takes away every
required root, so it would report anything; `denied` is the gate's own
test of a path under a folder, not the reader's settings; and the check
builds its own canary set instead of running `runs.kit_canaries`. For the
stand-in, which is public catalog wording, this changes nothing; for the
real held-out family of gen-3c it would.

What would settle it: a line in the report stating the limit; in gen-3c,
canaries per accepted text of the held-out family (its runs of its own,
not pieces of a JSON line), a denial plant that removes only the store
from the roots, and the check run through `kit_canaries` on a sealed and
an open kit.

### G7. The verifier's `exact` let an omission through; no planted item tests one (does not block)

What is wrong: the planted "added" items append one of two fixed
sentences (`DECOY_CONDITIONS`) at the end of a paragraph, 315 times, and
no planted item leaves part of a rule out. The verifier read as exact a
stand-in text that leaves out half of its rule:

```text
statement: A parameter is analyzed with one time point and one position per visit; vital signs data with records of two time points or two positions of one parameter in one visit are refused.
stand-in text: As set out here, time points: one per parameter and visit; data with several are refused.
its read-back: {'pick': 'one_per_visit', 'exact': True, 'by': 'g3b-s-0', 'rendering': 'probe'}
```

(p9, `bds.timepoint.handling/one_per_visit`; the text is the catalog's
`brief` phrasing behind the lead-in.) No m1 or m2 text has such an
omission (I), and the stand-in is test-only, so no exam counts it; but
ADR-049 says decision 2 "settles D5", and this read-back shows the
"nothing left out" half of `exact` is not calibrated.

What would settle it: a sentence in the report; before gen-3c reads back
the real family, planted items that leave out a clause of the rule and
conditions drawn from a wider pool and placed inside a sentence.

### G8. Small checks without a plant (does not block)

What is wrong (rule R5):

- `gate3b._documents` compares `documents.test_only` of each set's
  manifest with what it should be, with no plant; `kits.check` does not
  hold that mark at all (it is written by `documents.write` and read by
  nothing else in the repository).
- The three lines of `kits.check` on the held-out family have no test and
  no plant. The planted `families` check of `documents.problems` reports
  the same kits, so they are redundant today.
- "families used" and "units stated" of the documents check have no
  plant.

What would settle it: one plant each (for example a sealed set whose
manifest lacks `test_only`, a train kit whose `natural.json` names
h0-test, run through `kits.check`), or a line saying why none is needed.

### G9. The gate trusts the store's copy of the calls (does not block)

What is wrong: no check holds the call files to their SHA-256 in
`calls.jsonl`, a stored read-back to the answer file of its call, or a
read-back's `decoys` count to the request and answer (the check reads
`calibrated`, a field the loop wrote). Today they all agree (C: 99 files,
426 read-backs, 622 planted items found again, 0 missed). Also,
`command._families` copies the call files into `calls/` before
`Store.add_call` refuses a call ID already used, so a rerun under a used
ID overwrites the kept files of a recorded call (the same order as
gen-3a's `_natural`).

What would settle it: the store check of the gate doing what p2 does (a
few seconds), and the copy moved after `add_call`.

## What pass 2 needs

G1 settled and G2's logs; G3 to G9 answered or carried to gen-3c with a
line in the report.

Result of pass 1: NOT SIGNED. Blocking: G1, G2.
