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

Result of pass 3 (`5faa539`): SIGNED. No finding blocks; G13 and G14 do
not (section "Pass 3 (5faa539)" at the end). Pass 1's result, below, is
kept as it was written.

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

## Pass 2 (1293a70)

Reviewed: commit `1293a70` of `track/gen3`, one commit on `c8396a9`: the
author's answer to pass 1. `git diff c8396a9 1293a70` is 22 files, 2,290
lines in, 83 out: this file as pass 1 left it (468 lines, byte for byte
the text I wrote), the 9 kept files of the pilot's three calls, and 12
other files with 510 lines in. Date: 2026-12-11. The gates on `1293a70`
are queued; none of their logs exists yet (`build/gates/gen-3b/clone/` is
absent).

Result so far: NOT SIGNED. G2 alone still blocks: it waits for the gate
logs. G1 is settled. G3 to G8 are settled, or carried to gen-3c with a
line in the report; G9 is settled in part and the rest carried. Three new
findings, none blocking (G10 to G12).

### How pass 2 was done

- The rules of pass 1: no heavy command (no test suite, no gate, no kit);
  pure functions of the commit under WSL after `scripts/env.sh`; a store
  copied to a temporary folder before any probe changed it; nothing in the
  repository changed but this section, appended. New probes `p10.py` to
  `p16.py` and `p8b.py` (p8 with one more count), in my scratch folder;
  p5 and p6 of pass 1 run again on `1293a70`.
- For G1 I read two things outside the worktree, read only; pass 1 read
  nothing outside the worktree and the scratch folder:
  - the trees of `2cccbdf`, `2c4be7c` and `14c3a6d` (`git archive` into
    my scratch folder), to rebuild the pilot's requests with the code of
    the day and to read the catalog files as they were before any family
    was written;
  - the Claude Code transcript of the session that ran the loop (in
    `<user>`'s profile), since the author's count of 36 calls rests on
    it: the description of each subagent (one meta file each), the usage
    the Agent tool reported for each (tokens, tool uses, duration), and a
    search of the three pilot subagents' own transcripts for their final
    message and texts. Nothing else of it was read, and nothing of it is
    quoted here but those descriptions and numbers.

### The answers, finding by finding

G1 (blocked pass 1): settled.

p10, the calls of the store at `1293a70`:

```text
calls 49 voided 15 tokens 3670079
g3b calls 36 voided 15 tokens 2940173
call_file_problems []
files in calls/ 147 calls*3 147
calls without a message hash []
voided by {'fa0a047': 12, '07c16f7': 3}
g3b-pilot-w-m1-0 role rewrite family m1 items 13 tokens 55478 | ... request items 13 answer items 13
g3b-pilot-r-0 role read-back family None items 13 tokens 58349 | ... request items 13 answer items 13 filler 0
g3b-pilot-r-1 role read-back family None items 39 tokens 69972 | ... request items 39 answer items 39 filler 0
```

Each of the nine pilot files hashes as its call records (an assert of
p10). p11 rebuilds the pilot's requests on an empty scratch store with
the code of the commit named and compares them with the kept files:

```text
2cccbdf writer request m1 part 0/8: 13 items; bytes equal True ; dicts equal True
  propose: 13 of 13 slots ok
  g3b-pilot-r-0 vs readback_request(filler=False): 13 items; bytes equal True ; dicts equal True
  g3b-pilot-r-1 vs readback_request(filler=False): 13 items; bytes equal False ; dicts equal False
2c4be7c writer request m1 part 0/8: 13 items; bytes equal True ; dicts equal True
  propose: 13 of 13 slots ok
  g3b-pilot-r-1 vs readback_request(filler=False): 39 items; bytes equal True ; dicts equal True
  check_decoys on the answer of g3b-pilot-r-1: planted 26 missed 0
```

So the kept requests are the ones the code of the day wrote, the pilot
writer's 13 texts pass the slot check, and the second pilot read-back
caught 26 of 26 planted items (ADR-049 decision 2). That read-back's
request is the one of `2c4be7c`, not `2cccbdf` (G11).

p13 maps every subagent of the session to a call of the store by its
description and compares the tokens the Agent tool reported with
`calls.jsonl`:

```text
subagents 37 mapped to calls 36 not a call: ['Review gen-3b, pass 1']
tokens agree 31 differ [('Rewriter m1 part 0', 'g3b-w-m1-0', [], 57941), ('Rewriter m1 part 1', 'g3b-w-m1-1', [], 58663), ('Rewriter m1 part 2', 'g3b-w-m1-2', [], 57147), ('Rewriter m1 part 3', 'g3b-w-m1-3', [], 57056), ('Rewriter m2 part 0', 'g3b-w-m2-0', [], 58281)]
g3b calls of the store not among the subagents []
sum of recorded tokens of the mapped calls 2940173
```

The descriptions are: 3 pilots ("Pilot m1 rewrite of 13 templates",
"Pilot read-back of 13 paragraphs", "Pilot read-back with planted
items"), "Rewriter m1 part 0" to "3", "Rewriter m2 part 0" to "3",
"Rewriter m2 second pass", "Verifier read-back part 0" to "11",
"Verifier read-back s-0" to "s-11", and pass 1 of this review. The five
"differ" lines are writers whose tool result carries no usage record;
their task notifications in the transcript do, one under each
subagent's name: 57941, 58663, 57147, 57056 and 58281, the tokens of
`calls.jsonl`. The pilots' usage records: 55478 tokens, 2 tool uses,
13220 ms; 58349, 2, 7637 ms; 69972, 2, 16801 ms; `calls.jsonl` has the
same tokens and tool uses and 13, 8 and 17 seconds. Each pilot's message
file ("wrote 13 items", "read 13 items, 0 filler", "read 39 items, 0
filler") is in that subagent's own transcript, and so are all 13 of the
pilot writer's texts. In the repository, `git log -p 14c3a6d..1293a70 --
docs src/specfirst/gen/rewrites/calls.jsonl` names no gen-3b call ID
outside these 36.

So the loop made 36 calls, all now recorded; the 37th Agent call was
pass 1 of this review. The `void` step for a writer's call
(`command._families`, `families.void_call`) records a new call with role
`rewrite` and its family, and for a call in the store compares all three
hashes (`CALL_FILES`); `test_the_command_runs_the_loop_on_templates`
voids a writer's call `w0`. A gap in it is G10.

G2: still blocks; see the end of this section.

G3: settled. p8b counts the 92 items of the voided pass whose question
names another output than their paragraph:

```text
items whose question names another output than the paragraph: 92 picks {'(none)': 92}
  asked ('tfl-demographics',) paragraph ('tfl-ae-soc-pt',) planted False : 40
  asked ('tfl-demographics',) paragraph ('tfl-ae-soc-pt',) planted True : 40
  asked ('tfl-demographics',) paragraph ('tfl-vitals-by-visit',) planted False : 6
  asked ('tfl-demographics',) paragraph ('tfl-vitals-by-visit',) planted True : 6
```

The new sentences say this, and the missed planted items they list for
the nine held back (r-0 2, r-2 6, r-3 4, r-4 4, r-6 7, r-7 4, r-8 1, r-9
7, r-10 1) are pass 1's C. The three recorded first are r-5, r-11 and r-1
(their order in `calls.jsonl`).

G4: settled. The numbers paragraph of `docs/state/gen.md` (36 calls,
2,940,173 tokens, 15 voided: 3 by `07c16f7` and 12 by `fa0a047`; 49
calls and 3,670,079 tokens in the store; medians 0.830 and 0.638) is what
p10 and pass 1's B give.

G5: settled. p14, every paragraph of `knowledge.store_paragraphs` (the
families' runs and gen-3a's paragraphs) that a skill of the checkout
quotes (by `knowledge.leaks`, before the exemptions of
`knowledge.problems`):

```text
catalog label catalog@3 | CATALOG_RUNS versions ['catalog@3']
store paragraphs 3631 distinct 2841
knowledge.problems of the checkout: []
quoted by a skill: 188 | held by a statement or meaning: 172 | named in CATALOG_RUNS (and not a statement's): 16 | neither: 0
named and quoted 16 | named, not quoted: [] | named and also a statement's: []
quotes of named runs (run, skill pairs): 16
files of catalog@3 at 14c3a6d: 185
named files unchanged since 14c3a6d: True
  'all randomized subjects who received at': in its file at 14c3a6d: True; quoted by ['mod-populations']; held by ['knowledge/pop.safety.rule.md', 'phrasings/pop.safety.rule.yaml']
  'only exposure records with a dose': in its file at 14c3a6d: True; quoted by ['mod-treatment']; held by ['knowledge/trt.end.source.md', 'templates/trt.end.source.yaml']
  (14 more lines of the same form, each True)
```

Each of the 16 named runs is in the file it names (15 phrasings, 1
template) as that file stood at `14c3a6d`, before any family was written,
and the file has not changed since. Each is also in the reading note its
skill is rendered from, which is why the skill quotes it; four are also
in an `entries/` file. Every quoted run is exempt by a statement or
meaning (decision 10) or by name (the amendment); none by a phrasing
alone, so the 240 runs pass 1 found exempt only that way are checked
again. p5 again:

```text
gen-3a paragraphs and filler 109 kept before, dropped now 0
old leaks on a note of every gen-3a text 109 new 109
knowledge.problems of the checkout: []
```

The gen-3a paragraph that the phrasings had exempted (pass 1, E) is
checked again. p15 plants what the unit test plants, by hand on a copy of
the catalog and the skills, and one more: a note in `mod-ae-emergence`
that quotes a named run in capitals.

```text
G5 copy, untouched: []
  run of a phrasing, not named: 0 0001 appears as 0 0001
  squeezed comparison finds the moved paragraph: False
   mod-treatment: SKILL.md is not the rendering of the catalog (`specfirst run skills --write`)
   mod-treatment: quotes the paragraph '0 0001 appears as 0 0001...'
   mod-populations: SKILL.md is not the rendering of the catalog (`specfirst run skills --write`)
   mod-populations: quotes the paragraph 'partial adverse event start date will...'
   (five more runs of the same paragraph)
   mod-populations: quotes the paragraph 'A partial adverse event start date will not be completed and...'
   mod-ae-emergence: SKILL.md is not the rendering of the catalog (`specfirst run skills --write`)
  named runs under catalog@99: reported 16 of 16 ; problems 22
```

The "not the rendering" lines are the plants' own edits; the named run
quoted in capitals is not reported, as it should not be. On the
amendment's first point: `leaks` is the code of `c8396a9` (only its
docstring changed), so "the 40-character check also on words" is the
comparison pass 1 read; what is new is the plant, and the plant shows the
comparison by words finding a quote the squeezed one misses.

G6 and G7: settled for gen-3b. The report's section "Limits, carried to
gen-3c" states both limits with pass 1's numbers (17 of 105 stand-in
paragraphs with a canary of their own; the denial plant that takes every
root; the stand-in text read as exact that leaves part of its rule out;
no m1 or m2 omission) and what gen-3c needs. Where those lines live is
G12.

G8: settled in the code; its plants wait for the gate log.

- `documents.problems` (line 770) compares `documents.test_only` of
  kit.yaml with the stand-in families its paragraphs draw, counted as
  `documents.write` counts them when it writes the mark (line 417), so
  `kits.check` holds the mark under "documents, families".
  `gate3b._documents` plants a sealed set without the mark and a train
  set with it.
- `gate3b.coverage_problems` (line 586), p15, a full coverage and five
  plants of mine:

```text
G8 coverage, full: []
  plant: an alternative never stated in a sealed set -> ["sealed sets: never stated: [('ae.related.values', 'stated_list')]"]
  plant: open sets with m1 only -> ["open sets use ['m1'], not ['m1', 'm2']"]
  plant: open sets with the held-out family too -> ["open sets use ['h0-test', 'm1', 'm2'], not ['m1', 'm2']"]
  plant: sealed sets with no family -> ['sealed sets use [], not h0-test alone']
  plant: no unit -> ["units never stated: ['mod-ae-emergence', 'mod-bds-visits', ...]"]
```

- `test_the_check_of_a_kit_holds_the_held_out_phrasing_family` plants an
  open kit with one h0-test paragraph (the `kits.check` line and the mark
  line) and a sealed kit of open families. A sealed kit with h0-test and
  an open family together has no plant of its own; the planted
  `families` check of `documents.problems` reports such a kit too.

Not run by me: that unit test and the two set plants (they write kits).

G9: settled in part; the rest carried to gen-3c.

- `families.call_file_problems` (line 944), p6 on `1293a70` (the gate's
  own store check):

```text
== store: PASS (10 s)
  planted defect in a copy of calls/: the answer file of the call g3b-pilot-r-1 one byte longer: the check reports it: call g3b-pilot-r-1: answer.json is not the bytes of its hash
  planted defect in a copy of calls/: the final message of the call rewrite-1 taken away: the check reports it: call rewrite-1: no message.txt
  voided calls: 0 read-backs recorded from them
  calls/: the request, answer and final message of each of the 49 calls, held to the SHA-256 it records; 0 problems
== loop: PASS (2 s)
== likeness: PASS (1 s)
== held_out: PASS (3 s)
```

  and p15, my plants on a copy of the store (besides the gate's two: a
  call record without its request hash, the request files of two calls
  swapped, a file of no call):

```text
   call rewrite-1: no message.txt
   call catalog-2c-rewrite-2: no request_sha256 recorded
   call std-2c2-readback-1: request.json is not the bytes of its hash
   call std-2c2-rewrite-2: request.json is not the bytes of its hash
   call g3b-pilot-r-1: answer.json is not the bytes of its hash
   calls/g3b-x-0.answer.json: a file of no call of the store
```

- The used-ID refusal (`command.py` lines 386 and 521, before any file is
  written). p16, on a copy of the store named by `SPECFIRST_REWRITES`:

```text
natural readback --call rewrite-1 -> 1 | ['the call rewrite-1 is in the store already: nothing is written'] | store unchanged: True
natural propose --family m2 --call g3b-w-m1-0 -> 1 | ['the call g3b-w-m1-0 is in the store already: nothing is written'] | store unchanged: True
natural readback --templates --call g3b-s-0 -> 1 | ['the call g3b-s-0 is in the store already: nothing is written'] | store unchanged: True
```

  gen-3a's `propose` needs `--kits` before it reaches the refusal, so I
  did not probe it; its lines are those of gen-3a's `readback`. The unit
  test plants the refusal of `_families propose` only; the other three
  branches are the same three lines.
- Not done: the stored read-backs rebuilt from their calls' answers, and
  the planted items counted again; the report carries it to gen-3c. It
  holds today: `families/*.jsonl` and the files of the 46 earlier calls
  did not change since `c8396a9`, so pass 1's C stands (426 read-backs
  equal their answers; 622 planted items found again, 0 missed). With the
  files held to their hashes, the answers the gate trusts are the calls'
  own; the read-backs copied from them are not checked yet.

Nothing else broken that I could see without the gate: ruff (0.17.4, the
project's rules) passes on the seven changed Python files; every changed
file is ASCII and LF and names no user folder; `PLAN.md`, `standard/` and
`env/` are untouched; the four light checks of the gate pass (p6 above).

### New findings

#### G10. Voiding a writer's call leaves its texts in force (does not block)

File: `src/specfirst/gen/natural_families.py`, `void_call` (line 919) and
`voided_problems` (line 966).

What is wrong: `void` now takes a writer's call. For a call in the store
it only sets the mark; a text that call wrote stays accepted, since
`voided_problems` looks at read-backs only and no check looks at the
attempts `by` a voided call. p15, on a copy of the store:

```text
G1/void:  call g3b-w-m1-0: in the store already, now voided by test: plant
  accepted m1 texts written by the voided call: 24
  voided_problems: []
  store_problems: {'m1': 0, 'm2': 0, 'h0-test': 0}
```

No such call exists today (the pilot's texts never reached the store), so
nothing counts wrongly now.

What would settle it: `void_call` refusing a writer's call that has
attempts in the store, or `voided_problems` reporting an attempt by a
voided call, with a plant.

#### G11. The pilot's second read-back is said to be on the requests of `2cccbdf` (does not block)

File: `docs/reports/gen-3b.md` line 46 (the pilot row); the reason of the
three pilot calls in `calls.jsonl` (lines 47 to 49).

What is wrong: p11: the request of `g3b-pilot-r-1` is the one the code of
`2c4be7c` writes, byte for byte (39 items, 26 of them planted), not that
of `2cccbdf` (13 items, none planted). The session names it "Pilot
read-back with planted items". The reason in `calls.jsonl` can stay (the
store is append only); the report can say it right.

What would settle it: the pilot row reworded, for example "on the
requests of `2cccbdf` (the writer, r-0) and `2c4be7c` (r-1, with planted
items)".

#### G12. The limits carried to gen-3c are in the report only (does not block)

File: `docs/state/gen.md` line 624 ("Next: gen-3c").

What is wrong: CLAUDE.md makes `docs/state/<track>.md` the handover. Its
paragraph on gen-3c names the real held-out family but not the three
limits the report carries to gen-3c (canaries per text and a denial plant
that removes only the store, G6; planted omissions, G7; the read-backs
rebuilt from the answers, G9). A gen-3c session that starts from the state
would not see them.

What would settle it: one line in that paragraph that names the report's
section "Limits, carried to gen-3c".

### What is still needed to sign

G2 alone blocks. To sign I need:

1. `build/gates/gen-3b/clone/gate.log` on the commit to be merged
   (`1293a70`, or a later commit whose diff is only the answers to G10 to
   G12), ending `GATE gen-3b: PASS`, with:
   - the unit tests and lint passing, among them
     `test_a_note_that_quotes_a_run_of_a_phrasing_not_named_is_a_leak`,
     `test_the_command_runs_the_loop_on_templates`,
     `test_the_leak_check_compares_words_and_its_catalog_runs_stand_in_their_files`
     and `test_the_check_of_a_kit_holds_the_held_out_phrasing_family`;
   - the documents check on the 26 sets with 0 problems, and each of its
     nine set plants and four coverage plants "reports";
   - the store check with its two `calls/` plants "reports" and 49 calls,
     0 problems;
   - gate3's checks on the ten kits written from the families, with their
     plants.
2. The logs of the other gates on the same commit, each PASS: gen-3a,
   gen-2a, gen-2b, read-1a, read-2b (its "not current" lines are no
   failure, ADR-031) and read-2c.
3. read-2a, which item 2 leaves out. Its kept dry run still binds
   `"generator": "read-2b.1"` (`src/specfirst/harness/kept/R-task-65d0aae26078/binding.json`,
   `kit.generator`), the GENERATOR of `14c3a6d`. GENERATOR is now
   `gen-1b.1`, and CLAUDE.md asks that the dry run be made again after
   such a change; the state lists it as open and pre-approved. Needed:
   the dry run made again and read-2a's gate log on it, as pass 1's G2
   asked.
4. The report's Verdict filled in from those logs, with their commands and
   output (R8).

G10 to G12 do not block; carried with a line in the report, they would
not keep me from signing.

Result of pass 2 so far: NOT SIGNED (waiting for the gate logs). Blocking: G2.

## Pass 3 (5faa539)

Reviewed: branch `track/gen3` at `5faa539` (pushed). Since pass 2
(`1293a70`) gen-3b's own commits are `3cf7a5e` (the answers to G10 to G12,
and pass 2 of this file, committed as I wrote it: 374 lines added, none
changed), `a65aa76` (read-2a's kept dry run made again), `d2c2b15` (the
change in `harness/gate2b.py` and its test) and `5faa539` (the logs and
the Verdict, documents only); `bb67d83` and `e79aa35` merge `main`
(`40d4b1d`; `c3ecbfc`). Date: 2026-12-12.

Result of pass 3: SIGNED. The logs settle G2; G10 to G12 are settled. Two
new findings, neither blocking (G13, G14), and a note for the next merge
of `main`.

### How pass 3 was done

- Read: the report's Verdict, its sections "The merges of main, the
  remake, and a change in read's gate" and "Review pass 2, and what
  changed", and its remake paragraph; gen-3b's log in full; of the eight
  other logs the header, the check and plant lines, the unit suite, the
  summary, and the checks named below; `build/gates/gen-3b/clean-clone.log`
  of the checkout; the diffs of `3cf7a5e`, `a65aa76` (`binding.json`,
  `run.json`) and `d2c2b15`.
- Ran: Windows git (diffs, `cmp` of each copied log with the checkout's
  `build/gates/<gate>/gate.log`); under WSL after `scripts/env.sh`:
  `specfirst unit current` on the kept run, ruff on the two files of
  `d2c2b15` and `python -m specfirst.lessons`. I queued
  `tests/unit/test_gate2b.py` under `python -m specfirst.resources hold
  review-gen3b`, once as committed and once with `e79aa35`'s `gate2b.py`
  in its place (a copy in my scratch folder), and withdrew it with
  `python -m specfirst.resources cancel review-gen3b` after about 20
  minutes: all four slots were held by long `make test` runs of other
  checkouts (one taken at 12:02 UTC). V rests on the diff and the logs
  instead. No gate, build, kit or `make test`; no model; nothing spent.
  Nothing outside the worktree and my scratch folder was read in this
  pass.

### What I ran, with the key output

Q. The logs in `docs/reports/` against their sources and the Verdict's
table. Each header names its commit and "(clean)"; the end times are the
logs' file times in UTC; the time of the checks is the sum of the summary
lines:

```text
$ cmp build/gates/gen-3b/clone/gate.log docs/reports/gen-3b.gate.log
(no output: the same bytes)
$ for g in gen-3a gen-2a gen-2b read-2a read-1a read-2b read-2c; do cmp build/gates/$g/gate.log docs/reports/gen-3b.$g.gate.log ...
gen-3a: SAME, mtime UTC 12-11 10:37, checks time 6013 s
gen-2a: SAME, mtime UTC 12-11 12:41, checks time 7281 s
gen-2b: SAME, mtime UTC 12-11 15:56, checks time 7139 s
read-2a: SAME, mtime UTC 12-11 19:34, checks time 7035 s
read-1a: SAME, mtime UTC 12-11 23:45, checks time 10609 s
read-2b: SAME, mtime UTC 12-12 10:29, checks time 5942 s
read-2c: SAME, mtime UTC 12-12 11:43, checks time 6187 s
$ head -1, the unit suite line, the count of checks and the GATE line of each log
gen-3b         3cf7a5ecff57... (clean)  2456 passed, 96 deselected  20  GATE gen-3b: PASS
gen-3a         bb67d83a43cd... (clean)  2463 passed, 96 deselected  15  GATE gen-3a: PASS
gen-2a         a65aa76a8621... (clean)  2463 passed, 96 deselected  13  GATE gen-2a: PASS
gen-2b         a65aa76a8621... (clean)  2463 passed, 96 deselected  13  GATE gen-2b: PASS
read-2a        e79aa3526ba6... (clean)  2768 passed, 96 deselected  19  GATE read-2a: PASS
read-1a        e79aa3526ba6... (clean)  2768 passed, 96 deselected  14  GATE read-1a: PASS
read-2b        e79aa3526ba6... (clean)  2768 passed, 96 deselected  15  GATE read-2b: FAIL (-- FAIL person inputs)
read-2b        d2c2b15838cd... (clean)  2771 passed, 96 deselected  15  GATE read-2b: PASS
read-2c        d2c2b15838cd... (clean)  2771 passed, 96 deselected  18  GATE read-2c: PASS
```

The clean clone of gen-3b's gate (its `clean-clone.log`) cloned the
repository, checked out `3cf7a5ecff57...` detached, and copied the clone's
log back; the copy ended 01:41 local time, 06:41 UTC. Its checks sum to
1488 s; the failed read-2b log's to 7329 s. Every number of the Verdict's
first table is one of these, but the end time of read-2b on `e79aa35`,
whose log in `build/gates/read-2b/` the run on `d2c2b15` replaced. No log has a CR or a byte outside ASCII. The
`make test` lines of the second table are not in a committed log, but the
unit-suite check of a gate log on the same commit gives the same count
(2463 on `bb67d83`, 2768 on `e79aa35`, 2771 on `d2c2b15`).

R. gen-3b's log (`3cf7a5e`): 20 checks of 20 pass; no line says MISSES or
NOT FOUND; every plant line reports its defect:

```text
store: 17 plants reported (the 14 of pass 1, G10's "the call that wrote an
       accepted rewrite voided", the two of calls/)
m1: 105 of 105 templates accepted, ... 105 attempts; 0 problems
m2: 105 of 105 templates accepted, ... 110 attempts; 0 problems
h0-test (test-only stand-in): 105 of 105 templates accepted, 105 of them a phrasing of the catalog; 105 attempts; 0 problems
filler: 10 paragraphs read back as stating nothing; 0 problems
49 model calls in the store; 12 read-backs of templates that count, 622 planted items in them, 0 missed ...; 15 voided
voided calls: 0 texts or read-backs left by them in the store
calls/: the request, answer and final message of each of the 49 calls, held to the SHA-256 it records; 0 problems
loop: 2 bad rewrites "not accepted and not sent to the verifier: yes"; a request of a model for the stand-in h0-test: refused
documents: 9 set plants and 4 coverage plants reported, among them
  planted defect in set 1 (sealed): a set in the stand-in whose kit.yaml does not mark it test-only: the check reports it: ...
  planted defect in set 1 (train): a set in the open families marked test-only: the check reports it: ...
  26 set lines "63 of 63 decisions recovered ... 0 problems" (10 train, dev or test full, 4 standard, 2 ask, 10 sealed full in h0-test alone)
  open sets: 105 of 105 alternatives stated; families used: m1, m2
  sealed sets: 105 of 105 alternatives stated; families used: h0-test
  units stated: 9 of 9
likeness: 1 plant reported; m1 0.8295, m2 0.6377, h0-test 0.8258; bound for m2 0.75
held out: 3 plants reported; "the reader is denied families/h0-test.jsonl (2 folders denied in every run)"
kits to summary (gate3 on the 10 kits of the gate seed, generator gen-1b.1): 17 plants reported and the bad
       rewrite not accepted, every check PASS
```

S. The kits of the gate seed across the commits. Every log that writes
them prints each kit's `kit.yaml` hash; `kit.yaml` lists the SHA-256 of
every other file of the kit (`kits.all_files`):

```text
gen-3b.gate.log (3cf7a5e)          10 kit lines, digest 0ea9af44
gen-3b.gen-3a.gate.log (bb67d83)   10 kit lines, digest 0ea9af44
gen-3b.read-1a.gate.log (e79aa35)  10 kit lines, digest 0ea9af44
gen-3b.read-2c.gate.log (d2c2b15)  10 kit lines, digest 0ea9af44
kit 4 (sfrrl2uh), kit.yaml 673a5438a42a7834 in those four and in read-2a's log (e79aa35);
the kept run's run.json: kit_yaml_sha256 673a5438a42a7834...
```

(the digest is an md5 of the sorted lines "<kit id> <kit.yaml hash>" of a
log). So the ten kits are the same files on `3cf7a5e`, `bb67d83`,
`e79aa35` and `d2c2b15`, and kit 4 is the kit the kept run read. This
holds the report's compare of kit 4 at `bb67d83` and at the merge (133
files the same byte for byte), which I did not run again.

T. The diffs of the report's section on the merges, run again, and what
changed after gen-3b's gate under what its checks read:

```text
$ git diff --stat bb67d83...8facc96 -- src/specfirst/gen tests/unit/test_gen*
$ git diff --stat e79aa35^1...e79aa35^2 -- src/specfirst/gen tests/unit/test_gen*
 src/specfirst/gen/separate.py | 5 +++--
$ git diff --stat 8facc96 a9f80b1 -- src/specfirst/gen tests/unit/test_gen* src/specfirst/harness
$ git diff --stat e79aa35 d2c2b15
 src/specfirst/harness/gate2b.py |  5 ++++-
 tests/unit/test_gate2b.py       | 44 +++++++++++++++++++++++++++++++++++++++++
 2 files changed, 48 insertions(+), 1 deletion(-)
$ git diff --stat 3cf7a5e bb67d83 -- src/specfirst/gen
 src/specfirst/gen/gate.py    | 5 ++++-     (core_workers: the processors of the slot)
 src/specfirst/gen/natural.py | 2 +-        (a lesson number in a docstring)
$ git diff --stat bb67d83 d2c2b15 -- src/specfirst/gen
 src/specfirst/gen/natural.py  | 2 +-       (the lesson number again)
 src/specfirst/gen/separate.py | 5 +++--    (pilot_matrix, the features of the root's kit)
$ git diff --stat 3cf7a5e d2c2b15 -- src/specfirst/gen/rewrites src/specfirst/harness/canary.py src/specfirst/harness/knowledge.py src/specfirst/harness/task.py tests/unit/test_gen*
 tests/unit/test_gen_gate.py | 8 ++++++++
$ git diff --stat d2c2b15 5faa539 -- . ":!docs"
(no output)
```

The first and third print nothing, as the report says. `runs.py` changed
on `main`'s side (read-3a), but not `store_prose` or `required_roots`,
the two functions `gate3b.held_out` calls; `pilot_matrix` is called only
by `specfirst gen separate`.

U. The kept run, the fix's files, the lessons:

```text
$ specfirst unit current src/specfirst/harness/kept/R-task-6cf99148646a
run R-task-6cf99148646a: mod-ae-emergence: current
run R-task-6cf99148646a: mod-populations: current
run R-task-6cf99148646a: mod-treatment: current
run R-task-6cf99148646a: tfl-ae-summary: current
run R-task-6cf99148646a: core: current
run R-task-6cf99148646a: machine: not current (older code)
$ ruff check src/specfirst/harness/gate2b.py tests/unit/test_gate2b.py
All checks passed!
$ python -m specfirst.lessons --against origin/main
lessons: lesson 180 is on origin/main already (found in read-3a); renumber to 183
lessons: lesson 181 is on origin/main already (found in read-3a); renumber to 184
lessons: lesson 182 is on origin/main already (found in read-3a); renumber to 185
```

`binding.json` of the new kept run names `"generator": "gen-1b.1"`;
`run.json` holds the budget `{'seconds': 2700, 'turns': 100, 'usd': 5.0}`
and the cost USD 0.737975 (CLI 0.7379754), 22 turns, 78.1 s. The old run
`R-task-65d0aae26078` is gone from `kept/`.

V. The test of the change in `gate2b.py`, from the diff (not run, see
above). `_check` stubs the kit (`gate._kit`, `read_manifest` with only
`id` and `generator`), its own check (`genkits.check`: no problem), the
person files and `_person_problems` (one line that holds the words every
plant looks for), so that the return line alone decides:

```text
kit of             old line: startswith("read-2b")   new line: == genkits.GENERATOR   the test asks
gen-1b.1 (GENERATOR)   False -> test FAILS             True -> passes                  passed
read-2b.1              True  -> test FAILS             False -> passes                 not passed
std-2c2.1              False -> test passes            False -> passes                 not passed
```

So before the fix two of the three tests fail and one passes, the
report's `2 failed, 1 passed`; after it all three pass. The unit suite of
read-2b's and read-2c's logs on `d2c2b15` counts 2771 passed, three more
than the 2768 of `e79aa35`, with no failure; those three are this file's.

### The items of "What is still needed to sign"

1. gen-3b's log: there, on `3cf7a5e`, ending `GATE gen-3b: PASS`, with
   what pass 2 listed: the unit suite (2456 passed) and lint; the
   documents check on the 26 sets with 0 problems and its nine set plants
   and four coverage plants reported; the store check with its two
   `calls/` plants reported and 49 calls, 0 problems; gate3's checks on
   the ten kits with their plants (R). `3cf7a5e` is `1293a70` with the
   answers to G10 to G12 only, which pass 2 allowed. It is not the commit
   that will be merged: two merges of `main` and `d2c2b15` came after it.
   I weighed that (point 5 of the author's message) and find it enough:
   - the ten kits that gate3's checks read are the same files on the four
     commits (S);
   - after `3cf7a5e` the generator changed in `core_workers` (how many
     CORE workers a slot runs; gen-3b's checks run no CORE), a docstring,
     and `pilot_matrix` (not on the path of a kit) (T);
   - what gen-3b's checks read in the harness (`knowledge`, `canary`,
     `task`, `runs.store_prose`, `runs.required_roots`) and the store did
     not change (T);
   - the unit suite on `d2c2b15` passed, 2771 (Q), and it holds gen-3b's
     own tests, among them gate3b's store, loop, documents, likeness and
     held-out checks run on a full store of the test
     (`test_the_checks_of_the_gate_gen_3b_on_a_full_store`) and the G10
     plants;
   - gen-3a, whose checks write kits from the families, passed on
     `bb67d83`, after the first merge.
   Settled.
2. The other gates: gen-3a, gen-2a, gen-2b, read-1a, read-2b and read-2c
   each PASS (Q). Pass 2 asked for them "on the same commit"; they ran on
   `bb67d83`, `a65aa76`, `e79aa35` and `d2c2b15` by the base session's
   plan. `a65aa76` is `bb67d83` and the kept run only; `e79aa35` adds
   `main`'s side, whose only change in `src/specfirst/gen` is
   `pilot_matrix`; `d2c2b15` adds the two files of the fix, which only
   read-2b and the unit suite read, and both ran again on it. read-2b's
   kept-run lines on `d2c2b15` are as ADR-031 asks: units and core
   current, the machine "not current (older code)", reported and not
   failed (catalog-4a changed the machine after the run was made on
   `bb67d83`; U gives the same today). Enough. Settled.
3. read-2a: the kept dry run made again on `bb67d83` (`a65aa76`),
   `R-task-6cf99148646a` for generator `gen-1b.1` (U), USD 0.7380 under a
   cap of USD 5 set in the run; read-2a's log on `e79aa35` checks it in
   "arm R, kept dry run" ("a task that agrees with the task it read on
   every bound part, within budget, valid output files that are the run's
   own, canary scan clean ...: yes"; provenance `replayed
   R-task-6cf99148646a`; 22 of 23 values, 21 of 21 cells on the visible
   data and on the twin), PASS. Settled.
4. The Verdict: filled in, with the commands and a table that quotes the
   logs right (Q), and the logs committed beside the report (R8).
   Settled.

G10 to G12 (pass 2): settled. G10: `void_call` refuses a call that left a
text or a read-back in the store (`left_by`), and `voided_problems`
reports both kinds; the unit test plants a reader and a writer (each
refused, then marked by hand and reported), and the gate plants the
writer of an accepted rewrite ("m1 0590a332a6e32960 attempt 1: a text
written by the voided call g3b-w-m1-0", R); "voided calls: 0 texts or
read-backs left by them in the store" shows that the fifteen voided calls
left nothing. G11: the pilot row names `2cccbdf` (the writer, r-0) and
`2c4be7c` (r-1, with planted items). G12: the paragraph on gen-3c in
`docs/state/gen.md` names the three limits and the report's section.

### The change in read's file

`d2c2b15` changes `src/specfirst/harness/gate2b.py`, a file of the read
track, not of gen-3b: the last line of `person_inputs`, the check "person
inputs" of the gate read-2b, held kit 4 to a generator whose name starts
with `read-2b` (`manifest["generator"].startswith("read-2b")`), and now
holds it to the generator of the checkout (`manifest["generator"] ==
genkits.GENERATOR`), with a comment that says why. The reason: gen-3b's
bump of GENERATOR to `gen-1b.1` (ADR-048 decision 8, ADR-049) made every
kit fail that check, although on `e79aa35` every person input was in
place, the kit's own check found no problem and 8 of 8 plants were found
(the failed log, lines 130 to 143); the gate failed in that check alone.
Kit 4 is written by the checkout in the gate, so the new line asks that it
come from the generator that writes inputs/person/ now; it fails a stale
kit as the old line failed a kit older than read-2b. The base session
approved the change for the owner; read-3 had not touched the file, and
`git diff --stat HEAD...origin/main -- src/specfirst/harness/gate2b.py
tests/unit/test_gate2b.py` prints nothing today (`origin/main` as last
fetched, `7d59929`). The new `tests/unit/test_gate2b.py` plants it
three ways (a kit of GENERATOR
passes; kits of `read-2b.1` and of `std-2c2.1` fail), with the kit's own
check and the eight plants stubbed so that the generator alone decides;
with the old line the first two of its three tests fail (V).

### New findings

#### G13. A kit of another generator fails "person inputs" without a line that says so (does not block)

File: `src/specfirst/harness/gate2b.py`, the return of `person_inputs`
(line 317); read's file.

What is wrong: the generator is a condition of the check's result and of
nothing it prints. On `e79aa35` the log shows the kit's generator, "the
check of the generator on the kit: no problem", eight plants "found", and
then `-- FAIL person inputs`, with no line naming the cause (lines 130 to
143 of `gen-3b.read-2b.e79aa35.gate.log`); finding it took the code. The
fix keeps the silent condition.

What would settle it: a line such as "kit 4 is of generator X, the
checkout writes Y", for read's track or the base session to take; not
gen-3b's to change further.

#### G14. The report says every unit hash of the kept run is current (does not block)

File: `docs/reports/gen-3b.md`, the remake paragraph (lines 86 to 94).

What is wrong: "`specfirst run check` passes and every unit hash is
current" held on `bb67d83`, where the run was made; on `e79aa35` and
after, the machine is "not current (older code)" (U; the Verdict's row of
read-2b on `d2c2b15` says so).

What would settle it: "(on `bb67d83`)" after the sentence, or a pointer to
the Verdict.

### For the next merge of `main` (not findings)

- Lessons 180 to 182 become 183 to 185 (U), with their citations:
  `src/specfirst/gen/natural.py` line 143 and `docs/reports/gen-3b.md`
  lines 82, 83 and 230.
- `main` (`7d59929`) changes `harness/canary.py` (how a scan reads a
  transcript and a workspace) and `harness/runs.py`, not `canary.build`,
  `runs.store_prose` or `runs.required_roots`, which gen-3b's checks call.
  `make test` on that merge holds gen-3b's unit tests; read-2a's canary
  scan reads the kept run, so I would add read-2a to the gates the base
  session names then.
- `docs/state/gen.md`, "Open (for the merge of gen-3b)", still lists the
  remake and the gates as open; the commit after this signature, which
  adds gen-3b to CHANGELOG's "Gates passed", is where the author plans to
  bring it up to date.

Result of pass 3: SIGNED.
