---
name: edit-decision
description: Change one decision of a compiled specfirst study when a person says, in plain words, what should be different in the analysis or the tables (for example "end the treatment-emergent window 30 days after the last dose", "two age groups", "add a Total column"). Finds the decision in the catalog, shows the edit as an old and a new standard-form statement, then runs `specfirst edit`, which logs the change with its reason, rebuilds what the graph reaches and writes the Changes view.
---

# edit-decision

You change a decision record. You never edit a spec, a dataset, a result or
a table: compile, rebuild and diff are scripts (PLAN.md section 7.6). A
wrong edit shows as a wrong statement before anything is built, and as an
unexpected set of changed cells after.

Run every command under WSL, from the checkout, after `. scripts/env.sh`.
`<study>` is `cdiscpilot01`, `sep01` or the folder of a generated kit.

Over catalog@4 (the default pair from catalog-4d) a decision that nobody with
a role of the catalog has confirmed is proposed, and so is every value an
edit sets: `specfirst edit` refuses to show or build it without
`--allow-proposed`, and each table it builds then ends with the footnote
"Unconfirmed decisions (N): ..." (ADR-030, decision 1). The commands below
pass the flag. Tell the person that the tables rest on unconfirmed decisions.

## Steps

1. Find the decision. Print the study's vector in standard form and look for
   the statement the person is talking about:

   ```bash
   specfirst edit <study> --list
   ```

   Then print the alternatives of that entry, with their slots and an
   example statement each:

   ```bash
   specfirst edit <study> --list ae.teae.end
   ```

   If two entries could be meant, ask the person which one. Do not guess.

2. Show the edit as two statements, old and new, and build nothing yet:

   ```bash
   specfirst edit <study> --allow-proposed --set ae.teae.end mod-ae-emergence '{"rule": "last_dose_plus_days", "days": 30}' --show
   ```

   Read both statements back to the person. Go on only when the new
   statement says what they asked for.

3. Make the edit, with the person's reason in their words:

   ```bash
   specfirst edit <study> --allow-proposed --set ae.teae.end mod-ae-emergence '{"rule": "last_dose_plus_days", "days": 30}' --reason "SAP amendment 2, section 9.2" --full
   ```

   `--full` also builds the edited vector in full: it is the only check that
   the rebuild missed nothing. Leave it out only when the person says so.

4. Report from the command's output, not from memory:
   - the line `sound:`: whether every changed cell was predicted;
   - the changed cells, before and after. A cell is a place in the table
     (row number, column number). When a line says `(before: [row |
     column])`, another row or column stood at that place before the edit:
     the text before belongs to it, not to the row the cell has now. The
     line `changed:` counts such cells apart ("51 at a place another row
     or column held before"). Say which rows went and which came, not
     "this row changed", and do not give the count of changed cells as a
     count of numbers that changed;
   - the line `surplus:`: cells the decision reaches that did not change.
     Say that unchanged is a fact about these data, not about the rule;
   - the page: `build/edit/<study>/index.html` (Decisions and Changes).

   If the command ends with `edit: FAIL`, say so and show the lines that
   start with `problem:`. Do not edit again to make it pass.

## When no alternative fits

Step 2 then prints `no catalog alternative fits` and why. Do not pick the
nearest alternative. Tell the person that the catalog cannot say this yet,
and agree on one sentence that states the rule.

Write the rule as a fragment: a YAML file in the form of the entry's
template in the catalog (`standard/catalog@4/templates/<entry>.yaml` shows
the columns an alternative of that entry writes; scripts/edit_demo.fragment.yaml
is an example). Then make the custom edit:

```bash
specfirst edit <study> --allow-proposed --set ae.teae.end mod-ae-emergence '{"rule": "end_of_study"}' --statement "Treatment emergence ends at the end of the study." --fragment my-fragment.yaml --reason "the person's reason"
```

The edit is flagged as `custom:<slug>`, logged, and files a proposal under
`build/edit/<study>/proposals/`, with the fragment kept beside it. Tell the
person plainly: it is not built, no table changes, and nobody has checked
the fragment. Opening an issue for the proposal is the owner's act: show
them the two files.

## Rules

- One decision per edit, each with its reason. Never write to
  `decisions.log.jsonl`, the diffs or the page by hand: the next edit checks
  the log and refuses a folder whose log was changed.
- Never undo an edit by deleting a log line. Make a new edit back to the old
  value, with the reason.
- The value is JSON with the alternative's `rule` and every slot the listing
  names. A missing or extra slot is not a catalog value.
