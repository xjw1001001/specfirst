"""phmpt-1 on mrna-1273-p201-d57 (ADR-047): the check fails on planted defects (rule R5).

The gate phmpt-1 runs the check itself (`specfirst reproduce mrna-1273-p201-d57`): every
difference between our ADSL, ADAE and ADVS and the sponsor's is explained by an entry of
gold/exceptions.yaml whose proof holds, every gold record quotes the lines of the
sponsor's program it follows by names only, and the exceptions name no participant. Here
each defect is planted in the records, the exceptions, the reference or our build, and the
check must name it:

- H1-value: ae.teae.start on the first dose's date, where the program compares times
  (L203-L204): the two events that start before the dose on its day become emergent, and
  the kit's blank of TRTEMFL no longer holds; the record check names the record too.
- H2-cell: one cell of the reference changed (SAFFL of its first subject): an unexplained
  difference of ADSL.SAFFL in one cell, named by a masked key.
- H3-entry: an entry for a variable that does not differ (ADSL.SEX): it explains nothing.
- H4-quote: a quote of the sponsor's program that is a piece of code (decision 6).
- H5-anchor: a citation moved to the line above: its names are not in it.
- H6-pin: the entry of ADAE.TRTA with a pin of its share of two cells: refused
  (decision 8).
- H7-condition: a condition with a value of USUBJID, and one with a date: refused.
- H8-mask: no subject identifier in the report of the kit; the planted cell of H2
  explained without the mask names one, which the same scan finds.
- H9-column: the entry of ADAE.TRTA pins its column (`pin: column`) where its share of
  two cells is too small to pin: ours changed in one of the two cells fails the entry.

`test_our_values_are_those_the_comments_state` (id `ours-stated`, which the gate
requires) holds on our build what the comment of each pinned entry says ours holds, and
what it says of the sponsor's data; the report prints its lines (counts only). It also
prints the numbers of the domain points SME-86 to SME-90 (lines `SME-<n>: ...`), so that
docs/reports/phmpt-1.md cites them from the gate's run.

These tests need `specfirst fetch` and carry the marker `evidence`. Without the cache they
are skipped, except under SPECFIRST_STRICT=1 (a gate), where they fail.
"""

from __future__ import annotations

import copy
import dataclasses
import json
import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pytest

from specfirst import kit as kits
from specfirst import reproduce as rp
from specfirst.paths import repo_root

pytestmark = pytest.mark.evidence
KIT = "mrna-1273-p201-d57"


@dataclass
class Ph:
    root: Path
    kit: kits.Kit
    folder: Path
    sdtm: dict
    reference: dict
    records: list[dict]
    entries: list[rp.Entry]
    machine: object
    outcome: rp.Outcome

    def check(self, records=None) -> rp.Outcome:
        """A new build on other records (the report prints counts and masked keys)."""
        made = rp.check(self.root, self.kit, self.folder, self.sdtm, self.reference,
                        self.entries, records or self.records, self.machine)
        for line in rp.report_lines(made):
            if not line.startswith("  equal:"):
                print(f"  {line}")
        return made

    def held(self, reference=None, built=None, entries=None, mask=True) \
            -> tuple[rp.Explanation, list[str]]:
        """Our build (or `built`) against the reference (or `reference`) and the kit's
        entries (or `entries`), without a new build, as `rp.check` holds them."""
        reference = reference or self.reference
        built = built or self.outcome.built
        entries = self.entries if entries is None else entries
        tables = {name: reference[rp.reference_name(name)] for name in self.kit.compile}
        token = rp.MASK.set(rp.masks(self.kit.mask, *tables.values(), *built.values())
                            if mask else None)
        try:
            diffs = {name: rp.compare(name, tables[name], built[name],
                                      self.kit.keys_of(name)) for name in self.kit.compile}
            made = rp.explain(diffs, entries)
            return made, rp.participant_problems(entries, made, self.kit.mask)
        finally:
            rp.MASK.reset(token)

    def entry(self, where: str) -> rp.Entry:
        return next(e for e in self.entries if e.where == where)


@pytest.fixture(scope="session")
def ph(tmp_path_factory) -> Ph:
    from specfirst.score import candidate

    root = repo_root()
    kit = rp.load(root, KIT)
    folder = tmp_path_factory.mktemp("ph") / "kit"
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
    made = Ph(root, kit, folder, sdtm, reference, records, entries, machine, None)
    made.outcome = made.check()
    assert made.outcome.ok, "the kit itself does not pass"
    return made


def with_value(records: list[dict], entry: str, value: dict) -> list[dict]:
    found = copy.deepcopy(records)
    next(r for r in found if r["id"] == entry)["value"] = value
    return found


def with_column(table: pa.Table, name: str, values: list) -> pa.Table:
    found = table.schema.field(name)
    return table.set_column(table.column_names.index(name), found,
                            pa.array(values, found.type))


def h1_value(ph: Ph) -> None:
    planted = with_value(ph.records, "ae.teae.start", {"rule": "on_or_after_first_dose_date"})
    made = ph.check(records=planted)
    assert not made.ok
    blank = ph.entry("adam.ADAE[2]")
    assert (blank.variable, blank.kind) == ("TRTEMFL", "blank")
    assert any(problem.startswith(f"{blank.where}: 2 cells differ by more than an empty text")
               for problem in made.explanation.problems), made.explanation.problems
    assert any(problem.startswith("ae.teae.start (mod-ae-emergence)")
               for problem in made.record_problems), made.record_problems


def h2_cell(ph: Ph) -> tuple[dict, str]:
    adsl = ph.reference["adsl"]
    flags = adsl.column("SAFFL").to_pylist()
    flags[0] = "N" if flags[0] == "Y" else "Y"
    planted = {**ph.reference, "adsl": with_column(adsl, "SAFFL", flags)}
    made, _ = ph.held(reference=planted)
    lines = [line for line in made.unexplained if line.startswith("ADSL.SAFFL")]
    assert len(lines) == 1 and lines[0].startswith("ADSL.SAFFL: 1 of 600 cells differ: ('S"), \
        lines
    return planted, adsl.column("USUBJID")[0].as_py()


def h3_entry(ph: Ph) -> None:
    extra = rp.Entry("ADSL", "SEX", "reference", "form", {"kind": "blank"}, None, (),
                     "adam.ADSL[planted]")
    made, _ = ph.held(entries=[*ph.entries, extra])
    assert made.problems == ["adam.ADSL[planted]: SEX does not differ: the entry explains "
                             "nothing"]


def h4_quote(ph: Ph) -> None:
    planted = copy.deepcopy(ph.records)
    record = next(r for r in planted if r["id"] == "trt.planned.source")
    record["citations"][0]["quote"] = "TRT01P = ARM"
    assert rp.record_problems(ph.root, ph.kit, planted, ph.folder) == [
        "trt.planned.source (mod-treatment): the quote 'TRT01P = ARM' is not one to three "
        "dataset or variable names, the only quote of a sponsor's program (ADR-047, "
        "decision 6): p201-adsl-common L329"]


def h5_anchor(ph: Ph) -> None:
    planted = copy.deepcopy(ph.records)
    record = next(r for r in planted if r["id"] == "trt.planned.source")
    record["citations"][0]["anchor"] = "L328"
    assert rp.record_problems(ph.root, ph.kit, planted, ph.folder) == [
        "trt.planned.source (mod-treatment): the quote 'TRT01P ARM' names TRT01P, ARM, not "
        "in p201-adsl-common L328"]


def h6_pin(ph: Ph) -> None:
    entry = ph.entry("adam.ADAE[1]")
    assert (entry.variable, entry.pin) == ("TRTA", "column")
    share = dataclasses.replace(entry, pin="share", ours=None)
    entries = rp.pinned(ph.outcome.diffs, [share if e is entry else e for e in ph.entries])
    made, parts = ph.held(entries=entries)
    assert made.ok, made.problems
    assert parts == [f"{entry.where}: its pin stands for 2 value(s), fewer than 10: it could "
                     "stand for a value of one participant (ADR-047, decision 8)"]


def h9_column(ph: Ph) -> None:
    entry = ph.entry("adam.ADAE[1]")
    assert (entry.variable, entry.pin) == ("TRTA", "column")
    made, parts = ph.held()
    assert made.ok and not parts
    item = next(i for i in ph.outcome.explanation.explained if i.entry is entry)
    adae = ph.outcome.built["ADAE"]
    keys = list(zip(adae.column("USUBJID").to_pylist(), adae.column("AESEQ").to_pylist(),
                    strict=True))
    arms = adae.column("TRTA").to_pylist()
    first = keys.index(sorted(item.share)[0])
    arms[first] = next(arm for arm in sorted(set(arms) - {None}) if arm != arms[first])
    made, _ = ph.held(built={**ph.outcome.built, "ADAE": with_column(adae, "TRTA", arms)})
    assert any(problem.startswith(f"{entry.where}: our values in its 385 cells are not those "
                                  "pinned") for problem in made.problems), made.problems


def h7_condition(ph: Ph) -> None:
    entry = ph.entry("adam.ADVS[4]")
    assert (entry.variable, entry.kind) == ("TRTA", "cells")
    who = dataclasses.replace(entry, proof={**entry.proof, "where": [
        *entry.proof["where"], {"column": "USUBJID", "matches": "."}]})
    when = dataclasses.replace(entry, proof={**entry.proof, "where": [
        {"column": "VISIT", "in": ["Screening", "2020-07-01"]}]})
    for planted, says in ((who, "a condition with a value of USUBJID, a column that names "
                                "a participant (ADR-047, decision 8)"),
                          (when, "a condition on VISIT holds a date (ADR-047, decision 8)")):
        entries = [planted if e is entry else e for e in ph.entries]
        assert rp.participant_problems(entries, ph.outcome.explanation, ph.kit.mask) == [
            f"{entry.where}: {says}"]


def subjects_named(text: str, ph: Ph) -> int:
    """How many subject identifiers of the reference and of our build `text` holds."""
    found = set()
    for table in (ph.reference["adsl"], ph.outcome.built["ADSL"]):
        found |= set(table.column("USUBJID").to_pylist())
    return sum(1 for subject in found if subject and subject in text)


def h8_mask(ph: Ph) -> None:
    report = "\n".join(rp.report_lines(ph.outcome))
    report += json.dumps(rp.report_data(ph.outcome))
    assert subjects_named(report, ph) == 0
    planted, subject = h2_cell(ph)
    made, _ = ph.held(reference=planted, mask=False)
    unmasked = "\n".join(made.unexplained)
    assert subject in unmasked and subjects_named(unmasked, ph) >= 1


CASES = {"H1-value": h1_value, "H2-cell": h2_cell, "H3-entry": h3_entry,
         "H4-quote": h4_quote, "H5-anchor": h5_anchor, "H6-pin": h6_pin,
         "H7-condition": h7_condition, "H8-mask": h8_mask, "H9-column": h9_column}


@pytest.mark.parametrize("case", list(CASES), ids=list(CASES))
def test_reproduce_defects(case, ph):
    print(f"\n--- {case}")
    CASES[case](ph)


def our_values(ph: Ph) -> list[tuple[str, int, int]]:
    """What the comments of gold/exceptions.yaml say ours (and the sponsor's data) hold
    where an entry pins ours, as (claim, rows that hold it, rows it is about)."""
    shares: dict[str, set] = {}
    for item in ph.outcome.explanation.explained:
        shares.setdefault(item.entry.where.split("].")[0].rstrip("]") + "]", set()).update(
            item.share)
    diffs = ph.outcome.diffs
    adae, adsl, advs = (diffs[name].built_rows for name in ("ADAE", "ADSL", "ADVS"))
    theirs = diffs["ADVS"].reference_rows
    arm = {row["USUBJID"]: row["TRT01A"] for row in adsl.values()}
    ae = {(r["USUBJID"], r["AESEQ"]): r for r in ph.sdtm["ae"].to_pylist()}
    vs = {(r["USUBJID"], r["VSTESTCD"], r["VSSEQ"]): r for r in ph.sdtm["vs"].to_pylist()}
    consent = {r["USUBJID"]: (r["RFICDTC"] or "")[:10] for r in ph.sdtm["dm"].to_pylist()}
    reasons = {r["USUBJID"]: r["DSDECOD"] for r in ph.sdtm["ds"].to_pylist()
               if r["DSCAT"] == "DISPOSITION EVENT" and r["DSSCAT"] == "END OF STUDY"}
    found = []

    def claim(text: str, rows: dict, keys, test) -> None:
        keys = list(keys)
        found.append((text, sum(1 for key in keys if test(rows[key], key)), len(keys)))

    claim("ADAE[0]: a record only ours has is a record of AE of category REACTOGENICITY",
          adae, shares["adam.ADAE[0]"],
          lambda r, k: ae[k]["AECAT"] == "REACTOGENICITY")
    claim("ADAE[1]: ours TRTA is the subject's TRT01A on every record", adae, adae,
          lambda r, k: r["TRTA"] == arm[r["USUBJID"]])
    claim("ADSL[0]: a subject only ours has is not randomized (RANDFL N)", adsl,
          shares["adam.ADSL[0]"], lambda r, k: r["RANDFL"] == "N")
    claim("ADSL[1]: ours AGEGR1 by the cuts 18 and 55", adsl,
          [key for key, row in adsl.items() if row["AGE"] is not None and row["AGE"] >= 18],
          lambda r, k: r["AGEGR1"] == ("18-<55" if r["AGE"] < 55 else ">=55"))
    claim("ADSL[3]: ours DCSREAS of a subject who discontinued is DSDECOD of the end of "
          "study", adsl, shares["adam.ADSL[3]"],
          lambda r, k: r["DCSREAS"] == reasons.get(r["USUBJID"]))
    claim("ADVS[1]: a record only ours has without a visit is of category REACTOGENICITY",
          advs, shares["adam.ADVS[1]"], lambda r, k: vs[k]["VSCAT"] == "REACTOGENICITY")
    claim("ADVS[2]: a record VSALL is not done (VSSTAT), ours AVAL missing", advs,
          shares["adam.ADVS[2]"],
          lambda r, k: vs[k]["VSSTAT"] == "NOT DONE" and r["AVAL"] is None)
    claim("ADVS[3]: a record of Previous Screening is dated before the subject's informed "
          "consent", advs, shares["adam.ADVS[3]"],
          lambda r, k: vs[k]["VSDTC"][:10] < consent[r["USUBJID"]])
    claim("ADVS[4], [5]: ours TRTA is the subject's TRT01A on every record", advs, advs,
          lambda r, k: r["TRTA"] == arm[r["USUBJID"]])
    claim("ADVS[6]: ours AVISIT is the visit's name, the sponsor's Day and its day", advs,
          shares["adam.ADVS[6]"],
          lambda r, k: r["AVISIT"] == r["VISIT"]
          and theirs[k]["AVISIT"] == "Day " + r["VISIT"].split(" ")[3])
    claim("ADVS[7]: a screening record of no time point, ours ABLFL Y, AVISIT Baseline, "
          "AVISITN 0, ANL01FL Y", advs, shares["adam.ADVS[7]"],
          lambda r, k: r["VISIT"].startswith("Screening") and r["ATPT"] is None
          and r["ABLFL"] == "Y" and r["AVISIT"] == "Baseline"
          and rp.same(r["AVISITN"], 0.0) and r["ANL01FL"] == "Y")
    claim("ADVS[9], [10]: an unscheduled record, ours with no analysis visit and no "
          "ANL01FL", advs, shares["adam.ADVS[9]"] | shares["adam.ADVS[10]"],
          lambda r, k: "Unsch" in r["VISIT"] and r["AVISIT"] is None
          and r["AVISITN"] is None and r["ANL01FL"] is None)
    baselines: dict[tuple, dict] = {}
    for row in advs.values():
        if row["ABLFL"] == "Y":
            baselines[(row["USUBJID"], row["PARAMCD"], row["ATPT"])] = row
    claim("ADVS[14]: ours BASE and CHG missing at a time point with no baseline of its own",
          advs, shares["adam.ADVS[14]"],
          lambda r, k: r["BASE"] is None and r["CHG"] is None
          and (r["USUBJID"], r["PARAMCD"], r["ATPT"]) not in baselines)
    claim("ADVS[15]: ours BASE is AVAL of our baseline of the records of no time point",
          advs, shares["adam.ADVS[15]"],
          lambda r, k: r["ATPT"] is None and rp.same(
              r["BASE"], baselines[(r["USUBJID"], r["PARAMCD"], None)]["AVAL"]))
    claim("ADVS[16]: ours CHG is AVAL - BASE", advs, shares["adam.ADVS[16]"],
          lambda r, k: r["AVAL"] is not None and r["BASE"] is not None
          and rp.same(r["CHG"], r["AVAL"] - r["BASE"]))
    claim("ADVS[24]: ours DTYPE is missing on every record", advs, advs,
          lambda r, k: r["DTYPE"] is None)
    return found


def sme_numbers(ph: Ph) -> list[str]:
    """The counts of the domain points SME-86 to SME-90 (docs/reports/phmpt-1.md), on the
    rows both sides hold, as lines `SME-<n>: what: count` (no key printed)."""
    diffs = ph.outcome.diffs
    ours, theirs = diffs["ADVS"].built_rows, diffs["ADVS"].reference_rows
    both = sorted(set(ours) & set(theirs))
    lines: list[str] = []

    def count(point: int, what: str, keys) -> None:
        lines.append(f"SME-{point}: {what}: {sum(1 for _ in keys)}")

    def by(point: int, what: str, values) -> None:
        for value, n in sorted(Counter(values).items(), key=lambda item: str(item[0])):
            lines.append(f"SME-{point}: {what} {value}: {n}")

    def point(k):  # the time point of a record, as the sponsor writes it
        return theirs[k]["VSTPT"] or "(none)"

    by(86, "the sponsor's baselines (ABLFL Y) by visit and time point:",
       (f"{theirs[k]['VISIT']}, {point(k)}" for k in both if theirs[k]["ABLFL"] == "Y"))
    by(86, "our baselines (ABLFL Y) by visit and time point:",
       (f"{ours[k]['VISIT']}, {ours[k]['ATPT'] or '(none)'}" for k in both
        if ours[k]["ABLFL"] == "Y"))
    count(86, "our ABLFL Y where the sponsor's is not",
          (k for k in both if ours[k]["ABLFL"] == "Y" and theirs[k]["ABLFL"] != "Y"))
    by(86, "our BASE and CHG missing where the sponsor's BASE is not, by time point:",
       (point(k) for k in both if ours[k]["BASE"] is None and theirs[k]["BASE"] is not None
        and ours[k]["CHG"] is None))
    for name in ("BASE", "CHG"):
        count(86, f"{name} of ours differs from the sponsor's on a record of no time point",
              (k for k in both if not theirs[k]["VSTPT"] and ours[k][name] is not None
               and not rp.same(ours[k][name], theirs[k][name])))
    unscheduled = [k for k in both if "Unsch" in (ours[k]["VISIT"] or "")]
    count(87, "unscheduled records", unscheduled)
    count(87, "unscheduled records with the sponsor's AVISIT",
          (k for k in unscheduled if theirs[k]["AVISIT"]))
    count(87, "unscheduled records with the sponsor's ANL01FL Y",
          (k for k in unscheduled if theirs[k]["ANL01FL"] == "Y"))
    count(87, "unscheduled records with our AVISIT or ANL01FL",
          (k for k in unscheduled if ours[k]["AVISIT"] is not None
           or ours[k]["ANL01FL"] is not None))
    groups = Counter((r["USUBJID"], r["PARAMCD"], r["AVISIT"], r["ATPT"])
                     for r in ours.values() if r["AVISIT"] is not None and r["AVAL"] is not None)
    count(88, "our groups of a subject, parameter, analysis visit and time point", groups)
    count(88, "of them with two records or more", (g for g, n in groups.items() if n > 1))
    adsl_o, adsl_r = diffs["ADSL"].built_rows, diffs["ADSL"].reference_rows
    arm = {row["USUBJID"]: row["TRT01A"] for row in adsl_o.values()}
    end = {r["USUBJID"]: (r["RFXENDTC"] or "")[:10] for r in ph.sdtm["dm"].to_pylist()}
    subjects = sorted(set(adsl_o) & set(adsl_r))
    count(89, "subjects of both sides", subjects)
    count(89, "of them with our TRTEDT the date of DM.RFXENDTC",
          (k for k in subjects if str(adsl_o[k]["TRTEDT"]) == end[adsl_o[k]["USUBJID"]]))
    count(89, "of them with the sponsor's TR01EDT the date of DM.RFXENDTC",
          (k for k in subjects if str(adsl_r[k]["TR01EDT"]) == end[adsl_o[k]["USUBJID"]]))
    by(90, "ADVS: the sponsor's TRTA missing, ours TRT01A, by visit and time point:",
       (f"{ours[k]['VISIT']}, {point(k)}" for k in both if not theirs[k]["TRTA"]
        and ours[k]["TRTA"] == arm[ours[k]["USUBJID"]]))
    ae_o, ae_r = diffs["ADAE"].built_rows, diffs["ADAE"].reference_rows
    count(90, "ADAE: the sponsor's TRTA missing, ours TRT01A",
          (k for k in sorted(set(ae_o) & set(ae_r)) if not ae_r[k]["TRTA"]
           and ae_o[k]["TRTA"] == arm[ae_o[k]["USUBJID"]]))
    return lines


@pytest.mark.parametrize("case", ["ours-stated"])
def test_our_values_are_those_the_comments_state(case, ph):
    for text, held, total in our_values(ph):
        print(f"  {held} of {total}: {text}")
        assert total and held == total, text
    for line in sme_numbers(ph):
        print(f"  {line}")
