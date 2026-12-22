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
- P8-relabel: the relabel of a variable of the kit made to give two values one label;
  a merge on rows the relabel does not select (review F11): our SEX M for every
  subject under `SEX relabel {F: M}` narrowed to the reference's F, and our Week 6
  numbered as Week 8 under the kit's AVISITN relabel with 6: 8.00000000001, a label
  within the comparison's tolerance of 8; a merge by two maps (review F12): our SEX U
  for every subject under {F: U} where SEX is F and {M: U} where SEX is M; and a flag
  for a number: our Weeks 2 and 4 numbered 1 under the kit's map with 2: 1 and 4: true.
- P9-input: an entry of the proof `input` is refused: it held the reference to a column
  of any table it was given, and ours only to differ from it (review F10). The build the
  review explained with it, our TRTA of one subject set to another arm, fails on the
  kit's own entries. The kit has no difference of class `input`: on no row of ADAE or
  ADVS does admiral's ADSL give a variable of ADSL another value (its SAFFL differs for
  the 52 screen failures, who have no such row).
- P10-ours: our ASEQ of ADVS emptied, the first review's EOSDT of the screen failures
  moved 100 days, and our HEIGHTBL written as text: the cells their entries explain hold
  other values, or values of another kind, than the entries pin (reviews F3 and N10).
- P11-copies: the builds the reviews planted against the proof `follows`, which is no
  proof now (reviews F5 to F9): our BASE moved on 40 records; SAFFL flipped for 5
  subjects, and for the two subjects of a site and age group; ADY + 1 at three time points
  of a visit; ABLFL Y on six screening records, and on six later pulse records; collected
  pulse records given the day and visit of our end-of-treatment record. Each fails on the
  kit's own entries, and a `follows` entry is refused.
- P12-equal: our AVISITN of three WEEK 4 records set to 4, the number the map gives Week 2:
  the cells are equal and the map does not hold on them (review F2).
- P13-eot: the end-of-treatment records. The first review's AVAL + 0.123 on the 1931
  records whose record differs, and CHG + 0.123 where it differs: their pins fail. The
  reference's AVAL + 1 on ten of them: its record no longer holds the values of the
  record its VSSEQ names, which `ours-stated` holds on each side.

`test_our_values_are_those_the_comments_state` (id `ours-stated`, which the gate requires)
holds on our build what the comment of each pinned entry says ours holds (review N11),
and for the end-of-treatment records on the reference's side too; the report prints its
lines.

These tests need `specfirst fetch` and R, and carry the marker `evidence`. Without the
cache they are skipped, except under SPECFIRST_STRICT=1 (a gate), where they fail.
"""

from __future__ import annotations

import copy
import dataclasses
import datetime as dt
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pytest
import yaml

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
        return rp.explain(self.outcome.diffs, entries)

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
    entries = [entry for name in kit.exceptions for entry in rp.load_exceptions(folder / name)]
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
    merge = "the map gives two values one label: it is not a relabel"
    adsl = pv.outcome.built["ADSL"]
    sex = adsl.column("SEX").to_pylist()
    narrow = dataclasses.replace(entry, variable="SEX", where="planted.SEX", proof={
        "kind": "relabel", "map": {"F": "M"}, "where": [{"column": "SEX", "equals": "F"}]})
    made = with_built(pv, "ADSL", with_column(adsl, "SEX", ["M" if v == "F" else v
                                                            for v in sex]), [narrow])
    assert made.problems == [f"planted.SEX: {merge}"], made.problems
    advs = pv.outcome.built["ADVS"]
    numbers = advs.column("AVISITN").to_pylist()
    assert 7 in numbers and 8 in numbers  # ours numbers Week 6 and Week 8 by their visit
    merged = with_column(advs, "AVISITN", [8 if v == 7 else v for v in numbers])
    visits = next(e for e in pv.entries
                  if e.dataset == "ADVS" and e.variable == "AVISITN" and e.kind == "relabel")
    assert any(problem.startswith(f"{visits.where}: ")
               for problem in with_built(pv, "ADVS", merged).problems)
    near = dataclasses.replace(visits, proof={
        **visits.proof, "map": {**visits.proof["map"], 6: 8.00000000001}})
    diffs = {**pv.outcome.diffs, "ADVS": rp.compare("ADVS", pv.reference["advs"], merged)}
    made = rp.explain(diffs, [near if e is visits else e for e in pv.entries])
    assert made.problems == [f"{visits.where}: {merge}"], made.problems
    split = [dataclasses.replace(narrow, where=f"planted.SEX.{old}", proof={
        "kind": "relabel", "map": {old: "U"}, "where": [{"column": "SEX", "equals": old}]})
        for old in ("F", "M")]
    assert set(sex) == {"F", "M"}
    made = with_built(pv, "ADSL", with_column(adsl, "SEX", ["U"] * len(sex)), split)
    assert made.problems == [
        "ADSL.SEX: 2 relabels (planted.SEX.F, planted.SEX.M), one map is allowed"], \
        made.problems
    flag = dataclasses.replace(visits, proof={
        **visits.proof, "map": {**visits.proof["map"], 2: 1, 4: True}})
    ones = with_column(advs, "AVISITN", [1 if v in (4, 5) else v for v in numbers])
    diffs = {**pv.outcome.diffs, "ADVS": rp.compare("ADVS", pv.reference["advs"], ones)}
    made = rp.explain(diffs, [flag if e is visits else e for e in pv.entries])
    assert heads(made) == [f"{visits.where}: {sum(1 for v in numbers if v == 5)} cells "
                           "differ under the map, selected or of a value it names"], \
        made.problems


def p9_input(pv: Pv) -> None:
    """The proof `input` is none (review F10): an entry of it is refused, and the build the
    review explained with it, our TRTA of one subject set to another arm, fails on the
    kit's own entries."""
    item = {"variable": "TRTEMFL", "class": "input",
            "proof": {"kind": "input", "from": "admiral_adsl.SAFFL", "by": ["USUBJID"]}}
    with tempfile.TemporaryDirectory() as folder:
        written = Path(folder) / "exceptions.yaml"
        written.write_text(yaml.safe_dump({"exceptions": 0, "adam": {"ADAE": [item]}}),
                           encoding="ascii")
        with pytest.raises(rp.ReproduceError, match="proof.kind must be one of"):
            rp.load_exceptions(written)
    advs = pv.outcome.built["ADVS"]
    arms = advs.column("TRTA").to_pylist()
    subjects = advs.column("USUBJID").to_pylist()
    subject = subjects[0]
    other = next(arm for arm in arms if arm not in (None, arms[0]))
    moved = [other if who == subject else arm for who, arm in zip(subjects, arms, strict=True)]
    trta = rp.compare("ADVS", pv.reference["advs"],
                      with_column(advs, "TRTA", moved)).variables["TRTA"]
    assert len(trta.differ) > 100 and {key[0] for key in trta.differ} == {subject}
    made = with_built(pv, "ADVS", with_column(advs, "TRTA", moved))
    assert heads(made) == [f"ADVS.TRTA: {len(trta.differ)} of {trta.cells} cells differ"], \
        made.problems


def with_column(table: pa.Table, name: str, values: list) -> pa.Table:
    found = table.schema.field(name)
    return table.set_column(table.column_names.index(name), found,
                            pa.array(values, found.type))


def with_built(pv: Pv, name: str, table: pa.Table, extra=()) -> rp.Explanation:
    """The kit's entries, and `extra`, against our build with one dataset planted."""
    diffs = {**pv.outcome.diffs, name: rp.compare(name, pv.reference[name.lower()], table)}
    return rp.explain(diffs, [*pv.entries, *extra])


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


def p11_copies(pv: Pv) -> None:
    """The builds the reviews planted against the proof `follows` (passes 2 to 6), which
    is no proof now: each fails on the kit's own entries, and a `follows` is refused."""
    advs, adsl = pv.outcome.built["ADVS"], pv.outcome.built["ADSL"]
    diff = pv.outcome.diffs["ADVS"]
    theirs_rows, ours_rows = diff.reference_rows, diff.built_rows
    index = {key: i for i, key in enumerate(ours_rows)}
    found = {}

    def planted(label: str, name: str, table: pa.Table) -> None:
        found[label] = heads(with_built(pv, name, table))

    # F5, D1: BASE + 1 on 40 records; D2: SAFFL flipped for 5 subjects.
    base = advs.column("BASE").to_pylist()
    for i in [i for i, value in enumerate(base) if value is not None][:40]:
        base[i] += 1.0
    planted("BASE + 1", "ADVS", with_column(advs, "BASE", base))
    flags = adsl.column("SAFFL").to_pylist()
    for i in range(5):
        flags[i] = "N" if flags[i] == "Y" else "Y"
    planted("SAFFL flipped", "ADSL", with_column(adsl, "SAFFL", flags))
    # F6, A: SAFFL N for the two subjects of a site and age group.
    rows = adsl.to_pylist()
    groups: dict[tuple, list[int]] = {}
    for i, row in enumerate(rows):
        groups.setdefault((row["SITEID"], row["AGEGR1"]), []).append(i)
    pair = next(members for members in groups.values()
                if len(members) == 2 and all(rows[i]["SAFFL"] == "Y" for i in members))
    flags = adsl.column("SAFFL").to_pylist()
    for i in pair:
        flags[i] = "N"
    planted("SAFFL of a pair", "ADSL", with_column(adsl, "SAFFL", flags))
    # F6, B: ADY + 1 on one subject's blood pressure at three time points of a visit.
    repeated = {(r["USUBJID"], r["PARAMCD"], r["ATPTN"], r["VSSEQ"])
                for r in ours_rows.values() if r["DTYPE"] == "LOV"}
    by_visit: dict[tuple, list[tuple]] = {}
    for key, row in ours_rows.items():
        theirs = theirs_rows.get(key)
        if (row["USUBJID"] == "01-701-1015" and row["DTYPE"] is None
                and row["ATPTN"] in (815, 816, 817) and theirs is not None
                and theirs["AVISITN"] in (2, 4, 6, 12, 16, 20, 24, 26)
                and (row["USUBJID"], row["PARAMCD"], row["ATPTN"], row["VSSEQ"])
                not in repeated):
            by_visit.setdefault((row["PARAMCD"], row["VISITNUM"]), []).append(key)
    days = advs.column("ADY").to_pylist()
    for key in [key for keys in by_visit.values() if len(keys) == 3 for key in keys]:
        days[index[key]] += 1
    planted("ADY + 1 at three time points", "ADVS", with_column(advs, "ADY", days))
    # F7, C: ABLFL Y on six screening records; F8, D: on six later pulse records.
    later = ["Week 4", "Week 6", "Week 8", "Week 12", "Week 16", "Week 20", "Week 24",
             "Week 26"]
    for label, test in (
            ("ABLFL Y on screening records",
             lambda key, row: (row["VISIT"] or "").startswith("SCREENING")),
            ("ABLFL Y on later pulse records",
             lambda key, row: key[1] == "PULSE" and key in theirs_rows
             and theirs_rows[key]["AVISIT"] in later)):
        picked = [key for key, row in ours_rows.items()
                  if key[0] == "01-701-1015" and key[2] is None and row["ABLFL"] is None
                  and test(key, row)][:6]
        assert len(picked) == 6, label
        flags = advs.column("ABLFL").to_pylist()
        for key in picked:
            flags[index[key]] = "Y"
        planted(label, "ADVS", with_column(advs, "ABLFL", flags))
    # F8, E and F9: collected pulse records given the study day and visit of our
    # end-of-treatment record that repeats them in the reference.
    collected = {(key[0], key[3], theirs_rows[key]["VSSEQ"]): key for key in ours_rows
                 if key in theirs_rows and key[1] == "PULSE" and key[2] is None}
    plan = {}
    for lov in sorted(set(diff.variables["VSSEQ"].differ), key=rp._order):
        record = collected.get((lov[0], lov[3], theirs_rows[lov]["VSSEQ"]))
        if (lov[1] == "PULSE" and record is not None
                and not rp.same(ours_rows[lov]["ADY"], ours_rows[record]["ADY"])
                and not rp.same(ours_rows[lov]["VISIT"], ours_rows[record]["VISIT"])):
            plan[record] = lov
    assert len(plan) > 100
    copied = advs
    for name in ("ADY", "VISIT"):
        values = copied.column(name).to_pylist()
        for record, lov in plan.items():
            values[index[record]] = ours_rows[lov][name]
        copied = with_column(copied, name, values)
    planted("ADY and VISIT of the end of treatment", "ADVS", copied)
    for label, problems in found.items():
        print(f"  {label}: {problems}")
    assert found == {
        "BASE + 1": ["ADVS.BASE: 40 of 31722 cells differ"],
        "SAFFL flipped": ["ADSL.SAFFL: 5 of 306 cells differ"],
        "SAFFL of a pair": ["ADSL.SAFFL: 2 of 306 cells differ"],
        "ADY + 1 at three time points": ["adam.ADVS[4].ADY: 63 differing cells not selected"],
        "ABLFL Y on screening records": ["ADVS.ABLFL: 6 of 31722 cells differ"],
        "ABLFL Y on later pulse records": ["ADVS.ABLFL: 6 of 31722 cells differ"],
        "ADY and VISIT of the end of treatment": [
            f"adam.ADVS[4].{name}: {len(plan)} differing cells not selected"
            for name in ("ADY", "VISIT")]}, found
    # A `follows` is no proof.
    item = {"variable": "AVAL", "class": "catalog_gap", "backlog": "pv.eot-window",
            "proof": {"kind": "follows", "cause": "VSSEQ",
                      "of": {"by": ["USUBJID", "PARAMCD", "ATPTN"], "where": []}}}
    with tempfile.TemporaryDirectory() as folder:
        written = Path(folder) / "exceptions.yaml"
        written.write_text(yaml.safe_dump({"exceptions": 0, "adam": {"ADVS": [item]}}),
                           encoding="ascii")
        with pytest.raises(rp.ReproduceError, match="proof.kind must be one of"):
            rp.load_exceptions(written)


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


def p13_eot(pv: Pv) -> None:
    """The end-of-treatment records: AVAL and CHG pinned where they differ, and each
    side's record holding the values of the record its VSSEQ names."""
    advs = pv.outcome.built["ADVS"]
    diff = pv.outcome.diffs["ADVS"]
    index = {key: i for i, key in enumerate(diff.built_rows)}
    shares = {item.entry.where: item.share for item in pv.outcome.explanation.explained}
    # The first review's AVAL + 0.123 on the 1931 records whose record differs.
    values = advs.column("AVAL").to_pylist()
    for key in shares["adam.ADVS[4].VSSEQ"]:
        values[index[key]] += 0.123
    made = with_built(pv, "ADVS", with_column(advs, "AVAL", values))
    assert heads(made) == ["adam.ADVS[5]: our values in its 1931 cells are not those "
                           "pinned"], made.problems
    # CHG + 0.123 where it differs.
    values = advs.column("CHG").to_pylist()
    for key in shares["adam.ADVS[10]"]:
        values[index[key]] += 0.123
    made = with_built(pv, "ADVS", with_column(advs, "CHG", values))
    assert heads(made) == ["adam.ADVS[10]: our values in its 1726 cells are not those "
                           "pinned"], made.problems
    # The reference's AVAL + 1 on ten end-of-treatment records of a collected value: not
    # their record's.
    theirs = pv.reference["advs"]
    dtypes, aval = theirs.column("DTYPE").to_pylist(), theirs.column("AVAL").to_pylist()
    collected = [i for i, (dtype, seq) in enumerate(zip(
        dtypes, theirs.column("VSSEQ").to_pylist(), strict=True))
        if dtype == "LOV" and seq is not None]
    for i in collected[:10]:
        aval[i] += 1.0
    diffs = {**pv.outcome.diffs,
             "ADVS": rp.compare("ADVS", with_column(theirs, "AVAL", aval), advs)}
    held = {text: (count, total) for text, count, total in
            our_values(diffs, pv.outcome.explanation, pv.sdtm["ds"])}
    assert held[EOT.format(whose="the reference's")] == (len(collected) - 10,
                                                         len(collected)), held


CASES = {"P1-value": p1_value, "P2-cell": p2_cell, "P3-entry": p3_entry, "P4-wide": p4_wide,
         "P5-quote": p5_quote, "P6-anchor": p6_anchor, "P7-unanswered": p7_unanswered,
         "P8-relabel": p8_relabel, "P9-input": p9_input, "P10-ours": p10_ours,
         "P11-copies": p11_copies, "P12-equal": p12_equal, "P13-eot": p13_eot}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_reproduce_defects(case, pv):
    print(f"\n--- {case}")
    CASES[case](pv)


EOT = ("ADVS[2] to [5], [10]: {whose} end-of-treatment record of a collected value holds "
       "VSSEQ's record's ADT, ADY, VISIT, VISITNUM, AVAL, CHG")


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
    for whose, rows in (("our", advs), ("the reference's", diffs["ADVS"].reference_rows)):
        records = {(r["USUBJID"], r["PARAMCD"], r["ATPTN"], r["VSSEQ"]): r
                   for r in rows.values() if r["DTYPE"] is None and r["VSSEQ"] is not None}

        def copies(row: dict, records=records) -> bool:
            record = records.get((row["USUBJID"], row["PARAMCD"], row["ATPTN"], row["VSSEQ"]))
            return record is not None and all(
                rp.same(row[name], record[name])
                for name in ("ADT", "ADY", "VISIT", "VISITNUM", "AVAL", "CHG"))

        claim(EOT.format(whose=whose), rows,
              [key for key, row in rows.items()
               if row["DTYPE"] == "LOV" and row["VSSEQ"] is not None], copies)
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
