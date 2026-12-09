"""real-6 on pharmaverse-generic (ADR-042): the check fails on planted defects (rule R5).

The gate real-6 runs the check itself (`specfirst reproduce pharmaverse-generic`): every
difference between our ADSL, ADAE and ADVS and pharmaverseadam's is explained by an entry
of gold/exceptions.yaml whose proof holds, and every gold record cites the lines of the
template it follows. Here each defect is planted in the records, the exceptions or the
reference, and the check must name it:

- P1-value: ae.teae.end at 7 days where the template has 30 (ad_adae.R, end_window = 30):
  TRTEMFL changes in records no entry explains. Its control, the kit's own vector, passes.
- P2-cell: one cell of the reference changed (SAFFL of the first subject): an unexplained
  difference of ADSL.SAFFL in one cell.
- P3-entry: an entry for a variable that does not differ (ADSL.SEX): it explains nothing.
- P4-wide: the conditions of a `cells` proof of the kit dropped: the entry selects cells
  that are equal.
- P5-quote: a quote of a record changed by one word: it is not in its lines.
- P6-anchor: a citation moved to the lines above: its quote is not in them.
- P7-unanswered: the record of ae.teae.end removed: the build leaves ADAE.TRTEMFL out, and
  it waits for a decision that applies.
- P8-relabel: the relabel of a variable of the kit made to give two values one label.
- P9-input: the explanation of ADAE.TRTEMFL (a start date with a year only) replaced by
  an `input` proof from admiral's ADSL (SAFFL): the reference's cells are not that
  input's. The kit itself has no input difference: on no row of ADAE or ADVS does
  admiral's ADSL give a variable of ADSL another value (its SAFFL differs for the 52 screen
  failures, who have no such row).
- P10-ours: our ASEQ of ADVS emptied: the cells its entry explains hold other values than
  the entry pins (review F3).
- P11-loop: the entry of the start dates with a year only replaced by entries that follow
  each other (ASTDT follows TRTEMFL, the others ASTDT): a loop grounds nothing (review F1).
- P12-equal: our AVISITN of three WEEK 4 records set to 4, the number the map gives Week 2:
  the cells are equal and the map does not hold on them (review F2).

These tests need `specfirst fetch` and R, and carry the marker `evidence`. Without the
cache they are skipped, except under SPECFIRST_STRICT=1 (a gate), where they fail.
"""

from __future__ import annotations

import copy
import dataclasses
import os
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pytest

from specfirst import kit as kits
from specfirst import reproduce as rp
from specfirst.paths import repo_root

pytestmark = pytest.mark.evidence
KIT = "pharmaverse-generic"


@dataclass
class Pv:
    root: Path
    kit: kits.Kit
    folder: Path
    sdtm: dict
    reference: dict
    records: list[dict]
    entries: list[rp.Entry]
    machine: object
    outcome: rp.Outcome

    def check(self, records=None, entries=None, reference=None) -> rp.Outcome:
        made = rp.check(self.root, self.kit, self.folder, self.sdtm,
                        reference or self.reference, entries or self.entries,
                        records or self.records, self.machine)
        for line in rp.report_lines(made):
            if not line.startswith("  equal:"):
                print(f"  {line}")
        return made

    def explain(self, entries) -> rp.Explanation:
        """The kit's differences against other entries, without a new build."""
        return rp.explain(self.outcome.diffs, entries, {**self.sdtm, **self.reference})

    def entry(self, dataset: str, kind: str) -> rp.Entry:
        return next(e for e in self.entries if e.dataset == dataset and e.kind == kind)


@pytest.fixture(scope="session")
def pv(tmp_path_factory) -> Pv:
    from specfirst.score import candidate

    root = repo_root()
    kit = rp.load(root, KIT)
    folder = tmp_path_factory.mktemp("pv") / "kit"
    problems = kits.assemble(root, kit, folder)
    if problems:
        message = f"{KIT} does not assemble: {problems[0]}; run `specfirst fetch`"
        if os.environ.get("SPECFIRST_STRICT") == "1":
            pytest.fail(message)
        pytest.skip(message)
    work = folder.parent / "work"
    sdtm = rp.read_folder(root, kit, kit.sdtm, work, folder)
    reference = rp.read_folder(root, kit, kit.reference, work, folder)
    records = rp.records(root, kit)
    entries = rp.load_exceptions(folder / kit.exceptions)
    machine = candidate.Machine(root, datasets=kit.compile, pair=kit.standard)
    made = Pv(root, kit, folder, sdtm, reference, records, entries, machine, None)
    made.outcome = made.check()
    assert made.outcome.ok, "the kit itself does not pass"
    return made


def with_value(records: list[dict], entry: str, value: dict | None) -> list[dict]:
    found = copy.deepcopy(records)
    record = next(r for r in found if r["id"] == entry)
    if value is None:
        found.remove(record)
    else:
        record["value"] = value
    return found


def p1_value(pv: Pv) -> None:
    planted = with_value(pv.records, "ae.teae.end", {"rule": "last_dose_plus_days", "days": 7})
    made = pv.check(records=planted)
    assert not made.ok
    said = " ".join(made.explanation.problems)
    assert "ADAE.TRTEMFL" in said or "adam.ADAE" in said
    # The statement no longer renders the value: the record check names it too.
    assert any("ae.teae.end" in problem for problem in made.record_problems)


def p2_cell(pv: Pv) -> None:
    adsl = pv.reference["adsl"]
    flags = adsl.column("SAFFL").to_pylist()
    flags[0] = "N" if flags[0] == "Y" else "Y"
    planted = adsl.set_column(adsl.column_names.index("SAFFL"),
                              adsl.schema.field("SAFFL"), pa.array(flags, pa.string()))
    made = pv.check(reference={**pv.reference, "adsl": planted})
    assert not made.ok
    assert [line for line in made.explanation.unexplained if line.startswith("ADSL.SAFFL")] \
        == [f"ADSL.SAFFL: 1 of {made.diffs['ADSL'].matched} cells differ: "
            f"('{adsl.column('USUBJID')[0].as_py()}',)"]


def p3_entry(pv: Pv) -> None:
    extra = rp.Entry("ADSL", "SEX", "reference", "form", {"kind": "blank"}, None, (),
                     "adam.ADSL[planted]")
    made = pv.explain([*pv.entries, extra])
    assert made.problems == ["adam.ADSL[planted]: SEX does not differ: the entry explains "
                             "nothing"]


def p4_wide(pv: Pv) -> None:
    entry = pv.entry("ADVS", "cells")
    wide = dataclasses.replace(entry, proof={**entry.proof, "where": []})
    made = pv.explain([wide if e is entry else e for e in pv.entries])
    assert any(problem.startswith(f"{entry.where}: ") and "selected cells are equal" in problem
               for problem in made.problems), made.problems


def p5_quote(pv: Pv) -> None:
    planted = copy.deepcopy(pv.records)
    record = next(r for r in planted if r["id"] == "trt.planned.source")
    record["citations"][0]["quote"] = "TRT01P = ACTARM"
    found = rp.record_problems(pv.root, pv.kit, planted, pv.folder)
    assert found == ["trt.planned.source (mod-treatment): the quote 'TRT01P = ACTARM' is "
                     "not in ad-adsl L102"]


def p6_anchor(pv: Pv) -> None:
    planted = copy.deepcopy(pv.records)
    record = next(r for r in planted if r["id"] == "ae.teae.end")
    record["citations"][1]["anchor"] = "L143-L147"
    found = rp.record_problems(pv.root, pv.kit, planted, pv.folder)
    assert found == ["ae.teae.end (mod-ae-emergence): the quote 'end_window = 30' is not in "
                     "ad-adae L143-L147"]


def p7_unanswered(pv: Pv) -> None:
    made = pv.check(records=with_value(pv.records, "ae.teae.end", None))
    assert any(problem.startswith("adam:ADAE.TRTEMFL is left out: it waits for ae.teae.end")
               for problem in made.pending_problems), made.pending_problems
    assert not made.ok


def p8_relabel(pv: Pv) -> None:
    entry = pv.entry("ADSL", "relabel")
    labels = list(entry.proof["map"].values())
    merged = dict.fromkeys(entry.proof["map"], labels[0])
    planted = dataclasses.replace(entry, proof={**entry.proof, "map": merged})
    made = pv.explain([planted if e is entry else e for e in pv.entries])
    assert f"{entry.where}: the map gives two values one label: it is not a relabel" \
        in made.problems


def p9_input(pv: Pv) -> None:
    entry = next(e for e in pv.entries if e.dataset == "ADAE" and e.variable == "TRTEMFL")
    planted = dataclasses.replace(entry, klass="input", backlog=None, proof={
        "kind": "input", "from": "admiral_adsl.SAFFL", "by": ["USUBJID"]})
    made = pv.explain([planted if e is entry else e for e in pv.entries])
    assert any(problem.startswith(f"{entry.where}: ")
               and "cells of the reference are not admiral_adsl.SAFFL" in problem
               for problem in made.problems), made.problems


def with_column(table: pa.Table, name: str, values: list) -> pa.Table:
    found = table.schema.field(name)
    return table.set_column(table.column_names.index(name), found,
                            pa.array(values, found.type))


def with_built(pv: Pv, name: str, table: pa.Table) -> rp.Explanation:
    """The kit's entries against our build with one dataset planted."""
    diffs = {**pv.outcome.diffs, name: rp.compare(name, pv.reference[name.lower()], table)}
    return rp.explain(diffs, pv.entries, {**pv.sdtm, **pv.reference})


def p10_ours(pv: Pv) -> None:
    advs = pv.outcome.built["ADVS"]
    made = with_built(pv, "ADVS", with_column(advs, "ASEQ", [None] * advs.num_rows))
    entry = next(e for e in pv.entries if e.dataset == "ADVS" and e.variable == "ASEQ")
    assert any(problem.startswith(f"{entry.where}: our values in its ")
               and "are not those pinned" in problem for problem in made.problems), made.problems


def p11_loop(pv: Pv) -> None:
    year = [e for e in pv.entries if e.where.startswith("adam.ADAE[0].")]
    assert [e.variable for e in year] == ["ASTDT", "ASTDTF", "ASTDY", "TRTEMFL"]
    causes = {"ASTDT": "TRTEMFL", "ASTDTF": "ASTDT", "ASTDY": "ASTDT", "TRTEMFL": "ASTDT"}
    loop = [dataclasses.replace(e, proof={"kind": "follows", "cause": causes[e.variable]})
            for e in year]
    made = pv.explain([*loop, *(e for e in pv.entries if e not in year)])
    for entry in loop:
        assert any(problem.startswith(f"{entry.where}: 11 cells follow ")
                   and "where no entry but a follows explains its cell" in problem
                   for problem in made.problems), made.problems


def p12_equal(pv: Pv) -> None:
    advs = pv.outcome.built["ADVS"]
    visits, numbers = advs.column("AVISIT").to_pylist(), advs.column("AVISITN").to_pylist()
    rows = [i for i, visit in enumerate(visits) if visit == "WEEK 4"][:3]
    for i in rows:
        numbers[i] = type(numbers[i])(4)
    made = with_built(pv, "ADVS", with_column(advs, "AVISITN", numbers))
    entry = next(e for e in pv.entries
                 if e.dataset == "ADVS" and e.variable == "AVISITN" and e.kind == "relabel")
    assert any(problem.startswith(f"{entry.where}: 3 selected cells differ under the map")
               for problem in made.problems), made.problems


CASES = {"P1-value": p1_value, "P2-cell": p2_cell, "P3-entry": p3_entry, "P4-wide": p4_wide,
         "P5-quote": p5_quote, "P6-anchor": p6_anchor, "P7-unanswered": p7_unanswered,
         "P8-relabel": p8_relabel, "P9-input": p9_input, "P10-ours": p10_ours,
         "P11-loop": p11_loop, "P12-equal": p12_equal}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_reproduce_defects(case, pv):
    print(f"\n--- {case}")
    CASES[case](pv)
