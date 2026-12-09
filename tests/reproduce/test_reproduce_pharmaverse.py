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
- P10-ours: our ASEQ of ADVS emptied, the first review's EOSDT of the screen failures
  moved 100 days, and our HEIGHTBL written as text: the cells their entries explain hold
  other values, or values of another kind, than the entries pin (reviews F3 and N10).
- P11-loop: VSSEQ and ADT of the end-of-treatment records made to follow each other, each
  the value of the record the other names (which holds on both sides): with AVAL and CHG,
  which follow VSSEQ, nothing grounds them (review F1).
- P12-equal: our AVISITN of three WEEK 4 records set to 4, the number the map gives Week 2:
  the cells are equal and the map does not hold on them (review F2).
- P13-follows: a regression explained by a `follows` whose cause differs on every row
  (review F5): our BASE moved on 40 records with `BASE follows ASEQ`, our SAFFL flipped for
  5 subjects with `SAFFL follows AGEGR1`. No other record has the row's ASEQ, nor the
  row's AGEGR1 and subject. A record of another subject (review F7): by SEX; our ABLFL Y
  on six screening records of a subject, each the ABLFL of a donor subject's record by
  PARAMCD and ASEQ; SAFFL of the two subjects of a site by SITEID: `of.by` must name the
  subject. Records that copy each other, all changed (review F6): ADY of one subject's
  three time points, each the next one's. A copy holds only a cell that is equal, or
  that an entry other than a `follows` explains. The kit's AVAL filed under another class
  than its cause's entry; and the first review's AVAL + 0.123 on the 1931
  end-of-treatment records whose record differs. A record the cause does not pick (review
  F8), with PARAM, which adds nothing to PARAMCD: our ABLFL Y on six later pulse records,
  `of` reading AVISIT and ANL01FL; collected pulse records given the day and visit of our
  end-of-treatment record, found by `of` alone.

`test_our_values_are_those_the_comments_state` (id `ours-stated`, which the gate requires)
holds on our build what the comment of each pinned entry says ours holds (review N11); the
report prints its lines.

These tests need `specfirst fetch` and R, and carry the marker `evidence`. Without the
cache they are skipped, except under SPECFIRST_STRICT=1 (a gate), where they fail.
"""

from __future__ import annotations

import copy
import dataclasses
import datetime as dt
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


def with_built(pv: Pv, name: str, table: pa.Table, extra=()) -> rp.Explanation:
    """The kit's entries, and `extra`, against our build with one dataset planted."""
    diffs = {**pv.outcome.diffs, name: rp.compare(name, pv.reference[name.lower()], table)}
    return rp.explain(diffs, [*pv.entries, *extra], {**pv.sdtm, **pv.reference})


def heads(made: rp.Explanation) -> list[str]:
    """Each problem up to its second colon: where, and what (without keys or digests)."""
    return [":".join(problem.split(":")[:2]) for problem in made.problems]


def p10_ours(pv: Pv) -> None:
    advs, adsl = pv.outcome.built["ADVS"], pv.outcome.built["ADSL"]
    made = with_built(pv, "ADVS", with_column(advs, "ASEQ", [None] * advs.num_rows))
    entry = next(e for e in pv.entries if e.dataset == "ADVS" and e.variable == "ASEQ")
    assert any(problem.startswith(f"{entry.where}: our values in its ")
               and "are not those pinned" in problem for problem in made.problems), made.problems
    # The first review's EOSDT of the screen failures moved 100 days.
    dates, arms = adsl.column("EOSDT").to_pylist(), adsl.column("ARM").to_pylist()
    moved = [day + dt.timedelta(days=100) if arm == "Screen Failure" and day else day
             for day, arm in zip(dates, arms, strict=True)]
    made = with_built(pv, "ADSL", with_column(adsl, "EOSDT", moved))
    entry = next(e for e in pv.entries if e.dataset == "ADSL" and e.variable == "EOSDT")
    assert heads(made) == [f"{entry.where}: our values in its 52 cells are not those pinned"], \
        made.problems
    # The second review's N10: our HEIGHTBL written as text, the same digits.
    heights = [None if value is None else format(value, ".12g")
               for value in adsl.column("HEIGHTBL").to_pylist()]
    texted = adsl.set_column(adsl.column_names.index("HEIGHTBL"),
                             pa.field("HEIGHTBL", pa.string()), pa.array(heights, pa.string()))
    made = with_built(pv, "ADSL", texted)
    assert heads(made) == ["adam.ADSL[6].HEIGHTBL: our values in its 306 cells are not those "
                           "pinned"], made.problems
    assert rp.compare("ADSL", pv.reference["adsl"], texted).built_sha256 != \
        pv.outcome.diffs["ADSL"].built_sha256


OF = {"by": ["USUBJID", "PARAMCD", "ATPTN"], "where": [{"column": "DTYPE", "missing": True}]}


def p11_loop(pv: Pv) -> None:
    lov = [{"column": "DTYPE", "equals": "LOV"}]
    causes = {"adam.ADVS[4].VSSEQ": "ADT", "adam.ADVS[4].ADT": "VSSEQ"}
    loop = [dataclasses.replace(e, side="reference", ours=None, proof={
        "kind": "follows", "cause": causes[e.where], "where": lov, "of": OF})
        if e.where in causes else e for e in pv.entries]
    made = pv.explain(loop)
    followers = [e for e in loop if e.dataset == "ADVS" and e.kind == "follows"]
    assert len(followers) == 4
    assert len(made.problems) == 4, made.problems
    for entry in followers:
        assert any(problem.startswith(f"{entry.where}: ")
                   and "where no entry of its class and backlog but a follows explains its "
                   "cell (a loop, or none)" in problem for problem in made.problems), \
            made.problems


def p12_equal(pv: Pv) -> None:
    advs = pv.outcome.built["ADVS"]
    visits, numbers = advs.column("AVISIT").to_pylist(), advs.column("AVISITN").to_pylist()
    rows = [i for i, visit in enumerate(visits) if visit == "WEEK 4"][:3]
    for i in rows:
        numbers[i] = type(numbers[i])(4)
    made = with_built(pv, "ADVS", with_column(advs, "AVISITN", numbers))
    entry = next(e for e in pv.entries
                 if e.dataset == "ADVS" and e.variable == "AVISITN" and e.kind == "relabel")
    assert any(problem.startswith(f"{entry.where}: 3 cells differ under the map")
               for problem in made.problems), made.problems


def p13_follows(pv: Pv) -> None:
    advs, adsl = pv.outcome.built["ADVS"], pv.outcome.built["ADSL"]
    base = advs.column("BASE").to_pylist()
    for i in [i for i, value in enumerate(base) if value is not None][:40]:
        base[i] += 1.0
    d1 = rp.Entry("ADVS", "BASE", "reference", "catalog_gap", {
        "kind": "follows", "cause": "ASEQ", "of": {"by": ["USUBJID", "PARAMCD"], "where": []}},
        "pv.eot-window", (), "adam.ADVS[planted]")
    made = with_built(pv, "ADVS", with_column(advs, "BASE", base), [d1])
    assert [problem.split(":")[1] for problem in made.problems] == [
        " 40 cells of the reference name no other record by ASEQ and USUBJID, PARAMCD",
        " 40 cells of our build name no other record by ASEQ and USUBJID, PARAMCD"], \
        made.problems
    flags = adsl.column("SAFFL").to_pylist()
    for i in range(5):
        flags[i] = "N" if flags[i] == "Y" else "Y"
    planted = with_column(adsl, "SAFFL", flags)
    d2 = rp.Entry("ADSL", "SAFFL", "reference", "form", {
        "kind": "follows", "cause": "AGEGR1", "of": {"by": ["USUBJID"], "where": []}}, None,
        (), "adam.ADSL[planted]")
    made = with_built(pv, "ADSL", planted, [d2])
    assert [problem.split(":")[1] for problem in made.problems] == [
        f" 5 cells of {who} {what}" for who in ("the reference", "our build")
        for what in ("find their record by 'of' alone, not by AGEGR1",
                     "name no other record by AGEGR1 and USUBJID")], made.problems
    # By SEX, records of other subjects: the record copied is one of the row's own subject
    # (review F7).
    d2 = dataclasses.replace(d2, proof={**d2.proof, "of": {"by": ["SEX"], "where": []}})
    assert heads(with_built(pv, "ADSL", planted, [d2])) == [
        "adam.ADSL[planted]: 'of.by' leaves out USUBJID"]
    # The fourth review's F7, C: our ABLFL Y on six screening records of a subject, each
    # the ABLFL of a donor subject's record of the same parameter and ASEQ.
    advs_rows = advs.to_pylist()
    flags = advs.column("ABLFL").to_pylist()
    screening = [i for i, row in enumerate(advs_rows)
                 if row["USUBJID"] == "01-701-1015" and row["DTYPE"] is None
                 and (row["VISIT"] or "").startswith("SCREENING") and row["ABLFL"] is None][:6]
    assert len(screening) == 6
    for i in screening:
        flags[i] = "Y"
    donor = rp.Entry("ADVS", "ABLFL", "reference", "template_rule", {
        "kind": "follows", "cause": "ASEQ",
        "where": [{"column": "USUBJID", "equals": "01-701-1015"}],
        "of": {"by": ["PARAMCD"], "where": [{"column": "USUBJID", "equals": "01-701-1034"}]}},
        None, (), "adam.ADVS[planted]")
    made = with_built(pv, "ADVS", with_column(advs, "ABLFL", flags), [donor])
    assert heads(made) == ["adam.ADVS[planted]: 'of.by' leaves out USUBJID"], made.problems
    # The third review's F6, A: the two subjects of a site and age group, both flipped,
    # copy each other's SAFFL by SITEID. A record of another subject: refused (F7) before
    # its copy is read; B below is a ring within one subject.
    rows = adsl.to_pylist()
    groups: dict[tuple, list[int]] = {}
    for i, row in enumerate(rows):
        groups.setdefault((row["SITEID"], row["AGEGR1"]), []).append(i)
    pair = next(found for found in groups.values()
                if len(found) == 2 and all(rows[i]["SAFFL"] == "Y" for i in found))
    flags = adsl.column("SAFFL").to_pylist()
    for i in pair:
        flags[i] = "N"
    ring = rp.Entry("ADSL", "SAFFL", "reference", "form", {
        "kind": "follows", "cause": "AGEGR1", "of": {"by": ["SITEID"], "where": []}}, None, (),
        "adam.ADSL[planted]")
    made = with_built(pv, "ADSL", with_column(adsl, "SAFFL", flags), [ring])
    assert heads(made) == ["adam.ADSL[planted]: 'of.by' leaves out USUBJID"], made.problems
    # F6, B: ADY + 1 on one subject's blood pressure at the visits the template numbers,
    # each time point copying the next one's ADY of the same analysis visit (a ring of
    # three).
    advs_rows = advs.to_pylist()
    theirs = {(r["USUBJID"], r["PARAMCD"], r["ATPTN"], r["VSSEQ"]): r
              for r in pv.reference["advs"].to_pylist()
              if r["DTYPE"] is None and r["VSSEQ"] is not None}
    repeated = {(r["USUBJID"], r["PARAMCD"], r["ATPTN"], r["VSSEQ"]) for r in advs_rows
                if r["DTYPE"] == "LOV"}
    by_visit: dict[tuple, list[int]] = {}
    for i, row in enumerate(advs_rows):
        key = (row["USUBJID"], row["PARAMCD"], row["ATPTN"], row["VSSEQ"])
        found = theirs.get(key)
        if (row["USUBJID"] == "01-701-1015" and row["DTYPE"] is None
                and row["ATPTN"] in (815, 816, 817) and found is not None
                and found["AVISITN"] in (2, 4, 6, 12, 16, 20, 24, 26) and key not in repeated):
            by_visit.setdefault((row["PARAMCD"], row["VISITNUM"]), []).append(i)
    days = advs.column("ADY").to_pylist()
    for i in [i for found in by_visit.values() if len(found) == 3 for i in found]:
        days[i] += 1
    turn = {815: 816, 816: 817, 817: 815}
    rings = [rp.Entry("ADVS", "ADY", "reference", "form", {
        "kind": "follows", "cause": "AVISITN",
        "where": [{"column": "ATPTN", "equals": point}, {"column": "DTYPE", "missing": True}],
        "of": {"by": ["USUBJID", "PARAMCD"], "where": [{"column": "ATPTN",
                                                         "equals": turn[point]}]}},
        None, (), f"adam.ADVS[planted {point}]") for point in turn]
    made = with_built(pv, "ADVS", with_column(advs, "ADY", days), rings)
    assert sorted(heads(made)) == sorted(
        f"adam.ADVS[planted {point}]: 21 cells of {who} copy a record whose ADY differs and "
        "is explained by no entry but a follows"
        for point in turn for who in ("the reference", "our build")), made.problems
    # The kit's AVAL filed under another class than its cause's entry (review N16).
    aval = next(e for e in pv.entries
                if e.dataset == "ADVS" and e.variable == "AVAL" and e.kind == "follows")
    other = dataclasses.replace(aval, klass="template_rule", backlog=None)
    made = pv.explain([other if e is aval else e for e in pv.entries])
    assert heads(made) == [f"{aval.where}: 1726 cells follow VSSEQ where no entry of its "
                           "class and backlog but a follows explains its cell (a loop, or "
                           "none)"], made.problems
    # The first review's AVAL + 0.123 on the 1931 end-of-treatment records whose record
    # differs: not the AVAL of the record their VSSEQ names.
    share = next(i.share for i in pv.outcome.explanation.explained
                 if i.entry.where == "adam.ADVS[4].VSSEQ")
    index = {key: i for i, key in enumerate(pv.outcome.diffs["ADVS"].built_rows)}
    values = advs.column("AVAL").to_pylist()
    for key in share:
        values[index[key]] += 0.123
    made = with_built(pv, "ADVS", with_column(advs, "AVAL", values))
    assert heads(made) == [f"{aval.where}: 1931 cells of our build are not the AVAL of the "
                           "record their VSSEQ names"], made.problems
    # The fifth review's F8, D: our ABLFL Y on six pulse records of later visits of a
    # subject, `ABLFL follows PARAM` (which differs on every pulse row by its unit's case)
    # with `of.where` on AVISIT and ANL01FL, whose values differ between the sides: each
    # side finds another record. `of` reads keys only.
    diff = pv.outcome.diffs["ADVS"]
    theirs_rows, ours_rows = diff.reference_rows, diff.built_rows
    later = ["Week 4", "Week 6", "Week 8", "Week 12", "Week 16", "Week 20", "Week 24",
             "Week 26"]
    picked = [key for key in ours_rows if key in theirs_rows and key[0] == "01-701-1015"
              and key[1] == "PULSE" and key[2] is None
              and theirs_rows[key]["AVISIT"] in later and theirs_rows[key]["ABLFL"] is None
              and ours_rows[key]["ABLFL"] is None][:6]
    assert len(picked) == 6
    flags = advs.column("ABLFL").to_pylist()
    for key in picked:
        flags[index[key]] = "Y"
    second = rp.Entry("ADVS", "ABLFL", "reference", "form", {
        "kind": "follows", "cause": "PARAM",
        "where": [{"column": "USUBJID", "equals": "01-701-1015"},
                  {"column": "PARAMCD", "equals": "PULSE"}, {"column": "DTYPE", "missing": True},
                  {"column": "AVISIT", "in": later}],
        "of": {"by": ["USUBJID", "PARAMCD", "ATPTN"],
               "where": [{"column": "AVISIT", "in": ["Baseline", "Week 2"]},
                         {"column": "ANL01FL", "equals": "Y"}]}}, None, (), "adam.ADVS[planted]")
    made = with_built(pv, "ADVS", with_column(advs, "ABLFL", flags), [second])
    assert heads(made) == ["adam.ADVS[planted]: 'of' reads AVISIT, ANL01FL, not a key of "
                           "ADVS"], made.problems
    # F8, E: our collected pulse records that the reference's end-of-treatment record
    # repeats take the study day and visit of our end-of-treatment record; `[ADY, VISIT]
    # follows PARAM` of the end-of-treatment record (keys only) finds that record by `of`
    # alone, the same row on both sides, whose ADY and VISIT the cells entry pins.
    collected = {(key[0], key[3], theirs_rows[key]["VSSEQ"]): key for key in ours_rows
                 if key in theirs_rows and key[1] == "PULSE" and key[2] is None}
    plan = {}
    for lov in sorted(set(diff.variables["VSSEQ"].differ), key=rp._order):
        found = collected.get((lov[0], lov[3], theirs_rows[lov]["VSSEQ"]))
        if (lov[1] == "PULSE" and found is not None
                and not rp.same(ours_rows[lov]["ADY"], ours_rows[found]["ADY"])
                and not rp.same(ours_rows[lov]["VISIT"], ours_rows[found]["VISIT"])):
            plan[found] = lov
    assert len(plan) > 100
    copied = advs
    for name in ("ADY", "VISIT"):
        values = copied.column(name).to_pylist()
        for found, lov in plan.items():
            values[index[found]] = ours_rows[lov][name]
        copied = with_column(copied, name, values)
    copies = [rp.Entry("ADVS", name, "reference", "form", {
        "kind": "follows", "cause": "PARAM",
        "where": [{"column": "PARAMCD", "equals": "PULSE"}, {"column": "DTYPE", "missing": True}],
        "of": {"by": ["USUBJID", "PARAMCD", "ATPTN"],
               "where": [{"column": "DTYPE", "equals": "LOV"}]}}, None, (),
        f"adam.ADVS[planted].{name}") for name in ("ADY", "VISIT")]
    made = with_built(pv, "ADVS", copied, copies)
    assert sorted(heads(made)) == sorted(
        f"adam.ADVS[planted].{name}: {len(plan)} cells of {who} find their record by 'of' "
        "alone, not by PARAM" for name in ("ADY", "VISIT")
        for who in ("the reference", "our build")), made.problems


CASES = {"P1-value": p1_value, "P2-cell": p2_cell, "P3-entry": p3_entry, "P4-wide": p4_wide,
         "P5-quote": p5_quote, "P6-anchor": p6_anchor, "P7-unanswered": p7_unanswered,
         "P8-relabel": p8_relabel, "P9-input": p9_input, "P10-ours": p10_ours,
         "P11-loop": p11_loop, "P12-equal": p12_equal, "P13-follows": p13_follows}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_reproduce_defects(case, pv):
    print(f"\n--- {case}")
    CASES[case](pv)


def our_values(diffs: dict, explanation: rp.Explanation, ds: pa.Table) -> list[tuple]:
    """What the comments of gold/exceptions.yaml say ours holds where an entry pins it (or
    a list of rows the pins cover), as (claim, rows that hold it, rows it is about)."""
    shares: dict[str, set] = {}
    for item in explanation.explained:
        shares.setdefault(item.entry.where.split("].")[0].rstrip("]") + "]", set()).update(
            item.share)
    adae, adsl, advs = (diffs[name].built_rows for name in ("ADAE", "ADSL", "ADVS"))
    found = []

    def claim(text: str, rows: dict, keys, test) -> None:
        keys = list(keys)
        found.append((text, sum(1 for key in keys if test(rows[key])), len(keys)))

    claim("ADAE[0]: a start date with a year only: ASTDT, ASTDTF, ASTDY missing, TRTEMFL Y",
          adae, shares["adam.ADAE[0]"],
          lambda r: r["ASTDT"] is None and r["ASTDTF"] is None and r["ASTDY"] is None
          and r["TRTEMFL"] == "Y")
    events: dict[str, set] = {}
    for row in ds.to_pylist():
        if row.get("DSCAT") == "DISPOSITION EVENT" and row.get("DSSTDTC"):
            events.setdefault(row["USUBJID"], set()).add(row["DSSTDTC"][:10])
    claim("ADSL[1]: a screen failure's EOSDT is the date of its disposition event", adsl,
          shares["adam.ADSL[1]"],
          lambda r: r["ARM"] == "Screen Failure" and r["EOSDT"] in events.get(r["USUBJID"], ()))
    records = {(r["USUBJID"], r["PARAMCD"], r["ATPTN"], r["VSSEQ"]): r for r in advs.values()
               if r["DTYPE"] is None and r["VSSEQ"] is not None}

    def copies(row: dict) -> bool:
        record = records.get((row["USUBJID"], row["PARAMCD"], row["ATPTN"], row["VSSEQ"]))
        return record is not None and all(
            rp.same(row[name], record[name])
            for name in ("ADT", "ADY", "VISIT", "VISITNUM", "AVAL", "CHG"))

    claim("ADVS[2], [3], [4]: an end-of-treatment record holds VSSEQ's record's ADT, ADY, "
          "VISIT, VISITNUM, AVAL, CHG", advs,
          [key for key, row in advs.items() if row["DTYPE"] == "LOV"], copies)
    claim("ADVS[8]: an ambulatory ECG or retrieval visit is its own analysis visit, ANL01FL Y",
          advs, shares["adam.ADVS[8]"],
          lambda r: r["AVISIT"] == r["VISIT"] and rp.same(r["AVISITN"], r["VISITNUM"])
          and r["ANL01FL"] == "Y")
    claim("ADVS[9]: CHG is AVAL - BASE wherever ours has it", advs,
          [key for key, row in advs.items() if row["CHG"] is not None],
          lambda r: r["AVAL"] is not None and r["BASE"] is not None
          and rp.same(r["CHG"], r["AVAL"] - r["BASE"]))
    claim("ADVS[11]: a baseline from a screening visit is Baseline (0)", advs,
          shares["adam.ADVS[11]"],
          lambda r: r["ABLFL"] == "Y" and r["AVISIT"] == "Baseline"
          and rp.same(r["AVISITN"], 0.0))
    claim("ADVS[12], [13]: ANL01FL Y on the baseline and after the treatment end", advs,
          shares["adam.ADVS[12]"] | shares["adam.ADVS[13]"], lambda r: r["ANL01FL"] == "Y")
    numbers: dict[str, list] = {}
    for row in advs.values():
        numbers.setdefault(row["USUBJID"], []).append(row["ASEQ"])
    ones = {subject for subject, seqs in numbers.items()
            if sorted(seqs) == [float(i) for i in range(1, len(seqs) + 1)]}
    claim("ADVS[16]: ASEQ numbers ours 1 to n in each subject (rows)", advs, list(advs),
          lambda r: r["USUBJID"] in ones)
    return found


@pytest.mark.parametrize("case", ["ours-stated"])
def test_our_values_are_those_the_comments_state(case, pv):
    for text, held, total in our_values(pv.outcome.diffs, pv.outcome.explanation,
                                        pv.sdtm["ds"]):
        print(f"  {held} of {total}: {text}")
        assert total and held == total, text
